"""Render ONE shot fast (no captions/overlays) to test ramps and camera moves.
usage: python3 tools/shot_preview.py out.mp4 '{clip: "38", dur: 2.0, ramp: {preset: speed_slam, action: 5.3, hit: 0.9}, interp: flow, mblur: 0.5, handheld: 5, follow: 0.5, z: [1.08, 1.14], pre: warm}'
"""
import os, sys, subprocess, yaml
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'engine'))
from engine import Shot, place, grade, W, H, FPS
import ramps, numpy as np
out = sys.argv[1]; d = yaml.safe_load(sys.argv[2]); d['clip'] = str(d['clip']).zfill(2)
dur = d.pop('dur'); d['t0'] = 0.0; d['t1'] = dur
if 'ramp' in d:
    d, warn = ramps.expand(d); [print('WARNING', w) for w in warn]
cid = d.pop('clip'); t0 = d.pop('t0'); t1 = d.pop('t1'); rm = [tuple(x) for x in d.pop('remap')]
for k in ('z', 'dx', 'dy'):
    if k in d: d[k] = tuple(d[k])
s = Shot(cid, t0, t1, rm, **d); s.load()
p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                      '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
for i in range(int(dur * FPS)):
    img, z, ox, oy = s.frame(i / FPS, i); fr = grade(place(img, z, ox, oy), s.pre, i)
    p.stdin.write(np.clip(fr, 0, 255).astype(np.uint8).tobytes())
p.stdin.close(); p.wait(); print(out)
