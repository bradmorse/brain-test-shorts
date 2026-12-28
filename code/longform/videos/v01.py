"""Video 1: How the Pyramids Were Actually Built (The Eureka Archive)."""
from lf import *
import numpy as np

DEFAULT_STYLE = 'teal'
MOOD = 'wonder'
STYLE = {0: 'night', 3: 'dark', 4: 'night', 13: 'sand', 22: 'sand', 40: 'sand', 41: 'sand', 44: 'paper', 45: 'paper',
         46: 'sand', 57: 'dark', 59: 'sand', 60: 'sand', 62: 'dark', 64: 'night', 67: 'dark', 68: 'dark', 70: 'night',
         71: 'night', 72: 'night', 74: 'night', 78: 'sand', 82: 'night'}

# =====================================================================================
# timing / camera helpers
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
    """Scale + alpha for an element that slams in at t0."""
    p = prog(t, t0, length, ease_in)
    return lerp(2.2, 1.0, p), clamp((t - t0) / 0.12)


def flash(c, t, t0, a=0.5, color='cream'):
    k = clamp(1 - (t - t0) / 0.35) if t >= t0 else 0
    if k > 0:
        c.drawRect(skia.Rect(0, 0, W, H), P(color, a * k))


def rng(seed):
    return np.random.default_rng(seed)


def bezier(c, pts, color, a, w):
    pa = skia.Path(); pa.moveTo(*pts[0])
    if len(pts) == 3:
        pa.quadTo(*pts[1], *pts[2])
    else:
        pa.cubicTo(*pts[1], *pts[2], *pts[3])
    c.drawPath(pa, P(color, a, stroke=w))


# =====================================================================================
# scenery
# =====================================================================================
SANDD = (196, 150, 88)
SANDL = (236, 204, 150)
LIME = (238, 232, 214)      # Tura limestone, white casing
GRANITE = (150, 86, 88)
COPPER = (206, 118, 64)
WOOD = (150, 98, 56)
WOODD = (104, 66, 38)
MUD = (148, 104, 72)
RIVER = (64, 150, 200)
RIVERD = (40, 110, 160)
GREEN = (92, 150, 96)
INK = (40, 30, 24)


def sky(c, top=(20, 60, 78), bot=(240, 170, 90), horizon=760, a=1.0):
    p = skia.Paint()
    p.setShader(skia.GradientShader.MakeLinear([(0, 0), (0, horizon)], [C(top, a), C(bot, a)]))
    c.drawRect(skia.Rect(-400, -400, W + 400, horizon + 2), p)


def stars(c, t, a=1.0, n=90, ymax=700, seed=5):
    r = rng(seed).random((n, 3))
    for i, (x, y, s) in enumerate(r):
        tw_ = 0.5 + 0.5 * math.sin(t * (1 + s * 2) + i)
        circle(c, x * W, y * ymax, 1 + 2 * s, 'cream', a * (0.25 + 0.6 * tw_ * s))


def sun(c, x, y, r=70, a=1.0, color='amber'):
    glow(c, x, y, r * 5, color, 0.35 * a)
    glow(c, x, y, r * 2.2, color, 0.5 * a)
    circle(c, x, y, r, (255, 214, 120), a)


def ground(c, y, color=SANDD, a=1.0, t=0, amp=14, x0=-600, x1=W + 600, light=None):
    pts = [(x, y + math.sin(x * 0.004 + 1.3) * amp + math.sin(x * 0.011) * amp * 0.4) for x in range(int(x0), int(x1) + 40, 40)]
    poly(c, pts + [(x1, H + 800), (x0, H + 800)], color, a)
    if light:
        pts2 = [(x, y + 40 + math.sin(x * 0.006 + 2) * amp) for x in range(int(x0), int(x1) + 40, 40)]
        poly(c, pts2 + [(x1, H + 800), (x0, H + 800)], light, a)


def dune(c, x, y, w, h, color, a=1.0):
    pa = skia.Path(); pa.moveTo(x - w / 2, y)
    pa.cubicTo(x - w * 0.2, y - h * 1.2, x + w * 0.1, y - h, x + w / 2, y); pa.close()
    c.drawPath(pa, P(color, a))


def palm(c, x, y, h=160, t=0, a=1.0, color=(60, 110, 70)):
    sway = math.sin(t * 1.3 + x * 0.01) * 6
    bezier(c, [(x, y), (x + 8, y - h * 0.5), (x + sway, y - h)], WOODD, a, h * 0.06)
    for k in range(6):
        ang = -math.pi / 2 + (k - 2.5) * 0.55 + math.sin(t + k) * 0.04
        ex = x + sway + math.cos(ang) * h * 0.45; ey = y - h + math.sin(ang) * h * 0.25 + h * 0.12
        bezier(c, [(x + sway, y - h), (lerp(x + sway, ex, 0.5), y - h - h * 0.12), (ex, ey)], color, a, h * 0.05)


def wpyr(c, cx, by, size, color='sand', a=1.0, p=1.0, layers=None, side=0.72, sym=False):
    """Pyramid; sym=True draws a symmetric (cutaway-friendly) one with the apex centred."""
    if not sym:
        pyramid(c, cx, by, size, p, color, a, layers, side)
        return
    h = size * 0.636
    c.save(); c.clipRect(skia.Rect(cx - size, by - h * clamp(p) - 1, cx + size, by + 2))
    poly(c, [(cx - size / 2, by), (cx, by - h), (cx, by)], color, a)
    poly(c, [(cx, by), (cx, by - h), (cx + size / 2, by)], shade(color, side), a)
    if layers:
        for k in range(1, layers):
            yy = by - h * k / layers; f = k / layers
            c.drawLine(cx - size / 2 * (1 - f), yy, cx + size / 2 * (1 - f), yy, P(shade(color, 0.6), a * 0.45, stroke=1.5))
    c.restore()


def ptri(cx, by, size):
    h = size * 0.636
    return [(cx - size / 2, by), (cx, by - h), (cx + size / 2, by)]


def giza_trio(c, x, by, s=1.0, a=1.0, color='sand', glowc=None):
    """Three Giza pyramids (Khufu big, Khafre, Menkaure smaller), as on the skyline."""
    if glowc:
        glow(c, x, by - 120 * s, 380 * s, glowc, 0.35 * a)
    wpyr(c, x + 300 * s, by, 170 * s, color, a)
    wpyr(c, x + 130 * s, by, 330 * s, color, a)
    wpyr(c, x - 120 * s, by, 360 * s, color, a)


# =====================================================================================
# props
# =====================================================================================
def stone(c, x, y, w, h, color='stone', a=1.0, d=0.3):
    block(c, x, y, w, h, color, a, d)


def chisel(c, x, y, s=1.0, ang=0, a=1.0):
    c.save(); c.translate(x, y); c.rotate(math.degrees(ang)); c.scale(s, s)
    rrect(c, -12, -120, 24, 200, 6, COPPER, a)
    poly(c, [(-12, 80), (12, 80), (4, 112), (-4, 112)], shade(COPPER, 1.2), a)
    c.drawLine(-4, -110, -4, 70, P((240, 170, 120), a * 0.6, stroke=3))
    c.restore()


def mallet(c, x, y, s=1.0, ang=0, a=1.0):
    c.save(); c.translate(x, y); c.rotate(math.degrees(ang)); c.scale(s, s)
    rrect(c, -8, 0, 16, 160, 6, WOODD, a)
    rrect(c, -46, -70, 92, 84, 26, WOOD, a)
    c.drawLine(-30, -50, 30, -50, P(WOODD, a * 0.5, stroke=3))
    c.restore()


def pounder(c, x, y, r=46, a=1.0):
    circle(c, x, y, r, (70, 74, 78), a)
    circle(c, x - r * 0.3, y - r * 0.3, r * 0.35, (110, 116, 120), a)


def rope_coil(c, x, y, r=60, a=1.0):
    for k in range(5):
        circle(c, x, y + k * 3, r - k * 9, (205, 170, 110), a, stroke=9)
    bezier(c, [(x + r - 4, y), (x + r + 40, y + 20), (x + r + 70, y + 60)], (205, 170, 110), a, 9)


def sledge(c, x, y, w=300, a=1.0, load=True, load_col='stone', lw=None, lh=None, sc=1.0):
    """Sledge whose runners rest on ground line y, from x to x+w (front = right)."""
    rh = 18 * sc
    pa = skia.Path(); pa.moveTo(x, y); pa.lineTo(x + w - 30 * sc, y)
    pa.quadTo(x + w + 10 * sc, y, x + w + 16 * sc, y - 34 * sc); pa.lineTo(x + w - 6 * sc, y - 34 * sc)
    pa.quadTo(x + w - 10 * sc, y - rh, x + w - 34 * sc, y - rh); pa.lineTo(x, y - rh); pa.close()
    c.drawPath(pa, P(WOOD, a))
    for k in range(5):
        xx = x + 20 * sc + k * (w - 60 * sc) / 4
        rrect(c, xx - 9 * sc, y - rh - 14 * sc, 18 * sc, 16 * sc, 3, WOODD, a)
    rrect(c, x - 6 * sc, y - rh - 22 * sc, w - 20 * sc, 12 * sc, 3, WOOD, a)
    if load:
        lw = lw or w * 0.75; lh = lh or w * 0.42
        stone(c, x + (w - 20 * sc - lw) / 2, y - rh - 22 * sc - lh, lw, lh, load_col, a, 0.25)


def puller(c, x, y, h=120, t=0, color='cream', a=1.0, lean=0.45):
    """Figure leaning to the right, hauling a rope. Returns hand position."""
    leg = h * 0.42; body = h * 0.38; hr = h * 0.11
    sw = math.sin(t * 4) * 0.3
    pw = P(color, a, stroke=h * 0.08)
    hip = (x, y - leg * 0.95)
    c.drawLine(*hip, x + math.sin(0.35 + sw) * leg, y, pw)
    c.drawLine(*hip, x - math.sin(0.45 - sw) * leg, y, pw)
    nx, ny = hip[0] + math.sin(lean) * body, hip[1] - math.cos(lean) * body
    c.drawLine(*hip, nx, ny, pw)
    hx, hy = nx + h * 0.28, ny + h * 0.08
    c.drawLine(nx, ny + body * 0.15, hx, hy, pw)
    circle(c, nx + math.sin(lean) * hr * 1.4, ny - math.cos(lean) * hr * 1.4, hr, color, a)
    return hx, hy


def haul_team(c, x0, y, n, gap, h, t, color='cream', a=1.0, rope_from=None):
    hands = []
    for i in range(n):
        hands.append(puller(c, x0 + i * gap, y + (i % 2) * 4, h * (0.95 + 0.05 * (i % 3)), t + i * 0.4, color, a))
    if rope_from:
        c.drawLine(*rope_from, hands[-1][0] + 30, hands[-1][1] - 4, P((215, 180, 120), a, stroke=max(3, h * 0.035)))


def boat2(c, x, y, w=300, a=1.0, t=0, load=0, sail=True, crew=0, dir=1, lc=LIME):
    """Egyptian-style river boat (curved hull) with optional stone load and crew."""
    bob = math.sin(t * 2 + x * 0.01) * 3
    y = y + bob
    c.save(); c.translate(x, y); c.scale(dir, 1)
    pa = skia.Path(); pa.moveTo(-w / 2, -36); pa.quadTo(-w * 0.35, 18, 0, 18); pa.quadTo(w * 0.35, 18, w / 2, -36)
    pa.quadTo(w * 0.3, -8, 0, -8); pa.quadTo(-w * 0.3, -8, -w / 2, -36); pa.close()
    c.drawPath(pa, P(WOOD, a))
    c.drawLine(-w * 0.38, -6, w * 0.38, -6, P(WOODD, a, stroke=4))
    if load:
        bw = w * 0.16
        for k in range(min(load, 3)):
            stone(c, -w * 0.28 + k * (bw + 6), -8 - bw * 0.6, bw, bw * 0.6, lc, a, 0.25)
    if sail:
        c.drawLine(w * 0.08, -8, w * 0.08, -w * 0.62, P(WOODD, a, stroke=5))
        poly(c, [(w * 0.08 - w * 0.2, -w * 0.58), (w * 0.08 + w * 0.2, -w * 0.58), (w * 0.08 + w * 0.17, -w * 0.18), (w * 0.08 - w * 0.17, -w * 0.18)], (240, 230, 205), a * 0.95)
    for k in range(crew):
        xx = -w * 0.3 + k * w * 0.6 / max(1, crew - 1) if crew > 1 else 0
        person(c, xx, -8, w * 0.2, 'ink', a)
    c.restore()


GLYPHS = ['bird', 'eye', 'water', 'reed', 'loaf', 'sun', 'snake', 'leg', 'hand', 'owl', 'bars']


def glyph(c, x, y, s, kind, color=INK, a=1.0):
    pw = P(color, a, stroke=max(1.5, s * 0.11))
    if kind == 'bird':
        pa = skia.Path(); pa.moveTo(x - s * 0.4, y); pa.quadTo(x, y - s * 0.5, x + s * 0.3, y - s * 0.1); pa.lineTo(x + s * 0.45, y - s * 0.25)
        c.drawPath(pa, pw); c.drawLine(x - s * 0.1, y, x - s * 0.15, y + s * 0.35, pw); c.drawLine(x + s * 0.05, y - s * 0.05, x + s * 0.08, y + s * 0.35, pw)
    elif kind == 'eye':
        c.drawOval(skia.Rect(x - s * 0.45, y - s * 0.18, x + s * 0.45, y + s * 0.18), pw); circle(c, x, y, s * 0.1, color, a)
    elif kind == 'water':
        polyline(c, [(x - s * 0.5 + k * s * 0.125, y + (s * 0.12 if k % 2 else -s * 0.12)) for k in range(9)], color, a, max(1.5, s * 0.09))
    elif kind == 'reed':
        c.drawLine(x, y + s * 0.45, x, y - s * 0.4, pw); c.drawLine(x, y - s * 0.4, x + s * 0.2, y - s * 0.1, pw)
    elif kind == 'loaf':
        pa = skia.Path(); pa.addArc(skia.Rect(x - s * 0.4, y - s * 0.3, x + s * 0.4, y + s * 0.3), 180, 180); c.drawPath(pa, pw)
        c.drawLine(x - s * 0.4, y, x + s * 0.4, y, pw)
    elif kind == 'sun':
        circle(c, x, y, s * 0.3, color, a, stroke=max(1.5, s * 0.1)); circle(c, x, y, s * 0.06, color, a)
    elif kind == 'snake':
        polyline(c, [(x - s * 0.45 + k * s * 0.1, y + math.sin(k * 1.2) * s * 0.15) for k in range(10)], color, a, max(1.5, s * 0.1))
    elif kind == 'leg':
        polyline(c, [(x - s * 0.1, y - s * 0.4), (x, y + s * 0.4), (x + s * 0.3, y + s * 0.4)], color, a, max(1.5, s * 0.1))
    elif kind == 'hand':
        rrect(c, x - s * 0.4, y - s * 0.08, s * 0.8, s * 0.2, s * 0.08, color, a)
    elif kind == 'owl':
        circle(c, x, y - s * 0.25, s * 0.14, color, a); c.drawLine(x, y - s * 0.1, x, y + s * 0.35, pw)
        c.drawLine(x, y, x + s * 0.25, y + s * 0.3, pw)
    else:
        for k in range(3):
            c.drawLine(x - s * 0.2 + k * s * 0.2, y - s * 0.3, x - s * 0.2 + k * s * 0.2, y + s * 0.3, pw)


def glyph_row(c, x, y, n, s, seed, color=INK, a=1.0, p=1.0, gap=1.15):
    r = rng(seed)
    kinds = [GLYPHS[k] for k in r.integers(0, len(GLYPHS), n)]
    for k, kd in enumerate(kinds):
        if (k + 1) / n <= p + 1e-6:
            glyph(c, x + k * s * gap, y, s, kd, color, a)


def papyrus(c, x, y, w, h, a=1.0, unroll=1.0, rows=6, seed=3, write=1.0, hl=None, glow_a=0.0, cols=1, days=False, tint=(226, 204, 152)):
    """Papyrus sheet with hieroglyph-like rows. unroll widens from the left roll; hl = highlighted row index."""
    ww = max(30, w * clamp(unroll))
    if glow_a > 0:
        glow(c, x + ww / 2, y + h / 2, max(ww, h) * 0.9, 'amber', glow_a)
    rrect(c, x + 10, y + 16, ww, h, 8, 'black', a * 0.3)
    rrect(c, x, y, ww, h, 8, tint, a)
    # fibres
    for k in range(int(h / 22)):
        c.drawLine(x + 6, y + 11 + k * 22, x + ww - 6, y + 11 + k * 22, P(shade(tint, 0.92), a * 0.6, stroke=2))
    # torn right edge
    edge = [(x + ww, y)] + [(x + ww - 6 - 8 * ((k * 37) % 5) / 5, y + k * h / 12) for k in range(13)] + [(x + ww, y + h)]
    poly(c, edge + [(x + ww + 4, y + h), (x + ww + 4, y)], 'black', 0)
    # rolls
    rrect(c, x - 16, y - 10, 30, h + 20, 14, shade(tint, 0.8), a)
    if unroll < 1:
        rrect(c, x + ww - 15, y - 10, 30, h + 20, 14, shade(tint, 0.8), a)
    s = min(34, h / (rows * 1.55))
    c.save(); c.clipRect(skia.Rect(x, y, x + ww, y + h))
    for r_ in range(rows):
        yy = y + (r_ + 0.75) * h / (rows + 0.2)
        col_w = (w - 60) / cols
        if hl is not None and r_ == hl:
            rrect(c, x + 14, yy - s * 0.8, w - 28, s * 1.6, 8, 'amber', a * 0.45)
        for cc in range(cols):
            x0 = x + 34 + cc * col_w
            n = int((col_w - 30) / (s * 1.15))
            if days and cc == 0:
                text(c, f'Day {r_ + 1}', x0, yy + s * 0.4, s * 1.3, 'hand', 700, (150, 40, 30), align='left', alpha=a * clamp(write * rows - r_), shadow=False)
                continue
            glyph_row(c, x0 + s * 0.5, yy, n, s, seed + r_ * 7 + cc * 101, (150, 40, 30) if (cc == 0 and cols > 1) else INK, a,
                      clamp(write * rows - r_))
    c.restore()


