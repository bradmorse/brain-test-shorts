import sys, os
import numpy as np, cv2
from PIL import Image, ImageDraw
from engine import *

TT_EXTRA = 2.5  # TikTok cuts end on a share/save card

def ts(text, size=80, **k):
    return text_sprite(text, size, **k)

# ---------------------------------------------------------------- 1 stare test
def make_stare(plat):
    D = 29.5
    w = h = 900; S = 2
    im = Image.new('RGB', (w * S, h * S), (45, 150, 60)); d = ImageDraw.Draw(im)
    hz = int(h * S * 0.62)
    for y in range(hz):
        k = y / hz
        d.line([(0, y), (w * S, y)], fill=tuple(int(a + (b - a) * k) for a, b in zip((25, 95, 230), (120, 190, 255))))
    W2, H2 = w * S, h * S
    d.ellipse([0.62 * W2, 0.10 * H2, 0.86 * W2, 0.34 * H2], fill=(255, 215, 0))
    for (x0, y0, x1, y1) in [(0.06, 0.12, 0.30, 0.20), (0.18, 0.08, 0.40, 0.18), (0.40, 0.24, 0.58, 0.31)]:
        d.ellipse([x0 * W2, y0 * H2, x1 * W2, y1 * H2], fill=(250, 250, 255))
    d.ellipse([-0.3 * W2, 0.52 * H2, 0.9 * W2, 1.35 * H2], fill=(60, 180, 70))
    d.ellipse([0.30 * W2, 0.60 * H2, 1.45 * W2, 1.5 * H2], fill=(25, 120, 50))
    d.rectangle([0.14 * W2, 0.50 * H2, 0.40 * W2, 0.70 * H2], fill=(220, 30, 30))
    d.polygon([(0.11 * W2, 0.505 * H2), (0.27 * W2, 0.37 * H2), (0.43 * W2, 0.505 * H2)], fill=(95, 45, 25))
    d.rectangle([0.24 * W2, 0.59 * H2, 0.30 * W2, 0.70 * H2], fill=(250, 240, 215))
    for fx in (0.62, 0.70, 0.78, 0.86):
        d.ellipse([fx * W2, 0.80 * H2, (fx + 0.04) * W2, 0.84 * H2], fill=(240, 40, 160))
    img = np.array(im.resize((w, h), Image.LANCZOS)).astype(np.float32)
    inv = 255 - img
    lum = img @ np.array([0.299, 0.587, 0.114], np.float32)
    lum = np.clip((lum - lum.mean()) * 1.15 + 128, 0, 255)
    gray = np.repeat(lum[..., None], 3, 2)
    m = Image.new('L', (w * 3, h * 3), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, w * 3 - 1, h * 3 - 1], 120, fill=255)
    mask = np.array(m.resize((w, h), Image.LANCZOS)).astype(np.float32)[..., None] / 255
    X, Y = CX - w // 2, 490
    def base(pic):
        f = np.zeros((H, W, 3), np.uint8)
        f[Y:Y + h, X:X + w] = (pic * mask).astype(np.uint8)
        c = (int((X + w / 2) * 16), int((Y + h / 2) * 16))
        cv2.circle(f, c, 15 * 16, (255, 255, 255), -1, cv2.LINE_AA, 4)
        cv2.circle(f, c, 10 * 16, (0, 0, 0), -1, cv2.LINE_AA, 4)
        return f
    B_inv, B_gray = base(inv), base(gray)
    hook = ts('STARE AT THE *DOT*|FOR 20 SECONDS', 76)
    keep = ts('KEEP STARING|AT THE DOT...', 76)
    ask = ts('DID YOU SEE|*COLOR*?', 92)
    def draw(t):
        if t < 20:
            f = B_inv.copy()
            show(f, hook, CX, 300, t, 0, anim='none')
            show(f, ts(str(20 - int(t)), 64, fill=YELLOW), CX, 448, t, 0, anim='none')
        else:
            f = B_gray.copy()
            show(f, keep, CX, 330, t, 20, 25.5, anim='none')
            show(f, ask, CX, 330, t, 25.5)
        if plat == 'tt':
            end_card(f, t, D, 'SEND THIS TO A FRIEND & MAKE THEM TRY IT')
        return f
    ev = [(float(s), 'tick' if s % 2 == 0 else 'tock', 0.8 if s < 15 else 1.2) for s in range(1, 20)]
    ev += [(20.0, 'shimmer', 1.0), (25.5, 'pop', 1.0)]
    dur = D + (TT_EXTRA if plat == 'tt' else 0)
    if plat == 'tt':
        ev += [(D + 0.12, 'pop', 1.0)]
    return dur, draw, mix(dur, ev, 55, 0.10)

