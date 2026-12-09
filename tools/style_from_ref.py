"""Learn a look and a rhythm from a reference video, apply them to our project.

usage: python3 tools/style_from_ref.py reference.mp4 [--name doc_ref]
writes $DRF_PROJECT/style.yaml   lab_mean/std, tone curve, saturation, grain, shot rhythm, pace_scale
       $DRF_PROJECT/<name>.cube  33^3 LUT (our footage -> reference look) for Premiere / AE Lumetri / Resolve
       $DRF_PROJECT/style-compare.jpg  before / after on frames of our clips
Then:  tools/color_match.py --style      (clip-by-clip match to the reference look)
       tools/director.py                 (uses pace_scale so our cutting rhythm follows the reference)
"""
import os, sys, re, argparse, subprocess, yaml, numpy as np, cv2
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'engine'))
from paths import PROJECT, FOOTAGE
ap = argparse.ArgumentParser(); ap.add_argument('ref'); ap.add_argument('--name', default='reference_look'); a = ap.parse_args()
P = yaml.safe_load(open(os.path.join(PROJECT, 'project.yaml')))
def frames(path, n=24, w=200):
    dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', path], capture_output=True, text=True).stdout)
    out = []
    for t in np.linspace(dur * 0.03, dur * 0.97, n):
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.2f}', '-i', path, '-frames:v', '1', '-vf', f'scale={w}:-2', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True).stdout
        if raw:
            h = len(raw) // (w * 3); out.append(np.frombuffer(raw, np.uint8).reshape(h, w, 3))
    return out, dur
def stats(fr):
    px = np.concatenate([f.reshape(-1, 3) for f in fr])[None]
    lab = cv2.cvtColor(px, cv2.COLOR_BGR2LAB).reshape(-1, 3).astype(np.float32)
    hsv = cv2.cvtColor(px, cv2.COLOR_BGR2HSV).reshape(-1, 3).astype(np.float32)
    pct = np.percentile(lab[:, 0], np.arange(0, 101, 5))
    return lab.mean(0), lab.std(0), pct, float(hsv[:, 1].mean())
# reference
rf, rdur = frames(a.ref, 40)
rm, rs, rp, rsat = stats(rf)
sc = subprocess.run(['ffmpeg', '-nostdin', '-i', a.ref, '-vf', "select='gt(scene,0.3)',showinfo", '-an', '-f', 'null', '-'], capture_output=True, text=True).stderr
cuts = [0.0] + [float(x) for x in re.findall(r'pts_time:([\d.]+)', sc)] + [rdur]
L = np.diff(cuts); L = L[L > 0.15]
grain = float(np.median([cv2.Laplacian(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY), cv2.CV_32F).std() for f in rf]))
# our footage
ours = []
for c, f in list(P['clips'].items()):
    fr, _ = frames(os.path.join(FOOTAGE, f), 3); ours += fr
om, os_, op, osat = stats(ours)
base_pace = 1.5
style = dict(reference=os.path.basename(a.ref), lab_mean=[round(float(x), 2) for x in rm], lab_std=[round(float(x), 2) for x in rs],
             tone_in=[round(float(x), 1) for x in op], tone_out=[round(float(x), 1) for x in rp], saturation_ratio=round(rsat / (osat + 1e-6), 3),
             texture=round(grain, 2), shots=int(len(L)), avg_shot_len=round(float(L.mean()), 2), median_shot_len=round(float(np.median(L)), 2),
             shortest=round(float(L.min()), 2), longest=round(float(L.max()), 2), cuts_per_10s=round(10 * len(L) / rdur, 2),
             pace_scale=round(float(np.clip(np.median(L) / base_pace, 0.6, 1.6)), 2))
yaml.safe_dump(style, open(os.path.join(PROJECT, 'style.yaml'), 'w'), sort_keys=False)
# LUT: Lab transfer (ours -> ref) + tone curve on L
def look(bgr):
    lab = cv2.cvtColor(bgr, cv2.COLOR_BGR2LAB).astype(np.float32)
    lab = (lab - om) / (os_ + 1e-6) * rs + rm
    lab[..., 0] = np.interp(lab[..., 0], np.sort(rp * 0 + op), rp) * 0.5 + lab[..., 0] * 0.5
    return cv2.cvtColor(np.clip(lab, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR)
N = 33; g = np.linspace(0, 1, N)
b, gg, r = np.meshgrid(g, g, g, indexing='ij')                     # .cube order: R fastest
rgb = np.stack([r, gg, b], -1).reshape(1, -1, 3)
res = look((rgb[..., ::-1] * 255).astype(np.uint8))[..., ::-1].reshape(-1, 3) / 255.0
with open(os.path.join(PROJECT, f'{a.name}.cube'), 'w') as f:
    f.write(f'TITLE "{a.name}"\nLUT_3D_SIZE {N}\nDOMAIN_MIN 0 0 0\nDOMAIN_MAX 1 1 1\n')
    for v in res: f.write(f'{v[0]:.5f} {v[1]:.5f} {v[2]:.5f}\n')
# compare board: our frames before / after + reference frames
pick = [ours[i] for i in np.linspace(0, len(ours) - 1, 5).astype(int)]
def fit(im): return cv2.resize(im, (200, 356))
row1 = np.concatenate([fit(x) for x in pick], 1); row2 = np.concatenate([fit(look(x)) for x in pick], 1)
row3 = np.concatenate([fit(rf[i]) for i in np.linspace(0, len(rf) - 1, 5).astype(int)], 1)
for im, t in ((row1, 'OURS - before'), (row2, 'OURS - reference look (LUT)'), (row3, 'REFERENCE')):
    cv2.rectangle(im, (0, 0), (330, 28), (0, 0, 0), -1); cv2.putText(im, t, (8, 20), 0, 0.6, (255, 255, 255), 1, cv2.LINE_AA)
cv2.imwrite(os.path.join(PROJECT, 'style-compare.jpg'), np.concatenate([row1, row2, row3], 0), [cv2.IMWRITE_JPEG_QUALITY, 88])
print(yaml.safe_dump(style, sort_keys=False))
