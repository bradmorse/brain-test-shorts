"""Video 3: Why Roman Buildings Are Still Standing (And Ours Crack) (The Eureka Archive)."""
from lf import *
import numpy as np

DEFAULT_STYLE = 'teal'
MOOD = 'wonder'
STYLE = {0: 'night', 2: 'night', 4: 'night', 9: 'dark', 13: 'dark', 17: 'dark', 18: 'dark', 32: 'dark', 33: 'dark',
         34: 'dark', 46: 'dark', 53: 'dark', 59: 'night', 64: 'night'}

# =====================================================================================
# timing / camera helpers (from v01)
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
    rrect(c, -w / 2 - 30, -size * 0.7, w + 60, size * 1.4, 14, 'ink', al * 0.55)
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
        c.drawRect(skia.Rect(-400, -400, W + 400, H + 400), P(color, a * k))


def rng(seed):
    return np.random.default_rng(seed)


def bezier(c, pts, color, a, w):
    pa = skia.Path(); pa.moveTo(*pts[0])
    if len(pts) == 3:
        pa.quadTo(*pts[1], *pts[2])
    else:
        pa.cubicTo(*pts[1], *pts[2], *pts[3])
    c.drawPath(pa, P(color, a, stroke=w))


def lerp_col(c1, c2, p):
    c1 = PAL[c1] if isinstance(c1, str) else c1
    c2 = PAL[c2] if isinstance(c2, str) else c2
    return tuple(int(lerp(a, b, clamp(p))) for a, b in zip(c1[:3], c2[:3]))


def cue(ctx, dur, phrase, off=0.0):
    """Estimated time (s) at which `phrase` is spoken within the beat."""
    say = ctx['beat']['say']
    k = say.find(phrase)
    if k < 0:
        return 0.0
    lead = 0.25 if ctx['i'] == 0 else 0.0
    vl = dur - 0.32 - lead
    return lead + vl * k / max(1, len(say)) + off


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


def lin(p):
    return clamp(p)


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
        elif side == 'below':
            tag(c, label, x, y + 40 + size, size, 'cream', 'ink', a * clamp(pr))
        else:
            tag(c, label, x, y - 40, size, 'cream', 'ink', a * clamp(pr))


# =====================================================================================
# colours
# =====================================================================================
ROMAN = (196, 178, 146)      # warm Roman concrete
ROMAND = (150, 132, 104)
MODERN = (152, 158, 162)     # cool modern concrete
MODERND = (110, 116, 122)
RUST = (205, 96, 38)
RUSTD = (150, 62, 30)
STEEL = (96, 108, 120)
SEA = (26, 104, 132)
SEAD = (12, 62, 84)
SEAL = (70, 160, 190)
WATERC = (90, 180, 230)
ASHC = (86, 82, 84)
LIMEW = (246, 242, 230)
TUFA = (190, 150, 100)
BRICK = (164, 88, 62)
PUMICE = (226, 218, 196)
WOOD = (150, 98, 56)
WOODD = (104, 66, 38)
INK = (28, 30, 30)
CRYST = (180, 240, 255)
GREENOK = (126, 201, 140)


# =====================================================================================
# generic scenery
# =====================================================================================
def sky(c, top=(20, 60, 78), bot=(240, 170, 90), horizon=760, a=1.0):
    p = skia.Paint()
    p.setShader(skia.GradientShader.MakeLinear([(0, 0), (0, horizon)], [C(top, a), C(bot, a)]))
    c.drawRect(skia.Rect(-600, -600, W + 600, horizon + 2), p)


def stars(c, t, a=1.0, n=90, ymax=700, seed=5):
    r = rng(seed).random((n, 3))
    for i, (x, y, s) in enumerate(r):
        tw_ = 0.5 + 0.5 * math.sin(t * (1 + s * 2) + i)
        circle(c, x * W, y * ymax, 1 + 2 * s, 'cream', a * (0.25 + 0.6 * tw_ * s))


def sun(c, x, y, r=70, a=1.0, color='amber'):
    glow(c, x, y, r * 5, color, 0.35 * a)
    glow(c, x, y, r * 2.2, color, 0.5 * a)
    circle(c, x, y, r, (255, 214, 120), a)


def ground(c, y, color=(150, 110, 70), a=1.0, amp=14, x0=-800, x1=W + 800):
    pts = [(x, y + math.sin(x * 0.004 + 1.3) * amp + math.sin(x * 0.011) * amp * 0.4) for x in range(int(x0), int(x1) + 40, 40)]
    poly(c, pts + [(x1, H + 900), (x0, H + 900)], color, a)


def sea(c, y, t, a=1.0, top=SEA, bot=SEAD, amp=10, x0=-800, x1=W + 800, hl='amber', hla=0.35, depth=900):
    pts = [(x, y + math.sin(x * 0.008 + t * 1.4) * amp + math.sin(x * 0.021 - t * 2.1) * amp * 0.4) for x in range(int(x0), int(x1) + 30, 30)]
    p = skia.Paint(AntiAlias=True)
    p.setShader(skia.GradientShader.MakeLinear([(0, y), (0, y + depth)], [C(top, a), C(bot, a)]))
    c.drawPath(path(pts + [(x1, y + depth + 400), (x0, y + depth + 400)]), p)
    c.drawPath(path(pts, close=False), P(hl, a * hla * 1.4, stroke=3))
    for k in range(4):
        wl = [(x, y + 30 + k * 46 + math.sin(x * 0.015 + t * 1.8 + k * 1.7) * 5) for x in range(int(x0), int(x1) + 40, 40)]
        pe = P(hl if k < 2 else 'white', a * hla * (0.7 - k * 0.12), stroke=2)
        pe.setPathEffect(skia.DashPathEffect.Make([60 + k * 20, 90], (t * 40 * (1 + k * 0.3)) % 150))
        c.drawPath(path(wl, close=False), pe)


def seabed(c, y, a=1.0, color=(40, 58, 54)):
    pts = [(x, y + math.sin(x * 0.006) * 12 + math.sin(x * 0.019) * 6) for x in range(-600, W + 640, 40)]
    poly(c, pts + [(W + 600, H + 600), (-600, H + 600)], color, a)


def bubbles(c, t, x, y, a=1.0, n=6, spread=60, rise=300, seed=1, r0=4):
    r = rng(seed).random((n, 3))
    for k, (u, v, s) in enumerate(r):
        ph = (t * (0.3 + 0.3 * s) + v) % 1
        circle(c, x + (u - 0.5) * spread + math.sin(t * 3 + k) * 6, y - ph * rise, r0 + s * 5, 'white', a * 0.5 * (1 - ph), stroke=2)


def fish(c, x, y, s=1.0, a=1.0, color=(240, 180, 90), dir=1, t=0):
    c.save(); c.translate(x, y); c.scale(dir * s, s)
    wag = math.sin(t * 8) * 6
    c.drawOval(skia.Rect(-30, -13, 30, 13), P(color, a))
    poly(c, [(-26, 0), (-48, -14 + wag), (-48, 14 + wag)], color, a)
    circle(c, 16, -3, 3, INK, a)
    c.restore()


def splash(c, x, y, t, period=2.4, a=1.0, size=1.0, seed=3, color='cream', phase=0.0):
    """Periodic wave spray at (x, y). Returns impact factor 0..1 (1 at impact)."""
    ph = ((t + phase) / period) % 1
    r = rng(seed).random((26, 3))
    if ph < 0.45:
        q = ph / 0.45
        for k, (u, v, s) in enumerate(r):
            ang = -math.pi / 2 + (u - 0.5) * 2.0
            sp = (220 + 360 * v) * size
            px = x + math.cos(ang) * sp * q - 60 * size * q
            py = y + math.sin(ang) * sp * q + 520 * size * q * q
            circle(c, px, py, (5 + 9 * s) * size * (1 - q * 0.5), color, a * (1 - q) * 0.9)
        glow(c, x, y, 160 * size, 'white', 0.35 * a * (1 - q))
    return max(0.0, 1 - ph / 0.15) if ph < 0.15 else 0.0


# =====================================================================================
# cracks & textures
# =====================================================================================
def jag(seed, p0, p1, n=8, amp=0.18):
    """Jagged polyline from p0 to p1."""
    r = rng(seed); L = math.dist(p0, p1)
    nx, ny = -(p1[1] - p0[1]) / max(L, 1), (p1[0] - p0[0]) / max(L, 1)
    pts = [p0]
    for k in range(1, n):
        f = k / n; o = (r.random() - 0.5) * 2 * amp * L / n * 2.2
        pts.append((lerp(p0[0], p1[0], f) + nx * o, lerp(p0[1], p1[1], f) + ny * o))
    pts.append(p1)
    return pts


def crack(c, seed, p0, p1, p=1.0, color=(30, 30, 32), w=5, a=1.0, branches=2, n=9, amp=0.2, glowc=None):
    """Branching crack drawn progressively from p0 toward p1."""
    if p <= 0:
        return
    pts = jag(seed, p0, p1, n, amp)
    if glowc:
        polyline(c, pts, glowc, a * 0.35, w * 3.2, p)
    polyline(c, pts, color, a, w, p)
    r = rng(seed + 99)
    for b in range(branches):
        k = 2 + int(r.random() * (len(pts) - 4))
        f0 = k / (len(pts) - 1)
        if p < f0:
            continue
        bp = clamp((p - f0) / max(0.01, 1 - f0))
        q0 = pts[k]
        ang = math.atan2(p1[1] - p0[1], p1[0] - p0[0]) + (0.7 + 0.5 * r.random()) * (1 if b % 2 else -1)
        L = math.dist(p0, p1) * (0.25 + 0.2 * r.random())
        q1 = (q0[0] + math.cos(ang) * L, q0[1] + math.sin(ang) * L)
        polyline(c, jag(seed + 7 * b + 1, q0, q1, 5, amp), color, a, w * 0.6, bp)


def rubble(c, x, y, w, h, seed, n=40, cols=((120, 110, 96), (90, 84, 76), (150, 136, 112)), a=1.0, smin=10, smax=34):
    """Irregular aggregate chunks scattered inside a rect."""
    r = rng(seed)
    for k in range(n):
        cx_, cy_ = x + r.random() * w, y + r.random() * h
        s = smin + r.random() * (smax - smin)
        m = 5 + int(r.random() * 3)
        pts = []
        for j in range(m):
            ang = j * 2 * math.pi / m + r.random() * 0.5
            rr = s * (0.6 + 0.4 * r.random())
            pts.append((cx_ + math.cos(ang) * rr, cy_ + math.sin(ang) * rr * 0.8))
        poly(c, pts, cols[k % len(cols)], a)


def speckle(c, x, y, w, h, seed, n=120, col=(0, 0, 0), a=0.2, rmax=3):
    r = rng(seed).random((n, 3))
    for (u, v, s) in r:
        circle(c, x + u * w, y + v * h, 0.8 + s * rmax, col, a)


# =====================================================================================
# Roman / modern concrete props
# =====================================================================================
def roman_block(c, x, by, w, h, a=1.0, glowa=0.0, seed=11, col=(70, 96, 100), t=0, clasts=0.0):
    """Big Roman marine concrete block with its base at by (x = left)."""
    if glowa > 0:
        glow(c, x + w / 2, by - h / 2, max(w, h) * 0.95, 'amber', glowa * a * 0.5)
    rrect(c, x, by - h, w, h, 18, col, a)
    c.save(); c.clipRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, by - h, w, h), 18, 18), doAntiAlias=True)
    rubble(c, x, by - h, w, h, seed, int(w * h / 5200), (shade(col, 0.78), shade(col, 1.22), shade(col, 0.9)), a, 10, 30)
    c.drawRect(skia.Rect(x, by - h, x + w, by - h + 22), P(shade(col, 1.3), a * 0.6))
    if clasts > 0:
        r = rng(seed + 5)
        for k in range(14):
            px, py = x + 30 + r.random() * (w - 60), by - h + 40 + r.random() * (h - 60)
            circle(c, px, py, 5 + r.random() * 5, LIMEW, a * clasts)
    c.restore()
    rrect(c, x, by - h, w, h, 18, None, a * 0.6, stroke=(shade(col, 0.6), 4))


def modern_pier(c, x, by, w, h, a=1.0, decay=0.0, seed=21, t=0):
    """Modern grey concrete pier; decay 0..1 adds cracks, rust streaks and falling chunks."""
    c.save()
    if decay > 0.55:
        q = clamp((decay - 0.55) / 0.3)
        cut = path([(x + w + 4, by - h - 4), (x + w - w * 0.22 * q - 4, by - h - 4), (x + w - w * 0.16 * q, by - h + h * 0.14 * q), (x + w + 4, by - h + h * 0.2 * q)])
        c.clipPath(cut, skia.ClipOp.kDifference, True)
    rrect(c, x, by - h, w, h, 6, MODERN, a)
    c.save(); c.clipRect(skia.Rect(x, by - h, x + w, by))
    speckle(c, x, by - h, w, h, seed, int(w * h / 900), (80, 86, 90), a * 0.35, 3)
    for k in range(1, 4):
        c.drawLine(x, by - h + k * h / 4, x + w, by - h + k * h / 4, P(MODERND, a * 0.35, stroke=2))
    # rust streaks bleeding from rebar lines
    if decay > 0.25:
        rp = clamp((decay - 0.25) / 0.6)
        for k in range(5):
            sx = x + w * (0.14 + 0.18 * k)
            sy = by - h * (0.35 + 0.1 * (k % 3))
            pa = skia.Path(); pa.moveTo(sx - 6, sy); pa.lineTo(sx + 6, sy)
            pa.lineTo(sx + 10, sy + h * 0.45 * rp); pa.lineTo(sx - 4, sy + h * 0.5 * rp); pa.close()
            c.drawPath(pa, P(RUST, a * 0.75 * rp, blur=3))
            circle(c, sx, sy, 10 * rp, RUSTD, a * rp)
    c.restore()
    if decay > 0:
        crack(c, seed, (x + w * 0.3, by - h), (x + w * 0.55, by - h * 0.2), clamp(decay * 1.6), (40, 40, 44), 5, a, 3)
        crack(c, seed + 3, (x + w, by - h * 0.7), (x + w * 0.5, by - h * 0.5), clamp(decay * 1.6 - 0.3), (40, 40, 44), 4, a, 2)
        crack(c, seed + 5, (x, by - h * 0.45), (x + w * 0.45, by - h * 0.65), clamp(decay * 1.6 - 0.5), (40, 40, 44), 4, a, 2)
    c.restore()
    # missing corner chunk + falling pieces
    if decay > 0.55:
        q = clamp((decay - 0.55) / 0.3)
        r = rng(seed + 9)
        for k in range(5):
            ph = ((t * 0.7 + k * 0.21) % 1)
            px = x + w * (0.8 + 0.15 * r.random()) + ph * 40
            py = by - h * 0.85 + ph * ph * 520
            block(c, px, py, 22 + 10 * r.random(), 16, MODERN, a * q * (1 - ph), 0.3)


def rebar_rod(c, x0, x1, y, d=22, a=1.0, col=STEEL, glowc=None, ga=0.0, rust=0.0):
    if glowc and ga > 0:
        c.drawLine(x0, y, x1, y, P(glowc, a * ga * 0.5, stroke=d * 2.6, blur=6))
    rc = lerp_col(col, RUST, rust)
    rrect(c, x0, y - d / 2, x1 - x0, d, d / 2, rc, a)
    k = x0 + 10
    while k < x1 - 8:
        c.drawLine(k, y - d / 2 + 2, k + d * 0.4, y + d / 2 - 2, P(shade(rc, 0.7), a, stroke=3))
        k += d * 0.9
    c.drawLine(x0 + 6, y - d * 0.2, x1 - 6, y - d * 0.2, P(shade(rc, 1.35), a * 0.6, stroke=3))


def concrete_slab(c, x, y, w, h, a=1.0, seed=31, col=MODERN, r=10):
    rrect(c, x, y, w, h, r, col, a, shadow=True)
    c.save(); c.clipRect(skia.Rect(x, y, x + w, y + h))
    speckle(c, x, y, w, h, seed, int(w * h / 700), shade(col, 0.6), a * 0.4, 3.5)
    speckle(c, x, y, w, h, seed + 1, int(w * h / 1400), shade(col, 1.25), a * 0.5, 3)
    c.restore()


def truck(c, x, y, s=1.0, a=1.0, t=0, col=(200, 204, 206)):
    """Concrete mixer truck, wheels on y, facing right."""
    c.save(); c.translate(x, y); c.scale(s, s)
    rrect(c, -150, -46, 300, 22, 4, (70, 76, 82), a)
    rrect(c, 80, -120, 80, 80, 12, col, a)
    poly(c, [(96, -112), (148, -112), (148, -76), (96, -76)], (150, 200, 220), a * 0.9)
    c.save(); c.translate(-20, -96); c.rotate(-12)
    c.drawOval(skia.Rect(-110, -48, 100, 48), P(shade(col, 0.9), a))
    for k in range(4):
        xx = -100 + ((t * 60 + k * 50) % 200)
        c.drawLine(xx, -44, xx + 30, 44, P(shade(col, 0.7), a, stroke=6))
    c.restore()
    for wx in (-110, -60, 110):
        circle(c, wx, -18, 22, (34, 36, 40), a); circle(c, wx, -18, 9, (150, 150, 150), a)
    c.restore()


def volcano(c, x, by, w=420, h=260, a=1.0, t=0, smoke=1.0, col=(92, 70, 64), glowa=0.0, erupt=0.0, snow=False):
    if glowa > 0:
        glow(c, x, by - h, w * 0.7, 'amber', glowa * a * 0.6)
    pts = [(x - w / 2, by), (x - w * 0.12, by - h), (x - w * 0.05, by - h * 0.96), (x + w * 0.05, by - h * 0.97), (x + w * 0.12, by - h), (x + w / 2, by)]
    poly(c, pts, col, a)
    poly(c, [(x, by), (x + w * 0.05, by - h * 0.97), (x + w * 0.12, by - h), (x + w / 2, by)], shade(col, 0.8), a)
    if glowa > 0 or erupt > 0:
        poly(c, [(x - w * 0.1, by - h * 0.99), (x + w * 0.1, by - h * 0.99), (x + w * 0.06, by - h * 0.9), (x - w * 0.06, by - h * 0.9)], 'amber', a * max(glowa, erupt))
    for k in range(7):
        ph = (t * 0.25 + k / 7) % 1
        rr = w * (0.05 + 0.12 * ph) * (1 + erupt * 2)
        px = x + math.sin(k * 2.1 + t * 0.4) * w * 0.05 + ph * w * 0.25 * (1 - erupt)
        py = by - h - ph * h * (1.1 + erupt * 2.2)
        circle(c, px, py, rr, (200, 196, 190) if erupt < 0.5 else (90, 86, 88), a * smoke * (1 - ph) * 0.65)


def wave_icon(c, x, y, s=1.0, a=1.0, t=0, col=SEAL):
    """Curling wave."""
    c.save(); c.translate(x, y); c.scale(s, s)
    pa = skia.Path(); pa.moveTo(-160, 60)
    pa.cubicTo(-120, -40, -40, -130, 60, -110)
    pa.cubicTo(140, -95, 150, -20, 90, -10)
    pa.cubicTo(50, -5, 40, -50, 70, -60)
    pa.cubicTo(20, -70, -30, -10, -20, 60); pa.close()
    c.drawPath(pa, P(col, a))
    c.drawPath(pa, P('white', a * 0.5, stroke=5))
    for k in range(3):
        yy = 70 + k * 22
        pts = [(-170 + i * 20, yy + math.sin(i * 0.9 + t * 3 + k) * 6) for i in range(18)]
        polyline(c, pts, col, a * (0.9 - k * 0.2), 9)
    c.restore()


def chunk_icon(c, x, y, s=1.0, a=1.0, t=0, specks=1.0, glowk=1.0, seed=41):
    """Chunk of Roman concrete with glowing white lime clasts."""
    c.save(); c.translate(x, y); c.scale(s, s)
    pts = [(-150, -60), (-90, -120), (20, -110), (120, -130), (160, -40), (140, 70), (40, 120), (-80, 110), (-160, 40)]
    poly(c, [(px + 10, py + 16) for px, py in pts], 'black', a * 0.3)
    poly(c, pts, ROMAN, a)
    c.save(); c.clipPath(path(pts), doAntiAlias=True)
    rubble(c, -160, -130, 320, 250, seed, 22, (ROMAND, (170, 152, 120), (120, 104, 84)), a, 8, 22)
    speckle(c, -160, -130, 320, 250, seed, 80, (90, 80, 70), a * 0.5, 2.5)
    c.restore()
    c.drawPath(path(pts), P(shade(ROMAN, 0.6), a, stroke=4))
    for k, (px, py, r_) in enumerate([(-70, -40, 13), (40, -60, 10), (80, 30, 15), (-30, 50, 11), (-110, 20, 8), (110, -80, 8)]):
        pu = 0.7 + 0.3 * math.sin(t * 4 + k)
        if glowk > 0:
            glow(c, px, py, r_ * 3.2, 'cream', a * specks * 0.6 * glowk * pu)
        circle(c, px, py, r_, LIMEW, a * specks)
    c.restore()


def magnify_ring(c, x, y, r, a=1.0, handle=True):
    circle(c, x, y, r, 'cream', a, stroke=r * 0.09)
    if handle:
        c.drawLine(x + r * 0.74, y + r * 0.74, x + r * 1.45, y + r * 1.45, P('cream', a, stroke=r * 0.18))


def roman_skyline(c, x, by, s=1.0, a=1.0, col=(20, 40, 44)):
    """Silhouette: temple, arches, Colosseum, Pantheon dome, columns."""
    c.save(); c.translate(x, by); c.scale(s, s)
    # Colosseum
    rrect(c, -520, -230, 360, 230, 10, col, a)
    for r_ in range(3):
        for k in range(7):
            cx_ = -500 + k * 50 + 25
            pa = skia.Path(); pa.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(cx_ - 14, -215 + r_ * 72, 28, 52), 14, 14))
            c.drawPath(pa, P(shade(col, 1.9), a * 0.45))
    # Pantheon
    rrect(c, -120, -150, 260, 150, 4, col, a)
    pa = skia.Path(); pa.addArc(skia.Rect(-110, -260, 130, -40), 180, 180); pa.close(); c.drawPath(pa, P(col, a))
    poly(c, [(-170, -110), (-40, -170), (-40, -110)], col, a)
    for k in range(4):
        rrect(c, -165 + k * 34, -110, 16, 110, 2, col, a)
    # temple
    poly(c, [(170, -200), (330, -260), (490, -200)], col, a)
    rrect(c, 170, -200, 320, 24, 2, col, a)
    for k in range(6):
        rrect(c, 182 + k * 56, -176, 24, 176, 3, col, a)
    # aqueduct arches
    for k in range(4):
        cx_ = 560 + k * 90
        rrect(c, cx_ - 45, -190, 90, 190, 0, col, a)
        pa = skia.Path(); pa.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(cx_ - 30, -150, 60, 150), 30, 30)); c.drawPath(pa, P(shade(col, 1.9), a * 0.6))
    # column
    rrect(c, -640, -300, 40, 300, 4, col, a); rrect(c, -652, -312, 64, 18, 3, col, a)
    c.restore()


def modern_skyline(c, x, by, s=1.0, a=1.0, col=(26, 50, 60), t=0, lit=0.6):
    c.save(); c.translate(x, by); c.scale(s, s)
    bl = [(-520, 110, 330), (-400, 90, 470), (-300, 120, 260), (-170, 80, 560), (-80, 130, 380), (60, 100, 640), (170, 90, 300), (270, 120, 450), (400, 100, 360), (510, 80, 250)]
    for k, (bx, bw, bh) in enumerate(bl):
        rrect(c, bx, -bh, bw, bh, 3, col, a)
        for fl in range(int(bh / 40)):
            for wx in range(int(bw / 30)):
                on = ((fl * 7 + wx * 3 + k) % 5) == 0
                if on:
                    c.drawRect(skia.Rect(bx + 8 + wx * 30, -bh + 14 + fl * 40, bx + 22 + wx * 30, -bh + 30 + fl * 40), P('amber', a * lit))
    c.drawLine(110, -640, 110, -720, P(col, a, stroke=6))
    c.restore()


def crane_icon(c, x, by, h=300, a=1.0, col=(26, 50, 60)):
    c.drawLine(x, by, x, by - h, P(col, a, stroke=10))
    c.drawLine(x - 60, by - h, x + 220, by - h, P(col, a, stroke=10))
    c.drawLine(x + 180, by - h, x + 180, by - h + 100, P(col, a, stroke=3))


def scroll_sheet(c, x, y, w, h, a=1.0, unroll=1.0, tint=(232, 212, 166)):
    """Parchment scroll unrolling to the right. Returns inner clip rect."""
    ww = max(40, w * clamp(unroll))
    rrect(c, x + 12, y + 18, ww, h, 8, 'black', a * 0.3)
    rrect(c, x, y, ww, h, 8, tint, a)
    for k in range(int(h / 26)):
        c.drawLine(x + 8, y + 13 + k * 26, x + ww - 8, y + 13 + k * 26, P(shade(tint, 0.95), a * 0.6, stroke=2))
    rrect(c, x - 22, y - 14, 40, h + 28, 18, shade(tint, 0.78), a)
    rrect(c, x + ww - 18, y - 14, 40, h + 28, 18, shade(tint, 0.78), a)
    return skia.Rect(x, y, x + ww, y + h)


def quill(c, x, y, s=1.0, a=1.0, t=0, writing=True):
    wob = math.sin(t * 14) * 4 if writing else 0
    c.save(); c.translate(x + wob, y); c.rotate(-35); c.scale(s, s)
    pa = skia.Path(); pa.moveTo(0, 0); pa.cubicTo(-30, -80, -20, -200, 10, -260); pa.cubicTo(30, -190, 30, -80, 0, 0); pa.close()
    c.drawPath(pa, P((240, 236, 220), a))
    c.drawLine(0, 0, 8, -240, P((170, 160, 140), a, stroke=3))
    c.restore()


def thermometer(c, x, y, h=300, frac=0.5, a=1.0, col='red', label=None):
    rrect(c, x - 22, y - h, 44, h, 22, (236, 236, 226), a)
    circle(c, x, y + 10, 38, (236, 236, 226), a)
    circle(c, x, y + 10, 28, col, a)
    rrect(c, x - 11, y - (h - 22) * clamp(frac), 22, (h - 22) * clamp(frac) + 10, 11, col, a)
    for k in range(6):
        c.drawLine(x + 22, y - 30 - k * (h - 50) / 5, x + 36, y - 30 - k * (h - 50) / 5, P('cream', a * 0.7, stroke=3))
    if label:
        tag(c, label, x, y + 110, 48, 'cream', 'ink', a)


def flask(c, x, y, s=1.0, a=1.0, liq=(120, 200, 160)):
    c.save(); c.translate(x, y); c.scale(s, s)
    pts = [(-22, -120), (22, -120), (22, -50), (80, 60), (-80, 60), (-22, -50)]
    poly(c, pts, (220, 240, 245), a * 0.25)
    poly(c, [(-50, 5), (50, 5), (80, 60), (-80, 60)], liq, a * 0.9)
    c.drawPath(path(pts), P('cream', a, stroke=5))
    c.restore()


def scientist(c, x, y, h=420, a=1.0, col=(18, 34, 38), coat=(220, 226, 224), hold=None, t=0):
    """Faceless figure in a lab coat. (x,y) = feet. hold='core' holds a rock core."""
    hw = h * 0.15
    rrect(c, x - hw * 0.55, y - h * 0.42, hw * 0.45, h * 0.42, 8, col, a)
    rrect(c, x + hw * 0.1, y - h * 0.42, hw * 0.45, h * 0.42, 8, col, a)
    pa = skia.Path(); pa.moveTo(x - hw, y - h * 0.32); pa.lineTo(x - hw * 0.85, y - h * 0.78)
    pa.quadTo(x, y - h * 0.84, x + hw * 0.85, y - h * 0.78); pa.lineTo(x + hw, y - h * 0.32); pa.close()
    c.drawPath(pa, P(coat, a))
    c.drawLine(x, y - h * 0.78, x, y - h * 0.34, P(shade(coat, 0.8), a, stroke=3))
    circle(c, x, y - h * 0.88, h * 0.085, col, a)
    if hold == 'core':
        hx, hy = x + hw * 1.3, y - h * 0.6
        c.drawLine(x + hw * 0.7, y - h * 0.72, hx, hy, P(coat, a, stroke=h * 0.06))
        c.save(); c.translate(hx + 10, hy - 30); c.rotate(-20)
        rrect(c, -18, -70, 36, 140, 10, ROMAN, a)
        speckle(c, -16, -66, 32, 132, 4, 20, (90, 80, 70), a * 0.6)
        c.drawOval(skia.Rect(-18, -78, 18, -62), P(shade(ROMAN, 1.15), a))
        c.restore()
        c.drawLine(x - hw * 0.7, y - h * 0.72, x - hw * 1.0, y - h * 0.4, P(coat, a, stroke=h * 0.06))
    else:
        c.drawLine(x + hw * 0.7, y - h * 0.72, x + hw * 1.0, y - h * 0.4, P(coat, a, stroke=h * 0.06))
        c.drawLine(x - hw * 0.7, y - h * 0.72, x - hw * 1.0, y - h * 0.4, P(coat, a, stroke=h * 0.06))


def microscope(c, x, y, s=1.0, a=1.0, col=(200, 206, 210)):
    c.save(); c.translate(x, y); c.scale(s, s)
    rrect(c, -90, -20, 180, 30, 8, col, a)
    pa = skia.Path(); pa.moveTo(40, -20); pa.quadTo(80, -120, 30, -200); c.drawPath(pa, P(col, a, stroke=26))
    rrect(c, -70, -110, 120, 14, 4, col, a)
    c.save(); c.translate(0, -190); c.rotate(-25)
    rrect(c, -22, -110, 44, 160, 10, col, a); rrect(c, -14, -140, 28, 40, 6, shade(col, 0.8), a)
    c.restore()
    c.restore()


