# usage: python3 promo.py portrait|wide [preview]
import sys, math, json, subprocess, random
from edit import *

FMT = sys.argv[1]
PREVIEW = len(sys.argv) > 2
W, H = (1080, 1920) if FMT == 'portrait' else (1920, 1080)
TRACK = 'sugar-rush-1' if FMT == 'portrait' else 'sugar-rush-2'
beats = json.load(open(ROOT + '/site/music/beats.json'))[TRACK]['beats']
B0 = 16                                   # music starts on this beat
BEAT = (beats[B0 + 64] - beats[B0]) / 64  # average beat length
A0 = beats[B0] - 0.02                     # audio offset in the track

def bt(b): return b * BEAT                # beat -> seconds in the video

# ---------- video segments (beats) ----------
# clip: (seq, frame, speed, zoom0, zoom1, fx, fy)
def C(seq, f, sp=1.0, z0=1.0, z1=1.12, fx=.5, fy=.5): return dict(kind='clip', seq=seq, f=f, sp=sp, z0=z0, z1=z1, fx=fx, fy=fy)
SEGS = []
def add(beats_len, **kw): SEGS.append(dict(len=beats_len, **kw))

# 0-4 hook: one-beat stutter cuts on chomps
add(1, **C('runA', 26, 1.2, 1.35, 1.5, .5, .72), wl='phone')
add(1, **C('runA', 95, 1.2, 1.3, 1.45, .5, .7), wl='phone')
add(1, **C('runA', 172, 1.2, 1.3, 1.45, .5, .7), wl='phone')
add(1, **C('runA', 255, 1.2, 1.25, 1.4, .5, .55), wl='phone')
# 4-10 logo: tongue unfurls
add(6, kind='logo')
# 8-12 turn your head
add(2, **C('runA', 178, 1.3, 1.0, 1.15, .5, .6), wl='phone')
add(2, **C('runB', 80, 1.3, 1.0, 1.15, .5, .6), wl='phone')
# 12-16 open wide
add(2, **C('runA', 30, 1.0, 1.25, 1.45, .5, .78), wl='phone')
add(2, **C('runA', 105, 1.2, 1.2, 1.4, .5, .78), wl='phone')
# 16-20 combos, 1-beat cuts
add(1, **C('runA', 150, 1.5, 1.15, 1.3, .5, .55), wl='phone')
add(1, **C('runA', 118, 1.5, 1.15, 1.3, .5, .55), wl='phone')
add(1, **C('runB', 30, 1.5, 1.15, 1.3, .5, .55), wl='phone')
add(1, **C('runA', 330, 1.5, 1.15, 1.3, .5, .55), wl='phone')
# 20-24 sugar rush
add(2, **C('runA', 160, 1.6, 1.0, 1.2, .5, .5), wl='phone', rush=True)
add(2, **C('runA', 205, 1.6, 1.1, 1.3, .5, .5), wl='phone', rush=True)
# 24-32 bosses
add(2, **C('runA', 240, 1.0, 1.3, 1.1, .5, .3), wl='phone', shake=True)
add(2, **C('runA', 262, 1.3, 1.0, 1.15, .5, .5), wl='phone')
add(2, **C('runD', 118, 1.0, 1.3, 1.1, .5, .3), wl='phone', shake=True)
add(2, **C('runD', 140, 1.3, 1.0, 1.15, .5, .5), wl='phone')
# 32-40 twelve worlds, 1-beat cuts
for s, f in [('runA', 85), ('runA', 150), ('runA', 330), ('runA', 430), ('runB', 95), ('runC', 100), ('runC', 200), ('runC', 300)]:
    add(1, **C(s, f, 1.4, 1.05, 1.2, .5, .45), wl='triple')
