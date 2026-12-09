"""Shot matching: make every clip sit in the same colour world before the creative grade.

usage: python3 tools/color_match.py [--ref <clip id> | --style] [--strength 0.6]
  --ref 38      match all clips to one hero clip
  --style       match to the reference look in style.yaml (tools/style_from_ref.py)
  default       match to the median of all clips (neutral balance)
writes color_match_on (only with --apply; off keeps approved renders unchanged) and color_match: {clip: [[gainL,offL],[gainA,offA],[gainB,offB]]} into project.yaml.
The engine applies it on decode (Lab mean/std transfer, Reinhard), then the act grade on top.
"""
import os, sys, argparse, subprocess, yaml, numpy as np, cv2
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'engine'))
from paths import PROJECT, FOOTAGE
ap = argparse.ArgumentParser(); ap.add_argument('--ref'); ap.add_argument('--style', action='store_true')
ap.add_argument('--strength', type=float, default=0.6); ap.add_argument('--apply', action='store_true'); a = ap.parse_args()
PF = os.path.join(PROJECT, 'project.yaml'); P = yaml.safe_load(open(PF))
CL = {str(k).zfill(2): v for k, v in P['clips'].items()}
def lab_stats(path, n=8):
    dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', path], capture_output=True, text=True).stdout)
    px = []
    for t in np.linspace(0.1, dur - 0.2, n):
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.2f}', '-i', path, '-frames:v', '1', '-vf', 'scale=160:-2', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True).stdout
        if raw: px.append(np.frombuffer(raw, np.uint8).reshape(1, -1, 3))
    lab = cv2.cvtColor(np.concatenate(px, 1), cv2.COLOR_BGR2LAB).reshape(-1, 3).astype(np.float32)
    return lab.mean(0), lab.std(0)
if __name__ == '__main__':
    st = {}
    for c, f in CL.items():
        st[c] = lab_stats(os.path.join(FOOTAGE, f)); print(c, np.round(st[c][0], 1), np.round(st[c][1], 1))
    if a.style:
        S = yaml.safe_load(open(os.path.join(PROJECT, 'style.yaml'))); tm, ts = np.array(S['lab_mean']), np.array(S['lab_std'])
    elif a.ref: tm, ts = st[a.ref.zfill(2)]
    else: tm = np.median([m for m, _ in st.values()], 0); ts = np.median([s for _, s in st.values()], 0)
    k = a.strength; out = {}
    for c, (m, s) in st.items():
        g = np.clip(ts / (s + 1e-6), 0.75, 1.35); g = 1 + (g - 1) * k
        o = (tm - m * g) * k + (m - m * g) * (1 - k)       # pull the mean toward the target, keep it partly
        out[c] = [[round(float(g[i]), 4), round(float(o[i]), 2)] for i in range(3)]
    P['color_match'] = out; P['color_match_strength'] = k; P['color_match_on'] = bool(a.apply or P.get('color_match_on'))
    yaml.safe_dump(P, open(PF, 'w'), allow_unicode=True, sort_keys=False); print('color_match ->', PF)
