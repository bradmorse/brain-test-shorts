"""Video 8: Ancient Inventions That Were Centuries Ahead of Their Time (The Eureka Archive)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *

DEFAULT_STYLE = 'teal'
MOOD = 'wonder'
STYLE = {i: 'dark' for i in (1, 2, 10, 14, 25, 29, 41, 43, 44, 47, 55, 59, 60, 61, 62, 69, 71, 73)}
STYLE.update({i: 'night' for i in (3, 19, 20, 21, 74, 78)})
for _i in (5, 20, 30, 40, 51, 62, 70): STYLE[('card', _i)] = 'night'
BRZ = (196, 140, 66); BRZD = (128, 86, 40); PATINA = (74, 138, 116); PATD = (44, 92, 80); STEEL = (150, 160, 168); STEELD = (84, 92, 100)
JADE = (108, 160, 112); RUBY = (206, 34, 42); CLAY = (190, 128, 84); CLAYD = (140, 88, 56); COPPER = (208, 124, 68); IRON = (120, 122, 126); ASPH = (30, 28, 30)
SKIN = (96, 62, 44)


# ---------------- props ----------------
def cog(c, x, y, r, n=40, ang=0.0, col=BRZ, a=1.0, spokes=4, lit=0.0, hole=True, tooth=None):
    """Bronze gear with n triangular teeth."""
    if a <= 0.003: return
    if lit: glow(c, x, y, r * 1.6, 'amber', 0.6 * lit * a)
    d = tooth or min(r * 0.1, 2 * math.pi * r / n * 0.9); pts = []
    for k in range(n):
        a0 = ang + k * 2 * math.pi / n; a1 = a0 + math.pi / n; pts += [(x + math.cos(a0) * r, y + math.sin(a0) * r), (x + math.cos(a1) * (r - d), y + math.sin(a1) * (r - d))]
    cc = lerp_col(col if not isinstance(col, str) else PAL[col], PAL['amber'], lit); poly(c, pts, cc, a); circle(c, x, y, r * 0.8, shade(cc, 0.8), a, r * 0.03)
    if hole and r > 40:
        for k in range(spokes):
            a0 = ang + (k + 0.16) * 2 * math.pi / spokes; a1 = ang + (k + 0.84) * 2 * math.pi / spokes; m = [(x + math.cos(lerp(a0, a1, j / 8)) * r * 0.7, y + math.sin(lerp(a0, a1, j / 8)) * r * 0.7) for j in range(9)] + [(x + math.cos(lerp(a1, a0, j / 8)) * r * 0.26, y + math.sin(lerp(a1, a0, j / 8)) * r * 0.26) for j in range(9)]
            poly(c, m, (18, 34, 36), a * 0.92)
    circle(c, x, y, r * 0.1, (18, 34, 36), a)


GTRAIN = ((960, 560, 250, 60, 1), (1300, 430, 114, 27, -1), (640, 700, 128, 30, -1), (1180, 830, 104, 24, -1), (700, 350, 118, 28, -1), (1440, 640, 130, 31, 1), (460, 520, 136, 32, 1), (1030, 220, 104, 24, -1), (1610, 420, 114, 27, -1), (320, 760, 118, 28, -1))


def gears_train(c, t, n=10, a=1.0, lit=0.0, col=BRZ, sp=0.5, x0=0, y0=0, s=1.0):
    with at(c, 960 + x0, 560 + y0, s):
        c.translate(-960, -560)
        for k, (x, y, r, tn, d) in enumerate(GTRAIN):
            q = clamp(n - k)
            if q > 0: cog(c, x, y, r * (0.4 + 0.6 * ease_out(q)), tn, d * t * sp * 250 / r, shade(col, 0.8 + 0.1 * (k % 4)), a * q, 4 if k % 2 else 5, lit)


def lump(c, x, y, s=1.0, a=1.0, crack_=0.0, gl=0.0, seed=3, t=0):
    """Corroded bronze lump with an optional glowing crack / gear edge."""
    r = rng(seed); pts = [(math.cos(k * math.pi / 11) * (150 + 34 * r.random()), math.sin(k * math.pi / 11) * (112 + 30 * r.random())) for k in range(22)]
    with at(c, x, y, s):
        if gl: glow(c, 20, 0, 260, 'amber', gl * a)
        poly(c, [(px + 8, py + 16) for px, py in pts], 'black', 0.35 * a); poly(c, pts, PATINA, a)
        for k in range(46): z = r.random(3); an = z[0] * 6.28; q = z[1] ** 0.6; circle(c, math.cos(an) * 128 * q, math.sin(an) * 92 * q, 4 + 15 * z[2], (PATD, shade(PATINA, 1.2), (120, 96, 60))[k % 3], a * 0.55)
        if crack_ > 0:
            c.save(); pa = skia.Path(); pa.addOval(skia.Rect(-30, -70 * crack_, 90, 70 * crack_)); c.clipPath(pa, True); rect(c, -60, -90, 120, 90, (40, 24, 10), a); cog(c, 40, 20, 76, 26, t * 0.3, 'amber', a, lit=0.6); c.restore()


def diver(c, x, y, s=1.0, a=1.0, t=0, arm=0.5, face=1):
    """Diver in an old brass helmet suit."""
    with at(c, x, y + math.sin(t * 1.3) * 8, s):
        c.scale(face, 1); suit = (150, 134, 104)
        for g, d in ((-1, 14), (1, -10)): line(c, g * 24, 60, g * 34 + d, 190 + 10 * math.sin(t * 2 + g), suit, a, 44); rrect(c, g * 34 + d - 34, 188 + 10 * math.sin(t * 2 + g), 74, 34, 12, (70, 60, 54), a)
        rrect(c, -56, -70, 112, 170, 34, suit, a); rrect(c, -44, 40, 88, 22, 6, (90, 70, 50), a)
        ex, ey = 40 + math.cos(arm) * 130, -40 + math.sin(arm) * 130; line(c, 36, -40, ex, ey, suit, a, 38); circle(c, ex, ey, 22, (90, 70, 50), a); line(c, -36, -40, -90, 40, suit, a, 36)
        rrect(c, -58, -92, 116, 40, 16, GOLDC, a); circle(c, 0, -140, 66, GOLDC, a); circle(c, 0, -140, 66, shade(GOLDC, 0.7), a, 5); circle(c, 18, -140, 36, (30, 70, 80), a); circle(c, 18, -140, 36, shade(GOLDC, 0.6), a, 9); line(c, 6, -158, 22, -166, 'cream', a * 0.6, 5)
        cpath(c, [('M', -46, -190), ('C', -120, -340, 40, -420, -40, -700)], (60, 54, 50), a, 12)
    return (x + face * s * ex, y + math.sin(t * 1.3) * 8 + s * ey)


def under(c, t, a=1.0, floor=880, light=1.0):
    vgrad(c, -300, -300, W + 300, H + 300, (30, 110, 124), (4, 30, 42), a)
    for k in range(6): x = 180 + k * 330 + math.sin(t * 0.3 + k) * 40; poly(c, [(x, -100), (x + 90, -100), (x + 260, 1000), (x - 60, 1000)], (170, 230, 220), 0.06 * light * a)
    pts = [(x, floor + math.sin(x * 0.006) * 22 + math.sin(x * 0.02) * 6) for x in range(-300, W + 340, 40)]; poly(c, pts + [(W + 300, H + 300), (-300, H + 300)], (84, 98, 86), a)
    for k in range(6): x = 100 + k * 370; [cpath(c, [('M', x + j * 16, floor + 30), ('Q', x + j * 16 + 20 * math.sin(t + j), floor - 60, x + j * 16 + 26 * math.sin(t * 1.2 + j + k), floor - 120 - j * 14)], (40, 110, 86), a, 9) for j in range(3)]


def mbox(c, x, y, s=1.0, a=1.0, t=0, crank=0.0, dials=1.0, broken=0.0):
    """Wooden mechanism box with a bronze front dial, small dials and a side crank."""
    with at(c, x, y, s):
        rrect(c, 246, -40, 70, 26, 8, BRZD, a); an = crank; line(c, 312, -27, 312 + 0, -27 + math.sin(an) * 90, BRZ, a, 18); circle(c, 312, -27 + math.sin(an) * 90, 20, WOOD, a)
        rrect(c, -250, -330, 500, 660, 16, WOODD, a, shadow=True); rrect(c, -226, -306, 452, 612, 8, WOOD, a); rrect(c, -210, -290, 420, 580, 6, shade(BRZ, 0.9), a)
        if dials > 0:
            circle(c, 0, -90, 176, shade(BRZ, 1.15), a); circle(c, 0, -90, 176, BRZD, a, 6); circle(c, 0, -90, 132, BRZD, a, 4)
            for k in range(36): z = k * math.pi / 18; line(c, math.cos(z) * 170, -90 + math.sin(z) * 170, math.cos(z) * (140 if k % 3 == 0 else 154), -90 + math.sin(z) * (140 if k % 3 == 0 else 154), BRZD, a, 4)
            for sp, L, col in ((0.5, 150, 'red'), (1.7, 120, 'cream'), (0.9, 100, INK)): z = -math.pi / 2 + crank * sp; line(c, 0, -90, math.cos(z) * L, -90 + math.sin(z) * L, col, a, 8)
            mz = crank * 1.7; circle(c, math.cos(mz - 1.57) * 120, -90 + math.sin(mz - 1.57) * 120, 17, 'cream', a); c.drawArc(skia.Rect(math.cos(mz - 1.57) * 120 - 17, -107 + math.sin(mz - 1.57) * 120, math.cos(mz - 1.57) * 120 + 17, -73 + math.sin(mz - 1.57) * 120), math.degrees(mz * 3), 180, True, P(INK, a))
            circle(c, 0, -90, 14, GOLDC, a)
            for g in (-1, 1): circle(c, g * 105, 190, 74, shade(BRZ, 1.15), a); circle(c, g * 105, 190, 74, BRZD, a, 5); [circle(c, g * 105, 190, 60 - j * 14, BRZD, a, 2) for j in range(3)]; z = crank * (0.4 if g < 0 else 0.25) - 1.0; line(c, g * 105, 190, g * 105 + math.cos(z) * 60, 190 + math.sin(z) * 60, 'red', a, 6)


def dromon(c, x, y, w=560, a=1.0, t=0, dir=1, fire=0.0, col=WOOD, siphon=True):
    """Byzantine oared galley with a bronze siphon at the bow."""
    b = math.sin(t * 1.8 + x * 0.01) * 5
    with at(c, x, y + b, w / 560, math.sin(t * 1.3) * 1.0):
        c.scale(dir, 1); line(c, -30, -40, -30, -330, WOODD, a, 9); poly(c, [(-190, -210), (130, -340), (30, -90)], (226, 206, 170), a); line(c, -200, -200, 140, -350, WOODD, a, 8)
        for k in range(9): xx = -190 + k * 44; z = math.sin(t * 2.4 + k * 0.1) * 0.35; line(c, xx, 0, xx - 30 + math.sin(z) * 60, 66 + math.cos(z) * 14, (170, 130, 84), a, 5)
        cpath(c, [('M', -290, -110), ('Q', -262, -40, -210, -34), ('L', 210, -34), ('L', 300, -56), ('L', 262, 14), ('Q', 230, 40, 160, 42), ('L', -180, 42), ('Q', -270, 20, -290, -110), ('Z',)], col, a); line(c, -240, -16, 256, -20, 'red', a, 7); [circle(c, -180 + k * 40, 2, 9, GOLDC, a) for k in range(10)]
        for k in range(5): person(c, -170 + k * 60, -34, 70, SIL, a)
        if siphon: rrect(c, 180, -92, 70, 60, 8, BRZD, a); poly(c, [(236, -84), (330, -98), (338, -84), (330, -66), (236, -60)], BRZ, a); fig(c, 176, -34, 96, SIL, a, arm=-0.2)
        if fire > 0:
            for k in range(26):
                u = (t * 1.6 + k / 26) % 1 * fire; xx = 336 + u * 470; yy = -82 - math.sin(u * math.pi) * 60 + u * 100; circle(c, xx + math.sin(k) * 8, yy + math.sin(t * 9 + k) * 8 * u, 13 + 44 * u, (FIRE, PAL['amber'], (255, 230, 160))[k % 3], a * (0.9 - 0.5 * u))
            glow(c, 560, -60, 330, FIRE, 0.4 * a * fire)


def warship(c, x, y, w=460, a=1.0, t=0, dir=1, fire=0.0, col=(74, 58, 52), sailc=(196, 176, 140)): ship(c, x, y, w, a, t, col=col, sail=1.0 - 0.5 * fire, sail_col=sailc, dir=dir, fire=fire, stripe='cream')


def nightsea(c, t, a=1.0, hz=560, city=True, glow_=0.0):
    sky(c, (6, 16, 32), (40, 60, 84), hz, a); stars(c, t, a, 80, 380)
    if glow_: glow(c, 960, hz, 1000, FIRE, 0.4 * glow_ * a)
    if city:
        r = rng(4)
        for k in range(16): x = 40 + k * 120; h = 40 + r.random() * 70; rect(c, x, hz - h, x + 100, hz + 4, (16, 30, 44), a); oval(c, x + 50, hz - h, 34, 30, (16, 30, 44), a) if k % 3 == 0 else None
        rect(c, -300, hz - 34, W + 300, hz + 6, (22, 38, 52), a); [rect(c, 60 + k * 190, hz - 70, 110 + k * 190, hz, (22, 38, 52), a) for k in range(10)]
    sea(c, hz, t, a, (18, 48, 66), (4, 18, 30), sparkle=(960, (255, 170, 90)) if glow_ > .3 else None)


def aeolipile(c, x, y, s=1.0, a=1.0, t=0, spin=4.0, steam=1.0, labels=False):
    """Hero's steam ball; (x, y) = bottom of the fire."""
    with at(c, x, y, s):
        flames(c, -110, 110, 0, t, a, 60); [line(c, g * 150, 0, g * 120, -130, IRON, a, 14) for g in (-1, 1)]
        cpath(c, [('M', -170, -250), ('L', 170, -250), ('Q', 160, -120, 90, -110), ('L', -90, -110), ('Q', -160, -120, -170, -250), ('Z',)], BRZ, a); rrect(c, -186, -276, 372, 34, 10, shade(BRZ, 1.2), a)
        [polyline(c, [(g * 130, -276), (g * 130, -450), (g * 96, -450)], BRZD, a, 20) for g in (-1, 1)]
        ph = t * spin; circle(c, 0, -450, 96, shade(BRZ, 1.1), a); circle(c, 0, -450, 96, BRZD, a, 6); oval(c, 0, -450, 96 * abs(math.cos(ph)), 96, BRZD, a, 4); oval(c, 0, -450, 96 * abs(math.cos(ph + 1.05)), 96, BRZD, a, 3); circle(c, -30, -484, 20, 'cream', 0.35 * a)
        for g in (1, -1):
            z = ph if g > 0 else ph + math.pi; ux, uy = math.cos(z), math.sin(z); bx, by = ux * 96, -450 + uy * 96; ex, ey = ux * 140, -450 + uy * 140; nx, ny = ex - uy * 40, ey + ux * 40
            polyline(c, [(bx, by), (ex, ey), (nx, ny)], BRZD, a, 16)
            if steam: [circle(c, nx - uy * (20 + j * 26), ny + ux * (20 + j * 26), 11 + j * 6, 'cream', a * steam * (0.55 - j * 0.08)) for j in range(6)]


def blade(c, x, y, L=900, a=1.0, ang=-8, t=0, pattern=1.0, gleam=True, col=STEEL, hilt=True):
    """Curved Damascus blade with watered bands."""
    with at(c, x, y, L / 900, ang):
        d = [('M', -330, -34), ('Q', 160, -74, 560, 70), ('Q', 170, 20, -330, 34), ('Z',)]; pa = cpath(c, d, col, a)
        if pattern > 0:
            c.save(); c.clipPath(pa, True)
            for k in range(20): cpath(c, [('M', -340, -80 + k * 12)] + [('Q', -340 + j * 60 + 30, -80 + k * 12 + (14 if j % 2 else -14) + j * j * 0.45 + math.sin(k + j) * 5, -340 + (j + 1) * 60, -80 + k * 12 + (j + 1) ** 2 * 0.45) for j in range(15)], STEELD if k % 2 else (206, 214, 220), a * pattern * 0.75, 4)
            if gleam: gx = -340 + ((t * 0.35) % 1.4) * 900; poly(c, [(gx, -120), (gx + 60, -120), (gx, 160), (gx - 60, 160)], 'white', 0.35 * a)
            c.restore()
        cpath(c, d, STEELD, a, 4)
        if hilt: rrect(c, -350, -74, 28, 148, 10, GOLDC, a); rrect(c, -500, -24, 156, 48, 20, (60, 36, 26), a); circle(c, -506, 0, 32, GOLDC, a); [line(c, -480 + k * 30, -22, -466 + k * 30, 22, GOLDC, a, 4) for k in range(4)]


def bjar(c, x, y, s=1.0, a=1.0, cut=0.0, acid=0.0, plug=1.0, scroll_=0.0, ghost=False, t=0):
    """The Khujut Rabu clay jar; cut 0..1 reveals the inside."""
    with at(c, x, y, s):
        d = [('M', -52, -230), ('L', 52, -230), ('L', 58, -196), ('Q', 130, -130, 118, 40), ('Q', 110, 190, 60, 230), ('L', -60, 230), ('Q', -110, 190, -118, 40), ('Q', -130, -130, -58, -196), ('Z',)]
        if ghost: p = P('cream', a, stroke=5); p.setPathEffect(skia.DashPathEffect.Make([16, 12], t * 12)); pa = skia.Path(); [pa.moveTo(*q[1:]) if q[0] == 'M' else pa.lineTo(*q[1:]) if q[0] == 'L' else pa.quadTo(*q[1:]) if q[0] == 'Q' else pa.close() for q in d]; c.drawPath(pa, p); return
        cpath(c, d, CLAY, a); cpath(c, [('M', 40, -226), ('L', 52, -226), ('L', 58, -196), ('Q', 130, -130, 118, 40), ('Q', 110, 190, 60, 230), ('L', 20, 230), ('Q', 90, 120, 78, 0), ('Q', 80, -120, 40, -190), ('Z',)], CLAYD, a * 0.7)
        if cut > 0:
            cpath(c, [('M', -34, -214), ('L', 34, -214), ('L', 38, -186), ('Q', 100, -120, 92, 40), ('Q', 86, 170, 46, 206), ('L', -46, 206), ('Q', -86, 170, -92, 40), ('Q', -100, -120, -38, -186), ('Z',)], (60, 40, 30), a * cut)
            if acid: rect(c, -28, lerp(150, -140, acid), 28, 150, (220, 200, 80), a * cut * 0.8)
            [rect(c, g * 32 - 6, -180, g * 32 + 6, 156, COPPER, a * cut) for g in (-1, 1)]; rect(c, -38, 146, 38, 160, COPPER, a * cut)
            if scroll_ <= 0: rrect(c, -9, -236, 18, 330, 8, IRON, a * cut)
            else: rrect(c, -20, -160 - 260 * (1 - scroll_), 40, 270, 18, PAPY, a * cut); [line(c, -14, -130 - 260 * (1 - scroll_) + j * 34, 14, -130 - 260 * (1 - scroll_) + j * 34, INK, a * cut * 0.5, 3) for j in range(7)]
            if plug > 0: rrect(c, -46, -222, 92, 46, 8, ASPH, a * cut * plug); rrect(c, -9, -244, 18, 40, 6, IRON, a * cut * plug) if scroll_ <= 0 else None


