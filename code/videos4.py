import sys, os
import numpy as np, cv2
from PIL import Image, ImageDraw
from engine import *
from videos import ts, TT_EXTRA
from videos3 import plain, guides, reveal_flow, fade_k, REVEAL_EV

def finish(plat, D, draw, ev, base, cta):
    dur = D + (TT_EXTRA if plat == 'tt' else 0)
    if plat == 'tt':
        ev = ev + [(D + 0.12, 'pop', 1.0)]
        inner = draw
        def draw(t):
            f = inner(min(t, D - 1e-3))
            end_card(f, t, D, cta)
            return f
    return dur, draw, mix(dur, ev, base, 0.10)

def timer_bar(f, t, T0, T1, x0=125, x1=895, y=418, warn=3):
    rem = 1 - clip01((t - T0) / (T1 - T0)); total = T1 - T0
    cv2.rectangle(f, (x0, y), (x1, y + 14), (48, 54, 78), -1)
    cv2.rectangle(f, (x0, y), (x0 + int((x1 - x0) * rem), y + 14), RED if rem * total < warn else YELLOW, -1)

def countdown_ev(T0, n, fast_from):
    ev = [(T0 + s, 'tick' if s % 2 == 0 else 'tock', 0.8) for s in range(0, fast_from)]
    ev += [(T0 + fast_from + k * 0.5, 'tick', 1.1) for k in range(2 * (n - fast_from))]
    return ev

# 21 odd colour out
def make_oddcolor(plat):
    D = 15.0; cols, rows, cs, gap = 7, 9, 92, 18; gx, gy = 125, 455; odd = (6, 5)
    base = plain((16, 18, 30)); c0, c1 = (40, 170, 190), (72, 196, 214)
    for r in range(rows):
        for c in range(cols):
            x, y = gx + c * (cs + gap), gy + r * (cs + gap)
            col = c1 if (r, c) == odd else c0
            cv2.rectangle(base, (x, y), (x + cs, y + cs), col, -1, cv2.LINE_AA)
    ox, oy = gx + odd[1] * (cs + gap) + cs // 2, gy + odd[0] * (cs + gap) + cs // 2
    m = np.full((H, W), 0.3, np.float32); cv2.circle(m, (ox, oy), 70, 1.0, -1, cv2.LINE_AA)
    lit = (base * cv2.GaussianBlur(m, (0, 0), 6)[..., None]).astype(np.uint8)
    T0, T1 = 0.3, 10.3
    def draw(t):
        if t < T1:
            f = base.copy()
            show(f, ts('FIND THE *DIFFERENT*|COLOR', 84), CX, 250, t, 0, anim='none')
            timer_bar(f, t, T0, T1, y=405)
        else:
            f = lit.copy()
            cv2.circle(f, (ox * 16, oy * 16), int((72 + 7 * abs(np.sin((t - T1) * 5))) * 16), YELLOW, 7, cv2.LINE_AA, 4)
            show(f, ts('*THERE IT IS!*', 100, accent=GREEN), CX, 290, t, T1, 12.4)
            show(f, ts('HOW FAST DID|YOU SPOT IT?', 84), CX, 290, t, 12.4)
        return f
    ev = countdown_ev(T0, 10, 7) + [(T1, 'ding', 1.0), (T1, 'pop', 0.8), (12.4, 'pop', 1.0)]
    return finish(plat, D, draw, ev, 52, 'SAVE THIS & TEST YOUR FRIENDS')

