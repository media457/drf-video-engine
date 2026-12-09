"""Auto-director: VO words + director.yaml brief + footage analysis -> a complete, renderable shot list.

usage: python3 tools/director.py [--lang en] [--seed 1] [--out projects/<p>/project.director.yaml]
writes: project.director.yaml (render with DRF_PROJECT_FILE=... python3 build.py)
        director-plan.md      (table: time, words, clip, source in/out, speed, move, why)
        director-board.jpg    (storyboard: one frame per shot with its words)

How it decides (in this order):
 1. Phrases: VO words split on pauses; locked ranges (signature moments) are kept from project.yaml.
 2. Rhythm: each act has a pace (average shot length). Cut points snap to word starts so every
    cut lands on a word, and lengths are varied (no 3 equal shots in a row).
 3. Shot choice: the words in a slot call for tags (director.yaml `words`); clips are scored on tag
    match + footage quality (analysis best windows, steadiness, sharpness) + action moments
    available + variety (no same clip back-to-back, no reused source range, alternate scale).
 4. Ramps: if the chosen window contains a detected action, the act's ramp preset anchors that
    action on the strongest word of the slot. Slow-mo is limited by source fps (flow interp below it).
 5. Camera: the act's move list is cycled (push / drift / handheld / follow / parallax / whip)
    and adapted to the clip (no follow without a subject, parallax only on steady wides).
"""
import os, sys, json, re, math, argparse, subprocess, copy
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'engine'))
from paths import PROJECT, FOOTAGE, BUILD
import yaml, numpy as np
import ramps

ap = argparse.ArgumentParser(); ap.add_argument('--lang', default='en'); ap.add_argument('--seed', type=int, default=1)
ap.add_argument('--out'); ap.add_argument('--no-board', action='store_true'); ap.add_argument('--use-style', action='store_true'); a = ap.parse_args()
rng = np.random.default_rng(a.seed)
P = yaml.safe_load(open(os.path.join(PROJECT, 'project.yaml')))
D = yaml.safe_load(open(os.path.join(PROJECT, 'director.yaml')))
STYLE = yaml.safe_load(open(os.path.join(PROJECT, 'style.yaml'))) if a.use_style and os.path.exists(os.path.join(PROJECT, 'style.yaml')) else {}
OFF = P['timeline'].get('vo_offset', 0.0)
W = [(re.sub(r'\(\d+\)', '', w).lower(), s + OFF, e + OFF) for w, s, e in json.load(open(os.path.join(PROJECT, 'lang', f'{a.lang}-words.json')))]
AN = {}
for cid in D['clips']:
    f = os.path.join(PROJECT, 'analysis', f'{cid}.json')
    if os.path.exists(f): AN[cid] = json.load(open(f))
LOCKS = D['locks']; ACTS = D['acts']
pace_k = STYLE.get('pace_scale', 1.0)          # from a reference video (tools/style_from_ref.py)

def locked(t): return any(l0 - 1e-6 <= t < l1 - 1e-6 for l0, l1 in LOCKS)
def act_at(t): return next((x for x in ACTS if x['t0'] <= t < x['t1']), ACTS[-1])

# ---------- 1. free segments ----------
free = []; t = 0.0; end = P['output']['duration']
for l0, l1 in sorted(LOCKS):
    if l0 > t + 0.05: free.append((t, l0))
    t = max(t, l1)
if t < end - 0.05: free.append((t, end))

# ---------- 2. cut points on words ----------
def words_in(t0, t1): return [w for w in W if t0 - 0.05 <= w[1] < t1 - 0.05]
STOP = set('a an the and of to is are was there that for on in with but it its by be this those who has'.split())
def pause_before(s):
    i = next(k for k, w in enumerate(W) if w[1] == s); return s - W[i - 1][2] if i else 1
def cut_cost(s):
    i = next(k for k, w in enumerate(W) if w[1] == s); pause = s - W[i - 1][2] if i else 1
    return (0.0 if pause >= 0.15 else 0.12) + (0.35 if W[i][0].strip('.,…') in STOP and pause < 0.15 else 0.0)