def roman_worker(c, x, y, h=300, a=1.0, col=(30, 42, 44), t=0, stir=False, walk=None):
    """Faceless worker in a tunic; stir=True moves arms in a stirring loop."""
    hw = h * 0.15
    sw = math.sin(walk * 5) * 0.35 if walk is not None else 0
    pw = P(col, a, stroke=h * 0.075)
    hip = (x, y - h * 0.42)
    c.drawLine(*hip, x + math.sin(sw) * h * 0.42, y, pw); c.drawLine(*hip, x - math.sin(sw) * h * 0.42, y, pw)
    poly(c, [(x - hw, y - h * 0.3), (x - hw * 0.7, y - h * 0.78), (x + hw * 0.7, y - h * 0.78), (x + hw, y - h * 0.3)], col, a)
    circle(c, x, y - h * 0.88, h * 0.085, col, a)
    if stir:
        ang = t * 2.2
        hx, hy = x + h * 0.32 + math.cos(ang) * h * 0.08, y - h * 0.5 + math.sin(ang) * h * 0.03
        c.drawLine(x + hw * 0.5, y - h * 0.72, hx, hy, pw)
        c.drawLine(x - hw * 0.4, y - h * 0.72, hx - h * 0.05, hy + h * 0.04, pw)
        c.drawLine(hx, hy - h * 0.1, hx + h * 0.12, hy + h * 0.35, P(WOOD, a, stroke=h * 0.03))
        return (hx + h * 0.12, hy + h * 0.35)
    c.drawLine(x + hw * 0.6, y - h * 0.72, x + hw * 0.9 + math.sin(-sw) * h * 0.2, y - h * 0.4, pw)
    c.drawLine(x - hw * 0.6, y - h * 0.72, x - hw * 0.9 - math.sin(-sw) * h * 0.2, y - h * 0.4, pw)
    return None


def heap(c, x, by, w, h, a=1.0, seed=51, col=(120, 110, 104), quick=0.0, n=160):
    """Pile of dry material; quick = share of white quicklime granules."""
    pa = skia.Path(); pa.moveTo(x - w / 2, by); pa.cubicTo(x - w * 0.3, by - h * 0.9, x - w * 0.1, by - h * 1.05, x, by - h)
    pa.cubicTo(x + w * 0.12, by - h * 1.05, x + w * 0.32, by - h * 0.85, x + w / 2, by); pa.close()
    c.drawPath(pa, P(col, a))
    c.save(); c.clipPath(pa, doAntiAlias=True)
    r = rng(seed).random((n, 3))
    for (u, v, s) in r:
        px, py = x - w / 2 + u * w, by - v * h
        if s < quick:
            circle(c, px, py, 3 + 3 * s, LIMEW, a)
        else:
            circle(c, px, py, 2 + 3 * s, shade(col, 0.6 + 0.8 * s), a * 0.8)
    c.restore()


# =====================================================================================
# The Pantheon
# =====================================================================================
PHI_O = math.acos(0.209)           # oculus edge angle (oculus ~9 m of 43 m)


def _th(f, R):
    """Dome shell thickness at fraction f (0 springing .. 1 oculus): ~7 m -> ~0.6 m."""
    return R * lerp(0.30, 0.03, f ** 0.75)


def shell_pts(cx, cyc, R, f0, f1, side, n=14):
    """Polygon of the dome shell between angle fractions f0..f1 (of PHI_O) on side (-1 left, +1 right)."""
    outer, inner = [], []
    for k in range(n + 1):
        f = lerp(f0, f1, k / n); ph = f * PHI_O
        ro = R + _th(f, R)
        outer.append((cx + side * ro * math.cos(ph), cyc - ro * math.sin(ph)))
        inner.append((cx + side * R * math.cos(ph), cyc - R * math.sin(ph)))
    return outer + inner[::-1]


BAND_COLS = [(150, 92, 70), (196, 158, 106), (232, 224, 204)]


def pantheon_section(c, cx, by, R, a=1.0, col=ROMAN, bands=0.0, coffers=1.0, coffer_lit=-1.0, sunbeam=0.0, beam_ang=0.25,
                     t=0, portico=True, ghost=0.0, interior=(14, 40, 44), floor=True, steps=True, pumice_dots=True, outline=True):
    """Cross-section of the Pantheon (interior radius R, floor at by).
    bands: 0..3 progressive fill of heavy/tufa/pumice aggregate bands. coffer_lit: rows lit (float).
    ghost: 0..1 fades the solid to an outline."""
    cyc = by - R
    wt = R * 0.28
    sa = a * (1 - ghost)
    # interior
    if interior and sa > 0:
        pa = skia.Path(); pa.addRect(skia.Rect(cx - R, cyc, cx + R, by))
        pa.addArc(skia.Rect(cx - R, cyc - R, cx + R, cyc + R), 180, 180)
        c.drawRect(skia.Rect(cx - R, cyc, cx + R, by), P(interior, sa * 0.9))
        c.drawPath(skia.Path().addCircle(cx, cyc, R), P(interior, 0))
        pa2 = skia.Path(); pa2.moveTo(cx - R, cyc); pa2.arcTo(skia.Rect(cx - R, cyc - R, cx + R, cyc + R), 180, 180, False); pa2.close()
        c.drawPath(pa2, P(interior, sa * 0.9))
    # portico (left, in front)
    if portico and sa > 0:
        px1 = cx - R - wt; px0 = px1 - R * 0.95; ph = R * 0.92
        pc = shade(col, 0.92)
        rrect(c, px0 - 10, by - ph - R * 0.09, px1 - px0 + 40, R * 0.09, 2, pc, sa)
        poly(c, [(px0 - 20, by - ph - R * 0.09), (px1 + 30, by - ph - R * 0.09), (px1 + 30, by - ph - R * 0.38)], pc, sa)
        for k in range(4):
            xx = lerp(px0 + 10, px1 - 10, k / 3)
            rrect(c, xx - R * 0.04, by - ph, R * 0.08, ph, 3, pc, sa)
            rrect(c, xx - R * 0.06, by - ph, R * 0.12, R * 0.03, 2, shade(pc, 1.1), sa)
        rrect(c, px0 - 20, by - 10, px1 - px0 + 60, 14, 2, shade(pc, 0.9), sa)
    # drum walls
    for side in (-1, 1):
        x0 = cx - R - wt if side < 0 else cx + R
        c.drawRect(skia.Rect(x0, cyc - R * 0.1, x0 + wt, by), P(col, sa))
        if steps:
            for k in range(3):
                yy = cyc - R * 0.1 - k * R * 0.06
                sx0 = cx - R - wt + k * R * 0.045 if side < 0 else cx + R
                sx1 = cx - R if side < 0 else cx + R + wt - k * R * 0.045
                c.drawRect(skia.Rect(sx0, yy - R * 0.06, sx1, yy), P(shade(col, 1.04 - 0.03 * k), sa))
        # niche
        nx = cx - R - wt * 0.55 if side < 0 else cx + R + wt * 0.15
        rrect(c, nx, by - R * 0.55, wt * 0.4, R * 0.45, wt * 0.2, shade(col, 0.75), sa * 0.6)
    # dome shell
    for side in (-1, 1):
        c.drawPath(path(shell_pts(cx, cyc, R, 0, 1, side)), P(col, sa))
        if bands > 0:
            edges = [0, 0.36, 0.68, 1.0]
            for k in range(3):
                bp = clamp(bands - k)
                if bp <= 0:
                    break
                f0, f1 = edges[k], lerp(edges[k], edges[k + 1], bp)
                pts = shell_pts(cx, cyc, R, f0, f1, side, 8)
                c.drawPath(path(pts), P(BAND_COLS[k], sa))
                c.save(); c.clipPath(path(pts), doAntiAlias=True)
                r = rng(70 + k * 7 + (side + 1))
                for j in range(int(46 * (f1 - f0) / 0.33)):
                    f = lerp(f0, f1, r.random()); ph_ = f * PHI_O; rr = R + _th(f, R) * r.random()
                    px, py = cx + side * rr * math.cos(ph_), cyc - rr * math.sin(ph_)
                    if k == 0:
                        block(c, px - 9, py - 6, 18, 12, shade(BRICK, 0.8 + 0.4 * r.random()), sa, 0.2)
                    elif k == 1:
                        circle(c, px, py, R * 0.018 * (0.6 + r.random()), shade(TUFA, 0.75 + 0.3 * r.random()), sa)
                    elif pumice_dots:
                        circle(c, px, py, R * 0.012 * (0.5 + r.random()), shade(PUMICE, 0.7), sa * 0.9, stroke=2)
                c.restore()
        # coffers (recessed panels on the inner surface)
        if coffers > 0:
            for row in range(5):
                f0 = 0.06 + row * 0.13; f1 = f0 + 0.085
                d = R * 0.06 * (1 - row * 0.12)
                pts = []
                for k in range(5):
                    ph_ = lerp(f0, f1, k / 4) * PHI_O
                    pts.append((cx + side * (R + d) * math.cos(ph_), cyc - (R + d) * math.sin(ph_)))
                for k in range(4, -1, -1):
                    ph_ = lerp(f0, f1, k / 4) * PHI_O
                    pts.append((cx + side * (R - 1) * math.cos(ph_), cyc - (R - 1) * math.sin(ph_)))
                lit = clamp(coffer_lit - row)
                cc = lerp_col(interior if interior else 'bg2', 'amber', lit)
                c.drawPath(path(pts), P(cc, sa * coffers))
    if floor and sa > 0:
        c.drawRect(skia.Rect(cx - R - wt - (R * 1.1 if portico else 0), by, cx + R + wt + 20, by + 14), P(shade(col, 0.8), sa))
    # sunbeam through the oculus
    if sunbeam > 0:
        ox = R * 0.209; top = cyc - R - R * 0.03
        ang = beam_ang
        L = (by - top) / math.cos(ang)
        dx = math.sin(ang) * L
        bx0, bx1 = cx - ox + dx, cx + ox + dx
        hit_y = by
        if abs(cx + dx) > R * 0.8 + 1:
            pass
        p = skia.Paint(AntiAlias=True)
        p.setShader(skia.GradientShader.MakeLinear([(cx, top), (cx + dx, by)], [C((255, 230, 160), 0.55 * sunbeam * a), C((255, 200, 90), 0.18 * sunbeam * a)]))
        c.save()
        clip = skia.Path(); clip.addRect(skia.Rect(cx - R, cyc, cx + R, by))
        c.clipPath(clip.addCircle(cx, cyc, R), doAntiAlias=True)
        c.drawPath(path([(cx - ox, top + R * 0.03), (cx + ox, top + R * 0.03), (bx1, hit_y), (bx0, hit_y)]), p)
        c.restore()
        c.drawOval(skia.Rect(bx0, hit_y - 12, bx1, hit_y + 12), P((255, 230, 160), 0.8 * sunbeam * a))
        glow(c, (bx0 + bx1) / 2, hit_y, R * 0.4, 'amber', 0.5 * sunbeam * a)
    if ghost > 0:
        g = a * ghost
        for side in (-1, 1):
            c.drawPath(path(shell_pts(cx, cyc, R, 0, 1, side)), P('cream', g * 0.6, stroke=3))
            x0 = cx - R - wt if side < 0 else cx + R
            c.drawRect(skia.Rect(x0, cyc - R * 0.1, x0 + wt, by), P('cream', g * 0.6, stroke=3))
    elif outline:
        for side in (-1, 1):
            c.drawPath(path(shell_pts(cx, cyc, R, 0, 1, side)), P(shade(col, 0.6), sa * 0.7, stroke=2.5))


def pantheon_front(c, cx, by, s=1.0, a=1.0, col=ROMAN, rim=None, t=0, silhouette=None):
    """Front elevation of the Pantheon: portico, pediment, drum and low dome. Width ~ 900*s."""
    c.save(); c.translate(cx, by); c.scale(s, s)
    cc = silhouette or col
    dk = silhouette or shade(col, 0.78)
    # drum + dome behind
    rrect(c, -470, -470, 940, 470, 4, dk, a)
    pa = skia.Path(); pa.moveTo(-470, -470); pa.cubicTo(-420, -720, 420, -720, 470, -470); pa.close()
    c.drawPath(pa, P(silhouette or shade(col, 0.9), a))
    for k in range(3):
        y = -470 - k * 26
        hw = 470 - k * 42
        rrect(c, -hw, y - 26, hw * 2, 26, 2, silhouette or shade(col, 0.95 - 0.03 * k), a)
    rrect(c, -40, -652, 80, 20, 6, silhouette or shade(col, 0.7), a)
    if rim:
        c.drawPath(pa, P(rim, a * 0.9, stroke=6))
        rim_pts = [(-430, -400), (0, -560), (430, -400)]
    # attic block
    rrect(c, -380, -520, 760, 140, 2, silhouette or shade(col, 0.85), a)
    # portico
    if silhouette:
        rrect(c, -430, -360, 860, 330, 0, shade(silhouette, 2.4), a)
        glow(c, 0, -200, 360, 'amber', 0.12 * a)
    poly(c, [(-430, -400), (0, -560), (430, -400)], cc, a)
    if not silhouette:
        poly(c, [(-360, -412), (0, -538), (360, -412)], shade(col, 0.88), a)
    rrect(c, -440, -400, 880, 50, 2, cc, a)
    if not silhouette:
        c.drawLine(-440, -372, 440, -372, P(shade(col, 0.75), a, stroke=3))
    for k in range(8):
        x = -390 + k * 111.4
        rrect(c, x - 26, -350, 52, 320, 4, cc, a)
        rrect(c, x - 36, -352, 72, 18, 3, silhouette or shade(col, 1.08), a)
        if not silhouette:
            for j in (-12, 0, 12):
                c.drawLine(x + j, -330, x + j, -40, P(shade(col, 0.82), a, stroke=2))
    rrect(c, -460, -32, 920, 32, 2, silhouette or shade(col, 0.82), a)
    if rim:
        c.drawPath(path(rim_pts, close=False), P(rim, a * 0.9, stroke=5))
    if not silhouette:
        text(c, 'M·AGRIPPA·L·F·COS·TERTIVM·FECIT', 0, -366, 22, 'serif', 400, shade(col, 0.45), alpha=a, shadow=False, maxw=840)
    c.restore()


def dome_icon(c, x, y, s=1.0, a=1.0, col='amber'):
    c.save(); c.translate(x, y); c.scale(s, s)
    pa = skia.Path(); pa.addArc(skia.Rect(-60, -60, 60, 60), 180, 180); pa.close()
    c.drawPath(pa, P(col, a))
    rrect(c, -70, 0, 140, 50, 3, col, a)
    poly(c, [(-95, 10), (-40, -24), (-40, 10)], col, a)
    rrect(c, -14, -64, 28, 8, 3, 'bg2', a)
    c.restore()


# =====================================================================================
# maps (pygal world map, svg coords)
# =====================================================================================
_WB = None
_TINY = {'sm', 'va', 'mc', 'li', 'ad', 'lu', 'mt', 'sg', 'bh'}


def _wb():
    global _WB
    if _WB is None:
        _WB = [(code, pa, pa.computeTightBounds()) for code, ps in world().items() for pa in ps]
    return _WB


_RLAT = np.arange(0, 95, 5)
_RX = np.array([1, .9986, .9954, .99, .9822, .973, .96, .9427, .9216, .8962, .8679, .835, .7986, .7597, .7186, .6732, .6213, .5722, .5322])
_RY = np.array([0, .062, .124, .186, .248, .31, .372, .434, .4958, .5571, .6176, .6769, .7346, .7903, .8435, .8936, .9394, .9761, 1])


def geo(lon, lat):
    """lon/lat -> pygal svg coords (the map is a Robinson projection; fitted on country extremes, ~2 px error)."""
    xf = float(np.interp(abs(lat), _RLAT, _RX)); yf = math.copysign(float(np.interp(abs(lat), _RLAT, _RY)), lat)
    return (1212.48 + 7.33 * xf * lon, 684.73 - 697.65 * yf)


def wmap(c, mx, my, s, a=1.0, hl=None, land=(40, 104, 100), sea_col=(9, 40, 48), border=(10, 36, 40)):
    """Map with svg point (mx, my) at screen centre, scale s px per svg unit. hl = {code: colour}.
    Returns svg->screen function."""
    hl = hl or {}
    if sea_col:
        c.drawRect(skia.Rect(-2000, -2000, W + 2000, H + 2000), P(sea_col, a))
    view = skia.Rect(mx - W / s, my - H / s, mx + W / s, my + H / s)
    c.save(); c.translate(W / 2, H / 2); c.scale(s, s); c.translate(-mx, -my)
    lp = P(land, a); bp = P(border, a * 0.9, stroke=1.4 / s)
    for code, pa, bb in _wb():
        if code in _TINY or not bb.intersects(view):
            continue
        c.drawPath(pa, P(hl[code], a) if code in hl else lp); c.drawPath(pa, bp)
    c.restore()
    def to(x, y):
        return (W / 2 + (x - mx) * s, H / 2 + (y - my) * s)
    return to


def gto(to, lon, lat):
    return to(*geo(lon, lat))


ROME = (12.48, 41.9)
POZZ = (14.12, 40.82)
VESU = (14.43, 40.82)
NAPLES = (14.25, 40.85)
PRIV = (13.19, 41.47)
POMP = (14.49, 40.75)
CAES = (34.89, 32.5)
SWAN = (-3.94, 51.62)


# =====================================================================================
# microscope world
# =====================================================================================
_GRAINS = None


def grains():
    global _GRAINS
    if _GRAINS is None:
        r = rng(123); out = []
        for k in range(26):
            x, y = r.random() * 1100 - 550, r.random() * 1100 - 550
            s = 50 + r.random() * 60
            m = 7; pts = []
            for j in range(m):
                ang = j * 2 * math.pi / m + r.random() * 0.4
                pts.append((math.cos(ang) * s * (0.7 + 0.3 * r.random()), math.sin(ang) * s * (0.7 + 0.3 * r.random())))
            out.append((x, y, pts, r.random()))
        _GRAINS = out
    return _GRAINS


def micro_scene(c, cx, cy, r, t, a=1.0, water=0.0, dissolve=0.0, crystals=0.0, z=1.0, label='×1,000', ring=True, matrix=(64, 70, 74)):
    """Microscope viewport: volcanic grains in a lime matrix; seawater flows, grains dissolve, crystals grow."""
    c.save()
    clip = skia.Path(); clip.addCircle(cx, cy, r)
    c.clipPath(clip, doAntiAlias=True)
    c.drawRect(skia.Rect(cx - r, cy - r, cx + r, cy + r), P(matrix, a))
    speckle(c, cx - r, cy - r, 2 * r, 2 * r, 9, 160, (40, 44, 48), a * 0.5, 3)
    c.save(); c.translate(cx, cy); c.scale(z * r / 520, z * r / 520)
    # pore channels (water paths)
    chans = [[(-600, -300), (-300, -200), (-100, -260), (150, -120), (400, -180), (650, -60)],
             [(-600, 150), (-320, 90), (-60, 180), (200, 120), (420, 260), (650, 200)],
             [(-200, -600), (-160, -300), (-60, -20), (40, 260), (0, 650)]]
    for ch in chans:
        polyline(c, ch, (22, 26, 30), a, 70)
        if water > 0:
            polyline(c, ch, (40, 120, 170), a * water, 58)
            pe = P((160, 220, 255), a * water * 0.8, stroke=8)
            pe.setPathEffect(skia.DashPathEffect.Make([20, 60], -(t * 120) % 80))
            c.drawPath(path(ch, close=False), pe)
    for k, (x, y, pts, s) in enumerate(grains()):
        sc = 1 - 0.3 * dissolve * (0.5 + s)
        gp = [(x + px * sc, y + py * sc) for px, py in pts]
        if dissolve > 0:
            c.drawPath(path([(x + px * 1.0, y + py * 1.0) for px, py in pts]), P((150, 210, 240), a * dissolve * 0.35))
        poly(c, gp, (52, 44, 46) if k % 3 else (96, 70, 58), a)
        c.drawPath(path(gp), P((120, 110, 100), a * 0.6, stroke=3))
        if crystals > 0:
            rr = rng(k + 400)
            for j in range(6):
                q = clamp(crystals * 1.4 - rr.random() * 0.4)
                if q <= 0:
                    continue
                px, py = gp[j % len(gp)]
                ang = math.atan2(py - y, px - x) + (rr.random() - 0.5) * 0.8
                L = (40 + 70 * rr.random()) * q
                ex, ey = px + math.cos(ang) * L, py + math.sin(ang) * L
                c.drawLine(px, py, ex, ey, P(CRYST, a * 0.9, stroke=6))
                if j % 2 == 0 and q > 0.5:
                    c.drawLine(lerp(px, ex, 0.6), lerp(py, ey, 0.6), lerp(px, ex, 0.6) + math.cos(ang + 0.9) * L * 0.4,
                               lerp(py, ey, 0.6) + math.sin(ang + 0.9) * L * 0.4, P(CRYST, a * 0.8, stroke=4))
    c.restore()
    c.restore()
    if ring:
        circle(c, cx, cy, r + 10, (20, 24, 26), a, stroke=24)
        circle(c, cx, cy, r + 24, 'muted', a * 0.8, stroke=4)
        c.drawLine(cx - r * 0.12, cy, cx + r * 0.12, cy, P('cream', a * 0.25, stroke=2))
        c.drawLine(cx, cy - r * 0.12, cx, cy + r * 0.12, P('cream', a * 0.25, stroke=2))
        if label:
            tag(c, label, cx + r * 0.72, cy + r * 0.92, 30, 'cream', 'ink', a)


def plate_crystal(c, x, y, w, h, ang, a=1.0, col=CRYST, k=0):
    c.save(); c.translate(x, y); c.rotate(ang)
    rrect(c, -w / 2, -h / 2, w, h, 3, shade(col, 0.75 + 0.08 * (k % 3)), a)
    rrect(c, -w / 2, -h / 2, w, h, 3, None, a, stroke=((255, 255, 255), 2))
    c.drawLine(-w / 2 + 6, -h / 2 + 4, w / 2 - 6, -h / 2 + 4, P('white', a * 0.6, stroke=2))
    c.restore()


def needle(c, x0, y0, x1, y1, a=1.0, col=(255, 214, 150), w=5):
    c.drawLine(x0, y0, x1, y1, P(col, a, stroke=w))
    circle(c, x1, y1, w * 0.6, 'white', a * 0.8)


# =====================================================================================
# COLD OPEN
# =====================================================================================
def wave_crest(c, t, x_target, y, period=2.6, a=1.0, phase=0.0, h=60):
    ph = ((t + phase) / period) % 1
    if ph < 0.25:
        return
    q = (ph - 0.25) / 0.75
    x = lerp(x_target - 1100, x_target - 40, ease_in(q))
    hh = h * (0.5 + 0.8 * q)
    pts = [(x - 300 + k * 20, y - hh * math.exp(-((k * 20 - 300) / 110) ** 2)) for k in range(31)]
    poly(c, pts + [(x + 300, y + 60), (x - 300, y + 60)], (40, 110, 130), a)
    polyline(c, pts[10:22], (255, 210, 150), a * 0.9, 5)


def seascape(c, t, a=1.0, sun_y=650, horizon=640, sun_x=520):
    sky(c, (16, 24, 52), (232, 128, 70), horizon, a)
    stars(c, t, 0.7 * a, 70, 380)
    sun(c, sun_x, sun_y, 70, 0.9 * a, (255, 150, 70))
    poly(c, [(-700, horizon), (-260, horizon - 46), (60, horizon - 30), (330, horizon)], (44, 38, 60), a)
    sea(c, horizon, t, a, (34, 92, 112), (6, 30, 44), 7, hla=0.45)
    for k in range(9):
        yy = horizon + 14 + k * 26
        w = 90 + k * 26 + 30 * math.sin(t * 2 + k * 1.3)
        rrect(c, sun_x - w / 2 + 14 * math.sin(t * 1.5 + k), yy, w, 7, 3, (255, 190, 110), a * (0.55 - k * 0.05))


def b0(c, t, dur, ctx):
    ts = cue(ctx, dur, 'Salt water'); tst = cue(ctx, dur, 'And it is still')
    z = kf(t, [(0, 1.45), (dur * 0.55, 1.12), (dur, 1.0)])
    with look(c, z, kf(t, [(0, 1180), (dur, 960)]), kf(t, [(0, 620), (dur, 540)])):
        seascape(c, t)
        bx, bw, top = 960, 720, 400
        sp = splash(c, bx - 10, 720, t, 2.6, 1, 1.3, 3, (255, 236, 210))
        dx = math.sin(t * 60) * 4 * sp
        roman_block(c, bx + dx, 900, bw, 900 - top, 1, glowa=prog(t, tst, 0.8) * (0.8 + 0.2 * math.sin(t * 3)), seed=11, col=(64, 92, 98))
        # seawater soaking through the block
        sk = prog(t, ts - 0.2, 1.6, smooth)
        if sk > 0:
            c.save(); c.clipRect(skia.Rect(bx, top, bx + bw, 900))
            for k in range(7):
                x0 = bx + 40 + k * 85
                pts = jag(200 + k, (x0, top), (x0 + 30, 900), 7, 0.25)
                pe = P((120, 210, 255), 0.75 * sk, stroke=6)
                pe.setPathEffect(skia.DashPathEffect.Make([26, 18], -(t * 60) % 44))
                c.drawPath(path(pts, close=False), pe)
            c.restore()
        sea(c, 735, t * 1.1, 0.92, (40, 104, 124), (6, 30, 44), 10, hla=0.5)
        wave_crest(c, t, bx, 740, 2.6, 0.95)
        splash(c, bx - 10, 730, t, 2.6, 0.9, 1.0, 4, (255, 240, 220))
    # counter (screen space)
    cp = prog(t, 0.4, max(1.2, ts - 0.6), ease_out)
    a = prog(t, 0.2, 0.5)
    rrect(c, 60, 60, 520, 190, 22, 'ink', 0.6 * a)
    text(c, f'{int(2000 * cp):,}', 320, 175, 110, 'black', 400, 'amber', alpha=a)
    text(c, 'YEARS IN THE SEA', 320, 228, 34, 'sans', 800, 'cream', alpha=a, track=3)
    kicker(c, 'Off the coast of Italy', W / 2, 1010, t, 'cream', win(t, 0.2, ts + 0.4), 34)
    tag(c, 'STILL THERE', 1320, 380, 64, 'amber', 'ink', prog(t, tst, 0.4) * fade_io(t, dur, 0.1, 0.25), name='black', weight=400)


def b1(c, t, dur, ctx):
    dp = prog(t, 0.25, dur - 0.6, smooth)
    for k in range(2):
        c.save(); c.clipRect(skia.Rect(k * 962, 0, k * 962 + 958, H))
        c.translate(k * 962 - 480, 0)
        with cam(c, t, dur, (1.0, 1.05)):
            seascape(c, t + k * 0.7, 1, 660, 620)
            if k == 0:
                roman_block(c, 700, 880, 520, 420, 1, glowa=0.35, col=(64, 92, 98))
            else:
                modern_pier(c, 700, 880, 520, 420, 1, decay=dp, t=t)
            sea(c, 760, t * 1.1 + k, 0.92, (40, 104, 124), (6, 30, 44), 9, hla=0.5)
            splash(c, 690, 760, t, 2.4, 0.9, 0.9, 3 + k, (255, 240, 220), phase=k * 1.1)
        c.restore()
    c.drawRect(skia.Rect(957, 0, 963, H), P('amber', 1))
    a = prog(t, 0.05, 0.4)
    for k, (lab, val, col) in enumerate((('ROMAN', '2,000 YEARS', 'green'), ('MODERN', f'{int(50 * dp)} YEARS', 'red'))):
        x = 480 + k * 960
        rrect(c, x - 230, 60, 460, 170, 20, 'ink', 0.62 * a)
        text(c, lab, x, 112, 36, 'sans', 800, 'cream', alpha=a, track=4)
        text(c, val, x, 200, 76, 'black', 400, col, alpha=a)
    if dp > 0.75:
        cross(c, 1700, 940, 90, 'red', 1, prog(t, dur * 0.8, 0.4))
    check(c, 260, 940, 100, 'green', a, prog(t, 0.4, 0.5))


def b2(c, t, dur, ctx):
    t1 = cue(ctx, dur, 'no steel') - 0.1; t2 = cue(ctx, dur, 'no chemistry') - 0.1; t3 = cue(ctx, dur, 'make a material') + 0.2
    with cam(c, t, dur, (1.0, 1.06), ((0, 0), (0, 10))):
        sea(c, 820, t, 1, (30, 84, 104), (6, 30, 44), 8, hla=0.35)
        roman_block(c, 760, 960, 400, 300, 1, glowa=0.3 + 0.3 * prog(t, t3, 0.5), col=(64, 92, 98))
        sea(c, 880, t * 1.1, 0.9, (40, 104, 124), (6, 30, 44), 8, hla=0.4)
        sa = win(t, -1, t1 + 0.05, 0.25)
        if sa > 0:
            sc = lerp(1.25, 1.0, prog(t, 0.0, 0.4, ease_out))
            c.save(); c.translate(W / 2, 400); c.scale(sc, sc)
            text(c, 'SO *HOW?*', 0, 0, 170, 'black', 400, 'cream', alpha=sa)
            c.restore()
        for k, (t0, s, icon) in enumerate(((t1, 'NO STEEL.', 'steel'), (t2, 'NO LABS.', 'lab'))):
            sc, al = slam(t, t0)
            if al <= 0:
                continue
            y = 220 + k * 170
            c.save(); c.translate(W / 2 + 60, y); c.scale(sc, sc)
            text(c, s, 0, 0, 130, 'black', 400, 'cream', alpha=al, maxw=1400)
            ix = -500
            if icon == 'steel':
                c.save(); c.translate(ix, -45); c.rotate(-20)
                rebar_rod(c, -110, 110, 0, 30, al)
                c.restore()
            else:
                flask(c, ix, -40, 0.75, al)
            cross(c, ix, -45, 130, 'red', al, prog(t, t0 + 0.25, 0.35))
            c.restore()
        qp = prog(t, t3, 0.55, ease_in)
        if qp > 0:
            y = lerp(-200, 560, qp)
            bounce = (1 - clamp((t - t3 - 0.55) / 0.4)) * 30 if t > t3 + 0.55 else 0
            glow(c, 960, 560, 220, 'amber', 0.4 * clamp(qp))
            qmark(c, 960, y - abs(math.sin((t - t3) * 12)) * bounce, 300, 'amber', 1)


