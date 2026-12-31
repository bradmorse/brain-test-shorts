"""First sample videos: 3 for Handy Otter (tips), 3 for Pop Magpie (pop culture). python shows.py stills|render [name]"""
import sys, os, math
from sv import *

O, M = 'otter', 'magpie'
ICE = (150, 205, 235); CRUST = (196, 128, 62); CRUMB = (250, 222, 168); STEEL = (150, 160, 172); WOOD = (176, 116, 66)

# ---------------------------------------------------------------- shared props
def loaf(c, x, y, s=1.0, stale=0.0, face=None, slices=0, rot=0.0):
    k = clamp(stale); cr = tuple(lerp(a, b, k) for a, b in zip(CRUST, (150, 140, 124))); cb = tuple(lerp(a, b, k) for a, b in zip(CRUMB, (206, 200, 186)))
    with at(c, x, y, s, rot):
        for i in range(slices, -1, -1):
            dx = i * 46
            shape(c, [(-110 + dx, 110), (-112 + dx, 0), (-112 + dx, -10), (-160 + dx, -70), (-100 + dx, -110), (0 + dx, -160), (100 + dx, -110), (160 + dx, -70), (112 + dx, -10), (112 + dx, 0), (110 + dx, 110), (0 + dx, 122), (-110 + dx, 110)], cr)
            shape(c, [(-92 + dx, 92), (-94 + dx, 0), (-94 + dx, -14), (-130 + dx, -62), (-84 + dx, -92), (0 + dx, -134), (84 + dx, -92), (130 + dx, -62), (94 + dx, -14), (94 + dx, 0), (92 + dx, 92), (0 + dx, 104), (-92 + dx, 92)], cb)
        if k > 0.3:
            for (a, b) in (((-50, -80), (-20, -30)), ((-20, -30), (-44, 20)), ((40, 80), (18, 30)), ((18, 30), (50, -10))): line(c, *a, *b, (120, 110, 96), k, 7)
        if face == 'sad':
            for q in (-34, 34): circle(c, q, -20, 10, NAVY)
            curve(c, [(-30, 40), (0, 12), (30, 40)], NAVY, 8)
        if face == 'happy':
            for q in (-34, 34): circle(c, q, -20, 10, NAVY)
            curve(c, [(-30, 18), (0, 48), (30, 18)], NAVY, 8)
def fridge(c, x, y, s=1.0, open_=1.0):
    with at(c, x, y, s):
        rrect(c, -230, -420, 460, 840, 44, (226, 234, 240)); rrect(c, -198, -390, 396, 780, 26, (196, 226, 242)); glow(c, 0, -200, 300, (255, 255, 255), 0.6)
        for q in (-130, 130): rrect(c, -198, q, 396, 14, 4, WHITE)
        rrect(c, 236, -420, lerp(20, 190, open_), 840, 30, (206, 216, 226)); rrect(c, 246, -90, 22, 170, 10, STEEL)
def jar(c, x, y, s=1.0, water=0.3, a=1.0):
    with at(c, x, y, s):
        rrect(c, -90, -190, 180, 200, 26, (210, 236, 244), 0.55 * a); rrect(c, -82, -8 - 180 * water, 164, 180 * water + 10, 20, (96, 190, 226), 0.8 * a); rrect(c, -98, -204, 196, 26, 12, (182, 214, 226), a); line(c, -62, -160, -62, -40, WHITE, 0.7 * a, 10)
def herbs(c, x, y, s=1.0, droop=0.0, t=0.0, kind=0, stem=150, col=None):
    g = col or ((62, 150, 70), (90, 172, 80), (46, 130, 84), (70, 160, 60))[kind]; g = tuple(lerp(a, b, droop) for a, b in zip(g, (138, 140, 70)))
    with at(c, x, y, s):
        for i in range(7):
            u = (i - 3) * 0.2; L = 260 + 26 * ((i * 7) % 3); sw = 0.03 * math.sin(t * 2 + i)
            ex, ey = (L * math.sin(u + sw)) * (1 + 0.5 * droop), -stem - (L - 130) * math.cos(u) * (1 - 0.75 * droop) + (120 * droop * abs(i - 3) / 3)
            curve(c, [(i * 6 - 18, 0), (i * 10 - 30, -stem), (ex, ey)], tuple(v * 0.75 for v in g), 9)
            for j in range(6 if kind != 3 else 4):
                w = j * 1.05 + i; r = 34 if kind != 3 else 50
                oval(c, ex + r * math.cos(w), ey + r * 0.8 * math.sin(w), (20, 24, 17, 34)[kind], (18, 15, 24, 24)[kind], tuple(v * (0.9 + 0.1 * (j % 3)) for v in g))
def label(c, s, x, y, bg, col=WHITE, size=46, p=1.0):
    if p <= 0.01: return
    w = tw(s, 'body', size) + 48
    with at(c, x, y, p): rrect(c, -w / 2, -size * 0.85, w, size * 1.55, size * 0.5, bg); txt(c, s, 0, size * 0.3, size, 'body', col)