# 40-44 daily challenge (home screen)
add(4, **C('home', 20, 1.0, 1.0, 1.3, .5, .78), wl='phone')
# 44-48 game over -> share button
add(4, **C('over', 140, .3, 1.0, 1.12, .5, .6), wl='phone', share=True)
# 48-52 share card
add(4, kind='card')
# 52-56 dare your friends: fast gameplay again
add(1, **C('runC', 210, 1.5, 1.1, 1.25), wl='phone')
add(1, **C('runD', 220, 1.5, 1.1, 1.25), wl='phone')
add(1, **C('runC', 310, 1.5, 1.1, 1.25), wl='phone')
add(1, **C('runD', 300, 1.5, 1.1, 1.25), wl='phone')
# 56-68 end card
add(12, kind='end')

SHIFT = 2  # poster frame first
SEGS.insert(0, dict(len=SHIFT, kind='poster'))
t = 0
for s in SEGS: s['b0'] = t; t += s['len']
TOTAL_B = t
DUR = bt(TOTAL_B) + 0.6

# ---------- text track: (beat_in, beat_out, text, colour(s), size, y, rot) ----------
P = FMT == 'portrait'
TX = [
    (0, 4, 'YOUR FACE IS\nTHE CONTROLLER!', ['#FFFFFF', '#FFD426'], 150, .17 if P else .42, -4),
    (8, 12, 'TURN YOUR\nHEAD', ['#FFFFFF', '#58C2AE'], 160, .15 if P else .4, -3),
    (12, 16, 'OPEN\nWIDE!', ['#FFFFFF', '#FF6FB0'], 190, .15 if P else .4, 4),
    (16, 20, 'COMBOS!', '#FFD426', 190, .14 if P else .4, -5),
    (20, 24, 'SUGAR\nRUSH!', ['#FF6FB0', '#FFD426'], 200, .16 if P else .42, 5),
    (24, 32, 'MEGA\nBOSSES!', ['#FFFFFF', '#E8326B'], 190, .48 if P else .42, -4),
    (32, 40, '12 CANDY\nWORLDS', ['#FFFFFF', '#FFD426'], 170, .5 if P else .5, -3),
    (40, 44, 'DAILY\nCHALLENGE', ['#FFFFFF', '#FF8A1C'], 160, .15 if P else .4, 3),
    (44, 46, 'LOST ALL\nYOUR TEETH?', ['#FFFFFF', '#FFFFFF'], 140, .12 if P else .4, -3),
    (46, 48, 'SHARE YOUR\nSCORE!', ['#FFFFFF', '#8D4FD6'], 160, .12 if P else .4, 3),
    (52, 56, 'DARE YOUR\nFRIENDS\nTO BEAT IT', ['#FFFFFF', '#FFD426', '#FF6FB0'], 150, .5, -4),
]
SUB = [  # small pills under the big text
    (1, 4, 'just use your camera', '#8D4FD6', .33 if P else .66),
    (7.4, 8, 'FREE · NO DOWNLOAD', '#8D4FD6', .86 if P else .9),
    (9, 12, 'to pick a conveyor', '#58C2AE', .32 if P else .62),
    (13, 16, 'to chomp the bricks', '#E8326B', .33 if P else .62),
    (17, 20, 'chain chomps for big points', '#FF8A1C', .26 if P else .58),
    (26, 32, 'every 4 levels', '#E8326B', .6 if P else .64),
    (41, 44, 'same bricks for everyone', '#FF8A1C', .32 if P else .62),
]
BURSTS = [7.3, 7.35, 16, 20, 24, 32, 48, 56, 60, 64]
EXT = 2  # logo segment grew by 2 beats
def sh(x): return x + SHIFT + (EXT if x >= 8 else 0)
TX = [(sh(a), sh(b)) + tuple(r) for (a, b, *r) in TX]
TX = [tuple(x) for x in TX]
SUB = [(sh(a), sh(b) if b != 8 else b + SHIFT + EXT) + tuple(r) for (a, b, *r) in SUB]
BURSTS = [sh(x) for x in BURSTS]

