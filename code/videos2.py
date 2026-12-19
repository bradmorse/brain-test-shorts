import sys, os
import numpy as np, cv2
from PIL import Image, ImageDraw
from engine import *
from videos import TT_EXTRA, ts, top_band

def tail(plat, D, ev, cta):
    dur = D + (TT_EXTRA if plat == 'tt' else 0)
    if plat == 'tt':
        ev = ev + [(D + 0.12, 'pop', 1.0)]
    return dur, ev

# ---------------------------------------------------------------- 06 lilac chaser
def make_lilac(plat):
    D = 20.5
    cx, cy, R, rr = CX, 880, 290, 44
    base = np.full((H, W, 3), 182, np.uint8)
    # one blurred disc layer per missing position
    disc = np.zeros((H, W), np.float32)
    pos = [(cx + R * np.sin(2 * np.pi * i / 12), cy - R * np.cos(2 * np.pi * i / 12)) for i in range(12)]
    layers = []
    for i, (x, y) in enumerate(pos):
        m = np.zeros((H, W), np.float32)
        cv2.circle(m, (int(x), int(y)), rr, 1.0, -1, cv2.LINE_AA)
        layers.append(cv2.GaussianBlur(m, (0, 0), 17))
    full = sum(layers)
    lilac = np.array([214, 112, 214], np.float32)
    frames = []
    for k in range(12):
        a = np.clip(full - layers[k], 0, 1)[..., None]
        f = (base * (1 - a) + lilac * a).astype(np.uint8)
        cv2.line(f, (cx - 22, cy), (cx + 22, cy), (0, 0, 0), 5, cv2.LINE_AA)
        cv2.line(f, (cx, cy - 22), (cx, cy + 22), (0, 0, 0), 5, cv2.LINE_AA)
        frames.append(f)
    hook = ts('STARE AT THE *CROSS*|DON\'T MOVE YOUR EYES', 78)
    gone = ts('THE PINK DOTS VANISH...|AND A *GREEN* DOT APPEARS', 70, accent=GREEN)
    look = ts('LOOK AWAY: THEY\'RE|ALL STILL *PINK*', 78, accent=(230, 120, 230))
    def draw(t):
        f = frames[int(t / 0.1) % 12].copy()
        if t < 15:
            show(f, hook, CX, 290, t, 0, anim='none')
            show(f, ts(str(15 - int(t)), 62, fill=YELLOW), CX, 440, t, 0, anim='none')
        elif t < 18.3:
            show(f, gone, CX, 300, t, 15)
        else:
            show(f, look, CX, 300, t, 18.3)
        if plat == 'tt':
            end_card(f, t, D, 'SEND THIS TO SOMEONE & ASK WHAT COLOR THEY SAW')
        return f
    ev = [(float(s), 'tick' if s % 2 == 0 else 'tock', 0.7 if s < 11 else 1.1) for s in range(1, 15)]
    ev += [(15.0, 'shimmer', 1.0), (18.3, 'pop', 1.0)]
    dur, ev = tail(plat, D, ev, '')
    return dur, draw, mix(dur, ev, 52, 0.09)