# ---------------------------------------------------------------- Otter 1: bread
def b1(c, t, d):
    fridge(c, 470, 830, 0.9); loaf(c, 430, 850, 1.1, 0, 'sad'); head(c, O, ['BREAD IN', 'THE FRIDGE?'], t, 330, 122); xmark(c, 440, 830, 190, RED, prog(t, d * 0.5, 0.45, ease_out), 46)
def b2(c, t, d):
    head(c, O, ['STALE FASTER'], t, 360, 118)
    for i, (n, sp, col) in enumerate((('FRIDGE', 1.0, ICE), ('COUNTER', 0.3, WOOD))):
        y = 600 + i * 330; k = prog(t, 0.2, d * 0.75, lambda p: clamp(p)) * sp; loaf(c, 180, y, 0.85, k); txt(c, n, 340, y - 40, 56, 'body', NAVY, align='left'); rrect(c, 340, y, 560, 62, 31, (232, 214, 184)); rrect(c, 340, y, max(62, 560 * k), 62, 31, RED if i == 0 else GREEN)
def b3(c, t, d):
    head(c, O, ['BLAME', 'THE STARCH'], t, 330, 112); k = prog(t, 0.6, d * 0.55, ease_io)
    rrect(c, 90, 540, 640, 600, 40, WHITE)
    for r in range(6):
        for q in range(6):
            sx = 150 + q * 104; sy = 600 + r * 96; u = (1 - k) * (math.sin(q * 3 + r * 5) * 1.5 + 0.3 * math.sin(t * 5 + q + r)); ox = (1 - k) * 26 * math.sin(r * 2.3 + q); oy = (1 - k) * 24 * math.cos(q * 1.9 + r); L = 38
            line(c, sx + ox - L * math.cos(u), sy + oy - L * math.sin(u), sx + ox + L * math.cos(u), sy + oy + L * math.sin(u), tuple(lerp(a, b, k) for a, b in zip(CORAL, (70, 130, 200))), 1, 20)
    rrect(c, 806, 560, 76, 460, 38, WHITE); circle(c, 844, 1050, 70, RED); rrect(c, 826, lerp(620, 860, k), 36, 1040 - lerp(620, 860, k), 18, RED); label(c, '39°F', 844, 1160, NAVY, p=pop(t, d * 0.5))
def b4(c, t, d):
    head(c, O, ['1-2 DAYS?', 'COUNTER'], t, 330, 122); rrect(c, 60, 1040, 900, 60, 16, WOOD); rrect(c, 90, 1100, 840, 90, 0, (150, 96, 54))
    with at(c, 480, 1040, max(0.01, pop(t, 0.1))):
        loaf(c, -40, -130, 1.15, 0, 'happy', 3); rrect(c, -240, -330, 470, 330, 60, (190, 230, 240), 0.4); poly(c, [(230, -230), (300, -270), (300, -120), (230, -160)], (190, 230, 240), 0.6); rrect(c, 222, -220, 26, 80, 10, CORAL)
    tick(c, 850, 640, 74, GREEN, prog(t, d * 0.6, 0.35))
def b5(c, t, d):
    head(c, O, ['MORE THAN THAT?'], t, 350, 104); S = [d * 0.22, d * 0.42, d * 0.62]
    for i, (n, x) in enumerate((('SLICE', 190), ('FREEZE', 500), ('TOAST', 810))):
        p = pop(t, S[i]); 
        if p <= 0: continue
        with at(c, x, 760, p):
            rrect(c, -140, -210, 280, 470, 40, WHITE); txt(c, n, 0, 215, 58, 'body', NAVY)
            if i == 0: loaf(c, -30, 10, 0.62, 0, None, 3); 
            if i == 1: flake(c, 0, -20, 104, (70, 150, 215), 1, t * 0.4, 14)
            if i == 2:
                j = abs(math.sin(max(0, t - S[2]) * 4)) * 46 * math.exp(-max(0, t - S[2]) * 0.7); loaf(c, 0, -50 - j, 0.55); rrect(c, -100, -30, 200, 150, 34, CORAL); rrect(c, -84, -36, 168, 18, 8, NAVY); circle(c, 66, 70, 15, SUN)
        if i < 2 and t > S[i + 1]: poly(c, [(x + 146, 735), (x + 170, 760), (x + 146, 785)], CORAL)
def b6(c, t, d):
    head(c, O, ['NO SAD', 'SANDWICHES'], t, 330, 122); glow(c, 490, 820, 420, SUN, 0.5); loaf(c, 490, 830 - 14 * abs(math.sin(t * 5)), 1.7, 0, 'happy')
    for i in range(8): star(c, 490 + 360 * math.cos(i * 0.785 + t * 0.5), 820 + 300 * math.sin(i * 0.785 + t * 0.5), 30, SUN if i % 2 else CORAL, 1, t)

# ---------------------------------------------------------------- Otter 2: herbs
def h1(c, t, d):
    head(c, O, ['HERBS ARE', 'FLOWERS'], t, 330, 122); k = prog(t, d * 0.45, 0.6, ease_io)
    herbs(c, 480, 1130, 1.35, 1 - k, t, 0); shape(c, [(400, 1160), (370, 960), (400, 900), (480, 930), (560, 900), (590, 960), (560, 1160), (480, 1180), (400, 1160)], CORAL, k); 
    if k > 0.5: star(c, 480, 1030, 30, WHITE, k)
