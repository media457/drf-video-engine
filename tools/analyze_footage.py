"""Footage analysis: score every clip and find the best windows + action moments.

usage: python3 tools/analyze_footage.py [clip_id ...]   (default: all clips in project.yaml)
writes  $DRF_PROJECT/analysis/<cid>.json  and  analysis/<cid>.jpg (contact strip + curves)
        analysis/ranking.md (best 3s windows across all clips)

Per sample (10 fps on a 320px proxy):
  sharp   Laplacian variance (focus / motion blur)
  motion  mean optical-flow magnitude of the subject (camera motion removed)
  cam     global camera motion (translation magnitude) -> shake / pans
  jitter  high-frequency part of camera motion -> handheld shake score
  expo    mean luma and clipped highlights / crushed shadows
  faces   number of faces (MediaPipe BlazeFace)
Actions = moments where subject motion drops sharply after a peak (place / stop / land):
these are the ideal anchors for speed ramps and cuts.
"""
import os, sys, json, subprocess, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'engine'))
from paths import PROJECT, FOOTAGE
import numpy as np, cv2, yaml
from scipy.ndimage import uniform_filter1d
from scipy.signal import find_peaks

MODELS = os.environ.get('DRF_MODELS', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'models'))
SR = 10; PW = 320
P = yaml.safe_load(open(os.path.join(PROJECT, 'project.yaml')))
CLIPS = {str(k).zfill(2): v for k, v in P['clips'].items()}
OUT = os.path.join(PROJECT, 'analysis'); os.makedirs(OUT, exist_ok=True)

def faces_fn():
    try:
        import mediapipe as mp
        from mediapipe.tasks.python import vision, BaseOptions
        det = vision.FaceDetector.create_from_options(vision.FaceDetectorOptions(
            base_options=BaseOptions(model_asset_path=os.path.join(MODELS, 'blaze_face_short_range.tflite')), min_detection_confidence=0.5))
        def f(rgb):
            r = det.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(rgb)))
            h, w = rgb.shape[:2]
            return [[d.bounding_box.origin_x / w, d.bounding_box.origin_y / h, d.bounding_box.width / w, d.bounding_box.height / h] for d in r.detections]
        return f
    except Exception as e:
        print('face detector off:', e); return lambda rgb: []
FACES = faces_fn()

def probe(p):
    j = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries',
        'stream=width,height,r_frame_rate:stream_side_data=rotation:format=duration', '-of', 'json', p], capture_output=True, text=True).stdout)
    s = j['streams'][0]; n, d = s['r_frame_rate'].split('/')
    return dict(w=s['width'], h=s['height'], fps=round(int(n) / int(d), 2), dur=float(j['format']['duration']))

def frames(p):
    raw = subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-i', p, '-vf', f'fps={SR},scale={PW}:-2', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                         capture_output=True).stdout
    pr = subprocess.run(['ffprobe', '-v', 'error', '-i', p, '-vf', f'scale={PW}:-2', '-select_streams', 'v:0', '-show_entries', 'stream=width,height', '-of', 'csv=p=0'], capture_output=True, text=True)
    # derive proxy size from first frame length
    info = probe(p); w0, h0 = info['w'], info['h']
    # ffmpeg applies rotation automatically -> try both orientations
    for (w, h) in ((PW, int(round(PW * h0 / w0 / 2)) * 2), (PW, int(round(PW * w0 / h0 / 2)) * 2)):
        if len(raw) % (w * h * 3) == 0 and len(raw) // (w * h * 3) > 0:
            return np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3), info
    raise RuntimeError('cannot infer proxy size for ' + p)