# ---------------------------------------------------------------- 07 count the squares
def make_squares_count(plat):
    D = 15.0
    n, side = 4, 680
    gx, gy = CX - side // 2, 870 - side // 2
    cell = side / n
    bg = np.zeros((H, W, 3), np.uint8); bg[:] = (16, 20, 38)
    grid = bg.copy()
    for i in range(n + 1):
        p = int(round(i * cell))
        cv2.rectangle(grid, (gx + p - 5, gy - 5), (gx + p + 5, gy + side + 5), (240, 240, 245), -1)
        cv2.rectangle(grid, (gx - 5, gy + p - 5), (gx + side + 5, gy + p + 5), (240, 240, 245), -1)
    hook = ts('HOW MANY *SQUARES*|DO YOU SEE?', 88)
    hint = ts('(HINT: IT\'S NOT 16)', 54, fname='black', fill=(200, 205, 220))
    count = ts("LET'S COUNT...", 84)
    ans = ts('THE ANSWER IS *30*', 88)
    stages = [(6.5, 1, '16'), (8.0, 2, '16 + 9'), (9.5, 3, '16 + 9 + 4'), (10.7, 4, '16 + 9 + 4 + 1')]
    def highlight(f, k, t, t0, t1):
        subs = [(r, c) for r in range(n - k + 1) for c in range(n - k + 1)]
        if k == 1:
            idx = subs
        else:
            step = (t1 - t0) / len(subs)
            idx = [subs[min(len(subs) - 1, int((t - t0) / step))]]
        ov = f.copy()
        for r, c in idx:
            x0, y0 = int(gx + c * cell), int(gy + r * cell)
            x1, y1 = int(gx + (c + k) * cell), int(gy + (r + k) * cell)
            cv2.rectangle(ov, (x0 + 6, y0 + 6), (x1 - 6, y1 - 6), YELLOW, -1)
        f[:] = cv2.addWeighted(ov, 0.35, f, 0.65, 0)
        for r, c in idx:
            x0, y0 = int(gx + c * cell), int(gy + r * cell)
            x1, y1 = int(gx + (c + k) * cell), int(gy + (r + k) * cell)
            cv2.rectangle(f, (x0, y0), (x1, y1), YELLOW, 8, cv2.LINE_AA)
    def draw(t):
        f = grid.copy()
        for i, (t0, k, label) in enumerate(stages):
            t1 = stages[i + 1][0] if i + 1 < len(stages) else 11.5
            if t0 <= t < t1:
                highlight(f, k, t, t0, t1)
        show(f, hook, CX, 290, t, 0, 6.5, anim='none')
        show(f, hint, CX, 1320, t, 3.2, 6.5)
        show(f, count, CX, 290, t, 6.5, 11.5)
        for i, (t0, k, label) in enumerate(stages):
            t1 = stages[i + 1][0] if i + 1 < len(stages) else 11.5
            show(f, ts(label, 76, fill=YELLOW), CX, 1320, t, t0, t1)
        show(f, ts('16 + 9 + 4 + 1 = *30*', 76, accent=GREEN), CX, 1320, t, 11.5, 13.6)
        show(f, ans, CX, 290, t, 11.5, 13.6, anim='slam')
        show(f, hook, CX, 290, t, 13.6, anim='none')
        if plat == 'tt':
            end_card(f, t, D, 'SEND THIS TO SOMEONE WHO SAID 16')
        return f
    ev = [(float(s), 'tock', 0.6) for s in range(1, 7)] + [(3.2, 'pop', 0.8)]
    ev += [(6.5, 'pop', 1.0), (8.0, 'pop', 1.0), (9.5, 'pop', 1.0), (10.7, 'pop', 1.0), (11.5, 'boom', 1.0)]
    ev += [(8.0 + 0.167 * i, 'tick', 0.5) for i in range(9)] + [(9.5 + 0.3 * i, 'tick', 0.5) for i in range(4)]
    dur, ev = tail(plat, D, ev, '')
    return dur, draw, mix(dur, ev, 50, 0.10)

