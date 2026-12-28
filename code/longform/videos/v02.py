"""Video 2: The CIA's Unbreakable Code Wasn't Cracked. It Was Found. (The Eureka Archive)."""
from lf import *
import numpy as np

DEFAULT_STYLE = 'teal'
MOOD = 'mystery'
STYLE = {0: 'night', 1: 'night', 2: 'dark', 3: 'dark', 4: 'night', 5: 'dark', 6: 'dark', 7: 'dark', 8: 'night', 9: 'night',
         10: 'night', 11: 'night', 12: 'paper', 13: 'paper', 14: 'dark', 15: 'paper', 16: 'paper', 17: 'paper', 18: 'dark',
         19: 'night', 20: 'night', 21: 'night', 22: 'dark', 23: 'night', 24: 'paper', 25: 'dark', 26: 'dark', 27: 'paper',
         28: 'dark', 29: 'dark', 30: 'night', 31: 'night', 32: 'night', 33: 'dark', 34: 'dark', 35: 'dark', 36: 'teal',
         37: 'night', 38: 'night', 39: 'night', 40: 'night', 41: 'dark', 42: 'dark', 43: 'dark', 44: 'dark', 45: 'night',
         46: 'dark', 47: 'paper', 48: 'dark', 49: 'dark', 50: 'dark', 51: 'dark', 52: 'dark', 53: 'dark', 54: 'dark',
         55: 'dark', 56: 'dark', 57: 'dark', 58: 'night', 59: 'dark', 60: 'teal', 61: 'teal', 62: 'dark', 63: 'night',
         64: 'night', 65: 'night'}

# =====================================================================================
# timing / camera helpers (copied pattern from v01)
# =====================================================================================
def kf(t, keys, fn=ease_io):
    """Keyframe interpolation: keys = [(time, value_or_tuple), ...]."""
    if t <= keys[0][0]:
        return keys[0][1]
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t <= t1:
            p = fn((t - t0) / max(t1 - t0, 1e-6))
            if isinstance(v0, tuple):
                return tuple(lerp(a, b, p) for a, b in zip(v0, v1))
            return lerp(v0, v1, p)
    return keys[-1][1]


def win(t, t0, t1, f=0.4):
    """Alpha window: fades in at t0, out at t1."""
    return clamp(min((t - t0) / f, (t1 - t) / f))


class look:
    """Show world point (x, y) at screen centre with zoom z."""
    def __init__(self, c, z, x, y):
        self.c, self.z, self.x, self.y = c, z, x, y
    def __enter__(self):
        self.c.save(); self.c.translate(W / 2, H / 2); self.c.scale(self.z, self.z); self.c.translate(-self.x, -self.y)
    def __exit__(self, *a):
        self.c.restore()


def tw(s, f):
    return f.measureText(s)


def lin(p):
    return clamp(p)


def tag(c, s, x, y, size=40, color='cream', bg='ink', a=1.0, align='center', name='sans', weight=700, pad=18, bga=0.72):
    """Text on a rounded pill (readable over busy art). y = baseline."""
    if a <= 0.003:
        return
    f = font(name, size, weight); w = tw(s, f)
    x0 = x - w / 2 if align == 'center' else x if align == 'left' else x - w
    rrect(c, x0 - pad, y - size * 0.92, w + 2 * pad, size * 1.28, size * 0.32, bg, a * bga)
    text(c, s, x0, y, size, name, weight, color, align='left', alpha=a, shadow=False, maxw=9999)


def title(c, s, y, size=64, a=1.0, color='cream', name='serif', weight=400, reveal=None, maxw=1600):
    text(c, s, W / 2, y, size, name, weight, color, alpha=a, reveal=reveal, maxw=maxw)


def stamp(c, s, x, y, t, t0, size=70, color='red', rot=-8, a=1.0):
    p = prog(t, t0, 0.35, ease_out)
    if p <= 0:
        return
    sc = lerp(2.0, 1.0, p); al = a * p
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(sc, sc)
    f = font('black', size, 400); w = tw(s, f)
    rrect(c, -w / 2 - 30, -size * 0.7, w + 60, size * 1.4, 14, None, al, stroke=(color, 8))
    text(c, s, 0, size * 0.36, size, 'black', 400, color, alpha=al, shadow=False, maxw=9999)
    c.restore()
    if p < 1:
        glow(c, x, y, 260 * p, color, 0.25 * (1 - p))


def slam(t, t0, length=0.32):
    p = prog(t, t0, length, ease_in)
    return lerp(2.2, 1.0, p), clamp((t - t0) / 0.12)


def flash(c, t, t0, a=0.5, color='cream'):
    k = clamp(1 - (t - t0) / 0.35) if t >= t0 else 0
    if k > 0:
        c.drawRect(skia.Rect(-200, -200, W + 200, H + 200), P(color, a * k))


def rng(seed):
    return np.random.default_rng(seed)


def bezier(c, pts, color, a, w):
    pa = skia.Path(); pa.moveTo(*pts[0])
    if len(pts) == 3:
        pa.quadTo(*pts[1], *pts[2])
    else:
        pa.cubicTo(*pts[1], *pts[2], *pts[3])
    c.drawPath(pa, P(color, a, stroke=w))


def mover(pts, p):
    """Point at fraction p along polyline pts."""
    seg = [math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
    tot = sum(seg) * clamp(p); acc = 0
    for i, L in enumerate(seg):
        if acc + L >= tot:
            f = (tot - acc) / L if L else 0
            return (lerp(pts[i][0], pts[i + 1][0], f), lerp(pts[i][1], pts[i + 1][1], f))
        acc += L
    return pts[-1]


def lerp_col(c1, c2, p):
    c1 = PAL[c1] if isinstance(c1, str) else c1
    c2 = PAL[c2] if isinstance(c2, str) else c2
    return tuple(int(lerp(a, b, clamp(p))) for a, b in zip(c1[:3], c2[:3]))


def pin(c, x, y, t, label=None, a=1.0, t0=0.0, color='red', side='right', size=42):
    pr = prog(t, t0, 0.5, back)
    if pr <= 0:
        return
    pulse_ring(c, x, y, t, 'cream', 12, 56)
    circle(c, x, y, 14 * pr, 'cream', a); circle(c, x, y, 7 * pr, color, a)
    if label:
        if side == 'right':
            tag(c, label, x + 32, y + size * 0.35, size, 'cream', 'ink', a * clamp(pr), align='left')
        elif side == 'left':
            tag(c, label, x - 32, y + size * 0.35, size, 'cream', 'ink', a * clamp(pr), align='right')
        else:
            tag(c, label, x, y - 40, size, 'cream', 'ink', a * clamp(pr))


def cue(ctx, dur, phrase, off=0.0):
    """Estimated time (s) at which `phrase` is spoken within the beat."""
    say = ctx['beat']['say']
    k = say.find(phrase)
    if k < 0:
        return 0.0
    lead = 0.25 if ctx['i'] == 0 else 0.0
    vl = dur - 0.32 - lead
    return lead + vl * k / max(1, len(say)) + off


def shake(t, t0, amt=12, length=0.35):
    if t < t0 or t > t0 + length:
        return 0.0
    return math.sin((t - t0) * 70) * amt * (1 - (t - t0) / length)


def outline_text(c, s, x, y, size, color, stroke=10, name='black', align='left', a=1.0, sc=('black', 1.0)):
    f = font(name, size, 400); w = tw(s, f)
    xx = x - w / 2 if align == 'center' else x - w if align == 'right' else x
    c.drawString(s, xx + size * 0.05, y + size * 0.07, f, P('black', 0.6 * a, blur=size * 0.06))
    c.drawString(s, xx, y, f, P(sc[0], a * sc[1], stroke=stroke))
    c.drawString(s, xx, y, f, P(color, a))
    return w


# =====================================================================================
# cipher data
# =====================================================================================
AZ = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
KA = 'KRYPTOSABCDEFGHIJLMNQUVWXZ'


def vig(s, key, alpha=KA, dec=False):
    out = []
    for i, ch in enumerate(s):
        p = alpha.index(ch); k = alpha.index(key[i % len(key)])
        out.append(alpha[(p - k if dec else p + k) % 26])
    return ''.join(out)


def rletters(n, seed):
    r = rng(seed)
    return ''.join(AZ[k] for k in r.integers(0, 26, n))


K1P = 'BETWEENSUBTLESHADINGANDTHEABSENCEOFLIGHTLIESTHENUANCEOFIQLUSION'
K1C = vig(K1P, 'PALIMPSEST')          # = EMUFPHZLRFAXYUSDJKZL... (computed from the script's key + plaintext)
K4S = rletters(97, 404)               # stylised stand-in letters for K4 (not the real ciphertext)
LEFT = K1C + rletters(369, 2) + rletters(336, 3) + K4S
K4_0 = len(LEFT) - 97                  # index of first K4 letter on the sheet
KNOWN = {}
for _s, _w in ((22, 'EAST'), (26, 'NORTHEAST'), (64, 'BERLIN'), (70, 'CLOCK')):
    for _j, _ch in enumerate(_w):
        KNOWN[_s + _j] = _ch               # 1-indexed position -> plaintext letter

# palette for this video
COP = (186, 104, 54)
COPL = (232, 150, 86)
COPD = (104, 52, 26)
VERD = (80, 156, 134)
LIT = (255, 222, 150)
LITC = (255, 244, 214)
BOXG = (150, 158, 160)
BOXD = (104, 112, 116)
INK = (30, 26, 22)
PAPERC = (240, 228, 200)
SLATE = (40, 56, 64)
LAWN = (26, 66, 56)
FIG = (72, 104, 112)

# =====================================================================================
# the copper screen (front elevation, stylised S-curve)
# =====================================================================================
SW, SH = 2600, 1000


def sX(u):
    return SW * (u + 0.055 * math.sin(3 * math.pi * u))


def sD(u):
    return 1 + 0.055 * 3 * math.pi * math.cos(3 * math.pi * u)


def sTop(u):
    return 70 - 44 * math.sin(3 * math.pi * u)


def sBot(u):
    return SH - 60 + 28 * math.sin(3 * math.pi * u)


_LAY = None


def layout():
    """[(x, y, sx, ch, section, index)] in sheet coords. section 1-4 = K1..K4 (left), 0 = tableau (right)."""
    global _LAY
    if _LAY is not None:
        return _LAY
    L = []
    cols, rows = 35, 25
    for i, ch in enumerate(LEFT):
        r, k = divmod(i, cols)
        u = lerp(0.03, 0.485, (k + 0.5) / cols)
        v = lerp(0.06, 0.975, (r + 0.8) / rows)
        sec = 1 if i < 63 else 2 if i < 432 else 3 if i < K4_0 else 4
        L.append((sX(u), lerp(sTop(u), sBot(u), v), sD(u), ch, sec, i))
    tab = [' ' + (AZ + AZ)[:30]] + [AZ[i] + (KA * 3)[i:i + 30] for i in range(26)]
    for r, row in enumerate(tab):
        for k, ch in enumerate(row):
            if ch == ' ':
                continue
            u = lerp(0.515, 0.972, (k + 0.5) / 31)
            v = lerp(0.06, 0.975, (r + 0.8) / 27)
            L.append((sX(u), lerp(sTop(u), sBot(u), v), sD(u), ch, 0, -1))
    _LAY = L
    return L


def _sheet(cc, a=1.0):
    n = 130
    for k in range(n):
        u0, u1 = k / n, (k + 1) / n + 0.002
        um = (u0 + u1) / 2
        lit_ = clamp((sD(um) - 0.48) / 1.04)
        col = lerp_col((62, 32, 18), (170, 92, 48), 0.15 + 0.85 * lit_)
        poly(cc, [(sX(u0), sTop(u0)), (sX(u1), sTop(u1)), (sX(u1), sBot(u1)), (sX(u0), sBot(u0))], col, a)
    # verdigris streaks + top/bottom lips
    r = rng(11)
    for k in range(46):
        u = r.random(); w_ = 6 + r.random() * 22
        y0 = sTop(u) + 10; y1 = lerp(sTop(u), sBot(u), 0.2 + r.random() * 0.7)
        cc.drawLine(sX(u), y0, sX(u), y1, P(VERD, a * (0.10 + r.random() * 0.14), stroke=w_, cap='butt'))
    us = [k / 80 for k in range(81)]
    cc.drawPath(path([(sX(u), sTop(u)) for u in us], close=False), P(COPL, a, stroke=7))
    cc.drawPath(path([(sX(u), sBot(u)) for u in us], close=False), P(COPD, a, stroke=9))
    cc.drawLine(sX(0), sTop(0), sX(0), sBot(0), P(COPD, a, stroke=8))
    cc.drawLine(sX(1), sTop(1), sX(1), sBot(1), P(COPD, a, stroke=8))
    cc.drawLine(sX(0.5), sTop(0.5) + 8, sX(0.5), sBot(0.5) - 8, P(COPD, a * 0.6, stroke=5))


def _letters(cc, a=1.0, view=None, glow_=True, dim_sec=None, dim=1.0):
    f = font('mono', 30, 700)
    lay = layout()
    vis = [L for L in lay if view is None or (view.left() - 40 < L[0] < view.right() + 40 and view.top() - 40 < L[1] < view.bottom() + 40)]
    gp = P(LIT, a * 0.55, blur=7)
    cp = P(LITC, a)
    for (x, y, sx, ch, sec, i) in vis:
        aa = dim if dim_sec is not None and sec in dim_sec else 1.0
        cc.save(); cc.translate(x, y); cc.scale(sx * 1.25, 1)
        if glow_:
            if aa < 1:
                cc.drawString(ch, -8, 0, f, P(LIT, a * 0.55 * aa, blur=7))
            else:
                cc.drawString(ch, -8, 0, f, gp)
        cc.drawString(ch, -8, 0, f, cp if aa >= 1 else P(LITC, a * aa))
        cc.restore()


_SCR = {}


def screen_image(k=1):
    if k not in _SCR:
        surf = skia.Surface(SW * k, SH * k)
        cc = surf.getCanvas(); cc.clear(skia.ColorTRANSPARENT); cc.scale(k, k)
        _sheet(cc); _letters(cc)
        _SCR[k] = surf.makeImageSnapshot()
    return _SCR[k]


def visible_rect(c):
    m = c.getTotalMatrix(); inv = skia.Matrix()
    if not m.invert(inv):
        return None
    return inv.mapRect(skia.Rect(0, 0, W, H))


def screen(c, x, y, s, a=1.0, live=None, over=None, under_glow=0.0, dim_sec=None, dim=1.0):
    """Copper screen with its top-left at (x, y), scale s. over(c) draws in sheet coords on top."""
    if a <= 0.003:
        return
    c.save(); c.translate(x, y); c.scale(s, s)
    zoom = c.getTotalMatrix().getScaleX()
    if under_glow > 0:
        glow(c, SW * 0.5, SH * 0.55, SW * 0.7, 'amber', 0.22 * a * under_glow)
    if live is None:
        live = zoom > 1.9 or dim_sec is not None
    elif live and zoom < 1.6 and dim_sec is None:
        live = False
    if live:
        _sheet(c, a); _letters(c, a, visible_rect(c), dim_sec=dim_sec, dim=dim)
    else:
        p = skia.Paint(AntiAlias=True); p.setAlphaf(a)
        c.drawImageRect(screen_image(2 if zoom > 0.9 else 1), skia.Rect(0, 0, SW, SH), skia.SamplingOptions(skia.FilterMode.kLinear), p)
    if over:
        over(c)
    c.restore()


def k4_glow(c, t, a=1.0, color='amber', known=0.0, pulse=1.0):
    """Overlay (sheet coords): the K4 block glows."""
    f = font('mono', 30, 700)
    lay = layout()
    for L in lay[K4_0:K4_0 + 97]:
        x, y, sx, ch, sec, i = L
        pos = i - K4_0 + 1
        kn = pos in KNOWN and known > 0
        col = 'amber' if kn else color
        ph = 0.6 + 0.4 * math.sin(t * 3 + i * 0.7) * pulse
        glow(c, x + 4, y - 10, 34, col, 0.55 * a * ph)
        c.save(); c.translate(x, y); c.scale(sx * 1.25, 1)
        c.drawString(KNOWN[pos] if kn else ch, -8, 0, f, P('white' if not kn else (255, 236, 160), a))
        c.restore()


def letter_xy(i):
    L = layout()[i]
    return L[0], L[1]


# =====================================================================================
# courtyard plan (top-down)
# =====================================================================================
S_PTS = [(-300, -50), (-120, -250), (120, 250), (300, 50)]


def s_curve_path(cx, cy, s=1.0):
    pa = skia.Path(); p = [(cx + x * s, cy + y * s * 0.55) for x, y in S_PTS]
    pa.moveTo(*p[0]); pa.cubicTo(*p[1], *p[2], *p[3])
    return pa


def courtyard(c, t, a=1.0, cx=960, cy=560, glowk=1.0, items=1.0, hq=True, trees=True):
    """Flat plan of the HQ courtyard with the S-shaped copper screen at (cx, cy)."""
    c.drawRect(skia.Rect(-3000, -3000, W + 3000, H + 3000), P((14, 34, 40), a))
    if hq:
        # buildings around the courtyard
        for (x, y, w, h) in ((-1200, -900, 3400, 520), (-1200, 1180, 3400, 600), (-1400, -900, 760, 2700), (1950, -900, 900, 2700)):
            rrect(c, x, y, w, h, 10, SLATE, a)
            for k in range(int(w / 120)):
                c.drawLine(x + 60 + k * 120, y + 30, x + 60 + k * 120, y + h - 30, P((54, 74, 84), a, stroke=3))
        rrect(c, -500, 1080, 400, 120, 10, (52, 70, 80), a)
        text(c, 'HEADQUARTERS', W / 2, -480, 60, 'sans', 800, (90, 120, 130), alpha=a, track=10, shadow=False)
    rrect(c, -640, -380, 2590, 1560, 30, LAWN, a)
    # paths
    pp = P((44, 86, 76), a, stroke=40)
    c.drawLine(-640, 900, 1950, 900, pp); c.drawLine(300, -380, 300, 1180, pp)
    if trees:
        r = rng(4)
        for k in range(26):
            x = -560 + r.random() * 2450; y = -330 + r.random() * 1460
            if abs(x - cx) < 520 and abs(y - cy) < 330:
                continue
            rad = 40 + r.random() * 50
            circle(c, x + 10, y + 14, rad, 'black', a * 0.3)
            circle(c, x, y, rad, (34, 92, 70), a); circle(c, x - rad * 0.25, y - rad * 0.25, rad * 0.55, (48, 116, 86), a)
    ia = a * items
    if ia > 0:
        # pool + petrified tree + granite + lodestone
        c.drawOval(skia.Rect(cx + 160, cy + 90, cx + 420, cy + 230), P((40, 110, 150), ia))
        for k in range(3):
            ph = (t * 0.4 + k / 3) % 1
            c.drawOval(skia.Rect(cx + 290 - 120 * ph, cy + 160 - 60 * ph, cx + 290 + 120 * ph, cy + 160 + 60 * ph), P((160, 220, 240), ia * 0.5 * (1 - ph), stroke=3))
        rrect(c, cx + 140, cy + 250, 220, 36, 16, (128, 86, 56), ia)
        for (dx, dy, w, h) in ((-460, -200, 120, 70), (-520, 120, 90, 130), (420, -230, 150, 60), (-260, 250, 110, 60)):
            rrect(c, cx + dx, cy + dy, w, h, 6, (150, 70, 70), ia)
        circle(c, cx - 400, cy - 20, 44, (110, 110, 116), ia)
        compass_rose(c, cx - 400, cy - 20, 34, ia * 0.9)
    # the S-shaped copper screen
    pa = s_curve_path(cx, cy)
    if glowk > 0:
        c.drawPath(pa, P('amber', a * 0.35 * glowk, stroke=110, blur=40))
        c.drawPath(pa, P('amber', a * 0.6 * glowk, stroke=50, blur=12))
    c.drawPath(pa, P(COPD, a, stroke=30, cap='butt'))
    c.drawPath(pa, P(COPL, a, stroke=18, cap='butt'))
    c.drawPath(pa, P(LIT, a * glowk, stroke=4, cap='butt'))


def compass_rose(c, x, y, r, a=1.0, ang=0.0, color='cream'):
    for k in range(8):
        aa = ang + k * math.pi / 4
        rr = r if k % 2 == 0 else r * 0.55
        poly(c, [(x + math.cos(aa) * rr, y + math.sin(aa) * rr), (x + math.cos(aa + 0.3) * r * 0.2, y + math.sin(aa + 0.3) * r * 0.2),
                 (x, y), (x + math.cos(aa - 0.3) * r * 0.2, y + math.sin(aa - 0.3) * r * 0.2)], color if k != 0 else 'red', a * (0.9 if k % 2 == 0 else 0.6))


# =====================================================================================
# figures and props
# =====================================================================================
def figure(c, x, y, h=300, color=None, a=1.0, suit=False, tie=False, apron=False, arm=None, lean=0.0, face=1, hat=False):
    """Flat faceless silhouette standing on (x, y). arm=(angle_deg) raises the front arm."""
    color = FIG if color is None or color[0] < 40 else color
    c.save(); c.translate(x, y); c.rotate(lean)
    hr = h * 0.105; tw_ = h * 0.34; th = h * 0.40; leg = h * 0.38
    rrect(c, -tw_ * 0.42, -leg - 2, tw_ * 0.36, leg, tw_ * 0.15, color, a)
    rrect(c, tw_ * 0.06, -leg - 2, tw_ * 0.36, leg, tw_ * 0.15, color, a)
    rrect(c, -tw_ / 2, -leg - th, tw_, th + tw_ * 0.15, tw_ * 0.3, color, a)
    circle(c, 0, -leg - th - hr * 1.25, hr, color, a)
    if hat:
        rrect(c, -hr * 1.5, -leg - th - hr * 1.9, hr * 3, hr * 0.35, 4, color, a)
        rrect(c, -hr * 0.9, -leg - th - hr * 2.8, hr * 1.8, hr, 6, color, a)
    if suit:
        lc = shade(color, 1.7) if max(color) < 120 else shade(color, 0.7)
        c.drawLine(-tw_ * 0.18, -leg - th + 6, 0, -leg - th * 0.45, P(lc, a, stroke=4))
        c.drawLine(tw_ * 0.18, -leg - th + 6, 0, -leg - th * 0.45, P(lc, a, stroke=4))
    if tie:
        poly(c, [(-6, -leg - th + 6), (6, -leg - th + 6), (9, -leg - th * 0.4), (0, -leg - th * 0.3), (-9, -leg - th * 0.4)], 'red', a)
    if apron:
        rrect(c, -tw_ * 0.36, -leg - th * 0.72, tw_ * 0.72, th * 0.95, 8, (214, 200, 170), a)
        for k, (dx, dy, col) in enumerate(((-0.15, 0.2, 'amber'), (0.12, 0.45, 'red'), (-0.05, 0.62, 'blue'), (0.18, 0.15, (126, 201, 140)))):
            circle(c, dx * tw_, -leg - th * 0.72 + dy * th, 7 + k * 2, col, a)
    sh = (0, -leg - th * 0.88)
    if arm is not None:
        ang = math.radians(arm)
        ex, ey = sh[0] + face * math.cos(ang) * h * 0.3, sh[1] - math.sin(ang) * h * 0.3
        c.drawLine(*sh, ex, ey, P(color, a, stroke=tw_ * 0.26))
    c.restore()


def seated(c, x, y, h=260, color=None, a=1.0, lean=0.0, arm=0.0, face=1):
    color = FIG if color is None or color[0] < 40 else color
    """Seated torso at a table whose top edge is at y (body hidden below)."""
    c.save(); c.translate(x, y); c.rotate(lean * face)
    tw_ = h * 0.42
    rrect(c, -tw_ / 2, -h * 0.62, tw_, h * 0.66, tw_ * 0.35, color, a)
    circle(c, face * h * 0.04, -h * 0.78, h * 0.13, color, a)
    ang = math.radians(-20 + arm)
    c.drawLine(face * tw_ * 0.2, -h * 0.46, face * (tw_ * 0.2 + math.cos(ang) * h * 0.4), -h * 0.46 - math.sin(ang) * h * 0.4 + h * 0.1,
               P(color, a, stroke=tw_ * 0.22))
    c.restore()


def table(c, x, y, w, a=1.0, color=(70, 48, 32)):
    rrect(c, x - w / 2, y, w, 22, 6, color, a)
    rrect(c, x - w / 2 + 30, y + 20, 18, 200, 4, shade(color, 0.7), a)
    rrect(c, x + w / 2 - 48, y + 20, 18, 200, 4, shade(color, 0.7), a)


def crt(c, x, y, s=1.0, a=1.0, t=0, lines_=None, scroll=True, glowc=(120, 255, 170)):
    """Beige 1990s computer, base centre at (x, y)."""
    c.save(); c.translate(x, y); c.scale(s, s)
    rrect(c, -170, -40, 340, 40, 8, (196, 186, 160), a)              # case
    rrect(c, -150, -300, 300, 250, 18, (214, 204, 176), a, shadow=True)
    rrect(c, -122, -276, 244, 186, 12, (14, 30, 24), a)
    glow(c, 0, -183, 160, glowc, 0.15 * a)
    c.save(); c.clipRect(skia.Rect(-118, -272, 118, -94))
    f = font('mono', 20, 700)
    if lines_:
        off = (t * 60) % 22 if scroll else 0
        for k, ln in enumerate(lines_):
            c.drawString(ln, -108, -250 + k * 22 - off, f, P(glowc, a * 0.9))
    c.restore()
    rrect(c, -60, -50, 120, 14, 4, (170, 160, 136), a)
    rrect(c, -200, 10, 400, 34, 6, (206, 196, 168), a)                # keyboard
    for k in range(14):
        rrect(c, -190 + k * 27, 16, 22, 10, 2, (170, 160, 136), a)
    c.restore()


def desk_lamp(c, x, y, s=1.0, a=1.0, on=1.0, cone_to=None):
    c.save(); c.translate(x, y); c.scale(s, s)
    if on > 0:
        pa = path([(-30, -230), (40, -250), (330, 120), (-260, 120)])
        p = skia.Paint(AntiAlias=True)
        p.setShader(skia.GradientShader.MakeLinear([(0, -240), (0, 120)], [C(LIT, 0.35 * a * on), C(LIT, 0.05 * a * on)]))
        c.drawPath(pa, p)
    rrect(c, -70, 100, 140, 20, 8, (60, 64, 66), a)
    c.drawLine(0, 100, -60, -80, P((70, 74, 76), a, stroke=12)); c.drawLine(-60, -80, 0, -230, P((70, 74, 76), a, stroke=12))
    poly(c, [(-50, -250), (60, -270), (50, -210), (-30, -200)], (70, 74, 76), a)
    c.restore()


def envelope(c, x, y, w=300, a=1.0, flap=0.0, color=PAPERC, rot=0.0, label=None, sealed=False):
    h = w * 0.62
    c.save(); c.translate(x, y); c.rotate(rot)
    rrect(c, -w / 2, -h / 2, w, h, 10, color, a, shadow=True)
    pk = shade(color, 0.82)
    c.drawLine(-w / 2 + 6, h / 2 - 6, 0, 0, P(pk, a, stroke=3)); c.drawLine(w / 2 - 6, h / 2 - 6, 0, 0, P(pk, a, stroke=3))
    fy = lerp(h * 0.12, -h * 1.0, flap)
    poly(c, [(-w / 2, -h / 2), (w / 2, -h / 2), (0, fy)], shade(color, 0.92), a)
    c.drawPath(path([(-w / 2, -h / 2), (0, fy), (w / 2, -h / 2)], close=False), P(pk, a, stroke=3))
    if sealed:
        circle(c, 0, h * 0.08, w * 0.08, 'red', a); circle(c, 0, h * 0.08, w * 0.05, shade(PAL['red'], 0.8), a)
    if label:
        text(c, label, 0, h * 0.36, w * 0.09, 'sans', 800, INK, alpha=a, shadow=False, maxw=w - 30)
    c.restore()


def email_icon(c, x, y, s=1.0, a=1.0):
    rrect(c, x - 110 * s, y - 72 * s, 220 * s, 144 * s, 18 * s, 'cream', a, shadow=True)
    polyline(c, [(x - 100 * s, y - 60 * s), (x, y + 10 * s), (x + 100 * s, y - 60 * s)], (60, 120, 130), a, 10 * s)
    circle(c, x + 100 * s, y - 70 * s, 26 * s, 'red', a)
    text(c, '1', x + 100 * s, y - 58 * s, 32 * s, 'sans', 800, 'white', alpha=a, shadow=False)


def archive_box(c, x, y, w=300, a=1.0, lid=0.0, light=0.0, label='', t=0, color=BOXG):
    """Grey archive box, bottom-centre at (x, y). lid = 0..1 lift. light = amber light pouring out."""
    h = w * 0.62
    if light > 0:
        pa = path([(x - w * 0.42, y - h), (x + w * 0.42, y - h), (x + w * 1.1, y - h - w * 1.6), (x - w * 1.1, y - h - w * 1.6)])
        p = skia.Paint(AntiAlias=True)
        p.setShader(skia.GradientShader.MakeLinear([(x, y - h), (x, y - h - w * 1.6)], [C(LIT, 0.65 * a * light), C(LIT, 0)]))
        c.drawPath(pa, p)
        glow(c, x, y - h, w * 0.9, 'amber', 0.5 * a * light)
    c.drawRect(skia.Rect(x - w / 2 + 12, y - h + 14, x + w / 2 + 12, y + 14), P('black', a * 0.35, blur=12))
    rrect(c, x - w / 2, y - h, w, h, 6, color, a)
    rrect(c, x - w * 0.36, y - h * 0.68, w * 0.72, h * 0.36, 4, (232, 226, 210), a)
    if label:
        text(c, label, x, y - h * 0.44, w * 0.085, 'sans', 800, INK, alpha=a, shadow=False, maxw=w * 0.68)
    rrect(c, x - w * 0.1, y - h * 0.22, w * 0.2, h * 0.1, 6, shade(color, 0.6), a)
    ly = y - h - lid * w * 0.22
    c.save(); c.translate(x, ly); c.rotate(-lid * 9)
    rrect(c, -w / 2 - 10, -h * 0.2, w + 20, h * 0.24, 6, shade(color, 1.1), a)
    c.restore()


def shelf(c, x, y, w, a=1.0, seed=3, n=None, skip=None, color=(70, 50, 36)):
    """Library shelf (top at y) holding grey boxes; skip = index left empty."""
    rrect(c, x, y, w, 20, 4, color, a)
    r = rng(seed); xx = x + 20; k = 0
    while xx < x + w - 120:
        bw = 110 + r.random() * 60
        if skip is None or k != skip:
            bh = bw * 0.62
            rrect(c, xx, y - bh, bw, bh, 4, lerp_col(BOXD, BOXG, r.random()), a)
            rrect(c, xx + bw * 0.2, y - bh * 0.7, bw * 0.6, bh * 0.3, 3, (210, 206, 196), a * 0.8)
        xx += bw + 14; k += 1


def gavel(c, x, y, s=1.0, ang=0.0, a=1.0):
    c.save(); c.translate(x, y); c.rotate(ang); c.scale(s, s)
    rrect(c, -10, -10, 20, 220, 8, (120, 76, 44), a)
    rrect(c, -80, -60, 160, 70, 20, (150, 96, 56), a)
    rrect(c, -90, -64, 22, 78, 8, (196, 150, 70), a); rrect(c, 68, -64, 22, 78, 8, (196, 150, 70), a)
    c.restore()


def sound_block(c, x, y, s=1.0, a=1.0):
    c.drawOval(skia.Rect(x - 110 * s, y - 20 * s, x + 110 * s, y + 30 * s), P((90, 58, 34), a))
    c.drawOval(skia.Rect(x - 110 * s, y - 34 * s, x + 110 * s, y + 14 * s), P((140, 92, 54), a))


def price_tag(c, x, y, s=1.0, txt='', a=1.0, rot=0.0, color='amber', tc=INK):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s)
    f = font('black', 80, 400); w = max(200, tw(txt, f) + 90)
    pa = path([(-w / 2 + 50, -70), (w / 2, -70), (w / 2, 70), (-w / 2 + 50, 70), (-w / 2, 0)])
    c.drawPath(pa, P('black', a * 0.35, blur=12))
    c.drawPath(pa, P(color, a))
    circle(c, -w / 2 + 44, 0, 14, 'ink', a)
    c.drawLine(-w / 2 + 44, 0, -w / 2 - 50, -90, P('cream', a, stroke=4))
    text(c, txt, 25, 28, 80, 'black', 400, tc, alpha=a, shadow=False, maxw=9999)
    c.restore()