# 22 count the cubes
def make_cubes(plat):
    D = 14.0; s = 120
    cubes = [(i, j, 0) for i in range(3) for j in range(3)] + [(i, j, 1) for i in range(2) for j in range(2)] + [(0, 0, 2)]
    assert len(cubes) == 14
    ox, oy = CX, 760
    def P(i, j, k):  # iso projection of a lattice point
        return np.array([ox + (i - j) * s * 0.866, oy + (i + j) * s * 0.5 - k * s])
    LAYER_COL = {0: (80, 140, 255), 1: (255, 160, 60), 2: (90, 220, 120)}
    def draw_cubes(f, hl=None):
        for (i, j, k) in sorted(cubes, key=lambda c: (c[2], c[0] + c[1])):
            base = np.array(LAYER_COL[k] if hl is not None and k in hl else (205, 210, 225), np.float32)
            top = [P(i, j, k + 1), P(i + 1, j, k + 1), P(i + 1, j + 1, k + 1), P(i, j + 1, k + 1)]
            left = [P(i, j + 1, k + 1), P(i + 1, j + 1, k + 1), P(i + 1, j + 1, k), P(i, j + 1, k)]
            right = [P(i + 1, j, k + 1), P(i + 1, j + 1, k + 1), P(i + 1, j + 1, k), P(i + 1, j, k)]
            for face, shade in ((top, 1.0), (left, 0.72), (right, 0.5)):
                pts = np.array(face, np.int32)
                cv2.fillPoly(f, [pts], tuple(int(v) for v in base * shade), cv2.LINE_AA)
                cv2.polylines(f, [pts], True, (20, 22, 36), 4, cv2.LINE_AA)
    bg = plain((16, 20, 38)); plainimg = bg.copy(); draw_cubes(plainimg)
    stages = [(6.5, {0}, '9'), (7.8, {0, 1}, '9 + 4'), (9.1, {0, 1, 2}, '9 + 4 + 1')]
    imgs = {}
    for _, hl, _ in stages:
        im = bg.copy(); draw_cubes(im, hl); imgs[tuple(sorted(hl))] = im
    hook = ts('HOW MANY *CUBES*|ARE THERE?', 88)
    def draw(t):
        f = plainimg.copy()
        for i, (t0, hl, lab) in enumerate(stages):
            t1 = stages[i + 1][0] if i + 1 < len(stages) else 10.4
            if t0 <= t < t1:
                f = imgs[tuple(sorted(hl))].copy(); show(f, ts(lab, 76, fill=YELLOW), CX, 1370, t, t0)
        if 10.4 <= t < 12.6:
            f = imgs[(0, 1, 2)].copy()
            show(f, ts('9 + 4 + 1 = *14*', 76, accent=GREEN), CX, 1370, t, 10.4)
        show(f, hook, CX, 290, t, 0, 6.5, anim='none')
        show(f, ts('(COUNT THE HIDDEN ONES TOO)', 46, fname='black', fill=(200, 205, 220)), CX, 1370, t, 3.0, 6.5)
        show(f, ts("LET'S COUNT...", 84), CX, 290, t, 6.5, 10.4)
        show(f, ts('THE ANSWER IS *14*', 88), CX, 290, t, 10.4, 12.6, anim='slam')
        show(f, hook, CX, 290, t, 12.6, anim='none')
        return f
    ev = [(float(x), 'tock', 0.6) for x in range(1, 7)] + [(3.0, 'pop', 0.8), (6.5, 'pop', 1), (7.8, 'pop', 1), (9.1, 'pop', 1), (10.4, 'boom', 1)]
    return finish(plat, D, draw, ev, 50, "SEND THIS TO SOMEONE WHO SAID 10")

# 23 next number
def make_nextnum(plat):
    D = 14.0; seq = [2, 6, 12, 20, 30]; ans = 42
    d = np.diff(seq + [ans]); assert list(d) == [4, 6, 8, 10, 12]
    bg = plain((14, 14, 20))
    q = text_sprite('2, 6, 12, 20, 30, ?', 110, fname='black', fill=WHITE, stroke=0, maxw=900)
    T0, T1 = 0.5, 6.5
    def draw(t):
        f = bg.copy(); blit(f, q, CX, 760)
        if t < T1:
            show(f, ts("WHAT'S THE|*NEXT NUMBER*?", 90), CX, 270, t, 0, anim='none'); timer_bar(f, t, T0, T1, y=425, warn=2)
        elif t < 12.6:
            show(f, ts("IT'S *42*", 110), CX, 290, t, T1, anim='slam')
            show(f, ts('+4  +6  +8  +10  +*12*', 72, fname='black', accent=GREEN), CX, 920, t, 7.6)
            show(f, ts('THE GAP GROWS BY 2', 52, fname='black', fill=(170, 175, 190)), CX, 1040, t, 8.8)
            show(f, ts('DID YOU GET IT?', 70), CX, 1220, t, 10.2)
        else:
            show(f, ts("WHAT'S THE|*NEXT NUMBER*?", 90), CX, 270, t, 12.6, anim='none')
        return f
    ev = [(T0 + x, 'tick', 0.9) for x in range(6)] + [(T1, 'boom', 1), (7.6, 'pop', 0.9), (8.8, 'pop', 0.8), (10.2, 'pop', 0.9)]
    return finish(plat, D, draw, ev, 55, 'SEND THIS TO A FRIEND & SEE IF THEY GET IT')