def cuts_for(seg0, seg1):
    starts = [w[1] for w in words_in(seg0, seg1) if w[1] > seg0 + 0.35 and w[1] < seg1 - 0.35]
    cuts = [seg0]; t = seg0; last_len = None
    while True:
        act = act_at(t); L = act['pace'] * pace_k * rng.uniform(0.75, 1.3)
        if last_len and abs(L - last_len) < 0.15: L *= 1.25          # vary rhythm
        target = t + L
        if seg1 - target < act['pace'] * pace_k * 0.55: break           # remainder too short -> extend
        cand = [s for s in starts if s > t + 0.4]
        if not cand: break
        forced = [s for s in cand if s < target + 0.3 and (any(abs(s - x['t0']) < 0.25 for x in ACTS) or pause_before(s) >= 0.28)]
        nxt = forced[0] if forced and forced[0] - t >= 0.55 else min(cand, key=lambda s: abs(s - target) + cut_cost(s))
        if seg1 - nxt < 0.4 or nxt - t < 0.55: break
        cuts.append(nxt); last_len = nxt - t; t = nxt
    cuts.append(seg1); return list(zip(cuts, cuts[1:]))

# ---------- 3. scoring ----------
used = {}                 # cid -> list of (src_in, src_out)
history = []              # chosen cids in order
def tags_for(t0, t1):
    tags = []
    for w, s, e in words_in(t0, t1):
        tags += D['words'].get(w.strip('.,…'), [])
    return tags or act_at(t0).get('tags', [])
def scale_of(cid):
    tg = D['clips'][cid]['tags']
    if 'wide' in tg or 'scale' in tg: return 'wide'
    an = AN.get(cid, {}); faces = [b for _, bs in an.get('faces', []) for b in bs]
    if faces and np.median([b[2] * b[3] for b in faces]) > 0.03: return 'close'
    return 'medium'
def free_window(cid, need, prefer=None):
    an = AN[cid]; dur = an['dur']; avoid = D['clips'][cid].get('avoid', []) + used.get(cid, [])
    cands = ([prefer] if prefer is not None else []) + [b['start'] for b in an['best_windows']] + list(np.arange(0.2, max(0.3, dur - need), 0.5))
    for s in cands:
        s = float(np.clip(s, 0.1, max(0.1, dur - need - 0.1)))
        if all(s + need <= a0 or s >= a1 for a0, a1 in avoid): return s
    return None
def score(cid, tags, t0, need):
    if cid not in AN: return -9, None
    c = D['clips'][cid]; an = AN[cid]
    match = len(set(tags) & set(c['tags'])); act = act_at(t0)
    sc = 2.0 * match + 1.0 * len(set(act.get('tags', [])) & set(c['tags']))
    if match == 0 and not set(act.get('tags', [])) & set(c['tags']): return -9, None
    if 'suffering' in c['tags'] and act['name'] != 'suffering': return -9, None   # keep the story in order
    if act.get('strict') and not set(act.get('tags', [])) & set(c['tags']): return -9, None
    sc += 1.5 * max([b['score'] for b in an['best_windows']] or [0]) + 0.5 * an['steadiness']
    if cid in NEAR: sc -= 6
    if cid in NEAR2: sc -= 1.5
    sc -= 0.6 * history.count(cid)
    if any(scale_of(n) == scale_of(cid) for n in NEAR): sc -= 0.7               # alternate shot sizes
    if an['w'] > an['h']: sc -= 0.3                                             # landscape needs crop
    s = free_window(cid, need)
    if s is None: return -9, None
    return sc + rng.uniform(0, 0.4), s

# ---------- 4/5. build shots ----------
shots = [copy.deepcopy(s) for s in P['shots'] if locked(s['t0'])]
for s_ in shots:                                   # never repeat footage already used by a locked moment
    if s_.get('remap') and str(s_['clip']) != 'GRID':
        v = [b for _, b in s_['remap']]; used.setdefault(str(s_['clip']).zfill(2), []).append((min(v) - 0.3, max(v) + 0.3))
LOCKED_USED = copy.deepcopy(used)
plan = []; move_i = {}
SLOTS = [c for seg in free for c in cuts_for(*seg)]
# most specific slots choose first (a word like 'shoes' must get the shoe shot)
def spec(sl):
    t0, t1 = sl; tg = tags_for(t0, t1); ok = [c for c in D['clips'] if not ('suffering' in D['clips'][c]['tags'] and act_at(t0)['name'] != 'suffering')]
    return max(len(set(tg) & set(D['clips'][c]['tags'])) for c in ok)