def calendar(c, x, y, s=1.0, top='', big='', bot='', a=1.0, flip=1.0, color='red'):
    """Tear-off calendar page centred at (x, y); flip 0..1 animates the page dropping in."""
    w, h = 300 * s, 330 * s
    c.save(); c.translate(x, y)
    sy = max(0.02, ease_out(flip))
    rrect(c, -w / 2 + 10, -h / 2 + 14, w, h, 18 * s, 'black', a * 0.35)
    c.scale(1, sy)
    rrect(c, -w / 2, -h / 2, w, h, 18 * s, 'cream', a)
    rrect(c, -w / 2, -h / 2, w, h * 0.27, 18 * s, color, a)
    c.drawRect(skia.Rect(-w / 2, -h / 2 + h * 0.15, w / 2, -h / 2 + h * 0.27), P(color, a))
    for k in (-1, 1):
        circle(c, k * w * 0.28, -h / 2 + 6 * s, 12 * s, (60, 60, 60), a)
    text(c, top, 0, -h / 2 + h * 0.2, 46 * s, 'sans', 800, 'white', alpha=a, shadow=False, maxw=w - 20)
    text(c, big, 0, h * 0.18, (130 if len(big) <= 2 else 96 if len(big) <= 4 else 70) * s, 'black', 400, INK, alpha=a, shadow=False, maxw=w - 20)
    text(c, bot, 0, h * 0.4, 44 * s, 'sans', 800, (120, 110, 100), alpha=a, shadow=False, maxw=w - 20)
    c.restore()


def padlock(c, x, y, s=1.0, a=1.0, open_=0.0, color='amber', body=(60, 66, 70)):
    c.save(); c.translate(x, y); c.scale(s, s)
    pa = skia.Path(); pa.addArc(skia.Rect(-60, -150 - open_ * 40, 60, -30 - open_ * 40), 180, 180)
    c.drawPath(pa, P((170, 176, 180), a, stroke=22))
    c.drawLine(-60, -90 - open_ * 40, -60, -20, P((170, 176, 180), a, stroke=22))
    c.drawLine(60, -90 - open_ * 40, 60, -40 - open_ * 40 + open_ * 0, P((170, 176, 180), a, stroke=22))
    rrect(c, -95, -40, 190, 150, 22, body, a, shadow=True)
    circle(c, 0, 20, 18, color, a); poly(c, [(-9, 22), (9, 22), (14, 70), (-14, 70)], color, a)
    c.restore()


def clock_icon(c, x, y, r=120, a=1.0, ang_h=0.0, ang_m=0.0, color='cream', blur=0.0):
    circle(c, x, y, r + 10, (60, 66, 70), a); circle(c, x, y, r, color, a)
    for k in range(12):
        aa = k * math.pi / 6
        c.drawLine(x + math.cos(aa) * r * 0.82, y + math.sin(aa) * r * 0.82, x + math.cos(aa) * r * 0.93, y + math.sin(aa) * r * 0.93, P(INK, a, stroke=5))
    if blur > 0:
        for k in range(8):
            aa = ang_m - k * 0.2 * blur
            c.drawLine(x, y, x + math.cos(aa - math.pi / 2) * r * 0.8, y + math.sin(aa - math.pi / 2) * r * 0.8, P(INK, a * 0.15, stroke=8))
    c.drawLine(x, y, x + math.cos(ang_h - math.pi / 2) * r * 0.5, y + math.sin(ang_h - math.pi / 2) * r * 0.5, P(INK, a, stroke=10))
    c.drawLine(x, y, x + math.cos(ang_m - math.pi / 2) * r * 0.78, y + math.sin(ang_m - math.pi / 2) * r * 0.78, P('red', a, stroke=6))
    circle(c, x, y, 10, INK, a)


ENG = dict(E=12.7, T=9.1, A=8.2, O=7.5, I=7.0, N=6.7, S=6.3, H=6.1, R=6.0, D=4.3, L=4.0, C=2.8, U=2.8, M=2.4, W=2.4, F=2.2,
           G=2.0, Y=2.0, P=1.9, B=1.5, V=1.0, K=0.8, J=0.15, X=0.15, Q=0.1, Z=0.07)


def freq_chart(c, x, y, w, h, vals, a=1.0, p=1.0, color='amber', labels=None, hl=None, base_col='muted', lab_col='cream', vmax=None, lsize=None):
    """Bar chart with its bottom-left at (x, y). vals list; p grows bars (staggered)."""
    n = len(vals); vmax = vmax or max(vals) or 1; bw = w / n
    c.drawLine(x, y, x + w, y, P(base_col, a, stroke=3))
    for k, v in enumerate(vals):
        pk = clamp((p * (n + 4) - k) / 4)
        bh = h * v / vmax * ease_out(pk)
        col = color if hl is None or k in hl else lerp_col(color, (80, 90, 90), 0.6)
        rrect(c, x + k * bw + bw * 0.12, y - bh, bw * 0.76, bh, min(6, bw * 0.2), col, a)
        if labels:
            text(c, labels[k], x + k * bw + bw / 2, y + (lsize or bw * 0.7) * 1.05, lsize or bw * 0.7, 'mono', 700, lab_col, alpha=a, shadow=False)


def cells(c, x, y, s, cell=64, a=1.0, fill=(26, 40, 44), col='cream', hl=None, hlc='amber', size=None, gap=6, name='mono',
          stroke=None, nums=None, numc='muted', alphas=None, txtc=None):
    """Row of letter tiles starting at (x, y) top-left. hl = {index: progress}."""
    size = size or cell * 0.62
    for k, ch in enumerate(s):
        ak = a * (alphas[k] if alphas else 1)
        if ak <= 0.003:
            continue
        xx = x + k * (cell + gap)
        h_ = hl.get(k, 0) if hl else 0
        rrect(c, xx, y, cell, cell, 8, lerp_col(fill, hlc, h_) if h_ else fill, ak, stroke=stroke)
        tc = txtc[k] if txtc else (INK if h_ > 0.5 else col)
        if ch != ' ':
            text(c, ch, xx + cell / 2, y + cell * 0.5 + size * 0.36, size, name, 700, tc, alpha=ak, shadow=False)
        if nums is not None:
            text(c, str(nums[k]), xx + cell / 2, y + cell + 32, 26, 'sans', 700, numc, alpha=ak, shadow=False)


def scramble(s, p, t, seed=0, keep=' .,?!\'-:'):
    """Text that resolves left to right; unresolved chars flicker randomly."""
    n = len(s); out = []
    for i, ch in enumerate(s):
        if ch in keep:
            out.append(ch); continue
        if p * (n + 6) - i > 6 or p >= 1:
            out.append(ch)
        else:
            k = int(t * 18 + i * 7 + seed * 13) % 26
            out.append(AZ[(k * 7 + i) % 26])
    return ''.join(out)


def blurred_line(c, s, x, y, size, color, a=1.0, blur=7, align='left', name='mono'):
    f = font(name, size, 700); w = tw(s, f)
    xx = x - w / 2 if align == 'center' else x
    c.drawString(s, xx, y, f, P(color, a, blur=blur))
    return w


def laptop(c, x, y, s=1.0, a=1.0, scr=(24, 40, 48)):
    """Laptop with base centre at (x, y). Returns the screen rect (in canvas coords)."""
    w, h = 520 * s, 330 * s
    rrect(c, x - w / 2, y - h - 10 * s, w, h, 18 * s, (70, 78, 84), a, shadow=True)
    rrect(c, x - w / 2 + 18 * s, y - h + 8 * s, w - 36 * s, h - 36 * s, 8 * s, scr, a)
    poly(c, [(x - w / 2 - 40 * s, y), (x + w / 2 + 40 * s, y), (x + w / 2 + 70 * s, y + 30 * s), (x - w / 2 - 70 * s, y + 30 * s)], (110, 118, 124), a)
    return skia.Rect(x - w / 2 + 18 * s, y - h + 8 * s, x + w / 2 - 18 * s, y - 28 * s)


def fingerprint(c, x, y, r=120, a=1.0, p=1.0, color='amber'):
    for k in range(9):
        rr = r * (0.15 + k * 0.1)
        sweep = 300 - k * 8
        pa = skia.Path(); pa.addArc(skia.Rect(x - rr * 0.8, y - rr, x + rr * 0.8, y + rr), 120 + k * 9, sweep * clamp(p * 1.6 - k * 0.07))
        c.drawPath(pa, P(color, a, stroke=r * 0.045))


def cloud(c, x, y, s=1.0, a=1.0, color='cream'):
    for (dx, dy, r) in ((-70, 10, 55), (0, -20, 75), (75, 5, 58), (30, 30, 50), (-30, 32, 48)):
        circle(c, x + dx * s, y + dy * s, r * s, color, a)
    rrect(c, x - 120 * s, y + 10 * s, 250 * s, 70 * s, 34 * s, color, a)


def gears(c, x, y, s=1.0, t=0.0, a=1.0, color='gold'):
    gear(c, x, y, 110 * s, 12, t * 0.6, color, a)
    gear(c, x + 175 * s, y - 70 * s, 72 * s, 9, -t * 0.6 * 110 / 72 + 0.2, shade(PAL['gold'], 0.8), a)
    gear(c, x + 150 * s, y + 120 * s, 60 * s, 8, -t * 0.6 * 110 / 60 + 0.1, shade(PAL['gold'], 1.1), a)


def quote_card(c, t, s, who, y=420, size=60, a=1.0, t0=0.2, rv=2.0, maxw=1300, col='cream', mark=True):
    if mark:
        text(c, '\u201C', W / 2 - maxw / 2 - 40, y + 10, 240, 'serif', 400, 'amber', alpha=a * 0.9, align='left', shadow=False)
    h = text(c, s, W / 2, y, size, 'serif', 400, col, alpha=a, maxw=maxw, reveal=prog(t, t0, rv, lin))
    text(c, '\u2014 ' + who, W / 2, y + h + 40, 38, 'sans', 700, 'muted', alpha=a * prog(t, t0 + rv * 0.6, 0.6))
    return h


def floating_papers(c, t, a=0.4, n=10, seed=8):
    r = rng(seed).random((n, 4))
    for k, (x0, y0, s_, sp) in enumerate(r):
        x = (x0 * (W + 400) + t * (30 + 40 * sp)) % (W + 400) - 200
        y = (y0 * H + 40 * math.sin(t * 0.8 + k)) % H
        c.save(); c.translate(x, y); c.rotate(math.sin(t * (0.6 + sp) + k) * 25)
        rrect(c, -60 - 40 * s_, -80 - 50 * s_, 120 + 80 * s_, 160 + 100 * s_, 4, PAPERC, a)
        for j in range(5):
            c.drawLine(-45 - 30 * s_, -55 - 40 * s_ + j * 26, 45 + 30 * s_, -55 - 40 * s_ + j * 26, P((150, 140, 120), a, stroke=4))
        c.restore()


def eagle_seal(c, x, y, r=90, a=1.0):
    """Generic round seal with a simple bird silhouette (not any real emblem)."""
    circle(c, x, y, r, (30, 60, 90), a)
    c.drawCircle(x, y, r * 0.86, P('gold', a, stroke=4))
    pa = skia.Path(); pa.moveTo(x - r * 0.6, y - r * 0.1); pa.quadTo(x - r * 0.3, y - r * 0.45, x, y - r * 0.05)
    pa.quadTo(x + r * 0.3, y - r * 0.45, x + r * 0.6, y - r * 0.1); pa.quadTo(x + r * 0.2, y + r * 0.05, x + r * 0.1, y + r * 0.45)
    pa.lineTo(x - r * 0.1, y + r * 0.45); pa.quadTo(x - r * 0.2, y + r * 0.05, x - r * 0.6, y - r * 0.1); pa.close()
    c.drawPath(pa, P('gold', a))
    circle(c, x, y - r * 0.2, r * 0.1, 'gold', a)


def k4_strip(c, x0, y0, t, a=1.0, flips=None, glow_known=0.0, cell=60, gap=6, rows=(25, 25, 25, 22), dim_unknown=0.0, nums=True,
             shimmer=0.0, colorize=None):
    """The 97-letter K4 block as numbered tiles in three rows. flips = {pos(1..97): 0..1 flip to plaintext}."""
    flips = flips or {}
    pos = 0
    f = font('mono', cell * 0.7, 700)
    for r, n in enumerate(rows):
        for k in range(n):
            pos += 1
            x = x0 + k * (cell + gap); y = y0 + r * (cell + 52)
            fp = flips.get(pos, 0.0)
            known = fp > 0.5
            sy = abs(math.cos(fp * math.pi))
            fill = (34, 44, 48)
            if known:
                fill = lerp_col((120, 80, 20), PAL['amber'], 0.6 + 0.4 * glow_known * (0.5 + 0.5 * math.sin(t * 4 + pos * 0.3)))
                glow(c, x + cell / 2, y + cell / 2, cell * 1.3, 'amber', 0.25 * a * (0.5 + glow_known * 0.5))
            al = a
            if not known and dim_unknown > 0:
                al = a * (1 - 0.55 * dim_unknown) * (1 - shimmer * 0.4 * (0.5 + 0.5 * math.sin(t * 7 + pos * 1.7)))
            c.save(); c.translate(x + cell / 2, y + cell / 2); c.scale(1, max(0.04, sy))
            rrect(c, -cell / 2, -cell / 2, cell, cell, 6, fill, al)
            ch = KNOWN.get(pos, '?') if known else K4S[pos - 1]
            tcol = INK if known else ((150, 170, 170) if colorize is None else colorize(pos))
            w = tw(ch, f)
            c.drawString(ch, -w / 2, cell * 0.25, f, P(tcol, al))
            c.restore()
            if nums and (pos in (1, 97) or pos in KNOWN and (pos - 1) not in KNOWN or pos in KNOWN and (pos + 1) not in KNOWN):
                if pos in KNOWN and fp <= 0:
                    pass
                else:
                    text(c, str(pos), x + cell / 2, y + cell + 32, 28, 'sans', 700, 'muted', alpha=a, shadow=False)


def k4_xy(pos, x0, y0, cell=60, gap=6, rows=(25, 25, 25, 22)):
    """Centre of tile `pos` (1..97)."""
    p = pos - 1; r = 0
    while p >= rows[r]:
        p -= rows[r]; r += 1
    return x0 + p * (cell + gap) + cell / 2, y0 + r * (cell + 52) + cell / 2


K4X0 = W / 2 - (25 * 66 - 6) / 2   # x of the strip when centred


def hq_iso(c, cx, by, s=1.0, p=1.0, a=1.0):
    """Simple isometric HQ building block with an empty courtyard; p = rise 0..1."""
    hh = 160 * s * ease_out(p)
    def iso(x, y, z=0):
        return (cx + (x - y) * 0.86 * s, by + (x + y) * 0.5 * s - z)
    outer, inner = 300, 120
    # ground
    poly(c, [iso(-outer - 60, -outer - 60), iso(outer + 60, -outer - 60), iso(outer + 60, outer + 60), iso(-outer - 60, outer + 60)], (24, 60, 54), a)
    # four wings
    wings = [(-outer, -outer, outer, -inner), (inner, -inner, outer, outer), (-outer, inner, inner, outer), (-outer, -inner, -inner, inner)]
    for (x0, y0, x1, y1) in sorted(wings, key=lambda w_: w_[0] + w_[1]):
        top = [iso(x0, y0, hh), iso(x1, y0, hh), iso(x1, y1, hh), iso(x0, y1, hh)]
        right = [iso(x1, y0, 0), iso(x1, y1, 0), iso(x1, y1, hh), iso(x1, y0, hh)]
        front = [iso(x0, y1, 0), iso(x1, y1, 0), iso(x1, y1, hh), iso(x0, y1, hh)]
        poly(c, right, (52, 72, 82), a); poly(c, front, (70, 94, 104), a); poly(c, top, (110, 136, 146), a)
        if hh > 40:
            for k in range(1, 4):
                z = hh * k / 4
                c.drawLine(*iso(x0, y1, z), *iso(x1, y1, z), P((150, 190, 200), a * 0.5, stroke=2))
    # courtyard highlight
    poly(c, [iso(-inner, -inner, 1), iso(inner, -inner, 1), iso(inner, inner, 1), iso(-inner, inner, 1)], (40, 100, 80), a)


# =====================================================================================
# COLD OPEN
# =====================================================================================
def b0(c, t, dur, ctx):
    tw_ = cue(ctx, dur, 'a wall of copper')
    t1 = tw_ - 0.2                                     # switch from plan view to the letters
    tl = cue(ctx, dur, 'about seventeen')
    tm = cue(ctx, dur, 'Most of them')
    t97 = cue(ctx, dur, 'The last ninety-seven')
    # --- plan view: push in on the S ---
    a1 = win(t, -1, t1 + 0.5, 0.6)
    if a1 > 0:
        z = kf(t, [(0, 0.55), (t1 + 0.5, 2.8)], smooth)
        with look(c, z, 960, 560):
            courtyard(c, t, a1, glowk=0.6 + 0.4 * math.sin(t * 2.2) ** 2)
        tag(c, 'CIA HEADQUARTERS  \u00b7  LANGLEY, VIRGINIA', W / 2, 1000, 38, 'cream', 'ink', a1 * prog(t, 0.3, 0.6))
    # --- elevation: rows of cut-out letters fill the frame, pull back, then push in on the last block ---
    a2 = win(t, t1, dur + 1, 0.6)
    if a2 > 0:
        tt = t - t1
        z = kf(tt, [(0, 3.4), (tm - t1 - 0.6, 2.4), (tm - t1 + 0.6, 1.0), (t97 - t1, 1.0), (dur - t1, 2.3)], ease_io)
        fx, fy = kf(tt, [(0, (260, 150)), (tm - t1 - 0.6, (820, 330)), (tm - t1 + 0.6, (1300, 520)), (t97 - t1, (1300, 520)),
                         (dur - t1, (680, 900))], ease_io)
        s = 0.72
        with look(c, z, fx * s + 24, fy * s + 180):
            screen(c, 24, 180, s, a2, live=True, under_glow=1.0,
                   over=(lambda cc: k4_glow(cc, t, a2 * prog(t, t97, 0.8), 'red')) if t > t97 else None)
        n = int(1700 * ease_out(prog(t, tl - 0.2, 1.4)))
        al = a2 * win(t, tl - 0.2, tm + 0.2, 0.3)
        if al > 0:
            rrect(c, W / 2 - 520, 380, 1040, 330, 30, 'ink', 0.55 * al)
            outline_text(c, f'~{n:,}', W / 2, 590, 230, 'amber', 14, align='center', a=al)
            text(c, 'LETTERS CUT INTO COPPER', W / 2, 670, 54, 'black', 400, 'cream', alpha=al)
        ad = a2 * win(t, tm + 0.3, t97 + 0.1, 0.3)
        if ad > 0:
            tag(c, 'MOST OF THEM: DECODED', W / 2, 160, 60, 'cream', (40, 120, 60), ad, name='black', weight=400, bga=0.9)
        al = a2 * prog(t, t97 + 0.3, 0.5)
        if al > 0:
            sc, aa = slam(t, t97 + 0.3)
            c.save(); c.translate(W / 2, 220); c.scale(sc, sc)
            outline_text(c, '97', 0, 60, 200, 'red', 14, align='center', a=al * aa)
            c.restore()
            tag(c, 'NEVER DECODED', W / 2, 340, 56, 'cream', 'ink', al * prog(t, t97 + 0.7, 0.4), name='black', weight=400)


def b1(c, t, dur, ctx):
    tc = cue(ctx, dur, 'the CIA'); tn = cue(ctx, dur, 'the NSA'); ta = cue(ctx, dur, 'thousands'); tf = cue(ctx, dur, 'Every one')
    with cam(c, t, dur, (1.0, 1.08)):
        # the glowing block in the middle
        glow(c, W / 2, 560, 330, 'red', 0.25 + 0.08 * math.sin(t * 3))
        rrect(c, W / 2 - 170, 470, 340, 190, 16, COP, 1, shadow=True)
        r = rng(9)
        for row in range(4):
            for k in range(9):
                ch = K4S[(row * 9 + k) % 97]
                text(c, ch, W / 2 - 140 + k * 35, 515 + row * 42, 34, 'mono', 700, LITC, shadow=False, alpha=0.8 + 0.2 * math.sin(t * 5 + k + row))
        text(c, 'K4', W / 2, 715, 40, 'black', 400, 'amber')
        groups = [(tc, 'CIA', [(330, 430), (520, 330), (330, 760)], 'suit'), (tn, 'NSA', [(1590, 430), (1400, 330), (1590, 760)], 'computer'),
                  (ta, 'AMATEURS', [(700, 900), (1220, 900), (960, 950)], 'table')]
        for gi, (tg, lab, pts, kind) in enumerate(groups):
            for k, (x, y) in enumerate(pts):
                p = prog(t, tg + k * 0.25, 0.45, back)
                if p <= 0:
                    continue
                c.save(); c.translate(x, y); c.scale(p * 0.8, p * 0.8)
                if kind == 'suit':
                    figure(c, 0, 120, 260, (16, 26, 30), 1, suit=True, tie=True)
                elif kind == 'computer':
                    crt(c, 30, 110, 0.55, 1, t, ['KEY?', 'ABCD..', 'NO'], True)
                    seated(c, -120, 90, 200, (16, 26, 30), 1)
                else:
                    table(c, 0, 60, 260, 1)
                    seated(c, -40, 60, 180, (16, 26, 30), 1)
                    rrect(c, 20, 44, 80, 16, 3, PAPERC, 1)
                    c.drawLine(60, 40, 90, 10, P('amber', 1, stroke=5))
                c.restore()
                xp = prog(t, tf + gi * 0.25 + k * 0.08, 0.3)
                if xp > 0:
                    cross(c, x, y + 30, 120, 'red', 1, xp)
            tag(c, lab, pts[0][0] if gi < 2 else 960, (pts[0][1] - 170) if gi < 2 else 1030, 40, 'amber', 'ink', prog(t, tg, 0.4))
        yr = int(lerp(1990, 2025, prog(t, 0.2, dur - 1.0, smooth)))
        text(c, str(yr), W / 2, 230, 130, 'black', 400, 'cream')
        text(c, '35 YEARS OF ATTACKS', W / 2, 300, 34, 'sans', 800, 'amber', track=4, alpha=prog(t, 0.3, 0.5), shadow=False)


def b2(c, t, dur, ctx):
    t2 = cue(ctx, dur, "They hadn't") - 0.2
    tb = cue(ctx, dur, 'sitting in a box') - 0.4
    a1 = win(t, -1, tb + 0.2)
    if a1 > 0:
        with cam(c, t, dur, (1.0, 1.06)):
            p = prog(t, 0.2, 0.8, back)
            x = lerp(-300, 760, p)
            email_icon(c, x, 520, 1.6, a1)
            ap = prog(t, 0.6, 0.6)
            arrow(c, x + 230, 520, x + 230 + 260 * ap, 520, 'amber', a1 * ap, 8)
            figure(c, 1350, 820, 420, (26, 36, 40), a1 * ap, apron=True)
            tag(c, 'the sculptor', 1350, 880, 40, 'cream', 'ink', a1 * ap)
            tag(c, 'September 3, 2025', 760, 360, 50, 'amber', 'ink', a1 * prog(t, 0.5, 0.5))
            if t > t2:
                stamp(c, 'NOT CRACKED', 760, 760, t, t2, 64, 'red', -6, a1)
    a2 = win(t, tb, dur + 1)
    if a2 > 0:
        tt = t - tb
        with cam(c, tt, dur - tb, (1.15, 1.0)):
            for k, yy in enumerate((330, 640, 950)):
                shelf(c, 120, yy, 1680, a2, seed=20 + k, skip=None if k != 1 else 5)
            glow(c, 960, 560, 700, 'amber', 0.18 * a2)
            archive_box(c, 960, 640, 320, a2, lid=0.4 + 0.15 * math.sin(tt * 2), light=prog(tt, 0.4, 1.0), label='SMITHSONIAN')
            tag(c, 'FOUND', 960, 180, 90, 'amber', 'ink', a2 * prog(tt, 0.6, 0.4), name='black', weight=400)