# ---------------------------------------------------------------- 08 stroop
def make_stroop(plat):
    D = 15.5
    C = {'RED': (240, 60, 60), 'BLUE': (70, 130, 255), 'GREEN': (60, 205, 95), 'YELLOW': (250, 215, 50),
         'PURPLE': (175, 95, 245), 'ORANGE': (255, 145, 30)}
    seq = [('BLUE', 'RED'), ('GREEN', 'PURPLE'), ('RED', 'YELLOW'), ('YELLOW', 'BLUE'), ('ORANGE', 'GREEN'),
           ('PURPLE', 'ORANGE'), ('GREEN', 'RED'), ('RED', 'BLUE'), ('BLUE', 'YELLOW'), ('YELLOW', 'PURPLE')]
    assert all(w != c for w, c in seq)
    bg = np.zeros((H, W, 3), np.uint8); bg[:] = (14, 14, 20)
    hook = ts('SAY THE *COLOR*|NOT THE WORD', 92)
    score = ts('HOW MANY DID YOU|GET RIGHT?', 88)
    cmt = ts('COMMENT YOUR SCORE', 60, fname='black', fill=(205, 210, 222))
    step, t0 = 1.2, 0.0
    def draw(t):
        f = bg.copy()
        i = int((t - t0) / step)
        if t < 12.0:
            show(f, hook, CX, 290, t, 0, anim='none')
            if 0 <= i < len(seq):
                w, c = seq[i]
                show(f, ts(w, 230, fill=C[c], stroke=6), CX, 880, t, t0 + i * step, anim='none' if i == 0 else 'pop', d=0.16)
                show(f, ts(f'{i + 1}/10', 46, fname='black', fill=(150, 155, 170)), CX, 1180, t, 0, anim='none')
        elif t < 14.3:
            show(f, score, CX, 290, t, 12.0)
            show(f, cmt, CX, 880, t, 12.4)
        else:
            show(f, hook, CX, 290, t, 14.3, anim='none')
            w, c = seq[0]
            show(f, ts(w, 230, fill=C[c], stroke=6), CX, 880, t, 14.3, anim='none')
        if plat == 'tt':
            end_card(f, t, D, 'SEND THIS TO A FRIEND & COMPARE SCORES')
        return f
    ev = [(t0 + i * step, 'tick', 0.9) for i in range(1, 10)] + [(12.0, 'ding', 1.0), (12.4, 'pop', 0.9)]
    dur, ev = tail(plat, D, ev, '')
    return dur, draw, mix(dur, ev, 55, 0.10)

# ---------------------------------------------------------------- 09 spot the difference
def scene(variant):
    w, h, S = 760, 460, 2
    W2, H2 = w * S, h * S
    im = Image.new('RGB', (W2, H2), (60, 170, 80)); d = ImageDraw.Draw(im)
    hz = int(H2 * 0.6)
    for y in range(hz):
        k = y / hz
        d.line([(0, y), (W2, y)], fill=tuple(int(a + (b - a) * k) for a, b in zip((90, 165, 245), (175, 220, 255))))
    d.ellipse([0.78 * W2, 0.08 * H2, 0.92 * W2, 0.31 * H2], fill=(255, 210, 40))
    d.ellipse([0.06 * W2, 0.10 * H2, 0.24 * W2, 0.22 * H2], fill=(255, 255, 255))
    d.ellipse([0.16 * W2, 0.06 * H2, 0.32 * W2, 0.19 * H2], fill=(255, 255, 255))
    if variant == 0:  # difference 1: second cloud
        d.ellipse([0.46 * W2, 0.16 * H2, 0.62 * W2, 0.27 * H2], fill=(255, 255, 255))
    d.ellipse([-0.2 * W2, 0.5 * H2, 0.7 * W2, 1.4 * H2], fill=(75, 185, 85))
    # house
    d.rectangle([0.38 * W2, 0.42 * H2, 0.62 * W2, 0.78 * H2], fill=(235, 225, 205))
    d.polygon([(0.35 * W2, 0.43 * H2), (0.50 * W2, 0.24 * H2), (0.65 * W2, 0.43 * H2)], fill=(185, 55, 45))
    door = (120, 70, 35) if variant == 0 else (40, 90, 190)  # difference 2: door colour
    d.rectangle([0.47 * W2, 0.60 * H2, 0.53 * W2, 0.78 * H2], fill=door)
    d.rectangle([0.40 * W2, 0.50 * H2, 0.45 * W2, 0.58 * H2], fill=(120, 190, 240))
    d.rectangle([0.55 * W2, 0.50 * H2, 0.60 * W2, 0.58 * H2], fill=(120, 190, 240))
    # tree
    d.rectangle([0.12 * W2, 0.55 * H2, 0.16 * W2, 0.82 * H2], fill=(110, 70, 40))
    d.ellipse([0.05 * W2, 0.34 * H2, 0.23 * W2, 0.64 * H2], fill=(35, 130, 55))
    apples = [(0.10, 0.44), (0.17, 0.40), (0.14, 0.53)] if variant == 0 else [(0.10, 0.44), (0.17, 0.40)]  # difference 3
    for ax, ay in apples:
        d.ellipse([(ax - 0.012) * W2, (ay - 0.02) * H2, (ax + 0.012) * W2, (ay + 0.02) * H2], fill=(225, 35, 35))
    for fx in (0.72, 0.78, 0.84, 0.90):
        d.ellipse([fx * W2, 0.82 * H2, (fx + 0.03) * W2, 0.87 * H2], fill=(250, 110, 180))
    return np.array(im.resize((w, h), Image.LANCZOS))