CHOICE = {}
for i in sorted(range(len(SLOTS)), key=lambda i: -spec(SLOTS[i])):
    t0, t1 = SLOTS[i]; tags = tags_for(t0, t1); dur = t1 - t0
    NEAR = {CHOICE[j][0] for j in (i - 1, i + 1) if j in CHOICE}; NEAR2 = {CHOICE[j][0] for j in range(i - 3, i + 4) if j in CHOICE}
    sc, s_in, cid = max(((score(c, tags, t0, dur * 1.6) + (c,)) for c in D['clips']), key=lambda x: x[0])
    if s_in is None: continue
    CHOICE[i] = (cid, s_in); history.append(cid); used.setdefault(cid, []).append((s_in, s_in + dur * 1.6))
FINAL = {c: [r for r in v if True] for c, v in LOCKED_USED.items()}
for i, (t0, t1) in enumerate(SLOTS):
    if i not in CHOICE: continue
    cid, s_in = CHOICE[i]; act = act_at(t0); dur = t1 - t0; tags = tags_for(t0, t1)
    if True:
        an = AN[cid]; fps = an['fps']; slow_ok = fps >= 50
        mi = move_i.get(act['name'], 0); move = act['moves'][mi % len(act['moves'])]; move_i[act['name']] = mi + 1
        sh = dict(clip=cid, t0=round(t0, 3), t1=round(t1, 3), pre=act['grade'], fps=60 if slow_ok else 30)
        why = f"tags {sorted(set(tags) & set(D['clips'][cid]['tags']))}"
        # action-anchored ramp
        acts_in = [x for x in an['actions'] if s_in + 0.3 <= x['settle'] <= s_in + dur * 1.6 + 1.0]
        key_word = max(words_in(t0, t1), key=lambda w: len(w[0]), default=None)
        if acts_in and act['ramp'] not in ('drift',) and dur >= 0.8:
            ac = acts_in[0]['settle']; hit = (key_word[1] - t0) if key_word else dur * 0.55
            hit = float(np.clip(hit, 0.25, dur - 0.2))
            sh['ramp'] = dict(preset=act['ramp'], action=ac, hit=round(hit, 3))
            _, st = ramps.build(dur, ac, hit, act['ramp'])
            clash = any(not (st['src_out'] <= x0 or st['src_in'] >= x1) for x0, x1 in FINAL.get(cid, []))
            if st['src_in'] < 0.05 or st['src_out'] > an['dur'] - 0.05 or clash:
                sh.pop('ramp')
            else:
                if st['min_speed'] < 30 / fps: sh['interp'] = 'flow'
                if st['max_speed'] > 1.8: sh['mblur'] = 0.55
                why += f", ramp {act['ramp']} on action {ac}s -> '{key_word[0] if key_word else ''}'"
                FINAL.setdefault(cid, []).append((st['src_in'], st['src_out']))
        if 'ramp' not in sh:
            if any(not (s_in + dur <= x0 or s_in >= x1) for x0, x1 in FINAL.get(cid, [])):
                keep = used; used = FINAL; s_in = free_window(cid, dur) or s_in; used = keep
            speed = 0.6 if (slow_ok and act['name'] in ('suffering', 'promise', 'scale', 'care')) else 1.0
            s_end = s_in + dur * speed
            if s_end > an['dur'] - 0.05: speed = 1.0; s_end = s_in + dur
            sh['remap'] = [[round(t0, 3), round(s_in, 3)], [round(t1, 3), round(s_end, 3)]]
            FINAL.setdefault(cid, []).append((s_in, s_end))
        # camera move
        z0 = 1.04 + (0.08 if an['w'] > an['h'] else 0)
        if move == 'push': sh['z'] = [z0, z0 + 0.06]
        elif move == 'drift': sh['z'] = [z0 + 0.04, z0 + 0.04]; sh['dx'] = [-14, 14]
        elif move == 'handheld': sh['z'] = [z0 + 0.03, z0 + 0.05]; sh['handheld'] = 5
        elif move == 'follow' and an['actions']: sh['z'] = [1.22, 1.26]; sh['follow'] = 0.6; sh['handheld'] = 3
        elif move == 'parallax' and an['steadiness'] > 0.9: sh['z'] = [z0 + 0.06, z0 + 0.06]; sh['parallax'] = 22
        elif move == 'whip': sh['z'] = [z0, z0 + 0.04]; sh['whip_in'] = 0.12
        else: sh['z'] = [z0, z0 + 0.05]; move = 'push'
        shots.append(sh)
        plan.append((t0, t1, ' '.join(w[0] for w in words_in(t0, t1)), cid, D['clips'][cid]['desc'], sh, move, why))