def b3(c, t, dur, ctx):
    tw_ = cue(ctx, dur, 'Who knows'); tp = cue(ctx, dur, 'why did someone') ; te = cue(ctx, dur, 'By the end')
    a1 = win(t, -1, te)
    with cam(c, t, dur, (1.0, 1.05)):
        if a1 > 0:
            sc, al = slam(t, 0.15)
            c.save(); c.translate(W / 2, 470 + shake(t, 0.47, 10)); c.scale(sc, sc)
            outline_text(c, 'SOLVED', -60, 70, 210, 'cream', 14, align='center', a=al * a1)
            c.restore()
            qp = prog(t, 0.7, 0.5, back)
            if qp > 0:
                c.save(); c.translate(W / 2 + 470, 470); c.rotate(math.sin(t * 5) * 12); c.scale(qp, qp)
                qmark(c, 0, 0, 300, 'amber', a1)
                c.restore()
            if t > tw_:
                for k in range(3):
                    p = prog(t, tw_ + k * 0.25, 0.4, back)
                    figure(c, 380 + k * 120, 960, 220 * p, (14, 22, 26), a1 * clamp(p))
                    qmark(c, 380 + k * 120, 680, 70 * p, 'muted', a1 * clamp(p))
                tag(c, 'WHO KNOWS?', 500, 1030, 40, 'cream', 'ink', a1 * prog(t, tw_, 0.4))
            if t > tp:
                fl = prog(t, tp, 0.6, ease_out)
                c.save(); c.translate(1420, 840); c.scale(1, max(0.05, fl))
                price_tag(c, 0, 0, 1.0, '$962,500', a1, -6)
                c.restore()
        a2 = prog(t, te, 0.5)
        if a2 > 0:
            glow(c, W / 2, 540, 700, 'amber', 0.2 * a2)
            word = 'KRYPTOS'
            n = int(clamp((t - te - 0.1) / 1.4) * 7 + 0.999) if t > te + 0.1 else 0
            f = font('black', 220, 400)
            total = tw(word, f) + 30 * 6
            x = W / 2 - total / 2
            for k, ch in enumerate(word):
                if k < n:
                    pk = prog(t, te + 0.1 + k * 0.2, 0.25, back)
                    c.save(); c.translate(x + tw(ch, f) / 2, 600); c.scale(pk, pk)
                    outline_text(c, ch, 0, 0, 220, 'amber', 12, align='center', a=a2)
                    c.restore()
                x += tw(ch, f) + 30
            if n < 7 and int(t * 3) % 2 == 0:
                rrect(c, x, 430, 16, 190, 4, 'cream', a2)
            l1 = prog(t, te + 1.8, 0.5)
            text(c, "WHAT'S KNOWN", W / 2 - 300, 760, 50, 'sans', 800, 'cream', alpha=a2 * l1)
            text(c, "WHAT'S STILL HIDDEN", W / 2 + 300, 760, 50, 'sans', 800, 'amber', alpha=a2 * prog(t, te + 2.3, 0.5))


# =====================================================================================
# CHAPTER 1: A secret in the courtyard
# =====================================================================================
_USB = None


def _us48():
    global _USB
    if _USB is None:
        best = None
        for pa in world().get('us', []):
            b = pa.computeTightBounds()
            if best is None or b.width() * b.height() > best.width() * best.height():
                best = b
        _USB = best
    return _USB


def umap(c, cfx, cfy, z, a=1.0, land=(30, 70, 78), us_col=(48, 104, 108), sea=(8, 28, 36)):
    """Map centred on (cfx, cfy) of the lower-48 bounding box. Returns (fx, fy) -> screen."""
    b = _us48()
    s = W / b.width() * 0.8 * z
    mx = b.left() + cfx * b.width(); my = b.top() + cfy * b.height()
    if sea:
        c.drawRect(skia.Rect(-2000, -2000, W + 2000, H + 2000), P(sea, a))
    c.save(); c.translate(W / 2, H / 2); c.scale(s, s); c.translate(-mx, -my)
    lp = P(land, a); up = P(us_col, a); bp = P((10, 30, 34), a * 0.9, stroke=1.2 / s)
    view = skia.Rect(mx - W / 2 / s, my - H / 2 / s, mx + W / 2 / s, my + H / 2 / s)
    for code, pa, bb in _wpaths():
        if not bb.intersects(view):
            continue
        c.drawPath(pa, up if code == 'us' else lp); c.drawPath(pa, bp)
    c.restore()
    def to(fx, fy):
        return (W / 2 + (b.left() + fx * b.width() - mx) * s, H / 2 + (b.top() + fy * b.height() - my) * s)
    return to


_WP = None


def _wpaths():
    global _WP
    if _WP is None:
        _WP = [(code, pa, pa.computeTightBounds()) for code, ps in world().items() for pa in ps]
    return _WP


LANGLEY = (0.789, 0.451)
DC = (0.793, 0.449)


def b4(c, t, dur, ctx):
    t2 = cue(ctx, dur, 'and it wanted') - 0.4
    a1 = win(t, -1, t2 + 0.3)
    if a1 > 0:
        z = kf(t, [(0, 1.0), (t2, 4.2)], ease_io)
        cf = kf(t, [(0, (0.5, 0.5)), (t2, LANGLEY)], ease_io)
        to = umap(c, cf[0], cf[1], z, a1)
        x, y = to(*LANGLEY)
        pin(c, x, y, t, 'Langley, Virginia', a1, 1.0, size=50)
        tag(c, '1988', W / 2, 160, 90, 'amber', 'ink', a1 * prog(t, 0.3, 0.4), name='black', weight=400)
    a2 = win(t, t2, dur + 1)
    if a2 > 0:
        tt = t - t2
        with cam(c, tt, dur - t2, (1.0, 1.08), ((0, 0), (0, -20))):
            glow(c, 960, 600, 700, (60, 140, 140), 0.25 * a2)
            hq_iso(c, 960, 520, 1.25, prog(tt, 0.1, 1.6), a2)
            pa = prog(tt, 1.4, 0.6)
            if pa > 0:
                pulse_ring(c, 960, 520, tt, 'amber', 30, 150, 1.8, 4)
                tag(c, 'courtyard: empty', 960, 300, 46, 'amber', 'ink', a2 * pa)
            tag(c, 'NEW CIA HEADQUARTERS', 960, 1000, 44, 'cream', 'ink', a2 * prog(tt, 0.3, 0.5))


def torch_sparks(c, x, y, t, a=1.0, n=24):
    r = rng(31).random((n, 3))
    for k, (ang, sp, ph) in enumerate(r):
        q = (t * (1.5 + sp) + ph) % 1
        aa = -math.pi / 2 + (ang - 0.5) * 2.6
        d = q * (80 + 140 * sp)
        circle(c, x + math.cos(aa) * d, y + math.sin(aa) * d + q * q * 80, 4 * (1 - q) + 1, 'amber' if k % 2 else LITC, a * (1 - q))
    glow(c, x, y, 70, LITC, 0.8 * a)


def b5(c, t, dur, ctx):
    tm = cue(ctx, dur, 'the commission') ; ti = cue(ctx, dur, 'His idea')
    with cam(c, t, dur, (1.0, 1.06), ((0, 0), (-30, 0))):
        # sheet of copper being cut
        rrect(c, 640, 560, 340, 380, 6, COP, 1, shadow=True)
        for k in range(4):
            text(c, rletters(7, 50 + k), 810, 640 + k * 70, 52, 'mono', 700, COPD, shadow=False, alpha=0.8)
        figure(c, 440, 960, 460, (18, 28, 32), 1, apron=True, arm=-10)
        tx, ty = 440 + 0.3 * 460 * math.cos(math.radians(-10)) + 40, 960 - 0.38 * 460 - 0.4 * 460 * 0.88 + 30
        c.drawLine(tx - 40, ty, 700, 690, P((150, 150, 150), 1, stroke=10))
        torch_sparks(c, 700, 690, t)
        tag(c, 'Jim Sanborn, sculptor', 440, 1020, 44, 'cream', 'ink', prog(t, 0.3, 0.5))
        p = prog(t, tm - 0.2, 0.5, back)
        if p > 0:
            yy = lerp(-120, 300, ease_out(prog(t, tm - 0.2, 0.5)))
            line(c, 520, 0, 520, yy - 70, 'cream', 1, 3)
            price_tag(c, 560, yy, 0.9, '$250,000', 1, 6 + math.sin(t * 3) * 3)
        bp = prog(t, ti - 0.2, 0.6, back)
        if bp > 0:
            for k, (dx, dy, r_) in enumerate(((-210, 330, 16), (-160, 260, 26))):
                circle(c, 1300 + dx, 300 + dy, r_ * bp, 'cream', 0.9)
            c.save(); c.translate(1420, 380); c.scale(bp, bp)
            cloud(c, 0, 0, 2.2, 0.95)
            m = prog(t, ti + 0.8, 1.2, ease_io)
            if m < 1:
                padlock(c, 0, 30, 0.9, 1 - m)
            if m > 0:
                rrect(c, -110, -70, 220, 180, 8, COP, m)
                for k in range(3):
                    text(c, rletters(6, 70 + k), 0, -20 + k * 50, 40, 'mono', 700, LITC, alpha=m, shadow=False)
            c.restore()
            tag(c, 'a sculpture that keeps a secret', 1420, 700, 44, 'amber', 'ink', prog(t, ti + 1.2, 0.5))


def b6(c, t, dur, ctx):
    ts = cue(ctx, dur, 'So the agency') ; tsc = cue(ctx, dur, 'Ed Scheidt')
    with cam(c, t, dur, (1.0, 1.05)):
        glow(c, 960, 520, 700, 'amber', 0.12)
        # drafting table
        poly(c, [(560, 700), (1360, 700), (1420, 760), (500, 760)], (90, 64, 42), 1)
        rrect(c, 560, 760, 24, 260, 4, (60, 42, 28), 1); rrect(c, 1336, 760, 24, 260, 4, (60, 42, 28), 1)
        figure(c, 420, 1000, 520, (22, 32, 36), 1, apron=True)
        pp = prog(t, ts, 0.6, back)
        if pp > 0:
            figure(c, lerp(1700, 1500, ease_out(pp)), 1000, 520, (22, 32, 36), clamp(pp), suit=True, tie=True)
            for k in range(5):
                c.save(); c.translate(1180 + k * 10, 690 - k * 9); c.rotate(-4 + k * 3)
                rrect(c, -80, -16, 160, 18, 3, PAPERC, clamp(pp))
                c.restore()
        tag(c, 'Jim Sanborn \u00b7 artist', 420, 1050, 40, 'cream', 'ink', prog(t, 0.3, 0.5))
        tag(c, "Ed Scheidt \u00b7 CIA cryptographer", 1500, 1050, 40, 'amber', 'ink', prog(t, tsc, 0.5))
        lp = prog(t, tsc + 0.6, 1.0, smooth)
        if lp > 0:
            pts = [(420, 440), (960, 300), (1500, 440)]
            pa = skia.Path(); pa.moveTo(*pts[0]); pa.quadTo(*pts[1], *pts[2])
            meas = skia.PathMeasure(pa, False); L = meas.getLength()
            seg = skia.Path(); meas.getSegment(0, L * lp, seg, True)
            pt = P('amber', 1, stroke=6); pt.setPathEffect(skia.DashPathEffect.Make([16, 12], -t * 40))
            c.drawPath(seg, pt)
            tag(c, 'crash course in secrecy', 960, 330, 46, 'amber', 'ink', prog(t, tsc + 1.2, 0.5))
        if t < ts:
            text(c, 'ARTIST \u2260 CODEBREAKER', 1340, 400, 56, 'black', 400, 'cream', alpha=prog(t, 0.6, 0.4) * win(t, 0, ts))


def cipher_chart(c, x, y, w, h, a=1.0, seed=1, rot=0.0, scrib=0.0, t=0.0):
    c.save(); c.translate(x, y); c.rotate(rot)
    rrect(c, -w / 2, -h / 2, w, h, 6, PAPERC, a, shadow=True)
    n = 8; cw = (w - 40) / n
    for r_ in range(6):
        s = (KA * 2)[(r_ * 3 + seed) % 26:][:n]
        for k, ch in enumerate(s):
            text(c, ch, -w / 2 + 20 + cw * (k + 0.5), -h / 2 + 50 + r_ * (h - 70) / 6, cw * 0.7, 'mono', 700, INK, alpha=a * 0.85, shadow=False)
    for k in range(1, n):
        c.drawLine(-w / 2 + 20 + cw * k, -h / 2 + 16, -w / 2 + 20 + cw * k, h / 2 - 16, P((180, 165, 140), a, stroke=1.5))
    if scrib > 0:
        pts = [(-w * 0.35 + k * w * 0.05, -h * 0.05 + math.sin(k * 1.9) * h * 0.18) for k in range(15)]
        polyline(c, pts, 'amber', a, 7, scrib)
        circle(c, w * 0.2, h * 0.2, w * 0.12, 'amber', a * clamp(scrib * 2 - 1), stroke=6)
    c.restore()


def b7(c, t, dur, ctx):
    tth = cue(ctx, dur, 'Then Sanborn'); td = cue(ctx, dur, 'That detail')
    with cam(c, t, dur, (1.0, 1.06)):
        poly(c, [(-100, 760), (W + 100, 760), (W + 100, H + 100), (-100, H + 100)], (70, 50, 34), 1)
        for k in range(3):
            p = prog(t, 0.2 + k * 0.4, 0.7, ease_out)
            cipher_chart(c, lerp(1700, 1250 - k * 60, p), 700 - k * 30, 360, 260, clamp(p * 2), seed=k * 5, rot=-6 + k * 5)
        figure(c, 330, 1000, 520, (22, 32, 36), 1, apron=True, arm=20)
        pk = prog(t, tth, 0.8, ease_io)
        cx_, cy_ = lerp(1190, 760, pk), lerp(670, 520, pk)
        cipher_chart(c, cx_, cy_, 460, 330, 1, seed=11, rot=lerp(-1, 3, pk), scrib=prog(t, tth + 0.7, 1.4), t=t)
        if t > tth + 1.6:
            pulse = 0.7 + 0.3 * math.sin(t * 5)
            stamp(c, 'MODIFIED', cx_, cy_ + 150, t, tth + 1.6, 64, 'amber', -10, 1)
            glow(c, cx_, cy_ + 150, 260, 'amber', 0.25 * pulse * prog(t, tth + 1.6, 0.5))
        if t > td:
            tag(c, 'remember this', W / 2, 160, 50, 'amber', 'ink', prog(t, td, 0.4))


def b8(c, t, dur, ctx):
    tk = cue(ctx, dur, 'Sanborn called') ; tg = cue(ctx, dur, 'from the ancient')
    with cam(c, t, dur, (1.0, 1.05)):
        a1 = win(t, -1, tk + 0.6)
        if a1 > 0:
            calendar(c, W / 2, 520, 1.5, 'NOVEMBER', '3', '1990', a1, prog(t, 0.2, 0.7))
            tag(c, 'the sculpture is dedicated', W / 2, 900, 46, 'cream', 'ink', a1 * prog(t, 0.9, 0.5))
        a2 = prog(t, tk + 0.2, 0.5)
        if a2 > 0:
            glow(c, W / 2, 450, 600, 'amber', 0.2 * a2)
            text(c, 'KRYPTOS', W / 2, 500, 210, 'black', 400, 'amber', alpha=a2, reveal=prog(t, tk + 0.2, 0.6), track=14)
            g = prog(t, tg, 0.7)
            text(c, '\u03ba\u03c1\u03c5\u03c0\u03c4\u03cc\u03c2', W / 2, 680, 110, 'sans', 400, 'cream', alpha=a2 * g)
            line(c, W / 2 - 200, 730, W / 2 + 200, 730, 'muted', a2 * g, 2, g)
            text(c, '"hidden"', W / 2, 820, 70, 'serif', 400, 'cream', alpha=a2 * prog(t, tg + 0.7, 0.6))
            text(c, 'ANCIENT GREEK', W / 2, 590, 30, 'sans', 800, 'muted', track=6, alpha=a2 * g, shadow=False)


def b9(c, t, dur, ctx):
    items = [('red granite', 'granite'), ('quartz', 'quartz'), ('a lodestone', 'lodestone'), ('petrified wood', 'wood'), ('a pool of water', 'pool'),
             ('The centerpiece', 'screen')]
    with cam(c, t, dur, (1.0, 1.05)):
        # ground plate
        poly(c, [(160, 820), (1760, 820), (1900, 960), (20, 960)], (24, 58, 52), 1)
        pos = {'granite': (280, 700), 'quartz': (560, 720), 'lodestone': (850, 760), 'wood': (1170, 780), 'pool': (1540, 840), 'screen': (960, 420)}
        for k, (ph, kind) in enumerate(items):
            t0 = cue(ctx, dur, ph) - 0.2
            p = prog(t, t0, 0.6, ease_out)
            if p <= 0:
                continue
            x, y = pos[kind]
            dy = (1 - p) * -260
            if kind == 'granite':
                for j in range(3):
                    poly(c, [(x - 110 + j * 70, y + 40 + dy), (x - 60 + j * 70, y - 70 + j * 10 + dy), (x - 10 + j * 70, y - 60 + dy), (x + 0 + j * 70, y + 40 + dy)],
                         shade((160, 72, 70), 1 - j * 0.12), p)
                tag(c, 'red granite', x, 880, 34, 'cream', 'ink', p)
            elif kind == 'quartz':
                for j in range(4):
                    poly(c, [(x - 40 + j * 26, y + 40 + dy), (x - 30 + j * 26, y - 40 - j * 12 + dy), (x - 18 + j * 26, y - 60 - j * 12 + dy), (x - 6 + j * 26, y - 40 - j * 12 + dy), (x + j * 26, y + 40 + dy)],
                         (220, 230, 236), p * 0.9)
                tag(c, 'quartz', x, 880, 34, 'cream', 'ink', p)
            elif kind == 'lodestone':
                circle(c, x, y + dy, 80, (96, 98, 104), p); circle(c, x - 20, y - 24 + dy, 34, (126, 128, 134), p)
                compass_rose(c, x, y - 130 + dy, 54, p, math.sin(t * 3) * 0.6)
                tag(c, 'lodestone', x, 880, 34, 'cream', 'ink', p)
            elif kind == 'wood':
                rrect(c, x - 120, y - 40 + dy, 240, 70, 30, (128, 86, 56), p)
                for j in range(3):
                    c.drawLine(x - 100, y - 20 + j * 16 + dy, x + 100, y - 24 + j * 16 + dy, P((96, 62, 40), p, stroke=3))
                c.drawOval(skia.Rect(x + 90, y - 40 + dy, x + 140, y + 30 + dy), P((170, 120, 80), p))
                tag(c, 'petrified wood', x, 880, 34, 'cream', 'ink', p)
            elif kind == 'pool':
                c.drawOval(skia.Rect(x - 170, y - 50, x + 170, y + 40), P((40, 110, 150), p))
                for j in range(3):
                    ph_ = (t * 0.5 + j / 3) % 1
                    c.drawOval(skia.Rect(x - 150 * ph_, y - 40 * ph_ - 5, x + 150 * ph_, y + 40 * ph_ - 5), P((170, 220, 240), p * (1 - ph_), stroke=3))
                tag(c, 'pool', x, 920, 34, 'cream', 'ink', p)
            else:
                yy = lerp(-500, 120, ease_out(prog(t, t0, 0.9)))
                light = prog(t, t0 + 0.9, 0.8)
                screen(c, 960 - SW * 0.3 / 2, yy, 0.3, 1, live=False, under_glow=light * 2)
                if light > 0:
                    for j in range(7):
                        ang = math.pi / 2 + (j - 3) * 0.16
                        pa = path([(960, yy + 160), (960 + math.cos(ang - 0.03) * 900, yy + 160 + math.sin(ang - 0.03) * 900),
                                   (960 + math.cos(ang + 0.03) * 900, yy + 160 + math.sin(ang + 0.03) * 900)])
                        c.drawPath(pa, P(LIT, 0.06 * light))
                tag(c, 'S-shaped copper screen', 960, yy + 360, 44, 'amber', 'ink', light)


def b10(c, t, dur, ctx):
    tr = cue(ctx, dur, 'On the right'); tsn = cue(ctx, dur, 'Sanborn assumed'); tw_ = cue(ctx, dur, 'He was very wrong')
    with cam(c, t, dur, (1.0, 1.05)):
        # left: coded message (left half of sheet)
        p1 = prog(t, 0.1, 0.6)
        c.save(); c.clipRect(skia.Rect(60, 200, 930, 1000))
        screen(c, 60 - 0 * 0.66, 260, 0.66, p1, live=False, under_glow=0.4)
        c.restore()
        tag(c, 'THE CODED MESSAGE', 495, 230, 40, 'cream', 'ink', p1)
        p2 = prog(t, tr - 0.2, 0.6)
        c.save(); c.clipRect(skia.Rect(990, 200, 1860, 1000))
        screen(c, 990 - SW * 0.505 * 0.66, 260, 0.66, p2, live=False, under_glow=0.4)
        c.restore()
        tag(c, 'THE KEY: A GRID OF ALPHABETS', 1425, 230, 40, 'amber', 'ink', p2)
        line(c, 960, 260, 960, 1000, 'muted', 0.6, 3, prog(t, 0.2, 0.8))
        if t > tsn - 0.2:
            pc = prog(t, tsn - 0.2, 0.5, back)
            spin = max(0, t - tsn) ** 2 * 3.0
            ccx, ccy = W / 2, 560
            rrect(c, ccx - 330, ccy - 250, 660, 520, 30, 'ink', 0.78 * clamp(pc))
            c.save(); c.translate(ccx, ccy); c.scale(pc, pc)
            clock_icon(c, 0, 0, 150, 1, spin * 0.08, spin, blur=clamp((t - tsn) / 3))
            c.restore()
            tag(c, "Sanborn's guess: soon", ccx, ccy + 230, 44, 'cream', 'ink', clamp(pc))
            if t > tw_:
                stamp(c, 'VERY WRONG', ccx, ccy - 190, t, tw_, 66, 'red', -6)


# =====================================================================================
# CHAPTER 2: How to hide a sentence
# =====================================================================================
def grid_paper(c, x, y, w, h, a=1.0, color=(232, 226, 206), line_=(150, 180, 200)):
    rrect(c, x, y, w, h, 14, color, a, shadow=True)
    for k in range(1, int(w / 40)):
        c.drawLine(x + k * 40, y + 4, x + k * 40, y + h - 4, P(line_, a * 0.35, stroke=1.5))
    for k in range(1, int(h / 40)):
        c.drawLine(x + 4, y + k * 40, x + w - 4, y + k * 40, P(line_, a * 0.35, stroke=1.5))


def b11(c, t, dur, ctx):
    tl = cue(ctx, dur, 'It\'s simpler') - 0.8
    s = 0.72; sx0, sy0 = 24, 180
    z = kf(t, [(0, 1.0), (tl, 2.4)], ease_io)
    fx, fy = kf(t, [(0, (960, 560)), (tl, (sx0 + 380 * s, sy0 + 120 * s))], ease_io)
    lift = prog(t, tl, 1.6, ease_io)
    a1 = 1 - prog(t, tl + 0.4, 0.8)
    if a1 > 0:
        with look(c, z, fx, fy):
            screen(c, sx0, sy0, s, a1, live=True, under_glow=1.0)
    ap = prog(t, tl + 0.5, 0.8)
    if ap > 0:
        grid_paper(c, 160, 160 + (1 - ap) * 60, 1600, 760, ap)
        text(c, 'THE WORKSHOP', W / 2, 250, 40, 'sans', 800, (60, 90, 100), alpha=ap, track=6, shadow=False)
    # first 20 letters of K1 lift into a row
    if t > tl - 0.01:
        f = font('mono', 30, 700)
        for i in range(20):
            lx, ly = letter_xy(i)
            sxp = W / 2 + (sx0 + lx * s - fx) * z
            syp = H / 2 + (sy0 + ly * s - fy) * z
            li = clamp(lift * 1.4 - i * 0.02)
            tx, ty = 270 + i * 72, 560
            x = lerp(sxp, tx, ease_io(li)); y = lerp(syp, ty, ease_io(li)) - math.sin(li * math.pi) * 120
            size = lerp(30 * s * z, 64, li)
            col = lerp_col(LITC, INK, prog(t, tl + 1.2, 0.5))
            if li > 0.6:
                rrect(c, tx - 30, ty - 58, 62, 76, 8, (255, 255, 255), 0.5 * clamp((li - 0.6) * 3))
            glow(c, x + 10, y - 16, 40, 'amber', 0.35 * (1 - li))
            text(c, K1C[i], x, y, size, 'mono', 700, col, align='left' if li < 0.5 else 'left', shadow=False)
        tag(c, 'the first lines of Kryptos', W / 2, 760, 44, 'cream', 'ink', prog(t, tl + 1.6, 0.5))


def b12(c, t, dur, ctx):
    te = cue(ctx, dur, "That's easy") - 0.2; tm = cue(ctx, dur, 'the most common')
    with cam(c, t, dur, (1.0, 1.04)):
        cell, gap = 54, 7
        x0 = W / 2 - (26 * (cell + gap) - gap) / 2
        text(c, 'SHIFT EVERY LETTER BY ONE', W / 2, 120, 50, 'black', 400, INK, alpha=prog(t, 0.1, 0.4), shadow=False)
        cells(c, x0, 170, AZ, cell, prog(t, 0.2, 0.4), hl={0: 0.0})
        sh = prog(t, 0.8, 0.8, ease_io)
        c.save(); c.clipRect(skia.Rect(x0 - 4, 230, x0 + 26 * (cell + gap), 320))
        off = sh * (cell + gap)
        cells(c, x0 - off, 250, AZ[1:] + AZ[:1] + AZ[1:3], cell, prog(t, 0.3, 0.4), fill=(30, 90, 96))
        c.restore()
        arrow(c, x0 - 70, 220, x0 - 70, 300, INK, prog(t, 0.9, 0.3), 5, 1, 18)
        # HELLO -> IFMMP
        hp = prog(t, 1.6, 0.4)
        for k, (a_, b_) in enumerate(zip('HELLO', 'IFMMP')):
            x = 210 + k * 112
            cells(c, x, 450, a_, 96, hp, fill=(232, 222, 196), col=INK, stroke=(INK, 3))
            pk = prog(t, 1.9 + k * 0.2, 0.4)
            arrow(c, x + 48, 560, x + 48, 620 + 40 * pk, INK, hp * pk, 5, pk, 16)
            cells(c, x, 680, b_, 96, pk, fill=(30, 90, 96))
        if t > te:
            ep = prog(t, te, 0.5)
            stamp(c, 'EASY TO BREAK', 470, 900, t, te, 54, 'red', -5)
        fp = prog(t, tm - 0.3, 1.2)
        if fp > 0:
            rrect(c, 840, 400, 990, 590, 20, (232, 222, 196), fp * 0.9, shadow=True)
            vals = [ENG[ch] for ch in AZ]
            freq_chart(c, 880, 920, 910, 380, vals, fp, fp, (30, 90, 96), list(AZ), hl={4, 19}, base_col=INK, lab_col=INK, lsize=26)
            text(c, 'how often each letter appears in English', 1335, 460, 34, 'sans', 700, INK, alpha=fp, shadow=False)
            gp = prog(t, tm + 1.2, 0.5, back)
            if gp > 0:
                ex = 880 + 4.5 * 910 / 26
                arrow(c, ex + 150, 560, ex + 30, 560, 'red', gp, 7, 1, 22)
                text(c, 'giveaway', ex + 160, 572, 46, 'black', 400, 'red', align='left', alpha=gp, shadow=False)