def h2(c, t, d):
    head(c, O, ['SNIP + SOAK'], t, 360, 122); k = prog(t, d * 0.42, 0.5, ease_io); y = lerp(900, 1130, k); jar(c, 480, 1160, 1.35, 0.26); herbs(c, 480, y, 1.15, 0, t, 0, 170); jar(c, 480, 1160, 1.35, 0.26, 0.45)
    s = 0.5 * abs(math.sin(t * 7)) if k < 0.05 else 0.4
    if k < 0.9:
        for q in (-1, 1):
            with at(c, 660, 940, 1, q * s): poly(c, [(0, -10 * q), (-190, -4 * q), (0, 14 * q)], STEEL); line(c, 0, 0, 90, 24 * q, STEEL, 1, 16); circle(c, 118, 38 * q, 38, CORAL, 1, 18)
    label(c, '1 INCH OF WATER', 480, 1230, TEAL, p=pop(t, d * 0.7), size=44)
def h3(c, t, d):
    k = prog(t, 0.2, 0.7, ease_out); q = prog(t, d * 0.55, 0.7, ease_io); head(c, O, ['BAG ON TOP'] if q < 0.5 else ['INTO THE FRIDGE'], t, 360, 110)
    if q > 0: fridge(c, lerp(1500, 480, q), 830, 0.88)
    s = lerp(1.15, 0.62, q); y = lerp(1150, 938, q); jar(c, 480, y, s * 1.1, 0.26); herbs(c, 480, y - 20, s, 0, t, 0, 170); jar(c, 480, y, s * 1.1, 0.26, 0.4)
    with at(c, 480, y - 150 * s - (1 - k) * 500, s): shape(c, [(-150, 40), (-250, -120), (-230, -280), (-150, -420), (0, -410), (150, -420), (230, -280), (250, -120), (150, 40), (0, 0), (-150, 40)], (170, 220, 236), 0.42); curve(c, [(-160, -300), (-120, -350), (-60, -360)], WHITE, 12, 0.8)
def h4(c, t, d):
    head(c, O, ['WORKS FOR'], t, 340, 112)
    for i, (n, kd) in enumerate((('PARSLEY', 0), ('CILANTRO', 1), ('MINT', 2))):
        x = 180 + i * 310; p = pop(t, d * (0.42 + 0.16 * i))
        if p > 0:
            with at(c, x, 1010, p): jar(c, 0, 0, 0.9, 0.3); herbs(c, 0, -20, 0.62, 0, t + i, kd, 180); jar(c, 0, 0, 0.9, 0.3, 0.4); label(c, n, 0, 80, TEAL, size=38)
    label(c, 'FRESH WATER EVERY 2 DAYS', 490, 470, CORAL, size=44, p=pop(t, 0.15))
def h5(c, t, d):
    head(c, O, ['EXCEPT BASIL'], t, 360, 122); rrect(c, 60, 1060, 900, 60, 16, WOOD); rrect(c, 90, 1120, 840, 80, 0, (150, 96, 54)); jar(c, 330, 1060, 1.25, 0.3); herbs(c, 330, 1040, 1.0, 0, t, 3, 200); jar(c, 330, 1060, 1.25, 0.3, 0.4); tick(c, 330, 560, 60, GREEN, prog(t, d * 0.65, 0.35))
    with at(c, 760, 760, 0.62): fridge(c, 0, 0, 0.9); herbs(c, 0, 190, 0.8, 1, t, 3, 160)
    for i in range(4): flake(c, 650 + i * 74, 560 + 26 * math.sin(t * 2 + i), 26, (70, 150, 215), 1, t, 6)
    xmark(c, 750, 780, 120, RED, prog(t, d * 0.35, 0.4), 34)
def h6(c, t, d):
    head(c, O, ['NO MORE', 'GREEN SLIME'], t, 330, 122); herbs(c, 490, 1130, 1.5, 0, t, 0, 150)
    for i in range(7): star(c, 490 + 380 * math.cos(i * 0.9 + t * 0.6), 800 + 260 * math.sin(i * 0.9 + t * 0.6), 28, SUN if i % 2 else CORAL, 1, t)

# ---------------------------------------------------------------- Otter 3: ceiling fan
def fan(c, x, y, ang, s=1.0, col=WOOD, blur=0.0):
    """seen from below; clockwise on screen = clockwise looking up"""
    with at(c, x, y, s):
        if blur > 0: circle(c, 0, 0, 340, col, 0.16 * blur)
        for i in range(5):
            with at(c, 0, 0, 1, ang + i * 2 * math.pi / 5): rrect(c, -14, -120, 28, 70, 6, STEEL); shape(c, [(-34, -110), (-60, -300), (-46, -340), (0, -356), (46, -340), (60, -300), (34, -110), (0, -100), (-34, -110)], col); line(c, 0, -140, 0, -320, tuple(v * 0.8 for v in col), 1, 6)
        circle(c, 0, 0, 78, STEEL); circle(c, 0, 0, 52, (255, 244, 200))