# ---------------------------------------------------------------- 2 black dots
FADE = np.linspace(0, 1, 45, dtype=np.float32)[:, None, None]
def top_band(f, y0=395):
    f[:y0] = 0
    f[y0:y0 + 45] = (f[y0:y0 + 45] * FADE).astype(np.uint8)

def make_dots(plat):
    D = 14.5
    hook = ts('HOW MANY *BLACK DOTS*|CAN YOU SEE?', 80)
    ans = ts('THE ANSWER IS...', 84)
    zero = ts('*ZERO.*', 150)
    white = ts('EVERY DOT|IS *WHITE*', 88)
    brain = ts('YOUR BRAIN|MADE THEM UP', 88)
    def grid(f, s, cx=540, cy=930):
        sp = 100 * s; lw = max(1, int(round(12 * s))); r = 11 * s
        xs = [cx + k * sp for k in range(int(-cx / sp) - 1, int((W - cx) / sp) + 2)]
        ys = [cy + k * sp for k in range(int(-cy / sp) - 1, int((H - cy) / sp) + 2)]
        for x in xs:
            cv2.rectangle(f, (int(x - lw / 2), 0), (int(x + lw / 2), H), (112, 112, 112), -1)
        for y in ys:
            cv2.rectangle(f, (0, int(y - lw / 2)), (W, int(y + lw / 2)), (112, 112, 112), -1)
        for x in xs:
            for y in ys:
                cv2.circle(f, (int(x * 16), int(y * 16)), int(r * 16), (255, 255, 255), -1, cv2.LINE_AA, 4)
    def draw(t):
        f = np.zeros((H, W, 3), np.uint8)
        if t < 8.2: s = 1
        elif t < 11.6: s = 1 + 2.6 * ease_io((t - 8.2) / 2.0)
        else: s = 1 + 2.6 * (1 - ease_io((t - 11.6) / 1.4))
        grid(f, s)
        top_band(f)
        show(f, hook, CX, 300, t, 0, 6.5, anim='none')
        show(f, ans, CX, 300, t, 6.5, 7.7)
        show(f, zero, CX, 300, t, 7.7, 9.0, anim='slam')
        show(f, white, CX, 300, t, 9.0, 11.4)
        show(f, brain, CX, 300, t, 11.4, 13.3)
        show(f, hook, CX, 300, t, 13.3, anim='none')
        if plat == 'tt':
            end_card(f, t, D, 'SEND THIS TO SOMEONE & ASK HOW MANY THEY SEE')
        return f
    ev = [(float(s), 'tock', 0.6) for s in range(1, 7)]
    ev += [(6.5, 'pop', 0.8), (6.6, 'riser', 1.0), (7.7, 'boom', 1.0), (8.2, 'whoosh', 0.8), (9.0, 'pop', 1.0),
           (11.4, 'pop', 1.0), (11.6, 'whoosh', 0.7)]
    dur = D + (TT_EXTRA if plat == 'tt' else 0)
    if plat == 'tt':
        ev += [(D + 0.12, 'pop', 1.0)]
    return dur, draw, mix(dur, ev, 49, 0.10)

