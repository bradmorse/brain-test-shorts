"""Eureka Levels: one numbered find-it Short a day, each harder than the last, ending on a locked peek at tomorrow's level.
The point is a reason to follow. Same rules as batch 5: puzzle and running timer on frame 0, ~12 s, last 0.5 s is the exact first frame.

  python levels.py stills [n ...]    # stills_levels/
  python levels.py render [n ...]    # out_levels/level-NN.mp4   (add tt for TikTok: logo badge added)

"Harder" is a promise, so it is checked: every level must have more items than the one before it (assert in check()).
"Tomorrow" is a promise too: only schedule levels on consecutive days, in order, and always have the next one designed first (make(n) needs LV[n + 1], and it is what the locked preview shows)."""
import sys, os, math
import numpy as np, cv2
from PIL import Image, ImageDraw
from engine import *
from videos import ts
from videos5 import TEAL, TEAL2, AMBER, MINT, bg, spotlight, ring, timer, T1, find_ev
HERE = os.path.dirname(os.path.abspath(__file__))
TP, TR, D = 9.6, 11.5, 12.0                        # tease starts, loop frame starts, total
S = 2; X0, X1, Y0, Y1 = 125, 895, 460, 1585        # clear of the buttons and the title area
DARK = (9, 38, 37); WH = (250, 248, 240); BLUE = (110, 190, 235); CORAL = (255, 120, 90)

# ---------------------------------------------- cells: f(d, x, y, s, odd, r, c); s = half size in supersampled px
def L(d, pts, col, w): d.line(pts, fill=col, width=max(1, int(w)), joint='curve')
def E_(d, x, y, rx, ry, **k): d.ellipse([x - rx, y - ry, x + rx, y + ry], **k)

def cup(d, x, y, s, odd, r, c):                    # odd: no handle
    if not odd: d.ellipse([x + s * .28, y - s * .42, x + s * .98, y + s * .32], outline=AMBER, width=int(s * .17))
    d.rounded_rectangle([x - s * .72, y - s * .62, x + s * .52, y + s * .7], radius=int(s * .22), fill=AMBER)
    E_(d, x - s * .1, y - s * .58, s * .62, s * .17, fill=(120, 70, 30))

def fish(d, x, y, s, odd, r, c):                   # odd: swims left
    k = -1 if odd else 1; col = CORAL if (r + c) % 2 else AMBER
    d.polygon([(x - k * s * .4, y), (x - k * s * .98, y - s * .5), (x - k * s * .98, y + s * .5)], fill=col); E_(d, x + k * s * .1, y, s * .72, s * .46, fill=col)
    E_(d, x + k * s * .48, y - s * .1, s * .1, s * .1, fill=DARK)

def key(d, x, y, s, odd, r, c):                    # odd: teeth on the other side
    k = -1 if odd else 1
    d.ellipse([x - s * .98, y - s * .42, x - s * .14, y + s * .42], outline=MINT, width=int(s * .2)); d.rectangle([x - s * .2, y - s * .1, x + s * .96, y + s * .1], fill=MINT)
    for q in (.52, .8): d.rectangle([x + s * (q - .07), min(y, y + k * s * .46), x + s * (q + .09), max(y, y + k * s * .46)], fill=MINT)

def eye(d, x, y, s, odd, r, c):                    # odd: looks left
    d.polygon([(x + s * .95 * math.cos(a), y + s * .56 * math.sin(a) * (abs(math.sin(a)) ** .25 if math.sin(a) else 1)) for a in np.linspace(0, 2 * math.pi, 40)], fill=WH)
    k = -1 if odd else 1; E_(d, x + k * s * .34, y, s * .36, s * .36, fill=(40, 130, 180)); E_(d, x + k * s * .34, y, s * .18, s * .18, fill=DARK)

def umbrella(d, x, y, s, odd, r, c):               # odd: handle hooks the other way
    k = -1 if odd else 1; col = BLUE if (r + c) % 2 else CORAL
    d.pieslice([x - s * .9, y - s * .85, x + s * .9, y + s * .85], 180, 360, fill=col)
    for q in (-.6, 0, .6): E_(d, x + q * s, y, s * .3, s * .13, fill=TEAL)
    L(d, [(x, y - s * .1), (x, y + s * .62)], WH, s * .13); a, b = sorted((x, x + k * s * .46)); d.arc([a - s * .06, y + s * .36, b + s * .06, y + s * .9], 0, 180, fill=WH, width=int(s * .14))

def ringgap(d, x, y, s, odd, r, c):                # gaps turn cell by cell; odd: no gap
    a = [0, 90, 180, 270][(r * 3 + c * 5) % 4]
    if odd: d.ellipse([x - s * .8, y - s * .8, x + s * .8, y + s * .8], outline=MINT, width=int(s * .32))
    else: d.arc([x - s * .8, y - s * .8, x + s * .8, y + s * .8], a + 24, a + 336, fill=MINT, width=int(s * .32))