def goblet(c, x, y, s=1.0, a=1.0, red=0.0, t=0, figs=1.0):
    """Original simplified Roman cage cup: king caught in vines. red 0 = jade, 1 = backlit ruby."""
    g_, r_ = JADE, RUBY; col = lerp_col(g_, r_, red); d = shade(col, 0.62); l = shade(col, 1.3)
    with at(c, x, y, s):
        if red > 0: glow(c, 0, -120, 420, 'red', 0.65 * red * a); glow(c, 0, -120, 200, (255, 120, 90), 0.5 * red * a)
        pa = cpath(c, [('M', -150, -330), ('L', 150, -330), ('Q', 160, -60, 70, 20), ('Q', 30, 50, 24, 90), ('L', -24, 90), ('Q', -30, 50, -70, 20), ('Q', -160, -60, -150, -330), ('Z',)], col, a); rrect(c, -160, -350, 320, 30, 10, GOLDC, a); cpath(c, [('M', -24, 86), ('L', 24, 86), ('Q', 34, 130, 100, 140), ('L', 100, 156), ('L', -100, 156), ('L', -100, 140), ('Q', -34, 130, -24, 86), ('Z',)], GOLDC, a)
        if figs > 0:
            c.save(); c.clipPath(pa, True); circle(c, 0, -262, 25, d, a * figs); rrect(c, -30, -236, 60, 120, 20, d, a * figs); [line(c, k * 20, -210, k * 84, -270, d, a * figs, 19) for k in (-1, 1)]; [line(c, k * 14, -124, k * 40, -10, d, a * figs, 21) for k in (-1, 1)]
            for k in range(4): cpath(c, [('M', -150 + k * 96, 40), ('C', -210 + k * 96, -80, -30 + k * 70, -140, -120 + k * 80, -330)], l, a * figs * 0.8, 8); [oval(c, -140 + k * 90 + 24 * math.sin(j * 2 + k), -300 + j * 66, 14, 10, l, a * figs * 0.8) for j in range(5)]
            c.restore()
        cpath(c, [('M', -118, -300), ('Q', -124, -120, -80, -40)], 'white', 0.35 * a, 9)


def person_robed(c, x, y, h=420, a=1.0, col=(60, 84, 88), **k): return fig(c, x, y, h, col, a, **k)


def checklist(c, x, y, items, done, a=1.0, size=44, gap=86):
    for k, s in enumerate(items):
        q = done[k]; rrect(c, x, y + k * gap - 40, 54, 54, 8, 'ink', a * 0.7, stroke=('cream', 4)); cross(c, x + 27, y + k * gap - 13, 34, 'red', a * q, q) if q > 0 else None; text(c, s, x + 80, y + k * gap + 4, size, 'sans', 800, 'cream', align='left', alpha=a * (0.35 + 0.65 * q))


ICONS = [lambda c, t, a: (cog(c, -14, 8, 56, 18, t, 'amber', a), cog(c, 46, -40, 30, 12, -t * 1.8, 'gold', a)), lambda c, t, a: flame(c, 0, 62, 80, t, a), lambda c, t, a: aeolipile(c, 0, 78, 0.27, a, t), lambda c, t, a: blade(c, -4, 0, 150, a, -30, t, 0.8, False), lambda c, t, a: bjar(c, 0, 0, 0.29, a), lambda c, t, a: goblet(c, 0, 36, 0.32, a, 0.5 + 0.5 * math.sin(t * 2), t)]


def icon(c, k, x, y, t, a=1.0, s=1.0, ring_='amber'):
    with at(c, x, y, s): circle(c, 0, 0, 100, 'panel', a); circle(c, 0, 0, 100, ring_, a, 5); ICONS[k](c, t, a)


def tlx(lo, hi, x0=180, x1=1740): return lambda yr: lerp(x0, x1, (yr - lo) / (hi - lo))


# ---------------- cold open ----------------
def b0(c, t, dur, ctx):
    q = cuer(ctx, dur); tm = q('It sat in'); tg = q('a gear') - 0.2
    if t < tm:
        with cam(c, t, tm, (1.12, 1.0)):
            under(c, t); u = prog(t, 0.6, max(1.5, tm - 1), ease_io); hx, hy = diver(c, 760, 600, 1.35, 1, t, lerp(0.95, -0.5, u)); lump(c, hx + 60, hy + 10, 0.72, 1, gl=0.25); bubbles(c, t, 800, 380, 1, 9, 80, 420); [fish(c, 1500 - t * 60 + k * 90, 300 + k * 50, 1.2, 1, dir=-1, t=t + k) for k in range(3)]
        date_box(c, '1901', 1600, 190, fin(t, 0.2), 110); return
    with look(c, kf(t, [(tm, 1.0), (tg, 1.1), (dur, 1.6)], ease_io), 960, 560):
        rect(c, -300, -300, W + 300, H + 300, (52, 44, 40)); vgrad(c, -300, -300, W + 300, 760, (70, 60, 54), (44, 38, 36)); [rect(c, -300, y, W + 300, y + 26, WOOD) for y in (740, 1040)]; [amphora(c, x, 660, 0.95) for x in (270, 420)]; [rrect(c, x, 560, 120, 180, 8, MARBLE) for x in (1480, 1660)]; lump(c, 960, 620, 1.25, 1, crack_=prog(t, tg, 0.8), gl=0.8 * prog(t, tg, 0.8), t=t)
    cap(c, 'MONTHS ON A SHELF', t, tm + 0.2, 160, 62, 'cream', 1, tg); slamtext(c, 'A GEAR.', t, tg + 0.1, 210, 160, 'amber')


def b1(c, t, dur, ctx):
    q = cuer(ctx, dur); td = q('Dozens'); tp = q('Precise')
    with look(c, kf(t, [(0, 2.4), (td, 1.7), (dur, 0.95)], ease_io), 960, 560): gears_train(c, t, 1 + 9 * prog(t, td - 0.3, max(1.0, dur - td - 0.8), lambda z: clamp(z)), sp=0.6)
    [(lambda z, u: poly(c, [(960 + (z[0] - .5) * 900 * (1 + u * 2) + dx, 540 + (z[1] - .5) * 700 * (1 + u * 2) + 500 * u * u + dy) for dx, dy in ((-40, -20), (20, -44), (46, 20), (-16, 40))], PATINA, 1 - u))(rng(k).random(2), clamp(t / 1.1)) for k in range(26)] if t < 1.1 else None
    n = 1 if t < td else int(lerp(1, 30, prog(t, td, 1.3))); topfade(c, 330, 0.75, (8, 10, 12)); text(c, f'{n} GEAR' + ('S' if n > 1 else ''), W / 2, 200, 130, 'black', 400, 'cream', alpha=fin(t, 0.1)); cap(c, 'OVER 2,000 YEARS OLD', t, q('more than'), 990, 80, 'amber')