def arcarrow(c, x, y, r, a0, a1, col, w=26, cw=True):
    p = skia.Path(); p.addArc(skia.Rect(x - r, y - r, x + r, y + r), math.degrees(a0), math.degrees(a1 - a0)); c.drawPath(p, P(col, 1, stroke=w)); ex, ey = x + r * math.cos(a1), y + r * math.sin(a1); u = a1 + (math.pi / 2 if a1 > a0 else -math.pi / 2)
    poly(c, [(ex + 62 * math.cos(u), ey + 62 * math.sin(u)), (ex + 46 * math.cos(a1), ey + 46 * math.sin(a1)), (ex - 46 * math.cos(a1), ey - 46 * math.sin(a1))], col)
def snow(c, t, n=16, col=(120, 180, 220)):
    for i in range(n): flake(c, 80 + (i * 137) % 880, 480 + (i * 211 + t * 90 * (1 + i % 3 * 0.3)) % 720, 22 + i % 3 * 6, col, 0.6, t * 0.6 + i, 5)
def f1(c, t, d): snow(c, t); fan(c, 490, 850, t * 1.6, 0.95); head(c, O, ['WINTER MODE'], t, 370, 126)
def f2(c, t, d):
    head(c, O, ['FIND THE SWITCH'], t, 360, 108); k = 1 if t > d * 0.62 else 0
    rrect(c, 380, 470, 220, 90, 16, (206, 214, 222)); rrect(c, 250, 550, 480, 360, 60, STEEL); rrect(c, 270, 570, 440, 60, 26, (184, 194, 204)); rrect(c, 60, 690, 200, 60, 20, WOOD); rrect(c, 720, 690, 200, 60, 20, WOOD); shape(c, [(330, 910), (350, 1080), (490, 1090), (630, 1080), (650, 910), (490, 900), (330, 910)], (255, 244, 200))
    rrect(c, 430, 680, 120, 180, 26, NAVY); rrect(c, 446, 696 if k else 772, 88, 72, 16, CORAL); r = 130 + 14 * math.sin(t * 6); circle(c, 490, 770, r, CORAL, 1, 14)
    if k: label(c, 'CLICK!', 760, 560, CORAL, p=pop(t, d * 0.62), size=60)
def f3(c, t, d):
    head(c, O, ['CLOCKWISE', 'ON LOW'], t, 330, 122); fan(c, 490, 860, t * 2.2, 0.78, blur=1); arcarrow(c, 490, 860, 330, -math.pi * 0.95, -math.pi * 0.95 + 1.5 * math.pi * prog(t, 0.2, 0.8, ease_io) + 0.01, CORAL)
def f4(c, t, d):
    head(c, O, ['WARM AIR', 'COMES DOWN'], t, 330, 112); rrect(c, 80, 500, 840, 690, 20, WHITE); k = prog(t, d * 0.35, d * 0.5, ease_io)
    for i in range(12): rect(c, 90, 510 + i * 20, 910, 531 + i * 20, (255, 130, 80), (0.75 - i * 0.055) * (1 - 0.6 * k))
    rect(c, 480, 500, 500, 570, STEEL); rrect(c, 400, 570, 180, 44, 16, STEEL)
    w = 230 * abs(math.cos(t * 4)); rrect(c, 490 - w, 580, 2 * w, 20, 8, WOOD)
    for q in (-1, 1):
        for j in range(4):
            u = ((t * 0.45 + j / 4) % 1); y = lerp(600, 1120, u); line(c, 490 + q * 350, y, 490 + q * 350, y + 70, CORAL, k * math.sin(math.pi * u), 22); poly(c, [(490 + q * 350 - 32, y + 66), (490 + q * 350 + 32, y + 66), (490 + q * 350, y + 112)], CORAL, k * math.sin(math.pi * u))
            y2 = lerp(1080, 700, u)
            if j < 3: line(c, 490 + q * 70, y2, 490 + q * 70, y2 + 60, (90, 160, 220), 0.9 * math.sin(math.pi * u), 18); poly(c, [(490 + q * 70 - 26, y2 + 4), (490 + q * 70 + 26, y2 + 4), (490 + q * 70, y2 - 36)], (90, 160, 220), 0.9 * math.sin(math.pi * u))
    rrect(c, 380, 1080, 230, 80, 26, TEAL); rrect(c, 360, 1020, 40, 140, 18, TEAL); rrect(c, 590, 1020, 40, 140, 18, TEAL)
def f5(c, t, d):
    head(c, O, ['SAFETY FIRST'], t, 360, 118); sp = 3.2 * d * 0.4 * (1 - math.exp(-t / (d * 0.22))); fan(c, 490, 850, sp, 0.88); p = pop(t, d * 0.08)
    if p > 0:
        with at(c, 490, 850, p): poly(c, [(170 * math.cos(math.pi / 8 + i * math.pi / 4), 170 * math.sin(math.pi / 8 + i * math.pi / 4)) for i in range(8)], RED); poly(c, [(152 * math.cos(math.pi / 8 + i * math.pi / 4), 152 * math.sin(math.pi / 8 + i * math.pi / 4)) for i in range(8)], RED, 1, (WHITE, 8)); txt(c, 'OFF', 0, 38, 108, 'lilita', WHITE)
