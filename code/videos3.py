import sys, os
import numpy as np, cv2
from PIL import Image, ImageDraw
from engine import *
from videos import ts

def plain(col):
    f = np.zeros((H, W, 3), np.uint8); f[:] = col; return f

def guides(f, xs, y0, y1, g):
    if g <= 0: return f
    ov = f.copy()
    for x in xs:
        cv2.line(ov, (int(x), int(y0)), (int(x), int(y1)), (255, 80, 80), 4, cv2.LINE_AA)
    return cv2.addWeighted(ov, g, f, 1 - g, 0)

def reveal_flow(f, t, hook, q_sub, sub_y, same_text, D_hook_back):
    show(f, hook, CX, 290, t, 0, 6.0, anim='none')
    if q_sub is not None: show(f, q_sub, CX, sub_y, t, 2.0, 6.0)
    show(f, ts('WATCH...', 88), CX, 290, t, 6.0, 7.8)
    show(f, same_text, CX, 290, t, 7.8, 10.8)
    show(f, ts('YOUR BRAIN|GOT FOOLED', 88), CX, 290, t, 10.8, D_hook_back)
    show(f, hook, CX, 290, t, D_hook_back, anim='none')

REVEAL_EV = [(2.0, 'pop', 0.9), (3.0, 'tock', 0.5), (4.0, 'tock', 0.5), (5.0, 'tock', 0.5),
             (6.0, 'pop', 0.9), (6.3, 'whoosh', 0.9), (7.8, 'ding', 1.0), (10.5, 'whoosh', 0.7), (10.8, 'pop', 1.0)]

def fade_k(t):
    return (1 - ease_io((t - 6.3) / 0.7)) if t < 10.5 else ease_io((t - 10.5) / 0.7)

# 11 Muller-Lyer
def make_mullerlyer(plat):
    D = 14.0; L = 520; ys = (650, 1100); x0, x1 = CX - L // 2, CX + L // 2
    bg = plain((14, 16, 26))
    def fins(f, y, outward, a):
        if a <= 0: return f
        ov = f.copy(); d = 90; dx, dy = d * np.cos(np.radians(40)), d * np.sin(np.radians(40))
        for x, s in ((x0, 1), (x1, -1)):
            sx = s if outward else -s
            for sy in (1, -1):
                cv2.line(ov, (x, y), (int(x + sx * dx), int(y + sy * dy)), (240, 240, 245), 12, cv2.LINE_AA)
        return cv2.addWeighted(ov, a, f, 1 - a, 0)
    hook = ts('WHICH LINE IS|*LONGER*?', 92)
    def draw(t):
        f = bg.copy(); k = fade_k(t)
        for y, out in ((ys[0], False), (ys[1], True)):
            cv2.line(f, (x0, y), (x1, y), (240, 240, 245), 12, cv2.LINE_AA)
            f = fins(f, y, out, k)
        f = guides(f, (x0, x1), ys[0] - 120, ys[1] + 120, clip01((t - 7.0) / 0.4) * (1 - clip01((t - 10.3) / 0.3)))
        reveal_flow(f, t, hook, ts('TOP OR BOTTOM?', 64), 875, ts("THEY'RE THE|*EXACT SAME* LENGTH", 88), 12.8)
        return f
    return D, draw, mix(D, REVEAL_EV, 50, 0.10)