def b3(c, t, dur, ctx):
    items = [('a volcano', 'A VOLCANO'), ('the sea itself', 'THE SEA'), ('tiny white specks', 'WHITE SPECKS')]
    tk = cue(ctx, dur, 'three surprises')
    ra = win(t, -1, tk + 0.1)
    if ra > 0:
        with cam(c, t, dur, (1.0, 1.08)):
            up = prog(t, 0.0, 0.7, ease_out)
            scroll_sheet(c, 460, 300, 1000, 440, ra, up)
            text(c, 'THE LOST RECIPE', W / 2, 400, 64, 'black', 400, (70, 40, 20), alpha=ra * up, shadow=False)
            for k in range(4):
                y = 480 + k * 60
                blur_text(c, ['LIME  +  ?????', '?????  +  WATER', '???  +  ROCK', '??????????'][k], W / 2, y, 44, (90, 60, 34), ra * up, 10 * (1 - prog(t, cue(ctx, dur, 'cracked') + 0.3, 1.0)))
            cp = prog(t, cue(ctx, dur, 'cracked'), 0.6, ease_in)
            if cp > 0:
                crack(c, 3, (960, 300), (900, 740), cp, (60, 30, 10), 7, ra, 3)
                glow(c, 930, 520, 320 * cp, 'amber', 0.35 * ra * cp)
    with cam(c, t, dur, (1.0, 1.05)):
        text(c, '3 SURPRISES', W / 2, 190, 90, 'black', 400, 'amber', alpha=prog(t, tk - 0.2, 0.4), reveal=prog(t, tk - 0.2, 0.6))
        for k, (ph, lab) in enumerate(items):
            t0 = cue(ctx, dur, ph) - 0.15
            p = prog(t, t0, 0.5, back)
            if p <= 0:
                continue
            x = 420 + k * 540; y = 560
            named = clamp(1 - abs(t - t0 - 0.6) / 0.9)
            circle(c, x, y, 220 * p, 'ink', 0.45)
            circle(c, x, y, 220 * p, 'amber', 0.5 + 0.5 * named, stroke=5)
            pulse_ring(c, x, y, t - t0, 'amber', 200, 300, 1.8, 3) if named > 0.2 else None
            c.save(); c.translate(x, y); c.scale(p, p)
            if k == 0:
                volcano(c, 0, 120, 340, 210, 1, t, 1, glowa=0.6)
            elif k == 1:
                wave_icon(c, 10, 10, 1.05, 1, t)
            else:
                chunk_icon(c, -20, 0, 0.95, 1, t)
                magnify_ring(c, 30, -10, 95, 0.95)
            c.restore()
            text(c, lab, x, 880, 56, 'black', 400, 'cream', alpha=clamp(p))
        tm = cue(ctx, dur, 'dismissed')
        stamp(c, 'MISTAKES?', 1500, 980, t, tm, 46, 'red', -6)


def b4(c, t, dur, ctx):
    tt = cue(ctx, dur, 'why Roman buildings') - 0.4
    te = cue(ctx, dur, 'engineers are now')
    pull = prog(t, 0.0, 1.6, ease_io)
    # icons shrinking away
    ia = 1 - pull
    if ia > 0:
        for k in range(3):
            x = lerp(420 + k * 540, 760 + k * 200, pull); y = lerp(560, 380, pull); s = lerp(1, 0.3, pull)
            c.save(); c.translate(x, y); c.scale(s, s)
            circle(c, 0, 0, 220, 'amber', ia, stroke=5)
            if k == 0:
                volcano(c, 0, 120, 340, 210, ia, t, 1, glowa=0.6)
            elif k == 1:
                wave_icon(c, 10, 10, 1.05, ia, t)
            else:
                chunk_icon(c, -20, 0, 0.95, ia, t)
            c.restore()
    with cam(c, t, dur, (1.12, 1.0)):
        sa = prog(t, 0.6, 1.2)
        sky(c, (10, 22, 44), (200, 110, 70), 900, sa * 0.85)
        stars(c, t, 0.6 * sa, 60, 500)
        roman_skyline(c, 560, 900, 0.7, sa, (16, 30, 34))
        mp = prog(t, 1.2, 1.2)
        modern_skyline(c, 1440, 900, 0.62, mp, (24, 44, 56), t)
        c.drawRect(skia.Rect(-200, 898, W + 200, H + 200), P((8, 20, 24), max(sa, mp)))
        if t > te:
            ap = prog(t, te, 1.0, smooth)
            bezier(c, [(700, 560), (960, 380), (1200, 560)], 'amber', ap * 0.9, 6)
            arrow(c, 1180, 540, 1210, 575, 'amber', ap, 6, 1, 24)
            tag(c, 'COPYING ROME', 960, 470, 40, 'amber', 'ink', ap)
    a = prog(t, tt, 0.4)
    text(c, 'WHY ROMAN BUILDINGS ARE', W / 2, 170, 78, 'black', 400, 'cream', alpha=a, reveal=prog(t, tt, 1.0, smooth))
    text(c, '*STILL STANDING*', W / 2, 270, 96, 'black', 400, 'cream', alpha=a, reveal=prog(t, tt + 0.7, 0.8, smooth))


# =====================================================================================
# CHAPTER 1: The impossible dome
# =====================================================================================
def rome_map(c, t, a=1.0):
    c.drawRect(skia.Rect(-800, -800, W + 800, H + 800), P((222, 204, 166), a))
    r = rng(5)
    # streets
    for k in range(34):
        y = -300 + k * 52 + r.random() * 20
        c.drawLine(-600, y, W + 600, y + (r.random() - 0.5) * 120, P((240, 228, 200), a, stroke=6 + r.random() * 6))
    for k in range(40):
        x = -400 + k * 70 + r.random() * 20
        c.drawLine(x, -600, x + (r.random() - 0.5) * 140, H + 600, P((240, 228, 200), a, stroke=5 + r.random() * 5))
    # blocks shading
    for k in range(60):
        rrect(c, -300 + r.random() * 2600, -200 + r.random() * 1500, 40 + r.random() * 90, 30 + r.random() * 60, 4, (206, 186, 148), a * 0.7)
    # Tiber
    tib = [(760, -400), (720, 0), (560, 260), (520, 470), (640, 700), (780, 900), (700, 1200), (640, 1500)]
    polyline(c, tib, (90, 150, 190), a, 70); polyline(c, tib, (120, 180, 214), a, 50)
    c.save(); c.translate(520, 600); c.rotate(70)
    text(c, 'TIBER', 0, 0, 34, 'sans', 800, (40, 90, 130), alpha=a, shadow=False, track=6)
    c.restore()
    # Piazza Navona & the Pantheon footprint
    rrect(c, 870, 470, 50, 190, 25, (236, 222, 190), a, stroke=((180, 160, 120), 3))
    text(c, 'Piazza Navona', 895, 700, 26, 'sans', 700, (110, 90, 60), alpha=a, shadow=False)
    circle(c, 1060, 540, 46, (196, 170, 128), a); circle(c, 1060, 540, 46, (120, 100, 70), a, stroke=3)
    rrect(c, 1036, 470, 48, 34, 3, (196, 170, 128), a, stroke=((120, 100, 70), 3))
    # Colosseum far southeast
    c.drawOval(skia.Rect(1560, 840, 1720, 960), P((196, 170, 128), a)); c.drawOval(skia.Rect(1600, 870, 1680, 930), P((222, 204, 166), a))
    text(c, 'Colosseum', 1640, 1000, 28, 'sans', 700, (110, 90, 60), alpha=a, shadow=False)
    arrow(c, 1800, 200, 1800, 110, INK, a * 0.7, 6, 1, 22)
    text(c, 'N', 1800, 250, 34, 'sans', 800, INK, alpha=a * 0.7, shadow=False)


def b5(c, t, dur, ctx):
    t2 = cue(ctx, dur, 'Imagine') - 0.3
    a1 = win(t, -1, t2 + 0.3)
    if a1 > 0:
        z = kf(t, [(0, 1.0), (t2 * 0.45, 1.15), (t2 + 0.3, 2.6)])
        with look(c, z, kf(t, [(0, 960), (t2 + 0.3, 1060)]), kf(t, [(0, 540), (t2 + 0.3, 520)])):
            rome_map(c, t, a1)
            pin(c, 1060, 540, t, 'Pantheon', a1, cue(ctx, dur, 'with the building') - 0.4, side='right', size=42)
        text(c, 'ROME', W / 2, 150, 90, 'serif', 400, INK, alpha=a1 * prog(t, 0.1, 0.5) * 0.9, shadow=False)
    a2 = win(t, t2, dur + 1)
    if a2 > 0:
        with cam(c, t - t2, dur - t2, (1.08, 1.0), ((0, 30), (0, 0))):
            sky(c, (60, 130, 160), (240, 200, 150), 880, a2)
            sun(c, 1600, 230, 60, 0.6 * a2, (255, 230, 170))
            ground(c, 880, (176, 150, 112), a2, 2)
            pantheon_front(c, 960, 900, 1.05, a2)
            for k in range(7):
                person(c, 330 + k * 210 + math.sin(t + k) * 20, 935 + (k % 2) * 12, 54, (40, 50, 52), a2, walk=t + k)
            text(c, 'THE PANTHEON', W / 2, 150, 84, 'black', 400, 'cream', alpha=a2 * prog(t, t2 + 0.3, 0.5))


def b6(c, t, dur, ctx):
    cx, by, R = 1010, 930, 320
    cyc = by - R
    td = cue(ctx, dur, 'forty-three'); th_ = cue(ctx, dur, 'Its height'); tb = cue(ctx, dur, 'a giant ball') - 0.2
    with cam(c, t, dur, (1.0, 1.05), ((0, 0), (-30, 0))):
        pantheon_section(c, cx, by, R, 1, t=t)
        dp = prog(t, td - 0.4, 1.0, ease_out)
        if dp > 0:
            arrow(c, cx, cyc, cx - R * dp, cyc, 'cream', 1, 5, 1, 22)
            arrow(c, cx, cyc, cx + R * dp, cyc, 'cream', 1, 5, 1, 22)
            tag(c, '43 m · 142 ft', cx, cyc - 26, 50, 'amber', 'ink', dp)
        hp = prog(t, th_ - 0.2, 1.0, ease_out)
        if hp > 0:
            hx = cx + R + R * 0.28 + 70
            line(c, cx + R, by, hx + 20, by, 'cream', hp * 0.6, 3)
            line(c, cx, cyc - R, hx + 20, cyc - R, 'cream', hp * 0.6, 3, dash=[10, 8])
            arrow(c, hx, by, hx, by - 2 * R * hp, 'cream', 1, 5, 1, 22)
            tag(c, '43 m', hx + 20, by - R + 16, 46, 'amber', 'ink', hp, align='left')
        sp = prog(t, tb, 1.4, back)
        if sp > 0:
            rr = R * min(sp, 1.02)
            p = skia.Paint(AntiAlias=True)
            p.setShader(skia.GradientShader.MakeRadial((cx - rr * 0.35, cyc - rr * 0.35), rr * 1.4, [C((255, 220, 140), 0.85), C((230, 140, 20), 0.55)]))
            c.drawCircle(cx, cyc, rr, p)
            circle(c, cx, cyc, rr, 'amber', 1, stroke=4)
            if sp >= 0.98:
                for yy in (cyc - R, by):
                    glow(c, cx, yy, 60, 'cream', 0.6)
    tag(c, 'a perfect sphere fits inside', W / 2, 1020, 44, 'cream', 'ink', prog(t, tb + 1.2, 0.5))


def b7(c, t, dur, ctx):
    tr = cue(ctx, dur, 'When it rains') - 0.3
    tg = cue(ctx, dur, 'There is no glass')
    a1 = win(t, -1, tr + 0.3)
    if a1 > 0:
        c.save(); c.translate(W / 2, H / 2); c.rotate(t * 4); c.scale(lerp(1.0, 1.12, t / max(tr, 1)), lerp(1.0, 1.12, t / max(tr, 1)))
        circle(c, 0, 0, 980, (16, 40, 44), a1)
        for row in range(6):
            r0 = 900 - row * 120; r1 = r0 - 95
            n = 28
            for k in range(n):
                a0 = k * 2 * math.pi / n + 0.03; a1_ = (k + 1) * 2 * math.pi / n - 0.03
                pts = [(math.cos(a0) * r0, math.sin(a0) * r0), (math.cos(a1_) * r0, math.sin(a1_) * r0),
                       (math.cos(a1_) * r1, math.sin(a1_) * r1), (math.cos(a0) * r1, math.sin(a0) * r1)]
                poly(c, pts, (60 + row * 14, 74 + row * 12, 70 + row * 10), a1)
                inner = [(lerp(px, 0, 0.0) * 0.96 + 0, py * 0.96) for px, py in pts]
                c.drawPath(path(pts), P((20, 40, 44), a1 * 0.8, stroke=4))
        c.restore()
        ro = 170
        glow(c, W / 2, H / 2, ro * 3.2, (255, 240, 200), 0.5 * a1)
        p = skia.Paint(AntiAlias=True)
        p.setShader(skia.GradientShader.MakeRadial((W / 2 - 40, H / 2 - 40), ro * 1.4, [C((250, 250, 240), a1), C((150, 210, 240), a1)]))
        c.drawCircle(W / 2, H / 2, ro, p)
        circle(c, W / 2, H / 2, ro, (90, 80, 70), a1, stroke=10)
        lp = prog(t, 0.6, 0.6)
        line(c, W / 2 + ro + 10, H / 2 - 40, 1420, 300, 'cream', a1 * lp, 4)
        tag(c, 'OCULUS  ~9 m', 1420, 300, 56, 'amber', 'ink', a1 * lp, align='left', name='black', weight=400)
        tag(c, 'NO GLASS', W / 2, 900, 64, 'cream', 'ink', a1 * prog(t, tg, 0.4), name='black', weight=400)
    a2 = win(t, tr, dur + 1)
    if a2 > 0:
        cx, by, R = 960, 960, 330
        cyc = by - R
        with cam(c, t - tr, dur - tr, (1.0, 1.06), ((0, 0), (0, -20))):
            pantheon_section(c, cx, by, R, a2, portico=True, t=t)
            ox = R * 0.209
            r = rng(9).random((70, 3))
            top = cyc - R - 260
            for k, (u, v, s) in enumerate(r):
                ph = (t * (1.1 + 0.4 * s) + v) % 1
                x = cx - ox * 0.9 + u * ox * 1.8
                y = lerp(top, by, ph)
                c.drawLine(x, y, x - 3, y + 26, P((170, 220, 255), a2 * 0.8, stroke=3))
            for k in range(6):
                ph = (t * 1.7 + k * 0.17) % 1
                xx = cx - ox + (k * 0.37 % 1) * 2 * ox
                c.drawOval(skia.Rect(xx - 30 * ph, by - 6 * ph, xx + 30 * ph, by + 6 * ph), P((170, 220, 255), a2 * (1 - ph), stroke=2))
            for k in range(5):
                circle(c, cx - 80 + k * 40, by + 6, 5, INK, a2)
            tag(c, 'tiny floor drains', cx + 200, by + 70, 34, 'cream', 'ink', a2 * prog(t, tr + 1.4, 0.5), align='left')
        tag(c, 'IT RAINS INSIDE', W / 2, 140, 64, 'cream', 'ink', a2 * prog(t, tr + 0.4, 0.4), name='black', weight=400)


def gold_badge(c, x, y, r, lines, a=1.0, rot=-8):
    c.save(); c.translate(x, y); c.rotate(rot)
    pts = []
    for k in range(48):
        ang = k * math.pi / 24; rr = r if k % 2 == 0 else r * 0.93
        pts.append((math.cos(ang) * rr, math.sin(ang) * rr))
    poly(c, [(px + 8, py + 12) for px, py in pts], 'black', a * 0.35)
    poly(c, pts, (240, 180, 50), a)
    circle(c, 0, 0, r * 0.84, (255, 210, 90), a)
    circle(c, 0, 0, r * 0.78, (180, 120, 20), a, stroke=4)
    n = len(lines)
    for k, s in enumerate(lines):
        sz = r * (0.2 if len(s) > 9 else 0.26)
        text(c, s, 0, (k - (n - 1) / 2) * r * 0.3 + sz * 0.35, sz, 'black', 400, (60, 36, 10), alpha=a, shadow=False, maxw=r * 1.5)
    c.restore()


def b8(c, t, dur, ctx):
    tl = cue(ctx, dur, 'largest unreinforced') - 0.3
    with cam(c, t, dur, (1.0, 1.05)):
        x0, x1, yb = 250, 1670, 900
        X = lambda yr: lerp(x0, x1, (yr - 125) / (2026 - 125))
        sp = prog(t, 0.5, max(1.5, tl - 0.8), smooth)
        yr = lerp(125, 2026, sp)
        line(c, x0, yb, x1, yb, 'muted', 1, 6)
        line(c, x0, yb, X(yr), yb, 'amber', 1, 8)
        for y_, lab in ((125, 'AD 125'), (609, '609'), (1000, '1000'), (1500, '1500'), (2026, 'TODAY')):
            circle(c, X(y_), yb, 9, 'cream', 1)
            text(c, lab, X(y_), yb + 56, 34, 'sans', 700, 'cream' if y_ in (125, 2026) else 'muted')
        circle(c, X(yr), yb, 16, 'amber', 1)
        pulse_ring(c, X(yr), yb, t, 'amber', 16, 50)
        pantheon_front(c, 960, 760, 0.55, 1)
        tag(c, 'finished under Emperor Hadrian', 960, 830, 34, 'cream', 'ink', prog(t, cue(ctx, dur, 'Hadrian') - 0.3, 0.4) * win(t, 0, tl + 1.5))
        text(c, f'{int(yr - 125):,}', 380, 360, 120, 'black', 400, 'amber')
        text(c, 'YEARS STANDING', 380, 420, 36, 'sans', 800, 'cream', track=3)
        bp = prog(t, tl, 0.4, ease_out)
        if bp > 0:
            sc = lerp(2.2, 1.0, bp)
            c.save(); c.translate(1520, 370); c.scale(sc, sc)
            gold_badge(c, 0, 0, 190, ['LARGEST', 'UNREINFORCED', 'CONCRETE', 'DOME'], clamp(bp))
            c.restore()
            flash(c, t, tl + 0.35, 0.25, 'amber')


def xray_dome(c, cx, by, R, a=1.0, grid=0.0, col=(120, 200, 255), seed=3):
    cyc = by - R
    wt = R * 0.28
    shape = skia.Path()
    for side in (-1, 1):
        shape.addPath(path(shell_pts(cx, cyc, R, 0, 1, side)))
        x0 = cx - R - wt if side < 0 else cx + R
        shape.addRect(skia.Rect(x0, cyc - R * 0.1, x0 + wt, by))
    c.drawPath(shape, P(col, a * 0.22))
    c.save(); c.clipPath(shape, doAntiAlias=True)
    speckle(c, cx - R - wt, cyc - R * 1.4, 2 * (R + wt), R * 2.4, seed, 260, col, a * 0.35, 3)
    if grid > 0:
        n = 26
        for k in range(n + 1):
            ang = math.pi * k / n
            line(c, cx, cyc, cx - math.cos(ang) * R * 1.4, cyc - math.sin(ang) * R * 1.4, (255, 120, 80), a * 0.95, 4, clamp(grid * 1.5 - k / n * 0.5))
        for k in range(1, 5):
            rr = R + R * 0.06 * k
            pa = skia.Path(); pa.addArc(skia.Rect(cx - rr, cyc - rr, cx + rr, cyc + rr), 180, 180 * clamp(grid * 1.4 - 0.2))
            c.drawPath(pa, P((255, 120, 80), a * 0.95, stroke=4))
        for k in range(14):
            yy = by - k * R / 13
            line(c, cx - R - wt, yy, cx + R + wt, yy, (255, 120, 80), a * 0.95, 4, clamp(grid * 1.5 - 0.3))
        for xx in (cx - R - wt * 0.7, cx - R - wt * 0.3, cx + R + wt * 0.3, cx + R + wt * 0.7):
            line(c, xx, by, xx, cyc - R * 0.1, (255, 120, 80), a * 0.95, 4, clamp(grid * 1.5 - 0.3))
    c.restore()
    c.drawPath(shape, P(col, a * 0.9, stroke=3))


def b9(c, t, dur, ctx):
    tm = cue(ctx, dur, 'A modern concrete') - 0.2
    tp = cue(ctx, dur, 'The Pantheon has') - 0.2
    with cam(c, t, dur, (1.0, 1.04)):
        text(c, 'UNREINFORCED = *NO STEEL*', W / 2, 170, 80, 'black', 400, 'cream', alpha=prog(t, 0.1, 0.4), reveal=prog(t, 0.1, 1.0))
        a1 = prog(t, tm - 0.3, 0.5)
        xray_dome(c, 520, 860, 270, a1, prog(t, tm, 2.4, smooth), (120, 200, 255), 3)
        tag(c, 'A MODERN DOME', 520, 960, 44, 'cream', 'ink', a1)
        a2 = prog(t, tp - 0.3, 0.5)
        xray_dome(c, 1400, 860, 270, a2, 0, (120, 200, 255), 5)
        tag(c, 'THE PANTHEON', 1400, 960, 44, 'cream', 'ink', a2)
        sp = prog(t, tp + 0.6, 0.4, back)
        if sp > 0:
            c.save(); c.translate(1400, 620); c.scale(sp, sp)
            rrect(c, -260, -70, 520, 120, 20, 'ink', 0.8)
            text(c, 'STEEL INSIDE: *0*', 0, 18, 64, 'black', 400, 'cream', shadow=False)
            c.restore()


def b10(c, t, dur, ctx):
    cx, by, R = 740, 940, 300
    cyc = by - R
    tb = cue(ctx, dur, 'Near the bottom') - 0.2; tm = cue(ctx, dur, 'Higher up') - 0.2; tt = cue(ctx, dur, 'near the top') - 0.2
    tf = cue(ctx, dur, 'pumice') + 0.4
    bands = 0.0
    bands += prog(t, tb, 1.4, smooth); bands += prog(t, tm, 1.2, smooth); bands += prog(t, tt, 1.4, smooth)
    with cam(c, t, dur, (1.0, 1.04), ((0, 0), (-20, 0))):
        pantheon_section(c, cx, by, R, 1, bands=bands, coffers=1 - clamp(bands), t=t)
        labs = [(0.18, 'HEAVY', 'brick & stone chunks', 590, tb), (0.52, 'LIGHTER', 'volcanic tufa', 440, tm), (0.86, 'LIGHTEST', 'pumice', 290, tt)]
        for f, big, small, ly, t0 in labs:
            p = prog(t, t0 + 0.5, 0.5)
            if p <= 0:
                continue
            ph_ = f * PHI_O; rr = R + _th(f, R) * 0.5
            px, py = cx + rr * math.cos(ph_), cyc - rr * math.sin(ph_)
            circle(c, px, py, 9, 'cream', p)
            line(c, px, py, 1180, ly - 16, 'cream', p * 0.8, 3, p)
            text(c, big, 1200, ly, 52, 'black', 400, 'amber', align='left', alpha=p)
            text(c, small, 1200, ly + 48, 36, 'sans', 600, 'cream', align='left', alpha=p)
        # pumice floats inset
        ip = prog(t, tf, 0.5, back)
        if ip > 0:
            gx, gy = 1560, 900
            c.save(); c.translate(gx, gy); c.scale(ip, ip)
            poly(c, [(-110, -200), (110, -200), (90, 60), (-90, 60)], (200, 235, 245), 0.18)
            poly(c, [(-102, -110), (102, -110), (90, 60), (-90, 60)], (90, 170, 220), 0.75)
            bob = math.sin(t * 2.5) * 8
            c.drawOval(skia.Rect(-45, -140 + bob, 45, -90 + bob), P(PUMICE, 1))
            r = rng(2)
            for k in range(9):
                circle(c, -30 + r.random() * 60, -128 + bob + r.random() * 28, 3 + 3 * r.random(), (170, 160, 140), 1)
            c.drawPath(path([(-110, -200), (110, -200), (90, 60), (-90, 60)]), P('cream', 1, stroke=5))
            c.restore()
            tag(c, 'pumice floats!', gx, gy + 130, 38, 'amber', 'ink', clamp(ip))


def gauge(c, x, y, r, val, a=1.0, label='WEIGHT'):
    pa = skia.Path(); pa.addArc(skia.Rect(x - r, y - r, x + r, y + r), 180, 180)
    c.drawPath(pa, P('ink', a * 0.6, stroke=r * 0.3))
    for k, col in enumerate(('green', 'amber', 'red')):
        pa = skia.Path(); pa.addArc(skia.Rect(x - r, y - r, x + r, y + r), 180 + k * 60, 60)
        c.drawPath(pa, P(col, a * 0.8, stroke=r * 0.18, cap='butt'))
    ang = math.pi + math.pi * clamp(val)
    c.drawLine(x, y, x + math.cos(ang) * r * 0.85, y + math.sin(ang) * r * 0.85, P('cream', a, stroke=8))
    circle(c, x, y, 14, 'cream', a)
    text(c, label, x, y + 60, 34, 'sans', 800, 'cream', alpha=a, track=3)


def b11(c, t, dur, ctx):
    cx, by, R = 860, 960, 330
    cyc = by - R
    t7 = cue(ctx, dur, 'seven meters') - 0.2; t2 = cue(ctx, dur, 'two feet') - 0.2
    tc = cue(ctx, dur, 'Those sunken') - 0.1; tw_ = cue(ctx, dur, 'cut away even more')
    with cam(c, t, dur, (1.0, 1.05), ((0, 0), (-30, -10))):
        pantheon_section(c, cx, by, R, 1, coffers=1, coffer_lit=prog(t, tc, 2.0, lin) * 5, t=t)
        op = prog(t, 0.1, 1.8, smooth)
        if op > 0:
            pts = shell_pts(cx, cyc, R, 0, 1, 1, 24)
            polyline(c, pts[:25], 'amber', 1, 5, op)
        # base thickness
        p7 = prog(t, t7, 0.5)
        if p7 > 0:
            x0, x1 = cx + R, cx + R + _th(0, R)
            line(c, x0, cyc + 6, x1, cyc + 6, 'cream', p7, 5)
            line(c, x0, cyc - 8, x0, cyc + 20, 'cream', p7, 4); line(c, x1, cyc - 8, x1, cyc + 20, 'cream', p7, 4)
            line(c, x1, cyc + 6, x1 + 150, cyc + 40, 'cream', p7 * 0.7, 3)
            tag(c, '~7 m · 23 ft', x1 + 160, cyc + 56, 46, 'amber', 'ink', p7, align='left')
        p2 = prog(t, t2, 0.5)
        if p2 > 0:
            ph_ = PHI_O
            ix, iy = cx + R * math.cos(ph_), cyc - R * math.sin(ph_)
            ox, oy = cx + (R + _th(1, R)) * math.cos(ph_), cyc - (R + _th(1, R)) * math.sin(ph_)
            circle(c, (ix + ox) / 2, (iy + oy) / 2, 26, 'cream', p2, stroke=4)
            line(c, (ix + ox) / 2 + 26, (iy + oy) / 2 - 10, 1200, 200, 'cream', p2 * 0.7, 3)
            tag(c, '~0.6 m · 2 ft', 1210, 214, 46, 'amber', 'ink', p2, align='left')
        if t > tc:
            tag(c, 'COFFERS', cx, cyc + 60, 46, 'amber', 'ink', prog(t, tc + 0.3, 0.4))
        gv = lerp(0.9, 0.35, prog(t, tw_, 1.6, ease_out))
        gauge(c, 1640, 900, 120, gv + 0.02 * math.sin(t * 6), prog(t, tc, 0.5))


def b12(c, t, dur, ctx):
    cx, by, R = 960, 940, 320
    cyc = by - R
    tq = cue(ctx, dur, "But it doesn't") - 0.2
    tz = cue(ctx, dur, 'To understand') - 0.5
    tf = cue(ctx, dur, 'To understand') + 1.3
    zp = prog(t, tz, 1.6, ease_in)
    mx, my = cx + R + 40, cyc - 60
    a1 = 1 - prog(t, tf - 0.4, 0.5)
    if a1 > 0:
        with look(c, lerp(1.0, 5.0, zp), lerp(960, mx, zp), lerp(540, my, zp)):
            pantheon_section(c, cx, by, R, a1, ghost=prog(t, 0.3, 1.2) * 0.85, t=t)
            # concrete patch under the magnifier stays solid
            mp = prog(t, tq - 0.6, 1.0, ease_io)
            gx = lerp(W + 200, mx, mp); gy = lerp(200, my, mp)
            if mp > 0:
                c.save(); clip = skia.Path(); clip.addCircle(gx, gy, 90); c.clipPath(clip, doAntiAlias=True)
                c.drawRect(skia.Rect(gx - 100, gy - 100, gx + 100, gy + 100), P(ROMAN, a1))
                rubble(c, gx - 100, gy - 100, 200, 200, 8, 16, (ROMAND, (170, 152, 120), (120, 104, 84)), a1, 6, 16)
                c.restore()
                magnify_ring(c, gx, gy, 90, a1)
        check(c, 600, 175, 60, 'green', a1 * prog(t, 0.6, 0.4), prog(t, 0.6, 0.4))
        text(c, 'SHAPE', 650, 195, 60, 'black', 400, 'cream', align='left', alpha=a1 * prog(t, 0.6, 0.4))
        qa = a1 * prog(t, tq, 0.4)
        qmark(c, 1130, 175, 90, 'amber', qa)
        text(c, 'MATERIAL', 1190, 195, 60, 'black', 400, 'cream', align='left', alpha=qa)
    a2 = prog(t, tf - 0.4, 0.5)
    if a2 > 0:
        with cam(c, t - tf, dur - tf, (1.1, 1.0)):
            concrete_slab(c, -40, -40, W + 80, H + 80, a2, 31, MODERN, 0)
        tag(c, 'OUR CONCRETE', W / 2, 560, 80, 'cream', 'ink', a2 * prog(t, tf, 0.4), name='black', weight=400)


# =====================================================================================
# CHAPTER 2: The rust inside the walls
# =====================================================================================
def b13(c, t, dur, ctx):
    tn = cue(ctx, dur, 'nineteen billion') - 0.4
    with cam(c, t, dur, (1.0, 1.06), ((0, 0), (0, -10))):
        rows, cols = 4, 6
        for i in range(rows * cols):
            r_, k = divmod(i, cols)
            p = prog(t, 0.3 + i * max(0.05, (dur - 2.0) / (rows * cols)), 0.4, back)
            if p <= 0:
                continue
            x = 230 + k * 300 + (r_ % 2) * 80; y = 580 + r_ * 140
            c.save(); c.translate(x, y); c.scale(p * 0.8, p * 0.8)
            truck(c, 0, 0, 1, clamp(p), t + i)
            c.restore()
        cp = prog(t, 0.4, tn + 1.2, smooth)
        rrect(c, 160, 100, 1600, 320, 30, 'ink', 0.55 * prog(t, 0.1, 0.4))
        tag(c, 'INCREDIBLY STRONG', W / 2, 375, 40, 'amber', 'ink', win(t, 0.3, tn + 0.3))
        text(c, f'{int(19e9 * cp):,}', W / 2, 290, 150, 'black', 400, 'amber', alpha=prog(t, 0.1, 0.4))
        text(c, 'TONS OF CONCRETE · EVERY YEAR', W / 2, 375, 46, 'sans', 800, 'cream', alpha=prog(t, tn + 0.7, 0.5), track=3)
        tag(c, 'one 2013 estimate', 1620, 1030, 32, 'muted', 'ink', prog(t, tn + 1.2, 0.5))