# 24 peripheral drift rings (static image that looks like it moves)
def make_rings(plat):
    D = 14.0; cy = 900
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); xx -= CX; yy -= cy
    rr = np.sqrt(xx ** 2 + yy ** 2); th = (np.arctan2(yy, xx) + np.pi) / (2 * np.pi)
    pal = np.array([(0, 0, 0), (40, 70, 210), (255, 255, 255), (245, 215, 40)], np.uint8)
    ring = np.floor((rr - 60) / 70).astype(int)
    n = np.where(ring % 2 == 0, 20, 28)
    ph = (th * n) % 1.0
    seg = np.floor(ph * 4).astype(int) % 4
    seg = np.where(ring % 2 == 0, seg, 3 - seg)
    img = pal[seg]
    mask = (rr >= 60) & (rr < 60 + 70 * 6)
    base = np.full((H, W, 3), 150, np.uint8); base[mask] = img[mask]
    cv2.circle(base, (CX, cy), 8, (220, 30, 30), -1, cv2.LINE_AA)
    def draw(t):
        f = base.copy()
        show(f, ts('THIS IMAGE IS|*NOT MOVING*', 92), CX, 230, t, 0, 6.0, anim='none')
        show(f, ts("IT'S A STILL PICTURE.|LOOK AROUND IT...", 76), CX, 230, t, 6.0, 10.0)
        show(f, ts('STILL SPINNING?|*COMMENT* BELOW', 82), CX, 230, t, 10.0, 12.6)
        show(f, ts('THIS IMAGE IS|*NOT MOVING*', 92), CX, 230, t, 12.6, anim='none')
        return f
    ev = [(6.0, 'pop', 0.9), (10.0, 'pop', 0.9)] + [(float(x), 'tock', 0.35) for x in range(1, 13)]
    return finish(plat, D, draw, ev, 44, 'SEND THIS TO SOMEONE WHO SAYS IT MOVES')

# 25 Shepard tables
def make_tables(plat):
    D = 14.0
    u = np.array([250.0, -95.0]); v = np.array([-70.0, -62.0])
    P = np.array([[0, 0], u, u + v, v]); P = P - P.mean(0)
    def rot(a):
        c, s_ = np.cos(a), np.sin(a); return np.array([[c, -s_], [s_, c]])
    A, B = np.array([CX, 660.0]), np.array([CX, 1170.0])
    topA = P + A; topB = P @ rot(np.pi / 2).T + B
    bg = plain((16, 18, 28))
    def table(f, top, col):
        pts = top.astype(np.int32)
        low = top[np.argsort(top[:, 1])[-3:]]
        for p in low:
            cv2.line(f, (int(p[0]), int(p[1])), (int(p[0]), int(p[1] + 120)), (150, 110, 70), 14, cv2.LINE_AA)
        cv2.fillPoly(f, [pts], col, cv2.LINE_AA)
        cv2.polylines(f, [pts], True, (60, 40, 25), 5, cv2.LINE_AA)
    base = bg.copy(); table(base, topA, (200, 145, 90)); table(base, topB, (200, 145, 90))
    hook = ts('WHICH TABLE TOP|IS *LONGER*?', 88)
    def draw(t):
        f = base.copy()
        if 6.5 <= t < 11.0:
            p = ease_io((t - 6.5) / 1.6)
            cur = P @ rot(np.pi / 2 * p).T + (A * (1 - p) + B * p)
            cv2.polylines(f, [cur.astype(np.int32)], True, YELLOW, 7, cv2.LINE_AA)
            cv2.polylines(f, [topA.astype(np.int32)], True, YELLOW, 3, cv2.LINE_AA)
        show(f, hook, CX, 290, t, 0, 6.0, anim='none')
        show(f, ts('TOP OR BOTTOM?', 64), CX, 930, t, 2.0, 6.0)
        show(f, ts('WATCH...', 88), CX, 290, t, 6.0, 8.2)
        show(f, ts("THEY'RE THE|*EXACT SAME* SHAPE", 88), CX, 290, t, 8.2, 11.0)
        show(f, ts('YOUR BRAIN|GOT FOOLED', 88), CX, 290, t, 11.0, 12.8)
        show(f, hook, CX, 290, t, 12.8, anim='none')
        return f
    ev = [(2.0, 'pop', 0.9), (3.0, 'tock', 0.5), (4.0, 'tock', 0.5), (5.0, 'tock', 0.5), (6.0, 'pop', 0.9), (6.5, 'whoosh', 0.9), (8.2, 'ding', 1.0), (11.0, 'pop', 1.0)]
    return finish(plat, D, draw, ev, 50, 'SEND THIS TO SOMEONE WHO SAID TOP')