def make_spot(plat):
    D = 16.5
    A, B = scene(0), scene(1)
    w, h = 760, 460
    X, YA, YB = CX - w // 2, 450, 945
    bg = np.zeros((H, W, 3), np.uint8); bg[:] = (14, 18, 32)
    base = bg.copy(); base[YA:YA + h, X:X + w] = A; base[YB:YB + h, X:X + w] = B
    for y0 in (YA, YB):
        cv2.rectangle(base, (X - 3, y0 - 3), (X + w + 2, y0 + h + 2), (240, 240, 245), 3)
    diffs = [((0.54, 0.215), 70), ((0.50, 0.69), 55), ((0.14, 0.53), 40)]
    hook = ts('FIND *3* DIFFERENCES', 90)
    sub = ts('IN 12 SECONDS', 50, fname='black', fill=(205, 210, 222))
    found = ts('DID YOU FIND|ALL *3*?', 90)
    T0, T1 = 0.3, 12.3
    def draw(t):
        f = base.copy()
        if t < T1:
            show(f, hook, CX, 262, t, 0, anim='none')
            show(f, sub, CX, 352, t, 0, anim='none')
            rem = 1 - clip01((t - T0) / (T1 - T0))
            cv2.rectangle(f, (X, 405), (X + w, 419), (48, 54, 78), -1)
            cv2.rectangle(f, (X, 405), (X + int(w * rem), 419), RED if rem * 12 < 3 else YELLOW, -1)
        else:
            for i, ((fx, fy), r) in enumerate(diffs):
                ti = T1 + 0.5 * i
                if t >= ti:
                    p = clip01((t - ti) / 0.25); rad = int(r * (0.6 + 0.4 * ease_back(p)))
                    for y0 in (YA, YB):
                        cv2.circle(f, (int((X + fx * w) * 16), int((y0 + fy * h) * 16)), rad * 16, RED, 7, cv2.LINE_AA, 4)
            show(f, found, CX, 300, t, T1)
        if plat == 'tt':
            end_card(f, t, D, 'SAVE THIS & TEST YOUR FRIENDS')
        return f
    ev = [(T0 + s, 'tick' if s % 2 == 0 else 'tock', 0.8) for s in range(0, 9)]
    ev += [(T0 + 9 + k * 0.5, 'tick', 1.1) for k in range(6)]
    ev += [(T1 + 0.5 * i, 'ding', 0.8) for i in range(3)] + [(T1, 'pop', 0.9)]
    dur, ev = tail(plat, D, ev, '')
    return dur, draw, mix(dur, ev, 52, 0.10)