def seg_at(b):
    for s in SEGS:
        if s['b0'] <= b < s['b0'] + s['len']: return s
    return SEGS[-1]

# ---------- segment renderers (portrait game image 1080x1920) ----------
def game_img(s, tl, w=1080, h=1920):
    p = tl / bt(s['len'])
    z = lerp(s['z0'], s['z1'], ease_out(p))
    idx = s['f'] + tl * FPS * s['sp']
    im = frame(s['seq'], idx)
    dx = dy = 0
    if s.get('shake'):
        k = math.exp(-tl * 4) * 22; dx = math.sin(tl * 61) * k; dy = math.cos(tl * 47) * k
    return zoom_crop(im, z, s['fx'], s['fy'], w, h, dx, dy)

def share_ring(g, s, tl, t):
    p = tl / bt(s['len']); z = lerp(s['z0'], s['z1'], ease_out(p))
    sx = g.width / 1080
    ch = 1920 / z; cy = clamp(s['fy'] * 1920, ch / 2, 1920 - ch / 2)
    px = 540 * sx; py = (1130 - (cy - ch / 2)) * z * sx
    rw, rh = 400 * z * sx, 62 * z * sx
    k = 1 + .06 * math.sin(t * 14)
    rgba = g.convert('RGBA'); d = ImageDraw.Draw(rgba)
    d.rounded_rectangle((px - rw * k - 8 * sx, py - rh * k - 8 * sx, px + rw * k + 8 * sx, py + rh * k + 8 * sx), int(rh), outline=PLUM + (255,), width=int(28 * sx))
    d.rounded_rectangle((px - rw * k, py - rh * k, px + rw * k, py + rh * k), int(rh), outline=(255, 212, 38, 255), width=int(16 * sx))
    return rgba.convert('RGB')

def bg_splash():
    return asset('assets/splash_p.png' if P else 'assets/splash_w.png').convert('RGB').resize((W, H))

def logo_anim(tl):
    return asset(f'frames/logoanim/{int(tl * FPS) % 144:04d}.png')

def poster_scene(tl, W=W, H=H, P=P, gameplay=None):
    img = zoom_crop(asset('assets/splash_p.png' if P else 'assets/splash_w.png').convert('RGB').resize((W, H)), 1.06)
    rgba = img.convert('RGBA')
    lg = logo_anim(tl)
    if P:
        paste_c(rgba, lg, W / 2, H * .3, W * .98 / lg.width * (1 + .02 * PUNCH[0]), 0)
        lay = text_layer('EAT CANDY\nWITH YOUR FACE!', 150, ['#FFFFFF', '#FFD426'])
        paste_c(rgba, lay, W / 2, H * .6, min(1, W * .95 / lay.width) * (1 + .03 * PUNCH[0]), -3)
    else:
        paste_c(rgba, lg, W * .27, H * .5, H * .8 / lg.height * (1 + .02 * PUNCH[0]), 0)
        lay = text_layer('EAT CANDY\nWITH YOUR\nFACE!', 150, ['#FFFFFF', '#FFD426', '#FF6FB0'])
        paste_c(rgba, lay, W * .74, H * .52, min(1, W * .44 / lay.width) * (1 + .03 * PUNCH[0]), -3)
    return rgba

def logo_scene(tl, end=False):
    bgz = 1.08 + 0.04 * math.sin(tl * 2)
    img = zoom_crop(bg_splash(), bgz)
    lg = asset(f'frames/unfurl/{min(299, int(tl * FPS)):04d}.png')
    base = (W * .92 / lg.width) if P else (H * .78 / lg.height)
    if end: base *= .86 if P else .8
    sc = base * (1 + .025 * punch(tl))
    rot = 0
    cy = H * (.36 if P else .44) if end else H * (.42 if P else .46)
    cx = W / 2 if P or not end else W * .27
    rgba = img.convert('RGBA')
    paste_c(rgba, lg, cx, cy, sc, rot)
    return rgba.convert('RGB')

