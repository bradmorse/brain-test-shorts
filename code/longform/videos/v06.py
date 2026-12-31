"""Video 6: 117 People Vanished, Leaving One Word: The Lost Colony of Roanoke (The Eureka Archive)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *

DEFAULT_STYLE = 'teal'
MOOD = 'mystery'
STYLE = {i: 'night' for i in (0, 1, 2, 3, 9, 11, 22, 23, 24, 25, 30, 46, 57, 78, 85)}
STYLE.update({i: 'dark' for i in (4, 31, 39, 50, 51, 65, 71, 73)})
STYLE.update({i: 'sand' for i in (26, 58)})
for _i in (5, 16, 23, 36, 47, 60, 78):
    STYLE[('card', _i)] = 'night'
DUSK0, DUSK1 = (10, 34, 50), (214, 130, 74)


def beach(c, y, a=1.0, col=SAND1, col2=SAND2):
    pts = [(x, y + math.sin(x * 0.004) * 16) for x in range(-600, W + 640, 40)]
    poly(c, pts + [(W + 600, H + 500), (-600, H + 500)], col, a)
    for k in range(5): c.drawPath(path([(x, y + 50 + k * 46 + math.sin(x * 0.006 + k) * 12) for x in range(-600, W + 640, 60)], close=False), P(col2, a * 0.4, stroke=4))


def dawnscene(c, t, night=0.0, a=1.0, fire=0.0):
    sky(c, lerp_col((16, 48, 66), (4, 12, 22), night), lerp_col((238, 156, 84), (16, 44, 58), night), 640, a)
    stars(c, t, a * (0.2 + 0.8 * night), 90, 460)
    if night < 0.8: glow(c, 420, 640, 700, 'amber', 0.4 * a * (1 - night))
    sea(c, 640, t, a, lerp_col((44, 84, 96), (8, 34, 46), night), lerp_col((12, 44, 56), (3, 16, 24), night), sparkle=(420, (255, 200, 120)) if night < 0.6 else None)


def b0(c, t, dur, ctx):
    q = cuer(ctx, dur); tl = q('A small boat'); tn = q('All night'); te = q('Nobody')
    night = 1 - 0.55 * prog(t, 0, dur * 0.6, smooth)
    with look(c, kf(t, [(0, 1.14), (dur, 1.0)], smooth), 960, 560):
        dawnscene(c, t, night)
        woods(c, 700, t, 1, cols=((14, 44, 48), (10, 34, 38), (7, 26, 30)), x0=1050, x1=2400, h=330)
        beach(c, 830)
        bx = kf(t, [(0, -160), (tl + 2.4, 800)], ease_out)
        rowboat(c, bx, 812, 460, 1, t, 4, lantern_=True, row=t < tl + 2.6)
        notes(c, t, bx + 150, 700, 1700, 520, 9, prog(t, tn, 0.6) * (1 - prog(t, te, 0.8)))
    text(c, 'AUGUST 18, 1590', W / 2, 180, 104, 'black', 400, 'cream', alpha=prog(t, 0.2, 0.5) * (1 - prog(t, tn, 0.4)), reveal=prog(t, 0.2, 0.9, smooth))
    text(c, 'Roanoke Island', W / 2, 260, 48, 'serif', 400, 'amber', alpha=prog(t, 0.9, 0.5) * (1 - prog(t, tn, 0.4)))
    slamtext(c, 'NOBODY ANSWERS', t, te, 220, 100, 'cream')


def b1(c, t, dur, ctx):
    q = cuer(ctx, dur); tn = q('One hundred'); td = q('including'); tg = q('his baby')
    with cam(c, t, dur, (1.0, 1.06)):
        glow(c, 960, 700, 900, 'amber', 0.14)
        dk = 1 - 0.72 * prog(t, td, 0.6)
        crowd117(c, 960, 930, 117, prog(t, tn - 0.8, 1.0) * dk)
        w1 = 1 - prog(t, tn - 0.4, 0.5)
        if w1 > 0:
            glow(c, 960, 620, 460, 'amber', 0.35 * w1); fig(c, 960, 960, 620, (206, 192, 160), w1, kind='hat', cloak=(150, 96, 44), staff='stick'); tag(c, 'JOHN WHITE', 960, 250, 60, 'amber', 'ink', w1 * fin(t, 0.3))
        g = fin(t, td, 0.6)
        if g > 0:
            glow(c, 960, 640, 420, 'amber', 0.55 * g); fig(c, 930, 900, 480, 'amber', g, kind='hood', arm=0.35)
            b = pop(t, tg)
            oval(c, 1010, 640, 62 * b, 34 * b, 'cream', g); circle(c, 1058, 624, 24 * b, (236, 200, 160), g)
            tag(c, 'DAUGHTER', 700, 560, 44, 'cream', 'ink', g); tag(c, 'GRANDDAUGHTER', 1330, 640, 44, 'cream', 'ink', clamp(b))
    v = int(117 * ease_out(clamp((t - tn) / 1.4)))
    if t > tn: text(c, f'{v} PEOPLE', W / 2, 190, 130, 'black', 400, 'amber', alpha=1)


def b2(c, t, dur, ctx):
    q = cuer(ctx, dur); te = q('And the settlement')
    with cam(c, t, dur, (1.03, 1.1)):
        gone = prog(t, te - 0.4, 1.8, smooth)
        glow(c, 960, 700, 900, 'amber', 0.16 * (1 - gone)); crowd117(c, 960, 930, 117, 0.10 * gone, col='muted'); crowd117(c, 960, 930, 117, 0.85, gone=gone)
        a = 1 - prog(t, te, 0.5)
        c.save(); c.translate(0, -70)
        rrect(c, 850, 470, 220, 110, 16, (236, 200, 160), a); rrect(c, 850, 470, 220, 34, 16, 'cream', a)
        for k in range(3):
            x = 895 + k * 65; rect(c, x - 7, 410, x + 7, 472, 'red' if k % 2 else 'blue', a)
            flame(c, x, 408, 26, t + k, a * (1 - prog(t, te - 0.5 + k * 0.1, 0.2)))
            smoke(c, x, 400, t, a * prog(t, te - 0.4, 0.2), 3, 14, k)
        c.restore()
    text(c, 'HER 3RD BIRTHDAY', W / 2, 210, 100, 'black', 400, 'cream', alpha=prog(t, 0.2, 0.4) * (1 - prog(t, te, 0.4)))
    slamtext(c, 'EMPTY.', t, te + 0.7, 320, 190, 'amber')


def dusk_clearing(c, t, a=1.0, prints=1.0):
    sky(c, DUSK0, DUSK1, 700, a); stars(c, t, 0.5 * a, 60, 380); woods(c, 720, t, a, h=360)
    rect(c, -600, 820, W + 600, H + 500, (22, 48, 42), a); vgrad(c, -600, 820, W + 600, H + 300, (44, 74, 58), (10, 26, 26), a)
    for k in range(9):
        u = k / 8; footprint(c, 1120 + u * 560 + (k % 2) * 26, 960 - u * 110, 0.2, 'boot', 1.5 - u * 0.9, (120, 120, 90), a * prints * (0.7 - 0.5 * u))


def b3(c, t, dur, ctx):
    q = cuer(ctx, dur); tc = q('CROATOAN') - 0.5
    with look(c, kf(t, [(0, 1.0), (dur, 1.22)], smooth), 960, kf(t, [(0, 540), (dur, 500)], smooth)):
        dusk_clearing(c, t); thepost(c, 960, 960, 860, 230, 1, clamp((t - tc) / max(1.0, dur - tc - 0.5)), t)
        grass(c, 700, 1240, 968, t, 40, 60)
    tag(c, 'ONE WORD', 420, 300, 84, 'cream', 'ink', fin(t, 0.3))


def b4(c, t, dur, ctx):
    q = cuer(ctx, dur); th = q('headlines'); te = q('By the end'); tw_ = q("what it doesn't")
    with cam(c, t, dur, (1.0, 1.04)):
        a = 1 - prog(t, te, 0.5)
        if a > 0:
            line(c, 200, 900, 200 + 1520 * prog(t, 0.1, 1.2, ease_io), 900, 'amber', a, 10)
            for x, s in ((200, '1590'), (1720, '2025')): circle(c, x, 900, 16, 'cream', a); text(c, s, x, 985, 60, 'black', 400, 'cream' if x < 900 else 'amber', alpha=a)
            for k, (x, y, r, l) in enumerate(((620, 390, -7, ['MYSTERY', 'SOLVED?']), (1310, 350, 6, ['LOST COLONY', 'FOUND?']), (960, 560, -1, ['AFTER 435 YEARS'],))):
                s, al = slam(t, th + k * 0.35); news(c, x, y, 640 if k != 2 else 760, l, al * a, r, s)
        for k, x in enumerate((420, 960, 1500)):
            p = pop(t, te + 0.4 + k * 0.4)
            if p <= 0: continue
            rrect(c, x - 220 * p, 520 - 250 * p, 440 * p, 460 * p, 24, 'panel', 1, stroke=('amber', 4), shadow=True)
            with at(c, x, 500, p):
                if k == 0:
                    rrect(c, -140, -130, 280, 240, 6, PAPY); polyline(c, [(-120, 60), (-40, 20), (10, 50), (60, -40), (120, -90)], (130, 94, 50), 1, 6)
                    rrect(c, -20, -40, 70, 60, 3, (250, 240, 214), 1, stroke=((150, 120, 80), 3)); glow(c, 15, -10, 90, 'amber', 0.5 + 0.3 * math.sin(t * 3))
                elif k == 1: dare_stone(c, 0, -10, 0.72)
                else: flakes(c, 0, 90, 260, 170, 50, t=t); magnifier(c, -10, -10, 110)
            text(c, ('A HIDDEN MAP', 'A CARVED STONE', 'IRON FLAKES')[k], x, 690, 38, 'sans', 800, 'cream', alpha=clamp(p))
    cap(c, 'WHAT THE EVIDENCE REALLY SHOWS', t, te + 0.2, 180, 58, 'amber')
    cap(c, "AND WHAT IT DOESN'T", t, tw_, 900, 58, 'cream')


# ===================== 1. A colony in the wrong place =====================
def b5(c, t, dur, ctx):
    with cam(c, t, dur, (1.0, 1.12)):
        compass_rose(c, 960, 520, 340, 1, kf(t, [(0, 0.0), (1.6, 7.2), (dur * 0.7, 2.4), (dur, 2.6)], ease_io))
        circle(c, 960, 520, 390, 'amber', 0.8, 5); circle(c, 960, 520, 410, 'cream', 0.3, 2)
    cap(c, 'IT STARTED BADLY', t, 0.6, 1010, 66, 'amber')


def b6(c, t, dur, ctx):
    q = cuer(ctx, dur); tc = q('The colonists were'); td = q('Their destination')
    z = 3.0
    G = medmap(c, (-38, 44), z * (1 + 0.05 * t / dur), 1, hl={'gb': (80, 140, 120)})
    P0, P1 = G(-4.2, 50.3), G(-75.6, 36.2)
    route = bez(P0, G(-40, 26), P1, 40)
    p = prog(t, 0.6, max(2, td - 0.6), ease_io); polyline(c, route, 'cream', 0.8, 5, p, dash=[16, 12])
    for k in range(3):
        (x, y), d = boatpath(route, p - k * 0.05); galleon(c, x, y, 150, prog(t, 0.4, 0.4), t + k, -1)
    pin(c, *P0, t, 'PLYMOUTH', 1, 0.2, side='below', size=38)
    cx, cy = G(-76.0, 37.3); r = pop(t, td)
    if r > 0:
        for k in range(3): circle(c, cx, cy, (24 + k * 22) * r, 'green', 0.9, 6)
        tag(c, 'CHESAPEAKE BAY', cx + 110, cy - 70, 44, 'green', 'ink', clamp(r), align='left')
    date_box(c, 'MAY 1587', 1560, 190, fin(t, 0.2), 60)
    cap(c, 'ROANOKE WAS NOT THE PLAN', t, tc, 1000, 58, 'amber')


def b7(c, t, dur, ctx):
    q = cuer(ctx, dur); tr = q('refused') - 0.2; tp = q('Simon')
    G = ncmap(c, -75.2, 36.3, kf(t, [(0, 330), (dur, 390)], smooth), 1, t, roan=0.6)
    a = G(-74.0, 35.5); b = G(-75.35, 35.95); ch = G(-75.8, 37.02)
    p = prog(t, 0.2, max(1.5, tr - 1.0), ease_out)
    for k in range(3): galleon(c, lerp(a[0], b[0], p) + k * 95, lerp(a[1], b[1], p) + k * 60, 170, 1, t + k, -1)
    polyline(c, [b, G(-75.2, 36.5), ch], 'cream', 0.9, 7, prog(t, 0.8, 1.6), dash=[16, 14])
    tag(c, 'CHESAPEAKE', ch[0] - 30, ch[1] - 20, 42, 'green', 'ink', 1, align='right'); tag(c, 'ROANOKE', *(G(-75.8, 35.87)), 42, 'amber', 'ink', 1, align='right')
    tag(c, 'OUTER BANKS', G(-75.35, 35.4)[0], G(-75.35, 35.4)[1], 40, 'cream', 'ink', fin(t, 0.8), align='left')
    x, y = G(-75.22, 36.46); s, al = slam(t, tr)
    if al > 0: cross(c, x, y, 130 * s, 'red', al)
    name_card(c, 1540, 190, 'SIMON FERNANDES', fin(t, tp), "the fleet's pilot", size=48)
    cap(c, 'REFUSED TO GO FARTHER', t, tr + 0.3, 1000, 60, 'red')


def b8(c, t, dur, ctx):
    q = cuer(ctx, dur); tg = q('An earlier'); tb = q('only the bones')
    with cam(c, t, dur, (1.02, 1.12), ((30, 0), (-30, 0))):
        g = prog(t, tb - 0.6, 1.2)
        sky(c, lerp_col((40, 84, 90), (40, 54, 60), g), lerp_col((150, 160, 130), (96, 108, 106), g), 640); woods(c, 650, t, 1, cols=((22, 58, 54), (18, 48, 46), (14, 40, 40)))
        rect(c, -400, 760, W + 400, H + 300, lerp_col((84, 104, 70), (76, 86, 76), g)); palisade(c, 380, 860, 800, 210, 1, (96, 80, 62), 4); palisade(c, 1130, 1540, 800, 170, 1, (96, 80, 62), 7)
        cottage(c, 1010, 800, 270, 250, 1, (104, 88, 70), (112, 104, 78), 0.62); grass(c, 200, 1740, 830, t, 130, 110, 1, (96, 124, 80))
        if t > tb - 0.4:
            a = fin(t, tb - 0.4)
            with at(c, 960, 905, 1.4, -8):
                rrect(c, -110, -11, 220, 22, 11, (232, 226, 206), a)
                for sx in (-1, 1): circle(c, sx * 112, -12, 17, (232, 226, 206), a); circle(c, sx * 112, 12, 17, (232, 226, 206), a)
    cap(c, 'AN EARLIER GARRISON', t, tg, 170, 58, 'cream', 1, tb - 0.2); cap(c, 'ONLY BONES', t, tb, 170, 70, 'red')


def b9(c, t, dur, ctx):
    q = cuer(ctx, dur); tf = q('He was found'); ts = q('shot with') - 0.2
    with cam(c, t, dur, (1.0, 1.08)):
        d = prog(t, tf - 0.3, 0.8)
        sky(c, (24, 62, 74), (170, 150, 110), 560); woods(c, 560, t, 1, cols=((18, 52, 50), (14, 44, 42), (12, 38, 38))); sea(c, 640, t, 1, (52, 104, 108), (20, 60, 70))
        x = 960 + math.sin(t * 0.5) * 40
        with at(c, x, 850 + 60 * d, 1, 70 * d):
            fig(c, 0, 0, 330, SIL, 1 - 0.6 * d, arm=0.7); line(c, 90, -190, 210, 10, WOOD, 1 - d, 8); circle(c, 226, 40, 44, 'cream', 1 - d, 5)
        for k in range(4):
            cx = 520 + k * 260 + math.sin(t + k) * 14; oval(c, cx, 960, 26, 16, (206, 92, 60)); [line(c, cx + s * 22, 962, cx + s * 44, 976 - j * 12, (206, 92, 60), 1, 5) for s in (-1, 1) for j in range(3)]
        rect(c, -400, -400, W + 400, H + 400, (6, 14, 18), 0.62 * d)
    if t > ts - 0.4:
        n = int(clamp((t - ts) / 1.0) * 16 + 0.999)
        for k in range(n):
            r = rng(k + 3).random(3); p = prog(t, ts + k * 1.0 / 16, 0.16); y = 320 + (k % 8) * 74
            feather_arrow(c, lerp(-300, 560 + r[0] * 90 + (k // 8) * 540, p), y, 260, 0, 1, 'cream' if k % 2 else 'red')
        text(c, str(n), 1520, 640, 330, 'black', 400, 'amber'); text(c, 'ARROWS', 1520, 740, 70, 'sans', 800, 'cream')
    name_card(c, 960, 130, 'GEORGE HOWE', fin(t, 0.8), '6 days after landing', size=52)


def b10(c, t, dur, ctx):
    q = cuer(ctx, dur); tm = q('Manteo'); ts = q('who had'); tc = q('His people'); tk = q('They said')
    G = ncmap(c, -75.45, 35.5, kf(t, [(0, 520), (dur, 560)], smooth), 1, t, croa=fin(t, tc, 0.8), roan=0.5)
    R, K = G(*P_ROAN), G(-75.7, 35.18)
    tag(c, 'ROANOKE', R[0] - 70, R[1] - 6, 44, 'cream', 'ink', 1, align='right'); tag(c, 'CROATOAN', K[0] + 170, K[1] + 40, 54, 'amber', 'ink', fin(t, tc), align='left')
    a = fin(t, tm - 0.3)
    rrect(c, 1330, 130, 460, 620, 26, 'ink', 0.8 * a, stroke=('amber', 4), shadow=True); glow(c, 1560, 440, 260, 'amber', 0.3 * a)
    fig(c, 1560, 640, 420, (150, 96, 62), a, cloak=(96, 60, 40)); text(c, 'MANTEO', 1560, 710, 56, 'black', 400, 'amber', alpha=a)
    p = prog(t, ts, 2.4, ease_io)
    if 0 < p:
        pts = arc_pts((1440, 230), (1700, 230), 0.4) + arc_pts((1700, 240), (1440, 240), 0.35); polyline(c, pts, 'cream', a, 4, p, dash=[10, 8]); (x, y), d = boatpath(pts, p); galleon(c, x, y + 8, 70, a, t, d)
        tag(c, 'TO ENGLAND AND BACK', 1560, 820, 42, 'cream', 'ink', fin(t, ts))
    if t > tk:
        m = G(-76.0, 35.75); s, al = slam(t, tk); circle(c, *m, 34 * s, 'red', al); cross(c, *m, 34, 'cream', al); tag(c, 'A RIVAL GROUP?', m[0], m[1] + 90, 42, 'red', 'ink', al)


def b11(c, t, dur, ctx):
    q = cuer(ctx, dur); tb = q('but the people'); tf = q('their own'); td = q('It was a')
    with cam(c, t, dur, (1.0, 1.1), ((40, 0), (-30, 0))):
        sky(c, (4, 14, 26), (20, 50, 62), 700); stars(c, t, 1, 80, 420); moon(c, 330, 200, 50); woods(c, 660, t)
        rect(c, -400, 760, W + 400, H + 300, (16, 40, 38)); lit = prog(t, tb - 0.3, 0.8)
        for k, (x, w_) in enumerate(((1120, 270), (1420, 330), (1700, 260))): longhouse(c, x, 800 + (k % 2) * 24, w_, 170, 1, lit=lit, t=t)
        mv = min(t, tb - 0.2); go = prog(mv, 0, tb, smooth)
        for k in range(8):
            x = -80 + go * 700 + k * 74 - (k % 3) * 30; fig(c, x, 900 + (k % 3) * 26, 210, (3, 9, 12), 1, kind='helmet' if k % 3 == 0 else 'hat', staff='spear' if k % 2 else None, walk=t if t < tb - 0.2 else None, arm=0.2)
        for k in range(5): fig(c, 1080 + k * 140, 900, 190, lerp_col((8, 24, 28), (166, 106, 66), lit), 1, cloak=(90, 58, 40) if k % 2 else None, face=-1)
    tag(c, 'CROATOANS', 1400, 560, 66, 'amber', 'ink', fin(t, tb)); tag(c, 'FRIENDS', 1400, 640, 56, 'cream', 'ink', fin(t, tf))
    if t > td: flash(c, t, td, 0.4, 'red'); crack(c, 14, (930, -40), (860, 1120), prog(t, td, 0.5), (0, 0, 0), 18, 1, 3, 12, 0.3, 'red')
    slamtext(c, 'DISASTER', t, td, 260, 160, 'red')


def b12(c, t, dur, ctx):
    q = cuer(ctx, dur); tn = q('named lord'); ta = q('And on August'); tg = q('gave birth')
    with cam(c, t, dur, (1.0, 1.06)):
        a = 1 - prog(t, ta - 0.2, 0.5)
        if a > 0:
            glow(c, 960, 520, 600, 'amber', 0.25 * a); fig(c, 720, 900, 560, (150, 96, 62), a, cloak=(96, 60, 40));
            cpath(c, [('M', 1000, 600), ('L', 1360, 600), ('Q', 1340, 740, 1220, 760), ('L', 1220, 880), ('L', 1290, 910), ('L', 1070, 910), ('L', 1140, 880), ('L', 1140, 760), ('Q', 1020, 740, 1000, 600), ('Z',)], MARBLE, a)
            oval(c, 1180, 600, 180, 30, (90, 160, 190), a); line(c, 1180, 420, 1180, 540, 'amber', a, 12); line(c, 1140, 456, 1220, 456, 'amber', a, 12)
            for k in range(5): circle(c, 1100 + k * 40, 590 - abs(math.sin(t * 3 + k)) * 40, 7, (150, 210, 230), a)
            p = pop(t, tn)
            if p > 0:
                with at(c, 727, 360, p): poly(c, [(-60, 0), (60, 0), (72, -60), (32, -26), (0, -80), (-32, -26), (-72, -60)], 'amber', a)
                tag(c, 'LORD OF ROANOKE', 960, 200, 70, 'amber', 'ink', a * clamp(p))
        b = prog(t, ta, 0.6)
        if b > 0:
            glow(c, 960, 640, 620, 'amber', 0.6 * b * (0.9 + 0.1 * math.sin(t * 2)))
            with at(c, 960, 860, 1.5, 5 * math.sin(t * 1.5)):
                cpath(c, [('M', -170, -20), ('Q', 0, 40, 170, -20)], WOODD, b, 18); poly(c, [(-150, -150), (150, -150), (120, -20), (-120, -20)], WOOD, b)
                cpath(c, [('M', -150, -150), ('Q', -170, -270, -40, -260), ('L', -40, -150), ('Z',)], shade(WOOD, 1.2), b)
                oval(c, 20, -156, 120, 30, 'cream', b); circle(c, -60, -176, 34, (240, 206, 170), b)
    text(c, 'AUGUST 18, 1587', W / 2, 220, 120, 'black', 400, 'cream', alpha=prog(t, ta, 0.4), reveal=prog(t, ta, 1.0, smooth)); cap(c, "ELEANOR'S DAUGHTER", t, tg, 1000, 52, 'amber')


def b13(c, t, dur, ctx):
    q = cuer(ctx, dur); tv = q('Virginia') - 0.2; tf = q('She was')
    G = ncmap(c, -75.3, 36.0, kf(t, [(0, 420), (dur, 560)], smooth), 1, t, roan=1, dim=0.35)
    x, y = G(*P_ROAN); pin(c, x, y, t, None, 1, tf)
    p = clamp((t - tv) / 1.6)
    glow(c, W / 2, 330, 600, 'amber', 0.25 * p); text(c, 'Virginia Dare', W / 2, 370, 210, 'hand', 700, 'amber', alpha=1, reveal=p)
    cap(c, 'FIRST ENGLISH CHILD BORN IN NORTH AMERICA', t, tf, 960, 58, 'cream')


def b14(c, t, dur, ctx):
    q = cuer(ctx, dur); tp = q('They put it'); ts = q('So he did')
    with cam(c, t, dur, (1.0, 1.05)):
        sky(c, (40, 90, 100), (230, 196, 140), 700); sea(c, 700, t, 1, (52, 120, 126), (20, 70, 82)); beach(c, 820)
        go = prog(t, ts - 0.4, 1.6, ease_in); galleon(c, 1600 + go * 700, 730, 420, 1, t, 1)
        for k in range(4):
            e = prog(t, 0.6 + k * 0.45, 0.4); x = 110 + k * 170; rrect(c, x, 760, 150, 120, 6, WOODD, 1); rrect(c, x, 760 + 0, 150, 120, 6, None, 1, stroke=(WOOD, 7))
            if e < 1:
                for j in range(3): circle(c, x + 34 + j * 40, 760 - 14 * (1 - e), 24 * (1 - e), 'amber' if j % 2 else (180, 90, 50), 1)
            tag(c, 'EMPTY', x + 75, 835, 30, 'red', 'ink', e)
        for k in range(6): folk(c, 800 + k * 82, 940 + (k % 2) * 20, 290, 1, k, arm=0.0 if k == 5 else None)
        wx = 1360 + prog(t, tp + 1.2, 1.2, smooth) * 60
        fig(c, wx, 940, 310, (30, 60, 66), 1 - go, kind='hat', held='scroll', cloak='amber', face=-1 if t < tp + 1.5 else 1)
        r = prog(t, tp, 0.7, back)
        if r > 0:
            with at(c, 960, 330, clamp(r) if r < 1 else r, -3):
                rrect(c, -330, -170, 660, 300, 8, PAPY, 1, shadow=True); text(c, 'Sail home. Bring help.', 0, -50, 66, 'hand', 700, INK, shadow=False)
                for k in range(6): cpath(c, [('M', -280 + k * 95, 40), ('Q', -260 + k * 95, 10, -245 + k * 95, 40), ('Q', -230 + k * 95, 66, -212 + k * 95, 32)], INK, prog(t, tp + 0.5 + k * 0.12, 0.2), 4)
                seal(c, 270, 90, 44)


def b15(c, t, dur, ctx):
    q = cuer(ctx, dur); tw_ = q('He would not')
    with cam(c, t, dur, (1.0, 1.05)):
        dawnscene(c, t, 0.15); p = prog(t, 0, dur, smooth); galleon(c, 700 + p * 900, 660 + 0 * p, 420 - 260 * p, 1, t, 1); beach(c, 860)
        fig(c, 260, 940, 330, SIL, 1, kind='hood', arm=-0.7 + 0.2 * math.sin(t * 4)); oval(c, 300, 740, 34, 20, 'cream')
    ys = (1587, 1588, 1589, 1590); k = 0 if t < tw_ else min(3, 1 + int((t - tw_) / max(0.35, (dur - tw_ - 0.8) / 3)))
    lt = tw_ + (k - 1) * max(0.35, (dur - tw_ - 0.8) / 3) if k else 0
    with at(c, 1450, 330, 1.0 + 0.12 * (1 - prog(t, lt, 0.25))):
        rrect(c, -230, -170, 460, 340, 22, 'cream', 1, shadow=True); rrect(c, -230, -170, 460, 86, 22, 'red'); rect(c, -230, -110, 230, -84, 'red'); text(c, str(ys[k]), 0, 90, 150, 'black', 400, INK, shadow=False)
    if k:
        u = prog(t, lt, 0.6, ease_in)
        if u < 1:
            with at(c, 1450 - 300 * u, 330 + 900 * u, 1, -50 * u): rrect(c, -230, -170, 460, 340, 22, (226, 216, 194), 1 - u); text(c, str(ys[k - 1]), 0, 90, 150, 'black', 400, INK, alpha=1 - u, shadow=False)
    date_box(c, 'AUGUST 27, 1587', 560, 190, fin(t, 0.2) * (1 - prog(t, tw_, 0.4)), 72); cap(c, 'THREE YEARS', t, tw_ + 0.6, 1000, 72, 'amber')


# ===================== 2. Three lost years =====================
def b16(c, t, dur, ctx):
    q = cuer(ctx, dur); ti = q('An invasion')
    with cam(c, t, dur, (1.0, 1.1)):
        r = prog(t, ti - 1.2, 2.0, ease_out)
        sky(c, (30, 14, 20), (170, 70, 44), 660); glow(c, 960, 660, 800, 'red', 0.35)
        for k in range(11):
            s = 150 + (k % 3) * 60; galleon(c, 60 + k * 180, 668 + 160 * (1 - r), s, r, t + k, -1, (24, 14, 18), (60, 26, 28), 'red')
        sea(c, 664, t, 1, (60, 30, 36), (16, 14, 22), sparkle=(960, (255, 120, 80)))
        cpath(c, [('M', -300, 1000), ('Q', 700, 940, 1300, 990), ('L', 2300, 1040), ('L', 2300, 1500), ('L', -300, 1500), ('Z',)], (10, 12, 16)); fig(c, 960, 985, 330, (6, 12, 16), 1, kind='hat', cloak=(30, 24, 30))
    slamtext(c, 'INVASION', t, ti, 260, 200, 'red')


def b17(c, t, dur, ctx):
    q = cuer(ctx, dur); ts = q('Ships were')
    G = medmap(c, (-2.4, 50.1), 38 * (1 + 0.05 * t / dur), 1, hl={'gb': (70, 140, 120)})
    p = prog(t, 0.6, dur * 0.7, ease_io); cx, cy = G(lerp(-8.5, -3.2, p), lerp(48.6, 49.7, p))
    for k in range(9):
        an = -1.2 + k * 2.4 / 8; galleon(c, cx + 60 - math.cos(an) * 210, cy + math.sin(an) * 250, 118, 1, t + k, 1, (110, 40, 34), 'cream', 'red', cross_='red')
    for k, (lo, la) in enumerate(((-4.1, 50.45), (-1.2, 50.85), (0.9, 51.15))):
        x, y = G(lo, la); galleon(c, x, y, 110, 1, t, 1, sails=0.05); a = fin(t, ts + k * 0.2)
        line(c, x, y + 10, x, y + 50, 'cream', a, 6); cpath(c, [('M', x - 22, y + 36), ('Q', x, y + 70, x + 22, y + 36)], 'cream', a, 6)
    text(c, 'ENGLAND', *G(-1.6, 51.7), 70, 'serif', 400, 'cream'); tag(c, 'SPANISH ARMADA', cx + 40, cy + 330, 54, 'red', 'ink', fin(t, q('Spanish')))
    date_box(c, '1588', 240, 190, fin(t, 0.1), 80); cap(c, 'SHIPS KEPT HOME TO DEFEND ENGLAND', t, ts, 1000, 52, 'amber')


def b18(c, t, dur, ctx):
    q = cuer(ctx, dur); tb = q('the Brave') - 0.2; tr = q('But they ran'); tf = q('Both ships')
    with cam(c, t, dur, (1.0, 1.05)):
        vgrad(c, -300, -300, W + 300, H + 300, (30, 88, 100), (10, 46, 58))
        for k in range(16): x = (k * 260 + t * 20) % 2200 - 100; y = 160 + (k * 137) % 860; cpath(c, [('M', x - 30, y), ('Q', x - 15, y - 14, x, y), ('Q', x + 15, y + 14, x + 30, y)], 'cream', 0.16, 4)
        back_ = prog(t, tf, 1.6, ease_io); go = prog(t, 0.2, max(1, tr), ease_out)
        xs = lerp(1750, 900, go) + back_ * 900; d = -1 if back_ < 0.05 else 1
        for k, (n, y) in enumerate((('BRAVE', 430), ('ROE', 760))):
            x = xs + k * 190; galleon(c, x, y, 330 - k * 50, 1, t + k, d); tag(c, n, x, y + 90, 48, 'amber', 'ink', fin(t, tb + k * 0.4))
        fx = lerp(-260, 520, prog(t, tr, 1.0, ease_out)) - 500 * prog(t, tf + 0.3, 1.2, ease_in); galleon(c, fx, 470, 360, 1, t, 1, (40, 44, 80), (214, 214, 226), 'blue'); tag(c, 'FRENCH RAIDERS', fx, 580, 42, 'blue', 'ink', fin(t, tr + 0.4))
        if tr + 0.7 < t < tf:
            for k in range(4):
                u = (t * 1.6 + k * 0.27) % 1; x = lerp(fx + 130, xs - 110, u); circle(c, x, 430 - math.sin(u * math.pi) * 60, 9, (20, 20, 22))
            glow(c, xs - 100, 420, 110 + 30 * math.sin(t * 20), FIRE, 0.7); smoke(c, xs - 90, 420, t, 0.8, 7, 44, 3, (120, 120, 120))
        maparrow(c, (1000, 900), (1640, 900), prog(t, tf, 0.9), 'red', 1, 12, 0.1)
    date_box(c, 'APRIL 1588', 1600, 180, fin(t, 0.3), 60); cap(c, 'FORCED BACK', t, tf + 0.3, 1010, 66, 'red')


def b19(c, t, dur, ctx):
    q = cuer(ctx, dur); tg = q('a Spanish captain'); ts = q('He found signs'); tn = q('But he found')
    G = ncmap(c, -75.4, 35.75, kf(t, [(0, 430), (dur, 520)], smooth), 1, t, roan=0.5, dim=0.25)
    pts = [G(-75.2, 34.6), G(-75.1, 35.3), G(-75.25, 35.75), G(-75.45, 36.0)]; p = prog(t, 0.2, ts, ease_io); (x, y), d = boatpath(pts, p)
    R = G(*P_ROAN); an = math.atan2(R[1] - y, R[0] - x) + 0.25 * math.sin(t * 1.3); L = 620
    pt = skia.Paint(AntiAlias=True); pt.setShader(skia.GradientShader.MakeRadial((x, y), L, [C((255, 236, 170), 0.55), C((255, 236, 170), 0)]))
    c.drawPath(path([(x, y), (x + math.cos(an - 0.22) * L, y + math.sin(an - 0.22) * L), (x + math.cos(an + 0.22) * L, y + math.sin(an + 0.22) * L)]), pt)
    galleon(c, x, y, 200, 1, t, -1, (110, 40, 34), 'cream', 'red', cross_='red'); name_card(c, 1520, 190, 'VICENTE GONZÁLEZ', fin(t, tg), 'Spanish captain, 1588', size=50)
    tag(c, 'SIGNS OF THE ENGLISH', R[0] - 60, R[1] - 90, 44, 'amber', 'ink', fin(t, ts), align='right'); slamtext(c, 'NO ONE FOUND', t, tn, 980, 100, 'red')


def b20(c, t, dur, ctx):
    q = cuer(ctx, dur)
    G = ncmap(c, -75.6, 35.8, kf(t, [(0, 520), (dur, 400)], smooth), 1, t, roan=0.8, dim=0.55)
    R = G(*P_ROAN); pts = [R, G(-76.1, 35.75), G(-76.5, 36.1), G(-77.2, 35.9), G(-77.8, 36.2)]; polyline(c, pts, 'amber', 0.9, 7, prog(t, 0.5, dur * 0.7), dash=[14, 14])
    qmark(c, 330, 420, 300 * max(0.01, pop(t, dur * 0.45)), 'amber')
    for k, s in enumerate(('NO SHIP', 'NO SUPPLIES', 'NO WORD FROM HOME')):
        a = fin(t, q(('No ship', 'No supplies', 'No word')[k])); cross(c, 1130, 300 + k * 150, 54, a=a, p=a); text(c, s, 1190, 322 + k * 150, 56, 'black', 400, 'cream', align='left', alpha=a)
    cap(c, 'A YEAR ALONE', t, 0.4, 1000, 60, 'amber')


def b21(c, t, dur, ctx):
    q = cuer(ctx, dur); tp = q('privateering') - 0.2; td = q('When they'); ts = q('disaster')
    with cam(c, t, dur, (1.0, 1.06)):
        st = prog(t, td, 1.6)
        sky(c, lerp_col((50, 110, 120), (20, 34, 44), st), lerp_col((236, 200, 150), (92, 104, 104), st), 700)
        for k in range(4): galleon(c, (300 + k * 380 + t * 26), 690 + (k % 2) * 34, 300, 1, t + k, -1 if False else 1, flag=(20, 20, 24))
        sea(c, 690, t, 1, lerp_col((46, 110, 120), (34, 60, 68), st), (12, 46, 58))
        for k in range(int(7 * st + 0.99)):
            x = (k * 330 + t * 120) % 2300 - 200; h = 90 * st; cpath(c, [('M', x - 160, 960), ('Q', x - 40, 950 - h * 2, x + 50, 950 - h * 1.3), ('Q', x - 10, 950 - h, x + 90, 960), ('Z',)], (226, 238, 236), 0.75 * st)
        p = pop(t, tp) * (1 - prog(t, td, 0.4))
        if p > 0: glow(c, 960, 300, 300, 'amber', 0.5 * p); chest(c, 960, 380, 260 * max(0.05, p), 1, 1.0); [circle(c, 890 + k * 28, 300 - (k % 2) * 14, 18, 'amber', clamp(p)) for k in range(6)]
    date_box(c, '1590', 220, 190, fin(t, 0.2), 90); cap(c, 'HUNTING SPANISH TREASURE', t, tp, 1010, 54, 'amber', 1, td); cap(c, 'THEN THE SURF', t, ts, 200, 80, 'cream')


def b22(c, t, dur, ctx):
    q = cuer(ctx, dur); t7 = q('Seven'); ts = q('Still')
    with cam(c, t, dur, (1.02, 1.08)):
        calm = prog(t, ts, 1.0); sky(c, (22, 40, 52), lerp_col((90, 106, 110), (200, 150, 100), calm), 760); am = lerp(46, 10, calm)
        roll_ = prog(t, 0.3, 1.0, ease_io) * 180
        with at(c, 760, 640 + math.sin(t * 2) * am * 0.6 + 40 * prog(t, t7, 2), 1.3, roll_): rowboat(c, 0, 0, 340, 1 - calm, t, 4 if roll_ < 60 else 0, row=False)
        for k in range(7):
            a = prog(t, 0.9 + k * 0.05, 0.3) * (1 - prog(t, t7 + 0.3 + k * 0.15, 0.6)); r = rng(k).random(2); circle(c, 480 + r[0] * 640, 700 + r[1] * 60 + 80 * prog(t, t7 + k * 0.15, 1), 20, SIL, a)
        pts = [(x, 670 + math.sin(x * 0.009 + t * 2.6) * am + math.sin(x * 0.02 - t) * am * 0.4) for x in range(-300, W + 340, 40)]
        poly(c, pts + [(W + 300, H + 300), (-300, H + 300)], (24, 74, 86), 0.86); c.drawPath(path(pts, close=False), P('cream', 0.8, stroke=10))
        rowboat(c, 300 + 500 * calm, 700, 360, calm, t, 4); beach(c, 1000)
    if t > t7: text(c, str(int(1 + 6 * clamp((t - t7) / 0.9))), 1560, 420, 300, 'black', 400, 'red', alpha=1); text(c, 'DROWNED', 1560, 510, 64, 'sans', 800, 'cream')
    cap(c, 'WHITE PUSHED ON', t, ts, 200, 64, 'amber')


# ===================== 3. The word on the post =====================
def b23(c, t, dur, ctx):
    q = cuer(ctx, dur); tg = q('the glow'); tp = q('People, maybe')
    with cam(c, t, dur, (1.0, 1.14), ((0, 0), (-120, 0))):
        dawnscene(c, t, 1); f = prog(t, tg - 0.6, 1.2); woods(c, 700, t, 1, h=400, firelight=f, fx=1320); smoke(c, 1330, 420, t, 0.6 * f, 9, 90, 3, (90, 70, 60), 70); sea(c, 770, t, 1, (8, 34, 46), (3, 16, 24), sparkle=(1320, (255, 140, 60)) if f > 0.4 else None)
        rowboat(c, 420, 880, 380, 1, t, 4, lantern_=True)
    date_box(c, 'NIGHT, AUGUST 17', 500, 170, fin(t, 0.2), 60); cap(c, 'PEOPLE?', t, tp, 240, 110, 'amber')


def b24(c, t, dur, ctx):
    q = cuer(ctx, dur); ts = q('Silence'); td = q('At daybreak'); tf = q('fresh footprints')
    if t < td:
        with cam(c, t, td, (1.0, 1.06)):
            dawnscene(c, t, 1); woods(c, 700, t, 1, h=400, x0=900, x1=2400); sea(c, 770, t, 1, (8, 34, 46), (3, 16, 24)); rowboat(c, 460, 890, 460, 1, t, 4, lantern_=True)
            poly(c, [(560, 760), (690, 700), (720, 690), (720, 750), (690, 744), (566, 772)], 'amber'); notes(c, t, 700, 690, 1650, 480, 12, 1 - prog(t, ts, 0.7))
        slamtext(c, 'SILENCE', t, ts, 260, 150, 'cream')
        return
    u = t - td
    with cam(c, u, dur - td, (1.0, 1.08)):
        full(c, (206, 180, 130)); r = rng(4).random((160, 3))
        for z in r: circle(c, z[0] * 2100 - 90, z[1] * 1200 - 60, 2 + 4 * z[2], (176, 146, 98), 0.6)
        vgrad(c, -200, -200, W + 200, 260, (60, 116, 124), (206, 180, 130))
        for L, (y0, dy, kind, s) in enumerate(((820, -0.12, 'bare', 3.0), (620, -0.06, 'sock', 2.7), (980, -0.2, 'bare', 2.4))):
            for k in range(12):
                p = prog(t, tf - 0.4 + k * 0.13 + L * 0.15, 0.15)
                if p > 0: footprint(c, 160 + k * 150 + L * 40, y0 + dy * k * 150 + (k % 2) * 70, dy * 0.8 , kind, s * (1.5 - 0.5 * p), (134, 104, 66), p)
    cap(c, 'FRESH FOOTPRINTS', t, tf, 180, 74, 'amber'); cap(c, 'BUT NOT ENGLISH', t, q('not English') - 0.3, 1010, 58, 'cream')


def b25(c, t, dur, ctx):
    q = cuer(ctx, dur); tc = q('three carved'); 
    with look(c, kf(t, [(0, 1.0), (tc, 1.0), (dur, 1.8)], ease_io), 960, kf(t, [(0, 540), (tc, 540), (dur, 550)], ease_io)):
        sky(c, (24, 62, 74), (232, 170, 110), 760); woods(c, 760, t, 1, cols=((24, 66, 62), (18, 54, 52), (14, 44, 44)), h=300)
        cpath(c, [('M', -300, 1000), ('Q', 500, 1000, 760, 860), ('Q', 960, 800, 1180, 866), ('Q', 1500, 1000, 2300, 1000), ('L', 2300, 1500), ('L', -300, 1500), ('Z',)], SAND1)
        tree(c, 960, 880, 640, 210); pl = prog(t, tc - 0.5, 0.7); cpath(c, [('M', 880, 440), ('Q', 960, 420, 1040, 446), ('L', 1044, 446 + 170 * pl), ('Q', 960, 466 + 170 * pl, 878, 440 + 170 * pl), ('Z',)], PALE, pl)
        carved(c, 'CRO', 960, 560, 62, clamp((t - tc) / max(0.8, dur - tc - 0.7)), 1, t=t)
        fig(c, 700, 940, 340, SIL, 1, kind='hat', arm=-0.5); grass(c, 780, 1200, 886, t, 26, 36, 1, (120, 130, 80))


def b26(c, t, dur, ctx):
    q = cuer(ctx, dur); ts = q('secret signal') - 0.3
    with cam(c, t, dur, (1.0, 1.08)):
        glow(c, 960, 500, 900, 'cream', 0.25); rect(c, -300, 880, W + 300, H + 300, (120, 80, 44)); tree(c, 960, 900, 760, 130, 1, (84, 54, 34))
        fig(c, 620, 930, 540, (60, 38, 24), 1, kind='hat', cloak=(150, 90, 40), arm=0.1); fig(c, 1300, 930, 520, (60, 38, 24), 1, kind=None, face=-1, arm=0.15); fig(c, 1500, 940, 480, (74, 48, 30), 1, kind='hood', face=-1)
        p = pop(t, ts)
        if p > 0: glow(c, 960, 420, 280, 'amber', 0.7); padlock(c, 960, 430, 1.5 * p)
    date_box(c, '1587', 220, 190, fin(t, 0.2), 80); cap(c, 'A SECRET SIGNAL', t, ts, 200, 80, 'amber')


def b27(c, t, dur, ctx):
    q = cuer(ctx, dur); t2 = q('If they left'); tx = q('a cross')
    with cam(c, t, dur, (1.0, 1.04)):
        for k in range(2):
            a = fin(t, 0.1 if k == 0 else t2 - 0.2, 0.5); x = 500 + k * 920; rrect(c, x - 410, 190, 820, 720, 26, (40, 72, 66) if k == 0 else (74, 34, 32), a, shadow=True)
            rrect(c, x - 330, 330, 660, 420, 14, BARK, a); rrect(c, x - 300, 350, 600, 380, 60, PALE, a); s = 'NEW PLACE'
            carved(c, s, x, 660, 92, clamp((t - (0.8 if k == 0 else t2 + 0.1)) / 1.5), a, 'amber' if k == 0 else 'red', t=t, glow_=0.35)
            if k:
                p = prog(t, tx - 0.1, 0.5); line(c, x, 400, x, 400 + 160 * p, (190, 40, 30), a, 24); line(c, x - 60 * p, 450, x + 60 * p, 450, (190, 40, 30), a, 24); glow(c, x, 470, 170, 'red', 0.4 * p)
            text(c, 'MOVED' if k == 0 else 'MOVED IN DANGER', x, 280, 58, 'black', 400, 'amber' if k == 0 else 'red', alpha=a); text(c, 'the name of the place' if k == 0 else 'the name + a cross', x, 850, 46, 'sans', 700, 'cream', alpha=a)


def b28(c, t, dur, ctx):
    q = cuer(ctx, dur); th = q('the houses'); tw_ = q('A tall wall')
    with cam(c, t, dur, (1.0, 1.08)):
        full(c, (62, 92, 62)); r = rng(9).random((140, 3))
        for z in r: circle(c, z[0] * 2200 - 140, z[1] * 1300 - 110, 14 + 20 * z[2], (52, 82, 58) if z[2] > 0.5 else (74, 104, 66), 0.7)
        oval(c, 960, 560, 620, 400, (150, 126, 84), 1); hp = 1 - prog(t, th + 0.2, 1.6, ease_io)
        for k, (x, y, an) in enumerate(((760, 440, 0), (1010, 380, 12), (1230, 520, -8), (820, 680, 6), (1090, 700, -14), (960, 550, 3))):
            with at(c, x, y, 1, an):
                c.drawRect(skia.Rect(-78, -52, 78, 52), P(BARKD, 0.7, stroke=4)); rect(c, -78, -52, 78, 0, (170, 136, 84), hp); rect(c, -78, 0, 78, 52, (146, 114, 68), hp)
        n = 74
        for k in range(n):
            p = prog(t, tw_ + k * 0.018, 0.25, back)
            if p <= 0: continue
            an = -math.pi / 2 + 0.09 + k * (2 * math.pi - 0.18) / n * 1.0; x, y = 960 + math.cos(an) * 640, 560 + math.sin(an) * 420; circle(c, x + 6, y + 9, 27 * p, 'black', 0.3); circle(c, x, y, 26 * p, BARK); circle(c, x, y, 16 * p, PALE); circle(c, x, y, 7 * p, shade(PALE, 0.8))
        for z in r[:40]: x, y = 960 + (z[0] - 0.5) * 900, 560 + (z[1] - 0.5) * 560; [line(c, x, y, x + j * 9, y - 20, (90, 130, 70), prog(t, tw_ + 1, 1), 4) for j in (-1, 0, 1)]
    cap(c, 'HOUSES TAKEN DOWN', t, th, 130, 64, 'cream', 1, tw_); cap(c, 'A WALL OF TREE TRUNKS', t, tw_ + 0.2, 1015, 64, 'amber')


def entrance(c, t, a=1.0, p=1.0, post_x=1010, glow_=0.6):
    sky(c, (30, 74, 84), (222, 176, 120), 720, a); woods(c, 700, t, a, cols=((26, 70, 64), (20, 58, 54), (16, 48, 46)), h=300); rect(c, -600, 860, W + 600, H + 500, (92, 104, 70), a)
    palisade(c, -300, post_x - 420, 900, 520, a); palisade(c, post_x + 120, 2300, 900, 520, a, seed=5); thepost(c, post_x, 930, 760, 190, a, p, t, glow_=glow_); grass(c, -200, W + 200, 920, t, 120, 60, a, (92, 120, 70))


def b29(c, t, dur, ctx):
    q = cuer(ctx, dur); tf = q('Five feet'); tc = q('CROATOAN')
    with look(c, kf(t, [(0, 1.0), (dur, 1.18)], smooth), 990, 560):
        entrance(c, t, 1, clamp((t - tf) / max(1, tc + 0.5 - tf))); a = fin(t, tf - 0.2); x = 790
        rrect(c, x - 26, 930 - 640 * a, 52, 640 * a, 6, 'amber', 1)
        for k in range(6):
            y = 930 - k * 128
            if 640 * a >= k * 128: line(c, x - 26, y, x + 4, y, INK, 1, 5); text(c, str(k), x - 60, y + 14, 38, 'black', 400, 'cream') if k else None
        fig(c, 560, 950, 700 * 0.9, SIL, 1, kind='hat', arm=-0.25, cloak=(26, 54, 60))
    tag(c, 'FIVE FEET UP', 480, 170, 70, 'amber', 'ink', fin(t, tf))


def b30(c, t, dur, ctx):
    q = cuer(ctx, dur); tn = q('No cross'); ts = q('No sign')
    with cam(c, t, dur, (1.0, 1.06)):
        glow(c, 960, 760, 700, 'amber', 0.25); rrect(c, 420, 560, 1080, 330, 30, BARK); rrect(c, 460, 590, 1000, 270, 60, PALE); carved(c, 'CROATOAN', 960, 780, 170, 1, 1, t=t)
        for k, (dx, dy, w_, h_) in enumerate(((0, 0, 1, 1),)):
            u = prog(t, tn, 0.7, ease_in)
            if u < 1:
                pt = P('cream', 1 - u, stroke=7); pt.setPathEffect(skia.DashPathEffect.Make([18, 14], t * 20))
                c.drawPath(path([(930, 150), (990, 150), (990, 250), (1080, 250), (1080, 310), (990, 310), (990, 500), (930, 500), (930, 310), (840, 310), (840, 250), (930, 250)]), pt)
        if t > tn:
            for k in range(26):
                z = rng(k).random(3); u = t - tn; x, y = 960 + (z[0] - 0.5) * 220, 160 + z[1] * 330; al = clamp(1 - u / 1.4)
                with at(c, x + (z[0] - 0.3) * 500 * u, y + 300 * u * u - 60 * u, 1, z[2] * 360 + u * 200): rect(c, -14, -5, 14, 5, 'cream', al)
    slamtext(c, 'NO CROSS', t, tn, 330, 190, 'cream'); cap(c, 'NO SIGN OF DISTRESS', t, ts, 1010, 58, 'amber')


def b31(c, t, dur, ctx):
    q = cuer(ctx, dur); tb = q('His books'); tm = q('His maps'); ta = q('His armor')
    with cam(c, t, dur, (1.0, 1.06), ((0, 0), (0, -20))):
        rect(c, -300, -300, W + 300, 560, (26, 44, 46)); woods(c, 520, t, 0.9); soil(c, 640, [(120, SOIL), (500, SOILD)]); cpath(c, [('M', 60, 640), ('Q', 200, 860, 500, 850), ('L', 1420, 850), ('Q', 1720, 860, 1860, 640), ('Z',)], (44, 30, 22))
        for k in range(5): u = prog(t, 0.2 + k * 0.18, 0.7, back); chest(c, 330 + k * 310, 960 - 110 * u, 230, clamp(u), 1.0, broken=True, rot=(-6, 4, -3, 7, -5)[k])
        for k in range(12):
            u = clamp((t - tb - k * 0.12) / 2.4)
            if 0 < u < 1:
                with at(c, 420 + k * 40 + math.sin(t * 2 + k) * 60, 760 - u * 560, 1, t * 60 + k * 40): rect(c, -34, -44, 34, 44, PAPY, 1 - u); [rect(c, -24, -30 + j * 16, 22, -26 + j * 16, INK, 0.5 * (1 - u)) for j in range(4)]
        a = fin(t, tm)
        if a > 0:
            with at(c, 960, 360, 1 + 0.02 * math.sin(t * 2), -4):
                rrect(c, -170, -130, 340, 260, 4, (120, 84, 46), a, shadow=True); rect(c, -146, -106, 146, 106, (200, 180, 130), a); polyline(c, [(-120, 40), (-40, -10), (30, 50), (120, -60)], (90, 70, 40), a, 6)
                for k in range(7): z = rng(k + 30).random(3); oval(c, -130 + z[0] * 260, -90 + z[1] * 180, (10 + 30 * z[2]) * prog(t, tm + 0.3, 1.5), (8 + 24 * z[2]) * prog(t, tm + 0.3, 1.5), (92, 82, 50), a * 0.7)
            for k in range(40): z = rng(k + 60).random(2); y = (z[1] * 700 + t * 900) % 700; x = 700 + z[0] * 520; line(c, x, y, x - 6, y + 34, 'blue', 0.45 * a, 3)
        a = fin(t, ta); ru = prog(t, ta + 0.2, 1.4); col = lerp_col((176, 186, 192), (166, 92, 46), ru)
        if a > 0:
            with at(c, 1490, 380, 1.15):
                cpath(c, [('M', -110, -140), ('Q', -60, -110, -44, -150), ('L', 44, -150), ('Q', 60, -110, 110, -140), ('Q', 150, -20, 96, 120), ('Q', 0, 170, -96, 120), ('Q', -150, -20, -110, -140), ('Z',)], col, a); line(c, 0, -130, 0, 140, shade(col, 0.75), a, 6)
                for k in range(16): z = rng(k + 90).random(3); circle(c, -90 + z[0] * 180, -110 + z[1] * 220, 14 * z[2] * ru, (96, 48, 24), a * 0.8)
    cap(c, 'FIVE BURIED CHESTS, DUG UP', t, 0.4, 130, 58, 'cream', 1, tb); cap(c, 'BOOKS TORN', t, tb, 130, 64, 'amber', 1, tm); cap(c, 'MAPS ROTTING', t, tm, 130, 64, 'amber', 1, ta); cap(c, 'ARMOR RUSTED', t, ta, 130, 64, 'amber')


def b32(c, t, dur, ctx):
    q = cuer(ctx, dur); tc = q('Croatoan was'); ts = q('The colony was')
    G = ncmap(c, -75.55, 35.5, kf(t, [(0, 560), (dur, 620)], smooth), 1, t, croa=fin(t, tc - 0.3, 0.8), roan=0.8)
    R, K = G(-75.6, 35.8), G(-75.55, 35.3); maparrow(c, R, K, prog(t, tc - 0.2, 1.2, ease_io), 'amber', 1, 16, -0.35)
    tag(c, 'ROANOKE', R[0] - 130, R[1] - 40, 50, 'cream', 'ink', 1, align='right'); tag(c, 'CROATOAN', K[0] - 60, K[1] + 180, 60, 'amber', 'ink', fin(t, tc))
    p = pop(t, q('friends') - 0.3)
    if p > 0:
        s = p * (1 + 0.08 * math.sin(t * 6)); x, y = G(-75.35, 35.2)
        with at(c, x + 60, y, s): cpath(c, [('M', 0, 46), ('C', -90, -20, -50, -76, 0, -34), ('C', 50, -76, 90, -20, 0, 46), ('Z',)], 'red')
    cap(c, '"SAFE," HE THOUGHT', t, ts, 1000, 70, 'cream')


def b33(c, t, dur, ctx):
    q = cuer(ctx, dur); ts = q('Then a storm'); tk = q('An anchor'); tg = q('the captains')
    with cam(c, t, dur, (1.0, 1.06)):
        st = prog(t, ts - 0.2, 0.8); sky(c, lerp_col((46, 90, 100), (14, 22, 30), st), lerp_col((200, 170, 130), (58, 70, 76), st), 780)
        if st > 0.4 and math.sin(t * 2.1) > 0.965: rect(c, -300, -300, W + 300, H + 300, 'white', 0.35)
        go = prog(t, tg - 0.3, 2.0, ease_in); am = 10 + 44 * st; x = 960 + go * 1200; y = 690 + math.sin(t * 2.2) * am * 0.5
        galleon(c, x, y, 640, 1, t, 1, sails=1 - 0.7 * st + 0.3 * go, tilt=math.sin(t * 2.2) * 7 * st)
        for L in range(3):
            pts = [(xx, 700 + L * 90 + math.sin(xx * 0.008 + t * (2.4 - L * 0.3) + L) * am + math.sin(xx * 0.021 - t) * am * 0.3) for xx in range(-300, W + 340, 40)]; poly(c, pts + [(W + 300, H + 300), (-300, H + 300)], ((22, 62, 74), (16, 50, 62), (10, 38, 50))[L], 0.9); c.drawPath(path(pts, close=False), P('cream', 0.35, stroke=5))
        sn = prog(t, tk + 0.6, 0.3); ax, ay = 420, 1040
        if go < 0.3:
            if sn <= 0: line(c, x - 280, y - 20, ax, ay, 'cream', 1, 8)
            else: line(c, x - 280, y - 20, x - 280 - 90 * (1 - sn), y + 90, 'cream', 1, 8); polyline(c, [(ax, ay), (ax + 60, ay - 90 + 60 * sn), (ax + 130, ay - 100 + 120 * sn)], 'cream', 1, 8); circle(c, 560, 860, 90 * sn, 'cream', 1 - sn, 8)
        for k in range(int(170 * st)): z = rng(k).random(3); yy = (z[1] * 1300 + t * 1500) % 1300 - 100; xx = (z[0] * 2300 - t * 300) % 2300 - 150; line(c, xx, yy, xx - 14, yy + 52, (190, 214, 220), 0.32, 3)
    cap(c, 'NEXT STOP: CROATOAN', t, 0.2, 170, 60, 'amber', 1, ts); cap(c, 'A STORM', t, ts, 170, 90, 'cream', 1, tk); cap(c, 'THE CABLE SNAPS', t, tk + 0.5, 170, 78, 'red', 1, tg); cap(c, 'THEY GAVE UP', t, tg, 170, 78, 'cream')


def b34(c, t, dur, ctx):
    q = cuer(ctx, dur); tn = q('He never')
    G = medmap(c, (-40, 44), 3.1, 1, hl={'gb': (80, 140, 120)}); pts = bez(G(-75.4, 36), G(-40, 48), G(-5.5, 50), 40); p = prog(t, 0.1, dur * 0.7, ease_io); polyline(c, pts, 'cream', 0.7, 5, p, dash=[16, 12]); (x, y), d = boatpath(pts, p); galleon(c, x, y, 220 - 110 * p, 1, t, 1)
    g = prog(t, tn, 1.8); bx, by = G(-75.6, 35.9); col = lerp_col(PAL['amber'], (96, 104, 104), g)
    rect(c, 0, 0, W, H, (6, 20, 26), 0.35 * g); glow(c, bx + 10, by + 170, 260, 'amber', 0.5 * (1 - g)); fig(c, bx + 10, by + 270, 260, col, 1 - 0.55 * g, kind='hood', arm=-0.6); person(c, bx + 110, by + 270, 130, col, 1 - 0.55 * g)
    date_box(c, 'OCTOBER 1590', 1480, 200, fin(t, 0.3), 60); cap(c, 'HE NEVER SAW THEM AGAIN', t, tn, 1000, 72, 'cream')


def b35(c, t, dur, ctx):
    q = cuer(ctx, dur); ts = q("Here's the strange"); tf = q('fifty miles'); td = q('In a completely')
    G = ncmap(c, -75.95, 35.72, kf(t, [(0, 520), (dur, 560)], smooth), 1, t, croa=1, roan=1, dim=0.15); R = G(*P_ROAN)
    pu = 0.65 + 0.35 * math.sin(t * 4); maparrow(c, G(-75.6, 35.78), G(-75.55, 35.32), prog(t, 0.2, 0.9), 'amber', 1 if t < td else pu, 15, -0.35)
    maparrow(c, G(-75.75, 35.94), G(-76.62, 35.98), prog(t, tf - 0.4, 1.3, ease_io), 'red', 1 if t < td else 1.3 - pu, 15, 0.22)
    tag(c, 'CROATOAN', G(-75.4, 35.18)[0], G(-75.4, 35.18)[1], 56, 'amber', 'ink', 1, align='left'); tag(c, '50 MILES INLAND', G(-76.25, 36.3)[0], G(-76.25, 36.3)[1], 58, 'red', 'ink', fin(t, tf)); tag(c, 'ROANOKE', R[0] + 60, R[1] + 10, 46, 'cream', 'ink', 1, align='left')
    cap(c, 'TWO DIFFERENT DIRECTIONS', t, td, 1010, 62, 'cream')


# ===================== 4. The secret under the patch =====================
def oldmap(c, cx, cy, w, h, a=1.0, p=1.0, t=0, patches=0.0, light=0.0, fort=0.0, detail=1.0):
    """Original antique-style chart of the Carolina coast on parchment."""
    if a <= 0.003: return {}
    ww = w * p; x0, y0 = cx - w / 2, cy - h / 2
    if light: glow(c, cx, cy, w * 0.8, 'white', 0.55 * light * a)
    rrect(c, cx - ww / 2, y0, ww, h, 8, lerp_col((222, 196, 146), (255, 246, 220), light), a, shadow=light < 0.5)
    c.save(); c.clipRect(skia.Rect(cx - ww / 2, y0, cx + ww / 2, y0 + h))
    S = h / 3.1; k = math.cos(math.radians(35.9)); G = lambda lo, la: (cx + (lo + 75.85) * k * S, cy - (la - 35.75) * S)
    land = lerp_col((190, 148, 90), (246, 214, 158), light); edge = lerp_col((116, 78, 40), (196, 150, 96), light)
    for shp in (MAIN, EASTERN): pts = [G(*z) for z in shp]; poly(c, pts, land, a); c.drawPath(path(pts), P(edge, a, stroke=4))
    c.drawPath(path([G(*z) for z in OBX], close=False), P(edge, a, stroke=9)); poly(c, [G(*z) for z in ROAN], (206, 120, 84), a, stroke=(edge, 3))
    if detail:
        for i, (lo, la) in enumerate(((-77.3, 36.7), (-77.2, 35.8), (-77.0, 35.2), (-76.4, 35.7), (-76.4, 36.6), (-77.6, 36.2))):
            x, y = G(lo, la); [line(c, x + j * 16, y, x + j * 16, y - 26, edge, a * 0.7, 4) for j in (-1, 0, 1)]; [circle(c, x + j * 16, y - 32, 13, lerp_col((120, 120, 66), (206, 196, 140), light), a * 0.9) for j in (-1, 0, 1)]
        for i, (lo, la, s) in enumerate(((-74.6, 36.4, 120), (-74.9, 35.0, 90))): galleon(c, *G(lo, la), s * h / 700, a, t + i, -1, (120, 80, 44), (240, 226, 190))
        x, y = G(-74.4, 35.6); [cpath(c, [('M', x + j * 46, y), ('Q', x + 23 + j * 46, y - 50, x + 46 + j * 46, y)], (96, 122, 104), a, 9) for j in range(3)]; circle(c, x - 8, y - 10, 14, (96, 122, 104), a)
        compass_rose(c, *G(-74.35, 37.0), h * 0.075, a, -math.pi / 2, (116, 78, 40))
    PX, PY = G(-76.62, 36.12), G(-76.35, 34.98); s = h * 0.052
    if fort > 0:
        glow(c, *PX, s * 4, FIRE, 0.75 * fort * a); fx, fy = PX
        poly(c, [(fx - s, fy - s), (fx - s * 0.4, fy - s * 0.7), (fx + s * 0.4, fy - s * 0.7), (fx + s, fy - s), (fx + s * 0.7, fy - s * 0.4), (fx + s * 0.7, fy + s * 0.4), (fx + s, fy + s), (fx + s * 0.4, fy + s * 0.7), (fx - s * 0.4, fy + s * 0.7), (fx - s, fy + s), (fx - s * 0.7, fy + s * 0.4), (fx - s * 0.7, fy - s * 0.4)], 'red', a * fort, stroke=((90, 20, 10), 4))
    if patches > 0:
        for i, (px, py) in enumerate((PX, PY)):
            with at(c, px, py, 1, -4 + 9 * i): rrect(c, -s * 1.5, -s * 1.35, s * 3, s * 2.7, 3, lerp_col((240, 222, 180), (250, 236, 200), light), a * patches * (1 - 0.72 * fort * (i == 0)), stroke=((150, 112, 66), 3))
    c.restore()
    for sx in (-1, 1): rrect(c, cx + sx * ww / 2 - 18, y0 - 14, 36, h + 28, 16, (150, 108, 60), a * (1 - light))
    return dict(p1=PX, p2=PY, s=s)


def b36(c, t, dur, ctx):
    q = cuer(ctx, dur); t2 = q('Then, in 2012')
    with cam(c, t, dur, (1.0, 1.08)):
        glow(c, 960, 560, 900, 'amber', 0.16); oldmap(c, 960, 580, 1360, 760, 1, max(0.06, prog(t, 0.2, max(1.2, t2), ease_io)), t)
    date_box(c, '2012', 960, 170, fin(t, t2), 100); cap(c, 'WAS THE ANSWER ON A MAP?', t, q('the answer'), 1020, 58, 'amber')


def b37(c, t, dur, ctx):
    q = cuer(ctx, dur); tp = q('He was a painter'); tl = q('called')
    with cam(c, t, dur, (1.0, 1.05), ((0, 0), (-20, 0))):
        oldmap(c, 1180, 520, 1180, 720, 1, 1, t); fig(c, 330, 1000, 640, SIL, 1, kind='hat', cloak=(26, 66, 70), arm=-0.35 + 0.08 * math.sin(t * 5), held='quill')
        a = fin(t, tl); rrect(c, 820, 860, 760, 150, 10, 'cream', a, shadow=True); text(c, 'La Virginea Pars', 1200, 930, 60, 'serif', 400, INK, alpha=a, shadow=False); text(c, 'by John White · British Museum, London', 1200, 980, 34, 'sans', 600, (90, 100, 100), alpha=a, shadow=False)
    for k, (s, ph) in enumerate((('GOVERNOR', "wasn't only"), ('PAINTER', 'a painter'), ('MAPMAKER', 'mapmaker'))): tag(c, s, 330, 130 + k * 84, 50, 'cream' if k == 0 else 'amber', 'ink', fin(t, q(ph)))


def b38(c, t, dur, ctx):
    q = cuer(ctx, dur); tr = q('A researcher'); tq = q("what's under")
    z = kf(t, [(0, 1.0), (tr, 1.5), (dur, 2.0)], ease_io); cx = kf(t, [(0, 960), (tr, 860), (dur, 800)], ease_io); cy = kf(t, [(0, 540), (tr, 560), (dur, 440)], ease_io)
    with look(c, z, cx, cy):
        g = oldmap(c, 960, 540, 1500, 860, 1, 1, t, patches=1)
        for p in (g['p1'], g['p2']): r = 70 + 8 * math.sin(t * 4); circle(c, *p, r * prog(t, 0.6, 0.5), 'red', 1 - prog(t, tq, 0.5), 7)
        lf_ = prog(t, tq, 0.8, back)
        if lf_ > 0:
            x, y = g['p1']; s = g['s']; poly(c, [(x + s * 1.5, y - s * 1.3), (x + s * 1.5, y - s * 1.3 + 46 * lf_), (x + s * 1.5 - 46 * lf_, y - s * 1.3)], (200, 176, 130)); rect(c, x + s * 1.5 - 1, y - s * 1.3, x + s * 1.5 + 1, y - s * 1.3 + 1, INK)
    cap(c, 'TWO PAPER PATCHES', t, 0.5, 150, 64, 'cream', 1, tr); name_card(c, 1500, 170, 'BRENT LANE', fin(t, tr), 'First Colony Foundation', size=46); slamtext(c, "WHAT'S UNDER IT?", t, tq, 990, 96, 'amber')


def b39(c, t, dur, ctx):
    q = cuer(ctx, dur); tl = q('light box') - 0.4; tf = q('a hidden symbol')
    on = prog(t, tl, 0.5) * (1 if t > tl + 0.4 else (0.5 + 0.5 * math.sin(t * 40)))
    with look(c, kf(t, [(0, 1.0), (tf - 0.3, 1.05), (dur, 2.3)], ease_io), kf(t, [(0, 960), (tf - 0.3, 960), (dur, 700)], ease_io), kf(t, [(0, 540), (tf - 0.3, 540), (dur, 430)], ease_io)):
        rrect(c, 60, 40, 1800, 1000, 30, (60, 66, 70)); rrect(c, 90, 70, 1740, 940, 20, lerp_col((70, 78, 82), (255, 252, 240), on)); oldmap(c, 960, 540, 1500, 860, 1, 1, t, patches=1, light=on, fort=prog(t, tf - 0.2, 0.9) * on)
    slamtext(c, 'A FORT', t, q('the shape'), 960, 150, 'red')


def b40(c, t, dur, ctx):
    q = cuer(ctx, dur); tr = q('Roughly')
    G = ncmap(c, -76.15, 35.95, kf(t, [(0, 640), (dur, 700)], smooth), 1, t, roan=0.9); X, R = G(*P_X), G(*P_ROAN)
    text(c, 'Albemarle Sound', *G(-76.22, 36.02), 40, 'serif', 400, 'cream', alpha=0.9);
    ch = [G(-76.88, 36.42), G(-76.8, 36.26), G(-76.7, 36.1)]; polyline(c, ch, 'blue', 1, 16, prog(t, 0.2, 1.0)); tag(c, 'CHOWAN RIVER', ch[1][0] + 70, ch[1][1] - 60, 42, 'blue', 'ink', fin(t, 0.4), align='left')
    pin(c, *X, t, 'FORT SYMBOL', 1, q('It sat') + 0.5, side='below', size=46); tag(c, 'BERTIE COUNTY, NC', X[0], X[1] + 170, 36, 'cream', 'ink', fin(t, q('Bertie')))
    p = prog(t, tr, 1.2, ease_io)
    if p > 0: a, b = (R[0], X[1] + 270), (X[0], X[1] + 270); line(c, *a, lerp(a[0], b[0], p), lerp(a[1], b[1], p), 'amber', 1, 9); [line(c, z[0], z[1] - 26, z[0], z[1] + 26, 'amber', 1, 9) for z in ((a, b) if p > 0.98 else (a,))]; tag(c, 'ABOUT 50 MILES', (a[0] + b[0]) / 2, a[1] + 80, 62, 'amber', 'ink', p)
    tag(c, 'ROANOKE', R[0] + 60, R[1] - 60, 44, 'cream', 'ink', 1, align='left')


def digsite(c, t, a=1.0, col=(98, 128, 78)):
    sky(c, (60, 120, 130), (230, 210, 160), 560, a); forest(c, -200, W + 200, 580, 200, 26, 5, (26, 72, 62), a, 0); rect(c, -300, 570, W + 300, H + 300, col, a)


def b41(c, t, dur, ctx):
    q = cuer(ctx, dur); td = q('Archaeologists')
    if t < td:
        with cam(c, t, td, (1.0, 1.05)):
            rrect(c, 260, 250, 1400, 560, 26, 'panel', 1, shadow=True); text(c, 'CONCLUSIVE PROOF', 960, 540, 108, 'black', 400, 'cream', reveal=prog(t, q('conclusive') - 0.3, 0.8, smooth)); text(c, 'James Horn, historian, 2012', 960, 680, 44, 'sans', 600, 'muted', alpha=fin(t, 0.4))
            p = pop(t, td - 1.2); qmark(c, 1560, 330, 260 * max(0.01, p), 'amber')
        return
    u = t - td
    with cam(c, u, dur - td, (1.0, 1.08)):
        digsite(c, t); cpath(c, [('M', 620, 860), ('Q', 960, 830 , 1300, 860), ('Q', 1240, 1000, 960, 1000), ('Q', 680, 1000, 620, 860), ('Z',)], SOILD)
        an = math.sin(u * 3) * 14; shovel(c, 960, 760 + 30 * math.sin(u * 3), 1.7, 1, 20 + an); [circle(c, 1090 + k * 34 + 60 * ((u * 0.9 + k * 0.13) % 1), 800 - 220 * math.sin(((u * 0.9 + k * 0.13) % 1) * math.pi), 10, SOIL) for k in range(6)]; heap(c, 1440, 900, 360, 170, 1, 9, SOIL)
        for x in (340, 520): fig(c, x, 930, 330, SIL, 1, kind='hat', arm=0.8 + 0.2 * math.sin(t * 3 + x))
    slamtext(c, 'SITE X', t, td + 0.5, 300, 200, 'amber')


def shards(c, x, y, s, n=14, seed=1, a=1.0, p=0.0, col=(196, 176, 110), glaze=(120, 140, 60)):
    """Pottery pieces; p 0 = scattered, 1 = gathered into a pot outline."""
    r = rng(seed)
    for k in range(n):
        z = r.random(6); an = k * 2 * math.pi / n; sx, sy = x + (z[0] - 0.5) * 420 * s, y + (z[1] - 0.2) * 190 * s; row = k % 4; tx, ty = x + (((k // 4) - 1.4) * 52) * s * (0.8, 1.1, 1.0, 0.7)[row], y - (row - 1.2) * 62 * s
        with at(c, lerp(sx, tx, p), lerp(sy, ty, p), s, lerp(z[2] * 360, (z[2] - 0.5) * 20, p)): poly(c, [(-28, -20), (16, -28 - 8 * z[3]), (32, 4), (10, 26), (-24, 18 + 8 * z[4])], col if k % 3 else glaze, a, stroke=(shade(col, 0.6), 3))
    if p > 0: cpath(c, [('M', x - 60 * s, y - 150 * s), ('L', x + 60 * s, y - 150 * s), ('Q', x + 50 * s, y - 110 * s, x + 96 * s, y - 40 * s), ('Q', x + 110 * s, y + 70 * s, x + 50 * s, y + 116 * s), ('L', x - 50 * s, y + 116 * s), ('Q', x - 110 * s, y + 70 * s, x - 96 * s, y - 40 * s), ('Q', x - 50 * s, y - 110 * s, x - 60 * s, y - 150 * s), ('Z',)], 'cream', a * p, 6)


def b42(c, t, dur, ctx):
    q = cuer(ctx, dur); tb = q('called Border'); tp = q('from roughly'); tl = q('The lead')
    with cam(c, t, dur, (1.0, 1.06)):
        rect(c, -300, 760, W + 300, H + 300, (60, 42, 30)); rect(c, -300, 760, W + 300, 776, (96, 70, 48)); g = prog(t, tp, 1.4, ease_io)
        for k in range(4): shards(c, 330 + k * 420, 610, 1.35, 12, k + 1, fin(t, 0.4 + k * 0.15) * (1 if k < 3 else 1 - 0.55 * g), g)
    date_box(c, '2015', 210, 170, fin(t, 0.1), 80); cap(c, 'BORDER WARE', t, tb, 200, 84, 'amber', 1, tl); cap(c, 'A FEW DOZEN PIECES, 3 OR 4 POTS', t, tp, 930, 54, 'cream', 1, tl)
    name_card(c, 960, 190, 'NICK LUCCKETTI', fin(t, tl), 'lead archaeologist', size=54); cap(c, 'HE THOUGHT: ROANOKE COLONISTS', t, tl + 1.0, 930, 58, 'amber')


def b43(c, t, dur, ctx):
    q = cuer(ctx, dur); ts = q('a second'); ty = q('Site Y'); te = q('turned up')
    G = ncmap(c, -76.7, 36.01, kf(t, [(0, 3600), (dur, 4200)], smooth), 1, t, waves=False); X, Y = G(-76.775, 35.985), G(-76.765, 36.014)
    pin(c, *X, t, 'SITE X', 1, 0.1, size=60); polyline(c, [X, Y], 'cream', 1, 8, prog(t, ts, 1.0), dash=[16, 14]); pin(c, *Y, t, 'SITE Y', 1, ty - 0.4, size=60, color='amber'); tag(c, '2 MILES', (X[0] + Y[0]) / 2 - 50, (X[1] + Y[1]) / 2 + 14, 48, 'cream', 'ink', fin(t, ts + 0.6), align='right')
    if t > te: shards(c, Y[0] + 640, Y[1] + 120, 1.3, 16, 8, fin(t, te))
    date_box(c, '2020', 210, 170, fin(t, 0.1), 80); cap(c, 'MORE EUROPEAN POTTERY', t, te, 1000, 58, 'amber')


def b44(c, t, dur, ctx):
    q = cuer(ctx, dur); tp = q('And that style')
    with cam(c, t, dur, (1.0, 1.04)):
        for k, (s, ph) in enumerate((('FORT', 'No fort'), ('GRAVES', 'No graves'), ('HOUSES', 'No houses'))):
            x = 420 + k * 540; t0 = q(ph); rrect(c, x - 220, 230, 440, 360, 24, 'panel', fin(t, 0.1 + k * 0.1), shadow=True); a = fin(t, 0.2 + k * 0.1) * (1 - 0.6 * fin(t, t0))
            with at(c, x, 420, 1):
                if k == 0: poly(c, [(-110, 60), (-110, -60), (-70, -60), (-70, -30), (-30, -30), (-30, -60), (30, -60), (30, -30), (70, -30), (70, -60), (110, -60), (110, 60)], 'cream', a)
                elif k == 1: cpath(c, [('M', -60, 70), ('L', -60, -30), ('Q', 0, -100, 60, -30), ('L', 60, 70), ('Z',)], 'cream', a)
                else: cottage(c, 0, 70, 180, 160, a)
            text(c, s, x, 560, 54, 'black', 400, 'cream', alpha=fin(t, 0.2)); z, al = slam(t, t0); cross(c, x, 400, 200 * z, 'red', al) if al > 0 else None
        a = fin(t, tp); line(c, 260, 800, 1660, 800, 'muted', a, 4); rrect(c, 260, 740, 1400 * prog(t, tp, 1.2, ease_io), 60, 14, (196, 176, 110), a); circle(c, 600, 770, 20, 'red', a); text(c, 'Roanoke', 600, 860, 42, 'sans', 800, 'red', alpha=a); text(c, 'this pottery style was made for a long time', 960, 950, 48, 'sans', 700, 'cream', alpha=fin(t, tp + 0.4))


def b45(c, t, dur, ctx):
    q = cuer(ctx, dur); te = q('East Carolina'); ti = q('put it bluntly')
    if t < te:
        G = ncmap(c, -76.0, 36.5, 400, 1, t, dim=0.1); pts = [G(-75.6, 37.25), G(-75.55, 36.5), G(-75.65, 36.02), G(-76.3, 36.03), G(-76.65, 36.0)]; pts[2] = G(-75.72, 36.05); p = prog(t, 0.2, te - 0.2, ease_io); polyline(c, pts, 'cream', 0.8, 6, p, dash=[14, 12]); (x, y), d = boatpath(pts, p); galleon(c, x, y, 190, 1, t, -1); shards(c, x + 130, y + 60, 0.45, 8, 3)
        tag(c, 'LATER TRADERS FROM JAMESTOWN', 1330, 200, 52, 'amber', 'ink', fin(t, 0.4)); return
    with cam(c, t - te, dur - te, (1.0, 1.05)):
        rrect(c, 260, 240, 1400, 600, 26, 'panel', fin(t, te), shadow=True); text(c, '“I am skeptical.”', 960, 560, 150, 'serif', 400, 'amber', reveal=clamp((t - ti) / 0.7)); text(c, 'Charles Ewen, archaeologist, East Carolina University', 960, 700, 44, 'sans', 600, 'cream', alpha=fin(t, te + 0.3))


def b46(c, t, dur, ctx):
    q = cuer(ctx, dur); tr = q('That honor') + 0.5; y = lerp(-400, 640, prog(t, tr, 0.35, ease_in)); sh = 14 * max(0, 1 - (t - tr - 0.35) / 0.4) * math.sin(t * 60) if t > tr + 0.35 else 0
    c.save(); c.translate(0, sh); G = ncmap(c, -76.5, 36.0, 520, 1, t, dim=prog(t, 0.2, 1)); dare_stone(c, 960, y, 1.5, 1, p=0)
    if t > tr + 0.35: u = t - tr - 0.35; [circle(c, 960 + (k - 9) * 60 * (1 + u), 930 - abs(math.sin(k)) * 60 * u, 40 * (1 - clamp(u / 1.4)) + 4, (150, 140, 120), 0.5 * clamp(1 - u / 1.4)) for k in range(19)]
    c.restore(); cap(c, 'THE STRANGEST OBJECT?', t, 0.6, 170, 66, 'amber')


# ===================== 5. Messages in stone and wood =====================
def b47(c, t, dur, ctx):
    q = cuer(ctx, dur); th = q('He said')
    if t < th:
        with cam(c, t, th, (1.0, 1.05)):
            sky(c, (90, 120, 110), (236, 200, 140), 620); mountain(c, 500, 640, 900, 240, (74, 110, 100), snow=False); mountain(c, 1400, 640, 1100, 300, (62, 98, 92), snow=False); rect(c, -300, 630, W + 300, H + 300, (104, 120, 76)); cpath(c, [('M', -300, 960), ('Q', 700, 860, 2300, 930), ('L', 2300, 1040), ('Q', 700, 960, -300, 1080), ('Z',)], (70, 66, 60))
            x = lerp(-300, 1500, prog(t, 0.2, th, smooth)); y = 920
            with at(c, x, y, 1.5):
                cpath(c, [('M', -150, 0), ('L', -150, -50), ('Q', -130, -66, -96, -66), ('Q', -84, -120, -30, -120), ('L', 24, -120), ('Q', 50, -118, 62, -66), ('L', 140, -56), ('Q', 160, -50, 156, 0), ('Z',)], (40, 30, 34)); poly(c, [(-80, -70), (-66, -108), (-26, -108), (-26, -70)], (170, 200, 200)); poly(c, [(-16, -70), (-16, -108), (22, -108), (44, -70)], (170, 200, 200)); [circle(c, z, 4, 30, (20, 20, 20)) or circle(c, z, 4, 13, 'cream') for z in (-92, 98)]
        date_box(c, '1937', 960, 230, fin(t, 0.2), 110); cap(c, 'EMORY UNIVERSITY, ATLANTA', t, q('Emory') - 0.2, 1015, 52, 'cream'); return
    u = t - th
    with cam(c, u, dur - th, (1.0, 1.08)):
        glow(c, 960, 460, 800, 'amber', 0.25); table(c, 960, 820, 1700); dare_stone(c, 960, 620, 1.15, 1, 1); magnifier(c, 780 + 330 * (0.5 + 0.5 * math.sin(u * 1.1)), 600, 130)
    cap(c, 'FOUND NEAR THE CHOWAN RIVER?', t, th + 0.3, 170, 60, 'amber')


def b48(c, t, dur, ctx):
    q = cuer(ctx, dur); tb = q('and it was carved'); ts = q('The message'); tm = q('People took')
    f = prog(t, tb, 1.2, ease_io); an = f * math.pi; k = math.cos(an)
    with cam(c, t, dur, (1.0, 1.05)):
        glow(c, 780, 540, 700, 'amber', 0.18)
        with at(c, 780, 540, 1.75 * max(0.04, abs(k)), 0, 1.75): dare_stone(c, 0, 0, 1, 1, 1, back_=k < 0, seed=4 if k > 0 else 11)
        p = pop(t, 0.6)
        if p > 0: weight_icon(c, 1540, 420, 2.4 * p, 1); text(c, '21 LB', 1540, 560, 100, 'black', 400, 'cream', alpha=clamp(p))
        if t > ts - 0.2:
            n = sum(t > q('E W D', z) for z in (-0.1, 0.3, 0.7)); glow(c, 780, 800, 300, 'amber', 0.5); [carved(c, 'EWD'[i], 640 + i * 140, 850, 150, 1, 1, t=t) for i in range(n)]
    cap(c, 'ELEANOR WHITE DARE?', t, tm, 1010, 66, 'amber')


def b49(c, t, dur, ctx):
    q = cuer(ctx, dur); tk = q('and that an attack');
    with cam(c, t, dur, (1.0, 1.05)):
        d = prog(t, q('had died') - 0.2, 0.7); a = 1 - prog(t, tk - 0.2, 0.4)
        if a > 0:
            for x, h, n in ((760, 420, 'ANANIAS DARE'), (1180, 220, 'VIRGINIA DARE')): glow(c, x, 560, 300, 'amber', 0.4 * a * (1 - d)); person(c, x, 780, h, lerp_col(PAL['amber'], (110, 118, 118), d), a); tag(c, n, x, 880, 46, 'cream', 'ink', a)
        b = fin(t, tk)
        for k in range(24):
            dead = k not in (3, 7, 10, 12, 16, 19, 22); g = prog(t, tk + 0.6 + k * 0.06, 0.4) if dead else 0; person(c, 270 + (k % 12) * 126, 540 + (k // 12) * 290, 230, lerp_col(PAL['amber'], (84, 96, 98), g), b * (1 - 0.5 * g))
        if b > 0: text(c, '24 COLONISTS', 960, 230, 90, 'black', 400, 'cream', alpha=b * (1 - prog(t, tk + 1.6, 0.3))); text(c, 'ONLY 7 LEFT', 960, 230, 110, 'black', 400, 'amber', alpha=prog(t, tk + 1.8, 0.3))
    cap(c, 'WHAT THE STONE SAYS', t, 0.2, 1010, 50, 'cream')


def b50(c, t, dur, ctx):
    q = cuer(ctx, dur); tm = q('Then more'); te = q('Eventually')
    with cam(c, t, dur, (1.0, 1.05)):
        for k in range(4): scientist(c, 300 + k * 150, 1000, 460, 1 - prog(t, tm + 0.5, 0.5), t=t)
        n = 1 + int(47 * clamp((t - tm) / max(1.0, te + 0.8 - tm)) ** 1.7)
        for k in range(n):
            z = rng(k + 2).random(4); t0 = tm + (max(1.0, te + 0.8 - tm)) * ((k / 47) ** (1 / 1.7)); y = 1000 - (k // 9) * 130 - z[1] * 40; x = 130 + (k % 9) * 208 + z[0] * 60 if k else 1300; p = prog(t, t0, 0.25, ease_in) if k else 1; dare_stone(c, x, lerp(-200, y if k else 760, p), 0.52 if k else 1.0 - 0.45 * prog(t, tm, 0.6), 1, 1, seed=k + 1, col=(110 + int(z[2] * 26),) * 2 + (108,), rot=z[3] * 40 - 20)
    if t > tm: text(c, str(n), 960, 330, 260, 'black', 400, 'amber'); text(c, 'STONES', 960, 420, 70, 'sans', 800, 'cream')


def b51(c, t, dur, ctx):
    q = cuer(ctx, dur); t4 = q('In 1941'); th = q('as a hoax') - 0.1
    with cam(c, t, dur, (1.0, 1.05)):
        a = 1 - prog(t, t4 - 0.1, 0.4)
        if a > 0: hit = abs(math.sin(t * 5)); dare_stone(c, 960, 680, 1.25, a, clamp(t / 2)); chisel(c, 1000, 470 - 10 * hit, 1.2, 20, a); mallet(c, 1090, 330 - 80 * hit, 1.2, 40, a); [circle(c, 990 + (k - 4) * 30 * (1 - hit), 560 - 60 * (1 - hit), 5, 'cream', a * hit) for k in range(9)]; text(c, '42 STONES FROM ONE MAN', 960, 190, 84, 'black', 400, 'amber', alpha=a * fin(t, 0.3))
        s, al = slam(t, t4)
        if al > 0:
            with at(c, 960, 560, s, -3): rrect(c, -360, -430, 720, 860, 10, (240, 232, 212), al, shadow=True); text(c, 'THE MAGAZINE EXPOSÉ', 0, -350, 46, 'sans', 800, INK, alpha=al, shadow=False); dare_stone(c, 0, -90, 0.95, al); [rect(c, -300, 170 + k * 40, 300 - (k % 3) * 80, 182 + k * 40, INK, al * 0.35) for k in range(5)]
    stamp(c, 'HOAX', 960, 560, t, th, 230, 'red', -12); date_box(c, '1941', 250, 190, fin(t, t4), 90)


def b52(c, t, dur, ctx):
    q = cuer(ctx, dur); tf = q('The first stone'); tt = q('Tests in 2016'); td = q('while its')
    with cam(c, t, dur, (1.0, 1.06)):
        op = prog(t, tt + 0.6, 1.0, ease_io); glow(c, 900, 560, 700, 'amber', 0.16)
        if op < 1: dare_stone(c, 900 - 330 * op, 560, 1.5, 1, 1)
        if op > 0:
            c.save(); c.clipRect(skia.Rect(900 - 700 * op, 0, 2000, H)); pts = [(-190, -150), (-60, -196), (110, -180), (206, -90), (214, 60), (150, 170), (-10, 196), (-160, 160), (-220, 40)]
            with at(c, 960, 560, 1.75): poly(c, pts, (84, 82, 76)); poly(c, [(x * 0.84, y * 0.82) for x, y in pts], (244, 242, 234)); [circle(c, (rng(k).random() - 0.5) * 280, (rng(k + 50).random() - 0.5) * 240, 5, (214, 212, 206)) for k in range(40)]
            c.restore(); a = fin(t, q('bright white')); arrow(c, 1560, 440, 1120, 520, 'amber', a); tag(c, 'BRIGHT WHITE CORE', 1580, 420, 44, 'amber', 'ink', a); a = fin(t, td); arrow(c, 1560, 760, 1330, 700, 'cream', a); tag(c, 'DARK SURFACE', 1600, 800, 44, 'cream', 'ink', a)
    cap(c, 'STONE #1: STILL ARGUED ABOUT', t, tf, 160, 62, 'cream', 1, tt); date_box(c, '2016 TESTS', 960, 170, fin(t, tt), 64); cap(c, 'A SIGN OF LONG WEATHERING?', t, q('a sign'), 1010, 56, 'amber')


def b53(c, t, dur, ctx):
    q = cuer(ctx, dur); tn = q('It has never'); tl = kf(t, [(0, 0.16), (tn - 0.6, -0.2), (dur, -0.17)], ease_io)
    with cam(c, t, dur, (1.0, 1.04)):
        balance(c, 960, 360, tl, 1, lambda c_, x, y, a: dare_stone(c_, x, y - 60, 0.42, a), lambda c_, x, y, a: (text(c_, 'E W D ?', x, y - 70, 44, 'black', 400, 'cream', alpha=a), text(c_, 'odd words', x, y - 16, 40, 'sans', 700, 'cream', alpha=a)), arm=480)
        text(c, 'REAL', 480, 230, 60, 'black', 400, 'green'); text(c, 'FAKE', 1440, 230, 60, 'black', 400, 'red')
    stamp(c, 'UNPROVEN', 960, 860, t, tn, 130, 'amber', -6)


def b54(c, t, dur, ctx):
    q = cuer(ctx, dur); tr = q("It's written"); r = prog(t, 0.0, 1.8, ease_out)
    with look(c, kf(t, [(0, 1.0), (tr, 1.05), (dur, 1.5)], ease_io), 960, kf(t, [(0, 540), (dur, 560)], smooth)):
        sky(c, (20, 58, 62), (120, 150, 120), 870); [tree(c, x, 800, 700, 50, 0.6, (40, 60, 56), k) for k, x in enumerate((220, 520, 1440, 1720))]
        with at(c, 960, 860 + 700 * (1 - r)): cpath(c, [('M', -330, 0), ('Q', -170, -120, -140, -360), ('L', -110, -1000), ('L', 110, -1000), ('L', 140, -360), ('Q', 170, -120, 330, 0), ('Z',)], (112, 78, 56)); [line(c, -100 + k * 34, -20 - 30 * (k % 2), -80 + k * 27, -900, (84, 56, 40), 1, 7) for k in range(7)]
        [cpath(c, [('M', x - 26, 870), ('Q', x - 10, 770, x, 766), ('Q', x + 10, 770, x + 26, 870), ('Z',)], (100, 70, 50)) for x in (520, 610, 1330, 1450)]; sea(c, 850, t, 0.92, (30, 74, 70), (10, 34, 36))
    cap(c, 'THIS ONE IS REAL', t, 0.4, 170, 76, 'amber', 1, tr); cap(c, 'WRITTEN INSIDE TREES', t, tr, 170, 80, 'cream')


RINGS = [34, 30, 38, 26, 32, 40, 28, 36, 30, 9, 7, 8, 30, 34, 26, 36]


def crosscut(c, cx, cy, s, p=1.0, hl=0.0, t=0, a=1.0):
    tot = sum(RINGS); r = tot; cols = ((206, 160, 104), (226, 184, 128)); circle(c, cx, cy, (tot + 24) * s, (88, 60, 44), a)
    for i in range(len(RINGS) - 1, -1, -1):
        if r <= tot * p + 1: dry = i in (9, 10, 11); circle(c, cx, cy, r * s, lerp_col(cols[i % 2], (200, 60, 30), hl if dry else 0), a); circle(c, cx, cy, r * s, (130, 86, 50), a * 0.8, 3)
        r -= RINGS[i]
    circle(c, cx, cy, 8 * s, (120, 78, 46), a); [line(c, cx + math.cos(z) * 60 * s, cy + math.sin(z) * 60 * s, cx + math.cos(z) * tot * s * 0.96 * p, cy + math.sin(z) * tot * s * 0.96 * p, (150, 104, 64), a * 0.5, 3) for z in (0.5, 2.1, 3.9)]


def b55(c, t, dur, ctx):
    q = cuer(ctx, dur)
    with cam(c, t, dur, (1.0, 1.1)):
        crosscut(c, 960, 560, 0.98, prog(t, 0.0, 1.8, smooth), 0, t); pulse_ring(c, 960, 560, t, 'cream', 40, 470, 2.4, 4)
    date_box(c, '1998 STUDY', 330, 180, fin(t, 0.3), 58); name_card(c, 1560, 180, 'BALDCYPRESS', fin(t, q('ancient bald') - 0.2), 'Virginia-North Carolina border', size=46)


def b56(c, t, dur, ctx):
    q = cuer(ctx, dur); td = q('Thin rings'); ty = q('And from 1587')
    with cam(c, t, dur, (1.0, 1.04)):
        for i, v in enumerate(RINGS):
            dry = i in (9, 10, 11); p = prog(t, 0.1 + i * 0.07, 0.5) if not dry else prog(t, max(ty - 0.1, 0.1) + (i - 9) * 0.35, 0.4); x = 170 + i * 105; h = v * 14 * p
            rrect(c, x - 40, 800 - h, 80, h, 8, 'amber' if dry else (120, 176, 150), 1)
            if dry: text(c, str(1578 + i), x, 860, 36, 'black', 400, 'amber', alpha=p); glow(c, x, 760, 90, 'red', 0.4 * p)
        line(c, 110, 802, 1810, 802, 'muted', 1, 4)
        if t > ty: rrect(c, 170 + 9 * 105 - 60, 610, 330, 290, 18, None, prog(t, ty + 1.1, 0.4), stroke=('red', 6))
    tag(c, 'WIDE RING = WET YEAR', 520, 180, 52, 'green', 'ink', fin(t, 0.2)); tag(c, 'THIN RING = DROUGHT', 1390, 180, 52, 'red', 'ink', fin(t, td)); text(c, 'ring width', 960, 960, 40, 'sans', 600, 'muted')


def b57(c, t, dur, ctx):
    q = cuer(ctx, dur); tl = q('The colonists')
    with cam(c, t, dur, (1.0, 1.05)):
        y = 660; line(c, 160, y, 1760, y, 'muted', 1, 10); r = rng(6).random(161)
        for k in range(161): x = 160 + k * 10; h = 30 + 120 * r[k]; p = prog(t, k * 0.007, 0.3); line(c, x, y - 6, x, y - 6 - h * p, (120, 176, 150), 0.8, 6)
        x = 1090; a = fin(t, 0.9); rrect(c, x - 9, y - 26, 20, 34, 3, 'red', a); glow(c, x, y, 190, 'red', 0.7 * a * (0.8 + 0.2 * math.sin(t * 5)));
        text(c, '1200', 160, y + 70, 44, 'sans', 800, 'muted'); text(c, '2000', 1760, y + 70, 44, 'sans', 800, 'muted'); tag(c, '1587–1589', x, y + 90, 50, 'red', 'ink', a)
        sx = lerp(300, x - 60, prog(t, tl - 0.3, 1.3, ease_out)); galleon(c, sx, 440, 200, fin(t, tl - 0.4), t, 1); arrow(c, x - 20, 470, x - 4, 600, 'cream', fin(t, tl + 0.8))
    text(c, 'DRIEST 3 YEARS IN 800', W / 2, 180, 110, 'black', 400, 'amber', reveal=prog(t, 0.4, 1.0, smooth)); cap(c, 'THEY LANDED AT THE START OF IT', t, tl, 960, 58, 'cream')


def b58(c, t, dur, ctx):
    q = cuer(ctx, dur); tn = q('Native neighbors'); tw_ = q('Whatever')
    with cam(c, t, dur, (1.0, 1.07)):
        sun(c, 1560, 210, 90); rect(c, -300, 800, W + 300, H + 300, (150, 104, 60)); [crack(c, k + 3, (k * 280 - 60, 1090), (k * 300 + 60, 830), 1, (92, 60, 34), 7, 0.8, 2) for k in range(8)]
        wl = prog(t, 0.3, 2.2, smooth)
        for k in range(8):
            x = 130 + k * 118; col = lerp_col((90, 140, 66), (170, 128, 62), wl); b = 60 * wl; cpath(c, [('M', x, 830), ('Q', x + 4, 640, x + b, 480 + 130 * wl)], col, 1, 14)
            for j in range(4): s = 1 if j % 2 else -1; yy = 780 - j * (76 - 18 * wl); cpath(c, [('M', x + b * j / 5, yy), ('Q', x + s * 50, yy - 60 + 60 * wl, x + s * 86, yy + 10 + 60 * wl)], col, 1, 9)
            oval(c, x + b * 0.7, 590 + 80 * wl, 14, 34, lerp_col((250, 200, 70), (150, 110, 60), wl))
        a = fin(t, tn); fig(c, 1250, 960, 420, (150, 96, 62), a, cloak=(96, 60, 40), arm=0.1); folk(c, 1690, 960, 420, a, 0, face=-1, arm=0.1); s = 1.9 - 1.1 * prog(t, tn + 0.4, 1.6); bowl(c, 1470, 730, s, a)
    cap(c, 'LESS FOOD FOR EVERYONE', t, tn, 170, 62, 'cream', 1, tw_); cap(c, 'A CRISIS', t, tw_, 180, 100, 'red')


def b59(c, t, dur, ctx):
    G = ncmap(c, -75.65, 35.35, kf(t, [(0, 420), (dur, 700)], smooth), 1, t, croa=fin(t, 0.5, 0.8)); u = prog(t, 0, 0.8, ease_io); rect(c, u * W * 1.2, -10, W * 1.3, H + 10, (170, 120, 70)); x, y = G(-75.75, 35.2); tag(c, 'CROATOAN', x, y + 190, 90, 'amber', 'ink', fin(t, 0.9))


# ===================== 6. Croatoan =====================
def b60(c, t, dur, ctx):
    q = cuer(ctx, dur); th = q('Hatteras'); tp = q('Its people')
    G = ncmap(c, -75.45, 35.35, kf(t, [(0, 640), (dur, 720)], smooth), 1, t, croa=1); x, y = G(-75.72, 35.18); tag(c, 'CROATOAN (1587)', x - 20, y + 150, 60, 'amber', 'ink', fin(t, 0.2)); tag(c, 'HATTERAS ISLAND (TODAY)', x - 20, y + 236, 52, 'cream', 'ink', fin(t, th))
    a = fin(t, tp)
    for k in range(4): longhouse(c, 1240 + k * 170, 420 + (k % 2) * 50, 200, 120, a, lit=0.8, t=t)
    for k in range(5): fig(c, 1200 + k * 130, 640, 190, (150 + k * 6, 96, 62), a, cloak=(96, 60, 40) if k % 2 else None)
    text(c, "MANTEO'S PEOPLE", 1470, 220, 62, 'black', 400, 'amber', alpha=a)


def b61(c, t, dur, ctx):
    q = cuer(ctx, dur); tl = q('In 1709'); ts = q('He said')
    with cam(c, t, dur, (1.0, 1.05)):
        rrect(c, 420, 200, 1080, 780, 10, PAPY, 1, shadow=True); text(c, '1709', 960, 310, 84, 'serif', 400, INK, alpha=fin(t, tl - 0.2), shadow=False); text(c, 'John Lawson, explorer', 960, 370, 42, 'hand', 700, (110, 80, 50), alpha=fin(t, tl), shadow=False)
        p = clamp((t - ts) / max(1, dur - ts - 1.2)); text(c, 'Several of their ancestors were white people who could “talk in a book, as we do.”', 960, 520, 76, 'hand', 700, INK, reveal=p, shadow=False, maxw=940, lh=1.25)
        
        with at(c, *((560 + (p * 3 % 1) * 780, 530 + int(p * 3) * 96) if 0 < p < 1 else (1300, 880)), 1.5): c.scale(-1, 1); quill(c, 0, 0, 1, 1, t if 0 < p < 1 else 0)
    cap(c, 'A CENTURY LATER...', t, 0.2, 130, 60, 'amber')


def b62(c, t, dur, ctx):
    q = cuer(ctx, dur); tg = q('gray eyes') - 0.2; g = prog(t, tg, 1.0)
    with cam(c, t, dur, (1.0, 1.12)):
        bl = 1 - max(0, math.sin(t * 1.3) - 0.985) * 60; h = 210 * clamp(bl, 0.05, 1); glow(c, 960, 540, 700, 'amber', 0.2)
        d = [('M', 480, 540), ('Q', 960, 540 - h * 1.9, 1440, 540), ('Q', 960, 540 + h * 1.7, 480, 540), ('Z',)]; pa = cpath(c, d, (246, 240, 226)); c.save(); c.clipPath(pa, True); col = lerp_col((112, 70, 40), (140, 156, 166), g); circle(c, 960 + 20 * math.sin(t), 540, 165, col); [line(c, 960 + 20 * math.sin(t) + math.cos(k * 0.262) * 76, 540 + math.sin(k * 0.262) * 76, 960 + 20 * math.sin(t) + math.cos(k * 0.262) * 156, 540 + math.sin(k * 0.262) * 156, shade(col, 1.3 if k % 2 else 0.8), 1, 5) for k in range(24)]; circle(c, 960 + 20 * math.sin(t), 540, 72, (10, 14, 16)); circle(c, 1010, 480, 28, 'white'); c.restore(); cpath(c, d, SIL, 1, 16)
    cap(c, 'GRAY EYES', t, tg, 930, 100, 'cream')


def b63(c, t, dur, ctx):
    q = cuer(ctx, dur); tn = q("But it's not"); ts = q('So archaeologists')
    d = prog(t, ts - 0.3, 1.2, ease_io)
    with look(c, 1, 960, 540):
        c.save(); c.translate(0, -420 * d); G = ncmap(c, -75.6, 35.3, 620, 1, t, croa=1); magnifier(c, lerp(1400, 760, prog(t, 0, dur * 0.7)), 520, 170); c.restore(); soil(c, 1080 - 640 * d, [(120, (120, 150, 86)), (170, SAND1), (170, SAND2), (190, SOIL), (300, SOILD)])
        if d > 0.8:
            for k in range(3): fig(c, 560 + k * 400, 480, 300, SIL, prog(t, ts + 0.7, 0.4), kind='hat', held='shovel', arm=0.9 + 0.2 * math.sin(t * 3 + k))
    cap(c, 'FASCINATING', t, 0.2, 170, 76, 'cream', 1, tn); cap(c, 'BUT NOT PROOF', t, tn, 170, 86, 'red')


def b64(c, t, dur, ctx):
    q = cuer(ctx, dur); tr = q('turned up'); tl = q('a lion')
    with cam(c, t, dur, (1.0, 1.08)):
        soil(c, 760, [(110, SAND2), (400, SOILD)]); p = prog(t, tr - 0.2, 1.2, ease_out); y = lerp(960, 470, p); glow(c, 960, y, 480 * p, 'amber', 0.8 * p); ring3d(c, 960, y, 190, t, p, lion=fin(t, tl - 0.3)); [circle(c, 960 + math.cos(k * 0.8 + t) * 290, y + math.sin(k * 0.8 + t) * 230, 5 + 4 * math.sin(t * 5 + k), 'cream', p * max(0, math.sin(t * 4 + k * 2))) for k in range(8)]
    date_box(c, '1998', 220, 180, fin(t, 0.1), 80); cap(c, 'REPORTED AS GOLD', t, q('It was reported'), 960, 70, 'amber')


def b65(c, t, dur, ctx):
    q = cuer(ctx, dur); tb = q('It was brass') + 0.2; tl = q('And it was found'); g = prog(t, tb - 0.1, 0.6)
    with cam(c, t, dur, (1.0, 1.05)):
        glow(c, 960, 420, 420, 'amber', 0.5 * (1 - g)); ring3d(c, 960, 380, 170, t, 1, lerp_col(GOLDC, BRASS, g)); u = (t * 0.6) % 1
        if t < tb + 0.4: yy = lerp(170, 640, u); rect(c, 640, yy - 4, 1280, yy + 4, (120, 255, 190), 0.9); vgrad(c, 640, yy - 90, 1280, yy, (20, 60, 50), (90, 220, 160), 0.25); rrect(c, 620, 140, 680, 520, 20, None, 1, stroke=((120, 255, 190), 4))
        a = fin(t, tl)
        if a > 0:
            X = lambda yr: lerp(300, 1620, (yr - 1580) / 150); line(c, 300, 860, 1620, 860, 'muted', a, 6); circle(c, X(1587), 860, 16, 'amber', a); text(c, 'COLONY 1587', X(1587) + 40, 940, 44, 'sans', 800, 'amber', alpha=a); rrect(c, X(1670), 836, X(1720) - X(1670), 48, 10, BRASS, prog(t, tl + 0.5, 0.4)); text(c, '1670–1720', X(1695), 940, 50, 'sans', 800, 'cream', alpha=prog(t, tl + 0.5, 0.4))
    date_box(c, '2017', 220, 180, fin(t, 0.1), 80); slamtext(c, 'BRASS.', t, tb, 860, 160, 'cream', a=1 - prog(t, tl, 0.3))


def b66(c, t, dur, ctx):
    q = cuer(ctx, dur); ta = q('the Croatoan Arch') - 0.2; td = q('led by')
    with cam(c, t, dur, (1.0, 1.07)):
        digsite(c, t, 1, (150, 150, 96)); poly(c, [(420, 760), (1500, 760), (1680, 1000), (240, 1000)], SOIL); [line(c, 420 + k * 216, 760, 240 + k * 288, 1000, 'cream', 0.8, 4) for k in range(6)]; [line(c, 420 - 60 * k, 760 + 80 * k, 1500 + 60 * k, 760 + 80 * k, 'cream', 0.8, 4) for k in range(4)]
        for k, (x, n) in enumerate(((640, 'MARK HORTON'), (1280, 'SCOTT DAWSON'))): fig(c, x, 900, 420, SIL, 1, kind='hat', seat=True, arm=0.9 + 0.2 * math.sin(t * 4 + k * 2), face=1 if k == 0 else -1); tag(c, n, x, 470, 46, 'amber' if k == 0 else 'cream', 'ink', fin(t, q('Mark') if k == 0 else td))
    cap(c, 'CROATOAN ARCHAEOLOGICAL SOCIETY', t, ta, 170, 56, 'cream')


def b67(c, t, dur, ctx):
    q = cuer(ctx, dur); T = [q('They found'), q('Pieces of a gun'), q('A fragment of slate'), q('and a lead pencil')]; N = ('PART OF A RAPIER', 'GUN PARTS', 'WRITING SLATE', 'LEAD PENCIL')
    with cam(c, t, dur, (1.0, 1.04)):
        for k in range(4):
            x, y = 510 + (k % 2) * 900, 310 + (k // 2) * 460; rrect(c, x - 420, y - 210, 840, 420, 20, (26, 52, 54), 1, stroke=((90, 120, 118), 4), shadow=True); p = pop(t, T[k])
            if p <= 0: continue
            glow(c, x, y - 30, 330, 'amber', 0.25)
            with at(c, x, y - 40, p):
                if k == 0: rapier(c, -90, 20, 420, -8)
                elif k == 1: cpath(c, [('M', -190, -20), ('L', 90, -20), ('Q', 120, -20, 120, 10), ('L', 120, 40), ('L', -190, 40), ('Z',)], (124, 100, 76)); cpath(c, [('M', -60, -20), ('Q', -110, -110, -40, -120), ('L', -20, -90), ('Q', -50, -80, -20, -20), ('Z',)], (140, 114, 86)); circle(c, 40, 10, 34, (150, 122, 90)); circle(c, 40, 10, 15, (80, 62, 46)); cpath(c, [('M', -40, 40), ('Q', -36, 100, 20, 90)], (140, 114, 86), 1, 12)
                elif k == 2: poly(c, [(-150, -100), (90, -120), (160, -10), (90, 110), (-110, 100), (-170, 0)], (72, 80, 88), stroke=((40, 46, 52), 5)); polyline(c, [(-40, 40), (-30, -40), (0, 10), (30, -42), (42, 38)], 'cream', 1, 6, prog(t, q('with a tiny'), 0.6))
                else:
                    with at(c, 0, 10, 1, -18): rrect(c, -190, -13, 340, 26, 8, (110, 116, 122)); poly(c, [(150, -13), (210, 0), (150, 13)], (70, 74, 78)); rect(c, -190, -13, 150, -5, (160, 166, 172))
            text(c, N[k], x, y + 178, 46, 'sans', 800, 'cream', alpha=clamp(p))


def b68(c, t, dur, ctx):
    q = cuer(ctx, dur); te = q('European goods')
    with cam(c, t, dur, (1.0, 1.04)):
        a = 1 - prog(t, te - 0.2, 0.4)
        if a > 0:
            sea(c, 560, t, a, (40, 100, 108), (14, 56, 66)); beach(c, 860, a); galleon(c, 330, 600, 400, a, t, 1); longhouse(c, 1560, 880, 420, 230, a, lit=0.6, t=t); longhouse(c, 1200, 900, 280, 160, a, lit=0.4, t=t)
            x = lerp(620, 1060, 0.5 + 0.5 * math.sin(t * 0.9)); cpath(c, [('M', x - 150, 730), ('Q', x, 760, x + 150, 730), ('Q', x + 110, 780, x, 780), ('Q', x - 110, 780, x - 150, 730), ('Z',)], (110, 72, 44), a); [person(c, x - 60 + k * 100, 748, 120, (150, 96, 62), a) for k in range(2)]
            pts = arc_pts((420, 420), (1560, 620), 0.28); polyline(c, pts, 'amber', a, 6, 1, dash=[16, 14])
            for k in range(4): x_, y_ = mover(pts, (t * 0.22 + k * 0.25) % 1); circle(c, x_, y_, 40, 'ink', a); [rapier, lambda *z: None][0](c, x_ - 4, y_, 60, -40, a, 1.0) if k % 2 else shards(c, x_, y_ - 6, 0.18, 6, k, a)
        b = fin(t, te - 0.1)
        if b > 0: text(c, 'GOODS', 470, 600, 140, 'black', 400, 'amber', alpha=b); s, al = slam(t, te + 0.7); text(c, '≠', 860, 612, 200 * s, 'sans', 900, 'red', alpha=al); text(c, 'SETTLERS', 1390, 600, 140, 'black', 400, 'cream', alpha=fin(t, te + 1.0))
    cap(c, 'OBJECTS TRAVEL', t, q('European objects') - 0.1, 170, 76, 'cream', 1, te)


def b69(c, t, dur, ctx):
    q = cuer(ctx, dur); tn = q('no smoking'); t5 = q('Then, in 2025')
    with cam(c, t, dur, (1.0, 1.06)):
        on = prog(t, t5 + 0.3, 0.4); col = lerp_col((120, 132, 134), (226, 190, 120), on)
        with at(c, 900, 590, 1.6):
            cpath(c, [('M', -250, -60), ('L', 210, -60), ('L', 210, -24), ('L', -60, -20), ('Q', -100, 0, -130, 50), ('L', -190, 170), ('L', -270, 150), ('Q', -230, 60, -250, -60), ('Z',)], col); cpath(c, [('M', -60, -20), ('Q', -56, 40, -110, 34)], col, 1, 12); cpath(c, [('M', -200, -60), ('Q', -240, -120, -180, -124), ('L', -160, -60), ('Z',)], shade(col, 0.8))
        if on > 0: smoke(c, 1270, 520, t, on, 14, 110, 5, (206, 210, 210), 70)
        s, al = slam(t, tn); al *= 1 - prog(t, t5, 0.4)
        if al > 0: circle(c, 960, 580, 330 * s, 'red', al, 34); line(c, 960 - 233 * s, 580 - 233 * s, 960 + 233 * s, 580 + 233 * s, 'red', al, 34)
    date_box(c, '2020', 250, 180, fin(t, 0.2) * (1 - prog(t, t5, 0.3)), 90); slamtext(c, '2025', t, t5, 230, 180, 'amber')


def b70(c, t, dur, ctx):
    q = cuer(ctx, dur); tp = q('the team found'); th = q("It's called")
    with look(c, kf(t, [(0, 1.0), (tp, 1.0), (dur, 1.25)], ease_io), 960, kf(t, [(0, 540), (tp, 540), (dur, 660)], ease_io)):
        sky(c, (70, 130, 136), (226, 214, 170), 260); soil(c, 220, [(70, (120, 150, 86)), (330, (206, 196, 170)), (500, SOIL)]); r = rng(14)
        for k in range(230):
            z = r.random(4); x, y = z[0] * 2100 - 90, 310 + z[1] * 280
            with at(c, x, y, 0.6 + 0.6 * z[2], z[3] * 360): cpath(c, [('M', -22, 10), ('Q', 0, -30, 22, 10), ('Q', 0, 20, -22, 10), ('Z',)], (240, 234, 220) if k % 3 else (206, 176, 150)); line(c, 0, 10, 0, -12, (170, 160, 140), 1, 2)
        a = fin(t, tp)
        for x in (700, 1230): glow(c, x, 820, 330, 'amber', 0.45 * a); oval(c, x, 850, 230, 36, SOILD, a); flakes(c, x, 860, 380, 130, 110, a, int(x), t)
    tag(c, 'SHELLS AND REFUSE', 960, 420, 56, 'ink', 'cream', fin(t, 0.8) * (1 - prog(t, tp + 1, 0.4)), bga=0.9); cap(c, 'TINY IRON FLAKES', t, tp + 0.2, 160, 70, 'cream', 1, th); cap(c, 'HAMMERSCALE', t, th, 160, 100, 'amber')


def b71(c, t, dur, ctx):
    q = cuer(ctx, dur); tl = q('Hammerscale is'); ph = (t * 1.1) % 1; hit = ph < 0.12; lift = math.sin(clamp((ph - 0.05) / 0.95) * math.pi)
    with cam(c, t, dur, (1.0, 1.08)):
        glow(c, 400, 600, 600, FIRE, 0.4 + 0.1 * math.sin(t * 6)); rect(c, -300, 930, W + 300, H + 300, (30, 24, 22)); flames(c, 180, 560, 930, t, 1, 90); rrect(c, 900, 830, 260, 110, 10, WOODD); anvil(c, 1030, 840, 1.5)
        rrect(c, 760, 592, 470, 34, 10, (255, 130, 40)); glow(c, 1000, 608, 260, FIRE, 0.7); rrect(c, 520, 598, 260, 22, 8, (80, 70, 66))
        with at(c, 1560, 640 - 90 * lift, 1, 38 * lift): line(c, 0, 0, -470, -40, WOOD, 1, 26); rrect(c, -580, -110, 120, 150, 14, (110, 118, 124))
        if hit: glow(c, 1030, 590, 330, 'amber', 0.8)
        for k in range(26):
            z = rng(k + int(t * 1.1) * 40).random(3); u = ph * 0.9; vx = (z[0] - 0.5) * 1100; vy = -500 - 500 * z[1]; x, y = 1030 + vx * u, 590 + vy * u + 1500 * u * u; y = min(y, 925 + z[2] * 40); circle(c, x, y, 7, lerp_col((255, 210, 90), (70, 76, 82), clamp(u * 2.2)))
        flakes(c, 1030, 975, 1300, 40, 90, 1, 5, t)
    cap(c, 'FLAKES BREAK OFF RED-HOT IRON', t, q('little flakes') - 0.2, 160, 58, 'cream', 1, tl); cap(c, 'THE LITTER OF A WORKING FORGE', t, tl, 160, 62, 'amber')


def b72(c, t, dur, ctx):
    q = cuer(ctx, dur); tm = q('it matched'); th = q('Horton argues'); te = q('so English')
    if t < th:
        with cam(c, t, th, (1.0, 1.03), ((0, 60), (0, 60))):
            p = prog(t, 0.2, tm + 0.6, ease_io); an = -math.pi * 0.9 + p * math.pi * 6.55; circle(c, 960, 560, 360, 'ink', 0.8); circle(c, 960, 560, 360, 'amber', 1, 8)
            for k in range(48): z = k * math.pi / 24; L = 40 if k % 4 == 0 else 20; line(c, 960 + math.cos(z) * 350, 560 + math.sin(z) * 350, 960 + math.cos(z) * (350 - L), 560 + math.sin(z) * (350 - L), 'cream', 0.8, 5)
            line(c, 960, 560, 960 + math.cos(an) * 270, 560 + math.sin(an) * 270, 'red', 1, 12); circle(c, 960, 560, 22, 'red'); text(c, 'C-14', 960, 720, 80, 'black', 400, 'muted');
        slamtext(c, 'LATE 1500s', t, tm, 150, 120, 'amber'); return
    with cam(c, t - th, dur - th, (1.0, 1.1)):
        sky(c, (18, 48, 62), (190, 130, 84), 640); woods(c, 640, t); rect(c, -300, 740, W + 300, H + 300, (72, 78, 52)); [longhouse(c, x, 830 + (k % 2) * 30, 330, 190, 1, lit=0.6, t=t) for k, x in enumerate((250, 610, 1370, 1720))]; glow(c, 990, 820, 420, 'amber', 0.6); anvil(c, 990, 900, 0.9, 1, (240, 190, 90)); a = fin(t, te); folk(c, 830, 920, 330, a, 0, arm=0.2); [fig(c, x, 940, 280, (150, 96, 62), 1, cloak=(96, 60, 40)) for x in (480, 1250, 1520)]
    cap(c, "HORTON: CROATOANS DIDN'T FORGE IRON", t, th + 0.2, 160, 54, 'cream', 1, te); cap(c, 'SO ENGLISH PEOPLE DID?', t, te, 160, 74, 'amber')


def b73(c, t, dur, ctx):
    q = cuer(ctx, dur); td = q('Dawson says'); tx = q('was really')
    with cam(c, t, dur, (1.0, 1.05)):
        a = 1 - prog(t, td - 0.1, 0.3)
        if a > 0: glow(c, 960, 540, 700, 'amber', 0.3 * a); stamp(c, 'SMOKING GUN', 960, 560, t, q('smoking') - 0.2, 190, 'amber', -6, a); smoke(c, 1500, 480, t, a, 12, 90, 5, (190, 196, 196), 70)
        b = fin(t, td)
        if b > 0: text(c, 'THE', 960, 330, 80, 'black', 400, 'cream', alpha=b); text(c, 'LOST', 960, 560, 230, 'black', 400, 'cream', alpha=b); text(c, 'COLONY', 960, 740, 150, 'black', 400, 'cream', alpha=b); line(c, 620, 500, 1300, 470, 'red', 1, 26, prog(t, tx, 0.5))
    cap(c, '"A MARKETING CAMPAIGN" FROM 1937', t, q('a marketing') - 0.2, 930, 60, 'amber')


def b74(c, t, dur, ctx):
    q = cuer(ctx, dur); tb = q('But other')
    with cam(c, t, dur, (1.0, 1.06)):
        d = 1 - 0.7 * prog(t, tb, 0.6); circle(c, 960, 560, 260, (30, 90, 104), d); c.save(); pa = skia.Path(); pa.addCircle(960, 560, 258); c.clipPath(pa, True); [oval(c, 960 + ((k * 260 + t * 90) % 900) - 450, 430 + (k * 131) % 270, 110, 70, (70, 140, 110), d) for k in range(5)]; c.restore(); circle(c, 960, 560, 260, 'cream', d, 5)
        for k, (x, y, r, l) in enumerate(((380, 300, -8, ['SOLVED!']), (1540, 320, 7, ['MYSTERY', 'SOLVED']), (420, 790, 5, ['FOUND!']), (1500, 800, -6, ['AT LAST']))): s, al = slam(t, 0.2 + k * 0.4); news(c, x, y, 560, l, al * d, r, s * 0.95)
        for k in range(5):
            p = pop(t, tb + 0.2 + k * 0.18); x = 360 + k * 300; y = 560 + (k % 2) * 120
            if p > 0: person(c, x, 1000, 260, (190, 200, 200)); cloud(c, x + 30, y, 0.75 * p, 1, (214, 220, 220)); text(c, '?', x + 30, y + 44, 120 * p, 'black', 400, INK, shadow=False)
    cap(c, 'NOT EVERYONE WAS CONVINCED', t, tb + 0.3, 150, 62, 'amber')


def b75(c, t, dur, ctx):
    q = cuer(ctx, dur); tl = q('Another')
    with cam(c, t, dur, (1.0, 1.04)):
        clipboard(c, 960, 570, 860, 860); text(c, 'STILL MISSING', 960, 320, 76, 'black', 400, INK, shadow=False)
        for k, (s, w_, ph) in enumerate((('HEARTH', 'Charles Ewen', 'a hearth'), ('CHARCOAL', 'Whitney Leeson', 'charcoal'), ('SLAG', 'Whitney Leeson', 'slag'))):
            a = fin(t, q(ph) - 0.3); y = 480 + k * 170; bl = 0.55 + 0.45 * math.sin(t * 5); rrect(c, 640, y - 50, 90, 90, 12, None, a, stroke=(INK, 7)); rrect(c, 640, y - 50, 90, 90, 12, 'red', a * 0.22 * bl); text(c, s, 780, y + 14, 80, 'black', 400, INK, align='left', alpha=a, shadow=False); text(c, w_, 784, y + 58, 34, 'sans', 700, (110, 100, 80), align='left', alpha=a, shadow=False)


def b76(c, t, dur, ctx):
    q = cuer(ctx, dur); ts = q('or from other'); tp = q('And at the time')
    with cam(c, t, dur, (1.0, 1.05)):
        a = 1 - prog(t, tp - 0.1, 0.4)
        if a > 0:
            sky(c, (50, 110, 120), (230, 200, 150), 430, a); sea(c, 420, t, a, (40, 100, 108), (14, 56, 66)); beach(c, 720, a); [longhouse(c, x, 860, 330, 190, a, lit=0.6, t=t) for x in (780, 1160)]; galleon(c, 1500, 480, 380, a * fin(t, ts - 0.2), t, -1); maparrow(c, (1420, 560), (1180, 700), prog(t, ts, 0.9), 'amber', a, 12, -0.3)
            b = fin(t, 0.3); rrect(c, 120, 560, 420, 300, 20, 'ink', 0.8 * a * b); line(c, 200, 780, 420, 640, WOOD, a * b, 20); poly(c, [(390, 600), (480, 640), (450, 720), (380, 670)], (110, 118, 124), a * b); maparrow(c, (540, 720), (680, 760), prog(t, 0.8, 0.8), 'amber', a, 12, 0.2); text(c, 'REWORKED TOOLS?', 330, 920, 44, 'sans', 800, 'cream', alpha=a * b); text(c, 'PASSING SHIPS?', 1500, 640, 44, 'sans', 800, 'cream', alpha=a * fin(t, ts))
        b = fin(t, tp)
        if b > 0: rrect(c, 620, 190, 680, 780, 10, 'cream', b, shadow=True); text(c, 'PEER REVIEW', 960, 330, 78, 'black', 400, INK, alpha=b, shadow=False); [rect(c, 700, 400 + k * 44, 1220 - (k % 3) * 90, 414 + k * 44, INK, 0.25 * b) for k in range(7)]; rrect(c, 700, 780, 110, 110, 12, None, b, stroke=('red', 9)); text(c, 'NOT YET', 850, 862, 80, 'black', 400, 'red', align='left', alpha=fin(t, q('had not been') - 0.2), shadow=False)


def b77(c, t, dur, ctx):
    q = cuer(ctx, dur); tm = q('the most likely')
    G = ncmap(c, -75.7, 35.52, kf(t, [(0, 560), (dur, 620)], smooth), 1, t, croa=1, roan=0.8); w_ = 12 + 18 * prog(t, tm, 0.8); glow(c, *G(-75.35, 35.55), 330, 'amber', 0.4 * prog(t, tm, 0.8)); maparrow(c, G(-75.58, 35.8), G(-75.52, 35.32), prog(t, 0.3, 1.0), 'amber', 1, w_, -0.35, head=40 + w_)
    name_card(c, 480, 190, 'KATHLEEN DUVAL', fin(t, 0.4), 'historian', size=52); tag(c, 'ROANOKE', *G(-75.95, 35.95), 50, 'cream', 'ink', 1); tag(c, 'CROATOAN', *G(-75.72, 35.0), 60, 'amber', 'ink', 1); cap(c, 'THE MOST LIKELY THEORY', t, tm, 1010, 64, 'amber')


# ===================== 7. What really happened =====================
def b78(c, t, dur, ctx):
    q = cuer(ctx, dur); te = q("Here's what")
    with cam(c, t, dur, (1.0, 1.08)):
        rrect(c, 160, 130, 1600, 840, 20, (120, 84, 52), 1, shadow=True); rrect(c, 190, 160, 1540, 780, 10, (170, 128, 84)); pos = [(420, 360), (960, 320), (1500, 370), (640, 720), (1290, 730)]
        for i in range(5): j = (i + 2) % 5; line(c, *pos[i], *pos[j], 'red', 0.9, 5, prog(t, te + i * 0.15, 0.5))
        for k, (x, y) in enumerate(pos):
            p = pop(t, 0.15 + k * 0.25)
            if p <= 0: continue
            with at(c, x, y, p, (-5, 3, 4, -3, 5)[k]):
                rrect(c, -160, -140, 320, 280, 6, 'cream', 1, shadow=True)
                if k == 0: thepost(c, 0, 116, 226, 70, glow_=0.2, t=t)
                elif k == 1: oldmap(c, 0, 0, 270, 200, 1, 1, t, patches=1, detail=0)
                elif k == 2: dare_stone(c, 0, 0, 0.55)
                elif k == 3: crosscut(c, 0, 0, 0.21, 1, 1)
                else: flakes(c, 0, 70, 230, 120, 50, t=t)
                circle(c, 0, -136, 15, 'red'); circle(c, -4, -140, 5, 'white', 0.7)


def b79(c, t, dur, ctx):
    q = cuer(ctx, dur); T = [q('White found'), q("The houses weren't"), q("they'd been"), q('and chests')]; tp = q('Everything')
    with cam(c, t, dur, (1.0, 1.04)):
        for k, s in enumerate(('NO CROSS CARVED', 'NOT DESTROYED', 'HOUSES TAKEN DOWN', 'CHESTS BURIED')):
            a = fin(t, T[k]); y = 260 + k * 145; rrect(c, 330 + (1 - a) * 60, y - 60, 1260, 118, 20, 'panel', a, shadow=True); check(c, 420 + (1 - a) * 60, y, 74, 'amber', a, prog(t, T[k] + 0.1, 0.4)); text(c, s, 520 + (1 - a) * 60, y + 26, 74, 'black', 400, 'cream', align='left', alpha=a)
    slamtext(c, 'THEY LEFT ON PURPOSE', t, tp, 950, 110, 'amber')


def b80(c, t, dur, ctx):
    q = cuer(ctx, dur); tc = q('Croatoan, carved'); tm = q('And fifty')
    G = ncmap(c, -76.05, 35.72, kf(t, [(0, 560), (dur, 600)], smooth), 1, t, croa=fin(t, tc), roan=1, dim=0.15); maparrow(c, G(-75.6, 35.78), G(-75.55, 35.32), prog(t, tc, 1.0), 'amber', 1, 17, -0.35); maparrow(c, G(-75.75, 35.94), G(-76.62, 35.98), prog(t, tm, 1.0), 'red', 1, 17, 0.22)
    a = fin(t, tc); x, y = G(-75.78, 35.0); tag(c, 'CROATOAN', x, y, 60, 'amber', 'ink', a); tag(c, 'CRO', x + 330, y, 60, 'amber', 'ink', fin(t, q('once in part') - 0.2)); tag(c, '50 MILES INTO THE MAINLAND', *G(-76.3, 36.33), 52, 'red', 'ink', fin(t, tm)); cap(c, 'THEY TOLD HIM WHERE', t, 0.2, 1015, 60, 'cream', 1, tm)


def b81(c, t, dur, ctx):
    q = cuer(ctx, dur); tj = q('joining'); tm = q('most likely'); ti = q('Some may')
    G = ncmap(c, -75.95, 35.62, kf(t, [(0, 620), (dur, 660)], smooth), 1, t, croa=fin(t, tm - 0.3), roan=0.8, dim=0.2); R = G(*P_ROAN); K = G(-75.68, 35.2); X = G(-76.68, 36.0)
    for (x, y), a in ((K, fin(t, tj)), (X, fin(t, tj + 0.3))): [longhouse(c, x + (j - 1) * 120, y + (j % 2) * 26 + 20, 130, 80, a, lit=0.9, t=t) for j in range(3)]
    for k in range(117):
        inland = k % 7 == 0; z = rng(k).random(4); t0 = (ti - 0.8 if inland else tj - 0.6) + z[0] * 1.6; p = prog(t, t0, 2.2, ease_io); s = (R[0] - 70 + z[1] * 150, R[1] - 60 + z[2] * 160); e = ((X if inland else K)[0] - 170 + z[1] * 340, (X if inland else K)[1] - 20 + z[2] * 110); mid = G(-76.1, 36.02) if inland else G(-75.45, 35.55); m = bez(s, (mid[0] + (z[3] - 0.5) * 50, mid[1]), e, 12); x, y = mover(m, p); person(c, x, y, 44, lerp_col(PAL['cream'], (255, 200, 110), p), 1 - 0.35 * p, walk=t + k if 0 < p < 1 else None)
    cap(c, 'THEY JOINED NATIVE COMMUNITIES', t, tj, 130, 62, 'amber'); cap(c, 'MOST LIKELY THE CROATOAN', t, tm, 1015, 58, 'cream')


def b82(c, t, dur, ctx):
    q = cuer(ctx, dur); th = q('Not on Hatteras'); tx = q('Not at Site'); te = q('Even the original'); tu = q('Some archaeologists')
    G = ncmap(c, -76.0, 35.65, kf(t, [(0, 560), (dur, 600)], smooth), 1, t, dim=0.45)
    for k, (p, s, t0) in enumerate(((P_CROA, 'HATTERAS', th), (P_X, 'SITE X', tx), (P_ROAN, 'ROANOKE', te))):
        x, y = G(*p); a = fin(t, t0); circle(c, x, y, 40, 'ink', 0.7 * a); circle(c, x, y, 40, (170, 180, 180), a, 6); text(c, '?', x, y + 24, 66, 'black', 400, 'cream', alpha=a); tag(c, s, x, y + 110 if k != 1 else y - 70, 48, 'cream', 'ink', a)
    for k, s in enumerate(('NO GRAVES', 'NO HOUSES', 'NO BONES')): tag(c, s, 330 + k * 0, 640 + k * 90, 56, 'red', 'ink', fin(t, q(('their graves', 'their houses', 'their bones')[k])))
    u = prog(t, tu, 1.6, ease_io)
    if u > 0: x, y = G(*P_ROAN); c.save(); pa = skia.Path(); pa.addCircle(1500, 300, 220); circle(c, 1500, 300, 232, 'cream', u); c.clipPath(pa, True); rect(c, 1200, 0, 1800, 600, (150, 190, 180), u); beach(c, 380, u); cottage(c, 1500, 400, 180, 150, u, p=0.9); yy = lerp(540, 250, u); rect(c, 1200, yy, 1800, 600, (24, 92, 108), 0.8); [cpath(c, [('M', 1260 + j * 90 + 10 * math.sin(t * 2), yy + 16), ('Q', 1280 + j * 90, yy + 4, 1300 + j * 90, yy + 16)], 'cream', 0.6, 4) for j in range(6)]; c.restore(); line(c, 1390, 505, x + 30, y - 40, 'cream', u, 4)
    cap(c, 'NOW UNDERWATER?', t, tu, 1010, 62, 'amber')


def b83(c, t, dur, ctx):
    q = cuer(ctx, dur); tn = q('But it is')
    with cam(c, t, dur, (1.0, 1.05)):
        news(c, 960, 480, 1000, ['MYSTERY', 'SOLVED'], 1, -2, 1.35); line(c, 660, 552, 1260, 508, 'red', 1, 34, prog(t, q("it hasn't") - 0.1, 0.5))
        p = prog(t, tn + 0.2, 0.9); text(c, 'Narrowing down', 960, 900, 170, 'hand', 700, 'amber', alpha=1, reveal=p)


def b84(c, t, dur, ctx):
    q = cuer(ctx, dur); th = q('The historian'); tt = q("They didn't")
    with cam(c, t, dur, (1.0, 1.05)):
        g = prog(t, 0.2, 1.5); sky(c, (16, 48, 60), (224, 158, 96), 640); woods(c, 620, t, 1, cols=((26, 70, 64), (20, 58, 54), (16, 48, 46)), h=260); rect(c, -300, 740, W + 300, H + 300, (74, 96, 62)); [longhouse(c, 150 + k * 270, 800 + (k % 2) * 40, 250, 150, 1, lit=prog(t, 0.4 + k * 0.25, 0.6), t=t) for k in range(7)]
        for k in range(9): fig(c, 120 + k * 210, 900 + (k % 2) * 20, 230, (150 + (k % 3) * 12, 98, 64), 1, cloak=(96, 60, 40) if k % 2 else None, kind='hat' if k == 4 else None)
        line(c, 160, 990, lerp(160, 1760, prog(t, th, max(1.0, tt - th + 0.4), ease_io)), 990, 'amber', 1, 12); text(c, '1590', 160, 960, 46, 'black', 400, 'cream'); text(c, 'TODAY', 1760, 960, 46, 'black', 400, 'amber', alpha=fin(t, tt))
    cap(c, 'NEVER TRULY LOST?', t, 0.3, 150, 76, 'cream', 1, th); name_card(c, 960, 150, 'MALINDA MAYNOR LOWERY', fin(t, th) * (1 - prog(t, tt, 0.3)), 'historian', size=52); slamtext(c, 'THEY NEVER DISAPPEARED', t, tt, 210, 100, 'amber')


def b85(c, t, dur, ctx):
    q = cuer(ctx, dur); ts = q("We're still")
    with look(c, kf(t, [(0, 1.35), (dur, 1.0)], smooth), 960, kf(t, [(0, 440), (dur, 540)], smooth)):
        dusk_clearing(c, t); palisade(c, -300, 700, 940, 420, 1, (54, 48, 42)); palisade(c, 1230, 2300, 940, 420, 1, (54, 48, 42), 5); thepost(c, 960, 960, 860, 220, 1, 1, t, glow_=0.8); grass(c, -100, W + 100, 980, t, 160, 80, 1, (40, 72, 56))
    cap(c, "WE'RE STILL LEARNING TO READ IT", t, ts, 1010, 58, 'amber')


def b86(c, t, dur, ctx):
    with cam(c, t, dur, (1.0, 1.05)):
        eureka_logo(c, 960, 480, 1.25, fin(t, 0.1), t)
        for k in range(7):
            x = (k * 330 - t * 60) % 2310 - 160; y = 860 + 14 * math.sin(t + k); circle(c, x, y, 82, 'panel2', 0.8); circle(c, x, y, 82, 'amber', 0.7, 4)
            with at(c, x, y, 1): (lambda: compass_rose(c, 0, 0, 56), lambda: roll(c, 0, 0, 100, 18), lambda: gear(c, 0, 0, 48, angle=t), lambda: magnifier(c, -10, -10, 34), lambda: dare_stone(c, 0, 0, 0.24), lambda: galleon(c, 0, 34, 90, 1, t), lambda: qmark(c, 0, 0, 100))[k]()


def outro(c, t, dur):
    end_outro(c, t, dur, lambda c_, x, y, k, tt, a: roll(c_, x, y, 170, 20, a, 0.1 * math.sin(tt * 0.3 + k)))


def thumbnail(c):
    TW, TH = 1280, 720
    p = skia.Paint(); p.setShader(skia.GradientShader.MakeLinear([(0, 0), (0, 560)], [C((6, 30, 42)), C((32, 92, 92))])); c.drawRect(skia.Rect(0, 0, TW, TH), p)
    with at(c, 0, 0, 0.72): woods(c, 720, 0, 1, cols=((14, 56, 58), (9, 40, 44), (5, 26, 30)), h=420, seed=8)
    glow(c, 960, 380, 520, 'amber', 0.5); vgrad(c, 0, 600, TW, TH, (20, 50, 44), (6, 20, 20))
    thepost(c, 980, 700, 720, 300, 1, 0, 0.6)
    f = font('black', 62, 400)
    for k, ch in enumerate('CROATOAN'):
        c.drawString(ch, 980 - tw(ch, f) / 2, 100 + k * 66, f, P((120, 10, 6)))
    for k in range(6): u = k / 5; footprint(c, 760 - u * 330 + (k % 2) * 16, 660 - u * 50, -math.pi + 0.2, 'boot', 2.0 - u * 1.0, (210, 190, 130), 0.9 - 0.6 * u)
    thumb_text(c, (('ONE', 'white'), ('WORD', 'amber'), ('LEFT', 'white')), 48, 190, 178, 172, 18)


VIS = {i: globals()[f'b{i}'] for i in range(87)}