def b13(c, t, dur, ctx):
    tk = cue(ctx, dur, 'Use a keyword'); tv = cue(ctx, dur, 'This is called')
    with cam(c, t, dur, (1.0, 1.04)):
        un = prog(t, 0.1, 1.0, ease_out)
        w_ = 1500 * un
        rrect(c, W / 2 - w_ / 2, 260, w_, 560, 10, (226, 204, 152), 1, shadow=True)
        rrect(c, W / 2 - w_ / 2 - 24, 240, 40, 600, 18, (190, 160, 110), 1); rrect(c, W / 2 + w_ / 2 - 16, 240, 40, 600, 18, (190, 160, 110), 1)
        tag(c, '1500s', W / 2, 205, 50, 'cream', 'ink', prog(t, 0.4, 0.4))
        msg = 'ATTACKATDAWN'; key = 'LEMON' * 3
        ciph = ''.join(AZ[(AZ.index(m) + AZ.index(key[i])) % 26] for i, m in enumerate(msg))
        cell, gap = 92, 14
        x0 = W / 2 - (12 * (cell + gap) - gap) / 2
        if un > 0.9:
            text(c, 'MESSAGE', x0 - 20, 520, 28, 'sans', 800, (110, 80, 40), align='right', alpha=prog(t, 1.0, 0.4), shadow=False)
            cells(c, x0, 460, msg, cell, prog(t, 1.0, 0.4), fill=(244, 232, 200), col=INK, stroke=(INK, 3))
        if t > tk:
            kp = [prog(t, tk + k * 0.12, 0.3, back) for k in range(12)]
            for k in range(12):
                if kp[k] > 0:
                    c.save(); c.translate(x0 + k * (cell + gap) + cell / 2, 330 + cell / 2); c.scale(kp[k], kp[k])
                    cells(c, -cell / 2, -cell / 2, key[k], cell, 1, fill=(196, 120, 20), col=INK)
                    c.restore()
            text(c, 'KEYWORD', x0 - 20, 390, 28, 'sans', 800, (110, 80, 40), align='right', alpha=kp[0], shadow=False)
            for k in range(12):
                pk = prog(t, tk + 1.0 + k * 0.15, 0.4)
                if pk <= 0:
                    continue
                xx = x0 + k * (cell + gap) + cell / 2
                arrow(c, xx, 560, xx, 640, (150, 40, 30), pk, 4, pk, 14)
                text(c, f'+{AZ.index(key[k])}', xx + 6, 615, 26, 'sans', 800, (150, 40, 30), align='left', alpha=pk, shadow=False)
                cells(c, xx - cell / 2, 660, ciph[k], cell, pk, fill=(30, 90, 96))
        if t > tv:
            stamp(c, 'THE VIGEN\u00c8RE CIPHER', W / 2, 920, t, tv, 60, (150, 40, 30), -3)


def b14(c, t, dur, ctx):
    tr = cue(ctx, dur, 'then runs through'); ts = cue(ctx, dur, 'skipping')
    with cam(c, t, dur, (1.0, 1.04)):
        cell, gap = 60, 7
        x0 = W / 2 - (26 * (cell + gap) - gap) / 2
        text(c, 'THE KRYPTOS ALPHABET', W / 2, 170, 56, 'black', 400, 'cream', alpha=prog(t, 0.1, 0.4))
        # source alphabet
        ap = prog(t, min(tr - 0.6, 2.2), 0.5)
        used = set('KRYPTOS')
        rest = [ch for ch in AZ if ch not in used]
        if ap > 0:
            for k, ch in enumerate(AZ):
                xx = x0 + k * (cell + gap)
                gone = ch in used
                moved = (not gone) and prog(t, tr + rest.index(ch) * 0.12, 0.6) > 0
                if gone:
                    gp = prog(t, ts, 0.4)
                    cells(c, xx, 330, ch, cell, ap * (1 - 0.6 * gp), fill=(50, 54, 56), col=(150, 150, 150))
                    if gp > 0:
                        line(c, xx + 6, 336, xx + cell - 6, 324 + cell, 'red', ap * gp, 5, gp)
                elif not moved:
                    cells(c, xx, 330, ch, cell, ap, fill=(34, 60, 64))
                else:
                    cells(c, xx, 330, ' ', cell, ap * 0.4, fill=(34, 60, 64))
            text(c, 'normal order', x0, 300, 30, 'sans', 700, 'muted', align='left', alpha=ap, shadow=False)
        # keyed row
        for k, ch in enumerate('KRYPTOS'):
            sc, al = slam(t, 0.4 + k * 0.22)
            if al <= 0:
                continue
            xx = x0 + k * (cell + gap)
            c.save(); c.translate(xx + cell / 2, 600 + cell / 2); c.scale(sc, sc)
            cells(c, -cell / 2, -cell / 2, ch, cell, al, fill=PAL['amber'], col=INK)
            c.restore()
        for j, ch in enumerate(rest):
            p = prog(t, tr + j * 0.12, 0.6, ease_io)
            if p <= 0:
                continue
            sxp = x0 + AZ.index(ch) * (cell + gap); tx = x0 + (7 + j) * (cell + gap)
            x = lerp(sxp, tx, p); y = lerp(330, 600, p) - math.sin(p * math.pi) * 60
            cells(c, x, y, ch, cell, 1, fill=(30, 110, 110))
        if prog(t, tr + 19 * 0.12 + 0.6, 0.3) > 0:
            pp = prog(t, tr + 19 * 0.12 + 0.6, 0.5)
            text(c, 'KRYPTOSABCDEFGHIJLMNQUVWXZ', W / 2, 800, 64, 'mono', 700, 'amber', alpha=pp, track=8)
            tag(c, 'used letters are skipped', W / 2, 920, 42, 'cream', 'ink', pp)


def b15(c, t, dur, ctx):
    tb = cue(ctx, dur, 'Take the first'); tp = cue(ctx, dur, 'the first letter of the key'); ta = cue(ctx, dur, 'add them')
    tr = cue(ctx, dur, 'and read off'); te = cue(ctx, dur, 'You get E')
    with cam(c, t, dur, (1.0, 1.04)):
        cell, gap = 60, 8
        x0 = W / 2 - (26 * (cell + gap) - gap) / 2
        hl = {}
        bp = prog(t, tb + 0.8, 0.4); pp = prog(t, tp + 0.6, 0.4); ep = prog(t, tr + 0.4, 0.4)
        hl[8] = bp; hl[3] = pp; hl[11] = ep
        txc = [INK] * 26
        cells(c, x0, 300, KA, cell, prog(t, 0.1, 0.4), fill=(30, 70, 76), hl=hl, nums=list(range(26)), numc=INK)
        text(c, 'positions in the Kryptos alphabet', W / 2, 450, 30, 'sans', 700, INK, alpha=prog(t, 0.3, 0.4) * (1 - prog(t, ta - 0.5, 0.4)), shadow=False)
        for k, (lab, pk, val, xx) in enumerate((('message letter', bp, 'B', 8), ('key letter', pp, 'P', 3))):
            if pk > 0:
                cx_ = x0 + xx * (cell + gap) + cell / 2
                arrow(c, cx_, 250 - k * 0, cx_, 290, INK, pk, 5, pk, 16)
                text(c, f'{lab}: {val}', cx_, 230, 36, 'sans', 800, INK, alpha=pk, shadow=False)
        # adding machine
        mp = prog(t, ta - 0.3, 0.5, back)
        if mp > 0:
            c.save(); c.translate(W / 2, 680); c.scale(mp, mp)
            rrect(c, -460, -150, 920, 300, 30, (40, 50, 54), 1, shadow=True)
            rrect(c, -420, -110, 840, 150, 16, (20, 40, 32), 1)
            s1 = prog(t, ta, 0.3); s2 = prog(t, ta + 0.5, 0.3); s3 = prog(t, ta + 1.0, 0.3)
            f = font('mono', 110, 700)
            for k, (s_, al, col) in enumerate((('8', s1, (120, 255, 170)), ('+', s2, (120, 255, 170)), ('3', s2, (120, 255, 170)),
                                                ('=', s3, (120, 255, 170)), ('11', s3, 'amber'))):
                text(c, s_, -330 + k * 170, 10, 110, 'mono', 700, col, alpha=al, shadow=False)
            for k in range(8):
                rrect(c, -400 + k * 102, 70, 80, 50, 10, (90, 100, 104), 1)
            c.restore()
        if ep > 0:
            cx_ = x0 + 11 * (cell + gap) + cell / 2
            pulse_ring(c, cx_, 330, t, 'amber', 30, 90)
            arrow(c, cx_, 520, cx_, 410, 'amber', ep, 7, ep)
        if t > te:
            sc, al = slam(t, te)
            c.save(); c.translate(1600, 700); c.scale(sc, sc)
            circle(c, 0, 0, 120, 'amber', al)
            text(c, 'E', 0, 50, 150, 'black', 400, INK, alpha=al, shadow=False)
            c.restore()
            text(c, 'B + P = E', 1600, 900, 54, 'black', 400, INK, alpha=al, shadow=False)


def b16(c, t, dur, ctx):
    tbk = cue(ctx, dur, 'Run it backwards')
    pt = 'BETWEENSUBTLESHADING'; key = ('PALIMPSEST' * 2); ct = vig(pt, key)
    with cam(c, t, dur, (1.0, 1.04)):
        cell, gap = 74, 9
        x0 = W / 2 - (20 * (cell + gap) - gap) / 2
        enc = prog(t, 0.4, max(1.0, tbk - 1.0), lin)
        dec = prog(t, tbk, max(1.0, dur - tbk - 1.0), lin)
        n_enc = int(enc * 20 + 1e-6)
        n_dec = int(dec * 20 + 1e-6)
        text(c, 'MESSAGE', x0, 235, 28, 'sans', 800, INK, align='left', alpha=1, shadow=False)
        text(c, 'KEY (repeating)', x0, 415, 28, 'sans', 800, (150, 90, 10), align='left', shadow=False)
        text(c, 'CIPHERTEXT', x0, 595, 28, 'sans', 800, (20, 90, 96), align='left', shadow=False)
        al_pt = [1.0 if dec <= 0 else (0.25 if k >= n_dec else 1.0) for k in range(20)]
        cells(c, x0, 260, pt, cell, 1, fill=(244, 232, 200), col=INK, stroke=(INK, 3), alphas=al_pt)
        cells(c, x0, 440, key, cell, 1, fill=(196, 120, 20), col=INK, alphas=[0.6 if k >= 10 else 1 for k in range(20)])
        show = ''.join(ct[k] if k < n_enc else ' ' for k in range(20))
        cells(c, x0, 620, show, cell, 1, fill=(30, 90, 96))
        if 0 < enc < 1:
            k = n_enc
            xx = x0 + k * (cell + gap) + cell / 2
            rrect(c, xx - cell / 2 - 8, 250, cell + 16, 460, 12, None, 1, stroke=('red', 5))
        if dec > 0:
            k = min(19, n_dec)
            xx = x0 + k * (cell + gap) + cell / 2
            if dec < 1:
                arrow(c, xx, 610, xx, 350, 'red', 1, 6, 1)
            tag(c, 'BACKWARDS: gibberish \u2192 words', W / 2, 900, 46, 'cream', 'ink', prog(t, tbk, 0.4))
        else:
            tag(c, 'words \u2192 gibberish', W / 2, 900, 46, 'cream', 'ink', prog(t, 0.6, 0.4))


def b17(c, t, dur, ctx):
    tm = cue(ctx, dur, 'The message reads') - 0.2; tq = cue(ctx, dur, 'Except Sanborn')
    a1 = win(t, -1, tm + 0.3)
    with cam(c, t, dur, (1.0, 1.04)):
        if a1 > 0:
            rrect(c, 460, 170, 1000, 700, 10, (226, 204, 152), a1, shadow=True)
            sp = prog(t, 1.0, 2.0, lin)
            sx_ = lerp(460, 1460, sp)
            for k in range(8):
                y = 260 + k * 76
                s = rletters(22, 300 + k).lower()
                al = 0.35 if True else 1
                c.save(); c.clipRect(skia.Rect(sx_, 0, W, H))
                text(c, s, 520, y, 46, 'hand', 600, (110, 80, 50), align='left', alpha=a1 * 0.55, shadow=False)
                c.restore()
                c.save(); c.clipRect(skia.Rect(0, 0, sx_, H))
                text(c, s, 520, y, 46, 'hand', 600, (110, 80, 50), align='left', alpha=a1 * 0.1, shadow=False)
                c.restore()
            if 0 < sp < 1:
                rrect(c, sx_ - 14, 190, 28, 660, 8, (90, 96, 100), a1)
            np_ = prog(t, 2.6, 2.0, lin)
            text(c, 'written over again and again', 960, 330, 56, 'hand', 700, INK, alpha=a1, reveal=np_, shadow=False, maxw=900)
            tag(c, 'PALIMPSEST', 960, 140, 64, 'amber', 'ink', a1 * prog(t, 0.2, 0.4), name='black', weight=400)
            text(c, 'a page scraped clean and written over', 960, 960, 42, 'sans', 700, INK, alpha=a1 * prog(t, 0.6, 0.5), shadow=False)
        a2 = prog(t, tm, 0.4)
        if a2 > 0:
            rrect(c, 140, 200, 1640, 680, 30, (20, 30, 34), a2 * 0.95, shadow=True)
            text(c, 'K1 DECODED', W / 2, 290, 34, 'sans', 800, 'muted', track=6, alpha=a2, shadow=False)
            lines_ = ['BETWEEN SUBTLE SHADING', 'AND THE ABSENCE OF LIGHT', 'LIES THE NUANCE OF', 'IQLUSION']
            full = sum(len(x) for x in lines_)
            rv = prog(t, tm + 0.2, max(1.0, tq - tm - 0.4), lin) * full
            acc = 0
            for k, ln in enumerate(lines_):
                n = int(clamp(rv - acc, 0, len(ln)))
                acc += len(ln)
                s = ln[:n]
                if k < 3:
                    text(c, s, 260, 400 + k * 110, 76, 'mono', 700, 'amber', align='left', shadow=False)
                else:
                    f = font('mono', 110, 700)
                    x = W / 2 - tw('IQLUSION', f) / 2
                    fl = 0.5 + 0.5 * math.sin(t * 10) if t > tq else 1
                    text(c, s, x, 780, 110, 'mono', 700, lerp_col('amber', 'cream', fl if t > tq else 0), align='left', shadow=False)
                    if t > tq + 0.3:
                        qx = x + tw('IQ', f) - tw('Q', f) / 2
                        cp = prog(t, tq + 0.3, 0.5)
                        pa = skia.Path(); pa.addArc(skia.Rect(qx - 70, 680, qx + 70, 810), -90, 360 * cp)
                        c.drawPath(pa, P('red', 1, stroke=9))
                        tag(c, 'should be L', qx + 110, 860, 40, 'cream', 'red', prog(t, tq + 0.8, 0.4), align='left', bga=0.9)


def b18(c, t, dur, ctx):
    ts = cue(ctx, dur, 'Sanborn has said'); tw_ = cue(ctx, dur, "And it's a warning")
    with cam(c, t, dur, (1.0, 1.05)):
        # background cipher field
        r = rng(18)
        for row in range(9):
            s = rletters(28, 180 + row)
            text(c, ' '.join(s), W / 2, 170 + row * 100, 44, 'mono', 700, (70, 100, 104), alpha=0.6, shadow=False)
        rot = prog(t, 0.3, 1.2, ease_io)
        mx = kf(t, [(0, 960), (tw_, 960), (tw_ + 1.0, 520), (tw_ + 2.5, 1380), (dur, 1100)])
        my = kf(t, [(0, 540), (tw_, 540), (tw_ + 1.0, 380), (tw_ + 2.5, 680), (dur, 470)])
        c.save(); c.translate(mx, my); c.rotate(rot * 18)
        glow(c, 0, 0, 260, 'amber', 0.25)
        circle(c, 0, 0, 150, (20, 30, 34), 0.85)
        text(c, 'Q', 0, 60, 170, 'mono', 700, 'amber', alpha=1 - 0.6 * prog(t, tw_, 1.0))
        c.drawCircle(0, 0, 150, P('red' if rot < 1 else 'cream', 1, stroke=16))
        if rot > 0.3:
            c.drawLine(106, 106, 106 + 150 * rot, 106 + 150 * rot, P('cream', 1, stroke=34))
        c.restore()
        if t > ts:
            tag(c, '"deliberate" \u2014 Sanborn', W / 2, 960, 52, 'cream', 'ink', prog(t, ts, 0.5))
        if t > tw_:
            tag(c, 'EVEN THE MISTAKES MIGHT BE CLUES', W / 2, 130, 52, 'amber', 'ink', prog(t, tw_ + 0.4, 0.5), name='black', weight=400)


K2P = ['IT WAS TOTALLY INVISIBLE', 'HOWS THAT POSSIBLE', 'THEY USED THE EARTHS', 'MAGNETIC FIELD']


def b19(c, t, dur, ctx):
    tk = cue(ctx, dur, 'a new key'); tm = cue(ctx, dur, 'And its message')
    with cam(c, t, dur, (1.0, 1.05)):
        rrect(c, 200, 300, 1520, 560, 20, COPD, 1, shadow=True)
        rrect(c, 214, 314, 1492, 532, 14, (150, 82, 42), 1)
        wave = prog(t, tm - 0.4, dur - tm, lin)
        f = font('mono', 66, 700)
        for k, ln in enumerate(K2P):
            src = rletters(len(ln), 190 + k)
            out = ''
            for j, ch in enumerate(ln):
                xpos = j / 24
                resolved = wave * 1.4 - xpos - k * 0.08 > 0
                out += ch if resolved else (src[j] if ch != ' ' else src[j])
            y = 420 + k * 120
            x = 270
            for j, ch in enumerate(out):
                resolved = wave * 1.4 - j / 24 - k * 0.08 > 0
                col = 'amber' if resolved else LITC
                if resolved and ln[j] == ' ':
                    continue
                c.drawString(ch, x + j * 57, y, f, P(LIT, 0.5, blur=6))
                c.drawString(ch, x + j * 57, y, f, P(col, 1))
        kp = prog(t, tk - 0.2, 0.6, back)
        if kp > 0:
            y = lerp(-100, 220, ease_out(prog(t, tk - 0.2, 0.6)))
            text(c, 'KEY', W / 2 - 370, y, 40, 'sans', 800, 'muted', align='right')
            cells(c, W / 2 - 4 * 86, y - 66, 'ABSCISSA', 80, 1, fill=PAL['amber'], col=INK, gap=6)
        tag(c, 'PART TWO', 330, 950, 40, 'cream', 'ink', prog(t, 0.2, 0.4))


def b20(c, t, dur, ctx):
    tu = cue(ctx, dur, 'underground'); tl = cue(ctx, dur, 'It asks whether'); tb = cue(ctx, dur, "It says it's buried")
    tc_ = cue(ctx, dur, 'It gives map') - 0.2; tw_ = cue(ctx, dur, 'Only WW')
    a1 = win(t, -1, tc_ + 0.3)
    if a1 > 0:
        with cam(c, t, dur, (1.0, 1.05)):
            # earth + dipole field
            ex, ey, er = 440, 470, 220
            for k in range(5):
                rr = 260 + k * 70
                for sgn in (-1, 1):
                    c.drawOval(skia.Rect(ex + sgn * rr * 0.55 - rr * 0.55, ey - rr * 0.9, ex + sgn * rr * 0.55 + rr * 0.55, ey + rr * 0.9),
                               P('blue', a1 * (0.5 - k * 0.07), stroke=3))
            ph = (t * 0.6) % 1
            circle(c, ex, ey, er, (30, 90, 120), a1)
            circle(c, ex, ey, er * 0.62, (200, 110, 50), a1); circle(c, ex, ey, er * 0.32, 'amber', a1)
            pa = skia.Path(); pa.addArc(skia.Rect(ex - er, ey - er, ex + er, ey + er), -150, 120)
            c.drawPath(pa, P((60, 140, 90), a1, stroke=26))
            tag(c, "Earth's magnetic field", ex, 860, 40, 'cream', 'ink', a1 * prog(t, 0.6, 0.5))
            # ground cross-section
            up = prog(t, tu - 1.0, 0.6)
            if up > 0:
                c.drawRect(skia.Rect(900, 520, 1860, 980), P((70, 52, 36), a1 * up))
                c.drawRect(skia.Rect(900, 500, 1860, 524), P((50, 110, 70), a1 * up))
                c.drawLine(990, 500, 990, 360, P('muted', a1 * up, stroke=8))
                for k in range(3):
                    pa = skia.Path(); pa.addArc(skia.Rect(990 - 30 - k * 20, 350 - 30 - k * 20, 990 + 30 + k * 20, 350 + 30 + k * 20), -60, 120)
                    c.drawPath(pa, P('cream', a1 * up * (0.5 + 0.5 * math.sin(t * 5 - k)), stroke=4))
                pts = [(990, 500), (990, 760), (1600, 820)]
                sp = prog(t, tu - 0.4, 1.6, lin)
                tip = polyline(c, pts, 'amber', a1, 7, sp, dash=[18, 12])
                if tip:
                    circle(c, tip[0], tip[1], 12, 'amber', a1)
                qp = prog(t, tu + 1.0, 0.5, back)
                if qp > 0:
                    glow(c, 1600, 820, 120, 'amber', 0.6 * a1 * qp)
                    qmark(c, 1600, 820, 140 * qp, LITC, a1)
                tag(c, 'sent underground to an unknown location', 1380, 470, 34, 'cream', 'ink', a1 * prog(t, tu + 0.5, 0.5))
            if t > tl:
                tag(c, 'DOES LANGLEY KNOW?', W / 2, 150, 52, 'amber', 'ink', prog(t, tl, 0.4) * win(t, tl, tb), name='black', weight=400)
            if t > tb:
                tag(c, "IT'S BURIED OUT THERE SOMEWHERE", W / 2, 150, 52, 'amber', 'ink', prog(t, tb, 0.4), name='black', weight=400)
    a2 = win(t, tc_, dur + 1)
    if a2 > 0:
        tt = t - tc_
        with look(c, lerp(0.42, 0.5, smooth(tt / max(1, dur - tc_))), 700, 640):
            courtyard(c, t, a2, glowk=0.8)
        lat = ['38', '57', '6.5']; lon = ['77', '8', '44']
        f_ = lambda v, p: v if p >= 1 else str(int(float(v) * p)) if '.' not in v else f'{float(v) * p:.1f}'
        p1 = prog(tt, 0.3, 1.2); p2 = prog(tt, 0.8, 1.2)
        rrect(c, 520, 150, 880, 210, 20, 'ink', 0.8 * a2)
        text(c, f"{f_(lat[0], p1)}\u00b0 {f_(lat[1], p1)}' {f_(lat[2], p1)}\" N", W / 2, 235, 70, 'mono', 700, 'cream', alpha=a2)
        text(c, f"{f_(lon[0], p2)}\u00b0 {f_(lon[1], p2)}' {f_(lon[2], p2)}\" W", W / 2, 320, 70, 'mono', 700, 'cream', alpha=a2 * clamp(p2 * 3))
        if t > tw_:
            sc, al = slam(t, tw_)
            c.save(); c.translate(W / 2, 760); c.scale(sc, sc)
            outline_text(c, 'ONLY WW', 0, 60, 190, 'amber', 14, align='center', a=al * a2)
            c.restore()


def shovel(c, x, y, s=1.0, a=1.0, ang=20):
    c.save(); c.translate(x, y); c.rotate(ang); c.scale(s, s)
    rrect(c, -8, -200, 16, 200, 6, (150, 100, 60), a)
    rrect(c, -36, -230, 72, 30, 10, (150, 100, 60), a)
    pa = skia.Path(); pa.moveTo(-50, 0); pa.lineTo(50, 0); pa.lineTo(40, 90); pa.quadTo(0, 130, -40, 90); pa.close()
    c.drawPath(pa, P((170, 176, 180), a))
    c.restore()


def b21(c, t, dur, ctx):
    tc_ = cue(ctx, dur, 'The coordinates'); tn = cue(ctx, dur, 'Nobody has')
    with cam(c, t, dur, (1.0, 1.04)):
        z = kf(t, [(0, 0.75), (tc_, 0.75), (tc_ + 1.5, 0.42)], ease_io)
        with look(c, z, kf(t, [(0, 960), (tc_ + 1.5, 520)]), kf(t, [(0, 560), (tc_ + 1.5, 760)])):
            courtyard(c, t, 1, glowk=0.8)
            dp = prog(t, tc_ + 0.8, 1.4, ease_io)
            if dp > 0:
                ex, ey = -150, 1080
                pt = P('amber', 1, stroke=10); pt.setPathEffect(skia.DashPathEffect.Make([30, 20], -t * 50))
                c.drawLine(960, 560, lerp(960, ex, dp), lerp(560, ey, dp), pt)
                if dp >= 1:
                    cross(c, ex, ey, 110, 'red', 1, prog(t, tc_ + 2.2, 0.4))
                    pulse_ring(c, ex, ey, t, 'red', 40, 160, 1.8, 6)
        if t < tc_ + 0.5:
            rrect(c, 300, 120, 1320, 200, 20, 'ink', 0.8 * prog(t, 0.2, 0.4))
            text(c, 'WW = William Webster', W / 2, 210, 70, 'black', 400, 'amber', alpha=prog(t, 0.2, 0.4) * win(t, 0, tc_ + 0.5))
            text(c, 'CIA Director, 1987\u20131991', W / 2, 280, 40, 'sans', 700, 'cream', alpha=prog(t, 0.5, 0.4) * win(t, 0, tc_ + 0.5))
        else:
            tag(c, 'about 53 m  \u00b7  174 ft from the sculpture', W / 2, 160, 48, 'cream', 'ink', prog(t, tc_ + 1.6, 0.5))
        if t > tn:
            sp = prog(t, tn, 0.5, back)
            shovel(c, 760, 760, sp, clamp(sp) * (1 - 0.6 * prog(t, tn + 1.5, 0.8)))
            tag(c, 'nothing reported', 960, 1000, 52, 'cream', 'red', prog(t, tn + 1.2, 0.4), bga=0.85)


def room(c, x, y, w, h, kind, a=1.0, on=0.0, t=0.0, label=''):
    rrect(c, x, y, w, h, 6, (16, 20, 22), a)
    c.save(); c.clipRect(skia.Rect(x, y, x + w, y + h))
    if on > 0:
        pa = path([(x + w / 2 - 30, y), (x + w / 2 + 30, y), (x + w / 2 + w * 0.48, y + h), (x + w / 2 - w * 0.48, y + h)])
        p = skia.Paint(AntiAlias=True)
        p.setShader(skia.GradientShader.MakeLinear([(0, y), (0, y + h)], [C(LIT, 0.5 * a * on), C(LIT, 0.12 * a * on)]))
        c.drawPath(pa, p)
    cx = x + w / 2; fy = y + h - 60
    col = lerp_col((30, 36, 38), FIG, on)
    if kind == 'nsa':
        table(c, cx, fy - 120, 360, a * (0.3 + 0.7 * on))
        for k in range(3):
            seated(c, cx - 120 + k * 120, fy - 120, 170, col, a)
        rrect(c, x + 30, y + 60, w - 60, 120, 6, (40, 50, 54), a * on)
        for k in range(5):
            rrect(c, x + 46 + k * (w - 92) / 5, y + 76, (w - 92) / 5 - 12, 88, 4, PAPERC, a * on * 0.8)
    elif kind == 'cia':
        table(c, cx, fy - 120, 300, a * (0.3 + 0.7 * on))
        seated(c, cx, fy - 120, 190, col, a)
        rrect(c, cx + 40, fy - 140, 90, 20, 3, PAPERC, a * on)
    else:
        for k in range(4):
            rrect(c, x + 30, y + 80 + k * 70, 110, 10, 2, (90, 64, 40), a * (0.3 + 0.7 * on))
            for j in range(5):
                rrect(c, x + 36 + j * 20, y + 38 + k * 70, 14, 42, 2, ((150, 60, 50), (60, 100, 140), (180, 150, 70))[j % 3], a * on)
        table(c, cx + 40, fy - 120, 260, a * (0.3 + 0.7 * on))
        seated(c, cx + 40, fy - 120, 190, col, a)
        crt(c, cx + 120, fy - 120, 0.35, a * on, t, ['ABCD', 'KEYS'], True)
    c.restore()
    rrect(c, x, y, w, h, 6, None, a, stroke=((70, 80, 84), 18))
    text(c, label, cx, y + h + 60, 40, 'sans', 800, 'cream' if on > 0.5 else 'muted', alpha=a)


