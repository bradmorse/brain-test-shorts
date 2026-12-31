"""Handy Otter, Jan 4-7: dishwasher filter, limp celery, sliding cutting board, steam-clean the microwave.
python week1.py stills|render [name]"""
from shows import *
O = 'otter'; GR = (206, 214, 222); GRD = (170, 180, 190); BLUE = (96, 170, 220); SLUDGE = (120, 104, 60)

def counter(c, y=1060): rrect(c, 60, y, 900, 60, 16, WOOD); rrect(c, 90, y + 60, 840, max(10, 1190 - y - 60), 0, (150, 96, 54))
def sparkle(c, x, y, r, t, n=5, col=SUN):
    for i in range(n): star(c, x + r * math.cos(i * 6.28 / n + t * 0.7), y + r * 0.8 * math.sin(i * 6.28 / n + t * 0.7), 26, col if i % 2 else CORAL, 1, t)

# ---------------------------------------------------------------- 4 dishwasher filter
def filt(c, x, y, s=1.0, dirt=1.0, rot=0.0):
    with at(c, x, y, s, rot):
        rrect(c, -90, -170, 180, 330, 34, GR)
        for i in range(9): line(c, -74 + i * 18.5, -120, -74 + i * 18.5, 130, GRD, 1, 5)
        for i in range(8): line(c, -80, -110 + i * 33, 80, -110 + i * 33, GRD, 1, 5)
        rrect(c, -108, -200, 216, 60, 20, CORAL); rrect(c, -34, -236, 68, 50, 14, (214, 84, 44))
        for i in range(16):
            r = 13 + (i * 7) % 15; circle(c, -66 + (i * 47) % 134, -96 + (i * 71) % 220, r, SLUDGE if i % 3 else (96, 130, 60), clamp(dirt * 1.4 - (i % 5) * 0.08))
def washer(c, x, y, s=1.0, glow_=0.0, arm=0.0, filt_=True, t=0):
    with at(c, x, y, s):
        rrect(c, -330, -330, 660, 640, 40, GR); rrect(c, -290, -290, 580, 540, 24, (120, 134, 148)); rect(c, -290, 160, 290, 250, (98, 112, 126))
        for i in range(8): line(c, -250 + i * 71, -190, -250 + i * 71, -60, WHITE, 0.9, 9)
        line(c, -265, -60, 265, -60, WHITE, 0.9, 12)
        for i in range(4): oval(c, -190 + i * 125, -130, 26, 74, (236, 244, 250)); oval(c, -190 + i * 125, -130, 13, 48, (206, 222, 234))
        if filt_: rrect(c, -62, 128, 124, 78, 16, CORAL); circle(c, 0, 166, 24, (214, 84, 44)); 
        if glow_: circle(c, 0, 166, 110 + 10 * math.sin(t * 6), SUN, glow_, 14)
        with at(c, 0, 96, 1, arm): rrect(c, -210, -16, 420, 32, 16, STEEL); circle(c, 0, 0, 28, GRD)
def w1(c, t, d): washer(c, 490, 830, 0.92, 0, 0.25 * math.sin(t * 2), t=t); head(c, O, ['HIDDEN', 'FILTER'], t, 330, 122); p = 1 if t < 0.01 else pop(t, -0.3); label(c, '?', 490, 990, SUN, NAVY, 90, p)
def w2(c, t, d):
    head(c, O, ['LOOK DOWN HERE'], t, 360, 108); washer(c, 490, 840, 0.95, fin(t, 0.2), 0, t=t); y = 780 + 16 * math.sin(t * 7); line(c, 770, y - 130, 640, y + 120, CORAL, 1, 26); poly(c, [(590, y + 214), (600, y + 96), (688, y + 142)], CORAL)