def b14(c, t, dur, ctx):
    t50 = 0.4; t100 = cue(ctx, dur, 'Today the target') - 0.1
    tp = cue(ctx, dur, 'The Pantheon is') - 0.5
    zp = prog(t, tp + 0.2, 1.4, ease_io)
    unit = lerp(6.0, 0.62, zp)
    x0 = 230
    with cam(c, t, dur, (1.0, 1.03)):
        text(c, 'DESIGNED LIFESPAN', W / 2, 150, 64, 'black', 400, 'cream', alpha=prog(t, 0.1, 0.4))
        bars = [(380, 50, prog(t, t50, 0.8), MODERND, '50 yrs', 'mid-1900s'),
                (590, 120, prog(t, t100, 0.8), MODERN, '100–120 yrs', 'today'),
                (800, 1900, prog(t, tp, 1.8, smooth), PAL['amber'], '~1,900 yrs', 'the Pantheon')]
        for k, (y, yrs, p, col, val, lab) in enumerate(bars):
            if p <= 0:
                continue
            L = yrs * unit * p
            if k == 1:
                rrect(c, x0, y - 40, 100 * unit * p, 80, 10, col, 0.6)
            rrect(c, x0, y - 40, L, 80, 10, col, 1)
            text(c, lab, x0, y - 62, 38, 'sans', 700, 'muted' if k < 2 else 'amber', align='left', alpha=clamp(p * 3))
            ex = x0 + L
            if ex < W - 80:
                text(c, val, min(ex + 24, W - 420), y + 18, 52, 'black', 400, 'cream' if k < 2 else 'amber', align='left', alpha=clamp(p * 3))
            else:
                arrow(c, W - 260, y, W - 60, y, 'cream', 0.9, 8, 1, 28)
                pulse_ring(c, W - 60, y, t, 'amber', 10, 50)
        if zp > 0.95:
            tag(c, '…and counting', 1560, 920, 44, 'amber', 'ink', prog(t, tp + 1.7, 0.4))


def beam3d(c, x, y, w, h, d=70, a=1.0, col=MODERN, seed=61, cut=True):
    """Beam (front face at x,y,w,h) with top/side faces. cut=True shows the inner section as a darker window."""
    poly(c, [(x, y), (x + w, y), (x + w + d, y - d * 0.6), (x + d, y - d * 0.6)], shade(col, 1.18), a)
    poly(c, [(x + w, y), (x + w + d, y - d * 0.6), (x + w + d, y + h - d * 0.6), (x + w, y + h)], shade(col, 0.72), a)
    rrect(c, x, y, w, h, 2, col, a)
    c.save(); c.clipRect(skia.Rect(x, y, x + w, y + h))
    speckle(c, x, y, w, h, seed, int(w * h / 500), shade(col, 0.55), a * 0.45, 4)
    c.restore()


def b15(c, t, dur, ctx):
    tr = cue(ctx, dur, 'the steel rebar') - 0.6
    with cam(c, t, dur, (1.0, 1.06), ((0, 0), (-20, 0))):
        x, y, w, h = 260, 430, 1340, 300
        beam3d(c, x, y, w, h, 90)
        tag(c, 'MODERN CONCRETE', W / 2, 260, 52, 'cream', 'ink', prog(t, 0.1, 0.4))
        tp_ = cue(ctx, dur, 'the problem') - 0.2; tu = cue(ctx, dur, 'so useful') - 0.4
        qa = win(t, tp_, tr + 0.4)
        if qa > 0:
            qmark(c, W / 2 + 40, 560, 220 * (0.92 + 0.08 * math.sin(t * 5)), 'red', qa)
            tag(c, 'THE PROBLEM?', W / 2, 860, 56, 'red', 'ink', qa * win(t, tp_, tu), name='black', weight=400)
            tag(c, '…is what makes it so useful', W / 2, 860, 48, 'amber', 'ink', qa * prog(t, tu, 0.4))
        for k, yy in enumerate((y + 70, y + h - 70)):
            p = prog(t, tr + k * 0.25, 1.0, ease_out)
            if p <= 0:
                continue
            off = (1 - p) * (w + 300)
            c.save(); c.clipRect(skia.Rect(x - 40, y - 100, W + 100, y + h + 100))
            rebar_rod(c, x + 30 + off, x + w - 30 + off, yy, 30, 1, STEEL, 'amber', 0.5 + 0.5 * math.sin(t * 3 + k))
            c.restore()
        tag(c, 'STEEL REBAR', W / 2, 870, 64, 'amber', 'ink', prog(t, tr + 1.0, 0.4), name='black', weight=400)
        tag(c, 'hidden inside', W / 2, 950, 38, 'cream', 'ink', prog(t, tr + 1.3, 0.4))


def bent_beam(c, x0, x1, y, h, sag, a=1.0, col=MODERN, seed=7):
    n = 24
    top = [(lerp(x0, x1, k / n), y + sag * math.sin(math.pi * k / n)) for k in range(n + 1)]
    bot = [(px, py + h) for px, py in top[::-1]]
    poly(c, top + bot, col, a)
    c.save(); c.clipPath(path(top + bot), doAntiAlias=True)
    speckle(c, x0, y, x1 - x0, h + sag, seed, 200, shade(col, 0.55), a * 0.45, 4)
    c.restore()
    return top


def b16(c, t, dur, ctx):
    tw_ = cue(ctx, dur, 'but weak') - 0.2
    ts = cue(ctx, dur, 'So we bury') - 0.3
    tl = cue(ctx, dur, 'That lets us') - 0.3
    x0, x1, y, h = 420, 1500, 560, 140
    a1 = win(t, -1, tl + 0.2)
    if a1 > 0:
        with cam(c, t, dur, (1.0, 1.04)):
            phaseB = t > ts
            for sx in (x0 + 40, x1 - 40):
                poly(c, [(sx - 60, 900), (sx + 60, 900), (sx + 30, 720), (sx - 30, 720)], (170, 160, 140), a1)
            if not phaseB:
                wp = prog(t, 0.3, 0.6, ease_in)
                sag = 60 * prog(t, tw_, 0.9, back)
            else:
                wp = prog(t, ts + 0.2, 0.6, ease_in)
                sag = 10 * prog(t, ts + 0.8, 0.4, back)
            yb = y + (700 - y - h) * 0 + 0
            top = bent_beam(c, x0, x1, y + 20, h, sag, a1)
            if phaseB:
                rp = prog(t, ts, 0.7)
                n = 24
                pts = [(lerp(x0 + 30, x1 - 30, k / n), y + 20 + h - 30 + 10 * math.sin(math.pi * k / n) * prog(t, ts + 0.8, 0.4)) for k in range(n + 1)]
                polyline(c, pts, 'amber', a1 * 0.4, 30, rp)
                polyline(c, pts, STEEL, a1, 18, rp)
            # weight
            wy = lerp(-200, y + 20 + sag - 170, wp)
            rrect(c, (x0 + x1) / 2 - 110, wy, 220, 170, 14, (44, 50, 56), a1, shadow=True)
            text(c, '10 t', (x0 + x1) / 2, wy + 110, 64, 'black', 400, 'cream', alpha=a1, shadow=False)
            if not phaseB:
                cp = prog(t, tw_ + 0.4, 0.8)
                mx = (x0 + x1) / 2
                for k in (-1, 0, 1):
                    crack(c, 30 + k, (mx + k * 90, y + 20 + h + sag - 2), (mx + k * 70, y + 20 + h * 0.3 + sag), cp, (30, 30, 32), 6, a1, 1, 6, 0.25)
                # squeezed / pulled arrows
                sp = prog(t, 0.6, 0.5)
                for side in (-1, 1):
                    arrow(c, (x0 + x1) / 2 + side * 380, y - 40, (x0 + x1) / 2 + side * 180, y - 40, 'green', a1 * sp, 8, 1, 26)
                tag(c, 'SQUEEZED: STRONG', x0 + 200, y - 90, 42, 'green', 'ink', a1 * sp)
                pp = prog(t, tw_, 0.5)
                for side in (-1, 1):
                    arrow(c, (x0 + x1) / 2 + side * 200, y + h + 130, (x0 + x1) / 2 + side * 420, y + h + 130, 'red', a1 * pp, 8, 1, 26)
                tag(c, 'PULLED: WEAK', (x0 + x1) / 2, y + h + 210, 42, 'red', 'ink', a1 * pp)
            else:
                tag(c, '+ STEEL = IT HOLDS', (x0 + x1) / 2, y + h + 200, 52, 'amber', 'ink', a1 * prog(t, ts + 1.0, 0.4), name='black', weight=400)
                check(c, (x0 + x1) / 2, y + h + 300, 70, 'green', a1, prog(t, ts + 1.2, 0.4))
    a2 = win(t, tl, dur + 1)
    if a2 > 0:
        with cam(c, t - tl, dur - tl, (1.0, 1.05)):
            items = [('skyscrapers', 'SKYSCRAPERS'), ('long bridges', 'LONG BRIDGES'), ('flat floors', 'HUGE FLAT FLOORS')]
            text(c, 'STEEL LETS US BUILD', W / 2, 160, 70, 'black', 400, 'cream', alpha=prog(t, tl, 0.4), reveal=prog(t, tl, 0.8))
            for k, (ph, lab) in enumerate(items):
                p = prog(t, min(cue(ctx, dur, ph) - 0.3, tl + 0.4 + k * 0.7), 0.5, back)
                if p <= 0:
                    continue
                x = 400 + k * 560; by = 800
                c.save(); c.translate(x, by); c.scale(p, p)
                col = (150, 200, 210)
                if k == 0:
                    rrect(c, -80, -520, 160, 520, 6, col, a2)
                    for fl in range(16):
                        c.drawLine(-80, -500 + fl * 31, 80, -500 + fl * 31, P('bg2', a2 * 0.6, stroke=3))
                    c.drawLine(0, -520, 0, -600, P(col, a2, stroke=6))
                elif k == 1:
                    rrect(c, -250, -160, 500, 24, 4, col, a2)
                    for px in (-170, 170):
                        rrect(c, px - 14, -400, 28, 400, 4, col, a2)
                        for j in range(4):
                            for sd in (-1, 1):
                                c.drawLine(px, -390 + j * 20, px + sd * (30 + j * 26), -150, P(col, a2 * 0.7, stroke=3))
                else:
                    for j in range(4):
                        rrect(c, -230, -110 * j - 40, 460, 18, 3, col, a2)
                    for px in (-220, 220):
                        rrect(c, px - 10, -370, 20, 340, 3, col, a2)
                c.restore()
                text(c, lab, x, 900, 50, 'black', 400, 'cream', alpha=clamp(p))


def section_block(c, a=1.0, x=560, y=240, w=800, h=760, seed=71):
    rrect(c, x, y, w, h, 8, MODERN, a, shadow=True)
    c.save(); c.clipRect(skia.Rect(x, y, x + w, y + h))
    rubble(c, x, y, w, h, seed, 40, ((126, 132, 136), (170, 174, 176), (110, 116, 120)), a * 0.9, 12, 30)
    speckle(c, x, y, w, h, seed, 500, (90, 96, 100), a * 0.5, 3)
    c.restore()
    return x, y, w, h


def rebar_xs(c, x, y, r, a=1.0, rust=0.0, swell=0.0):
    """Rebar cross-section; rust ring grows to swell*r beyond the bar."""
    if swell > 0:
        rr = r * (1 + swell)
        pts = []
        for k in range(40):
            ang = k * math.pi / 20
            pts.append((x + math.cos(ang) * rr * (0.94 + 0.08 * math.sin(k * 3.3)), y + math.sin(ang) * rr * (0.94 + 0.08 * math.sin(k * 2.1))))
        poly(c, pts, RUST, a)
        speckle(c, x - rr, y - rr, rr * 2, rr * 2, 4, 60, RUSTD, a * 0.8, 4)
    circle(c, x, y, r, lerp_col(STEEL, RUSTD, rust * 0.7), a)
    for k in range(10):
        ang = k * math.pi / 5
        circle(c, x + math.cos(ang) * r, y + math.sin(ang) * r, r * 0.12, lerp_col(STEEL, RUSTD, rust * 0.7), a)
    circle(c, x - r * 0.3, y - r * 0.3, r * 0.25, (150, 160, 170), a * 0.5 * (1 - rust))
    if rust > 0:
        r_ = rng(12)
        for k in range(9):
            ang = r_.random() * 6.28; d = r_.random() * r * 0.85
            circle(c, x + math.cos(ang) * d, y + math.sin(ang) * d, r * 0.18 * clamp(rust * 1.5 - r_.random() * 0.5), RUST, a)


def b17(c, t, dur, ctx):
    tc = cue(ctx, dur, 'carbon dioxide') - 0.3; tb = cue(ctx, dur, 'the protection breaks') - 0.2; tr = cue(ctx, dur, 'starts to rust') - 0.3
    with cam(c, t, dur, (1.0, 1.07), ((0, 0), (0, 20))):
        x, y, w, h = section_block(c)
        text(c, 'AIR · ROAD SALT · SEA', W / 2, y - 120, 40, 'sans', 800, 'muted', alpha=prog(t, tc, 0.4), track=3)
        tag(c, 'FRESH CONCRETE: ALKALINE', W / 2, y - 120, 44, 'cream', 'ink', win(t, 0.3, tc + 0.2))
        rx, ry, r = W / 2, y + h - 230, 80
        shield = 1 - prog(t, tb, 1.0)
        if shield > 0:
            fl = 0.6 + 0.4 * math.sin(t * 9) if t > tb - 0.6 else 0.85 + 0.15 * math.sin(t * 3)
            circle(c, rx, ry, r + 34, (120, 255, 200), shield * fl * 0.9, stroke=10)
            glow(c, rx, ry, r + 80, (120, 255, 200), 0.35 * shield * fl)
            tag(c, 'alkaline shield', rx + 170, ry - 110, 38, (150, 255, 210), 'ink', shield * prog(t, 0.4, 0.5), align='left')
        rebar_xs(c, rx, ry, r, 1, rust=prog(t, tr, 1.6))
        # intruding particles
        pp = prog(t, tc, (tb - tc) + 0.6, lin)
        if pp > 0:
            r_ = rng(17).random((26, 3))
            for k, (u, v, s) in enumerate(r_):
                f = clamp(pp * 1.4 - v * 0.4)
                if f <= 0:
                    continue
                sx = x + 60 + u * (w - 120)
                px = lerp(sx, lerp(sx, rx + (u - 0.5) * 220, 0.8), f) + math.sin(t * 2 + k) * 12
                py = lerp(y - 20, ry - 60 - s * 60, f)
                isCl = k % 2
                circle(c, px, py, 16, (130, 230, 120) if isCl else (210, 214, 220), 0.95)
                if k < 4:
                    text(c, 'salt' if isCl else 'CO2', px, py - 26, 28, 'sans', 800, 'cream', alpha=0.95)
        tag(c, 'RUST BEGINS', rx, ry + 170, 60, RUST, 'ink', prog(t, tr + 0.6, 0.4), name='black', weight=400)


def b18(c, t, dur, ctx):
    tsw = cue(ctx, dur, 'So the bar swells') - 0.3
    tro = cue(ctx, dur, 'like a root') - 0.3
    tcr = cue(ctx, dur, 'and cracks the') - 0.6
    with cam(c, t, dur, (1.0, 1.05)):
        x, y, w, h = section_block(c)
        rx, ry, r = W / 2, y + h - 230, 80
        sw = lerp(0.15, 1.4, prog(t, 0.3, max(1.0, tcr - 0.3), smooth))
        cp = prog(t, tcr, 1.0, ease_in)
        if cp > 0:
            for k, (ex, ey) in enumerate(((rx - 40, y), (x, ry - 60), (x + w, ry - 40), (rx + 180, y), (x + 200, y + h))):
                crack(c, 80 + k, (rx, ry), (ex, ey), cp, (24, 24, 26), 7, 1, 2, 8, 0.25, glowc=RUST)
        # spalled chunk popping off the top
        if cp >= 1:
            sp = prog(t, tcr + 1.0, 1.2, ease_in)
            chunk = [(rx - 160, y), (rx + 120, y), (rx + 80, y + 120), (rx - 40, y + 160), (rx - 120, y + 90)]
            c.drawPath(path(chunk), P('bg2', 1))
            c.save(); c.translate(-sp * 120, -sp * 260 + sp * sp * 500); c.rotate(-sp * 40)
            poly(c, chunk, MODERN, 1)
            speckle(c, rx - 160, y, 280, 160, 5, 60, (90, 96, 100), 0.5, 3)
            c.restore()
        rebar_xs(c, rx, ry, r, 1, rust=1, swell=sw)
        text(c, 'RUST TAKES *SEVERAL TIMES* MORE SPACE', W / 2, 160, 64, 'black', 400, 'cream', alpha=prog(t, 0.2, 0.4), maxw=1700)
        ip = prog(t, tro, 0.5, back)
        if ip > 0:
            c.save(); c.translate(1640, 760); c.scale(ip, ip)
            rrect(c, -190, -170, 380, 340, 20, 'ink', 0.8)
            poly(c, [(-170, 40), (-10, 40), (0, -30), (-170, -10)], MODERN, 1)
            poly(c, [(10, -40), (170, -20), (170, 40), (20, 40)], MODERN, 1)
            bezier(c, [(-60, 150), (-20, 60), (10, 0), (20, -90)], WOODD, 1, 22)
            bezier(c, [(-20, 60), (40, 80), (80, 120), (120, 150)], WOODD, 1, 12)
            c.drawRect(skia.Rect(-170, 40, 170, 150), P((80, 60, 40), 0.8))
            c.restore()
            tag(c, 'like a root', 1640, 990, 36, 'cream', 'ink', clamp(ip))


def loop_diagram(c, t, cx, cy, R, a=1.0, ang=0.0, speed=1.0, freeze=0.0):
    nodes = ['WATER IN', 'RUST', 'SWELLING', 'CRACKS']
    for k in range(4):
        a0 = -90 + k * 90 + 18; sweep = 54
        pa = skia.Path(); pa.addArc(skia.Rect(cx - R, cy - R, cx + R, cy + R), a0, sweep)
        c.drawPath(pa, P('amber', a * 0.8, stroke=8))
        ae = math.radians(a0 + sweep)
        ex, ey = cx + math.cos(ae) * R, cy + math.sin(ae) * R
        arrow(c, ex - math.sin(ae) * -1, ey, ex + -math.sin(ae) * 6, ey + math.cos(ae) * 6, 'amber', a * 0.8, 8, 1, 26)
    for k, lab in enumerate(nodes):
        ae = math.radians(-90 + k * 90)
        x, y = cx + math.cos(ae) * R, cy + math.sin(ae) * R
        hot = clamp(1 - abs(((ang / (2 * math.pi) * 4 - k) % 4) - 0) / 0.6) if freeze < 0.5 else 0
        hot = max(hot, clamp(1 - abs(((ang / (2 * math.pi) * 4 - k) % 4) - 4) / 0.6) if freeze < 0.5 else 0)
        f = font('black', 44, 400); w = tw(lab, f)
        rrect(c, x - w / 2 - 26, y - 46, w + 52, 84, 20, lerp_col((30, 50, 52), RUST, hot), a, shadow=True)
        text(c, lab, x, y + 16, 44, 'black', 400, 'cream', alpha=a, shadow=False)
    dx, dy = cx + math.cos(ang - math.pi / 2) * R, cy + math.sin(ang - math.pi / 2) * R
    glow(c, dx, dy, 60, 'amber', a * 0.8)
    circle(c, dx, dy, 14, 'cream', a)


def b19(c, t, dur, ctx):
    tr = cue(ctx, dur, 'The Romans never') - 0.2
    tn = cue(ctx, dur, 'no steel to rust') - 0.2
    th = cue(ctx, dur, "But that's only") - 0.2
    ts = cue(ctx, dur, 'gotten stronger') - 0.6
    tf = min(t, tr)
    ang = tf * 1.2 + tf * tf * 0.12
    mv = prog(t, tr, 1.0, ease_io)
    with cam(c, t, dur, (1.0, 1.04)):
        la = lerp(1.0, 0.35, mv)
        c.save(); c.translate(lerp(0, -420, mv), 0); c.scale(1, 1)
        loop_diagram(c, t, 960, 560, lerp(300, 240, mv), la, ang, freeze=mv)
        text(c, 'FEEDBACK LOOP', 960, 575, 40, 'sans', 800, 'muted', alpha=la * (1 - mv), track=4)
        c.restore()
        if mv > 0:
            bx = lerp(W + 300, 1180, mv)
            sea(c, 820, t, mv, (30, 84, 104), (6, 30, 44), 8, x0=900, hla=0.35)
            roman_block(c, bx, 940, 480, 380, mv, glowa=0.4 + 0.5 * prog(t, ts, 0.6), col=(64, 92, 98))
            np_ = prog(t, tn, 0.5)
            if np_ > 0:
                c.save(); c.translate(bx + 240, 700); c.rotate(-20)
                rebar_rod(c, -140, 140, 0, 32, np_, rust=0.6)
                c.restore()
                cross(c, bx + 240, 700, 150, 'red', np_, prog(t, tn + 0.3, 0.4))
            tag(c, 'NO STEEL TO RUST', bx + 240, 470, 44, 'cream', 'ink', np_ * win(t, tn, th + 0.3))
            tag(c, 'HALF THE STORY', bx + 240, 470, 44, 'cream', 'ink', win(t, th, ts + 0.2))
            sp = prog(t, ts, 0.4, back)
            if sp > 0:
                c.save(); c.translate(bx + 240, 420); c.scale(sp, sp)
                text(c, 'STRONGER?', 0, 0, 110, 'black', 400, 'amber')
                c.restore()


# =====================================================================================
# CHAPTER 3: The powder from the volcano
# =====================================================================================
def blur_text(c, s, x, y, size, col, a, blur):
    f = font('black', size, 400); w = tw(s, f)
    c.drawString(s, x - w / 2, y, f, P(col, a, blur=blur) if blur > 0.5 else P(col, a))


def ingredient(c, kind, x, y, s=1.0, a=1.0, blur=0.0, t=0):
    c.save(); c.translate(x, y); c.scale(s, s)
    if kind == 'lime':
        heap(c, 0, 60, 230, 120, a, 3, (236, 232, 220), 0, 60)
    elif kind == 'ash':
        heap(c, 0, 60, 230, 120, a, 4, (96, 90, 92), 0.0, 120)
        if blur > 0:
            glow(c, 0, 20, 160, 'cream', a * blur * 0.6)
            circle(c, 0, 20, 140, (40, 60, 64), a * blur * 0.9)
            qmark(c, 0, 10, 140, 'cream', a * blur)
    elif kind == 'rock':
        rubble(c, -120, -20, 240, 80, 9, 9, (ROMAND, (170, 152, 120), (120, 104, 84)), a, 22, 40)
    c.restore()


def recipe_row(c, t, x, y, a, labels, kinds, blur_mid=0.0, s=1.0, gap=420, label_size=50):
    n = len(kinds)
    for k in range(n):
        xx = x + (k - (n - 1) / 2) * gap * s
        ingredient(c, kinds[k], xx, y, s, a, blur_mid if k == 1 else 0, t)
        lab = labels[k]
        if k == 1 and blur_mid > 0.02:
            blur_text(c, '???' if blur_mid > 0.5 else lab, xx, y + 160 * s, label_size * s, 'cream', a, 14 * blur_mid)
        else:
            text(c, lab, xx, y + 160 * s, label_size * s, 'black', 400, 'cream', alpha=a)
        if k < n - 1:
            text(c, '+', xx + gap * s / 2, y + 40 * s, 90 * s, 'black', 400, 'amber', alpha=a)


def b20(c, t, dur, ctx):
    tl = cue(ctx, dur, 'a mortar of lime') - 0.2; tsp = cue(ctx, dur, 'something special') - 0.2; tr = cue(ctx, dur, 'chunks of rock') - 0.3
    with cam(c, t, dur, (1.0, 1.05)):
        up = prog(t, 0.0, 0.8, ease_out)
        scroll_sheet(c, 360, 120, 1200, 250, 1, up)
        text(c, 'OPUS CAEMENTICIUM', W / 2, 275, 92, 'serif', 400, (70, 40, 20), alpha=up, shadow=False, reveal=prog(t, 0.4, 1.6, smooth), track=4)
        a = prog(t, tl, 0.5)
        if a > 0:
            n_vis = 1 + (t > tsp) + (t > tr)
            kinds = ['lime', 'ash', 'rock'][:n_vis]
            labels = ['LIME', 'VOLCANIC ASH', 'ROCK CHUNKS'][:n_vis]
            for k in range(n_vis):
                pk = prog(t, [tl, tsp, tr][k], 0.5, back)
                xx = W / 2 + (k - 1) * 460
                c.save(); c.translate(xx, 720); c.scale(pk, pk); c.translate(-xx, -720)
                ingredient(c, ['lime', 'ash', 'rock'][k], xx, 680, 1, a, 1.0 if k == 1 else 0, t)
                if k == 1:
                    blur_text(c, '???', xx, 860, 56, 'cream', a, 12)
                else:
                    text(c, labels[k], xx, 860, 56, 'black', 400, 'cream', alpha=a)
                c.restore()
                if k > 0:
                    text(c, '+', W / 2 + (k - 1.5) * 460, 720, 100, 'black', 400, 'amber', alpha=pk)


def b21(c, t, dur, ctx):
    tz = cue(ctx, dur, 'Bay of Naples') - 0.6
    tp = cue(ctx, dur, 'Pozzuoli') - 0.3
    ta = cue(ctx, dur, 'volcanic ash') - 0.2
    tpu = cue(ctx, dur, 'pulvis') - 0.3
    tpo = cue(ctx, dur, 'pozzolana') - 0.4
    zp = prog(t, tz, 2.2, ease_io)
    s = lerp(8.5, 30.0, zp) * (1 + 0.03 * t / dur)
    cxs, cys = geo(*kf(t, [(0, (12.6, 41.9)), (tz, (12.6, 41.9)), (tz + 2.2, (14.15, 40.95))]))
    to = wmap(c, cxs, cys, s, 1, hl={'it': (64, 132, 118)})
    if zp < 0.5:
        text(c, 'ITALY', *gto(to, 11.2, 43.6), 80 * (1 - zp), 'serif', 400, 'cream', alpha=1 - zp * 2)
    vx, vy = gto(to, *VESU); fx, fy = gto(to, 14.14, 40.85)
    gp = prog(t, tz + 1.4, 0.8)
    for (x, y, lab) in ((vx, vy, 'Vesuvius'), (fx, fy, 'Campi Flegrei')):
        glow(c, x, y, 160 * gp, 'amber', 0.55 * gp * (0.8 + 0.2 * math.sin(t * 3)))
    if gp > 0:
        volcano(c, vx + 30, vy - 10, 130, 80, gp, t, 0.8, glowa=0.7)
        tag(c, 'Vesuvius', vx + 120, vy + 70, 38, 'cream', 'ink', gp, align='left')
        tag(c, 'Campi Flegrei', fx - 30, fy - 110, 38, 'amber', 'ink', gp, align='right')
    px, py = gto(to, *POZZ)
    pin(c, px, py, t, 'POZZUOLI', 1, tp, side='left', size=46)
    # recipe card
    cp = prog(t, 0.3, 0.6, ease_out)
    if cp > 0:
        y0 = lerp(H + 200, 880, cp)
        rrect(c, 360, y0 - 90, 1200, 200, 26, 'ink', 0.82, shadow=True)
        bl = 1 - prog(t, ta, 0.8)
        text(c, 'LIME  +', 560, y0 + 34, 56, 'black', 400, 'cream', alpha=1, shadow=False)
        blur_text(c, 'VOLCANIC ASH' if bl < 0.6 else '???????', 960, y0 + 34, 60, 'amber', 1, 16 * bl)
        text(c, '+  ROCK', 1370, y0 + 34, 56, 'black', 400, 'cream', alpha=1, shadow=False)
    tag(c, '"pulvis" = dust', 1500, 170, 52, 'cream', 'ink', win(t, tpu, tpo + 0.1))
    tag(c, 'POZZOLANA', 1500, 170, 64, 'amber', 'ink', prog(t, tpo, 0.4), name='black', weight=400)


def b22(c, t, dur, ctx):
    tq = cue(ctx, dur, "'There is") - 0.2
    with cam(c, t, dur, (1.0, 1.05), ((0, 10), (0, -10))):
        up = prog(t, 0.2, 1.2, ease_io)
        r = scroll_sheet(c, 260, 220, 1400, 560, 1, up)
        c.save(); c.clipRect(r)
        ta = 1 - prog(t, tq - 0.4, 0.4)
        tag(c, 'VITRUVIUS · ON ARCHITECTURE', W / 2, 310, 40, 'cream', (70, 40, 20), prog(t, tq - 0.2, 0.5) * up, bga=0.85)
        text(c, 'ON ARCHITECTURE', W / 2, 520, 110, 'serif', 400, (70, 40, 20), alpha=ta * prog(t, 0.8, 0.6), shadow=False)
        text(c, 'Vitruvius · c. 2,000 years ago', W / 2, 610, 44, 'hand', 700, (110, 70, 40), alpha=ta * prog(t, 1.2, 0.6), shadow=False)
        q = '\u201CThere is also a kind of powder which from natural causes produces *astonishing results.\u201D*'
        rp = prog(t, tq, max(2.0, dur - tq - 1.5), lin)
        text(c, q, W / 2, 440, 72, 'hand', 700, (60, 34, 18), accent=(190, 90, 20), alpha=1, shadow=False, maxw=1200, reveal=rp, lh=1.25)
        c.restore()
        # quill follows the writing
        if 0 < rp < 1:
            ln = int(rp * 3)
            quill(c, 420 + (rp * 3 % 1) * 1080, 440 + ln * 90, 1.0, 1, t)
        text(c, '\u2014 Vitruvius, On Architecture, Book 2', W / 2, 870, 40, 'sans', 700, 'muted', alpha=prog(t, tq + 2.5, 0.5))


def formwork(c, x, y, w, h, a=1.0, fill=0.0, hard=0.0, seed=5, rot_=0.0):
    """Wooden box with concrete filling to `fill` (0..1); hard turns the fill to stone."""
    if fill > 0:
        fh = h * clamp(fill)
        col = lerp_col((120, 118, 116), ROMAN, hard)
        c.drawRect(skia.Rect(x + 12, y + h - fh, x + w - 12, y + h - 4), P(col, a))
        if hard > 0:
            c.save(); c.clipRect(skia.Rect(x + 12, y + h - fh, x + w - 12, y + h - 4))
            rubble(c, x, y, w, h, seed, 20, (ROMAND, (170, 152, 120), (120, 104, 84)), a * hard, 10, 24)
            c.restore()
    wa = a * (1 - rot_)
    for k in range(int(h / 34)):
        rrect(c, x, y + k * 34, 16, 30, 3, WOOD, wa); rrect(c, x + w - 16, y + k * 34, 16, 30, 3, WOOD, wa)
    rrect(c, x - 6, y - 10, 28, h + 10, 4, WOODD, wa); rrect(c, x + w - 22, y - 10, 28, h + 10, 4, WOODD, wa)
    rrect(c, x - 10, y + h - 8, w + 20, 16, 4, WOODD, wa)