def card_scene(tl):
    img = rays(W, H, W / 2, H * .48, tl, '#FF8FC4', '#FF6FB0')
    rgba = img.convert('RGBA')
    sparkles(rgba, tl, W / 2, H / 2, W, H, 24, 9, 1.4)
    card = asset('frames/sharecard_story.png' if P else 'frames/sharecard.png')
    target = (H * .5 / card.height) if P else (H * .74 / card.height)
    k = ease_out_back(tl / .5, 1.8)
    sc = target * (.2 + .8 * k)
    rot = lerp(-25, -4, ease_out(tl / .5)) + math.sin(tl * 4) * 1.2
    cx = W / 2 if P else W * .34
    cy = lerp(H * 1.3, H * (.38 if P else .53), ease_out(tl / .45))
    sh = Image.new('RGBA', (int(card.width * sc), int(card.height * sc)), (59, 35, 32, 110))
    paste_c(rgba, rounded(sh.convert('RGB'), 40).convert('RGBA') if False else sh, cx + 18, cy + 26, 1, rot)
    paste_c(rgba, rounded(card.convert('RGB').resize((int(card.width * sc), int(card.height * sc))), int(40 * sc / target * .5), 10), cx, cy, 1, rot)
    labels = [('IG STORY', '#E8326B'), ('WHATSAPP', '#25B04B'), ('FACEBOOK', '#1877F2')]
    for i, (l, c) in enumerate(labels):
        ti = tl - bt(1 + i * .9)
        if ti < 0: continue
        pl = pill(l, 64 if P else 62, c)
        if P: x, y = W / 2, H * (.78 + i * .062)
        else: x, y = W * .76, H * (.5 + i * .15)
        paste_c(rgba, pl, x, y, ease_out_back(ti / .3, 3), (i - 1) * 3)
    if not P:
        paste_c(rgba, text_layer('SHARE YOUR\nTOOTHLESS!\nCARD', 110, ['#FFFFFF', '#FFD426', '#FFFFFF']), W * .76, H * .22, ease_out_back(tl / .3) * .7, 3)
    else:
        paste_c(rgba, text_layer('SHARE YOUR\nTOOTHLESS! CARD', 104, ['#FFFFFF', '#FFD426']), W / 2, H * .085, ease_out_back(tl / .3), -3)
    return rgba.convert('RGB')

def end_scene(tl):
    img = logo_scene(tl, end=True).convert('RGBA')
    items = [(bt(1), 'PLAY FREE!', 'text'), (bt(3.5), 'no download · just your camera', 'small')]
    for t0, txt, kind in items:
        ti = tl - t0
        if ti < 0: continue
        k = ease_out_back(ti / .35, 2.6)
        if P: x = W / 2; y = {'text': H * .66, 'pill': H * .77, 'small': H * .845}[kind]
        else: x = W * .75; y = {'text': H * .33, 'pill': H * .55, 'small': H * .7}[kind]
        if kind == 'text': paste_c(img, text_layer(txt, 170 if P else 150, ['#FFD426']), x, y, k * (1 + .04 * punch(tl)), -3)
        elif kind == 'pill': paste_c(img, pill(txt, 78 if P else 62, '#E8326B'), x, y, k, 0)
        else: paste_c(img, pill(txt, 44 if P else 38, '#FFFFFF', '#3B2320'), x, y, k, 0)
    return img.convert('RGB')

def punch(tl_or_none=None):
    return PUNCH[0]
PUNCH = [0.0]