def b2(c, t, dur, ctx):
    q = cuer(ctx, dur); T = [q('Fire that'), q('Swords'), q('A steam'), q('A cup')]
    for k in range(4):
        x, y = (k % 2) * 960, (k // 2) * 540; p = prog(t, T[k] - 0.15, 0.35); c.save(); c.clipRect(skia.Rect(x + 6, y + 6, x + 954, y + 534)); rect(c, x, y, x + 960, y + 540, ((10, 34, 50), (40, 30, 34), (24, 50, 50), (20, 22, 30))[k], 0.35 + 0.65 * p)
        with at(c, x + 480, y + 270, 1.0 + 0.1 * (1 - p)):
            if p > 0:
                if k == 0: sea(c, 110, t, p, (18, 60, 80), (6, 24, 36), -500, 500); flames(c, -430, 430, 130, t, p, 130)
                elif k == 1: blade(c, -20, 0, 800, p, -10, t)
                elif k == 2: aeolipile(c, 0, 215, 0.68, p, t)
                else: goblet(c, 0, 90, 0.85, p, 0 if t < q('changes') else prog(t, q('changes'), 0.4), t)
        c.restore(); tag(c, ('GREEK FIRE', 'DAMASCUS STEEL', 'STEAM ENGINE', 'COLOR-CHANGING CUP')[k], x + 480, y + 500, 44, 'amber', 'ink', p)
    [rect(c, *z, INK) for z in ((954, 0, 966, H), (0, 534, W, 546))]; cap(c, 'AND IT WASN\'T ALONE', t, 0.1, 560, 80, 'cream', 1, T[0] - 0.1)


def b3(c, t, dur, ctx):
    q = cuer(ctx, dur); t2 = q('and why')
    with cam(c, t, dur, (1.0, 1.08)): gears_train(c, t, 10, 0.13, sp=0.3); text(c, 'HOW DID THEY BUILD THIS?', 960, 400, 104, 'black', 400, 'cream', reveal=prog(t, 0.1, 1.0, smooth), maxw=1800); s, al = slam(t, t2); (text(c, 'WHY DID WE FORGET?', 960, 760, 120 * s, 'black', 400, 'amber', alpha=al, maxw=4000)); k = pop(t, t2 + 0.5); qmark(c, 960, 560, 200 * k, 'red') if k > 0 else None


def b4(c, t, dur, ctx):
    q = cuer(ctx, dur); tv = q('why most'); tw_ = q('and which'); ta = q('No aliens')
    with cam(c, t, dur, (1.0, 1.04)):
        line(c, 160, 540, 1760, 540, 'muted', 0.7, 6)
        for k in range(6):
            p = pop(t, 0.3 + k * 0.28); wob = 10 * math.sin(t * 16) if k == 4 and t > tw_ and t < tw_ + 2.5 else 0
            if p > 0: icon(c, k, 240 + k * 288 + wob, 540, t, 1 if (t < tv or k in (4,) or t > tw_) else 1, 1.18 * p, 'red' if k == 4 and t > tw_ else 'amber')
        p = pop(t, tw_ + 0.5); (qmark(c, 1392 + 100, 400, 170 * p, 'red')) if p > 0 else None; u = prog(t, ta, 1.2, lambda z: clamp(z))
        if t > ta: ufo(c, lerp(-200, 960, ease_out(u)), 230, 340, t); cross(c, 960, 220, 260, 'red', 1, prog(t, ta + 0.7, 0.4))
    cap(c, '6 REAL INVENTIONS', t, 0.2, 190, 76, 'amber', 1, ta); cap(c, 'JUST EVIDENCE', t, q('just evidence'), 900, 90, 'cream')


# ---------------- 1. The computer from the sea ----------------
GK = (23.31, 35.86); SYMI = (27.84, 36.6)


def b5(c, t, dur, ctx):
    q = cuer(ctx, dur); ts = q('were sheltering'); ta = q('called Anti'); tk = q('when they')
    G = medmap(c, (24.9, 36.9), kf(t, [(0, 22), (dur, 25)], smooth), 1, hl={'gr': (120, 156, 110)}); a, b = G(*SYMI), G(*GK); text(c, 'GREECE', *G(23.6, 38.25), 56, 'serif', 400, 'cream'); text(c, 'Crete', *G(24.9, 34.75), 50, 'serif', 400, 'cream'); p = prog(t, 0.8, max(1.5, ta - 0.8), ease_io); polyline(c, [a, G(25.6, 36.2), b], 'cream', 0.8, 5, p, dash=[14, 12]); x, y = mover([a, G(25.6, 36.2), b], p); ship(c, x, y, 130, 1, t, dir=-1); pin(c, *a, t, 'SYMI', 1, 0.3, side='right', size=44); pin(c, *b, t, 'ANTIKYTHERA', 1, ta - 0.1, side='left', size=54)
    st = prog(t, ts, 0.6); [line(c, xx, yy, xx - 12, yy + 44, 'cream', 0.35 * st, 3) for z in rng(3).random((110, 2)) for xx, yy in [((z[0] * 2200 - t * 200) % 2200 - 100, (z[1] * 1200 + t * 1100) % 1200 - 60)]]; date_box(c, '1900', 230, 180, fin(t, 0.1), 90); cap(c, 'A SUNKEN SHIP', t, tk + 0.4, 170, 76, 'amber')


def b6(c, t, dur, ctx):
    q = cuer(ctx, dur); tp = q('packed')
    with cam(c, t, dur, (1.0, 1.1), ((0, 0), (-30, -10))):
        under(c, t, light=0.7)
        with at(c, 820, 830, 2.0, -14): ship(c, 0, 0, 480, 1, 0, col=(84, 66, 50), sail=0.0, bob=False); [line(c, -150 + k * 50, 0, -160 + k * 50, 44, (54, 40, 30), 1, 5) for k in range(7)]
        for k, (fn, x, y) in enumerate(((0, 1290, 900), (1, 1450, 910), (1, 1560, 940), (2, 1700, 930), (0, 1130, 960), (1, 1010, 970), (2, 1360, 990))):
            u = prog(t, tp + k * 0.25, 0.7, ease_in); al = fin(t, tp + k * 0.25, 0.2)
            if al <= 0: continue
            with at(c, lerp(950, x, u), lerp(740, y, u) - 90 * math.sin(u * math.pi), 1, (k * 37 % 60) - 30):
                if fn == 0: fig(c, 0, 70, 220, MARBLE, al)
                elif fn == 1: amphora(c, 0, 0, 0.85, al)
                else: cpath(c, [('M', -50, -20), ('Q', 0, 70, 50, -20), ('Z',)], (110, 200, 190), al * 0.85); oval(c, 0, -20, 50, 12, (170, 230, 220), al * 0.8)
        bubbles(c, t, 700, 700, 1, 8, 200, 420); [fish(c, 300 + t * 40 + k * 70, 260 + k * 44, 1.1, 1, t=t + k) for k in range(5)]
    date_box(c, 'SANK c. 60–70 BC', 960, 160, fin(t, q('that sank')), 76)


def b7(c, t, dur, ctx):
    q = cuer(ctx, dur); t2 = q('Only in 1902'); tv = q('Valerios'); tg = q('notice')
    with look(c, kf(t, [(0, 1.0), (tg - 0.4, 1.0), (dur, 1.6)], ease_io), kf(t, [(0, 960), (tg - 0.4, 960), (dur, 1040)], ease_io), kf(t, [(0, 540), (tg - 0.4, 540), (dur, 620)], ease_io)):
        glow(c, 1040, 560, 800, 'amber', 0.16); table(c, 960, 820, 1700); fig(c, 560, 1040, 760, (50, 66, 68), 1, kind='hat', arm=0.15); g = prog(t, tg - 0.1, 0.8); lump(c, 1060, 660, 1.4, 1, crack_=g, gl=0.5 * g, t=t * 0.2); magnifier(c, lerp(860, 1090, prog(t, 1.0, max(1, tg - 1.2), smooth)), lerp(560, 670, prog(t, 1.0, max(1, tg - 1.2), smooth)), 150)
    date_box(c, '1901' if t < t2 else '1902', 240, 180, 1, 100); name_card(c, 1520, 180, 'VALERIOS STAIS', fin(t, tv - 0.2), 'archaeologist', size=52)


def b8(c, t, dur, ctx):
    q = cuer(ctx, dur); tp = q('Only about'); u = prog(t, 0.2, 1.6, ease_io)
    with cam(c, t, dur, (1.0, 1.05)):
        a = 1 - prog(t, tp - 0.1, 0.4)
        if a > 0:
            for k in range(82): z = rng(k + 4).random(5); tx, ty = 220 + (k % 14) * 114, 330 + (k // 14) * 118; x, y = lerp(960 + (z[0] - .5) * 240, tx, u), lerp(560 + (z[1] - .5) * 180, ty, u); s = 0.8 + 0.9 * z[2] if k else 1.8; poly(c, [(x + math.cos(j * 1.05 + z[3]) * 30 * s * (0.7 + 0.5 * rng(k * 7 + j).random()), y + math.sin(j * 1.05 + z[3]) * 26 * s * (0.7 + 0.5 * rng(k * 7 + j + 50).random())) for j in range(6)], (PATINA, PATD, shade(PATINA, 1.15), BRZD)[k % 4], a)
            text(c, f'{int(82 * u)} FRAGMENTS', 960, 200, 110, 'black', 400, 'amber', alpha=a)
        b = fin(t, tp)
        if b > 0: circle(c, 680, 580, 300, 'panel2', b * 0.6); c.drawArc(skia.Rect(380, 280, 980, 880), -90, 120 * prog(t, tp + 0.2, 0.9, ease_io), True, P('amber', b)); circle(c, 680, 580, 300, 'cream', b * 0.5, 4); text(c, '1/3', 1330, 560, 230, 'black', 400, 'amber', alpha=b); text(c, 'SURVIVES', 1330, 660, 80, 'black', 400, 'cream', alpha=b)
    cap(c, 'NOBODY COULD SEE INSIDE', t, q('nobody could'), 1000, 62, 'cream')


def b9(c, t, dur, ctx):
    q = cuer(ctx, dur); tb = q('brought in'); ts = q('and scanned')
    if t < ts:
        with cam(c, t, ts, (1.0, 1.05)):
            sky(c, (70, 140, 160), (236, 216, 170), 820); rect(c, -300, 820, W + 300, H + 300, (120, 112, 96)); facade(c, 1420, 830, 760, 1, n=6, t=t); tag(c, 'ATHENS', 1420, 370, 60, INK, 'cream', 1, bga=0.9); x = lerp(-600, 520, prog(t, max(0.2, tb - 1.6), 2.2, ease_out)); rrect(c, x - 420, 480, 620, 360, 14, (206, 214, 214), 1, shadow=True); rect(c, x - 420, 600, x + 200, 640, 'amber'); text(c, '8 TONS', x - 110, 570, 90, 'black', 400, INK, shadow=False); text(c, 'X-RAY', x - 110, 760, 90, 'black', 400, 'red', shadow=False); cpath(c, [('M', x + 210, 840), ('L', x + 210, 600), ('L', x + 330, 600), ('L', x + 390, 720), ('L', x + 390, 840), ('Z',)], (180, 70, 50)); poly(c, [(x + 240, 630), (x + 318, 630), (x + 356, 720), (x + 240, 720)], (190, 226, 230)); [circle(c, x + z, 850, 50, (24, 24, 26)) or circle(c, x + z, 850, 22, 'muted') for z in (-330, -200, 290)]
        date_box(c, '2005', 230, 170, fin(t, 0.1), 90); return
    u = t - ts
    with cam(c, u, dur - ts, (1.0, 1.08)):
        full(c, (6, 18, 22)); y = lerp(260, 860, (u * 0.45) % 1); lump(c, 960, 560, 2.1); c.save(); c.clipRect(skia.Rect(0, 0, W, y)); rect(c, 560, 250, 1360, 870, (6, 30, 30), 0.72); gears_train(c, t, 6, 0.9, col=(120, 255, 190), sp=0.2, s=0.62); c.restore(); rect(c, 480, y - 4, 1440, y + 4, (120, 255, 190)); vgrad(c, 480, y - 130, 1440, y, (6, 40, 36), (60, 200, 140), 0.25)
    cap(c, 'EVERY FRAGMENT, SCANNED', t, ts + 0.2, 150, 66, 'amber')


def b10(c, t, dur, ctx):
    q = cuer(ctx, dur); t3 = q('Thirty'); tw_ = q('One wheel'); n = 30 * clamp((t - t3) / 1.6)
    with cam(c, t, dur, (1.0, 1.05)):
        a = 1 - prog(t, tw_ - 0.1, 0.5)
        if a > 0:
            for k in range(30): z = rng(k + 11).random(3); q_ = clamp(n - k); cog(c, 200 + (k % 8) * 212 + z[0] * 40, 400 + (k // 8) * 165 + z[1] * 30, 50 + 40 * z[2], 14 + int(z[2] * 18), (1 if k % 2 else -1) * t * 0.6, BRZD if q_ < 1 else 'amber', a * (0.25 + 0.75 * q_), lit=0)
            text(c, f'{int(n)} GEARS', 960, 220, 140, 'black', 400, 'cream', alpha=a * fin(t, t3))
        b = fin(t, tw_)
        if b > 0: cog(c, 660, 590, 430, 223, t * 0.12, BRZ, b, 4, 0.35, tooth=20); v = int(223 * prog(t, tw_ + 0.2, 1.4)); text(c, str(v), 1450, 600, 280, 'black', 400, 'amber', alpha=b); text(c, 'TEETH', 1450, 710, 110, 'black', 400, 'cream', alpha=b)


def b11(c, t, dur, ctx):
    q = cuer(ctx, dur); tm = q('Two hundred'); te = q('This machine')
    with cam(c, t, dur, (1.0, 1.05)):
        cog(c, 470, 600, 340, 223, t * 0.15, BRZ, 1, 4, 0.2, tooth=16); text(c, '223', 470, 640, 130, 'black', 400, 'cream'); u = prog(t, tm, max(2, te + 1.2 - tm), smooth); sx = 1330; glow(c, sx, 560, 460, 'amber', 0.7 * (1 - 0.8 * prog(u, 0.8, 0.2))); circle(c, sx, 560, 170, (255, 214, 110)); mx = lerp(sx + 520, sx, u); circle(c, mx, 560, 168, (16, 30, 36))
        if u > 0.97: circle(c, sx, 560, 174, 'cream', 0.9, 7); [line(c, sx + math.cos(k * .39) * 190, 560 + math.sin(k * .39) * 190, sx + math.cos(k * .39) * (250 + 24 * math.sin(t * 3 + k * 2)), 560 + math.sin(k * .39) * (250 + 24 * math.sin(t * 3 + k * 2)), 'cream', 0.5, 6) for k in range(16)]
    cap(c, '223 LUNAR MONTHS = 1 ECLIPSE CYCLE', t, tm, 160, 62, 'cream', 1, te); slamtext(c, 'IT PREDICTED ECLIPSES', t, te, 180, 110, 'amber')


def b12(c, t, dur, ctx):
    q = cuer(ctx, dur); L = (('SUN + MOON', 'the positions'), ('MOON PHASE', "the Moon's phase"), ('CALENDAR', 'a calendar'), ('THE OLYMPICS', 'including the Olympics'))
    with cam(c, t, dur, (1.0, 1.08)): glow(c, 700, 560, 700, 'amber', 0.2); mbox(c, 700, 560, 1.3, 1, t, crank=t * 1.6); line(c, 1330, 760, 1106, 525 + math.sin(t * 1.6) * 117, SKIN, 1, 44); circle(c, 1106, 525 + math.sin(t * 1.6) * 117, 36, SKIN)
    for k, (s, ph) in enumerate(L): a = fin(t, q(ph) - 0.1); circle(c, 1380, 236 + k * 130, 16, 'amber', a); text(c, s, 1415, 254 + k * 130, 50, 'black', 400, 'cream' if k < 3 else 'amber', align='left', alpha=a)


def b13(c, t, dur, ctx):
    q = cuer(ctx, dur); tm = q('Machines this'); X = tlx(-200, 1500, 200, 1720)
    with cam(c, t, dur, (1.0, 1.05)):
        line(c, 200, 760, 200 + 1520 * prog(t, 0.1, 1.0), 760, 'muted', 1, 8); mbox(c, X(-100), 590, 0.42, 1, t, t); text(c, 'c. 100 BC', X(-100), 830, 48, 'sans', 800, 'amber'); p = prog(t, q('for at least') - 0.3, 1.6, ease_io); line(c, X(-100) + 150, 560, lerp(X(-100) + 150, X(1280), p), 560, 'cream', 0.8, 6, dash=[18, 16]); text(c, '1,000+ YEARS', 960, 440, 110, 'black', 400, 'cream', alpha=fin(t, q('for at least'))); text(c, 'of nothing like it', 960, 510, 52, 'serif', 400, 'amber', alpha=fin(t, q('for at least') + 0.3))
        a = fin(t, tm, 0.8); x = X(1340)
        if a > 0:
          with at(c, x, 760, 1, 0, a): rect(c, -70, -400, 70, 0, (120, 110, 100)); poly(c, [(-84, -400), (0, -520), (84, -400)], (90, 60, 50)); circle(c, 0, -300, 50, 'cream'); line(c, 0, -300, 0, -336, INK, 1, 6); line(c, 0, -300, 26, -290, INK, 1, 6); [rrect(c, -20, -200 + k * 90, 40, 56, 18, (50, 50, 54)) for k in range(2)]
        text(c, '1300s', x, 830, 48, 'sans', 800, 'amber', alpha=a); tag(c, 'ASTRONOMICAL CLOCKS', x - 40, 900, 44, 'cream', 'ink', a)


def b14(c, t, dur, ctx):
    q = cuer(ctx, dur); tp = q('the part')
    with cam(c, t, dur, (1.0, 1.1)):
        mbox(c, 960, 580, 1.35, 1, t, 0.4); r = rng(5); pts = [(960 + math.cos(k * math.pi / 13) * (232 + 40 * r.random()), 460 + math.sin(k * math.pi / 13) * (226 + 40 * r.random())) for k in range(26)]; poly(c, pts, (10, 12, 14)); c.drawPath(path(pts), P(BRZD, 1, stroke=8)); x = 960 + math.sin(t * 1.2) * 330; glow(c, x, 460, 260, 'cream', 0.28)
        for k in range(5): z = t * (0.3 + k * 0.1) + k; circle(c, 960 + math.cos(z) * (60 + k * 32), 460 + math.sin(z) * (60 + k * 32), 13, 'cream', 0.18 + 0.12 * math.sin(t * 4 + k))
    cap(c, 'THE PLANETS ARE MISSING', t, tp, 150, 76, 'amber')


def b15(c, t, dur, ctx):
    q = cuer(ctx, dur); tl = q('led by'); tn = q('published')
    with cam(c, t, dur, (1.0, 1.06)):
        p = prog(t, 0.2, 1.2, ease_io); rrect(c, 960 - 760 * p, 260, 1520 * p, 640, 10, (24, 70, 110), 1, shadow=True); c.save(); c.clipRect(skia.Rect(960 - 760 * p, 260, 960 + 760 * p, 900)); [line(c, 200 + k * 60, 260, 200 + k * 60, 900, 'cream', 0.08, 2) for k in range(28)]; [line(c, 200, 260 + k * 60, 1720, 260 + k * 60, 'cream', 0.08, 2) for k in range(12)]
        for k in range(8): r_ = 40 + k * 34; c.drawArc(skia.Rect(960 - r_, 580 - r_, 960 + r_, 580 + r_), -90 + k * 40, 360 * prog(t, 0.9 + k * 0.22, 1.0, smooth), False, P('amber' if k % 2 else 'cream', 1, stroke=4))
        for g in (-1, 1): [c.drawArc(skia.Rect(960 + g * 500 - r_, 580 - r_, 960 + g * 500 + r_, 580 + r_), 0, 360 * prog(t, 1.4, 1.4, smooth), False, P('cream', 0.8, stroke=3)) for r_ in (40, 90, 150)]
        c.restore()
    date_box(c, '2021', 230, 170, fin(t, 0.1), 90); name_card(c, 1500, 170, 'TONY FREETH', fin(t, tl), 'University College London', size=52); cap(c, 'A NEW RECONSTRUCTION', t, tn, 1000, 66, 'amber')


def b16(c, t, dur, ctx):
    q = cuer(ctx, dur); tv = q('four hundred and sixty'); ts = q('and four hundred and forty')
    with cam(c, t, dur, (1.0, 1.05)):
        rrect(c, 330, 170, 1260, 760, 14, PATD, 1, shadow=True); rrect(c, 350, 190, 1220, 720, 10, PATINA); r = rng(9); f = font('sans', 44, 700); G_ = 'ΑΒΓΔΕΖΗΘΙΚΛΜΝΞΟΠΡΣΤΥΦΧΨΩ'
        for i in range(11): c.drawString(''.join(G_[int(r.random() * 24)] for _ in range(34)), 390, 262 + i * 60, f, P((36, 80, 70), 0.9))
        y = 190 + 720 * ((t * 0.4) % 1); rect(c, 350, y - 3, 1570, y + 3, (170, 255, 220), 0.9)
        for k, (n, s, col, t0) in enumerate((('462', 'VENUS', (240, 210, 160), tv), ('442', 'SATURN', (226, 180, 110), ts))):
            p = pop(t, t0 - 0.1)
            if p <= 0: continue
            with at(c, 660 + k * 600, 560, p): rrect(c, -270, -210, 540, 420, 26, 'ink', 0.94, stroke=('amber', 5)); circle(c, -150, -80, 58, col); (oval(c, -150, -80, 100, 20, 'cream', 0.9, 9) if k else None); text(c, n, 80, -36, 130, 'black', 400, 'amber', shadow=False); text(c, 'YEARS', 80, 34, 54, 'black', 400, 'cream', shadow=False); text(c, s, 0, 150, 80, 'black', 400, 'cream', shadow=False)
    cap(c, 'HIDDEN TEXT', t, 0.2, 110, 62, 'cream', 1, tv + 3)


PLAN = (('MOON', (226, 226, 220)), ('MERCURY', (176, 160, 150)), ('VENUS', (240, 210, 160)), ('SUN', (255, 200, 60)), ('MARS', (220, 90, 60)), ('JUPITER', (210, 160, 110)), ('SATURN', (226, 190, 120)))


def cosmos(c, x, y, t, a=1.0, n=7, s=1.0, labels=None, col=BRZ):
    for k in reversed(range(7)):
        q = clamp(n - k)
        if q <= 0: continue
        r = (90 + k * 50) * s; circle(c, x, y, r + 22 * s, shade(col, 0.75 + 0.07 * k), a * q); circle(c, x, y, r + 22 * s, BRZD, a * q, 3)
    circle(c, x, y, 58 * s, (30, 80, 96), a); circle(c, x, y, 58 * s, 'cream', a * 0.6, 4)
    for k in range(7):
        q = clamp(n - k)
        if q > 0: z = t * (1.3 / (1 + k * 0.5)) + k * 1.3; r = (90 + k * 50) * s; px, py = x + math.cos(z) * r, y + math.sin(z) * r; glow(c, px, py, 46 * s, 'amber', 0.7 * a) if k == 3 else None; circle(c, px, py, (15 + (k == 3) * 7) * s, PLAN[k][1], a * q); circle(c, px, py, (15 + (k == 3) * 7) * s, INK, a * q, 2)


def b17(c, t, dur, ctx):
    q = cuer(ctx, dur); tf = q('On the front'); T = [q(z) - 0.1 for z in ('the Moon', 'Mercury', 'Venus', 'the Sun', 'Mars', 'Jupiter', 'and Saturn')]; n = sum(clamp((t - z) / 0.35) for z in T)
    with cam(c, t, dur, (1.0, 1.05)):
        a = 1 - prog(t, tf - 0.2, 0.5)
        if a > 0: gears_train(c, t, 10, a, sp=0.5); cap(c, 'A GEAR TRAIN FOR EVERY PLANET', t, 0.4, 130, 62, 'cream', a)
        b = fin(t, tf)
        if b > 0: glow(c, 740, 570, 620, 'amber', 0.2 * b); cosmos(c, 740, 570, t, b, n); [(circle(c, 1370, 218 + k * 112, 26, col, clamp((t - T[k]) / 0.3)), text(c, s, 1430, 240 + k * 112, 64, 'black', 400, 'amber' if k == 3 else 'cream', align='left', alpha=clamp((t - T[k]) / 0.3))) for k, (s, col) in enumerate(PLAN)]


def b18(c, t, dur, ctx):
    q = cuer(ctx, dur); tq = q('ours is'); tn = q("The team's")
    with cam(c, t, dur, (1.0, 1.05)):
        cosmos(c, 960, 560, t, 0.16, 7, 1.15); a = 1 - 0.0 * t; text(c, '“Ours is the first model that conforms to all the physical evidence.”', 960, 340, 96, 'serif', 400, 'amber', reveal=clamp((t - tq) / 2.6), maxw=1500); text(c, 'Tony Freeth', 960, 660, 48, 'sans', 700, 'cream', alpha=fin(t, 0.4))
        b = fin(t, tn); circle(c, 700, 880, 90, BRZ, b); cog(c, 700, 880, 96, 40, 0, BRZ, b * prog(t, tn + 0.6, 1.2)); x = 780 + 24 * math.sin(t * 9); line(c, x, 870, x + 200, 830, STEEL, b, 16); line(c, x + 200, 830, x + 270, 816, WOOD, b, 26)
    text(c, 'NEXT: BUILD IT', 1440, 905, 74, 'black', 400, 'cream', alpha=fin(t, tn + 0.2))


def b19(c, t, dur, ctx):
    q = cuer(ctx, dur); tb = q('But eight'); m = prog(t, tb, 1.2, ease_io)
    with cam(c, t, dur, (1.0, 1.08)):
        if m > 0: nightsea(c, t, m, 700, True, glow_=prog(t, q('something far'), 1.4));
        a = 1 - m; cosmos(c, 960, 560 - 100 * m, t, a, 7, 1.0) if a > 0 else None
        if m > 0:
            for x, s in ((960, 1.5), (420, 0.9), (1500, 0.95)): rect(c, x - 120 * s, 690 - 150 * s, x + 120 * s, 700, (20, 34, 48), m); oval(c, x, 690 - 150 * s, 100 * s, 90 * s, (20, 34, 48), m); line(c, x, 690 - 240 * s, x, 690 - 290 * s, (20, 34, 48), m, 8); [rect(c, x - 90 * s + j * 40 * s, 690 - 110 * s, x - 76 * s + j * 40 * s, 690 - 80 * s, 'amber', m * 0.8) for j in range(5)]
            flames(c, 100, 1820, 706, t, m * prog(t, q('something far'), 1.0), 70)
    cap(c, 'A POCKET UNIVERSE', t, 0.4, 130, 72, 'amber', 1, tb); cap(c, 'CONSTANTINOPLE', t, q('in Constantinople'), 160, 90, 'cream')


# ---------------- 2. Fire that water couldn't stop ----------------
CON = (28.98, 41.01)


def b20(c, t, dur, ctx):
    q = cuer(ctx, dur); ts = q('A small enemy'); tr = q('Then a tube')
    if t < ts:
        G = medmap(c, (28.3, 40.75), kf(t, [(0, 48), (ts, 60)], smooth), 1, hl={'tr': (150, 136, 96)}); x, y = G(*CON); pin(c, x, y, t, 'CONSTANTINOPLE', 1, 0.3, side='above', size=60)
        for k in range(9): px, py = mover([G(26.6, 40.45), G(27.4, 40.65), (x - 60, y + 60)], prog(t, 0.6, ts, smooth) - k * 0.035); warship(c, px + (k % 3) * 60, py + (k // 3) * 50, 130, 1, t + k)
        date_box(c, '670s', 230, 180, fin(t, 0.1), 100); return
    with cam(c, t - ts, dur - ts, (1.0, 1.12), ((0, 0), (-60, 0))):
        nightsea(c, t, 1, 560); warship(c, 1560, 800, 640, 1, t, -1); u = prog(t, ts, tr - ts + 0.4, ease_out); dromon(c, lerp(-400, 560, u), 830, 760, 1, t, fire=prog(t, tr + 0.5, 0.6)); k = pop(t, tr - 0.1); circle(c, lerp(-400, 560, u) + 440, 712, 90 * k, 'amber', 0.9 * (1 - prog(t, tr + 0.6, 0.4)), 8) if k > 0 else None


def b21(c, t, dur, ctx):
    q = cuer(ctx, dur); tw_ = q('it spreads'); tb = q('and pouring')
    with cam(c, t, dur, (1.0, 1.08)):
        nightsea(c, t, 1, 520, glow_=1); dromon(c, 330, 800, 640, 1, t, fire=1); warship(c, 1420, 800, 700, 1, t, -1, fire=prog(t, 0.2, 1.0)); w_ = prog(t, tw_, 1.6); flames(c, 760, 760 + 1100 * w_, 850, t, 1, 90) if w_ > 0.05 else None; flames(c, 700, 700 + 1000 * w_, 960, t + 2, 1, 110, seed=5) if w_ > 0.05 else None
        if t > tb:
            u = (t - tb) % 1.6 / 1.6
            with at(c, 1330, 330, 1, 100 * smooth(clamp(u * 2))): cpath(c, [('M', -60, -60), ('L', 60, -60), ('L', 44, 60), ('L', -44, 60), ('Z',)], (150, 110, 70)); [rect(c, -56 + k * 6, -30 + k * 56, 56 - k * 6, -20 + k * 56, IRON) for k in range(2)]
            [circle(c, 1400 + math.sin(k * 2.3) * 70, 390 + clamp(u * 1.6 - k * 0.02) * 420, 14, 'blue', 0.9) for k in range(24)] if u > 0.2 else None
    cap(c, 'LIQUID FIRE', t, 0.1, 130, 80, 'amber', 1, tb); slamtext(c, "WATER DOESN'T WORK", t, tb + 0.3, 170, 110, 'cream')


def b22(c, t, dur, ctx):
    q = cuer(ctx, dur); T = [q('sand'), q('strong vinegar'), q('or old')]; tn = q('Not exactly')
    with cam(c, t, dur, (1.0, 1.05)):
        flames(c, 200, 1720, 380, t, 1 - 0.5 * prog(t, T[2] + 0.4, 1), 100)
        for k in range(3):
            p = pop(t, T[k] - 0.1); x = 420 + k * 540
            if p <= 0: continue
            with at(c, x, 640, p):
                rrect(c, -210, -190, 420, 440, 26, 'panel', 1, shadow=True)
                if k == 0: cpath(c, [('M', -140, 110), ('Q', -40, -120, 0, -110), ('Q', 50, -110, 140, 110), ('Z',)], SAND1); [circle(c, (z[0] - .5) * 180, 90 - z[1] * 90, 4, SAND2) for z in rng(3).random((30, 2))]
                elif k == 1: amphora(c, 0, 10, 1.4)
                else: cpath(c, [('M', -70, -60), ('L', 70, -60), ('Q', 120, 40, 60, 110), ('L', -60, 110), ('Q', -120, 40, -70, -60), ('Z',)], CLAY); oval(c, 0, -60, 70, 18, (220, 200, 90)); [cpath(c, [('M', -40 + j * 40, -90), ('Q', -20 + j * 40 + 10 * math.sin(t * 3), -120, -40 + j * 40, -150)], (150, 200, 80), 1, 9) for j in range(3)]
                text(c, ('SAND', 'VINEGAR', 'OLD URINE')[k], 0, 210, 56, 'black', 400, 'cream', shadow=False); check(c, 160, -140, 70, p=prog(t, T[k] + 0.3, 0.3))
    cap(c, 'GOOD LUCK MID-BATTLE', t, tn, 1010, 66, 'amber'); cap(c, 'WHAT COULD STOP IT', t, 0.1, 150, 60, 'cream')


def b23(c, t, dur, ctx):
    q = cuer(ctx, dur); tk = q('Kallinikos'); tf = q('who fled'); td = q('and devised')
    G = medmap(c, (32.8, 37.9), kf(t, [(0, 13), (dur, 14)], smooth), 1, hl={'tr': (150, 136, 96), 'sy': (190, 150, 90), 'lb': (170, 140, 90)}); a, b = G(36.2, 34.0), G(*CON); pts = [a, G(36.2, 36.6), G(32.5, 38.6), b]; p = prog(t, tf, max(1.5, td - tf), ease_io); polyline(c, pts, 'cream', 1, 7, p, dash=[16, 13]); pin(c, *a, t, 'HELIOPOLIS, SYRIA', 1, tf - 0.4, size=46); pin(c, *b, t, 'CONSTANTINOPLE', 1, 0.2, side='right', size=48); x, y = mover(pts, p)
    fig(c, x, y + 30, 170, SIL, fin(t, tk - 0.2), kind='hood', walk=t if 0 < p < 1 else None, face=-1, staff='staff'); rrect(c, 70, 640, 520, 330, 12, PAPY, fin(t, 0.2), shadow=True); text(c, 'Theophanes', 270, 730, 60, 'hand', 700, INK, alpha=fin(t, 0.3), shadow=False); [rect(c, 120, 770 + k * 34, 540 - (k % 3) * 60, 780 + k * 34, INK, 0.35 * prog(t, 0.4 + k * 0.25, 0.3)) for k in range(5)]; quill(c, 600, 950, 1.1, fin(t, 0.4), t)
    name_card(c, 1560, 170, 'KALLINIKOS', fin(t, tk), 'c. 672', size=60); flames(c, b[0] - 80, b[0] + 80, b[1] - 10, t, fin(t, td + 0.3), 60) if t > td else None


def b24(c, t, dur, ctx):
    q = cuer(ctx, dur); to = q('Over the next'); tr = q('including');
    if t < to:
        with cam(c, t, to, (1.0, 1.06)):
            rrect(c, 230, 480, 420, 330, 24, BRZD, 1, shadow=True); rrect(c, 254, 504, 372, 282, 14, (30, 24, 20)); y = 560 + 14 * math.sin(t * 4); rect(c, 254, y, 626, 786, (120, 60, 20)); [circle(c, 280 + k * 44, y + 40 + (k * 53) % 170, 8, 'amber', 0.6) for k in range(8)]; k = 40 * math.sin(t * 5); rrect(c, 760, 560, 130, 230, 12, IRON); line(c, 825, 560, 825, 430 + k, STEEL, 1, 18); line(c, 700, 430 + k, 950, 430 + k, WOOD, 1, 24); line(c, 650, 730, 760, 730, BRZ, 1, 40); line(c, 890, 730, 1190, 690, BRZ, 1, 40); poly(c, [(1180, 650), (1400, 600), (1420, 640), (1400, 690), (1190, 736)], shade(BRZ, 1.2)); [poly(c, [(x, 716), (x + 34, 730), (x, 744)], 'cream') for x in [660 + ((t * 160 + j * 60) % 500) for j in range(8)]]
            for j in range(20): u = (t * 1.4 + j / 20) % 1; circle(c, 1420 + u * 460, 640 - 40 * math.sin(u * 3) + 30 * u, 18 + 52 * u, (FIRE, PAL['amber'], (255, 230, 160))[j % 3], 0.9 - 0.6 * u)
            tag(c, 'TANK', 440, 880, 50, 'cream', 'ink', fin(t, 0.4)); tag(c, 'PUMP', 825, 880, 50, 'cream', 'ink', fin(t, 0.7)); tag(c, 'SIPHON', 1200, 880, 56, 'amber', 'ink', fin(t, q('siphon') - 0.2))
        return
    with cam(c, t - to, dur - to, (1.0, 1.06)):
        nightsea(c, t, 1, 500, glow_=1); dromon(c, 300, 760, 560, 1, t, fire=1); f = prog(t, tr, 1.0)
        for k in range(4): x = 1040 + k * 230; y = 720 + (k % 2) * 110; warship(c, x, y, 330, 1, t + k, -1, fire=f, col=(100, 66, 40), sailc=(190, 70, 60) if k % 2 else (220, 206, 176))
        for k in range(12): u = clamp((t - q('whose sailors') - k * 0.15) / 1.0); x = 1000 + k * 72; (person(c, x + 60 * u, 700 - 130 * math.sin(u * math.pi) + 200 * u, 66, SIL, 1 - prog(u, 0.9, 0.1), walk=t * 2) if 0 < u < 1 else None)
    date_box(c, 'AD 941', 960, 160, fin(t, tr), 100)


def b25(c, t, dur, ctx):
    q = cuer(ctx, dur); th = q("And here's");
    with cam(c, t, dur, (1.0, 1.06)):
        text(c, 'GREEK FIRE', 960, 300 if t < th else 300, 190, 'black', 400, 'amber', alpha=fin(t, 0.1) * (1 - prog(t, th, 0.3))); flames(c, 420, 1500, 760, t, 1 - prog(t, th, 0.4), 150); a = fin(t, th)
        if a > 0:
            with at(c, 960, 560, 1, -2): rrect(c, -430, -420, 860, 840, 12, PAPY, a, shadow=True); text(c, 'RECIPE', 0, -300, 90, 'serif', 400, INK, alpha=a, shadow=False); [(circle(c, -340, -180 + k * 100, 12, INK, a), rect(c, -300, -212 + k * 100, lerp(-300, 340 - (k * 83 % 200), prog(t, th + 0.3 + k * 0.15, 0.3)), -156 + k * 100, (14, 14, 14), a)) for k in range(6)]
    stamp(c, 'RECIPE LOST', 960, 600, t, q('we have no idea'), 160, 'red', -10)


def b26(c, t, dur, ctx):
    q = cuer(ctx, dur); te = q('Emperor'); tc = q('and claimed')
    with cam(c, t, dur, (1.0, 1.06)):
        glow(c, 960, 420, 800, 'amber', 0.2); [rect(c, x, -100, x + 90, 960, (44, 70, 74)) for x in (160, 420, 1410, 1670)]; rect(c, -300, 940, W + 300, H + 300, (60, 44, 40)); fig(c, 700, 960, 620, (110, 56, 90), fin(t, 0.1), kind='crown', cloak=(80, 36, 66), arm=0.0); fig(c, 1180, 960, 440, (80, 60, 110), fin(t, 0.1), kind='crown', face=-1); p = pop(t, te + 0.6); (cloud(c, 1010, 330, 1.5 * p, 1, 'cream'), padlock(c, 1010, 340, 0.62 * p)) if p > 0 and t < tc else None
        a = fin(t, tc, 0.8)
        if a > 0:
            y = 300 + 14 * math.sin(t * 2); glow(c, 960, y, 420, 'cream', 0.5 * a); fig(c, 960, y + 170, 330, 'cream', a); [cpath(c, [('M', 960 + g * 20, y - 40), ('Q', 960 + g * 200, y - 190, 960 + g * 270, y - 30), ('Q', 960 + g * 170, y + 10, 960 + g * 24, y + 60), ('Z',)], 'cream', a * 0.9) for g in (-1, 1)]; roll(c, 960, y + 240, 190, 24, a, glow_=0.8)
    cap(c, 'NEVER REVEAL THE SECRET', t, te + 1.2, 130, 64, 'amber', 1, tc); date_box(c, '900s', 210, 170, fin(t, q('In the 900s')), 80); cap(c, '"AN ANGEL GAVE IT TO US"', t, tc + 0.4, 1010, 60, 'cream')


def b27(c, t, dur, ctx):
    q = cuer(ctx, dur); t8 = q('In 814'); tc = q("and still")
    with cam(c, t, dur, (1.0, 1.05)):
        a = 1 - prog(t, t8 - 0.1, 0.4)
        if a > 0:
            for k, (s, col) in enumerate((('MIXING', 'red'), ('HEATING', 'amber'), ('PUMPING', 'blue'), ('AIMING', 'green'))):
                u = prog(t, 0.6, 1.6, ease_io); sx = (-1, 1, -1, 1)[k]; sy = (-1, -1, 1, 1)[k]; x, y = lerp(960 + sx * 122, 260 + k * 466, u), lerp(520 + sy * 122, 420, u); rrect(c, x - 118, y - 118, 236, 236, 18, col, a); circle(c, x - sx * 118 * (1 - 2 * (k % 3 == 0) * 0), y, 32, 'panel', a); text(c, s, x, y + 14, 34, 'black', 400, INK, alpha=a, shadow=False); fig(c, 260 + k * 466, 1010, 340, (64, 92, 96), a * u, kind=('hood', 'hat', None, 'helmet')[k])
        b = fin(t, t8)
        if b > 0:
            sky(c, (60, 110, 130), (230, 206, 160), 760, b); rect(c, -300, 760, W + 300, H + 300, (130, 116, 76), b); x = 760 + 90 * prog(t, t8, dur - t8); rrect(c, x - 420, 640, 840, 180, 10, WOOD, b); [circle(c, x + g * 270, 840, 92, WOODD, b) or circle(c, x + g * 270, 840, 92, WOOD, b, 12) for g in (-1, 1)]
            [(rrect(c, x - 390 + (k % 12) * 64, 600 - (k // 12) * 46, 60, 38, 18, BRZ, b), circle(c, x - 372 + (k % 12) * 64, 619 - (k // 12) * 46, 12, (30, 20, 14), b)) for k in range(int(36 * prog(t, t8 + 0.4, 1.4)))]; line(c, x + 480, 850, x + 480, 250, WOODD, b, 12); poly(c, [(x + 486, 254), (x + 860, 280 + 10 * math.sin(t * 4)), (x + 860, 400 + 10 * math.sin(t * 4)), (x + 486, 390)], (120, 40, 44), b); text(c, 'BULGARIANS', x + 672, 345, 48, 'black', 400, 'cream', alpha=b, shadow=False); k = pop(t, tc); qmark(c, x, 330, 300 * k, 'red') if k > 0 else None
    cap(c, 'SPLIT INTO SECRETS', t, 0.3, 170, 72, 'amber', 1, t8); cap(c, '36 SIPHONS. NO CLUE.', t, tc, 150, 76, 'cream')


def b28(c, t, dur, ctx):
    q = cuer(ctx, dur); tm = q('Most scholars'); tn = q('something like')
    with cam(c, t, dur, (1.0, 1.05)):
        a = 1 - prog(t, tm - 0.1, 0.4)
        if a > 0: X = tlx(650, 1400); line(c, 180, 720, 1740, 720, 'muted', a, 8); [(line(c, X(y), 700, X(y), 740, 'muted', a, 5), text(c, str(y), X(y), 810, 48, 'sans', 800, 'muted', alpha=a)) for y in (672, 941, 1204)]; k = prog(t, 0.2, 2.0, ease_io); x = lerp(X(672), X(1204), k); f = 1 - prog(t, q('vanishes') - 0.1, 0.6); flame(c, x, 700, 190 * f, t, a) if f > 0.02 else None; smoke(c, x, 660, t, a * (1 - f), 9, 60, 3, (150, 150, 150)); text(c, 'VANISHES', X(1204), 330, 110, 'black', 400, 'cream', alpha=a * (1 - f))
        b = fin(t, tm)
        if b > 0:
            g = prog(t, tm + 0.3, 1.0); h = prog(t, q('mixed with') - 0.1, 0.9); pa = skia.Path(); [getattr(pa, m)(*z) for m, z in (('moveTo', (760, 220)), ('lineTo', (760, 900)), ('lineTo', (1160, 900)), ('lineTo', (1160, 220)))]; c.save(); c.clipRect(skia.Rect(766, 200, 1154, 896)); rect(c, 760, 900 - 330 * g, 1160, 900, (34, 26, 24), b); rect(c, 760, 570 - 190 * h, 1160, 570, (226, 150, 40), b * (h > 0)); c.restore(); c.drawPath(pa, P('cream', b, stroke=12)); glow(c, 960, 600, 420, FIRE, 0.4 * fin(t, tn)); tag(c, 'CRUDE OIL', 1400, 760, 56, 'cream', 'ink', b * g); tag(c, 'TREE RESIN', 1410, 500, 56, 'amber', 'ink', b * h); flames(c, 790, 1130, 384, t, fin(t, tn), 90) if t > tn else None
    cap(c, 'BEST GUESS, NOT PROOF', t, tm + 0.8, 1000, 62, 'cream')


def b29(c, t, dur, ctx):
    q = cuer(ctx, dur); tb = q('But in Alex'); tw_ = q('He wrote')
    with cam(c, t, dur, (1.0, 1.08)):
        k = prog(t, 0.2, max(1, tb - 0.4), ease_io); [fig(c, 260 + j * 350, 960, 460, (70, 84, 88), clamp(1.4 - k * 2.4 + j * 0.2) * (1 - prog(t, tb - 0.3, 0.3)), kind=('hood', 'crown', None, 'helmet', 'hood')[j]) for j in range(5)]; flame(c, 960, 760, lerp(420, 70, k), t); a = fin(t, tb)
        if a > 0:
            fig(c, 560, 1000, 560, (70, 96, 100), a, kind='scholar', arm=0.2); cpath(c, [('M', 850, 560), ('L', 1070, 560), ('Q', 1060, 680, 1010, 690), ('L', 910, 690), ('Q', 860, 680, 850, 560), ('Z',)], BRZ, a); [line(c, 960 + g * 100, 780, 960 + g * 84, 660, IRON, a, 10) for g in (-1, 1)]; smoke(c, 960, 540, t, a * 0.7, 7, 60, 3, (220, 224, 220)); u = prog(t, tw_, 1.0, ease_io)
            if u > 0: rrect(c, 1180, 330, 560 * u, 480, 8, PAPY, 1, shadow=True); c.save(); c.clipRect(skia.Rect(1180, 330, 1180 + 560 * u, 810)); circle(c, 1330, 480, 70, INK, 0.7, 6); line(c, 1330, 550, 1330, 640, INK, 0.7, 6); cog(c, 1560, 480, 70, 14, t * 0.5, (120, 90, 50), 0.8); [rect(c, 1220, 690 + j * 34, 1690 - j * 50, 700 + j * 34, INK, 0.4) for j in range(3)]; c.restore()
    cap(c, 'A SECRET KEPT TOO WELL', t, 0.3, 160, 68, 'amber', 1, tb); cap(c, 'ALEXANDRIA: THE OPPOSITE MISTAKE', t, tb + 0.2, 160, 62, 'cream')


# ---------------- 3. The steam engine nobody used ----------------
def b30(c, t, dur, ctx):
    q = cuer(ctx, dur); to = q('One of his'); td = q('describes')
    if t < to:
        G = medmap(c, (29.5, 32.6), kf(t, [(0, 13), (to, 20)], smooth), 1, hl={'eg': (206, 160, 92)}); pin(c, *G(29.92, 31.2), t, 'ALEXANDRIA', 1, 0.2, side='above', size=64); text(c, 'EGYPT', *G(29.4, 27.6), 80, 'serif', 400, INK, shadow=False); cap(c, 'HERO, 1ST CENTURY AD', t, 0.3, 980, 72, 'amber'); return
    with cam(c, t - to, dur - to, (1.0, 1.06)):
        glow(c, 960, 520, 900, 'amber', 0.2); table(c, 760, 800, 1000); fig(c, 420, 1010, 640, (70, 96, 100), 1, kind='scholar', arm=0.25, held='quill'); rrect(c, 640, 620, 560, 180, 8, PAPY, 1, shadow=True); text(c, 'PNEUMATICA', 920, 700, 64, 'serif', 400, INK, shadow=False); [rect(c, 690, 730 + k * 22, 1150 - k * 60, 738 + k * 22, INK, 0.35) for k in range(3)]
        for k, (s, x, y) in enumerate((('AIR', 960, 330), ('WATER', 1350, 420), ('STEAM', 1640, 640))):
            p = pop(t, max(td, q(('air', 'water', 'steam')[k]) - 0.1))
            if p > 0: yy = y + 12 * math.sin(t * 2 + k); circle(c, x, yy, 118 * p, 'panel'); circle(c, x, yy, 118 * p, 'amber', 1, 5); [cpath(c, [('M', x - 60, yy - 30 + j * 24), ('Q', x - 20, yy - 54 + j * 24, x + 10, yy - 30 + j * 24), ('Q', x + 40, yy - 10 + j * 24, x + 60, yy - 34 + j * 24)], ('cream', 'blue', 'muted')[k], 1, 8) for j in range(3)]; text(c, s, x, yy + 80, 38, 'black', 400, 'cream', shadow=False)


def b31(c, t, dur, ctx):
    q = cuer(ctx, dur); ts = q('Steam rushes'); tb = q('and blasts'); tn = q('And the ball')
    with cam(c, t, dur, (1.0, 1.05)):
        glow(c, 960, 480, 700, 'amber', 0.18); sp = kf(t, [(0, 0.0), (tb, 0.0), (tn, 2.0), (dur, 6.0)]); aeolipile(c, 960, 990, 1.5, 1, t, 0, 0) if t < tb else aeolipile(c, 960, 990, 1.5, 1, (t - tb) ** 1.5, 2.2, 1)
        if t > ts: [circle(c, 960 + g * 195, 990 - 400 - ((t * 170 + k * 45) % 270), 13, 'cream', 0.7) for g in (-1, 1) for k in range(6)]
        for s, x, y, tx, ty, t0 in (('HOLLOW BALL', 1520, 250, 1110, 290, q('a hollow')), ('BOILING WATER', 1530, 760, 1200, 700, q('a pot')), ('STEAM', 380, 560, 750, 520, ts), ('BENT NOZZLES', 380, 220, 800, 260, q('two bent'))): a = fin(t, t0); line(c, x + (170 if x < 960 else -190), y - 14, tx, ty, 'cream', a * 0.8, 5); tag(c, s, x, y, 52, 'amber', 'ink', a)


def b32(c, t, dur, ctx):
    q = cuer(ctx, dur); tf = q('It is the first'); tr = q('and replicas')
    with cam(c, t, dur, (1.0, 1.08)): glow(c, 520, 560, 600, 'amber', 0.25); aeolipile(c, 520, 960, 1.35, 1, t, 9)
    text(c, 'AEOLIPILE', 1330, 330, 130, 'black', 400, 'amber', alpha=fin(t, 0.3)); text(c, 'FIRST RECORDED', 1330, 530, 84, 'black', 400, 'cream', alpha=fin(t, tf)); text(c, 'STEAM ENGINE', 1330, 630, 96, 'black', 400, 'cream', alpha=fin(t, tf + 0.2)); check(c, 1040, 790, 80, p=prog(t, tr, 0.4)); text(c, 'replicas really spin', 1120, 812, 66, 'serif', 400, 'cream', align='left', alpha=fin(t, tr))


def b33(c, t, dur, ctx):
    q = cuer(ctx, dur); td = q('Drop in'); tl = q('it lands'); tt = q('the pan tips'); tw_ = q('and a measured'); k = prog(t, tt, 0.5, back) * (1 - prog(t, dur - 0.7, 0.4)); an = 0.32 * k
    with cam(c, t, dur, (1.0, 1.05)):
        glow(c, 900, 560, 700, 'amber', 0.16); cpath(c, [('M', 640, 200), ('L', 1180, 200), ('Q', 1260, 560, 1180, 900), ('L', 640, 900), ('Q', 560, 560, 640, 200), ('Z',)], CLAY, 1); cpath(c, [('M', 676, 236), ('L', 1144, 236), ('Q', 1214, 560, 1148, 864), ('L', 672, 864), ('Q', 606, 560, 676, 236), ('Z',)], (44, 34, 30)); rect(c, 660, 590, 1160, 864, (60, 140, 170), 0.9); rrect(c, 700, 186, 130, 28, 6, INK)
        px, py = 960, 440; ca, sa = math.cos(-an), math.sin(-an); L = lambda d: (px + d * ca, py + d * sa * (1)); a0, a1 = (px - 190 * math.cos(an), py + 190 * math.sin(an)), (px + 150 * math.cos(an), py - 150 * math.sin(an)); line(c, *a0, *a1, BRZ, 1, 16); circle(c, px, py, 18, BRZD); line(c, px, py, px, 260, BRZD, 1, 10); rrect(c, a0[0] - 70, a0[1] + 20, 140, 16, 6, BRZ); line(c, a0[0], a0[1], a0[0] - 60, a0[1] + 24, BRZ, 1, 5); line(c, a0[0], a0[1], a0[0] + 60, a0[1] + 24, BRZ, 1, 5); line(c, *a1, a1[0], 760 - 60 * k, BRZD, 1, 8); rrect(c, a1[0] - 36, 760 - 60 * k, 72, 40, 6, BRZD)
        cx, cy = (765, lerp(60, 190, prog(t, td, 0.5, ease_in))) if t < tl else (a0[0], min(a0[1] + 4, lerp(190, a0[1] + 4, prog(t, tl, 0.4, ease_in)))); circle(c, cx, cy, 28, 'amber', 1 if t > td - 0.3 else 0); circle(c, cx, cy, 18, 'gold', 1 if t > td - 0.3 else 0, 4)
        rrect(c, 1140, 800, 170, 40, 10, BRZ); f = prog(t, tw_ - 0.1, 0.3) * (1 - prog(t, dur - 0.6, 0.3)); (rect(c, 1284, 836, 1306, 836 + 150 * f, 'blue'), [circle(c, 1295 + math.sin(j * 2) * 30, 990 - ((t * 200 + j * 20) % 40), 7, 'blue') for j in range(7)]) if f > 0 else None; cpath(c, [('M', 1210, 960), ('Q', 1295, 1040, 1380, 960), ('Z',)], BRZD)
    text(c, 'COIN', 1560, 330, 110, 'black', 400, 'amber', alpha=fin(t, 0.8)); text(c, 'OPERATED', 1560, 430, 88, 'black', 400, 'amber', alpha=fin(t, 0.9)); text(c, '1st century AD', 1560, 510, 54, 'serif', 400, 'cream', alpha=fin(t, 1.1))


def b34(c, t, dur, ctx):
    q = cuer(ctx, dur); th = q('The heated'); tp = q('which got'); td = q('and swung'); w_ = prog(t, th, max(1, tp - th + 0.4), smooth); o = prog(t, tp + 0.2, max(1.0, dur - tp - 1.0), ease_io)
    with cam(c, t, dur, (1.0, 1.05)):
        sky(c, (30, 74, 92), (226, 176, 120), 700); soil(c, 640, [(60, (170, 150, 110)), (600, SOIL)]); poly(c, [(960, 250), (1240, 110), (1700, 110), (1760, 250)], MARBLE) if False else None; rect(c, 1080, 240, 1760, 660, (54, 48, 46)); poly(c, [(1040, 250), (1420, 100), (1800, 250)], MARBLE); [column(c, x, 660, 420, 62) for x in (1100, 1740)]; glow(c, 1420, 480, 330, 'amber', 0.7 * o); rect(c, 1160, 290, 1680, 660, lerp_col((40, 30, 26), (255, 206, 110), o)); fig(c, 1420, 655, 250, (120, 80, 30), o)
        for g in (-1, 1): ww = 260 * (1 - 0.82 * o); x0 = 1160 if g < 0 else 1680 - ww; rect(c, x0, 290, x0 + ww, 660, WOOD); rect(c, x0 + 8, 306, x0 + ww - 8, 644, None or shade(WOOD, 0.8)); circle(c, x0 + (ww - 22 if g < 0 else 22), 480, 9, 'gold')
        rrect(c, 330, 520, 260, 130, 8, MARBLE); rrect(c, 300, 500, 320, 30, 6, shade(MARBLE, 0.9)); flames(c, 360, 560, 500, t, 1, 80); line(c, 460, 650, 460, 770, BRZD, 1, 26); circle(c, 460, 850, 120, BRZ); circle(c, 460, 850, 100, (40, 30, 26)); c.save(); pa = skia.Path(); pa.addCircle(460, 850, 98); c.clipPath(pa, True); rect(c, 340, lerp(800, 900, w_), 600, 980, (60, 150, 190)); c.restore(); polyline(c, [(540, 890), (700, 890), (700, 740), (820, 740), (820, 770)], BRZD, 1, 20); [poly(c, [(x, 730), (x + 20, 740), (x, 750)], 'blue') for x in (720 + (t * 80 % 60),)] if 0 < w_ < 1 else None
        by = 800 + 130 * o; cpath(c, [('M', 760, by), ('L', 880, by), ('L', 864, by + 110), ('L', 776, by + 110), ('Z',)], IRON); rect(c, 772, by + 100 - 80 * w_, 868, by + 104, (60, 150, 190)); line(c, 820, by, 820, by - 40, 'cream', 1, 6); polyline(c, [(790, by), (1000, 700), (1250, 720), (1250, 660)], (206, 170, 110), 1, 7); polyline(c, [(1000, 700), (1600, 730), (1600, 660)], (206, 170, 110), 1, 7); [circle(c, x, y, 26, WOODD) or circle(c, x, y, 26, 'gold', 1, 5) for x, y in ((1000, 700),)]
    for s, x, y, t0 in (('1  FIRE HEATS AIR', 330, 380, th), ('2  AIR PUSHES WATER', 560, 1030, th + 1.0), ('3  WEIGHT PULLS ROPES', 1240, 850, tp)): tag(c, s, x, y, 42, 'amber', 'ink', fin(t, t0))
    cap(c, 'AUTOMATIC TEMPLE DOORS', t, 0.3, 70, 52, 'cream')


def cart(c, x, y, s=1.0, a=1.0, w_=0.0, ang=0.0):
    with at(c, x, y, s):
        rrect(c, -210, -60, 420, 40, 8, WOOD, a); [circle(c, g * 140, 0, 56, WOODD, a) or circle(c, g * 140, 0, 56, BRZ, a, 8) or [line(c, g * 140, 0, g * 140 + math.cos(ang + k * 1.57) * 50, math.sin(ang + k * 1.57) * 50, BRZ, a, 7) for k in range(4)] for g in (-1, 1)]
        [line(c, z, -60, z, -330, WOODD, a, 16) for z in (-170, 170)]; poly(c, [(-210, -330), (0, -420), (210, -330)], MARBLE, a); rect(c, -170, -210, 170, -196, WOOD, a); [fig(c, -90 + k * 90, -210, 100, (180, 90, 60) if k % 2 else (60, 110, 130), a, arm=-0.6 + 0.5 * math.sin(ang * 2 + k)) for k in range(3)]; rrect(c, -36, -180 + 90 * w_, 72, 44, 6, IRON, a); line(c, 0, -196, 0, -180 + 90 * w_, 'cream', a, 5); line(c, 0, -136 + 90 * w_, 140, 0, 'cream', a, 4)


def b35(c, t, dur, ctx):
    q = cuer(ctx, dur); tm = q('A string'); tc = q('Change how')
    with cam(c, t, dur, (1.0, 1.04)):
        glow(c, 960, 560, 800, 'amber', 0.15); rect(c, -300, 800, W + 300, H + 300, (60, 46, 38)); x = 960 if t < tm else kf(t, [(tm, 960), (tm + 1.6, 1320), (tm + 2.0, 1320), (tc - 0.2, 760), (tc + 1.2, 760), (tc + 2.4, 1400), (dur, 900)], ease_io); cart(c, x, 744, 1.25, 1, prog(t, 0.8, dur), (x - 960) / 70)
        polyline(c, [(960, 850), (1320, 850), (1320, 880), (760, 880)], 'amber', 0.6, 6, prog(t, tm, max(1, tc - tm - 0.3), lambda z: clamp(z)), dash=[14, 12]); polyline(c, [(760, 930), (1400, 930), (1400, 960), (900, 960)], 'blue', 0.8, 6, prog(t, tc + 1.2, 2.4), dash=[14, 12])
        a = fin(t, tm + 0.4); c.save(); c.translate(0, 70); circle(c, 330, 380, 190, 'panel', a); circle(c, 330, 380, 190, 'amber', a, 5); line(c, 180, 380, 480, 380, WOOD, a, 50); alt = t > tc; [line(c, 210 + k * 26, 352 if (k % 2 or not alt) else 408, 226 + k * 26, 408 if (k % 2 or not alt) else 352, 'cream', a * (1 if (not alt or (t - tc) * 6 > k) else 0.2), 7) for k in range(10)]; [circle(c, 236 + k * 90, 350, 9, 'red', a) for k in range(3)]; text(c, 'string on the axle', 330, 640, 44, 'sans', 700, 'cream', alpha=a); c.restore()
    cap(c, 'A 10-MINUTE ROBOT THEATER', t, 0.4, 140, 66, 'cream', 1, tc); slamtext(c, 'A PROGRAM MADE OF STRING', t, tc, 160, 92, 'amber')


def b36(c, t, dur, ctx):
    q = cuer(ctx, dur); ts = q("So here's"); tw_ = q("Why didn't")
    with cam(c, t, dur, (1.0, 1.05)):
        a = 1 - prog(t, tw_ - 0.1, 0.4)
        if a > 0: cart(c, 520, 880, 1.25, a, 0.4, t); aeolipile(c, 1420, 960, 1.1, a, t, 7); p = pop(t, ts); qmark(c, 960, 540, 460 * p, 'amber', a) if p > 0 else None; cap(c, 'ONE OF THE FIRST PROGRAMMABLE MACHINES?', t, 0.4, 160, 54, 'cream', a)
        b = fin(t, tw_)
        if b > 0: sky(c, (90, 140, 150), (240, 206, 150), 820, b); sun(c, 1500, 640, 80, b); v03.roman_skyline(c, 960, 830, 1.0, b, (70, 60, 60)) if hasattr(v03, 'roman_skyline') else skyline(c, -100, 2000, 830, b, (70, 60, 60)); rect(c, -300, 828, W + 300, H + 300, (70, 60, 60), b); [(p := P('cream', b * 0.7, stroke=6), p.setPathEffect(skia.DashPathEffect.Make([14, 12], t * 12)), c.drawRect(skia.Rect(x, 380, x + 70, 820), p)) for x in (420, 1240, 1600)]
    cap(c, 'WHY NO INDUSTRIAL REVOLUTION?', t, tw_, 200, 72, 'amber')


def b37(c, t, dur, ctx):
    q = cuer(ctx, dur); tb = q("And Hero's"); tr = q('until the')
    with cam(c, t, dur, (1.0, 1.05)):
        a = 1 - prog(t, tb - 0.1, 0.4)
        if a > 0:
            glow(c, 960, 480, 800, 'amber', 0.3 * a); rect(c, -300, 860, W + 300, H + 300, (76, 46, 44), a); cpath(c, [('M', 760, 700), ('L', 1160, 700), ('Q', 1130, 780, 1000, 790), ('L', 1000, 860), ('L', 920, 860), ('L', 920, 790), ('Q', 790, 780, 760, 700), ('Z',)], MARBLE, a); [cpath(c, [('M', 960, 640), ('Q', 960 + g * (60 + j * 40), 520, 960 + g * (90 + j * 50), 700)], 'blue', a * 0.8, 8) for g in (-1, 1) for j in range(2)]; y = 560 + 8 * math.sin(t * 8); oval(c, 960, y, 62, 38, GOLDC, a); circle(c, 1012, y - 36, 26, GOLDC, a); poly(c, [(1034, y - 42), (1064, y - 34), (1034, y - 26)], 'red', a); poly(c, [(904, y), (850, y - 26), (850, y + 22)], GOLDC, a); notes(c, t, 1070, 500, 1500, 260, 6, a); [fig(c, x, 980, 420, (90, 60, 70) if k % 2 else (56, 88, 96), a, arm=-0.5 + 0.4 * abs(math.sin(t * 7 + k)), face=1 if x < 960 else -1, kind='laurel' if k in (1, 4) else None) for k, x in enumerate((230, 430, 610, 1310, 1500, 1700))]
        b = fin(t, tb)
        if b > 0:
            li = prog(t, tr, 0.8); glow(c, 760, 620, 500, 'amber', 0.6 * li); [roll(c, 560 + (k % 4) * 150 - (k // 4) * 0 + (k // 4) * 74, 800 - (k // 4) * 70, 260, 34, b, 0, col=lerp_col((120, 112, 96), PAPY, li)) for k in range(9) if (k % 4) < 4 - k // 4]; [line(c, 460, 480, 460 + math.cos(z) * 420, 480 + math.sin(z) * 420, 'cream', 0.4 * b * (1 - li), 3) for z in (0.1, 0.4, 0.7, 1.0, 1.3)]; [cpath(c, [('M', 460 + math.cos(0.1) * r_, 480 + math.sin(0.1) * r_), ('Q', 460 + math.cos(0.7) * r_ * 0.86, 480 + math.sin(0.7) * r_ * 0.86, 460 + math.cos(1.3) * r_, 480 + math.sin(1.3) * r_)], 'cream', 0.4 * b * (1 - li), 3) for r_ in (120, 210, 300, 390)]; yv = int(lerp(100, 1500, prog(t, tb + 0.3, max(1, tr - tb), lambda z: clamp(z)))); text(c, f'AD {yv}', 1400, 620, 170, 'black', 400, 'amber', alpha=b)
    cap(c, 'BUILT TO AMAZE, NOT TO WORK', t, q('They were'), 150, 64, 'amber', 1, tb); cap(c, 'BARELY COPIED FOR CENTURIES', t, tb, 180, 64, 'cream')


def b38(c, t, dur, ctx):
    q = cuer(ctx, dur); tm = q("That's more")
    with cam(c, t, dur, (1.0, 1.05)):
        sky(c, (90, 130, 136), (226, 206, 160), 700); rect(c, -300, 700, W + 300, H + 300, (96, 112, 70)); poly(c, [(1120, 700), (1300, 700), (1300, 1200), (1120, 1200)], (34, 28, 26)); rect(c, 520, 300, 860, 710, (156, 76, 56)); [rect(c, 520, 330 + k * 40, 860, 333 + k * 40, (116, 54, 40)) for k in range(10)]; poly(c, [(500, 300), (690, 210), (880, 300)], (80, 60, 56)); rect(c, 420, 240, 500, 710, (130, 64, 48)); smoke(c, 460, 230, t, 0.9, 10, 60, 3, (90, 90, 92), 60); rrect(c, 640, 520, 100, 190, 40, (50, 36, 32)); an = 0.16 * math.sin(t * 1.8); cx, cy = 880, 350
        L = lambda d: (cx + math.cos(an) * d, cy + math.sin(an) * d); line(c, *L(-240), *L(330), WOODD, 1, 40); circle(c, cx, cy, 22, 'gold'); x, y = L(330); line(c, x, y, 1210, 760 + 330 * math.sin(an), IRON, 1, 12); rrect(c, 1170, 760 + 330 * math.sin(an), 80, 260, 8, IRON); rect(c, 1124, 960, 1296, 1200, (50, 110, 140)); [circle(c, 1330 + k * 40 + (t * 60 % 40), 712 + k * 4, 12, 'blue') for k in range(6)]; date_box(c, '1712', 1560, 210, fin(t, q('in 1712') - 0.2), 110); tag(c, "NEWCOMEN'S ENGINE", 700, 780, 50, 'cream', 'ink', fin(t, 0.4))
    a = fin(t, tm); rrect(c, 300, 860, 1320, 170, 24, 'ink', 0.85 * a); line(c, 380, 930, lerp(380, 1540, prog(t, tm, 1.0)), 930, 'amber', a, 9); text(c, 'HERO', 400, 1000, 44, 'sans', 800, 'cream', alpha=a); text(c, '1712', 1520, 1000, 44, 'sans', 800, 'cream', alpha=a); text(c, '1,600+ YEARS', 960, 1005, 76, 'black', 400, 'amber', alpha=a)


def b39(c, t, dur, ctx):
    q = cuer(ctx, dur); tb = q('But in the')
    with cam(c, t, dur, (1.0, 1.08)):
        a = 1 - prog(t, tb - 0.1, 0.5)
        if a > 0: aeolipile(c, 960, 960, 1.3, a, 2.6 * (1 - math.exp(-t)), 3, 1 - prog(t, 0, 2)); [circle(c, 700 + z[0] * 520, 200 + ((z[1] * 700 + t * 60) % 700), 4, (170, 160, 140), 0.6 * a) for z in rng(2).random((60, 2))]
        b = fin(t, tb, 0.6)
        if b > 0: medmap(c, (58, 22), 5.0, b * 0.55, hl={'in': (150, 110, 60), 'sy': (150, 110, 60)}); rect(c, -300, -300, W + 300, H + 300, (8, 20, 26), 0.45 * b); blade(c, lerp(2500, 930, prog(t, tb, 1.1, ease_out)), 560, 1350, b, -8, t)
    cap(c, 'LOST TO INDIFFERENCE', t, 0.2, 170, 70, 'cream', 1, tb); cap(c, 'THE BLADE THAT BECAME A LEGEND', t, tb + 0.6, 950, 66, 'amber')


# ---------------- 4. The swords no one could copy ----------------
def scarf(c, x, y, s=1.0, a=1.0, cut=0.0, t=0):
    for g in ((-1, 1) if cut > 0 else (0,)):
        with at(c, x + g * 150 * cut, y + 120 * cut, s, 8 * math.sin(t * 2) + g * 24 * cut):
            x0, x1 = (-190, 190) if g == 0 else ((-190, 0) if g < 0 else (0, 190)); pts = [(k, -44 + math.sin(k * 0.03 + t * 3) * 14) for k in range(x0, x1 + 1, 19)] + [(k, 44 + math.sin(k * 0.03 + t * 3 + 0.6) * 14) for k in range(x1, x0 - 1, -19)]; poly(c, pts, (190, 50, 70), a); polyline(c, [(k, math.sin(k * 0.03 + t * 3 + .3) * 14) for k in range(x0, x1 + 1, 19)], (230, 110, 120), a, 6)


def b40(c, t, dur, ctx):
    q = cuer(ctx, dur); tb = q('Blades covered'); ts = q('said to')
    if t < tb:
        with cam(c, t, tb, (1.0, 1.08)):
            sky(c, (120, 80, 60), (240, 180, 100), 760); sun(c, 960, 640, 110); rect(c, -300, 760, W + 300, H + 300, (150, 104, 60)); fig(c, 620, 960, 480, (50, 54, 60), 1, kind='helmet', cloak=(200, 196, 186), arm=-0.5); line(c, 790, 580, 900, 380, SILVER, 1, 16); poly(c, [(520, 610), (640, 610), (630, 760), (580, 810), (530, 760)], (210, 206, 196)); line(c, 580, 620, 580, 790, 'red', 1, 14); line(c, 530, 680, 634, 680, 'red', 1, 14); fig(c, 1320, 960, 490, (60, 40, 34), 1, kind='turban', cloak=(40, 90, 80), face=-1, arm=-0.6); blade(c, 1090, 470, 330, 1, 196, t)
        return
    with cam(c, t - tb, dur - tb, (1.0, 1.1)):
        glow(c, 960, 620, 800, 'cream', 0.12); cu = prog(t, ts + 1.4, 1.2, ease_out); blade(c, 930, 640, 1500, 1, -2, t); (scarf(c, 1000, lerp(-100, 560, prog(t, ts - 0.2, 1.5, lambda z: clamp(z))), 1.4, 1, cu, t) if t > ts - 0.2 else None)
    cap(c, 'A PATTERN LIKE FLOWING WATER', t, tb, 170, 64, 'amber', 1, ts); cap(c, 'SLICES FALLING SILK?', t, ts, 170, 72, 'cream')


def b41(c, t, dur, ctx):
    q = cuer(ctx, dur); tv = q('The metallurgist'); tp = q('But the pattern')
    with look(c, kf(t, [(0, 1.0), (tp - 0.2, 1.0), (dur, 2.2)], ease_io), 960, 620): blade(c, 930, 640, 1500, 1, -2, t if t > tp else 0); a = 1 - prog(t, tp - 0.2, 0.4); scarf(c, 1000, 560, 1.4, a, 0.7, 0) if a > 0 else None
    stamp(c, 'LEGEND', 960, 440, t, q('is a legend') - 0.1, 200, 'red', -10, 1 - prog(t, tp - 0.2, 0.3)); name_card(c, 960, 170, 'JOHN VERHOEVEN', fin(t, tv) * (1 - prog(t, tp, 0.3)), 'metallurgist: the scarf test is "unreliable"', size=54); cap(c, 'THE PATTERN IS REAL', t, tp, 170, 90, 'amber')


def b42(c, t, dur, ctx):
    q = cuer(ctx, dur); ti = q('It started'); tc = q('small cakes'); tk = q('about two'); th = q('unusually')
    if t < tc:
        G = medmap(c, (57.5, 23.5), kf(t, [(0, 3.5), (tc, 3.8)], smooth), 1, hl={'in': (196, 150, 80), 'lk': (196, 150, 80), 'sy': (150, 130, 90)}); d = G(36.3, 33.5); i = G(78, 13); p = prog(t, ti, max(1.4, tc - ti - 0.3), ease_io); polyline(c, [i, G(66, 13), G(56, 22), G(50, 28), d], 'cream', 0.9, 7, p, dash=[16, 13]); x, y = mover([i, G(66, 13), G(56, 22), G(50, 28), d], p); ship(c, x, y, 120, fin(t, ti), t, dir=-1); pin(c, *d, t, 'DAMASCUS', 1, 0.1, side='above', size=52); cross(c, d[0], d[1], 90, 'red', 1, prog(t, 0.9, 0.4)); pin(c, *i, t, 'INDIA + SRI LANKA', 1, ti, side='below', size=52); return
    with cam(c, t - tc, dur - tc, (1.0, 1.06)):
        glow(c, 520, 700, 600, FIRE, 0.5); cpath(c, [('M', 200, 940), ('Q', 200, 420, 520, 400), ('Q', 840, 420, 840, 940), ('Z',)], (110, 74, 54)); cpath(c, [('M', 330, 940), ('Q', 330, 620, 520, 610), ('Q', 710, 620, 710, 940), ('Z',)], (255, 130, 40)); flames(c, 350, 690, 940, t, 1, 90); cpath(c, [('M', 440, 760), ('L', 600, 760), ('L', 570, 900), ('L', 470, 900), ('Z',)], (150, 90, 60)); oval(c, 520, 760, 80, 18, (255, 230, 150))
        for k in range(3): p = pop(t, tc + 0.3 + k * 0.3); x = 1060 + k * 270; (oval(c, x + 8, 742, 120 * p, 52 * p, 'black', 0.35), rect(c, x - 118 * p, 690, x + 118 * p, 730, STEELD), oval(c, x, 730, 118 * p, 48 * p, STEELD), oval(c, x, 690, 118 * p, 48 * p, STEEL), oval(c, x, 688, 80 * p, 30 * p, shade(STEEL, 1.15))) if p > 0 else None
        text(c, 'WOOTZ', 1330, 330, 190, 'black', 400, 'amber', alpha=fin(t, tc)); tag(c, 'ABOUT 2 KG', 1330, 460, 64, 'cream', 'ink', fin(t, tk)); tag(c, 'HIGH CARBON', 1330, 900, 64, 'amber', 'ink', fin(t, th))


def b43(c, t, dur, ctx):
    q = cuer(ctx, dur); tc = q('hard carbide'); tp = q('Polish'); ph = (t * 1.2) % 1; lift = math.sin(clamp((ph - 0.05) / 0.95) * math.pi); al = prog(t, tc, max(1.5, tp - tc), smooth)
    with cam(c, t, dur, (1.0, 1.05)):
        a = 1 - prog(t, tp, 0.5)
        if a > 0:
            glow(c, 480, 640, 460, FIRE, 0.5 * a); rrect(c, 380, 860, 220, 120, 10, WOODD, a); anvil(c, 490, 870, 1.25, a); rrect(c, 270, 660, 440, 30, 10, (255, 130, 40), a)
            with at(c, 940, 700 - 90 * lift, 0.86, 38 * lift): line(c, 0, 0, -470, -40, WOOD, a, 26); rrect(c, -580, -110, 120, 150, 14, (110, 118, 124), a)
            circle(c, 1400, 540, 340, (60, 66, 74), a); c.save(); pa = skia.Path(); pa.addCircle(1400, 540, 338); c.clipPath(pa, True); r = rng(8).random((230, 3))
            for z in r: x, y = 1050 + z[0] * 700, 200 + z[1] * 680; yy = round((y - 200) / 85) * 85 + 200 + math.sin(x * 0.012) * 22 + (z[2] - .5) * 16; circle(c, x + (1 - al) * 6 * math.sin(t * 3 + x), lerp(y, yy, al), 7, 'cream', a)
            c.restore(); circle(c, 1400, 540, 340, 'cream', a, 12); line(c, 700, 660, 1070, 580, 'cream', a * 0.5, 4); tag(c, 'CARBIDE PARTICLES', 1400, 960, 50, 'amber', 'ink', a * fin(t, tc))
        b = fin(t, tp, 0.6); blade(c, 930, 600, 1500, b, -4, t, pattern=prog(t, tp + 0.3, 1.4)) if b > 0 else None
    cap(c, 'HEAT. HAMMER. REPEAT.', t, 0.3, 140, 66, 'cream', 1, tc); cap(c, 'THE BANDS LINE UP', t, tc + 0.6, 140, 66, 'amber', 1, tp); cap(c, 'POLISH, ETCH, AND THERE IT IS', t, tp + 0.2, 200, 66, 'amber')


def tubes(c, x, y, s, a=1.0, t=0, n=5):
    """Honeycomb-walled nanotubes."""
    for k in range(n):
        with at(c, x + (k - (n - 1) / 2) * 30 * s, y + (k - (n - 1) / 2) * 78 * s, s, -24 + 6 * math.sin(t + k)):
            rrect(c, -260, -28, 520, 56, 28, (40, 70, 84), a); oval(c, 260, 0, 12, 28, (16, 34, 42), a)
            for j in range(18): [c.drawPath(path([(-240 + j * 28 + math.cos(m * 1.047) * 13, (i - 0.5) * 24 + (6 if j % 2 else -6) + math.sin(m * 1.047) * 13) for m in range(6)]), P((130, 220, 220), a * 0.9, stroke=3)) for i in range(2)]


def b44(c, t, dur, ctx):
    q = cuer(ctx, dur); tm = q('under an electron'); tn = q('carbon nanotubes') - 0.2; st = 0 if t < tm else 1 if t < q('Their paper') else 2 if t < tn else 3
    with cam(c, t, dur, (1.0, 1.05)):
        microscope(c, 400, 960, 2.4); blade(c, 430, 775, 400, 1, 0, t); circle(c, 1270, 560, 380, (22, 34, 40)); c.save(); pa = skia.Path(); pa.addCircle(1270, 560, 376); c.clipPath(pa, True); T0 = (0, tm, q('Their paper'), tn)[st]; z = 1 + 0.5 * clamp((t - T0) / 3)
        with at(c, 1270, 560, z):
            if st <= 1: blade(c, 0, 0, (900, 2600)[st], 1, -6, t)
            elif st == 2: [cpath(c, [('M', -420, -400 + k * 60), ('Q', -100, -460 + k * 60, 0, -400 + k * 60), ('Q', 160, -340 + k * 60, 420, -400 + k * 60)], STEELD if k % 2 else (206, 214, 220), 1, 30) for k in range(15)]
            else: full(c, (14, 26, 32)); tubes(c, 0, 0, 0.92, 1, t)
        c.restore(); circle(c, 1270, 560, 380, 'cream', 1, 14)
    date_box(c, '2006', 230, 170, fin(t, 0.1), 90); name_card(c, 1270, 110, 'PETER PAUFLER', fin(t, q('Peter')) * (1 - prog(t, tn, 0.3)), 'Dresden team', size=44); cap(c, 'CARBON NANOTUBES?', t, tn, 130, 90, 'amber')


def b45(c, t, dur, ctx):
    q = cuer(ctx, dur); th = q('Here they')
    with cam(c, t, dur, (1.0, 1.05)):
        for k in range(2): a = fin(t, 0.1 if k == 0 else th - 0.1); x = 490 + k * 940; rrect(c, x - 390, 200, 780, 720, 26, 'panel' if k == 0 else (54, 46, 46), a, shadow=True); (flask(c, x, 690, 1.7, a), tubes(c, x, 370, 0.62, a, t, 3)) if k == 0 else (blade(c, x - 20, 700, 640, a, -8, t), tubes(c, x, 430, 0.62, a, t, 3)); text(c, ('MODERN LAB', '1600s SWORD')[k], x, 880, 56, 'black', 400, 'cream', alpha=a)
        s, al = slam(t, th + 1.0); text(c, '=', 960, 620, 200 * s, 'black', 400, 'amber', alpha=al); k = pop(t, q('possibly')); text(c, '?', 960, 450, 170 * k, 'black', 400, 'red') if k > 0 else None


def b46(c, t, dur, ctx):
    q = cuer(ctx, dur); T = [q('Verhoeven'), q('and other'), q('So treat')]
    with cam(c, t, dur, (1.0, 1.05)):
        for k in range(3):
            x = 380 + k * 580; scientist(c, x, 1010, 440, 1); p = pop(t, T[k])
            if p > 0:
                with at(c, x, 390, p):
                    rrect(c, -240, -160, 480, 290, 40, 'cream', 1, shadow=True); poly(c, [(-20, 126), (40, 126), (0, 190)], 'cream')
                    if k == 0: [rrect(c, -130 + j * 70, -110 + (j % 2) * 30, 34, 120, 17, STEELD) for j in range(4)]; text(c, 'JUST RODS?', 0, 100, 52, 'black', 400, INK, shadow=False)
                    elif k == 1: [circle(c, (z[0] - .5) * 260, -90 + z[1] * 110, 5 + 9 * z[2], (110, 80, 50)) for z in rng(5).random((22, 3))]; text(c, 'CONTAMINATION?', 0, 100, 40, 'black', 400, INK, shadow=False)
                    else: qmark(c, 0, -60, 150, 'red'); text(c, 'NOT CLOSED', 0, 100, 52, 'black', 400, INK, shadow=False)
    cap(c, 'STILL DEBATED', t, T[2] + 0.4, 130, 80, 'amber')


def b47(c, t, dur, ctx):
    q = cuer(ctx, dur); tb = q('The best'); X = tlx(900, 1800, 200, 1640)
    with cam(c, t, dur, (1.0, 1.05)):
        line(c, 200, 740, 1760, 740, 'muted', 1, 8); [(line(c, X(y), 720, X(y), 760, 'muted', 1, 5), text(c, str(y), X(y), 830, 52, 'sans', 800, 'muted' if y != 1750 else 'amber')) for y in (900, 1200, 1500, 1750)]; d = prog(t, q('around 1750') - 0.2, 0.7)
        for k in range(7): x = X(930 + k * 136); a = fin(t, 0.1 + k * 0.12); f = d if k == 6 else 0; blade(c, x, 590, 270, a * (1 - f), -62, t, 1); (blade(c, x, 590, 270, 0.25 * f, -62, 0, 0, False, (110, 110, 110)) if f else None)
        glow(c, X(1750), 640, 260, 'red', 0.4 * d)
    slamtext(c, 'THE SECRET DIES', t, q('around 1750'), 260, 130, 'amber'); cap(c, 'WHY WAS IT LOST?', t, 0.1, 240, 80, 'cream', 1, q('around 1750') - 0.1)


def b48(c, t, dur, ctx):
    q = cuer(ctx, dur); tv = q('vanadium'); tp = q('as little'); ti = q('Their idea'); ts = q("and the smiths'")
    with cam(c, t, dur, (1.0, 1.05)):
        a = 1 - prog(t, ti - 0.1, 0.4)
        if a > 0: circle(c, 700, 580, 330, STEELD, a); circle(c, 700, 580, 306, STEEL, a); r = rng(6).random((160, 2)); [circle(c, 700 + math.cos(z[0] * 6.28) * 290 * z[1] ** .5, 580 + math.sin(z[0] * 6.28) * 290 * z[1] ** .5, 6, shade(STEEL, 0.8), a) for z in r]; g = fin(t, tv - 0.1); [(glow(c, x, y, 60, 'amber', a * g), circle(c, x, y, 13, 'amber', a * g)) for x, y in ((600, 480), (820, 520), (690, 700), (560, 640), (800, 700))]; text(c, 'VANADIUM', 1420, 480, 110, 'black', 400, 'amber', alpha=a * g); text(c, '40', 1420, 690, 200, 'black', 400, 'cream', alpha=a * fin(t, tp)); text(c, 'parts per million', 1420, 770, 56, 'sans', 700, 'cream', alpha=a * fin(t, tp))
        b = fin(t, ti)
        if b > 0:
            e = prog(t, q('ran out') - 0.3, 1.0); poly(c, [(60, 900), (420, 330), (780, 900)], (110, 90, 70), b); cpath(c, [('M', 320, 900), ('L', 320, 740), ('Q', 420, 640, 520, 740), ('L', 520, 900), ('Z',)], (24, 20, 20), b); [(poly(c, [(x - 30, 890), (x - 10, 850), (x + 26, 860), (x + 30, 890)], 'amber', b * (1 - e))) for x in (570, 640, 700)]; padlock(c, 420, 800, 0.8 * e, b) if e > 0.02 else None; maparrow(c, (800, 640), (1080, 640), prog(t, ti + 0.4, 0.8), 'cream' if e < 0.5 else 'red', b, 14, 0.12); cross(c, 940, 600, 100, 'red', b, prog(t, q('became unavailable') - 0.2, 0.5)); fig(c, 1240, 940, 480, SIL, b, arm=0.4 + 0.4 * math.sin(t * 6)); anvil(c, 1500, 940, 1.0, b); blade(c, 1520, 770, 520, b, 0, t, pattern=1 - prog(t, ts, 1.0), col=lerp_col(STEEL, (120, 120, 120), prog(t, ts, 1)))
    cap(c, 'THE ORE RAN OUT?', t, ti + 0.4, 180, 72, 'amber', 1, ts); cap(c, 'THE RECIPE STOPPED WORKING', t, ts + 0.4, 180, 66, 'cream'); name_card(c, 960, 130, 'VERHOEVEN + PENDRAY', fin(t, 0.1) * (1 - prog(t, ti, 0.3)), 'a metallurgist and a bladesmith', size=50)


def b49(c, t, dur, ctx):
    q = cuer(ctx, dur); te = q('Either way'); tr = q('before they')
    with cam(c, t, dur, (1.0, 1.05)):
        a = 1 - prog(t, te - 0.1, 0.4)
        if a > 0: d = prog(t, 0.6, max(1, te - 1.2), smooth); cpath(c, [('M', 300, 940), ('Q', 300, 380, 640, 360), ('Q', 980, 380, 980, 940), ('Z',)], (110, 74, 54), a); cpath(c, [('M', 440, 940), ('Q', 440, 600, 640, 590), ('Q', 840, 600, 840, 940), ('Z',)], lerp_col((255, 130, 40), (50, 36, 32), d), a); flames(c, 470, 810, 940, t, a * (1 - d), 120 * (1 - d) + 5); s, al = slam(t, q('disrupted') - 0.2)
        if a > 0 and al > 0:
            with at(c, 1360, 540, s, 6): rrect(c, -260, -330, 520, 660, 8, 'cream', a * al, shadow=True); text(c, 'FURNACES', 0, -200, 66, 'black', 400, INK, alpha=a * al, shadow=False); text(c, 'DISRUPTED', 0, -120, 66, 'black', 400, 'red', alpha=a * al, shadow=False); [rect(c, -200, -60 + k * 40, 200 - k * 30, -48 + k * 40, INK, 0.3 * a * al) for k in range(5)]; seal(c, 150, 230, 60, a * al)
        b = fin(t, te)
        if b > 0: k = clamp((t - te - 0.2) / max(1.2, tr - te)); calendar(c, 380, 540, 1.7, min(10, 1 + int(k * 9.99)), b, 'YEAR'); g = prog(t, tr, 1.2); blade(c, 1200, 560, 1050, b, -8, t, pattern=g, gleam=g > 0.9); glow(c, 1200, 560, 460, 'amber', 0.25 * g)
    cap(c, '1800s: COLONIAL RULE', t, 0.3, 1015, 66, 'cream', 1, te); cap(c, 'RECREATED', t, tr + 0.3, 180, 110, 'amber')


def b50(c, t, dur, ctx):
    q = cuer(ctx, dur); tb = q('But what'); tw_ = q('Because'); u = prog(t, tb - 0.2, 1.4, ease_in)
    with cam(c, t, dur, (1.0, 1.08)):
        blade(c, 930, 520, 1300, 1 - u, -6, t) if u < 1 else None; [circle(c, 400 + z[0] * 1100, lerp(480 + z[1] * 100, 930 + z[1] * 40, clamp(u * 1.4 - z[2] * .4)), 7, SAND1, clamp(u * 4)) for z in rng(4).random((190, 3))]; oval(c, 960, 990, 900, 90, SAND1, u); y = lerp(1300, 700, prog(t, tb + 0.9, 1.2, ease_out)); bjar(c, 960, y, 1.15) if u > 0.5 else None; oval(c, 960, 1010, 700, 60, SAND2, u * 0.7)
        if t > tb + 2.0 and t < tw_ + 0.6: s = 0.6 + 0.4 * math.sin(t * 24); poly(c, [(980, 180), (900, 320), (960, 320), (930, 420), (1040, 270), (976, 270), (1020, 180)], 'amber', s); glow(c, 960, 300, 220, 'amber', 0.6 * s)
        k = pop(t, tw_ + 0.7); qmark(c, 960, 280, 300 * k, 'red') if k > 0 else None
    cap(c, 'A LOST RECIPE CAN BE REBUILT', t, 0.2, 160, 64, 'cream', 1, tb); cap(c, 'FAMOUS FOR THE WRONG REASON', t, tw_, 1030, 60, 'amber')


# ---------------- 5. The battery that probably wasn't ----------------
def b51(c, t, dur, ctx):
    q = cuer(ctx, dur); tj = q('a small clay')
    if t < tj:
        G = medmap(c, (44.2, 33.2), kf(t, [(0, 26), (tj, 40)], smooth), 1, hl={'iq': (206, 164, 100)}); text(c, 'IRAQ', *G(42.6, 31.9), 100, 'serif', 400, INK, shadow=False); x, y = G(44.6, 33.1); pin(c, x, y, t, 'KHUJUT RABU', 1, 0.4, side='above', size=54); tag(c, 'near CTESIPHON', x + 40, y + 80, 46, 'cream', 'ink', fin(t, q('not far')), align='left'); date_box(c, '1936', 240, 180, fin(t, 0.1), 90); return
    with cam(c, t - tj, dur - tj, (1.0, 1.1)): soil(c, 640, [(90, SAND2), (500, SOIL)]); glow(c, 960, 520, 500, 'amber', 0.3); bjar(c, 960, 620, 1.2); [circle(c, 700 + z[0] * 520, 700 - z[1] * 300 - 60 * ((t + z[2]) % 1), 5, SAND1, 0.6) for z in rng(3).random((40, 3))]; x = 1210 + 60 * math.sin(t * 5); line(c, x, 560, x + 240, 380, WOOD, 1, 26); poly(c, [(x - 60, 610), (x + 10, 540), (x + 40, 580), (x - 26, 640)], (200, 180, 140))


def b52(c, t, dur, ctx):
    q = cuer(ctx, dur); ti = q('Inside was'); ta = q('held in'); tr = q('and inside that')
    with cam(c, t, dur, (1.0, 1.06)):
        glow(c, 960, 560, 700, 'amber', 0.16); bjar(c, 960, 570, 1.75, 1, cut=prog(t, ti - 0.3, 0.8)); a = fin(t, 0.4); line(c, 640, 170, 640, 972, 'amber', a, 9); [line(c, 612, y, 668, y, 'amber', a, 9) for y in (170, 972)]; text(c, '15 cm', 460, 600, 100, 'black', 400, 'amber', alpha=a)
        for s, x, y, tx, ty, t0, col in (('COPPER TUBE', 1530, 560, 1022, 560, ti, 'amber'), ('ASPHALT SEAL', 1530, 250, 1040, 222, ta, 'cream'), ('IRON ROD', 1530, 760, 966, 700, tr, 'muted')): b = fin(t, t0); line(c, x - 220, y - 16, tx, ty, 'cream', b, 5); circle(c, tx, ty, 10, 'cream', b); tag(c, s, x, y, 58, col, 'ink', b)


def b53(c, t, dur, ctx):
    q = cuer(ctx, dur); tv = q('an acid'); tw_ = q("you'd get"); tk = q('In 1938'); tg = q('perhaps for')
    with cam(c, t, dur, (1.0, 1.05)):
        ac = prog(t, tv - 0.2, 1.2); bjar(c, 560, 580, 1.55, 1, cut=1, acid=max(0.001, ac), plug=1 - prog(t, tv - 0.6, 0.3)); tag(c, 'VINEGAR?', 560, 1010, 54, (230, 210, 90), 'ink', ac)
        if t > tw_: s = 0.5 + 0.5 * math.sin(t * 22); [poly(c, [(585 + dx, 380 + dy), (560 + dx, 430 + dy), (578 + dx, 430 + dy), (564 + dx, 480 + dy), (606 + dx, 418 + dy), (584 + dx, 418 + dy)], 'amber', s) for dx, dy in ((0, 0), (-40, 160))]
        a = fin(t, tg - 0.3); pts = [(560, 200), (560, 130), (1300, 130), (1300, 330)]; polyline(c, pts, COPPER, a, 10, prog(t, tg - 0.3, 1.0)); [circle(c, *mover(pts, (t * 0.5 + k / 5) % 1), 11, 'amber', a) for k in range(5)]; g = prog(t, q('plating') - 0.1, 1.6); glow(c, 1300, 620, 360, 'amber', 0.6 * g); fig(c, 1300, 900, 560, lerp_col(SILVER, GOLDC, g), a, kind='laurel', accent=lerp_col((170, 176, 180), (255, 226, 140), g)); rrect(c, 1160, 900, 280, 70, 8, (90, 90, 94), a)
    name_card(c, 1560, 190, 'WILHELM KOENIG', fin(t, tk), '1938', size=50); cap(c, 'TWO METALS + A CONTAINER', t, 0.2, 90, 54, 'cream', 1, tv + 1);


def b54(c, t, dur, ctx):
    q = cuer(ctx, dur); tm = q('In 2005'); tr = q('and got');
    with cam(c, t, dur, (1.0, 1.04)):
        a = 1 - prog(t, tm - 0.1, 0.4)
        if a > 0:
            bjar(c, 460, 580, 1.25, a); cx, cy, R = 1200, 760, 400; pa = skia.Path(); pa.addArc(skia.Rect(cx - R, cy - R, cx + R, cy + R), 180, 180); pa.close(); c.drawPath(pa, P('cream', a)); [(line(c, cx + math.cos(z) * 370, cy + math.sin(z) * 370, cx + math.cos(z) * 320, cy + math.sin(z) * 320, INK, a, 7), text(c, str(k), cx + math.cos(z) * 270, cy + math.sin(z) * 270 + 20, 58, 'black', 400, INK, alpha=a, shadow=False)) for k in range(6) for z in [math.pi + k * math.pi / 5]]; v = 1.0 + 0.45 * math.sin(t * 1.6) if t > 0.8 else 1.0 * ease_out(t / 0.8); z = math.pi + v * math.pi / 5; line(c, cx, cy - 6, cx + math.cos(z) * 330, cy + math.sin(z) * 330, 'red', a, 13); circle(c, cx, cy, 34, INK, a); text(c, '1 TO 2 VOLTS', cx, 880, 90, 'black', 400, 'amber', alpha=a * fin(t, q('somewhere')))
        b = fin(t, tm)
        if b > 0: [bjar(c, 210 + k * 167, 760, 0.62, b * fin(t, tm + 0.2 + k * 0.1)) for k in range(10)]; [cpath(c, [('M', 210 + k * 167, 610), ('Q', 293 + k * 167, 540, 377 + k * 167, 610)], COPPER, b * fin(t, tm + 0.4 + k * 0.1), 8) for k in range(9)]; rrect(c, 600, 170, 720, 300, 24, (14, 20, 16), b, stroke=('muted', 6), shadow=True); text(c, f'{4.33 * prog(t, tr - 0.3, 1.3):.2f}', 890, 400, 220, 'mono', 700, (120, 255, 150), alpha=b, shadow=False); text(c, 'V', 1230, 400, 130, 'mono', 700, (120, 255, 150), alpha=b, shadow=False); cap(c, 'TEN REPLICAS, WIRED TOGETHER', t, tm + 0.3, 1000, 58, 'cream')


def b55(c, t, dur, ctx):
    q = cuer(ctx, dur); th = q("Here's why")
    with cam(c, t, dur, (1.0, 1.05)): k = 1 - 0.6 * prog(t, th, 0.3); text(c, 'ELECTRICITY?', 960, 470, 170, 'black', 400, 'amber', alpha=k); text(c, '4.33 VOLTS', 960, 650, 130, 'mono', 700, (120, 255, 150), alpha=k * (0.7 + 0.3 * math.sin(t * 8))); cross(c, 960, 540, 620, 'red', 0.9, prog(t, th, 0.5))
    slamtext(c, 'NOT SO FAST', t, th + 0.4, 960, 130, 'cream')


CHK = ('NO WIRES', 'NOTHING TO CONNECT TO', 'SEALED = DEAD', 'NO ELECTROPLATED OBJECTS')


def b56(c, t, dur, ctx):
    q = cuer(ctx, dur); T = [q('no wires'), q('the copper tube') + 0.6]
    with cam(c, t, dur, (1.0, 1.05)):
        c.save(); c.clipRect(skia.Rect(-100, 0, 1010, H));
        with look(c, 1.0, 960, 540): bjar(c, 500, 1010, 3.0, 1, cut=1)
        c.restore(); u = 0.5 + 0.5 * math.sin(t * 2); y = lerp(80, 300, u); p = P('red', 1, stroke=10); p.setPathEffect(skia.DashPathEffect.Make([22, 16], t * 30)); c.drawPath(path([(820, 40), (700, y * 0.5), (600, y)], close=False), p); cross(c, 596, y + 10, 50, 'red'); a = fin(t, T[1]); tag(c, 'SEAL COVERS THE COPPER', 500, 560, 50, 'amber', 'ink', a)
    checklist(c, 1060, 380, CHK[:2], [prog(t, z, 0.4) for z in T], size=52, gap=130); text(c, 'THE PROBLEMS', 1060, 250, 70, 'black', 400, 'amber', align='left', alpha=fin(t, 0.1))


def b57(c, t, dur, ctx):
    q = cuer(ctx, dur); T = [-1, -1, q('sealing the'), q('And no electro')]; ts = q('In tests')
    with cam(c, t, dur, (1.0, 1.04)):
        a = 1 - prog(t, T[3] - 0.1, 0.4)
        if a > 0:
            pl = prog(t, T[2], 0.5); bjar(c, 520, 600, 1.7, a, cut=1, acid=0.95, plug=pl); on = 1 - prog(t, T[2] + 0.5, 0.4); s = on * (0.6 + 0.4 * math.sin(t * 22)); [poly(c, [(545 + dx, 400 + dy), (516 + dx, 456 + dy), (536 + dx, 456 + dy), (522 + dx, 510 + dy), (568 + dx, 442 + dy), (544 + dx, 442 + dy)], 'amber', a * s) for dx, dy in ((0, 0), (-50, 180))]; glow(c, 520, 560, 360, 'amber', 0.5 * on * a); smoke(c, 520, 300, t, a * (1 - on), 6, 40, 3, (150, 150, 150)); tag(c, 'NO AIR, NO CURRENT', 520, 120, 54, 'red', 'ink', a * fin(t, T[2] + 0.6))
        b = fin(t, T[3])
        if b > 0: rrect(c, 110, 240, 830, 680, 16, (150, 200, 200), 0.12 * b, stroke=('cream', 4)); [rect(c, 110, y, 940, y + 14, WOOD, b) for y in (560, 900)]; amphora(c, 260, 480, 0.95, b); fig(c, 520, 560, 270, GOLDC, b); ring3d(c, 780, 460, 80, 0, b, lion=0); goblet(c, 300, 810, 0.55, b, figs=0); blade(c, 700, 780, 380, b, -20, 0); magnifier(c, 260 + (t * 110) % 560, 430 + 330 * (int(t * 110 / 560) % 2), 90, a=b)
    text(c, 'THE PROBLEMS', 1060, 250, 70, 'black', 400, 'amber', align='left'); checklist(c, 1060, 380, CHK, [1, 1] + [prog(t, z, 0.4) for z in T[2:]], size=48, gap=130)


def b58(c, t, dur, ctx):
    q = cuer(ctx, dur); to = q('Others think')
    with cam(c, t, dur, (1.0, 1.05)):
        a = 1 - prog(t, to - 0.1, 0.4)
        if a > 0: glow(c, 960, 560, 600, 'amber', 0.2 * a); bjar(c, 960, 590, 1.65, a, cut=1, plug=0, scroll_=prog(t, q('held sacred') - 0.4, 1.3, ease_io) + 0.001); tag(c, 'A SCROLL HOLDER?', 960, 130, 76, 'amber', 'ink', a * fin(t, q('held sacred')))
        b = fin(t, to)
        if b > 0:
            soil(c, 300, [(80, SAND2), (900, SOIL)], a=b); [rrect(c, 60 + k * 230, 330 - (k % 2) * 6, 220, 130, 6, (170, 130, 90), b) for k in range(9)]; [rrect(c, -40 + k * 230, 200, 220, 130, 6, (186, 146, 104), b) for k in range(9)]; oval(c, 760, 760, 210, 210, SOILD, b); bjar(c, 760, 760, 0.72, b); cpath(c, [('M', 1020, 700), ('L', 1500, 700), ('Q', 1460, 900, 1260, 910), ('Q', 1060, 900, 1020, 700), ('Z',)], CLAY, b); oval(c, 1260, 700, 240, 70, (224, 186, 140), b); pts = [(1260 + math.cos(z) * (24 + z * 9.4), 700 + math.sin(z) * (24 + z * 9.4) * 0.29) for z in np.arange(0, 21, 0.15)]; pp = P(INK, b, stroke=7); pp.setPathEffect(skia.DashPathEffect.Make([12, 9], -t * 14)); c.drawPath(path(pts, close=False), pp); glow(c, 1000, 760, 460, 'amber', 0.22 * b * (0.8 + 0.2 * math.sin(t * 3)))
    cap(c, 'A RITUAL JAR?', t, to + 0.3, 130, 84, 'amber')


def b59(c, t, dur, ctx):
    q = cuer(ctx, dur); tq = q("I don't")
    with cam(c, t, dur, (1.0, 1.05)): rrect(c, 900, 760, 120, 170, 50, IRON); [line(c, 910, 790 + k * 28, 1010, 790 + k * 28, INK, 0.6, 5) for k in range(5)]; line(c, 960, 930, 960, 1010, IRON, 1, 14); rrect(c, 860, 1005, 200, 22, 8, IRON); [circle(c, 960, 850, 120 + ((t * 120 + k * 90) % 360), 'amber', 0.5 * (1 - ((t * 120 + k * 90) % 360) / 360), 6) for k in range(4)]
    text(c, "“I don't know anybody who thinks it's a real battery in the field.”", W / 2, 280, 104, 'serif', 400, 'amber', reveal=clamp((t - tq) / max(1.5, dur - tq - 0.9)), maxw=1560); text(c, 'Elizabeth Stone, archaeologist, on NPR', W / 2, 660, 46, 'sans', 700, 'cream', alpha=fin(t, 0.4))


def b60(c, t, dur, ctx):
    q = cuer(ctx, dur); th = q("It's how"); tm = q('And the jar'); g = prog(t, tm + 0.2, 1.2)
    with cam(c, t, dur, (1.0, 1.08)): glow(c, 960, 420, 560, 'amber', 0.35 * (1 - g)); poly(c, [(860, -100), (1060, -100), (1300, 800), (620, 800)], 'cream', 0.07); rect(c, 780, 740, 1140, 1100, (100, 108, 108)); rect(c, 750, 710, 1170, 746, (140, 150, 150)); bjar(c, 960, 480, 1.0, 1 - g) if g < 1 else None; bjar(c, 960, 480, 1.0, g, ghost=True, t=t) if g > 0 else None; tag(c, 'MISSING SINCE 2003', 960, 880, 48, 'red', 'ink', fin(t, q('has been missing')))
    cap(c, 'HOW DOES A JAR BECOME A LEGEND?', t, th, 130, 60, 'amber', 1, tm); cap(c, 'WHEREABOUTS UNKNOWN', t, tm + 0.6, 130, 72, 'cream')


def b61(c, t, dur, ctx):
    q = cuer(ctx, dur); ty = q('And you can')
    with cam(c, t, dur, (1.0, 1.08)): u = prog(t, 0.4, 1.3, ease_out); poly(c, [(860, -100), (1060, -100), (1360, 900), (560, 900)], 'cream', 0.09); rect(c, -300, 880, W + 300, H + 300, (30, 34, 40)); glow(c, 960, 600, 480, 'green', 0.35 * u); goblet(c, lerp(2300, 960, u), 730, 1.35, 1, 0, t)
    cap(c, 'NOT UNDERSTOOD UNTIL THE 1900s', t, q('something scientists'), 130, 60, 'cream', 1, ty); p = pop(t, ty + 0.3)
    if p > 0: circle(c, 1540, 330, 60 * p, 'red'); poly(c, [(1540 - 48 * p, 366), (1540 + 48 * p, 366), (1540, 470)], 'red'); circle(c, 1540, 330, 24 * p, 'cream'); tag(c, 'LONDON', 1540, 560, 64, 'cream', 'ink', clamp(p))


# ---------------- 6. The cup that changes color ----------------
def b62(c, t, dur, ctx):
    q = cuer(ctx, dur); tn = q('In normal'); ts = q('Shine a'); tr = q('and it glows'); red = prog(t, tr, 0.5)
    with cam(c, t, dur, (1.0, 1.08)):
        rrect(c, 520, 100, 880, 860, 14, (150, 190, 200), 0.10, stroke=('cream', 4)); rect(c, 480, 940, 1440, 1100, (60, 52, 50)); f = fin(t, tn) * (1 - prog(t, ts, 0.4)); poly(c, [(90, 240), (840, 420), (840, 760), (90, 330)], 'cream', 0.22 * f); circle(c, 96, 285, 60, 'cream', f); glow(c, 960, 500, 520, 'cream', 0.8 * prog(t, ts, 0.5)); goblet(c, 960, 770, 1.55, 1, red, t)
    text(c, 'JADE GREEN', 1640, 540, 64, 'black', 400, 'green', alpha=fin(t, q("it's a dull")) * (1 - prog(t, ts, 0.3))); text(c, 'BLOOD', 1640, 500, 100, 'black', 400, 'red', alpha=fin(t, tr)); text(c, 'RED', 1640, 610, 120, 'black', 400, 'red', alpha=fin(t, tr)); date_box(c, '4TH CENTURY AD', 300, 160, fin(t, q('from the fourth')), 44)


def b63(c, t, dur, ctx):
    q = cuer(ctx, dur); tk = q('Its carved'); tt = q('trapped'); td = q('Dionysus'); g = prog(t, tt - 0.4, 2.4, smooth)
    with cam(c, t, dur, (1.0, 1.06)):
        a = 1 - prog(t, tk - 0.1, 0.4)
        if a > 0: goblet(c, 960, 760, 1.6, a, 0.5 + 0.5 * math.sin(t * 2), t)
        b = fin(t, tk)
        if b > 0:
            rrect(c, 160, 150, 1600, 820, 30, (60, 104, 76), b, shadow=True); w_ = 6 * math.sin(t * 6) * g
            with at(c, 860, 900, 1, w_): fig(c, 0, 0, 640, (24, 50, 40), b, kind='crown', arm=-1.0 + 0.2 * math.sin(t * 5))
            for k in range(9):
                pts = [(620 + k * 60 + math.sin(j * 0.6 + k) * 46, 960 - j * 24) for j in range(int(2 + 27 * g))]; polyline(c, pts, (130, 190, 90), b, 14); [oval(c, x + (22 if j % 2 else -22), y, 24, 15, (150, 206, 100), b) for j, (x, y) in enumerate(pts) if j % 4 == 2]; [[circle(c, x + i * 10 - 10, y + 20 + (i % 2) * 14, 9, (120, 60, 130), b) for i in range(3)] for j, (x, y) in enumerate(pts) if j % 11 == 9]
            fig(c, 1500, 900, 460, (40, 74, 60), b * fin(t, td - 0.3), kind='laurel', accent=(170, 210, 110), face=-1, arm=-0.4); cpath(c, [('M', 1330, 580), ('L', 1410, 580), ('Q', 1396, 640, 1370, 640), ('Q', 1344, 640, 1330, 580), ('Z',)], GOLDC, b * fin(t, td - 0.3)); tag(c, 'KING LYCURGUS', 400, 560, 52, 'cream', 'ink', b); tag(c, 'DIONYSUS', 1500, 390, 48, 'amber', 'ink', fin(t, td))
    cap(c, 'THE LYCURGUS CUP', t, 0.2, 110, 76, 'amber', 1, tk)


def b64(c, t, dur, ctx):
    q = cuer(ctx, dur); tf = q('For decades'); tn = q('Then, in 1990')
    with cam(c, t, dur, (1.0, 1.05)):
        a = 1 - prog(t, tn - 0.1, 0.4)
        if a > 0: facade(c, 620, 880, 860, a, n=7, t=t); goblet(c, lerp(1700, 620, prog(t, 0.4, 1.3, ease_io)), 800, 0.5, a, 0.0, t); yv = 1958 if t < tf else int(lerp(1958, 1990, clamp((t - tf) / max(0.8, tn - tf)))); text(c, str(yv), 1480, 600, 230, 'black', 400, 'amber', alpha=a); [qmark(c, 1240 + k * 230, 290 + 20 * math.sin(t * 3 + k), 150, 'cream', a * fin(t, tf + k * 0.2)) for k in range(3)]
        b = fin(t, tn)
        if b > 0: microscope(c, 760, 900, 3.0, b); poly(c, [(700, 560), (780, 540), (800, 590), (730, 600)], RUBY, b); glow(c, 750, 570, 120, 'red', 0.6 * b); scientist(c, 1330, 1010, 640, b); text(c, '1990', 1600, 330, 150, 'black', 400, 'amber', alpha=b)


def nano(c, x, y, r, a=1.0, t=0, el=0.0):
    glow(c, x, y, r * 2.4, 'amber', 0.4 * a); circle(c, x, y, r, (214, 190, 130), a); c.save(); pa = skia.Path(); pa.addCircle(x, y, r); c.clipPath(pa, True); poly(c, [(x - r, y + r), (x + r, y - r), (x + r, y + r)], (190, 196, 204), a); c.restore(); circle(c, x - r * .35, y - r * .35, r * .2, 'white', a * 0.7); [circle(c, x + math.cos(k * 0.785) * r * 1.35 + el * r * 0.22 * math.sin(t * 18 + k), y + math.sin(k * 0.785) * r * 1.35, max(3, r * 0.08), 'blue', a) for k in range(8)] if el else None


def b65(c, t, dur, ctx):
    q = cuer(ctx, dur); tn = q('around fifty'); ts = q("That's less")
    with cam(c, t, dur, (1.0, 1.05)):
        a = 1 - prog(t, ts - 0.1, 0.4)
        if a > 0: vgrad(c, -300, -300, W + 300, H + 300, (90, 30, 34), (30, 12, 18), a); [nano(c, 80 + z[0] * 1760, 80 + z[1] * 920, 10 + 22 * z[2] * prog(t, k * 0.02, 0.5), a * 0.9, t) for k, z in enumerate(rng(7).random((44, 3)))]; text(c, '50–70 NANOMETERS', 960, 590, 130, 'black', 400, 'cream', alpha=a * fin(t, tn))
        b = fin(t, ts)
        if b > 0: k = prog(t, ts, 1.0, back); s = 620 * k; x, y = 640, 560; d = s * 0.2; poly(c, [(x - s / 2, y - s / 2), (x - s / 2 + d, y - s / 2 - d), (x + s / 2 + d, y - s / 2 - d), (x + s / 2, y - s / 2)], 'white', b); poly(c, [(x + s / 2, y - s / 2), (x + s / 2 + d, y - s / 2 - d), (x + s / 2 + d, y + s / 2 - d), (x + s / 2, y + s / 2)], (180, 196, 200), b); rect(c, x - s / 2, y - s / 2, x + s / 2, y + s / 2, (226, 234, 236), b); text(c, 'GRAIN OF SALT', x, y + 20, 64, 'black', 400, INK, alpha=b, shadow=False); circle(c, 1420, 560, 4, 'amber', b); glow(c, 1420, 560, 40, 'amber', b); circle(c, 1420, 560, 90 + 12 * math.sin(t * 4), 'red', b, 7); text(c, '1,000x smaller', 1420, 760, 76, 'black', 400, 'amber', alpha=fin(t, ts + 0.5)); text(c, '(and then some)', 1420, 830, 44, 'sans', 600, 'cream', alpha=fin(t, ts + 0.9))


def eye(c, x, y, s=1.0, a=1.0, face=1, col=(90, 130, 150)):
    with at(c, x, y, s): c.scale(face, 1); cpath(c, [('M', -80, 0), ('Q', 0, -74, 80, 0), ('Q', 0, 74, -80, 0), ('Z',)], 'cream', a); circle(c, 24, 0, 32, col, a); circle(c, 30, 0, 15, INK, a)


def ray(c, x0, y0, x1, y1, p, col, a=1.0, t=0, w=18):
    if p <= 0: return
    pts = [(lerp(x0, x1, k / 40), lerp(y0, y1, k / 40) + math.sin(k * 0.8 - t * 12) * 16) for k in range(41)]; polyline(c, pts, col, a * 0.3, w * 2.2, p); tip = polyline(c, pts, col, a, w, p)
    an = math.atan2(y1 - y0, x1 - x0); poly(c, [(tip[0] + math.cos(an + d) * r_, tip[1] + math.sin(an + d) * r_) for d, r_ in ((0, 44), (2.4, 34), (-2.4, 34))], col, a)


def b66(c, t, dur, ctx):
    q = cuer(ctx, dur); te = q('their electrons'); tg = q('Reflected'); tr = q('Light that')
    with cam(c, t, dur, (1.0, 1.05)): ray(c, 160, 280, 820, 500, prog(t, 0.2, 1.0), 'cream', 1, t); nano(c, 960, 560, 150, 1, t, fin(t, te)); ray(c, 830, 640, 330, 850, prog(t, tg, 0.8), 'green', 1, t); eye(c, 230, 890, 1.3, fin(t, tg), 1); ray(c, 1120, 590, 1600, 660, prog(t, tr, 0.8), 'red', 1, t); eye(c, 1730, 680, 1.3, fin(t, tr), -1)
    tag(c, 'LIGHT', 300, 230, 54, 'cream', 'ink', fin(t, 0.2)); tag(c, 'ELECTRONS VIBRATE', 960, 260, 62, 'blue', 'ink', fin(t, te)); tag(c, 'REFLECTED = GREEN', 560, 960, 60, 'green', 'ink', fin(t, tg)); tag(c, 'THROUGH = RED', 1430, 860, 60, 'red', 'ink', fin(t, tr))


def b67(c, t, dur, ctx):
    q = cuer(ctx, dur); ti = q('In 2013'); th = q('about one hundred')
    with cam(c, t, dur, (1.0, 1.05)):
        a = 1 - prog(t, th - 0.1, 0.4)
        if a > 0:
            rrect(c, 360, 230, 1200, 660, 40, (210, 220, 222), a, shadow=True); lit = clamp((t - ti - 0.6) / 2.0)
            for k in range(28): x, y = 470 + (k % 7) * 163, 330 + (k // 7) * 154; on = k in (9, 11, 18, 24, 5) ; g = prog(t, ti + 0.8 + k * 0.05, 0.4) if on else 0; circle(c, x, y, 58, (150, 162, 166), a); circle(c, x, y, 50, lerp_col((190, 200, 200), JADE if k % 2 else RUBY, g), a); u = clamp((t - ti - 0.2 - k * 0.05) / 0.6); circle(c, x, lerp(y - 260, y, u), 16, 'blue', a * (1 - prog(u, 0.9, 0.1))) if on and 0 < u < 1 else None
        b = fin(t, th)
        if b > 0: line(c, 460, 900, 1460, 900, 'muted', b, 6); rrect(c, 600, 893, 200, 7, 2, 'muted', b); rrect(c, 1100, 900 - 700 * prog(t, th + 0.2, 1.2, ease_out), 200, 700 * prog(t, th + 0.2, 1.2, ease_out), 10, 'amber', b); text(c, 'COMMERCIAL', 700, 970, 46, 'sans', 800, 'cream', alpha=b); text(c, 'SAME PRINCIPLE AS THE CUP', 1200, 970, 46, 'sans', 800, 'cream', alpha=b); text(c, '100x', 700, 520, 230, 'black', 400, 'amber', alpha=fin(t, th + 0.6)); text(c, 'more sensitive to salt', 700, 610, 52, 'sans', 700, 'cream', alpha=fin(t, th + 0.8))
    cap(c, 'CUTTING-EDGE NANOTECHNOLOGY', t, 0.2, 140, 62, 'cream', 1, ti); cap(c, 'UNIVERSITY OF ILLINOIS, 2013', t, ti, 140, 62, 'amber', 1, th)


def b68(c, t, dur, ctx):
    q = cuer(ctx, dur); ts = q('roughly three'); tg = q('and forty'); ta = q('Some researchers'); tk = q('Others say')
    with cam(c, t, dur, (1.0, 1.05)):
        a = 1 - prog(t, ta - 0.1, 0.4)
        if a > 0:
            for k, (s, n, col, t0) in enumerate((('SILVER', '330', SILVER, ts), ('GOLD', '40', GOLDC, tg))): x = 520 + k * 880; b = a * fin(t, t0 - 0.1); rrect(c, x - 330, 260, 660, 620, 26, 'panel', b, shadow=True); [circle(c, x + (z[0] - .5) * (200 if k == 0 else 70), 470 - z[1] * (50 if k == 0 else 20), 6, col, b) for z in rng(k + 2).random((60 if k == 0 else 12, 2))]; oval(c, x, 484, 170, 20, STEELD, b); text(c, n, x, 700, 190, 'black', 400, col, alpha=b); text(c, 'parts per million', x, 760, 44, 'sans', 700, 'cream', alpha=b); text(c, s, x, 840, 60, 'black', 400, 'cream', alpha=b)
        b = fin(t, ta)
        if b > 0: tl = kf(t, [(ta, 0.0), (ta + 0.9, 0.2), (tk, 0.2), (tk + 0.9, -0.2), (dur, -0.05)], ease_io); balance(c, 960, 400, tl, b, lambda c_, x, y, al: cloud(c_, x, y - 60, 0.7, al), lambda c_, x, y, al: cog(c_, x, y - 66, 64, 18, t * 0.5, 'amber', al), 480); text(c, 'ACCIDENT?', 480, 250, 80, 'black', 400, 'cream', alpha=b); text(c, 'SKILL?', 1440, 250, 80, 'black', 400, 'amber', alpha=fin(t, tk))
    cap(c, 'DID THEY KNOW?', t, 0.1, 160, 76, 'amber', 1, ts)


def b69(c, t, dur, ctx):
    q = cuer(ctx, dur); tn = q('at the nanoscale') - 0.2; ty = q('about sixteen')
    with cam(c, t, dur, (1.0, 1.1)): goblet(c, 960, 730, 1.2, 1, 0.8 + 0.2 * math.sin(t * 1.6), t); [nano(c, 960 + math.cos(k * 0.52 + t * 0.4) * (420 + 60 * math.sin(k)), 560 + math.sin(k * 0.52 + t * 0.4) * 330, 12, 0.8, t) for k in range(12)]
    cap(c, 'NANOTECHNOLOGY', t, tn, 130, 90, 'amber'); cap(c, 'ABOUT 1,600 YEARS EARLY', t, ty, 1000, 76, 'cream')


# ---------------- 7. Why ideas get lost ----------------
def b70(c, t, dur, ctx):
    q = cuer(ctx, dur); tw_ = q("They weren't")
    with cam(c, t, dur, (1.0, 1.05)):
        for k in range(6):
            an = -math.pi / 2 + k * math.pi / 3 + 0.05 * math.sin(t); x, y = 960 + math.cos(an) * 640, 560 + math.sin(an) * 370; line(c, 960, 560, lerp(960, x, prog(t, tw_ + k * 0.1, 0.5)), lerp(560, y, prog(t, tw_ + k * 0.1, 0.5)), 'amber', 0.7, 6) if t > tw_ else None
        circle(c, 960, 560, 170, 'bg2', 1); circle(c, 960, 560, 170, 'red', 1, 7); text(c, 'WHY?', 960, 592, 90, 'black', 400, 'cream')
        for k in range(6): an = -math.pi / 2 + k * math.pi / 3 + 0.05 * math.sin(t); p = pop(t, 0.1 + k * 0.15); icon(c, k, 960 + math.cos(an) * 640, 560 + math.sin(an) * 370, t, 1, 1.15 * p) if p > 0 else None


def reason(c, t, k, s, t0, sub=None):
    slamtext(c, s, t, t0, 190, 130, 'amber')


def b71(c, t, dur, ctx):
    q = cuer(ctx, dur); td = q('When you'); te = q('the knowledge'); d = prog(t, td, 1.0, ease_io)
    with cam(c, t, dur, (1.0, 1.06)): rrect(c, 560, 290, 800, 700, 30, IRON, 1, shadow=True); rrect(c, 610, 340, 700, 600, 16, (20, 22, 24)); f = 1 - prog(t, te, 0.8); glow(c, 960, 700, 420, FIRE, 0.6 * f); flame(c, 960, 860, 230 * f, t) if f > 0.02 else None; smoke(c, 960, 800, t, 1 - f, 8, 60, 3, (120, 120, 120)); w_ = 700 * d; rrect(c, 610, 340, max(4, w_), 600, 16, STEEL); (circle(c, 610 + w_ / 2, 640, 110 * d, STEELD), [line(c, 610 + w_ / 2, 640, 610 + w_ / 2 + math.cos(z + t * 2 * (1 - prog(t, td + 1, 1))) * 150 * d, 640 + math.sin(z + t * 2 * (1 - prog(t, td + 1, 1))) * 150, 'gold', 1, 18) for z in (0, 1.05, 2.1, 3.14, 4.19, 5.24)]) if d > 0.2 else None
    reason(c, t, 1, 'SECRECY', q('secrecy') - 0.1)


def b72(c, t, dur, ctx):
    q = cuer(ctx, dur); tb = q('When the'); br = prog(t, tb + 0.4, 0.6)
    with cam(c, t, dur, (1.0, 1.05)):
        for g in (0, 1): x0, x1 = (260, 700) if g == 0 else (760, 1200); y = 640 + br * (60 if g else 30); line(c, x0, 640, x1, y, lerp_col(PAL['amber'], (140, 90, 70), br), 1, 26)
        line(c, 700, 640, 760, 640, 'amber', 1 - br, 26); crack(c, 5, (730, 480), (730, 800), br, 'red', 10, 1, 3); poly(c, [(120, 760), (220, 520), (330, 760)], (110, 90, 70)); [circle(c, 190 + k * 30, 740, 14, 'amber', 1 - br) for k in range(3)]; blade(c, 1480, 640, 620, 1, -30, t, 1 - br, br < 0.5, lerp_col(STEEL, (100, 100, 100), br)); tag(c, 'SPECIAL ORE', 230, 860, 50, 'cream', 'ink', 1); tag(c, 'SMITHS', 1480, 960, 50, 'cream', 'ink', 1)
    reason(c, t, 3, 'BROKEN SUPPLY', q('a supply') - 0.1)


def b73(c, t, dur, ctx):
    q = cuer(ctx, dur); ph = 3.2 * (1 - math.exp(-t * 0.55)); d = prog(t, q('It worked') + 0.8, 3)
    with cam(c, t, dur, (1.0, 1.08)): aeolipile(c, 960, 1010, 1.35, 1, ph, 3, 1 - prog(t, 1, 3)); rect(c, -300, -300, W + 300, H + 300, (40, 36, 34), 0.35 * d); [circle(c, z[0] * W, (z[1] * H + t * 34) % H, 3 + 3 * z[2], (180, 170, 150), 0.7 * d) for z in rng(3).random((110, 3))]; oval(c, 960, 285, 110, 22, (150, 142, 128), 0.8 * d)
    reason(c, t, 2, 'NO ONE NEEDED IT', q('indifference') - 0.1)


def b74(c, t, dur, ctx):
    q = cuer(ctx, dur); ts = q('because it'); tw_ = q('Whatever'); tc = q('and ancient')
    with cam(c, t, dur, (1.0, 1.05)):
        sky(c, (30, 74, 92), (226, 170, 110), 330); sea(c, 330, t, 1, (30, 110, 124), (4, 34, 46)); pts = [(x, 960 + math.sin(x * 0.006) * 16) for x in range(-300, W + 340, 40)]; poly(c, pts + [(W + 300, H + 300), (-300, H + 300)], (84, 98, 86)); u = prog(t, ts - 0.3, 2.2, ease_io)
        with at(c, 620, lerp(240, 800, u), 1, 14 * math.sin(t * 1.4) * (1 - u) - 10 * u): mbox(c, 0, 0, 0.46, 1, t, t * (1 - u));
        glow(c, 620, 800, 260, 'amber', 0.4 * u); bubbles(c, t, 620, 640, u, 8, 80, 260)
        for k in range(4): al = fin(t, tw_ + k * 0.2) * (1 - prog(t, tw_ + 1.4 + k * 0.3, 0.8)); p = P('cream', al, stroke=5); p.setPathEffect(skia.DashPathEffect.Make([14, 12], t * 10)); c.drawRect(skia.Rect(960 + k * 220, 130, 1090 + k * 220, 300), p)
        a = fin(t, tc); rrect(c, 1180, 520, 560, 380, 10, PAPY, a, shadow=True); text(c, 'CICERO', 1460, 610, 66, 'serif', 400, INK, alpha=a, shadow=False); cog(c, 1340, 740, 80, 20, t * 0.6, BRZ, a); cog(c, 1474, 760, 54, 14, -t * 0.9, BRZD, a); [rect(c, 1560, 700 + k * 34, 1700, 710 + k * 34, INK, 0.35 * a) for k in range(4)]
    slamtext(c, 'SAVED BY SINKING', t, ts, 150, 110, 'amber', a=1 - prog(t, tw_ - 0.1, 0.3))


def b75(c, t, dur, ctx):
    q = cuer(ctx, dur); tt = q('Their skill'); tw_ = q('When the'); g = 1 - prog(t, tw_, 1.2)
    with cam(c, t, dur, (1.0, 1.06)):
        rect(c, -300, 880, W + 300, H + 300, (50, 40, 38)); glow(c, 300, 700, 460, FIRE, 0.5 * g); cpath(c, [('M', 120, 880), ('Q', 120, 500, 320, 490), ('Q', 520, 500, 520, 880), ('Z',)], (110, 74, 54)); cpath(c, [('M', 210, 880), ('Q', 210, 640, 320, 630), ('Q', 430, 640, 430, 880), ('Z',)], lerp_col((40, 30, 28), (255, 140, 40), g)); fig(c, 760, 900, 560, (70, 96, 100), g, arm=0.1); line(c, 930, 520, 1240, 600, IRON, g, 14); r_ = 58 + 8 * math.sin(t * 2); circle(c, 1280, 612, r_, (255, 160, 60), g); glow(c, 1280, 612, 190, FIRE, 0.7 * g); circle(c, 1262, 594, 16, 'cream', 0.8 * g); rrect(c, 1480, 760, 260, 130, 8, (70, 74, 78)); goblet(c, 1610, 690, 0.62, 1, 1 - 0.3 * g, t)
    cap(c, 'KNOWLEDGE IN HANDS, NOT BOOKS', t, tt, 160, 66, 'amber')


def b76(c, t, dur, ctx):
    q = cuer(ctx, dur); tp = q('The past'); tr = q('The real'); m = prog(t, tp, 0.8, ease_io)
    with cam(c, t, dur, (1.0, 1.06)): bjar(c, 960, 700, 1.05); s = (1 - m) * (0.6 + 0.4 * math.sin(t * 22)); poly(c, [(985, 150), (900, 300), (965, 300), (930, 410), (1050, 250), (980, 250), (1030, 150)], 'amber', s) if s > 0 else None; magnifier(c, 960, 620, 230 * m, 'amber', m) if m > 0.02 else None
    slamtext(c, 'FOLLOW THE EVIDENCE', t, q('if we follow') - 0.2, 220, 120, 'amber'); cap(c, 'NO EXAGGERATION NEEDED', t, tp + 0.4, 200, 70, 'cream', 1, q('if we follow') - 0.3)


def b77(c, t, dur, ctx):
    q = cuer(ctx, dur); tu = q('unless'); p = prog(t, 0.2, max(3, dur - 1.4), lambda z: clamp(z)); f = lambda u: (180 + u * 1560, 760 - 330 * abs(math.sin(u * 7.2)) * (0.6 + 0.5 * u))
    with cam(c, t, dur, (1.0, 1.05)):
        line(c, 160, 860, 1760, 860, 'muted', 0.6, 5)
        for s0, s1 in ((0, .16), (.2, .38), (.46, .62), (.66, .8), (.86, 1)): pts = [f(lerp(s0, s1, k / 14)) for k in range(15)]; polyline(c, pts, 'amber', 1, 14, clamp((p - s0) / (s1 - s0)))
        for k, u in enumerate((.1, .32, .54, .75, .93)): x, y = f(u); a = clamp((p - u) * 14); fade = 1 - 0.65 * prog(p, u + 0.1, 0.1) if k < 4 else 1; icon(c, (0, 2, 1, 3, 5)[k], x, y - 130, t, a * fade, 0.82) if a > 0 else None
    cap(c, "PROGRESS ISN'T A STRAIGHT LINE", t, 0.1, 140, 64, 'cream', 1, tu);
    for k, (s, ph) in enumerate((('WRITE IT', 'writes them'), ('SHARE IT', 'shares them'), ('USE IT', 'finds a use'))): tag(c, s, 480 + k * 480, 980, 64, 'amber', 'ink', fin(t, q(ph) - 0.1))


def b78(c, t, dur, ctx):
    q = cuer(ctx, dur); tt = q('Two thousand')
    with cam(c, t, dur, (1.0, 1.14), ((0, 0), (-40, -30))):
        under(c, t); u = prog(t, tt, 2.6, smooth); hx, hy = diver(c, lerp(560, 760, u), lerp(420, 560, u), 1.3, 1, t, 0.75); g = fin(t, tt + 1.0, 1.0); glow(c, 1130, 850, 260, 'amber', 0.6 * g * (0.8 + 0.2 * math.sin(t * 3)))
        with at(c, 1130, 850, 1, -24): rrect(c, -62, -118, 124, 236, 20, (26, 30, 34)); rrect(c, -52, -100, 104, 196, 8, lerp_col((40, 70, 76), (255, 200, 100), 0.6 * g)); [circle(c, (z[0] - .5) * 130, (z[1] - .5) * 230, 6 + 16 * z[2], (PATINA, PATD)[k % 2], 0.75) for k, z in enumerate(rng(9).random((26, 3)))]
        bubbles(c, t, 700, 340, 1, 10, 90, 420); [fish(c, 1700 - t * 50 + k * 80, 300 + k * 46, 1.2, 1, dir=-1, t=t + k) for k in range(4)]
    cap(c, 'SOMEWHERE RIGHT NOW...', t, 0.3, 130, 66, 'cream', 1, tt); cap(c, 'THE YEAR 4026?', t, tt + 0.6, 130, 84, 'amber')


def b79(c, t, dur, ctx):
    with cam(c, t, dur, (1.0, 1.05)):
        eureka_logo(c, 960, 480, 1.25, fin(t, 0.1), t)
        for k in range(7): x = (k * 330 - t * 60) % 2310 - 160; y = 860 + 14 * math.sin(t + k); (icon(c, k, x, y, t, 1, 0.84) if k < 6 else (circle(c, x, y, 84, 'panel'), circle(c, x, y, 84, 'amber', 1, 4), qmark(c, x, y, 100)))


def outro(c, t, dur):
    end_outro(c, t, dur, lambda c_, x, y, k, tt, a: cog(c_, x, y, 64, 20, tt * (0.4 if k % 2 else -0.4), BRZ, a))


def thumbnail(c):
    TW, TH = 1280, 720
    p = skia.Paint(); p.setShader(skia.GradientShader.MakeRadial((900, 400), 900, [C((30, 96, 94)), C((4, 18, 24))])); c.drawRect(skia.Rect(0, 0, TW, TH), p)
    glow(c, 920, 440, 560, 'amber', 0.8); r = rng(3)
    pts = [(920 + math.cos(k * math.pi / 13) * (330 + 40 * r.random()), 440 + math.sin(k * math.pi / 13) * (270 + 36 * r.random())) for k in range(26)]; poly(c, pts, PATINA); [circle(c, 920 + math.cos(z[0] * 6.28) * 300 * z[1] ** .5, 440 + math.sin(z[0] * 6.28) * 240 * z[1] ** .5, 8 + 26 * z[2], (PATD, shade(PATINA, 1.2), (120, 96, 60))[k % 3], 0.6) for k, z in enumerate(rng(5).random((90, 3)))]
    hole = [(690, 380), (790, 250), (900, 290), (1010, 220), (1130, 330), (1100, 470), (1160, 560), (1010, 650), (900, 600), (780, 640), (720, 520)]; c.save(); c.clipPath(path(hole), True); rect(c, 0, 0, TW, TH, (50, 26, 8)); glow(c, 920, 440, 340, 'amber', 1.0); cog(c, 880, 450, 180, 44, 0.1, (255, 190, 60), 1, 4); cog(c, 1090, 350, 90, 22, 0.2, (232, 150, 40), 1, 4); cog(c, 1060, 580, 80, 20, 0.0, (255, 170, 50), 1, 4); c.restore(); c.drawPath(path(hole), P((20, 44, 40), 1, stroke=12))
    thumb_text(c, (('CENTURIES', 'white'), ('TOO', 'amber'), ('EARLY', 'amber')), 36, 150, 122, 140, 18)


VIS = {i: globals()[f'b{i}'] for i in range(80)}