def f6(c, t, d):
    head(c, O, ['SUMMER?', 'FLIP IT BACK'], t, 330, 112); circle(c, 800, 620, 80, SUN)
    for i in range(10): u = i * math.pi / 5 + t * 0.6; line(c, 800 + 104 * math.cos(u), 620 + 104 * math.sin(u), 800 + 140 * math.cos(u), 620 + 140 * math.sin(u), SUN, 1, 16)
    fan(c, 440, 880, -t * 4, 0.72, blur=1); arcarrow(c, 440, 880, 300, -math.pi * 0.05, -math.pi * 0.05 - 1.4 * math.pi * prog(t, 0.2, 0.7, ease_io) - 0.01, TEAL)

# ---------------------------------------------------------------- Magpie 1: box office
def ship(c, x, y, s=1.0, rot=0.0):
    with at(c, x, y, s, rot):
        poly(c, [(-330, -20), (350, -40), (300, 90), (-280, 90)], (34, 30, 60)); poly(c, [(-330, -20), (350, -40), (344, -22), (-324, -2)], LEMON); rrect(c, -230, -90, 460, 66, 8, WHITE); rrect(c, -190, -140, 370, 54, 8, (236, 232, 246))
        for i in range(9): circle(c, -200 + i * 50, -56, 10, (90, 70, 140))
        for i in range(4): poly(c, [(-160 + i * 90, -140), (-150 + i * 90, -236), (-104 + i * 90, -236), (-106 + i * 90, -140)], (235, 120, 50)); rect(c, -150 + i * 90, -240, -104 + i * 90, -214, (34, 30, 60))
def sea(c, y, t, col=(36, 96, 190), a=1.0):
    p = skia.Path(); p.moveTo(0, 1250); p.lineTo(0, y)
    for i in range(28): p.lineTo(i * 40, y + 12 * math.sin(i * 0.7 + t * 3))
    p.lineTo(1080, 1250); p.close(); c.drawPath(p, P(col, a))
def m1(c, t, d):
    k = prog(t, d * 0.3, d * 0.6, ease_io); sea(c, 900, t + 1, (28, 66, 150)); ship(c, 500, 850 + 150 * k, 1.05, 0.5 * k); sea(c, 960, t); rect(c, 0, 1200, W, 1250, (36, 96, 190)); head(c, M, ['TITANIC', 'SANK. AGAIN.'], t, 340, 104)