# ---------- wide layouts ----------
_blurbg = {}
def phone_layout(g, b, tl, s, side='left'):
    # blurred, zoomed copy of the gameplay as background + crisp phone-sized frame
    bg = g.resize((W // 8, int(W // 8 * g.height / g.width)), Image.BILINEAR)
    bg = bg.crop((0, (bg.height - H // 8) // 2, W // 8, (bg.height - H // 8) // 2 + H // 8)).filter(ImageFilter.GaussianBlur(3)).resize((W, H), Image.BILINEAR)
    bg = Image.blend(bg, Image.new('RGB', (W, H), (255, 111, 176)), .25).convert('RGBA')
    ph_h = int(H * .92); ph_w = int(ph_h * 9 / 16)
    ph = rounded(g.resize((ph_w, ph_h), Image.BILINEAR), 36, 10)
    cx = W * (.3 if side == 'left' else .7)
    paste_c(bg, ph, cx, H / 2 + 6, 1, math.sin(b * math.pi / 2) * 1.2)
    return bg.convert('RGB')

def triple_layout(s, tl):
    bg = Image.new('RGB', (W, H), (255, 111, 176)).convert('RGBA')
    ph_h = int(H * .86); ph_w = int(ph_h * 9 / 16)
    # neighbours: previous/next world clips
    i = SEGS.index(s); group = [x for x in SEGS if x.get('wl') == 'triple']
    gi = group.index(s)
    for k, off in enumerate((-1, 0, 1)):
        ss = group[(gi + off) % len(group)]
        g = game_img(ss, tl + (0 if off == 0 else .3), ph_w, ph_h)
        sc = 1.0 if off == 0 else .86
        paste_c(bg, rounded(g, 28, 8), W / 2 + off * W * .33, H / 2, sc, off * -3)
    return bg.convert('RGB')

# ---------- render ----------
def render(i):
    t = i / FPS
    b = t / BEAT
    s = seg_at(b)
    tl = t - bt(s['b0'])
    bph = b - math.floor(b)
    PUNCH[0] = math.exp(-bph * 6) if b < TOTAL_B else 0
    kind = s['kind']
    if kind == 'clip':
        g = None if (not P and s.get('wl') == 'triple') else game_img(s, tl)
        if s.get('share') and b >= sh(46): g = share_ring(g, s, tl, t)
        if P:
            img = g
        else:
            if s.get('wl') == 'triple': img = triple_layout(s, tl)
            else:
                img = phone_layout(g, b, tl, s, 'right' if int(s['b0']) % 8 >= 4 else 'left')
        if s.get('rush'):
            hue = Image.new('RGB', img.size, hexc(PAL[int(b * 2) % len(PAL)])); img = Image.blend(img, hue, .18)
    elif kind == 'poster': img = poster_scene(tl).convert('RGB')
    elif kind == 'logo': img = logo_scene(tl)
    elif kind == 'card': img = card_scene(tl)
    else: img = end_scene(tl)
    # beat punch zoom
    pz = 1 + .045 * PUNCH[0] if kind == 'clip' else 1
    if pz > 1.002: img = zoom_crop(img, pz)
    # cut effects
    cut_t = tl
    seg_i = SEGS.index(s)
    if cut_t < .12 and seg_i > 0:
        img = whip(img, (1 - cut_t / .12) * 60, axis=1 if seg_i % 2 else 0)
    if cut_t < .1 and seg_i % 3 == 1:
        img = rgb_split(img, (1 - cut_t / .1) * 22)
    img = flash(img, .55 * (1 - cut_t / .12) if seg_i > 0 and s['b0'] in [sh(x) for x in (0, 4, 8, 12, 16, 20, 24, 32, 40, 44, 48, 52, 56)] else 0)
    # share button highlight
    rgba = img.convert('RGBA')
    # text
    for (b0, b1, txt, col, sz, y, rot) in TX:
        if b0 <= b < b1:
            ti = (b - b0) * BEAT
            out = clamp((b1 - b) * BEAT / .12)
            k = ease_out_back(ti / .28, 2.8) * (1 + .05 * PUNCH[0]) * (.6 + .4 * out)
            szs = sz
            lay = text_layer(txt, szs, col)
            fit = min(1, (W * (.94 if P or s.get('wl') != 'phone' else .44)) / lay.width)
            k *= fit
            if P: x = W / 2
            else:
                x = W * (.73 if int(s.get('b0', 0)) % 8 < 4 or s.get('wl') != 'phone' else .27) if s.get('wl') == 'phone' else W / 2
            yy = H * y
            if s.get('wl') == 'triple' and not P: yy = H * .5
            paste_c(rgba, lay, x, yy, k, rot + math.sin(t * 5) * 1.5, out)
    for (b0, b1, txt, col, y) in SUB:
        if b0 <= b < b1:
            ti = (b - b0) * BEAT
            pl = pill(txt, 58 if P else 54, col)
            if P: x = W / 2
            else: x = W * (.73 if int(s.get('b0', 0)) % 8 < 4 else .27) if s.get('wl') == 'phone' else W / 2
            paste_c(rgba, pl, x, H * y, ease_out_back(ti / .3, 3), 0)
    for k, bb in enumerate(BURSTS):
        tb = bt(bb)
        if tb <= t < tb + 1.8:
            confetti(rgba, t, tb, W * (.5 if k % 2 == 0 else (.25 if k % 4 == 1 else .75)), H * .45, 90 if P else 70, seed=k * 7 + 1, scale=1.0 if P else .8)
    # url pill, always on screen
    if s['kind'] == 'end':
        k = 1 + .25 * ease_out(tl / .4)
        ux, uy = (W / 2, H * .77) if P else (W * .75, H * .55)
        paste_c(rgba, pill('sugarbrickroad.com', 56 if P else 46, '#E8326B'), ux, uy, k * (1 + .03 * PUNCH[0]), 0)
    else:
        ux, uy = (W / 2, H * .70) if P else (W / 2, H * .075)
        paste_c(rgba, pill('sugarbrickroad.com', 56 if P else 52, '#E8326B'), ux, uy, 1 + .03 * PUNCH[0], 0)
    # fade in/out
    img = rgba.convert('RGB')
    if t > DUR - .4: img = flash(img, (t - (DUR - .4)) / .4, (255, 255, 255))
    return img

if __name__ == '__main__':
    if PREVIEW:
        # contact sheet of one frame per beat
        ims = [render(int(bt(b + .5) * FPS)).resize((W // 5, H // 5)) for b in range(0, TOTAL_B, 2)]
        cols = 8 if P else 6; rows = math.ceil(len(ims) / cols)
        sheet = Image.new('RGB', (cols * W // 5, rows * H // 5), 'white')
        for j, im in enumerate(ims): sheet.paste(im, ((j % cols) * W // 5, (j // cols) * H // 5))
        sheet.save(f'/tmp/peek/sheet_{FMT}.jpg', quality=80); print('sheet'); sys.exit()
    N = int(DUR * FPS)
    out = f'{ROOT}/out/promo_{FMT}.mp4'
    music = f'{ROOT}/site/music/{TRACK}.m4a'
    cmd = ['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
           '-ss', f'{A0:.3f}', '-i', music,
           '-filter_complex', f'[1:a]atrim=0:{DUR:.3f},asetpts=N/SR/TB,loudnorm=I=-14:TP=-1.5:LRA=11,afade=t=in:d=0.05,afade=t=out:st={DUR - 1.2:.3f}:d=1.2[a]',
           '-map', '0:v', '-map', '[a]', '-c:v', 'libx264', '-preset', 'slow', '-crf', '25', '-maxrate', '2.2M', '-bufsize', '4.4M', '-pix_fmt', 'yuv420p', '-profile:v', 'high',
           '-c:a', 'aac', '-b:a', '128k', '-ar', '48000', '-movflags', '+faststart', '-shortest', out]
    pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(N):
        pr.stdin.write(render(i).tobytes())
        if i % 60 == 0: print(i, '/', N, flush=True)
    pr.stdin.close(); pr.wait(); print('done', out)