def b22(c, t, dur, ctx):
    tth = cue(ctx, dur, 'three different'); tn = cue(ctx, dur, 'none of them knew')
    with cam(c, t, dur, (1.0, 1.04)):
        for k, (kind, lab) in enumerate((('nsa', 'NSA'), ('cia', 'CIA'), ('home', 'A HOME IN CALIFORNIA'))):
            on = prog(t, tth + k * 0.5, 0.25)
            x = 110 + k * 590
            room(c, x, 220, 520, 600, kind, 1, on * (0.85 + 0.15 * math.sin(t * 9 + k) if on > 0 else 0), t, lab)
            if t > tn:
                qp = prog(t, tn + k * 0.2, 0.4, back)
                qmark(c, x + 260, 160, 130 * qp, 'amber', clamp(qp) * (0.8 + 0.2 * math.sin(t * 4 + k)))
        if t < tth:
            text(c, 'HOW DO YOU BREAK IT WITHOUT THE KEY?', W / 2, 140, 54, 'black', 400, 'cream', alpha=prog(t, 0.2, 0.4) * win(t, 0, tth))


# =====================================================================================
# CHAPTER 3: The race nobody knew about
# =====================================================================================
def local_map(c, a=1.0, t=0.0):
    c.drawRect(skia.Rect(-500, -500, W + 500, H + 500), P((38, 82, 78), a))
    # Chesapeake Bay + Atlantic
    bay = [(1240, -200), (1300, 120), (1250, 300), (1300, 450), (1240, 620), (1290, 800), (1330, 1000), (1420, 1300), (2400, 1300), (2400, -200)]
    poly(c, [(1600, -200), (1700, 300), (1650, 700), (1750, 1300), (2400, 1300), (2400, -200)], (16, 50, 66), a)
    poly(c, [(1240, -100), (1310, 150), (1260, 330), (1310, 470), (1250, 640), (1300, 820), (1360, 1000), (1420, 1300), (1520, 1300),
             (1470, 980), (1420, 760), (1440, 520), (1400, 300), (1380, 80), (1330, -100)], (16, 50, 66), a)
    # Potomac
    pot = [(-100, 420), (300, 450), (520, 500), (700, 560), (830, 600), (900, 700), (1000, 820), (1150, 900), (1290, 860)]
    polyline(c, pot, (16, 50, 66), a, 26)
    pt = P((200, 220, 210), a * 0.4, stroke=4); pt.setPathEffect(skia.DashPathEffect.Make([16, 12], 0))
    c.drawPath(path([(q[0], q[1] - 30) for q in pot], close=False), pt)
    text(c, 'MARYLAND', 430, 250, 64, 'sans', 800, (120, 170, 160), alpha=a, track=10, shadow=False)
    text(c, 'VIRGINIA', 520, 860, 64, 'sans', 800, (120, 170, 160), alpha=a, track=10, shadow=False)
    text(c, 'Potomac', 360, 520, 30, 'sansi', 600, (150, 200, 200), alpha=a, shadow=False)


def b23(c, t, dur, ctx):
    tt_ = cue(ctx, dur, 'And by 1992') ; tteam = cue(ctx, dur, 'a small NSA') - 0.3; td = cue(ctx, dur, "They didn't")
    a1 = win(t, -1, tteam + 0.3)
    cia, nsa = (780, 640), (1080, 360)
    if a1 > 0:
        with cam(c, t, dur, (1.0, 1.08)):
            local_map(c, a1, t)
            pin(c, *cia, t, 'CIA \u00b7 Langley', a1, 0.2, side='left')
            pin(c, *nsa, t, 'NSA \u00b7 Fort Meade', a1, 0.5)
            mp = prog(t, 1.0, 1.8, ease_io)
            x, y = lerp(cia[0], nsa[0], mp), lerp(cia[1], nsa[1], mp) - math.sin(mp * math.pi) * 120
            envelope(c, x, y, 160, a1, rot=-8 + mp * 16)
            tag(c, 'Challenge from Director Webster', x, y + 100, 34, 'amber', 'ink', a1 * prog(t, 0.8, 0.4))
            tag(c, '1992', W / 2, 140, 80, 'amber', 'ink', a1 * prog(t, tt_, 0.4), name='black', weight=400)
    a2 = win(t, tteam, dur + 1)
    if a2 > 0:
        tt = t - tteam
        with cam(c, tt, dur - tteam, (1.0, 1.06)):
            rrect(c, 160, 160, 1200, 760, 10, (36, 44, 48), a2)
            for k in range(5):
                gx = 220 + k * 220
                rrect(c, gx, 220, 190, 230, 4, PAPERC, a2 * prog(tt, 0.2 + k * 0.25, 0.3))
                for r_ in range(7):
                    text(c, rletters(7, 230 + k * 10 + r_), gx + 95, 260 + r_ * 28, 24, 'mono', 700, INK, alpha=a2 * prog(tt, 0.2 + k * 0.25, 0.3), shadow=False)
                circle(c, gx + 95, 228, 8, 'red', a2 * prog(tt, 0.2 + k * 0.25, 0.3))
            for k in range(4):
                figure(c, 300 + k * 270, 900, 360, None, a2, arm=60 if k % 2 == 0 else None)
            tag(c, 'a small NSA team', 760, 990, 44, 'cream', 'ink', a2 * prog(tt, 0.4, 0.4))
            # door
            rrect(c, 1440, 260, 340, 660, 10, (80, 70, 60), a2)
            rrect(c, 1470, 290, 280, 600, 6, (100, 88, 74), a2)
            circle(c, 1720, 600, 14, 'gold', a2)
            if t > td:
                stamp(c, 'CLASSIFIED', 1610, 560, t, td, 50, 'red', -12, a2)


ENGTXT = ''.join(ch for ch in (' '.join(b['say'] for b in __import__('json').load(open(os.path.join(HERE, 'scripts', '02-kryptos.json')))['beats'])).upper() if ch in AZ)[:1600]
K2DEMO = vig(ENGTXT, 'ABSCISSA')
COLC = [(233, 94, 72), (255, 182, 39), (126, 201, 140), (110, 178, 222), (200, 130, 220), (240, 150, 90), (90, 200, 190), (220, 200, 120)]


def b24(c, t, dur, ctx):
    te = cue(ctx, dur, 'every eighth'); ts = cue(ctx, dur, 'Split the text'); tf = cue(ctx, dur, 'the familiar')
    with cam(c, t, dur, (1.0, 1.03)):
        text(c, 'THE WEAKNESS OF A REPEATING KEY', W / 2, 110, 54, 'black', 400, INK, alpha=prog(t, 0.2, 0.4), shadow=False)
        sp = prog(t, ts - 0.2, 1.4, ease_io)
        f = font('mono', 52, 700)
        n = 32
        hl = prog(t, te - 0.3, 0.5)
        for i in range(n):
            k = i % 8; r_ = i // 8
            x0_ = 100 + i * 54; y0_ = 330
            x1_ = 225 + k * 205 + 50; y1_ = 230 + r_ * 56
            x = lerp(x0_, x1_, sp); y = lerp(y0_, y1_, sp)
            col = lerp_col(INK, COLC[k], hl)
            if sp < 0.05:
                kc = lerp_col((150, 120, 80), COLC[k], hl)
                text(c, 'ABSCISSA'[k], x + 14, y - 70, 34, 'mono', 700, kc, alpha=prog(t, 0.6, 0.4), shadow=False)
            c.drawString(K2DEMO[i], x, y, f, P(col, 1))
        if sp < 0.05:
            text(c, 'key:', 60, 260, 32, 'sans', 800, (150, 120, 80), align='right', alpha=prog(t, 0.6, 0.4), shadow=False)
            if hl > 0:
                tag(c, 'same colour = same shift', W / 2, 470, 44, 'cream', 'ink', hl)
        cp = prog(t, ts + 1.0, 1.4)
        snap = prog(t, tf + 0.6, 1.2, ease_io)
        if cp > 0:
            for k in range(8):
                col_letters = K2DEMO[k::8]
                cnt = [0] * 26
                for ch in col_letters:
                    cnt[KA.index(ch)] += 1
                kk = KA.index('ABSCISSA'[k])
                x = 220 + k * 205; y = 830; w_ = 180; h_ = 300
                rrect(c, x - 10, y - h_ - 20, w_ + 20, h_ + 40, 10, (244, 232, 200), cp, shadow=True)
                off = kk * (snap if k == 0 else 0)
                vmax = max(cnt)
                for m in range(26):
                    pos = (m - off) % 26
                    bh = h_ * cnt[m] / vmax * ease_out(clamp(cp * 30 - m * 0.5))
                    rrect(c, x + pos * w_ / 26, y - bh, w_ / 26 - 1.5, bh, 1.5, COLC[k], cp)
                if k == 0 and snap > 0:
                    eng = [ENG[ch] for ch in KA]
                    em = max(eng)
                    pts = [(x + m * w_ / 26 + w_ / 52, y - h_ * eng[m] / em) for m in range(26)]
                    polyline(c, pts, INK, snap, 3)
                c.drawLine(x - 4, y, x + w_ + 4, y, P(INK, cp, stroke=3))
            tag(c, 'each column = one simple shift', W / 2, 960, 44, 'cream', 'ink', cp * win(t, ts + 1.0, tf + 1.8))
        if snap >= 1:
            sc, al = slam(t, tf + 1.8)
            circle(c, 310, 470, 60 * sc, (40, 140, 70), al)
            check(c, 310, 470, 60 * sc, 'white', al, 1)
            tag(c, 'English patterns come right back', W / 2, 960, 46, 'cream', (40, 120, 60), al, bga=0.9)
            flash(c, t, tf + 1.8, 0.25, 'white')


def b25(c, t, dur, ctx):
    t98 = cue(ctx, dur, 'in 1998'); tp = cue(ctx, dur, 'pencil and paper'); tsp = cue(ctx, dur, 'in his spare')
    with cam(c, t, dur, (1.0, 1.06), ((0, 0), (-20, 10))):
        poly(c, [(-100, 720), (W + 100, 720), (W + 100, H + 100), (-100, H + 100)], (52, 38, 28), 1)
        desk_lamp(c, 430, 600, 1.2, 1, 0.9 + 0.1 * math.sin(t * 7))
        # crumpled pages
        r = rng(25)
        npile = int(prog(t, 1.0, dur - 3.0, lin) * 10)
        for k in range(npile):
            x = 1400 + r.random() * 380; y = 860 + r.random() * 120
            circle(c, x, y, 34 + r.random() * 12, (210, 200, 176), 1)
            c.drawLine(x - 20, y - 10, x + 14, y + 6, P((160, 150, 130), 1, stroke=3))
        # graph paper
        gp = prog(t, tsp + 0.6, 0.8)
        c.save(); c.translate(860, 860); c.rotate(-4)
        rrect(c, -360, -200, 720, 400, 6, (236, 232, 214), 1, shadow=True)
        if gp > 0:
            glow(c, 0, 0, 500, 'amber', 0.4 * gp)
        for k in range(1, 18):
            c.drawLine(-360 + k * 40, -196, -360 + k * 40, 196, P((140, 180, 200), 0.4, stroke=1.5))
        for k in range(1, 10):
            c.drawLine(-356, -200 + k * 40, 356, -200 + k * 40, P((140, 180, 200), 0.4, stroke=1.5))
        wp = prog(t, 0.5, dur * 0.6, lin)
        for r_ in range(6):
            n = int(clamp(wp * 6 - r_) * 14)
            s = (rletters(14, 250 + r_) if gp < 0.5 else 'BETWEENSUBTLESHADINGANDTHEABSENCEOFLIGHTLIESTHENUANCE'[r_ * 9:r_ * 9 + 9])[:n]
            text(c, ' '.join(s), -330, -140 + r_ * 56, 34, 'hand', 700, (60, 60, 70) if gp < 0.5 else (150, 60, 20), align='left', shadow=False)
        px = -330 + (wp * 6 % 1) * 560; py = -150 + int(min(5, wp * 6)) * 56
        c.save(); c.translate(px, py); c.rotate(30)
        rrect(c, -8, -150, 16, 150, 4, (240, 190, 60), 1); poly(c, [(-8, 0), (8, 0), (0, 22)], (60, 50, 40), 1)
        c.restore()
        c.restore()
        if t > t98 - 0.5:
            calendar(c, 1600, 330, 0.9, 'YEAR', '1998', '', 1, prog(t, t98 - 0.5, 0.6))
        tag(c, 'David Stein \u00b7 CIA analyst', 560, 150, 46, 'cream', 'ink', prog(t, 0.3, 0.4))
        if t > tp:
            tag(c, 'pencil + paper only', 560, 230, 42, 'amber', 'ink', prog(t, tp, 0.4))


def b26(c, t, dur, ctx):
    tw_ = cue(ctx, dur, 'He went public'); tn = cue(ctx, dur, 'only then')
    with cam(c, t, dur, (1.0, 1.04)):
        line(c, 960, 140, 960, 1000, 'muted', 0.5, 3)
        keys = [rletters(8, 900 + int(t * 30) + k) for k in range(12)]
        crt(c, 480, 900, 1.2, 1, t, [f'{k} ? NO' for k in keys], True)
        tag(c, 'Jim Gillogly \u00b7 software', 480, 180, 44, 'cream', 'ink', prog(t, 0.2, 0.4))
        if t > tw_:
            p = prog(t, tw_, 0.6, back)
            c.save(); c.translate(480, 340); c.rotate(-6 + (1 - clamp(p)) * 40); c.scale(p, p)
            rrect(c, -250, -110, 500, 220, 6, PAPERC, 1, shadow=True)
            text(c, 'DAILY NEWS', 0, -60, 30, 'serif', 400, INK, shadow=False)
            text(c, 'CIA SCULPTURE', 0, 0, 52, 'black', 400, INK, shadow=False)
            text(c, 'CODE CRACKED', 0, 56, 52, 'black', 400, INK, shadow=False)
            c.restore()
            tag(c, '1999', 860, 430, 60, 'amber', 'ink', prog(t, tw_ + 0.3, 0.4), name='black', weight=400)
        # NSA door
        rrect(c, 1270, 220, 380, 720, 10, (80, 70, 60), 1)
        rrect(c, 1300, 250, 320, 660, 6, (100, 88, 74), 1)
        circle(c, 1590, 600, 14, 'gold', 1)
        text(c, 'NSA', 1460, 340, 50, 'black', 400, (60, 50, 40), shadow=False)
        peel = prog(t, tn, 1.0, ease_io)
        if peel > 0:
            text(c, '1992', 1460, 600, 120, 'black', 400, 'amber', alpha=peel)
            tag(c, 'got there years earlier', 1460, 720, 40, 'cream', 'ink', prog(t, tn + 0.8, 0.4))
        c.save(); c.translate(1460, 560); c.rotate(-12 + peel * 50); c.translate(peel * 500, -peel * 300)
        f = font('black', 50, 400); w_ = tw('CLASSIFIED', f)
        rrect(c, -w_ / 2 - 30, -45, w_ + 60, 80, 10, (230, 220, 200), 1 - peel * 0.5)
        rrect(c, -w_ / 2 - 30, -45, w_ + 60, 80, 10, None, 1 - peel * 0.5, stroke=('red', 6))
        text(c, 'CLASSIFIED', 0, 14, 50, 'black', 400, 'red', alpha=1 - peel * 0.5, shadow=False)
        c.restore()


TRMSG = 'HIDDENINPLAINSIGHT'


def b27(c, t, dur, ctx):
    tsh = cue(ctx, dur, 'They were shuffled'); tw_ = cue(ctx, dur, 'like writing'); tr = cue(ctx, dur, 'reading it out')
    with cam(c, t, dur, (1.0, 1.03)):
        text(c, 'TRANSPOSITION: SAME LETTERS, NEW ORDER', W / 2, 120, 50, 'black', 400, INK, alpha=prog(t, 0.2, 0.4), shadow=False)
        cell = 80; gap = 10
        gx, gy = 690, 380
        rows = [TRMSG[k * 6:(k + 1) * 6] for k in range(3)]
        out = ''.join(rows[r_][k] for k in range(6) for r_ in range(3))
        rev = prog(t, dur - 2.0, 1.5, ease_io)
        wp = prog(t, 0.6, max(1.6, tr - 1.4), lin)
        rot = prog(t, tr - 0.5, 0.8, ease_io) * (1 - rev)
        rd = prog(t, tr + 0.4, 1.8, lin) * (1 - rev)
        cx_, cy_ = gx + 3 * (cell + gap), gy + 1.5 * (cell + gap)
        for r_ in range(3):
            for k in range(6):
                idx = r_ * 6 + k
                if idx >= wp * 18:
                    continue
                x = gx + k * (cell + gap); y = gy + r_ * (cell + gap)
                oi = k * 3 + r_
                taken = rd * 18 > oi
                ox, oy = 210 + oi * 84, 830
                ang = -rot * math.pi / 2
                dx, dy = x + cell / 2 - cx_, y + cell / 2 - cy_
                rx = cx_ + dx * math.cos(ang) - dy * math.sin(ang) - cell / 2
                ry = cy_ + dx * math.sin(ang) + dy * math.cos(ang) - cell / 2
                if taken:
                    q = clamp(rd * 18 - oi)
                    rx, ry = lerp(rx, ox, ease_io(q)), lerp(ry, oy, ease_io(q))
                    cs = lerp(cell, 76, q)
                else:
                    cs = cell
                cells(c, rx, ry, TRMSG[idx], cs, 1, fill=(30, 90, 96) if not taken else (196, 120, 20), col='cream' if not taken else INK)
        text(c, 'write in rows', 470, gy + 150, 42, 'hand', 700, INK, alpha=prog(t, tw_, 0.4) * (1 - rot), shadow=False)
        if rd > 0.05:
            text(c, 'read in columns \u2192 scrambled', W / 2, 1000, 44, 'hand', 700, (150, 40, 30), alpha=prog(t, tr + 0.4, 0.4) * (1 - rev), shadow=False)
        if rev > 0:
            tag(c, 'and back again', W / 2, 1000, 44, 'cream', 'ink', rev)


def b28(c, t, dur, ctx):
    tc_ = cue(ctx, dur, 'A candle') ; tq = cue(ctx, dur, 'can you see')
    with cam(c, t, dur, (1.0, 1.06)):
        # chamber (right), wall (centre), Carter (left)
        lightk = prog(t, tc_ + 0.4, 1.2) * (0.8 + 0.2 * math.sin(t * 11) * math.sin(t * 7))
        c.drawRect(skia.Rect(860, 180, 1900, 920), P((30, 22, 16), 1))
        if lightk > 0:
            glow(c, 900, 500, 900, 'amber', 0.5 * lightk)
            gold = (220, 170, 60)
            # treasures
            for (x, h_) in ((1180, 380), (1640, 400)):
                rrect(c, x - 50, 920 - h_, 100, h_, 30, gold, lightk); circle(c, x, 920 - h_ - 40, 46, gold, lightk)
            rrect(c, 1300, 760, 260, 160, 10, shade(gold, 0.85), lightk)
            rrect(c, 1290, 740, 280, 30, 10, gold, lightk)
            c.drawCircle(1420, 600, 90, P(shade(gold, 0.9), lightk, stroke=16))
            for k in range(8):
                ang = k * math.pi / 4
                c.drawLine(1420, 600, 1420 + math.cos(ang) * 90, 600 + math.sin(ang) * 90, P(shade(gold, 0.9), lightk, stroke=6))
            for k in range(3):
                c.drawOval(skia.Rect(1000 + k * 70, 860, 1060 + k * 70, 920), P(shade(gold, 1.05), lightk))
        c.drawRect(skia.Rect(0, 920, W, H), P((60, 44, 30), 1))
        # wall with breach
        c.drawRect(skia.Rect(780, 160, 880, 920), P((150, 120, 88), 1))
        for k in range(8):
            circle(c, 830, 260 + k * 85, 16, (120, 80, 60), 0.7)
        c.drawRect(skia.Rect(780, 470, 880, 530), P((20, 14, 10), 1))
        figure(c, 560, 920, 440, (60, 52, 44), 1, hat=True, arm=10)
        cp = prog(t, tc_, 0.8, ease_out)
        hx = lerp(700, 860, cp)
        c.drawLine(700, 520, hx, 505, P((60, 52, 44), 1, stroke=24))
        rrect(c, hx - 8, 470, 16, 34, 4, PAPERC, 1)
        if cp > 0:
            flame(c, hx, 472, 26, t)
            glow(c, hx, 460, 80, 'amber', 0.6)
        tag(c, 'Howard Carter \u00b7 1922', 560, 1010, 42, 'cream', 'ink', prog(t, 0.2, 0.4))
        tag(c, "Tutankhamun's tomb", 1380, 140, 42, 'amber', 'ink', prog(t, 0.6, 0.4))
        if t > tq:
            text(c, 'CAN YOU SEE ANYTHING?', W / 2, 300, 84, 'black', 400, 'cream', alpha=prog(t, tq, 0.6), reveal=prog(t, tq, 1.0, smooth))


def panel_k(c, x, y, w, h, lab, a=1.0, state=None, t=0.0, seed=0):
    rrect(c, x, y, w, h, 16, COP, a, shadow=True)
    for r_ in range(5):
        text(c, rletters(10, 600 + seed * 10 + r_), x + w / 2, y + 90 + r_ * 50, 36, 'mono', 700, LITC, alpha=a * 0.8, shadow=False)
    text(c, lab, x + w / 2, y + h + 70, 64, 'black', 400, 'cream', alpha=a)


def b29(c, t, dur, ctx):
    tt = cue(ctx, dur, 'Three sections') ; tb = cue(ctx, dur, 'But there was')
    with cam(c, t, dur, (1.0, 1.04)):
        a1 = win(t, -1, tt + 0.2)
        if a1 > 0:
            figure(c, 520, 980, 460, (60, 52, 44), a1, hat=True)
            bp = prog(t, 0.2, 0.5, back)
            c.save(); c.translate(1100, 420); c.scale(bp, bp)
            rrect(c, -460, -150, 920, 300, 60, 'cream', a1, shadow=True)
            poly(c, [(-300, 120), (-420, 260), (-200, 140)], 'cream', a1)
            text(c, '"Yes, wonderful things."', 0, 30, 80, 'serif', 400, INK, alpha=a1, shadow=False, reveal=prog(t, 0.5, 1.2))
            c.restore()
        a2 = prog(t, tt, 0.4)
        if a2 > 0:
            crk = prog(t, tb + 0.3, 0.6, lin)
            for k in range(3):
                x = 210 + k * 520
                frz = crk if k == 1 else 0
                panel_k(c, x, 260, 460, 340, f'K{k + 1}', a2 * (1 - 0.4 * frz), seed=k)
                cp = prog(t, tt + 0.3 + k * 0.3, 0.4)
                if cp > 0:
                    circle(c, x + 400, 280, 60, (40, 140, 70), a2 * cp)
                    check(c, x + 400, 280, 60, 'white', a2, cp)
            if crk > 0:
                pts = [(730, 300), (820, 380), (790, 430), (900, 480), (860, 540), (1000, 600)]
                polyline(c, pts, 'red', 1, 10, crk)
                tag(c, 'a hidden problem\u2026', W / 2, 860, 50, 'cream', 'red', prog(t, tb + 0.8, 0.4), bga=0.85)


def b30(c, t, dur, ctx):
    ts = cue(ctx, dur, 'Solvers took'); ta = cue(ctx, dur, 'Then, in April'); tl = cue(ctx, dur, 'had left a letter')
    with cam(c, t, dur, (1.0, 1.04)):
        rrect(c, 160, 220, 1000, 560, 20, (20, 30, 34), 0.9, shadow=True)
        text(c, 'END OF PART TWO (as solved for years)', 660, 290, 32, 'sans', 800, 'muted', shadow=False)
        for k, ln in enumerate(['...WHO KNOWS THE EXACT', 'LOCATION? ONLY WW.', 'THIS WAS HIS LAST', 'MESSAGE...']):
            text(c, ln, 220, 380 + k * 70, 50, 'mono', 700, LITC, align='left', alpha=0.75, shadow=False)
        sc = 1 + 0.03 * math.sin(t * 3)
        text(c, 'ID BY ROWS', 660, 720, 96, 'mono', 700, 'amber')
        if t > ts:
            for k in range(5):
                ang = t * 1.4 + k * 2 * math.pi / 5
                qmark(c, 660 + math.cos(ang) * 330, 690 + math.sin(ang) * 90, 70, 'cream', prog(t, ts, 0.5) * 0.8)
        if t > ta - 0.3:
            calendar(c, 1520, 360, 0.9, 'APRIL', '2006', '', 1, prog(t, ta - 0.3, 0.6))
        if t > tl - 0.3:
            p = prog(t, tl - 0.3, 0.5)
            rrect(c, 1250, 600, 560, 180, 12, COP, p, shadow=True)
            for k, ch in enumerate('XWQE IKB'):
                if ch == ' ':
                    rrect(c, 1280 + k * 66, 640, 54, 100, 6, (20, 14, 10), p)
                    rrect(c, 1280 + k * 66, 640, 54, 100, 6, None, p * (0.6 + 0.4 * math.sin(t * 6)), stroke=('red', 4))
                else:
                    text(c, ch, 1307 + k * 66, 715, 64, 'mono', 700, LITC, alpha=p, shadow=False)
            tag(c, 'a letter missing from the copper', 1530, 840, 36, 'cream', 'red', p, bga=0.85)


def b31(c, t, dur, ctx):
    te = cue(ctx, dur, 'the ending shifts'); tx = cue(ctx, dur, 'X, layer two'); th = cue(ctx, dur, 'and it hinted')
    with cam(c, t, dur, (1.0, 1.04)):
        # copper slot with S dropping
        rrect(c, 680, 140, 560, 180, 12, COP, 1, shadow=True)
        dp = prog(t, 0.2, 0.6, ease_in)
        for k, ch in enumerate('XWQE IKB'):
            if ch == ' ':
                rrect(c, 710 + k * 66, 180, 54, 100, 6, (20, 14, 10), 1)
                yy = lerp(-120, 255, dp)
                text(c, 'S', 737 + k * 66, yy, 64, 'mono', 700, 'amber')
                if dp >= 1:
                    glow(c, 737 + k * 66, 230, 80, 'amber', 0.6 * (1 - prog(t, 0.8, 0.8)))
            else:
                text(c, ch, 737 + k * 66, 255, 64, 'mono', 700, LITC, shadow=False)
        flash(c, t, 0.8, 0.2, 'amber')
        # re-decode
        peel = prog(t, th, 1.2, ease_io)
        px, py, pw, ph = 360, 420, 1200, 360
        # layer underneath
        rrect(c, px, py, pw, ph, 20, (60, 30, 16), 1)
        for r_ in range(3):
            text(c, ' '.join(rletters(16, 700 + r_)), W / 2, py + 120 + r_ * 90, 50, 'mono', 700, (140, 80, 50), alpha=0.6 + 0.4 * peel, shadow=False)
        text(c, '?', W / 2, py + 240, 200, 'serif', 400, 'amber', alpha=peel * 0.8)
        c.save(); c.translate(px, py)
        c.scale(1, max(0.02, 1 - peel)); 
        pa_ = 1 - clamp((peel - 0.7) / 0.3)
        rrect(c, 0, 0, pw, ph, 20, (20, 30, 34), pa_, shadow=True)
        rp = prog(t, te, max(0.8, tx - te), lin)
        s = 'IDBYROWS' if t < te else scramble('XLAYERTWO', rp, t, 3)
        text(c, s, pw / 2, ph / 2 + 50, 150, 'mono', 700, 'amber' if rp >= 1 else LITC, alpha=pa_)
        text(c, 'NEW ENDING', pw / 2, 70, 34, 'sans', 800, 'muted', track=4, shadow=False, alpha=prog(t, te, 0.4) * pa_)
        c.restore()
        if peel > 0.5:
            tag(c, 'more beneath the surface?', W / 2, 900, 48, 'amber', 'ink', prog(t, th + 0.8, 0.5))