def analyze(cid):
    path = os.path.join(FOOTAGE, CLIPS[cid]); F, info = frames(path)
    n = len(F); t = np.arange(n) / SR
    sharp, motion, cam, expo, clip_hi, crush, nf, fbox = [], [], [], [], [], [], [], []
    prev = None; dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_FAST)
    for i, fr in enumerate(F):
        g = cv2.cvtColor(fr, cv2.COLOR_RGB2GRAY)
        sharp.append(float(cv2.Laplacian(g, cv2.CV_64F).var()))
        expo.append(float(g.mean())); clip_hi.append(float((g > 248).mean())); crush.append(float((g < 8).mean()))
        if prev is None: motion.append(0.0); cam.append((0.0, 0.0))
        else:
            fl = dis.calc(prev, g, None); gx, gy = np.median(fl[..., 0]), np.median(fl[..., 1])
            res = np.hypot(fl[..., 0] - gx, fl[..., 1] - gy)
            motion.append(float(np.percentile(res, 90))); cam.append((float(gx), float(gy)))
        prev = g
        if i % 5 == 0:
            fs = FACES(fr); nf.append((float(t[i]), len(fs))); fbox.append((float(t[i]), fs))
    cam = np.array(cam); cmag = np.hypot(cam[:, 0], cam[:, 1])
    jitter = np.abs(cam - uniform_filter1d(cam, 7, axis=0)).sum(1)
    sharp = np.array(sharp); motion = np.array(motion); ms = uniform_filter1d(motion, 3)
    # action moments: motion peak followed by a sharp drop within 0.8s
    pk, _ = find_peaks(ms, prominence=max(ms.max() * 0.15, 0.2), distance=SR // 2)
    actions = []
    for p in pk:
        seg = ms[p:p + int(0.8 * SR)]
        if len(seg) > 2:
            q = p + int(np.argmin(seg))
            if ms[q] < ms[p] * 0.55: actions.append(dict(peak=round(float(p) / SR, 2), settle=round(float(q) / SR, 2), strength=round(float(ms[p]), 2)))
    # window score (3s): sharp, steady, some subject motion, good exposure
    sn = sharp / (np.percentile(sharp, 90) + 1e-6)
    good = np.clip(sn, 0, 1) * (1 - np.clip(jitter / 3, 0, 0.7)) * (1 - np.clip(np.array(clip_hi) * 5 + np.array(crush) * 3, 0, 0.6))
    good *= 0.6 + 0.4 * np.clip(ms / (ms.max() + 1e-6), 0, 1)
    win = int(3 * SR); best = []
    if n > win:
        sc = uniform_filter1d(good, win)[win // 2: n - win // 2]
        for _ in range(3):
            k = int(np.argmax(sc)); s0 = k / SR
            if sc[k] <= 0: break
            best.append(dict(start=round(s0, 2), end=round(s0 + 3, 2), score=round(float(sc[k]), 3)))
            sc[max(0, k - win):k + win] = -1
    res = dict(clip=cid, file=CLIPS[cid], **info, samples_fps=SR,
               steadiness=round(float(1 - min(np.median(jitter) / 3, 1)), 3), sharpness=round(float(np.median(sharp)), 1),
               exposure=round(float(np.median(expo)), 1), faces_seen=int(sum(c for _, c in nf)),
               best_windows=best, actions=actions,
               curves=dict(t=t.round(2).tolist(), sharp=sn.round(3).tolist(), motion=ms.round(3).tolist(),
                           cam=cmag.round(3).tolist(), jitter=jitter.round(3).tolist()),
               faces=fbox)
    json.dump(res, open(os.path.join(OUT, f'{cid}.json'), 'w'))
    sheet(cid, F, res); return res

def sheet(cid, F, r):
    n = len(F); k = 10; idx = np.linspace(0, n - 1, k).astype(int)
    th = [cv2.resize(F[i], (128, int(128 * F.shape[1] / F.shape[2]))) for i in idx]
    strip = np.concatenate(th, 1); h = 160; W = strip.shape[1]
    g = np.full((h, W, 3), 18, np.uint8)
    def curve(v, col):
        v = np.array(v); v = v / (v.max() + 1e-6); xs = np.linspace(0, W - 1, len(v))
        pts = np.stack([xs, h - 8 - v * (h - 16)], 1).astype(np.int32); cv2.polylines(g, [pts], False, col, 1, cv2.LINE_AA)
    curve(r['curves']['motion'], (60, 200, 255)); curve(r['curves']['sharp'], (120, 255, 120)); curve(r['curves']['jitter'], (255, 90, 90))
    dur = n / SR
    for a in r['actions']:
        x = int(a['settle'] / dur * W); cv2.line(g, (x, 0), (x, h), (255, 255, 0), 1)
    for b in r['best_windows']:
        cv2.rectangle(g, (int(b['start'] / dur * W), 2), (int(b['end'] / dur * W), 10), (255, 200, 0), -1)
    for i, x in zip(idx, range(0, W, 128)):
        cv2.putText(strip, f'{i / SR:.1f}s', (x + 4, 16), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (255, 255, 255), 1, cv2.LINE_AA)
    cv2.putText(g, f'{cid}  motion=blue sharp=green shake=red  actions=yellow lines  best=orange', (6, h - 6), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (220, 220, 220), 1)
    cv2.imwrite(os.path.join(OUT, f'{cid}.jpg'), cv2.cvtColor(np.concatenate([strip, g], 0), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 85])

if __name__ == '__main__':
    ids = [c.zfill(2) for c in sys.argv[1:]] or sorted(CLIPS)
    rows = []
    for c in ids:
        try: r = analyze(c)
        except Exception as e: print(c, 'FAILED', e); continue
        r['actions_s'] = [float(a['settle']) for a in r['actions']][:6]
        print(f"{c}: {r['dur']:.1f}s {r['w']}x{r['h']}@{r['fps']} steady={r['steadiness']} actions={r['actions_s']} best={[(b['start'], b['score']) for b in r['best_windows']]}", flush=True)
        for b in r['best_windows']: rows.append((b['score'], c, b['start'], b['end'], r['steadiness'], len(r['actions'])))
    rows.sort(reverse=True)
    with open(os.path.join(OUT, 'ranking.md'), 'w') as f:
        f.write('| score | clip | in | out | steadiness | actions in clip |\n|---|---|---|---|---|---|\n')
        for s, c, a, b, st, na in rows: f.write(f'| {s} | {c} | {a} | {b} | {st} | {na} |\n')