# 26 Kanizsa
def make_kanizsa(plat):
    D = 14.0; c = np.array([CX, 900.0]); Rv = 300; rd = 85
    verts = [c + Rv * np.array([np.sin(a), -np.cos(a)]) for a in (0, 2 * np.pi / 3, 4 * np.pi / 3)]
    inv = [c + Rv * 0.95 * np.array([np.sin(a), -np.cos(a)]) for a in (np.pi, np.pi + 2 * np.pi / 3, np.pi + 4 * np.pi / 3)]
    bg = plain((235, 235, 240))
    def frame(close):
        f = bg.copy()
        for i in range(3):
            a, b = inv[i], inv[(i + 1) % 3]
            for p, q in ((a, b), (b, a)):
                e = p + (q - p) * 0.28
                cv2.line(f, tuple(p.astype(int)), tuple(e.astype(int)), (20, 20, 20), 8, cv2.LINE_AA)
        for vtx in verts:
            ang = np.degrees(np.arctan2(*(c - vtx)[::-1]))
            cv2.ellipse(f, tuple(vtx.astype(int)), (rd, rd), 0, ang + 30 * (1 - close), ang + 360 - 30 * (1 - close), (20, 20, 20), -1, cv2.LINE_AA)
            if close >= 1: cv2.circle(f, tuple(vtx.astype(int)), rd, (20, 20, 20), -1, cv2.LINE_AA)
        return f
    open_f = frame(0)
    hook = ts('HOW MANY *TRIANGLES*|DO YOU SEE?', 86)
    def draw(t):
        if t < 6.5 or t >= 12.6: f = open_f.copy()
        elif t < 11.0: f = frame(ease_io((t - 6.5) / 1.0))
        else: f = frame(1 - ease_io((t - 11.0) / 0.6))
        show(f, hook, CX, 290, t, 0, 6.5, anim='none')
        show(f, ts('1? 2?', 70, fill=(40, 40, 50), stroke=0), CX, 1330, t, 2.5, 6.5)
        show(f, ts('THE ANSWER IS...', 88), CX, 290, t, 6.5, 7.6)
        show(f, ts('*ZERO.*', 140), CX, 290, t, 7.6, 9.2, anim='slam')
        show(f, ts('YOUR BRAIN|DREW THEM', 88), CX, 290, t, 9.2, 12.6)
        show(f, hook, CX, 290, t, 12.6, anim='none')
        return f
    ev = [(2.5, 'pop', 0.8)] + [(float(x), 'tock', 0.5) for x in range(3, 7)] + [(6.5, 'riser', 0.9), (7.6, 'boom', 1), (9.2, 'pop', 1)]
    return finish(plat, D, draw, ev, 48, 'SEND THIS TO SOMEONE WHO SAID 2')