def b32(c, t, dur, ctx):
    tp = cue(ctx, dur, 'Part four'); t97 = cue(ctx, dur, 'Ninety-seven')
    s = 0.72; sx0, sy0 = 24, 180
    z = kf(t, [(0, 1.6), (dur * 0.8, 2.1)], ease_io)
    fx, fy = kf(t, [(0, (sx0 + 900 * s, sy0 + 250 * s)), (dur * 0.75, (sx0 + 750 * s, sy0 + 900 * s))], ease_io)
    with look(c, z, fx, fy):
        screen(c, sx0, sy0, s, 1, live=True, under_glow=1.0,
               over=lambda cc: k4_glow(cc, t, prog(t, tp - 0.3, 1.0), 'red'))
    rrect(c, -10, -10, W + 20, H + 20, 0, 'black', 0.25 * prog(t, tp, 1.0))
    if t > t97 - 0.3:
        n = int(97 * ease_out(prog(t, t97 - 0.3, 1.0)))
        sc, al = slam(t, t97 - 0.3)
        c.save(); c.translate(W / 2, 330); c.scale(sc, sc)
        outline_text(c, str(n), 0, 80, 260, 'red', 16, align='center', a=al)
        c.restore()
        tag(c, 'LETTERS NOBODY HAS CRACKED', W / 2, 470, 48, 'cream', 'ink', prog(t, t97 + 0.4, 0.4))


# =====================================================================================
# CHAPTER 4: Ninety-seven letters
# =====================================================================================
def k4_block(c, x, y, cell=54, a=1.0, t=0.0, glowc='red', cols=13):
    """Compact 97-letter block (8 rows) with top-left at (x, y)."""
    glow(c, x + cols * cell / 2, y + 4 * cell, cols * cell * 0.75, glowc, 0.22 * a * (0.8 + 0.2 * math.sin(t * 3)))
    rrect(c, x - 20, y - 20, cols * cell + 40, 8 * cell + 40, 16, COP, a, shadow=True)
    f = font('mono', cell * 0.62, 700)
    for i, ch in enumerate(K4S):
        r_, k = divmod(i, cols)
        c.drawString(ch, x + k * cell + cell * 0.3, y + r_ * cell + cell * 0.75, f, P(LITC, a))


def b33(c, t, dur, ctx):
    tn = cue(ctx, dur, "The NSA's own"); tt = cue(ctx, dur, 'The tools')
    with cam(c, t, dur, (1.0, 1.04)):
        bx, by = 1180, 300
        k4_block(c, bx, by, 46, 1, t)
        # flat frequency chart for K4 vs spiky English
        cnt = [K4S.count(ch) + 1.5 for ch in AZ]
        fp = prog(t, 0.3, max(1.5, tn), lin)
        rrect(c, 120, 200, 900, 380, 16, (30, 40, 44), 0.9)
        text(c, 'ENGLISH', 160, 250, 30, 'sans', 800, 'muted', align='left', shadow=False)
        freq_chart(c, 160, 540, 820, 260, [ENG[ch] for ch in AZ], 0.6, 1, (100, 120, 124), vmax=12.7)
        rrect(c, 120, 620, 900, 380, 16, (30, 40, 44), 0.9)
        text(c, 'PART FOUR', 160, 670, 30, 'sans', 800, 'amber', align='left', shadow=False)
        freq_chart(c, 160, 960, 820, 260, cnt, 1, fp, 'amber', vmax=12.7 / 1.0 * max(cnt) / 6)
        if t > tn + 1.0:
            tag(c, 'almost flat: no giveaways', 570, 600, 40, 'cream', 'red', prog(t, tn + 1.0, 0.4), bga=0.9)
        if t > tt - 0.4:
            # tools thrown at the block and bouncing off
            for k in range(3):
                t0 = tt - 0.4 + k * 0.7
                q = (t - t0) / 1.4
                if q < 0 or q > 1:
                    continue
                hit = 0.45
                if q < hit:
                    u = q / hit; x = lerp(-150, bx - 60, u); y = lerp(800 - k * 150, by + 120 + k * 90, u) - math.sin(u * math.pi) * 150
                else:
                    u = (q - hit) / (1 - hit); x = lerp(bx - 60, bx - 700, u); y = by + 120 + k * 90 + (u * 2.5 - u * u * 0) * 0 + u * u * 900 - u * 400
                ang = q * 720 * (1 if k % 2 else -1)
                c.save(); c.translate(x, y); c.rotate(ang); c.scale(1.7, 1.7)
                if k % 2 == 0:
                    rrect(c, -60, -45, 120, 90, 10, PAPERC, 1)
                    for j in range(5):
                        rrect(c, -48 + j * 20, 30 - (10 + (j * 37 % 5) * 12), 14, 10 + (j * 37 % 5) * 12, 2, 'amber', 1)
                else:
                    rrect(c, -60, -45, 120, 90, 10, (60, 120, 130), 1)
                    for j in range(4):
                        c.drawLine(-40 + j * 26, -36, -40 + j * 26, 36, P('cream', 1, stroke=5))
                c.restore()
                if abs(q - hit) < 0.06:
                    glow(c, bx - 40, by + 120 + k * 90, 120, 'cream', 0.6)


def b34(c, t, dur, ctx):
    tm = cue(ctx, dur, 'Many solvers'); to = cue(ctx, dur, 'But only')
    with cam(c, t, dur, (1.0, 1.05)):
        a1 = win(t, -1, to + 0.2)
        if a1 > 0:
            k4_block(c, W / 2 - 13 * 50 / 2, 300, 50, a1, t)
            sc, al = slam(t, 0.4)
            c.save(); c.translate(W / 2, 500); c.rotate(-10); c.scale(sc * 1.6, sc * 1.6)
            glow(c, 0, 0, 300, 'amber', 0.3 * (0.7 + 0.3 * math.sin(t * 4)))
            f = font('black', 90, 400); w_ = tw('MODIFIED', f)
            rrect(c, -w_ / 2 - 30, -70, w_ + 60, 130, 16, 'ink', al * a1 * 0.7)
            rrect(c, -w_ / 2 - 30, -70, w_ + 60, 130, 16, None, al * a1, stroke=('amber', 10))
            text(c, 'MODIFIED', 0, 32, 90, 'black', 400, 'amber', alpha=al * a1, shadow=False)
            c.restore()
            tag(c, "Sanborn's own changes?", W / 2, 900, 48, 'cream', 'ink', a1 * prog(t, tm, 0.4))
        a2 = prog(t, to, 0.5)
        if a2 > 0:
            rrect(c, 560, 180, 800, 800, 12, (70, 60, 52), a2)
            rrect(c, 600, 220, 720, 760, 8, (96, 84, 72), a2)
            kg = 0.6 + 0.4 * math.sin(t * 3)
            glow(c, 960, 600, 160, 'amber', 0.6 * a2 * kg)
            circle(c, 960, 570, 34, 'amber', a2); poly(c, [(946, 580), (974, 580), (988, 680), (932, 680)], 'amber', a2)
            jig = shake(t, to + 1.5, 8, 0.5) + shake(t, to + 2.5, 8, 0.5)
            c.save(); c.translate(jig, 0)
            padlock(c, 960, 860, 0.8, a2, color='red')
            c.restore()
            figure(c, 330, 990, 480, None, a2, apron=True)
            figure(c, 1590, 990, 480, None, a2, suit=True, tie=True)
            tag(c, 'Sanborn', 330, 1040, 40, 'cream', 'ink', a2)
            tag(c, 'Scheidt', 1590, 1040, 40, 'cream', 'ink', a2)
            tag(c, 'ONLY TWO PEOPLE KNOW HOW', W / 2, 130, 50, 'amber', 'ink', prog(t, to + 0.6, 0.4), name='black', weight=400)


def b35(c, t, dur, ctx):
    tb = cue(ctx, dur, 'Dan Brown'); tw_ = cue(ctx, dur, 'A whole new')
    with cam(c, t, dur, (1.0, 1.05)):
        spin = prog(t, 0.2, 1.4, ease_out)
        c.save(); c.translate(720, 560); c.scale(max(0.05, abs(math.cos((1 - spin) * math.pi * 2))), 1)
        rrect(c, -230, -320, 460, 640, 12, 'black', 0.4)
        rrect(c, -240, -330, 460, 640, 12, (110, 30, 34), 1)
        rrect(c, -240, -330, 40, 640, 8, (80, 20, 24), 1)
        # abstract cover pattern
        for k in range(6):
            c.drawCircle(0, -40, 60 + k * 30, P((160, 60, 50), 0.6, stroke=3))
        poly(c, [(-120, 140), (0, -200), (120, 140)], (180, 80, 60), 0.5)
        hp = prog(t, tb + 1.0, 1.0)
        for k in range(10):
            xx = -180 + (k * 53) % 360; yy = -280 + (k * 97) % 560
            text(c, rletters(1, 800 + k) if k % 2 else ('38\u00b057' if k == 4 else '77\u00b08'), xx, yy, 26, 'mono', 700, 'amber', alpha=hp * (0.5 + 0.5 * math.sin(t * 4 + k)), shadow=False)
            glow(c, xx, yy - 8, 30, 'amber', 0.4 * hp)
        c.restore()
        tag(c, 'a 2003 bestseller', 720, 980, 42, 'cream', 'ink', prog(t, tb, 0.4))
        tag(c, 'hidden Kryptos snippets on the cover', 720, 160, 42, 'amber', 'ink', prog(t, tb + 1.2, 0.4))
        if t > tw_ - 0.3:
            n = int(prog(t, tw_ - 0.3, dur - tw_, lin) * 24)
            for k in range(n):
                r_, col = divmod(k, 6)
                p = prog(t, tw_ - 0.3 + k * (dur - tw_) / 24, 0.4, back)
                figure(c, 1180 + col * 110 + (r_ % 2) * 50, 500 + r_ * 150, 150 * p, None, clamp(p))
            tag(c, 'a new wave of puzzle hunters', 1480, 1000, 42, 'cream', 'ink', prog(t, tw_, 0.4))


