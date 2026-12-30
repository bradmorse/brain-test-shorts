"""Batch 5 (Dec 30 run): tighter timed find-it Shorts built for a higher 'stayed to watch' rate.

Rules applied (from the Dec 30 algorithm reassessment):
- puzzle fills the screen and the timer is already running on frame 0 (no static title card)
- ~12 s total (8 s timer) so most viewers finish and loop
- the last 0.5 s returns to the exact first frame, so the replay is seamless
- Eureka Archive brand colours (teal / amber)
"""
import sys, os
import numpy as np, cv2
from PIL import Image, ImageDraw
from engine import *
from videos import ts

TEAL = (15, 59, 58); TEAL2 = (22, 75, 73); AMBER = (255, 182, 39); MINT = (207, 227, 225)
T0, T1, TR, D = 0.0, 8.0, 11.0, 12.0      # timer start/end, reveal end -> loop frame, total

def bg():
    f = np.zeros((H, W, 3), np.uint8); f[:] = TEAL; return f

def timer(f, t, x0=125, x1=895, y=410):
    rem = 1 - clip01((t - T0) / (T1 - T0))
    cv2.rectangle(f, (x0, y), (x1, y + 16), TEAL2, -1)
    cv2.rectangle(f, (x0, y), (x0 + int((x1 - x0) * rem), y + 16), RED if rem * (T1 - T0) < 3 else AMBER, -1)

def spotlight(base, pts, r):
    m = np.full((H, W), 0.28, np.float32)
    for x, y in pts:
        cv2.circle(m, (int(x), int(y)), r, 1.0, -1, cv2.LINE_AA)
    return (base * cv2.GaussianBlur(m, (0, 0), 6)[..., None]).astype(np.uint8)

def ring(f, x, y, r, t, col=GREEN):
    rr = r + 7 * abs(np.sin((t - T1) * 5))
    cv2.circle(f, (int(x * 16), int(y * 16)), int(rr * 16), col, 8, cv2.LINE_AA, 4)

def find_flow(base, lit, hook, sub, targets, r, ask, hsize=100, hy=250):
    hook_s = ts(hook, hsize, accent=AMBER); sub_s = ts(sub, 50, fname='black', fill=MINT)
    found = ts('*THERE IT IS!*', 100, accent=GREEN); ask_s = ts(ask, 80, accent=AMBER)
    def head(f, t):
        show(f, hook_s, CX, hy, t, 0, anim='none'); show(f, sub_s, CX, 350 if hy == 250 else 368, t, 0, anim='none')
    def draw(t):
        if t < T1 or t >= TR:            # puzzle (also the loop frame at the end)
            f = base.copy(); head(f, t); timer(f, min(t, T1 - 1e-3) if t < T1 else 0.0)
            return f
        f = lit.copy()
        for x, y in targets:
            ring(f, x, y, r, t)
        show(f, found, CX, 290, t, T1, T1 + 1.6)
        show(f, ask_s, CX, 290, t, T1 + 1.6)
        return f
    return draw

def find_ev():
    ev = [(T0 + s, 'tick' if s % 2 == 0 else 'tock', 0.8) for s in range(0, 5)]
    ev += [(T0 + 5 + k * 0.5, 'tick', 1.1) for k in range(6)]
    return ev + [(T1, 'ding', 1.0), (T1, 'pop', 0.8), (T1 + 1.6, 'pop', 0.9)]

# ------------------------------------------------ 31 find the Q among O's
def make_q(plat):
    cols, rows, cw, rh, gx, gy = 11, 17, 70, 64, 125, 460; odd = (11, 3)
    im = Image.fromarray(bg()); d = ImageDraw.Draw(im); fnt = font('black', 50)
    grid = {}
    for r in range(rows):
        for c in range(cols):
            ch = 'Q' if (r, c) == odd else 'O'; grid[(r, c)] = ch
            d.text((gx + cw / 2 + c * cw, gy + rh / 2 + r * rh), ch, font=fnt, anchor='mm', fill=MINT)
    assert list(grid.values()).count('Q') == 1 and gy + rows * rh < 1580
    base = np.array(im)
    ox, oy = gx + cw / 2 + odd[1] * cw, gy + rh / 2 + odd[0] * rh
    lit = spotlight(base, [(ox, oy)], 48)
    draw = find_flow(base, lit, 'FIND THE *Q*', 'BEFORE THE TIMER RUNS OUT', [(ox, oy)], 46, 'COMMENT YOUR|*TIME*')
    return D, draw, mix(D, find_ev(), 52, 0.10)

