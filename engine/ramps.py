"""Speed-ramp library: speed graphs -> time-remap keys for project.yaml.

A ramp is a list of speed segments over OUTPUT time. Between segments the speed eases with
a cubic-bezier "influence" like After Effects' graph editor (0.33 = standard, 0.8 = heavy).
The source time is the integral of the speed, anchored so that the ACTION moment in the
source lands exactly at `hit` in the output (on the word / on the beat).

usage in project.yaml (instead of a hand-written remap):
  ramp: {preset: hero, action: 5.3, hit: 0.9}          # action = source sec, hit = sec into the shot
  ramp: {preset: custom, speeds: [[0,2.5],[0.8,0.3],[1.6,1.0]], action: 3.1, hit: 0.8, ease: 0.7}
"""
import numpy as np

# preset: list of (u, speed) with u = fraction of shot duration (or seconds if > 1 used with 'abs')
PRESETS = {
    'hero':        [(0.0, 1.0), (0.35, 0.28), (0.75, 0.28), (1.0, 1.1)],   # slow down into the action, hold, recover
    'speed_slam':  [(0.0, 3.2), (0.42, 3.2), (0.55, 0.22), (1.0, 0.35)],  # rush in, slam to slow-mo on the action
    'slam_out':    [(0.0, 0.3), (0.5, 0.3), (0.62, 3.5), (1.0, 4.0)],     # slow-mo then rocket out (into a whip)
    'whip_in':     [(0.0, 4.0), (0.25, 1.0), (1.0, 0.9)],
    'whip_out':    [(0.0, 1.0), (0.7, 1.0), (1.0, 4.5)],
    'impact':      [(0.0, 2.2), (0.45, 2.2), (0.47, 0.0), (0.55, 0.0), (0.58, 1.0), (1.0, 1.0)],  # hit + freeze
    'breath':      [(0.0, 0.85), (0.5, 0.45), (1.0, 0.85)],                # gentle emotional slow-down
    'drift':       [(0.0, 0.5), (1.0, 0.5)],
    'realtime':    [(0.0, 1.0), (1.0, 1.0)],
    'accelerate':  [(0.0, 0.6), (1.0, 2.6)],                               # build-up into a cut
}

def _bez(p1, p2, n=400):
    """cubic bezier ease y(x) with handles (p1,0) (1-p2,1), sampled -> interpolant"""
    t = np.linspace(0, 1, n)
    x = 3 * (1 - t) ** 2 * t * p1 + 3 * (1 - t) * t ** 2 * (1 - p2) + t ** 3
    y = 3 * (1 - t) * t ** 2 + t ** 3
    return lambda u: np.interp(u, x, y)

def speed_curve(keys, dur, ease=0.5):
    """keys [(u, speed)] -> speed(t) for t in [0,dur], eased between keys."""
    ks = [(u * dur if u <= 1.0 else u, s) for u, s in keys]
    e = _bez(ease, ease)
    def f(t):
        t = np.asarray(t, float); out = np.full_like(t, ks[-1][1])
        out[t <= ks[0][0]] = ks[0][1]
        for (a, sa), (b, sb) in zip(ks, ks[1:]):
            m = (t >= a) & (t <= b)
            if b > a: out[m] = sa + (sb - sa) * e((t[m] - a) / (b - a))
        return out
    return f

def build(dur, action, hit, preset='hero', speeds=None, ease=None, fps=30, step=1 / 15):
    """returns remap keys [[t_out, t_src], ...] (t_out relative to shot start) and stats."""
    keys = speeds or PRESETS[preset]
    ease = ease if ease is not None else (0.75 if preset in ('speed_slam', 'slam_out', 'whip_in', 'whip_out') else 0.5)
    sp = speed_curve(keys, dur, ease)
    tt = np.linspace(0, dur, int(dur * 240) + 1); v = sp(tt)
    src = np.concatenate([[0], np.cumsum((v[1:] + v[:-1]) / 2 * np.diff(tt))])
    off = action - np.interp(hit, tt, src)          # anchor: source action lands on output `hit`
    src = src + off
    outs = np.arange(0, dur + 1e-9, step); outs[-1] = dur
    rm = [[round(float(o), 3), round(float(np.interp(o, tt, src)), 3)] for o in outs]
    return rm, dict(src_in=round(float(src[0]), 3), src_out=round(float(src[-1]), 3), min_speed=round(float(v.min()), 3), max_speed=round(float(v.max()), 3))

def check(stats, clip_fps, clip_dur):
    """warnings: slow-mo below what the source fps can give cleanly, or out of clip range."""
    w = []
    clean = 30 / clip_fps            # 60fps source -> 0.5 is clean; 30fps -> 1.0
    if 0 < stats['min_speed'] < clean * 0.98: w.append(f"speed {stats['min_speed']} < clean {clean:.2f} for {clip_fps}fps: use interp: flow")
    if stats['src_in'] < 0 or stats['src_out'] > clip_dur: w.append(f"source range {stats['src_in']}..{stats['src_out']} outside clip 0..{clip_dur:.2f}")
    return w

def expand(shot, clip_info=None):
    """project.yaml shot with `ramp:` -> shot with `remap:` in absolute video time."""
    r = shot.get('ramp')
    if not r: return shot, []
    dur = shot['t1'] - shot['t0']
    rm, st = build(dur, r['action'], r.get('hit', dur / 2), r.get('preset', 'hero'), r.get('speeds'), r.get('ease'))
    s = dict(shot); s.pop('ramp'); s['remap'] = [[round(shot['t0'] + a, 3), b] for a, b in rm]
    return s, (check(st, clip_info['fps'], clip_info['dur']) if clip_info else [])