def b23(c, t, dur, ctx):
    tw_ = cue(ctx, dur, 'sets hard') - 0.3
    tu = cue(ctx, dur, 'even underwater')
    with cam(c, t, dur, (1.0, 1.05), ((0, 0), (0, -10))):
        sea(c, 520, t, 1, (30, 110, 140), (8, 40, 60), 10, hla=0.3)
        seabed(c, 940)
        x, w, h = 760, 400, 400
        drop = prog(t, 0.2, 1.2, ease_out)
        y = lerp(-500, 940 - h, drop)
        fill = prog(t, 1.4, max(1.5, tw_ - 1.4), smooth)
        hard = prog(t, tw_, 1.2, smooth)
        if 0 < fill < 1:
            for k, (col, ox) in enumerate((((90, 86, 88), -60), ((240, 236, 226), 0), ((150, 132, 104), 60))):
                yy = 940 - h * fill
                c.drawLine(x + w / 2 + ox, -50, x + w / 2 + ox, yy, P(col, 0.95, stroke=24))
                for j in range(6):
                    ph = (t * 2 + j / 6) % 1
                    circle(c, x + w / 2 + ox + math.sin(j * 3) * 10, lerp(-50, yy, ph), 9, col, 1)
            for k, (lab, ox) in enumerate((('ASH', -60), ('LIME', 0), ('RUBBLE', 60))):
                tag(c, lab, x + w / 2 + ox * 4.2, 120 + k * 0, 40, 'cream', 'ink', prog(t, 1.4 + k * 0.3, 0.4) * (1 - prog(t, tw_, 0.5)))
        formwork(c, x, y, w, h, 1, fill, hard)
        bubbles(c, t, x + w / 2, 900, 0.8 * (1 - hard), 8, 300, 360, 2)
        sea(c, 520, t * 1.1 + 1, 0.25, (60, 160, 200), (8, 40, 60), 10, hla=0.0, depth=600)
        sp = prog(t, tw_ + 0.6, 0.4, back)
        if sp > 0:
            stamp(c, 'SETS UNDERWATER', W / 2, 220, t, tw_ + 0.6, 66, 'amber', -4)
        tag(c, 'in piers built right into the sea', W / 2, 1030, 40, 'cream', 'ink', prog(t, tu + 0.8, 0.5))


MED_ROUTE = [(14.1, 40.78), (14.2, 40.45), (15.3, 39.4), (15.55, 38.45), (15.62, 38.15), (16.3, 37.6), (20.5, 36.4), (22.6, 35.75), (24.5, 34.65), (28.5, 33.6), (32.5, 32.8), (34.82, 32.5)]


def roman_ship(c, x, y, s=1.0, a=1.0, t=0, dir=1, load=True):
    bob = math.sin(t * 2.2 + x * 0.02) * 3
    c.save(); c.translate(x, y + bob); c.scale(dir * s, s)
    pa = skia.Path(); pa.moveTo(-60, -10); pa.lineTo(60, -10); pa.quadTo(70, -30, 78, -36); pa.lineTo(48, 14); pa.lineTo(-48, 14); pa.quadTo(-64, 4, -60, -10); pa.close()
    c.drawPath(pa, P(WOOD, a))
    c.drawLine(0, -10, 0, -90, P(WOODD, a, stroke=4))
    poly(c, [(-36, -86), (36, -86), (32, -30), (-32, -30)], (240, 230, 205), a)
    if load:
        for k in range(3):
            c.drawOval(skia.Rect(-46 + k * 26, -26, -26 + k * 26, -8), P((96, 90, 92), a))
    c.restore()


def b24(c, t, dur, ctx):
    th = cue(ctx, dur, "King Herod") - 0.3
    tsh = cue(ctx, dur, 'And they shipped') - 0.4
    s = 7.6 * (1 + 0.04 * t / dur)
    cxs, cys = geo(24.6, 36.6)
    to = wmap(c, cxs, cys, s, 1, hl={'it': (64, 132, 118), 'il': (230, 160, 40)})
    pts = [gto(to, *q) for q in MED_ROUTE]
    rp = prog(t, tsh, max(2.5, dur - tsh - 2.0), smooth)
    px, py = pts[0]; cx_, cy_ = pts[-1]
    pin(c, px, py, t, 'POZZUOLI', 1, 0.3, side='left', size=40)
    pin(c, cx_, cy_, t, 'CAESAREA', 1, th, side='left', size=40)
    tag(c, "King Herod's great harbor", cx_ - 60, cy_ + 90, 34, 'amber', 'ink', prog(t, th + 0.4, 0.5), align='right')
    if rp > 0:
        polyline(c, pts, 'cream', 0.9, 5, rp, dash=[16, 12])
        for k in range(4):
            q = rp * 1.25 - k * 0.08
            if q > 0:
                x, y = mover(pts, min(q, 1.0 - k * 0.025))
                roman_ship(c, x, y - 10, 0.8, 1, t + k)
    text(c, 'ISRAEL', *gto(to, 36.5, 31.2), 36, 'sans', 800, 'cream', alpha=prog(t, th, 0.5), track=3)
    sa = win(t, 0.4, th + 0.4)
    if sa > 0:
        for k in range(5):
            q = prog(t, 0.5 + k * 0.25, 0.4, back)
            c.drawOval(skia.Rect(px + 30 + k * 46 - 22, py + 60 - 14 * q, px + 30 + k * 46 + 22, py + 60 + 16), P((110, 104, 106), sa * clamp(q)))
        tag(c, "the Romans weren't shy", px + 140, py + 140, 40, 'cream', 'ink', sa * prog(t, 0.8, 0.4))
    ha = win(t, th + 0.6, tsh + 1.8)
    if ha > 0:
        ix, iy, iw, ih = 1180, 110, 640, 420
        rrect(c, ix, iy, iw, ih, 26, (12, 54, 70), 0.92 * ha, shadow=True)
        rrect(c, ix, iy, iw, ih, 26, None, ha, stroke=('amber', 4))
        c.save(); c.clipRect(skia.Rect(ix, iy, ix + iw, iy + ih))
        c.drawRect(skia.Rect(ix + iw - 120, iy, ix + iw, iy + ih), P((200, 170, 120), ha))
        hp = prog(t, th + 0.8, 2.2, smooth)
        arm1 = [(ix + iw - 120, iy + 90), (ix + 330, iy + 70), (ix + 210, iy + 170), (ix + 230, iy + 250)]
        arm2 = [(ix + iw - 120, iy + 340), (ix + 330, iy + 330), (ix + 260, iy + 290)]
        polyline(c, arm1, ROMAN, ha, 30, hp); polyline(c, arm2, ROMAN, ha, 30, hp)
        for k in range(3):
            roman_ship(c, ix + 380 + k * 40, iy + 210 + (k % 2) * 30, 0.55, ha * prog(t, th + 2.4, 0.5), t + k)
        c.restore()
        text(c, 'ARTIFICIAL HARBOR', ix + iw / 2, iy + ih + 50, 40, 'black', 400, 'amber', alpha=ha)
    text(c, 'MEDITERRANEAN SEA', *gto(to, 19.0, 34.0), 40, 'serif', 400, 'muted', alpha=prog(t, 0.3, 0.5))
    cp = prog(t, tsh + 1.5, 0.5)
    if cp > 0:
        rrect(c, 400, 40, 1120, 120, 24, 'ink', 0.8 * cp, shadow=True)
        text(c, 'TENS OF THOUSANDS OF TONS OF ASH', W / 2, 120, 46, 'black', 400, 'amber', alpha=cp, shadow=False, maxw=1100)


def rowboat(c, x, y, s=1.0, a=1.0, t=0):
    c.save(); c.translate(x, y + math.sin(t * 2) * 3); c.scale(s, s)
    pa = skia.Path(); pa.moveTo(-90, -12); pa.lineTo(90, -12); pa.quadTo(80, 14, 60, 18); pa.lineTo(-60, 18); pa.quadTo(-80, 14, -90, -12); pa.close()
    c.drawPath(pa, P(WOOD, a))
    for k in range(3):
        xx = -50 + k * 50
        person(c, xx, -10, 50, (30, 40, 44), a)
        ang = math.sin(t * 3 + k) * 0.5
        c.drawLine(xx, -24, xx - 50 * math.cos(ang), 30 + 10 * math.sin(ang), P(WOODD, a, stroke=4))
    c.restore()


def b25(c, t, dur, ctx):
    tt = cue(ctx, dur, 'towed them') - 0.3
    tf = cue(ctx, dur, 'and filled') - 0.2
    tn = cue(ctx, dur, 'Some of those') - 0.4
    sea_y = 330
    nowp = prog(t, tn, 0.6)
    with cam(c, t, dur, (1.0, 1.04)):
        sea(c, sea_y, t, 1, (30, 110, 140), (8, 36, 54), 9, hla=0.3, depth=700)
        seabed(c, 950, 1, lerp_col((40, 58, 54), (50, 70, 60), nowp))
        w, h = 360, 300
        tow = prog(t, tt - 1.0, 2.2, ease_io)
        bx = lerp(-400, 780, tow)
        sink = prog(t, tt + 1.4, 1.4, ease_io)
        by = lerp(sea_y - 60, 950 - h, sink)
        if sink < 0.3:
            rowboat(c, bx + w + 260 - sink * 400, sea_y - 8, 1.1, 1 - sink * 3, t)
            c.drawLine(bx + w, by + 30, bx + w + 180 - sink * 400, sea_y - 8, P((215, 180, 120), 1 - sink * 3, stroke=4))
        fill = prog(t, tf + 0.3, 1.8, smooth)
        if 0 < fill < 1:
            c.drawLine(bx + w / 2, sea_y - 40, bx + w / 2, by + h - h * fill, P((120, 118, 116), 0.9, stroke=30))
        formwork(c, bx, by, w, h, 1, fill, nowp, rot_=nowp * 0.85)
        if nowp > 0:
            r = rng(4)
            for k in range(14):
                xx = bx + 20 + r.random() * (w - 40); yy = by + 10 + r.random() * 40
                circle(c, xx, yy, 6 + 8 * r.random(), (120, 170, 120), nowp * 0.8)
            for k in range(5):
                xx = 200 + k * 380
                bezier(c, [(xx, 950), (xx - 20, 870), (xx + 20, 820), (xx + math.sin(t + k) * 20, 760)], (70, 140, 90), nowp, 10)
        for k in range(4):
            fx = (k * 600 + t * (60 + k * 25)) % (W + 400) - 200
            fish(c, fx, 520 + k * 90, 1.1, 1, ((240, 180, 90), (120, 200, 220), (240, 140, 120), (250, 220, 120))[k], 1, t + k)
        tag(c, 'WOODEN FRAMES', 1500, 130, 44, 'cream', 'ink', win(t, 0.3, tn))
        sp = prog(t, tn, 0.4, back)
        if sp > 0:
            c.save(); c.translate(1500, 170); c.scale(sp, sp)
            rrect(c, -220, -70, 440, 120, 20, 'amber', 0.95)
            text(c, 'TODAY', 0, 20, 70, 'black', 400, INK, shadow=False)
            c.restore()
            flash(c, t, tn, 0.4)
            tag(c, 'still on the sea floor', bx + w / 2, by - 40, 40, 'cream', 'ink', prog(t, tn + 0.6, 0.5))


def castle(c, x, by, s=1.0, a=1.0, col=(20, 40, 44)):
    c.save(); c.translate(x, by); c.scale(s, s)
    rrect(c, -90, -120, 180, 120, 0, col, a)
    for k in (-90, 50):
        rrect(c, k, -200, 40, 200, 0, col, a)
        for j in range(3):
            rrect(c, k + j * 14, -214, 10, 16, 0, col, a)
    for j in range(6):
        rrect(c, -90 + j * 32, -134, 18, 16, 0, col, a)
    pa = skia.Path(); pa.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-20, -60, 40, 60), 20, 20)); c.drawPath(pa, P(shade(col, 2.0), a * 0.5))
    c.restore()


def b26(c, t, dur, ctx):
    tnq = cue(ctx, dur, 'Not quite') - 0.3
    tf = cue(ctx, dur, 'Once the Western') - 0.4
    with cam(c, t, dur, (1.0, 1.04)):
        r = scroll_sheet(c, 160, 110, 860, 360, 1, 1)
        fade = prog(t, tnq, 2.0)
        for k in range(5):
            y = 190 + k * 58
            L = [600, 680, 520, 640, 420][k]
            lp = clamp(prog(t, 0.1, 1.0) * 5 - k)
            rrect(c, 230, y - 18, L * lp, 18, 6, (90, 60, 34), (1 - fade) * 0.8)
            if fade > 0:
                line(c, 230, y, 230 + L, y, (90, 60, 34), fade * 0.5, 3, dash=[16, 14])
                qmark(c, 230 + L + 40, y - 10, 50, (190, 90, 20), fade * clamp(fade * 5 - k))
        tag(c, 'general instructions only', 590, 520, 38, 'cream', 'ink', prog(t, tnq + 0.8, 0.5))
        # quality meter
        qv = lerp(0.92, 0.3, prog(t, tf + 0.8, max(1.5, dur - tf - 1.5), smooth))
        mx, my, mh = 1600, 120, 380
        rrect(c, mx - 50, my, 100, mh, 20, 'ink', 0.7)
        col = lerp_col('red', 'green', qv)
        rrect(c, mx - 36, my + 14 + (mh - 28) * (1 - qv), 72, (mh - 28) * qv, 14, col, 1)
        text(c, 'MORTAR QUALITY', mx, my + mh + 50, 32, 'sans', 800, 'cream', track=2)
        # timeline
        tp = prog(t, tf, max(2.0, dur - tf - 0.8), smooth)
        x0, x1, yb = 160, 1760, 900
        X = lambda yr: lerp(x0, x1, (yr - 100) / 1400)
        line(c, x0, yb, x1, yb, 'muted', prog(t, tf - 0.4, 0.4), 5)
        yr = lerp(100, 1500, tp)
        if tp > 0:
            line(c, x0, yb, X(yr), yb, 'amber', 1, 8)
            circle(c, X(yr), yb, 14, 'amber', 1)
            for y_, lab in ((100, 'AD 100'), (476, '476'), (1000, '1000'), (1500, '1500')):
                text(c, lab, X(y_), yb + 52, 32, 'sans', 700, 'cream' if y_ == 476 else 'muted', alpha=prog(t, tf - 0.4, 0.4))
            if yr > 476:
                tag(c, 'Fall of the Western Empire', X(476), yb - 250, 36, 'amber', 'ink', prog(t, tf + 0.4, 0.4))
                line(c, X(476), yb - 230, X(476), yb, 'amber', prog(t, tf + 0.4, 0.4), 3, dash=[10, 8])
            for k, y_ in enumerate((650, 850, 1050, 1250, 1400)):
                if yr > y_:
                    p = prog(yr, y_, 80, back)
                    castle(c, X(y_), yb - 10, 0.7 * p, clamp(p), (70, 120, 118))


def b27(c, t, dur, ctx):
    tq = cue(ctx, dur, "'The recipe") - 0.1
    with cam(c, t, dur, (1.0, 1.05), ((0, 0), (-20, 0))):
        glow(c, 440, 600, 420, 'amber', 0.15)
        scientist(c, 440, 980, 640, prog(t, 0.0, 0.5), hold='core', t=t)
        tag(c, 'Marie Jackson', 440, 1040, 40, 'amber', 'ink', prog(t, 0.4, 0.5))
        tag(c, 'geologist, University of Utah', 1200, 210, 38, 'cream', 'ink', prog(t, 0.8, 0.5))
        ha = win(t, 0.5, tq - 0.1)
        if ha > 0:
            c.save(); clip = skia.Path(); clip.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(820, 300, 860, 560), 30, 30)); c.clipPath(clip, doAntiAlias=True)
            sky(c, (40, 100, 130), (200, 180, 150), 480, ha)
            sea(c, 480, t, ha, (30, 110, 140), (8, 36, 54), 6, x0=800, x1=1700, hla=0.3, depth=500)
            seabed(c, 820, ha)
            roman_block(c, 1060, 820, 380, 220, ha, col=(70, 96, 92))
            cp_ = prog(t, 1.4, 1.6, ease_out)
            core_cyl(c, 1250, lerp(760, 560, cp_), 50, 170, ha, t, 4)
            c.restore()
            rrect(c, 820, 300, 860, 560, 30, None, ha, stroke=('amber', 4))
            tag(c, 'years studying Roman harbors', 1250, 930, 40, 'cream', 'ink', ha)
        rp = prog(t, tq, 1.8, lin)
        text(c, '\u201C', 760, 470, 260, 'serif', 400, 'amber', alpha=prog(t, tq - 0.3, 0.4) * 0.9, align='left', shadow=False)
        text(c, 'THE RECIPE WAS *COMPLETELY LOST.*', 1240, 450, 104, 'black', 400, 'cream', maxw=980, reveal=rp, lh=1.12)


def core_cyl(c, x, y, w, h, a=1.0, t=0, seed=3):
    """Rotating cylindrical rock core (vertical)."""
    rrect(c, x - w / 2, y - h / 2, w, h, 6, ROMAN, a)
    c.save(); c.clipRect(skia.Rect(x - w / 2, y - h / 2, x + w / 2, y + h / 2))
    r = rng(seed).random((60, 4))
    for (u, v, s, k) in r:
        ang = u * 2 * math.pi + t * 0.8
        if math.cos(ang) < 0:
            continue
        px = x + math.sin(ang) * w / 2 * 0.95; py = y - h / 2 + v * h
        rr = (4 + 10 * s) * (0.4 + 0.6 * math.cos(ang))
        col = LIMEW if k < 0.15 else ((96, 80, 70) if k < 0.6 else (150, 130, 104))
        c.drawOval(skia.Rect(px - rr * 0.6, py - rr, px + rr * 0.6, py + rr), P(col, a))
    p = skia.Paint(AntiAlias=True)
    p.setShader(skia.GradientShader.MakeLinear([(x - w / 2, 0), (x + w / 2, 0)], [C('black', 0.35 * a), C('white', 0.1 * a), C('black', 0.45 * a)], [0, 0.4, 1]))
    c.drawRect(skia.Rect(x - w / 2, y - h / 2, x + w / 2, y + h / 2), p)
    c.restore()
    c.drawOval(skia.Rect(x - w / 2, y - h / 2 - w * 0.18, x + w / 2, y - h / 2 + w * 0.18), P(shade(ROMAN, 1.1), a))
    speckle(c, x - w / 2 + 10, y - h / 2 - w * 0.12, w - 20, w * 0.24, seed + 2, 20, (90, 80, 70), a * 0.7, 3)


def b28(c, t, dur, ctx):
    td = cue(ctx, dur, 'one crystal at a time') - 0.2
    tsw = cue(ctx, dur, 'seawater') - 0.6
    zp = prog(t, td, 1.6, ease_in)
    a1 = 1 - prog(t, td + 1.2, 0.4)
    if a1 > 0:
        with look(c, lerp(1.0, 7.0, zp), 960, lerp(560, 520, zp)):
            glow(c, 960, 560, 400, 'amber', 0.2 * a1)
            core_cyl(c, 960, 560, 240, 640, a1, t)
        tag(c, 'rebuild it from the inside', W / 2, 1000, 44, 'cream', 'ink', a1 * prog(t, 0.6, 0.5) * (1 - zp))
    a2 = prog(t, td + 1.2, 0.5)
    if a2 > 0:
        z = lerp(2.0, 1.0, prog(t, td + 1.2, 1.4, ease_out))
        micro_scene(c, W / 2, 540, 430, t, a2, water=prog(t, tsw, 1.0), z=z)
        tag(c, 'CLUE #1: SEAWATER', W / 2, 90, 60, SEAL, 'ink', prog(t, tsw + 0.4, 0.4), name='black', weight=400)


# =====================================================================================
# CHAPTER 4: Stronger every day
# =====================================================================================
def b29(c, t, dur, ctx):
    tq = cue(ctx, dur, "'a single") - 0.2
    te = cue(ctx, dur, 'every day stronger') - 0.2
    with cam(c, t, dur, (1.0, 1.04)):
        up = prog(t, 0.1, 1.0, ease_io)
        r = scroll_sheet(c, 260, 130, 1400, 480, 1, up)
        c.save(); c.clipRect(r)
        ta = 1 - prog(t, tq - 0.4, 0.4)
        tag(c, 'PLINY THE ELDER · NATURAL HISTORY', W / 2, 220, 38, 'cream', (70, 40, 20), prog(t, tq - 0.2, 0.5) * up, bga=0.85)
        text(c, 'NATURAL HISTORY', W / 2, 420, 100, 'serif', 400, (70, 40, 20), alpha=ta * prog(t, 0.6, 0.6), shadow=False)
        text(c, 'Pliny the Elder · 1st century AD', W / 2, 510, 44, 'hand', 700, (110, 70, 40), alpha=ta * prog(t, 1.0, 0.6), shadow=False)
        q = '\u201Ca single stone mass, impregnable to the waves and *every day stronger.\u201D*'
        rp = prog(t, tq, max(1.6, te - tq + 0.8), lin)
        text(c, q, W / 2, 350, 70, 'hand', 700, (60, 34, 18), accent=(190, 90, 20), shadow=False, maxw=1200, reveal=rp, lh=1.25)
        c.restore()
        if 0 < rp < 1:
            quill(c, 420 + (rp * 3 % 1) * 1080, 350 + int(rp * 3) * 88, 1.0, 1, t)
        ep = prog(t, te + 0.4, 0.6, back)
        if ep > 0:
            pu = 1 + 0.04 * math.sin((t - te) * 5)
            c.save(); c.translate(W / 2, 840); c.scale(ep * pu, ep * pu)
            glow(c, 0, -30, 500, 'amber', 0.25)
            text(c, 'EVERY DAY STRONGER', 0, 0, 124, 'black', 400, 'amber')
            c.restore()


def diver(c, x, y, s=1.0, a=1.0, t=0, dir=1, col=(20, 30, 34)):
    c.save(); c.translate(x, y); c.scale(dir * s, s)
    c.drawOval(skia.Rect(-70, -18, 50, 18), P(col, a))
    circle(c, 66, -6, 20, col, a)
    rrect(c, -40, -40, 70, 24, 10, (230, 160, 40), a)
    k = math.sin(t * 5) * 14
    c.drawLine(-60, 0, -120, -10 + k, P(col, a, stroke=12)); c.drawLine(-60, 6, -120, 16 - k, P(col, a, stroke=12))
    poly(c, [(-120, -10 + k), (-160, -30 + k), (-150, 8 + k)], col, a)
    c.drawLine(30, 10, 70, 40, P(col, a, stroke=10))
    c.restore()


def b30(c, t, dur, ctx):
    tdr = cue(ctx, dur, 'Then scientists') - 0.3
    with cam(c, t, dur, (1.0, 1.05), ((0, 0), (0, -10))):
        sky(c, (40, 100, 130), (200, 180, 150), 250)
        sea(c, 250, t, 1, (30, 110, 140), (8, 36, 54), 8, hla=0.3, depth=800)
        seabed(c, 960)
        roman_block(c, 640, 960, 640, 320, 1, col=(70, 96, 92))
        for k in range(10):
            circle(c, 660 + k * 62, 648 + (k % 3) * 6, 10, (110, 160, 110), 0.7)
        pa = skia.Path(); pa.moveTo(820, 230); pa.lineTo(1100, 230); pa.lineTo(1070, 270); pa.lineTo(850, 270); pa.close()
        c.drawPath(pa, P((230, 230, 230), 1))
        rrect(c, 900, 190, 80, 40, 6, (230, 230, 230), 1)
        dp = prog(t, tdr, 1.8, ease_io)
        dy = lerp(300, 560, dp)
        c.drawLine(960, 260, 960, dy, P((30, 30, 30), 1, stroke=4))
        rrect(c, 930, dy, 60, 90, 8, (220, 160, 40), 1)
        spin = prog(t, tdr + 1.8, 0.2) * (1 - prog(t, dur - 2.2, 0.3))
        for k in range(4):
            yy = dy + 90 + ((k * 12 + t * 120 * spin) % 48)
            c.drawLine(948, yy, 972, yy + 8, P((160, 160, 160), 1, stroke=4))
        rrect(c, 948, dy + 90, 24, 50, 4, (170, 170, 170), 1)
        if spin > 0:
            r_ = rng(int(t * 20))
            for k in range(8):
                circle(c, 960 + (r_.random() - 0.5) * 120, dy + 140 - r_.random() * 40, 5, (200, 190, 170), spin * 0.8)
        cp = prog(t, dur - 2.2, 1.6, ease_out)
        if cp > 0:
            cy_ = lerp(dy + 200, 380, cp)
            core_cyl(c, 1200, cy_, 70, 240, 1, t, 9)
            tag(c, 'CORE SAMPLE', 1200, cy_ - 160, 40, 'amber', 'ink', cp)
        diver(c, 520 + math.sin(t * 0.6) * 30, 520, 1.0, 1, t, 1)
        diver(c, 1450 - math.sin(t * 0.5) * 30, 700, 0.9, 1, t + 1, -1)
        bubbles(c, t, 600, 500, 1, 6, 30, 240, 3)
        tag(c, 'Roman bragging?', W / 2, 110, 52, 'cream', 'ink', win(t, 0.1, tdr + 0.6), name='black', weight=400)


ROMACONS = [(11.29, 42.41), (12.25, 41.75), (12.63, 41.45), (14.07, 40.82), (13.6, 40.75), (17.39, 40.89), (25.39, 35.32), (29.9, 31.2), (34.89, 32.5), (34.6, 36.7), (35.3, 33.3)]


def synchrotron(c, x, y, r, a=1.0, t=0, beam=0.0, tx=None, ty=None):
    circle(c, x, y, r, (40, 70, 80), a, stroke=r * 0.18)
    for k in range(16):
        ang = k * math.pi / 8 + t * 0.2
        rrect(c, x + math.cos(ang) * r - 14, y + math.sin(ang) * r - 14, 28, 28, 6, (150, 190, 200), a)
    ph = t * 3
    glow(c, x + math.cos(ph) * r, y + math.sin(ph) * r, 40, 'amber', a * 0.9)
    circle(c, x, y, r * 0.55, (20, 40, 46), a)
    text(c, 'X-RAYS', x, y + 14, 40, 'sans', 800, 'muted', alpha=a, track=3)
    if beam > 0 and tx is not None:
        sx, sy = x + r, y
        line(c, sx, sy, tx, ty, 'amber', a * 0.5, 18, beam)
        line(c, sx, sy, tx, ty, (255, 240, 200), a, 5, beam)


def b31(c, t, dur, ctx):
    t17 = cue(ctx, dur, 'And in 2017') - 0.3
    a1 = win(t, -1, t17 + 0.3)
    if a1 > 0:
        s = 7.0 * (1 + 0.04 * t / dur)
        to = wmap(c, *geo(23.0, 37.0), s, a1, hl={'it': (64, 132, 118)})
        for k, q in enumerate(ROMACONS):
            p = prog(t, 0.8 + k * 0.25, 0.4, back)
            if p <= 0:
                continue
            x, y = gto(to, *q)
            pulse_ring(c, x, y, t + k * 0.2, 'amber', 8, 36, 1.8, 3)
            circle(c, x, y, 13 * p, 'amber', a1); circle(c, x, y, 6 * p, INK, a1)
        tag(c, 'ROMACONS: cores from Roman harbors', W / 2, 120, 50, 'cream', 'ink', a1 * prog(t, 0.3, 0.5))
    a2 = win(t, t17, dur + 1)
    if a2 > 0:
        with cam(c, t - t17, dur - t17, (1.0, 1.06)):
            sx, sy = 640, 560
            bp = prog(t, cue(ctx, dur, 'X-ray beams') - 0.3, 0.8, ease_in)
            synchrotron(c, sx, sy, 300, a2, t, bp, 1440, 560)
            core_cyl(c, 1500, 560, 90, 300, a2, t, 5)
            if bp >= 1:
                glow(c, 1500, 560, 200, 'amber', 0.5 * a2 * (0.8 + 0.2 * math.sin(t * 9)))
            tag(c, '2017', 1500, 300, 70, 'amber', 'ink', a2 * prog(t, t17 + 0.2, 0.4), name='black', weight=400)
            tag(c, 'Berkeley Lab, California', 640, 990, 44, 'cream', 'ink', a2 * prog(t, cue(ctx, dur, 'Berkeley') - 0.3, 0.4))


def b32(c, t, dur, ctx):
    tw_ = cue(ctx, dur, 'Seawater had been') - 0.3
    td = cue(ctx, dur, 'dissolving bits') - 0.3
    tc = cue(ctx, dur, 'new minerals') - 0.3
    with cam(c, t, dur, (1.0, 1.05)):
        micro_scene(c, 700, 540, 440, t, 1, water=prog(t, tw_, 1.2), dissolve=prog(t, td, 2.4, smooth),
                    crystals=prog(t, tc, max(2.0, dur - tc - 0.6), smooth), z=lerp(1.0, 1.15, t / dur))
        labs = [(tw_, 'SEAWATER SEEPS IN', SEAL), (td, 'ASH DISSOLVES', 'cream'), (tc, 'NEW CRYSTALS GROW', CRYST)]
        for k, (t0, lab, col) in enumerate(labs):
            p = prog(t, t0 + 0.3, 0.5)
            if p <= 0:
                continue
            y = 380 + k * 170
            rrect(c, 1250, y - 46, 14, 64, 4, col, p)
            text(c, lab, 1290, y, 40, 'black', 400, col, align='left', alpha=p, maxw=600)
        tag(c, 'what surprised them', 1290, 240, 36, 'muted', 'ink', prog(t, 0.3, 0.5), align='left')


def tobermorite_stack(c, x, y, p, t=0, a=1.0, n=9):
    """Plates arriving and stacking like playing cards (interlocking)."""
    for k in range(n):
        q = clamp(p * (n + 2) / n * 1.0 - k / n)
        if q <= 0:
            continue
        q = ease_out(q)
        side = 1 if k % 2 else -1
        ang = side * 18 + math.sin(t + k) * 1.5
        px = x + side * 70 + (1 - q) * side * 500
        py = y + 200 - k * 48 - (1 - q) * 200
        plate_crystal(c, px, py, 300, 28, ang, a * q, CRYST, k)


def b33(c, t, dur, ctx):
    th_ = cue(ctx, dur, 'Normally it needs heat') - 0.3
    tq = cue(ctx, dur, "'No one") - 0.3
    with cam(c, t, dur, (1.0, 1.05)):
        sp = prog(t, 0.2, max(2.0, th_ - 0.2), smooth)
        glow(c, 640, 520, 420, CRYST, 0.18)
        tobermorite_stack(c, 640, 560, sp, t)
        tag(c, 'AL-TOBERMORITE', 640, 930, 60, CRYST, 'ink', prog(t, 0.6, 0.5), name='black', weight=400)
        tag(c, 'flat, interlocking plates', 640, 1010, 36, 'cream', 'ink', prog(t, 1.0, 0.5))
        hp = prog(t, th_, 0.5, back)
        if hp > 0:
            fx, fy = 1420, 620
            c.save(); c.translate(fx, fy); c.scale(hp, hp)
            flask(c, 0, 0, 1.3, 1, (120, 220, 220))
            if t < tq:
                flame(c, 0, 170, 70, t, 1)
            c.restore()
            if t < tq:
                tag(c, 'needs HEAT', fx, 340, 46, 'red', 'ink', clamp(hp))
        qp = prog(t, tq, 0.5)
        if qp > 0:
            thermometer(c, 1700, 600, 300, 0.3, qp, (90, 170, 230))
            tag(c, '20°C', 1700, 760, 56, 'cream', 'ink', qp, name='black', weight=400)
            cross(c, 1420, 620, 220, 'red', 1, prog(t, tq + 0.5, 0.4))
            text(c, '\u201CNo one has produced tobermorite at 20°C.\u201D', 1460, 950, 44, 'serif', 400, 'cream', alpha=prog(t, tq + 0.6, 0.5), maxw=760)
            text(c, '\u2014 Marie Jackson', 1460, 1050, 30, 'sans', 700, 'muted', alpha=prog(t, tq + 1.0, 0.5))