# ------------------------------------------------ 32 find the sad face
def face(d, x, y, s, happy):
    d.ellipse([x - s, y - s, x + s, y + s], fill=AMBER)
    e = s * 0.32
    for ex in (-e, e):
        d.ellipse([x + ex - s * 0.1, y - s * 0.35, x + ex + s * 0.1, y - s * 0.1], fill=TEAL)
    w = s * 0.5
    if happy:
        d.arc([x - w, y - s * 0.25, x + w, y + s * 0.55], 20, 160, fill=TEAL, width=max(3, int(s * 0.12)))
    else:
        d.arc([x - w, y + s * 0.2, x + w, y + s * 1.0], 200, 340, fill=TEAL, width=max(3, int(s * 0.12)))

def make_faces(plat):
    cols, rows, cw, gx, gy, s = 9, 13, 85.5, 125, 465, 32; odd = (8, 6)
    S = 2; im = Image.new('RGB', (W * S, H * S), TEAL); d = ImageDraw.Draw(im)
    n_sad = 0
    for r in range(rows):
        for c in range(cols):
            happy = (r, c) != odd; n_sad += not happy
            face(d, (gx + cw / 2 + c * cw) * S, (gy + cw / 2 + r * cw) * S, s * S, happy)
    assert n_sad == 1 and gy + rows * cw < 1590
    base = np.array(im.resize((W, H), Image.LANCZOS))
    ox, oy = gx + cw / 2 + odd[1] * cw, gy + cw / 2 + odd[0] * cw
    lit = spotlight(base, [(ox, oy)], 50)
    draw = find_flow(base, lit, 'FIND THE *SAD* FACE', 'BEFORE THE TIMER RUNS OUT', [(ox, oy)], 48, 'COMMENT YOUR|*TIME*')
    return D, draw, mix(D, find_ev(), 52, 0.10)

# ------------------------------------------------ 33 find the backwards arrow
def arrow(d, x, y, s, right, col):
    k = 1 if right else -1
    pts = [(-0.9, -0.22), (0.15, -0.22), (0.15, -0.55), (0.9, 0), (0.15, 0.55), (0.15, 0.22), (-0.9, 0.22)]
    d.polygon([(x + k * px * s, y + py * s) for px, py in pts], fill=col)

def make_arrows(plat):
    cols, rows, cw, rh, gx, gy, s = 9, 15, 85.5, 74, 125, 462, 30; odd = (5, 2)
    S = 2; im = Image.new('RGB', (W * S, H * S), TEAL); d = ImageDraw.Draw(im)
    dirs = {}
    for r in range(rows):
        for c in range(cols):
            right = (r, c) != odd; dirs[(r, c)] = right
            arrow(d, (gx + cw / 2 + c * cw) * S, (gy + rh / 2 + r * rh) * S, s * S, right, MINT if (r + c) % 2 else AMBER)
    assert list(dirs.values()).count(False) == 1 and gy + rows * rh < 1590
    base = np.array(im.resize((W, H), Image.LANCZOS))
    ox, oy = gx + cw / 2 + odd[1] * cw, gy + rh / 2 + odd[0] * rh
    lit = spotlight(base, [(ox, oy)], 50)
    draw = find_flow(base, lit, 'FIND THE *BACKWARDS*|ARROW', 'BEFORE THE TIMER RUNS OUT', [(ox, oy)], 48, 'COMMENT YOUR|*TIME*', hsize=78, hy=232)
    return D, draw, mix(D, find_ev(), 52, 0.10)

