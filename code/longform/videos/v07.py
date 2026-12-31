"""Video 7: Göbekli Tepe: Who Built a Temple 6,000 Years Before Stonehenge? (The Eureka Archive)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *

DEFAULT_STYLE = 'teal'
MOOD = 'wonder'
STYLE = {i: 'night' for i in (24, 43, 47, 56, 85)}
STYLE.update({i: 'dark' for i in (3, 25, 44, 45, 50, 54)})
for _i in (6, 15, 25, 35, 44, 57, 78): STYLE[('card', _i)] = 'night'
ROCKL = (206, 184, 142); GR1 = (150, 124, 80); GR2 = (112, 88, 58); GRASS = (134, 136, 80); MUD = (176, 138, 92)
SKYT, SKYB = (22, 58, 78), (244, 170, 92); DAYT, DAYB = (70, 140, 150), (236, 218, 170)
SKIN = (132, 84, 54); HIDE = (176, 124, 72)


# ---------------- props ----------------
def tpillar(c, x, by, h=500, a=1.0, col=LIME, arms=0.0, belt=0.0, glow_=0.0, ac='amber', shadow=True, sil=None, bury=0.0):
    """T-shaped pillar. arms/belt 0..1 draw the carved arms, hands, belt and loincloth."""
    if a <= 0.003: return
    w = h * 0.21; hw = h * 0.25; hh = h * 0.21; k = sil or col; d = sil or shade(col, 0.74)
    if glow_: glow(c, x, by - h * 0.5, h * 0.75, 'amber', glow_ * a)
    rect(c, x - w / 2, by - h + hh * 0.9, x + w / 2, by, k, a); rect(c, x + w * 0.24, by - h + hh, x + w / 2, by, d, a)
    rrect(c, x - hw, by - h, hw * 2, hh, h * 0.018, k, a); rect(c, x + hw * 0.6, by - h + 2, x + hw - 1, by - h + hh - 2, d, a); rect(c, x - w / 2, by - h + hh, x + w / 2, by - h + hh + h * 0.02, d, a)
    s = h * 0.02
    if arms > 0:
        for sg in (-1, 1):
            pts = [(x + sg * w * 0.42, by - h * 0.70), (x + sg * w * 0.44, by - h * 0.46), (x + sg * w * 0.10, by - h * 0.33)]
            polyline(c, pts, (70, 46, 24), a, s * 2.1, clamp(arms * 1.4)); polyline(c, pts, ac, a, s * 1.15, clamp(arms * 1.4))
            if arms > 0.7:
                for f in range(4): line(c, pts[2][0], pts[2][1] + (f - 1.5) * s * 0.8, x + sg * w * 0.01, pts[2][1] + (f - 1.5) * s * 0.95 + s * 0.6, ac, a * clamp((arms - 0.7) * 3.3), max(1.5, s * 0.42))
    if belt > 0:
        y = by - h * 0.255; rect(c, x - w / 2, y, x - w / 2 + w * belt, y + h * 0.035, ac, a); [rect(c, x - w * 0.42 + j * w * 0.17, y + h * 0.01, x - w * 0.36 + j * w * 0.17, y + h * 0.025, (70, 46, 24), a * belt) for j in range(6)]
        cpath(c, [('M', x - w * 0.18, y + h * 0.035), ('L', x + w * 0.18, y + h * 0.035), ('L', x + w * 0.12, y + h * 0.19 * belt), ('L', x, y + h * 0.225 * belt), ('L', x - w * 0.12, y + h * 0.19 * belt), ('Z',)], ac, a * 0.85 * belt)


def ring(c, cx, cy, rx, ry, h=230, n=11, a=1.0, t=0, sil=None, arms=0.0, col=LIME, central=1.45, wall=True, glow_=0.0, rise=1.0, floor=None):
    """Stone circle in 3/4 view with two taller central pillars."""
    if wall:
        oval(c, cx, cy, rx * 1.12, ry * 1.2, sil or shade(GR1, 0.8), a); oval(c, cx, cy - h * 0.05, rx * 1.02, ry * 1.06, sil or floor or (120, 98, 64), a)
    it = []
    for k in range(n):
        an = -math.pi / 2 + (k + 0.5) * 2 * math.pi / n; it.append((cy + math.sin(an) * ry, cx + math.cos(an) * rx, h * (0.86 + 0.2 * (math.sin(an) + 1) / 2), 0))
    for s in (-1, 1): it.append((cy + ry * 0.1, cx + s * rx * 0.24, h * central, 1))
    for y, x, hh, ce in sorted(it): tpillar(c, x, y + (1 - rise) * hh, hh, a, col if ce else shade(col, 0.9), arms if ce else 0, arms if ce else 0, glow_ if ce else 0, sil=sil)


def hill(c, y, x0=-400, x1=W + 400, peak=960, ph=300, wd=700, col=GR1, a=1.0, t=0):
    pts = [(x, y - ph * math.exp(-((x - peak) / wd) ** 2) + math.sin(x * 0.006) * 8) for x in range(int(x0), int(x1) + 30, 30)]
    poly(c, pts + [(x1, H + 500), (x0, H + 500)], col, a); return lambda x: y - ph * math.exp(-((x - peak) / wd) ** 2) + math.sin(x * 0.006) * 8


def steppe(c, t, dawn=1.0, hz=700, a=1.0, sun_=True):
    sky(c, lerp_col(DAYT, SKYT, dawn), lerp_col(DAYB, SKYB, dawn), hz, a)
    if sun_: sun(c, 1420, hz - 60, 70, a)
    for L, (col, am) in enumerate((((120, 110, 100), 60), ((104, 98, 82), 40))):
        col = lerp_col((150, 156, 128), col, dawn); pts = [(x, hz - 30 + L * 26 - am * (0.6 + 0.5 * math.sin(x * 0.0025 + L * 2) + 0.2 * math.sin(x * 0.009 + L))) for x in range(-400, W + 440, 40)]; poly(c, pts + [(W + 400, H + 500), (-400, H + 500)], col, a)


def hunter(c, x, y, h=200, a=1.0, walk=None, face=1, col=SKIN, bow=False, arm=None, carry=None, i=0):
    """Stone Age person in a hide tunic."""
    with at(c, x, y):
        if face < 0: c.scale(-1, 1)
        lg = 0.2 if walk is None else walk; sw = math.sin(lg * 6) * 0.35; p = P(col, a, stroke=h * 0.07)
        for s in (-1, 1): c.drawLine(0, -h * 0.42, s * math.sin(sw) * h * 0.42, 0, p)
        cpath(c, [('M', -h * 0.12, -h * 0.80), ('L', h * 0.12, -h * 0.80), ('L', h * 0.16, -h * 0.32), ('L', h * 0.05, -h * 0.35), ('L', -h * 0.04, -h * 0.30), ('L', -h * 0.16, -h * 0.34), ('Z',)], shade(HIDE, (0.85, 1.0, 1.12)[i % 3]), a)
        circle(c, 0, -h * 0.90, h * 0.085, col, a); cpath(c, [('M', -h * 0.09, -h * 0.87), ('Q', -h * 0.12, -h * 1.02, 0, -h * 1.0), ('Q', h * 0.1, -h * 1.0, h * 0.085, -h * 0.92), ('Q', 0, -h * 0.95, -h * 0.09, -h * 0.87), ('Z',)], (44, 28, 20), a)
        an = 1.2 if arm is None else arm; hx, hy = h * 0.06 + math.cos(an) * h * 0.32, -h * 0.74 + math.sin(an) * h * 0.32; c.drawLine(h * 0.06, -h * 0.74, hx, hy, P(col, a, stroke=h * 0.055))
        if bow: cpath(c, [('M', hx, hy - h * 0.3), ('Q', hx + h * 0.2, hy, hx, hy + h * 0.3)], WOODD, a, h * 0.025); line(c, hx, hy - h * 0.3, hx, hy + h * 0.3, 'cream', a * 0.7, 2)
        if carry == 'basket': cpath(c, [('M', hx - h * 0.1, hy - h * 0.02), ('L', hx + h * 0.16, hy - h * 0.02), ('L', hx + h * 0.12, hy + h * 0.14), ('L', hx - h * 0.06, hy + h * 0.14), ('Z',)], (170, 126, 66), a); oval(c, hx + h * 0.03, hy - h * 0.03, h * 0.12, h * 0.05, SOIL, a)
        if carry == 'wheat': [line(c, hx, hy + h * 0.1, hx + (j - 2) * h * 0.04, hy - h * 0.26, 'amber', a, h * 0.015) for j in range(5)]


def fox(c, x, y, s=1.0, a=1.0, col='amber', p=1.0, stroke=None):
    with at(c, x, y, s):
        cpath(c, [('M', -96, 30), ('L', -70, -14), ('Q', -20, -40, 40, -30), ('L', 62, -58), ('L', 74, -36), ('L', 90, -52), ('L', 94, -26), ('L', 124, -6), ('L', 92, 4), ('L', 66, 6), ('L', 58, 26), ('L', 84, 62), ('L', 70, 66), ('L', 36, 26), ('L', -34, 22), ('L', -46, 66), ('L', -60, 66), ('L', -58, 22), ('Q', -100, 60, -150, 40), ('Q', -140, 12, -96, 30), ('Z',)], col, a, stroke)


def snake(c, x, y, s=1.0, a=1.0, col='amber', t=0, p=1.0, L=300):
    pts = [(x + math.sin(k * 0.55 + t * 3) * 22 * s, y + k * L / 30 * s) for k in range(31)]; tip = polyline(c, pts, col, a, 16 * s, p)
    if p > 0.02: poly(c, [(tip[0] - 17 * s, tip[1] - 4 * s), (tip[0] + 17 * s, tip[1] - 4 * s), (tip[0], tip[1] + 34 * s)], col, a)


def vulture(c, x, y, s=1.0, a=1.0, col='amber', orb_=0.0, face=1):
    with at(c, x, y, s):
        c.scale(face, 1)
        cpath(c, [('M', -40, -20), ('Q', 20, -60, 60, -10), ('Q', 80, 40, 40, 90), ('L', 70, 160), ('L', 20, 120), ('Q', -30, 100, -50, 40), ('Z',)], col, a)
        cpath(c, [('M', -30, -16), ('Q', -54, -60, -36, -92), ('Q', -20, -116, 4, -98), ('Q', 4, -88, -10, -80), ('Q', -6, -50, 10, -34)], col, a, 18); cpath(c, [('M', -34, -106), ('Q', -78, -106, -72, -70), ('L', -40, -86), ('Z',)], col, a); circle(c, -28, -96, 5, INK, a)
        cpath(c, [('M', 40, -20), ('Q', 110, -90, 200, -84), ('L', 178, -58), ('L', 196, -40), ('L', 166, -26), ('L', 176, -2), ('L', 140, 4), ('L', 144, 28), ('L', 104, 24), ('Q', 70, 40, 46, 30), ('Z',)], col, a)
        for k in (-1, 1): line(c, 6 + k * 16, 110, 2 + k * 24, 176, col, a, 9)
        if orb_ > 0: circle(c, 212, -128, 34 * orb_, col, a)


def boar(c, x, y, s=1.0, a=1.0, col='amber'):
    with at(c, x, y, s):
        cpath(c, [('M', -110, -10), ('Q', -100, -60, -30, -62), ('Q', 10, -84, 50, -56), ('L', 96, -30), ('L', 134, 6), ('L', 128, 24), ('L', 92, 26), ('L', 60, 40), ('L', 60, 78), ('L', 38, 78), ('L', 36, 44), ('L', -54, 42), ('L', -58, 78), ('L', -80, 78), ('L', -84, 34), ('Q', -112, 26, -110, -10), ('Z',)], col, a)
        cpath(c, [('M', 104, 18), ('Q', 124, -4, 112, -22)], 'cream', a, 7); circle(c, 78, -16, 5, INK, a); [line(c, -60 + j * 22, -62, -66 + j * 22, -82, col, a, 6) for j in range(5)]


def scorpion(c, x, y, s=1.0, a=1.0, col='amber'):
    with at(c, x, y, s):
        oval(c, 0, 0, 34, 60, col, a); oval(c, 0, -62, 26, 22, col, a); cpath(c, [('M', 0, 56), ('Q', 0, 130, 50, 126), ('Q', 90, 118, 78, 70)], col, a, 15); poly(c, [(66, 78), (90, 74), (74, 38)], col, a)
        for g in (-1, 1):
            cpath(c, [('M', g * 20, -70), ('Q', g * 66, -90, g * 62, -134)], col, a, 12); cpath(c, [('M', g * 48, -128), ('Q', g * 40, -176, g * 66, -180), ('L', g * 62, -146), ('L', g * 86, -170), ('Q', g * 92, -136, g * 48, -128), ('Z',)], col, a); [line(c, g * 26, -24 + j * 24, g * 78, -44 + j * 34, col, a, 7) for j in range(4)]


def headless(c, x, y, s=1.0, a=1.0, col='amber'):
    with at(c, x, y, s): rrect(c, -30, -70, 60, 80, 14, col, a); [line(c, g * 26, -60, g * 66, -96, col, a, 14) for g in (-1, 1)]; [line(c, g * 16, 6, g * 34, 74, col, a, 16) for g in (-1, 1)]


def gazelle(c, x, y, s=1.0, a=1.0, t=0, col=(190, 140, 84), face=1):
    k = math.sin(t * 6)
    with at(c, x, y - abs(k) * 26 * s, s, -6 * k):
        c.scale(face, 1); oval(c, 0, 0, 90, 34, col, a); oval(c, 6, 14, 74, 20, 'cream', a); line(c, 70, -14, 112, -84, col, a, 22); oval(c, 128, -94, 32, 15, col, a); [cpath(c, [('M', 112, -104), ('Q', 100 - j * 10, -150, 120 - j * 12, -178)], INK, a, 6) for j in range(2)]
        for j, (bx, d) in enumerate(((-66, -1), (-50, -0.6), (56, 1), (70, 0.7))): line(c, bx, 16, bx + d * 50 * k, 108, col, a, 10)


def wheat(c, x, y, h=300, a=1.0, t=0, col='amber', wild=False):
    sw = math.sin(t * 1.4 + x) * 16; cpath(c, [('M', x, y), ('Q', x, y - h * 0.5, x + sw, y - h * 0.62)], col, a, max(3, h * 0.018))
    for k in range(7):
        yy = y - h * 0.62 - k * h * 0.052
        for g in (-1, 1):
            with at(c, x + sw + g * h * 0.03, yy, 1, g * (24 if not wild else 38)): oval(c, 0, 0, h * 0.018, h * 0.04, col, a); line(c, 0, -h * 0.03, 0, -h * 0.13, col, a * 0.8, max(1, h * 0.006))


def stonehenge(c, x, by, s=1.0, a=1.0, col=SIL):
    with at(c, x, by, s):
        for k, (dx, w_, h_) in enumerate(((-190, 34, 120), (-130, 34, 120), (-50, 40, 160), (20, 40, 160), (90, 34, 124), (150, 34, 124), (214, 30, 80))): rrect(c, dx - w_ / 2, -h_, w_, h_, 5, col, a)
        for x0, x1, y in ((-212, -108, -138), (-76, 46, -180), (68, 172, -142)): rrect(c, x0, y, x1 - x0, 24, 4, col, a)


def tablet(c, x, y, s=1.0, a=1.0, seed=2):
    with at(c, x, y, s):
        rrect(c, -80, -100, 160, 200, 26, (190, 128, 84), a, shadow=True); r = rng(seed)
        for i in range(6):
            for j in range(5):
                if r.random() < 0.82: xx = -56 + j * 27; yy = -72 + i * 29; poly(c, [(xx - 7, yy - 7), (xx + 7, yy - 5), (xx, yy + 5)], (110, 66, 40), a); line(c, xx, yy, xx + (r.random() - 0.5) * 14, yy + 15, (110, 66, 40), a, 4)


def house(c, x, by, w=200, h=110, a=1.0, col=MUD, lit=0.0, t=0, ladder=True, d=0.35):
    """Flat-roofed rectangular Neolithic house."""
    dd = w * d; poly(c, [(x - w / 2, by - h), (x - w / 2 + dd * 0.5, by - h - dd * 0.4), (x + w / 2 + dd * 0.5, by - h - dd * 0.4), (x + w / 2, by - h)], shade(col, 1.18), a); poly(c, [(x + w / 2, by - h), (x + w / 2 + dd * 0.5, by - h - dd * 0.4), (x + w / 2 + dd * 0.5, by - dd * 0.4), (x + w / 2, by)], shade(col, 0.7), a); rect(c, x - w / 2, by - h, x + w / 2, by, col, a)
    for k in range(5): circle(c, x - w * 0.4 + k * w * 0.2, by - h + 9, max(2, w * 0.018), WOODD, a)
    if lit: rect(c, x - w * 0.09, by - h * 0.62, x + w * 0.09, by, lerp_col(SOILD, (255, 190, 80), lit), a); glow(c, x, by - h * 0.3, w * 0.5, 'amber', 0.4 * lit * a)
    if ladder: [line(c, x + w * (0.24 + g * 0.05), by, x + w * (0.20 + g * 0.05), by - h * 1.3, WOODD, a, max(2, w * 0.018)) for g in (-1, 1)]; [line(c, x + w * 0.16, by - h * (0.2 + j * 0.24), x + w * 0.27, by - h * (0.2 + j * 0.24), WOODD, a, max(2, w * 0.014)) for j in range(5)]


def plan(c, cx, cy, r, a=1.0, p=1.0, n=11, label=None, hl=0.0, col=LIME, central=True):
    """Enclosure plan from above."""
    c.drawArc(skia.Rect(cx - r, cy - r, cx + r, cy + r), -90, 360 * clamp(p), False, P(lerp_col(shade(GR1, 1.05), PAL['amber'], hl), a, stroke=r * 0.15, cap='butt'))
    for k in range(n):
        q = clamp(p * 1.5 * n - k - n * 0.4); an = k * 2 * math.pi / n - math.pi / 2
        if q > 0:
            with at(c, cx + math.cos(an) * r, cy + math.sin(an) * r, q, math.degrees(an)): rrect(c, -r * 0.13, -r * 0.045, r * 0.26, r * 0.09, 3, col, a)
    if central:
        for g in (-1, 1): q = clamp((p - 0.7) * 3.4); rrect(c, cx + g * r * 0.27 - r * 0.06, cy - r * 0.19 * q, r * 0.12, r * 0.38 * q, 4, 'amber', a)
    if label: text(c, label, cx, cy + r * 1.5, r * 0.4, 'black', 400, 'amber', alpha=a)


def turkey(c, s, a=1.0, t=0, center=(35.5, 39.0), hl=True):
    return medmap(c, center, s, a, hl={'tr': (196, 160, 100)} if hl else None)


GT = (38.92, 37.22); URFA = (38.79, 37.16)


def scholar(c, x, y, h=420, a=1.0, glasses=True, col=(60, 84, 88), **k):
    p = fig(c, x, y, h, col, a, kind=None, **k)
    if glasses: [circle(c, x + h * (0.008 + g * 0.03), y - h * 0.875, h * 0.02, 'cream', a, max(2, h * 0.007)) for g in (-0.4, 1.2)]
    return p


def surveyor(c, x, y, h=300, a=1.0, walk=None, face=1, arm=None):
    fig(c, x, y, h, (40, 58, 60), a, kind='hat', walk=walk, face=face, arm=arm); rrect(c, x + face * h * 0.14 - h * 0.06, y - h * 0.52, h * 0.13, h * 0.17, 4, 'cream', a)


# ---------------- cold open ----------------
def b0(c, t, dur, ctx):
    q = cuer(ctx, dur); tr = q('In front of you'); r = prog(t, 0.6, max(1.5, tr), ease_io)
    with look(c, kf(t, [(0, 1.25), (dur, 1.0)], smooth), 960, kf(t, [(0, 420), (dur, 560)], smooth)):
        steppe(c, t, 1); wind_streaks(c, t, 0.12, 300, 700, 14, 260); hill(c, 860, ph=130, wd=900, col=(58, 50, 46)); glow(c, 960, 620, 700, 'amber', 0.35); ring(c, 960, 800, 560, 84, 300, 11, 1, t, sil=(30, 30, 34), rise=r); fig(c, 960, 1010, 250, (14, 20, 24), 1, kind='hood')
    text(c, '11,500 YEARS AGO', W / 2, 170, 104, 'black', 400, 'cream', alpha=fin(t, 0.4) * (1 - prog(t, tr, 0.5)), reveal=prog(t, 0.4, 1.0, smooth)); cap(c, 'A RING OF STONE GIANTS', t, tr, 150, 76, 'amber')


def b1(c, t, dur, ctx):
    q = cuer(ctx, dur); tw_ = q('weigh'); ta = q('And they have')
    with cam(c, t, dur, (1.0, 1.07), ((0, 0), (-20, 0))):
        steppe(c, t, 0.9, 760); rect(c, -300, 760, W + 300, H + 300, GR2); tpillar(c, 960, 960, 800, 1, arms=prog(t, ta - 0.2, 1.0), belt=0, glow_=0.3 * fin(t, ta))
        for k in range(3): p = pop(t, 0.3 + k * 0.35); hunter(c, 560, 960 - k * 226, 230 * max(0.02, p), clamp(p), i=k)
        a = fin(t, 1.3); line(c, 700, 960, 700, 960 - 800 * a, 'amber', a, 8); [line(c, 684, 960 - 800 * z, 716, 960 - 800 * z, 'amber', a, 8) for z in (0, a)]; tag(c, '5+ METERS', 700, 120, 54, 'amber', 'ink', a)
        if t > tw_: text(c, str(int(10 * clamp((t - tw_) / 0.8))), 1500, 560, 260, 'black', 400, 'amber'); text(c, 'TONS', 1500, 660, 90, 'black', 400, 'cream')
    slamtext(c, 'ARMS', t, ta, 880, 170, 'cream', 1500)


def b2(c, t, dur, ctx):
    q = cuer(ctx, dur); T = [q('Foxes'), q('snakes') - 0.1, q('and vultures')]
    with cam(c, t, dur, (1.0, 1.1), ((0, 0), (0, 20))):
        full(c, (44, 36, 30)); vgrad(c, -200, -200, W + 200, H + 200, (30, 40, 44), (90, 62, 34)); rect(c, 480, -200, 1440, H + 200, LIME); rect(c, 1290, -200, 1440, H + 200, LIMED); r = rng(5)
        for k in range(90): z = r.random(3); circle(c, 490 + z[0] * 940, z[1] * H, 2 + 4 * z[2], shade(LIME, 0.86), 0.7)
        p = prog(t, 0.1, 1.6, smooth)
        for g in (-1, 1): pts = [(960 + g * 420, 120), (960 + g * 430, 430), (960 + g * 90, 560)]; polyline(c, pts, (80, 50, 24), 1, 60, p); polyline(c, pts, 'amber', 1, 36, p); [line(c, 960 + g * 90, 530 + f * 24, 960 + g * 6, 536 + f * 26, 'amber', clamp(p * 4 - 3), 13) for f in range(4)]
        rect(c, 480, 780, 480 + 960 * prog(t, 1.2, 0.8), 830, 'amber'); [rect(c, 520 + j * 92, 792, 560 + j * 92, 818, (80, 50, 24), fin(t, 1.8)) for j in range(10)]
        for (fn, x, y, s), t0 in zip(((fox, 760, 270, 1.15), (None, 1180, 180, 1.0), (vulture, 960, 940, 0.9)), T):
            a = fin(t, t0, 0.4); (fn(c, x, y, s, a, (196, 70, 34)) if fn else snake(c, x, y, s, a, (196, 70, 34), t, a, 240)) if a > 0 else None


def b3(c, t, dur, ctx):
    q = cuer(ctx, dur)
    with cam(c, t, dur, (1.0, 1.05)):
        for k, (s, ph) in enumerate((('WRITING', 'no writing'), ('METAL', 'No metal'), ('POTTERY', 'No pottery'), ('FARMS', 'no farms'))):
            x = 285 + k * 450; t0 = q(ph); rrect(c, x - 195, 260, 390, 500, 24, 'panel', fin(t, 0.1 + k * 0.1), shadow=True); a = fin(t, 0.2 + k * 0.1) * (1 - 0.55 * fin(t, t0))
            if k == 0: tablet(c, x, 470, 1.2, a)
            elif k == 1: line(c, x - 60, 610, x + 30, 360, WOOD, a, 22); cpath(c, [('M', x - 20, 330), ('L', x + 90, 370), ('Q', x + 130, 440, x + 70, 480), ('L', x + 14, 420), ('Z',)], (206, 140, 70), a)
            elif k == 2: amphora(c, x, 480, 1.5, a)
            else: [wheat(c, x - 100 + j * 50, 620, 300, a, t) for j in range(5)]
            text(c, s, x, 710, 52, 'black', 400, 'cream', alpha=fin(t, 0.2)); z, al = slam(t, t0); cross(c, x, 470, 240 * z, 'amber', al) if al > 0 else None
    cap(c, "HERE'S THE PROBLEM", t, 0.1, 170, 64, 'cream')


def b4(c, t, dur, ctx):
    q = cuer(ctx, dur)
    with cam(c, t, dur, (1.0, 1.05)):
        for k, (s, ph) in enumerate((('WHO?', 'So who'), ('HOW OLD?', 'How do we'), ('A TEMPLE?', 'And why'))):
            p = prog(t, max(0.1, q(ph)), 0.5, back); x = 340 + k * 620
            if p <= 0: continue
            with at(c, x, 540, clamp(p), 0, 1):
                rrect(c, -270, -330, 540, 660, 30, 'panel', 1, stroke=('amber', 5), shadow=True)
                (lambda: hunter(c, 0, 90, 340, bow=True), lambda: hourglass(c, 0, -60, 300, 0.5, t), lambda: tpillar(c, 0, 100, 360, arms=1, belt=1))[k](); text(c, s, 0, 250, 78, 'black', 400, 'amber', shadow=False)
        if t > q('rethinking'): crack(c, 9, (1620, 200), (1540, 880), prog(t, q('rethinking'), 0.7), INK, 16, 1, 3)


def b5(c, t, dur, ctx):
    q = cuer(ctx, dur)
    with look(c, kf(t, [(0, 1.12), (dur, 1.0)], smooth), 960, 560):
        steppe(c, t, 1); hill(c, 900, ph=120, wd=900, col=(64, 54, 46)); ring(c, 960, 850, 600, 90, 260, 11, 1, t, col=(178, 150, 112), arms=1)
    topfade(c, 520, 0.7); text(c, 'GÖBEKLI TEPE', W / 2, 260, 170, 'black', 400, 'amber', alpha=fin(t, 0.1), reveal=prog(t, 0.1, 0.8, smooth)); text(c, 'older than writing', W / 2, 370, 72, 'serif', 400, 'cream', alpha=1, reveal=prog(t, 1.0, 1.0, smooth)); cap(c, 'STRANGER THAN THE LEGEND', t, q('and why'), 1000, 62, 'cream')


# ---------------- 1. The hill everyone missed ----------------
def b6(c, t, dur, ctx):
    q = cuer(ctx, dur); tp = q('In Turkish'); tn = q('And until')
    if t < tp:
        G = turkey(c, kf(t, [(0, 11.0), (tp, 13.0)], smooth), 1, t); text(c, 'TURKEY', *G(33.5, 39.3), 90, 'serif', 400, INK, shadow=False); pin(c, *G(*GT), t, 'GÖBEKLI TEPE', 1, 0.6, side='above', size=56); return
    u = t - tp
    with cam(c, u, dur - tp, (1.0, 1.06)):
        steppe(c, t, 0.2); hill(c, 900, ph=430 + 14 * math.sin(t * 2), wd=420, col=GRASS); oval(c, 960, 700, 20, 26, shade(GRASS, 0.7)); grass(c, 500, 1420, 900, t, 60, 40, 1, (110, 120, 66))
    cap(c, 'POTBELLY HILL', t, tp + 0.2, 200, 110, 'amber'); cap(c, 'ALMOST NOBODY HAD HEARD OF IT', t, tn, 1000, 58, 'cream')


def b7(c, t, dur, ctx):
    q = cuer(ctx, dur); tm = q('The mound')
    if t < tm:
        s = kf(t, [(0, 60), (tm, 150)], ease_io); G = turkey(c, s, 1, t, (38.85, 37.2)); u, g = G(*URFA), G(39.0 - 0.02, 37.27); circle(c, *u, 18, 'cream'); tag(c, 'ŞANLIURFA', u[0] - 40, u[1] + 60, 58, 'cream', 'ink', 1, align='right'); polyline(c, [u, g], 'cream', 1, 7, prog(t, 0.8, 1.2), dash=[16, 14]); pin(c, *g, t, 'GÖBEKLI TEPE', 1, 1.6, size=58); tag(c, '15 KM', (u[0] + g[0]) / 2 + 30, (u[1] + g[1]) / 2 + 60, 58, 'amber', 'ink', fin(t, 1.8), align='left'); compass_rose(c, 1700, 200, 90, 1, -math.pi / 2); return
    with cam(c, t - tm, dur - tm, (1.0, 1.06)):
        steppe(c, t, 0.2); hill(c, 880, ph=360, wd=520, col=GRASS); a = fin(t, tm + 0.2); line(c, 1500, 880, 1500, 880 - 360 * a, 'amber', 1, 10); [line(c, 1470, y, 1530, y, 'amber', a, 10) for y in (880, 520)]; line(c, 960, 520, 1500, 520, 'cream', a * 0.6, 4, dash=[14, 12]); text(c, '15 m', 1700, 730, 96, 'black', 400, 'amber', alpha=a); [person(c, 700 + k * 40, 700 - k * 8 + 6, 40, 'cream') for k in range(3)]


def b8(c, t, dur, ctx):
    q = cuer(ctx, dur)
    with cam(c, t, dur, (1.0, 1.06), ((30, 0), (-30, 0))):
        steppe(c, t, 0.15); y = hill(c, 900, ph=260, wd=640, col=GRASS); pickup(c, 330 + 60 * prog(t, 0, dur), 905, 380)
        for k in range(5): x = 620 + k * 150 + t * 34; surveyor(c, x, y(x) + 10, 230, 1, t + k * 0.3)
        for k, (s, col) in enumerate((('ISTANBUL', (180, 60, 50)), ('CHICAGO', (120, 40, 60)))):
            a = fin(t, q('Istanbul' if k == 0 else 'the University of') - 0.1); x = 640 + k * 700; line(c, x, 560, x, 230, 'cream', a, 8); fl = math.sin(t * 5 + k) * 10; poly(c, [(x, 232), (x + 330, 270 + fl), (x, 330)], col, a); text(c, s, x + 20, 292, 40, 'sans', 800, 'cream', align='left', alpha=a, shadow=False)
    date_box(c, '1963', 960, 170, fin(t, 0.1), 110)


def b9(c, t, dur, ctx):
    q = cuer(ctx, dur); ts = q('They also')
    with cam(c, t, dur, (1.0, 1.12)):
        full(c, (150, 146, 88)); [oval(c, 960, 560, 900 - k * 150, 560 - k * 95, shade((168, 148, 96), 1 - k * 0.045)) for k in range(5)]; r = rng(8).random((90, 4))
        for k, z in enumerate(r):
            p = prog(t, 0.3 + k * 0.02, 0.25); x, y = 960 + (z[0] - 0.5) * 1500, 560 + (z[1] - 0.5) * 850
            if p > 0:
                with at(c, x, y, p * (0.7 + z[2]), z[3] * 360): poly(c, [(-16, 8), (0, -20), (15, 9), (0, 15)], (74, 66, 60)); poly(c, [(-6, 6), (0, -14), (6, 6)], (116, 106, 96))
        for k in range(9): z = rng(k + 40).random(3); p = pop(t, ts + 0.2 + k * 0.15); x, y = 480 + (k % 5) * 230 + z[0] * 80, 330 + (k // 5) * 330 + z[1] * 120; rrect(c, x + 9, y + 13, 120 * p, 46 * p, 5, 'black', 0.35) if p else None; rrect(c, x, y, 120 * p, 46 * p, 5, (226, 210, 172)) if p else None
    cap(c, 'FLINT TOOLS', t, 0.3, 130, 70, 'cream', 1, ts); cap(c, 'LIMESTONE SLABS', t, ts + 0.1, 130, 70, 'amber')


def b10(c, t, dur, ctx):
    q = cuer(ctx, dur); tg = q('grave markers') - 0.4; tc = q('and decided')
    with cam(c, t, dur, (1.0, 1.06)):
        steppe(c, t, 0.15); y = hill(c, 900, ph=120, wd=800, col=GRASS); lv = prog(t, dur - 1.8, 1.8, ease_in)
        for k in range(4): x = 1060 + k * 200; rrect(c, x, y(x) - 60, 130, 80, 6, LIME); rect(c, x + 100, y(x) - 56, x + 128, y(x) + 14, LIMED);
        surveyor(c, 760 - 700 * lv, 900, 380, 1, t if lv > 0 else None, 1 if lv == 0 else -1, -0.1 if lv == 0 else None); surveyor(c, 520 - 700 * lv, 920, 360, 1, t if lv > 0 else None, 1 if lv == 0 else -1); p = pop(t, tg) * (1 - lv)
        if p > 0:
            [circle(c, 800 + k * 22, 470 - k * 40, 10 + k * 7, 'cream', clamp(p)) for k in range(3)]; cloud(c, 1010, 270, 2.2 * p, 1, 'cream'); [cpath(c, [('M', 850 + k * 110, 350), ('L', 850 + k * 110, 250), ('Q', 885 + k * 110, 200, 920 + k * 110, 250), ('L', 920 + k * 110, 350), ('Z',)], (120, 128, 128), clamp(p)) for k in range(3)]
    stamp(c, 'CEMETERY?', 1470, 560, t, tc + 0.6, 90, 'red', -8)


def b11(c, t, dur, ctx):
    q = cuer(ctx, dur); to = q('One of the most'); tw_ = q('and it would'); u = prog(t, 0.3, 1.4, ease_io)
    with cam(c, t, dur, (1.0, 1.06)):
        steppe(c, t, 0.15, 420); soil(c, 420, [(40, GRASS), (800, lerp_col(SOIL, SOILD, u))]);
        for k, (x, h) in enumerate(((330, 380), (640, 420), (960, 560), (1290, 430), (1600, 390))): tpillar(c, x, 440 - 14 + h, h, u, lerp_col(SOIL, LIME, u), glow_=0.25 * u); rrect(c, x - h * 0.25, 400, h * 0.5, 32, 4, LIME)
        [surveyor(c, 260 + k * 260 + t * 50, 418, 200, 1, t + k * 0.4) for k in range(4)]
    cap(c, 'THE TOPS OF THE PILLARS', t, 0.4, 130, 66, 'amber', 1, tw_); yv = int(lerp(1963, 1994, prog(t, tw_, max(0.8, dur - tw_ - 0.9), lambda z: clamp(z)))); date_box(c, str(yv), 960, 170, fin(t, tw_), 120)


def b12(c, t, dur, ctx):
    q = cuer(ctx, dur); td = q('He drove')
    if t < td:
        with cam(c, t, td, (1.0, 1.06)):
            glow(c, 1050, 560, 700, 'amber', 0.2); table(c, 960, 800, 1500); scholar(c, 620, 1010, 760, 1, arm=0.35); [rrect(c, 1000 + (k % 3) * 8, 760 - k * 12, 330, 12, 2, 'cream' if k % 2 else PAPY) for k in range(14)]; k = prog(t, td * 0.45, 0.8, back)
            with at(c, 1180, 420, 1, -4): rrect(c, -230, -170, 460, 340 * 1, 8, 'cream', 1, shadow=True); [rect(c, -190, -130 + j * 40, 190 - (j % 3) * 60, -118 + j * 40, INK, 0.25) for j in range(7)]; rrect(c, -200, -20, 400, 74, 8, 'amber', clamp(k)); text(c, 'Göbekli Tepe', 0, 34, 54, 'hand', 700, INK, alpha=clamp(k), shadow=False)
        date_box(c, '1994', 230, 180, fin(t, 0.1), 90); name_card(c, 1560, 190, 'KLAUS SCHMIDT', fin(t, q('named')), 'German archaeologist', size=52); return
    with cam(c, t - td, dur - td, (1.0, 1.05)):
        steppe(c, t, 0.2); hill(c, 860, ph=320, wd=420, peak=1350, col=GRASS); cpath(c, [('M', -200, 1000), ('Q', 700, 960, 1150, 830)], (196, 176, 130), 1, 46); u = prog(t, td, dur - td, smooth); x, y = mover(bez((-100, 985), (700, 965), (1130, 830)), u); pickup(c, x, y, 330 - 150 * u); [circle(c, x - 180 - k * 40, y - 10 - k * 6, 20 + k * 8, SAND1, 0.4 - k * 0.07) for k in range(5)]


def b13(c, t, dur, ctx):
    q = cuer(ctx, dur); tn = q("These weren't"); th = q('They were')
    with look(c, kf(t, [(0, 1.5), (th, 1.0)], ease_io), 960, kf(t, [(0, 380), (th, 560)], ease_io)):
        steppe(c, t, 0.2, 330); soil(c, 330, [(40, GRASS), (900, SOIL)]); p = prog(t, tn, 1.8, ease_io); h = 700; x, by = 960, 1010
        rrect(c, x - h * 0.25, by - h, h * 0.5, 56, 6, LIME); pts = [(x - h * .25, by - h), (x + h * .25, by - h), (x + h * .25, by - h * .79), (x + h * .105, by - h * .79), (x + h * .105, by), (x - h * .105, by), (x - h * .105, by - h * .79), (x - h * .25, by - h * .79), (x - h * .25, by - h)]; polyline(c, pts, 'amber', 1, 9, p, dash=[22, 14]); tpillar(c, x, by, h, 0.55 * prog(t, th, 0.8), glow_=0.4); scholar(c, 560, 336, 250, 1)
    cap(c, 'NOT A GRAVESTONE', t, tn, 130, 74, 'cream', 1, th); cap(c, 'THE HEAD OF SOMETHING HUGE', t, th, 130, 70, 'amber')


def b14(c, t, dur, ctx):
    q = cuer(ctx, dur); tw_ = q('What came'); d = prog(t, 0.5, max(2, tw_ - 0.5), smooth)
    with cam(c, t, dur, (1.0, 1.08)):
        steppe(c, t, 0.2, 380); tpillar(c, 960, 1000, 640, 1, glow_=0.3); soil(c, 380 + 520 * d, [(40 * (1 - d) + 4, GRASS), (900, SOIL)]); poly(c, [(-300, 380), (330, 380), (560, 1200), (-300, 1200)], SOILD); poly(c, [(2300, 380), (1590, 380), (1360, 1200), (2300, 1200)], SOILD)
        for k in range(4): x = (420, 640, 1290, 1500)[k]; y = 380 + (0 if k in (0, 3) else 520 * d); fig(c, x, y + 6, 230, (40, 58, 60), 1, kind='hat', held='shovel', arm=0.8 + 0.25 * math.sin(t * 4 + k), face=1 if x < 960 else -1)
        for k, (x, y, rr_) in enumerate(((360, 660, -8), (1560, 640, 7), (380, 900, 5))): s, al = slam(t, tw_ + 0.2 + k * 0.4); news(c, x, y, 470, [('TEMPLE?',), ('AMAZING',), ('SO OLD!',)][k], al, rr_, s, hl='HEADLINES')
    date_box(c, '1995', 960, 170, fin(t, 0.1), 110)


# ---------------- 2. Stone giants with hands ----------------
def b15(c, t, dur, ctx):
    q = cuer(ctx, dur); tm = q('roughly')
    with cam(c, t, dur, (1.0, 1.08)):
        full(c, GR2); r = rng(3).random((120, 3)); [circle(c, z[0] * 2100 - 90, z[1] * 1200 - 60, 3 + 6 * z[2], shade(GR2, 0.85 if z[2] > .5 else 1.15), 0.7) for z in r]; plan(c, 960, 500, 330, 1, prog(t, 0.2, 2.2, smooth), 12)
        a = fin(t, tm); [line(c, 960 - w_, y, 960 + w_ * 1, y, 'cream', a, 8) for w_, y in ((110, 930), (330, 1000))]; text(c, '10 m', 1130, 946, 50, 'black', 400, 'cream', align='left', alpha=a); text(c, '30 m', 1330, 1016, 50, 'black', 400, 'amber', align='left', alpha=a)
    cap(c, 'GREAT RINGS OF STONE', t, 0.3, 100, 62, 'amber')


def b16(c, t, dur, ctx):
    q = cuer(ctx, dur); te = q('Each has')
    if t < te:
        with cam(c, t, te, (1.0, 1.05)):
            full(c, GR2); [plan(c, x, y, rr_, 1, prog(t, 0.2 + k * 0.35, 1.0, smooth), n, 'ABCD'[k]) for k, (x, y, rr_, n) in enumerate(((420, 300, 150, 9), (820, 620, 160, 10), (1220, 300, 170, 11), (1560, 640, 190, 12)))]
        return
    with cam(c, t - te, dur - te, (1.0, 1.1)):
        steppe(c, t, 0.3, 520); rect(c, -300, 520, W + 300, H + 300, GR1); r2 = prog(t, q('and two'), 1.0, ease_out); ring(c, 960, 780, 640, 170, 300, 12, 1, t, central=max(0.01, 1.75 * r2), arms=0)
    cap(c, 'TWO GIANTS IN THE MIDDLE', t, q('and two') + 0.2, 120, 66, 'amber')


def b17(c, t, dur, ctx):
    q = cuer(ctx, dur); ts = q('Schmidt')
    with cam(c, t, dur, (1.0, 1.05)):
        a = 1 - prog(t, ts - 0.1, 0.4)
        if a > 0: glow(c, 960, 560, 700, 'amber', 0.2 * a); tpillar(c, 900, 980, 800, a); hunter(c, 620, 980, 250, a); p = prog(t, 0.4, 1.2); line(c, 1180, 980, 1180, 980 - 800 * p, 'amber', a, 10); [line(c, 1160, 980 - k * 72.7, 1200, 980 - k * 72.7, 'amber', a if 800 * p >= k * 72.7 else 0, 6) for k in range(12)]; text(c, f'{5.5 * p:.1f} m', 1510, 600, 170, 'black', 400, 'amber', alpha=a)
        b = fin(t, ts)
        if b > 0:
            balance(c, 960, 340, kf(t, [(ts, 0.24), (ts + 2.0, 0.0), (dur, 0.03)], ease_io), b, lambda c_, x, y, al: tpillar(c_, x, y + 6, 300, al), lambda c_, x, y, al: [pickup(c_, x - 50 + (k % 2) * 100, y + 2 - (k // 2) * 50, 110, al * fin(t, ts + 0.3 + k * 0.16), ((110, 150, 170), (190, 90, 70), (200, 170, 90))[k % 3]) for k in range(8)], 480); cap(c, '7 TO 10 TONS', t, q('between'), 950, 96, 'amber')


def pair(c, t, a=1.0, arms=0.0, belt=0.0, h=860, gap=330, by=1040, sweep=None, glow_=0.0):
    steppe(c, t, 1, 640, a, sun_=False); rect(c, -400, 640, W + 400, H + 400, (92, 72, 50), a); [tpillar(c, x, 760, 260, a, (120, 100, 78)) for x in (130, 380, 960, 1540, 1790)]
    for g in (-1, 1): tpillar(c, 960 + g * gap, by, h, a, arms=arms, belt=belt, glow_=glow_)
    if sweep is not None: x = lerp(300, 1700, sweep); p = skia.Paint(); p.setShader(skia.GradientShader.MakeLinear([(x - 200, 0), (x + 200, 0)], [C('amber', 0), C('amber', 0.35), C('amber', 0)])); c.drawRect(skia.Rect(-300, 0, W + 300, H + 200), p)


def b18(c, t, dur, ctx):
    q = cuer(ctx, dur)
    with cam(c, t, dur, (1.0, 1.18)): pair(c, t, sweep=prog(t, 0.2, dur - 0.2, smooth))
    cap(c, 'NOT JUST POSTS', t, 0.2, 130, 72, 'cream', 1, q('Look closely')); cap(c, 'ENCLOSURE D', t, q('two central'), 130, 66, 'amber')


def b19(c, t, dur, ctx):
    q = cuer(ctx, dur); th = q('Hands meet'); tb = q('Below them')
    with look(c, kf(t, [(0, 1.0), (dur, 1.12)], smooth), 960, 560):
        glow(c, 960, 540, 900, 'amber', 0.18); ar = clamp(0.7 * prog(t, 0.2, max(1, th - 0.4), smooth) + 0.3 * prog(t, th, 0.6)); tpillar(c, 960, 1080, 1010, 1, arms=ar, belt=prog(t, tb, 0.9))
        for s, x, y, tx, ty, t0 in (('ARM', 1430, 420, 1070, 430, 0.8), ('HANDS', 520, 720, 930, 748, th), ('BELT', 1430, 850, 1070, 836, tb), ('LOINCLOTH', 480, 960, 930, 930, q('and a loincloth'))): a = fin(t, t0); line(c, x + (90 if x < 960 else -90), y - 16, tx, ty, 'cream', a, 5); tag(c, s, x, y, 60, 'amber', 'ink', a)


def b20(c, t, dur, ctx):
    q = cuer(ctx, dur); tg = q('These pillars'); m = prog(t, 0.3, 0.8, ease_io) * (1 - prog(t, tg - 0.9, 0.8, ease_io))
    if t < tg:
        with cam(c, t, tg, (1.0, 1.05)):
            glow(c, 960, 560, 800, 'amber', 0.2); tpillar(c, 960, 960, 760, 1 - m, arms=1, belt=1)
            if m > 0: rrect(c, 960 - 80, 610 - 240, 160, 590, 60, 'amber', m); circle(c, 960, 270, 84, 'amber', m); rrect(c, 850, 380, 220, 90, 44, 'amber', m); [polyline(c, [(960 + g * 90, 420), (960 + g * 96, 640), (960 + g * 20, 730)], (200, 130, 20), m, 34) for g in (-1, 1)]
            a = fin(t, q('The excavators')); line(c, 1300, 260, 1160, 280, 'cream', a, 5); tag(c, 'HEAD', 1400, 278, 64, 'amber', 'ink', a)
        cap(c, 'THE T IS A BODY', t, 0.1, 1010, 78, 'cream'); return
    with cam(c, t - tg, dur - tg, (1.0, 1.1)): steppe(c, t, 1, 560); rect(c, -300, 560, W + 300, H + 300, (96, 76, 52)); ring(c, 960, 800, 640, 150, 330, 11, 1, t, arms=1, col=(196, 170, 128))
    cap(c, 'STONE PEOPLE IN A RING', t, tg + 0.2, 130, 72, 'amber')


ANIM = ((lambda c, x, y, s, a, t: snake(c, x, y - 90 * s, s * 0.7, a, 'amber', t)), (lambda c, x, y, s, a, t: fox(c, x, y, s, a)), (lambda c, x, y, s, a, t: boar(c, x, y, s, a)), (lambda c, x, y, s, a, t: vulture(c, x - 20 * s, y - 10 * s, s * 0.62, a)))


def b21(c, t, dur, ctx):
    q = cuer(ctx, dur); te = q('Every')
    with cam(c, t, dur, (1.0, 1.06)):
        full(c, GR2)
        for k in range(4): x = 300 + k * 440; plan(c, x, 480, 180, 1, 1, 10, 'ABCD'[k], central=False); circle(c, x, 480, 140, 'ink', 0.5); ANIM[k](c, x, 480, 0.95, prog(t, te + k * 0.4, 0.4), t)
    cap(c, 'EVERY RING HAS A FAVORITE', t, te, 130, 62, 'amber')


def b22(c, t, dur, ctx):
    q = cuer(ctx, dur); T = [0.0, q('Foxes'), q('Wild boars'), q('And in D') - 0.1]; i = max(k for k in range(4) if t >= T[k]); u = t - T[i]; d = (T + [dur])[i + 1] - T[i]
    with cam(c, u, d, (1.0, 1.1)):
        steppe(c, t, 1, 620, sun_=False); rect(c, -300, 620, W + 300, H + 300, (92, 72, 50)); tpillar(c, 760, 1060, 960, glow_=0.25); col = (176, 60, 28)
        if i == 0: [snake(c, 690 + k * 70, 330 + k * 20, 1.2, 1, col, t + k, prog(t, 0.1 + k * 0.2, 0.9), 480) for k in range(3)]
        elif i == 1: fox(c, 760 + 10 * math.sin(t * 5), 560 - 40 * abs(math.sin(t * 3)), 1.15, fin(t, T[1], 0.25), col)
        elif i == 2: boar(c, 760, 560, 1.05, fin(t, T[2], 0.25), col)
        else: vulture(c, 740, 500, 1.1, fin(t, T[3], 0.25), col); birds(c, t, 1, 9, 1100, 220, 4, 'cream')
    text(c, 'ABCD'[i], 1400, 520, 420, 'black', 400, 'amber', alpha=fin(u, 0, 0.25)); text(c, ('SNAKES', 'FOXES', 'WILD BOARS', 'BIRDS')[i], 1400, 680, 110, 'black', 400, 'cream', alpha=fin(u, 0.1, 0.25))


def b23(c, t, dur, ctx):
    q = cuer(ctx, dur); tn = q('Nobody')
    with cam(c, t, dur, (1.0, 1.06)):
        steppe(c, t, 0.6, 700); rect(c, -300, 700, W + 300, H + 300, GR1)
        for k in range(4):
            x = 270 + k * 460; [hunter(c, x + (j - 1) * 90, 930 + (j % 2) * 20, 240 - (j == 2) * 70, 1, i=j + k) for j in range(3)]; line(c, x + 20, 920, x + 20, 330, WOODD, 1, 12); a = fin(t, 0.3 + k * 0.3); fl = math.sin(t * 3 + k) * 8; poly(c, [(x + 24, 330), (x + 270, 340 + fl), (x + 250, 440 + fl), (x + 270, 540 + fl), (x + 24, 530)], ((40, 84, 84), (130, 60, 40), (70, 76, 50), (60, 64, 100))[k], a); ANIM[k](c, x + 135, 435, 0.62, a, t)
    cap(c, 'LIKE EMBLEMS?', t, q('like emblems') - 0.4, 180, 70, 'amber', 1, tn); cap(c, 'NOBODY KNOWS FOR SURE', t, tn, 180, 74, 'cream')


def b24(c, t, dur, ctx):
    q = cuer(ctx, dur); th = q('How do we')
    with cam(c, t, dur, (1.1, 1.0)):
        sky(c, (8, 24, 40), (40, 70, 90), 800); stars(c, t, 1, 120, 560); rect(c, -300, 800, W + 300, H + 300, (24, 34, 38)); ring(c, 960, 880, 560, 80, 200, 11, 1, t, sil=(14, 24, 30)); p = fin(t, 0.8, 0.8); cx, cy, R = 960, 470, 300; circle(c, cx, cy, R, 'ink', 0.6 * p); circle(c, cx, cy, R, 'amber', p, 9)
        for k in range(60): z = k * math.pi / 30; L = 34 if k % 5 == 0 else 16; line(c, cx + math.cos(z) * R * .95, cy + math.sin(z) * R * .95, cx + math.cos(z) * (R * .95 - L), cy + math.sin(z) * (R * .95 - L), 'cream', p * .8, 5)
        for sp, L, w_ in ((-3.0, .55, 13), (-14.0, .8, 8)): z = -math.pi / 2 + sp * t; line(c, cx, cy, cx + math.cos(z) * R * L, cy + math.sin(z) * R * L, 'amber', p, w_)
    slamtext(c, 'HOW DO WE KNOW?', t, th, 990, 110, 'cream')


# ---------------- 3. Older than anyone thought ----------------
def b25(c, t, dur, ctx):
    q = cuer(ctx, dur); tc = q('So the team'); tr = q('Radiocarbon')
    with cam(c, t, dur, (1.0, 1.05)):
        a = 1 - prog(t, tr - 0.1, 0.4)
        if a > 0: tpillar(c, 700, 960, 720, a); rrect(c, 1010, 380, 60, 260, 30, (180, 220, 220), a * 0.5, stroke=('cream', 5)); bulb(c, 1450, 480, 1.9, a, prog(t, tc, 0.3), t); scientist(c, 1450, 1010, 330, a)
        if a > 0 and t < tc + 0.6: stamp(c, 'NO CARBON', 740, 560, t, 0.7, 100, 'red', -8, a)
        b = fin(t, tr)
        if b > 0:
            for k, x in enumerate((420, 780, 1140, 1500)):
                circle(c, x, 480, 150, 'panel', b); circle(c, x, 480, 150, 'green', b, 5)
                if k == 0: wheat(c, x, 610, 330, b, t)
                elif k == 1: cpath(c, [('M', x, 580), ('Q', x - 100, 500, x, 380), ('Q', x + 100, 500, x, 580), ('Z',)], 'green', b); line(c, x, 580, x, 410, (50, 110, 70), b, 6)
                elif k == 2: line(c, x - 60, 530, x + 60, 430, 'cream', b, 26); [circle(c, x + g * 62 + d, 480 - g * 52 + d * g, 20, 'cream', b) for g in (-1, 1) for d in (-11, 11)]
                else: gazelle(c, x - 14, 490, 0.75, b, 0)
    cap(c, "YOU CAN'T CARBON DATE A STONE", t, 0.2, 150, 58, 'cream', 1, tr); cap(c, 'ONLY THINGS THAT WERE ONCE ALIVE', t, tr + 0.2, 850, 62, 'amber')


def b26(c, t, dur, ctx):
    q = cuer(ctx, dur); td = q('When they die'); th = q('and half'); tm = q('Measure')
    with cam(c, t, dur, (1.0, 1.04)):
        gone = clamp((t - td) / max(1, tm - td));
        rrect(c, 120, 230, 640, 660, 26, 'panel', 1, shadow=True); gazelle(c, 410, 600, 1.75, 1 - 0.5 * prog(t, td, 0.8), t if t < td else 0); r = rng(9).random((60, 3))
        for k, z in enumerate(r):
            on = 1 - prog(t, td + z[2] * (tm - td) * 1.7, 0.4); x, y = 170 + z[0] * 540, 300 + z[1] * 480; circle(c, x, y, 11, 'amber', 0.25 + 0.75 * on if on > 0.02 else 0.08); glow(c, x, y, 30, 'amber', 0.4 * on)
        tag(c, 'CARBON-14', 440, 860, 48, 'amber', 'ink', 1); x0, y0 = 900, 840; line(c, x0, 280, x0, y0, 'cream', 1, 6); line(c, x0, y0, 1800, y0, 'cream', 1, 6); p = prog(t, td, max(1.5, tm - td), smooth); f = lambda u: (x0 + u * 860, y0 - 500 * 0.5 ** (u * 3)); polyline(c, [f(u / 40) for u in range(41)], 'amber', 1, 11, p)
        for k in (1, 2, 3): a = fin(t, th + k * 0.3 - 0.3); x, y = f(k / 3); line(c, x, y0, x, y, 'muted', a, 4, dash=[10, 10]); circle(c, x, y, 13, 'cream', a); text(c, ('½', '¼', '⅛')[k - 1], x + 10, y - 30, 64, 'black', 400, 'cream', alpha=a); text(c, f'{5730 * k:,}', x - 14, y0 + 54, 40, 'sans', 800, 'muted', alpha=a)
        text(c, 'years', 1760, y0 + 110, 36, 'sans', 600, 'muted')
        a = pop(t, tm + 0.1); clock_icon(c, 1560, 380, 140 * a, 1, t * 0.6, t * 5) if a > 0 else None
    cap(c, 'A NATURAL CLOCK', t, tm, 150, 72, 'amber'); cap(c, 'HALF GONE EVERY 5,730 YEARS', t, th, 150, 58, 'cream', 1, tm)


def b27(c, t, dur, ctx):
    q = cuer(ctx, dur); tr = q('The results')
    with cam(c, t, dur, (1.0, 1.1)):
        rect(c, -300, -300, W + 300, H + 300, LIME); r = rng(7); [circle(c, z[0] * 2100 - 90, z[1] * 1200 - 60, 3 + 8 * z[2], shade(LIME, 0.88), 0.7) for z in r.random((130, 3))]; g = prog(t, 0.3, max(2, tr - 0.3), smooth)
        for k in range(46): z = r.random(4); circle(c, 200 + z[0] * 1520, 300 + z[1] * 520, (30 + 80 * z[2]) * clamp(g * 1.6 - z[3] * 0.6), (222, 150, 50), 0.55)
        text(c, 'mineral crust', 960, 930, 60, 'hand', 700, (90, 60, 30), alpha=fin(t, 0.8), shadow=False)
    stamp(c, 'TOO YOUNG', 960, 540, t, q('too young') - 0.2, 200, 'red', -8)


def b28(c, t, dur, ctx):
    q = cuer(ctx, dur); tb = q('Buried inside'); to = q('were tiny')
    with cam(c, t, dur, (1.0, 1.06)):
        for i in range(6):
            for j in range(4): z = rng(i * 7 + j).random(2); rrect(c, 60 + j * 180 + (i % 2) * 60, 190 + i * 130, 168, 118, 24, shade((150, 134, 104), 0.85 + 0.3 * z[0]))
        rect(c, 850, -200, 960, H + 200, (222, 206, 172)); [circle(c, 860 + z[0] * 90, z[1] * H, 4 + 4 * z[2], (70, 48, 30), fin(t, tb)) for z in rng(4).random((60, 3))]; p = prog(t, tb, 0.8, back)
        if p > 0:
            line(c, 900, 540, 1360, 560, 'cream', 1, 5); pa = skia.Path(); pa.addCircle(1420, 560, 330 * p); c.save(); c.clipPath(pa, True); full(c, (226, 212, 180)); [circle(c, 1100 + z[0] * 640, 240 + z[1] * 640, 4 + 10 * z[2], (206, 190, 156)) for z in rng(6).random((70, 3))]
            lift = prog(t, to + 0.6, 1.2, ease_io)
            for k, z in enumerate(rng(8).random((13, 3))):
                x, y = 1190 + z[0] * 460, 330 + z[1] * 440; k == 0 and (x := 1420); y = (560 - 170 * lift) if k == 0 else y; glow(c, x, y, 50, 'amber', 0.6 * fin(t, to))
                with at(c, x, y, 1.2, z[2] * 180): cpath(c, [('M', -24, 0), ('Q', 0, -14, 24, 0), ('Q', 0, 14, -24, 0), ('Z',)], (74, 52, 30))
            c.restore(); circle(c, 1420, 560, 330 * p, 'cream', 1, 12); a = fin(t, to); y = 545 - 170 * lift; [polyline(c, [(1420 + g * 16, y + 14), (1420 + g * 40, y - 170), (1430, y - 420)], SILVER, a, 14) for g in (-1, 1)]
    cap(c, 'WALL PLASTER', t, tb, 110, 62, 'cream', 1, to + 0.4); cap(c, 'BITS OF ORGANIC MATERIAL', t, to + 0.4, 1000, 60, 'amber')


def tlx(lo, hi, x0=180, x1=1740): return lambda yr: lerp(x0, x1, (yr - lo) / (hi - lo))


def axis(c, X, y, ticks, a=1.0, p=1.0, size=40):
    line(c, X(ticks[0]), y, lerp(X(ticks[0]), X(ticks[-1]), p), y, 'muted', a, 7)
    for yr in ticks: line(c, X(yr), y - 14, X(yr), y + 14, 'muted', a, 5); text(c, f'{-yr:,} BCE' if yr < 0 else ('TODAY' if yr > 1900 else f'{yr} CE'), X(yr), y + 66, size, 'sans', 800, 'muted', alpha=a)


def b29(c, t, dur, ctx):
    q = cuer(ctx, dur); td = q('dated to'); tc = q('Charcoal'); X = tlx(-10500, -8500)
    with cam(c, t, dur, (1.0, 1.05)):
        axis(c, X, 780, (-10500, -10000, -9500, -9000, -8500), 1, prog(t, 0.1, 0.8)); p = prog(t, td, 0.5, back); w_ = X(-9300) - X(-9700); glow(c, X(-9500), 700, 330, 'amber', 0.5 * p); rrect(c, X(-9700), 780 - 150 * p, w_, 150 * p, 12, 'amber', 1) if p > 0 else None; text(c, '9700–9300 BCE', X(-9500), 560, 100, 'black', 400, 'amber', alpha=fin(t, td + 0.2))
        u = prog(t, 0.2, max(0.6, td), ease_in); rrect(c, X(-9500) - 90, lerp(180, 640, u) - 45, 180, 90, 10, (226, 212, 180), 1 - prog(t, td + 0.2, 0.3)); tag(c, 'PLASTER', X(-9500) - 250, 730, 46, 'cream', 'ink', fin(t, td)); u = prog(t, tc, 0.9, ease_in)
        if t > tc:
            with at(c, X(-9500), lerp(-100, 705, u), 1.2, 10): poly(c, [(-60, 20), (-40, -26), (20, -34), (64, -4), (40, 32), (-20, 38)], (34, 32, 32)); poly(c, [(-20, -14), (14, -20), (24, 6), (-6, 14)], (62, 58, 56))
        tag(c, 'CHARCOAL', X(-9500) + 260, 730, 46, 'cream', 'ink', fin(t, tc + 0.9))
    cap(c, 'TWO CLUES, SAME ANSWER', t, q('gave dates'), 980, 60, 'cream')


def b30(c, t, dur, ctx):
    q = cuer(ctx, dur); tb = q('which made'); tm = q('puts the'); X = tlx(-10000, -7500)
    with cam(c, t, dur, (1.0, 1.05)):
        axis(c, X, 800, (-10000, -9500, -9000, -8500, -8000, -7500), 1, prog(t, 0.1, 0.8), 36); p = prog(t, tm, 1.0, ease_io); rrect(c, X(-9600), 700, (X(-8200) - X(-9600)) * p, 100, 12, 'amber', 1) if p > 0 else None; [tpillar(c, X(-9500 + k * 240), 700, 190, clamp(p * 6 - k)) for k in range(6)]; text(c, '9600 – 8200 BCE', 960, 960, 90, 'black', 400, 'amber', alpha=fin(t, q('between')))
        s = pop(t, tb); gold_badge(c, 960, 290, 170 * s, ['WORLD', 'HERITAGE', '2018']) if s > 0 else None


def b31(c, t, dur, ctx):
    q = cuer(ctx, dur); ts = q('The first ditch'); tg = q('Göbekli'); X = tlx(-10000, 2026)
    with cam(c, t, dur, (1.0, 1.05)):
        axis(c, X, 760, (-10000, -8000, -6000, -4000, -2000, 2026), 1, prog(t, 0.1, 0.8), 34); a = fin(t, ts); stonehenge(c, X(-3000), 756, 0.8, a, 'cream'); tag(c, 'STONEHENGE, 3000 BCE', X(-3000), 900, 44, 'cream', 'ink', a); a = fin(t, tg - 0.2); tpillar(c, X(-9500), 756, 330, a, arms=1, belt=1, glow_=0.4); tag(c, 'GÖBEKLI TEPE', X(-9500) + 20, 900, 44, 'amber', 'ink', a)
        p = prog(t, tg + 0.5, 1.0, ease_io); line(c, X(-9500), 360, lerp(X(-9500), X(-3000), p), 360, 'amber', 1, 9) if p > 0 else None; [line(c, x, 335, x, 385, 'amber', p, 9) for x in (X(-9500), X(-3000))]; text(c, f'{int(6000 * p):,}+ YEARS', (X(-9500) + X(-3000)) / 2, 300, 120, 'black', 400, 'amber', alpha=clamp(p * 4))


def b32(c, t, dur, ctx):
    q = cuer(ctx, dur); X = tlx(-10000, 2026); tw_ = q('comes about')
    with cam(c, t, dur, (1.0, 1.05)):
        axis(c, X, 760, (-10000, -8000, -6000, -4000, -2000, 2026), 1, 1, 34); tpillar(c, X(-9500), 756, 330, 1, arms=1, belt=1, glow_=0.3); p = pop(t, 0.5); tablet(c, X(-3300), 610, 1.3 * p) if p > 0 else None; tag(c, 'FIRST KNOWN WRITING', X(-3300), 900, 48, 'cream', 'ink', fin(t, 0.7)); p = prog(t, tw_, 1.0, ease_io); arrow(c, X(-9500) + 90, 420, X(-3300) - 130, 420, 'amber', clamp(p * 5), 10, p, 34) if p > 0 else None; text(c, '6,000 YEARS LATER', (X(-9500) + X(-3300)) / 2, 370, 84, 'black', 400, 'amber', alpha=fin(t, tw_ + 0.2))


def b33(c, t, dur, ctx):
    q = cuer(ctx, dur); tf = q('Stonehenge would'); tp = q('than it is'); X = tlx(-9500, 2026, 260, 1700)
    with cam(c, t, dur, (1.0, 1.05)):
        y = 720; line(c, X(-9500), y, X(2026), y, 'muted', 1, 8); tpillar(c, X(-9500) - 90, y, 300, 1, arms=1, belt=1); hunter(c, X(-9500) + 40, y, 210, 1, arm=-0.05); line(c, X(-9500) + 90, y - 156, X(-9500) + 180, y - 162, WOOD, 1, 18); stonehenge(c, X(-3000), y, 0.62, 1, 'cream'); fig(c, X(2026), y, 230, (110, 150, 170), 1, face=-1, arm=-0.05); line(c, X(2026) - 60, y - 176, X(2026) - 150, y - 182, 'cream', 1, 16)
        text(c, 'GÖBEKLI TEPE', X(-9500), y + 70, 40, 'sans', 800, 'amber'); text(c, 'STONEHENGE', X(-3000), y + 70, 40, 'sans', 800, 'cream'); text(c, 'YOU', X(2026), y + 70, 40, 'sans', 800, 'blue')
        for a0, a1, s, col, t0, yy in ((-9500, -3000, '6,500 YEARS', 'amber', tf, 420), (2026, -3000, '5,000 YEARS', 'blue', tp, 420)): p = prog(t, t0, 1.2, ease_io); arrow(c, X(a0), yy, X(a1) - (18 if a0 < a1 else -18), yy, col, clamp(p * 5), 12, p, 36) if p > 0 else None; text(c, s, (X(a0) + X(a1)) / 2, yy - 46, 70, 'black', 400, col, alpha=fin(t, t0 + 0.4))
    cap(c, 'THINK ABOUT THAT', t, 0.1, 180, 64, 'cream')


def textbook(c, x, y, w=520, h=680, a=1.0, s=1.0):
    with at(c, x, y, s): rrect(c, -w / 2, -h / 2, w, h, 16, (150, 60, 50), a, shadow=True); rrect(c, -w / 2, -h / 2, 50, h, 14, (108, 40, 34), a); rrect(c, -w / 2 + 80, -h / 2 + 40, w - 120, h - 80, 10, None, a, stroke=('gold', 5)); text(c, 'THE STORY OF', 24, -70, 42, 'sans', 800, 'cream', alpha=a, shadow=False); text(c, 'CIVILIZATION', 24, 0, 56, 'serif', 400, 'amber', alpha=a, shadow=False)


def b34(c, t, dur, ctx):
    q = cuer(ctx, dur); tb = q('Because'); s = 1 + 0.12 * (1 - prog(t, tb - 0.2, 0.25))
    with cam(c, t, dur, (1.0, 1.08)): glow(c, 960, 560, 700, 'red', 0.2 * fin(t, tb)); textbook(c, 960, 560, s=s); crack(c, 21, (1000, 210), (900, 930), prog(t, tb + 0.4, 1.0), (14, 10, 10), 15, 1, 4, 12, 0.3, 'amber')
    cap(c, 'A HUGE PROBLEM', t, 0.4, 130, 76, 'red')


# ---------------- 4. Temple before farming? ----------------
def flow(c, t, items, T, y=560, a=1.0, x0=300, dx=330, rev=0.0):
    n = len(items)
    for k, s in enumerate(items):
        p = pop(t, T[k]); j = lerp(k, n - 1 - k, rev); x = x0 + j * dx; yy = y + math.sin(rev * math.pi) * 180 * (1 if k % 2 else -1)
        if k and rev < 0.05: arrow(c, x - dx + 130, y, x - 135, y, 'cream', a * fin(t, T[k] - 0.2) * (1 - rev * 20), 9, 1, 28)
        if p <= 0: continue
        with at(c, x, yy, p):
            rrect(c, -120, -130, 240, 290, 20, 'cream', a, shadow=True)
            if s == 'FARMING': [wheat(c, -50 + j_ * 50, 80, 200, a, t, (206, 146, 30)) for j_ in range(3)]
            elif s == 'SURPLUS': [cpath(c, [('M', -20 + z, 70), ('Q', -56 + z, 20, -16 + z, -26), ('L', 16 + z, -26), ('Q', 56 + z, 20, 20 + z, 70), ('Z',)], (186, 146, 90), a) for z in (-50, 50, 0)]
            elif s == 'VILLAGES': [house(c, z, 74, 90, 60, a, ladder=False) for z in (-56, 50)]
            elif s == 'PRIESTS': fig(c, 0, 80, 190, (90, 60, 110), a, kind='hood', staff='staff')
            else: facade(c, 0, 80, 200, a, n=4)
            text(c, s, 0, 134, 36, 'black', 400, INK, alpha=a, shadow=False)


def b35(c, t, dur, ctx):
    q = cuer(ctx, dur)
    with cam(c, t, dur, (1.0, 1.05)): textbook(c, 960, 620, a=1 - prog(t, q('First, people') - 0.3, 0.4), s=0.95); flow(c, t, ('FARMING', 'SURPLUS', 'VILLAGES'), (q('First, people'), q('Farming creates') + 0.3, q('and surplus') + 0.4), 580, 1, 460, 500)
    cap(c, 'THE TEXTBOOK STORY', t, 0.2, 200, 72, 'amber')


def b36(c, t, dur, ctx):
    q = cuer(ctx, dur); tf = q('Göbekli'); rv = prog(t, q('flip that') - 0.3, 1.2, ease_io)
    with cam(c, t, dur, (1.0, 1.04)): flow(c, t, ('FARMING', 'SURPLUS', 'VILLAGES', 'PRIESTS', 'TEMPLES'), (-1, -1, -1, q('priests') - 0.3, q('temples') - 0.2), 580, 1, 270, 345, rv)
    cap(c, 'TEMPLES COME LAST', t, 0.3, 190, 70, 'cream', 1, tf); cap(c, 'UPSIDE DOWN', t, q('upside') - 0.2, 190, 90, 'amber')


def b37(c, t, dur, ctx):
    q = cuer(ctx, dur); ta = q('The animal'); tb = q('The builders')
    with cam(c, t, dur, (1.0, 1.05), ((20, 0), (-20, 0))):
        steppe(c, t, 0.4, 720); rect(c, -300, 720, W + 300, H + 300, GR1); [wheat(c, 120 + k * 62 + (k % 3) * 10, 960 + (k % 3) * 30, 400, 1, t, (196, 160, 60), True) for k in range(9)]; grass(c, -100, W + 100, 1000, t, 120, 70, 1, (150, 140, 70)); x = lerp(700, 1750, prog(t, ta - 0.2, max(1, dur - ta), smooth)); gazelle(c, x, 760, 1.5, fin(t, ta - 0.3), t); hunter(c, x - 620, 960, 330, fin(t, tb - 0.2), t, bow=True, arm=-0.1)
    tag(c, 'WILD WHEAT', 370, 460, 60, 'amber', 'ink', fin(t, 0.4)); tag(c, 'WILD GAME', 1300, 460, 60, 'amber', 'ink', fin(t, ta)); cap(c, 'HUNTER-GATHERERS', t, tb, 180, 90, 'cream')


def b38(c, t, dur, ctx):
    q = cuer(ctx, dur); tq = q("'This") - 0.1
    with cam(c, t, dur, (1.0, 1.06)): steppe(c, t, 1, 760); rect(c, -300, 760, W + 300, H + 300, (30, 30, 32)); ring(c, 960, 900, 700, 90, 300, 11, 1, t, sil=(18, 22, 26)); rect(c, -300, -300, W + 300, H + 300, (6, 20, 26), 0.7)
    text(c, '“This is the first human-built holy place.”', W / 2, 430, 110, 'serif', 400, 'amber', reveal=clamp((t - tq) / 2.0), maxw=1500); text(c, 'Klaus Schmidt, to Smithsonian magazine', W / 2, 760, 46, 'sans', 700, 'cream', alpha=fin(t, 0.6))


def b39(c, t, dur, ctx):
    q = cuer(ctx, dur); tr = q('Maybe it was')
    with cam(c, t, dur, (1.0, 1.08)):
        full(c, (146, 128, 82)); [oval(c, 960, 560, 1000 - k * 160, 620 - k * 100, shade((168, 148, 96), 1 - k * 0.05)) for k in range(5)]; plan(c, 960, 560, 110, 1, 1, 10); glow(c, 960, 560, 330, 'amber', 0.5 * fin(t, tr)); u = prog(t, 0.2, dur - 0.6, smooth)
        for g in range(9): an = g * 2 * math.pi / 9 + 0.3; [person(c, 960 + math.cos(an + (j - 1.5) * 0.06) * (lerp(1100, 230, u) + j * 26), 580 + math.sin(an + (j - 1.5) * 0.06) * (lerp(700, 160, u) + j * 18), 80, (60, 40, 26), walk=t + j * 0.4 + g) for j in range(4)]
    cap(c, 'NOT FARMING...', t, q("Maybe it wasn't"), 130, 70, 'cream', 1, tr); cap(c, 'RELIGION?', t, tr, 140, 110, 'amber')


def haul(c, x, y, h=420, a=1.0, t=0, n=7):
    """Team hauling a T-pillar on rollers to the right."""
    [circle(c, x - 180 + k * 74 + (t * 40 % 74), y - 18, 18, WOOD, a) for k in range(6)]
    with at(c, x + 210, y - 80, 1, 90): tpillar(c, 0, h * 0.95, h, a)
    for k in range(n): px = x + 330 + k * 105; hx, hy = puller(c, px, y + (k % 2) * 10, 200, t + k * 0.4, SKIN, a)
    line(c, x + 200, y - 80, x + 330 + (n - 1) * 105 + 80, y - 118, (206, 170, 110), a, 9)


def b40(c, t, dur, ctx):
    q = cuer(ctx, dur); tf = q('and to feast'); tw_ = q('And feeding')
    with cam(c, t, dur, (1.0, 1.05), ((40, 0), (-30, 0))):
        steppe(c, t, 0.6, 620); rect(c, -300, 620, W + 300, H + 300, GR1); haul(c, 120 + t * 14, 800, 420, 1, t); a = fin(t, tf); campfire(c, 1420, 1000, 1.0, t, a); [hunter(c, x, 1010, 190, a, face=f, i=k, arm=0.1) for k, (x, f) in enumerate(((1250, 1), (1330, 1), (1520, -1), (1610, -1)))]; a = fin(t, tw_); [wheat(c, 110 + k * 50, 1060, 260, a, t, (196, 160, 60), True) for k in range(9)]; [hunter(c, x, 1040, 230, a, carry='wheat', i=k, arm=0.4) for k, x in enumerate((640, 800))]
    cap(c, 'RAISE. FEAST. REPEAT.', t, tf, 150, 70, 'amber', 1, tw_); cap(c, 'FEEDING WORKERS = GROWING GRAIN?', t, tw_ + 0.3, 150, 60, 'cream')


def b41(c, t, dur, ctx):
    q = cuer(ctx, dur); td = q('A 1997'); te = q('einkorn'); tk = q('Karacadağ')
    G = turkey(c, kf(t, [(0, 62), (dur, 70)], smooth), 1, t, (39.0, 37.6)); g = G(*GT); pin(c, *g, t, 'GÖBEKLI TEPE', 1, 0.1, side='below', size=50); kx, ky = G(39.83, 37.72); a = fin(t, tk - 0.3); glow(c, kx, ky, 260, 'amber', 0.6 * a); [mountain(c, kx - 90 + k * 90, ky + 40, 170, 130 + (k % 2) * 40, lerp_col((120, 100, 70), (226, 150, 50), a), 1, False) for k in range(3)]; tag(c, 'KARACADAĞ', kx, ky + 110, 54, 'amber', 'ink', a)
    m = prog(t, te, 0.8, ease_io); x = 330; rrect(c, 90, 150, 480, 800, 26, 'ink', 0.8 * fin(t, td), stroke=('amber', 4))
    if t > td:
        for k in range(26):
            y = 230 + k * 24; w_ = math.sin(k * 0.42 + t * 1.6) * 110; al = 1 - m; line(c, x - w_, y, x + w_, y, 'cream', 0.5 * al, 4); circle(c, x - w_, y, 11, 'amber', al); circle(c, x + w_, y, 11, 'blue', al)
        wheat(c, x, 860, 620, m, t); text(c, 'EINKORN', x, 920, 60, 'black', 400, 'amber', alpha=m); text(c, 'DNA STUDY, 1997', x, 215, 40, 'sans', 800, 'cream', alpha=fin(t, td))


def b42(c, t, dur, ctx):
    q = cuer(ctx, dur); tm = q('And it made')
    with cam(c, t, dur, (1.0, 1.06)):
        tpillar(c, 960, 1080, 700, 0.35, arms=1, belt=1, glow_=0.5); slamtext(c, 'TEMPLE FIRST?', t, 0.05, 330, 170, 'amber')
        for k in range(5): p = prog(t, tm + k * 0.22, 0.6, ease_out); news(c, lerp(-400 if k % 2 else 2300, 250 + k * 355, p), 700 + (k % 2) * 90, 360, [('WOW',), ('TEMPLE',), ('OLDEST',), ('WHO?',), ('FIRST',)][k], clamp(p * 3), (k - 2) * 5, 0.95, hl='MAGAZINE')
        for k in range(6): z = rng(int(t * 5) + k * 9).random(3); glow(c, z[0] * W, z[1] * H, 200, 'white', 0.55 * z[2] * fin(t, tm)) if t > tm else None


def b43(c, t, dur, ctx):
    q = cuer(ctx, dur); tc = q('Some of them')
    with cam(c, t, dur, (1.0, 1.08)):
        k = prog(t, 0.2, 1.4); sky(c, lerp_col((60, 100, 120), (6, 16, 32), k), lerp_col((230, 180, 120), (40, 60, 80), k), 940); stars(c, t, k, 130, 640); hill(c, 900, ph=180, wd=640, col=(24, 32, 36)); ring(c, 960, 770, 300, 34, 130, 9, 1, t, sil=(12, 18, 22)); u = prog(t, tc - 0.3, 1.8, lambda z: clamp(z))
        if 0 < u < 1:
            x, y = lerp(100, 1900, u), lerp(60, 640, u)
            for j in range(26): circle(c, x - j * 26, y - j * 8.5, 22 - j * 0.7, lerp_col((255, 240, 200), (255, 120, 40), j / 26), 0.6 * (1 - j / 26))
            glow(c, x, y, 190, 'amber', 0.9); circle(c, x, y, 20, 'white')
    cap(c, 'ENTER THE COMET', t, tc + 0.5, 1000, 76, 'amber')


# ---------------- 5. Comets and lost civilizations ----------------
CARV = (176, 60, 28)


def p43(c, x, by, h, a=1.0, vu=1.0, sc=1.0, he=1.0, col=CARV, glow_=0.0, extra=1.0, t=0):
    """Original simplified drawing inspired by the described carvings on Pillar 43."""
    tpillar(c, x, by, h, a, glow_=glow_); s = h / 900
    if extra > 0: [cpath(c, [('M', x - 150 * s + k * 100 * s, by - h * 0.93), ('L', x - 120 * s + k * 100 * s, by - h * 0.93), ('L', x - 114 * s + k * 100 * s, by - h * 0.87), ('L', x - 156 * s + k * 100 * s, by - h * 0.87), ('Z',)], col, a * extra) for k in range(4)]
    vulture(c, x - 24 * s, by - h * 0.60, 0.62 * s * max(0.01, vu), a * clamp(vu), col, clamp(vu)) if vu > 0 else None; scorpion(c, x, by - h * 0.30, 0.52 * s * max(0.01, sc), a * clamp(sc), col) if sc > 0 else None; headless(c, x + 26 * s, by - h * 0.09, 0.62 * s * max(0.01, he), a * clamp(he), col) if he > 0 else None


def b44(c, t, dur, ctx):
    q = cuer(ctx, dur); tv = q('People call')
    with cam(c, t, dur, (1.0, 1.1)): x = lerp(-300, 700, prog(t, 0, 0.8)); p43(c, x, 1050, 930, 1, prog(t, 0.8, 0.8), prog(t, 1.4, 0.8), prog(t, 2.0, 0.8), glow_=0.35)
    text(c, 'PILLAR 43', 1340, 470, 130, 'black', 400, 'cream', alpha=fin(t, 0.4)); text(c, 'the “Vulture Stone”', 1340, 580, 80, 'serif', 400, 'amber', alpha=fin(t, tv)); cap(c, 'A THOUSAND INTERNET THEORIES', t, q('and it has'), 1000, 54, 'cream')


def b45(c, t, dur, ctx):
    q = cuer(ctx, dur); T = [q('A vulture'), q('A scorpion'), q('a man with')]; f = max([k for k in range(3) if t > T[k]] + [-1])
    foc = [(760, 520), (760, 500), (740, 760), (770, 930)][f + 1]; z = 1.0 if f < 0 else 1.45; k = prog(t, T[f] if f >= 0 else 0, 0.7, ease_io); pr = [(760, 520), (760, 520), (760, 500), (740, 760)][f + 1]; pz = 1.0 if f <= 0 else 1.45
    with look(c, lerp(pz, z, k), lerp(pr[0], foc[0], k) + 200, lerp(pr[1], foc[1], k)): glow(c, 760, 560, 800, 'amber', 0.2); p43(c, 760, 1100, 1050, 1, pop(t, T[0]), pop(t, T[1]), pop(t, T[2]))
    for k, s in enumerate(('VULTURE + CIRCLE', 'SCORPION', 'HEADLESS MAN')): tag(c, s, 1500, 420 + k * 130, 58, 'amber' if k == f else 'cream', 'ink', fin(t, T[k]))


def b46(c, t, dur, ctx):
    q = cuer(ctx, dur); to = q('offered')
    with cam(c, t, dur, (1.0, 1.06)):
        table(c, 960, 860, 1700); [scientist(c, x, 1000, 560, 1, coat=(120, 146, 150)) for x in (330, 560)]; rrect(c, 860, 250, 860, 560, 20, (40, 48, 52), 1, shadow=True); rrect(c, 885, 275, 810, 510, 10, (10, 24, 40)); rrect(c, 1190, 810, 200, 44, 6, (60, 70, 74)); p43(c, 1290, 780, 490, 1); a = fin(t, to); r = rng(4).random((26, 2)); pts = [(910 + z[0] * 760, 300 + z[1] * 460) for z in r]; [circle(c, *p, 5 + 2 * math.sin(t * 4 + k), 'cream', a) for k, p in enumerate(pts)]; [line(c, *pts[k], *pts[k + 1], 'blue', a * 0.6, 3) for k in range(0, 24, 2)]
    date_box(c, '2017', 220, 170, fin(t, 0.1), 84); name_card(c, 960, 170, 'SWEATMAN & TSIKRITSIS', fin(t, q('Martin') - 0.1), 'University of Edinburgh', size=52)


def b47(c, t, dur, ctx):
    q = cuer(ctx, dur); td = q('pointed to'); tc = q('when they'); tm = q('Most scientists')
    with cam(c, t, dur, (1.0, 1.05)):
        sky(c, (4, 12, 28), (20, 44, 70), 1080); stars(c, t, 1, 160, 1000)
        for k, (fn, x, y, s) in enumerate(((vulture, 380, 330, 0.9), (scorpion, 300, 800, 0.8), (boar, 760, 700, 0.9))):
            m = prog(t, 0.4 + k * 0.4, 1.2); fn(c, x, y, s, 0.35 * (1 - 0.4 * m), (120, 150, 190)); r = rng(k + 3).random((8, 2)); pts = [(x + (z[0] - 0.5) * 260 * s, y + (z[1] - 0.5) * 230 * s) for z in r]; pts.sort(); polyline(c, pts, 'cream', 0.8, 3, m); [circle(c, *p, 7, 'cream', m) for p in pts]
        circle(c, 1500, 1010, 330, (40, 110, 130)); [oval(c, 1500 + dx, 1010 + dy, rx, ry, (90, 150, 100)) for dx, dy, rx, ry in ((-120, -160, 110, 60), (110, -110, 90, 70), (-20, -20, 130, 60))]; u = prog(t, tc, 1.4, ease_in)
        if 0 < u: x, y = lerp(700, 1440, u), lerp(-60, 720, u); [circle(c, x - j * 20, y - j * 21, 24 - j, lerp_col((255, 240, 200), (255, 110, 40), j / 20), (0.7 if u < 1 else 0) * (1 - j / 20)) for j in range(20)]; glow(c, 1440, 730, 520, FIRE, (0.9 if u >= 1 else 0) * (0.6 + 0.2 * math.sin(t * 9)))
        p = prog(t, td - 0.6, 1.2, ease_io); text(c, f'{int(lerp(2017, 10950, p)):,} BCE' if p > 0 else '', 1400, 260, 120, 'black', 400, 'amber')
    stamp(c, 'DISPUTED', 1400, 480, t, tm + 0.2, 130, 'red', -8)


def lostcity(c, t, a=1.0, crumble=0.0):
    for k in range(13):
        x = 460 + k * 84; h = (150, 260, 200, 380, 240, 460, 300, 520, 280, 400, 230, 300, 160)[k]; d = clamp(crumble * 1.5 - (k * 5 % 13) / 26)
        with at(c, x, 800 + 260 * d, 1, (k % 3 - 1) * 26 * d): rrect(c, -34, -h, 68, h + 40, 8, (40, 120, 130), a * (1 - 0.6 * d)); [rect(c, -20, -h + 26 + j * 44, 20, -h + 44 + j * 44, (150, 240, 230), a * 0.8 * (1 - d)) for j in range(int(h / 50))]; poly(c, [(-34, -h), (0, -h - 60), (34, -h)], (60, 160, 166), a * (1 - 0.6 * d))


def b48(c, t, dur, ctx):
    q = cuer(ctx, dur); th = q('writer Graham'); tw_ = q('was wiped'); tc = q('has argued')
    with cam(c, t, dur, (1.0, 1.06)):
        a = 1 - prog(t, tc - 0.2, 0.5)
        if a > 0: rrect(c, 430, 200, 1060, 640, 26, (24, 28, 32), a, shadow=True); rrect(c, 460, 230, 1000, 580, 12, (16, 60, 74), a); rect(c, 900, 840, 1020, 900, (24, 28, 32), a); rrect(c, 780, 895, 360, 22, 8, (24, 28, 32), a); circle(c, 960, 520, 110, 'cream', a * 0.95); poly(c, [(925, 460), (925, 580), (1025, 520)], (16, 60, 74), a)
        b = fin(t, tc)
        if b > 0:
            cr = prog(t, tw_, 2.0, ease_in); sky(c, lerp_col((20, 80, 90), (40, 20, 20), cr), lerp_col((190, 220, 200), (180, 80, 40), cr), 830, b); glow(c, 960, 640, 700, (120, 255, 230), 0.35 * b * (1 - cr)); lostcity(c, t, b, cr); y = lerp(1200, 620, cr); pts = [(x, y + math.sin(x * 0.01 + t * 3) * 34) for x in range(-300, W + 340, 40)]; rect(c, -300, 830, W + 300, H + 300, (20, 60, 70), b); poly(c, pts + [(W + 300, H + 300), (-300, H + 300)], (24, 80, 100), 0.85 * b)
    name_card(c, 960, 130, 'GRAHAM HANCOCK', fin(t, th) * (1 - prog(t, tc + 1.2, 0.4)), 'writer, Ancient Apocalypse (2022)', size=52); cap(c, 'THE LOST CIVILIZATION CLAIM', t, tc + 1.6, 130, 62, 'amber')


def b49(c, t, dur, ctx):
    q = cuer(ctx, dur); T = [q('farming'), q('monumental'), q('and astronomy')]; tf = q('and a lost civ')
    with cam(c, t, dur, (1.0, 1.06)):
        steppe(c, t, 1, 760, sun_=False); rect(c, -300, 760, W + 300, H + 300, (40, 38, 40)); glow(c, 420, 640, 500, (120, 255, 230), 0.4); fig(c, 420, 960, 560, (60, 130, 140), 1, kind='hood', arm=-0.1, staff=None); [hunter(c, 1180 + k * 170, 960, 330, 1, face=-1, i=k, arm=-0.2) for k in range(4)]
        for k in range(3):
            p = prog(t, T[k] - 0.2, 1.4, ease_io)
            if p > 0: x, y = lerp(620, 1040, p), 430 + k * 150 - 90 * math.sin(p * math.pi); circle(c, x, y, 66, 'ink', 0.85); circle(c, x, y, 66, (120, 255, 230), 1, 5); (lambda: wheat(c, x, y + 50, 120, 1, t), lambda: tpillar(c, x, y + 48, 96), lambda: poly(c, [(x + math.cos(j * math.pi / 5 - math.pi / 2) * (46 if j % 2 == 0 else 20), y + math.sin(j * math.pi / 5 - math.pi / 2) * (46 if j % 2 == 0 else 20)) for j in range(10)], 'amber'))[k]()
        p = prog(t, tf + 0.3, 0.6)
        if p > 0: fingerprint(c, 1500, 480, 260, 0.9 * p, p, (120, 255, 230))
    cap(c, "HANCOCK'S VIEW", t, 0.2, 150, 64, 'cream')


def b50(c, t, dur, ctx):
    q = cuer(ctx, dur); ts = q("It's a gripping"); te = q("So here's")
    with cam(c, t, dur, (1.0, 1.08)):
        a = 1 - prog(t, te - 0.3, 0.6)
        if a > 0: glow(c, 960, 540, 600, 'red', (0.3 + 0.1 * math.sin(t * 3)) * a); headless(c, 960, 600, 4.0, a, 'amber'); [line(c, 960 + math.cos(k) * 420, 520 + math.sin(k) * 330, 960 + math.cos(k) * (520 + 40 * math.sin(t * 4 + k)), 520 + math.sin(k) * (410 + 30 * math.sin(t * 4 + k)), 'red', a * 0.7, 10) for k in np.arange(0, 6.28, 0.52)]
        b = fin(t, te - 0.1)
        if b > 0: sky(c, DAYT, DAYB, 700, b); rect(c, -300, 700, W + 300, H + 300, GR1, b); ring(c, 960, 850, 560, 110, 280, 11, b, t)
    cap(c, 'A SIGN OF CATASTROPHE?', t, q('stands for'), 1000, 62, 'cream', 1, ts); slamtext(c, 'THE EVIDENCE', t, te, 270, 150, 'amber' if t < te else INK)


def b51(c, t, dur, ctx):
    q = cuer(ctx, dur); tc = q('The comet date'); tr = q('roughly'); X = tlx(-11500, -8500)
    with cam(c, t, dur, (1.0, 1.05)):
        a = fin(t, 0.1) * (1 - prog(t, tc - 0.1, 0.4))
        if a > 0:
            with at(c, 960, 560, 1, -3): rrect(c, -330, -400, 660, 800, 10, 'cream', a, shadow=True); text(c, 'A FORMAL REPLY', 0, -300, 62, 'black', 400, INK, alpha=a, shadow=False); text(c, 'from the excavators', 0, -240, 42, 'hand', 700, INK, alpha=a, shadow=False); [rect(c, -270, -170 + k * 46, 270 - (k % 3) * 90, -156 + k * 46, INK, 0.3 * a * prog(t, 0.2 + k * 0.12, 0.3)) for k in range(10)]; seal(c, 210, 310, 50, a)
        b = fin(t, tc)
        if b > 0:
            axis(c, X, 760, (-11500, -11000, -10500, -10000, -9500, -9000, -8500), b, 1, 34); x = X(-10950); circle(c, x, 760, 22, 'red', b); glow(c, x, 640, 130, FIRE, 0.7 * b); circle(c, x, 640, 26, (255, 230, 180), b); [circle(c, x - j * 15, 640 - j * 16, 22 - j * 1.6, FIRE, 0.6 * b * (1 - j / 12)) for j in range(12)]; tag(c, 'COMET CLAIM', x, 900, 46, 'red', 'ink', b)
            rrect(c, X(-9900), 700, X(-9300) - X(-9900), 120, 12, 'panel2', b, stroke=('amber', 5)); tag(c, 'ENCLOSURE D DATES', X(-9600), 900, 46, 'amber', 'ink', b); p = prog(t, tr, 0.9, ease_io); line(c, x, 460, lerp(x, X(-9900), p), 460, 'cream', 1, 9) if p > 0 else None; [line(c, z, 435, z, 485, 'cream', p, 9) for z in (x, X(-9900))]; text(c, '700–1,000 YEARS TOO EARLY', 960, 330, 90, 'black', 400, 'red', alpha=fin(t, tr + 0.3))


def b52(c, t, dur, ctx):
    q = cuer(ctx, dur); ts = q('And with more'); tf = q('focusing')
    with cam(c, t, dur, (1.0, 1.05)):
        a = 1 - prog(t, ts - 0.1, 0.4)
        if a > 0:
            [rrect(c, x - 340, 260, 680, 600, 26, col, a, shadow=True) for x, col in ((500, (14, 30, 56)), (1420, (70, 56, 40)))]; pts = [(330, 400), (400, 440), (470, 430), (520, 500), (540, 590), (600, 680), (690, 690), (720, 620)]; polyline(c, pts, 'cream', a, 5, prog(t, 0.3, 1.5)); [circle(c, *p, 10, 'cream', a) for p in pts]; polyline(c, [(330, 400), (300, 470)], 'cream', a, 5); scorpion(c, 1420, 560, 1.5, a, LIME); z, al = slam(t, q('very unlikely')); text(c, '≠', 960, 620, 260 * z, 'sans', 900, 'red', alpha=al * a); text(c, 'Greek Scorpius', 500, 815, 48, 'sans', 700, 'cream', alpha=a); text(c, 'Stone Age scorpion', 1420, 815, 48, 'sans', 700, 'cream', alpha=a)
        b = fin(t, ts)
        if b > 0: [tpillar(c, 210 + (k % 15) * 107, 420 + (k // 15) * 165, 130, b * (1 if (k in (17, 33, 41) or t < tf) else 0.25), LIME, glow_=0.8 if k in (17, 33, 41) and t > tf else 0) for k in range(60)]; cap(c, '60+ PILLARS KNOWN', t, ts, 190, 70, 'amber', 1, tf); cap(c, 'THE THEORY LEANS ON A FEW', t, tf, 190, 70, 'cream')


def b53(c, t, dur, ctx):
    q = cuer(ctx, dur); tn = q('The excavators'); tv = q('And vultures')
    with cam(c, t, dur, (1.0, 1.05)):
        glow(c, 560, 560, 520, 'amber', 0.2); headless(c, 560, 600, 3.2, 1, LIME); p = fin(t, tn); circle(c, 560, 560, 330 * (0.7 + 0.3 * p), 'amber', p * 0.8, 8); tag(c, 'NOT LIFELESS?', 560, 950, 60, 'amber', 'ink', p); a = fin(t, tv)
        for k, (x, y) in enumerate(((1180, 380), (1560, 380))): circle(c, x, y, 150, 'panel', a); circle(c, x, y, 150, 'cream', a, 4); (vulture(c, x - 24, y - 10, 0.8, a) if k == 0 else skull(c, x, y, 1.5, a))
        for k in range(4): x, y = 1100 + k * 175, 760 + (k % 2) * 60; b = fin(t, tv + 0.6 + k * 0.2); line(c, 1370, 540, x, y, 'cream', b * 0.6, 4, dash=[10, 8]); circle(c, x, y, 20, 'amber', b)
        text(c, 'other Neolithic sites', 1365, 930, 50, 'sans', 700, 'cream', alpha=fin(t, tv + 1.0)); text(c, 'funeral imagery', 1370, 190, 56, 'serif', 400, 'amber', alpha=a)


def b54(c, t, dur, ctx):
    q = cuer(ctx, dur); tl = q('The Society')
    with cam(c, t, dur, (1.0, 1.05)):
        a = 1 - prog(t, tl - 0.1, 0.4)
        if a > 0:
            for k, (s, ph) in enumerate((('TOOLS', 'its tools'), ('CITIES', 'cities'), ('CROPS', 'crops'), ('WRITING', 'or writing'))): x = 300 + k * 440; rect(c, x - 130, 760, x + 130, 940, (70, 84, 86), a); rect(c, x - 150, 740, x + 150, 764, (110, 126, 128), a); rrect(c, x - 140, 380, 280, 360, 8, (180, 220, 220), 0.12 * a, stroke=('cream', 3)); text(c, s, x, 860, 48, 'black', 400, 'cream', alpha=a); b = fin(t, q(ph)); text(c, 'EMPTY', x, 580, 50, 'sans', 800, 'red', alpha=a * b)
        b = fin(t, tl)
        if b > 0: rrect(c, 1180, 300, 620, 400, 20, (24, 28, 32), b, shadow=True); rrect(c, 1205, 325, 570, 350, 10, (16, 60, 74), b); u = prog(t, tl + 0.4, 1.3, ease_io); envelope(c, lerp(300, 900, u), 560, 420, b); text(c, 'SCIENCE', 1490, 500, 80, 'black', 400, 'amber', alpha=fin(t, q('science fiction') - 0.2)); text(c, 'FICTION?', 1490, 590, 80, 'black', 400, 'amber', alpha=fin(t, q('science fiction') - 0.2))
    cap(c, 'NO TRACE HAS BEEN FOUND', t, 0.2, 190, 70, 'cream', 1, tl); cap(c, 'A LETTER FROM ARCHAEOLOGISTS', t, tl, 190, 62, 'cream')


def b55(c, t, dur, ctx):
    q = cuer(ctx, dur); tq = q("'Some")
    with cam(c, t, dur, (1.0, 1.08), ((40, 0), (-40, 0))): pair(c, t, arms=1, belt=1); rect(c, -400, -400, W + 400, H + 400, (4, 18, 24), 0.66)
    text(c, '“Some of these guys go to the site for half an hour and think they can explain the whole site.”', W / 2, 330, 92, 'serif', 400, 'amber', reveal=clamp((t - tq) / max(1.5, dur - tq - 1.0)), maxw=1560); text(c, 'Lee Clare, archaeologist, to NPR', W / 2, 880, 46, 'sans', 700, 'cream', alpha=fin(t, 0.4))


def cutring(c, t, a=1.0, fill=0.0, fcol=SOIL, stuff=True, hz=430, by=960, clean=False, arms=0.0, top=None):
    """Side cutaway of an enclosure pit with 5 pillars; fill 0..1 rises from the floor."""
    rect(c, -300, hz, W + 300, H + 300, SOILD, a); poly(c, [(330, hz), (1590, hz), (1520, by), (400, by)], (54, 42, 34), a); [tpillar(c, x, by, h, a, arms=arms if x == 960 else 0, belt=arms if x == 960 else 0) for x, h in ((500, 380), (760, 430), (960, 500), (1170, 430), (1420, 380))]
    if fill > 0:
        c.save(); c.clipPath(path([(330, hz), (1590, hz), (1520, by), (400, by)]), True); y = lerp(by, hz - 6, fill); pts = [(x, y + math.sin(x * 0.02) * 9) for x in range(300, 1640, 30)]; poly(c, pts + [(1640, by), (300, by)], fcol, a * 0.88)
        if stuff:
            for k, z in enumerate(rng(6).random((210, 4))):
                x, yy = 340 + z[0] * 1240, hz + z[1] * (by - hz)
                if yy > y + 10:
                    with at(c, x, yy, 0.7 + 0.7 * z[2], z[3] * 360): (poly(c, [(-20, -10), (6, -18), (22, 4), (0, 16), (-18, 10)], (140, 128, 106), a) if k % 3 == 0 else poly(c, [(-10, 6), (0, -14), (10, 7)], (66, 60, 56), a) if k % 3 == 1 else (rrect(c, -20, -4, 40, 8, 4, (226, 218, 196), a), circle(c, -20, -4, 6, (226, 218, 196), a), circle(c, 20, 4, 6, (226, 218, 196), a)))
        c.restore()


def b56(c, t, dur, ctx):
    q = cuer(ctx, dur); tb = q('The whole site'); tp = q('On purpose')
    with cam(c, t, dur, (1.0, 1.06)):
        sky(c, (50, 100, 116), (230, 200, 150), 430); f = prog(t, tb, max(1.2, tp + 0.4 - tb), smooth); cutring(c, t, fill=f, arms=1); [circle(c, 400 + z[0] * 1120, (z[1] * 700 + t * 700) % 760 - 60, 6 + 8 * z[2], SOIL, 0.8) for z in rng(5).random((60, 3))] if 0 < f < 1 else None
    slamtext(c, 'BURIED ON PURPOSE?', t, tp, 240, 130, 'amber')


# ---------------- 6. Buried, or lived in? ----------------
def b57(c, t, dur, ctx):
    q = cuer(ctx, dur)
    with cam(c, t, dur, (1.0, 1.14)): sky(c, (70, 130, 140), (236, 210, 160), 430); cutring(c, t, fill=prog(t, 0.0, 1.4))
    for k, (s, ph) in enumerate((('RUBBLE', 'rubble'), ('FLINT', 'flint'), ('ANIMAL BONE', 'animal bone'))): tag(c, s, 480 + k * 480, 200, 64, 'amber', 'ink', fin(t, q(ph)))


def b58(c, t, dur, ctx):
    q = cuer(ctx, dur); tb = q('burying'); cyc = max(2.2, (dur - 1) / 3)
    with cam(c, t, dur, (1.0, 1.05)):
        full(c, (150, 128, 82)); r = rng(3).random((90, 3)); [circle(c, z[0] * 2100 - 90, z[1] * 1200 - 60, 5 + 8 * z[2], (136, 114, 72), 0.8) for z in r]
        for k in range(3):
            t0 = 0.2 + k * cyc; x = 400 + k * 560; p = prog(t, t0, cyc * 0.4, smooth); f = prog(t, t0 + cyc * 0.5, cyc * 0.5, smooth)
            if p > 0: plan(c, x, 560, 210, 1, p, 10); circle(c, x, 560, 250 * f, SOIL, 0.96) if f > 0 else None
            for j in range(5): an = j * 1.256 + t * 0.4; hunter(c, x + math.cos(an) * 280, 600 + math.sin(an) * 270, 130, clamp(f * 6) * (1 - prog(t, t0 + cyc, 0.3)), t + j, carry='basket', i=j, face=-1 if math.cos(an) > 0 else 1) if f > 0 else None
    cap(c, 'BUILD. BURY. BUILD AGAIN.', t, tb - 0.3, 130, 72, 'amber'); tag(c, "SCHMIDT'S EXPLANATION", 960, 1010, 50, 'cream', 'ink', fin(t, 0.2))


def b59(c, t, dur, ctx):
    q = cuer(ctx, dur); tt = q('And the team'); td = q('now doubts')
    with cam(c, t, dur, (1.0, 1.06)):
        sky(c, (70, 130, 140), (236, 210, 160), 520); cutring(c, t, fill=1, hz=520, by=1020); w_ = 8 * math.sin(t * 14) * prog(t, tt, 0.5); f = prog(t, td - 0.1, 0.8, ease_in)
        with at(c, 960, 300 + 900 * f, 1, w_ + 70 * f): rrect(c, -250, -100, 500, 200, 24, 'ink', 1 - f, stroke=('amber', 8)); text(c, 'FACT', 0, 48, 150, 'black', 400, 'amber', alpha=1 - f, shadow=False)
    p = pop(t, td + 0.2); qmark(c, 960, 280, 400 * p, 'amber') if p > 0 else None; date_box(c, '2014', 230, 180, fin(t, q('2014') - 0.4), 84)


def hillcut(c, t, a=1.0, slide=0.0, houses=1.0, graves=0.0, ringfill=0.0, tilt=0.0, open_=False, x_off=0):
    """Side cutaway of the mound: houses upslope on the right, round enclosure in the hollow on the left."""
    sky(c, DAYT, DAYB, 960, a); f = lambda x: 900 - 520 / (1 + math.exp(-(x - 1120) / 170)); pts = [(x, f(x)) for x in range(-300, W + 340, 30)]
    poly(c, pts + [(W + 300, H + 400), (-300, H + 400)], SOIL, a); poly(c, [(x, y + 60) for x, y in pts] + [(W + 300, H + 400), (-300, H + 400)], SOILD, a); poly(c, [(-300, 1040), (W + 300, 1000), (W + 300, H + 400), (-300, H + 400)], ROCK, a)
    poly(c, [(270, 880), (930, 850), (870, 1030), (330, 1030)], (54, 42, 34), a); [tpillar(c, x, 1030, h, a) for x, h in ((400, 210), (520, 230), (620, 270), (730, 230))]
    with at(c, 850, 1030, 1, -12 * tilt): rrect(c, -20, -200, 44, 200, 4, (170, 150, 116), a); [line(c, -20, -40 * j, 24, -40 * j, (120, 104, 78), a, 3) for j in range(1, 5)]
    if houses > 0: [house(c, x, f(x) + 16, 150, 84, a * clamp(houses * 4 - k), ladder=k % 2 == 0, lit=0.4) for k, x in enumerate((1300, 1490, 1680, 1850))]
    if graves > 0: [(oval(c, x, f(x) + 90, 46, 24, (44, 32, 26), a * graves), rrect(c, x - 26, f(x) + 84, 52, 9, 4, 'cream', a * graves), circle(c, x + 30, f(x) + 86, 9, 'cream', a * graves)) for x in (1390, 1580, 1760)]
    if slide > 0:
        r = rng(8).random((150, 5))
        for k, z in enumerate(r):
            u = clamp(slide * 1.8 - z[0] * 0.8); u = u * u * (3 - 2 * u); x = lerp(1150 + z[1] * 200, 360 + z[2] * 500, u); y = lerp(f(1150 + z[1] * 200) - 6, 1020 - z[3] * 170 * min(1, 1.2 - abs(z[2] - .6)), u) - 60 * math.sin(u * math.pi) * z[4]
            if u > 0:
                with at(c, x, y, 0.8 + z[4], u * 400): (poly(c, [(-20, -12), (10, -20), (24, 6), (-6, 18)], (150, 136, 110) if k % 3 else SOIL, a) if (k % 5 or not graves) else (rrect(c, -18, -4, 36, 8, 4, 'cream', a), circle(c, -18, 0, 7, 'cream', a), circle(c, 18, 0, 7, 'cream', a)))
        if ringfill > 0: c.save(); c.clipPath(path([(270, 880), (930, 850), (870, 1030), (330, 1030)]), True); poly(c, [(250, 1040), (250, lerp(1040, 960, ringfill)), (950, lerp(1040, 850, ringfill)), (950, 1040)], SOIL, a * 0.75); c.restore()
    return f


def b60(c, t, dur, ctx):
    q = cuer(ctx, dur); tb = q('And people')
    with cam(c, t, dur, (1.0, 1.05)):
        sky(c, DAYT, DAYB, 1040); g = prog(t, tb, dur - tb, lambda z: clamp(z)); L = 7
        for k in range(L):
            p = clamp(g * L - k + 1) if k else 1
            if p <= 0: continue
            y = 960 - k * 74; w_ = 860 - k * 90; poly(c, [(960 - w_ - 90, y + 76), (960 - w_, y + 74 - 74 * p), (960 + w_, y + 74 - 74 * p), (960 + w_ + 90, y + 76)], shade(SOIL, 0.8 + 0.07 * k)); [house(c, 960 - w_ * 0.7 + j * w_ * 0.47, y + 74 - 74 * p + 4, 110, 60, p, ladder=False) for j in range(4)] if k < L else None
        rect(c, -300, 1030, W + 300, H + 300, ROCK); line(c, 1840, 1000, 1840, 1000 - 640 * g, 'amber', 1, 12); text(c, f'{int(1500 * g):,}+' if g < 0.66 else '1,000+', 1700, 250, 80, 'black', 400, 'amber', alpha=fin(t, tb)); text(c, 'YEARS', 1700, 320, 50, 'sans', 800, 'cream', alpha=fin(t, tb))
    cap(c, 'REMEMBER: THIS IS A HILL', t, 0.2, 130, 64, 'cream', 1, tb)


def b61(c, t, dur, ctx):
    q = cuer(ctx, dur); ts = q('slope slides'); td = q('Soil and'); s = prog(t, ts - 0.2, max(1.5, dur - ts - 0.6), lambda z: clamp(z))
    with cam(c, t, dur, (1.0, 1.08), ((0, 0), (40, -10))): hillcut(c, t, slide=s, ringfill=prog(t, td, 2.5)); [arrow(c, 1220 - k * 130, 560 + k * 105, 1130 - k * 130, 650 + k * 100, 'red', fin(t, ts + k * 0.2), 12, 1, 32) for k in range(3)]
    name_card(c, 420, 190, 'JULIA SCHÖNICKE', fin(t, 0.2), 'archaeologist', size=52); slamtext(c, 'SLOPE SLIDES', t, ts, 420, 100, 'red', 520)


def b62(c, t, dur, ctx):
    q = cuer(ctx, dur); tp = q('of being pushed') - 0.2; k = prog(t, tp, 1.4, ease_io)
    with look(c, 1.9, 800, 860): hillcut(c, t, tilt=0.3 + 0.9 * k, slide=1, ringfill=0.6); [arrow(c, 1080 + 20 * math.sin(t * 4), 880 + j * 50, 930 + 20 * math.sin(t * 4), 880 + j * 50, 'red', fin(t, tp + j * 0.15), 9, 1, 24) for j in range(3)]
    cap(c, 'WALLS PUSHED BY THE HILLSIDE', t, tp, 140, 62, 'cream')


def b63(c, t, dur, ctx):
    q = cuer(ctx, dur); tm = q('like a place')
    with cam(c, t, dur, (1.0, 1.08)): sky(c, (22, 58, 78), (230, 160, 100), 430); cutring(c, t, fill=0.25 + 0.3 * prog(t, 0.2, dur), arms=1); glow(c, 960, 620, 520, 'amber', 0.45 * fin(t, tm, 1.2) * (0.85 + 0.15 * math.sin(t * 2))); [hunter(c, x, 436, 170, 1, i=k, face=f) for k, (x, f) in enumerate(((240, 1), (150, 1), (1690, -1)))]
    cap(c, 'PARTLY LEFT OPEN?', t, q('one enclosure'), 180, 66, 'cream', 1, tm); cap(c, 'A PLACE OF MEMORY', t, tm, 180, 84, 'amber')


def bonebit(c, x, y, s, rot, a=1.0):
    with at(c, x, y, s, rot): rrect(c, -18, -4, 34, 9, 4, 'cream', a); circle(c, -18, -3, 7, 'cream', a); circle(c, -18, 5, 6, 'cream', a)


def b64(c, t, dur, ctx):
    q = cuer(ctx, dur); th = q('hundreds') - 0.2; tn = q('but almost'); p = clamp((t - th) / max(1.0, tn - th))
    with cam(c, t, dur, (1.0, 1.08)):
        full(c, GR2); [plan(c, x, y, r_, 0.8, 1, 10) for x, y, r_ in ((420, 330, 150), (820, 700, 170), (1260, 360, 170), (1640, 740, 180))]
        for k, z in enumerate(rng(7).random((230, 4))): bonebit(c, 60 + z[0] * 1800, 60 + z[1] * 980, 0.9, z[2] * 360, 1) if k < 230 * p else None
    rrect(c, 640, 400, 640, 260, 26, 'ink', 0.82 * fin(t, th)); text(c, str(int(928 * p)), 960, 560, 190, 'black', 400, 'amber', alpha=fin(t, th)); text(c, 'BONE FRAGMENTS', 960, 625, 50, 'sans', 800, 'cream', alpha=fin(t, th)); cap(c, 'ALMOST NO INTACT GRAVES', t, tn, 960, 66, 'cream')


def flexed(c, x, y, s=1.0, a=1.0, rot=0, col='cream'):
    """Simple outline figure lying curled on its side."""
    with at(c, x, y, s, rot): circle(c, -66, -26, 22, col, a); cpath(c, [('M', -46, -14), ('Q', 10, -40, 52, 4)], col, a, 22); polyline(c, [(52, 4), (-4, 34), (50, 58)], col, a, 15); polyline(c, [(-30, -10), (-26, 26), (-58, 16)], col, a, 11)


def b65(c, t, dur, ctx):
    q = cuer(ctx, dur); t3 = q('a shared pit'); t1 = q('and a single'); ty = q('both around')
    with cam(c, t, dur, (1.0, 1.06)):
        full(c, SOIL); [circle(c, z[0] * 2100 - 90, z[1] * 1200 - 60, 4 + 9 * z[2], shade(SOIL, 0.85), 0.7) for z in rng(2).random((120, 3))]; a = fin(t, t3, 0.6)
        cpath(c, [('M', 230, 560), ('Q', 260, 330, 560, 360), ('Q', 760, 420, 940, 340), ('Q', 1140, 420, 1090, 640), ('Q', 960, 860, 640, 780), ('Q', 300, 850, 230, 560), ('Z',)], (52, 38, 30), a); [flexed(c, x, y, 1.35, a, r_) for x, y, r_ in ((430, 560, 8), (690, 590, -12), (930, 540, 20))]; b = fin(t, t1, 0.6); oval(c, 1510, 590, 210, 170, (52, 38, 30), b); flexed(c, 1510, 590, 1.5, b, -8)
    date_box(c, 'SEPTEMBER 2026', 420, 160, fin(t, 0.1), 60); name_card(c, 1400, 150, 'JULIA GRESKY', fin(t, q('Julia')), 'German Archaeological Institute', size=48); tag(c, '3 PEOPLE', 660, 900, 60, 'amber', 'ink', a); tag(c, '1 PERSON', 1510, 900, 60, 'amber', 'ink', b); cap(c, 'ABOUT 10,500 YEARS OLD', t, ty, 1015, 58, 'cream')


def b66(c, t, dur, ctx):
    q = cuer(ctx, dur); ts = q('and slid');
    with cam(c, t, dur, (1.0, 1.06)): hillcut(c, t, graves=fin(t, 0.3), slide=prog(t, ts - 0.3, max(1.5, dur - ts - 0.3), lambda z: clamp(z)), ringfill=prog(t, ts + 0.6, 2))
    tag(c, 'GRAVES UPHILL', 1500, 200, 60, 'amber', 'ink', fin(t, q('in graves'))); tag(c, 'BONES SLIDE DOWN', 480, 640, 60, 'cream', 'ink', fin(t, ts))


def b67(c, t, dur, ctx):
    q = cuer(ctx, dur); td = q('Did people')
    with cam(c, t, dur, (1.0, 1.1)): steppe(c, t, 1, 700); hill(c, 900, ph=170, wd=700, col=(70, 58, 46)); p = prog(t, td, 1.0); glow(c, 960, 640, 420, 'amber', 0.6 * p); rrect(c, 850, 760 - 280 * p, 220, 280 * p, 8, (255, 196, 90), p); rrect(c, 850, 760 - 280 * p, 220, 280 * p, 8, None, p, stroke=(WOODD, 14)); fig(c, 960, 760, 200, (60, 36, 20), fin(t, td + 0.8), kind='hood')
    cap(c, 'GRAVES.', t, 0.05, 200, 80, 'cream', 1, q('Homes')); cap(c, 'HOMES UPHILL.', t, q('Homes'), 200, 80, 'cream', 1, q('That raises')); slamtext(c, 'DID PEOPLE LIVE HERE?', t, td, 260, 120, 'amber')


def village(c, t, a=1.0, grow=1.0, lit=0.4, people=True, dawn=0.3, smoke_=True, hz=430):
    """Hilltop settlement: enclosures surrounded by small rectangular houses."""
    steppe(c, t, dawn, hz, a, sun_=dawn > 0.5); rect(c, -300, hz, W + 300, H + 300, lerp_col(GR1, (110, 84, 56), dawn), a); r = rng(12).random((34, 3)); it = []
    for k, z in enumerate(r):
        x = 60 + (k * 0.618 % 1) * 1800; y = 500 + (k / 34) * 520;
        if (abs(x - 620) < 330 and abs(y - 720) < 120) or (abs(x - 1370) < 330 and abs(y - 860) < 120): continue
        it.append((y, 'h', x, k))
    it += [(720, 'r', 620, 0), (870, 'r', 1370, 1)]
    for y, kd, x, k in sorted(it):
        if kd == 'h': p = clamp(grow * 36 - k); s = 0.6 + (y - 480) / 900; house(c, x, y + (1 - p) * 40, 170 * s, 90 * s, a * p, ladder=k % 3 == 0, lit=lit if k % 2 else 0); smoke(c, x, y - 110 * s, t + k, a * 0.4 * p, 4, 16, k, (200, 200, 196)) if smoke_ and k % 5 == 0 and p > 0 else None
        else: ring(c, x, y, 230, 52, 120, 9, a, t, arms=1)
    if people: [hunter(c, 160 + k * 230 + 30 * math.sin(t * 0.7 + k), 1000 + (k % 3) * 22, 130 - (k % 4 == 3) * 40, a, t + k if k % 2 else None, i=k, carry=(None, 'basket', 'wheat')[k % 3], face=1 if k % 2 else -1) for k in range(8)]


def b68(c, t, dur, ctx):
    q = cuer(ctx, dur); th = q('Higher up'); ti = q('these are now')
    with cam(c, t, dur, (1.0, 1.06)): village(c, t, grow=prog(t, th - 0.2, max(1.5, ti - th), lambda z: clamp(z)), people=t > ti)
    slamtext(c, 'YES.', t, q('is yes') - 0.1, 270, 200, 'amber', a=1 - prog(t, th + 0.4, 0.4)); cap(c, 'NOW READ AS HOUSES', t, ti + 0.4, 200, 80, 'amber')


def b69(c, t, dur, ctx):
    q = cuer(ctx, dur); tv = q('could hold'); f = prog(t, 0.6, dur * 0.8, smooth)
    with cam(c, t, dur, (1.0, 1.05)):
        sky(c, (50, 78, 92), (150, 166, 166), 720); [cloud(c, 260 + k * 420 + t * 12, 150 + (k % 2) * 40, 1.6, 0.9, (160, 172, 178)) for k in range(5)]; poly(c, [(-300, 420), (900, 500), (W + 300, 620), (W + 300, H + 300), (-300, H + 300)], (176, 160, 126)); poly(c, [(-300, 470), (900, 550), (W + 300, 670), (W + 300, H + 300), (-300, H + 300)], (150, 134, 104))
        polyline(c, [(0, 452), (900, 520), (1130, 548)], (54, 100, 124), 1, 24); [circle(c, *mover([(0, 446), (900, 512), (1130, 540)], (t * 0.4 + k / 9) % 1), 9, 'blue') for k in range(9)]
        for x, w_, y in ((1300, 300, 565), (480, 220, 482)): pa = cpath(c, [('M', x - w_ / 2, y), ('L', x + w_ / 2, y + 20), ('L', x + w_ * 0.42, 960), ('Q', x, 1000, x - w_ * 0.42, 960), ('Z',)], (46, 40, 36)); c.save(); c.clipPath(pa, True); yy = lerp(980, y + 70, f); rect(c, x - w_, yy + math.sin(t * 3) * 5, x + w_, 1100, (50, 130, 160)); c.restore()
        [line(c, x, y, x - 10, y + 44, 'cream', 0.35, 3) for z in rng(4).random((120, 2)) for x, y in [((z[0] * 2200) - 100, (z[1] * 900 + t * 1000) % 900 - 60)] if y < 520 + x * 0.04]
        text(c, f'{int(150 * prog(t, tv, 1.0))}+ m³', 860, 800, 150, 'black', 400, 'amber', alpha=fin(t, tv - 0.1))
    cap(c, 'ROCK-CUT CISTERNS', t, 0.2, 130, 72, 'amber')


def grindstone(c, x, y, s=1.0, a=1.0, t=None):
    with at(c, x, y, s): cpath(c, [('M', -100, -10), ('Q', 0, 30, 100, -10), ('L', 92, 36), ('Q', 0, 62, -92, 36), ('Z',)], (150, 144, 134), a); dx = 0 if t is None else 40 * math.sin(t * 5); rrect(c, -46 + dx, -30, 92, 34, 17, (112, 106, 100), a)


def b70(c, t, dur, ctx):
    q = cuer(ctx, dur); tb = q('Some big'); tr = q('perhaps of beer') - 0.1
    with cam(c, t, dur, (1.0, 1.05)):
        a = 1 - prog(t, tb - 0.1, 0.4)
        if a > 0: n = int(6 + 60 * clamp(t / max(1, tb - 1))); [grindstone(c, 150 + (k % 9) * 204, 250 + (k // 9) * 130, 0.86, a, t + k) for k in range(min(n, 63))]; tag(c, 'THOUSANDS OF GRINDING STONES', 960, 130, 60, 'amber', 'ink', a)
        b = fin(t, tb)
        if b > 0:
            glow(c, 960, 700, 600, 'amber', 0.25 * b); cpath(c, [('M', 560, 520), ('L', 1360, 520), ('L', 1300, 900), ('Q', 960, 960, 620, 900), ('Z',)], (164, 152, 132), b); oval(c, 960, 520, 400, 74, (120, 108, 92), b); oval(c, 960, 524, 360, 58, (206, 160, 70), b); [circle(c, 660 + z[0] * 600, 520 + (z[1] - 0.5) * 60, 12 * ((t * 0.9 + z[2]) % 1) + 3, 'cream', 0.7 * b) for z in rng(5).random((26, 3))]; smoke(c, 960, 460, t, 0.4 * b, 7, 120, 4, (220, 214, 200)); text(c, '160 L', 960, 780, 150, 'black', 400, INK, alpha=b, shadow=False); hunter(c, 330, 960, 430, b, arm=0.1); hunter(c, 1600, 960, 430, b, face=-1, arm=0.1, i=1)
    cap(c, 'PORRIDGE?', t, q('perhaps of porridge'), 220, 90, 'cream', 1, tr); cap(c, 'BEER?', t, tr, 220, 110, 'amber')


def b71(c, t, dur, ctx):
    q = cuer(ctx, dur); tl = q('And Lee'); tq = q("'For me")
    with cam(c, t, dur, (1.0, 1.06)):
        if t < tl: gold_badge(c, 760, 520, 230, ['WORLD', 'HERITAGE']); p = pop(t, q('domestic')); house(c, 1260, 640, 340 * max(p, .01), 200 * max(p, .01), clamp(p), lit=0.8)
        else: sky(c, (10, 26, 40), (90, 60, 50), 860); rect(c, -300, 860, W + 300, H + 300, (50, 38, 30)); campfire(c, 960, 960, 1.6, t); [hunter(c, x, 980, 260, 1, i=k, face=f) for k, (x, f) in enumerate(((600, 1), (740, 1), (1190, -1), (1330, -1)))]; rect(c, -300, -300, W + 300, 760, (4, 18, 24), 0.35)
    if t >= tl: text(c, '“For me, there was domestic activity from the beginning right to the very end.”', W / 2, 270, 86, 'serif', 400, 'amber', reveal=clamp((t - tq) / max(1.5, dur - tq - 1.0)), maxw=1500); text(c, 'Lee Clare, to Archaeology magazine', W / 2, 640, 44, 'sans', 700, 'cream', alpha=fin(t, tl + 0.2))


REG = [(0.52, 0.42), (0.80, 0.62), (0.66, 0.24), (0.30, 0.60), (0.40, 0.22), (0.62, 0.70), (0.20, 0.36), (0.86, 0.34), (0.44, 0.80), (0.72, 0.46), (0.28, 0.82), (0.58, 0.56)]


def region(c, t, a=1.0, n=1.0, karahan=0.0, t0=0.0):
    full(c, (120, 104, 72), a); [oval(c, 300 + z[0] * 1500, 100 + z[1] * 900, 200 + 200 * z[2], 90 + 90 * z[2], shade((138, 120, 82), 0.92 + 0.16 * z[2]), a * 0.7) for z in rng(9).random((26, 3))]; X = lambda p: (200 + p[0] * 1500, 130 + p[1] * 820); g = X(REG[0])
    for k, p in enumerate(REG):
        x, y = X(p); q = clamp(n * 12 - k)
        if q > 0 and k: line(c, *g, x, y, 'amber', 0.5 * a, 4, q); poly(c, [(x - 34 * q, y + 14), (x - 14 * q, y - 24 * q), (x + 16 * q, y - 20 * q), (x + 36 * q, y + 14)], (196, 170, 116), a); circle(c, x, y - 30, 13 * q, 'red', a); circle(c, x, y - 30, 5 * q, 'cream', a)
    tpillar(c, g[0], g[1] + 20, 130, a, glow_=0.5); return X


def b72(c, t, dur, ctx):
    q = cuer(ctx, dur); ts = q('Since about')
    with cam(c, t, dur, (1.0, 1.06)): X = region(c, t, n=1 / 12 + prog(t, ts, max(1.5, dur - ts - 0.8), lambda z: clamp(z)))
    tag(c, 'GÖBEKLI TEPE', X(REG[0])[0], X(REG[0])[1] + 80, 44, 'amber', 'ink', 1); cap(c, 'NOT ALONE', t, 0.2, 130, 84, 'cream', 1, ts); cap(c, 'TAŞ TEPELER: THE STONE HILLS', t, q('the Taş'), 130, 70, 'amber'); text(c, 'schematic, not to scale', 1740, 1050, 28, 'sans', 600, 'cream', align='right', alpha=0.7)


def b73(c, t, dur, ctx):
    q = cuer(ctx, dur); tt = q('There, Necmi'); th = q('and a human')
    if t < tt:
        with cam(c, t, tt, (1.0, 1.1)): X = region(c, t); g, k = X(REG[0]), X(REG[1]); line(c, *g, *k, 'cream', 1, 10, prog(t, 0.4, 1.0)); tag(c, 'KARAHAN TEPE', k[0], k[1] + 80, 56, 'amber', 'ink', fin(t, 0.4)); tag(c, '50 KM', (g[0] + k[0]) / 2, (g[1] + k[1]) / 2 - 30, 54, 'cream', 'ink', fin(t, 1.0))
        return
    with cam(c, t - tt, dur - tt, (1.0, 1.1)):
        full(c, (74, 60, 46)); fl = 0.85 + 0.15 * math.sin(t * 7) * math.sin(t * 3); cpath(c, [('M', 240, 900), ('Q', 200, 220, 960, 200), ('Q', 1720, 220, 1680, 900), ('Q', 960, 1060, 240, 900), ('Z',)], (120, 98, 70)); glow(c, 960, 640, 900, 'amber', 0.4 * fl); oval(c, 960, 900, 700, 110, (98, 78, 54))
        for k in range(10): x = 420 + (k % 5) * 270 + (k // 5) * 120; y = 850 + (k // 5) * 80; h = 330 * prog(t, tt + 0.6 + k * 0.1, 0.5); rrect(c, x - 32, y - h, 64, h + 10, 30, shade((190, 164, 120), 0.85 + 0.15 * (k // 5)))
        a = fin(t, th, 0.8)
        with at(c, 960, 400, 1.35): cpath(c, [('M', -34, 60), ('L', -30, 160), ('L', 40, 160), ('L', 34, 60), ('Z',)], (176, 150, 108), a); oval(c, 0, 0, 78, 96, (196, 168, 122), a); [oval(c, g * 30, -14, 15, 8, (70, 50, 34), a) for g in (-1, 1)]; line(c, -52, -36, 52, -36, (150, 124, 86), a, 12); poly(c, [(-10, -20), (10, -20), (18, 34), (-18, 34)], (170, 142, 98), a); line(c, -24, 58, 24, 58, (90, 64, 44), a, 7)
        [flame(c, x, 520, 60, t + x) for x in (330, 1590)]
    cap(c, '10 PILLARS, ONE STARING HEAD', t, th, 130, 64, 'amber'); name_card(c, 330, 160, 'NECMI KARUL', fin(t, tt) * (1 - prog(t, th, 0.3)), 'archaeologist', size=46)


def b74(c, t, dur, ctx):
    q = cuer(ctx, dur); tr = q('its ribs')
    with cam(c, t, dur, (1.0, 1.1)):
        glow(c, 900, 560, 700, 'amber', 0.25); y = 980 + 500 * (1 - prog(t, 0.1, 1.0)); col = (196, 170, 126); d = shade(col, 0.75)
        with at(c, 900, y, 1.45): rrect(c, -170, -120, 340, 120, 10, shade(col, 0.6)); cpath(c, [('M', -96, -390), ('Q', 0, -430, 96, -390), ('L', 88, -110), ('L', -88, -110), ('Z',)], col); circle(c, 0, -460, 62, col); [oval(c, g * 24, -466, 12, 7, INK) for g in (-1, 1)]; poly(c, [(-8, -460), (8, -460), (13, -432), (-13, -432)], d); [polyline(c, [(g * 90, -380), (g * 116, -230), (g * 24, -150)], d, 1, 34) for g in (-1, 1)]; [rrect(c, g * 60 - 34, -130, 68, 130, 14, col) for g in (-1, 1)]; [cpath(c, [('M', g * 8, -352 + k * 30), ('Q', g * 46, -366 + k * 30, g * 78, -340 + k * 28)], (90, 62, 38), prog(t, tr + k * 0.12, 0.3), 7) for g in (-1, 1) for k in range(6)]
        a = fin(t, 1.0); line(c, 1330, 980, 1330, 980 - 740 * a, 'amber', 1, 10); [line(c, 1300, z, 1360, z, 'amber', a, 10) for z in (980, 240)]; text(c, '2.45 m', 1600, 640, 100, 'black', 400, 'amber', alpha=a)
    date_box(c, '2023', 260, 190, fin(t, 0.1), 90)


def b75(c, t, dur, ctx):
    q = cuer(ctx, dur); tc = q('first with'); ts = q('then with'); tp = q('perhaps')
    with cam(c, t, dur, (1.0, 1.05)):
        sky(c, DAYT, DAYB, 430); rect(c, -300, 430, W + 300, H + 300, (150, 134, 104)); pa = cpath(c, [('M', 380, 430), ('L', 1540, 430), ('L', 1480, 960), ('L', 440, 960), ('Z',)], (54, 42, 34)); [rrect(c, 540 + k * 210, 620, 70, 340, 30, LIMED) for k in range(5)]; c.save(); c.clipPath(pa, True); f = prog(t, tc - 0.1, 1.2, ease_io); g = prog(t, ts - 0.1, 1.2, ease_io); rect(c, 300, lerp(970, 680, f), 1640, 970, (226, 204, 150), 0.95)
        for k, z in enumerate(rng(3).random((150, 4))): y = lerp(-100, 440 + z[1] * 230, clamp(g * 1.5 - z[2] * 0.5)); poly(c, [(390 + z[0] * 1140 + dx * (0.7 + z[3]), y + dy * (0.7 + z[3])) for dx, dy in ((-40, -10), (0, -28), (40, -6), (22, 24), (-26, 22))], shade((140, 130, 112), 0.8 + 0.4 * z[3])) if g > 0 else None
        c.restore(); [hunter(c, x, 436, 200, 1, i=k, face=fc, carry='basket') for k, (x, fc) in enumerate(((250, 1), (130, 1), (1680, -1)))]
        tag(c, 'CLEAN SOIL', 960, 850, 60, INK, 'cream', f, bga=0.9); tag(c, 'STONES', 960, 560, 60, 'amber', 'ink', g)
    cap(c, "HERE'S THE TWIST", t, 0.1, 160, 70, 'cream', 1, tc); cap(c, 'A SYMBOLIC BURIAL?', t, tp, 160, 80, 'amber')


def b76(c, t, dur, ctx):
    q = cuer(ctx, dur); tm = q('It just')
    with cam(c, t, dur, (1.0, 1.05)):
        def L(c_, x, y, a): poly(c_, [(x - 100, y), (x - 60, y - 50), (x + 40, y - 150), (x + 100, y)], SOIL, a); arrow(c_, x + 50, y - 170, x - 60, y - 80, 'red', a, 9, 1, 26)
        def R(c_, x, y, a): cpath(c_, [('M', x - 80, y - 90), ('L', x + 80, y - 90), ('L', x + 56, y), ('L', x - 56, y), ('Z',)], (170, 126, 66), a); oval(c_, x, y - 90, 80, 26, (226, 204, 150), a)
        balance(c, 960, 380, 0.1 * math.sin(t * 1.4), 1, L, R, 480); text(c, 'GÖBEKLI TEPE', 480, 800, 60, 'black', 400, 'cream'); text(c, 'slope slides', 480, 860, 46, 'sans', 700, 'amber'); text(c, 'KARAHAN TEPE', 1440, 800, 60, 'black', 400, 'cream'); text(c, 'filled on purpose', 1440, 860, 46, 'sans', 700, 'amber')
    cap(c, "IT'S COMPLICATED", t, tm, 190, 90, 'amber')


def b77(c, t, dur, ctx):
    q = cuer(ctx, dur); tt = q('temples') - 0.2
    with cam(c, t, dur, (1.0, 1.08)): glow(c, 960, 760, 700, 'amber', 0.25); ring(c, 960, 860, 520, 100, 260, 11, 1, t); p = prog(t, tt, 0.5); text(c, 'TEMPLE', 960, 400, 220, 'black', 400, 'cream'); [text(c, '“' if g < 0 else '”', 960 + g * 660, 460, 330, 'serif', 400, 'amber', alpha=p) for g in (-1, 1)]; k = pop(t, tt + 0.5); qmark(c, 1500, 640, 240 * k, 'amber') if k > 0 else None


# ---------------- 7. What Göbekli Tepe really is ----------------
def b78(c, t, dur, ctx):
    with cam(c, t, dur, (1.12, 1.0)): village(c, t, dawn=1.0, lit=1.0)
    cap(c, 'BACK TO THE HILLTOP', t, 0.3, 160, 72, 'amber')


def b79(c, t, dur, ctx):
    q = cuer(ctx, dur); T = [q('who hunted'), q('processed'), q('and, it seems')]
    with cam(c, t, dur, (1.0, 1.05)):
        steppe(c, t, 0.4, 560); rect(c, -300, 560, W + 300, H + 300, GR1); [house(c, 180 + k * 390, 640 + (k % 2) * 30, 280, 150, 1, lit=0.7) for k in range(5)]; a = fin(t, T[0]); hunter(c, 330, 960, 380, a, bow=True, i=0, arm=0.1); gazelle(c, 620, 830, 1.1, a, 0); a = fin(t, T[1]); hunter(c, 960, 960, 330, a, arm=0.6, i=1); grindstone(c, 1090, 940, 1.3, a, t); hunter(c, 1210, 960, 330, a, carry='wheat', i=2, face=-1); a = fin(t, T[2]); [hunter(c, 1480 + k * 120, 960, 340 - (k > 1) * 130, a, t + k if k > 1 else None, i=k) for k in range(4)]
    cap(c, 'NOT A LOST CIVILIZATION', t, q('Not a lost'), 150, 76, 'red', 1, q('The best')); cap(c, 'LOCAL STONE AGE PEOPLE', t, q('local'), 150, 76, 'amber')


def b80(c, t, dur, ctx):
    q = cuer(ctx, dur); X = tlx(-10000, 2026); T = [q('plaster'), q('charcoal'), q('and bone')]; tm = q('more than')
    with cam(c, t, dur, (1.0, 1.05)):
        axis(c, X, 780, (-10000, -8000, -6000, -4000, -2000, 2026), 1, 1, 34); x = X(-9500); tpillar(c, x, 776, 330, fin(t, q('put its')), arms=1, belt=1, glow_=0.5)
        for k, s in enumerate(('PLASTER', 'CHARCOAL', 'BONE')): u = prog(t, T[k], 0.7, ease_in); a = fin(t, T[k], 0.2); xx, yy = lerp(700 + k * 330, x + 160, u * 0), lerp(300, 360, u); circle(c, xx, yy, 84, 'panel', a); circle(c, xx, yy, 84, 'amber', a, 5); (rrect(c, xx - 40, yy - 26, 80, 52, 8, (226, 212, 180), a), poly(c, [(xx - 40, yy + 14), (xx - 20, yy - 26), (xx + 30, yy - 20), (xx + 42, yy + 20)], (24, 22, 22), a) if k == 1 else None) if k < 2 else bonebit(c, xx, yy, 2.2, -20, a); text(c, s, xx, yy + 130, 40, 'sans', 800, 'cream', alpha=a); polyline(c, bez((xx - 60, yy + 60), (x + 260, 560), (x + 100, 640)), 'amber', 0.6 * fin(t, T[k] + 0.3), 4, prog(t, T[k] + 0.3, 0.8), dash=[10, 10])
        text(c, '9500 BCE', x + 60, 930, 84, 'black', 400, 'amber', alpha=fin(t, q('around 9500'))); a = fin(t, tm); stonehenge(c, X(-3000) - 60, 776, 0.55, a, 'cream'); tablet(c, X(-3000) + 160, 700, 0.75, a); text(c, '6,000+ years later', X(-3000), 930, 60, 'sans', 800, 'cream', alpha=a)


def b81(c, t, dur, ctx):
    q = cuer(ctx, dur); tp = q('Probably'); ts = q('but special')
    with cam(c, t, dur, (1.0, 1.05)): village(c, t, dawn=0.8, lit=0.8); [glow(c, x, y, 380, 'amber', 0.6 * fin(t, ts)) for x, y in ((620, 660), (1370, 810))]; topfade(c)
    k = prog(t, tp, 0.8)
    for j, ch in enumerate('TEMPLE?'): z = rng(j).random(2); u = clamp(k * 2 - j * 0.12); text(c, ch, 520 + j * 146, 290 + 300 * u * u, 190, 'black', 400, 'cream', alpha=1 - u)
    text(c, 'A COMMUNITY', W / 2, 290, 180, 'black', 400, 'amber', alpha=fin(t, ts), reveal=prog(t, ts, 0.8, smooth))


def b82(c, t, dur, ctx):
    q = cuer(ctx, dur); tb = q('and built'); r = prog(t, 0.4, max(2, tb - 0.6), ease_io)
    if t < tb:
        with cam(c, t, tb, (1.0, 1.06)):
            steppe(c, t, 0.6, 620); rect(c, -300, 620, W + 300, H + 300, GR1); poly(c, [(560, 860), (1010, 860), (1010, 690)], SOIL)
            with at(c, 1010, 860, 1, lerp(-62, 0, r)): tpillar(c, 0, 0, 560, arms=1, belt=1)
            an = math.radians(lerp(-62, 0, r)); tx, ty = 1010 + math.sin(an) * 520, 860 - math.cos(an) * 520
            for k in range(6): x = 1330 + k * 95; hx, hy = puller(c, x, 880 + (k % 2) * 16, 230, t + k * 0.4, SKIN);
            line(c, tx, ty, 1420, 760, (206, 170, 110), 1, 9); line(c, 1420, 760, 1900, 765, (206, 170, 110), 1, 9); [hunter(c, 420 + k * 90, 900, 230, 1, arm=-0.4, i=k) for k in range(3)]
        cap(c, 'NO METAL. NO WRITING. TEN TONS.', t, q('Without'), 150, 68, 'amber'); return
    with cam(c, t - tb, dur - tb, (1.2, 1.0)): village(c, t, dawn=0.6, lit=0.6)
    cap(c, 'AND A VILLAGE AROUND THEM', t, tb, 150, 68, 'cream')


def b83(c, t, dur, ctx):
    q = cuer(ctx, dur); tm = q('and more'); tu = q('the biggest')
    with cam(c, t, dur, (1.0, 1.08)):
        full(c, (128, 112, 74)); [oval(c, 960, 560, 900 - k * 150, 500 - k * 84, shade((150, 130, 86), 1 - k * 0.05)) for k in range(4)]; glow(c, 620, 700, 260, 'amber', 0.6); [plan(c, x, y, 58, 1, 1, 9) for x, y in ((560, 660), (690, 680), (590, 780), (710, 800))]
        for k in range(18): z = rng(k + 2).random(2); x, y = 900 + (k % 6) * 140 + z[0] * 50 - (k // 6) * 40, 290 + (k // 6) * 200 + z[1] * 60; a = prog(t, tu - 1.5 + k * 0.12, 0.5); p = P('cream', a * (0.6 + 0.3 * math.sin(t * 3 + k)), stroke=5); p.setPathEffect(skia.DashPathEffect.Make([12, 10], t * 10)); c.drawCircle(x, y, 52, p)
    tag(c, 'DUG', 630, 910, 54, 'amber', 'ink', fin(t, 0.4)); cap(c, 'STILL UNDERGROUND', t, tu, 130, 84, 'cream')


def b84(c, t, dur, ctx):
    with look(c, kf(t, [(0, 1.0), (dur, 1.12)], smooth), 960, 560):
        sky(c, (30, 74, 92), (250, 184, 100), 940); sun(c, 960, lerp(760, 560, prog(t, 0, dur, smooth)), 100); hill(c, 880, ph=140, wd=820, col=(66, 54, 44)); ring(c, 960, 800, 540, 70, 250, 11, 1, t, sil=(36, 30, 32)); [poly(c, [(960 + (k - 3) * 170 - 16, 810), (960 + (k - 3) * 170 + 16, 810), (960 + (k - 3) * 330 + 60, 1200), (960 + (k - 3) * 330 - 60, 1200)], (20, 18, 20), 0.35) for k in range(7)]
    text(c, 'GÖBEKLI TEPE', W / 2, 220, 140, 'black', 400, 'cream', alpha=fin(t, dur * 0.4, 1)); text(c, 'c. 9500 BCE', W / 2, 310, 66, 'serif', 400, 'amber', alpha=fin(t, dur * 0.4 + 0.6, 1))


def b85(c, t, dur, ctx):
    with cam(c, t, dur, (1.0, 1.05)):
        eureka_logo(c, 960, 480, 1.25, fin(t, 0.1), t)
        for k in range(7):
            x = (k * 330 - t * 60) % 2310 - 160; y = 860 + 14 * math.sin(t + k); circle(c, x, y, 82, 'panel2', 0.8); circle(c, x, y, 82, 'amber', 0.7, 4)
            with at(c, x, y): (lambda: tpillar(c, 0, 54, 110), lambda: roll(c, 0, 0, 100, 18), lambda: gear(c, 0, 0, 48, angle=t), lambda: magnifier(c, -10, -10, 34), lambda: fox(c, 6, 0, 0.42), lambda: stonehenge(c, 0, 34, 0.26, 1, 'cream'), lambda: qmark(c, 0, 0, 100))[k]()


def outro(c, t, dur):
    end_outro(c, t, dur, lambda c_, x, y, k, tt, a: tpillar(c_, x, y + 50, 150, a))


def thumbnail(c):
    TW, TH = 1280, 720
    p = skia.Paint(); p.setShader(skia.GradientShader.MakeLinear([(0, 0), (0, 720)], [C((6, 30, 42)), C((60, 96, 88))])); c.drawRect(skia.Rect(0, 0, TW, TH), p); glow(c, 960, 520, 620, 'amber', 0.75)
    stonehenge(c, 480, 640, 0.42, 1, (14, 40, 44)); rect(c, 0, 638, TW, TH, (20, 26, 26))
    tpillar(c, 960, 700, 690, arms=1, belt=1, col=(232, 204, 150), ac=(255, 150, 20)); hunter(c, 720, 690, 150, col=(20, 20, 20))
    thumb_text(c, (('BEFORE', 'white'), ('FARMING?', 'amber')), 40, 190, 132, 140, 17)


VIS = {i: globals()[f'b{i}'] for i in range(86)}