# ---------------------------------------------------------------- 3 find the letter
def make_find(plat):
    D = 15.0
    cols, rows, cw, rh, gx, gy = 11, 16, 70, 58, 125, 456
    odd = (11, 3)
    bg = np.zeros((H, W, 3), np.uint8); bg[:] = (14, 18, 32)
    im = Image.fromarray(bg); d = ImageDraw.Draw(im); fnt = font('black', 46)
    for r in range(rows):
        for c in range(cols):
            ch = 'N' if (r, c) == odd else 'M'
            d.text((gx + cw / 2 + c * cw, gy + rh / 2 + r * rh), ch, font=fnt, anchor='mm', fill=(236, 236, 242))
    base = np.array(im)
    ox, oy = gx + cw / 2 + odd[1] * cw, gy + rh / 2 + odd[0] * rh
    m = np.full((H, W), 0.25, np.float32)
    cv2.circle(m, (int(ox), int(oy)), 50, 1.0, -1, cv2.LINE_AA)
    m = cv2.GaussianBlur(m, (0, 0), 6)[..., None]
    lit = (base * m).astype(np.uint8)
    hook = ts('FIND THE *N*', 104)
    sub = ts('IN 10 SECONDS', 50, fname='black', fill=(205, 210, 222))
    there = ts('*THERE IT IS!*', 100, accent=GREEN)
    fast = ts('HOW FAST DID|YOU FIND IT?', 84)
    T0, T1 = 0.3, 10.3
    def draw(t):
        if t < T1:
            f = base.copy()
            show(f, hook, CX, 262, t, 0, anim='none')
            show(f, sub, CX, 362, t, 0, anim='none')
            rem = 1 - clip01((t - T0) / (T1 - T0))
            cv2.rectangle(f, (gx, 418), (gx + cols * cw, 432), (48, 54, 78), -1)
            col = RED if rem * 10 < 3 else YELLOW
            cv2.rectangle(f, (gx, 418), (gx + int(cols * cw * rem), 432), col, -1)
        else:
            f = lit.copy()
            rr = 50 + 7 * abs(np.sin((t - T1) * 5))
            cv2.circle(f, (int(ox * 16), int(oy * 16)), int(rr * 16), GREEN, 7, cv2.LINE_AA, 4)
            show(f, there, CX, 300, t, T1, 12.4)
            show(f, fast, CX, 300, t, 12.4)
        if plat == 'tt':
            end_card(f, t, D, 'SAVE THIS & TEST YOUR FRIENDS')
        return f
    ev = [(T0 + s, 'tick' if s % 2 == 0 else 'tock', 0.8) for s in range(0, 7)]
    ev += [(T0 + 7 + k * 0.5, 'tick', 1.1) for k in range(6)]
    ev += [(T1, 'ding', 1.0), (T1, 'pop', 0.8), (12.4, 'pop', 1.0)]
    dur = D + (TT_EXTRA if plat == 'tt' else 0)
    if plat == 'tt':
        ev += [(D + 0.12, 'pop', 1.0)]
    return dur, draw, mix(dur, ev, 52, 0.10)

# ---------------------------------------------------------------- 4 cafe wall
def make_lines(plat):
    D = 14.2
    tile, mort, rows, y0 = 66, 4, 14, 440
    bg = np.zeros((H, W, 3), np.uint8); bg[:] = (22, 22, 26)
    step = tile + mort
    for r in range(rows + 1):
        yy = y0 + r * step
        cv2.rectangle(bg, (0, yy), (W, yy + mort - 1), (128, 128, 128), -1)
    for r in range(rows):
        top = y0 + r * step + mort
        shift = [0, 22, 44, 22][r % 4]
        for i, x in enumerate(range(-2 * tile + shift, W + tile, tile)):
            col = (8, 8, 8) if i % 2 == 0 else (248, 248, 248)
            cv2.rectangle(bg, (x, top), (x + tile - 1, top + tile - 1), col, -1)
    line_y = [y0 + r * step + mort / 2 - 0.5 for r in range(rows + 1)]
    hook = ts('ARE THESE LINES|*STRAIGHT*?', 84)
    watch = ts('WATCH THIS...', 84)
    yes = ts("THEY'RE *PERFECTLY*|STRAIGHT", 84)
    brain = ts('...BUT YOUR BRAIN|DISAGREES', 84)
    def draw(t):
        f = bg.copy()
        a = clip01((t - 6.4) / 0.1) * (1 - clip01((t - 10.4) / 0.4))
        if a > 0:
            g = f.copy(); xe = int(W * ease_io((t - 6.4) / 0.9))
            for y in line_y:
                cv2.line(g, (0, int(y * 16)), (xe * 16, int(y * 16)), (255, 40, 40), 5, cv2.LINE_AA, 4)
            f = cv2.addWeighted(g, a, f, 1 - a, 0)
        show(f, hook, CX, 300, t, 0, 6.0, anim='none')
        show(f, watch, CX, 300, t, 6.0, 7.5)
        show(f, yes, CX, 300, t, 7.5, 10.6)
        show(f, brain, CX, 300, t, 10.6, 13.0)
        show(f, hook, CX, 300, t, 13.0, anim='none')
        if plat == 'tt':
            end_card(f, t, D, 'SEND THIS TO SOMEONE WHO SAID TILTED')
        return f
    ev = [(float(s), 'tock', 0.6) for s in range(1, 6)]
    ev += [(6.0, 'pop', 0.9), (6.4, 'whoosh', 1.0), (7.5, 'ding', 1.0), (10.6, 'pop', 1.0)]
    dur = D + (TT_EXTRA if plat == 'tt' else 0)
    if plat == 'tt':
        ev += [(D + 0.12, 'pop', 1.0)]
    return dur, draw, mix(dur, ev, 58, 0.10)