# ------------------------------------------------ 34 spot the difference: night city
def city(variant):
    w, h, S = 770, 500, 2
    W2, H2 = w * S, h * S
    im = Image.new('RGB', (W2, H2)); d = ImageDraw.Draw(im)
    for y in range(H2):
        k = y / H2
        d.line([(0, y), (W2, y)], fill=tuple(int(a + (b - a) * k) for a, b in zip((12, 20, 60), (60, 50, 110))))
    rng = np.random.default_rng(7)
    stars = [(rng.uniform(0.02, 0.98), rng.uniform(0.03, 0.4)) for _ in range(22)]
    for i, (sx, sy) in enumerate(stars):
        if variant == 1 and i == 5:          # difference 1: a missing star
            continue
        d.ellipse([sx * W2 - 5, sy * H2 - 5, sx * W2 + 5, sy * H2 + 5], fill=(255, 250, 220))
    d.ellipse([0.74 * W2, 0.07 * H2, 0.88 * W2, 0.29 * H2], fill=(250, 240, 200))
    d.ellipse([0.70 * W2, 0.05 * H2, 0.83 * W2, 0.26 * H2], fill=(18, 25, 66)) if variant == 0 else None  # difference 2: crescent vs full moon
    blds = [(0.00, 0.55, 0.14), (0.14, 0.42, 0.13), (0.27, 0.60, 0.12), (0.39, 0.35, 0.15), (0.54, 0.50, 0.13), (0.67, 0.44, 0.14), (0.81, 0.58, 0.19)]
    for bi, (bx, top, bw) in enumerate(blds):
        d.rectangle([bx * W2, top * H2, (bx + bw) * W2, H2], fill=(28, 30, 48))
        for wy in np.arange(top + 0.05, 0.95, 0.08):
            for wx in np.arange(bx + 0.025, bx + bw - 0.03, 0.04):
                lit = ((int(wx * 100) + int(wy * 100) + bi) % 3) != 0
                if variant == 1 and bi == 3 and abs(wy - (0.35 + 0.05 + 0.08 * 3)) < 1e-6 and abs(wx - (0.39 + 0.025 + 0.04 * 1)) < 1e-6:
                    lit = not lit                    # difference 3: one window switched
                d.rectangle([wx * W2, wy * H2, (wx + 0.022) * W2, (wy + 0.04) * H2], fill=(255, 205, 90) if lit else (50, 54, 80))
    return np.array(im.resize((w, h), Image.LANCZOS))

def make_city(plat):
    A, B = city(0), city(1); w, h = 770, 500
    diff = (np.abs(A.astype(int) - B.astype(int)).sum(2) > 40).astype(np.uint8)
    n, lab, stats, cent = cv2.connectedComponentsWithStats(cv2.dilate(diff, np.ones((9, 9), np.uint8)))
    assert n - 1 == 3, n - 1                         # exactly 3 differences
    X, YA, YB = CX - w // 2, 450, 975
    base = bg(); base[YA:YA + h, X:X + w] = A; base[YB:YB + h, X:X + w] = B
    for y0 in (YA, YB):
        cv2.rectangle(base, (X - 4, y0 - 4), (X + w + 3, y0 + h + 3), AMBER, 4)
    marks = []
    for i in range(1, n):
        cx, cy = cent[i]; r = max(stats[i][2], stats[i][3]) / 2 + 22
        marks.append((cx, cy, r))
    hook_s = ts('FIND *3* DIFFERENCES', 90, accent=AMBER); sub_s = ts('BEFORE THE TIMER RUNS OUT', 50, fname='black', fill=MINT)
    ask_s = ts('HOW MANY DID|YOU *FIND*?', 84, accent=AMBER)
    def draw(t):
        f = base.copy()
        if t < T1 or t >= TR:
            show(f, hook_s, CX, 250, t, 0, anim='none'); show(f, sub_s, CX, 350, t, 0, anim='none')
            timer(f, t if t < T1 else 0.0, X, X + w)
            return f
        for i, (mx, my, r) in enumerate(marks):
            ti = T1 + 0.45 * i
            if t >= ti:
                p = clip01((t - ti) / 0.25); rad = r * (0.6 + 0.4 * ease_back(p))
                for y0 in (YA, YB):
                    cv2.circle(f, (int((X + mx) * 16), int((y0 + my) * 16)), int(rad * 16), RED, 7, cv2.LINE_AA, 4)
        show(f, ask_s, CX, 290, t, T1)
        return f
    ev = [e for e in find_ev() if e[1] != 'ding'] + [(T1 + 0.45 * i, 'ding', 0.8) for i in range(3)]
    return D, draw, mix(D, ev, 52, 0.10)