# ---------------------------------------------------------------- 10 ebbinghaus
def make_circles(plat):
    D = 14.0
    OR = (255, 140, 30); GR = (150, 160, 185)
    top, bot, r = (CX, 690), (CX, 1180), 62
    big = [(top[0] + 185 * np.cos(a), top[1] + 185 * np.sin(a)) for a in np.linspace(0, 2 * np.pi, 7)[:-1] + np.pi / 6]
    small = [(bot[0] + 108 * np.cos(a), bot[1] + 108 * np.sin(a)) for a in np.linspace(0, 2 * np.pi, 9)[:-1]]
    bg = np.zeros((H, W, 3), np.uint8); bg[:] = (14, 14, 22)
    def circ(f, c, rad, col):
        cv2.circle(f, (int(c[0] * 16), int(c[1] * 16)), int(rad * 16), col, -1, cv2.LINE_AA, 4)
    sur = np.zeros_like(bg)
    for c in big: circ(sur, c, 80, GR)
    for c in small: circ(sur, c, 26, GR)
    smask = (sur.max(2) > 0).astype(np.float32)[..., None]
    sur_f = sur.astype(np.float32)
    hook = ts('WHICH ORANGE CIRCLE|IS *BIGGER*?', 88)
    sub = ts('TOP OR BOTTOM?', 64)
    watch = ts('WATCH...', 88)
    same = ts("THEY'RE THE|*EXACT SAME* SIZE", 88)
    still = ts('STILL LOOKS|DIFFERENT, RIGHT?', 88)
    def draw(t):
        f = bg.copy()
        if t < 10.5: k = 1 - ease_io((t - 6.4) / 0.7)
        else: k = ease_io((t - 10.5) / 0.7)
        if k > 0:
            f = (f * (1 - smask * k) + sur_f * smask * k).astype(np.uint8)
        circ(f, top, r, OR); circ(f, bot, r, OR)
        g = clip01((t - 7.3) / 0.5) * (1 - clip01((t - 10.3) / 0.3))
        if g > 0:
            ov = f.copy()
            for x in (CX - r, CX + r):
                cv2.line(ov, (x, top[1] - 120), (x, bot[1] + 120), (255, 255, 255), 4, cv2.LINE_AA)
            f = cv2.addWeighted(ov, g, f, 1 - g, 0)
        show(f, hook, CX, 290, t, 0, 6.0, anim='none')
        show(f, sub, CX, 1003, t, 2.0, 6.0)
        show(f, watch, CX, 290, t, 6.0, 7.8)
        show(f, same, CX, 290, t, 7.8, 10.8)
        show(f, still, CX, 290, t, 10.8, 12.8)
        show(f, hook, CX, 290, t, 12.8, anim='none')
        if plat == 'tt':
            end_card(f, t, D, 'SEND THIS TO SOMEONE WHO SAID BOTTOM')
        return f
    ev = [(2.0, 'pop', 0.9)] + [(float(s), 'tock', 0.5) for s in range(3, 6)]
    ev += [(6.0, 'pop', 0.9), (6.4, 'whoosh', 0.9), (7.8, 'ding', 1.0), (10.5, 'whoosh', 0.7), (10.8, 'pop', 1.0)]
    dur, ev = tail(plat, D, ev, '')
    return dur, draw, mix(dur, ev, 48, 0.10)

VIDEOS = {
    '06 Pink Dots': (make_lilac, [1, 14.5, 16, 19.5]),
    '07 Count the Squares': (make_squares_count, [1, 4, 8.5, 12]),
    '08 Say the Color': (make_stroop, [0.5, 5.0, 13, 14.8]),
    '09 Spot the Difference': (make_spot, [1, 11, 13.8, 15]),
    '10 Bigger Circle': (make_circles, [1, 3, 8.5, 11.5]),
}

if __name__ == '__main__':
    mode = sys.argv[1]
    names = sys.argv[2:] or list(VIDEOS)
    os.makedirs('out2', exist_ok=True); os.makedirs('stills2', exist_ok=True)
    for n in names:
        mk, times = VIDEOS[n]
        if mode == 'stills':
            dur, draw, _ = mk('tt')
            stills('stills2/' + n.replace(' ', '_'), draw, times + [dur - 1.0])
        else:
            for plat, label in (('yt', 'YouTube Shorts'), ('tt', 'TikTok')):
                dur, draw, audio = mk(plat)
                render(f'out2/{n} - {label}.mp4', dur, draw, audio)
                print('done', n, label, round(dur, 1), flush=True)