def b34(c, t, dur, ctx):
    tph = cue(ctx, dur, 'phillipsite') - 0.4
    tk = cue(ctx, dur, 'knit the concrete') - 0.3
    with cam(c, t, dur, (1.0, 1.06)):
        gap = lerp(90, 40, prog(t, tk, 2.0, smooth))
        pts = jag(33, (960, 160), (960, 980), 10, 0.12)
        lp = [(x - gap, y) for x, y in pts]; rp_ = [(x + gap, y) for x, y in pts]
        poly(c, [(160, 160)] + lp + [(160, 980)], (70, 76, 80), 1)
        poly(c, [(1760, 160)] + rp_ + [(1760, 980)], (70, 76, 80), 1)
        for side, (pl, x0) in enumerate(((lp, 160), (rp_, 1760))):
            c.save(); c.clipPath(path([(x0, 160)] + pl + [(x0, 980)]), doAntiAlias=True)
            rubble(c, 160, 160, 1600, 820, 90 + side, 60, ((52, 44, 46), (96, 70, 58), (84, 88, 92)), 1, 20, 50)
            c.restore()
        gp = prog(t, 0.3, max(2.0, dur - 1.5), smooth)
        r = rng(34)
        for k in range(26):
            i = int(r.random() * (len(pts) - 1)); f = r.random()
            y = lerp(pts[i][1], pts[i + 1][1], f); x = lerp(pts[i][0], pts[i + 1][0], f)
            q = clamp(gp * 1.6 - r.random() * 0.6)
            if q <= 0:
                continue
            if k % 2 == 0:
                side = 1 if r.random() < 0.5 else -1
                needle(c, x - side * gap, y, x - side * gap + side * gap * 2.1 * q, y + (r.random() - 0.5) * 60, 1, (255, 214, 150), 6)
            else:
                plate_crystal(c, x, y, gap * 2.2 * q, 16, (r.random() - 0.5) * 50, 1, CRYST, k)
        text(c, '*PHILLIPSITE* + TOBERMORITE', W / 2, 110, 76, 'black', 400, CRYST, accent=(255, 214, 150), alpha=prog(t, tph, 0.5))
        tag(c, 'knitting the crack shut', W / 2, 1040, 44, 'cream', 'ink', prog(t, tk, 0.5))


def b35(c, t, dur, ctx):
    tr = cue(ctx, dur, 'Roman marine concrete') - 0.3
    with cam(c, t, dur, (1.0, 1.04)):
        for k in range(2):
            pr = prog(t, 0.1 if k == 0 else tr, 0.6)
            if pr <= 0:
                continue
            cx = 500 + k * 920
            rrect(c, cx - 400, 170, 800, 800, 26, 'panel', 0.9 * pr, shadow=True)
            text(c, ['MODERN: RESIST', 'ROMAN: REACT'][k], cx, 250, 58, 'black', 400, ['cream', 'amber'][k], alpha=pr)
            bx, by_, bw, bh = cx - 260, 560, 520, 340
            if k == 0:
                concrete_slab(c, bx, by_, bw, bh, pr, 3, MODERN, 8)
                # shield
                pa = skia.Path(); pa.moveTo(cx, 360); pa.lineTo(cx + 150, 400); pa.lineTo(cx + 130, 500); pa.quadTo(cx, 560, cx, 560)
                pa.quadTo(cx, 560, cx - 130, 500); pa.lineTo(cx - 150, 400); pa.close()
                c.drawPath(pa, P((120, 170, 200), pr * 0.8)); c.drawPath(pa, P('cream', pr, stroke=5))
                for j in range(8):
                    ph = (t * 0.9 + j / 8) % 1
                    x = cx - 300 + j * 85
                    sneak = j in (1, 6)
                    yy = lerp(300, 700 if sneak else 380, ph)
                    if not sneak and abs(x - cx) < 150:
                        yy = min(yy, 360 + abs(x - cx) * 0.3)
                    circle(c, x, yy, 10, WATERC, pr * (1 - ph * 0.5))
                cp = prog(t, 1.2, max(1.5, tr - 1.2))
                crack(c, 5, (bx + 110, by_), (bx + 200, by_ + bh), cp, (40, 40, 44), 5, pr, 2)
                crack(c, 6, (bx + bw - 90, by_), (bx + bw - 200, by_ + bh * 0.8), cp, (40, 40, 44), 5, pr, 2)
            else:
                roman_block(c, bx, by_ + bh, bw, bh, pr, glowa=0.3, col=(70, 96, 92))
                c.save(); c.clipRect(skia.Rect(bx, by_, bx + bw, by_ + bh))
                for j in range(5):
                    pts = jag(300 + j, (bx + 40 + j * 110, by_), (bx + 60 + j * 100, by_ + bh), 6, 0.2)
                    pe = P(WATERC, pr * 0.85, stroke=7); pe.setPathEffect(skia.DashPathEffect.Make([22, 16], -(t * 50) % 38))
                    c.drawPath(path(pts, close=False), pe)
                    gp = prog(t, tr + 0.8, 2.5)
                    for m in range(4):
                        px, py = pts[1 + m]
                        needle(c, px, py, px + 26 * gp * (1 if m % 2 else -1), py - 20 * gp, pr, CRYST, 5)
                c.restore()
                for j in range(6):
                    ph = (t * 0.9 + j / 6) % 1
                    circle(c, bx + 40 + j * 90, lerp(300, by_ + 20, ph), 10, WATERC, pr * (1 - ph * 0.3))


def aqueduct(c, x0, by, n, w=150, h=420, a=1.0, p=1.0, col=(196, 170, 128)):
    for k in range(n):
        if (k + 1) / n > p + 1e-6:
            break
        x = x0 + k * w
        rrect(c, x, by - h, w, h, 0, col, a)
        pa = skia.Path(); pa.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x + w * 0.18, by - h * 0.62, w * 0.64, h * 0.62 + 2), w * 0.32, w * 0.32))
        c.drawPath(pa, P((120, 170, 180), a))
        pa = skia.Path(); pa.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x + w * 0.28, by - h * 0.94, w * 0.44, h * 0.24), w * 0.22, w * 0.22))
        c.drawPath(pa, P((120, 170, 180), a))
        c.drawLine(x, by - h, x + w, by - h, P(shade(col, 0.7), a, stroke=4))


def b36(c, t, dur, ctx):
    tq = cue(ctx, dur, 'But the seawater') - 0.3
    ta = cue(ctx, dur, 'like aqueducts') - 0.6
    tz = cue(ctx, dur, 'The answer was') - 0.3
    a1 = win(t, -1, ta + 0.3)
    if a1 > 0:
        with cam(c, t, dur, (1.0, 1.05)):
            scroll_sheet(c, 560, 300, 800, 260, a1, 1)
            text(c, '\u201Cevery day stronger\u201D', W / 2, 455, 70, 'hand', 700, (60, 34, 18), alpha=a1, shadow=False)
            check(c, 1380, 300, 140, 'green', a1, prog(t, 0.3, 0.5))
            tag(c, 'PLINY WAS RIGHT', W / 2, 720, 64, 'amber', 'ink', a1 * prog(t, 0.6, 0.4), name='black', weight=400)
            qa = prog(t, tq, 0.5) * a1
            text(c, 'But what about *dry land?*', W / 2, 900, 70, 'black', 400, 'cream', alpha=qa)
    a2 = win(t, ta, dur + 1)
    if a2 > 0:
        zp = prog(t, tz, max(1.5, dur - tz - 0.4), ease_io)
        with look(c, lerp(1.0, 3.2, zp), lerp(960, 1460, zp), lerp(540, 820, zp)):
            sky(c, (60, 130, 160), (240, 200, 150), 760, a2)
            sun(c, 300, 260, 60, 0.6 * a2, (255, 230, 170))
            ground(c, 760, (120, 140, 90), a2, 30)
            aqueduct(c, -100, 760, 15, 150, 380, a2, prog(t, ta, 2.4, lin))
            ground(c, 880, (100, 120, 76), a2, 16)
            pts = [(1330, 900), (1360, 760), (1450, 730), (1560, 770), (1600, 900)]
            poly(c, pts, ROMAN, a2)
            c.save(); c.clipPath(path(pts), doAntiAlias=True)
            rubble(c, 1330, 730, 270, 170, 12, 18, (ROMAND, (170, 152, 120), (120, 104, 84)), a2, 8, 18)
            c.restore()
            gl = prog(t, tz + 0.6, 0.4) * (0.7 + 0.3 * math.sin(t * 6))
            glow(c, 1470, 815, 40, 'cream', gl * a2)
            circle(c, 1470, 815, 7, LIMEW, a2)
            if gl > 0:
                for k in range(4):
                    ang = k * math.pi / 2 + t
                    c.drawLine(1470 + math.cos(ang) * 12, 815 + math.sin(ang) * 12, 1470 + math.cos(ang) * 28, 815 + math.sin(ang) * 28, P('white', gl * a2, stroke=2))
        tag(c, 'aqueducts · walls · still standing', W / 2, 120, 46, 'cream', 'ink', a2 * prog(t, ta + 0.4, 0.5) * (1 - zp))


# =====================================================================================
# CHAPTER 5: The white specks
# =====================================================================================
CLASTS = [(520, 420, 34), (900, 300, 26), (1250, 520, 40), (760, 700, 30), (1460, 300, 22), (1100, 820, 28), (360, 760, 24), (1580, 760, 32)]


def macro_concrete(c, a=1.0, seed=8):
    c.drawRect(skia.Rect(-400, -400, W + 400, H + 400), P((150, 140, 124), a))
    rubble(c, -200, -200, W + 400, H + 400, seed, 70, ((120, 110, 96), (96, 88, 80), (176, 160, 134), (80, 74, 70)), a, 30, 90)
    speckle(c, -200, -200, W + 400, H + 400, seed + 1, 700, (60, 56, 50), a * 0.5, 4)
    speckle(c, -200, -200, W + 400, H + 400, seed + 2, 400, (200, 190, 170), a * 0.4, 3)


def clast(c, x, y, r, a=1.0, seed=0):
    pts = []
    rr = rng(seed)
    for k in range(9):
        ang = k * 2 * math.pi / 9
        q = r * (0.8 + 0.3 * rr.random())
        pts.append((x + math.cos(ang) * q, y + math.sin(ang) * q))
    poly(c, pts, LIMEW, a)
    circle(c, x - r * 0.3, y - r * 0.3, r * 0.3, 'white', a * 0.8)


def b37(c, t, dur, ctx):
    tl = cue(ctx, dur, 'lime clasts') - 0.3
    with cam(c, t, dur, (1.12, 1.0)):
        macro_concrete(c)
        for k, (x, y, r) in enumerate(CLASTS):
            clast(c, x, y, r, 1, k)
            p = prog(t, 0.8 + k * max(0.25, (tl - 0.8) / len(CLASTS)), 0.4, back)
            if p > 0:
                circle(c, x, y, (r + 24) * p, 'amber', clamp(p), stroke=6)
        sp = prog(t, 0.4, 0.5)
        rrect(c, 120, 980, 300, 12, 4, 'cream', sp)
        text(c, '5 mm', 270, 960, 40, 'sans', 800, 'cream', alpha=sp)
        tag(c, 'LIME CLASTS', W / 2, 160, 84, 'amber', 'ink', prog(t, tl, 0.4), name='black', weight=400)
        tag(c, 'a few millimeters across', W / 2, 250, 40, 'cream', 'ink', prog(t, tl + 0.4, 0.4))


def trough(c, x, y, w=420, h=120, a=1.0, t=0, col=(150, 140, 124), lumps=True):
    poly(c, [(x - w / 2, y - h), (x + w / 2, y - h), (x + w / 2 - 30, y), (x - w / 2 + 30, y)], WOOD, a)
    c.drawOval(skia.Rect(x - w / 2 + 10, y - h - 16, x + w / 2 - 10, y - h + 16), P(col, a))
    if lumps:
        for k in range(6):
            circle(c, x - w / 2 + 50 + k * 60, y - h + math.sin(t * 2 + k) * 4, 8, LIMEW, a)


def b38(c, t, dur, ctx):
    ts = cue(ctx, dur, 'sloppy mixing') - 0.2
    tp = cue(ctx, dur, 'poor quality') - 0.2
    tst = cue(ctx, dur, "didn't stir") - 0.2
    with cam(c, t, dur, (1.0, 1.05), ((0, 0), (-20, 0))):
        ground(c, 880, (60, 84, 86), 1, 4)
        trough(c, 1060, 880, 460, 130, 1, t)
        roman_worker(c, 760, 880, 420, 1, (226, 214, 190), t * 0.5, stir=True)
        for k in range(3):
            text(c, 'z', 640 + k * 34, 400 - k * 40 - (t * 20 % 40), 40 + k * 10, 'serif', 400, 'muted', alpha=0.6)
        stamp(c, 'SLOPPY MIXING?', 1300, 330, t, ts, 74, 'red', -8)
        tag(c, 'poor materials?', 1300, 500, 44, 'cream', 'ink', prog(t, tp, 0.4))
        if t > tst:
            for k in range(3):
                x = 960 + k * 90
                arrow(c, x + 60, 640, x + 10, 735, 'amber', prog(t, tst + k * 0.15, 0.4), 6, 1, 22)


def thought(c, x, y, w, h, s, a=1.0, fx=None, fy=None):
    if fx is not None:
        for k in range(3):
            circle(c, lerp(fx, x - w * 0.3, k / 3), lerp(fy, y + h / 2, k / 3), 10 + k * 8, 'cream', a)
    for k in range(8):
        ang = k * math.pi / 4
        circle(c, x + math.cos(ang) * w / 2 * 0.85, y + math.sin(ang) * h / 2 * 0.8, h * 0.32, 'cream', a)
    c.drawOval(skia.Rect(x - w / 2, y - h / 2, x + w / 2, y + h / 2), P('cream', a))
    text(c, s, x, y + 16, 50, 'hand', 700, INK, alpha=a, shadow=False, maxw=w - 40)


def b39(c, t, dur, ctx):
    to_ = cue(ctx, dur, 'obsessive') - 0.4
    tw_ = cue(ctx, dur, 'So why would') - 0.3
    with cam(c, t, dur, (1.0, 1.05)):
        rrect(c, 300, 760, 900, 30, 6, (80, 60, 44), 1)
        microscope(c, 860, 760, 1.4, 1)
        scientist(c, 540, 980, 560, 1)
        tag(c, 'Admir Masic · MIT', 540, 1040, 40, 'amber', 'ink', prog(t, 0.3, 0.5))
        stamp(c, "DIDN'T BUY IT", 1450, 300, t, 0.9, 54, 'amber', 6)
        op = prog(t, to_, 0.5)
        if op > 0:
            tag(c, 'Romans were obsessive builders', 1450, 470, 40, 'cream', 'ink', op * win(t, to_, tw_ + 0.2))
        tp = prog(t, tw_, 0.5, back)
        if tp > 0:
            c.save(); c.translate(1340, 560); c.scale(tp, tp)
            thought(c, 0, 0, 560, 220, 'Why are these here?', 1, -560, 120)
            c.restore()


def b40(c, t, dur, ctx):
    tf = cue(ctx, dur, 'They found') - 0.4
    th_ = cue(ctx, dur, 'very high temperatures') - 0.4
    a1 = win(t, -1, tf + 0.3)
    if a1 > 0:
        s = 17 * (1 + 0.08 * t / dur)
        to = wmap(c, *geo(13.0, 41.6), s, a1, hl={'it': (64, 132, 118)})
        rx, ry = gto(to, *ROME); px, py = gto(to, *PRIV)
        pin(c, rx, ry, t, 'Rome', a1, 0.3, side='left', size=40)
        pin(c, px, py, t, 'Privernum', a1, cue(ctx, dur, 'Privernum') - 0.4, side='right', size=46)
        tag(c, '2023 STUDY', 1600, 140, 54, 'amber', 'ink', a1 * prog(t, 0.2, 0.4), name='black', weight=400)
    a2 = win(t, tf, dur + 1)
    if a2 > 0:
        zp = prog(t, th_ - 0.6, 1.4, ease_io)
        with look(c, lerp(1.0, 3.0, zp), lerp(960, 1020, zp), lerp(540, 500, zp)):
            rrect(c, 360, 640, 1200, 110, 8, (230, 200, 120), a2, shadow=True)
            for k in range(41):
                hh = 50 if k % 10 == 0 else (34 if k % 5 == 0 else 22)
                c.drawLine(400 + k * 28, 640, 400 + k * 28, 640 + hh, P(INK, a2, stroke=3))
                if k % 10 == 0:
                    text(c, str(k // 10), 400 + k * 28, 735, 30, 'sans', 700, INK, alpha=a2, shadow=False)
            pts = [(820, 640), (850, 520), (960, 480), (1080, 500), (1120, 600), (1100, 640)]
            poly(c, pts, ROMAN, a2)
            c.save(); c.clipPath(path(pts), doAntiAlias=True)
            rubble(c, 820, 470, 300, 170, 14, 16, (ROMAND, (170, 152, 120), (120, 104, 84)), a2, 6, 14)
            c.restore()
            hot = prog(t, th_, 1.0)
            glow(c, 1020, 560, 60 + 40 * hot, lerp_col('cream', 'red', hot), a2 * (0.6 + 0.4 * hot))
            circle(c, 1020, 560, 16, lerp_col(LIMEW, (255, 120, 40), hot), a2)
        tag(c, '~2 cm fragment', 960, 300, 46, 'cream', 'ink', a2 * prog(t, tf + 0.4, 0.4) * (1 - zp))
        tag(c, 'FORMED AT HIGH HEAT', W / 2, 150, 64, 'red', 'ink', a2 * prog(t, th_ + 0.6, 0.4), name='black', weight=400)


def kiln(c, x, by, s=1.0, a=1.0, t=0, heat=1.0):
    c.save(); c.translate(x, by); c.scale(s, s)
    pa = skia.Path(); pa.moveTo(-160, 0); pa.lineTo(-160, -180); pa.quadTo(-150, -330, 0, -340); pa.quadTo(150, -330, 160, -180); pa.lineTo(160, 0); pa.close()
    c.drawPath(pa, P((150, 96, 70), a))
    for k in range(5):
        c.drawLine(-160, -36 - k * 36, 160, -36 - k * 36, P((120, 76, 56), a, stroke=3))
    rrect(c, -40, -420, 80, 90, 6, (130, 84, 62), a)
    pa2 = skia.Path(); pa2.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-80, -120, 160, 120), 70, 70))
    c.drawPath(pa2, P((40, 20, 14), a))
    if heat > 0:
        glow(c, 0, -60, 160, 'amber', 0.7 * a * heat)
        flame(c, 0, -10, 60 * heat, t, a)
    for k in range(4):
        ph = (t * 0.4 + k / 4) % 1
        circle(c, math.sin(k + t) * 20, -440 - ph * 200, 20 + 30 * ph, (200, 196, 190), a * (1 - ph) * 0.5)
    c.restore()


def bucket(c, x, by, s=1.0, a=1.0, water=(70, 150, 200)):
    c.save(); c.translate(x, by); c.scale(s, s)
    poly(c, [(-120, -200), (120, -200), (95, 0), (-95, 0)], (120, 130, 140), a)
    c.drawOval(skia.Rect(-120, -216, 120, -184), P(water, a))
    c.drawLine(-120, -120, 120, -120, P((90, 100, 110), a, stroke=6))
    c.restore()


def steam(c, x, y, t, a=1.0, n=8, h=360, w=200):
    for k in range(n):
        ph = (t * 0.6 + k / n) % 1
        circle(c, x + math.sin(t * 2 + k * 2) * w * 0.3 * ph + (k - n / 2) * w / n, y - ph * h, 20 + 50 * ph, (230, 236, 240), a * (1 - ph) * 0.55)


def b41(c, t, dur, ctx):
    tk = cue(ctx, dur, 'baked in a kiln') - 0.4
    tw_ = cue(ctx, dur, 'When it touches') - 0.3
    th_ = cue(ctx, dur, 'gets hot') - 0.3
    with cam(c, t, dur, (1.0, 1.05)):
        ground(c, 880, (60, 84, 86), 1, 4)
        kiln(c, 460, 880, 1.1, prog(t, 0.2, 0.5), t, prog(t, tk, 0.6))
        tag(c, 'QUICKLIME', W / 2, 140, 84, 'cream', 'ink', prog(t, 0.2, 0.4), name='black', weight=400)
        tag(c, 'lime baked in a kiln', W / 2, 225, 40, 'cream', 'ink', prog(t, tk + 0.3, 0.4))
        bucket(c, 1200, 880, 1.2, 1)
        dp = prog(t, tw_, 1.2, ease_in)
        for k in range(4):
            q = clamp(dp * 1.3 - k * 0.1)
            if q <= 0 or q >= 1:
                continue
            sx, sy = 600 + k * 30, 600
            ex, ey = 1170 + k * 22, 640
            x = lerp(sx, ex, q); y = lerp(sy, ey, q) - math.sin(q * math.pi) * 260
            block(c, x - 22, y - 16, 44, 32, LIMEW, 1, 0.3)
        if dp >= 1:
            hp = prog(t, tw_ + 1.2, 1.2)
            for k in range(10):
                ph = (t * 1.5 + k / 10) % 1
                circle(c, 1200 + math.sin(k * 3) * 100, 640 - ph * 30, 8 + 10 * ph, 'white', hp * (1 - ph), stroke=3)
            steam(c, 1200, 600, t, hp, 9, 420, 260)
            thermometer(c, 1600, 760, 380, lerp(0.15, 0.97, prog(t, th_, 1.2, ease_in)), 1, 'red')
            if t > th_ + 1.0:
                tag(c, 'VERY HOT', 1600, 300, 60, 'red', 'ink', prog(t, th_ + 1.0, 0.3), name='black', weight=400)


def b42(c, t, dur, ctx):
    tb = cue(ctx, dur, "Masic's team proposed") - 0.3
    tw_ = cue(ctx, dur, 'add water') - 0.3
    th_ = cue(ctx, dur, 'heat up') - 0.6
    with cam(c, t, dur, (1.0, 1.03)):
        for k in range(2):
            pr = prog(t, 0.1 if k == 0 else tb, 0.6)
            if pr <= 0:
                continue
            cx = 500 + k * 920
            hot = prog(t, th_, 1.0) if k == 1 else 0
            panel_col = lerp_col((24, 70, 96), (120, 60, 20), hot) if k == 1 else (24, 70, 96)
            rrect(c, cx - 410, 170, 820, 820, 26, panel_col, 0.9 * pr, shadow=True)
            text(c, ['THE USUAL IDEA', 'HOT MIXING'][k], cx, 260, 62, 'black', 400, ['cream', 'amber'][k], alpha=pr)
            if k == 0:
                bucket(c, cx, 800, 1.1, pr, (110, 180, 230))
                c.drawOval(skia.Rect(cx - 120, 562, cx + 120, 596), P((236, 240, 244), pr * prog(t, 1.0, 1.0)))
                for j in range(3):
                    q = prog(t, 0.4 + j * 0.2, 0.6, ease_in)
                    if 0 < q < 1:
                        block(c, cx - 40 + j * 30, lerp(330, 560, q), 36, 26, LIMEW, pr, 0.3)
                text(c, 'lime soaked first', cx, 900, 44, 'sans', 700, 'cream', alpha=pr)
                text(c, '(slaked) · stays cool', cx, 950, 36, 'sans', 600, (150, 210, 240), alpha=pr)
            else:
                mix = prog(t, tb + 0.6, 1.2, smooth)
                heap(c, lerp(cx - 170, cx, mix), 820, lerp(240, 420, mix), lerp(150, 200, mix), pr, 61, lerp_col((96, 90, 92), (150, 120, 96), hot), lerp(0.0, 0.35, mix), 220)
                if mix < 1:
                    heap(c, lerp(cx + 170, cx, mix), 820, 240, 150, pr * (1 - mix), 62, (236, 232, 220), 1.0, 80)
                tag(c, 'quicklime + ash', cx, 640, 40, 'cream', 'ink', pr * prog(t, tb + 0.4, 0.4) * (1 - prog(t, tw_, 0.4)))
                wp = prog(t, tw_, 1.6)
                if 0 < wp < 1:
                    c.drawLine(cx + 40, 330, cx + 10, 620, P(WATERC, pr * 0.9, stroke=18))
                    rrect(c, cx + 10, 300, 120, 60, 10, (120, 130, 140), pr)
                if hot > 0:
                    for j in range(6):
                        x = cx - 200 + j * 80
                        pts = [(x + math.sin((t * 3 + j) + m * 0.8) * 14, 600 - m * 30 - (t * 60 % 30)) for m in range(8)]
                        polyline(c, pts, 'amber', pr * hot * 0.9, 5)
                    glow(c, cx, 760, 360, 'amber', 0.4 * hot * pr)
                    text(c, 'the whole batch heats up', cx, 920, 40, 'sans', 700, 'cream', alpha=pr * hot)


def battery(c, x, y, s=1.0, a=1.0, glowa=0.0, label=True):
    if glowa > 0:
        glow(c, x, y, 110 * s, 'cream', glowa * a)
    rrect(c, x - 42 * s, y - 70 * s, 84 * s, 140 * s, 14 * s, LIMEW, a)
    rrect(c, x - 18 * s, y - 84 * s, 36 * s, 16 * s, 4 * s, (200, 196, 186), a)
    poly(c, [(x + 8 * s, y - 44 * s), (x - 18 * s, y + 6 * s), (x + 2 * s, y + 6 * s), (x - 8 * s, y + 46 * s), (x + 20 * s, y - 6 * s), (x, y - 6 * s)], 'amber', a)


def b43(c, t, dur, ctx):
    ts = cue(ctx, dur, 'sped up') - 0.2
    tm = cue(ctx, dur, "weren't mistakes") - 0.3
    tr = cue(ctx, dur, 'They were reservoirs') - 0.3
    with cam(c, t, dur, (1.0, 1.05)):
        macro_concrete(c, 1, 9)
        c.drawRect(skia.Rect(-400, -400, W + 400, H + 400), P('black', 0.25))
        mp = prog(t, tr, 1.0, ease_io)
        for k, (x, y, r) in enumerate(CLASTS[:6]):
            if mp < 0.5:
                clast(c, x, y, r * (1 + 0.6 * mp), 1 - mp * 2, k)
            if mp > 0.3:
                q = clamp((mp - 0.3) / 0.7)
                battery(c, x, y, 0.75 * back(q), clamp(q), 0.5 + 0.2 * math.sin(t * 3 + k))
        if mp > 0.8:
            tag(c, 'LIME RESERVES', W / 2, 1010, 72, 'amber', 'ink', prog(t, tr + 0.9, 0.4), name='black', weight=400)
        sp = prog(t, ts, 0.4) * win(t, ts, tm + 0.2)
        if sp > 0:
            rrect(c, 640, 90, 640, 120, 24, 'ink', 0.8 * sp)
            text(c, 'FASTER SETTING', W / 2, 172, 60, 'black', 400, 'cream', alpha=sp, shadow=False)
        np_ = win(t, tm, tr + 0.6)
        if np_ > 0:
            text(c, 'MISTAKES', W / 2, 180, 110, 'black', 400, 'cream', alpha=np_)
            line(c, W / 2 - 330, 140, W / 2 + 330, 140, 'red', np_, 16, prog(t, tm + 0.3, 0.4))


def b44(c, t, dur, ctx):
    tc = cue(ctx, dur, 'When a tiny crack') - 0.2
    th_ = cue(ctx, dur, 'run into one') - 0.3
    tw_ = cue(ctx, dur, 'Water seeps in') - 0.2
    td = cue(ctx, dur, 'dissolves some') - 0.2
    tca = cue(ctx, dur, 'calcium carbonate') - 0.6
    tp = cue(ctx, dur, 'The concrete patches') - 0.3
    with cam(c, t, dur, (1.0, 1.05)):
        concrete_slab(c, 160, 170, 1600, 700, 1, 44, (150, 140, 124), 16)
        cx, cy, r = 980, 520, 64
        pre = jag(441, (160, 320), (cx - r + 6, cy - 10), 8, 0.2)
        post = jag(442, (cx + r - 6, cy + 10), (1760, 700), 7, 0.2)
        cp = prog(t, tc, max(0.8, th_ - tc + 0.5), lin)
        polyline(c, pre, (36, 34, 32), 1, 9, cp)
        polyline(c, post, (36, 34, 32), 1, 9, prog(t, th_ + 0.6, 0.8))
        wp = prog(t, tw_, 1.4, lin)
        polyline(c, pre, WATERC, 1, 7, wp)
        polyline(c, post, WATERC, 1, 7, prog(t, tw_ + 1.0, 1.0))
        dp = prog(t, td, 1.6)
        glow(c, cx, cy, r * (2 + dp), 'cream', 0.6 * dp)
        clast(c, cx, cy, r * (1 - 0.25 * dp), 1, 3)
        fp = prog(t, tca, max(1.5, tp - tca + 0.5), smooth)
        polyline(c, pre[::-1], LIMEW, 1, 12, fp)
        polyline(c, post, LIMEW, 1, 12, fp)
        if dp > 0:
            r_ = rng(44).random((14, 2))
            for k, (u, v) in enumerate(r_):
                q = (t * 0.5 + u) % 1
                pts = pre if k % 2 else post
                x, y = mover(pts[::-1] if k % 2 else pts, q)
                circle(c, x, y, 5, 'white', dp * (1 - fp) * 0.9)
        steps = [(tc, '1 CRACK'), (tw_, '2 WATER IN'), (td, '3 LIME DISSOLVES'), (tca, '4 SEALED')]
        for k, (t0, lab) in enumerate(steps):
            p = prog(t, t0, 0.4)
            x = 300 + k * 440
            on = k == max([j for j, (tt, _) in enumerate(steps) if t >= tt] + [0])
            rrect(c, x - 210, 930, 420, 90, 20, 'amber' if on and p > 0 else 'ink', 0.85 * p)
            text(c, lab, x, 988, 34, 'black', 400, INK if on else 'cream', alpha=p, shadow=False, maxw=410)
        tag(c, 'calcium carbonate', 1350, 450, 40, 'cream', 'ink', prog(t, tca + 0.6, 0.4))