# ------------------------------------------------ generic grid find-it helper
def grid_find(cols, rows, cw, rh, gx, gy, odd, cell, hook, ask='COMMENT YOUR|*TIME*', hsize=100, hy=250, r=48, S=2):
    im = Image.new('RGB', (W * S, H * S), TEAL); d = ImageDraw.Draw(im)
    n_odd = 0
    for rr in range(rows):
        for c in range(cols):
            o = (rr, c) == odd; n_odd += o
            cell(d, (gx + cw / 2 + c * cw) * S, (gy + rh / 2 + rr * rh) * S, S, o, rr, c)
    assert n_odd == 1 and gy + rows * rh < 1600
    base = np.array(im.resize((W, H), Image.LANCZOS))
    ox, oy = gx + cw / 2 + odd[1] * cw, gy + rh / 2 + odd[0] * rh
    return find_flow(base, spotlight(base, [(ox, oy)], r + 2), hook, 'BEFORE THE TIMER RUNS OUT', [(ox, oy)], r, ask, hsize, hy)

# ------------------------------------------------ 36 find the B among 8s
def make_b(plat):
    fnt = font('black', 50 * 2)
    def cell(d, x, y, S, o, r, c):
        d.text((x, y), 'B' if o else '8', font=fnt, anchor='mm', fill=MINT)
    draw = grid_find(11, 17, 70, 64, 125, 460, (13, 7), cell, 'FIND THE *B*', r=46)
    return D, draw, mix(D, find_ev(), 52, 0.10)

# ------------------------------------------------ 38 odd clock (all 3:00, one 9:00)
def make_clock(plat):
    def cell(d, x, y, S, o, r, c):
        s = 34 * S
        d.ellipse([x - s, y - s, x + s, y + s], fill=MINT, outline=AMBER, width=4 * S)
        hx = -1 if o else 1                       # odd one shows 9:00 (hour hand left)
        d.line([x, y, x, y - s * 0.78], fill=TEAL, width=4 * S)          # minute hand on 12
        d.line([x, y, x + hx * s * 0.55, y], fill=TEAL, width=6 * S)     # hour hand on 3 (or 9)
        d.ellipse([x - 4 * S, y - 4 * S, x + 4 * S, y + 4 * S], fill=TEAL)
    draw = grid_find(9, 13, 85.5, 85.5, 125, 465, (9, 1), cell, 'ONE CLOCK SHOWS|A *DIFFERENT* TIME', hsize=80, hy=232, r=50)
    return D, draw, mix(D, find_ev(), 52, 0.10)

# ------------------------------------------------ 40 odd dice (all 5, one 6)
def make_dice(plat):
    P5 = [(-1, -1), (1, -1), (0, 0), (-1, 1), (1, 1)]
    P6 = [(-1, -1), (1, -1), (-1, 0), (1, 0), (-1, 1), (1, 1)]
    def cell(d, x, y, S, o, r, c):
        s = 33 * S
        d.rounded_rectangle([x - s, y - s, x + s, y + s], radius=10 * S, fill=(250, 248, 240))
        pips = P6 if o else P5
        assert len(pips) == (6 if o else 5)
        for px, py in pips:
            q = s * 0.5; rp = 6.5 * S
            d.ellipse([x + px * q - rp, y + py * q - rp, x + px * q + rp, y + py * q + rp], fill=(20, 30, 40))
    draw = grid_find(9, 13, 85.5, 85.5, 125, 465, (3, 5), cell, 'FIND THE *6*', r=50)
    return D, draw, mix(D, find_ev(), 52, 0.10)