# ---------------------------------------------------------------- 5 same colour
def make_squares(plat):
    D = 14.4
    y = np.arange(H, dtype=np.float32)
    k = np.clip((y - 760) / 340, 0, 1); k = k * k * (3 - 2 * k)
    grad = 14 + (236 - 14) * k
    flat = np.full(H, 70, np.float32)
    sq, gv = 300, 128
    centres = [(CX, 620), (CX, 1240)]
    hook = ts('WHICH SQUARE IS|*DARKER*?', 88)
    sub = ts('TOP OR BOTTOM?', 72)
    watch = ts('WATCH THE|BACKGROUND...', 84)
    same = ts("THEY'RE THE|*EXACT SAME* COLOR", 84)
    still = ts('STILL LOOKS|DIFFERENT, RIGHT?', 84)
    def draw(t):
        if t < 10.8: kk = ease_io((t - 7.3) / 0.9)
        else: kk = 1 - ease_io((t - 10.8) / 0.9)
        col = (grad * (1 - kk) + flat * kk).astype(np.uint8)
        f = np.repeat(np.repeat(col[:, None, None], W, 1), 3, 2)
        for cx, cy in centres:
            cv2.rectangle(f, (cx - sq // 2, cy - sq // 2), (cx + sq // 2 - 1, cy + sq // 2 - 1), (gv, gv, gv), -1)
        show(f, hook, CX, 300, t, 0, 6.5, anim='none')
        show(f, sub, CX, 930, t, 2.0, 6.5)
        show(f, watch, CX, 300, t, 6.5, 8.5)
        show(f, same, CX, 300, t, 8.5, 11.0)
        show(f, still, CX, 300, t, 11.0, 13.2)
        show(f, hook, CX, 300, t, 13.2, anim='none')
        if plat == 'tt':
            end_card(f, t, D, 'SEND THIS TO SOMEONE WHO SAID BOTTOM')
        return f
    ev = [(2.0, 'pop', 0.9)] + [(float(s), 'tock', 0.5) for s in range(3, 7)]
    ev += [(6.5, 'pop', 0.9), (6.6, 'riser', 0.9), (7.3, 'whoosh', 0.9), (8.5, 'ding', 1.0), (10.8, 'whoosh', 0.7), (11.0, 'pop', 1.0)]
    dur = D + (TT_EXTRA if plat == 'tt' else 0)
    if plat == 'tt':
        ev += [(D + 0.12, 'pop', 1.0)]
    return dur, draw, mix(dur, ev, 46, 0.10)

VIDEOS = {
    '01 Stare Test': (make_stare, [2, 19.5, 22, 27]),
    '02 Black Dots': (make_dots, [1, 7.9, 10.5, 12]),
    '03 Find the N': (make_find, [1, 9.5, 11.5, 13]),
    '04 Straight Lines': (make_lines, [1, 7.2, 8.5, 11.5]),
    '05 Same Color': (make_squares, [1, 3, 9.5, 12]),
}

if __name__ == '__main__':
    mode = sys.argv[1]
    names = sys.argv[2:] or list(VIDEOS)
    os.makedirs('out', exist_ok=True); os.makedirs('stills', exist_ok=True)
    for n in names:
        mk, times = VIDEOS[n]
        if mode == 'stills':
            dur, draw, _ = mk('tt')
            stills('stills/' + n.replace(' ', '_'), draw, times + [dur - 1.0])
        else:
            for plat, label in (('yt', 'YouTube Shorts'), ('tt', 'TikTok')):
                dur, draw, audio = mk(plat)
                render(f'out/{n} - {label}.mp4', dur, draw, audio)
                print('done', n, label, round(dur, 1), flush=True)