def w3(c, t, d):
    head(c, O, ['TWIST + LIFT'], t, 360, 118); k = prog(t, d * 0.45, 0.6, ease_io); rrect(c, 180, 1010, 620, 170, 30, (120, 134, 148)); rrect(c, 340, 1000, 300, 40, 18, (70, 82, 96)); c.save(); c.clipRect(skia.Rect(0, 0, W, 1022)); filt(c, 490, 1010 - 200 * k, 1.05, 1, 0.12 * math.sin(t * 9) * (1 - k)); c.restore()
    if k < 0.4: arcarrow(c, 490, 780, 190, -math.pi * 0.1, -math.pi * 0.1 - 1.3 * math.pi * prog(t, 0.05, 0.5, ease_io) - 0.01, SUN)
def w4(c, t, d):
    head(c, O, ['RINSE + BRUSH'], t, 360, 116); k = prog(t, 0.3, d * 0.75, lambda p: clamp(p)); rrect(c, 640, 480, 60, 210, 20, STEEL); rrect(c, 430, 480, 270, 60, 26, STEEL); rrect(c, 430, 500, 62, 90, 14, STEEL)
    for i in range(5): u = (t * 1.6 + i / 5) % 1; rrect(c, 436 + (i % 3) * 16, 590 + 200 * u, 14, 70, 7, BLUE, 0.8)
    filt(c, 470, 960, 1.05, 1 - k, 0.1); bx = 660 + 46 * math.sin(t * 11)
    with at(c, bx, 920, 1, -0.5):
        rrect(c, -10, -26, 300, 46, 22, TEAL)
        for i in range(7): rrect(c, -4 + i * 15, 18, 10, 52, 5, WHITE)
    label(c, 'SOFT BRUSH ONLY', 690, 1160, CORAL, size=42, p=pop(t, d * 0.6))
def w5(c, t, d):
    head(c, O, ['ONCE A MONTH'], t, 360, 118); oval(c, 480, 860, 270, 270, (226, 236, 244)); oval(c, 480, 860, 190, 190, WHITE); circle(c, 480, 860, 190, (206, 222, 234), 1, 8); sparkle(c, 480, 860, 330, t, 6)
    with at(c, 480, 860, max(0.01, pop(t, 0.15))): txt(c, 'CLEAN', 0, 6, 92, 'lilita', TEAL); tick(c, 0, 80, 44, GREEN, prog(t, 0.5, 0.35), 20)

# ---------------------------------------------------------------- 5 limp celery
CEL, CELD = (150, 204, 92), (112, 170, 66)
def celery(c, x, y, s=1.0, limp=0.0, t=0.0, n=4):
    with at(c, x, y, s):
        for i in range(n):
            b = (i - (n - 1) / 2); lean = b * 34; tipx = lean * 2.2 + limp * (260 if b >= 0 else -260); tipy = -430 + limp * 330; mx, my = lean * 1.3, -300 - 60 * limp
            for w, col in ((58, CELD), (40, CEL)): curve(c, [(b * 40, 0), (mx, my), (tipx, tipy)], col, w)
            curve(c, [(b * 40 - 6, -10), (mx - 6, my), (tipx - 6, tipy)], (190, 226, 140), 6)
            lf_ = tuple(lerp(p, q, limp) for p, q in zip((74, 156, 70), (150, 150, 80)))
            for j in range(5): u = j * 1.25 + i; circle(c, tipx + 40 * math.cos(u), tipy - 20 + 34 * math.sin(u) + limp * 26, 30, lf_)
def carrot(c, x, y, s=1.0, rot=0.0):
    with at(c, x, y, s, rot):
        for q in (-0.5, 0, 0.5): curve(c, [(0, -120), (50 * q, -190), (110 * q, -250)], (74, 156, 70), 18)
        shape(c, [(-60, -120), (0, -160), (60, -120), (40, 60), (0, 200), (-40, 60), (-60, -120)], (255, 138, 44)); [line(c, -34 + 18 * i, -60 + 56 * i, 6 + 12 * i, -60 + 56 * i, (226, 104, 24), 1, 8) for i in range(3)]