def m2(c, t, d):
    head(c, M, ['12 DAYS'], t, 370, 120); k = prog(t, 0.3, d * 0.55, ease_out); n = 681.5 * k
    for i in range(12):
        x, y = 170 + (i % 6) * 130, 1010 + (i // 6) * 110; on = k * 12 > i; rrect(c, x - 50, y - 44, 100, 90, 18, PINK if on else (90, 50, 140)); txt(c, str(i + 1), x, y + 18, 48, 'bowlby', WHITE)
    rrect(c, 70, 520, 840, 330, 50, WHITE); txt(c, f'${n:.1f}M', 490, 710, 150, 'bowlby', PINK); txt(c, 'DOMESTIC BOX OFFICE', 490, 800, 52, 'body', INK)
def m3(c, t, d):
    head(c, M, ['ALL-TIME TOP 10'], t, 340, 92); k = prog(t, d * 0.35, 0.8, ease_io)
    line(c, 70, 1010, 910, 1010, LEMON, 1, 8, dash=[24, 18]); label(c, 'TOP 10 ENDS HERE', 490, 1010, LEMON, INK, 36)
    rows = [('8', 'the big eight', 480, 0.4), ('9', 'Avengers: Doomsday', lerp(1500, 630, k), 1), ('10', 'Infinity War', lerp(630, 780, k), 0.8), ('11' if k > 0.5 else '10', 'Titanic', lerp(780, 1100, k), 1)]
    for r, n, y, a in rows[1:]:
        if y > 1240: continue
        hot = 'Dooms' in n; rrect(c, 80, y, 820, 120, 30, PINK if hot else (WHITE if n != 'Titanic' else (150, 190, 255))); txt(c, r, 165, y + 82, 64, 'bowlby', WHITE if hot else INK); txt(c, n, 250, y + 78, 54, 'body', WHITE if hot else INK, align='left')
    label(c, 'FIRST TIME IN 29 YEARS', 490, 500, CYAN, INK, 44, pop(t, d * 0.6))
def m4(c, t, d):
    head(c, M, ['ADJUST FOR', 'TICKET PRICES...'], t, 330, 92)
    for i, (n, v, col, s) in enumerate((('TITANIC', 1640, CYAN, '$1.64B'), ('DOOMSDAY', 681.5, PINK, '$0.68B'))):
        k = prog(t, d * 0.25 + i * 0.25, 0.9, ease_out); x = 170 + i * 380; h = 560 * v / 1640 * k; rrect(c, x, 1130 - h, 260, h + 1, 24, col); txt(c, n, x + 130, 1190, 46, 'body', WHITE); 
        if k > 0.3: txt(c, s, x + 130, 1110 - h, 66, 'bowlby', WHITE, k)
    label(c, 'STILL #5 EVER', 640, 640, LEMON, INK, 54, pop(t, d * 0.65))
def m5(c, t, d):
    head(c, M, ['WHO REALLY', 'WON?'], t, 340, 112)
    for i, (n, col) in enumerate((('SHIP', CYAN), ('SEQUEL', PINK))):
        with at(c, 270 + i * 450, 850, max(0.01, pop(t, 0.15 + i * 0.2)) * (1 + 0.03 * math.sin(t * 6 + i * 3))): rrect(c, -190, -190, 380, 380, 60, col); txt(c, 'TEAM', 0, -20, 74, 'body', INK); txt(c, n, 0, 70, 78 if i else 100, 'bowlby', WHITE)

# ---------------------------------------------------------------- Magpie 2: Netflix returns
def cal(c, x, y, day, wk, s=1.0):
    with at(c, x, y, s): rrect(c, -170, -180, 340, 370, 44, WHITE); rrect(c, -170, -180, 340, 104, 44, PINK); rect(c, -170, -120, 170, -76, PINK); txt(c, 'JAN', 0, -102, 66, 'body', WHITE); txt(c, day, 0, 90, 170, 'bowlby', INK); txt(c, wk, 0, 156, 42, 'body', (110, 90, 150))
def show_(c, t, d, day, wk, ls, season, icon):
    cal(c, 250, 700, day, wk, max(0.01, pop(t, -0.1))); icon(c, 680, 700, t); head(c, M, ls, t, 330, 92, 0.05, cols=[LEMON, LEMON]); label(c, season, 490, 1060, CYAN, INK, 64, pop(t, d * 0.55))
def suns(c, x, y, t):
    circle(c, x, y, 210, (250, 150, 60), 0.18)
    for i in range(3): u = t * (0.8 + i * 0.25) + i * 2.1; sx, sy = x + 130 * math.cos(u), y + 100 * math.sin(u * 1.3); glow(c, sx, sy, 120, (255, 170, 60), 0.8); circle(c, sx, sy, (62, 48, 36)[i], (LEMON, (255, 150, 60), WHITE)[i])
def blade(c, x, y, t):
    with at(c, x, y, 1.0, -0.65): shape(c, [(-20, 60), (-34, -140), (6, -270), (34, -140), (20, 60), (0, 64), (-20, 60)], (220, 230, 245)); rrect(c, -60, 56, 120, 22, 10, LEMON); rrect(c, -16, 76, 32, 130, 10, INK); [line(c, -14, 92 + i * 26, 14, 108 + i * 26, PINK, 1, 7) for i in range(4)]
    oval(c, x + 60, y + 90, 100, 58, WHITE); circle(c, x + 60, y + 90, 46, (50, 130, 240)); circle(c, x + 60, y + 90, 20, INK); circle(c, x + 74, y + 76, 9, WHITE)
def peach(c, x, y, t):
    with at(c, x, y + 8 * math.sin(t * 4), 1.0, 0.06 * math.sin(t * 3)): circle(c, -44, 20, 130, (255, 158, 112)); circle(c, 44, 20, 130, (255, 172, 120)); curve(c, [(4, -100), (-30, 10), (10, 130)], (226, 110, 80), 9); poly(c, [(0, -104), (60, -190), (150, -170), (70, -100)], (90, 190, 100)); line(c, 0, -100, -10, -150, (120, 80, 50), 1, 14)
def n1(c, t, d):
    head(c, M, ['3 NETFLIX', 'COMEBACKS'], t, 340, 112)
    for i, dd in enumerate(('14', '19', '21')): cal(c, 180 + i * 310, 850 + 20 * math.sin(t * 4 + i), dd, '', 0.78 * max(0.01, pop(t, 0.2 + i * 0.22)))
def n2(c, t, d): show_(c, t, d, '14', 'THU', ['3 BODY PROBLEM'], 'SEASON 2', suns)
def n3(c, t, d): show_(c, t, d, '19', 'TUE', ['BLUE EYE SAMURAI'], 'SEASON 2', blade)
def n4(c, t, d): show_(c, t, d, '21', 'THU', ['GINNY & GEORGIA'], 'SEASON 4', peach)
def n5(c, t, d):
    head(c, M, ['WHICH ONE', 'FIRST?'], t, 340, 112)
    for i, f in enumerate((suns, blade, peach)):
        with at(c, 180 + i * 310, 840, 0.6): rrect(c, -230, -260, 460, 560, 60, (92, 46, 150)); f(c, 0, 0, t)
        label(c, 'ABC'[i], 180 + i * 310, 1080, LEMON, INK, 64, pop(t, 0.2 + i * 0.15))

# ---------------------------------------------------------------- Magpie 3: Mariah at No. 1
def xtree(c, x, y, s, t):
    with at(c, x, y, s):
        rrect(c, -26, 0, 52, 70, 6, (120, 80, 50))
        for i, w in enumerate((210, 165, 115)): poly(c, [(-w, 10 - i * 120), (w, 10 - i * 120), (0, -200 - i * 120)], (40, 150 + i * 12, 90))
        star(c, 0, -450, 52, LEMON, 1, 0.1 * math.sin(t * 4))
        for i in range(12): r = i // 4; q = i % 4; circle(c, (-120 + q * 80) * (1 - r * 0.25), -30 - r * 120, 15, (PINK, LEMON, CYAN, WHITE)[(i + int(t * 4)) % 4])
def x1(c, t, d): head(c, M, ["CHRISTMAS IS OVER", '...RIGHT?'], t, 340, 88); xtree(c, 490, 1090, 1.2, t); cal(c, 830, 640, '31', 'DEC', 0.01)
def x2(c, t, d):
    head(c, M, ['HOT 100'], t, 370, 126); label(c, 'CHART DATED JAN 2, 2027', 490, 470, CYAN, INK, 44, pop(t, 0.2)); p = pop(t, d * 0.42)
    glow(c, 490, 800, 420, LEMON, 0.4)
    with at(c, 490, 790, max(0.01, p)): circle(c, 0, 0, 230, LEMON); circle(c, 0, 0, 230, WHITE, 1, 12); txt(c, '#1', 0, 70, 200, 'bowlby', INK)
    if t > d * 0.55: lines(c, ['All I Want for', 'Christmas Is You'], 490, 1110, 66, 'body', WHITE, a=fin(t, d * 0.55))
def x3(c, t, d):
    head(c, M, ['WEEKS AT #1'], t, 360, 104); k = prog(t, 0.2, d * 0.6, ease_out); n = max(1, int(round(26 * k)))
    for i in range(26):
        x, y = 122 + (i % 9) * 92, 900 + (i // 9) * 100
        star(c, x, y, 40, LEMON if i < n else (96, 56, 150), 1, 0.1 * math.sin(t * 5 + i))
    txt(c, str(n), 490, 760, 340, 'bowlby', PINK, 1, WHITE, 26)
def x4(c, t, d):
    head(c, M, ['THE TOP 3'], t, 360, 112)
    for i, (n, a, col) in enumerate((('All I Want for Christmas...', 'Mariah Carey', LEMON), ('Last Christmas', 'Wham!', WHITE), ("Rockin' Around...", 'Brenda Lee', CYAN))):
        p = pop(t, (0, 0.1, 0.5)[i] * d)
        if p > 0:
            with at(c, 490, 560 + i * 220, p): rrect(c, -420, -90, 840, 184, 36, col); txt(c, str(i + 1), -340, 42, 120, 'bowlby', INK); txt(c, n, -260, 0, 47, 'body', INK, align='left'); txt(c, a, -260, 56, 40, 'body', (110, 70, 150), align='left')
def x5(c, t, d): head(c, M, ['WHEN DOES YOUR', 'TREE COME DOWN?'], t, 340, 88); xtree(c, 490, 1100, 1.15, t)

VIDEOS = [
 dict(name='otter-1-bread', brand=O, title='Stop putting bread in the fridge 🍞 #lifehack #kitchentips', desc='Fridge temperature makes bread go stale faster. Counter for a day or two, freezer for the rest.', tags='life hacks, kitchen tips, bread, food storage, handy otter',
      sources=['https://iufost.org/iufostold/wp-content/uploads/2017/04/66-The-Complexities-of-Bread-Staling.pdf', 'https://quadram.ac.uk/blogs/what-is-the-best-way-to-store-bread/', 'https://www.americastestkitchen.com/articles/7254-how-to-store-bread'],
      beats=[("Stop putting your bread in the fridge.", b1), ("It actually goes stale faster in there.", b2), ("The cold makes the starch firm up, and fridge temperature is about the worst spot.", b3), ("Eating it in a day or two? Seal it, and leave it on the counter.", b4), ("Got more than that? Slice it, freeze it, and toast it straight from frozen.", b5), ("No more sad sandwiches.", b6)]),
 dict(name='otter-2-herbs', brand=O, title='Make fresh herbs last way longer 🌿 #lifehack #kitchentips', desc='Treat herbs like cut flowers: trimmed stems, a little water, loose bag, fridge. Basil stays on the counter.', tags='life hacks, kitchen tips, herbs, cilantro, food waste, handy otter',
      sources=['https://www.nationalgeographic.com/environment/article/how-to-keep-food-fresh-kitchen-storage', 'https://www.webmd.com/a-to-z-guides/ss/slideshow-food-freshness-tricks-hacks', 'https://www.dmagazine.com/publications/d-home/2025/winter/well-kept/'],
      beats=[("Treat your herbs like a bunch of flowers.", h1), ("Snip the ends, and stand them in a jar with an inch of water.", h2), ("Drape a loose bag over the top, and put the jar in the fridge.", h3), ("Swap the water every couple of days. It works for parsley, cilantro, and mint.", h4), ("The exception is basil. It hates the cold, so leave that jar on the counter.", h5), ("No more green slime in the drawer.", h6)]),
 dict(name='otter-3-fan', brand=O, title='Your ceiling fan has a winter mode ❄️ #lifehack #hometips', desc='Clockwise on low in winter moves warm air back down. Turn the fan off and let it stop before touching the switch.', tags='life hacks, home tips, ceiling fan, save on heating, handy otter',
      sources=['https://constellation.com/energy-101/energy-efficiency-tips/ceiling-fan-direction-for-winter-and-summer.html', 'https://www.angi.com/articles/seasonal-fan-directions.htm', 'https://bobvila.com/slideshow/11-ways-to-winterize-your-home-on-a-budget-10169/ceiling-fan-direction'],
      beats=[("Your ceiling fan has a winter mode.", f1), ("Look for a little switch on the motor. It flips which way the blades spin.", f2), ("In winter, you want clockwise, on low.", f3), ("That pulls cool air up, and pushes the warm air stuck at the ceiling back down.", f4), ("Just turn the fan off, and let it stop completely, before you touch the switch.", f5), ("And when summer comes, flip it back.", f6)]),
 dict(name='magpie-1-boxoffice', brand=M, title='Titanic just fell out of the top 10 🚢 #boxoffice #movienews', desc='Avengers: Doomsday passed Titanic at the domestic box office after 12 days. Adjusted for ticket prices, Titanic still ranks fifth. Figures as of Dec 30, 2026.', tags='pop culture news, box office, avengers doomsday, titanic, movie news, pop magpie',
      sources=['https://screenrant.com/avengers-doomsday-dethrone-titanic-all-time-domestic-box-office-chart/', 'https://comicbook.com/movies/news/titanics-29-year-box-office-streak-has-finally-come-to-an-end-thanks-to-avengers-doomsday/', 'https://gulfnews.com/entertainment/avengers-doomsday-ends-titanics-29-year-top-10-run-upset-fans-call-for-re-release-1.500801194'],
      beats=[("Something just sank the Titanic. Again.", m1), ("Avengers Doomsday has made six hundred eighty one million dollars at home, in twelve days.", m2), ("That knocks Titanic out of the all time top ten, for the first time in twenty nine years.", m3), ("But here's the shiny bit. Adjust for ticket prices, and Titanic still ranks fifth ever.", m4), ("So, who really won? Tell me below.", m5)]),
 dict(name='magpie-2-netflix', brand=M, title='3 Netflix comebacks in January 📺 #netflix #whattowatch', desc='3 Body Problem S2 (Jan 14), Blue Eye Samurai S2 (Jan 19), Ginny & Georgia S4 (Jan 21).', tags='netflix january 2027, new on netflix, what to watch, tv news, pop magpie',
      sources=['https://www.netflix.com/tudum/articles/new-on-netflix', 'https://hypebeast.com/2026/12/new-netflix-tv-shows-films-movies-january-2027', 'https://www.sweetyhigh.com/read/netflix-new-releases-january-2027'],
      beats=[("Three big Netflix comebacks are landing this January.", n1), ("January fourteenth. Three Body Problem, season two.", n2), ("January nineteenth. Blue Eye Samurai, season two.", n3), ("January twenty first. Ginny and Georgia, season four.", n4), ("Which one are you watching first?", n5)]),
 dict(name='magpie-3-mariah', brand=M, title='Christmas is over. Nobody told the charts 🎄 #musicnews #billboard', desc='The Billboard Hot 100 dated January 2, 2027 still has All I Want for Christmas Is You at No. 1, its 26th week on top.', tags='billboard hot 100, mariah carey, music news, pop culture news, pop magpie',
      sources=['https://ca.billboard.com/charts/hot-100/2027-01-02', 'https://en.wikipedia.org/wiki/List_of_Billboard_Hot_100_number_ones_of_2027', 'https://www.kjwl.com/2026/12/28/billboard-hot-100-top-10-countdown-for-jan-2-2027-billboard-news/'],
      beats=[("Christmas is over. Somebody tell the charts.", x1), ("On the first Hot 100 dated twenty twenty seven, number one is still All I Want for Christmas Is You.", x2), ("That's twenty six weeks at number one for Mariah Carey's song.", x3), ("Wham is at number two, and Brenda Lee is at number three.", x4), ("So when does your tree come down?", x5)]),
]
if __name__ == '__main__':
    import cv2
    mode, only = sys.argv[1], sys.argv[2:]; os.makedirs('build/stills', exist_ok=True)
    for v in VIDEOS:
        if only and v['name'] not in only: continue
        if mode == 'stills':
            _, segs, total = v.setdefault('_d', drawer(v)); T = [s['t0'] + s['dur'] * 0.8 for s in segs] + [total - 0.3]
            ims = [cv2.resize(cv2.cvtColor(frame(v, x), cv2.COLOR_RGB2BGR), (360, 640), interpolation=cv2.INTER_AREA) for x in T]; ims += [np.zeros_like(ims[0])] * (7 - len(ims)); cv2.imwrite(f"build/stills/{v['name']}.jpg", np.hstack(ims), [1, 86]); print(v['name'], round(total, 1), 's', flush=True)
        else: print(v['name'], round(render(v, f"build/{v['name']}.mp4"), 1), 's', flush=True)