# 19 Ponzo
def make_ponzo(plat):
    D = 14.0; apex, by = (CX, 380), 1420
    bg = plain((18, 16, 22))
    rails = bg.copy()
    for s in (-1, 1):
        cv2.line(rails, apex, (CX + s * 470, by), (150, 150, 160), 10, cv2.LINE_AA)
    for i in range(1, 16):
        y = apex[1] + (by - apex[1]) * (i / 15) ** 1.6
        hw = 470 * (y - apex[1]) / (by - apex[1])
        cv2.line(rails, (int(CX - hw), int(y)), (int(CX + hw), int(y)), (95, 80, 70), max(2, int(10 * (y - apex[1]) / (by - apex[1]))), cv2.LINE_AA)
    bars = (680, 1180); BL = 200
    hook = ts('WHICH YELLOW BAR|IS *LONGER*?', 88)
    def draw(t):
        k = fade_k(t)
        f = cv2.addWeighted(rails, k, bg, 1 - k, 0) if k < 1 else rails.copy()
        for y in bars:
            cv2.rectangle(f, (CX - BL // 2, y - 14), (CX + BL // 2, y + 14), YELLOW, -1, cv2.LINE_AA)
        f = guides(f, (CX - BL // 2, CX + BL // 2), bars[0] - 90, bars[1] + 90, clip01((t - 7.0) / 0.4) * (1 - clip01((t - 10.3) / 0.3)))
        reveal_flow(f, t, hook, ts('TOP OR BOTTOM?', 64), 940, ts("THEY'RE THE|*EXACT SAME* LENGTH", 88), 12.8)
        return f
    return D, draw, mix(D, REVEAL_EV, 47, 0.10)

# 17 Poggendorff
def make_pogg(plat):
    D = 14.0; slope = np.tan(np.radians(30)); bx0, bx1 = CX - 90, CX + 90
    def yat(x): return 1150 - (x - 120) * slope
    true_y = yat(bx1); cands = {'A': true_y - 110, 'B': true_y, 'C': true_y + 110}
    bg = plain((16, 18, 30))
    hook = ts('WHICH LINE CONNECTS|TO THE *RED* ONE?', 82, accent=RED)
    ans = ts('IT\'S *B*', 110, accent=GREEN)
    def draw(t):
        f = bg.copy()
        cv2.line(f, (120, 1150), (bx0, int(yat(bx0))), RED, 9, cv2.LINE_AA)
        for lab, y in cands.items():
            col = GREEN if (lab == 'B' and t >= 7.8) else (90, 160, 255)
            x_end = 840
            cv2.line(f, (bx1, int(y)), (x_end, int(y - (x_end - bx1) * slope)), col, 9, cv2.LINE_AA)
            blit(f, ts(lab, 72, fill=col), x_end + 40, y - (x_end - bx1) * slope)
        k = fade_k(t)
        ov = f.copy(); cv2.rectangle(ov, (bx0, 470), (bx1, 1280), (150, 150, 165), -1)
        if t >= 6.3:
            cv2.line(f, (bx0, int(yat(bx0))), (bx1, int(true_y)), RED, 9, cv2.LINE_AA)
        f = cv2.addWeighted(ov, k, f, 1 - k, 0)
        show(f, hook, CX, 290, t, 0, 6.0, anim='none')
        show(f, ts('A, B OR C?', 64), CX, 1380, t, 2.0, 6.0)
        show(f, ts('WATCH...', 88), CX, 290, t, 6.0, 7.8)
        show(f, ans, CX, 290, t, 7.8, 10.8, anim='slam')
        show(f, ts('DID YOU|GET IT RIGHT?', 88), CX, 290, t, 10.8, 12.8)
        show(f, hook, CX, 290, t, 12.8, anim='none')
        return f
    return D, draw, mix(D, REVEAL_EV, 52, 0.10)

# 12 Count the triangles
def make_triangles(plat):
    D = 13.5; ax, ay, by, cy_ = CX, 470, 1250, 900; HW = 380
    def px(y, k): return CX + (y - ay) / (by - ay) * HW * k
    ks = [-1, -0.5, 0, 0.5, 1]
    base = plain((16, 20, 38))
    for k in ks: cv2.line(base, (ax, ay), (int(px(by, k)), by), (240, 240, 245), 8, cv2.LINE_AA)
    for y in (cy_, by): cv2.line(base, (int(px(y, -1)), y), (int(px(y, 1)), y), (240, 240, 245), 8, cv2.LINE_AA)
    tris = {y: [(i, j) for i in range(5) for j in range(i + 1, 5)] for y in (cy_, by)}
    assert sum(len(v) for v in tris.values()) == 20
    hook = ts('HOW MANY *TRIANGLES*|DO YOU SEE?', 86)
    stages = [(6.5, cy_, '10'), (8.0, by, '10 + 10')]
    def draw(t):
        f = base.copy()
        for i, (t0, y, lab) in enumerate(stages):
            t1 = stages[i + 1][0] if i + 1 < len(stages) else 9.5
            if t0 <= t < t1:
                lst = tris[y]; j = min(len(lst) - 1, int((t - t0) / ((t1 - t0) / len(lst))))
                a, b = lst[j]
                pts = np.array([[ax, ay], [px(y, ks[a]), y], [px(y, ks[b]), y]], np.int32)
                ov = f.copy(); cv2.fillPoly(ov, [pts], YELLOW, cv2.LINE_AA)
                f[:] = cv2.addWeighted(ov, 0.45, f, 0.55, 0)
                cv2.polylines(f, [pts], True, YELLOW, 7, cv2.LINE_AA)
                show(f, ts(lab, 76, fill=YELLOW), CX, 1340, t, t0, t1)
        show(f, hook, CX, 290, t, 0, 6.5, anim='none')
        show(f, ts('COUNT CAREFULLY...', 54, fname='black', fill=(200, 205, 220)), CX, 1340, t, 3.2, 6.5)
        show(f, ts("LET'S COUNT...", 84), CX, 290, t, 6.5, 9.5)
        show(f, ts('THE ANSWER IS *20*', 88), CX, 290, t, 9.5, 12.2, anim='slam')
        show(f, ts('10 + 10 = *20*', 76, accent=GREEN), CX, 1340, t, 9.5, 12.2)
        show(f, hook, CX, 290, t, 12.2, anim='none')
        return f
    ev = [(float(s), 'tock', 0.6) for s in range(1, 7)] + [(3.2, 'pop', 0.8), (6.5, 'pop', 1), (8.0, 'pop', 1), (9.5, 'boom', 1)]
    ev += [(6.5 + 0.15 * i, 'tick', 0.45) for i in range(10)] + [(8.0 + 0.15 * i, 'tick', 0.45) for i in range(10)]
    return D, draw, mix(D, ev, 50, 0.10)

# 13 Read out loud (repeated word)
def make_readaloud(plat):
    D = 13.5
    bg = plain((14, 14, 20))
    tri = np.array([[CX, 560], [CX - 330, 1150], [CX + 330, 1150]], np.int32)
    cv2.polylines(bg, [tri], True, YELLOW, 10, cv2.LINE_AA)
    fnt = font('anton', 96)
    lines = [('PARIS', 860), ('IN THE', 965), ('THE SPRING', 1070)]
    im = Image.fromarray(bg); d = ImageDraw.Draw(im)
    for txt, y in lines:
        d.text((CX, y), txt, font=fnt, anchor='mm', fill=(245, 245, 250))
    base = np.array(im)
    def span(line, word_idx):
        txt, y = lines[line]; ws = txt.split(); full = fnt.getlength(txt); x = CX - full / 2
        for i in range(word_idx): x += fnt.getlength(ws[i] + ' ')
        return int(x), int(x + fnt.getlength(ws[word_idx])), y
    marks = [span(1, 1), span(2, 0)]
    hook = ts('READ THIS|*OUT LOUD*', 96)
    def draw(t):
        f = base.copy()
        if t >= 7.0:
            for i, (xa, xb, y) in enumerate(marks):
                if t >= 7.0 + 0.4 * i and t < 12.2:
                    cv2.rectangle(f, (xa - 6, y + 50), (xb + 6, y + 60), RED, -1)
                    cv2.ellipse(f, ((xa + xb) // 2, y), ((xb - xa) // 2 + 26, 62), 0, 0, 360, RED, 6, cv2.LINE_AA)
        show(f, hook, CX, 290, t, 0, 5.5, anim='none')
        show(f, ts('READ IT AGAIN...', 88), CX, 290, t, 5.5, 7.0)
        show(f, ts('DID YOU SEE THE|SECOND *THE*?', 88, accent=RED), CX, 290, t, 7.0, 10.0)
        show(f, ts('YOUR BRAIN|SKIPPED IT', 88), CX, 290, t, 10.0, 12.2)
        show(f, hook, CX, 290, t, 12.2, anim='none')
        return f
    ev = [(float(s), 'tock', 0.5) for s in range(1, 5)] + [(5.5, 'pop', 1), (5.6, 'riser', 0.8), (7.0, 'boom', 0.9), (7.4, 'pop', 0.8), (10.0, 'pop', 1)]
    return D, draw, mix(D, ev, 50, 0.10)

# 20 Count the F's
def make_fs(plat):
    D = 15.0
    text = 'FINISHED FILES ARE THE RESULT OF YEARS OF SCIENTIFIC STUDY COMBINED WITH THE EXPERIENCE OF YEARS.'
    NF = text.count('F'); assert NF == 6
    fnt = font('black', 58); maxw = 760
    words = text.split(); lines, cur = [], ''
    for w in words:
        test = (cur + ' ' + w).strip()
        if fnt.getlength(test) > maxw and cur: lines.append(cur); cur = w
        else: cur = test
    lines.append(cur)
    def render_text(highlight):
        im = Image.fromarray(plain((16, 20, 38))); d = ImageDraw.Draw(im)
        y0 = 880 - (len(lines) - 1) * 40
        for i, ln in enumerate(lines):
            x = CX - fnt.getlength(ln) / 2; y = y0 + i * 80
            for ch in ln:
                col = YELLOW if (highlight and ch == 'F') else (240, 240, 245)
                d.text((x, y), ch, font=fnt, anchor='ls', fill=col)
                x += fnt.getlength(ch)
        return np.array(im)
    A, B = render_text(False), render_text(True)
    hook = ts('COUNT THE *F*\'S', 100)
    T0, T1 = 0.3, 7.3
    def draw(t):
        f = (A if t < T1 or t >= 13.6 else B).copy()
        if t < T1:
            show(f, hook, CX, 262, t, 0, anim='none')
            show(f, ts('YOU HAVE 7 SECONDS', 50, fname='black', fill=(205, 210, 222)), CX, 362, t, 0, anim='none')
            rem = 1 - clip01((t - T0) / (T1 - T0))
            cv2.rectangle(f, (125, 418), (895, 432), (48, 54, 78), -1)
            cv2.rectangle(f, (125, 418), (125 + int(770 * rem), 432), RED if rem * 7 < 2 else YELLOW, -1)
        elif t < 10.6:
            show(f, ts('THERE ARE *6*', 100), CX, 290, t, T1, anim='slam')
        elif t < 13.6:
            show(f, ts("DID YOU MISS|THE *OF*'S?", 92), CX, 290, t, 10.6)
        else:
            show(f, hook, CX, 262, t, 13.6, anim='none')
        return f
    ev = [(T0 + s, 'tick' if s % 2 == 0 else 'tock', 0.8) for s in range(0, 7)] + [(T1, 'boom', 1), (10.6, 'pop', 1)]
    return D, draw, mix(D, ev, 52, 0.10)

# 16 Quick math
def make_math(plat):
    D = 15.0
    bg = plain((14, 14, 20))
    eq = text_sprite('8 ÷ 2(2+2) = ?', 130, fname='black', fill=WHITE, stroke=0, maxw=900)
    steps = [(8.0, '2 + 2 = 4'), (8.8, '8 ÷ 2 = 4'), (9.6, '4 × 4 = *16*')]
    def draw(t):
        f = bg.copy()
        blit(f, eq, CX, 760)
        if t < 6.5:
            show(f, ts('SOLVE THIS IN|*5 SECONDS*', 92), CX, 290, t, 0, anim='none')
            rem = 1 - clip01((t - 0.5) / 5.0)
            cv2.rectangle(f, (125, 418), (895, 432), (48, 54, 78), -1)
            cv2.rectangle(f, (125, 418), (125 + int(770 * rem), 432), RED if rem * 5 < 2 else YELLOW, -1)
            show(f, ts('1 OR 16?', 84, fill=(200, 205, 220)), CX, 1000, t, 2.5)
        elif t < 12.8:
            show(f, ts('THE ANSWER IS *16*', 92), CX, 290, t, 6.5, anim='slam')
            for i, (ti, s) in enumerate(steps):
                show(f, ts(s, 70, fname='black', accent=GREEN), CX, 1000 + i * 100, t, ti)
            show(f, ts('(LEFT TO RIGHT)', 46, fname='black', fill=(150, 155, 170)), CX, 1320, t, 10.4)
        else:
            show(f, ts('SOLVE THIS IN|*5 SECONDS*', 92), CX, 290, t, 12.8, anim='none')
        return f
    ev = [(0.5 + s, 'tick', 0.9) for s in range(5)] + [(2.5, 'pop', 0.8), (6.5, 'boom', 1), (8.0, 'pop', 0.8), (8.8, 'pop', 0.8), (9.6, 'ding', 1)]
    return D, draw, mix(D, ev, 55, 0.10)

# 15 Find the 6
def make_find6(plat):
    D = 15.0
    cols, rows, cw, rh, gx, gy = 11, 16, 70, 58, 125, 456; odd = (4, 8)
    bg = plain((34, 12, 36)); im = Image.fromarray(bg); d = ImageDraw.Draw(im); fnt = font('black', 46)
    for r in range(rows):
        for c in range(cols):
            d.text((gx + cw / 2 + c * cw, gy + rh / 2 + r * rh), '6' if (r, c) == odd else '9', font=fnt, anchor='mm', fill=(240, 236, 242))
    base = np.array(im)
    ox, oy = gx + cw / 2 + odd[1] * cw, gy + rh / 2 + odd[0] * rh
    m = np.full((H, W), 0.25, np.float32); cv2.circle(m, (int(ox), int(oy)), 50, 1.0, -1, cv2.LINE_AA)
    lit = (base * cv2.GaussianBlur(m, (0, 0), 6)[..., None]).astype(np.uint8)
    T0, T1 = 0.3, 10.3
    def draw(t):
        if t < T1:
            f = base.copy()
            show(f, ts('FIND THE *6*', 104), CX, 262, t, 0, anim='none')
            show(f, ts('IN 10 SECONDS', 50, fname='black', fill=(225, 205, 228)), CX, 362, t, 0, anim='none')
            rem = 1 - clip01((t - T0) / (T1 - T0))
            cv2.rectangle(f, (gx, 418), (gx + cols * cw, 432), (70, 40, 74), -1)
            cv2.rectangle(f, (gx, 418), (gx + int(cols * cw * rem), 432), RED if rem * 10 < 3 else YELLOW, -1)
        else:
            f = lit.copy()
            cv2.circle(f, (int(ox * 16), int(oy * 16)), int((50 + 7 * abs(np.sin((t - T1) * 5))) * 16), GREEN, 7, cv2.LINE_AA, 4)
            show(f, ts('*THERE IT IS!*', 100, accent=GREEN), CX, 300, t, T1, 12.4)
            show(f, ts('HOW FAST DID|YOU FIND IT?', 84), CX, 300, t, 12.4)
        return f
    ev = [(T0 + s, 'tick' if s % 2 == 0 else 'tock', 0.8) for s in range(0, 7)] + [(T0 + 7 + k * 0.5, 'tick', 1.1) for k in range(6)]
    ev += [(T1, 'ding', 1.0), (T1, 'pop', 0.8), (12.4, 'pop', 1.0)]
    return D, draw, mix(D, ev, 52, 0.10)

# 14 Spinning spiral (motion aftereffect)
def make_spiral(plat):
    D = 20.0; R = 400; cy = 880
    yy, xx = np.mgrid[-R:R, -R:R].astype(np.float32)
    rr = np.sqrt(xx ** 2 + yy ** 2); th = np.arctan2(yy, xx)
    inside = np.clip(R - rr, 0, 1)[..., None]
    phase0 = 3 * th + rr * 0.045
    bg = plain((14, 14, 20))
    def spiral(ang):
        s = np.sin(phase0 - ang)
        v = np.clip(s * 4, -1, 1) * 0.5 + 0.5
        g = (v * 235 + 10)[..., None]
        return g
    def draw(t):
        f = bg.copy()
        ang = min(t, 15.0) * 7.0
        g = spiral(ang)
        reg = f[cy - R:cy + R, CX - R:CX + R].astype(np.float32)
        f[cy - R:cy + R, CX - R:CX + R] = (np.repeat(g, 3, 2) * inside + reg * (1 - inside)).astype(np.uint8)
        cv2.circle(f, (CX, cy), 12, RED, -1, cv2.LINE_AA)
        if t < 15:
            show(f, ts('STARE AT THE *RED DOT*|FOR 15 SECONDS', 76, accent=RED), CX, 290, t, 0, anim='none')
            show(f, ts(str(15 - int(t)), 62, fill=YELLOW), CX, 440, t, 0, anim='none')
        elif t < 18.2:
            show(f, ts('IT STOPPED...|SO WHY IS IT *MOVING*?', 78), CX, 300, t, 15.0)
        else:
            show(f, ts('NOW LOOK AT|*YOUR HAND*', 88), CX, 300, t, 18.2)
        return f
    ev = [(float(s), 'tick' if s % 2 == 0 else 'tock', 0.7 if s < 11 else 1.1) for s in range(1, 15)] + [(15.0, 'boom', 0.9), (18.2, 'pop', 1)]
    return D, draw, mix(D, ev, 46, 0.10)

# 18 Stare test 2 (beach)
def make_stare2(plat):
    D = 29.5; w = h = 900; S = 2; W2, H2 = w * S, h * S
    im = Image.new('RGB', (W2, H2)); d = ImageDraw.Draw(im)
    for y in range(int(H2 * 0.5)):
        k = y / (H2 * 0.5); d.line([(0, y), (W2, y)], fill=tuple(int(a + (b - a) * k) for a, b in zip((20, 110, 235), (110, 195, 255))))
    d.rectangle([0, 0.5 * H2, W2, 0.68 * H2], fill=(0, 150, 170))
    d.rectangle([0, 0.68 * H2, W2, H2], fill=(245, 210, 120))
    d.ellipse([0.12 * W2, 0.10 * H2, 0.34 * W2, 0.32 * H2], fill=(255, 220, 0))
    d.rectangle([0.70 * W2, 0.36 * H2, 0.73 * W2, 0.86 * H2], fill=(130, 80, 40))
    for a in range(5):
        ang = np.radians(200 + a * 35)
        d.ellipse([0.715 * W2 + np.cos(ang) * 0.13 * W2 - 0.09 * W2, 0.36 * H2 + np.sin(ang) * 0.07 * H2 - 0.04 * H2,
                   0.715 * W2 + np.cos(ang) * 0.13 * W2 + 0.09 * W2, 0.36 * H2 + np.sin(ang) * 0.07 * H2 + 0.04 * H2], fill=(30, 160, 60))
    d.pieslice([0.18 * W2, 0.60 * H2, 0.52 * W2, 0.86 * H2], 180, 360, fill=(230, 30, 40))
    d.pieslice([0.27 * W2, 0.60 * H2, 0.43 * W2, 0.86 * H2], 180, 360, fill=(250, 250, 250))
    d.rectangle([0.345 * W2, 0.73 * H2, 0.355 * W2, 0.92 * H2], fill=(90, 60, 40))
    img = np.array(im.resize((w, h), Image.LANCZOS)).astype(np.float32)
    inv = 255 - img
    lum = img @ np.array([0.299, 0.587, 0.114], np.float32); lum = np.clip((lum - lum.mean()) * 1.15 + 128, 0, 255)
    gray = np.repeat(lum[..., None], 3, 2)
    m = Image.new('L', (w * 3, h * 3), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, w * 3 - 1, h * 3 - 1], 120, fill=255)
    mask = np.array(m.resize((w, h), Image.LANCZOS)).astype(np.float32)[..., None] / 255
    X, Y = CX - w // 2, 490
    def base(pic):
        f = np.zeros((H, W, 3), np.uint8); f[Y:Y + h, X:X + w] = (pic * mask).astype(np.uint8)
        c = (int((X + w / 2) * 16), int((Y + h / 2) * 16))
        cv2.circle(f, c, 15 * 16, (255, 255, 255), -1, cv2.LINE_AA, 4); cv2.circle(f, c, 10 * 16, (0, 0, 0), -1, cv2.LINE_AA, 4)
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
            show(f, ts('DID THE BEACH|TURN *COLOR*?', 92), CX, 330, t, 25.5)
        return f
    ev = [(float(s), 'tick' if s % 2 == 0 else 'tock', 0.8 if s < 15 else 1.2) for s in range(1, 20)] + [(20.0, 'shimmer', 1.0), (25.5, 'pop', 1.0)]
    return D, draw, mix(D, ev, 55, 0.10)

VIDEOS = {
    '11 Longer Line': (make_mullerlyer, [1, 3, 8.5, 11.5]),
    '12 Count the Triangles': (make_triangles, [1, 4, 7.2, 10]),
    '13 Read Out Loud': (make_readaloud, [1, 8, 11]),
    '14 Spinning Spiral': (make_spiral, [1, 14, 16, 19]),
    '15 Find the 6': (make_find6, [1, 11]),
    '16 Quick Math': (make_math, [1, 4, 10.5]),
    '17 Which Line Connects': (make_pogg, [1, 3, 8.5, 11.5]),
    '18 Stare Test Beach': (make_stare2, [2, 22, 27]),
    '19 Railroad Bars': (make_ponzo, [1, 3, 8.5]),
    '20 Count the Fs': (make_fs, [1, 8, 11.5]),
}

if __name__ == '__main__':
    mode = sys.argv[1]; names = sys.argv[2:] or list(VIDEOS)
    os.makedirs('out3', exist_ok=True); os.makedirs('stills3', exist_ok=True)
    for n in names:
        mk, times = VIDEOS[n]
        dur, draw, audio = mk('yt')
        if mode == 'stills':
            stills('stills3/' + n.replace(' ', '_'), draw, times)
        else:
            render(f'out3/{n} - YouTube Shorts.mp4', dur, draw, audio)
            print('done', n, round(dur, 1), flush=True)
