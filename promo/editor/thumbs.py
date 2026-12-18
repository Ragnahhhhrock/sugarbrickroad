import sys; sys.argv = ['x', 'wide']
from edit import *
import math
OUT = '/mnt/project-files/promo/thumbnails'; os.makedirs(OUT, exist_ok=True)
lg = asset('frames/logoanim/0040.png')
def bg(W, H, which):
    return asset(f'assets/splash_{which}.png').convert('RGB').resize((W, H) if which == 'w' or H / W > 1.5 else (W, int(W * 1920 / 1080))).crop((0, 0, W, H)).convert('RGBA')
def phone(seq, f, h, z=1.0, fx=.5, fy=.5):
    g = frame(seq, f); g = zoom_crop(g, z, fx, fy)
    w = int(h * 9 / 16); return rounded(g.resize((w, h), Image.BILINEAR), int(h * .04), int(h * .012))
def fit(lay, maxw): return min(1, maxw / lay.width)

# 1. YouTube A: logo left + big text right
W, H = 1920, 1080
im = bg(W, H, 'w')
paste_c(im, rays(W, H, W * .72, H * .5, 0, '#FFE680', '#FFD426').convert('RGBA').resize((W, H)), W / 2, H / 2, 1, 0, .0)
paste_c(im, lg, W * .29, H * .52, H * .98 / lg.height, 0)
t = text_layer('EAT CANDY\nWITH YOUR\nFACE!', 190, ['#FFFFFF', '#FFD426', '#FF6FB0'])
paste_c(im, t, W * .75, H * .45, fit(t, W * .46), -4)
paste_c(im, pill('sugarbrickroad.com', 60, '#E8326B'), W * .75, H * .86, 1, 0)
im.convert('RGB').resize((1280, 720), Image.LANCZOS).save(f'{OUT}/youtube-thumbnail-a-1280x720.jpg', quality=92)

# 2. YouTube B: tilted gameplay phones + text
im = rays(W, H, W * .3, H * .55, .4, '#FF8FC4', '#FF6FB0').convert('RGBA')
paste_c(im, phone('runD', 130, int(H * .95)), W * .16, H * .55, 1, 8)
paste_c(im, phone('runA', 170, int(H * .95)), W * .36, H * .52, 1, -5)
t = text_layer('PLAY WITH\nYOUR FACE!', 200, ['#FFFFFF', '#FFD426'])
paste_c(im, t, W * .73, H * .4, fit(t, W * .5), -4)
paste_c(im, lg, W * .73, H * .8, H * .42 / lg.height, 0)
im.convert('RGB').resize((1280, 720), Image.LANCZOS).save(f'{OUT}/youtube-thumbnail-b-1280x720.jpg', quality=92)

# 3. Portrait cover (Reels / TikTok / Shorts)
W, H = 1080, 1920
im = bg(W, H, 'p')
paste_c(im, lg, W / 2, H * .3, W * .98 / lg.width, 0)
t = text_layer('EAT CANDY\nWITH YOUR FACE!', 150, ['#FFFFFF', '#FFD426'])
paste_c(im, t, W / 2, H * .6, fit(t, W * .95), -3)
paste_c(im, pill('sugarbrickroad.com', 56, '#E8326B'), W / 2, H * .7, 1, 0)
im.convert('RGB').save(f'{OUT}/cover-portrait-1080x1920.jpg', quality=92)

# 4. Square (Instagram grid / Facebook / X)
W, H = 1080, 1080
im = asset('assets/splash_w.png').convert('RGB').resize((1920, 1080)).crop((420, 0, 1500, 1080)).convert('RGBA')
paste_c(im, lg, W / 2, H * .36, W * .86 / lg.width, 0)
t = text_layer('EAT CANDY WITH YOUR FACE!', 120, ['#FFD426'])
paste_c(im, t, W / 2, H * .78, fit(t, W * .95), -3)
paste_c(im, pill('sugarbrickroad.com', 48, '#E8326B'), W / 2, H * .91, 1, 0)
im.convert('RGB').save(f'{OUT}/square-1080x1080.jpg', quality=92)
print('ok')