# ------------------------------------------------ 37 count the rectangles (3x2 grid -> 18)
def make_rects(plat):
    cols, rows = 3, 2
    xs = [210 + i * 200 for i in range(cols + 1)]; ys = [650 + j * 260 for j in range(rows + 1)]
    rects = [(xs[a], ys[b], xs[c], ys[e]) for a in range(cols + 1) for c in range(a + 1, cols + 1)
             for b in range(rows + 1) for e in range(b + 1, rows + 1)]
    from math import comb
    assert len(rects) == comb(cols + 1, 2) * comb(rows + 1, 2) == 18
    base = bg()
    for x in xs:
        cv2.line(base, (x, ys[0]), (x, ys[-1]), MINT, 10, cv2.LINE_AA)
    for y in ys:
        cv2.line(base, (xs[0], y), (xs[-1], y), MINT, 10, cv2.LINE_AA)
    hook_s = ts('HOW MANY|*RECTANGLES*?', 84, accent=AMBER)
    sub_s = ts('COMMENT YOUR ANSWER', 50, fname='black', fill=MINT)
    big = {k: ts(f'*{k}*', 200, accent=AMBER) for k in range(1, 19)}
    ask_s = ts('DID YOU GET|*18*?', 90, accent=AMBER)
    step = (TR - T1 - 0.6) / 18
    def draw(t):
        f = base.copy()
        if t < T1 or t >= TR:
            show(f, hook_s, CX, 232, t, 0, anim='none'); show(f, sub_s, CX, 368, t, 0, anim='none')
            timer(f, t if t < T1 else 0.0)
            return f
        k = min(18, int((t - T1) / step) + 1)
        x0, y0, x1, y1 = rects[k - 1]
        ov = f.copy(); cv2.rectangle(ov, (x0, y0), (x1, y1), AMBER, -1)
        f[:] = cv2.addWeighted(ov, 0.35, f, 0.65, 0)
        cv2.rectangle(f, (x0, y0), (x1, y1), AMBER, 12, cv2.LINE_AA)
        if t < TR - 0.6:
            show(f, big[k], CX, 1400, t, T1, anim='none')
        else:
            show(f, ask_s, CX, 1400, t, TR - 0.6)
        show(f, hook_s, CX, 232, t, 0, anim='none')
        return f
    ev = [(T0 + s, 'tick' if s % 2 == 0 else 'tock', 0.8) for s in range(0, 5)] + [(T0 + 5 + k * 0.5, 'tick', 1.1) for k in range(6)]
    ev += [(T1 + i * step, 'pop', 0.55) for i in range(18)] + [(TR - 0.6, 'ding', 1.0)]
    return D, draw, mix(D, ev, 52, 0.10)