def cylinder_sample(c, x, by, w, h, a=1.0, seal=0.0, seed=1):
    rrect(c, x - w / 2, by - h, w, h, 10, (150, 140, 124), a)
    c.save(); c.clipRect(skia.Rect(x - w / 2, by - h, x + w / 2, by))
    speckle(c, x - w / 2, by - h, w, h, seed, 140, (90, 84, 76), a * 0.6, 4)
    c.restore()
    pts = jag(seed + 50, (x - 10, by - h), (x + 10, by), 8, 0.12)
    polyline(c, pts, (30, 30, 30), a, 9)
    if seal > 0:
        polyline(c, pts, LIMEW, a, 9, seal)
    c.drawOval(skia.Rect(x - w / 2, by - h - w * 0.15, x + w / 2, by - h + w * 0.15), P((176, 166, 150), a))


def b45(c, t, dur, ctx):
    tc = cue(ctx, dur, 'cracked it on purpose') - 0.3
    tr = cue(ctx, dur, 'ran water') - 0.3
    t2 = cue(ctx, dur, 'Within two weeks') - 0.6
    tn = cue(ctx, dur, 'never healed') - 0.4
    with cam(c, t, dur, (1.0, 1.04)):
        rrect(c, 120, 860, 1680, 40, 6, (80, 60, 44), 1)
        day = 1 + 13 * prog(t, tr + 0.5, max(2.0, t2 + 1.2 - tr), lin)
        seal = clamp((day - 2) / 11)
        for k in range(2):
            x = 640 + k * 640
            cylinder_sample(c, x, 730, 220, 420, 1, seal if k == 0 else 0, 7 + k)
            rrect(c, x - 20, 200, 40, 120, 6, (140, 150, 160), 1)
            c.drawLine(x, 160, x, 200, P((140, 150, 160), 1, stroke=14))
            c.drawLine(x - 200 + (k * 400), 160, x, 160, P((140, 150, 160), 1, stroke=14))
            flow = prog(t, tr, 0.6) * (1 - (seal if k == 0 else 0))
            if flow > 0.02:
                for j in range(3):
                    ph = (t * 1.4 + j / 3) % 1
                    circle(c, x + 6, lerp(726, 850, ph), 9, WATERC, flow)
            rrect(c, x - 60, 780, 120, 80, 8, (200, 230, 240), 0.35)
            lvl = 70 * (min(day, 4 if k == 0 else day) / 14)
            rrect(c, x - 56, 856 - lvl, 112, lvl, 6, WATERC, 0.8)
            text(c, ['WITH QUICKLIME', 'WITHOUT'][k], x, 990, 50, 'black', 400, ['amber', 'cream'][k], alpha=prog(t, 0.3, 0.5))
        dp = prog(t, tr, 0.4)
        rrect(c, 830, 80, 260, 110, 20, 'ink', 0.8 * dp)
        text(c, f'DAY {int(day)}', 960, 160, 64, 'black', 400, 'cream', alpha=dp, shadow=False)
        if seal >= 1:
            tag(c, 'SEALED', 640, 430, 52, 'green', 'ink', prog(t, t2 + 1.4, 0.4), name='black', weight=400)
        tp = prog(t, tn, 0.4)
        if tp > 0:
            cross(c, 1280, 380, 130, 'red', 1, tp)
            check(c, 640, 330, 110, 'green', 1, tp)


def ashfall(c, t, a=1.0, n=120, seed=46, col=(170, 166, 160)):
    r = rng(seed).random((n, 3))
    for (x, y, s) in r:
        xx = (x * W + math.sin(t * 0.7 + y * 10) * 30 + t * 12) % W
        yy = (y * H + t * (40 + 50 * s)) % H
        circle(c, xx, yy, 2 + 3 * s, col, a * (0.4 + 0.6 * s))


def b46(c, t, dur, ctx):
    tr = cue(ctx, dur, 'still a reconstruction') - 0.3
    tc = cue(ctx, dur, 'What scientists really') - 0.3
    tp = cue(ctx, dur, 'in Pompeii') - 0.6
    a1 = win(t, -1, tc + 0.3)
    if a1 > 0:
        with cam(c, t, dur, (1.0, 1.05)):
            # a finished Roman wall, studied after the fact
            x0, y0, w, h = 460, 300, 1000, 560
            rrect(c, x0, y0, w, h, 6, (196, 170, 128), a1, shadow=True)
            for r_ in range(14):
                for k in range(13):
                    xx = x0 + 8 + k * 76 + (r_ % 2) * 38
                    if xx + 70 > x0 + w:
                        continue
                    rrect(c, xx, y0 + 10 + r_ * 39, 70, 32, 3, shade((176, 110, 80), 0.9 + 0.1 * ((k + r_) % 3)), a1)
            magnify_ring(c, 1280, 520, 120, a1)
            check(c, 360, 260, 90, 'green', a1, prog(t, 0.4, 0.5))
            tag(c, 'A STRONG CASE', 620, 220, 52, 'green', 'ink', a1 * prog(t, 0.4, 0.4), name='black', weight=400)
            stamp(c, 'RECONSTRUCTION', W / 2, 960, t, tr, 64, 'amber', -4, a1)
            tag(c, 'built from finished walls', 1300, 240, 38, 'cream', 'ink', a1 * prog(t, tr + 0.6, 0.4))
    a2 = prog(t, tc, 0.6)
    if a2 > 0:
        with cam(c, t - tc, dur - tc, (1.0, 1.06)):
            vp = prog(t, tc, 2.0, ease_out)
            sky(c, (24, 22, 30), (150, 80, 60), 820, a2)
            volcano(c, 1100, 820 + (1 - vp) * 400, 1100, 420, a2, t, 0.9, (40, 34, 36), glowa=0.4)
            ground(c, 820, (30, 30, 34), a2, 6)
            ashfall(c, t, a2 * prog(t, tc + 0.3, 1.0))
        text(c, 'CATCH THEM *IN THE ACT*', W / 2, 200, 84, 'black', 400, 'cream', alpha=a2, reveal=prog(t, tc, 1.0))
        tag(c, 'POMPEII', W / 2, 340, 64, 'amber', 'ink', prog(t, tp + 0.6, 0.4), name='black', weight=400)


# =====================================================================================
# CHAPTER 6: The Pompeii time capsule
# =====================================================================================
def pompeii_oblique(c, t, a=1.0, drain=0.0, ash=0.0):
    for i in range(7):
        f = 0.55 + i * 0.12
        y = 650 + i * 62 + i * i * 4
        for j in range(-7, 8):
            x = 960 + j * 150 * f
            w = 120 * f; h = 40 * f
            roof = lerp_col(((196, 110, 76), (214, 170, 120), (180, 96, 70))[(i + j) % 3], (130, 128, 126), drain)
            poly(c, [(x - w / 2, y), (x + w / 2, y), (x + w / 2 + 10 * f, y - h), (x - w / 2 + 10 * f, y - h)], roof, a)
            poly(c, [(x - w / 2, y), (x + w / 2, y), (x + w / 2, y + 18 * f), (x - w / 2, y + 18 * f)], shade(roof, 0.75), a)
    if ash > 0:
        c.drawRect(skia.Rect(-400, 600, W + 400, H + 400), P((120, 118, 116), a * ash * 0.6))


def b47(c, t, dur, ctx):
    te = cue(ctx, dur, 'erupted') - 0.4
    tb = cue(ctx, dur, 'buried') - 0.2
    tf = cue(ctx, dur, 'Everything froze') - 0.3
    drain = prog(t, tb, max(1.5, tf - tb + 1.0), smooth)
    with cam(c, t, dur, (1.0, 1.06), ((0, 0), (0, 10))):
        sky(c, lerp_col((40, 100, 130), (40, 40, 44), drain), lerp_col((240, 190, 140), (110, 104, 100), drain), 640)
        ep = prog(t, te, 2.5, ease_out)
        vx, vy = 1300, 640
        if ep > 0:
            for k in range(26):
                ph = (k / 26)
                h = 900 * ep * ph
                rr = 60 + 160 * ph * ep + 20 * math.sin(t * 2 + k)
                circle(c, vx + math.sin(k * 1.7 + t * 0.5) * 40 * ph + ph * 160 * ep, vy - 260 - h, rr, lerp_col((120, 110, 108), (70, 66, 66), ph), 0.95)
            glow(c, vx, vy - 260, 200, 'red', 0.7 * (1 - drain * 0.5))
        volcano(c, vx, vy, 900, 280, 1, t, 0 if ep > 0 else 0.6, lerp_col((92, 80, 70), (70, 68, 68), drain), glowa=0.6 * ep)
        ground(c, 640, lerp_col((120, 140, 90), (100, 100, 100), drain), 1, 4)
        pompeii_oblique(c, t, 1, drain, prog(t, tf, 1.5))
        ashfall(c, t, prog(t, tb - 0.5, 1.0), 160, 47, (140, 136, 132))
    tag(c, 'AD 79', 280, 150, 76, 'amber', 'ink', prog(t, 0.2, 0.4), name='black', weight=400)
    tag(c, 'POMPEII', 520, 600, 48, 'cream', 'ink', prog(t, 0.6, 0.4) * (1 - drain))
    tag(c, 'FROZEN IN PLACE', W / 2, 1010, 60, 'cream', 'ink', prog(t, tf + 0.4, 0.4), name='black', weight=400)


POMP_HL = (5, 2)


def pompeii_plan(c, t, a=1.0, hl=0.0, scaff=0.0, cracks=0.0):
    c.drawRect(skia.Rect(-800, -800, W + 800, H + 800), P((206, 190, 156), a))
    ang = -0.06
    c.save(); c.translate(W / 2, H / 2); c.rotate(math.degrees(ang)); c.translate(-W / 2, -H / 2)
    for i in range(-2, 9):
        for j in range(-3, 13):
            x = 80 + j * 170; y = 80 + i * 130
            w = 150 + (j % 3) * 6; h = 110
            is_hl = (i, j) == POMP_HL
            col = lerp_col((176, 146, 110), 'amber', hl) if is_hl else (176, 146, 110)
            rrect(c, x, y, w, h, 4, col, a)
            for k in range(3):
                c.drawLine(x + w * (k + 1) / 4, y, x + w * (k + 1) / 4, y + h, P(shade(col, 0.82), a, stroke=2))
            c.drawLine(x, y + h / 2, x + w, y + h / 2, P(shade(col, 0.82), a, stroke=2))
            if cracks > 0 and (i * 7 + j * 3) % 4 == 0:
                crack(c, abs(i * 31 + j) + 1, (x + 10, y + 10), (x + w - 20, y + h - 10), cracks, (90, 60, 40), 3, a, 1, 5, 0.3)
            if scaff > 0 and (i * 5 + j * 2) % 5 == 0 or (is_hl and scaff > 0):
                sp = clamp(scaff * 1.5 - ((i + j) % 4) * 0.15)
                for k in range(3):
                    c.drawLine(x + 10 + k * 40, y - 6, x + 10 + k * 40, y + 40 * sp, P(WOODD, a * sp, stroke=4))
                c.drawLine(x + 6, y + 20 * sp, x + 100, y + 20 * sp, P(WOODD, a * sp, stroke=4))
    c.restore()


def b48(c, t, dur, ctx):
    tq = cue(ctx, dur, 'big earthquake') - 0.3
    tr = cue(ctx, dur, 'still being repaired') - 0.4
    tj = cue(ctx, dur, 'In January 2023') - 0.3
    zp = prog(t, tj + 0.4, max(1.5, dur - tj - 0.8), ease_io)
    i, j = POMP_HL
    hx0, hy0 = 80 + j * 170 + 78, 80 + i * 130 + 55
    ca, sa_ = math.cos(-0.06), math.sin(-0.06)
    hx = W / 2 + (hx0 - W / 2) * ca - (hy0 - H / 2) * sa_; hy = H / 2 + (hx0 - W / 2) * sa_ + (hy0 - H / 2) * ca
    shake = (1 - clamp((t - tq) / 1.2)) * 12 if t > tq else 0
    with look(c, lerp(1.0, 2.4, zp), lerp(960, hx, zp) + math.sin(t * 50) * shake, lerp(540, hy - 60, zp)):
        pompeii_plan(c, t, 1, prog(t, tj, 0.5), prog(t, tr, 1.5), prog(t, tq, 1.0))
    tag(c, 'earthquake · AD 62', 380, 140, 50, 'red', 'ink', win(t, tq, tj))
    tag(c, 'still under repair', 1500, 140, 44, 'cream', 'ink', win(t, tr + 0.3, tj + 0.2))
    tag(c, 'POMPEII', 960, 1010, 54, 'amber', 'ink', win(t, 0.1, tj), name='black', weight=400)
    p = prog(t, tj, 0.5)
    if p > 0:
        rrect(c, 460, 60, 1000, 170, 24, 'ink', 0.85 * p, shadow=True)
        text(c, 'HOUSE IX 10,1', W / 2, 135, 64, 'black', 400, 'amber', alpha=p, shadow=False)
        text(c, 'EXCAVATED JANUARY 2023', W / 2, 200, 42, 'sans', 800, 'cream', alpha=p, shadow=False, track=3)


def plumb_bob(c, x, y, s=1.0, a=1.0, t=0):
    sw = math.sin(t * 2) * 8
    c.drawLine(x, y - 120 * s, x + sw, y, P('cream', a, stroke=3))
    poly(c, [(x + sw - 26 * s, y), (x + sw + 26 * s, y), (x + sw, y + 60 * s)], (150, 156, 164), a)


def tool_icon(c, kind, x, y, s=1.0, a=1.0, t=0):
    c.save(); c.translate(x, y); c.scale(s, s)
    if kind == 'plumb':
        plumb_bob(c, 0, -10, 1, a, t)
    elif kind == 'chisel':
        c.rotate(30)
        rrect(c, -12, -90, 24, 120, 6, WOOD, a)
        rrect(c, -9, 30, 18, 70, 3, (160, 166, 172), a)
        poly(c, [(-9, 100), (9, 100), (0, 120)], (190, 196, 200), a)
    elif kind == 'weight':
        poly(c, [(-50, 50), (50, 50), (36, -30), (-36, -30)], (110, 116, 124), a)
        circle(c, 0, -46, 16, (110, 116, 124), a, stroke=8)
        text(c, 'Pb', 0, 30, 36, 'black', 400, (60, 64, 70), alpha=a, shadow=False)
    elif kind == 'axe':
        c.rotate(-20)
        rrect(c, -8, -80, 16, 170, 6, WOOD, a)
        pa = skia.Path(); pa.moveTo(4, -80); pa.lineTo(70, -100); pa.quadTo(84, -60, 70, -20); pa.lineTo(4, -40); pa.close()
        c.drawPath(pa, P((90, 96, 104), a))
    c.restore()