def glassw(c, x, y, s=1.0, back_=True):
    with at(c, x, y, s):
        if back_: rrect(c, -130, -290, 260, 300, 30, (206, 234, 244), 0.55); rrect(c, -120, -190, 240, 192, 24, BLUE, 0.7)
        else: rrect(c, -120, -190, 240, 192, 24, BLUE, 0.35); line(c, -92, -250, -92, -60, WHITE, 0.8, 12)
def c1(c, t, d): counter(c, 1090); celery(c, 490, 1090, 1.0, 1, t); head(c, O, ['LIMP CELERY?', "DON'T TOSS IT"], t, 330, 108); 
def c2(c, t, d):
    head(c, O, ['BENDY = THIRSTY'], t, 350, 104)
    for i, (n, col, bg_) in enumerate((('BENDY', GREEN, 'KEEP'), ('SLIMY', RED, 'TOSS'))):
        x = 270 + i * 450
        with at(c, x, 810, max(0.01, pop(t, i * d * 0.35 - 0.05))):
            rrect(c, -200, -290, 400, 600, 50, WHITE); celery(c, 0, 130, 0.5, 1, t, 3)
            if i: [circle(c, -90 + 36 * j, 70 + 26 * math.sin(j * 2 + t * 3), 17, SLUDGE, 0.85) for j in range(6)]
            txt(c, n, 0, -205, 62, 'lilita', NAVY); label(c, bg_, 0, 240, col, size=54)
def c3(c, t, d):
    k = prog(t, d * 0.45, 0.5, ease_io); head(c, O, ['TRIM + SOAK'], t, 360, 118); y = lerp(1000, 1130, k); glassw(c, 490, 1160, 1.15); celery(c, 490, y, 0.88, 0.8, t); glassw(c, 490, 1160, 1.15, False)
    if k < 0.5:
        s = 0.45 * abs(math.sin(t * 8))
        for q in (-1, 1):
            with at(c, 700, 960, 1, q * s): poly(c, [(0, -10 * q), (-190, -4 * q), (0, 14 * q)], STEEL); line(c, 0, 0, 90, 24 * q, STEEL, 1, 16); circle(c, 118, 38 * q, 38, CORAL, 1, 18)
    else: label(c, 'COLD WATER', 490, 1215, TEAL, size=44, p=pop(t, d * 0.65))
def c4(c, t, d):
    head(c, O, ['1 HOUR IN', 'THE FRIDGE'], t, 330, 112); fridge(c, 440, 850, 0.84); k = prog(t, 0.2, d * 0.8, ease_io); glassw(c, 430, 950, 0.62); celery(c, 430, 935, 0.5, 0.8 * (1 - k), t); glassw(c, 430, 950, 0.62, False)
    circle(c, 800, 640, 104, WHITE); circle(c, 800, 640, 104, NAVY, 1, 12); u = -math.pi / 2 + k * 2 * math.pi; line(c, 800, 640, 800 + 74 * math.cos(u), 640 + 74 * math.sin(u), CORAL, 1, 12); line(c, 800, 640, 800 + 42, 640, NAVY, 1, 12)
def c5(c, t, d):
    head(c, O, ['CRUNCH IS BACK'], t, 360, 108); counter(c, 1090); celery(c, 490, 1090, 1.0, 1 - prog(t, 0.0, 0.6, lambda p: back(p)), t); sparkle(c, 490, 800, 370, t, 7); label(c, 'CRUNCH!', 790, 560, CORAL, p=pop(t, d * 0.45) * (1 + 0.05 * math.sin(t * 14)), size=60)
def c6x(c, t, d): c1(c, t, d); carrot(c, 850, 960, 0.8, 0.3)

# ---------------------------------------------------------------- 6 cutting board
def board(c, x, y, s=1.0, rot=0.0, veg=True):
    with at(c, x, y, s, rot):
        rrect(c, -300, -46, 600, 70, 26, (150, 98, 54)); rrect(c, -300, -70, 600, 76, 26, (214, 158, 96)); circle(c, 250, -34, 16, (150, 98, 54)); [line(c, -260, -50 + i * 16, 190, -50 + i * 16, (194, 138, 80), 1, 5) for i in range(3)]
        if veg:
            for i in range(4): circle(c, -200 + i * 56, -92, 30, (255, 138, 44)); circle(c, -200 + i * 56, -92, 17, (255, 176, 96))