# ------------------------------------------------ spot-the-difference scenes
def spot_video(A, B, w, h):
    diff = (np.abs(A.astype(int) - B.astype(int)).sum(2) > 40).astype(np.uint8)
    n, lab, stats, cent = cv2.connectedComponentsWithStats(cv2.dilate(diff, np.ones((9, 9), np.uint8)))
    assert n - 1 == 3, n - 1
    X, YA, YB = CX - w // 2, 450, 975
    base = bg(); base[YA:YA + h, X:X + w] = A; base[YB:YB + h, X:X + w] = B
    for y0 in (YA, YB):
        cv2.rectangle(base, (X - 4, y0 - 4), (X + w + 3, y0 + h + 3), AMBER, 4)
    marks = [(cent[i][0], cent[i][1], max(stats[i][2], stats[i][3]) / 2 + 22) for i in range(1, n)]
    hook_s = ts('FIND *3* DIFFERENCES', 90, accent=AMBER); sub_s = ts('BEFORE THE TIMER RUNS OUT', 50, fname='black', fill=MINT)
    ask_s = ts('HOW MANY DID|YOU *FIND*?', 84, accent=AMBER)
    def draw(t):
        f = base.copy()
        if t < T1 or t >= TR:
            show(f, hook_s, CX, 250, t, 0, anim='none'); show(f, sub_s, CX, 350, t, 0, anim='none')
            timer(f, t if t < T1 else 0.0, X, X + w)
            return f
        for i, (mx, my, r) in enumerate(marks):
            ti = T1 + 0.45 * i
            if t >= ti:
                p = clip01((t - ti) / 0.25); rad = r * (0.6 + 0.4 * ease_back(p))
                for y0 in (YA, YB):
                    cv2.circle(f, (int((X + mx) * 16), int((y0 + my) * 16)), int(rad * 16), RED, 7, cv2.LINE_AA, 4)
        show(f, ask_s, CX, 290, t, T1)
        return f
    ev = [e for e in find_ev() if e[1] != 'ding'] + [(T1 + 0.45 * i, 'ding', 0.8) for i in range(3)]
    return D, draw, mix(D, ev, 52, 0.10)

def sea(variant):
    w, h, S = 770, 500, 2; W2, H2 = w * S, h * S
    im = Image.new('RGB', (W2, H2)); d = ImageDraw.Draw(im)
    for y in range(H2):
        k = y / H2
        d.line([(0, y), (W2, y)], fill=tuple(int(a + (b - a) * k) for a, b in zip((40, 170, 210), (10, 60, 120))))
    d.rectangle([0, 0.85 * H2, W2, H2], fill=(220, 195, 140))
    for i, (bx, by, br) in enumerate([(0.12, 0.7, 0.025), (0.15, 0.55, 0.018), (0.11, 0.42, 0.014), (0.86, 0.6, 0.02), (0.88, 0.45, 0.015)]):
        d.ellipse([(bx - br) * W2, (by - br * 1.5) * H2, (bx + br) * W2, (by + br * 1.5) * H2], outline=(200, 240, 255), width=4)
    # seaweed
    for sx in (0.22, 0.27, 0.70):
        d.line([(sx * W2, 0.86 * H2), ((sx + 0.02) * W2, 0.65 * H2), (sx * W2, 0.5 * H2)], fill=(40, 150, 70), width=14)
    # fish: (x, y, size, colour)
    fish = [(0.40, 0.30, 0.07, (255, 140, 40)), (0.62, 0.50, 0.09, (255, 210, 50)), (0.35, 0.65, 0.06, (230, 80, 120))]
    if variant == 1:
        fish[1] = (0.62, 0.50, 0.09, (120, 200, 255))      # difference 1: yellow fish turned blue
    for fx, fy, fs, col in fish:
        d.ellipse([(fx - fs) * W2, (fy - fs * 0.9) * H2, (fx + fs) * W2, (fy + fs * 0.9) * H2], fill=col)
        d.polygon([((fx + fs * 0.9) * W2, fy * H2), ((fx + fs * 1.6) * W2, (fy - fs) * H2), ((fx + fs * 1.6) * W2, (fy + fs) * H2)], fill=col)
        d.ellipse([(fx - fs * 0.6) * W2 - 7, (fy - fs * 0.2) * H2 - 7, (fx - fs * 0.6) * W2 + 7, (fy - fs * 0.2) * H2 + 7], fill=(20, 20, 30))
    # starfish on sand (difference 2: missing)
    if variant == 0:
        cx, cy, R = 0.55 * W2, 0.92 * H2, 32
        pts = [(cx + (R if k % 2 == 0 else R * 0.45) * np.cos(np.pi / 2 + k * np.pi / 5), cy - (R if k % 2 == 0 else R * 0.45) * np.sin(np.pi / 2 + k * np.pi / 5)) for k in range(10)]
        d.polygon(pts, fill=(255, 100, 90))
    # shell (difference 3: shell moved? -> extra shell in B)
    d.pieslice([0.85 * W2, 0.88 * H2, 0.91 * W2, 0.97 * H2], 180, 360, fill=(250, 230, 220))
    if variant == 1:
        d.pieslice([0.05 * W2, 0.88 * H2, 0.11 * W2, 0.97 * H2], 180, 360, fill=(250, 230, 220))
    return np.array(im.resize((w, h), Image.LANCZOS))

