# Beat-synced promo editor: composes captured game frames + effects + text, pipes to ffmpeg.
import json, math, random, subprocess, sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FPS = 30
ROOT = os.path.dirname(os.path.abspath(__file__))
FONT = ROOT + '/fonts/Fredoka.ttf'
PLUM = (59, 35, 32)
PAL = ['#E8326B', '#FFD426', '#58C2AE', '#8D4FD6', '#FF8A1C', '#FF6FB0', '#6CC23C', '#4AA8FF']

def hexc(h):
    h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))

_fonts = {}
def font(sz, w=700, wd=100):
    k = (sz, w, wd)
    if k not in _fonts:
        f = ImageFont.truetype(FONT, sz); f.set_variation_by_axes([w, wd]); _fonts[k] = f
    return _fonts[k]

# ---------- sources ----------
_cache = {}
def frame(seq, i):
    d = f'{ROOT}/frames/{seq}'
    n = len([x for x in os.listdir(d) if x.endswith('.jpg')]) if (seq, 'n') not in _cache else _cache[(seq, 'n')]
    _cache[(seq, 'n')] = n
    i = max(0, min(n - 1, int(i)))
    k = (seq, i)
    if k not in _cache:
        if len(_cache) > 120:
            for kk in [x for x in _cache if x[1] != 'n'][:60]: del _cache[kk]
        _cache[k] = Image.open(f'{d}/{i:04d}.jpg').convert('RGB')
    return _cache[k]

_img = {}
def asset(name):
    if name not in _img: _img[name] = Image.open(f'{ROOT}/{name}').convert('RGBA')
    return _img[name]

# ---------- easing ----------
def clamp(x, a=0, b=1): return max(a, min(b, x))
def ease_out_back(x, s=2.2):
    x = clamp(x); x -= 1; return x * x * ((s + 1) * x + s) + 1
def ease_out(x): x = clamp(x); return 1 - (1 - x) ** 3
def lerp(a, b, t): return a + (b - a) * t

# ---------- image ops ----------
def zoom_crop(img, z, fx=.5, fy=.5, W=None, H=None, dx=0, dy=0):
    """crop img by zoom z around focus (fx,fy) and resize to W,H"""
    w, h = img.size; W = W or w; H = H or h
    cw, ch = w / z, h / z
    # keep aspect of target
    if cw / ch > W / H: cw = ch * W / H
    else: ch = cw * H / W
    cx = clamp(fx * w + dx, cw / 2, w - cw / 2); cy = clamp(fy * h + dy, ch / 2, h - ch / 2)
    box = (cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2)
    return img.resize((W, H), Image.BILINEAR, box=box)

def rgb_split(img, amt):
    if amt < 1: return img
    a = np.asarray(img).copy(); s = int(amt)
    a[:, :, 0] = np.roll(a[:, :, 0], s, axis=1); a[:, :, 2] = np.roll(a[:, :, 2], -s, axis=1)
    return Image.fromarray(a)