def knife(c, x, y, s=1.0, rot=0.0):
    with at(c, x, y, s, rot): shape(c, [(-250, 0), (-140, 56), (40, 54), (40, 20), (40, -10), (-120, -12), (-250, 0)], (214, 222, 232)); rrect(c, 36, -20, 170, 54, 20, NAVY); circle(c, 80, 7, 7, STEEL); circle(c, 150, 7, 7, STEEL)
def towel(c, x, y, w=560, wet=1.0, a=1.0):
    rrect(c, x - w / 2, y - 16, w, 26, 12, tuple(lerp(p, q, wet) for p, q in zip((250, 250, 250), (176, 218, 236))), a)
    for i in range(9): circle(c, x - w / 2 + 30 + i * (w - 60) / 8, y - 3, 4, WHITE, a)
def k1(c, t, d):
    x = 490 + 90 * math.sin(t * 6); counter(c, 1010); board(c, x, 1004, 1.0, 0.03 * math.sin(t * 6)); knife(c, x + 90, 830, 0.9, -0.35)
    for q in (-1, 1):
        for i in range(3): line(c, 490 + q * (380 + i * 26), 930 + i * 18, 490 + q * (430 + i * 26), 930 + i * 18, CORAL, 0.9, 10)
    head(c, O, ['SLIDING', 'BOARD?'], t, 330, 124)
def k2(c, t, d):
    head(c, O, ['WET + WRING'], t, 360, 118); k = prog(t, d * 0.4, 0.5, ease_io)
    rrect(c, 430, 460, 300, 60, 26, STEEL, 1 - k); rrect(c, 430, 480, 62, 90, 14, STEEL, 1 - k)
    with at(c, 490, 860, 1, 0.12 * math.sin(t * 9) * k):
        wd = lerp(190, 330, k); hh = lerp(190, 62, k); rrect(c, -wd, -hh, 2 * wd, 2 * hh, 40, (190, 226, 240))
        for i in range(6): curve(c, [(-wd + 40 + i * wd / 3.2, -hh + 8), (-wd + 70 + i * wd / 3.2, 0), (-wd + 40 + i * wd / 3.2 + 60 * k, hh - 8)], WHITE, 9, 0.9)
    for i in range(7): u = (t * 1.5 + i / 7) % 1; oval(c, 300 + i * 64, 950 + 210 * u, 11, 17, BLUE, (1 - u))
def k3(c, t, d):
    head(c, O, ['UNDER THE BOARD'], t, 350, 104); counter(c, 1010); towel(c, 490, 1002, 560 * max(0.05, prog(t, 0.0, 0.4))); y = lerp(660, 990, prog(t, d * 0.45, 0.35, ease_io)); board(c, 490, y, 1.0, 0, False)
    if y < 900: [poly(c, [(250 + i * 240 - 34, 800), (250 + i * 240 + 34, 800), (250 + i * 240, 850)], CORAL) for i in range(3)]
def k4(c, t, d):
    head(c, O, ['LOCKED IN PLACE'], t, 350, 106); counter(c, 1010); towel(c, 490, 1002); board(c, 490, 990); yy = 70 * abs(math.sin(t * 7)); knife(c, 560, 850 - yy, 0.95, -0.12); tick(c, 850, 620, 72, GREEN, prog(t, d * 0.4, 0.35))