def space(variant):
    w, h, S = 770, 500, 2; W2, H2 = w * S, h * S
    im = Image.new('RGB', (W2, H2), (10, 12, 30)); d = ImageDraw.Draw(im)
    rng = np.random.default_rng(11)
    for _ in range(40):
        x, y = rng.uniform(0, 1) * W2, rng.uniform(0, 1) * H2
        d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=(230, 230, 255))
    # ringed planet
    d.ellipse([0.12 * W2, 0.18 * H2, 0.38 * W2, 0.58 * H2], fill=(230, 160, 70))
    if variant == 0:                                   # difference 1: ring missing in B
        d.ellipse([0.04 * W2, 0.33 * H2, 0.46 * W2, 0.43 * H2], outline=(250, 220, 150), width=10)
    # small planet colour (difference 2)
    d.ellipse([0.70 * W2, 0.12 * H2, 0.82 * W2, 0.30 * H2], fill=(90, 200, 140) if variant == 0 else (200, 90, 200))
    # rocket
    rx, ry = 0.62 * W2, 0.62 * H2
    d.polygon([(rx, ry - 90), (rx - 30, ry - 20), (rx + 30, ry - 20)], fill=(230, 60, 60))
    d.rectangle([rx - 30, ry - 20, rx + 30, ry + 80], fill=(235, 235, 240))
    d.ellipse([rx - 15, ry + 5, rx + 15, ry + 35], fill=(80, 160, 230))
    d.polygon([(rx - 30, ry + 40), (rx - 60, ry + 90), (rx - 30, ry + 80)], fill=(230, 60, 60))
    d.polygon([(rx + 30, ry + 40), (rx + 60, ry + 90), (rx + 30, ry + 80)], fill=(230, 60, 60))
    flame = 90 if variant == 0 else 40                 # difference 3: shorter flame in B
    d.polygon([(rx - 20, ry + 82), (rx + 20, ry + 82), (rx, ry + 82 + flame)], fill=(255, 190, 40))
    return np.array(im.resize((w, h), Image.LANCZOS))

def make_sea(plat):
    return spot_video(sea(0), sea(1), 770, 500)

def make_space(plat):
    return spot_video(space(0), space(1), 770, 500)

VIDEOS = {
    '31 Find the Q': (make_q, [0, 4, 8.5, 10]),
    '32 Sad Face': (make_faces, [0, 8.5, 10]),
    '33 Backwards Arrow': (make_arrows, [0, 8.5, 10]),
    '34 Night City Differences': (make_city, [0, 9.5, 10.5]),
    '35 Underwater Differences': (make_sea, [0, 10]),
    '36 Find the B': (make_b, [0, 8.5]),
    '37 Count the Rectangles': (make_rects, [0, 9, 10.7]),
    '38 Odd Clock': (make_clock, [0, 8.5]),
    '39 Space Differences': (make_space, [0, 10]),
    '40 Odd Dice': (make_dice, [0, 8.5]),
}

if __name__ == '__main__':
    mode = sys.argv[1]; names = sys.argv[2:] or list(VIDEOS)
    os.makedirs('out5', exist_ok=True); os.makedirs('stills5', exist_ok=True)
    for nm in names:
        mk, times = VIDEOS[nm]
        dur, draw, audio = mk('yt')
        if mode == 'stills':
            stills('stills5/' + nm.replace(' ', '_'), draw, times + [dur - 0.1])
            a, b = draw(0.0), draw(dur - 1 / FPS)
            assert np.array_equal(a, b), 'loop frame differs'
        else:
            render(f'out5/{nm}.mp4', dur, draw, audio)
            print('done', nm, dur, flush=True)