def b36(c, t, dur, ctx):
    tc_ = cue(ctx, dur, 'one person'); tf = cue(ctx, dur, 'so he began')
    with cam(c, t, dur, (1.0, 1.05)):
        # inbox tray
        rrect(c, 700, 620, 520, 200, 20, (50, 60, 64), 1, shadow=True)
        rrect(c, 730, 640, 460, 40, 10, (30, 36, 40), 1)
        text(c, 'SANBORN\'S INBOX', 960, 780, 36, 'sans', 800, 'muted', shadow=False)
        gate = prog(t, tf + 0.3, 0.6, ease_in)
        rate = lerp(6, 0.8, prog(t, tf + 0.6, 1.0))
        r = rng(36)
        n = 40
        for k in range(n):
            ph = r.random(); sp = 0.6 + r.random() * 0.6
            q = ((t * rate * 0.12 * sp) + ph) % 1
            st = int((t * rate * 0.12 * sp) + ph)
            if t > tf + 1.0 and (st + k) % 5 != 0:
                continue
            x0_ = -200 if k % 2 == 0 else W + 200
            y0_ = 200 + r.random() * 400
            x = lerp(x0_, 960 + (r.random() - 0.5) * 300, q); y = lerp(y0_, 640, q) - math.sin(q * math.pi) * 200
            if gate > 0.5 and x > 520 and x < 1400 and q > 0.6:
                continue
            if k % 3 == 0 and t > tc_:
                email_icon(c, x, y, 0.45)
            else:
                envelope(c, x, y, 120, 1, rot=q * 360 * (1 if k % 2 else -1) * 0.2)
        # pile
        pile = int(clamp(t / max(1, tf)) * 14)
        for k in range(pile):
            envelope(c, 820 + (k * 47) % 280, 620 - (k // 5) * 26, 110, 1, rot=(k * 23 % 30) - 15)
        if gate > 0:
            gy = lerp(-200, 470, gate)
            rrect(c, 560, gy - 18, 800, 36, 12, 'red', 1)
            for k in range(6):
                rrect(c, 580 + k * 130, gy - 18, 60, 36, 4, 'cream', 1)
            rrect(c, 540, 300, 30, 560, 8, (90, 96, 100), 1)
            c.save(); c.translate(1480, 330); c.rotate(math.sin(t * 2) * 3)
            rrect(c, -110, -70, 220, 140, 16, 'amber', clamp(gate * 2))
            text(c, '$50', 0, 30, 90, 'black', 400, INK, alpha=clamp(gate * 2), shadow=False)
            c.restore()
            tag(c, 'to check an answer', 1480, 470, 36, 'cream', 'ink', clamp(gate * 2))
        if t > tc_:
            tag(c, 'one person \u00b7 about two decades', 960, 150, 46, 'cream', 'ink', prog(t, tc_, 0.4) * win(t, tc_, tf + 0.3))


def k4_scene(c, t, flips, a=1.0, glow_known=0.5, y0=280, title_=None, dim_unknown=0.0, shimmer=0.0):
    rrect(c, K4X0 - 40, y0 - 40, 25 * 66 + 74, 4 * 112 + 40, 20, (18, 26, 30), 0.85 * a, shadow=True)
    k4_strip(c, K4X0, y0, t, a, flips, glow_known, dim_unknown=dim_unknown, shimmer=shimmer)


def flips_for(t, words):
    """words: [(start_pos, len, t0)] -> flips dict"""
    fl = {}
    for s, n, t0 in words:
        for j in range(n):
            fl[s + j] = prog(t, t0 + j * 0.18, 0.4, smooth)
    return fl


def b37(c, t, dur, ctx):
    t20 = cue(ctx, dur, 'In 2010'); tsx = cue(ctx, dur, 'six letters'); tb = cue(ctx, dur, 'decode to BERLIN')
    with cam(c, t, dur, (1.0, 1.04)):
        fl = flips_for(t, [(64, 6, tb - 0.3)])
        k4_scene(c, t, fl, 1, 0.6)
        if t > tsx:
            x1, y1 = k4_xy(64, K4X0, 280); x2, _ = k4_xy(69, K4X0, 280)
            p = prog(t, tsx, 0.5)
            rrect(c, x1 - 36, y1 - 36, x2 - x1 + 72, 72, 10, None, p, stroke=('amber', 5))
            arrow(c, (x1 + x2) / 2, 790, (x1 + x2) / 2, y1 + 110, 'amber', p, 5, p)
            tag(c, 'positions 64\u201369', (x1 + x2) / 2, 830, 40, 'amber', 'ink', p)
        if t > t20 - 0.3:
            calendar(c, 260, 880, 0.6, '20 YEARS', '2010', '', 1, prog(t, t20 - 0.3, 0.6))
        if t > tb + 1.2:
            text(c, 'BERLIN', W / 2 + 330, 990, 110, 'black', 400, 'amber', alpha=prog(t, tb + 1.2, 0.4), track=10)
        text(c, 'THE CLUES', W / 2, 180, 44, 'sans', 800, 'muted', track=8, alpha=prog(t, 0.2, 0.4), shadow=False)


def berlin_wall(c, x, y, w, h, a=1.0, crumble=0.0, t=0.0):
    r = rng(5)
    bw, bh = w / 8, h / 6
    for row in range(6):
        for k in range(8):
            xx = x + k * bw + (bw / 2 if row % 2 else 0); yy = y + row * bh
            if xx + bw > x + w + 1:
                continue
            fall = clamp(crumble * 2.2 - r.random() * 1.2 - (k in (3, 4)) * -0.5)
            if (k in (3, 4, 5) or r.random() < 0.3) and fall > 0:
                dy = fall * fall * 600; rot = fall * 80
            else:
                dy = 0; rot = 0
            c.save(); c.translate(xx + bw / 2, yy + bh / 2 + dy); c.rotate(rot)
            rrect(c, -bw / 2 + 3, -bh / 2 + 3, bw - 6, bh - 6, 4, (180, 176, 168), a * (1 - clamp(dy / 600)))
            c.restore()
    text(c, '1989', x + w / 2, y - 40, 60, 'black', 400, 'cream', alpha=a)


def b38(c, t, dur, ctx):
    tw_ = cue(ctx, dur, 'near the twenty'); tn = cue(ctx, dur, 'he revealed the next'); tbc = cue(ctx, dur, 'Berlin clock.')
    with cam(c, t, dur, (1.0, 1.04)):
        a1 = win(t, -1, tn + 0.2)
        if a1 > 0:
            berlin_wall(c, 560, 300, 800, 480, a1, prog(t, tw_ + 0.5, 2.0, lin), t)
            calendar(c, 1600, 400, 0.7, '25 YEARS ON', '2014', '', a1, prog(t, 0.2, 0.6))
            tag(c, 'fall of the Berlin Wall', 960, 900, 44, 'cream', 'ink', a1 * prog(t, tw_, 0.4))
        a2 = prog(t, tn, 0.4)
        if a2 > 0:
            fl = flips_for(t, [(64, 6, -10), (70, 5, tn + 0.5)])
            k4_scene(c, t, fl, a2, 0.6)
            if t > tbc - 0.3:
                text(c, 'BERLINCLOCK', W / 2, 930, 130, 'black', 400, 'amber', alpha=prog(t, tbc - 0.3, 0.4), track=8)
            tag(c, '2014', W / 2, 200, 56, 'amber', 'ink', a2, name='black', weight=400)


def b39(c, t, dur, ctx):
    tn = cue(ctx, dur, 'came NORTHEAST'); te = cue(ctx, dur, 'EAST.') - 0.3
    with cam(c, t, dur, (1.0, 1.04)):
        fl = flips_for(t, [(64, 11, -10), (26, 9, tn), (22, 4, te)])
        k4_scene(c, t, fl, 1, 0.6)
        tag(c, 'NORTHEAST  \u00b7  Jan 2020', 640, 800, 44, 'amber', 'ink', prog(t, tn, 0.4))
        if t > te:
            tag(c, 'EAST  \u00b7  later in 2020', 1300, 800, 44, 'amber', 'ink', prog(t, te, 0.4))
        if t > te + 1.0:
            text(c, 'EAST NORTHEAST', W / 2, 980, 110, 'black', 400, 'amber', alpha=prog(t, te + 1.0, 0.4), track=6)


def b40(c, t, dur, ctx):
    te = cue(ctx, dur, 'East northeast'); tb = cue(ctx, dur, 'Berlin clock'); ts = cue(ctx, dur, 'And still')
    with cam(c, t, dur, (1.0, 1.04)):
        fl = {p: 1.0 for p in KNOWN}
        k4_scene(c, t, fl, 1, 1.0, y0=260, dim_unknown=prog(t, ts, 0.6), shimmer=prog(t, ts, 0.6))
        n = int(24 * ease_out(prog(t, 0.2, 1.4)))
        text(c, f'{n} / 97', 620, 900, 140, 'black', 400, 'amber')
        text(c, 'letters known', 620, 980, 40, 'sans', 700, 'cream')
        # compass needle to ENE
        cx_, cy_ = 1360, 860
        circle(c, cx_, cy_, 140, (24, 34, 38), 1); c.drawCircle(cx_, cy_, 140, P('muted', 1, stroke=4))
        for k, lab in enumerate('NESW'):
            ang = k * math.pi / 2 - math.pi / 2
            text(c, lab, cx_ + math.cos(ang) * 110, cy_ + math.sin(ang) * 110 + 12, 32, 'sans', 800, 'muted', shadow=False)
        target = math.radians(67.5) - math.pi / 2
        ang = lerp(-math.pi / 2 - 1.5, target, prog(t, te, 1.4, back)) + math.sin(t * 8) * 0.02
        poly(c, [(cx_ + math.cos(ang) * 120, cy_ + math.sin(ang) * 120), (cx_ + math.cos(ang + 2.8) * 30, cy_ + math.sin(ang + 2.8) * 30),
                 (cx_ + math.cos(ang - 2.8) * 30, cy_ + math.sin(ang - 2.8) * 30)], 'red', 1)
        circle(c, cx_, cy_, 12, 'cream', 1)
        tag(c, 'ENE', cx_ + 220, cy_ - 60, 40, 'amber', 'ink', prog(t, te + 0.8, 0.4))
        if t > ts:
            tag(c, '73 STILL UNREADABLE', W / 2, 160, 50, 'cream', 'red', prog(t, ts, 0.4), bga=0.85, name='black', weight=400)


def b41(c, t, dur, ctx):
    ta = cue(ctx, dur, 'he announced'); tt = cue(ctx, dur, 'That announcement'); tw_ = cue(ctx, dur, 'And two writers')
    with cam(c, t, dur, (1.0, 1.05)):
        a1 = win(t, -1, tt + 0.2)
        if a1 > 0:
            calendar(c, 380, 420, 1.0, 'YEAR', '2025', '', a1, prog(t, 0.2, 0.6))
            tag(c, 'Sanborn turns 80', 380, 700, 44, 'cream', 'ink', a1 * prog(t, 0.8, 0.4))
            if t > ta - 0.3:
                p = prog(t, ta - 0.3, 0.5, back)
                envelope(c, 1000, 520, 380 * p, a1, label='K4 ANSWER', sealed=True)
                hit = prog(t, ta + 0.4, 0.25, ease_in)
                gavel(c, 1420, 360, 1.1, lerp(-60, -10, hit), a1 * clamp(p))
                sound_block(c, 1380, 620, 1, a1 * clamp(p))
                tag(c, 'FOR SALE AT AUCTION', 1150, 860, 50, 'amber', 'ink', a1 * prog(t, ta + 0.5, 0.4), name='black', weight=400)
        a2 = prog(t, tt, 0.4)
        if a2 > 0:
            rrect(c, 360, 160, 1200, 800, 16, PAPERC, a2, shadow=True)
            text(c, 'AUCTION ANNOUNCEMENT', W / 2, 250, 44, 'black', 400, INK, alpha=a2, shadow=False)
            for k in range(12):
                y = 320 + k * 50
                w_ = 980 - (k * 137 % 300)
                hl = k == 8
                if hl and t > tw_:
                    rrect(c, 450, y - 20, 1020, 40, 6, 'amber', a2 * prog(t, tw_, 0.3))
                rrect(c, 470, y - 8, w_, 14, 7, (170, 160, 140) if not hl else (120, 100, 80), a2)
            mx = kf(t, [(tt, 600), (tt + 1.2, 1300), (tw_, 900), (tw_ + 0.6, 900)])
            my = kf(t, [(tt, 400), (tt + 1.2, 600), (tw_, 720), (tw_ + 0.6, 720)])
            magnifier(c, mx, my, 90, INK, a2)
            if t > tw_ + 0.4:
                tag(c, 'one tiny detail', 960, 1020, 46, 'cream', 'ink', prog(t, tw_ + 0.4, 0.4))


# =====================================================================================
# CHAPTER 5: The answer in the archive
# =====================================================================================
def b42(c, t, dur, ctx):
    th = cue(ctx, dur, 'and noted'); tk = cue(ctx, dur, 'A novelist'); tw_ = cue(ctx, dur, 'what else')
    with cam(c, t, dur, (1.0, 1.05), ((0, 0), (-40, 0))):
        # browser window
        rrect(c, 140, 140, 1100, 800, 18, (230, 232, 230), 1, shadow=True)
        rrect(c, 140, 140, 1100, 60, 18, (190, 196, 196), 1)
        for k, col in enumerate(('red', 'amber', 'green')):
            circle(c, 180 + k * 34, 170, 10, col, 1)
        rrect(c, 300, 155, 700, 30, 15, (240, 244, 244), 1)
        rrect(c, 190, 240, 380, 300, 8, (176, 120, 80), 1)
        for r_ in range(5):
            text(c, rletters(8, 420 + r_), 380, 300 + r_ * 50, 32, 'mono', 700, LITC, alpha=0.8, shadow=False)
        text(c, 'LOT: Kryptos K4 answer', 610, 290, 40, 'sans', 800, INK, align='left', shadow=False)
        for k in range(4):
            rrect(c, 610, 330 + k * 40, 560 - k * 90, 14, 7, (170, 172, 170), 1)
        for k in range(6):
            y = 600 + k * 50
            if k == 2:
                hp = prog(t, th, 0.4)
                rrect(c, 180, y - 32, 1020, 48, 8, 'amber', 0.9 * hp)
                text(c, '...original coding charts, held at the Smithsonian...', 200, y, 34, 'sans', 700, INK, align='left', shadow=False)
            else:
                rrect(c, 200, y - 14, 900 - (k * 131 % 300), 14, 7, (170, 172, 170), 1)
        # Kobek at laptop
        if t > tk - 0.4:
            p = prog(t, tk - 0.4, 0.6)
            lean = prog(t, tw_ - 0.5, 0.8, ease_io) * 12
            laptop(c, 1560, 900, 0.6, p)
            seated(c, 1420, 900, 300, None, p, lean=lean, arm=10)
            tag(c, 'Jarett Kobek \u00b7 novelist', 1520, 1010, 40, 'cream', 'ink', p)
            if t > tw_:
                fl = 1 if (t - tw_) > 0.6 or int((t - tw_) * 14) % 2 else 0.2
                glow(c, 1440, 470, 140, 'amber', 0.6 * fl)
                circle(c, 1440, 470, 50, LIT, fl)
                rrect(c, 1420, 515, 40, 30, 6, (150, 150, 150), 1)
                tag(c, 'what else is in there?', 1480, 360, 40, 'amber', 'ink', prog(t, tw_ + 0.3, 0.4))


def archive_building(c, x, y, w=600, a=1.0):
    h = w * 0.55
    poly(c, [(x - w / 2 - 30, y - h), (x, y - h - w * 0.22), (x + w / 2 + 30, y - h)], (210, 204, 190), a)
    rrect(c, x - w / 2 - 20, y - h, w + 40, 26, 4, (196, 190, 176), a)
    for k in range(6):
        column(c, x - w / 2 + 40 + k * (w - 80) / 5, y - 30, h - 30, 36, (230, 224, 210), a)
    rrect(c, x - w / 2 - 40, y - 30, w + 80, 30, 4, (196, 190, 176), a)
    rrect(c, x - 50, y - 160, 100, 130, 6, (60, 50, 40), a)


def b43(c, t, dur, ctx):
    tn = cue(ctx, dur, 'Not sure'); td = cue(ctx, dur, 'he donated')
    with cam(c, t, dur, (1.0, 1.05)):
        a1 = win(t, -1, tn + 0.3)
        if a1 > 0:
            # hospital silhouette
            rrect(c, 520, 640, 760, 70, 14, (210, 214, 216), a1)
            rrect(c, 520, 600, 160, 60, 20, 'cream', a1)
            rrect(c, 540, 710, 20, 160, 4, (150, 150, 150), a1); rrect(c, 1240, 710, 20, 160, 4, (150, 150, 150), a1)
            rrect(c, 700, 590, 520, 70, 30, FIG, a1); circle(c, 640, 590, 40, FIG, a1)
            c.drawLine(1400, 300, 1400, 870, P((150, 150, 150), a1, stroke=6))
            rrect(c, 1360, 300, 80, 110, 20, (200, 230, 240), a1 * 0.8)
            rrect(c, 1480, 380, 260, 180, 12, (30, 36, 40), a1)
            pts = [(1500 + k * 10, 470 - (60 if (k + int(t * 10)) % 12 == 0 else 0)) for k in range(23)]
            polyline(c, pts, (120, 255, 170), a1, 4)
            tag(c, 'treated for metastatic cancer', 960, 980, 46, 'cream', 'ink', a1 * prog(t, 0.3, 0.4))
        a2 = prog(t, tn, 0.5)
        if a2 > 0:
            tt = t - tn
            figure(c, 300, 900, 380, None, a2, apron=True, arm=-20 + 30 * math.sin(tt * 8))
            rrect(c, 420, 760, 260, 30, 6, (60, 64, 66), a2)
            # conveyor
            rrect(c, 420, 800, 1100, 30, 15, (70, 76, 80), a2)
            for k in range(14):
                circle(c, 440 + k * 78, 815, 12, (110, 116, 120), a2)
            for k in range(5):
                q = (tt * 0.35 + k / 5) % 1
                bx = lerp(560, 1450, q)
                archive_box(c, bx, 800, 150, a2 * (1 - clamp((q - 0.85) * 7)))
                for j in range(3):
                    rrect(c, bx - 50 + j * 30, 800 - 93 - 20 - j * 6, 24, 30, 2, PAPERC, a2 * (1 - clamp((q - 0.85) * 7)))
            archive_building(c, 1620, 840, 460, a2)
            if t > td:
                tag(c, 'Archives of American Art', 1620, 950, 40, 'amber', 'ink', prog(t, td, 0.4))
                tag(c, 'Smithsonian', 1620, 1020, 34, 'cream', 'ink', prog(t, td + 0.3, 0.4))


def b44(c, t, dur, ctx):
    with cam(c, t, dur, (1.0, 1.04)):
        floating_papers(c, t, 0.18, 12)
        quote_card(c, t, 'I was not sure how long I would be around and I hastily gathered all of my papers together.',
                   'Jim Sanborn, to The New York Times', y=430, size=70, t0=0.1, rv=dur * 0.7, maxw=1300)


def b45(c, t, dur, ctx):
    tb = cue(ctx, dur, 'Byrne photographed'); ts = cue(ctx, dur, 'and sent')
    a1 = win(t, -1, tb + 0.3)
    if a1 > 0:
        z = kf(t, [(0, 1.0), (tb, 2.6)], ease_io)
        cf = kf(t, [(0, (0.5, 0.5)), (tb, DC)], ease_io)
        to = umap(c, cf[0], cf[1], z, a1)
        x, y = to(*DC)
        pin(c, x, y, t, 'Washington, D.C.', a1, 0.6)
        tag(c, 'Richard Byrne, writer', x, y + 120, 40, 'amber', 'ink', a1 * prog(t, 1.0, 0.4))
        tag(c, 'Kobek asks a friend to pull the file', W / 2, 160, 46, 'cream', 'ink', a1 * prog(t, 0.3, 0.4))
    a2 = prog(t, tb, 0.5)
    if a2 > 0:
        tt = t - tb
        with cam(c, tt, dur - tb, (1.0, 1.05)):
            glow(c, 700, 600, 600, 'amber', 0.2 * a2)
            table(c, 700, 760, 700, a2)
            seated(c, 560, 760, 320, None, a2, arm=30 + 20 * math.sin(tt * 3))
            archive_box(c, 900, 760, 200, a2, lid=1.0)
            for k in range(3):
                pq = (tt * 0.7 + k / 3) % 1
                rrect(c, 640 + k * 40, 740 - pq * 120, 150, 20, 3, PAPERC, a2)
            for k in range(4):
                fp = (tt - 0.5 - k * 0.8)
                if fp > 0 and fp < 0.3:
                    glow(c, 760, 560, 260, 'white', 0.7 * (1 - fp / 0.3) * a2)
                if fp > 0.2:
                    q = clamp((fp - 0.2) / 1.6)
                    x = lerp(760, 1600, ease_io(q)); y = lerp(560, 600, q) - math.sin(q * math.pi) * 250
                    c.save(); c.translate(x, y); c.rotate(q * 30 - 10)
                    rrect(c, -70, -55, 140, 110, 6, 'cream', a2 * (1 - clamp((q - 0.9) * 10)))
                    rrect(c, -58, -44, 116, 76, 4, (160, 150, 130), a2 * (1 - clamp((q - 0.9) * 10)))
                    c.restore()
            pt = P('cream', a2 * 0.6, stroke=4); pt.setPathEffect(skia.DashPathEffect.Make([16, 12], -tt * 40))
            pa = skia.Path(); pa.moveTo(760, 560); pa.quadTo(1180, 300, 1600, 600); c.drawPath(pa, pt)
            laptop(c, 1620, 840, 0.55, a2)
            tag(c, 'Kobek', 1620, 940, 40, 'cream', 'ink', a2)
            tag(c, 'reading room', 700, 1020, 40, 'cream', 'ink', a2)


def strip(c, x, y, w, s, a=1.0, rot=0.0, sharp=None, blur=6, size=34, t=0.0):
    """Taped paper strip with mostly blurred text; `sharp` text is crisp and glowing."""
    c.save(); c.translate(x, y); c.rotate(rot)
    edge = [(-w / 2 + (k % 2) * 6, -30 + k * 6) for k in range(11)]
    pa = path([(-w / 2, -30), (w / 2, -30)] + [(w / 2 - (k % 2) * 6, -30 + k * 6) for k in range(11)] + [(-w / 2, 30)] + edge[::-1])
    c.drawPath(pa, P('black', a * 0.35, blur=8))
    c.drawPath(pa, P(PAPERC, a))
    rrect(c, -w / 2 - 20, -36, 50, 72, 4, (230, 220, 170), a * 0.55)
    rrect(c, w / 2 - 30, -36, 50, 72, 4, (230, 220, 170), a * 0.55)
    if sharp:
        glow(c, 0, -10, w * 0.55, 'amber', 0.45 * a)
        text(c, sharp, 0, 13, size * 1.25, 'mono', 700, (190, 90, 10), alpha=a, shadow=False)
    else:
        blurred_line(c, s, 0, 12, size, (80, 70, 60), a, blur, align='center')
    c.restore()


STRIPS = [(560, 300, 640, -4, None), (1300, 280, 600, 5, None), (720, 430, 700, 3, 'BERLIN CLOCK'), (1360, 450, 560, -6, None),
          (600, 590, 560, -2, None), (1240, 620, 720, 4, 'EAST NORTHEAST'), (760, 760, 640, 6, None), (1380, 790, 560, -3, None)]


def b46(c, t, dur, ctx):
    tw_ = cue(ctx, dur, 'words everyone')
    with cam(c, t, dur, (1.0, 1.06)):
        rrect(c, 220, 180, 1480, 760, 8, (200, 190, 168), prog(t, 0.1, 0.4), shadow=True)
        for k, (x, y, w_, rot, sharp) in enumerate(STRIPS):
            p = prog(t, 0.2 + k * 0.35, 0.8, ease_out)
            if p <= 0:
                continue
            sx = lerp(x + (300 if k % 2 else -300), x, p); sy = lerp(y - 500, y, p)
            sh_ = sharp if t > tw_ + (0 if k == 2 else 0.6) else None
            strip(c, sx, sy, w_, rletters(16, 460 + k), 1, rot * p + (1 - p) * 30, sh_)
        if t > tw_:
            tag(c, 'the rest: blurred on purpose', W / 2, 1010, 42, 'cream', 'ink', prog(t, tw_ + 1.0, 0.4))
        tag(c, "photos of Sanborn's file", W / 2, 130, 44, 'cream', 'ink', prog(t, 0.2, 0.4))


def scissors(c, x, y, s=1.0, a=1.0, open_=0.5):
    c.save(); c.translate(x, y); c.scale(s, s)
    for sg in (-1, 1):
        c.save(); c.rotate(sg * open_ * 18)
        poly(c, [(0, -6), (150, -2), (150, 2), (0, 6)], (190, 196, 200), a)
        c.drawCircle(-50, sg * 26, 24, P('red', a, stroke=10))
        c.drawLine(-30, sg * 18, 0, 0, P('red', a, stroke=10))
        c.restore()
    circle(c, 0, 0, 6, INK, a)
    c.restore()


def b47(c, t, dur, ctx):
    tc_ = cue(ctx, dur, 'to show the CIA'); tcut = cue(ctx, dur, 'He had cut')
    with cam(c, t, dur, (1.0, 1.04)):
        calendar(c, 230, 260, 0.6, 'YEAR', '1990', '', 1, prog(t, 0.1, 0.5))
        cut = prog(t, tcut - 0.6, 1.4, lin)
        shuf = prog(t, tcut + 1.0, 1.4, ease_io)
        order = [3, 0, 4, 1, 5, 2]
        for k in range(6):
            y0_ = 330 + k * 80
            y1_ = 330 + order.index(k) * 80
            sep = cut * 14 * (k - 2.5)
            y = lerp(y0_ + sep, y1_, shuf)
            x = 960 + math.sin(shuf * math.pi) * (120 if k % 2 else -120)
            rrect(c, x - 380, y - 34, 760, 68, 2, PAPERC, 1, shadow=k == 0)
            blurred_line(c, rletters(22, 470 + k), x, y + 12, 34, (80, 70, 60), 1, 5, align='center')
            if shuf >= 1:
                rrect(c, x - 400, y - 20, 40, 40, 3, (230, 220, 170), 0.7)
                rrect(c, x + 360, y - 20, 40, 40, 3, (230, 220, 170), 0.7)
        if 0 < cut < 1:
            sy = 330 + 40 + int(cut * 5) * 80
            sx = lerp(560, 1360, (cut * 5) % 1)
            scissors(c, sx, sy, 0.9, 1, 0.3 + 0.3 * abs(math.sin(t * 12)))
        if t > tc_:
            ep = prog(t, tc_, 0.5, back)
            eagle_seal(c, 1650, 500, 110 * ep, clamp(ep))
            nod = math.sin(max(0, t - tc_ - 0.6) * 6) * 6 * clamp(t - tc_ - 0.6)
            tag(c, 'approved: not offensive', 1650, 680 + nod, 36, 'cream', (40, 120, 60), prog(t, tc_ + 0.6, 0.4), bga=0.9)
        tag(c, 'copies of 1990 pages', 960, 1010, 44, 'cream', 'ink', prog(t, 0.3, 0.4))


def b48(c, t, dur, ctx):
    tsep = cue(ctx, dur, 'On September'); tconf = cue(ctx, dur, 'He confirmed')
    with cam(c, t, dur, (1.0, 1.04)):
        text(c, 'STRIPS  +  CLUES', W / 2, 160, 60, 'black', 400, 'cream', alpha=prog(t, 0.1, 0.4) * (1 - prog(t, 2.6, 0.4)))
        snap = prog(t, 0.4, 2.2, ease_io)
        for k in range(6):
            x0_ = 380 + (k * 271) % 1100; y0_ = 300 + k * 85
            x1_ = 120 + k * 280; y1_ = 440
            x = lerp(x0_, x1_ + 140, snap); y = lerp(y0_, y1_, snap)
            rot = (1 - snap) * ((k * 37 % 14) - 7)
            c.save(); c.translate(x, y); c.rotate(rot)
            rrect(c, -138, -50, 276, 100, 3, PAPERC, 1, shadow=True)
            blurred_line(c, rletters(8, 480 + k), 0, 16, 46, (80, 70, 60), 1, 8, align='center')
            c.restore()
        for j, (lab, sx_, sy_) in enumerate((('EAST NORTHEAST', 1500, 800), ('BERLIN CLOCK', 420, 820))):
            q = prog(t, 0.5 + j * 0.4, 0.5, back) * (1 - snap)
            if q > 0.01:
                tag(c, lab, sx_, sy_, 48, INK, 'amber', clamp(q), bga=1.0)
                arrow(c, sx_, sy_ - 70, lerp(sx_, W / 2, 0.4), sy_ - 230, 'amber', clamp(q) * 0.7, 5, clamp(q))
        if snap >= 1:
            glow(c, W / 2, 440, 900, 'amber', 0.22)
            tag(c, 'the full message of part four (kept secret)', W / 2, 590, 42, 'cream', 'ink', prog(t, 2.7, 0.4))
        if t > tsep - 0.3:
            p = prog(t, tsep - 0.3, 1.2, ease_in)
            x = lerp(500, 2100, p); y = lerp(820, 640, p)
            email_icon(c, x, y, 1.2)
            for k in range(4):
                c.drawLine(x - 160 - k * 50, y - 30 + k * 20, x - 220 - k * 70, y - 30 + k * 20, P('cream', 0.4 * (1 - p), stroke=4))
            tag(c, 'September 3, 2025', 500, 960, 50, 'amber', 'ink', prog(t, tsep - 0.3, 0.4))
        if t > tconf - 0.3:
            p = prog(t, tconf - 0.3, 0.5, back)
            c.save(); c.translate(1400, 820); c.scale(p * 1.2, p * 1.2)
            rrect(c, -300, -90, 600, 180, 50, 'cream', 1, shadow=True)
            poly(c, [(200, 70), (290, 150), (150, 85)], 'cream', 1)
            circle(c, -190, 0, 55, (40, 140, 70), 1)
            check(c, -190, 0, 55, 'white', 1, prog(t, tconf, 0.4))
            text(c, 'Correct.', 60, 22, 64, 'serif', 400, INK, shadow=False)
            c.restore()
            tag(c, 'Sanborn', 1400, 1010, 40, 'cream', 'ink', prog(t, tconf, 0.4))


def server_rack(c, x, y, w=200, h=560, a=1.0, t=0.0, seed=0):
    rrect(c, x, y, w, h, 10, (34, 40, 44), a)
    for k in range(int(h / 50)):
        rrect(c, x + 14, y + 14 + k * 50, w - 28, 38, 4, (50, 58, 62), a)
        for j in range(4):
            on = (int(t * 8) + k * 3 + j * 5 + seed) % 7 < 3
            circle(c, x + w - 40 - j * 18, y + 33 + k * 50, 4, (120, 255, 170) if on else (40, 80, 60), a)


def b49(c, t, dur, ctx):
    tc_ = cue(ctx, dur, 'Thirty-five years'); tp = cue(ctx, dur, 'and the answer')
    with cam(c, t, dur, (1.0, 1.04)):
        p = prog(t, 0.2, 0.6)
        for k in range(4):
            server_rack(c, 90 + k * 200, 300, 170, 600, p, t, k)
        for k in range(5):
            rrect(c, 120 + k * 30, 260 - k * 10, 700, 30, 3, PAPERC, p * 0.6)
        tag(c, 'computers \u00b7 spies \u00b7 mathematicians', 480, 1000, 40, 'cream', 'ink', p)
        line(c, 960, 160, 960, 1000, 'muted', 0.5, 3)
        shelf(c, 1060, 720, 760, 1, seed=49)
        sp = prog(t, tp, 0.6)
        if sp > 0:
            pa = path([(1420, 0), (1500, 0), (1650, 760), (1270, 760)])
            pp = skia.Paint(AntiAlias=True)
            pp.setShader(skia.GradientShader.MakeLinear([(0, 0), (0, 760)], [C(LIT, 0.05 * sp), C(LIT, 0.45 * sp)]))
            c.drawPath(pa, pp)
        archive_box(c, 1460, 720, 300, 1, light=sp * 0.4, label='SANBORN')
        tag(c, 'a public archive', 1440, 1000, 46, 'amber', 'ink', prog(t, tp + 0.4, 0.4))
        n = int(35 * ease_out(prog(t, tc_, 1.2)))
        text(c, f'{n} YEARS', 480, 180, 90, 'black', 400, 'cream', alpha=prog(t, tc_, 0.4))


def b50(c, t, dur, ctx):
    tw_ = cue(ctx, dur, 'They had the words'); tm = cue(ctx, dur, 'They did not')
    with cam(c, t, dur, (1.0, 1.05)):
        text(c, "HERE'S THE CATCH", W / 2, 150, 60, 'black', 400, 'cream', alpha=prog(t, 0.1, 0.4))
        blurred_line(c, rletters(30, 500), W / 2, 330, 56, LITC, prog(t, 0.3, 0.5), 9, align='center')
        if t > tw_:
            circle(c, 1640, 312, 40, (40, 140, 70), prog(t, tw_, 0.3))
            check(c, 1640, 312, 44, 'white', 1, prog(t, tw_ + 0.1, 0.4))
            tag(c, 'THE WORDS', 280, 330, 40, 'cream', 'ink', prog(t, tw_, 0.4))
        bp = prog(t, min(tm - 0.4, 1.4), 0.6, back)
        if bp > 0:
            jig = shake(t, tm + 0.6, 10, 0.5) + shake(t, tm + 1.6, 10, 0.5) + shake(t, tm + 2.6, 10, 0.5)
            c.save(); c.translate(W / 2, 760); c.scale(bp, bp)
            rrect(c, -330, -160, 660, 320, 20, (70, 60, 52), 1, shadow=True)
            rrect(c, -330, -160, 660, 70, 20, (90, 78, 66), 1)
            text(c, 'METHOD', 0, 70, 90, 'black', 400, (150, 130, 110), shadow=False)
            c.save(); c.translate(jig, 0)
            padlock(c, 0, -110, 0.7, 1, color='red')
            c.restore()
            c.restore()
            cross(c, 1640, 760, 80, 'red', 1, prog(t, tm + 0.4, 0.4))


def b51(c, t, dur, ctx):
    tb = cue(ctx, dur, 'Byrne said')
    with cam(c, t, dur, (1.0, 1.04)):
        p1 = prog(t, 0.1, 0.5) * (1 - 0.5 * prog(t, tb, 0.5))
        rrect(c, 160, 150, 1600, 330, 24, (24, 34, 38), p1, shadow=True)
        text(c, '\u201CThere\'s no way on earth that this is a cryptographic solve.\u201D', W / 2, 270, 58, 'serif', 400, 'cream', alpha=p1,
             maxw=1450, reveal=prog(t, 0.2, max(1.0, tb * 0.7), lin))
        text(c, '\u2014 Jarett Kobek', W / 2, 430, 38, 'sans', 700, 'muted', alpha=p1 * prog(t, 1.2, 0.4))
        p2 = prog(t, tb, 0.5)
        if p2 > 0:
            y = lerp(700, 560, ease_out(p2))
            rrect(c, 160, y, 1600, 330, 24, (24, 34, 38), p2, shadow=True)
            text(c, '\u201CYou absolutely had to have the clues the artist had provided.\u201D', W / 2, y + 120, 58, 'serif', 400, 'cream', alpha=p2,
                 maxw=1450, reveal=prog(t, tb + 0.2, max(1.0, (dur - tb) * 0.6), lin))
            text(c, '\u2014 Richard Byrne', W / 2, y + 280, 38, 'sans', 700, 'muted', alpha=p2 * prog(t, tb + 1.0, 0.4))
        tag(c, 'discovered, not deciphered', W / 2, 1010, 44, 'amber', 'ink', prog(t, dur - 2.0, 0.4))


def b52(c, t, dur, ctx):
    tt = cue(ctx, dur, 'they discovered it'); tn = cue(ctx, dur, 'They did not decipher'); tk = cue(ctx, dur, 'They do not have')
    with cam(c, t, dur, (1.0, 1.04)):
        text(c, 'JIM SANBORN', W / 2, 160, 40, 'sans', 800, 'muted', track=6, alpha=prog(t, 0.1, 0.4), shadow=False)
        figure(c, W / 2, 1080, 420, None, prog(t, 0.2, 0.5) * (1 - prog(t, tt - 0.3, 0.4)), apron=True)
        text(c, '\u201CThe important distinction\u2026\u201D', W / 2, 260, 56, 'serif', 400, 'cream', alpha=prog(t, 0.2, 0.5))
        d1 = prog(t, tt, 0.4, back)
        if d1 > 0:
            c.save(); c.translate(500, 560); c.scale(d1, d1)
            outline_text(c, 'DISCOVERED', 0, 40, 96, (126, 201, 140), 10, align='center')
            c.restore()
        d2 = prog(t, tn, 0.4, back)
        if d2 > 0:
            c.save(); c.translate(1420, 560); c.scale(d2, d2)
            outline_text(c, 'DECIPHERED', 0, 40, 96, (150, 150, 150), 10, align='center')
            c.restore()
            line(c, 1090, 600, 1750, 520, 'red', 1, 14, prog(t, tn + 0.4, 0.3))
        sl = prog(t, tn + 0.2, 0.3, ease_in)
        if sl > 0:
            line(c, 960 + 40, 380, 960 - 40, 760, 'cream', 1, 8, sl)
            flash(c, t, tn + 0.5, 0.2)
        if t > tk:
            padlock(c, W / 2, 920, 0.55, prog(t, tk, 0.4), color='red')
            tag(c, '"They do not have the key."', W / 2, 1030, 44, 'cream', 'ink', prog(t, tk, 0.4))


def b53(c, t, dur, ctx):
    tn = cue(ctx, dur, 'He asked the two'); tr = cue(ctx, dur, 'They refused'); tp = cue(ctx, dur, 'But they promised')
    with cam(c, t, dur, (1.0, 1.04)):
        a1 = 1 - 0.0 * t
        archive_box(c, 400, 760, 340, 1)
        chp = prog(t, 0.4, 1.0, ease_io)
        if chp > 0:
            for k, ang in enumerate((-18, 18)):
                c.save(); c.translate(400, 650); c.rotate(ang)
                n = int(chp * 13)
                for j in range(n):
                    xx = -300 + j * 44
                    c.drawOval(skia.Rect(xx - 22, -12, xx + 22, 12), P((170, 176, 180), 1, stroke=7))
                c.restore()
        sp = prog(t, 1.4, 0.4, back)
        if sp > 0:
            c.save(); c.translate(400, 650); c.scale(sp, sp)
            circle(c, 0, 0, 80, 'red', 1); circle(c, 0, 0, 66, shade(PAL['red'], 0.8), 1)
            text(c, '2075', 0, 16, 46, 'black', 400, 'cream', shadow=False)
            c.restore()
            tag(c, 'sealed until 2075', 400, 900, 44, 'amber', 'ink', clamp(sp))
        if t > tn - 0.3:
            for k in range(2):
                figure(c, 1420 + k * 200, 960, 420, None, 1, arm=(10 if t > tr else None))
            push = prog(t, tn, 0.8, ease_out) - prog(t, tr, 0.6, ease_in) * 1.3
            cx_ = lerp(900, 1240, clamp(push)) if push >= 0 else lerp(900, 1240, 0) + push * 300
            c.save(); c.translate(cx_, 640); c.rotate(-6)
            rrect(c, -110, -140, 220, 280, 6, PAPERC, 1, shadow=True)
            text(c, 'NDA', 0, -80, 50, 'black', 400, INK, shadow=False)
            for j in range(6):
                rrect(c, -80, -40 + j * 26, 160 - (j * 37 % 50), 10, 5, (170, 160, 140), 1)
            c.restore()
            if t > tr:
                tag(c, 'refused', 1520, 1030, 44, 'cream', 'red', prog(t, tr, 0.4), bga=0.85)
        if t > tp:
            for k in range(2):
                hx, hy = 1420 + k * 200, 960 - 420 * 0.38 - 420 * 0.4 - 420 * 0.105 * 1.25
                pp = prog(t, tp + k * 0.2, 0.4)
                c.save(); c.translate(hx + 50, hy - 80); c.scale(pp, pp)
                rrect(c, -60, -36, 120, 64, 30, 'cream', 1)
                poly(c, [(-30, 22), (-50, 50), (-6, 26)], 'cream', 1)
                text(c, 'shh', 0, 12, 38, 'serif', 400, INK, shadow=False)
                c.restore()
            tag(c, "but they won't publish it", 1520, 230, 44, 'amber', 'ink', prog(t, tp, 0.4))


def b54(c, t, dur, ctx):
    ta = cue(ctx, dur, 'And the sale')
    with cam(c, t, dur, (1.0, 1.05)):
        wob = math.sin(t * 5) * 18 * prog(t, ta, 0.6) + math.sin(t * 13) * 4 * prog(t, ta, 0.6)
        drop = prog(t, ta + 1.5, 1.0) * 60
        c.save(); c.translate(1300, 520 + drop); c.rotate(wob + t * 20 * prog(t, ta, 0.5))
        price_tag(c, 0, 0, 1.2, '$ ???', 1, 0)
        c.restore()
        p = prog(t, 0.2, 0.7, ease_out)
        c.save(); c.translate(lerp(-400, 620, p), 560); c.rotate(lerp(-30, -5, p))
        rrect(c, -260, -330, 520, 660, 8, PAPERC, 1, shadow=True)
        text(c, 'LEGAL NOTICE', 0, -240, 44, 'black', 400, INK, shadow=False)
        for j in range(9):
            rrect(c, -200, -170 + j * 44, 400 - (j * 53 % 120), 12, 6, (170, 160, 140), 1)
        gavel(c, 120, 230, 0.6, -30, 1)
        c.restore()
        tag(c, "the auction house's lawyers", 620, 980, 42, 'cream', 'ink', prog(t, 0.5, 0.4))
        if t > ta:
            tag(c, 'the only copy?', 1300, 820, 46, 'amber', 'ink', prog(t, ta + 0.5, 0.4))


# =====================================================================================
# CHAPTER 6: The million-dollar secret
# =====================================================================================
def crate(c, x, y, w=420, a=1.0):
    h = w * 0.55
    rrect(c, x - w / 2, y - h, w, h, 8, (150, 110, 64), a, shadow=True)
    for k in range(3):
        c.drawLine(x - w / 2, y - h + 20 + k * h / 3, x + w / 2, y - h + 20 + k * h / 3, P((110, 78, 44), a, stroke=4))
    c.drawLine(x - w / 2 + 10, y - h + 10, x + w / 2 - 10, y - 10, P((120, 86, 50), a, stroke=12))


def b55(c, t, dur, ctx):
    tn = cue(ctx, dur, 'Now someone else'); ts = cue(ctx, dur, 'So the auction')
    with cam(c, t, dur, (1.0, 1.04)):
        rp = prog(t, 0.2, 0.5)
        text(c, '$300,000 \u2013 $500,000', W / 2, 220, 100, 'black', 400, 'amber', alpha=rp * (1 - 0.6 * prog(t, ts, 0.5)))
        text(c, 'EXPECTED PRICE', W / 2, 290, 34, 'sans', 800, 'muted', track=6, alpha=rp, shadow=False)
        ex = prog(t, ts + 0.3, 1.0, ease_io)
        if ex < 1:
            envelope(c, 760, 620, 340, 1 - ex, label='K4 ANSWER', sealed=True)
        if t > tn:
            p = prog(t, tn, 0.5, back)
            figure(c, 1300, 920, 380 * p, None, clamp(p) * (1 - ex))
            qmark(c, 1300, 450, 140 * p, 'red', clamp(p) * (1 - ex))
            tag(c, 'someone else knows', 1300, 990, 40, 'cream', 'red', clamp(p) * (1 - ex), bga=0.85)
        if ex > 0:
            c.save(); c.translate(960, 900); c.scale(lerp(0.3, 1, ex), lerp(0.3, 1, ex))
            crate(c, 0, 0, 640, ex)
            for k in range(5):
                rrect(c, -260 + k * 110, -420 + (k % 2) * 30, 90, 120, 4, PAPERC if k % 2 else (176, 120, 80), ex)
            c.restore()
            tag(c, "Sanborn's ENTIRE archive", 960, 1010, 46, 'amber', 'ink', prog(t, ts + 1.0, 0.4))


def b56(c, t, dur, ctx):
    items = [('handwritten plaintext', 'K4 plaintext'), ('original coding system', 'coding system'), ('charts for the first', 'K1\u2013K3 charts'),
             ('unpublished alternate', 'K5 (sealed)'), ('private afternoon', 'an afternoon with Sanborn')]
    with cam(c, t, dur, (1.0, 1.04)):
        crate(c, 960, 1150, 520, 1)
        for k, (ph, lab) in enumerate(items):
            t0 = cue(ctx, dur, ph) - 0.3
            p = prog(t, t0, 0.8, ease_io)
            if p <= 0:
                continue
            tx, ty = 260 + k * 350, 520
            x = lerp(960, tx, p); y = lerp(900, ty, p) - math.sin(p * math.pi) * 200
            # plinth
            rrect(c, tx - 130, 660, 260, 30, 6, (60, 70, 74), clamp(p * 2))
            glow(c, tx, ty, 170, 'amber', 0.15 * p)
            if k == 0:
                rrect(c, x - 100, y - 130, 200, 260, 6, PAPERC, 1)
                for j in range(6):
                    blurred_line(c, rletters(9, 560 + j), x, y - 80 + j * 36, 26, (60, 50, 40), 1, 5, align='center')
            elif k == 1:
                cipher_chart(c, x, y, 230, 230, 1, seed=3)
            elif k == 2:
                for j in range(3):
                    cipher_chart(c, x - 60 + j * 60, y - 20 + j * 20, 130, 150, 1, seed=j * 4, rot=-8 + j * 8)
            elif k == 3:
                envelope(c, x, y, 220, 1, label='K5', sealed=True)
            else:
                calendar(c, x - 30, y, 0.55, 'PRIVATE', 'PM', '', 1)
                clock_icon(c, x + 70, y + 80, 50, 1, 2.0, 0.5)
            tag(c, lab, tx, 760, 32, 'cream', 'ink', clamp(p * 2 - 1))
        text(c, 'WHAT WAS IN THE LOT', W / 2, 160, 50, 'black', 400, 'cream', alpha=prog(t, 0.1, 0.4))


def b57(c, t, dur, ctx):
    tw_ = cue(ctx, dur, 'The winning price'); tb = cue(ctx, dur, 'The buyer was')
    with cam(c, t, dur, (1.0, 1.05)):
        a1 = win(t, -1, tw_ + 0.6)
        if a1 > 0:
            secs = max(0, int((tw_ - 0.4 - t) * 3))
            text(c, f'00:00:{secs:02d}', W / 2, 330, 150, 'mono', 700, 'red' if secs < 4 else 'cream', alpha=a1)
            calendar(c, 400, 640, 0.8, 'NOVEMBER', '20', '2025', a1, prog(t, 0.2, 0.6))
            tag(c, 'bidding closes', W / 2, 430, 44, 'cream', 'ink', a1)
            hit = prog(t, tw_ - 0.5, 0.2, ease_in)
            gavel(c, 1450, 520, 1.3, lerp(-70, -5, hit), a1)
            sound_block(c, 1390, 830, 1.2, a1)
            if hit >= 1:
                flash(c, t, tw_ - 0.3, 0.3)
        a2 = prog(t, tw_, 0.3)
        if a2 > 0:
            v = 962500 * ease_out(prog(t, tw_, 1.8))
            sh_ = shake(t, tw_ + 1.8, 14, 0.4)
            glow(c, W / 2, 460, 700, 'amber', 0.25 * a2)
            outline_text(c, f'${v:,.0f}', W / 2 + sh_, 520, 210, 'amber', 14, align='center', a=a2)
            text(c, "including the buyer's premium", W / 2, 610, 40, 'sans', 700, 'cream', alpha=a2 * prog(t, tw_ + 1.5, 0.4))
            if t > tb:
                p = prog(t, tb, 0.5, back)
                figure(c, W / 2, 1060, 360 * p, (30, 40, 44), clamp(p), hat=True)
                qmark(c, W / 2, 735, 90 * p, 'amber', clamp(p))
                tag(c, 'ANONYMOUS BUYER', W / 2 + 330, 900, 42, 'cream', 'ink', clamp(p))


def firm_icon(c, x, y, s=1.0, a=1.0):
    rrect(c, x - 140 * s, y - 360 * s, 280 * s, 360 * s, 10 * s, (60, 90, 100), a, shadow=True)
    for r_ in range(6):
        for k in range(4):
            rrect(c, x - 115 * s + k * 62 * s, y - 335 * s + r_ * 54 * s, 44 * s, 34 * s, 4 * s, (150, 200, 210) if (r_ + k) % 3 else 'amber', a)
    rrect(c, x - 34 * s, y - 70 * s, 68 * s, 70 * s, 6 * s, (30, 40, 44), a)


def b58(c, t, dur, ctx):
    tp = cue(ctx, dur, 'It was Paradigm'); ts = cue(ctx, dur, 'And they made'); tn = cue(ctx, dur, 'they had not')
    with cam(c, t, dur, (1.0, 1.05)):
        calendar(c, 300, 300, 0.75, 'JUNE', '2026', '', 1, prog(t, 0.1, 0.6))
        tag(c, 'seven months later', 300, 520, 38, 'cream', 'ink', prog(t, 0.5, 0.4))
        rev = prog(t, tp - 0.2, 0.8, ease_io)
        if rev < 1:
            figure(c, 900, 960, 460, (30, 40, 44), 1 - rev, hat=True)
            qmark(c, 900, lerp(560, 200, rev), 140, 'amber', 1 - rev)
        if rev > 0:
            firm_icon(c, 900, 960, 1.4 * ease_out(rev), rev)
            tag(c, 'Paradigm', 900, 1030, 50, 'amber', 'ink', rev, name='black', weight=400)
            tag(c, 'a crypto investment firm', 900, 380, 40, 'cream', 'ink', prog(t, tp + 0.8, 0.4))
        if t > ts:
            p = prog(t, ts, 0.5, back)
            envelope(c, 1500, 620, 340 * p, clamp(p), label='K4 ANSWER', sealed=True)
            if t > tn:
                stamp(c, 'UNOPENED', 1500, 820, t, tn, 50, (126, 201, 140), -6)


def b59(c, t, dur, ctx):
    tl = cue(ctx, dur, 'Sanborn typed'); tf = cue(ctx, dur, 'It was turned'); tw_ = cue(ctx, dur, 'Then the laptop')
    with cam(c, t, dur, (1.0, 1.04)):
        a1 = win(t, -1, tl + 0.2)
        if a1 > 0:
            envelope(c, W / 2, 640, 420, a1, label='K4 ANSWER', sealed=True)
            text(c, "DON'T RUIN THE MYSTERY", W / 2, 300, 90, 'black', 400, 'amber', alpha=a1, reveal=prog(t, 0.2, 1.0, smooth))
            text(c, 'not even for ourselves', W / 2, 390, 50, 'serif', 400, 'cream', alpha=a1 * prog(t, 1.0, 0.5))
            tag(c, "Paradigm's choice", W / 2, 920, 42, 'cream', 'ink', a1 * prog(t, 0.6, 0.4))
        a2 = prog(t, tl, 0.5)
        if a2 > 0:
            r = laptop(c, 700, 860, 1.25, a2, scr=(20, 30, 36))
            tag(c, 'Sanborn types the answer on a brand-new laptop', W / 2, 150, 42, 'cream', 'ink', a2 * win(t, tl, tf + 0.4))
            wipe = prog(t, tw_ + 0.2, 0.8, lin)
            typed = int(prog(t, tl + 0.3, max(0.8, tf - tl - 0.6), lin) * 18)
            fold = prog(t, tf, 1.2, ease_io)
            for k in range(typed):
                dx = r.left() + 60 + (k % 9) * 52; dy = r.top() + 120 + (k // 9) * 70
                fx, fy = lerp(dx, 1350, fold), lerp(dy, 480, fold)
                if fold < 1:
                    circle(c, fx, fy, 14 * (1 - fold * 0.5), 'cream' if fold < 0.1 else 'amber', a2 * (1 - fold))
            if typed and fold < 0.1:
                rrect(c, r.left() + 60 + (typed % 9) * 52 - 10, r.top() + 100 + (typed // 9) * 70, 6, 40, 2, 'cream', a2 * (int(t * 3) % 2))
            if fold > 0:
                drift = prog(t, tf + 1.4, 1.2, ease_io)
                fx_, fy_ = lerp(1350, 1550, drift), lerp(480, 300, drift)
                cloud(c, 1560, 300, 1.4, a2 * prog(t, tf + 0.8, 0.5), (60, 80, 90))
                fingerprint(c, fx_, fy_, 110 * lerp(1, 0.7, drift), a2 * fold, fold)
                tag(c, 'digital fingerprint: checks guesses, hides the answer', 1300, 700, 34, 'cream', 'ink', prog(t, tf + 0.6, 0.4))
            if wipe > 0:
                c.drawRect(skia.Rect(r.left(), r.top(), lerp(r.left(), r.right(), wipe), r.bottom()), P((230, 236, 240), a2))
                if wipe >= 1:
                    tag(c, 'laptop wiped', 700, 980, 40, 'cream', 'ink', prog(t, tw_ + 1.0, 0.4))


def b60(c, t, dur, ctx):
    tg = cue(ctx, dur, 'and the system'); tk = cue(ctx, dur, "They've also said")
    with cam(c, t, dur, (1.0, 1.04)):
        rrect(c, 180, 220, 1000, 600, 24, (230, 234, 232), 1, shadow=True)
        text(c, 'SUBMIT A K4 GUESS', 680, 310, 44, 'black', 400, INK, shadow=False)
        rrect(c, 240, 380, 880, 110, 14, 'white', 1, stroke=((150, 160, 160), 3))
        cyc = (t - 0.6) / 2.4
        k = int(max(0, cyc)); q = max(0, cyc) % 1
        guess = rletters(20, 610 + k)
        n = int(clamp(q * 2.2) * 20)
        text(c, guess[:n], 270, 455, 52, 'mono', 700, INK, align='left', shadow=False)
        rrect(c, 760, 540, 360, 110, 20, (40, 140, 70), 1)
        text(c, 'CHECK \u00b7 $1', 940, 612, 50, 'black', 400, 'white', shadow=False)
        text(c, 'was $50', 400, 612, 40, 'sans', 700, (150, 60, 50), shadow=False)
        line(c, 330, 600, 470, 600, (150, 60, 50), 1, 4)
        if q > 0.55 and t > 0.6:
            nk = prog(q, 0.55, 0.12)
            c.save(); c.translate(1300, 470); c.scale(lerp(1.8, 1, nk), lerp(1.8, 1, nk))
            circle(c, 0, 0, 110, 'red', nk)
            text(c, 'NO', 0, 34, 100, 'black', 400, 'white', alpha=nk, shadow=False)
            c.restore()
        if t > tk:
            p = prog(t, tk, 0.6, back)
            c.save(); c.translate(1520, 740); c.scale(p, p)
            rrect(c, -190, -190, 380, 380, 24, COP, 1, shadow=True)
            padlock(c, 0, 0, 0.5, 1)
            text(c, 'K5', 0, -110, 60, 'black', 400, LITC, shadow=False)
            text(c, '97 letters', 0, 150, 40, 'sans', 800, LITC, shadow=False)
            c.restore()
            tag(c, 'coming later', 1520, 1000, 42, 'amber', 'ink', prog(t, tk + 0.6, 0.4))


def b61(c, t, dur, ctx):
    rows = [('have been found', 'The words: found', 'check', 'confirmed by Sanborn'), ('They have not been published', 'The words: published', 'cross', ''),
            ('And the method', 'The method: revealed', 'cross', '')]
    with cam(c, t, dur, (1.0, 1.04)):
        text(c, 'WHAT WE KNOW', W / 2, 180, 60, 'black', 400, 'cream', alpha=prog(t, 0.1, 0.4))
        for k, (ph, lab, mk, note) in enumerate(rows):
            t0 = cue(ctx, dur, ph) - 0.2
            p = prog(t, t0, 0.5, back)
            y = 340 + k * 200
            ph = prog(t, 0.3 + k * 0.25, 0.5)
            rrect(c, 300, y - 20, 1320, 160, 20, 'panel', 0.85 * ph * (0.5 + 0.5 * clamp(p)), shadow=True)
            text(c, lab, 380, y + 82, 70, 'black', 400, lerp_col('muted', 'cream', clamp(p)), align='left', alpha=ph * (0.5 + 0.5 * clamp(p)))
            if p <= 0:
                qmark(c, 1500, y + 60, 90, 'muted', ph * (0.6 + 0.3 * math.sin(t * 4 + k)))
            if note:
                text(c, note, 380, y + 128, 32, 'sans', 700, 'muted', align='left', alpha=clamp(p), shadow=False)
            mp = prog(t, t0 + 0.4, 0.4)
            if mk == 'check':
                circle(c, 1500, y + 60, 56, (40, 140, 70), mp); check(c, 1500, y + 60, 60, 'white', 1, mp)
            else:
                circle(c, 1500, y + 60, 56, 'red', mp); cross(c, 1500, y + 60, 50, 'white', 1, mp)


def b62(c, t, dur, ctx):
    td = cue(ctx, dur, 'As Elonka'); tq = cue(ctx, dur, 'one thing is')
    with cam(c, t, dur, (1.0, 1.04)):
        a1 = win(t, -1, tq)
        if a1 > 0:
            text(c, 'THE REAL PRIZE', W / 2, 190, 70, 'black', 400, 'amber', alpha=a1 * prog(t, 0.1, 0.4))
            gp = prog(t, 0.2, 0.6, back)
            glow(c, 1000, 600, 420, 'amber', 0.3 * a1 * gp)
            # pedestal + gears (the method) as the trophy
            rrect(c, 820, 800, 360, 50, 8, (90, 96, 100), a1 * clamp(gp))
            rrect(c, 860, 850, 280, 160, 8, (70, 76, 80), a1 * clamp(gp))
            c.save(); c.translate(940, 610); c.scale(gp, gp)
            gears(c, 0, 0, 1.1, t, a1)
            c.restore()
            text(c, 'THE METHOD', 1000, 950, 54, 'black', 400, 'cream', alpha=a1 * clamp(gp))
            if t > td - 0.2:
                pd = prog(t, td - 0.2, 0.5)
                figure(c, 330, 990, 420, None, a1 * pd)
                tag(c, 'Elonka Dunin', 330, 1040, 42, 'amber', 'ink', a1 * pd)
                tag(c, 'co-runs a big Kryptos fan group', 1500, 400, 38, 'cream', 'ink', a1 * prog(t, td + 0.6, 0.4))
        a2 = prog(t, tq, 0.5)
        if a2 > 0:
            tt = t - tq
            dr = prog(tt, 1.0, 2.0, ease_io)
            for k, wd in enumerate('WORDS'):
                ang = k * 1.3
                text(c, wd, 440 + k * 80 + math.cos(ang) * dr * 140, 820 + math.sin(ang) * dr * 140, 100, 'black', 400, 'cream', alpha=a2 * (1 - 0.5 * dr))
            gears(c, 1380, 800, 0.9, t, a2)
            text(c, 'METHOD', 1460, 1010, 50, 'black', 400, 'amber', alpha=a2)
            text(c, '\u201COne thing is to have the words. It\'s another to have the method.\u201D', W / 2, 260, 62, 'serif', 400, 'cream',
                 alpha=a2, maxw=1500, reveal=prog(t, tq, max(1.2, (dur - tq) * 0.6), lin))
            text(c, '\u2014 Elonka Dunin', W / 2, 470, 38, 'sans', 700, 'muted', alpha=a2 * prog(t, tq + 1.2, 0.5))


def world_clock(c, x, y, s=1.0, t=0.0, a=1.0):
    """Stylised tall world-clock column on a square: pillar, rotating drum, ring sculpture on top."""
    rrect(c, x - 40 * s, y - 380 * s, 80 * s, 380 * s, 10 * s, (170, 176, 180), a)
    dw, dh = 300 * s, 120 * s
    dy = y - 380 * s - dh
    rrect(c, x - dw / 2, dy, dw, dh, 14 * s, (60, 90, 110), a)
    for k in range(8):
        ph = ((k / 8 + t * 0.05) % 1)
        xx = x + math.cos(ph * 2 * math.pi) * dw / 2 * 0.92
        if math.sin(ph * 2 * math.pi) > 0:
            rrect(c, xx - 12 * s, dy + 18 * s, 24 * s, dh - 36 * s, 4 * s, (150, 200, 220), a * 0.7)
    rrect(c, x - dw / 2, dy - 18 * s, dw, 18 * s, 6 * s, (190, 196, 200), a)
    c.drawLine(x, dy - 18 * s, x, dy - 120 * s, P((190, 196, 200), a, stroke=6 * s))
    for k in range(3):
        rr = (40 + k * 22) * s
        c.save(); c.translate(x, dy - 160 * s); c.rotate(t * 20 + k * 60)
        c.drawOval(skia.Rect(-rr, -rr * 0.35, rr, rr * 0.35), P((200, 206, 210), a, stroke=4 * s))
        circle(c, rr, 0, 9 * s, 'amber', a)
        c.restore()


def b63(c, t, dur, ctx):
    te = cue(ctx, dur, 'his trip to Egypt'); tb = cue(ctx, dur, 'the fall of the Berlin'); tc_ = cue(ctx, dur, 'And he confirmed') - 0.2
    a1 = win(t, -1, tc_ + 0.3)
    if a1 > 0:
        with cam(c, t, dur, (1.0, 1.04)):
            text(c, 'NEW HINTS FROM SANBORN', W / 2, 200, 54, 'black', 400, 'cream', alpha=a1 * prog(t, 0.1, 0.4))
            line(c, 260, 640, 260 + 1400 * prog(t, 0.2, 1.0), 640, 'muted', a1, 5)
            p1 = prog(t, te, 0.5, back)
            if p1 > 0:
                pyramid(c, 640, 560, 220 * p1, 1, 'sand', a1)
                circle(c, 640, 640, 14, 'amber', a1)
                text(c, '1986', 640, 720, 60, 'black', 400, 'amber', alpha=a1 * clamp(p1))
                text(c, 'trip to Egypt', 640, 780, 40, 'sans', 700, 'cream', alpha=a1 * clamp(p1))
            p2 = prog(t, tb, 0.5, back)
            if p2 > 0:
                berlin_wall(c, 1180, 400, 300 * clamp(p2), 160, a1 * clamp(p2), prog(t, tb + 0.6, 1.5, lin), t)
                circle(c, 1330, 640, 14, 'amber', a1)
                text(c, 'fall of the Berlin Wall', 1330, 780, 40, 'sans', 700, 'cream', alpha=a1 * clamp(p2))
    a2 = prog(t, tc_, 0.5)
    if a2 > 0:
        tt = t - tc_
        with cam(c, tt, dur - tc_, (1.0, 1.06), ((0, 0), (0, 20))):
            poly(c, [(-200, 880), (W + 200, 880), (W + 400, H + 100), (-400, H + 100)], (60, 70, 74), a2)
            for k in range(-6, 8):
                line(c, 960 + k * 160, 880, 960 + k * 300, H + 100, (80, 90, 94), a2, 3)
            for k, (x, h_) in enumerate(((180, 420), (420, 520), (1500, 480), (1760, 380))):
                rrect(c, x - 100, 880 - h_, 200, h_, 4, (34, 46, 54), a2)
                for j in range(int(h_ / 60)):
                    for i in range(3):
                        rrect(c, x - 80 + i * 60, 880 - h_ + 20 + j * 60, 36, 30, 3, 'amber' if (j + i + k) % 4 == 0 else (60, 80, 90), a2)
            world_clock(c, 960, 900, 0.95, tt, a2)
            tag(c, 'BERLINCLOCK = the World Clock, Alexanderplatz', W / 2, 140, 46, 'amber', 'ink', prog(tt, 0.4, 0.5))


def b64(c, t, dur, ctx):
    td = cue(ctx, dur, 'discovered, not cracked'); ts = cue(ctx, dur, 'Somewhere out there')
    s = 0.72; sx0, sy0 = 24, 180
    z = kf(t, [(0, 1.0), (dur, 1.25)], smooth)
    with look(c, z, kf(t, [(0, 960), (dur, 800)]), kf(t, [(0, 540), (dur, 640)])):
        screen(c, sx0, sy0, s, 1, live=False, under_glow=1.0, over=lambda cc: k4_glow(cc, t, 1, 'red', known=1.0))
    rrect(c, -10, -10, W + 20, H + 20, 0, 'black', 0.45 * prog(t, td - 0.4, 0.6))
    if t > td - 0.3:
        p = prog(t, td - 0.3, 0.4, back)
        c.save(); c.translate(W / 2, 430); c.scale(p, p)
        outline_text(c, 'DISCOVERED', 0, 0, 150, (126, 201, 140), 12, align='center')
        c.restore()
        word = 'CRACKED'
        n = int(prog(t, td + 0.9, 1.0, lin) * len(word))
        f = font('black', 150, 400)
        x0_ = W / 2 - tw('NOT ' + word, f) / 2
        if t > td + 0.7:
            outline_text(c, 'NOT', x0_, 640, 150, 'red', 12)
            w1 = tw('NOT ', f)
            outline_text(c, word[:n], x0_ + w1, 640, 150, (170, 170, 170), 12)
            if int(t * 2.5) % 2 == 0:
                rrect(c, x0_ + w1 + tw(word[:n], f) + 10, 520, 18, 130, 4, 'cream', 1)
    if t > ts:
        tag(c, 'the method is still out there', W / 2, 900, 48, 'cream', 'ink', prog(t, ts, 0.5))


def b65(c, t, dur, ctx):
    tm = cue(ctx, dur, 'If you want') - 0.2
    pull = prog(t, 0.6, max(2.0, tm + 1.0), ease_io)
    a1 = win(t, -1, tm + 1.6, 0.8)
    if a1 > 0:
        z = lerp(1.6, 0.35, pull)
        with look(c, z, 960, lerp(560, 700, pull)):
            courtyard(c, t, a1, glowk=1.0)
        # stars appear as we rise
        r = rng(65).random((120, 3))
        for k, (x, y, s_) in enumerate(r):
            circle(c, x * W, y * H, 1 + 2 * s_, 'cream', a1 * pull * (0.3 + 0.5 * s_) * (0.6 + 0.4 * math.sin(t * 2 + k)))
        text(c, "\u201CIT'S BURIED OUT THERE SOMEWHERE.\u201D", W / 2, 200, 84, 'black', 400, 'amber', alpha=a1 * prog(t, 0.2, 0.5),
             reveal=prog(t, 0.2, 1.8, smooth), maxw=1700)
    a2 = prog(t, tm + 1.0, 0.8)
    if a2 > 0:
        logo(c, W / 2, 250, t - tm, a2)
        for k in range(2):
            q = prog(t, tm + 1.6 + k * 0.3, 0.6, ease_out)
            x = lerp(-700 if k == 0 else W + 100, 250 + k * 760, q)
            rrect(c, x, 400, 660, 372, 20, (20, 50, 54), 0.7 * q * a2, stroke=('amber', 4))


def logo(c, x, y, t, a=1.0):
    p = prog(t, 0.0, 0.6, back)
    c.save(); c.translate(x, y); c.scale(p, p)
    # keyhole badge
    circle(c, -470, -28, 54, (20, 50, 54), a); c.drawCircle(-470, -28, 54, P('amber', a, stroke=5))
    circle(c, -470, -42, 16, 'amber', a); poly(c, [(-480, -36), (-460, -36), (-454, 0), (-486, 0)], 'amber', a)
    text(c, 'The Eureka Archive', 30, 0, 96, 'serif', 400, 'amber', alpha=a)
    c.restore()
    text(c, 'More codes and mysteries, told with the evidence', x, y + 100, 42, 'sans', 700, 'muted', alpha=a * prog(t, 0.4, 0.5))


# =====================================================================================
# chapter card, outro, thumbnail
# =====================================================================================
def chapter_card(c, t, dur, number, title_):
    a = fade_io(t, dur, 0.2, 0.3)
    text(c, f'{number:02d}', W / 2, 720, 520, 'black', 400, 'amber', alpha=a * 0.06 * prog(t, 0.0, 0.6), shadow=False)
    # a row of cipher tiles that flip as the title decodes
    n = 7
    for k in range(n):
        p = prog(t, 0.05 + k * 0.08, 0.4, back)
        fl = prog(t, 0.6 + k * 0.08, 0.3)
        x = W / 2 + (k - (n - 1) / 2) * 62 - 26
        c.save(); c.translate(x + 26, 330); c.scale(p, p * max(0.05, abs(math.cos(fl * math.pi))))
        rrect(c, -26, -30, 52, 60, 8, 'amber' if fl > 0.5 else COP, a)
        ch = 'KRYPTOS'[k] if fl > 0.5 else rletters(7, 900 + number)[k]
        text(c, ch, 0, 16, 40, 'mono', 700, INK if fl > 0.5 else LITC, alpha=a, shadow=False)
        c.restore()
    pr = prog(t, 0.1, 0.7)
    line(c, W / 2 - 300 * pr, 470, W / 2 + 300 * pr, 470, 'amber', a, 4)
    kicker(c, f'Chapter {number}', W / 2, 440, t, a=a, size=34)
    s = scramble(title_.upper(), prog(t, 0.2, 1.0, lin), t, number)
    if prog(t, 0.2, 1.0, lin) >= 1:
        text(c, title_, W / 2, 590, 110, 'serif', 400, 'cream', alpha=a, maxw=1700)
    else:
        text(c, s, W / 2, 590, 96, 'mono', 700, 'cream', alpha=a, maxw=1800)


def outro(c, t, dur):
    a = fade_io(t, dur, 0.5, 0.8)
    # faint drifting cipher letters
    r = rng(99).random((40, 3))
    for k, (x, y, s_) in enumerate(r):
        yy = (y * H - t * (10 + 20 * s_)) % H
        text(c, K4S[k], x * W, yy, 30 + 30 * s_, 'mono', 700, 'amber', alpha=a * 0.08, shadow=False)
    text(c, 'The Eureka Archive', W / 2, 200, 84, 'serif', 400, 'amber', alpha=a)
    text(c, 'More codes and mysteries, told with the evidence', W / 2, 270, 38, 'sans', 600, 'muted', alpha=a)
    for k in range(2):
        rrect(c, 250 + k * 760, 400, 660, 372, 20, 'panel2', a * 0.5, stroke=('amber', 3))
    circle(c, W / 2, 920, 70, 'amber', a * 0.25, stroke=3)


def thumbnail(c):
    TW, TH = 1280, 720
    p = skia.Paint()
    p.setShader(skia.GradientShader.MakeRadial((900, 330), 900, [C((24, 92, 90)), C((4, 24, 26))]))
    c.drawRect(skia.Rect(0, 0, TW, TH), p)
    # copper wall of glowing letters across the frame
    c.save(); c.translate(-120, -60); c.scale(0.62, 0.84)
    c.drawImage(screen_image(), 0, 0, skia.SamplingOptions(skia.FilterMode.kLinear), skia.Paint())
    c.restore()
    glow(c, 930, 330, 520, 'amber', 0.3)
    # darken the left for the words
    p = skia.Paint()
    p.setShader(skia.GradientShader.MakeLinear([(0, 0), (820, 0)], [C((4, 20, 22), 0.9), C((4, 20, 22), 0.55), C((4, 20, 22), 0)], [0, 0.6, 1]))
    c.drawRect(skia.Rect(0, 0, TW, TH), p)
    # tear revealing the archive box
    tear = [(640, 500), (690, 455), (740, 485), (790, 430), (850, 470), (905, 420), (965, 455), (1020, 405), (1080, 445), (1140, 410),
            (1200, 450), (1280, 420), (1280, 720), (640, 720)]
    c.drawPath(path([(x + 6, y + 10) for x, y in tear]), P('black', 0.6, blur=10))
    c.drawPath(path(tear), P((6, 12, 14)))
    c.save(); c.clipPath(path(tear))
    for k in range(12):
        ang = -math.pi / 2 + (k - 5.5) * 0.16
        pa = path([(960, 640), (960 + math.cos(ang - 0.05) * 600, 640 + math.sin(ang - 0.05) * 600),
                   (960 + math.cos(ang + 0.05) * 600, 640 + math.sin(ang + 0.05) * 600)])
        c.drawPath(pa, P(LIT, 0.14))
    glow(c, 960, 620, 380, 'amber', 0.75)
    archive_box(c, 960, 690, 250, 1, lid=0.8, light=1.0)
    c.restore()
    c.drawPath(path(tear[:12], close=False), P((236, 224, 196), 1, stroke=9))
    # text
    for k, (s, col, size, y) in enumerate((('FOUND,', 'amber', 150, 190), ('NOT', 'white', 130, 345), ('CRACKED', 'white', 130, 480))):
        f = font('black', size, 400)
        c.drawString(s, 46 + 8, y + 10, f, P('black', 0.7, blur=8))
        c.drawString(s, 46, y, f, P('black', 1, stroke=16))
        c.drawString(s, 46, y, f, P(col))
    # red question-mark stamp
    c.save(); c.translate(1160, 120); c.rotate(12)
    circle(c, 0, 0, 86, 'black', 0.5)
    c.drawCircle(0, 0, 80, P('red', 1, stroke=14))
    text(c, '?', 0, 54, 150, 'black', 400, 'red', shadow=False)
    c.restore()


VIS = {i: globals()[f'b{i}'] for i in range(66) if f'b{i}' in globals()}
