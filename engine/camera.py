"""Camera tools: handheld noise, subject tracking path, optical-flow frame interpolation,
motion blur and 2.5D depth parallax.  All optional per shot in project.yaml:
  handheld: 6          # px amplitude of organic handheld drift (1/f noise, no jitter)
  follow: 0.6          # 0..1 how much the frame follows the tracked subject
  interp: flow         # optical-flow in-betweens for slow-mo (replaces crossfade)
  mblur: 0.5           # shutter (0..1) – motion blur scaled by source speed
  parallax: 18         # px of 2.5D depth parallax across the shot (Depth Anything V2)
"""
import os, math, json, numpy as np, cv2
MODELS = os.environ.get('DRF_MODELS', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'models'))

# ---------- handheld ----------
def handheld(t, amp, seed=0):
    """smooth organic drift: sum of incommensurate sines (approx 1/f), returns dx, dy, dz"""
    r = np.random.default_rng(seed); ph = r.uniform(0, 2 * math.pi, 9)
    fx = (0.31, 0.73, 1.37); fy = (0.27, 0.61, 1.19); fz = (0.19, 0.43)
    dx = sum(math.sin(2 * math.pi * f * t + ph[i]) / (i + 1) for i, f in enumerate(fx))
    dy = sum(math.sin(2 * math.pi * f * t + ph[3 + i]) / (i + 1) for i, f in enumerate(fy))
    dz = sum(math.sin(2 * math.pi * f * t + ph[6 + i]) / (i + 1) for i, f in enumerate(fz))
    return amp * dx / 1.8, amp * dy / 1.8, 1 + 0.004 * amp / 6 * dz

# ---------- tracking ----------
def track_path(frames, fps, box=None):
    """frames: (n,H,W,3) uint8 decoded shot frames. Tracks the subject (given box, else the
    region of strongest motion in the first second) and returns a smoothed centre path
    as offsets from frame centre in pixels: list of (src_index, dx, dy)."""
    n, H, W = frames.shape[:3]; s = 0.4
    small = [cv2.resize(f, (int(W * s), int(H * s))) for f in frames]
    if box is None:
        g = [cv2.cvtColor(f, cv2.COLOR_RGB2GRAY) for f in small[:max(2, int(fps))]]
        acc = sum(cv2.absdiff(a, b).astype(np.float32) for a, b in zip(g, g[1:]))
        acc = cv2.GaussianBlur(acc, (0, 0), 15); y, x = np.unravel_index(np.argmax(acc), acc.shape)
        bw, bh = int(small[0].shape[1] * 0.3), int(small[0].shape[0] * 0.2)
        box = (max(0, x - bw // 2), max(0, y - bh // 2), bw, bh)
    else:
        box = tuple(int(v * s) for v in box)
    tr = cv2.TrackerCSRT_create() if hasattr(cv2, 'TrackerCSRT_create') else cv2.legacy.TrackerCSRT_create()
    tr.init(cv2.cvtColor(small[0], cv2.COLOR_RGB2BGR), box)
    cx = []; last = (box[0] + box[2] / 2, box[1] + box[3] / 2)
    for f in small:
        ok, b = tr.update(cv2.cvtColor(f, cv2.COLOR_RGB2BGR))
        if ok: last = (b[0] + b[2] / 2, b[1] + b[3] / 2)
        cx.append(last)
    c = np.array(cx) / s
    k = max(3, int(fps * 0.5) | 1)                     # heavy smoothing = operator-like follow
    from scipy.signal import savgol_filter
    if len(c) > k: c = savgol_filter(c, k, 2, axis=0)
    return [(i, float(x - W / 2), float(y - H / 2)) for i, (x, y) in enumerate(c)]

# ---------- optical flow in-between ----------
_DIS = None; _FC = {}
def flow_mix(F, k, k2, w, key=None):
    """motion-compensated in-between of F[k] and F[k2] at weight w (0..1)"""
    global _DIS
    if _DIS is None: _DIS = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
    ck = (key, k)
    if ck not in _FC:
        if len(_FC) > 64: _FC.clear()
        a = cv2.cvtColor(F[k], cv2.COLOR_RGB2GRAY); b = cv2.cvtColor(F[k2], cv2.COLOR_RGB2GRAY)
        _FC[ck] = (_DIS.calc(a, b, None), _DIS.calc(b, a, None))
    fab, fba = _FC[ck]; H, W = fab.shape[:2]; w = np.float32(w)
    gx, gy = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
    A = cv2.remap(F[k], gx - fba[..., 0] * w, gy - fba[..., 1] * w, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    B = cv2.remap(F[k2], gx - fab[..., 0] * (1 - w), gy - fab[..., 1] * (1 - w), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    return A.astype(np.float32) * (1 - w) + B.astype(np.float32) * w

# ---------- depth parallax ----------
_SESS = None; _DC = {}
def depth(img, key=None):
    """relative depth (0 far .. 1 near) via Depth Anything V2 small (ONNX)"""
    global _SESS
    if key in _DC: return _DC[key]
    import onnxruntime as ort
    if _SESS is None: _SESS = ort.InferenceSession(os.path.join(MODELS, 'depth_anything_v2_vits.onnx'), providers=['CPUExecutionProvider'])
    H, W = img.shape[:2]; x = cv2.resize(img, (518, 518)).astype(np.float32) / 255
    x = (x - [0.485, 0.456, 0.406]) / [0.229, 0.224, 0.225]; x = x.transpose(2, 0, 1)[None].astype(np.float32)
    d = _SESS.run(None, {_SESS.get_inputs()[0].name: x})[0][0]
    if d.ndim == 3: d = d[0]
    d = cv2.resize(d, (W, H)); d = (d - d.min()) / (np.ptp(d) + 1e-6); d = cv2.GaussianBlur(d, (0, 0), 4)
    _DC[key] = d.astype(np.float32); return _DC[key]

def parallax(img, d, sx, sy):
    """shift near pixels more than far ones (sx,sy = px shift of nearest plane)"""
    H, W = d.shape; gx, gy = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
    sx, sy = np.float32(sx), np.float32(sy)
    return cv2.remap(img.astype(np.float32), (gx - sx * (d - 0.5)).astype(np.float32), (gy - sy * (d - 0.5)).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

# ---------- colour matching ----------
def lab_transfer(F, cm):
    """apply per-clip Lab gain/offset (from tools/color_match.py) to all decoded frames"""
    g = np.array([x[0] for x in cm], np.float32); o = np.array([x[1] for x in cm], np.float32)
    out = np.empty_like(F)
    for i, f in enumerate(F):
        lab = cv2.cvtColor(f, cv2.COLOR_RGB2LAB).astype(np.float32) * g + o
        out[i] = cv2.cvtColor(np.clip(lab, 0, 255).astype(np.uint8), cv2.COLOR_LAB2RGB)
    return out
