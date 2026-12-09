"""Render a gallery video of every motion preset (EN + AR) to choose styles.
usage: python3 tools/motion_gallery.py out.mp4"""
import os, sys, subprocess
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'engine'))
from paths import FONT_INTER, FONT_CAIRO
import motion_lib as ml, numpy as np
from PIL import Image, ImageFont, ImageDraw
W, H, FPS, SEG = 720, 1280, 30, 2.6
fi = ImageFont.truetype(FONT_INTER + 'InterDisplay-Bold.otf', 58)
fa = ImageFont.truetype(FONT_CAIRO + 'Cairo-Bold.ttf', 56, layout_engine=ImageFont.Layout.RAQM)
fn = ImageFont.truetype(FONT_INTER + 'InterDisplay-Black.otf', 150); fs = ImageFont.truetype(FONT_INTER + 'InterDisplay-Medium.otf', 30)
items = [(k, f) for k, f in ml.ANIMATORS.items()] + [('counter', None)]
p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                      '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p', sys.argv[1]], stdin=subprocess.PIPE)
for name, fn_ in items:
    for i in range(int(SEG * FPS)):
        t = i / FPS; c = Image.new('RGBA', (W, H), (16, 27, 56, 255))
        ImageDraw.Draw(c).text((W // 2, 140), name, font=fs, fill=(200, 200, 200), anchor='mm')
        if fn_:
            fn_(c, t, 'Warmth reached them', W // 2, 520, fi, 0.3)
            fn_(c, t, 'وصل الدفء إليهم', W // 2, 760, fa, 0.5)
        else:
            ml.counter(c, t, 600, W // 2, 560, fn, 0.3); ml.rise(c, t, 'KITS', W // 2, 700, fi, 0.9)
        p.stdin.write(c.tobytes())
p.stdin.close(); p.wait(); print(sys.argv[1])