def bulb(d, x, y, s, odd, r, c):                   # odd: no filament
    E_(d, x, y - s * .22, s * .62, s * .62, fill=AMBER); d.rectangle([x - s * .27, y + s * .28, x + s * .27, y + s * .5], fill=AMBER)
    for q in (.58, .76): d.rounded_rectangle([x - s * .27, y + s * q, x + s * .27, y + s * (q + .12)], radius=int(s * .05), fill=MINT)
    if not odd: L(d, [(x - s * .3, y - s * .3), (x - s * .15, y - s * .02), (x, y - s * .3), (x + s * .15, y - s * .02), (x + s * .3, y - s * .3)], DARK, s * .1)

def hourglass(d, x, y, s, odd, r, c):              # odd: sand still at the top
    for q in (-.82, .68): d.rounded_rectangle([x - s * .6, y + s * q, x + s * .6, y + s * (q + .16)], radius=int(s * .06), fill=CORAL)
    d.polygon([(x - s * .48, y - s * .66), (x + s * .48, y - s * .66), (x, y)], fill=MINT); d.polygon([(x - s * .48, y + s * .68), (x + s * .48, y + s * .68), (x, y)], fill=MINT)
    if odd: d.polygon([(x - s * .36, y - s * .5), (x + s * .36, y - s * .5), (x, y)], fill=(214, 140, 20))
    else: d.polygon([(x - s * .44, y + s * .66), (x + s * .44, y + s * .66), (x, y + s * .1)], fill=(214, 140, 20))

# level: (cols, rows, (odd row, odd col), cell, hook, title)
LV = {
 1: (7, 9, (6, 4), cup, 'FIND THE CUP|WITH *NO HANDLE*', 'Find the cup with no handle'),
 2: (8, 10, (2, 5), fish, 'ONE FISH SWIMS|THE *WRONG WAY*', 'Find the fish swimming the wrong way'),
 3: (8, 12, (8, 1), key, 'ONE KEY IS|*UPSIDE DOWN*', 'Find the upside down key'),
 4: (9, 13, (4, 7), eye, 'ONE EYE LOOKS|*THE OTHER WAY*', 'Find the eye looking the other way'),
 5: (10, 14, (10, 3), umbrella, 'ONE HANDLE IS|*BACKWARDS*', 'Find the backwards umbrella handle'),
 6: (11, 15, (3, 2), ringgap, 'FIND THE RING|WITH *NO GAP*', 'Find the ring with no gap'),
 7: (11, 17, (12, 8), bulb, 'ONE BULB IS|*BURNED OUT*', 'Find the burned out bulb'),
 8: (12, 17, (6, 9), hourglass, 'ONE HOURGLASS|IS *STILL FULL*', 'Find the hourglass that is still full'),
}
def check():
    n = [LV[k][0] * LV[k][1] for k in sorted(LV)]; assert all(b > a for a, b in zip(n, n[1:])), n; return n

def board(n):
    cols, rows, odd, cell, *_ = LV[n]; cw = min((X1 - X0) / cols, (Y1 - Y0) / rows); gx = (X0 + X1) / 2 - cols * cw / 2; gy = (Y0 + Y1) / 2 - rows * cw / 2
    im = Image.new('RGB', (W * S, H * S), TEAL); d = ImageDraw.Draw(im); k = 0
    for r in range(rows):
        for c in range(cols): o = (r, c) == odd; k += o; cell(d, (gx + (c + .5) * cw) * S, (gy + (r + .5) * cw) * S, cw * .42 * S, o, r, c)
    assert k == 1
    return np.array(im.resize((W, H), Image.LANCZOS)), (gx + (odd[1] + .5) * cw, gy + (odd[0] + .5) * cw), cw, (gx, gy, cols * cw, rows * cw)

def pill(f, text, cx, cy, size, col, fg, pad=34):
    fnt = font('black', size); w = int(fnt.getlength(text)) + 2 * pad; h = int(size * 1.55); im = Image.fromarray(f); d = ImageDraw.Draw(im)
    d.rounded_rectangle([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], radius=h // 2, fill=col); d.text((cx, cy), text, font=fnt, anchor='mm', fill=fg); f[:] = np.array(im)

def peek(n):
    """tomorrow's board, blurred and locked"""
    b, _, _, (gx, gy, gw, gh) = board(n); q = b[int(gy):int(gy + min(gh, gw * .92)), int(gx):int(gx + gw)]; w, h = 640, 590
    q = cv2.GaussianBlur(cv2.resize(q, (w, h), interpolation=cv2.INTER_AREA), (0, 0), 11); q = (q * .62).astype(np.uint8)
    im = Image.fromarray(q).resize((w * 2, h * 2)); d = ImageDraw.Draw(im); x, y = w, h + 30                        # padlock
    d.arc([x - 100, y - 230, x + 100, y - 10], 180, 360, fill=WH, width=38); d.rectangle([x - 100, y - 122, x - 63, y - 50], fill=WH); d.rectangle([x + 63, y - 122, x + 100, y - 50], fill=WH)
    d.rounded_rectangle([x - 150, y - 70, x + 150, y + 160], radius=34, fill=AMBER); d.ellipse([x - 28, y, x + 28, y + 56], fill=TEAL); d.rectangle([x - 11, y + 36, x + 11, y + 100], fill=TEAL)
    q = np.array(im.resize((w, h), Image.LANCZOS)); m = Image.new('L', (w * 2, h * 2), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, w * 2 - 1, h * 2 - 1], radius=80, fill=255)
    a = np.array(m.resize((w, h), Image.LANCZOS)); e = Image.new('L', (w * 2, h * 2), 0); ImageDraw.Draw(e).rounded_rectangle([5, 5, w * 2 - 6, h * 2 - 6], radius=76, outline=255, width=14)
    e = np.array(e.resize((w, h), Image.LANCZOS))[..., None] / 255; q = (q * (1 - e) + np.array(AMBER) * e).astype(np.uint8); return np.dstack([q, a])