def whip(img, amt, axis=1):
    if amt < 2: return img
    a = np.asarray(img).astype(np.float32); acc = np.zeros_like(a); n = 7
    for k in range(n):
        acc += np.roll(a, int((k - n // 2) * amt / n * 2), axis=axis)
    return Image.fromarray((acc / n).astype(np.uint8))

def flash(img, alpha, col=(255, 255, 255)):
    if alpha <= 0.01: return img
    return Image.blend(img, Image.new('RGB', img.size, col), clamp(alpha))

def rounded(img, r, border=0, bcol=(255, 255, 255)):
    w, h = img.size
    m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), r, fill=255)
    out = Image.new('RGBA', (w + 2 * border, h + 2 * border), (0, 0, 0, 0))
    if border:
        ImageDraw.Draw(out).rounded_rectangle((0, 0, w + 2 * border - 1, h + 2 * border - 1), r + border, fill=bcol + (255,))
    out.paste(img.convert('RGBA'), (border, border), m)
    return out

def paste_c(dst, src, cx, cy, scale=1.0, rot=0.0, alpha=1.0):
    if scale <= 0.01 or alpha <= 0.01: return
    s = src
    if abs(scale - 1) > 0.01: s = s.resize((max(1, int(s.width * scale)), max(1, int(s.height * scale))), Image.BILINEAR)
    if abs(rot) > 0.1: s = s.rotate(rot, Image.BILINEAR, expand=True)
    if alpha < 0.99:
        s = s.copy(); a = s.getchannel('A').point(lambda v: int(v * alpha)); s.putalpha(a)
    dst.paste(s, (int(cx - s.width / 2), int(cy - s.height / 2)), s)

# ---------- text ----------
_tcache = {}
def text_layer(txt, size, col='#FFFFFF', stroke=PLUM, wd=100, shadow=True, lines_gap=0.92):
    k = (txt, size, str(col), stroke, wd, shadow)
    if k in _tcache: return _tcache[k]
    f = font(size, 700, wd); sw = max(4, int(size * .11))
    lines = txt.split('\n')
    bbs = [f.getbbox(l, stroke_width=sw) for l in lines]
    lw = [b[2] - b[0] for b in bbs]; lh = int(size * lines_gap) + sw
    W = max(lw) + 40; H = lh * len(lines) + sw * 2 + 40
    im = Image.new('RGBA', (W, H + 14), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    cols = col if isinstance(col, list) else [col] * len(lines)
    for i, l in enumerate(lines):
        x = (W - lw[i]) / 2 - bbs[i][0]; y = 20 + i * lh - bbs[i][1] + sw
        if shadow: d.text((x + 3, y + 12), l, font=f, fill=stroke + (255,), stroke_width=sw, stroke_fill=stroke + (255,))
        d.text((x, y), l, font=f, fill=hexc(cols[i]) + (255,), stroke_width=sw, stroke_fill=stroke + (255,))
    _tcache[k] = im
    return im

def pill(txt, size, bg='#E8326B', fg='#FFFFFF', pad=.55):
    k = ('pill', txt, size, bg, fg)
    if k in _tcache: return _tcache[k]
    f = font(size, 700); b = f.getbbox(txt); w = b[2] - b[0]; h = size
    P = int(size * pad); W = w + 2 * P; H = int(h * 1.5)
    im = Image.new('RGBA', (W + 8, H + 14), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((4, 10, W + 4, H + 10), H // 2, fill=PLUM + (255,))
    d.rounded_rectangle((4, 2, W + 4, H + 2), H // 2, fill=hexc(bg) + (255,), outline=PLUM + (255,), width=max(3, size // 14))
    d.text((4 + P - b[0], 2 + (H - h) / 2 - b[1] + h * .02), txt, font=f, fill=hexc(fg) + (255,))
    _tcache[k] = im
    return im

# ---------- particles ----------
def confetti(dst, t, t0, cx, cy, n=60, seed=1, spread=1.0, dur=1.6, scale=1.0):
    dt = t - t0
    if dt < 0 or dt > dur: return
    rnd = random.Random(seed); d = ImageDraw.Draw(dst, 'RGBA')
    for i in range(n):
        a = rnd.uniform(0, 2 * math.pi); v = rnd.uniform(500, 1500) * spread * scale
        x = cx + math.cos(a) * v * dt; y = cy + math.sin(a) * v * dt * .8 + 1400 * scale * dt * dt - 300 * scale * dt
        c = hexc(rnd.choice(PAL)); s = rnd.uniform(10, 22) * scale; al = int(255 * clamp(1.4 - dt / dur * 1.4))
        k = rnd.random(); sp = rnd.uniform(-12, 12) * dt
        if k < .45:
            w2 = s * abs(math.cos(sp * 3 + i)) + 3
            d.rectangle((x - w2, y - s * .45, x + w2, y + s * .45), fill=c + (al,))
        elif k < .75:
            d.ellipse((x - s * .6, y - s * .6, x + s * .6, y + s * .6), fill=c + (al,))
        else:
            star(d, x, y, s * 1.1, c + (al,), sp)

def star(d, x, y, r, col, rot=0):
    pts = []
    for i in range(8):
        a = i * math.pi / 4 + rot; q = r if i % 2 == 0 else r * .38
        pts.append((x + math.cos(a) * q, y + math.sin(a) * q))
    d.polygon(pts, fill=col)

def sparkles(dst, t, cx, cy, w, h, n=14, seed=3, scale=1.0):
    rnd = random.Random(seed); d = ImageDraw.Draw(dst, 'RGBA')
    for i in range(n):
        x = cx + rnd.uniform(-w / 2, w / 2); y = cy + rnd.uniform(-h / 2, h / 2); ph = rnd.uniform(0, 6); sp = rnd.uniform(3, 6)
        k = (math.sin(t * sp + ph) + 1) / 2
        star(d, x, y, (8 + 22 * k) * scale, hexc(rnd.choice(['#FFFFFF', '#FFD426', '#FF6FB0'])) + (int(255 * k),))

def rays(W, H, cx, cy, t, col1='#FFD426', col2='#FF8A1C', n=18):
    im = Image.new('RGB', (W, H), hexc(col2)); d = ImageDraw.Draw(im); R = max(W, H) * 1.5
    for i in range(n):
        a0 = (i / n) * 2 * math.pi + t * .6; a1 = a0 + math.pi / n
        d.polygon([(cx, cy), (cx + math.cos(a0) * R, cy + math.sin(a0) * R), (cx + math.cos(a1) * R, cy + math.sin(a1) * R)], fill=hexc(col1))
    return im