def k5(c, t, d):
    head(c, O, ['DAMP, NOT', 'DRIPPING'], t, 330, 116)
    for i, (n, col) in enumerate((('DAMP', GREEN), ('SOAKED', RED))):
        with at(c, 270 + i * 450, 850, max(0.01, pop(t, i * d * 0.3 - 0.05))):
            rrect(c, -200, -240, 400, 510, 50, WHITE); rrect(c, -130, -110, 260, 170, 26, (190, 226, 240) if i == 0 else (120, 186, 226)); [line(c, -100, -76 + j * 34, 100, -76 + j * 34, WHITE, 0.9, 7) for j in range(4)]
            if i: [oval(c, -110 + j * 44, 86 + 60 * ((t * 1.4 + j / 6) % 1), 11, 17, BLUE) for j in range(6)]; xmark(c, 0, -26, 76, RED, prog(t, d * 0.5, 0.35), 26)
            else: tick(c, 0, -26, 70, GREEN, prog(t, d * 0.2, 0.35), 26)
            txt(c, n, 0, 215, 58, 'lilita', NAVY)

# ---------------------------------------------------------------- 7 microwave
def micro(c, x, y, s=1.0, dirt=0.0, on=0.0, inner=None, t=0, door=0.0):
    with at(c, x, y, s):
        rrect(c, -380, -250, 760, 480, 44, (70, 82, 104)); rrect(c, -340, -210, 530, 400, 26, tuple(lerp(p, q, on) for p, q in zip((206, 216, 226), (255, 236, 170))))
        rrect(c, 216, -210, 134, 400, 20, (50, 60, 80)); rrect(c, 232, -190, 102, 58, 10, (120, 230, 170) if on else (90, 104, 124))
        for i in range(6): circle(c, 256 + (i % 2) * 54, -90 + (i // 2) * 62, 19, GRD)
        rrect(c, 236, 110, 94, 54, 14, CORAL); oval(c, -75, 150, 210, 22, (176, 192, 206))
        for i in range(15): circle(c, -306 + (i * 191) % 463, -176 + (i * 113) % 283, 12 + (i * 5) % 17, (206, 92, 50) if i % 3 else (196, 150, 50), clamp(dirt * 1.3 - (i % 5) * 0.07))
        if inner: inner()
def bowl(c, x, y, s=1.0, t=0, steam=0.0, spoon=True):
    with at(c, x, y, s):
        if spoon: line(c, 30, -20, 150, -190, (176, 116, 66), 1, 20); oval(c, 158, -204, 30, 40, (176, 116, 66))
        shape(c, [(-150, -60), (-140, 80), (0, 84), (140, 80), (150, -60), (0, -40), (-150, -60)], (120, 200, 210)); oval(c, 0, -60, 150, 30, (190, 232, 244))
        for q in (-70, 30): circle(c, q, -62, 27, SUN); circle(c, q, -62, 18, (255, 232, 140)); [line(c, q, -62, q + 16 * math.cos(j * 1.05), -62 + 16 * math.sin(j * 1.05), SUN, 1, 4) for j in range(6)]
        if steam:
            for i in range(4):
                u = (t * 0.6 + i / 4) % 1; X = -90 + i * 60; curve(c, [(X, -90 - 150 * u), (X + 34, -130 - 150 * u), (X, -170 - 150 * u), (X - 34, -210 - 150 * u), (X, -250 - 150 * u)], WHITE, 14, steam * math.sin(math.pi * u) * 0.9)
def m1_(c, t, d): micro(c, 490, 880, 0.98, 1, 0, t=t); head(c, O, ["DON'T SCRUB.", 'STEAM IT.'], t, 330, 112)
def m2_(c, t, d):
    head(c, O, ['WATER + LEMON'], t, 360, 112); bowl(c, 470, 960, 1.7 * max(0.01, pop(t, -0.15)), t, spoon=t > d * 0.5); label(c, 'WOODEN SPOON IN', 560, 1180, CORAL, size=44, p=pop(t, d * 0.55))
def m3_(c, t, d):
    head(c, O, ['3 MINUTES'], t, 360, 126); micro(c, 490, 850, 0.98, 1, 1, lambda: bowl(c, -75, 80, 0.72, t, 0.9), t); n = 180 - int(prog(t, 0.1, d * 0.85, lambda p: clamp(p)) * 180); label(c, f'{n // 60}:{n % 60:02d}', 490, 1155, NAVY, SUN, 70)
def m4_(c, t, d):
    head(c, O, ['DOOR SHUT', '5 MORE MINUTES'], t, 330, 102); k = prog(t, 0.2, d * 0.8, ease_io); micro(c, 490, 860, 0.98, 1 - 0.45 * k, 0, lambda: (rrect(c, -340, -210, 530, 400, 26, WHITE, 0.35 + 0.15 * math.sin(t * 2)), bowl(c, -75, 80, 0.72, t, 1.0)), t); label(c, 'LET THE STEAM WORK', 490, 1165, TEAL, size=44, p=pop(t, d * 0.4))
def m5_(c, t, d):
    head(c, O, ['HOT BOWL!', 'NOW WIPE'], t, 330, 112); k = prog(t, d * 0.35, d * 0.55, ease_io); micro(c, 490, 870, 0.98, 0.55 * (1 - k), 0, None, t); x = lerp(230, 600, 0.5 + 0.5 * math.sin(t * 6)); y = 790 + 70 * math.sin(t * 3)
    if t > d * 0.3: rrect(c, x - 74, y - 54, 148, 108, 24, SUN); [line(c, x - 48, y - 26 + j * 26, x + 48, y - 26 + j * 26, (240, 170, 40), 1, 6) for j in range(3)]
    if k > 0.8: sparkle(c, 420, 850, 230, t, 5)

NOTE = 'Narration is AI-generated. Animation by Handy Otter.'
WEEK = [
 dict(name='otter-4-dishwasher', brand=O, loop=True, title='Your dishwasher may have a hidden filter 🍽️ #lifehack #cleaningtips', tt='Your dishwasher may have a hidden filter 🍽️ #lifehack #cleaningtips #hometips',
      desc='Many dishwashers have a removable filter at the bottom. Twist it out, rinse it, brush it gently and put it back about once a month. Models differ, so check your manual.', tags='life hacks,cleaning tips,dishwasher filter,how to clean dishwasher,home tips,handy otter',
      sources=[('Dishwasher filters (Whirlpool)', 'https://www.whirlpool.com/blog/kitchen/fixing-removing-and-replacing-dishwasher-filters.html'), ('How to clean a dishwasher (Consumer Reports)', 'https://www.consumerreports.org/dishwashers/how-to-clean-a-dishwasher-a1075685014/'), ('How to clean a dishwasher filter (AppliancePartsPros)', 'https://www.appliancepartspros.com/b/?p=24761')],
      beats=[("Your dishwasher probably has a filter.", w1), ("Look at the bottom, near the spray arm.", w2), ("Twist it, and lift it out.", w3), ("Rinse it, and brush off the gunk. Soft brush only.", w4), ("Do it about once a month for cleaner dishes.", w5), ("So if your glasses feel gritty, remember,", w1)]),
 dict(name='otter-5-celery', brand=O, loop=True, title="Don't throw out limp celery 🥬 #lifehack #kitchentips", tt="Don't throw out limp celery 🥬 #lifehack #kitchentips #foodwaste",
      desc="Limp celery is usually just short on water. Trim the ends and stand it in cold water in the fridge for about an hour, or overnight. It works on carrots too. If it's slimy or smells bad, throw it out.", tags='life hacks,kitchen tips,celery,revive vegetables,food waste,handy otter',
      sources=[("The best way to revive wilted produce (America's Test Kitchen)", 'https://www.americastestkitchen.com/how-tos/10001-the-best-way-to-revive-wilted-produce'), ('Reviving wilted produce (Farm Fresh To You)', 'https://blog.farmfreshtoyou.com/2026/07/reviving-wilted-produce.html'), ('How to revive limp celery (Chowhound)', 'https://www.chowhound.com/1760576/how-revive-limp-celery/')],
      beats=[("Don't throw out limp celery.", c1), ("If it's bendy, not slimy, it's just thirsty.", c2), ("Trim the ends, and stand it in cold water.", c3), ("Give it an hour in the fridge.", c4), ("It soaks the water up, and the crunch comes back.", c5), ("It works on carrots too. So next time,", c1)]),
 dict(name='otter-6-board', brand=O, loop=True, title='Stop your cutting board from sliding 🔪 #lifehack #kitchentips', tt='Stop your cutting board from sliding 🔪 #lifehack #kitchentips #cookingtips',
      desc='Put a damp paper towel or thin dish towel flat under the board. It grips the counter and keeps the board still while you cut. Damp, not dripping.', tags='life hacks,kitchen tips,cutting board,knife safety,cooking tips,handy otter',
      sources=[('Safely using and caring for cutting boards (MSU Extension)', 'https://www.canr.msu.edu/resources/safely-using-and-caring-for-cutting-boards'), ('Keeping a cutting board from slipping (The Kitchn)', 'https://www.thekitchn.com/the-best-trick-for-keeping-a-cutting-board-from-slipping-235222'), ('The safest way to use your cutting board (Simply Recipes, via AOL)', 'https://www.aol.com/lifestyle/safest-way-cutting-board-wont-160100897.html')],
      beats=[("Stop your cutting board from sliding.", k1), ("Take a paper towel, wet it, and wring it out.", k2), ("Lay it flat, with the board on top.", k3), ("Now it grips the counter, and stays put.", k4), ("Just keep it damp, not dripping. Too much water gets slippery.", k5), ("So before you pick up the knife,", k1)]),
 dict(name='otter-7-microwave', brand=O, loop=True, title="Don't scrub your microwave. Steam it 🍋 #lifehack #cleaningtips", tt="Don't scrub your microwave. Steam it 🍋 #lifehack #cleaningtips #cleaning",
      desc='Heat a microwave-safe bowl of water and lemon, with a wooden spoon in it, for about 3 minutes. Leave the door shut for 5 more, then wipe. The spoon helps stop the water from suddenly boiling over. The bowl, water and steam will be very hot.', tags='life hacks,cleaning tips,clean microwave,lemon,kitchen cleaning,handy otter',
      sources=[('How to clean a microwave (Bob Vila)', 'https://www.bobvila.com/articles/how-to-clean-a-microwave.md'), ("How to clean a microwave (Tom's Guide)", 'https://www.tomsguide.com/au/how-to/how-to-clean-a-microwave'), ('How to clean a microwave (CNN Underscored)', 'https://amp.cnn.com/cnn/cnn-underscored/home/how-to-clean-microwave')],
      beats=[("Don't scrub your microwave. Steam it.", m1_), ("Water and lemon in a microwave safe bowl, with a wooden spoon in it.", m2_), ("Run it for three minutes.", m3_), ("Then keep the door shut for five more.", m4_), ("Careful, that bowl is hot. Now just wipe.", m5_), ("So next time it's splattered,", m1_)]),
]
def fulldesc(v): return v['desc'] + '\n\nSources\n' + '\n'.join(f'- {n}: {u}' for n, u in v['sources']) + '\n\n' + NOTE
if __name__ == '__main__':
    import cv2
    mode, only = sys.argv[1], sys.argv[2:]; os.makedirs('build/stills', exist_ok=True)
    for v in WEEK:
        if only and v['name'] not in only: continue
        if mode == 'stills':
            _, segs, total = v.setdefault('_d', drawer(v)); T = [0] + [s['t0'] + s['dur'] * f for s in segs[:-1] for f in (0.4, 0.88)][1:]
            cv2.imwrite(f"build/stills/{v['name']}.jpg", np.hstack([cv2.resize(cv2.cvtColor(frame(v, x), cv2.COLOR_RGB2BGR), (240, 427), interpolation=cv2.INTER_AREA) for x in T]), [1, 88]); print(v['name'], round(total, 1), 's', flush=True)
        else: print(v['name'], round(render(v, f"build/{v['name']}.mp4"), 1), 's', flush=True)
