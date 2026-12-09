"""Auto sound design: read the edit (project.yaml) and place SFX on every event.
usage: python3 tools/auto_sfx.py [out_cues.yaml] [--stem out.wav]
Events -> sound rules (gain in linear, peak aligned to the event):
  whip_in on a shot            -> fast whoosh peaking on the cut
  impacts (freeze hits)        -> impact + low sub layer
  bumps (small punch-ins)      -> light wood/short hit
  ramp speed_slam / impact     -> whoosh into the slam + impact on `hit`
  ramp slam_out / whip_out     -> short swell rising into the next cut
  timeline.silence             -> reverse riser into the silence, deep impact when it ends
  cards                        -> tick on each card
Different sounds of the same category are rotated so nothing repeats back-to-back.
The output cue list can be pasted into the audio script or mixed as a stem for preview.
"""
import os, sys, yaml, numpy as np, subprocess
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'engine'))
from paths import PROJECT, BRAND, FOOTAGE
P = yaml.safe_load(open(os.path.join(PROJECT, 'project.yaml')))
CAT = yaml.safe_load(open(os.path.join(BRAND, 'sfx-catalog.yaml')))['sounds']
SFX_ROOT = os.environ.get('DRF_SFX', FOOTAGE)
def pool(cat, maxdur=None, low=None):
    c = [s for s in CAT if s['category'] == cat and (maxdur is None or s['duration'] <= maxdur) and (low is None or s['low_end'] >= low)]
    return c or [s for s in CAT if s['category'] == cat]
_rot = {}
def pick(cat, **kw):
    c = pool(cat, **kw); k = (cat, tuple(sorted(kw.items()))); i = _rot.get(k, 0); _rot[k] = i + 1; return c[i % len(c)]
cues = []
def add(t, cat, gain, why, rev=False, dur=None, **kw):
    s = pick(cat, **kw); cues.append(dict(t=round(float(t), 3), sound=s['name'], file=s['file'], gain=gain, align='end' if rev else 'peak',
                                          reverse=rev, dur=dur, why=why))
tl = P.get('timeline', {})
for i, s in enumerate(P['shots']):
    t0 = s['t0']; why = f"clip {s['clip']} @ {t0}"
    if s.get('whip_in'): add(t0, 'whoosh', 0.55, why + ' whip-in', maxdur=2.5)
    for ti, hold in s.get('impacts', []): add(ti, 'impact', 0.7, why + ' impact frame'); add(ti, 'impact', 0.35, why + ' sub', low=0.5)
    for tb in s.get('bumps', []): add(tb, 'impact', 0.25, why + ' bump', maxdur=1.0)
    r = s.get('ramp')
    if r:
        hit = t0 + r.get('hit', (s['t1'] - t0) / 2)
        if r.get('preset') in ('speed_slam', 'impact'): add(hit, 'whoosh', 0.45, why + ' slam', maxdur=2.5); add(hit, 'impact', 0.4, why + ' slam hit')
        if r.get('preset') in ('slam_out', 'whip_out'): add(s['t1'], 'riser', 0.3, why + ' out', rev=False, maxdur=3.5)
if tl.get('silence'):
    a, b = tl['silence']; add(a, 'whoosh', 0.3, 'into silence', rev=True, dur=4.0); add(b, 'impact', 0.85, 'silence ends', low=0.3)
for c in P.get('cards', []) or []:
    t = c.get('t0') if isinstance(c, dict) else None
    if t is not None: add(t, 'tick', 0.25, 'card', dur=0.4)
cues.sort(key=lambda c: c['t'])
out = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith('--') else os.path.join(PROJECT, 'sfx-cues.auto.yaml')
yaml.safe_dump(cues, open(out, 'w'), allow_unicode=True, sort_keys=False); print(len(cues), 'cues ->', out)
if '--stem' in sys.argv:
    import librosa
    SR = 48000; L = int((P['output']['duration'] + 2) * SR); mix = np.zeros(L, np.float32)
    meta = {s['name']: s for s in CAT}
    for c in cues:
        y, _ = librosa.load(os.path.join(SFX_ROOT, c['file']), sr=SR, mono=True)
        if c['dur']: y = y[:int(c['dur'] * SR)]
        if c['reverse']: y = y[::-1].copy()
        anchor = len(y) if c['align'] == 'end' else int(meta[c['sound']]['peak'] * SR)
        st = int(c['t'] * SR) - anchor; a0 = max(0, -st); st = max(0, st); n = min(len(y) - a0, L - st)
        if n > 0: mix[st:st + n] += y[a0:a0 + n] * c['gain']
    mix /= max(1.0, np.abs(mix).max() / 0.9)
    stem = sys.argv[sys.argv.index('--stem') + 1]
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', stem], input=mix.tobytes())
    print('stem ->', stem)