def b49(c, t, dur, ctx):
    tw_ = cue(ctx, dur, 'Walls half built') - 0.3
    ts = cue(ctx, dur, 'Stacks of recycled') - 0.3
    tt = cue(ctx, dur, 'Tools left behind') - 0.3
    with cam(c, t, dur, (1.0, 1.05), ((0, 0), (-20, 0))):
        ground(c, 860, (110, 100, 86), 1, 3)
        # finished wall left, half-built wall stepping down
        rrect(c, 200, 360, 340, 500, 4, (196, 170, 128), 1)
        rrect(c, 200, 340, 340, 30, 4, (180, 96, 70), 1)
        wp = prog(t, tw_, 1.2, lin)
        for row in range(12):
            y = 820 - row * 40
            nb = int(lerp(10, 1, row / 11) * min(1, wp * 1.5 - row * 0.05) + 0.5)
            for k in range(max(0, nb)):
                rrect(c, 560 + k * 64 + (row % 2) * 32, y, 60, 36, 3, shade((190, 120, 90), 0.85 + 0.15 * ((k + row) % 3) / 2), 1)
        crack(c, 3, (300, 360), (420, 860), 1, (90, 70, 50), 4, 1, 2)
        sp = prog(t, ts, 0.8)
        for k in range(10):
            q = clamp(sp * 10 - k)
            if q <= 0:
                break
            rrect(c, 1320 + (k % 2) * 8, 840 - k * 26, 220, 22, 3, (180, 96, 70), q)
        if sp > 0:
            for k in range(7):
                block(c, 1580 + (k % 3) * 70, 820 - (k // 3) * 50, 60, 40, (176, 160, 140), clamp(sp * 7 - k), 0.3)
            tag(c, 'recycled tile & stone', 1480, 1000, 38, 'cream', 'ink', sp)
        tools = [('plumb', 'plumb bobs', 'plumb'), ('chisel', 'a chisel', 'chisel'), ('weight', 'lead weight', 'weight'), ('axe', 'iron axe', 'axe')]
        for k, (ph, lab, kind) in enumerate(tools):
            t0 = cue(ctx, dur, ph) - 0.2 if ph in ctx['beat']['say'] else tt + 0.5 + k * 0.5
            p = prog(t, t0, 0.5, back)
            if p <= 0:
                continue
            x = 360 + k * 400; y = 200
            circle(c, x, y, 90 * p, 'ink', 0.7)
            tool_icon(c, kind, x, y + 6, 0.7 * p, clamp(p), t)
            tag(c, lab, x, y + 140, 34, 'amber', 'ink', clamp(p))
        tag(c, 'walls half built', 700, 1000, 38, 'cream', 'ink', prog(t, tw_ + 0.6, 0.4))


def b50(c, t, dur, ctx):
    tq = cue(ctx, dur, "'I expected") - 0.2
    with cam(c, t, dur, (1.0, 1.05)):
        ground(c, 860, (90, 84, 74), 1, 3)
        for k, (x, w, h, q) in enumerate(((360, 340, 160, 0.1), (900, 420, 200, 0.3), (1500, 360, 170, 0.15))):
            heap(c, x, 870, w, h, 1, 80 + k, (120, 112, 104), q)
        for k in range(4):
            ph = (t * 0.08 + k * 0.27) % 1
            x = lerp(-100, W + 100, ph) if k % 2 == 0 else lerp(W + 100, -100, ph)
            ga = 0.6 * (0.6 + 0.4 * math.sin(t * 1.5 + k)) * prog(t, 0.6, 1.0)
            glow(c, x, 760, 120, 'cream', ga * 0.5)
            roman_worker(c, x, 900, 260, ga, (220, 236, 240), walk=t + k)
        tag(c, 'A TIME CAPSULE', W / 2, 150, 70, 'amber', 'ink', prog(t, 0.3, 0.4) * win(t, 0, tq + 0.3), name='black', weight=400)
        q = '\u201CI expected to see Roman workers walking between the piles with their tools.\u201D'
        qa = prog(t, tq, 0.4)
        rrect(c, 160, 120, 1600, 300, 26, 'ink', 0.6 * qa)
        text(c, q, W / 2, 210, 60, 'serif', 400, 'cream', alpha=qa, maxw=1450, reveal=prog(t, tq, max(1.5, dur - tq - 1.5), lin))
        text(c, '\u2014 Admir Masic', W / 2, 385, 34, 'sans', 700, 'muted', alpha=prog(t, dur - 1.2, 0.4))


def b51(c, t, dur, ctx):
    th_ = cue(ctx, dur, 'large heap') - 0.4
    tw_ = cue(ctx, dur, 'waiting for water') - 0.4
    ti = cue(ctx, dur, 'Inside it') - 0.3
    with cam(c, t, dur, (1.0, 1.06)):
        ground(c, 900, (90, 84, 74), 1, 3)
        hp = prog(t, 0.2, 1.0, ease_out)
        heap(c, 960, 910, 1100 * hp, 480 * hp, 1, 90, (110, 104, 100), 0.12, 500)
        tag(c, 'dry, pre-mixed', 960, 330, 44, 'cream', 'ink', prog(t, th_, 0.4) * win(t, th_, ti + 0.2))
        tag(c, 'waiting for water', 960, 390, 40, WATERC, 'ink', prog(t, tw_, 0.4) * win(t, tw_, ti + 0.2))
        mp = prog(t, ti - 0.4, 1.0, ease_io)
        if mp > 0:
            mx = lerp(1700, 1000 + 80 * math.sin(t * 0.7), mp); my = lerp(200, 700, mp)
            r = 210
            c.save(); clip = skia.Path(); clip.addCircle(mx, my, r); c.clipPath(clip, doAntiAlias=True)
            c.drawRect(skia.Rect(mx - r, my - r, mx + r, my + r), P((70, 66, 66), 1))
            rr = rng(int(mx // 40) * 0 + 5).random((90, 3))
            for (u, v, s) in rr:
                px = mx - r + u * 2 * r; py = my - r + v * 2 * r
                if s < 0.28:
                    circle(c, px, py, 12 + 10 * s, LIMEW, 1)
                    circle(c, px - 4, py - 4, 4, 'white', 1)
                else:
                    poly(c, [(px - 10, py - 6), (px + 4, py - 12), (px + 12, py + 2), (px, py + 12), (px - 12, py + 6)], shade((90, 84, 86), 0.6 + 0.6 * s), 1)
            c.restore()
            magnify_ring(c, mx, my, r, 1)
            lp = prog(t, ti + 0.8, 0.5)
            tag(c, 'quicklime', mx - r - 30, my - 60, 40, LIMEW, 'ink', lp, align='right')
            tag(c, 'volcanic ash', mx - r - 30, my + 20, 40, (180, 176, 176), 'ink', lp, align='right')
        lp = prog(t, ti + 1.6, 0.5)
        if lp > 0:
            rrect(c, 360, 80, 1200, 130, 26, 'ink', 0.82 * lp)
            text(c, 'DRY PRE-MIX: *QUICKLIME + ASH*', W / 2, 168, 62, 'black', 400, 'cream', alpha=lp, shadow=False)


def journal_card(c, x, y, a=1.0, s=1.0):
    c.save(); c.translate(x, y); c.scale(s, s); c.rotate(4)
    rrect(c, -230, -300, 460, 600, 10, (245, 242, 236), a, shadow=True)
    rrect(c, -230, -300, 460, 120, 10, (30, 60, 90), a)
    text(c, 'nature', -180, -220, 56, 'serif', 400, 'white', align='left', alpha=a, shadow=False)
    text(c, 'communications', -180, -190, 30, 'sans', 600, (200, 220, 240), align='left', alpha=a, shadow=False)
    for k in range(9):
        rrect(c, -190, -140 + k * 44, 380 - (k % 3) * 60, 16, 6, (200, 200, 196), a)
    text(c, '2025', 0, 270, 64, 'black', 400, (30, 60, 90), alpha=a, shadow=False)
    c.restore()


def b52(c, t, dur, ctx):
    tc = cue(ctx, dur, 'clearest evidence') - 0.4
    tj = cue(ctx, dur, 'The 2025 study') - 0.3
    with cam(c, t, dur, (1.0, 1.04)):
        ground(c, 900, (90, 84, 74), 1, 3)
        heap(c, 700, 910, 900, 400, 1, 90, (110, 104, 100), 0.12, 400)
        kp = prog(t, 0.3, 0.5, back)
        if kp > 0:
            glow(c, 700, 520, 300 * kp, 'amber', 0.4)
            check(c, 700, 520, 300 * kp, 'amber', 1, prog(t, 0.3, 0.5))
        tag(c, 'STEP 1 OF HOT MIXING', 700, 200, 56, 'amber', 'ink', prog(t, 0.6, 0.4), name='black', weight=400)
        tag(c, 'the clearest evidence yet', 700, 290, 42, 'cream', 'ink', prog(t, tc, 0.4))
        jp = prog(t, tj, 0.6, ease_out)
        if jp > 0:
            journal_card(c, lerp(W + 400, 1480, jp), 560, 1, 0.95)


def b53(c, t, dur, ctx):
    tq = cue(ctx, dur, "'This material") - 0.2
    gp = prog(t, 0.4, max(2.0, tq), smooth)
    with cam(c, t, dur, (1.0, 1.05)):
        cx, cy, r = 760, 520, 400
        c.save(); clip = skia.Path(); clip.addCircle(cx, cy, r); c.clipPath(clip, doAntiAlias=True)
        c.drawRect(skia.Rect(cx - r, cy - r, cx + r, cy + r), P((64, 70, 74), 1))
        speckle(c, cx - r, cy - r, 2 * r, 2 * r, 53, 200, (40, 44, 48), 0.5, 3)
        pts = []
        for k in range(14):
            ang = k * 2 * math.pi / 14
            q = 200 * (0.85 + 0.15 * math.sin(k * 2.3))
            pts.append((cx + math.cos(ang) * q, cy + math.sin(ang) * q))
        rim = [(cx + (x - cx) * (1 + 0.18 * gp), cy + (y - cy) * (1 + 0.18 * gp)) for x, y in pts]
        glow(c, cx, cy, 300, CRYST, 0.35 * gp)
        poly(c, rim, CRYST, gp * 0.85)
        for k, (x, y) in enumerate(rim):
            needle(c, x, y, x + (x - cx) * 0.12 * gp, y + (y - cy) * 0.12 * gp, gp, (255, 255, 255), 4)
        poly(c, pts, PUMICE, 1)
        rr = rng(5).random((24, 3))
        for (u, v, s) in rr:
            circle(c, cx - 140 + u * 280, cy - 140 + v * 280, 8 + 14 * s, (180, 170, 150), 1)
        c.restore()
        circle(c, cx, cy, r + 10, (20, 24, 26), 1, stroke=24)
        tag(c, 'PUMICE', cx, cy + 20, 50, INK, 'cream', prog(t, 0.3, 0.4), name='black', weight=400, bga=0.85)
        tag(c, 'new minerals grow', 1420, 300, 46, CRYST, 'ink', prog(t, 1.0, 0.4))
        qa = prog(t, tq, 0.4)
        text(c, '\u201CThis material can heal itself over *thousands of years.\u201D*', 1460, 520, 64, 'serif', 400, 'cream', alpha=qa,
             maxw=760, reveal=prog(t, tq, 2.0, lin))
        text(c, '\u2014 Admir Masic', 1460, 900, 36, 'sans', 700, 'muted', alpha=prog(t, tq + 1.5, 0.4))


def lightning(c, x, y, h, a=1.0, col='amber'):
    pts = [(x + 30, y - h / 2), (x - 20, y - 10), (x + 16, y - 6), (x - 30, y + h / 2), (x + 34, y - 30), (x, y - 34), (x + 50, y - h / 2)]
    glow(c, x, y, h * 0.7, col, 0.4 * a)
    poly(c, pts, col, a)


def b54(c, t, dur, ctx):
    tv = cue(ctx, dur, 'who appears to describe') - 0.3
    tq = cue(ctx, dur, "'Having") - 0.2
    with cam(c, t, dur, (1.0, 1.04)):
        sp = prog(t, 0.1, 0.6, ease_out)
        scroll_sheet(c, 180, 180, 620, 520, sp, 1)
        text(c, 'VITRUVIUS', 490, 260, 40, 'sans', 800, (90, 50, 20), alpha=sp, shadow=False, track=4)
        for k in range(6):
            y = 330 + k * 62
            if k == 3:
                hp = prog(t, tv, 0.6)
                rrect(c, 220, y - 40, 540, 58, 8, 'amber', hp * 0.8)
                text(c, 'slake the lime in water first', 490, y, 34, 'hand', 700, (60, 34, 18), alpha=sp * max(0.4, hp), shadow=False)
            else:
                rrect(c, 240, y - 20, [480, 440, 500, 0, 460, 380][k], 14, 6, (120, 84, 50), sp * 0.6)
        hp2 = prog(t, tv + 1.0, 0.5, back)
        if hp2 > 0:
            c.save(); c.translate(1440, 640); c.scale(hp2, hp2)
            rrect(c, -330, -380, 660, 540, 26, 'panel', 0.9, shadow=True)
            heap(c, 0, 120, 480, 260, 1, 90, (110, 104, 100), 0.15, 260)
            text(c, 'POMPEII HEAP', 0, -300, 46, 'black', 400, 'amber', shadow=False)
            text(c, 'dry quicklime, no soaking', 0, -240, 34, 'sans', 700, 'cream', shadow=False)
            c.restore()
            lp = prog(t, tv + 1.4, 0.3, back)
            c.save(); c.translate(1000, 460); c.scale(lp, lp)
            lightning(c, 0, 0, 260, clamp(lp))
            text(c, 'VS', 0, 190, 70, 'black', 400, 'cream')
            c.restore()
        qa = prog(t, tq, 0.4)
        rrect(c, 120, 830, 1680, 200, 24, 'ink', 0.65 * qa)
        text(c, '\u201CHaving a lot of respect for Vitruvius, it was difficult to suggest that his description may be inaccurate.\u201D',
             W / 2, 900, 44, 'serif', 400, 'cream', alpha=qa, maxw=1560, reveal=prog(t, tq, max(1.5, dur - tq - 1.2), lin))
        text(c, '\u2014 Admir Masic', W / 2, 1010, 30, 'sans', 700, 'muted', alpha=prog(t, dur - 1.0, 0.4))


def b55(c, t, dur, ctx):
    th_ = cue(ctx, dur, 'mentions heat') - 0.3
    tl = cue(ctx, dur, 'Either way') - 0.3
    tq = cue(ctx, dur, 'can we use it') - 0.6
    mp = prog(t, th_, 1.4, ease_io)
    with cam(c, t, dur, (1.0, 1.04)):
        if mp < 1:
            a = 1 - mp
            c.save(); c.translate(lerp(0, 470, mp), 0)
            scroll_sheet(c, 180, 260, 520, 420, a, 1)
            text(c, '\u2026 with *heat* \u2026', 440, 480, 46, 'hand', 700, (60, 34, 18), accent=(200, 80, 20), alpha=a * prog(t, 0.6, 0.4), shadow=False)
            c.restore()
            c.save(); c.translate(lerp(0, -470, mp), 0)
            heap(c, 1460, 700, 520, 300, a, 90, (110, 104, 100), 0.15, 260)
            c.restore()
        flash(c, t, th_ + 1.3, 0.3, 'amber')
        cp = prog(t, th_ + 1.2, 0.5, back)
        move = prog(t, tq - 0.2, 1.2, ease_io)
        if cp > 0:
            sk = prog(t, tq - 0.4, 1.2)
            modern_skyline(c, 1500, 980, 0.55, sk, (24, 44, 56), t)
            cx = lerp(W / 2, 760, move); cy = lerp(500, 460, move); s = cp * lerp(1, 0.75, move)
            c.save(); c.translate(cx, cy); c.scale(s, s)
            rrect(c, -640, -200, 1280, 400, 30, (245, 236, 216), 1, shadow=True)
            rrect(c, -640, -200, 1280, 80, 30, 'amber', 1)
            text(c, 'THE RECIPE', 0, -142, 46, 'black', 400, INK, shadow=False, track=4)
            items = ['QUICKLIME', 'VOLCANIC ASH', 'WATER', 'HEAT']
            fnt = font('black', 40, 400); ws = [tw(it, fnt) for it in items]; gapw = 80
            xx = -(sum(ws) + gapw * 3) / 2
            for k, it in enumerate(items):
                text(c, it, xx, 60, 40, 'black', 400, [(60, 60, 60), (90, 80, 84), (40, 120, 170), (200, 80, 20)][k], align='left', shadow=False, maxw=9999)
                xx += ws[k]
                if k < 3:
                    text(c, '+', xx + gapw / 2, 60, 56, 'black', 400, 'gold', shadow=False)
                xx += gapw
            check(c, 0, 140, 60, 'green', 1, prog(t, tl, 0.4))
            c.restore()
            if t > tl:
                tag(c, 'NO LONGER LOST', cx, cy - 280 * s, 54, 'amber', 'ink', prog(t, tl + 0.2, 0.4), name='black', weight=400)
        qp = prog(t, tq + 0.6, 0.4, back)
        if qp > 0:
            qmark(c, 1500, 360, 300 * qp, 'amber', clamp(qp))


# =====================================================================================
# CHAPTER 7: What we're stealing back
# =====================================================================================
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


def b56(c, t, dur, ctx):
    tw_ = cue(ctx, dur, "It's weaker") - 0.3
    tsl = cue(ctx, dur, 'gains strength slowly') - 0.3
    tsk = cue(ctx, dur, "You couldn't") - 0.3
    a1 = win(t, -1, tsk + 0.2)
    if a1 > 0:
        with cam(c, t, dur, (1.0, 1.04)):
            mode = 0 if t < tw_ else 1
            tilt = kf(t, [(0, 0.0), (0.8, -0.18), (tw_, -0.18), (tw_ + 0.8, 0.2)], ease_io)
            lab = 'LIFESPAN' if mode == 0 else 'STRENGTH'
            def lf_(c_, x, y, a):
                block(c_, x - 60, y - 70, 110, 70, MODERN, a, 0.3)
                text(c_, 'MODERN', x, y + 80, 40, 'black', 400, 'cream', alpha=a)
            def rf_(c_, x, y, a):
                block(c_, x - 60, y - 70, 110, 70, ROMAN, a, 0.3)
                text(c_, 'ROMAN', x, y + 80, 40, 'black', 400, 'amber', alpha=a)
            balance(c, W / 2, 420, tilt, a1, lf_, rf_)
            text(c, lab, W / 2, 200, 84, 'black', 400, 'cream', alpha=a1)
            tag(c, 'not a miracle material', W / 2, 1000, 44, 'cream', 'ink', a1 * win(t, 0.3, tw_))
            tag(c, 'slow to gain strength', W / 2, 1000, 44, 'cream', 'ink', a1 * win(t, tsl, tsk + 0.5))
    a2 = win(t, tsk, dur + 1)
    if a2 > 0:
        with cam(c, t - tsk, dur - tsk, (1.0, 1.05)):
            ground(c, 900, (40, 60, 62), a2, 2)
            wob = math.sin((t - tsk) * 6) * 4 * prog(t, tsk + 0.4, 0.5)
            c.save(); c.translate(960, 900); c.rotate(wob)
            rrect(c, -110, -640, 220, 640, 6, ROMAN, a2)
            for fl in range(18):
                c.drawLine(-110, -620 + fl * 35, 110, -620 + fl * 35, P(ROMAND, a2, stroke=3))
            speckle(c, -110, -640, 220, 640, 4, 120, (120, 104, 84), a2 * 0.6, 3)
            c.restore()
            crack(c, 9, (900, 600), (1000, 900), prog(t, tsk + 0.8, 0.8), (60, 40, 30), 6, a2, 2)
            cross(c, 960, 520, 300, 'red', a2, prog(t, tsk + 1.3, 0.5))
            tag(c, 'NO ROMAN SKYSCRAPERS', W / 2, 140, 60, 'cream', 'ink', a2 * prog(t, tsk + 0.3, 0.4), name='black', weight=400)


def b57(c, t, dur, ctx):
    tb = cue(ctx, dur, 'Engineers are borrowing') - 0.3
    tm = cue(ctx, dur, 'to market') - 0.6
    tq = cue(ctx, dur, "'We don't") - 0.2
    with cam(c, t, dur, (1.0, 1.04)):
        op = prog(t, tb, 0.6, ease_out)
        bx, by_ = 960, 640
        rrect(c, bx - 260, by_, 520, 220, 16, (190, 70, 50), 1, shadow=True)
        rrect(c, bx - 260, by_ + 40, 520, 16, 4, (150, 50, 36), 1)
        rrect(c, bx - 260, by_ - 60 - 260 * op, 520, 60, 14, (210, 84, 60), 1 - op)
        rrect(c, bx - 60, by_ - 30 - 0 * op, 120, 30, 10, None, 1 - op, stroke=((150, 50, 36), 10))
        cards = [('SELF-HEALING', 'lime clasts', LIMEW), ('VOLCANIC ASH', 'less cement', (150, 146, 150)), ('SEAWATER', 'mineral growth', SEAL)]
        for k, (big, small, col) in enumerate(cards):
            p = prog(t, tb + 0.5 + k * 0.6, 0.6, back)
            if p <= 0:
                continue
            x = lerp(bx, 420 + k * 540, p); y = lerp(by_, 330, p)
            c.save(); c.translate(x, y); c.scale(p, p); c.rotate((k - 1) * 4)
            rrect(c, -230, -110, 460, 220, 20, 'ink', 0.9, shadow=True)
            rrect(c, -230, -110, 20, 220, 8, col, 1)
            text(c, big, 10, -10, 46, 'black', 400, 'cream', shadow=False, maxw=420)
            text(c, small, 10, 50, 36, 'sans', 600, col, shadow=False)
            c.restore()
        tag(c, 'Roman-inspired, self-healing concrete', W / 2, 140, 44, 'amber', 'ink', win(t, tm, tq))
        qa = prog(t, tq, 0.4)
        text(c, '\u201CWe don\u2019t want to completely copy Roman concrete today.\u201D', W / 2, 960, 50, 'serif', 400, 'cream', alpha=qa,
             maxw=1600, reveal=prog(t, tq, 1.6, lin))
        text(c, '\u2014 Admir Masic', W / 2, 1030, 30, 'sans', 700, 'muted', alpha=prog(t, tq + 1.4, 0.4))


def steel_skeleton(c, x, by, s=1.0, a=1.0, crumble=0.0, t=0):
    c.save(); c.translate(x, by); c.scale(s, s)
    r = rng(58)
    for k in range(5):
        xx = -200 + k * 100
        drop = crumble * (60 + r.random() * 200) * (1 if k % 2 else 0.6)
        col = lerp_col(STEEL, RUST, 0.6 + 0.4 * crumble)
        c.drawLine(xx, 0, xx + r.random() * 10 * crumble, -360 + drop, P(col, a, stroke=14))
    for j in range(4):
        y = -80 - j * 90
        L = 400 * (1 - crumble * (0.3 + 0.4 * r.random()))
        c.drawLine(-200, y + crumble * j * 30, -200 + L, y + crumble * (j * 40 + 30), P(lerp_col(STEEL, RUST, 0.7), a, stroke=10))
    for k in range(int(12 * crumble)):
        ph = (t * 0.5 + k * 0.13) % 1
        rrect(c, -200 + (k * 73) % 400, -300 + ph * 300, 14, 8, 2, RUST, a * (1 - ph))
    c.restore()


def b58(c, t, dur, ctx):
    tw_ = cue(ctx, dur, 'tidal power lagoon') - 0.6
    ty = cue(ctx, dur, 'one hundred twenty years') - 0.3
    tm = cue(ctx, dur, "'a mass") - 0.6
    a1 = win(t, -1, tm + 0.3)
    if a1 > 0:
        zp = prog(t, tw_ - 0.6, 2.0, ease_io)
        s = lerp(7.5, 30.0, zp)
        cx_, cy_ = geo(*kf(t, [(0, (-3.0, 54.5)), (tw_ - 0.6, (-3.0, 54.5)), (tw_ + 1.4, (-3.95, 51.7))]))
        to = wmap(c, cx_, cy_, s, a1, hl={'gb': (64, 132, 118)})
        sx, sy = gto(to, *SWAN)
        pin(c, sx, sy, t, 'Swansea, Wales', a1, tw_ - 0.2, side='right', size=44)
        lp = prog(t, tw_ + 1.6, 1.4, smooth)
        if lp > 0:
            kk = s / 30
            pts = [(sx + 10 * kk + math.cos(math.pi - k / 16 * math.pi) * 60 * kk, sy + 18 * kk + math.sin(k / 16 * math.pi) * 70 * kk) for k in range(17)]
            pa = path(pts, close=True)
            c.drawPath(pa, P((40, 120, 160), a1 * 0.5 * lp))
            polyline(c, pts, 'amber', a1, 10, lp)
            tag(c, 'proposed tidal lagoon', sx + 40, sy + 150 * s / 30, 38, 'amber', 'ink', a1 * prog(t, tw_ + 2.4, 0.4), align='left')
        yp = prog(t, ty, 0.4)
        if yp > 0:
            rrect(c, 120, 80, 640, 170, 24, 'ink', 0.82 * yp * a1)
            text(c, '~120 YEARS', 440, 170, 80, 'black', 400, 'amber', alpha=yp * a1, shadow=False)
            text(c, 'to pay for itself', 440, 225, 36, 'sans', 700, 'cream', alpha=yp * a1, shadow=False)
    a2 = win(t, tm, dur + 1)
    if a2 > 0:
        with cam(c, t - tm, dur - tm, (1.0, 1.05)):
            sea(c, 800, t, a2, (30, 90, 110), (6, 30, 44), 8, hla=0.3)
            steel_skeleton(c, 960, 820, 1.4, a2, prog(t, tm + 0.6, 2.4, smooth), t)
        text(c, '\u201Ca mass of *corroding steel\u201D*', W / 2, 200, 80, 'serif', 400, 'cream', alpha=a2, reveal=prog(t, tm + 0.2, 1.2))
        text(c, '\u2014 Marie Jackson', W / 2, 290, 36, 'sans', 700, 'muted', alpha=prog(t, tm + 1.2, 0.4))


def b59(c, t, dur, ctx):
    t8 = cue(ctx, dur, 'roughly eight percent') - 0.3
    tk = cue(ctx, dur, 'Modern cement kilns') - 0.3
    tr = cue(ctx, dur, 'Roman lime') - 0.3
    a1 = win(t, -1, tk + 0.2)
    if a1 > 0:
        with cam(c, t, dur, (1.0, 1.05)):
            gx, gy, r = 760, 560, 330
            p = skia.Paint(AntiAlias=True)
            p.setShader(skia.GradientShader.MakeRadial((gx - 100, gy - 120), r * 1.5, [C((60, 140, 170), a1), C((16, 50, 70), a1)]))
            c.drawCircle(gx, gy, r, p)
            rr = rng(59)
            for k in range(7):
                cx_ = gx + (rr.random() - 0.5) * r * 1.2 + math.sin(t * 0.3) * 10; cy_ = gy + (rr.random() - 0.5) * r * 1.2
                c.save(); clip = skia.Path(); clip.addCircle(gx, gy, r); c.clipPath(clip, doAntiAlias=True)
                c.drawOval(skia.Rect(cx_ - 90, cy_ - 50, cx_ + 90, cy_ + 60), P((90, 160, 110), a1 * 0.9))
                c.restore()
            for k in range(1, 4):
                c.drawOval(skia.Rect(gx - r * k / 4, gy - r, gx + r * k / 4, gy + r), P('white', a1 * 0.12, stroke=2))
            sp = prog(t, t8, 0.7, back)
            if sp > 0:
                ang0 = -90; sw = 360 * 0.08
                mid = math.radians(ang0 + sw / 2)
                ox, oy = math.cos(mid) * 40 * sp, math.sin(mid) * 40 * sp
                pa = skia.Path(); pa.moveTo(gx + ox, gy + oy); pa.arcTo(skia.Rect(gx - r + ox, gy - r + oy, gx + r + ox, gy + r + oy), ang0, sw * clamp(sp), False); pa.close()
                glow(c, gx + ox + math.cos(mid) * r * 0.6, gy + oy + math.sin(mid) * r * 0.6, 200, 'amber', 0.5 * a1)
                c.drawPath(pa, P('amber', a1))
                c.drawPath(pa, P('cream', a1, stroke=4))
            text(c, '~8%', 1420, 520, 220, 'black', 400, 'amber', alpha=a1 * prog(t, t8 + 0.2, 0.4))
            text(c, 'of global greenhouse emissions', 1420, 620, 44, 'sans', 700, 'cream', alpha=a1 * prog(t, t8 + 0.4, 0.4), maxw=700)
            text(c, 'come from making cement', 1420, 680, 44, 'sans', 700, 'cream', alpha=a1 * prog(t, t8 + 0.4, 0.4), maxw=700)
    a2 = win(t, tk, dur + 1)
    if a2 > 0:
        with cam(c, t - tk, dur - tk, (1.0, 1.04)):
            for k, (lab, frac, col, t0, sub) in enumerate((('1,450°C', 0.95, 'red', tk, 'MODERN CEMENT KILN'), ('~900°C', 0.58, 'amber', tr, 'ROMAN LIME KILN'))):
                x = 640 + k * 640
                p = prog(t, t0, 0.4)
                if p <= 0:
                    continue
                thermometer(c, x, 800, 520, frac * prog(t, t0, 1.4, ease_out), a2 * p, col)
                text(c, lab, x, 190, 96, 'black', 400, col, alpha=a2 * p)
                text(c, sub, x, 960, 38, 'sans', 800, 'cream', alpha=a2 * p, track=2)


def bag(c, x, y, label, col, a=1.0, s=1.0, txt=INK):
    c.save(); c.translate(x, y); c.scale(s, s)
    pa = skia.Path(); pa.moveTo(-110, -150); pa.quadTo(0, -175, 110, -150); pa.lineTo(125, 140); pa.quadTo(0, 160, -125, 140); pa.close()
    c.drawPath(pa, P(col, a))
    c.drawPath(pa, P(shade(col, 0.7), a, stroke=4))
    text(c, label, 0, 20, 40 if len(label) < 7 else 34, 'black', 400, txt, alpha=a, shadow=False, maxw=220)
    c.restore()


def b60(c, t, dur, ctx):
    tl = cue(ctx, dur, 'And concrete that heals') - 0.3
    te = cue(ctx, dur, 'Every repair') - 0.3
    a1 = win(t, -1, tl + 0.2)
    if a1 > 0:
        with cam(c, t, dur, (1.0, 1.05)):
            sw = prog(t, 0.8, 1.4, ease_io)
            for k in range(3):
                is_ash = k == 2 and sw > 0.5
                x = 620 + k * 280
                yo = 0
                if k == 2:
                    yo = -math.sin(sw * math.pi) * 200
                bag(c, x, 560 + yo, 'ASH' if is_ash else 'CEMENT', (110, 108, 112) if is_ash else (214, 206, 190), a1, 1, 'cream' if is_ash else INK)
            tag(c, 'replace part of the cement', W / 2, 860, 48, 'cream', 'ink', a1 * prog(t, 1.2, 0.5))
            if sw > 0.6:
                tag(c, 'LESS CO2', 1500, 360, 54, 'green', 'ink', a1 * prog(t, 2.0, 0.4), name='black', weight=400)
    a2 = win(t, tl, dur + 1)
    if a2 > 0:
        with cam(c, t - tl, dur - tl, (1.0, 1.04)):
            span = max(2.4, te - tl - 0.2)
            u = prog(t, tl + 0.3, span, lin)
            x0, x1 = 460, 1720
            shrink = prog(t, te + 0.3, 1.0)
            for row, (lab, y) in enumerate((('MODERN', 520), ('SELF-HEALING', 900))):
                text(c, lab, 420, y - 20, 40, 'black', 400, 'cream' if row == 0 else 'amber', align='right', alpha=a2)
                line(c, x0, y, x1, y, 'muted', a2, 4)
                line(c, x0, y, lerp(x0, x1, u), y, 'cream', a2, 4)
                circle(c, lerp(x0, x1, u), y, 10, 'amber', a2)
                if row == 0:
                    for k in range(3):
                        bx = lerp(x0, x1, (k + 0.5) / 3)
                        f = clamp((u - k / 3) * 3)
                        if f <= 0:
                            continue
                        grow = prog(f, 0.0, 0.2)
                        fall = prog(f, 0.75, 0.2) if k < 2 else 0
                        bh = 220 * grow * (1 - fall)
                        rrect(c, bx - 60, y - bh, 120, bh, 4, MODERN, a2)
                        for fl in range(int(bh / 40)):
                            c.drawLine(bx - 60, y - bh + 20 + fl * 40, bx + 60, y - bh + 20 + fl * 40, P(MODERND, a2, stroke=3))
                        if fall > 0:
                            for j in range(6):
                                block(c, bx - 80 + j * 28, y - 22 - (j % 2) * 16, 24, 16, MODERN, a2 * fall, 0.3)
                            ca = a2 * fall * (1 - shrink * 0.7)
                            cs = lerp(1, 0.5, shrink)
                            for j in range(3):
                                circle(c, bx + 160 - 44 * cs + j * 44 * cs, y - 300 - (j % 2) * 24 * cs, 46 * cs, (120, 120, 126), ca)
                            text(c, 'CO2', bx + 160, y - 290, 34 * cs, 'black', 400, 'cream', alpha=ca)
                            tag(c, 'REBUILD', bx + 180, y - 40, 30, 'red', 'ink', a2 * fall)
                else:
                    rrect(c, x0 + 20, y - 220, 120, 220, 4, ROMAN, a2)
                    glow(c, x0 + 80, y - 110, 170, 'amber', 0.25 * a2)
                    check(c, x0 + 80, y - 280, 60, 'green', a2, prog(t, tl + 1.0, 0.4))
                    tag(c, 'still standing', lerp(x0, x1, u), y - 50, 32, 'amber', 'ink', a2 * prog(u, 0.6, 0.1))
            tag(c, 'EVERY SKIPPED REPAIR = LESS POLLUTION', W / 2, 1020, 50, 'amber', 'ink', prog(t, te, 0.4), name='black', weight=400)


def b61(c, t, dur, ctx):
    items = [('no steel to rust', 'NO RUSTING STEEL'), ('like domes and arches', 'SHAPES IN COMPRESSION'), ('the concrete itself was alive', 'REACTIVE CONCRETE')]
    with cam(c, t, dur, (1.0, 1.04)):
        text(c, 'WHY THEY\u2019RE STILL STANDING', W / 2, 170, 76, 'black', 400, 'cream', alpha=prog(t, 0.1, 0.4), reveal=prog(t, 0.1, 1.0))
        for k, (ph, lab) in enumerate(items):
            t0 = cue(ctx, dur, ph) - 0.4
            p = prog(t, t0, 0.5, ease_out)
            if p <= 0:
                continue
            y = 380 + k * 220
            rrect(c, 260 + (1 - p) * 80, y - 90, 1400, 170, 24, 'panel', 0.9 * p, shadow=True)
            check(c, 360, y - 5, 90, 'green', p, prog(t, t0 + 0.2, 0.4))
            text(c, lab, 460, y + 20, 56, 'black', 400, 'cream', align='left', alpha=p)
            ix = 1530
            if k == 0:
                c.save(); c.translate(ix, y - 5); c.rotate(-20); rebar_rod(c, -80, 80, 0, 24, p, rust=0.7); c.restore()
                cross(c, ix, y - 5, 100, 'red', p, prog(t, t0 + 0.4, 0.4))
            elif k == 1:
                arch(c, ix, y + 60, 180, 150, 34, 'stone', p)
                for j in (-1, 0, 1):
                    arrow(c, ix + j * 60, y - 140, ix + j * 60, y - 80, 'amber', p * (0.6 + 0.4 * math.sin(t * 4 + j)), 6, 1, 18)
            else:
                for j in range(6):
                    ang = j * math.pi / 3 + t * 0.5
                    needle(c, ix, y - 5, ix + math.cos(ang) * 60 * p, y - 5 + math.sin(ang) * 60 * p, p, CRYST, 6)
                circle(c, ix, y - 5, 16, LIMEW, p)


def b62(c, t, dur, ctx):
    items = [('Volcanic ash', 'REACTS WITH WATER'), ('Seawater', 'GROWS CRYSTALS'), ('hot-mixed lime', 'PATCHES CRACKS')]
    tsn = cue(ctx, dur, 'for centuries') - 0.9
    snap = prog(t, tsn, 0.7, ease_in)
    with cam(c, t, dur, (1.0, 1.04)):
        for k, (ph, lab) in enumerate(items):
            t0 = cue(ctx, dur, ph) - 0.3
            p = prog(t, t0, 0.5, back)
            if p <= 0:
                continue
            x = lerp(420 + k * 540, 960, snap); y = lerp(500, 560, snap); s = p * lerp(1, 0.4, snap)
            a = 1 - snap * 0.95
            c.save(); c.translate(x, y); c.scale(s, s)
            circle(c, 0, 0, 220, 'ink', 0.45 * a)
            circle(c, 0, 0, 220, 'amber', a, stroke=5)
            if k == 0:
                volcano(c, 0, 120, 340, 210, a, t, 1, glowa=0.6)
            elif k == 1:
                wave_icon(c, 10, 10, 1.05, a, t)
            else:
                chunk_icon(c, -20, 0, 0.95, a, t)
            c.restore()
            text(c, lab, 420 + k * 540, 830, 40, 'black', 400, 'amber', alpha=clamp(p) * (1 - clamp(snap * 3)))
        if snap > 0:
            bp = prog(t, tsn + 0.6, 0.5, back)
            if bp > 0:
                flash(c, t, tsn + 0.6, 0.4, 'amber')
                c.save(); c.translate(960, 560); c.scale(bp, bp)
                roman_block(c, -300, 200, 600, 400, 1, glowa=0.7, col=(120, 110, 96), clasts=1)
                c.restore()
                text(c, 'ROMAN CONCRETE', W / 2, 930, 80, 'black', 400, 'cream', alpha=clamp(bp))


def b63(c, t, dur, ctx):
    tp = cue(ctx, dur, 'turned out') - 0.4
    pull = prog(t, tp, max(2.0, dur - tp - 0.6), ease_io)
    a1 = 1 - prog(t, tp + 0.2, 0.8)
    if a1 > 0:
        z = lerp(1.0, 0.3, pull)
        with look(c, 1.0 + 0.08 * t / dur, 960, 540):
            c.save(); c.translate(960, 540); c.scale(z, z); c.translate(-960, -540)
            macro_concrete(c, a1, 12)
            glow(c, 960, 540, 260 + 30 * math.sin(t * 3), 'cream', 0.8 * a1)
            clast(c, 960, 540, 90, a1, 5)
            c.restore()
    a2 = prog(t, tp + 0.2, 0.8)
    if a2 > 0:
        cx, by, R = 1060, 960, 330
        with look(c, lerp(4.0, 1.0, pull), lerp(cx + R + 40, 960, pull), lerp(by - R - 120, 540, pull)):
            pantheon_section(c, cx, by, R, a2, sunbeam=prog(t, tp + 1.0, 1.0), beam_ang=lerp(0.35, 0.1, t / dur), t=t)
            glow(c, cx + R + 40, by - R - 120, 60, 'cream', a2 * (0.7 + 0.3 * math.sin(t * 4)))
            circle(c, cx + R + 40, by - R - 120, 9, LIMEW, a2)
    tag(c, 'ONE OF THE SECRETS', W / 2, 130, 64, 'amber', 'ink', prog(t, cue(ctx, dur, 'one of the secrets') - 0.3, 0.4), name='black', weight=400)


def b64(c, t, dur, ctx):
    tm = cue(ctx, dur, 'There are more') - 0.3
    pull = prog(t, 0.0, dur * 0.8, ease_io)
    with look(c, lerp(1.25, 0.75, pull), 960, lerp(620, 380, pull)):
        sky(c, (10, 16, 40), (230, 110, 60), 920)
        stars(c, t, 0.4 + 0.6 * pull, 120, 600)
        sun(c, 1500, 900, 80, 0.8, (255, 140, 60))
        c.drawRect(skia.Rect(-1500, 920, W + 1500, H + 1500), P((8, 16, 20), 1))
        pantheon_front(c, 960, 930, 0.95, 1, silhouette=(14, 26, 30), rim='amber')
        for k in range(10):
            x = -700 + k * 360
            if 300 < x < 1600:
                continue
            rrect(c, x, 860 - (k % 3) * 40, 160, 70 + (k % 3) * 40, 4, (14, 26, 30), 1)
    lp = prog(t, dur * 0.35, 0.8, back)
    if lp > 0:
        c.save(); c.translate(W / 2, 250); c.scale(lp, lp)
        dome_icon(c, -470, 0, 0.8, 1, 'amber')
        text(c, 'The Eureka Archive', 40, 30, 96, 'serif', 400, 'amber')
        c.restore()
        sk = (t * 0.7) % 1
        glow(c, W / 2 + lerp(-420, 420, sk), 210, 60, 'cream', 0.7 * clamp(lp))
    tag(c, 'more lost secrets, decoded', W / 2, 400, 44, 'cream', 'ink', prog(t, tm, 0.5))


def chapter_card(c, t, dur, number, title_):
    a = fade_io(t, dur, 0.2, 0.3)
    text(c, f'{number:02d}', W / 2, 700, 520, 'black', 400, 'amber', alpha=a * 0.07 * prog(t, 0.0, 0.6), shadow=False)
    pr = prog(t, 0.1, 0.7)
    dome_icon(c, W / 2, 330, 0.9 * back(prog(t, 0.0, 0.5)), a, 'amber')
    glow(c, W / 2, 290, 90, 'amber', 0.35 * a)
    line(c, W / 2 - 300 * pr, 470, W / 2 + 300 * pr, 470, 'amber', a, 4)
    kicker(c, f'Chapter {number}', W / 2, 440, t, a=a, size=34)
    text(c, title_, W / 2, 590, 110, 'serif', 400, 'cream', alpha=a, reveal=clamp((t - 0.2) / 0.9), maxw=1700)


def outro(c, t, dur):
    a = fade_io(t, dur, 0.5, 0.8)
    text(c, 'The Eureka Archive', W / 2, 200, 84, 'serif', 400, 'amber', alpha=a)
    text(c, 'More lost secrets, decoded with evidence', W / 2, 270, 38, 'sans', 600, 'muted', alpha=a)
    for k in range(2):
        rrect(c, 250 + k * 760, 400, 660, 372, 20, 'panel2', a * 0.5, stroke=('amber', 3))
    circle(c, W / 2, 920, 70, 'amber', a * 0.25, stroke=3)
    for k in range(5):
        x = 200 + k * 380 + math.sin(t * 0.5 + k) * 20
        dome_icon(c, x, 1040, 1.0, a * 0.15, 'amber')


# =====================================================================================
# thumbnail (1280x720)
# =====================================================================================
def thumbnail(c):
    TW, TH = 1280, 720
    p = skia.Paint()
    p.setShader(skia.GradientShader.MakeRadial((640, 400), 900, [C((22, 84, 84)), C((4, 22, 24))]))
    c.drawRect(skia.Rect(0, 0, TW, TH), p)
    # LEFT: glowing teal Pantheon (section) with a sunbeam through the oculus
    cx, by, R = 390, 700, 178
    glow(c, cx, by - R, 430, (90, 230, 220), 0.25)
    for k in range(9):
        ang = -math.pi / 2 + (k - 4) * 0.16
        pa = skia.Path(); pa.moveTo(cx, by - 2 * R - 10)
        pa.lineTo(cx + math.cos(ang - 0.03) * 700, by - 2 * R - 10 + math.sin(ang - 0.03) * 700)
        pa.lineTo(cx + math.cos(ang + 0.03) * 700, by - 2 * R - 10 + math.sin(ang + 0.03) * 700); pa.close()
        c.drawPath(pa, P('amber', 0.07))
    pantheon_section(c, cx, by, R, 1, col=(70, 196, 188), interior=(6, 26, 30), sunbeam=1.0, beam_ang=0.16, portico=True, coffers=1, steps=True, outline=False)
    glow(c, cx, by - 2 * R, 90, (255, 240, 200), 0.95)
    c.drawRect(skia.Rect(0, by + 10, 640, TH), P((6, 24, 28)))
    # RIGHT: modern beam split open, rust bursting from the rebar
    bx, by_, bh = 700, 400, 230
    poly(c, [(bx, by_), (bx + 250, by_), (bx + 285, by_ + 70), (bx + 230, by_ + 140), (bx + 270, by_ + bh), (bx, by_ + bh)], MODERN)
    poly(c, [(bx + 315, by_ - 26), (TW + 20, by_ - 56), (TW + 20, by_ + bh - 56), (bx + 325, by_ + bh - 14), (bx + 360, by_ + 125), (bx + 305, by_ + 56)], (138, 144, 148))
    speckle(c, bx, by_, 270, bh, 3, 110, (90, 96, 100), 0.6, 4)
    speckle(c, bx + 310, by_ - 56, 300, bh, 4, 110, (90, 96, 100), 0.6, 4)
    for k, yy in enumerate((by_ + 60, by_ + 165)):
        glow(c, bx + 295, yy, 160, RUST, 0.85)
        rebar_rod(c, bx - 30, bx + 285, yy, 34, 1, rust=0.85)
        rebar_rod(c, bx + 320, TW + 20, yy - 30, 34, 1, rust=0.85)
        r = rng(k)
        for j in range(18):
            ang = r.random() * 6.28; d = 30 + r.random() * 95
            circle(c, bx + 300 + math.cos(ang) * d, yy + math.sin(ang) * d * 0.7, 6 + 9 * r.random(), RUST if j % 3 else (255, 150, 60))
    crack(c, 7, (bx + 50, by_), (bx + 170, by_ + bh), 1, (30, 30, 32), 7, 1, 2)
    crack(c, 9, (bx + 520, by_ - 40), (bx + 440, by_ + bh - 30), 1, (30, 30, 32), 6, 1, 2)
    circle(c, bx + 300, by_ + 112, 150, (235, 40, 40), 1, stroke=11)
    # amber lightning crack dividing the two
    pts = [(650, 250), (612, 380), (672, 440), (600, 575), (660, 630), (622, 720)]
    polyline(c, pts, 'black', 0.6, 32)
    polyline(c, pts, 'amber', 1, 17)
    polyline(c, pts, (255, 240, 200), 1, 5)
    # text
    f = font('black', 112, 400)
    for s, col, x, y in (('2,000 YEARS.', 'white', 34, 125), ('NO CRACKS.', 'amber', None, 238)):
        w = f.measureText(s)
        x = TW - w - 34 if x is None else x
        c.drawString(s, x + 6, y + 8, f, P('black', 0.7, blur=8))
        c.drawString(s, x, y, f, P('black', 1, stroke=16))
        c.drawString(s, x, y, f, P(col))


VIS = {i: globals()[f'b{i}'] for i in range(65) if f'b{i}' in globals()}