def make(n, plat='yt'):
    check(); _, _, _, _, hook, _ = LV[n]; base, (ox, oy), cw, _ = board(n); base = base.copy(); R = int(cw * .62)
    lit0 = base.copy(); pill(base, f'LEVEL {n}', CX, 128, 46, AMBER, TEAL); lit = spotlight(lit0, [(ox, oy)], R + 4); pill(lit, f'LEVEL {n}', CX, 128, 46, AMBER, TEAL)
    hs = ts(hook, 84, accent=AMBER); found = ts('*THERE IT IS!*', 100, accent=GREEN)
    nx, nh, tm = ts(f'LEVEL *{n + 1}*', 150, accent=AMBER), ts('IS HARDER', 96, fill=WH), ts("IT'S OUT *TOMORROW*", 72, accent=AMBER); pk = peek(n + 1)
    if plat == 'tt':
        a = Image.open(os.path.join(HERE, '..', 'media', 'brand', 'eureka-archive-avatar.png')).convert('RGB').resize((88, 88), Image.LANCZOS); m = np.zeros((88, 88), np.uint8); cv2.circle(m, (44, 44), 42, 255, -1, cv2.LINE_AA); bug = np.dstack([np.array(a), m])
        for f in (base, lit): blit(f, bug, 170, 128)
    dim = (lit * .3 + np.array(TEAL) * .25).astype(np.uint8)
    first = base.copy(); show(first, hs, CX, 285, 0, 0, anim='none'); timer(first, 0.0)
    def draw(t):
        if t >= TR: return first.copy()
        if t < T1: f = base.copy(); show(f, hs, CX, 285, t, 0, anim='none'); timer(f, t); return f
        if t < TP: f = lit.copy(); ring(f, ox, oy, R, t); show(f, found, CX, 300, t, T1); return f
        f = (dim.copy() if t > TP + .15 else (lit * (1 - (t - TP) / .15) + dim * ((t - TP) / .15)).astype(np.uint8))
        show(f, nx, CX, 360, t, TP); show(f, nh, CX, 500, t, TP + .08); show(f, pk, CX, 890, t, TP + .12); show(f, tm, CX, 1270, t, TP + .3)
        if t > TP + .45: pill(f, 'FOLLOW TO KEEP YOUR STREAK', CX, 1385, 44, AMBER, TEAL)
        return f
    ev = [e for e in find_ev() if e[0] <= T1] + [(TP, 'pop', 1.0), (TP + .12, 'ding', .7), (TP + .45, 'pop', .8)]
    return D, draw, mix(D, ev, 52, .10)

def text(n):
    """(title, description) for YouTube; reuse the title for TikTok"""
    t = LV[n][5]; return (f'Level {n}: {t} in 8 seconds #puzzle #braintest',
        f"Level {n} of our daily find-it challenge. {t} before the timer runs out, then comment your time.\n\nA new, harder level comes out every day. Follow The Eureka Archive to keep your streak.")

if __name__ == '__main__':
    mode, a = sys.argv[1], sys.argv[2:]; plat = 'tt' if 'tt' in a else 'yt'; ns = [int(x) for x in a if x.isdigit()] or range(1, 8); print('items per level', check())
    for n in ns:
        dur, draw, audio = make(n, plat); assert np.array_equal(draw(0.0), draw(dur - 1 / FPS)), 'loop frame differs'
        if mode == 'stills':
            os.makedirs('stills_levels', exist_ok=True); cv2.imwrite(f'stills_levels/{n}.jpg', np.hstack([cv2.resize(draw(t), (432, 768), interpolation=cv2.INTER_AREA) for t in (0, 9, 11.2)])[:, :, ::-1], [1, 88])
        else: os.makedirs('out_levels', exist_ok=True); render(f'out_levels/level-{n:02d}{"-tt" if plat == "tt" else ""}.mp4', dur, draw, audio); print('done', n, flush=True)