shots.sort(key=lambda s: s['t0'])
# close tiny gaps between free shots and locks
for x, y in zip(shots, shots[1:]):
    if 0 < y['t0'] - x['t1'] < 0.2 and 'remap' in x and not locked(x['t0']): x['t1'] = y['t0']; x['remap'][-1][0] = y['t0']
OUTP = copy.deepcopy(P); OUTP['shots'] = shots
if 'color_match' in P: OUTP['color_match_on'] = True     # directed versions use shot matching
out = a.out or os.path.join(PROJECT, 'project.director.yaml')
yaml.safe_dump(OUTP, open(out, 'w'), allow_unicode=True, sort_keys=False)

with open(os.path.join(PROJECT, 'director-plan.md'), 'w') as f:
    f.write(f"# Auto-director plan (seed {a.seed}, lang {a.lang})\n\nLocked (kept from project.yaml): {LOCKS}\n\n")
    f.write('| # | time | words (cut on first) | clip | content | source | speed / ramp | camera | why |\n|---|---|---|---|---|---|---|---|---|\n')
    for i, (t0, t1, ws, cid, desc, sh, mv, why) in enumerate(plan, 1):
        if 'ramp' in sh: src = f"ramp {sh['ramp']['preset']} @ {sh['ramp']['action']}s"; sp = sh['ramp']['preset'] + (' + flow' if sh.get('interp') else '')
        else: r = sh['remap']; src = f"{r[0][1]:.2f} → {r[1][1]:.2f}"; sp = f"{(r[1][1] - r[0][1]) / (r[1][0] - r[0][0]) * 100:.0f}%"
        f.write(f"| {i} | {t0:.2f}–{t1:.2f} | {ws} | {cid} | {desc} | {src} | {sp} | {mv} | {why} |\n")
print(len(plan), 'directed shots +', len(shots) - len(plan), 'locked ->', out)

if not a.no_board:
    import cv2
    tiles = []
    for t0, t1, ws, cid, desc, sh, mv, why in plan:
        if 'ramp' in sh: st = sh['ramp']['action']
        else: st = (sh['remap'][0][1] + sh['remap'][1][1]) / 2
        p = os.path.join(FOOTAGE, P['clips'][cid] if cid in P['clips'] else P['clips'][int(cid)])
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{st:.2f}', '-i', p, '-frames:v', '1', '-vf', 'scale=180:320:force_original_aspect_ratio=increase,crop=180:320', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True).stdout
        im = np.frombuffer(raw, np.uint8).reshape(320, 180, 3).copy() if len(raw) == 180 * 320 * 3 else np.zeros((320, 180, 3), np.uint8)
        cv2.rectangle(im, (0, 250), (180, 320), (0, 0, 0), -1)
        cv2.putText(im, f'{t0:.1f}s  clip {cid}  {mv}', (4, 266), 0, 0.38, (255, 255, 255), 1, cv2.LINE_AA)
        cv2.putText(im, ws[:28], (4, 284), 0, 0.36, (180, 220, 255), 1, cv2.LINE_AA)
        cv2.putText(im, (sh['ramp']['preset'] if 'ramp' in sh else ''), (4, 302), 0, 0.36, (80, 80, 255), 1, cv2.LINE_AA)
        tiles.append(im)
    cols = 8
    while len(tiles) % cols: tiles.append(np.zeros_like(tiles[0]))
    board = np.concatenate([np.concatenate(tiles[i:i + cols], 1) for i in range(0, len(tiles), cols)], 0)
    cv2.imwrite(os.path.join(PROJECT, 'director-board.jpg'), board, [cv2.IMWRITE_JPEG_QUALITY, 85])