def scroll_icon(c, x, y, s=1.0, a=1.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    rrect(c, -110, -70, 220, 140, 8, (226, 204, 152), a, shadow=True)
    rrect(c, -126, -80, 30, 160, 14, (190, 165, 115), a); rrect(c, 96, -80, 30, 160, 14, (190, 165, 115), a)
    for k in range(4):
        glyph_row(c, -78, -38 + k * 28, 8, 20, 50 + k, INK, a)
    c.restore()


def river_icon(c, x, y, s=1.0, a=1.0, t=0):
    pts = [(x - 120 * s + k * 12 * s, y + math.sin(k * 0.5 + t * 2) * 34 * s) for k in range(21)]
    polyline(c, pts, RIVERD, a, 46 * s)
    polyline(c, pts, RIVER, a, 30 * s)


def tomb(c, x, y, w=220, a=1.0, color=MUD):
    """Mud-brick mastaba-style tomb sitting on y."""
    h = w * 0.45
    poly(c, [(x - w / 2, y), (x - w * 0.42, y - h), (x + w * 0.42, y - h), (x + w / 2, y)], color, a)
    for k in range(1, 5):
        yy = y - h * k / 5
        c.drawLine(x - w / 2 + w * 0.08 * k / 5, yy, x + w / 2 - w * 0.08 * k / 5, yy, P(shade(color, 0.75), a * 0.7, stroke=2))
    rrect(c, x - w * 0.07, y - h * 0.55, w * 0.14, h * 0.55, 3, shade(color, 0.5), a)


def pharaoh(c, x, y, h=420, a=1.0, color=INK):
    """Faceless profile silhouette with nemes headdress, facing right. (x, y) = feet."""
    hw = h * 0.16
    rrect(c, x - hw, y - h * 0.62, hw * 2, h * 0.62, hw * 0.5, color, a)              # body/robe
    circle(c, x + h * 0.02, y - h * 0.74, h * 0.1, color, a)                         # head
    poly(c, [(x - h * 0.13, y - h * 0.86), (x + h * 0.08, y - h * 0.86), (x + h * 0.11, y - h * 0.7),
             (x - h * 0.02, y - h * 0.5), (x - h * 0.2, y - h * 0.52)], color, a)      # nemes
    poly(c, [(x + h * 0.11, y - h * 0.68), (x + h * 0.15, y - h * 0.62), (x + h * 0.1, y - h * 0.6)], color, a)
    rrect(c, x + h * 0.08, y - h * 0.66, h * 0.04, h * 0.12, 4, color, a)              # beard
    c.drawLine(x + hw * 0.4, y - h * 0.5, x + h * 0.26, y - h * 0.4, P(color, a, stroke=h * 0.05))  # arm with crook
    c.drawLine(x + h * 0.26, y - h * 0.4, x + h * 0.26, y - h * 0.62, P('gold', a, stroke=h * 0.025))
    pa = skia.Path(); pa.addArc(skia.Rect(x + h * 0.26, y - h * 0.7, x + h * 0.36, y - h * 0.6), 180, 180); c.drawPath(pa, P('gold', a, stroke=h * 0.025))


def cartouche(c, x, y, w, h, label, a=1.0, size=None):
    rrect(c, x - w / 2, y - h / 2, w, h, w / 2, (240, 220, 170), a, shadow=True)
    rrect(c, x - w / 2 + 10, y - h / 2 + 10, w - 20, h - 20, w / 2 - 10, None, a, stroke=('gold', 5))
    c.drawLine(x - w / 2 - 6, y + h / 2 + 10, x + w / 2 + 6, y + h / 2 + 10, P('gold', a, stroke=8))
    size = size or w * 0.32
    for k, ch in enumerate(label):
        text(c, ch, x, y - h / 2 + 30 + (k + 0.8) * (h - 60) / len(label), size, 'black', 400, INK, alpha=a, shadow=False)


def ufo(c, x, y, w=260, t=0, a=1.0, beam=0.0, color=(170, 210, 220)):
    if beam > 0:
        p = skia.Paint(AntiAlias=True)
        p.setShader(skia.GradientShader.MakeLinear([(x, y), (x, y + w * 1.8)], [C((180, 255, 220), 0.5 * a * beam), C((180, 255, 220), 0)]))
        c.drawPath(path([(x - w * 0.12, y + 10), (x + w * 0.12, y + 10), (x + w * 0.42, y + w * 1.8), (x - w * 0.42, y + w * 1.8)]), p)
    c.drawOval(skia.Rect(x - w * 0.22, y - w * 0.26, x + w * 0.22, y + w * 0.02), P((190, 240, 230), a * 0.85))
    c.drawOval(skia.Rect(x - w / 2, y - w * 0.09, x + w / 2, y + w * 0.12), P(color, a))
    for k in range(5):
        on = 0.5 + 0.5 * math.sin(t * 6 + k * 1.3)
        circle(c, x - w * 0.34 + k * w * 0.17, y + w * 0.02, w * 0.025, 'amber', a * (0.4 + 0.6 * on))


def whip(c, x, y, s=1.0, a=1.0, color=INK, t=0):
    rrect(c, x - 10 * s, y, 20 * s, 110 * s, 8 * s, WOODD, a)
    k = math.sin(t * 3) * 20
    bezier(c, [(x, y + 4), (x + 80 * s, y - 160 * s + k), (x + 240 * s, y - 40 * s), (x + 180 * s, y + 90 * s + k)], color, a, 8 * s)


def sunken_city(c, x, y, w=420, t=0, a=1.0, glowc=(120, 255, 220)):
    # waves
    for k in range(3):
        pts = [(x - w / 2 + i * w / 20, y - w * 0.45 + k * 18 + math.sin(i * 0.8 + t * 2 + k) * 6) for i in range(21)]
        polyline(c, pts, RIVER, a * (0.8 - k * 0.2), 4)
    base = y + w * 0.18
    for (dx, bw, bh) in [(-0.33, 0.16, 0.3), (-0.12, 0.18, 0.42), (0.1, 0.14, 0.24), (0.28, 0.16, 0.34)]:
        rrect(c, x + dx * w - bw * w / 2, base - bh * w, bw * w, bh * w, 6, (30, 80, 90), a)
        rrect(c, x + dx * w - bw * w / 2, base - bh * w, bw * w, bh * w, 6, None, a, stroke=(glowc, 2))
        g = 0.5 + 0.5 * math.sin(t * 3 + dx * 10)
        for j in range(2):
            circle(c, x + dx * w, base - bh * w * (0.35 + 0.3 * j), 6, glowc, a * (0.4 + 0.6 * g))
    c.drawOval(skia.Rect(x - w * 0.13, base - w * 0.55, x + w * 0.13, base - w * 0.33), P((30, 80, 90), a))
    c.drawOval(skia.Rect(x - w * 0.13, base - w * 0.55, x + w * 0.13, base - w * 0.33), P(glowc, a, stroke=2))
    c.drawLine(x - w / 2, base, x + w / 2, base, P((30, 80, 90), a, stroke=6))


def pickup(c, x, y, w=420, a=1.0, color=(110, 150, 170)):
    """Pickup truck silhouette, wheels on y, facing right."""
    h = w * 0.28
    rrect(c, x - w / 2, y - h * 0.95, w, h * 0.6, 14, color, a)
    poly(c, [(x + w * 0.02, y - h * 0.9), (x + w * 0.08, y - h * 1.5), (x + w * 0.32, y - h * 1.5), (x + w * 0.42, y - h * 0.9)], color, a)
    poly(c, [(x + w * 0.1, y - h * 0.95), (x + w * 0.13, y - h * 1.38), (x + w * 0.3, y - h * 1.38), (x + w * 0.37, y - h * 0.95)], (200, 230, 240), a * 0.7)
    for wx in (-0.3, 0.3):
        circle(c, x + wx * w, y - h * 0.3, h * 0.32, (30, 34, 38), a); circle(c, x + wx * w, y - h * 0.3, h * 0.13, (150, 150, 150), a)


def hourglass(c, x, y, h=360, frac=0.5, t=0, rot=0, a=1.0):
    """frac = share of sand already fallen."""
    w = h * 0.55
    c.save(); c.translate(x, y); c.rotate(rot)
    rrect(c, -w * 0.6, -h / 2 - 22, w * 1.2, 22, 6, WOOD, a); rrect(c, -w * 0.6, h / 2, w * 1.2, 22, 6, WOOD, a)
    glass = [(-w / 2, -h / 2), (w / 2, -h / 2), (w * 0.06, 0), (w / 2, h / 2), (-w / 2, h / 2), (-w * 0.06, 0)]
    poly(c, glass, (200, 235, 240), a * 0.18)
    c.drawPath(path(glass), P((200, 235, 240), a * 0.7, stroke=4))
    top = 1 - frac; bot = frac
    if top > 0.01:
        yt = -h / 2 * top
        hw = w / 2 * top * 0.95
        poly(c, [(-hw, yt), (hw, yt), (0, -4)], SANDL, a)
    if bot > 0.01:
        hb = h / 2 * bot * 0.9
        poly(c, [(-w * 0.47, h / 2 - 2), (w * 0.47, h / 2 - 2), (w * 0.47 * (1 - bot * 0.6), h / 2 - hb * 0.6), (0, h / 2 - hb), (-w * 0.47 * (1 - bot * 0.6), h / 2 - hb * 0.6)], SANDL, a)
    if 0.01 < frac < 0.99 and rot == 0:
        c.drawLine(0, 0, 0, h / 2 - h / 2 * bot * 0.9, P(SANDL, a, stroke=4))
    c.restore()


def stopwatch(c, x, y, r=150, frac=0.0, a=1.0, label=None):
    rrect(c, x - 22, y - r - 46, 44, 34, 8, 'muted', a)
    circle(c, x, y, r + 14, 'muted', a)
    circle(c, x, y, r, (236, 236, 226), a)
    if frac > 0:
        pa = skia.Path(); pa.moveTo(x, y); pa.arcTo(skia.Rect(x - r * 0.9, y - r * 0.9, x + r * 0.9, y + r * 0.9), -90, 360 * frac, False); pa.close()
        c.drawPath(pa, P('amber', a * 0.45))
    for k in range(12):
        ang = k * math.pi / 6
        c.drawLine(x + math.cos(ang) * r * 0.82, y + math.sin(ang) * r * 0.82, x + math.cos(ang) * r * 0.94, y + math.sin(ang) * r * 0.94, P(INK, a, stroke=5))
    ang = -math.pi / 2 + frac * 2 * math.pi
    c.drawLine(x, y, x + math.cos(ang) * r * 0.78, y + math.sin(ang) * r * 0.78, P('red', a, stroke=7))
    circle(c, x, y, 12, INK, a)
    if label:
        text(c, label, x, y + r * 0.55, r * 0.32, 'black', 400, INK, alpha=a, shadow=False)


def satellite(c, x, y, s=1.0, ang=0, a=1.0):
    c.save(); c.translate(x, y); c.rotate(ang); c.scale(s, s)
    rrect(c, -30, -22, 60, 44, 8, 'cream', a)
    for k in (-1, 1):
        rrect(c, k * 40 - (60 if k < 0 else 0), -18, 60, 36, 3, (60, 110, 170), a)
        for j in range(1, 4):
            c.drawLine(k * 40 - (60 if k < 0 else 0) + j * 15, -18, k * 40 - (60 if k < 0 else 0) + j * 15, 18, P('cream', a * 0.6, stroke=1.5))
    c.drawLine(0, 22, 0, 40, P('cream', a, stroke=4)); circle(c, 0, 44, 8, 'amber', a)
    c.restore()


def crane(c, x, y, h=420, a=1.0, color='muted'):
    pw = P(color, a, stroke=10)
    c.drawLine(x, y, x, y - h, pw); c.drawLine(x - 30, y, x + 30, y, pw)
    c.drawLine(x - 80, y - h + 10, x + 300, y - h + 10, pw)
    c.drawLine(x, y - h - 50, x + 300, y - h + 10, P(color, a, stroke=4)); c.drawLine(x, y - h - 50, x - 80, y - h + 10, P(color, a, stroke=4))
    c.drawLine(x + 250, y - h + 10, x + 250, y - h + 160, P(color, a, stroke=3))
    for k in range(int(h / 60)):
        c.drawLine(x - 14, y - k * 60, x + 14, y - k * 60 - 60, P(color, a * 0.6, stroke=3))


def oven(c, x, y, s=1.0, a=1.0, heat=1.0, t=0):
    w = 150 * s
    pa = skia.Path(); pa.addArc(skia.Rect(x - w / 2, y - w * 0.8, x + w / 2, y + w * 0.8), 180, 180); pa.close()
    c.drawPath(pa, P(MUD, a))
    fl = 0.7 + 0.3 * math.sin(t * 7 + x)
    glow(c, x, y - w * 0.12, w * 0.6, 'amber', 0.6 * a * heat * fl)
    pa = skia.Path(); pa.addArc(skia.Rect(x - w * 0.18, y - w * 0.32, x + w * 0.18, y + w * 0.32), 180, 180); pa.close()
    c.drawPath(pa, P((255, 150, 40) if heat > 0.2 else INK, a))


def bread_mold(c, x, y, s=1.0, a=1.0, ang=0):
    c.save(); c.translate(x, y); c.rotate(ang); c.scale(s, s)
    poly(c, [(-28, -60), (28, -60), (4, 50), (-4, 50)], (196, 120, 80), a)
    c.drawOval(skia.Rect(-28, -70, 28, -50), P((226, 180, 120), a))
    c.restore()


def cow(c, x, y, s=1.0, a=1.0, color='cream'):
    rrect(c, x - 50 * s, y - 70 * s, 100 * s, 42 * s, 18 * s, color, a)
    rrect(c, x + 42 * s, y - 82 * s, 30 * s, 26 * s, 9 * s, color, a)
    c.drawLine(x + 50 * s, y - 82 * s, x + 44 * s, y - 96 * s, P(color, a, stroke=5 * s)); c.drawLine(x + 66 * s, y - 82 * s, x + 72 * s, y - 96 * s, P(color, a, stroke=5 * s))
    for k in (-38, -22, 22, 38):
        c.drawLine(x + k * s, y - 32 * s, x + k * s, y, P(color, a, stroke=8 * s))


def sheep(c, x, y, s=1.0, a=1.0, color='cream'):
    for k in range(5):
        circle(c, x - 30 * s + k * 14 * s, y - 52 * s + (k % 2) * 8 * s, 18 * s, color, a)
    circle(c, x + 44 * s, y - 56 * s, 13 * s, shade(PAL['cream'], 0.7) if color == 'cream' else color, a)
    for k in (-22, 22):
        c.drawLine(x + k * s, y - 38 * s, x + k * s, y, P(color, a, stroke=6 * s))


def jar(c, x, y, s=1.0, a=1.0, color=(196, 120, 80)):
    pa = skia.Path(); pa.moveTo(x - 18 * s, y - 120 * s); pa.lineTo(x + 18 * s, y - 120 * s)
    pa.cubicTo(x + 70 * s, y - 90 * s, x + 50 * s, y - 20 * s, x, y)
    pa.cubicTo(x - 50 * s, y - 20 * s, x - 70 * s, y - 90 * s, x - 18 * s, y - 120 * s); pa.close()
    c.drawPath(pa, P(color, a))
    c.drawLine(x - 40 * s, y - 80 * s, x + 40 * s, y - 80 * s, P(shade(color, 0.7), a, stroke=3))


def book(c, x, y, w=300, h=420, a=1.0, color=(150, 60, 50), title_='', sub=''):
    rrect(c, x - w / 2 + 14, y - h / 2 + 18, w, h, 10, 'black', a * 0.4)
    rrect(c, x - w / 2, y - h / 2, w, h, 10, color, a)
    rrect(c, x - w / 2, y - h / 2, 30, h, 8, shade(color, 0.7), a)
    rrect(c, x - w / 2 + 50, y - h / 2 + 40, w - 80, h - 80, 8, None, a, stroke=('gold', 3))
    if title_:
        text(c, title_, x + 15, y - 40, 40, 'serif', 400, 'cream', alpha=a, maxw=w - 100, shadow=False)
    if sub:
        text(c, sub, x + 15, y + h / 2 - 80, 48, 'black', 400, 'gold', alpha=a, shadow=False)


def lantern(c, x, y, s=1.0, a=1.0, t=0):
    fl = 0.8 + 0.2 * math.sin(t * 9)
    glow(c, x, y, 320 * s * fl, 'amber', 0.45 * a)
    rrect(c, x - 18 * s, y - 26 * s, 36 * s, 52 * s, 8 * s, (255, 210, 120), a)
    c.drawLine(x, y - 26 * s, x, y - 50 * s, P(INK, a, stroke=4 * s))


def skull_icon(c, x, y, s=1.0, a=1.0, color='cream'):
    circle(c, x, y, 22 * s, color, a, stroke=4 * s)
    c.drawLine(x - 10 * s, y + 22 * s, x + 10 * s, y + 22 * s, P(color, a, stroke=4 * s))


def balance(c, x, y, tilt, a=1.0, lfn=None, rfn=None, arm=360):
    """Balance scale; tilt > 0 lowers the left pan."""
    rrect(c, x - 90, y + 300, 180, 26, 8, 'gold', a)
    c.drawLine(x, y + 300, x, y, P('gold', a, stroke=14))
    circle(c, x, y, 18, 'gold', a)
    dx = math.cos(tilt) * arm; dy = math.sin(tilt) * arm
    lx, ly = x - dx, y + dy; rx, ry = x + dx, y - dy
    c.drawLine(lx, ly, rx, ry, P('gold', a, stroke=12))
    for (px, py, fn) in ((lx, ly, lfn), (rx, ry, rfn)):
        c.drawLine(px, py, px - 110, py + 170, P('gold', a * 0.8, stroke=3)); c.drawLine(px, py, px + 110, py + 170, P('gold', a * 0.8, stroke=3))
        pa = skia.Path(); pa.addArc(skia.Rect(px - 130, py + 130, px + 130, py + 210), 0, 180); pa.close()
        c.drawPath(pa, P('gold', a))
        if fn:
            fn(c, px, py + 168, a)


def drafting_sheet(c, x, y, w, h, a=1.0):
    rrect(c, x, y, w, h, 8, (40, 90, 130), a, shadow=True)
    for k in range(1, int(w / 40)):
        c.drawLine(x + k * 40, y, x + k * 40, y + h, P('white', a * 0.08, stroke=1))
    for k in range(1, int(h / 40)):
        c.drawLine(x, y + k * 40, x + w, y + k * 40, P('white', a * 0.08, stroke=1))


def ingot(c, x, y, s=1.0, a=1.0):
    pts = [(-60, -36), (-40, -20), (40, -20), (60, -36), (50, 0), (60, 36), (40, 20), (-40, 20), (-60, 36), (-50, 0)]
    poly(c, [(x + px * s, y + py * s) for px, py in pts], COPPER, a)
    poly(c, [(x + px * s * 0.6, y + py * s * 0.5 - 4 * s) for px, py in pts], shade(COPPER, 1.2), a * 0.6)


def banner(c, x, y, h, label, color, a=1.0, t=0):
    c.drawLine(x, y, x, y - h, P(WOODD, a, stroke=6))
    wv = math.sin(t * 3 + x) * 6
    pa = skia.Path(); pa.moveTo(x, y - h); pa.lineTo(x + 230, y - h + wv); pa.lineTo(x + 230, y - h + 100 + wv); pa.lineTo(x, y - h + 100); pa.close()
    c.drawPath(pa, P(color, a))
    text(c, label, x + 115, y - h + 42 + wv / 2, 30, 'sans', 800, INK, alpha=a, shadow=False, maxw=210, lh=1.1)


# =====================================================================================
# maps
# =====================================================================================
_EGB = None
_WB = None
def _eg():
    global _EGB, _WB
    if _EGB is None:
        _EGB = country_bounds(['eg'])
        _WB = [(code, pa, pa.computeTightBounds()) for code, ps in world().items() for pa in ps]
    return _EGB

GIZA = (0.535, 0.19)
TURA = (0.545, 0.2)
WADI = (0.668, 0.29)
SINAI = (0.75, 0.31)
ASWAN = (0.67, 0.785)
HATNUB = (0.515, 0.43)
NILE = [(0.56, 1.0), (0.62, 0.9), (0.67, 0.785), (0.67, 0.69), (0.65, 0.62), (0.66, 0.57), (0.57, 0.53), (0.53, 0.47),
        (0.50, 0.37), (0.53, 0.27), (0.537, 0.19)]
DELTA = [[(0.537, 0.19), (0.50, 0.12), (0.45, 0.04)], [(0.537, 0.19), (0.57, 0.12), (0.61, 0.04)]]


def emap(c, cfx, cfy, z, a=1.0, eg_col=(206, 160, 92), land='panel2', nile=1.0, sea=(10, 44, 52)):
    """Map centred on (cfx, cfy) of Egypt's bounding box; z=1 fits Egypt's height. Returns (fx,fy)->screen."""
    b = _eg()
    s = H / b.height() * 0.88 * z
    mx = b.left() + cfx * b.width(); my = b.top() + cfy * b.height()
    if sea:
        c.drawRect(skia.Rect(-2000, -2000, W + 2000, H + 2000), P(sea, a))
    view = skia.Rect(mx - W / s, my - H / s, mx + W / s, my + H / s)
    c.save(); c.translate(W / 2, H / 2); c.scale(s, s); c.translate(-mx, -my)
    lp = P(land, a); bp = P('bg2', a * 0.9, stroke=1.2 / s); ep = P(eg_col, a)
    for code, pa, bb in _WB:
        if not bb.intersects(view):
            continue
        c.drawPath(pa, ep if code == 'eg' else lp); c.drawPath(pa, bp)
    c.restore()
    def to(fx, fy):
        return (W / 2 + (b.left() + fx * b.width() - mx) * s, H / 2 + (b.top() + fy * b.height() - my) * s)
    if nile > 0:
        nw = clamp(s * 0.3, 4, 16)
        nile_line(c, to, nile, a, nw)
    to.s = s
    return to


def nile_line(c, to, p, a, nw):
    pts = [to(*q) for q in NILE]
    polyline(c, pts, RIVER, a, nw, p)
    if p >= 0.99:
        for d in DELTA:
            polyline(c, [to(*q) for q in d], RIVER, a, nw * 0.7)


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


def mover(c, pts, p):
    """Point at fraction p along polyline pts."""
    seg = [math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
    tot = sum(seg) * clamp(p); acc = 0
    for i, L in enumerate(seg):
        if acc + L >= tot:
            f = (tot - acc) / L if L else 0
            return (lerp(pts[i][0], pts[i + 1][0], f), lerp(pts[i][1], pts[i + 1][1], f))
        acc += L
    return pts[-1]


# --- stylised local map of the Giza-Lisht stretch (north up) -------------------------
def _bx(y):   # Ahramat branch x at screen y
    return 760 + 46 * math.sin(y * 0.011 + 0.4) + 18 * math.sin(y * 0.029)

def _nx(y):   # modern Nile x
    return 1420 + 60 * math.sin(y * 0.007 + 1.0) + 20 * math.sin(y * 0.023)

PYR_SITES = [  # (y, label, n)
    (120, 'Abu Rawash', 1), (205, 'Giza', 3), (300, 'Zawyet el-Aryan', 2), (380, 'Abusir', 5), (500, 'Saqqara', 10),
    (680, 'Dahshur', 5), (790, 'Mazghuna', 2), (930, 'Lisht', 2), (1010, '', 1)]


def pyr_positions():
    out = []
    for (y, lab, n) in PYR_SITES:
        for k in range(n):
            yy = y + (k - (n - 1) / 2) * 22
            out.append((_bx(yy) - 70 - (k % 2) * 46, yy, lab))
    return out[:31]


def valley(c, t, a=1.0, branch=0.0, water=0.0, glowb=0.0, dry=0.0, pyr=0, giza_hl=0.0, nile=True, labels=True, causeways=0.0):
    """Stylised Giza-to-Lisht valley: desert west, floodplain, modern Nile east, and the buried Ahramat branch."""
    c.drawRect(skia.Rect(-500, -500, W + 500, H + 500), P((214, 178, 120), a))
    for k in range(9):   # dune texture
        dune(c, 120 + (k * 211) % 700, 160 + k * 110, 360, 40, (200, 160, 100), a * 0.6)
    # floodplain (green) between the branch and the Nile, plus east bank strip
    ys = list(range(-60, H + 80, 30))
    left = [(_bx(y) + 30 + 40 * dry * 0, y) for y in ys]
    right = [(_nx(y) + 120, y) for y in reversed(ys)]
    poly(c, left + right, lerp_col(GREEN, (214, 178, 120), dry * 0.6), a * 0.85)
    for k in range(14):
        yy = 40 + k * 75
        for j in range(4):
            xx = _bx(yy) + 90 + j * 140 + (k % 2) * 60
            if xx < _nx(yy) - 40:
                rrect(c, xx, yy, 110, 50, 4, lerp_col((110, 168, 104), (214, 178, 120), dry * 0.6), a * 0.6)
    if nile:
        pts = [(_nx(y), y) for y in ys]
        polyline(c, pts, RIVERD, a, 46); polyline(c, pts, RIVER, a, 34)
    # buried branch
    bp = [(_bx(y), y) for y in ys]
    if branch > 0:
        polyline(c, bp, (170, 130, 80), a * branch * (1 - water), 40, 1.0, dash=None)
    if glowb > 0:
        for w_, al in ((70, 0.15), (46, 0.3)):
            polyline(c, bp, 'amber', a * glowb * al, w_)
        polyline(c, bp, 'amber', a * glowb, 10)
    if water > 0:
        polyline(c, bp, RIVERD, a * (1 - dry), 48, water)
        polyline(c, bp, RIVER, a * (1 - dry), 36, water)
    if dry > 0:
        # wind-blown sand creeping east
        for k in range(12):
            yy = 50 + k * 90
            xx = lerp(300, _bx(yy) + 60, dry) + 30 * math.sin(k)
            dune(c, xx, yy + 30, 260, 50, (226, 190, 130), a)
    # pyramids
    pos = pyr_positions()
    for i, (x, y, lab) in enumerate(pos):
        pr = clamp(pyr - i) if pyr < 40 else 1
        if pr <= 0:
            continue
        s = 46 if lab != 'Giza' else 62
        hl = giza_hl if lab == 'Giza' else 0
        if hl > 0:
            glow(c, x, y - 10, 90, 'amber', 0.6 * hl * a)
        if causeways > 0 and i % 3 == 0:
            line(c, x + 10, y, _bx(y) - 18, y, (240, 225, 190), a * pr, 4, causeways)
        sc = back(pr)
        c.save(); c.translate(x, y + 14); c.scale(sc, sc)
        wpyr(c, 0, 0, s, 'amber' if hl > 0.5 else (240, 215, 160), a)
        c.restore()
    if labels:
        for (y, lab, n) in PYR_SITES:
            if lab and pyr >= 1:
                text(c, lab, _bx(y) - 170 - (30 if n > 1 else 0), y + 12, 36, 'sans', 700, INK, align='right', alpha=a * 0.9, shadow=False)
        if nile:
            c.save(); c.translate(_nx(560) + 70, 560); c.rotate(90)
            text(c, 'NILE (today)', 0, 0, 34, 'sans', 800, (20, 70, 110), alpha=a, shadow=False, track=3)
            c.restore()
        # north arrow
        arrow(c, 1800, 200, 1800, 110, INK, a * 0.8, 6, 1, 22)
        text(c, 'N', 1800, 250, 34, 'sans', 800, INK, alpha=a * 0.8, shadow=False)


def lerp_col(c1, c2, p):
    return tuple(int(lerp(a, b, p)) for a, b in zip(c1, c2))


# =====================================================================================
# cue: estimated time (s) at which a phrase is spoken within the beat
# =====================================================================================
def cue(ctx, dur, phrase, off=0.0):
    say = ctx['beat']['say']
    k = say.find(phrase)
    if k < 0:
        return 0.0
    lead = 0.25 if ctx['i'] == 0 else 0.0
    vl = dur - 0.32 - lead
    return lead + vl * k / max(1, len(say)) + off


# =====================================================================================
# COLD OPEN
# =====================================================================================
def b0(c, t, dur, ctx):
    u = t / dur
    sky(c, (10, 30, 50), (60, 110, 120), 820)
    stars(c, t, 0.9)
    sun(c, 1450, 300, 60, 0.8, (255, 200, 120))
    # camera: start on the tiny human at the base, tilt up the face, then pull back
    z = kf(t, [(0, 2.4), (dur * 0.45, 1.9), (dur * 0.85, 1.0), (dur, 0.96)])
    cx_ = kf(t, [(0, 640), (dur * 0.45, 900), (dur * 0.85, 960), (dur, 960)])
    cy_ = kf(t, [(0, 930), (dur * 0.45, 420), (dur * 0.85, 560), (dur, 560)])
    with look(c, z, cx_, cy_):
        ground(c, 980, (150, 110, 70), 1, light=(120, 88, 58))
        glow(c, 960, 620, 900, 'amber', 0.18)
        wpyr(c, 900, 990, 1300, 'amber', 1.0, 1.0, 30, 0.62)
        # flickering block outlines over the face
        r = rng(1)
        hgt = 1300 * 0.64
        for k in range(70):
            fy = r.random() * 0.92; fx = r.random()
            yy = 990 - hgt * fy
            halfw = 650 * (1 - fy)
            xx = lerp(900 - halfw + 104 * fy, 900 + 104 * fy, fx)
            ph = (t * 1.3 + r.random() * 5) % 3
            al = clamp(1 - abs(ph - 0.5) * 2) * 0.7
            if al > 0:
                rrect(c, xx - 18, yy - 12, 36, 24, 2, None, al, stroke=((255, 236, 180), 2))
        # tiny human at the base
        person(c, 640, 985, 34, 'cream', 1, walk=None)
        glow(c, 640, 965, 40, 'cream', 0.3)
        # 45-storey tower for scale
        tp = prog(t, dur * 0.55, 1.2, ease_out)
        if tp > 0:
            tx = lerp(1900, 1680, tp)
            th = 1300 * 0.64
            rrect(c, tx - 70, 990 - th, 140, th, 4, (30, 60, 72), tp)
            for fl in range(45):
                yy = 990 - th + 10 + fl * (th - 14) / 45
                for wx in range(4):
                    lit = ((fl * 7 + wx * 3) % 5) == 0
                    c.drawRect(skia.Rect(tx - 56 + wx * 30, yy, tx - 56 + wx * 30 + 20, yy + 9), P('amber' if lit else (60, 100, 110), tp * 0.9))
            tag(c, '45 storeys', tx, 990 - th - 30, 44, 'cream', 'ink', tp * prog(t, dur * 0.62, 0.5))
    a1 = win(t, cue(ctx, dur, 'Millions') - 0.2, dur * 0.62)
    text(c, 'MILLIONS OF BLOCKS', W / 2, 150, 76, 'black', 400, 'cream', alpha=a1, reveal=prog(t, cue(ctx, dur, 'Millions'), 1.0, smooth))


def b1(c, t, dur, ctx):
    t2 = cue(ctx, dur, 'And it went up')
    a = win(t, -1, t2 + 0.2)
    if a > 0:
        with cam(c, t, dur, (1.0, 1.06), ((0, 0), (-20, 0))):
            x0, x1, yb = 220, 1700, 900
            span = (-2600, 1400)
            X = lambda yr: lerp(x0, x1, (yr - span[0]) / (span[1] - span[0]))
            pr = prog(t, 0.1, t2 * 0.85, smooth)
            sweep = lerp(span[0], 1311, pr)
            line(c, x0, yb, x1, yb, 'muted', a, 5)
            for yr, lab in ((-2500, '2500 BC'), (-1000, '1000 BC'), (0, 'AD 1'), (1000, 'AD 1000')):
                text(c, lab, X(yr), yb + 52, 30, 'sans', 600, 'muted', alpha=a)
            # pyramid bar (146 m)
            PS = 380
            wpyr(c, X(-2560), yb, PS, 'amber', a)
            ytop = yb - PS * 0.64
            line(c, X(-2560) + 30, ytop, x1, ytop, 'amber', a * 0.6, 3, pr, dash=[14, 10])
            text(c, 'Great Pyramid · 146 m', X(-2560) + 220, ytop - 24, 40, 'sans', 800, 'amber', align='left', alpha=a)
            # other buildings pop up shorter
            blds = [(-2100, 0.35, 'temple'), (-1300, 0.55, 'obelisk'), (-280, 0.78, 'lighthouse'), (80, 0.33, 'arena'), (537, 0.38, 'dome'), (1100, 0.62, 'spire')]
            for yr, hf, kind in blds:
                if sweep < yr:
                    continue
                bp = clamp((sweep - yr) / 250)
                hh = (380 * 0.64) * hf * back(bp)
                bx = X(yr)
                col = (120, 170, 175)
                if kind == 'obelisk':
                    poly(c, [(bx - 16, yb), (bx - 10, yb - hh), (bx, yb - hh - 16), (bx + 10, yb - hh), (bx + 16, yb)], col, a)
                elif kind == 'lighthouse':
                    poly(c, [(bx - 34, yb), (bx - 18, yb - hh), (bx + 18, yb - hh), (bx + 34, yb)], col, a)
                    glow(c, bx, yb - hh, 30, 'amber', a * 0.8)
                elif kind == 'dome':
                    rrect(c, bx - 50, yb - hh * 0.6, 100, hh * 0.6, 4, col, a)
                    pa = skia.Path(); pa.addArc(skia.Rect(bx - 40, yb - hh, bx + 40, yb - hh * 0.2), 180, 180); c.drawPath(pa, P(col, a))
                elif kind == 'spire':
                    rrect(c, bx - 40, yb - hh * 0.55, 80, hh * 0.55, 4, col, a)
                    poly(c, [(bx - 14, yb - hh * 0.55), (bx, yb - hh), (bx + 14, yb - hh * 0.55)], col, a)
                else:
                    rrect(c, bx - 45, yb - hh, 90, hh, 6, col, a)
            # sweep marker
            sx = X(sweep)
            line(c, sx, yb - 300, sx, yb + 10, 'cream', a * 0.6, 3)
            circle(c, sx, yb, 10, 'cream', a)
            yrs = int(sweep + 2560)
            counter_txt = f'{max(0, yrs):,} years'
            text(c, 'STILL THE TALLEST', W / 2, 190, 40, 'sans', 800, 'amber', alpha=a, track=4, shadow=False)
            text(c, counter_txt, W / 2, 310, 110, 'black', 400, 'cream', alpha=a)
    a2 = win(t, t2, dur + 1)
    if a2 > 0:
        with cam(c, t - t2, dur - t2, (1.0, 1.05)):
            items = [('copper', 'COPPER'), ('stone', 'STONE'), ('wood', 'WOOD'), ('rope', 'ROPE')]
            for k, (kind, lab) in enumerate(items):
                tk = t2 + 0.15 + k * (dur - t2 - 1.0) / 4
                p = prog(t, tk, 0.45, back)
                if p <= 0:
                    continue
                x = 330 + k * 420; y = lerp(-200, 560, p)
                glow(c, x, 560, 200, 'amber', 0.18 * a2)
                if kind == 'copper':
                    chisel(c, x, y, 1.3, 0.3, a2)
                elif kind == 'stone':
                    pounder(c, x, y, 80, a2)
                elif kind == 'wood':
                    sledge(c, x - 140, y + 60, 280, a2, load=False)
                else:
                    rope_coil(c, x, y, 90, a2)
                text(c, lab, x, 820, 60, 'black', 400, 'cream', alpha=a2 * clamp(p))


def b2(c, t, dur, ctx):
    with cam(c, t, dur, (1.0, 1.07)):
        title(c, 'So how?', 180, 84, prog(t, 0.0, 0.4), 'cream')
        qa = win(t, 0.1, cue(ctx, dur, 'Slaves') + 0.1, 0.3)
        if qa > 0:
            for k in range(7):
                ang = t * 0.8 + k * 0.9
                qmark(c, W / 2 + math.cos(ang) * (260 + 40 * k), 600 + math.sin(ang) * 160, 60 + 10 * k, 'muted', qa * 0.5)
            qmark(c, W / 2, 560, 360 * (0.9 + 0.1 * math.sin(t * 4)), 'amber', qa)
            tag(c, 'guesses filled the gaps', W / 2, 960, 50, 'cream', 'ink', qa * prog(t, cue(ctx, dur, 'Guesses'), 0.4))
        cards = [('Slaves', 'SLAVES', 'whip'), ('A lost', 'LOST CIVILIZATION', 'city'), ('Even aliens', 'ALIENS', 'ufo')]
        for k, (ph, lab, kind) in enumerate(cards):
            t0 = cue(ctx, dur, ph) - 0.15
            p = prog(t, t0, 0.5, ease_out)
            if p <= 0:
                continue
            x = 400 + k * 560; y = 600
            c.save(); c.translate(x, y); c.scale(max(0.02, abs(math.cos((1 - p) * math.pi / 2))), 1)
            rrect(c, -240, -300, 480, 560, 26, (26, 50, 56), 1, shadow=True)
            rrect(c, -240, -300, 480, 560, 26, None, 1, stroke=('amber', 4))
            if kind == 'whip':
                whip(c, -90, -150, 1.2, 1, (230, 210, 180), t)
            elif kind == 'city':
                sunken_city(c, 0, -20, 380, t, 1)
            else:
                ufo(c, 0, -170, 260, t, 1, 1.0)
                yy = lerp(150, -40, (t * 0.5) % 1)
                stone(c, -40, yy, 80, 50, 'stone', 1)
            text(c, lab, 0, 220, 42 if len(lab) < 10 else 34, 'black', 400, 'cream', shadow=False, maxw=440)
            c.restore()
            qp = prog(t, t0 + 0.35, 0.4, back)
            qmark(c, x + 190, y - 280, 150 * qp, 'amber', clamp(qp))


def b3(c, t, dur, ctx):
    with cam(c, t, dur, (1.0, 1.06), ((0, 0), (0, -10))):
        # desk
        poly(c, [(-100, 700), (W + 100, 700), (W + 300, H + 100), (-300, H + 100)], (70, 46, 30), 1)
        for k in range(6):
            c.drawLine(-100, 730 + k * 60, W + 100, 730 + k * 60 + 20, P((90, 60, 40), 0.6, stroke=3))
        glow(c, W / 2, 500, 900, 'amber', 0.12)
        items = [('A logbook', 'A LOGBOOK'), ('A river', 'A LOST RIVER'), ("And the builders", 'THEIR GRAVES')]
        for k, (ph, lab) in enumerate(items):
            t0 = cue(ctx, dur, ph) - 0.1
            sc, al = slam(t, t0)
            if al <= 0:
                continue
            x = 400 + k * 560; y = 620
            shake = (1 - clamp((t - t0 - 0.32) / 0.3)) * 10 if t > t0 + 0.32 else 0
            c.save(); c.translate(x + math.sin(t * 60) * shake, y); c.scale(sc, sc)
            circle(c, 0, 40, 210, 'black', 0.25 * al)
            if k == 0:
                scroll_icon(c, 0, 0, 1.3, al)
            elif k == 1:
                river_icon(c, 0, 0, 1.3, al, t)
            else:
                tomb(c, 0, 90, 300, al)
            c.restore()
            if t > t0 + 0.3:
                pulse_ring(c, x, y + 20, t - t0, 'amber', 100, 260, 2.4, 3)
            text(c, lab, x, 900, 52, 'black', 400, 'cream', alpha=clamp((t - t0 - 0.25) / 0.3))
        title(c, 'The evidence has started talking', 200, 66, prog(t, 0.1, 0.6), 'cream', reveal=prog(t, 0.1, 1.5, smooth))


def cutaway(c, cx, by, B, a=1.0, king=0.0, relief=0.0, passages=1.0, xray=True, t=0):
    """Symmetric cutaway of the Great Pyramid (north = left)."""
    h = B * 0.636
    tri = ptri(cx, by, B)
    c.drawRect(skia.Rect(cx - B * 0.9, by, cx + B * 0.9, by + h * 0.5), P((22, 44, 46) if xray else (120, 90, 60), a))
    c.drawLine(cx - B * 0.9, by, cx + B * 0.9, by, P('muted', a * 0.5, stroke=3))
    poly(c, tri, (200, 160, 100) if not xray else (30, 80, 90), a)
    if xray:
        for k in range(1, 18):
            yy = by - h * k / 18; f = k / 18
            c.drawLine(cx - B / 2 * (1 - f), yy, cx + B / 2 * (1 - f), yy, P('muted', a * 0.15, stroke=1.5))
        c.drawPath(path(tri), P('muted', a * 0.8, stroke=4))
    lc = 'cream'
    # descending passage, ascending passage, grand gallery
    ent = (cx - B * 0.5 + B * 0.5 * 0.27, by - h * 0.12)
    polyline(c, [ent, (cx - B * 0.02, by + h * 0.18)], lc, a * 0.7 * passages, 6)
    asc0 = (cx - B * 0.13, by - h * 0.08)
    gal0 = (cx - B * 0.06, by - h * 0.17)
    gal1 = (cx + B * 0.02, by - h * 0.29)
    polyline(c, [asc0, gal0], lc, a * 0.7 * passages, 6)
    polyline(c, [gal0, gal1], lc, a * 0.7 * passages, 16)
    polyline(c, [gal0, (cx, by - h * 0.15)], lc, a * 0.6 * passages, 5)
    rrect(c, cx - B * 0.035, by - h * 0.17, B * 0.06, h * 0.035, 2, None, a * passages, stroke=(lc, 3))   # queen's chamber
    # king's chamber + relieving chambers
    kx, ky, kw, kh = cx + B * 0.02, by - h * 0.32, B * 0.09, h * 0.05
    if king > 0:
        glow(c, kx + kw / 2, ky, B * 0.12, 'amber', 0.6 * king * a)
    rrect(c, kx, ky - kh, kw, kh, 2, lerp_col((60, 120, 120), (255, 182, 39), king), a)
    for k in range(5):
        yy = ky - kh - 6 - k * h * 0.028
        col = lerp_col((120, 90, 90), (255, 182, 39), relief)
        c.drawRect(skia.Rect(kx - 6, yy - 8, kx + kw + 6, yy), P(GRANITE if relief < 0.05 else col, a))
        if k < 4:
            c.drawRect(skia.Rect(kx, yy - h * 0.028 + 2, kx + kw, yy - 8), P((20, 50, 56), a * 0.9))
    top = ky - kh - 6 - 4 * h * 0.028 - 8
    poly(c, [(kx - 10, top), (kx + kw / 2, top - h * 0.04), (kx + kw + 10, top)], GRANITE, a)
    return (kx, ky, kw, kh, top)


def b4(c, t, dur, ctx):
    t2 = cue(ctx, dur, 'and why one clue') - 0.3
    tt = t2 + 2.2
    z = kf(t, [(0, 1.0), (t2, 1.15), (tt, 2.2), (dur, 2.3)])
    with look(c, z, kf(t, [(0, 960), (t2, 960), (tt, 1000)]), kf(t, [(0, 560), (t2, 560), (tt, 520)])):
        r = cutaway(c, 960, 960, 1200, 1, king=prog(t, t2, 1.0), relief=prog(t, t2 + 0.6, 1.0), passages=prog(t, 0.2, 1.5), t=t)
        if t > t2 + 0.8:
            pulse_ring(c, r[0] + r[2] / 2, r[4] + 40, t, 'amber', 20, 120, 1.8, 3)
    # title types on
    a = clamp(prog(t, 0.1, 0.5))
    text(c, 'HOW THE PYRAMIDS WERE', W / 2, 160, 74, 'black', 400, 'cream', alpha=a * win(t, -1, t2 + 0.3), reveal=prog(t, 0.2, 1.6, smooth))
    text(c, '*ACTUALLY* BUILT', W / 2, 250, 74, 'black', 400, 'cream', alpha=a * win(t, -1, t2 + 0.3), reveal=prog(t, 1.2, 1.0, smooth))
    labs = [('how', 'HOW'), ('who built', 'WHO'), ('why one clue', 'THE HIDDEN CLUE')]
    for k, (ph, lab) in enumerate(labs):
        t0 = cue(ctx, dur, ph)
        if k < 2:
            tag(c, lab, 360 + k * 300, 980, 50, 'amber', 'ink', prog(t, t0, 0.3) * win(t, t0, t2 + 0.3))
        else:
            tag(c, lab, W / 2, 180, 64, 'amber', 'ink', prog(t, t0 + 0.4, 0.4))


# =====================================================================================
# CHAPTER 1: A mountain on a deadline
# =====================================================================================
def b5(c, t, dur, ctx):
    t2 = cue(ctx, dur, 'Its ancient name') - 0.2
    tk = cue(ctx, dur, 'a king named')
    a1 = win(t, -1, t2)
    if a1 > 0:
        z = kf(t, [(0, 1.0), (t2, 2.4)])
        cfx, cfy = kf(t, [(0, (0.55, 0.5)), (t2, GIZA)])
        to = emap(c, cfx, cfy, z, a1, nile=prog(t, 0.2, 1.6, smooth))
        x, y = to(*GIZA)
        pin(c, x, y, t, 'Giza', a1, 1.2, size=52)
        text(c, 'EGYPT', *to(0.3, 0.55), 70, 'serif', 400, INK, alpha=a1 * 0.7, shadow=False)
        if t > tk:
            p = prog(t, tk, 0.5, back)
            c.save(); c.translate(1500, 560); c.scale(p, p)
            cartouche(c, 0, 0, 150, 420, 'KHUFU', a1)
            c.restore()
            tag(c, 'Fourth Dynasty', 1500, 860, 40, 'cream', 'ink', a1 * prog(t, cue(ctx, dur, 'Fourth'), 0.4))
    a2 = win(t, t2, dur + 1)
    if a2 > 0:
        with cam(c, t - t2, dur - t2, (1.0, 1.05)):
            sky(c, (14, 50, 70), (230, 150, 80), 820, a2)
            sp = prog(t, t2, dur - t2, smooth)
            sun(c, 1180, lerp(860, 520, sp), 90, a2)
            ground(c, 820, (150, 110, 70), a2)
            wpyr(c, 1180, 830, 700, 'amber', a2, 1, 20, 0.62)
            pharaoh(c, 380, 960, 520, a2, (18, 30, 34))
            cartouche(c, 640, 420, 110, 300, 'KHUFU', a2, 34)
            text(c, 'Akhet Khufu', 1180, 170, 96, 'serif', 400, 'amber', alpha=a2, reveal=prog(t, t2 + 0.2, 0.8))
            text(c, '"Horizon of Khufu"', 1180, 260, 56, 'serif', 400, 'cream', alpha=a2 * prog(t, cue(ctx, dur, 'the Horizon'), 0.6))


def b6(c, t, dur, ctx):
    with cam(c, t, dur, (1.0, 1.05), ((0, 20), (0, 0))):
        cx, by, B = 900, 860, 900
        h = B * 0.636
        # football field under the base
        fp = prog(t, cue(ctx, dur, "That's") , 0.8, ease_out)
        fx = lerp(-700, cx - B / 2 + 10, fp)
        fw = B * 110 / 230
        rrect(c, fx, by + 50, fw, 90, 4, (70, 140, 80), 1)
        for k in range(11):
            c.drawLine(fx + 20 + k * (fw - 40) / 10, by + 54, fx + 20 + k * (fw - 40) / 10, by + 136, P('white', 0.6, stroke=2))
        rrect(c, fx, by + 50, fw, 90, 4, None, 1, stroke=('white', 3))
        text(c, 'football field', fx + fw / 2, by + 185, 36, 'sans', 700, 'muted', alpha=fp)
        wpyr(c, cx, by, B, 'amber', 1, 1, 22, 0.66, sym=True)
        hp = prog(t, 0.3, 2.2, ease_out)
        hx = cx + B / 2 + 90
        arrow(c, hx, by, hx, by - h * hp, 'cream', 1, 6, 1, 26)
        text(c, f'{146 * hp:.0f} m', hx + 40, by - h * 0.55, 110, 'black', 400, 'amber', align='left')
        text(c, f'{481 * prog(t, cue(ctx, dur, "four hundred"), 1.2):.0f} ft', hx + 44, by - h * 0.55 + 90, 66, 'black', 400, 'cream', align='left',
             alpha=prog(t, cue(ctx, dur, 'four hundred') - 0.2, 0.4))
        bp = prog(t, 1.0, 2.0, ease_out)
        arrow(c, cx, by + 22, cx - B / 2 * bp, by + 22, 'cream', bp, 4, 1, 18)
        arrow(c, cx, by + 22, cx + B / 2 * bp, by + 22, 'cream', bp, 4, 1, 18)
        txt = f'{230 * bp:.0f} m base'
        tag(c, txt, cx, by - 40, 46, 'cream', 'ink', bp)


def b7(c, t, dur, ctx):
    t2 = cue(ctx, dur, 'Two point three million times') - 0.6
    tm = cue(ctx, dur, 'Most estimates')
    with cam(c, t, dur, (1.0, 1.06)):
        # left: counter + filling pyramid (whole beat, grows faster at the end)
        cx, by, B = 1300, 900, 900
        h = B * 0.636
        fillp = lerp(prog(t, 0.2, t2, smooth) * 0.6, 1.0, prog(t, t2, dur - t2 - 0.4, smooth))
        n = int(2300000 * fillp)
        rows = 20
        bh = h / rows
        c.save(); c.clipPath(path(ptri(cx, by, B)), doAntiAlias=True)
        poly(c, ptri(cx, by, B), (30, 80, 90), 1)
        filled_rows = fillp * rows
        for r_ in range(rows):
            if r_ >= filled_rows:
                break
            yy = by - (r_ + 1) * bh
            wrow = B * (1 - r_ / rows)
            nb = max(2, int(wrow / (bh * 1.6)))
            frac = clamp(filled_rows - r_)
            for k in range(int(nb * frac + 0.999)):
                x0 = cx - wrow / 2 + k * wrow / nb + (r_ % 2) * 8
                rrect(c, x0 + 1.5, yy + 1.5, wrow / nb - 3, bh - 3, 2, 'amber' if (k + r_) % 3 else 'gold', 1)
        c.restore()
        c.drawPath(path(ptri(cx, by, B)), P('amber', 0.8, stroke=3))
        text(c, f'{n:,}', 520, 330, 120, 'black', 400, 'amber')
        text(c, 'blocks', 520, 410, 50, 'sans', 700, 'cream')
        # single block on scale + pickup
        ts = cue(ctx, dur, 'with a typical') - 0.3
        p = prog(t, ts, 0.5, ease_in)
        if t > ts:
            sx, sy = 240, 860
            rrect(c, sx - 150, sy, 300, 40, 8, 'muted', 1)
            rrect(c, sx - 110, sy + 40, 220, 70, 8, (60, 90, 96), 1)
            text(c, '≈ 2.5 t', sx, sy + 92, 44, 'mono', 700, 'green', alpha=prog(t, ts + 0.5, 0.3), shadow=False)
            stone(c, sx - 90, lerp(300, sy - 120, p), 180, 120, 'stone', 1)
            tp = prog(t, cue(ctx, dur, 'Roughly the weight'), 0.6, ease_out)
            if tp > 0:
                text(c, '=', 445, 830, 90, 'black', 400, 'cream', alpha=tp)
                pickup(c, lerp(900, 650, tp), 960, 300, tp)
        tag(c, '× 2,300,000', cx, 220, 64, 'amber', 'ink', prog(t, t2 + 0.3, 0.5))


def b8(c, t, dur, ctx):
    with cam(c, t, dur, (1.0, 1.06), ((0, 0), (-10, -10))):
        gp = prog(t, 0, dur, smooth)
        ground(c, 900, (40, 90, 92), 1)
        wpyr(c, 1300, 900, 900, (90, 140, 130), 0.9, 0.15 + 0.85 * gp, 22)
        flip = prog(t, 0.2, 0.7, ease_io)
        frac = 0.0 if flip < 1 else prog(t, 0.9, dur - 1.2, lin)
        hourglass(c, 520, 560, 480, frac, t, rot=math.pi * (1 - flip), a=1)
        t1 = cue(ctx, dur, 'Herodotus') - 0.1
        t2 = cue(ctx, dur, 'Modern estimates') - 0.1
        for k, (tt, a_, b_) in enumerate(((t1, 'Herodotus', '20 years'), (t2, 'Modern estimate', '~26 years'))):
            p = prog(t, tt, 0.5, back)
            if p <= 0:
                continue
            x, y = 1300, 260 + k * 200
            c.save(); c.translate(x, y); c.scale(p, p)
            rrect(c, -330, -80, 660, 160, 22, 'panel', 0.95, shadow=True)
            rrect(c, -330, -80, 660, 160, 22, None, 1, stroke=('amber' if k else 'muted', 4))
            text(c, a_, 0, -14, 44, 'sans', 700, 'muted', shadow=False)
            text(c, b_, 0, 58, 64, 'black', 400, 'amber' if k else 'cream', shadow=False)
            c.restore()
        text(c, 'THE DEADLINE', 520, 190, 56, 'black', 400, 'cream', alpha=prog(t, 0.1, 0.5))


def b9(c, t, dur, ctx):
    with cam(c, t, dur, (1.0, 1.05)):
        tf = cue(ctx, dur, 'means setting') - 0.2
        parts = [('2,300,000', 'amber'), ('÷', 'muted'), ('(26 yrs', 'cream'), ('× 365 days', 'cream'), ('× 10 hrs)', 'cream')]
        cues = [0.0, cue(ctx, dur, 'Twenty-six') - 0.3, cue(ctx, dur, 'Twenty-six'), cue(ctx, dur, 'every single'), cue(ctx, dur, 'ten hours')]
        f = font('black', 64, 400)
        widths = [tw(s, f) for s, _ in parts]
        tot = sum(widths) + 26 * (len(parts) - 1)
        x = W / 2 - tot / 2
        ymath = kf(t, [(0, 470), (tf, 470), (tf + 0.6, 260)])
        for (s, col), w_, cu in zip(parts, widths, cues):
            p = prog(t, cu, 0.4, back)
            text(c, s, x + w_ / 2, ymath + (1 - clamp(p)) * 30, 64, 'black', 400, col, alpha=clamp(p))
            x += w_ + 26
        rp = prog(t, tf, 0.6, ease_out)
        if rp > 0:
            text(c, '= 1 block every', 760, 520, 70, 'sans', 800, 'cream', alpha=rp)
            text(c, '~2.5 minutes', 760, 680, 140, 'black', 400, 'amber', alpha=rp)
            text(c, 'for 26 years, nonstop', 760, 790, 46, 'sans', 600, 'muted', alpha=prog(t, cue(ctx, dur, 'For a quarter'), 0.5))
        # stopwatch: one revolution = "2:30"; blocks stack every lap
        laps = max(0.0, (t - 0.3) / 1.6)
        sx, sy = 1580, 700
        stopwatch(c, sx, sy, 140, laps % 1, 1, '2:30')
        nb = int(laps)
        for k in range(min(nb, 12)):
            stone(c, 1440 + (k % 4) * 72, 940 - (k // 4) * 48, 66, 44, 'stone', 1, 0.2)
        if laps % 1 < 0.15 and nb > 0:
            glow(c, sx, sy, 260, 'amber', 0.4 * (1 - (laps % 1) / 0.15))


def b10(c, t, dur, ctx):
    t2 = cue(ctx, dur, 'The sides line up') - 0.2
    a1 = win(t, -1, t2)
    if a1 > 0:
        with cam(c, t, t2, (1.0, 1.08)):
            wpyr(c, 960, 760, 1000, (90, 140, 130), a1 * 0.6, 1, 20)
            line(c, 360, 780, 1560, 780, 'amber', a1, 8)
            # spirit level
            rrect(c, 640, 830, 640, 90, 16, (230, 200, 90), a1, shadow=True)
            rrect(c, 820, 848, 280, 54, 26, (180, 230, 160), a1)
            off = math.sin(t * 5) * 110 * math.exp(-t * 0.9)
            circle(c, 960 + off, 875, 22, (240, 255, 240), a1)
            c.drawLine(925, 850, 925, 900, P(INK, a1, stroke=3)); c.drawLine(995, 850, 995, 900, P(INK, a1, stroke=3))
            text(c, 'LEVEL TO < 1 INCH', 960, 230, 84, 'black', 400, 'cream', alpha=a1 * prog(t, 0.5, 0.5))
            text(c, 'across 230 meters', 960, 310, 44, 'sans', 600, 'muted', alpha=a1 * prog(t, 0.9, 0.5))
    a2 = win(t, t2, dur + 1)
    if a2 > 0:
        tt = t - t2
        with cam(c, tt, dur - t2, (1.0, 1.06), ((0, 0), (-30, 0))):
            cx, cy, s = 760, 560, 470
            sq = [(cx - s / 2, cy - s / 2), (cx + s / 2, cy - s / 2), (cx + s / 2, cy + s / 2), (cx - s / 2, cy + s / 2)]
            cols = [shade(PAL['amber'], 1.0), shade(PAL['amber'], 0.8), shade(PAL['amber'], 0.62), shade(PAL['amber'], 0.9)]
            for k in range(4):
                poly(c, [sq[k], sq[(k + 1) % 4], (cx, cy)], cols[k], a2)
            pl = prog(tt, 0.3, 1.2)
            for (x1, y1, x2, y2) in ((cx, cy - s / 2 - 120, cx, cy + s / 2 + 120), (cx - s / 2 - 120, cy, cx + s / 2 + 120, cy)):
                line(c, x1, y1, lerp(x1, x2, pl), lerp(y1, y2, pl), 'cream', a2, 3, dash=[16, 10])
            for (lab, x, y) in (('N', cx, cy - s / 2 - 140), ('S', cx, cy + s / 2 + 180), ('W', cx - s / 2 - 160, cy + 18), ('E', cx + s / 2 + 160, cy + 18)):
                text(c, lab, x, y, 52, 'black', 400, 'cream', alpha=a2 * pl)
            # zoom bubble on the NE corner
            zp = prog(tt, 1.3, 0.6, back)
            if zp > 0:
                bx, by = 1450, 520
                line(c, cx + s / 2, cy - s / 2, bx - 220, by - 60, 'cream', a2 * 0.6, 3, clamp(zp))
                circle(c, bx, by, 250 * zp, (14, 40, 46), a2)
                circle(c, bx, by, 250 * zp, 'cream', a2, stroke=5)
                if zp > 0.9:
                    c.save(); c.clipPath(path([(bx + 250 * math.cos(k / 30 * 6.283), by + 250 * math.sin(k / 30 * 6.283)) for k in range(30)]), doAntiAlias=True)
                    c.drawLine(bx - 220, by + 220, bx + 200, by - 220, P('cream', a2, stroke=4))
                    c.drawLine(bx - 220, by + 220, bx + 160, by - 240, P('amber', a2, stroke=6))
                    c.restore()
                    text(c, 'a fraction', bx, by + 120, 44, 'sans', 800, 'amber', alpha=a2 * prog(tt, 1.8, 0.4))
                    text(c, 'of a degree', bx, by + 170, 44, 'sans', 800, 'amber', alpha=a2 * prog(tt, 1.8, 0.4))


def b11(c, t, dur, ctx):
    t2 = cue(ctx, dur, 'brought from Aswan') - 0.2
    a1 = win(t, -1, t2)
    if a1 > 0:
        z = kf(t, [(0, 1.0), (t2, 1.7)])
        with look(c, z, 980, kf(t, [(0, 560), (t2, 450)])):
            r = cutaway(c, 960, 980, 1300, a1, king=0.5, relief=0.0, t=t)
            kx, ky, kw, kh, top = r
            gp = prog(t, cue(ctx, dur, 'granite beams'), 0.6)
            glow(c, kx + kw / 2, ky - kh - 14, 120 * gp, 'amber', 0.7 * gp * a1)
            c.drawRect(skia.Rect(kx - 6, ky - kh - 14, kx + kw + 6, ky - kh - 6), P('amber', a1 * gp))
        tag(c, 'granite beams: up to ~80 t', W / 2, 170, 60, 'amber', 'ink', a1 * gp)
        tag(c, "King's Chamber", W / 2, 990, 44, 'cream', 'ink', a1 * prog(t, 0.6, 0.5))
    a2 = win(t, t2, dur + 1)
    if a2 > 0:
        to = emap(c, 0.6, 0.48, kf(t, [(t2, 1.3), (dur, 1.45)]), a2)
        ax, ay = to(*ASWAN); gx, gy = to(*GIZA)
        route = [to(*q) for q in NILE[2:]]
        rp = prog(t, t2 + 0.3, dur - t2 - 0.8, smooth)
        tip = polyline(c, route, 'cream', a2, 7, rp, dash=[18, 12])
        pin(c, ax, ay, t, 'Aswan', a2, t2, side='right', size=46)
        pin(c, gx, gy, t, 'Giza', a2, t2 + 0.3, side='left', size=46)
        if tip:
            stone(c, tip[0] - 30, tip[1] - 30, 60, 30, GRANITE, a2)
        tag(c, '~500 miles down the Nile', 480, 1000, 52, 'cream', 'ink', a2 * prog(t, t2 + 0.8, 0.5))


def b12(c, t, dur, ctx):
    tp = cue(ctx, dur, 'found the paperwork') - 0.1
    z = kf(t, [(0, 2.2), (dur * 0.5, 3.6), (dur, 3.8)])
    cfx, cfy = kf(t, [(0, GIZA), (dur * 0.5, (0.62, 0.25)), (dur, (0.63, 0.26))])
    to = emap(c, cfx, cfy, z, 1)
    gx, gy = to(*GIZA); wx, wy = to(*WADI)
    pin(c, gx, gy, t, 'Giza', 1, 0.0, side='left')
    tw0 = cue(ctx, dur, 'Red Sea')
    pin(c, wx, wy, t, 'Wadi al-Jarf', 1, tw0 - 0.3, side='right')
    text(c, 'RED SEA', *to(0.715, 0.37), 46, 'sans', 800, (120, 180, 200), alpha=prog(t, tw0, 0.6) * (1 - prog(t, tp - 0.3, 0.3)), track=4, shadow=False)
    p = prog(t, tp, 0.5, back)
    if p > 0:
        flash(c, t, tp, 0.35)
        c.save(); c.translate(wx + 40, wy - 250); c.scale(p, p); c.rotate(-4)
        papyrus(c, -230, -150, 460, 300, 1, 1, 5, seed=9, glow_a=0.35)
        c.restore()
        text(c, 'THE PAPERWORK', W / 2, 1000, 92, 'black', 400, 'amber', alpha=clamp(p))


# =====================================================================================
# CHAPTER 2: The diary of Merer
# =====================================================================================
def caves_scene(c, t, a=1.0):
    sky(c, (90, 160, 190), (240, 210, 160), 560, a)
    water(c, 520, t, RIVER, a * 0.9, 4, 80, 1100, W + 200)
    for (x, w, h, col) in ((-100, 900, 330, (170, 120, 80)), (420, 800, 260, (190, 140, 90)), (850, 520, 200, (160, 112, 72))):
        poly(c, [(x, 640), (x + w * 0.15, 640 - h * 0.8), (x + w * 0.35, 640 - h), (x + w * 0.6, 640 - h * 0.85), (x + w * 0.85, 640 - h * 0.6), (x + w, 640)], col, a)
    ground(c, 620, (214, 176, 118), a, amp=8)
    for (x, s) in ((160, 1.0), (420, 0.8), (640, 0.9)):
        pa = skia.Path(); pa.addArc(skia.Rect(x - 70 * s, 520 * 1 + 40 - 90 * s, x + 70 * s, 640 + 40 * s), 180, 180); pa.close()
        c.drawPath(pa, P((40, 28, 22), a))


def kneeler(c, x, y, h, t, col=(40, 60, 66), a=1.0, k=0):
    """Kneeling archaeologist facing right, brushing the sand. Returns brush tip."""
    pw = P(col, a, stroke=h * 0.1)
    knee = (x + h * 0.25, y); hip = (x, y - h * 0.3)
    c.drawLine(x - h * 0.22, y, knee[0], y, pw)
    c.drawLine(knee[0], y, hip[0], hip[1], pw)
    sh = (x + h * 0.22, y - h * 0.72)
    c.drawLine(hip[0], hip[1], sh[0], sh[1], pw)
    circle(c, sh[0] + h * 0.1, sh[1] - h * 0.12, h * 0.11, col, a)
    rrect(c, sh[0] - h * 0.04, sh[1] - h * 0.26, h * 0.3, h * 0.05, 3, (200, 170, 110), a)
    ang = 0.95 + math.sin(t * 6 + k) * 0.22
    ex, ey = sh[0] + math.cos(ang) * h * 0.62, sh[1] + math.sin(ang) * h * 0.62
    c.drawLine(sh[0], sh[1] + h * 0.05, ex, ey, pw)
    rrect(c, ex - 6, ey - 6, h * 0.16, h * 0.07, 3, (200, 160, 90), a)
    return ex, ey


def b13(c, t, dur, ctx):
    with cam(c, t, dur, (1.0, 1.1), ((0, 0), (-40, -20))):
        caves_scene(c, t)
        for k, x in enumerate((260, 800, 1340)):
            reveal = prog(t, cue(ctx, dur, 'found papyrus') - 2.6 + k * 0.7, 2.0, smooth)
            h = 230; y = 930
            sx, sy = x + h * 0.95, y - 26
            if reveal > 0.5:
                glow(c, sx, sy, 180, 'amber', 0.5 * (reveal - 0.5) * 2)
            scroll(c, sx, sy, 250, 64, (226, 204, 152), 1)
            dune(c, sx, sy + 40, 380, 120 * (1 - reveal), (214, 176, 118), 1)
            ex, ey = kneeler(c, x, y, h, t, k=k)
            for j in range(4):
                ph = (t * 1.6 + j * 0.25 + k * 0.3) % 1
                circle(c, ex + 30 + ph * 70, ey + 4 - ph * 50, 5 * (1 - ph), (240, 214, 170), 1)
    tag(c, 'Wadi al-Jarf', 260, 150, 56, 'cream', 'ink', prog(t, 0.2, 0.5))
    tag(c, "Khufu's port", 260, 230, 42, 'amber', 'ink', prog(t, cue(ctx, dur, 'working port'), 0.5))
    tag(c, "Pierre Tallet's team", 1560, 150, 46, 'cream', 'ink', prog(t, cue(ctx, dur, 'Pierre'), 0.5))


def b14(c, t, dur, ctx):
    with cam(c, t, dur, (1.0, 1.05)):
        r = rng(4).random((80, 5))
        ap = prog(t, 0.6, 2.2, ease_io)
        for k, (x, y, s, rt, vx) in enumerate(r):
            gx = 360 + (k % 10) * 70; gy = 330 + (k // 10) * 62
            sx = W / 2 + (x - 0.5) * 1800 + math.sin(t * 2 + k) * 30
            sy = -100 + ((y * H + t * (120 + vx * 120)) % (H + 200))
            px, py = lerp(sx, gx, ap), lerp(sy, gy, ap)
            rot = lerp(rt * 360 + t * 90, 0, ap)
            c.save(); c.translate(px, py); c.rotate(rot)
            ww, hh = 56 + s * 8, 48
            poly(c, [(-ww / 2, -hh / 2), (ww / 2 - 6, -hh / 2 + 3), (ww / 2, hh / 2 - 4), (-ww / 2 + 5, hh / 2)], (226, 204, 152), 1)
            glyph(c, -10, 0, 18, GLYPHS[k % len(GLYPHS)]); glyph(c, 12, 4, 16, GLYPHS[(k * 3) % len(GLYPHS)])
            c.restore()
        n = int(800 * prog(t, 0.6, 2.5))
        text(c, f'~{n}', 1360, 520, 200, 'black', 400, 'amber')
        text(c, 'fragments', 1360, 610, 60, 'sans', 700, 'cream')
        stamp(c, 'OLDEST INSCRIBED PAPYRI', 960, 930, t, cue(ctx, dur, 'oldest known'), 58, 'amber', -3)
        tag(c, '4,500+ years old', 1360, 740, 48, 'cream', 'ink', prog(t, cue(ctx, dur, 'more than four'), 0.5))


def official(c, x, y, h, a=1.0, col=(52, 40, 34), t=0):
    """Faceless Egyptian official facing right, holding a reed pen. Returns the hand position."""
    leg = h * 0.42
    pw = P(col, a, stroke=h * 0.07)
    c.drawLine(x - h * 0.05, y - leg, x - h * 0.08, y, pw); c.drawLine(x + h * 0.05, y - leg, x + h * 0.1, y, pw)
    poly(c, [(x - h * 0.17, y - leg * 0.62), (x + h * 0.19, y - leg * 0.62), (x + h * 0.12, y - h * 0.5), (x - h * 0.12, y - h * 0.5)], (240, 234, 216), a)
    rrect(c, x - h * 0.11, y - h * 0.83, h * 0.22, h * 0.36, h * 0.08, col, a)
    circle(c, x + h * 0.02, y - h * 0.91, h * 0.085, col, a)
    poly(c, [(x - h * 0.1, y - h * 0.99), (x + h * 0.08, y - h * 0.99), (x + h * 0.06, y - h * 0.86), (x - h * 0.13, y - h * 0.8)], (16, 16, 18), a)
    sw = math.sin(t * 3) * 0.1
    hx, hy = x + h * 0.25, y - h * 0.66 + sw * h * 0.1
    c.drawLine(x + h * 0.04, y - h * 0.76, hx, hy, pw)
    c.drawLine(x - h * 0.06, y - h * 0.76, x - h * 0.1, y - h * 0.5, pw)
    c.drawLine(hx, hy, hx + h * 0.08, hy - h * 0.13, P((150, 110, 60), a, stroke=max(2, h * 0.015)))
    return hx, hy


def b15(c, t, dur, ctx):
    with cam(c, t, dur, (1.0, 1.06), ((0, 0), (-30, 0))):
        water(c, 820, t, RIVER, 0.9, 6, 300)
        bp = prog(t, cue(ctx, dur, 'crew of boatmen') - 0.4, 1.0, ease_out)
        boat2(c, lerp(2200, 1360, bp), 820, 600, 1, t, load=2, sail=True, crew=5)
        mx, my = 560, 900
        poly(c, [(mx - 300, my + 10), (mx + 260, my + 10), (mx + 300, my + 200), (mx - 340, my + 200)], (190, 150, 100), 1)
        hx, hy = official(c, mx, my, 460, 1, t=t)
        lp = prog(t, cue(ctx, dur, 'kept a logbook') - 0.2, 0.6, back)
        if lp > 0:
            c.save(); c.translate(hx + 60, hy - 40); c.scale(lp, lp)
            papyrus(c, 0, -90, 280, 200, 1, 1, 4, seed=15, write=prog(t, cue(ctx, dur, 'kept a logbook'), 1.5), glow_a=0.3)
            c.restore()
        np_ = prog(t, cue(ctx, dur, 'He was an inspector') - 0.3, 0.6, ease_out)
        x = lerp(-500, 120, np_)
        rrect(c, x, 140, 640, 160, 18, 'amber', np_, shadow=True)
        text(c, 'MERER', x + 40, 225, 80, 'black', 400, INK, align='left', alpha=np_, shadow=False)
        text(c, 'Inspector · middle-ranking official', x + 42, 275, 32, 'sans', 700, INK, align='left', alpha=np_, shadow=False)


def b16(c, t, dur, ctx):
    t2 = cue(ctx, dur, 'And it dates') - 0.2
    with cam(c, t, dur, (1.0, 1.05)):
        up = prog(t, 0.2, 1.4, ease_out)
        py = 150
        ph = 560
        papyrus(c, 300, py, 1320, ph, 1, up, 6, seed=21, write=prog(t, 0.8, t2 - 0.6, lin), cols=2, days=True)
        if up > 0.6:
            text(c, 'DAY', 380, py - 20, 34, 'sans', 800, 'amber', align='left', alpha=up, track=3, shadow=False)
            text(c, 'ENTRY', 1000, py - 20, 34, 'sans', 800, 'amber', align='left', alpha=up, track=3, shadow=False)
        a2 = prog(t, t2, 0.6)
        if a2 > 0:
            x0, x1, yy = 300, 1400, 880
            rp = prog(t, t2 + 0.2, 1.8, smooth)
            rrect(c, x0, yy - 20, x1 - x0, 40, 20, 'panel2', a2)
            rrect(c, x0, yy - 20, (x1 - x0) * 27 / 28 * rp, 40, 20, 'amber', a2)
            text(c, "Khufu's reign", x0, yy - 50, 36, 'sans', 700, 'muted', align='left', alpha=a2)
            text(c, f'Year {int(27 * rp)}', x0 + (x1 - x0) * 27 / 28 * rp, yy + 80, 50, 'black', 400, 'amber', alpha=a2)
            wpyr(c, 1680, 930, 280, 'amber', a2, 0.88, 12)
            tag(c, 'nearly done', 1680, 1010, 40, 'cream', 'ink', a2 * prog(t, cue(ctx, dur, 'nearing'), 0.4))


def giza_local(c, t, a=1.0, harbor=0.0, branch=0.0):
    """Local plan: Nile running N-S, Giza (west bank) and Tura (east bank)."""
    c.drawRect(skia.Rect(-500, -500, W + 500, H + 500), P((214, 178, 120), a))
    ys = list(range(-60, H + 80, 30))
    nx = lambda y: 1060 + 50 * math.sin(y * 0.006 + 0.5)
    poly(c, [(nx(y) - 260, y) for y in ys] + [(nx(y) + 260, y) for y in reversed(ys)], GREEN, a * 0.8)
    pts = [(nx(y), y) for y in ys]
    polyline(c, pts, RIVERD, a, 70); polyline(c, pts, RIVER, a, 54)
    if branch > 0:
        bp = [(560 + 30 * math.sin(y * 0.01), y) for y in ys]
        polyline(c, bp, RIVER, a * branch, 34)
    # Giza plateau
    for (dx, s) in ((0, 120), (-90, 100), (-160, 60)):
        wpyr(c, 420 + dx, 330 - dx * 0.6, s, 'amber', a)
    tag(c, 'GIZA', 360, 450, 46, 'cream', 'ink', a)
    # Tura quarries (east bank, a little south)
    for k in range(4):
        rrect(c, 1420 + (k % 2) * 70, 640 + (k // 2) * 50, 60, 36, 4, LIME, a)
    poly(c, [(1360, 760), (1450, 580), (1560, 560), (1640, 640), (1660, 780)], (196, 170, 128), a * 0.5)
    tag(c, 'TURA quarries', 1520, 840, 46, 'cream', 'ink', a)
    if harbor > 0:
        hx, hy = 560, 380
        rrect(c, hx - 40, hy - 50, 120, 100, 10, RIVER, a * harbor)
        for k in range(3):
            c.drawLine(hx - 40, hy - 30 + k * 30, hx - 70, hy - 30 + k * 30, P(WOODD, a * harbor, stroke=6))
    return nx


def b17(c, t, dur, ctx):
    with cam(c, t, dur, (1.0, 1.06), ((0, 0), (20, 0))):
        nx = giza_local(c, t, 1, branch=1.0)
        route = [(1400, 660), (nx(640), 640), (nx(500), 500), (760, 420), (560, 380), (470, 330)]
        p = prog(t, cue(ctx, dur, 'and sailed') - 0.8, dur - cue(ctx, dur, 'and sailed') + 0.3, smooth)
        polyline(c, route, 'cream', 1, 6, p, dash=[18, 12])
        bx, by = mover(c, route, p)
        boat2(c, bx, by, 180, 1, t, load=3, sail=True, dir=-1 if p > 0.02 else 1)
        tag(c, 'east bank', 1520, 900, 34, 'muted', 'ink', prog(t, 0.6, 0.5))
        tag(c, 'Akhet Khufu = the Great Pyramid', W / 2, 140, 52, 'amber', 'ink', prog(t, cue(ctx, dur, 'The Great Pyramid itself') - 0.2, 0.5))


def b18(c, t, dur, ctx):
    with cam(c, t, dur, (1.0, 1.05)):
        lines_ = [('Spend the night', 'Night at She Khufu'), ('Set sail', 'Sail at dawn'), ('Sail toward', 'Toward Akhet Khufu')]
        cues = [cue(ctx, dur, ph) for ph, _ in lines_]
        cur = sum(1 for cu in cues if t >= cu) - 1
        papyrus(c, 120, 200, 760, 560, 1, 1, 3, seed=31, hl=cur if cur >= 0 else None)
        tag(c, 'paraphrase', 500, 160, 34, 'muted', 'ink', prog(t, 0.2, 0.4))
        for k, ((ph, en), cu) in enumerate(zip(lines_, cues)):
            p = prog(t, cu, 0.5, ease_out)
            yy = 330 + k * 180
            if p > 0:
                line(c, 900, yy - 20, 900 + 60 * p, yy - 20, 'amber', p, 4)
                text(c, en, 1000 + (1 - p) * 40, yy, 62, 'sans', 800, 'cream' if k != cur else 'amber', align='left', alpha=p, maxw=880)
        # boat with moon -> sun cycle
        bx = lerp(1050, 1650, prog(t, cues[0], dur - cues[0], smooth))
        water(c, 950, t, RIVER, 0.9, 4, 160, 960, W + 100)
        boat2(c, bx, 950, 200, 1, t, load=3)
        ang = lerp(math.pi * 1.1, math.pi * 2.6, prog(t, cues[0], cues[2] - cues[0] + 1.0, smooth))
        ox, oy = 1400 + math.cos(ang) * 300, 960 + math.sin(ang) * 160
        night = math.sin(ang) > -0.2 and math.cos(ang) < 0 and ang < math.pi * 1.5
        if ang < math.pi * 1.6:
            circle(c, 1400 + math.cos(ang) * 300, 960 + math.sin(ang) * 160, 24, 'cream', 0.9)
        else:
            sun(c, ox, oy, 26, 0.9)
        tb = cue(ctx, dur, 'Almost boring')
        stamp(c, 'ROUTINE. REAL.', 1400, 790, t, tb + 0.3, 50, 'amber', -4)


def b19(c, t, dur, ctx):
    with cam(c, t, dur, (1.0, 1.05)):
        # calendar strip of 10-day blocks
        tc = cue(ctx, dur, 'Every ten days')
        for k in range(3):
            p = prog(t, tc - 0.6 + k * 0.25, 0.4, back)
            x = 260 + k * 480
            rrect(c, x, 150, 440, 110, 14, 'panel2', clamp(p))
            for d in range(10):
                circle(c, x + 30 + d * 42, 230, 12, 'amber' if (d + 1) <= ((t - tc) / 0.3) - k * 10 and k * 10 + d < (t - tc) / 0.3 else 'muted', clamp(p))
            text(c, f'10 days', x + 220, 200, 34, 'sans', 700, 'cream', alpha=clamp(p), shadow=False)
        # river shuttle
        water(c, 520, t, RIVER, 0.9, 5, 200)
        text(c, 'TURA', 160, 480, 46, 'black', 400, 'cream')
        text(c, 'GIZA', 1760, 480, 46, 'black', 400, 'cream')
        trip = cue(ctx, dur, 'One way')
        tt = max(0, t - trip)
        ph = (tt / 2.4) % 2
        bx = lerp(320, 1600, smooth(ph if ph < 1 else 2 - ph))
        boat2(c, bx, 560, 240, 1, t, load=3 if ph < 1 else 0, dir=1 if ph < 1 else -1)
        tag(c, 'one way: 2-3 days', W / 2, 410, 42, 'cream', 'ink', prog(t, trip, 0.5))
        # tally of blocks
        nb = int(30 * prog(t, cue(ctx, dur, 'carrying around') - 0.2, 2.2, lin))
        for k in range(nb):
            stone(c, 200 + (k % 10) * 88, 960 - (k // 10) * 60, 80, 52, LIME, 1, 0.2)
        if nb:
            text(c, f'≈ {nb} blocks', 1500, 900, 72, 'black', 400, 'amber')
            text(c, '2-3 tonnes each', 1500, 960, 40, 'sans', 700, 'cream', alpha=prog(t, cue(ctx, dur, 'of two to three'), 0.5))


def b20(c, t, dur, ctx):
    t2 = cue(ctx, dur, 'Tura limestone') - 0.4
    a1 = win(t, -1, t2)
    if a1 > 0:
        with cam(c, t, t2, (1.0, 1.08)):
            v = int(200 * prog(t, 0.1, 1.4))
            text(c, f'≈ {v}', W / 2, 470, 240, 'black', 400, 'amber', alpha=a1)
            text(c, 'blocks a month, from one crew', W / 2, 580, 58, 'sans', 700, 'cream', alpha=a1 * prog(t, 0.6, 0.5))
            for k in range(20):
                p = prog(t, 0.3 + k * 0.08, 0.3, back)
                stone(c, 330 + k * 62, 800, 54, 36, LIME, a1 * clamp(p), 0.2)
            stamp(c, 'NOT FILLER', W / 2, 220, t, cue(ctx, dur, "these weren't"), 60, 'red', -4, a1)
    a2 = win(t, t2, dur + 1)
    if a2 > 0:
        tt = t - t2
        with cam(c, tt, dur - t2, (1.0, 1.06)):
            sky(c, (20, 60, 80), (230, 160, 90), 860, a2)
            sun(c, 1600, 260, 70, a2)
            ground(c, 860, (170, 128, 80), a2)
            cx, by, B = 900, 870, 1100
            h = B * 0.636
            steps = 14
            for k in range(steps):     # stepped grey core
                y0 = by - h * (k + 1) / steps; ww = B * (1 - (k + 1) / steps) + 40
                rrect(c, cx - ww / 2 + 20, y0, ww - 40, h / steps + 1, 0, (130, 130, 120) if k % 2 else (120, 120, 112), a2)
            cp = prog(tt, 0.4, dur - t2 - 1.4, smooth)
            c.save(); c.clipRect(skia.Rect(0, by - h * cp, W, by + 2))
            wpyr(c, cx, by, B, LIME, a2, 1, None, 0.8, sym=True)
            c.restore()
            if cp > 0.05:
                yy = by - h * cp
                line(c, cx - B / 2 * (1 - cp), yy, cx + B / 2 * (1 - cp), yy, 'amber', a2, 4)
            gl = prog(tt, dur - t2 - 1.6, 1.2, smooth)
            if gl > 0:
                gx = lerp(cx - B / 2, cx + B / 2, gl)
                glow(c, gx, by - h * 0.5, 260, (255, 230, 170), 0.6 * a2 * (1 - abs(gl - 0.5) * 1.6))
            tag(c, 'white Tura casing', cx, 160, 56, 'cream', 'ink', a2 * prog(tt, 0.3, 0.5))


def b21(c, t, dur, ctx):
    with cam(c, t, dur, (1.0, 1.05)):
        th = cue(ctx, dur, 'Tallet identifies') - 0.3
        nodes = [('KHUFU', 'the king', 0.0, 520, 200), ('ANKHHAF', "half-brother · head of the king's works", cue(ctx, dur, 'Ankhhaf') - 0.3, 520, 480),
                 ('MERER', 'inspector', 0.4, 520, 780)]
        for k, (nm, sub, tk, x, y) in enumerate(nodes):
            p = prog(t, tk, 0.5, back)
            if p <= 0:
                continue
            c.save(); c.translate(x, y); c.scale(p, p)
            rrect(c, -330, -80, 660, 160, 20, 'amber' if k == 1 else 'panel2', 1, shadow=True)
            text(c, nm, 0, -2, 64, 'black', 400, INK if k == 1 else 'cream', shadow=False)
            text(c, sub, 0, 50, 30, 'sans', 700, INK if k == 1 else 'muted', shadow=False, maxw=620)
            c.restore()
        line(c, 520, 280, 520, 400, 'cream', 0.8, 5, prog(t, cue(ctx, dur, 'Ankhhaf'), 0.4))
        line(c, 520, 560, 520, 700, 'cream', 0.8, 5, prog(t, 0.5, 0.4))
        # map inset: harbor beside Giza
        p = prog(t, cue(ctx, dur, 'director of'), 0.6, ease_out)
        if p > 0:
            c.save(); c.translate(1380, 560); c.scale(0.5 * p, 0.5 * p); c.translate(-960, -540)
            c.clipRect(skia.Rect(0, 0, W, H))
            giza_local(c, t, 1, harbor=prog(t, th, 0.6), branch=prog(t, th, 0.6))
            c.restore()
            rrect(c, 1380 - 480 * p, 560 - 270 * p, 960 * p, 540 * p, 10, None, 1, stroke=('cream', 4))
            if t > th:
                pulse_ring(c, 1380 + (560 - 960) * 0.5, 560 + (380 - 540) * 0.5, t, 'amber', 10, 70)
                tag(c, 'Ro-She Khufu: a harbor at Giza', 1380, 920, 44, 'amber', 'ink', prog(t, th, 0.5))


def b22(c, t, dur, ctx):
    td = cue(ctx, dur, 'The answer was buried') - 0.3
    dive = prog(t, td, dur - td, ease_io)
    with look(c, 1.0 + 0.15 * dive, 960, 540 + 520 * dive):
        sky(c, (100, 170, 200), (240, 214, 170), 700)
        sun(c, 400, 200, 60, 0.9)
        ground(c, 700, (214, 176, 118), 1, amp=6)
        giza_trio(c, 700, 720, 1.1)
        # modern Nile far away on the right
        poly(c, [(1600, 700), (1700, 700), (1760, 760), (1660, 760)], RIVER, 1)
        for k in range(4):
            palm(c, 1560 + k * 70, 712, 70, t)
        tag(c, 'Nile today', 1680, 640, 36, 'cream', 'ink', prog(t, 0.6, 0.5))
        # stranded boat
        bp = prog(t, cue(ctx, dur, 'So how do you sail') - 0.3, 0.6, back)
        if bp > 0:
            boat2(c, 1250, 850, 300, clamp(bp), 0, load=2)
            qmark(c, 1250, 640, 170 * bp, 'amber', clamp(bp))
        # below the sand: buried channel
        c.drawRect(skia.Rect(-200, 960, W + 200, 2000), P((180, 140, 92), 1))
        for k in range(6):
            c.drawLine(-200, 1020 + k * 70, W + 200, 1020 + k * 70 + 10 * math.sin(k), P((160, 120, 80), 0.6, stroke=4))
        pa = skia.Path(); pa.moveTo(200, 1250); pa.cubicTo(600, 1450, 1300, 1450, 1700, 1250)
        pa.lineTo(1700, 1320); pa.cubicTo(1300, 1520, 600, 1520, 200, 1320); pa.close()
        c.drawPath(pa, P((90, 120, 130), dive))
        c.drawPath(pa, P('amber', dive * (0.5 + 0.5 * math.sin(t * 4)), stroke=4))
        text(c, 'a buried river?', 960, 1560, 64, 'black', 400, 'amber', alpha=dive)
    text(c, 'A harbor... at the pyramids?', W / 2, 150, 66, 'serif', 400, INK, alpha=prog(t, 0.2, 0.6) * (1 - dive), shadow=False)


# =====================================================================================
# CHAPTER 3: The lost river
# =====================================================================================
def b23(c, t, dur, ctx):
    with cam(c, t, dur, (1.0, 1.06)):
        valley(c, t, 1, pyr=prog(t, 0, 1.2) * 40 if t > 0 else 0, labels=True)
        y = 205
        x0 = _bx(y) - 70; x1 = _nx(y)
        p = prog(t, cue(ctx, dur, 'more than five') - 0.6, 1.2, ease_out)
        line(c, x0, y, lerp(x0, x1, p), y, 'red', 1, 7)
        circle(c, x0, y, 10, 'red', 1)
        if p > 0.95:
            circle(c, x1, y, 10, 'red', 1)
        tag(c, '5+ miles to the Nile', (x0 + x1) / 2, y - 40, 54, 'cream', 'red', p, bga=0.9)


def b24(c, t, dur, ctx):
    with cam(c, t, dur, (1.0, 1.06)):
        # Egypt outline with orbiting satellite
        b = _eg(); s = 6.0
        c.save(); c.translate(1380, 560); c.scale(s, s); c.translate(-b.centerX(), -b.centerY())
        for pa in world()['eg']:
            c.drawPath(pa, P((206, 160, 92), 0.9)); c.drawPath(pa, P('cream', 0.9, stroke=1.5 / s))
        c.restore()
        ang = t * 0.9
        sx, sy = 1380 + math.cos(ang) * 430, 560 + math.sin(ang) * 170 - 60
        c.drawOval(skia.Rect(1380 - 430, 500 - 170, 1380 + 430, 500 + 170), P('cream', 0.3, stroke=2))
        satellite(c, sx, sy, 1.0, ang * 30)
        # journal card
        p = prog(t, 0.2, 0.7, ease_out)
        x = lerp(-600, 160, p)
        rrect(c, x, 220, 560, 700, 16, (240, 236, 226), 1, shadow=True)
        rrect(c, x, 220, 560, 120, 16, (30, 90, 110), 1)
        text(c, 'Communications', x + 280, 270, 36, 'serif', 400, 'cream', shadow=False)
        text(c, 'Earth & Environment', x + 280, 316, 36, 'serif', 400, 'cream', shadow=False)
        text(c, '2024', x + 280, 520, 150, 'black', 400, (30, 90, 110), shadow=False)
        for k in range(5):
            rrect(c, x + 60, 600 + k * 40, 440 - (k % 2) * 80, 14, 7, (190, 190, 180), 1)
        tp = prog(t, cue(ctx, dur, 'Eman Ghoneim') - 0.3, 0.5)
        tag(c, 'Eman Ghoneim · UNC Wilmington', x + 280, 1000, 44, 'cream', 'ink', tp)


def b25(c, t, dur, ctx):
    with cam(c, t, dur, (1.0, 1.04)):
        for side in (0, 1):
            x0 = 80 + side * 900
            c.save(); c.clipRect(skia.Rect(x0, 220, x0 + 860, 900))
            c.drawRect(skia.Rect(x0, 220, x0 + 860, 900), P((214, 180, 126) if side == 0 else (10, 50, 56), 1))
            r = rng(8)
            for k in range(40):
                xx, yy = x0 + r.random() * 860, 220 + r.random() * 680
                if side == 0:
                    dune(c, xx, yy, 200, 22, (200, 164, 110), 0.7)
            if side == 1:
                sp = prog(t, cue(ctx, dur, 'they spotted') - 0.5, 3.5, smooth)
                sx = x0 + 860 * sp
                for k in range(30):
                    xx, yy = x0 + r.random() * 860, 220 + r.random() * 680
                    if xx < sx:
                        circle(c, xx, yy, 3, (60, 200, 180), 0.5)
                pts = [(x0 + 860 * k / 30, 560 + 120 * math.sin(k * 0.45) + 40 * math.sin(k * 1.3)) for k in range(31)]
                c.save(); c.clipRect(skia.Rect(x0, 220, sx, 900))
                for w_, al in ((60, 0.15), (34, 0.3)):
                    polyline(c, pts, 'amber', al, w_)
                polyline(c, pts, 'amber', 1, 8)
                c.restore()
                c.drawLine(sx, 220, sx, 900, P((120, 255, 220), 0.9, stroke=4))
                glow(c, sx, 560, 140, (120, 255, 220), 0.25)
            c.restore()
            rrect(c, x0, 220, 860, 680, 8, None, 1, stroke=('cream', 4))
            text(c, 'OPTICAL' if side == 0 else 'RADAR', x0 + 430, 190, 50, 'black', 400, 'cream' if side == 0 else (120, 255, 220))
        tag(c, 'a buried river channel', 1410, 990, 50, 'amber', 'ink', prog(t, cue(ctx, dur, 'The outline'), 0.5))
        satellite(c, 960 + math.sin(t) * 40, 110, 0.8, math.sin(t) * 10)


def b26(c, t, dur, ctx):
    with cam(c, t, dur, (1.0, 1.06), ((0, 0), (0, -30))):
        sky(c, (100, 170, 200), (240, 214, 170), 340)
        layers = [((214, 176, 118), 340, 470), ((190, 150, 100), 470, 600), ((170, 132, 92), 600, 740), ((226, 196, 140), 740, 840), ((150, 116, 84), 840, 1200)]
        for col, y0, y1 in layers:
            c.drawRect(skia.Rect(-200, y0, W + 200, y1), P(col, 1))
        # drill rig
        rx = 700
        c.drawLine(rx - 80, 340, rx, 90, P((60, 70, 76), 1, stroke=10)); c.drawLine(rx + 80, 340, rx, 90, P((60, 70, 76), 1, stroke=10))
        for k in range(4):
            c.drawLine(rx - 70 + k * 18, 320 - k * 60, rx + 70 - k * 18, 320 - k * 60, P((60, 70, 76), 1, stroke=5))
        dp = prog(t, 0.3, dur * 0.45, smooth)
        depth = lerp(340, 800, dp)
        rrect(c, rx - 14, 340, 28, depth - 340, 4, (90, 96, 100), 1)
        rot = (t * 8) % 1
        for k in range(int((depth - 340) / 30)):
            c.drawLine(rx - 14, 350 + k * 30 + rot * 30, rx + 14, 340 + k * 30 + rot * 30, P((140, 146, 150), 1, stroke=3))
        # core sample pulled out and displayed
        cp = prog(t, dur * 0.5, 0.8, back)
        if cp > 0:
            cx0 = 1150
            c.save(); c.translate(cx0, 260); c.scale(clamp(cp) * 0.2 + 0.8, 1)
            for col, y0, y1 in layers:
                c.drawRect(skia.Rect(0, (y0 - 340) * 0.9, 120, (min(y1, 860) - 340) * 0.9), P(col, clamp(cp)))
            rrect(c, -6, -6, 132, (860 - 340) * 0.9 + 12, 10, None, clamp(cp), stroke=('cream', 4))
            hl = prog(t, cue(ctx, dur, 'They found') , 0.5)
            rrect(c, -16, (740 - 340) * 0.9 - 6, 152, (840 - 740) * 0.9 + 12, 6, None, hl, stroke=('amber', 6))
            c.restore()
            tag(c, 'river sand, ~25 m down', 1320, 260 + (790 - 340) * 0.9 + 14, 46, 'amber', 'ink', prog(t, cue(ctx, dur, 'They found'), 0.5), align='left')
        tag(c, '~25 m', rx + 50, 800, 44, 'cream', 'ink', dp, align='left')


def b27(c, t, dur, ctx):
    with cam(c, t, dur, (1.0, 1.08), ((0, 0), (60, 0))):
        valley(c, t, 1, branch=1, glowb=0.6 + 0.4 * math.sin(t * 3), pyr=40, labels=False)
        p = prog(t, 0.3, 1.2, lambda x: x)
        s = 'AHRAMAT BRANCH'
        n = int(len(s) * p)
        c.save(); c.translate(_bx(560) + 90, 560); c.rotate(-90)
        tag(c, s[:n] if n else ' ', 0, 30, 70, 'amber', 'ink', 1 if n else 0)
        c.restore()
        tag(c, 'Ahramat = "pyramids" in Arabic', 1300, 980, 52, 'cream', 'ink', prog(t, cue(ctx, dur, 'Ahramat is'), 0.5))


def b28(c, t, dur, ctx):
    with cam(c, t, dur, (1.0, 1.05)):
        wp = prog(t, 0.2, 2.5, smooth)
        valley(c, t, 1, branch=1, water=wp, pyr=40, labels=False)
        items = [('It ran for', '≈ 40 miles long', 300), ('roughly a third', '≈ 1/3 mile wide', 560), ('at least twenty', '25+ m deep', 820)]
        for ph, lab, y in items:
            p = prog(t, cue(ctx, dur, ph), 0.5, back)
            if p > 0:
                line(c, _bx(y) + 30, y, 1150, y, 'cream', 1, 3, clamp(p))
                tag(c, lab, 1180, y + 20, 60, 'cream', 'ink', clamp(p), align='left')
        tag(c, 'like the Nile today', 1400, 1000, 40, 'amber', 'ink', prog(t, cue(ctx, dur, 'comparable'), 0.5))


def b29(c, t, dur, ctx):
    with cam(c, t, dur, (1.0, 1.08), ((0, 0), (40, 20))):
        n = 31 * prog(t, 0.3, cue(ctx, dur, 'Giza included') - 0.6, lin)
        valley(c, t, 1, branch=1, water=1, pyr=n + 0.001, labels=True, giza_hl=prog(t, cue(ctx, dur, 'Giza included') - 0.2, 0.4) * (0.6 + 0.4 * math.sin(t * 5)))
        text(c, f'{int(n)}', 1560, 560, 220, 'black', 400, 'amber')
        text(c, 'pyramids', 1560, 640, 54, 'sans', 800, INK, shadow=False)
        tag(c, 'built over ~1,000 years', 1520, 820, 40, 'cream', 'ink', prog(t, cue(ctx, dur, 'built over'), 0.5))


def b30(c, t, dur, ctx):
    with cam(c, t, dur, (1.0, 1.07)):
        sky(c, (100, 170, 200), (240, 214, 170), 420)
        ground(c, 420, (214, 176, 118), 1, amp=4)
        # perspective-free side diagram: pyramid (west) -> causeway -> temple on the riverbank (east)
        water(c, 640, t, RIVER, 1, 4, 600, 1350, W + 200)
        wpyr(c, 360, 720, 520, 'amber', 1, 1, 14)
        cp = prog(t, cue(ctx, dur, 'a causeway') - 0.3, 1.6, smooth)
        x0, x1 = 600, 1280
        rrect(c, x0, 690, (x1 - x0) * cp, 26, 4, (240, 220, 180), 1)
        rrect(c, x0, 716, (x1 - x0) * cp, 30, 4, (190, 160, 110), 1)
        if cp > 0.97:
            rrect(c, 1240, 600, 140, 120, 6, (240, 220, 180), 1)
            for k in range(4):
                c.drawRect(skia.Rect(1255 + k * 32, 630, 1270 + k * 32, 720), P((200, 176, 130), 1))
            tag(c, 'valley temple', 1310, 560, 38, 'cream', 'ink', prog(t, cue(ctx, dur, 'ends right'), 0.5))
        bp = prog(t, cue(ctx, dur, 'ends right'), 1.5, ease_out)
        boat2(c, lerp(1900, 1520, bp), 700, 240, 1, t, load=2)
        tag(c, 'causeway', 940, 800, 46, 'cream', 'ink', prog(t, cue(ctx, dur, 'a raised'), 0.5))
        tag(c, 'old river bank', 1650, 980, 42, (120, 200, 240), 'ink', prog(t, cue(ctx, dur, 'old channel'), 0.5))


def b31(c, t, dur, ctx):
    with cam(c, t, dur, (1.0, 1.06)):
        water(c, 820, t, RIVER, 1, 6, 300)
        ground(c, 800, GREEN, 1, amp=4, x0=-600, x1=W + 600) if False else None
        ground(c, 700, (190, 150, 96), 1, amp=4)
        giza_trio(c, 1250, 720, 0.75, 1, glowc='amber')
        poly(c, [(-100, 760), (W + 100, 760), (W + 100, 830), (-100, 830)], GREEN, 1)
        for k in range(9):
            palm(c, 80 + k * 230, 780, 140 + (k % 3) * 20, t)
        for k in range(3):
            bx = (k * 700 + t * 60) % (W + 600) - 300
            boat2(c, bx, 900, 220, 1, t, load=k % 2 * 2)
        t1 = 0.2; t2 = cue(ctx, dur, 'They were built') - 0.2
        text(c, 'NOT IN THE DESERT', W / 2, 330, 100, 'black', 400, 'muted', alpha=prog(t, t1, 0.4))
        cp = prog(t, t2 - 0.4, 0.4)
        line(c, 400, 300, 400 + 1120 * cp, 300, 'red', 1, 12)
        p = prog(t, t2, 0.5, back)
        c.save(); c.translate(W / 2, 520); c.scale(max(0.01, p), max(0.01, p))
        text(c, 'ON THE WATERFRONT', 0, 0, 120, 'black', 400, 'amber', alpha=clamp(p))
        c.restore()


def b32(c, t, dur, ctx):
    with cam(c, t, dur, (1.0, 1.05)):
        tag(c, '2022 · ancient pollen', 520, 160, 50, 'cream', 'ink', prog(t, 0.2, 0.5))
        mx, my, mr = 520, 560, 300
        circle(c, mx, my, mr + 20, (60, 70, 76), 1)
        circle(c, mx, my, mr, (220, 236, 220), 1)
        r = rng(12).random((14, 3))
        for k, (x, y, s) in enumerate(r):
            px = mx + (x - 0.5) * 420 + math.sin(t + k) * 6; py = my + (y - 0.5) * 420 + math.cos(t * 0.8 + k) * 6
            if math.dist((px, py), (mx, my)) > mr - 40:
                continue
            rr = 22 + s * 16
            col = [(200, 170, 60), (120, 160, 80), (180, 120, 140)][k % 3]
            for j in range(12):
                ang = j * math.pi / 6 + t * 0.3
                c.drawLine(px, py, px + math.cos(ang) * rr * 1.3, py + math.sin(ang) * rr * 1.3, P(col, 0.8, stroke=3))
            circle(c, px, py, rr, col, 1)
            circle(c, px, py, rr * 0.4, shade(col, 0.7), 1)
        # water-level gauge
        gx, gy0, gy1 = 1300, 220, 900
        rrect(c, gx - 60, gy0, 120, gy1 - gy0, 16, (20, 50, 56), 1, stroke=('cream', 4))
        tb = cue(ctx, dur, 'held enough')
        lvl = kf(t, [(0, 0.15), (tb, 0.75), (tb + 2.5, 0.75), (dur, 0.3)])
        c.drawRect(skia.Rect(gx - 52, lerp(gy1, gy0, lvl), gx + 52, gy1 - 8), P(RIVER, 1))
        yb = lerp(gy1, gy0, 0.7)
        line(c, gx - 90, yb, gx + 300, yb, 'amber', 1, 4, dash=[14, 8])
        text(c, 'enough for boats', gx + 90, yb - 20, 40, 'sans', 800, 'amber', align='left')
        era = 'Khufu\'s era' if t < tb + 2.5 else 'later'
        tag(c, era, gx, gy1 + 70, 44, 'cream', 'ink', prog(t, tb - 0.5, 0.5))
        tag(c, 'the Khufu Branch', 1600, 640, 46, (120, 200, 240), 'ink', prog(t, cue(ctx, dur, 'called the Khufu'), 0.5))


def b33(c, t, dur, ctx):
    with cam(c, t, dur, (1.0, 1.06)):
        tilt = 0.35 * math.cos(t * 2.6) * math.exp(-t * 0.5)
        def lf_(c, x, y, a):
            scroll_icon(c, x, y - 60, 0.7, a)
        def rf_(c, x, y, a):
            rrect(c, x - 30, y - 190, 60, 170, 8, (226, 196, 140), a)
            c.drawRect(skia.Rect(x - 30, y - 120, x + 30, y - 80), P((190, 150, 100), a))
        balance(c, W / 2, 300, tilt, 1, lf_, rf_, 420)
        text(c, "Merer's diary", W / 2 - 420, 900, 46, 'sans', 800, 'cream')
        text(c, 'river cores', W / 2 + 420, 900, 46, 'sans', 800, 'cream')
        cp = prog(t, cue(ctx, dur, 'But it lines up'), 0.6)
        if cp > 0:
            circle(c, W / 2, 190, 70, 'green', 0.25 * cp)
            check(c, W / 2, 190, 90, 'green', 1, cp)
        tag(c, 'The water came close.', W / 2, 1010, 54, 'amber', 'ink', prog(t, cue(ctx, dur, 'The water came'), 0.5))


def b34(c, t, dur, ctx):
    with cam(c, t, dur, (1.0, 1.05)):
        dp = prog(t, cue(ctx, dur, 'helped wind-blown') - 0.6, dur - cue(ctx, dur, 'helped wind-blown') + 0.2, smooth)
        valley(c, t, 1, branch=1, water=1, dry=dp, pyr=40, labels=False)
        sp = prog(t, 0.2, 2.0)
        sun(c, 1700, 180, 70 + 30 * sp, 0.6 + 0.4 * sp, (255, 170, 60))
        tag(c, '~4,200 years ago: drought', 1350, 980, 52, 'cream', 'red', prog(t, cue(ctx, dur, 'a drought'), 0.5), bga=0.9)
        for k in range(10):
            ph = (t * 0.5 + k * 0.1) % 1
            yy = 120 + k * 90
            line(c, 200 + ph * 900, yy, 300 + ph * 900, yy, 'cream', 0.8 * (1 - ph), 6)
        tag(c, 'wind', 300, 330, 44, 'cream', 'ink', sp)


def b35(c, t, dur, ctx):
    with cam(c, t, dur, (1.0, 1.06)):
        water(c, 720, t, RIVER, 1, 5, 400, 1100, W + 200)
        ground(c, 700, (214, 176, 118), 1, amp=4, x0=-600, x1=1150)
        bp = prog(t, 0.0, 1.5, ease_out)
        boat2(c, lerp(1900, 1450, bp), 760, 380, 1, t, load=0 if t > 2.0 else 3)
        up = prog(t, 1.6, 1.0, ease_io)
        sx = lerp(1350, 900, up); sy = lerp(640, 600, up) - math.sin(up * math.pi) * 120
        stone(c, sx - 80, sy, 160, 100, LIME, 1)
        tq = cue(ctx, dur, 'Where did two') - 0.2
        tag(c, '2 million blocks?', 560, 200, 66, 'cream', 'ink', prog(t, tq, 0.5))
        tc = cue(ctx, dur, 'And how do you move') - 0.2
        cp = prog(t, tc, 0.5, ease_out)
        if cp > 0:
            crane(c, 420, 760, 460, cp)
            cross(c, 560, 470, 340, 'amber', 1, prog(t, cue(ctx, dur, 'no crane') - 0.2, 0.4))


# =====================================================================================
# CHAPTER 4: Copper, sledges and wet sand
# =====================================================================================
def lin(p):
    return clamp(p)


def b36(c, t, dur, ctx):
    with cam(c, t, dur, (1.0, 1.08), ((0, 0), (0, -20))):
        c.drawRect(skia.Rect(-200, -200, W + 200, H + 200), P((214, 178, 120), 1))
        for k in range(10):
            dune(c, (k * 397) % W, 120 + (k * 173) % 900, 300, 30, (200, 162, 104), 0.6)
        # top-down pyramids (Khufu big, Khafre SW, Menkaure further SW)
        def top_pyr(cx, cy, s, a=1.0):
            sq = [(cx - s / 2, cy - s / 2), (cx + s / 2, cy - s / 2), (cx + s / 2, cy + s / 2), (cx - s / 2, cy + s / 2)]
            cols = [(240, 200, 120), (214, 170, 96), (180, 140, 76), (226, 186, 110)]
            for k in range(4):
                poly(c, [sq[k], sq[(k + 1) % 4], (cx, cy)], cols[k], a)
        top_pyr(860, 330, 360)
        top_pyr(560, 640, 330, 0.9)
        top_pyr(330, 900, 160, 0.9)
        tag(c, 'Great Pyramid', 860, 110, 46, 'cream', 'ink', prog(t, 0.2, 0.5))
        # quarry pit south of the Great Pyramid
        qp = prog(t, cue(ctx, dur, 'a quarry right') - 0.5, 0.8, back)
        qx, qy = 1200, 700
        if qp > 0:
            c.save(); c.translate(qx, qy); c.scale(qp, qp)
            poly(c, [(-260, -120), (-80, -170), (180, -140), (280, -40), (220, 140), (0, 180), (-220, 120), (-300, 0)], (150, 112, 70), 1)
            for k in range(5):
                for j in range(3):
                    rrect(c, -200 + k * 80, -90 + j * 70, 60, 44, 4, (190, 150, 100), 1)
            c.restore()
            tag(c, 'Quarry', qx + 120, qy - 210, 52, 'amber', 'ink', clamp(qp))
        # blocks looping from quarry to pyramid
        lp = prog(t, cue(ctx, dur, 'just south') , 0.6)
        if lp > 0:
            loop = [(1100, 600), (1000, 470), (960, 420)]
            back_ = [(980, 380), (1130, 470), (1230, 590)]
            arrow(c, 1110, 590, 990, 440, 'cream', lp, 8, 1, 30)
            for k in range(4):
                ph = (t * 0.4 + k * 0.25) % 1
                x, y = mover(c, [(1150, 640), (960, 420)], ph)
                stone(c, x - 18, y - 12, 36, 24, LIME, lp * (1 - abs(ph - 0.5) * 0.6))
        tag(c, 'barely traveled at all', 560, 1010, 50, 'cream', 'ink', prog(t, cue(ctx, dur, 'barely'), 0.5))
        arrow(c, 1780, 220, 1780, 120, INK, 0.8, 6, 1, 22)
        text(c, 'N', 1780, 270, 34, 'sans', 800, INK, alpha=0.8, shadow=False)


def b37(c, t, dur, ctx):
    with cam(c, t, dur, (1.0, 1.06)):
        c.save(); c.translate(160, 0)
        rrect(c, 1100, 160, 900, 800, 0, LIME, 1)
        for k in range(6):
            c.drawLine(1100, 260 + k * 130, 2000, 250 + k * 130, P((200, 196, 180), 1, stroke=3))
        poly(c, [(1100, 160), (1160, 400), (1120, 620), (1170, 960), (1100, 960)], (170, 166, 150), 1)
        # hammering cycle
        ph = (t * 1.3) % 1
        hit = ph < 0.08
        bk = smooth(clamp((ph - 0.08) / 0.5)) if ph < 0.58 else 1 - ease_in(clamp((ph - 0.58) / 0.42))
        chisel(c, 950, 560, 1.4, -math.pi / 2, 1)
        mallet(c, 735 - 70 * bk, 588 - 230 * bk, 1.3, 0.6 + 0.35 * bk, 1)
        if hit:
            glow(c, 782, 560, 70, 'amber', 0.7)
        if ph < 0.4:
            r = rng(int(t * 1.3))
            for k in range(8):
                a_ = r.random() * 2 * math.pi
                d = ph * 600 * (0.5 + r.random())
                stone(c, 1110 + math.cos(a_) * d * 0.6 - 6, 560 + math.sin(a_) * d * 0.5 + ph * ph * 400, 12, 10, LIME, 1 - ph * 2.2, 0.2)
        if hit:
            glow(c, 1110, 560, 90, 'cream', 0.6)
        c.restore()
        # tool rack at left
        items = [('copper chisel', 'copper'), ('wooden mallet', 'wood'), ('stone pounder', 'stone')]
        for k, (lab, kind) in enumerate(items):
            p = prog(t, 0.2 + k * 0.5, 0.4, back)
            x, y = 180, 250 + k * 230
            if kind == 'copper':
                chisel(c, x, y, 0.55 * p, 0, clamp(p))
            elif kind == 'wood':
                mallet(c, x, y + 10, 0.55 * p, 0, clamp(p))
            else:
                pounder(c, x, y, 40 * p, clamp(p))
            text(c, lab, x + 110, y + 14, 40, 'sans', 700, 'cream', align='left', alpha=clamp(p))
        mp = prog(t, cue(ctx, dur, 'Small copper tools') - 0.2, 0.6, back)
        if mp > 0:
            c.save(); c.translate(1500, 980); c.rotate(-3); c.scale(mp, mp)
            rrect(c, -330, -60, 660, 110, 8, (245, 240, 225), 1, shadow=True)
            circle(c, -290, -6, 12, 'red', 1)
            text(c, "Copper tools · Giza workers' village", 20, 10, 34, 'sans', 700, INK, shadow=False, maxw=600)
            c.restore()


def b38(c, t, dur, ctx):
    z = kf(t, [(0, 3.4), (dur, 3.8)])
    to = emap(c, 0.69, 0.3, z, 1)
    wx, wy = to(*WADI); sx, sy = to(*SINAI)
    pin(c, wx, wy, t, 'Wadi al-Jarf', 1, 0.1, side='left')
    pin(c, sx, sy, t, 'Sinai', 1, 0.6, side='right')
    route = [(wx + 10, wy), ((wx + sx) / 2, (wy + sy) / 2 + 30), (sx - 10, sy)]
    rp = prog(t, cue(ctx, dur, 'shipped from') - 0.4, 1.5, smooth)
    polyline(c, route, 'cream', 1, 6, rp, dash=[18, 12])
    if rp >= 1:
        bp = prog(t, cue(ctx, dur, 'shipped from') + 1.2, 1.8, smooth)
        x, y = mover(c, route[::-1], bp)
        boat2(c, x, y, 140, 1, t, load=0, dir=-1)
        ingot(c, x, y - 70, 0.7, 1)
    tag(c, 'COPPER', W / 2, 160, 70, (230, 140, 80), 'ink', prog(t, cue(ctx, dur, 'is copper'), 0.5))
    pp = prog(t, cue(ctx, dur, 'Which may be why') - 0.2, 0.6, back)
    if pp > 0:
        c.save(); c.translate(wx - 200, wy + 200); c.scale(pp, pp)
        papyrus(c, -120, -80, 240, 160, 1, 1, 3, seed=38, glow_a=0.3)
        c.restore()


def b39(c, t, dur, ctx):
    with cam(c, t, dur, (1.0, 1.05)):
        x0, x1, y0, y1 = 260, 1660, 220, 860
        line(c, x0, y1, x1, y1, 'muted', 1, 4); line(c, x0, y1, x0, y0, 'muted', 1, 4)
        text(c, 'copper in harbor mud', x0 - 10, y0 - 30, 38, 'sans', 700, 'muted', align='left')
        for yr, lab in ((-3500, '3500 BC'), (-3000, '3000 BC'), (-2500, '2500 BC'), (-2000, '2000 BC')):
            x = lerp(x0, x1, (yr + 3800) / 2000)
            text(c, lab, x, y1 + 50, 32, 'sans', 600, 'muted')
        # natural baseline
        yn = lerp(y1, y0, 0.15)
        line(c, x0, yn, x1, yn, 'green', 0.7, 3, dash=[12, 10])
        text(c, 'natural level', x0 + 20, yn + 44, 32, 'sans', 700, 'green', align='left')
        def val(x):
            u = (x - x0) / (x1 - x0)
            peak = math.exp(-((u - 0.65) / 0.09) ** 2)
            rise = clamp((u - 0.4) / 0.25)
            return 0.15 + 0.04 * math.sin(u * 40) + 0.72 * peak * (1 if u > 0.4 else 0) + 0.05 * rise
        pts = [(x, lerp(y1, y0, val(x))) for x in range(x0, x1 + 1, 10)]
        p = prog(t, 0.3, cue(ctx, dur, 'peaking') + 0.5, smooth)
        tip = polyline(c, pts, 'amber', 1, 7, p)
        if tip:
            circle(c, tip[0], tip[1], 10, 'amber', 1)
        pk = prog(t, cue(ctx, dur, 'peaking') - 0.2, 0.6, back)
        px = lerp(x0, x1, 0.65); py = lerp(y1, y0, val(px))
        if pk > 0:
            wpyr(c, px, py - 12, 90 * pk, 'amber', 1)
            tag(c, '5-6× natural · ~2500 BC', px + 70, py - 20, 50, 'amber', 'ink', clamp(pk), align='left')
        tag(c, 'an ancient harbor at Giza', 1300, 980, 44, 'cream', 'ink', prog(t, cue(ctx, dur, 'Geochemists'), 0.5))


def haul_scene(c, t, a=1.0, wet=0.0, speed=1.0, n=8, x_sled=300, ground_y=800, scroll_=True, pour=0.0):
    ground(c, ground_y, (214, 176, 118), a, amp=3)
    off = (t * 60 * speed) % 80 if scroll_ else 0
    for k in range(30):
        xx = (k * 80 - off) % (W + 160) - 80
        circle(c, xx, ground_y + 30 + (k * 37) % 60, 4, (180, 140, 90), a)
    if wet > 0:
        rrect(c, x_sled + 320, ground_y - 2, 520, 22, 10, (150, 110, 70), a * wet)
    sledge(c, x_sled, ground_y, 380, a, load=True, load_col='stone')
    haul_team(c, x_sled + 520, ground_y, n, 120, 140, t * speed, (40, 50, 54), a, rope_from=(x_sled + 380, ground_y - 30))


def b40(c, t, dur, ctx):
    with cam(c, t, dur, (1.3, 1.22), ((60, -60), (-60, -60))):
        sky(c, (100, 170, 200), (240, 214, 170), 800)
        giza_trio(c, 1500, 800, 0.6, 0.5)
        haul_scene(c, t, 1, n=7)
        tag(c, 'wooden sledge', 490, 560, 46, 'cream', 'ink', prog(t, cue(ctx, dur, 'a wooden sledge'), 0.5))
        tag(c, 'team on ropes', 1300, 520, 46, 'cream', 'ink', prog(t, cue(ctx, dur, 'by a team'), 0.5))


def b41(c, t, dur, ctx):
    stop = cue(ctx, dur, 'You end up') - 0.2
    jerk = math.sin(t * 40) * 6 * clamp(1 - abs(t - stop) / 0.4)
    z = kf(t, [(0, 1.0), (1.2, 2.1)])
    with look(c, z, kf(t, [(0, 960), (1.2, 760)]) + jerk, kf(t, [(0, 600), (1.2, 700)])):
        sky(c, (100, 170, 200), (240, 214, 170), 800)
        ground(c, 800, (214, 176, 118), 1, amp=0)
        # berm in front of the runner
        bp = prog(t, 0.6, stop, smooth)
        bx = 700
        pa = skia.Path(); pa.moveTo(bx - 10, 800); pa.quadTo(bx + 20, 800 - 90 * bp, bx + 60 + 140 * bp, 800); pa.close()
        c.drawPath(pa, P((200, 160, 100), 1))
        r = rng(3)
        for k in range(int(60 * bp)):
            u = r.random(); v = r.random()
            circle(c, bx + u * (60 + 140 * bp), 800 - v * 80 * bp * (1 - u), 4, (236, 200, 140), 1)
        sledge(c, bx - 380 + 30 * bp, 800, 380, 1, load=True)
        fa = prog(t, 0.8, 0.5)
        strain = 1 + 0.06 * math.sin(t * 20)
        arrow(c, 820, 650, 820 + 260 * fa * strain, 650, 'red', fa, 14, 1, 40)
        text(c, 'FORCE', 950, 625, 36, 'black', 400, 'red', alpha=fa)
        tag(c, 'sand piles up', bx + 120, 900, 44, 'cream', 'ink', prog(t, cue(ctx, dur, 'heaps up'), 0.5))
    text(c, 'DRY SAND', 480, 160, 90, 'black', 400, INK, alpha=prog(t, 0.1, 0.5), shadow=False)
    if t > stop:
        stamp(c, 'STUCK', 1560, 680, t, stop, 80, 'red', 6)


def b42(c, t, dur, ctx):
    with cam(c, t, dur, (1.0, 1.06)):
        tag(c, 'University of Amsterdam · 2014', W / 2, 140, 52, 'cream', 'ink', prog(t, 0.2, 0.5))
        # bench
        rrect(c, 80, 760, 1760, 40, 8, (90, 64, 44), 1)
        labels = ['dry', 'damp', 'wet']
        for k in range(3):
            x = 220 + k * 560
            p = prog(t, 0.4 + k * 0.4, 0.5, back)
            col = lerp_col((236, 204, 150), (150, 110, 70), k / 2)
            rrect(c, x, 640, 440, 120, 10, (60, 70, 76), clamp(p))
            rrect(c, x + 14, 654, 412, 94, 6, col, clamp(p))
            sledge(c, x + 40, 656, 150, clamp(p), load=True, sc=0.45)
            # string to force gauge
            gx = x + 360; gy = 540
            c.drawLine(x + 196, 640, gx, gy + 40, P('cream', clamp(p), stroke=2))
            rrect(c, gx - 26, gy - 60, 52, 110, 10, 'muted', clamp(p))
            c.drawLine(gx, gy - 50, gx, gy + 30, P(INK, clamp(p), stroke=3))
            text(c, labels[k], x + 220, 860, 52, 'black', 400, 'cream', alpha=clamp(p))
            if k > 0:
                dp = (t * 1.5 + k) % 1
                rrect(c, x + 300, 420, 24, 90, 8, (200, 230, 240), clamp(p))
                circle(c, x + 312, 520 + dp * 120, 9, RIVER, clamp(p) * (1 - dp))
        tag(c, 'model sledge + water', W / 2, 1000, 44, 'amber', 'ink', prog(t, cue(ctx, dur, 'pulled a model'), 0.5))


def b43(c, t, dur, ctx):
    t2 = cue(ctx, dur, 'Water forms') - 0.3
    a1 = win(t, -1, t2)
    if a1 > 0:
        with cam(c, t, t2, (1.0, 1.05)):
            for k, (lab, v, col) in enumerate((('dry sand', 1.0, 'red'), ('right amount of water', 0.5, 'green'))):
                y = 380 + k * 260
                text(c, lab, 260, y - 30, 46, 'sans', 700, 'cream', align='left', alpha=a1)
                vv = 1.0 if k == 0 else lerp(1.0, 0.5, prog(t, 0.6, 1.2, ease_out))
                rrect(c, 260, y, 1300 * vv, 90, 16, col, a1)
            stamp(c, '-50%', 1500, 700, t, 1.4, 110, 'green', -6, a1)
            text(c, 'pulling force', W / 2, 200, 60, 'black', 400, 'amber', alpha=a1)
    a2 = win(t, t2, dur + 1)
    if a2 > 0:
        tt = t - t2
        with cam(c, tt, dur - t2, (1.1, 1.2)):
            r = rng(9)
            pts = []
            for k in range(60):
                x = 120 + (k % 15) * 120 + (k // 15 % 2) * 60; y = 560 + (k // 15) * 105
                pts.append((x, y))
            bp = prog(tt, 0.4, 1.4)
            for k, (x, y) in enumerate(pts):
                for j in (k + 1, k + 15, k + 16):
                    if j < len(pts) and math.dist((x, y), pts[j]) < 150:
                        line(c, x, y, pts[j][0], pts[j][1], RIVER, a2 * 0.9, 22 * bp)
            for (x, y) in pts:
                circle(c, x, y, 52, (226, 192, 134), a2)
                circle(c, x - 14, y - 14, 16, (240, 214, 170), a2)
            # runner gliding over the firm surface
            gx = lerp(-200, 1500, prog(tt, 0.8, dur - t2 - 1.0, smooth))
            rrect(c, gx, 470, 500, 30, 12, WOOD, a2)
            tag(c, 'water bridges between grains', W / 2, 230, 56, 'cream', 'ink', a2 * prog(tt, 0.3, 0.5))
            tag(c, 'sand firms up', W / 2, 330, 48, 'amber', 'ink', a2 * prog(tt, 1.5, 0.5))


def egypt_row(c, t, x0, y, n, gap, h, col=(60, 40, 30), a=1.0):
    """Egyptian side-profile hauling figures facing right."""
    for i in range(n):
        x = x0 + i * gap
        sw = math.sin(t * 3 + i * 0.6) * 0.25
        pw = P(col, a, stroke=h * 0.09)
        hip = (x, y - h * 0.42)
        c.drawLine(*hip, x + math.sin(0.35 + sw) * h * 0.42, y, pw); c.drawLine(*hip, x - math.sin(0.35 - sw) * h * 0.42, y, pw)
        poly(c, [(x - h * 0.12, y - h * 0.4), (x + h * 0.14, y - h * 0.4), (x + h * 0.08, y - h * 0.55), (x - h * 0.08, y - h * 0.55)], (240, 236, 220), a)
        nx_, ny_ = x + h * 0.12, y - h * 0.8
        c.drawLine(x, y - h * 0.5, nx_, ny_, pw)
        c.drawLine(nx_, ny_ + h * 0.05, nx_ + h * 0.24, ny_ + h * 0.1, pw)
        circle(c, nx_ + h * 0.05, ny_ - h * 0.1, h * 0.1, col, a)


def statue_scene(c, t, a=1.0, n=36, pour=0.0):
    gy = 860
    rrect(c, -200, gy, W + 400, 30, 0, (180, 140, 90), a)
    # sledge + seated colossus (facing right)
    sx = 260
    sledge(c, sx - 60, gy, 560, a, load=False)
    st = (190, 150, 110)
    rrect(c, sx + 20, gy - 330, 360, 300, 10, shade(st, 0.85), a)      # throne
    rrect(c, sx + 60, gy - 620, 200, 300, 40, st, a)                    # torso
    rrect(c, sx + 200, gy - 360, 220, 70, 20, st, a)                    # lap/thigh
    rrect(c, sx + 360, gy - 300, 60, 260, 16, st, a)                    # shin
    poly(c, [(sx + 110, gy - 770), (sx + 250, gy - 770), (sx + 262, gy - 600), (sx + 100, gy - 560)], shade(st, 0.75), a)   # headdress
    circle(c, sx + 215, gy - 690, 60, shade(st, 1.1), a)                                                                # face (blank)
    rrect(c, sx + 250, gy - 650, 16, 50, 6, shade(st, 0.8), a)
    # rows of haulers
    rope_y = gy - 70
    c.drawLine(sx + 470, gy - 40, sx + 560 + n * 38, rope_y - 30, P((215, 180, 120), a, stroke=4))
    c.drawLine(sx + 470, gy - 40, sx + 560 + n * 38, rope_y + 20, P((215, 180, 120), a, stroke=4))
    egypt_row(c, t, sx + 600, gy - 20, n // 2, 76, 110, (70, 46, 34), a)
    egypt_row(c, t + 1, sx + 630, gy + 30, n // 2, 76, 110, (90, 60, 44), a)
    # water pourer on the front of the sledge
    px, py = sx + 470, gy - 20
    egypt_row(c, 0, px, py, 1, 0, 100, (70, 46, 34), a)
    jar(c, px + 40, py - 70, 0.4, a)
    if pour > 0:
        for k in range(10):
            ph = (t * 2 + k * 0.1) % 1
            circle(c, px + 50 + ph * 40, py - 70 + ph * 90, 6, RIVER, a * pour)
        rrect(c, px + 40, gy - 6, 160, 14, 7, (120, 90, 60), a * pour)
    return px, py


def b44(c, t, dur, ctx):
    t0 = cue(ctx, dur, 'a colossal statue') - 0.5
    pan = kf(t, [(0, 0), (t0, 0), (dur, 1250)])
    with look(c, kf(t, [(0, 1.12), (dur, 1.05)]), 900 + pan, 520):
        statue_scene(c, t, 1, 40)
    tag(c, 'Tomb of Djehutihotep · c. 1900 BC', W / 2, 120, 50, 'cream', 'ink', prog(t, cue(ctx, dur, 'Djehutihotep') - 0.3, 0.5))
    n = int(172 * prog(t, cue(ctx, dur, 'hauled by') - 0.4, 2.2, lin))
    if n > 0:
        text(c, f'{n}', 1640, 330, 180, 'black', 400, 'amber')
        text(c, 'workers', 1640, 400, 50, 'sans', 800, INK, shadow=False)
    tag(c, 'original drawing in the tomb style', W / 2, 1040, 30, 'muted', 'ink', prog(t, 0.6, 0.5) * 0.9)


def b45(c, t, dur, ctx):
    with look(c, kf(t, [(0, 1.0), (1.6, 2.0)]), kf(t, [(0, 960), (1.6, 820)]), kf(t, [(0, 540), (1.6, 760)])):
        px, py = statue_scene(c, t, 1, 40, pour=prog(t, cue(ctx, dur, 'pouring water') - 0.2, 0.5))
    bp = prog(t, cue(ctx, dur, "But it shows"), 0.5, back)
    if bp > 0:
        c.save(); c.translate(1500, 330); c.scale(bp, bp)
        circle(c, 0, 0, 150, 'green', 1)
        text(c, '-50%', 0, 30, 90, 'black', 400, 'white', shadow=False)
        text(c, 'force', 0, 90, 34, 'sans', 800, 'white', shadow=False)
        c.restore()
    tag(c, 'water poured on the sand', 640, 160, 54, 'cream', 'ink', prog(t, cue(ctx, dur, 'pouring water'), 0.5))
    tag(c, 'centuries after Khufu', 640, 250, 40, 'muted', 'ink', prog(t, cue(ctx, dur, "That's centuries"), 0.5))


def b46(c, t, dur, ctx):
    tilt = cue(ctx, dur, 'How do you lift') - 0.6
    y_ = kf(t, [(0, 820), (tilt, 820), (dur - 0.5, 300)])
    z = kf(t, [(0, 1.6), (tilt, 1.6), (dur - 0.5, 1.05)])
    with look(c, z, kf(t, [(0, 700), (tilt, 700), (dur - 0.5, 960)]), y_):
        sky(c, (60, 120, 150), (240, 200, 150), 880)
        ground(c, 900, (214, 176, 118), 1, amp=3)
        wpyr(c, 1060, 905, 1300, LIME, 1, 1, 34, 0.78)
        sp = prog(t, 0.0, tilt, ease_out)
        sledge(c, lerp(-300, 300, sp), 905, 220, 1, load=True)
        hgt = 1300 * 0.64
        ap = prog(t, cue(ctx, dur, 'one hundred forty-six') - 0.3, 0.6)
        glow(c, 1060 + 104, 905 - hgt, 140, 'amber', 0.7 * ap)
        arrow(c, 1820, 905, 1820, 905 - hgt * ap, 'amber', ap, 8, 1, 30)
        text(c, '146 m', 1700, 905 - hgt * 0.5, 90, 'black', 400, 'amber', alpha=ap, align='right')
    wa = win(t, 0.2, tilt + 0.5)
    rrect(c, 360, 70, 1200, 110, 30, 'ink', 0.6 * wa)
    for k, wd in enumerate(('quarry', 'boat', 'sledge')):
        x = 600 + k * 380
        text(c, wd, x, 150, 60, 'sans', 800, 'cream', alpha=wa * prog(t, 0.2 + k * 0.4, 0.3))
        check(c, x + 130, 128, 46, 'green', wa, prog(t, 0.35 + k * 0.4, 0.3))


# =====================================================================================
# CHAPTER 5: The ramp problem
# =====================================================================================
def blueprint(c, x, y, w, h, kind, a=1.0, p=1.0, t=0, q=True):
    drafting_sheet(c, x, y, w, h, a)
    cx, by, B = x + w * 0.45, y + h * 0.82, w * 0.5
    tri = ptri(cx, by, B)
    c.drawPath(path(tri), P('white', a * 0.9, stroke=3))
    pw = 'white'
    if kind == 'straight':
        polyline(c, [(cx - B * 0.2, by - B * 0.5), (x + w * 0.95, by)], pw, a, 4, p)
    elif kind == 'spiral':
        pts = []
        for k in range(5):
            f0 = k / 5; f1 = (k + 0.5) / 5
            pts += [(cx - B / 2 * (1 - f0), by - B * 0.636 * f0), (cx + B / 2 * (1 - f1), by - B * 0.636 * f1)]
        polyline(c, pts, pw, a, 4, p)
    elif kind == 'internal':
        polyline(c, [(x + w * 0.05, by), (cx - B * 0.32, by - B * 0.2)], pw, a, 4, p)
        pts = [(cx - B * 0.3, by - B * 0.2), (cx + B * 0.28, by - B * 0.25), (cx - B * 0.2, by - B * 0.36), (cx + B * 0.16, by - B * 0.44), (cx, by - B * 0.55)]
        polyline(c, pts, 'amber', a, 4, p, dash=[10, 8])
    if q:
        qmark(c, x + w * 0.85, y + h * 0.28, 110, 'amber', a)


def b47(c, t, dur, ctx):
    with cam(c, t, dur, (1.0, 1.06)):
        rrect(c, 60, 120, 1800, 860, 20, (110, 80, 56), 1)
        for k, kind in enumerate(('straight', 'spiral', 'internal')):
            p = prog(t, 0.3 + k * 0.5, 0.6, ease_out)
            x = 140 + k * 580
            c.save(); c.translate(0, (1 - p) * 80); blueprint(c, x, 300, 520, 420, kind, p, 0, t); c.restore()
        text(c, 'WHAT KIND OF RAMP?', W / 2, 230, 80, 'black', 400, 'cream', alpha=prog(t, cue(ctx, dur, 'But what kind'), 0.5))
        tag(c, 'ancient writers mention ramps', W / 2, 880, 44, 'cream', 'ink', prog(t, cue(ctx, dur, 'Ancient writers'), 0.5))


def b48(c, t, dur, ctx):
    grow = prog(t, cue(ctx, dur, 'But to keep') - 0.3, dur * 0.6, smooth)
    z = kf(t, [(0, 1.0), (dur, 0.55)])
    with look(c, z, kf(t, [(0, 760), (dur, 1300)]), kf(t, [(0, 560), (dur, 700)])):
        ground(c, 900, (50, 100, 100), 1, amp=0, x0=-1200, x1=4400)
        wpyr(c, 600, 900, 900, 'amber', 1, 0.75, 16)
        h = 900 * 0.64 * 0.75
        top = (600 + 900 * 0.08 * 0.75 + 150, 900 - h)
        L = lerp(400, 3600, grow)
        poly(c, [(top[0] - 60, top[1]), (top[0], top[1]), (top[0] + L, 900), (top[0] - 60, 900)], (190, 150, 100), 1)
        for k in range(1, 12):
            f = k / 12
            c.drawLine(top[0] + L * f, lerp(top[1], 900, f), top[0] + L * f, 900, P((160, 120, 80), 0.6, stroke=3))
        # sledge on ramp
        ph = (t * 0.15) % 1
        sx, sy = top[0] + L * (1 - ph), lerp(900, top[1], ph)
        c.save(); c.translate(sx, sy); c.rotate(-math.degrees(math.atan2(900 - top[1], L))); sledge(c, -60, 0, 120, 1, load=True); c.restore()
        if grow > 0.3:
            tag(c, '1+ mile long', top[0] + L * 0.32, 1010, 80, 'amber', 'ink', prog(t, cue(ctx, dur, 'a mile or more') - 0.2, 0.5))
        mp = prog(t, cue(ctx, dur, 'A huge project'), 0.8)
        for k in range(int(12 * mp)):
            stone(c, 1500 + (k % 4) * 110, 1250 - (k // 4) * 70, 100, 66, (190, 150, 100), 1)
    text(c, 'OPTION 1: STRAIGHT RAMP', W / 2, 140, 70, 'black', 400, 'cream', alpha=prog(t, 0.1, 0.5))


def b49(c, t, dur, ctx):
    t2 = cue(ctx, dur, 'and it could collapse') - 0.5
    with cam(c, t, dur, (1.0, 1.05)):
        cx, by, B = 960, 900, 1000
        hh = B * 0.636
        wpyr(c, cx, by, B, 'amber', 1, 1, 16, sym=True)
        if t < t2:
            # spiral ramp wrapping the outside
            sp = prog(t, 0.3, 2.5, smooth)
            for k in range(8):
                f0 = k / 8; f1 = (k + 0.55) / 8
                seg = [(cx - B / 2 * (1 - f0) - 14, by - hh * f0 - 10), (cx + B / 2 * (1 - f1) + 14, by - hh * f1 - 10)]
                pk = clamp(sp * 8 - k)
                if pk > 0:
                    polyline(c, seg, (150, 112, 70), 1, 40, pk)
                    polyline(c, seg, (205, 165, 112), 1, 26, pk)
            # surveyor sightline blocked
            lp = prog(t, cue(ctx, dur, 'hide the corners') - 0.3, 0.8)
            if lp > 0:
                person(c, 140, by, 140, 'cream', 1)
                hit = (cx - B / 2 * 0.7, by - hh * 0.3)
                line(c, 170, by - 120, hit[0], hit[1], 'red', 1, 6, lp, dash=[18, 10])
                if lp >= 1:
                    cross(c, hit[0], hit[1], 70, 'red', 1, prog(t, cue(ctx, dur, 'hide the corners') + 0.5, 0.4))
                    tag(c, 'sight lines blocked', 420, 520, 50, 'cream', 'red', 1, bga=0.9)
            text(c, 'OPTION 2: WRAP-AROUND RAMP', W / 2, 140, 70, 'black', 400, 'cream', alpha=prog(t, 0.1, 0.5))
        else:
            tt = t - t2
            pts = []
            for k in range(6):
                f0 = k / 6; f1 = (k + 1) / 6
                pts += [(cx - B * 0.3 * (1 - f0) + 40, by - hh * 0.8 * f0), (cx + B * 0.2 * (1 - f1), by - hh * 0.8 * (f0 + f1) / 2)]
            polyline(c, pts, (200, 160, 110), 1, 30)
            # crumbling section
            fall = prog(tt, 0.3, 1.5, ease_in)
            r = rng(5)
            for k in range(14):
                x = cx + 100 + r.random() * 160; y = by - hh * 0.3 + r.random() * 60
                stone(c, x + fall * (r.random() - 0.3) * 200, y + fall * 500 * (0.5 + r.random()), 30, 22, (200, 160, 110), 1 - fall * 0.3)
            text(c, 'ZIGZAG RAMP', W / 2, 140, 70, 'black', 400, 'cream')
            stamp(c, 'COLLAPSE RISK', 1500, 380, tt, 0.4, 60, 'red', -6)


def b50(c, t, dur, ctx):
    ti = cue(ctx, dur, 'and a ramp inside') - 0.3
    with cam(c, t, dur, (1.0, 1.08), ((0, 0), (0, -30))):
        cx, by, B = 960, 960, 1300
        hh = B * 0.636
        poly(c, ptri(cx, by, B), (30, 80, 90), 1)
        for k in range(1, 18):
            yy = by - hh * k / 18; f = k / 18
            c.drawLine(cx - B / 2 * (1 - f), yy, cx + B / 2 * (1 - f), yy, P('muted', 0.15, stroke=1.5))
        c.drawPath(path(ptri(cx, by, B)), P('muted', 0.9, stroke=4))
        # external ramp for the lower third
        ep = prog(t, cue(ctx, dur, 'an outside ramp') - 0.3, 1.2, smooth)
        third = hh * 0.33
        x_at = cx - B / 2 + third / 0.636 / 2 * 1.0
        poly(c, [(x_at - 30, by - third), (x_at, by - third), (x_at - 700 * ep + 0, by), (x_at - 30 - 0, by)], (190, 150, 100), ep)
        # internal spiral corridor just beneath the surface
        ip = prog(t, ti, dur - ti - 0.8, smooth)
        inset = 40
        pts = []
        for k in range(6):
            f0 = 0.33 + k * 0.11; f1 = f0 + 0.055
            pts += [(cx - (B / 2) * (1 - f0) + inset, by - hh * f0), (cx + (B / 2) * (1 - f1) - inset, by - hh * f1)]
        pts.append((cx, by - hh * 0.97))
        for w_, al in ((40, 0.15), (22, 0.3)):
            polyline(c, pts, 'amber', al, w_, ip)
        tip = polyline(c, pts, 'amber', 1, 8, ip)
        if tip and ip < 1:
            glow(c, tip[0], tip[1], 60, 'amber', 0.8)
        tag(c, 'external ramp', 300, 880, 44, 'cream', 'ink', ep)
        tag(c, 'internal ramp', 1500, 420, 44, 'amber', 'ink', prog(t, ti + 1.0, 0.5))
    tag(c, 'Jean-Pierre Houdin · architect', W / 2, 130, 52, 'cream', 'ink', prog(t, cue(ctx, dur, 'French architect') - 0.3, 0.5))


def b51(c, t, dur, ctx):
    with cam(c, t, dur, (1.08, 1.0)):
        cx, by, B = 960, 960, 1300
        hh = B * 0.636
        poly(c, ptri(cx, by, B), (30, 80, 90), 1)
        c.drawPath(path(ptri(cx, by, B)), P('muted', 0.9, stroke=4))
        dim = 1 - prog(t, cue(ctx, dur, 'But critics') + 0.3, 1.5) * 0.75
        pts = []
        for k in range(6):
            f0 = 0.33 + k * 0.11; f1 = f0 + 0.055
            pts += [(cx - (B / 2) * (1 - f0) + 40, by - hh * f0), (cx + (B / 2) * (1 - f1) - 40, by - hh * f1)]
        pts.append((cx, by - hh * 0.97))
        polyline(c, pts, 'amber', dim * 0.3, 22)
        polyline(c, pts, 'amber', dim, 8)
        tag(c, 'no internal ramps in any other pyramid', W / 2, 160, 52, 'cream', 'ink', prog(t, cue(ctx, dur, 'no evidence'), 0.5))
        stamp(c, 'UNPROVEN', W / 2, 620, t, cue(ctx, dur, 'it remains unproven') - 0.2, 130, 'red', -10)


def b52(c, t, dur, ctx):
    t2 = cue(ctx, dur, 'A French and British') - 0.4
    a1 = win(t, -1, t2)
    if a1 > 0:
        to = emap(c, 0.54, kf(t, [(0, 0.3), (t2, 0.33)]), kf(t, [(0, 2.2), (t2, 2.6)]), a1)
        hx, hy = to(*HATNUB); gx, gy = to(*GIZA)
        pin(c, gx, gy, t, 'Giza', a1, 0.0, side='right')
        pin(c, hx, hy, t, 'Hatnub', a1, cue(ctx, dur, 'Hatnub') - 0.5, side='right', size=52)
        tag(c, '2018 · alabaster quarry', W / 2, 1000, 52, 'cream', 'ink', a1 * prog(t, 0.4, 0.5))
    a2 = win(t, t2, dur + 1)
    if a2 > 0:
        tt = t - t2
        with cam(c, tt, dur - t2, (1.0, 1.08)):
            sky(c, (100, 170, 200), (240, 214, 170), 700, a2)
            poly(c, [(-200, 160), (1300, 200), (1500, 1100), (-200, 1100)], (226, 210, 186), a2)
            for k in range(7):
                c.drawLine(-200, 260 + k * 110, 1340 + k * 25, 280 + k * 110, P((200, 184, 160), a2, stroke=3))
            ground(c, 900, (214, 176, 118), a2, amp=3)
            # ramp up the quarry face
            poly(c, [(1200, 900), (500, 300), (620, 300), (1360, 900)], (196, 170, 128), a2)
            for k in range(2):
                gx_ = 300 + k * 520; gy_ = 420 + k * 120
                gl = 0.5 + 0.5 * math.sin(tt * 3 + k)
                glow(c, gx_ + 60, gy_ + 90, 160, 'amber', 0.45 * a2 * gl)
                if k == 0:
                    cartouche(c, gx_ + 60, gy_ + 90, 90, 220, 'KHUFU', a2, 26)
                else:
                    rrect(c, gx_ - 30, gy_, 180, 200, 8, (236, 222, 196), a2)
                    for j in range(4):
                        glyph_row(c, gx_ - 5, gy_ + 34 + j * 44, 5, 26, 90 + j, (150, 40, 30), a2)
            tag(c, 'inscriptions from the time of Khufu', W / 2, 140, 54, 'amber', 'ink', a2 * prog(tt, cue(ctx, dur, 'linked by') - t2, 0.5))


def hatnub_ramp(c, cx, by, a=1.0, posts=0.0, ropes=0.0, sled=-1.0, t=0, pullers=0.0):
    """Side-on Hatnub ramp: steep slope with stairs either side (drawn as front stair + slope)."""
    top = (cx + 260, by - 560)
    base = (cx - 260, by)
    # back stair (darker), slope, front stair
    poly(c, [(base[0] - 80, by), (top[0] - 80, top[1]), (top[0] + 60, top[1]), (top[0] + 60, by)], (170, 140, 100), a)
    poly(c, [base, top, (top[0] + 40, top[1]), (base[0] + 40, by)], (210, 180, 130), a)
    n = 12
    holes = []
    for k in range(n):
        f0 = k / n; f1 = (k + 1) / n
        x0 = lerp(base[0] + 60, top[0] + 60, f0); y0 = lerp(by, top[1], f0)
        x1 = lerp(base[0] + 60, top[0] + 60, f1); y1 = lerp(by, top[1], f1)
        poly(c, [(x0, y0), (x0, y1), (x1, y1), (x1, y0 + 0)], (190, 160, 116), a)
        c.drawLine(x0, y0, x0, y1, P((140, 110, 80), a, stroke=3)); c.drawLine(x0, y1, x1, y1, P((140, 110, 80), a, stroke=3))
        holes.append(((x0 + x1) / 2, y1 - 4))
    for k, (hx, hy) in enumerate(holes):
        if k % 2 == 0:
            circle(c, hx, hy, 8, (60, 40, 30), a)
            if posts > 0:
                pp = clamp(posts * 6 - k / 2)
                rrect(c, hx - 7, hy - 60 * pp, 14, 60 * pp, 4, WOOD, a)
    return holes, base, top


def b53(c, t, dur, ctx):
    with cam(c, t, dur, (1.0, 1.06)):
        ground(c, 900, (214, 176, 118), 1, amp=2)
        holes, base, top = hatnub_ramp(c, 900, 900, 1)
        ang = math.degrees(math.atan2(900 - top[1], top[0] - base[0]))
        sp = prog(t, 0.2, 1.0, back)
        tag(c, 'much steeper than expected', 1450, 300, 54, 'amber', 'ink', clamp(sp))
        tag(c, 'staircase on each side', 1450, 420, 46, 'cream', 'ink', prog(t, cue(ctx, dur, 'On each side'), 0.5))
        hp = prog(t, cue(ctx, dur, 'post holes') - 0.4, 0.6)
        for k, (hx, hy) in enumerate(holes):
            if k % 2 == 0 and hp > 0:
                pulse_ring(c, hx, hy, t + k * 0.1, 'amber', 8, 30, 1.4, 3)
        tag(c, 'post holes', 1450, 540, 46, 'amber', 'ink', hp)
        # angle arc
        pa = skia.Path(); pa.addArc(skia.Rect(base[0] - 160, 900 - 160, base[0] + 160, 900 + 160), -ang, ang)
        c.drawPath(pa, P('cream', sp, stroke=4))


def b54(c, t, dur, ctx):
    t2 = cue(ctx, dur, 'A steeper ramp') - 0.3
    a1 = win(t, -1, t2)
    if a1 > 0:
        with cam(c, t, t2, (1.0, 1.08)):
            ground(c, 900, (214, 176, 118), a1, amp=2)
            holes, base, top = hatnub_ramp(c, 900, 900, a1, posts=prog(t, 0.2, 1.2))
            # sledge rising up the slope, ropes around posts to pullers on the stairs
            sp = prog(t, 1.2, t2 - 1.4, smooth)
            sx, sy = lerp(base[0] + 20, lerp(base[0], top[0], 0.7), sp), lerp(900, lerp(900, top[1], 0.7), sp)
            ang = -math.degrees(math.atan2(900 - top[1], top[0] - base[0]))
            c.save(); c.translate(sx, sy); c.rotate(ang); sledge(c, -90, 0, 180, a1, load=True); c.restore()
            post = holes[10]
            rp = prog(t, 0.9, 0.6)
            line(c, sx + 60, sy - 40, post[0], post[1] - 50, (215, 180, 120), a1, 5, rp)
            if rp >= 1:
                # rope back down the stair to the pullers
                c.drawLine(post[0], post[1] - 50, post[0] - 360, post[1] + 300, P((215, 180, 120), a1, stroke=5))
                for k in range(3):
                    hx, hy = holes[8 - k * 2]
                    puller(c, hx - 60 + 0, hy, 100, t + k, (40, 50, 54), a1, lean=-0.5)
                circle(c, post[0], post[1] - 50, 14, 'amber', a1)
            tag(c, 'posts as anchors: a force multiplier', W / 2, 140, 54, 'amber', 'ink', a1 * prog(t, cue(ctx, dur, 'force multiplier') - 0.3, 0.5))
    a2 = win(t, t2, dur + 1)
    if a2 > 0:
        tt = t - t2
        with cam(c, tt, dur - t2, (1.0, 1.04)):
            for k in range(2):
                x0 = 100 + k * 900
                rrect(c, x0, 220, 820, 640, 20, 'panel', a2, shadow=True)
                yb = 760
                if k == 0:
                    wpyr(c, x0 + 160, yb, 220, 'amber', a2)
                    poly(c, [(x0 + 200, yb - 120), (x0 + 220, yb - 120), (x0 + 800, yb), (x0 + 200, yb)], (190, 150, 100), a2)
                    text(c, 'gentle = long', x0 + 410, 320, 54, 'black', 400, 'cream', alpha=a2)
                    for j in range(14):
                        stone(c, x0 + 60 + (j % 7) * 50, 840 - (j // 7) * 34, 44, 30, (190, 150, 100), a2, 0.2)
                else:
                    wpyr(c, x0 + 160, yb, 220, 'amber', a2)
                    poly(c, [(x0 + 200, yb - 120), (x0 + 220, yb - 120), (x0 + 380, yb), (x0 + 200, yb)], (190, 150, 100), a2)
                    text(c, 'steep = short', x0 + 410, 320, 54, 'black', 400, 'amber', alpha=a2)
                    for j in range(4):
                        stone(c, x0 + 60 + j * 50, 840, 44, 30, (190, 150, 100), a2, 0.2)
                    check(c, x0 + 640, 560, 120, 'green', a2, prog(tt, 0.8, 0.5))
            tag(c, 'far less work to build', W / 2, 960, 56, 'cream', 'ink', a2 * prog(tt, cue(ctx, dur, 'far less') - t2, 0.5))


def b55(c, t, dur, ctx):
    t2 = cue(ctx, dur, 'But none of it') - 0.3
    with cam(c, t, dur, (1.0, 1.05)):
        mp = prog(t, cue(ctx, dur, 'It may have been') - 0.4, 1.2, ease_io)
        for k, kind in enumerate(('straight', 'spiral', 'internal')):
            x = lerp(140 + k * 580, 700, mp)
            al = 1 if k == 1 else 1 - mp * 0.7
            if t < t2 + 0.4:
                blueprint(c, x, lerp(320, 220, mp), 520, 420, kind, al * win(t, -1, t2 + 0.4), 1, t, q=mp < 0.5)
        text(c, "We still don't know the exact design", W / 2, 180, 60, 'serif', 400, 'cream', alpha=win(t, 0.1, t2))
        tag(c, 'maybe a mix of methods', W / 2, 820, 52, 'amber', 'ink', prog(t, cue(ctx, dur, 'It may have been'), 0.5) * win(t, 0, t2 + 0.3))
        if t > t2:
            items = [('rope', 'ROPE'), ('wood', 'WOOD'), ('stone', 'STONE'), ('people', 'PEOPLE')]
            for k, (kind, lab) in enumerate(items):
                tk = t2 + 0.2 + k * 0.55
                p = prog(t, tk, 0.45, back)
                if p <= 0:
                    continue
                x = 330 + k * 420; y = 560
                if kind == 'rope':
                    rope_coil(c, x, y, 90 * p, clamp(p))
                elif kind == 'wood':
                    sledge(c, x - 140, y + 60, 280, clamp(p), load=False)
                elif kind == 'stone':
                    stone(c, x - 80, y - 50, 160 * p, 100 * p, 'stone', clamp(p))
                else:
                    crowd(c, x - 120, y + 80, 5, 60, 110 * p, 'cream', clamp(p))
                text(c, lab, x, 820, 60, 'black', 400, 'cream', alpha=clamp(p))
            text(c, '+ a lot of people', W / 2, 230, 70, 'black', 400, 'amber', alpha=prog(t, cue(ctx, dur, 'a lot of people') - 0.1, 0.4))


def b56(c, t, dur, ctx):
    z = kf(t, [(0, 1.0), (dur, 2.4)], smooth)
    with look(c, z, 960, kf(t, [(0, 600), (dur, 560)])):
        for row in range(3):
            for k in range(16):
                x = 120 + k * 112 + (row % 2) * 56; y = 700 + row * 120
                if row == 1 and k == 7:
                    continue
                person(c, x, y, 130, (60 + row * 30, 110 + row * 20, 110), 1, walk=t + k)
        hl = prog(t, dur * 0.35, 0.6)
        glow(c, 960 + 56 - 112 * 0 - 56, 700 + 120 - 80, 160, 'amber', 0.5 * hl)
        person(c, 904, 820, 150, lerp_col((90, 130, 130), (255, 220, 160), hl), 1)
        qp = prog(t, cue(ctx, dur, 'Who were they') - 0.3, 0.5, back)
        qmark(c, 904, 540, 140 * qp, 'amber', clamp(qp))
    text(c, 'Who built it?', W / 2, 160, 80, 'serif', 400, 'cream', alpha=prog(t, cue(ctx, dur, 'oldest myth') - 0.3, 0.6))


# =====================================================================================
# CHAPTER 6: The builders' town
# =====================================================================================
def b57(c, t, dur, ctx):
    tear = prog(t, cue(ctx, dur, 'But the archaeology') - 0.3, 1.2, ease_io)
    with cam(c, t, dur, (1.0, 1.05)):
        # revealed dig grid underneath
        c.drawRect(skia.Rect(0, 0, W, H), P((20, 70, 70), 1))
        for k in range(0, W, 120):
            c.drawLine(k, 0, k, H, P('cream', 0.25, stroke=2))
        for k in range(0, H, 120):
            c.drawLine(0, k, W, k, P('cream', 0.25, stroke=2))
        for (gx, gy) in ((360, 360), (600, 480), (960, 600), (1320, 360), (1440, 720), (240, 720)):
            rrect(c, gx, gy, 120, 120, 4, (190, 150, 100), 0.6)
            rrect(c, gx + 20, gy + 20, 80, 80, 3, None, 0.8, stroke=(MUD, 6))
        person(c, 1100, 930, 120, 'cream', 1)
        magnifier(c, 1170, 800, 34, 'cream', 1)
        tag(c, 'what the archaeology shows', W / 2, 980, 56, 'amber', 'ink', tear)
        # sepia poster tearing away (left and right halves slide out)
        if tear < 1:
            for side in (-1, 1):
                c.save()
                c.translate(side * tear * 1100, 0); c.rotate(side * tear * 8)
                clip = [(0, 0), (W / 2 + 40 * math.sin(0), 0)] + [(W / 2 + 30 * math.sin(k * 1.7), k * 60) for k in range(19)] + [(0, H)]
                if side == 1:
                    clip = [(W, 0)] + [(W / 2 + 30 * math.sin(k * 1.7), k * 60) for k in range(19)] + [(W, H)]
                c.clipPath(path(clip), doAntiAlias=True)
                c.drawRect(skia.Rect(0, 0, W, H), P((120, 90, 60), 1))
                glow(c, W / 2, 400, 900, (200, 150, 90), 0.4)
                for k in range(14):
                    person(c, 200 + k * 115, 860, 150, (60, 40, 28), 1, walk=t + k * 0.4)
                for k in range(13):
                    c.drawLine(200 + k * 115, 850, 315 + k * 115, 850, P((40, 28, 20), 1, stroke=5, ))
                for k in range(3):
                    ox = 420 + k * 560
                    person(c, ox, 640, 240, (40, 26, 18), 1)
                    whip(c, ox + 60, 470, 1.0, 1, (40, 26, 18), t + k)
                text(c, 'THE POPULAR IMAGE', W / 2, 230, 90, 'black', 400, (240, 210, 160), shadow=False)
                c.restore()


def b58(c, t, dur, ctx):
    tm = cue(ctx, dur, 'Modern Egyptologists') - 0.2
    with cam(c, t, dur, (1.0, 1.05)):
        s1 = lerp(1.0, 0.45, prog(t, tm, 0.8, ease_io))
        y1 = lerp(420, 170, prog(t, tm, 0.8, ease_io))
        c.save(); c.translate(W / 2, y1); c.scale(s1, s1)
        text(c, '100,000', 0, 60, 220, 'black', 400, 'muted' if t > tm else 'cream')
        c.restore()
        if t > tm + 0.4:
            line(c, W / 2 - 200, 160, W / 2 + 200, 160, 'red', 1, 8, prog(t, tm + 0.4, 0.4))
        tag(c, 'Herodotus "was told"', W / 2, y1 + 170 * s1 + 30, 44, 'cream', 'ink', prog(t, 0.3, 0.5) * (1 - prog(t, tm, 0.4)))
        p = prog(t, tm + 0.3, 0.6, back)
        if p > 0:
            c.save(); c.translate(W / 2, 430); c.scale(p, p)
            text(c, '20,000-30,000', 0, 0, 150, 'black', 400, 'amber')
            c.restore()
            text(c, 'modern estimate, rotating in and out', W / 2, 520, 46, 'sans', 700, 'cream', alpha=clamp(p))
        rp = prog(t, cue(ctx, dur, 'twenty to thirty'), 0.5)
        if rp > 0:
            # groups arriving (left) and leaving (right) around a site
            wpyr(c, W / 2, 900, 300, 'amber', rp)
            for k in range(6):
                ph = (t * 0.25 + k / 6) % 1
                x = lerp(-100, W / 2 - 200, ph)
                for j in range(3):
                    person(c, x + j * 36, 900 + (j % 2) * 6, 80, 'cream', rp * win(ph, 0, 1, 0.15), walk=t + j)
                x2 = lerp(W / 2 + 200, W + 100, ph)
                for j in range(3):
                    person(c, x2 + j * 36, 900 + (j % 2) * 6, 80, 'muted', rp * win(ph, 0, 1, 0.15), walk=t + j)
            arrow(c, 300, 780, 700, 780, 'cream', rp, 5, 1, 20)
            arrow(c, 1220, 780, 1620, 780, 'muted', rp, 5, 1, 20)
            text(c, 'arrive', 500, 750, 34, 'sans', 700, 'cream', alpha=rp)
            text(c, 'go home', 1420, 750, 34, 'sans', 700, 'muted', alpha=rp)


def horse(c, x, y, s=1.0, a=1.0, t=0, trip=0.0, color=(70, 50, 40)):
    c.save(); c.translate(x, y); c.rotate(trip * 12); c.scale(s, s)
    rrect(c, -110, -190, 220, 80, 36, color, a)
    poly(c, [(80, -180), (130, -260), (170, -250), (120, -160)], color, a)
    rrect(c, 140, -275, 70, 40, 16, color, a)
    for k, lx in enumerate((-90, -60, 70, 95)):
        sw = math.sin(t * 6 + k * 1.6) * 0.3 * (1 - trip)
        if k >= 2:
            sw -= trip * 0.8
        c.drawLine(lx, -120, lx + math.sin(sw) * 110, -120 + math.cos(sw) * 110, P(color, a, stroke=16))
    bezier(c, [(-110, -170), (-150, -150), (-160, -90)], color, a, 12)
    # rider
    person(c, 0, -190, 120, 'cream', a)
    c.restore()


def b59(c, t, dur, ctx):
    tt = cue(ctx, dur, 'stumbled over') + 0.2
    pull = prog(t, cue(ctx, dur, 'It turned out') - 0.3, dur - cue(ctx, dur, 'It turned out'), smooth)
    with look(c, lerp(1.4, 0.75, pull), lerp(820, 960, pull), lerp(700, 560, pull)):
        sky(c, (100, 170, 200), (240, 214, 170), 760)
        giza_trio(c, 1300, 760, 0.8, 0.8)
        ground(c, 760, (214, 176, 118), 1, amp=4, x0=-1200, x1=W + 1200)
        # the wall
        rrect(c, 980, 810, 160, 50, 4, MUD, 1)
        for k in range(4):
            c.drawLine(980 + k * 40, 810, 980 + k * 40, 860, P(shade(MUD, 0.7), 1, stroke=2))
        hx = lerp(200, 900, prog(t, 0, tt, lambda p: clamp(p)))
        trip = prog(t, tt - 0.1, 0.4, ease_out) * (1 - prog(t, tt + 1.2, 0.8))
        horse(c, hx, 860, 1.0, 1, t if t < tt else tt, trip)
        # tomb outlines appearing across the ground
        r = rng(19)
        cues = [cue(ctx, dur, 'It turned out'), cue(ctx, dur, 'And then another'), cue(ctx, dur, 'And another')]
        k = 0
        for ci, cu in enumerate(cues):
            for j in range(4 + ci * 6):
                x = -300 + r.random() * 2500; y = 880 + r.random() * 380
                p = prog(t, cu - 0.2 + j * 0.04, 0.35)
                if p > 0:
                    rrect(c, x, y, 240, 130, 8, (120, 84, 56), p * 0.6)
                    rrect(c, x, y, 240, 130, 8, None, p, stroke=('amber', 8))
                    rrect(c, x + 90, y + 35, 60, 60, 4, None, p * 0.7, stroke=('amber', 5))
                k += 1
    tag(c, '1990', 200, 140, 64, 'amber', 'ink', prog(t, 0.2, 0.5))


def b60(c, t, dur, ctx):
    with cam(c, t, dur, (1.0, 1.07), ((0, 0), (0, -20))):
        sky(c, (100, 170, 200), (240, 214, 170), 600)
        giza_trio(c, 1000, 600, 1.4, 1)
        ground(c, 590, (214, 176, 118), 1, amp=3)
        for row in range(4):
            for k in range(9):
                x = 160 + k * 200 + (row % 2) * 100; y = 700 + row * 110
                p = prog(t, 0.2 + (row * 9 + k) * 0.03, 0.4, back)
                if p > 0:
                    c.save(); c.translate(x, y); c.scale(clamp(p) * (0.7 + row * 0.12), clamp(p) * (0.7 + row * 0.12))
                    tomb(c, 0, 0, 150, 1)
                    c.restore()
        tag(c, "the builders' cemetery", W / 2, 140, 60, 'cream', 'ink', prog(t, 0.2, 0.5))
        n = int(600 * prog(t, cue(ctx, dur, 'reports about') - 0.6, 1.3, lin))
        if n > 0:
            rrect(c, 1300, 230, 520, 220, 20, 'ink', 0.75)
            text(c, f'~{n}', 1560, 350, 120, 'black', 400, 'amber', shadow=False)
            text(c, 'skeletons', 1560, 420, 46, 'sans', 700, 'cream', shadow=False)
        tag(c, 'excavated by Zahi Hawass', 420, 270, 40, 'cream', 'ink', prog(t, cue(ctx, dur, 'Archaeologist Zahi'), 0.5))


def skeleton(c, x, y, s=1.0, a=1.0, col='cream', glow_arm=0.0, amp=0.0):
    """Outline skeleton, standing, feet at y."""
    pw = P(col, a, stroke=6 * s)
    circle(c, x, y - 560 * s, 44 * s, col, a, stroke=6 * s)
    c.drawLine(x, y - 515 * s, x, y - 300 * s, pw)
    for k in range(5):
        yy = y - 490 * s + k * 34 * s
        pa = skia.Path(); pa.addArc(skia.Rect(x - 60 * s, yy - 14 * s, x + 60 * s, yy + 24 * s), 200, 140); c.drawPath(pa, pw)
    c.drawOval(skia.Rect(x - 60 * s, y - 320 * s, x + 60 * s, y - 260 * s), pw)
    # arms
    c.drawLine(x - 50 * s, y - 490 * s, x - 90 * s, y - 360 * s, pw); c.drawLine(x - 90 * s, y - 360 * s, x - 110 * s, y - 240 * s, pw)
    c.drawLine(x + 50 * s, y - 490 * s, x + 90 * s, y - 360 * s, pw); c.drawLine(x + 90 * s, y - 360 * s, x + 110 * s, y - 240 * s, pw)
    if glow_arm > 0:
        glow(c, x + 100 * s, y - 300 * s, 70 * s, 'amber', 0.8 * glow_arm * a)
        c.drawLine(x + 92 * s, y - 315 * s, x + 112 * s, y - 290 * s, P('amber', a * glow_arm, stroke=10 * s))
    # legs
    c.drawLine(x - 30 * s, y - 280 * s, x - 40 * s, y - 140 * s, pw); c.drawLine(x - 40 * s, y - 140 * s, x - 44 * s, y, pw)
    c.drawLine(x + 30 * s, y - 280 * s, x + 40 * s, y - 140 * s, pw)
    if amp < 0.5:
        c.drawLine(x + 40 * s, y - 140 * s, x + 44 * s, y, pw)
    else:
        c.drawLine(x + 40 * s, y - 140 * s, x + 42 * s, y - 70 * s, pw)
        c.drawLine(x + 22 * s, y - 70 * s, x + 62 * s, y - 70 * s, P('amber', a, stroke=8 * s))


def b61(c, t, dur, ctx):
    with cam(c, t, dur, (1.0, 1.06)):
        g = prog(t, cue(ctx, dur, 'healed injuries') - 0.3, 0.6)
        am = prog(t, cue(ctx, dur, 'One man survived') + 0.5, 0.4)
        skeleton(c, 620, 960, 1.4, 1, 'cream', g, am)
        if g > 0:
            tag(c, 'healed fracture', 960, 430, 46, 'amber', 'ink', g, align='left')
            line(c, 950, 420, 790, 520, 'amber', g, 3)
        if am > 0:
            tag(c, 'leg amputation', 960, 880, 46, 'amber', 'ink', am, align='left')
            line(c, 950, 870, 700, 870, 'amber', am, 3)
        yp = prog(t, cue(ctx, dur, 'lived for fourteen') - 0.2, 1.4)
        if yp > 0:
            x0, x1, yy = 1100, 1800, 640
            line(c, x0, yy, lerp(x0, x1, yp), yy, 'cream', 1, 6)
            for k in range(int(14 * yp) + 1):
                circle(c, x0 + k * (x1 - x0) / 14, yy, 9, 'amber', 1)
            text(c, '+14 years', 1450, yy - 40, 80, 'black', 400, 'amber', alpha=yp)
        tag(c, 'Someone took care of him.', 1450, 1000, 50, 'cream', 'ink', prog(t, cue(ctx, dur, 'Someone took'), 0.5))


def b62(c, t, dur, ctx):
    tq = cue(ctx, dur, 'No way') - 0.3
    with cam(c, t, dur, (1.0, 1.06)):
        # tomb shaft
        rrect(c, 160, 200, 700, 760, 10, (60, 44, 34), 1)
        for k in range(12):
            for j in range(5):
                rrect(c, 170 + j * 140 + (k % 2) * 70, 210 + k * 62, 130, 54, 3, (90, 64, 48), 1)
        rrect(c, 250, 380, 520, 520, 8, (30, 22, 18), 1)
        lantern(c, 300, 450, 0.8, 0.7, t)
        for k, lab in enumerate(('bread', 'beer', 'bread')):
            p = prog(t, cue(ctx, dur, 'held jars') - 0.3 + k * 0.3, 0.5, back)
            x = 360 + k * 150
            if p > 0:
                c.save(); c.translate(x, 880); c.scale(p, p)
                jar(c, 0, 0, 0.9, 1, (196, 120, 80) if lab == 'bread' else (170, 100, 70))
                c.restore()
                tag(c, lab, x, 930, 32, 'cream', 'ink', clamp(p))
        tag(c, 'new tombs · 2010', 510, 160, 46, 'cream', 'ink', prog(t, 0.2, 0.5))
        qa = prog(t, tq, 0.5)
        if qa > 0:
            text(c, '\u201C', 980, 380, 200, 'serif', 400, 'amber', align='left', alpha=qa * 0.9, shadow=False)
            text(c, 'No way would they have been buried so honorably if they were slaves.', 1400, 420, 60, 'serif', 400, 'cream', alpha=qa,
                 maxw=820, reveal=prog(t, tq, (dur - tq) * 0.55, lin))
            text(c, '\u2014 Zahi Hawass', 1400, 860, 40, 'sans', 700, 'muted', alpha=prog(t, tq + 1.5, 0.5))


def b63(c, t, dur, ctx):
    with cam(c, t, dur, (1.0, 1.08), ((0, 0), (-40, 0))):
        c.drawRect(skia.Rect(-200, -200, W + 200, H + 200), P((214, 178, 120), 1))
        tag(c, 'Lost City of the Pyramid Builders', W / 2, 120, 56, 'cream', 'ink', prog(t, 0.2, 0.5))
        for k in range(6):
            p = prog(t, 0.3 + k * 0.15, 0.5)
            y = 220 + k * 130
            rrect(c, 200, y, 1500 * p, 100, 6, (170, 120, 80), 1)
            rrect(c, 212, y + 12, (1500 - 24) * p, 76, 4, (226, 196, 140), 1)
        fp = prog(t, cue(ctx, dur, 'where perhaps') - 0.4, 2.0, lin)
        n = int(46 * fp)
        y = 220 + 2 * 130
        rrect(c, 200, y, 1500, 100, 6, None, 1, stroke=('amber', 6))
        for k in range(n):
            rrect(c, 224 + (k % 23) * 63, y + 16 + (k // 23) * 36, 52, 30, 6, (120, 90, 140) if k % 2 else (90, 120, 150), 1)
        tag(c, '~35 m long', W / 2, y - 20, 44, 'cream', 'ink', prog(t, cue(ctx, dur, 'thirty-five'), 0.5))
        if n:
            tag(c, '40-50 per gallery', W / 2, 1010, 64, 'amber', 'ink', prog(t, cue(ctx, dur, 'forty or fifty') - 0.2, 0.5))


def b64(c, t, dur, ctx):
    with cam(c, t, dur, (1.0, 1.08)):
        ground(c, 760, (90, 64, 48), 1, amp=0)
        for row in range(2):
            for k in range(6):
                x = 220 + k * 300 + row * 150; y = 760 + row * 160
                p = prog(t, 0.1 + (row * 6 + k) * 0.08, 0.4, back)
                if p > 0:
                    c.save(); c.translate(x, y); c.scale(p, p); oven(c, 0, 0, 1.2, 1, 1, t); c.restore()
        r = rng(64)
        mp = prog(t, cue(ctx, dur, 'The most common') - 0.4, dur, lin)
        for k in range(int(40 * mp)):
            tk = cue(ctx, dur, 'The most common') - 0.4 + k * 0.06
            ph = clamp((t - tk) / 0.7)
            x = 200 + r.random() * 1520
            y = lerp(-80, 300 + r.random() * 300, ease_out(ph))
            bread_mold(c, x, y, 0.9, 1, r.random() * 60 - 30 + (1 - ph) * 90)
        text(c, 'BAKERIES', W / 2, 170, 100, 'black', 400, 'amber', alpha=prog(t, 0.0, 0.4))
        tag(c, 'bread molds everywhere', W / 2, 1010, 52, 'cream', 'ink', prog(t, cue(ctx, dur, 'bread molds') - 0.2, 0.5))


def b65(c, t, dur, ctx):
    with cam(c, t, dur, (1.0, 1.05)):
        rrect(c, 160, 120, 1600, 860, 24, (30, 34, 32), 1, shadow=True)
        rrect(c, 180, 140, 1560, 820, 18, None, 1, stroke=(WOOD, 10))
        text(c, 'DAILY MENU', W / 2, 230, 70, 'black', 400, 'cream', shadow=False)
        tag(c, 'estimate: Richard Redding', W / 2, 300, 34, 'muted', 'ink', 1)
        nc = int(11 * prog(t, cue(ctx, dur, 'eleven cattle') - 0.4, 1.6, lin))
        for k in range(nc):
            cow(c, 330 + k * 100, 470, 0.75, 1)
        if nc:
            text(c, f'{nc}', 1560, 440, 90, 'black', 400, 'amber', shadow=False)
            text(c, 'cattle', 1560, 490, 40, 'sans', 800, 'cream', shadow=False)
        else:
            text(c, 'Feeding the workforce', W / 2, 600, 70, 'serif', 400, 'cream', alpha=prog(t, 0.2, 0.5), shadow=False)
        ns = int(37 * prog(t, cue(ctx, dur, 'thirty-seven') - 0.3, 2.0, lin))
        for k in range(ns):
            sheep(c, 290 + (k % 16) * 60, 620 + (k // 16) * 70, 0.55, 1)
        if ns:
            text(c, f'{ns}', 1560, 650, 90, 'black', 400, 'amber', shadow=False)
            text(c, 'sheep & goats', 1560, 700, 40, 'sans', 800, 'cream', shadow=False)
        wp = prog(t, cue(ctx, dur, 'More than four') - 0.2, 1.4)
        if wp > 0:
            text(c, f'{int(4000 * wp):,}+ lb of meat', W / 2, 880, 90, 'black', 400, 'cream', alpha=clamp(wp * 3), shadow=False)
            text(c, 'every day', W / 2, 935, 36, 'sans', 700, 'muted', alpha=clamp(wp * 3), shadow=False)


def b66(c, t, dur, ctx):
    with cam(c, t, dur, (1.0, 1.05)):
        text(c, '\u201C', 200, 360, 220, 'serif', 400, 'amber', align='left', alpha=0.9, shadow=False)
        text(c, 'They probably got a much better diet than they got in their village.', 760, 330, 64, 'serif', 400, 'cream',
             maxw=1000, reveal=prog(t, 0.1, dur * 0.7, lin))
        text(c, '\u2014 Richard Redding', 760, 680, 40, 'sans', 700, 'muted', alpha=prog(t, 1.0, 0.5))
        sw = prog(t, dur * 0.35, 0.8, ease_io)
        # village plate slides aside, meat & bread plate slides in
        for k, (x0, x1) in enumerate(((1520, 2300), (2400, 1520))):
            x = lerp(x0, x1, sw); y = 560
            c.drawOval(skia.Rect(x - 200, y - 70, x + 200, y + 70), P('cream', 1))
            c.drawOval(skia.Rect(x - 160, y - 52, x + 160, y + 52), P((220, 210, 190), 1))
            if k == 0:
                for j in range(14):
                    circle(c, x - 90 + (j % 7) * 30, y - 15 + (j // 7) * 26, 10, (170, 120, 60), 1)
                text(c, 'village', x, y + 130, 40, 'sans', 700, 'muted')
            else:
                c.drawOval(skia.Rect(x - 130, y - 40, x + 10, y + 30), P((170, 70, 60), 1))
                circle(c, x - 100, y - 10, 14, 'cream', 1)
                bread_mold(c, x + 80, y - 10, 0.7, 1, 70)
                text(c, 'pyramid town', x, y + 130, 40, 'sans', 700, 'amber')


def b67(c, t, dur, ctx):
    z = kf(t, [(0, 1.0), (dur * 0.6, 3.0), (dur, 3.2)])
    with look(c, z, kf(t, [(0, 960), (dur * 0.6, 990)]), kf(t, [(0, 560), (dur * 0.6, 520)])):
        r = cutaway(c, 960, 980, 1300, 1, king=0.3, relief=prog(t, cue(ctx, dur, 'relieving') - 0.3, 0.8), t=t)
        kx, ky, kw, kh, top = r
        lp = prog(t, dur * 0.5, dur * 0.45, smooth)
        lantern(c, lerp(kx - 60, kx + kw * 0.6, lp), ky - kh - 40, 0.2, lp, t)
    tag(c, '1837', 200, 150, 70, 'amber', 'ink', prog(t, 0.2, 0.5))
    tag(c, 'relieving chambers', W / 2, 150, 56, 'cream', 'ink', prog(t, cue(ctx, dur, 'relieving'), 0.5))


def b68(c, t, dur, ctx):
    with cam(c, t, dur, (1.0, 1.08), ((0, 0), (-30, -10))):
        rrect(c, -100, -100, W + 200, H + 200, 0, (120, 92, 80), 1)
        r = rng(68)
        for k in range(26):
            x, y = r.random() * W, r.random() * H
            poly(c, [(x, y), (x + 120, y + 20), (x + 90, y + 80), (x - 20, y + 60)], (106, 80, 70), 0.6)
        for k in range(4):
            c.drawLine(-100, 250 + k * 230, W + 100, 240 + k * 230, P((80, 60, 52), 1, stroke=8))
        ochre = (190, 50, 36)
        p = prog(t, 0.4, 2.5, lin)
        # painted gang marks: a cartouche and signs
        c.save(); c.translate(560, 560); c.rotate(-4)
        ca = clamp(p * 2)
        rrect(c, -110, -240, 220, 480, 110, None, ca, stroke=(ochre, 12))
        for k, g in enumerate(('sun', 'water', 'bird', 'leg')):
            if p * 6 > k + 1:
                glyph(c, 0, -150 + k * 100, 90, g, ochre, 1)
        c.restore()
        for k in range(10):
            if p * 10 > k:
                glyph(c, 900 + (k % 5) * 130, 420 + (k // 5) * 160, 100, GLYPHS[(k * 3) % len(GLYPHS)], ochre, 0.9)
        tp = prog(t, cue(ctx, dur, 'the Friends of Khufu') - 0.3, 0.6, back)
        if tp > 0:
            c.save(); c.translate(1250, 880); c.scale(tp, tp)
            rrect(c, -520, -80, 1040, 150, 20, 'cream', 1, shadow=True)
            text(c, '"The Friends of Khufu Gang"', 0, 20, 62, 'serif', 400, INK, shadow=False)
            c.restore()
        tag(c, 'never meant to be seen', 1250, 200, 50, 'cream', 'ink', prog(t, cue(ctx, dur, 'never meant'), 0.5))


def b69(c, t, dur, ctx):
    tc = cue(ctx, dur, 'But slaves in chains') - 0.2
    with cam(c, t, dur, (1.0, 1.05)):
        tilt = kf(t, [(0, 0.0), (tc, 0.0), (tc + 1.4, 0.42)], ease_out) + math.sin(t * 2) * 0.02
        lift = prog(t, tc + 0.6, 1.2)
        def lf_(c, x, y, a):
            for k in range(3):
                person(c, x - 60 + k * 60, y - 4, 90, 'cream', a)
        def rf_(c, x, y, a):
            for k in range(5):
                c.drawOval(skia.Rect(x - 90 + k * 36, y - 30 - lift * 160, x - 54 + k * 36, y - 6 - lift * 160), P('muted', a * (1 - lift), stroke=8))
        balance(c, W / 2, 260, tilt, 1, lf_, rf_, 440)
        text(c, 'Labor duty / rotation', W / 2 - 440, 880, 46, 'sans', 800, 'cream', alpha=prog(t, cue(ctx, dur, 'rotation') - 0.2, 0.5))
        text(c, 'Slaves in chains', W / 2 + 440, 880, 46, 'sans', 800, 'muted', alpha=prog(t, 0.4, 0.5))
        tag(c, 'how voluntary? still debated', W / 2, 140, 46, 'cream', 'ink', prog(t, cue(ctx, dur, 'how voluntary') - 0.2, 0.5) * win(t, 0, tc + 0.5))
        tag(c, 'Evidence: organized, fed, cared for', W / 2, 1000, 56, 'amber', 'ink', prog(t, cue(ctx, dur, "The evidence doesn't") - 0.2, 0.5))


def b70(c, t, dur, ctx):
    with cam(c, t, dur, (1.0, 1.1), ((0, 0), (0, 30))):
        stars(c, t, 1, 140, 800)
        ground(c, 800, (30, 40, 44), 1, amp=4)
        giza_trio(c, 820, 810, 1.3, 1, (60, 80, 90))
        up = prog(t, 0.6, 2.0)
        ufo(c, 1450 + math.sin(t) * 30, 300 + math.sin(t * 1.4) * 14, 300, t, 0.45 * up, 0)
        qmark(c, 1450, 120, 150, 'amber', prog(t, 1.4, 0.5))
    text(c, 'Why do people believe otherwise?', W / 2, 960, 60, 'serif', 400, 'cream', alpha=prog(t, cue(ctx, dur, 'why do so many') - 0.2, 0.6))


# =====================================================================================
# CHAPTER 7: Aliens, lost worlds and the answer
# =====================================================================================
def b71(c, t, dur, ctx):
    with cam(c, t, dur, (1.0, 1.06)):
        stars(c, t, 0.7)
        bp = prog(t, 0.1, 0.7, back)
        c.save(); c.translate(760, 560); c.scale(bp, bp); c.rotate(-6)
        book(c, 0, 0, 380, 520, 1, (150, 60, 50), 'Chariots of the Gods', '1968')
        c.restore()
        for k in range(4):
            ang = t * 0.9 + k * math.pi / 2
            x = 760 + math.cos(ang) * 420; y = 560 + math.sin(ang) * 150
            if math.sin(ang) < 0 and bp > 0.5:
                ufo(c, x, y, 110, t + k, 0.9)
        for k in range(4):
            ang = t * 0.9 + k * math.pi / 2
            x = 760 + math.cos(ang) * 420; y = 560 + math.sin(ang) * 150
            if math.sin(ang) >= 0 and bp > 0.5:
                ufo(c, x, y, 110, t + k, 0.9)
        tag(c, 'Erich von Däniken', 1450, 420, 54, 'cream', 'ink', prog(t, cue(ctx, dur, 'Erich') - 0.2, 0.5))
        tag(c, 'bestseller', 1450, 520, 46, 'amber', 'ink', prog(t, cue(ctx, dur, 'bestseller') - 0.2, 0.5))
        sp = prog(t, cue(ctx, dur, 'He suggested'), 0.6)
        if sp > 0:
            ufo(c, 1450, 700, 200, t, sp, 0.8)
            wpyr(c, 1450, 980, 260, 'amber', sp)
            tag(c, 'claim: visitors from space', 1450, 1040, 40, 'cream', 'ink', sp)


def b72(c, t, dur, ctx):
    with cam(c, t, dur, (1.0, 1.08)):
        fog = prog(t, dur * 0.55, dur * 0.4)
        c.drawRect(skia.Rect(0, 300, W, H), P((10, 40, 56), 1))
        sunken_city(c, W / 2, 660, 900, t, 1 - fog * 0.8)
        for k in range(8):
            x = (k * 300 + t * 40) % (W + 600) - 300
            glow(c, x, 500 + (k % 3) * 120, 400, 'cream', 0.35 * fog)
        tag(c, 'a forgotten advanced civilization?', W / 2, 160, 56, 'cream', 'ink', prog(t, 0.2, 0.5))
        tag(c, 'an idea, not a discovery', W / 2, 1000, 46, 'muted', 'ink', fog)


def b73(c, t, dur, ctx):
    with cam(c, t, dur, (1.0, 1.06)):
        items = [('2.3 million', 'blocks'), ('< 1 inch', 'level'), ('80 t', 'granite beams'), ('146 m', 'tall')]
        n = len(items)
        for k, (big, small) in enumerate(items):
            t0 = 0.3 + k * (dur - 1.2) / n
            sc, al = slam(t, t0, 0.25)
            x = W / 2 + (k - (n - 1) / 2) * 440 + math.sin(t + k) * 8; y = 520 + (k % 2) * 80
            if al > 0:
                c.save(); c.translate(x, y); c.scale(sc, sc); c.rotate((k % 2 * 2 - 1) * 3)
                rrect(c, -200, -120, 400, 240, 20, 'panel2', al, shadow=True)
                text(c, big, 0, 10, 72 if len(big) < 8 else 56, 'black', 400, 'amber', alpha=al, shadow=False)
                text(c, small, 0, 70, 38, 'sans', 700, 'cream', alpha=al, shadow=False)
                c.restore()
        text(c, 'Staggering.', W / 2, 220, 90, 'serif', 400, 'cream', alpha=prog(t, cue(ctx, dur, 'The pyramid is staggering') - 0.2, 0.5))
        text(c, 'Ordinary humans did this?', W / 2, 900, 60, 'sans', 800, 'muted', alpha=prog(t, cue(ctx, dur, 'ordinary humans') - 0.3, 0.5))


def qrain(c, t, t0, n=238, a=1.0, sweep=0.0):
    r = rng(238).random((n, 3))
    for k, (x, d, s) in enumerate(r):
        tk = t0 + d * 2.5
        if t < tk:
            continue
        fall = ease_out(clamp((t - tk) / 0.9))
        col = k % 20
        row = k // 20
        gx = 90 + col * 92 + (row % 2) * 30; gy = 1040 - row * 52
        sx = x * W
        px, py = lerp(sx, gx, fall), lerp(-60, gy, fall)
        px += sweep * (1400 + (k % 7) * 80) * (1 if col > 9 else -1)
        text(c, '?', px, py, 54 + s * 16, 'serif', 400, 'amber', alpha=a * (1 - sweep), shadow=False)


def b74(c, t, dur, ctx):
    tq = cue(ctx, dur, 'Chariots of the Gods was') - 0.2
    with cam(c, t, dur, (1.0, 1.05)):
        pa_ = win(t, -1, tq + 0.3)
        if pa_ > 0:
            c.save(); c.translate(W / 2, 600); c.rotate(-4)
            book(c, 0, 0, 300, 420, pa_, (150, 60, 50), 'Chariots of the Gods', '1968')
            c.restore()
            tag(c, 'von Däniken, on his own book:', W / 2, 960, 52, 'cream', 'ink', pa_ * prog(t, 0.2, 0.5))
        qrain(c, t, cue(ctx, dur, '238') - 0.6)
        rrect(c, 260, 220, 1400, 420, 24, (8, 26, 34), 0.8 * prog(t, tq, 0.4))
        text(c, '\u201C', 300, 380, 200, 'serif', 400, 'amber', align='left', alpha=prog(t, tq, 0.4), shadow=False)
        text(c, 'Chariots of the Gods was full of speculation. I had 238 question marks.', W / 2, 360, 62, 'serif', 400, 'cream',
             maxw=1200, alpha=prog(t, tq, 0.4), reveal=prog(t, tq, dur - tq - 1.5, lin))
        text(c, '\u2014 Erich von Däniken', W / 2, 580, 40, 'sans', 700, 'muted', alpha=prog(t, tq + 2.0, 0.5))


def evidence_icons(c, t, t0, y=560, a=1.0, gap=0.35, labels=True):
    items = [('papyrus', 'DIARY'), ('river', 'RIVER'), ('oven', 'BAKERIES'), ('tomb', 'GRAVES')]
    for k, (kind, lab) in enumerate(items):
        sc, al = slam(t, t0 + k * gap, 0.28)
        if al <= 0:
            continue
        x = 330 + k * 420
        c.save(); c.translate(x, y); c.scale(sc, sc)
        circle(c, 0, 0, 160, 'panel2', al * a)
        circle(c, 0, 0, 160, 'amber', al * a, stroke=5)
        if kind == 'papyrus':
            scroll_icon(c, 0, 0, 0.9, al * a)
        elif kind == 'river':
            river_icon(c, 0, 0, 0.9, al * a, t)
        elif kind == 'oven':
            oven(c, 0, 50, 1.1, al * a, 1, t)
        else:
            tomb(c, 0, 60, 220, al * a)
        c.restore()
        if labels:
            text(c, lab, x, y + 240, 50, 'black', 400, 'cream', alpha=al * a)


def b75(c, t, dur, ctx):
    sw = prog(t, 0.2, 1.2, ease_in)
    with cam(c, t, dur, (1.0, 1.05)):
        qrain(c, 20, 0, sweep=sw)
        evidence_icons(c, t, cue(ctx, dur, 'At Giza') - 0.3)
        text(c, "Question marks aren't evidence.", W / 2, 180, 70, 'serif', 400, 'cream', alpha=prog(t, 0.2, 0.5))
        tag(c, "Let's put it all together", W / 2, 1010, 52, 'amber', 'ink', prog(t, cue(ctx, dur, "So let's") - 0.2, 0.5))


def b76(c, t, dur, ctx):
    with cam(c, t, dur, (1.0, 1.06)):
        x0, x1, yy = 260, 1660, 170
        line(c, x0, yy, x1, yy, 'muted', 1, 5)
        for yr, lab in ((-3000, '3000 BC'), (-2500, '2500 BC'), (-2000, '2000 BC')):
            x = lerp(x0, x1, (yr + 3000) / 1000)
            text(c, lab, x, yy + 50, 30, 'sans', 600, 'muted')
        mx = lerp(x0, x1, 400 / 1000)
        mp = prog(t, 0.2, 0.6, back)
        circle(c, mx, yy, 16 * mp, 'amber', 1); pulse_ring(c, mx, yy, t, 'amber', 18, 60)
        text(c, '~2600 BC', mx, yy - 34, 46, 'black', 400, 'amber', alpha=clamp(mp))
        c.save(); c.translate(0, -90)
        ground(c, 860, (214, 176, 118), 1, amp=0)
        # stepped quarry pit cut into the ground
        pit = [(120, 862), (760, 862), (760, 905), (715, 905), (715, 950), (670, 950), (670, 1000), (210, 1000), (210, 950), (165, 950), (165, 905), (120, 905)]
        poly(c, pit, (150, 112, 70), 1)
        for k in range(5):
            rrect(c, 225 + k * 88, 955, 78, 40, 3, (200, 166, 116), 1)
        for k in range(3):
            rrect(c, 180 + k * 220, 910, 90, 36, 3, (200, 166, 116), 1)
        for k in range(2):
            person(c, 300 + k * 260, 1000, 70, (60, 40, 30), 1)
            sw = math.sin(t * 8 + k * 2) * 10
            c.drawLine(300 + k * 260 + 10, 960, 330 + k * 260, 940 + sw, P((60, 40, 30), 1, stroke=5))
        tag(c, 'quarry', 440, 820, 40, 'cream', 'ink', prog(t, 0.6, 0.4))
        pp = prog(t, 0.4, dur - 0.8, smooth)
        wpyr(c, 1350, 865, 820, 'amber', 1, 0.3 + 0.65 * pp, 18)
        for k in range(3):
            q = (t * 0.35 + k / 3) % 1
            x = lerp(720, 1020, q)
            sledge(c, x, 862, 120, win(q, 0, 1, 0.15), load=True)
        c.restore()
        tag(c, 'cut right beside the site', 520, 1000, 44, 'cream', 'ink', prog(t, cue(ctx, dur, 'Most of the stone'), 0.5))
        tag(c, 'copper + stone tools', 1350, 1000, 44, 'cream', 'ink', prog(t, cue(ctx, dur, 'with copper'), 0.5))


def b77(c, t, dur, ctx):
    z = kf(t, [(0, 1.25), (dur * 0.5, 1.4), (dur * 0.8, 4.2), (dur, 4.4)])
    cfx, cfy = kf(t, [(0, (0.6, 0.5)), (dur * 0.5, (0.58, 0.42)), (dur * 0.8, (0.54, 0.205)), (dur, (0.54, 0.205))])
    to = emap(c, cfx, cfy, z, 1)
    gx, gy = to(*GIZA); ax, ay = to(*ASWAN); tx, ty = to(0.55, 0.207)
    br = [to(0.529, 0.18), to(0.522, 0.2), to(0.526, 0.222), to(0.521, 0.245)]
    for w_, al in ((26, 0.25), (12, 1.0)):
        polyline(c, br, 'amber', al * (0.6 + 0.4 * math.sin(t * 3)), w_)
    near = prog(t, dur * 0.7, 0.6)
    pin(c, ax, ay, t, 'Aswan granite', 1 - near, 0.3, side='right')
    pin(c, gx, gy, t, 'Giza harbor', 1, 0.0, side='left')
    pin(c, tx, ty, t, 'Tura limestone' if near > 0.5 else None, 1, 0.6, side='right')
    route = [to(*q) for q in NILE[2:]]
    p = prog(t, 0.4, dur * 0.5, smooth)
    x, y = mover(c, route, p)
    if p < 1:
        boat2(c, x, y - 10, 120, 1, t, load=1, lc=GRANITE)
    p2 = prog(t, dur * 0.8, dur * 0.18, smooth)
    x2, y2 = mover(c, [(tx, ty), br[1], (gx, gy)], p2)
    boat2(c, x2, y2 - 10, 140, near, t, load=2)
    tag(c, 'a now-vanished branch of the Nile', W / 2, 1010, 50, 'amber', 'ink', prog(t, cue(ctx, dur, 'a now-vanished'), 0.5))


def b78(c, t, dur, ctx):
    t2 = cue(ctx, dur, 'then up ramps') - 0.4
    a1 = win(t, -1, t2)
    if a1 > 0:
        with cam(c, t, t2, (1.15, 1.25), ((0, 60), (-40, 60))):
            sky(c, (100, 170, 200), (240, 214, 170), 800, a1)
            haul_scene(c, t, a1, wet=1.0, n=6)
            tag(c, 'wetted sand', 960, 940, 50, 'cream', 'ink', a1 * prog(t, 0.4, 0.5))
    a2 = win(t, t2, dur + 1)
    if a2 > 0:
        tt = t - t2
        with cam(c, tt, dur - t2, (1.0, 1.06)):
            ground(c, 900, (214, 176, 118), a2, amp=2)
            # partially built pyramid + steep ramp with posts
            wpyr(c, 1350, 905, 1000, 'amber', a2, 0.85, 18)
            holes, base, top = hatnub_ramp(c, 700, 900, a2, posts=1.0)
            sp = prog(tt, 0.3, dur - t2 - 1.2, smooth)
            sx, sy = lerp(base[0] + 20, top[0] - 20, sp), lerp(900, top[1] + 20, sp)
            ang = -math.degrees(math.atan2(900 - top[1], top[0] - base[0]))
            c.save(); c.translate(sx, sy); c.rotate(ang); sledge(c, -90, 0, 180, a2, load=True); c.restore()
            line(c, sx + 60, sy - 40, holes[-1][0], holes[-1][1] - 50, (215, 180, 120), a2, 5)
            cp = prog(tt, dur - t2 - 0.9, 0.3, back)
            if cp > 0:
                stone(c, 1050, 905 - 1000 * 0.64 * 0.85 - 40 * cp, 90, 40, LIME, a2)
                glow(c, 1095, 905 - 1000 * 0.64 * 0.85, 120, 'amber', 0.6 * (1 - clamp((tt - (dur - t2 - 0.6)) / 0.6)))
            tag(c, 'ramps + rope-and-post', W / 2, 140, 54, 'amber', 'ink', a2 * prog(tt, 0.2, 0.5))


def b79(c, t, dur, ctx):
    t2 = cue(ctx, dur, 'and buried with honor') - 0.4
    a1 = win(t, -1, t2)
    if a1 > 0:
        with cam(c, t, t2, (1.0, 1.06)):
            ground(c, 820, (40, 90, 92), a1, amp=0)
            gangs = [('FRIENDS OF KHUFU', 'amber'), ('GANG 2', 'red'), ('GANG 3', 'green'), ('GANG 4', 'blue')]
            for g, (lab, col) in enumerate(gangs):
                p = prog(t, cue(ctx, dur, 'organized into') - 0.6 + g * 0.2, 0.5, back)
                gx = 160 + g * 440
                if p <= 0:
                    continue
                banner(c, gx, 820, 360, lab, col, a1 * clamp(p), t)
                for k in range(5):
                    person(c, gx + 40 + k * 56, 830 + (k % 2) * 8, 110 * clamp(p), 'cream', a1 * clamp(p), walk=t + k)
            icons = [('bread', cue(ctx, dur, 'fed bread')), ('beer', cue(ctx, dur, 'beer')), ('beef', cue(ctx, dur, 'and beef')), ('care', cue(ctx, dur, 'cared for'))]
            for k, (kind, tk) in enumerate(icons):
                p = prog(t, tk - 0.2, 0.4, back)
                if p <= 0:
                    continue
                x = 380 + k * 380; y = 240
                c.save(); c.translate(x, y); c.scale(p, p)
                circle(c, 0, 0, 100, 'panel2', a1); circle(c, 0, 0, 100, 'amber', a1, stroke=4)
                if kind == 'bread':
                    bread_mold(c, 0, 10, 0.9, a1, 0)
                elif kind == 'beer':
                    jar(c, 0, 60, 0.75, a1)
                elif kind == 'beef':
                    cow(c, -10, 40, 0.8, a1)
                else:
                    poly(c, [(-14, -50), (14, -50), (14, -14), (50, -14), (50, 14), (14, 14), (14, 50), (-14, 50), (-14, 14), (-50, 14), (-50, -14), (-14, -14)], 'red', a1)
                c.restore()
                text(c, kind.upper() if kind != 'care' else 'CARE', x, y + 150, 36, 'sans', 800, 'cream', alpha=a1 * clamp(p))
            tag(c, 'tens of thousands of Egyptians', W / 2, 1010, 50, 'cream', 'ink', a1 * prog(t, 0.3, 0.5))
    a2 = win(t, t2, dur + 1)
    if a2 > 0:
        tt = t - t2
        with cam(c, tt, dur - t2, (1.0, 1.06)):
            sky(c, (60, 80, 110), (250, 170, 80), 620, a2)
            sun(c, 1500, 560, 90, a2)
            wpyr(c, 900, 640, 800, LIME, a2, 1, None, 0.7)
            ground(c, 630, (200, 150, 90), a2, amp=3)
            for row in range(3):
                for k in range(8):
                    c.save(); c.translate(200 + k * 220 + (row % 2) * 110, 760 + row * 110); c.scale(0.6 + row * 0.15, 0.6 + row * 0.15)
                    tomb(c, 0, 0, 150, a2)
                    c.restore()
            tag(c, "buried with honor beside the king's tomb", W / 2, 1020, 50, 'cream', 'ink', a2 * prog(tt, 0.2, 0.5))


def b80(c, t, dur, ctx):
    with cam(c, t, dur, (1.0, 1.05)):
        tag(c, 'Is every detail solved? No.', W / 2, 150, 60, 'cream', 'ink', prog(t, 0.2, 0.5) * win(t, 0, cue(ctx, dur, 'We have their diary') + 0.2))
        items = [('Diary', 'their diary'), ('River', 'their river'), ('Tools', 'their tools'), ('Town', 'their town'), ('Graves', 'and their graves')]
        for k, (lab, ph) in enumerate(items):
            tk = cue(ctx, dur, ph) - 0.2
            p = prog(t, tk, 0.4, back)
            y = 330 + k * 120
            rrect(c, 560, y - 70, 800, 100, 16, 'panel', 0.7)
            text(c, lab, 700, y, 64, 'black', 400, 'cream' if p > 0 else 'muted', align='left', alpha=0.4 + 0.6 * clamp(p))
            if p > 0:
                check(c, 1260, y - 25, 70, 'green', 1, clamp(p))
        tr = cue(ctx, dur, 'The exact ramps') - 0.2
        p = prog(t, tr, 0.4, back)
        y = 330 + 5 * 120
        rrect(c, 560, y - 70, 800, 100, 16, 'panel', 0.7 * clamp(p))
        text(c, 'Exact ramp design', 640, y, 52, 'black', 400, 'amber', align='left', alpha=clamp(p))
        qmark(c, 1280, y - 35, 90, 'amber', clamp(p) * (0.7 + 0.3 * math.sin(t * 4)))


def b81(c, t, dur, ctx):
    pull = prog(t, 0.3, dur - 0.6, ease_io)
    with look(c, lerp(1.9, 0.85, pull), 960, lerp(500, 560, pull)):
        sky(c, (40, 100, 130), (240, 190, 120), 640)
        ground(c, 640, (210, 170, 110), 1, amp=3, x0=-1400, x1=W + 1400)
        poly(c, [(-1400, 760), (W + 1400, 760), (W + 1400, 1300), (-1400, 1300)], GREEN, 1)
        water(c, 900, t, RIVER, 1, 6, 300, -1400, W + 1400)
        wpyr(c, 960, 650, 560, LIME, 1, 1, None, 0.76)
        glow(c, 960 + 45, 650 - 358, 120, (255, 240, 200), 0.6 + 0.3 * math.sin(t * 2))
        for k in range(14):
            x = -1100 + k * 330
            if abs(x - 960) < 300:
                continue
            if k % 3 == 0:
                oven(c, x, 760, 0.5, 1, 1, t)
            elif k % 3 == 1:
                for j in range(3):
                    rrect(c, x - 60 + j * 44, 700, 40, 40, 4, MUD, 1)
            else:
                palm(c, x, 760, 110, t)
            for j in range(3):
                rrect(c, x - 120 + j * 80, 800, 70, 30, 3, (110, 168, 104), 1)
        for k in range(5):
            bx = (k * 700 + t * 70) % (W + 2400) - 1200
            boat2(c, bx, 960, 200, 1, t, load=k % 3)
    rrect(c, -20, 40, W + 40, 270, 0, 'ink', 0.55 * prog(t, 0.2, 0.5))
    text(c, '\u201CNot how the Egyptians built the Pyramids, but how the Pyramids helped build Egypt.\u201D', W / 2, 130, 52, 'serif', 400, 'cream',
         maxw=1500, alpha=prog(t, 0.2, 0.5), reveal=prog(t, cue(ctx, dur, 'is not how') - 0.3, dur * 0.6, lin))
    text(c, '\u2014 Mark Lehner', W / 2, 270, 36, 'sans', 700, 'muted', alpha=prog(t, cue(ctx, dur, 'is not how') + 1.0, 0.5))


def b82(c, t, dur, ctx):
    with cam(c, t, dur, (1.0, 1.08), ((0, 0), (-60, 10))):
        sky(c, (20, 30, 60), (240, 120, 70), 700)
        stars(c, t, 0.6, 60, 400)
        sun(c, 1250, 640, 80, 0.8, (255, 140, 60))
        wpyr(c, 1250, 700, 760, LIME, 1, 1, None, 0.6)
        glow(c, 1250 + 60, 700 - 486, 140, 'amber', 0.6)
        water(c, 700, t, (40, 80, 120), 1, 6, 400)
        bp = prog(t, 0, dur, smooth)
        boat2(c, lerp(200, 800, bp), 780, 320, 1, t, load=3, crew=3)
        rp = prog(t, cue(ctx, dur, 'hauling a stone') - 0.5, 1.2, ease_io)
        c.save(); c.translate(420, 300); c.rotate(-4)
        papyrus(c, -200, -120, 400, 240, 1 - rp * 0.3, 1 - rp, 4, seed=82, glow_a=0.3)
        c.restore()
        tag(c, 'remember Merer', 420, 520, 56, 'amber', 'ink', prog(t, cue(ctx, dur, 'remember Merer') - 0.2, 0.5) * (1 - rp))


def b83(c, t, dur, ctx):
    with cam(c, t, dur, (1.0, 1.04)):
        p = prog(t, 0.1, 0.6, back)
        c.save(); c.translate(W / 2, 260); c.scale(p, p)
        wpyr(c, -500, 40, 110, 'amber', 1)
        text(c, 'The Eureka Archive', 40, 40, 96, 'serif', 400, 'amber', align='center')
        c.restore()
        text(c, 'Real mysteries. Real evidence.', W / 2, 375, 44, 'sans', 700, 'muted', alpha=prog(t, 0.5, 0.5))
        for k in range(2):
            q = prog(t, 0.8 + k * 0.3, 0.6, ease_out)
            x = lerp(-700 if k == 0 else W + 100, 250 + k * 760, q)
            rrect(c, x, 440, 660, 372, 20, 'panel2', 0.7 * q, stroke=('amber', 4))
            qmark(c, x + 330, 600, 140, 'amber', 0.5 * q)


def chapter_card(c, t, dur, number, title_):
    a = fade_io(t, dur, 0.2, 0.3)
    text(c, f'{number:02d}', W / 2, 700, 520, 'black', 400, 'amber', alpha=a * 0.07 * prog(t, 0.0, 0.6), shadow=False)
    pr = prog(t, 0.1, 0.7)
    wpyr(c, W / 2, 360, 110 * back(prog(t, 0.0, 0.5)), 'amber', a)
    glow(c, W / 2 + 9, 290, 90, 'amber', 0.4 * a)
    line(c, W / 2 - 300 * pr, 470, W / 2 + 300 * pr, 470, 'amber', a, 4)
    kicker(c, f'Chapter {number}', W / 2, 440, t, a=a, size=34)
    text(c, title_, W / 2, 590, 110, 'serif', 400, 'cream', alpha=a, reveal=clamp((t - 0.2) / 0.9), maxw=1700)


def outro(c, t, dur):
    a = fade_io(t, dur, 0.5, 0.8)
    text(c, 'The Eureka Archive', W / 2, 200, 84, 'serif', 400, 'amber', alpha=a)
    text(c, 'More mysteries, decoded with evidence', W / 2, 270, 38, 'sans', 600, 'muted', alpha=a)
    for k in range(2):
        rrect(c, 250 + k * 760, 400, 660, 372, 20, 'panel2', a * 0.5, stroke=('amber', 3))
    circle(c, W / 2, 920, 70, 'amber', a * 0.25, stroke=3)
    for k in range(5):
        x = 200 + k * 380 + math.sin(t * 0.5 + k) * 20
        wpyr(c, x, 1080, 140, 'amber', a * 0.15)


# =====================================================================================
# thumbnail (1280x720)
# =====================================================================================
def thumbnail(c):
    TW, TH = 1280, 720
    p = skia.Paint()
    p.setShader(skia.GradientShader.MakeRadial((820, 330), 900, [C((24, 92, 90)), C((4, 24, 26))]))
    c.drawRect(skia.Rect(0, 0, TW, TH), p)
    # rays
    for k in range(14):
        ang = -math.pi / 2 + (k - 6.5) * 0.18
        pa = skia.Path(); pa.moveTo(860, 260)
        pa.lineTo(860 + math.cos(ang - 0.04) * 1200, 260 + math.sin(ang - 0.04) * 1200)
        pa.lineTo(860 + math.cos(ang + 0.04) * 1200, 260 + math.sin(ang + 0.04) * 1200); pa.close()
        c.drawPath(pa, P('amber', 0.05))
    glow(c, 860, 360, 520, 'amber', 0.45)
    # giant pyramid
    cx, by, B = 860, 700, 820
    h = B * 0.64
    poly(c, [(cx - B / 2, by), (cx + B * 0.08, by - h), (cx + B * 0.08, by)], (255, 190, 50))
    poly(c, [(cx + B * 0.08, by), (cx + B * 0.08, by - h), (cx + B / 2, by)], (196, 120, 20))
    for k in range(1, 16):
        yy = by - h * k / 16; f = k / 16
        c.drawLine(lerp(cx - B / 2, cx + B * 0.08, f), yy, lerp(cx + B / 2, cx + B * 0.08, f), yy, P((150, 90, 10), 0.35, stroke=2))
    glow(c, cx + B * 0.08, by - h, 90, (255, 240, 200), 0.8)
    c.drawRect(skia.Rect(0, 690, TW, TH), P((10, 30, 30)))
    # glowing papyrus in the foreground
    c.save(); c.translate(270, 560); c.rotate(-8)
    papyrus(c, -200, -110, 400, 220, 1, 1, 4, seed=7, glow_a=0.7)
    c.restore()
    # crossed-out saucer, top right
    ufo(c, 1130, 110, 190, 0.3, 1, 0.6)
    for col, w_ in (('black', 40), ((235, 40, 40), 28)):
        line(c, 1030, 26, 1230, 204, col, 1, w_); line(c, 1230, 26, 1030, 204, col, 1, w_)
    # text
    f = font('black', 150, 400)
    for k, (s, col) in enumerate((('NOT', 'white'), ('ALIENS', 'amber'))):
        y = 175 + k * 150
        c.drawString(s, 46 + 8, y + 10, f, P('black', 0.7, blur=8))
        st = P('black', 1, stroke=14); c.drawString(s, 46, y, f, st)
        c.drawString(s, 46, y, f, P(col))
    # small question cue
    text(c, '4,500-year-old logbook', 300, 690 - 30, 34, 'sans', 800, 'cream', alpha=0.0)
VIS = {i: globals()[f'b{i}'] for i in range(84) if f'b{i}' in globals()}  # @@VIS
