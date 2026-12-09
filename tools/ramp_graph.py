"""Draw speed graphs (like AE's graph editor) for ramp presets or a project's shots.
usage: python3 tools/ramp_graph.py presets out.png
       python3 tools/ramp_graph.py project out.png      (every shot that has ramp: or remap:)"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'engine'))
import numpy as np, cv2, ramps
def panel(title, tt, v, W=360, H=200):
    g = np.full((H, W, 3), 22, np.uint8)
    for s in (1, 2, 3, 4):
        y = int(H - 20 - s / 4.5 * (H - 40)); cv2.line(g, (30, y), (W - 6, y), (50, 50, 50), 1); cv2.putText(g, f'{s}x', (4, y + 4), 0, 0.35, (140, 140, 140), 1)
    pts = np.stack([30 + tt / tt[-1] * (W - 36), H - 20 - np.clip(v, 0, 4.5) / 4.5 * (H - 40)], 1).astype(np.int32)
    cv2.polylines(g, [pts], False, (40, 40, 220), 2, cv2.LINE_AA)
    cv2.putText(g, title, (34, 16), 0, 0.45, (230, 230, 230), 1, cv2.LINE_AA); return g
def grid(ps, cols=3):
    while len(ps) % cols: ps.append(np.zeros_like(ps[0]))
    return np.concatenate([np.concatenate(ps[i:i + cols], 1) for i in range(0, len(ps), cols)], 0)
if __name__ == '__main__':
    mode, out = sys.argv[1], sys.argv[2]; ps = []
    if mode == 'presets':
        for k, keys in ramps.PRESETS.items():
            tt = np.linspace(0, 2, 400); ps.append(panel(k, tt, ramps.speed_curve(keys, 2)(tt)))
    else:
        from engine import PROJ, pchip
        for s in PROJ['shots']:
            s2, _ = ramps.expand(s); rm = s2['remap']
            if len(rm) < 2: continue
            f = pchip([a for a, _ in rm], [b for _, b in rm]); tt = np.linspace(rm[0][0], rm[-1][0], 300)
            src = np.array([f(x) for x in tt]); v = np.gradient(src, tt)
            ps.append(panel(f"clip {s['clip']} @ {s['t0']}s", tt - tt[0], v))
    cv2.imwrite(out, grid(ps)); print(out)
