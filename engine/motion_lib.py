"""Motion-graphics library: easing, springs and text/number animators (PIL RGBA).
Every animator is   fn(canvas, t, text, x, y, font, start, **opts) -> canvas
and is pure (depends only on t), so it renders identically in any chunk.

Presets (pick per caption group / title / number in lang/<xx>.yaml):
  rise       words rise 24px + fade + de-blur, staggered       (calm documentary)
  blur_in    letters resolve from heavy blur, staggered         (emotional lines)
  mask_wipe  line revealed by a soft wipe in reading direction  (RTL aware)
  slam       word scales 1.6 -> 1 with spring overshoot + shake (keyword / impact)
  tracking   letter-spacing collapses 40px -> 0 with fade       (titles)
  typewriter characters appear on a beat with a caret           (facts / data)
  counter    number counts with expo ease + spring 'land' pop   (600 kits, 4 camps)
"""
import math, numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

def cl(x, a=0.0, b=1.0): return min(max(x, a), b)
def ease_out_expo(x): x = cl(x); return 1 if x >= 1 else 1 - 2 ** (-10 * x)
def ease_out_cubic(x): x = cl(x); return 1 - (1 - x) ** 3
def ease_in_out_sine(x): x = cl(x); return 0.5 - 0.5 * math.cos(math.pi * x)
def ease_out_back(x, c=1.7): x = cl(x); return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2
def spring(x, freq=4.5, damp=6.0):
    """damped spring 0 -> 1 with natural overshoot (x in seconds)"""
    if x <= 0: return 0.0
    return 1 - math.exp(-damp * x) * math.cos(2 * math.pi * freq * x)

def _rtl(s): return any('؀' <= c <= 'ۿ' for c in s)
def _layer(text, font, fill=(255, 255, 255, 255), spacing=0):
    d0 = ImageDraw.Draw(Image.new('L', (1, 1))); rtl = _rtl(text)
    kw = dict(direction='rtl') if rtl else {}
    if spacing and not rtl:
        ws = [d0.textlength(c, font=font) for c in text]; w = int(sum(ws) + spacing * (len(text) - 1)) + 40
    else: w = int(d0.textlength(text, font=font, **kw)) + 40
    a, dsc = font.getmetrics(); im = Image.new('RGBA', (w, a + dsc + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if spacing and not rtl:
        x = 20
        for c, cw in zip(text, ws): d.text((x, 20 + a), c, font=font, fill=fill, anchor='ls'); x += cw + spacing
    else: d.text((20, 20 + a), text, font=font, fill=fill, anchor='ls', **kw)
    return im

def _paste(canvas, im, x, y, alpha=1.0, anchor='mm'):
    if alpha <= 0.003: return canvas
    if alpha < 1: im = im.copy(); im.putalpha(im.getchannel('A').point(lambda v: int(v * alpha)))
    w, h = im.size; ox = {'l': 0, 'm': w // 2, 'r': w}[anchor[0]]; oy = {'t': 0, 'm': h // 2, 'b': h}[anchor[1]]
    canvas.alpha_composite(im, (int(x - ox), int(y - oy))); return canvas

def _words(text, font):
    d0 = ImageDraw.Draw(Image.new('L', (1, 1))); rtl = _rtl(text); ws = text.split(' ')
    sp = d0.textlength(' ', font=font); kw = dict(direction='rtl') if rtl else {}
    wl = [d0.textlength(w, font=font, **kw) for w in ws]; tot = sum(wl) + sp * (len(ws) - 1)
    xs = []; x = -tot / 2
    for w_ in wl: xs.append(x + w_ / 2); x += w_ + sp
    if rtl: xs = [-v for v in xs]
    return ws, xs

def rise(c, t, text, x, y, font, start, stagger=0.06, dur=0.45, dist=24, out=None):
    ws, xs = _words(text, font)
    for i, (w, dx) in enumerate(zip(ws, xs)):
        k = ease_out_cubic((t - start - i * stagger) / dur)
        if out is not None: k *= 1 - ease_out_cubic((t - out) / 0.3)
        if k <= 0: continue
        im = _layer(w, font)
        if k < 0.9: im = im.filter(ImageFilter.GaussianBlur((1 - k) * 6))
        _paste(c, im, x + dx, y + dist * (1 - k), k)
    return c

def blur_in(c, t, text, x, y, font, start, stagger=0.035, dur=0.6):
    if _rtl(text): return rise(c, t, text, x, y, font, start, stagger=0.08, dur=dur, dist=0)
    d0 = ImageDraw.Draw(Image.new('L', (1, 1))); ws = [d0.textlength(ch, font=font) for ch in text]
    X = x - sum(ws) / 2
    for i, (ch, cw) in enumerate(zip(text, ws)):
        k = ease_out_cubic((t - start - i * stagger) / dur)
        if k > 0 and ch != ' ':
            im = _layer(ch, font)
            if k < 0.97: im = im.filter(ImageFilter.GaussianBlur((1 - k) * 14))
            _paste(c, im, X + cw / 2, y, k)
        X += cw
    return c

def mask_wipe(c, t, text, x, y, font, start, dur=0.7, soft=60):
    im = _layer(text, font); w, h = im.size; k = ease_in_out_sine((t - start) / dur)
    if k <= 0: return c
    pos = np.arange(w)[None, :].astype(np.float32)
    if _rtl(text): pos = w - pos
    edge = k * (w + soft) - soft; m = np.clip((edge - pos) / soft + 1, 0, 1)
    a = (np.array(im.getchannel('A'), np.float32) * m).astype(np.uint8); im.putalpha(Image.fromarray(a))
    return _paste(c, im, x, y)

def slam(c, t, text, x, y, font, start, scale=1.6, shake=8):
    u = t - start
    if u < 0: return c
    s = scale - (scale - 1) * spring(u, 3.2, 7.5); a = cl(u / 0.08)
    im = _layer(text, font); im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.BICUBIC)
    sx = shake * math.exp(-u * 10) * math.sin(u * 95); sy = shake * 0.7 * math.exp(-u * 10) * math.cos(u * 83)
    return _paste(c, im, x + sx, y + sy, a)

def tracking(c, t, text, x, y, font, start, dur=0.9, spread=40):
    k = ease_out_expo((t - start) / dur)
    if k <= 0: return c
    return _paste(c, _layer(text, font, spacing=spread * (1 - k)), x, y, k)

def typewriter(c, t, text, x, y, font, start, cps=22, caret=True):
    n = int(cl((t - start) * cps, 0, len(text)))
    if (t - start) < 0: return c
    s = text[:n] + ('|' if caret and (int(t * 2.5) % 2 == 0 or n < len(text)) else '')
    return _paste(c, _layer(s or ' ', font), x, y, anchor='lm' if not _rtl(text) else 'rm')

def counter(c, t, value, x, y, font, start, dur=0.9, fmt='{:,.0f}', prefix='', suffix=''):
    u = t - start
    if u < 0: return c
    k = ease_out_expo(u / dur); v = value * k
    pop = 1 + 0.12 * math.exp(-max(0, u - dur) * 9) * (u >= dur) * math.cos((u - dur) * 30)
    im = _layer(prefix + fmt.format(v) + suffix, font)
    if pop != 1: im = im.resize((int(im.width * pop), int(im.height * pop)), Image.BICUBIC)
    return _paste(c, im, x, y, cl(u / 0.1))

ANIMATORS = dict(rise=rise, blur_in=blur_in, mask_wipe=mask_wipe, slam=slam, tracking=tracking, typewriter=typewriter)