# 27 Ouchi floating circle
def make_ouchi(plat):
    D = 13.0; cy = 900; R = 230
    yy, xx = np.mgrid[0:H, 0:W]
    bgp = (((xx // 44) + (yy // 11)) % 2).astype(np.uint8)
    inp = (((yy // 44) + (xx // 11)) % 2).astype(np.uint8)
    inside = (xx - CX) ** 2 + (yy - cy) ** 2 < R * R
    pat = np.where(inside, inp, bgp) * 245 + 5
    base = np.repeat(pat[..., None], 3, 2).astype(np.uint8)
    base[:440] = (base[:440] * 0.25).astype(np.uint8)
    def draw(t):
        f = base.copy()
        show(f, ts('MOVE YOUR EYES|AROUND THE *CIRCLE*', 82), CX, 260, t, 0, 6.0, anim='none')
        show(f, ts('IT LOOKS LIKE|IT\'S *FLOATING*', 88), CX, 260, t, 6.0, 9.5)
        show(f, ts('NOTHING IS MOVING.|*COMMENT* IF IT FLOATS', 74), CX, 260, t, 9.5, 11.8)
        show(f, ts('MOVE YOUR EYES|AROUND THE *CIRCLE*', 82), CX, 260, t, 11.8, anim='none')
        return f
    ev = [(6.0, 'pop', 0.9), (9.5, 'pop', 0.9)] + [(float(x), 'tock', 0.35) for x in range(1, 12)]
    return finish(plat, D, draw, ev, 46, 'SEND THIS TO SOMEONE & ASK IF IT FLOATS')

# 28 stare test sunset
def make_stare3(plat):
    D = 29.5; w = h = 900; S = 2; W2, H2 = w * S, h * S
    im = Image.new('RGB', (W2, H2)); d = ImageDraw.Draw(im)
    for y in range(int(H2 * 0.55)):
        k = y / (H2 * 0.55); d.line([(0, y), (W2, y)], fill=tuple(int(a + (b - a) * k) for a, b in zip((250, 120, 40), (255, 205, 90))))
    d.ellipse([0.38 * W2, 0.30 * H2, 0.62 * W2, 0.54 * H2], fill=(255, 245, 120))
    d.polygon([(0, 0.55 * H2), (0.22 * W2, 0.30 * H2), (0.45 * W2, 0.55 * H2)], fill=(120, 50, 150))
    d.polygon([(0.40 * W2, 0.55 * H2), (0.70 * W2, 0.24 * H2), (W2, 0.55 * H2)], fill=(95, 40, 130))
    d.rectangle([0, 0.55 * H2, W2, H2], fill=(20, 110, 200))
    for x0 in (0.05, 0.18, 0.80, 0.92):
        d.polygon([(x0 * W2, 0.80 * H2), ((x0 + 0.05) * W2, 0.56 * H2), ((x0 + 0.10) * W2, 0.80 * H2)], fill=(20, 150, 60))
    img = np.array(im.resize((w, h), Image.LANCZOS)).astype(np.float32)
    inv = 255 - img
    lum = img @ np.array([0.299, 0.587, 0.114], np.float32); lum = np.clip((lum - lum.mean()) * 1.15 + 128, 0, 255)
    gray = np.repeat(lum[..., None], 3, 2)
    m = Image.new('L', (w * 3, h * 3), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, w * 3 - 1, h * 3 - 1], 120, fill=255)
    mask = np.array(m.resize((w, h), Image.LANCZOS)).astype(np.float32)[..., None] / 255
    X, Y = CX - w // 2, 490
    def base(pic):
        f = np.zeros((H, W, 3), np.uint8); f[Y:Y + h, X:X + w] = (pic * mask).astype(np.uint8)
        cc = (int((X + w / 2) * 16), int((Y + h / 2) * 16))
        cv2.circle(f, cc, 15 * 16, (255, 255, 255), -1, cv2.LINE_AA, 4); cv2.circle(f, cc, 10 * 16, (0, 0, 0), -1, cv2.LINE_AA, 4)
        return f
    Bi, Bg = base(inv), base(gray)
    def draw(t):
        if t < 20:
            f = Bi.copy()
            show(f, ts('STARE AT THE *DOT*|FOR 20 SECONDS', 76), CX, 300, t, 0, anim='none')
            show(f, ts(str(20 - int(t)), 64, fill=YELLOW), CX, 448, t, 0, anim='none')
        else:
            f = Bg.copy()
            show(f, ts('KEEP STARING|AT THE DOT...', 76), CX, 330, t, 20, 25.5, anim='none')
            show(f, ts('DID THE SUNSET|TURN *COLOR*?', 92), CX, 330, t, 25.5)
        return f
    ev = [(float(x), 'tick' if x % 2 == 0 else 'tock', 0.8 if x < 15 else 1.2) for x in range(1, 20)] + [(20.0, 'shimmer', 1.0), (25.5, 'pop', 1.0)]
    return finish(plat, D, draw, ev, 55, 'SEND THIS TO A FRIEND & MAKE THEM TRY IT')

# 29 leetspeak
def make_leet(plat):
    D = 15.0
    lines = ['7H15 M3554G3', '53RV35 70 PR0V3', 'H0W 0UR M1ND5', 'C4N D0', '4M4Z1NG 7H1NG5!']
    plain_txt = 'THIS MESSAGE SERVES TO PROVE HOW OUR MINDS CAN DO AMAZING THINGS!'
    table = str.maketrans('7105342', 'TIOSEAZ'.replace('Z', 'A'))
    dec = ' '.join(lines).translate(str.maketrans({'7': 'T', '1': 'I', '0': 'O', '5': 'S', '3': 'E', '4': 'A'}))
    assert dec == plain_txt, dec
    bg = plain((14, 16, 26))
    block = [text_sprite(l, 84, fname='black', fill=WHITE, stroke=0, maxw=900) for l in lines]
    T0, T1 = 0.5, 7.5
    def draw(t):
        f = bg.copy()
        for i, b in enumerate(block): blit(f, b, CX, 640 + i * 110)
        if t < T1:
            show(f, ts('CAN YOU|*READ* THIS?', 96), CX, 270, t, 0, anim='none'); timer_bar(f, t, T0, T1, y=425)
        elif t < 13.4:
            show(f, ts('YOUR BRAIN|*DECODED* IT', 92, accent=GREEN), CX, 290, t, T1, anim='slam')
            show(f, ts(plain_txt, 50, fname='black', fill=GREEN, maxw=760), CX, 1270, t, 8.4)
            show(f, ts('COMMENT HOW FAST YOU READ IT', 40, fname='black', fill=(180, 185, 200)), CX, 1420, t, 10.2)
        else:
            show(f, ts('CAN YOU|*READ* THIS?', 96), CX, 270, t, 13.4, anim='none')
        return f
    ev = countdown_ev(T0, 7, 5) + [(T1, 'boom', 1), (8.4, 'ding', 0.9), (10.2, 'pop', 0.8)]
    return finish(plat, D, draw, ev, 52, 'SEND THIS TO A FRIEND & TIME THEM')

# 30 straw holes
def make_straw(plat):
    D = 14.0; cx, y0, y1, rw = CX, 600, 1250, 70
    bg = plain((18, 20, 34))
    base = bg.copy()
    for i, y in enumerate(range(y0, y1, 60)):
        cv2.rectangle(base, (cx - rw, y), (cx + rw, min(y + 60, y1)), (235, 60, 70) if i % 2 == 0 else (245, 245, 245), -1)
    cv2.ellipse(base, (cx, y1), (rw, 22), 0, 0, 180, (200, 50, 60), -1, cv2.LINE_AA)
    cv2.ellipse(base, (cx, y0), (rw, 22), 0, 0, 360, (245, 245, 245), -1, cv2.LINE_AA)
    cv2.ellipse(base, (cx, y0), (rw - 14, 14), 0, 0, 360, (20, 20, 25), -1, cv2.LINE_AA)
    hook = ts('HOW MANY *HOLES*|DOES A STRAW HAVE?', 84)
    def draw(t):
        f = base.copy()
        show(f, hook, CX, 290, t, 0, 7.0, anim='none')
        show(f, ts('0, 1 OR 2?', 84), CX, 1380, t, 2.5, 7.0)
        show(f, ts('MATHEMATICIANS SAY...', 80), CX, 290, t, 7.0, 8.2)
        show(f, ts('*ONE.*', 150), CX, 290, t, 8.2, 12.6, anim='slam')
        show(f, ts('ONE HOLE THAT GOES|ALL THE WAY THROUGH', 52, fname='black', fill=(200, 205, 220)), CX, 1380, t, 9.0, 12.6)
        show(f, hook, CX, 290, t, 12.6, anim='none')
        return f
    ev = [(2.5, 'pop', 0.8)] + [(float(x), 'tock', 0.5) for x in range(3, 7)] + [(7.0, 'riser', 0.9), (8.2, 'boom', 1.0), (9.0, 'pop', 0.8)]
    return finish(plat, D, draw, ev, 50, 'SEND THIS TO SOMEONE WHO SAID 2')

VIDEOS = {
    '21 Odd Color': (make_oddcolor, [1, 9, 11]),
    '22 Count the Cubes': (make_cubes, [1, 4, 7, 11]),
    '23 Next Number': (make_nextnum, [1, 10.5]),
    '24 Spinning Rings': (make_rings, [1, 8]),
    '25 Two Tables': (make_tables, [1, 3, 7.2, 9]),
    '26 Hidden Triangle': (make_kanizsa, [1, 3, 8, 10]),
    '27 Floating Circle': (make_ouchi, [1, 7]),
    '28 Stare Test Sunset': (make_stare3, [2, 22]),
    '29 Read This': (make_leet, [1, 10.5]),
    '30 Straw Holes': (make_straw, [1, 3, 10]),
}

if __name__ == '__main__':
    mode = sys.argv[1]; names = sys.argv[2:] or list(VIDEOS)
    os.makedirs('out4', exist_ok=True); os.makedirs('stills4', exist_ok=True)
    for n in names:
        mk, times = VIDEOS[n]
        if mode == 'stills':
            dur, draw, _ = mk('tt'); stills('stills4/' + n.replace(' ', '_'), draw, times + [dur - 1.0])
        else:
            for plat, label in (('yt', 'YouTube Shorts'), ('tt', 'TikTok')):
                dur, draw, audio = mk(plat)
                render(f'out4/{n} - {label}.mp4', dur, draw, audio)
                print('done', n, label, round(dur, 1), flush=True)
