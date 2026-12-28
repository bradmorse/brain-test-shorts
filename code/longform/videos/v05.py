"""Video 5: Who Really Destroyed the Library of Alexandria? (The Eureka Archive)."""
from lf import *
import numpy as np

DEFAULT_STYLE = 'teal'
MOOD = 'mystery'
STYLE = {0: 'night', 1: 'dark', 3: 'night', 4: 'dark', 5: 'dark', 6: 'night', 14: 'dark', 20: 'paper', 22: 'night',
         25: 'sand', 26: 'sand', 30: 'dark', 33: 'night', 38: 'night', 40: 'night', 41: 'night', 42: 'night', 43: 'night',
         44: 'night', 46: 'paper', 52: 'dark', 54: 'night', 55: 'paper', 60: 'dark', 61: 'paper', 62: 'paper',
         63: 'paper', 64: 'paper', 65: 'paper', 68: 'dark', 75: 'dark', 76: 'night', 77: 'sand', 79: 'dark', 80: 'night',
         81: 'dark', ('card', 6): 'night', ('card', 15): 'night', ('card', 23): 'night', ('card', 34): 'night',
         ('card', 49): 'night', ('card', 58): 'night', ('card', 69): 'night'}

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


def lin(p):
    return clamp(p)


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
        c.drawRect(skia.Rect(-200, -200, W + 200, H + 200), P(color, a * k))


def rng(seed):
    return np.random.default_rng(seed)


def lerp_col(c1, c2, p):
    return tuple(int(lerp(a, b, clamp(p))) for a, b in zip(c1, c2))


def cue(ctx, dur, phrase, off=0.0):
    """Estimated time (s) at which `phrase` is spoken within the beat."""
    say = ctx['beat']['say']
    k = say.find(phrase)
    if k < 0:
        return 0.0
    lead = 0.25 if ctx['i'] == 0 else 0.0
    vl = dur - 0.32 - lead
    return lead + vl * k / max(1, len(say)) + off


def jag(seed, p0, p1, n=8, amp=0.18):
    r = rng(seed); L = math.dist(p0, p1)
    nx, ny = -(p1[1] - p0[1]) / max(L, 1), (p1[0] - p0[0]) / max(L, 1)
    pts = [p0]
    for k in range(1, n):
        f = k / n; o = (r.random() - 0.5) * 2 * amp * L / n * 2.2
        pts.append((lerp(p0[0], p1[0], f) + nx * o, lerp(p0[1], p1[1], f) + ny * o))
    pts.append(p1)
    return pts


def crack(c, seed, p0, p1, p=1.0, color=(30, 30, 32), w=5, a=1.0, branches=2, n=9, amp=0.2, glowc=None):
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


def bez(p0, p1, p2, n=24):
    """Quadratic bezier sample points."""
    return [((1 - u) ** 2 * p0[0] + 2 * (1 - u) * u * p1[0] + u * u * p2[0],
             (1 - u) ** 2 * p0[1] + 2 * (1 - u) * u * p1[1] + u * u * p2[1]) for u in (k / n for k in range(n + 1))]


def arc_pts(a, b, lift=0.25, n=24):
    mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
    d = math.dist(a, b)
    return bez(a, (mx, my - d * lift), b, n)


def big(c, s, x, y, size=120, col='cream', a=1.0, align='center', outline=True, accent='amber'):
    """Kinetic headline in the black font with a dark outline (readable on anything)."""
    if a <= 0.003:
        return
    if outline:
        f = font('black', size, 400)
        toks = _plain(s); w_ = tw(toks, f)
        x0 = x - w_ / 2 if align == 'center' else x if align == 'left' else x - w_
        c.drawString(toks, x0 + size * 0.04, y + size * 0.07, f, P('black', a * 0.55, blur=size * 0.06))
    text(c, s, x, y, size, 'black', 400, col, accent=accent, alpha=a, align=align, shadow=False, maxw=1800)


def _plain(s):
    return s.replace('*', '')


def fmtnum(v):
    return f'{int(round(v)):,}'


def yrs(y):
    return f'{-y} BC' if y < 0 else f'AD {y}'


# =====================================================================================
# palette
# =====================================================================================
INK = (14, 30, 32)
SIL = (8, 24, 28)
PAPY = (230, 210, 162)
PAPYD = (196, 168, 116)
WOOD = (126, 84, 50)
WOODD = (86, 56, 34)
MARBLE = (228, 214, 182)
MARBLED = (176, 160, 128)
SEA = (14, 62, 74)
SEAD = (8, 40, 50)
FIRE = (255, 120, 40)
SILVER = (206, 214, 220)
ROMANRED = (176, 52, 44)
GREY = (120, 128, 128)
LAND = (40, 104, 100)
EGYPT = (64, 132, 118)
ROYAL = (92, 60, 120)

# places (lon, lat)
ALEX = (29.92, 31.2)
ATHENS = (23.73, 37.98)
ROME = (12.5, 41.9)
SYENE = (32.9, 24.09)
PERGAMON = (27.18, 39.13)
RHODES = (28.22, 36.43)
PAPHOS = (32.42, 34.77)
SYRACUSE = (15.29, 37.08)
PALMYRA = (38.27, 34.55)
MEDINA = (39.61, 24.47)
CAIRO = (31.24, 30.04)
OXY = (30.66, 28.53)
NILE_LL = [(32.9, 24.09), (32.88, 24.9), (32.65, 25.7), (32.72, 26.15), (32.25, 26.05), (31.75, 26.5), (31.18, 27.18),
           (30.75, 28.1), (30.95, 28.7), (31.1, 29.07), (31.23, 30.05)]
DELTA_LL = [[(31.23, 30.05), (30.9, 30.6), (30.42, 31.42)], [(31.23, 30.05), (31.5, 30.7), (31.82, 31.45)]]


# =====================================================================================
# maps (pygal world map, svg coords; Robinson projection)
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


def wmap(c, mx, my, s, a=1.0, hl=None, land=LAND, sea_col=(9, 40, 48), border=(10, 36, 40)):
    """Map with svg point (mx, my) at screen centre, scale s px per svg unit. hl = {code: colour}. Returns svg->screen."""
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


def medmap(c, center, s, a=1.0, hl=None):
    """Map centred on (lon, lat). Returns a (lon, lat)->screen function."""
    to = wmap(c, *geo(*center), s, a, hl=hl)
    return lambda lon, lat: to(*geo(lon, lat))


def nile(c, G, a=1.0, w=6, p=1.0):
    pts = [G(*q) for q in NILE_LL]
    polyline(c, pts, (80, 160, 210), a, w, p)
    if p >= 0.99:
        for d in DELTA_LL:
            polyline(c, [G(*q) for q in d], (80, 160, 210), a, w * 0.7)


def pin(c, x, y, t, label=None, a=1.0, t0=0.0, color='red', side='right', size=42, lc='cream'):
    pr = prog(t, t0, 0.5, back)
    if pr <= 0 or a <= 0:
        return
    pulse_ring(c, x, y, t, 'cream', 12, 56)
    circle(c, x, y, 14 * pr, 'cream', a); circle(c, x, y, 7 * pr, color, a)
    if label:
        if side == 'right':
            tag(c, label, x + 32, y + size * 0.35, size, lc, 'ink', a * clamp(pr), align='left')
        elif side == 'left':
            tag(c, label, x - 32, y + size * 0.35, size, lc, 'ink', a * clamp(pr), align='right')
        elif side == 'below':
            tag(c, label, x, y + 40 + size * 0.8, size, lc, 'ink', a * clamp(pr))
        else:
            tag(c, label, x, y - 40, size, lc, 'ink', a * clamp(pr))


def route(c, pts, p, a=1.0, col='cream', w=6, dash=(18, 12)):
    tip = polyline(c, pts, col, a, w, p, dash=list(dash) if dash else None)
    return tip


# =====================================================================================
# scenery
# =====================================================================================
def sky(c, top=(20, 60, 78), bot=(240, 170, 90), horizon=760, a=1.0):
    p = skia.Paint()
    p.setShader(skia.GradientShader.MakeLinear([(0, -400), (0, horizon)], [C(top, a), C(bot, a)]))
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


def sea(c, y, t, a=1.0, col=SEA, col2=SEAD, x0=-600, x1=W + 600, sparkle=None):
    p = skia.Paint()
    p.setShader(skia.GradientShader.MakeLinear([(0, y), (0, H + 100)], [C(col, a), C(col2, a)]))
    c.drawRect(skia.Rect(x0, y, x1, H + 600), p)
    for k in range(7):
        yy = y + 18 + k * k * 9
        pts = [(x, yy + math.sin(x * 0.013 + t * (1.2 + k * 0.2) + k) * (2 + k)) for x in range(int(x0), int(x1) + 40, 40)]
        c.drawPath(path(pts, close=False), P('white', a * (0.05 + 0.012 * k), stroke=2 + k * 0.4))
    if sparkle:
        sx, col_ = sparkle
        for k in range(16):
            yy = y + 8 + k * 14
            ww = (60 - k * 2.5) * (0.6 + 0.4 * math.sin(t * 3 + k * 1.7))
            c.drawLine(sx - ww, yy, sx + ww, yy, P(col_, a * (0.5 - k * 0.025), stroke=3))


def birds(c, t, a=1.0, n=5, x0=300, y0=250, seed=3, col=SIL):
    r = rng(seed).random((n, 3))
    for k, (dx, dy, s) in enumerate(r):
        x = (x0 + dx * 600 + t * (40 + 30 * s)) % (W + 200) - 100
        y = y0 + dy * 160 + math.sin(t * 0.7 + k) * 10
        fl = math.sin(t * 8 + k * 2) * 8 * (0.6 + s)
        sz = 14 + 10 * s
        polyline(c, [(x - sz, y - fl), (x, y), (x + sz, y - fl)], col, a, 3)


def pharos(c, x, by, h=520, a=1.0, t=0, col=MARBLE, fire=1.0, beam=0.0, sil=False):
    """The three-tier lighthouse of Alexandria (square, octagonal, round), fire on top."""
    cl = SIL if sil else col
    d1 = SIL if sil else shade(col, 0.78)
    d2 = SIL if sil else shade(col, 0.6)
    w0 = h * 0.42
    poly(c, [(x - w0 / 2, by), (x + w0 / 2, by), (x + w0 * 0.46, by - h * 0.05), (x - w0 * 0.46, by - h * 0.05)], d1, a)
    w1 = h * 0.30; h1 = h * 0.5; y1 = by - h * 0.05
    poly(c, [(x - w1 / 2, y1), (x + w1 / 2, y1), (x + w1 * 0.4, y1 - h1), (x - w1 * 0.4, y1 - h1)], cl, a)
    poly(c, [(x + w1 * 0.08, y1), (x + w1 / 2, y1), (x + w1 * 0.4, y1 - h1), (x + w1 * 0.06, y1 - h1)], d1, a)
    if not sil:
        for r_ in range(5):
            for k in (-1, 0, 1):
                yy = y1 - h1 * (0.15 + r_ * 0.17)
                c.drawRect(skia.Rect(x + k * w1 * 0.22 - 3, yy - 8, x + k * w1 * 0.22 + 3, yy + 8), P(d2, a))
    y2 = y1 - h1
    rrect(c, x - w1 * 0.48, y2 - h * 0.02, w1 * 0.96, h * 0.025, 2, d1, a)
    w2 = h * 0.17; h2 = h * 0.25; y2 -= h * 0.02
    poly(c, [(x - w2 / 2, y2), (x + w2 / 2, y2), (x + w2 * 0.42, y2 - h2), (x - w2 * 0.42, y2 - h2)], cl, a)
    poly(c, [(x + w2 * 0.12, y2), (x + w2 / 2, y2), (x + w2 * 0.42, y2 - h2), (x + w2 * 0.1, y2 - h2)], d1, a)
    y3 = y2 - h2
    rrect(c, x - w2 * 0.55, y3 - h * 0.02, w2 * 1.1, h * 0.022, 2, d1, a)
    w3 = h * 0.1; h3 = h * 0.12; y3 -= h * 0.02
    c.drawRect(skia.Rect(x - w3 / 2, y3 - h3, x + w3 / 2, y3), P(d2 if not sil else SIL, a))
    for k in (-0.5, -0.17, 0.17, 0.5):
        c.drawRect(skia.Rect(x + k * w3 - 3, y3 - h3, x + k * w3 + 3, y3), P(cl, a))
    pa = skia.Path(); pa.addArc(skia.Rect(x - w3 * 0.6, y3 - h3 - w3 * 0.5, x + w3 * 0.6, y3 - h3 + w3 * 0.5), 180, 180); pa.close()
    c.drawPath(pa, P(cl, a))
    fy = y3 - h3 * 0.5
    if fire > 0:
        fl = 0.85 + 0.15 * math.sin(t * 7) * math.sin(t * 3.1)
        if beam > 0:
            ang = math.sin(t * 0.6) * 0.9
            for side in (-1, 1):
                pa = skia.Path(); pa.moveTo(x, fy)
                aa = ang + (0 if side > 0 else math.pi)
                L = 1500
                pa.lineTo(x + math.cos(aa - 0.07) * L, fy + math.sin(aa - 0.07) * L * 0.25)
                pa.lineTo(x + math.cos(aa + 0.07) * L, fy + math.sin(aa + 0.07) * L * 0.25); pa.close()
                pt = skia.Paint(AntiAlias=True)
                pt.setShader(skia.GradientShader.MakeRadial((x, fy), L, [C('amber', 0.35 * beam * a), C('amber', 0)]))
                c.drawPath(pa, pt)
        glow(c, x, fy, h * 0.5 * fl, 'amber', 0.55 * a * fire)
        glow(c, x, fy, h * 0.14, (255, 240, 200), 0.9 * a * fire)


def skyline(c, x0, x1, by, a=1.0, col=SIL, seed=4, hmin=60, hmax=180, lit=0.0, t=0):
    """Ancient city roofline: flat-roofed blocks, temples, an obelisk; optional lit windows."""
    r = rng(seed); x = x0
    while x < x1:
        w = 60 + r.random() * 120; h = hmin + r.random() * (hmax - hmin); kind = r.random()
        if kind < 0.14:
            c.drawRect(skia.Rect(x, by - h * 0.7, x + w * 1.4, by), P(col, a))
            poly(c, [(x - 6, by - h * 0.7), (x + w * 0.7, by - h * 0.7 - w * 0.25), (x + w * 1.4 + 6, by - h * 0.7)], col, a)
            w *= 1.4
        elif kind < 0.2:
            poly(c, [(x + w * 0.4, by), (x + w * 0.46, by - h * 1.4), (x + w * 0.5, by - h * 1.5), (x + w * 0.54, by - h * 1.4), (x + w * 0.6, by)], col, a)
        elif kind < 0.3:
            c.drawRect(skia.Rect(x, by - h * 0.6, x + w, by), P(col, a))
            pa = skia.Path(); pa.addArc(skia.Rect(x + w * 0.15, by - h * 0.6 - w * 0.35, x + w * 0.85, by - h * 0.6 + w * 0.35), 180, 180); pa.close()
            c.drawPath(pa, P(col, a))
        else:
            c.drawRect(skia.Rect(x, by - h, x + w, by), P(col, a))
            if lit > 0:
                for k in range(int(h / 40)):
                    if r.random() < 0.35:
                        wx = x + 10 + r.random() * (w - 30)
                        fl = 0.7 + 0.3 * math.sin(t * 2 + wx)
                        c.drawRect(skia.Rect(wx, by - h + 20 + k * 40, wx + 12, by - h + 36 + k * 40), P('amber', a * lit * fl))
        x += w + r.random() * 16


def facade(c, cx, by, w=900, a=1.0, col=MARBLE, n=8, lit=1.0, fire=0.0, t=0, sil=False, pediment=True):
    """Colonnaded library front with lit doorways. fire 0..1 turns the windows orange and adds roof flames."""
    ch = w * 0.42; colw = w / (n * 2.1)
    cl = SIL if sil else col; dk = SIL if sil else shade(col, 0.72)
    for k in range(3):
        sw = w * (1.06 + 0.035 * (2 - k))
        c.drawRect(skia.Rect(cx - sw / 2, by - (k + 1) * w * 0.018, cx + sw / 2, by - k * w * 0.018), P(shade(cl, 0.9 - 0.06 * k) if not sil else SIL, a))
    base = by - 3 * w * 0.018
    top = base - ch
    c.drawRect(skia.Rect(cx - w / 2, top, cx + w / 2, base), P((30, 34, 34) if not sil else SIL, a))
    if not sil:
        for k in range(n):
            gx = cx - w / 2 + (k + 0.5) * w / n
            fl = 0.85 + 0.15 * math.sin(t * (3 + fire * 6) + k * 1.3)
            wc = lerp_col((255, 190, 80), (255, 110, 30), fire)
            gp = skia.Paint(AntiAlias=True)
            gp.setShader(skia.GradientShader.MakeLinear([(0, top + ch * 0.25), (0, base)], [C(wc, a * lit * fl * 0.5), C(wc, a * lit * fl)]))
            c.drawRect(skia.Rect(gx - w / n * 0.28, top + ch * 0.3, gx + w / n * 0.28, base), gp)
            pa = skia.Path(); pa.addArc(skia.Rect(gx - w / n * 0.28, top + ch * 0.3 - w / n * 0.28, gx + w / n * 0.28, top + ch * 0.3 + w / n * 0.28), 180, 180)
            c.drawPath(pa, gp)
    for k in range(n + 1):
        x = cx - w / 2 + k * w / n
        c.drawRect(skia.Rect(x - colw / 2, top, x + colw / 2, base), P(cl, a))
        if not sil:
            c.drawRect(skia.Rect(x + colw * 0.12, top, x + colw / 2, base), P(dk, a * 0.6))
        c.drawRect(skia.Rect(x - colw * 0.7, top - 10, x + colw * 0.7, top + 4), P(cl, a))
        c.drawRect(skia.Rect(x - colw * 0.7, base - 10, x + colw * 0.7, base), P(cl, a))
    eh = w * 0.07
    c.drawRect(skia.Rect(cx - w * 0.53, top - eh, cx + w * 0.53, top - 8), P(cl, a))
    c.drawRect(skia.Rect(cx - w * 0.53, top - eh * 0.45, cx + w * 0.53, top - eh * 0.35), P(dk, a))
    if pediment:
        pk = top - eh - w * 0.13
        poly(c, [(cx - w * 0.55, top - eh), (cx, pk), (cx + w * 0.55, top - eh)], cl, a)
        poly(c, [(cx - w * 0.45, top - eh - 8), (cx, pk + 22), (cx + w * 0.45, top - eh - 8)], dk, a * 0.5)
    else:
        pk = top - eh
    if fire > 0:
        for k in range(9):
            fx = cx - w * 0.5 + k * w / 8
            flame(c, fx, top - eh + 6, w * 0.07 * fire * (0.8 + 0.4 * ((k * 7) % 3) / 2), t + k, a)
    return top, pk


def temple(c, cx, by, w=600, a=1.0, col=MARBLE, n=6, t=0, sil=False, inner=None):
    """Smaller temple front (Serapeum / Mouseion)."""
    return facade(c, cx, by, w, a, col, n, 0.6 if inner is None else inner, 0, t, sil)


def roll(c, x, y, L=200, r=24, a=1.0, ang=0.0, col=PAPY, label=None, glow_=0.0, ltag=False):
    """Rolled scroll seen from the side."""
    if a <= 0.003:
        return
    if glow_ > 0:
        glow(c, x, y, L * 0.9, 'amber', glow_ * a)
    c.save(); c.translate(x, y); c.rotate(ang)
    rrect(c, -L / 2 + 6, -r + 10, L, 2 * r, r, 'black', a * 0.25)
    rrect(c, -L / 2, -r, L, 2 * r, r, col, a)
    c.drawRect(skia.Rect(-L / 2 + r, -r * 0.55, L / 2 - r, -r * 0.3), P(shade(col, 1.08), a * 0.8))
    c.drawOval(skia.Rect(L / 2 - r * 0.7, -r, L / 2 + r * 0.5, r), P(shade(col, 0.85), a))
    for k in range(3):
        c.drawOval(skia.Rect(L / 2 - r * 0.5 + k * r * 0.12, -r * (0.75 - k * 0.22), L / 2 + r * 0.3 - k * r * 0.12, r * (0.75 - k * 0.22)), P(shade(col, 0.62), a, stroke=2))
    for sx in (-1, 1):
        rrect(c, sx * L / 2 - (r * 0.25 if sx < 0 else -r * 0.05), -r * 0.2, r * 0.3, r * 0.4, 4, WOODD, a)
    if ltag:
        c.drawLine(L / 2, r * 0.4, L / 2 + r * 0.4, r * 1.2, P(shade(col, 0.5), a, stroke=2))
        rrect(c, L / 2 + r * 0.2, r * 1.1, r * 1.1, r * 0.6, 3, 'amber', a)
    c.restore()
    if label:
        tag(c, label, x, y + r + 50, 32, 'cream', 'ink', a)


def scroll_end(c, x, y, r, a=1.0, col=PAPY, tagc=None):
    circle(c, x, y, r, shade(col, 0.95), a)
    circle(c, x, y, r * 0.72, shade(col, 0.78), a, stroke=max(1.0, r * 0.12))
    circle(c, x, y, r * 0.38, shade(col, 0.7), a, stroke=max(1.0, r * 0.1))
    circle(c, x, y, r * 0.14, WOODD, a)
    if tagc:
        c.drawLine(x, y + r * 0.6, x + r * 0.2, y + r * 1.5, P(shade(col, 0.5), a, stroke=1.5))
        rrect(c, x - r * 0.2, y + r * 1.4, r * 0.9, r * 0.5, 2, tagc, a)


def shelf(c, x, y, cols, rows, cell=80, a=1.0, fill=1.0, seed=1, wood=WOOD, empty_col=(24, 20, 16), tags=True, order='row'):
    """Pigeonhole shelves; cells fill with scroll ends as fill goes 0..1."""
    W_ = cols * cell; H_ = rows * cell
    rrect(c, x - 14, y - 14, W_ + 28, H_ + 28, 8, shade(wood, 0.8), a, shadow=True)
    c.drawRect(skia.Rect(x, y, x + W_, y + H_), P(empty_col, a))
    r = rng(seed)
    n = cols * rows
    rnd = r.random((n, 4))
    for k in range(n):
        if order == 'row':
            rr_, cc_ = (rows - 1 - k // cols), k % cols
        else:
            rr_, cc_ = k % rows, k // rows
        cx = x + cc_ * cell; cy = y + rr_ * cell
        fk = clamp(fill * n - k)
        if fk > 0:
            sr = cell * 0.17
            for j, (ox, oy) in enumerate(((0.3, 0.68), (0.68, 0.68), (0.49, 0.36))):
                if j == 2 and rnd[k, 0] < 0.3:
                    continue
                col = lerp_col(PAPY, PAPYD, rnd[k, j])
                scroll_end(c, cx + ox * cell, cy + oy * cell + (1 - ease_out(fk)) * cell * 0.3, sr, a * fk, col,
                           'amber' if (tags and j == 0 and rnd[k, 3] < 0.35) else None)
    for k in range(cols + 1):
        c.drawRect(skia.Rect(x + k * cell - 4, y, x + k * cell + 4, y + H_), P(wood, a))
    for k in range(rows + 1):
        c.drawRect(skia.Rect(x - 4, y + k * cell - 4, x + W_ + 4, y + k * cell + 4), P(shade(wood, 1.12), a))
    return W_, H_


def sheet(c, x, y, w, h, a=1.0, unroll=1.0, rows=7, seed=1, write=1.0, tint=PAPY, ink=INK, title_=None, hl=(), hlcol='red',
          size=30, words=None, glow_=0.0, rolls=True):
    """Open papyrus with Greek-looking text lines. words: optional list of (row, text, colour) placed on top."""
    if a <= 0.003:
        return None
    ww = max(40, w * clamp(unroll))
    if glow_ > 0:
        glow(c, x + ww / 2, y + h / 2, max(ww, h) * 0.8, 'amber', glow_ * a)
    rrect(c, x + 12, y + 18, ww, h, 8, 'black', a * 0.3)
    rrect(c, x, y, ww, h, 8, tint, a)
    for k in range(int(h / 24)):
        c.drawLine(x + 8, y + 12 + k * 24, x + ww - 8, y + 12 + k * 24, P(shade(tint, 0.95), a * 0.6, stroke=2))
    c.save(); c.clipRect(skia.Rect(x, y, x + ww, y + h))
    yy = y + 40
    if title_:
        text(c, title_, x + w / 2, y + 30 + size * 1.25, size * 1.25, 'sans', 800, ink, alpha=a, shadow=False, maxw=w - 60, track=2)
        yy = y + 50 + size * 2.0
    lh = (y + h - 30 - yy) / max(rows, 1)
    r = rng(seed)
    greek = 'ΑΒΓΔΕΖΗΘΙΚΛΜΝΞΟΠΡΣΤΥΦΧΨΩ'
    f = font('sans', size, 500)
    for i in range(rows):
        ly = yy + i * lh + lh * 0.6
        pr = clamp(write * rows - i)
        if pr <= 0:
            continue
        if i in hl:
            rrect(c, x + 22, ly - size * 0.9, w - 44, size * 1.25, 6, hlcol, a * 0.28)
        xx = x + 34
        while xx < x + w - 90:
            n = 3 + int(r.random() * 6)
            wd = ''.join(greek[int(r.random() * len(greek))] for _ in range(n))
            wl = tw(wd, f)
            if xx + wl > x + w - 34 or (xx - x) / (w - 60) > pr:
                break
            c.drawString(wd, xx, ly, f, P(ink if i not in hl else hlcol, a * 0.78))
            xx += wl + size * 0.5
    if words:
        for (ri, s, col) in words:
            ly = yy + ri * lh + lh * 0.6
            text(c, s, x + w / 2, ly, size * 1.1, 'sans', 800, col, alpha=a, shadow=False, maxw=w - 60)
    c.restore()
    if rolls:
        rrect(c, x - 20, y - 12, 36, h + 24, 16, shade(tint, 0.78), a)
        if unroll < 1:
            rrect(c, x + ww - 16, y - 12, 36, h + 24, 16, shade(tint, 0.78), a)
    return skia.Rect(x, y, x + ww, y + h)


def fig(c, x, y, h=300, col=SIL, a=1.0, kind=None, staff=None, held=None, walk=None, face=1, arm=None, seat=False,
        accent='amber', cloak=None, beard=False):
    """Faceless robed silhouette standing on (x, y). kind: crown laurel turban mitre helmet queen hood scholar.
    staff: 'staff' | 'crook' | 'spear' | 'stick' | 'torch'. held: 'scroll' | 'quill' | 'compass' | 'shovel'.
    arm: angle (radians, 0 = forward, negative = raised) of the front arm. Returns the front hand position."""
    if a <= 0.003:
        return (x, y)
    bob = abs(math.sin(walk * 5)) * h * 0.015 if walk is not None else 0
    sw = math.sin(walk * 5) if walk is not None else 0
    c.save(); c.translate(x, y - bob)
    if face < 0:
        c.scale(-1, 1)
    sh = h * 0.12; hem = h * 0.19
    pt = P(col, a)
    ny = -h * 0.78
    if cloak:
        pa = skia.Path(); pa.moveTo(-sh * 0.6, ny + h * 0.02)
        pa.quadTo(-sh * 2.0 - sw * h * 0.02, -h * 0.4, -hem * 1.35 - sw * h * 0.03, -h * 0.02)
        pa.lineTo(-hem * 0.2, -h * 0.02); pa.close()
        c.drawPath(pa, P(cloak, a))
    if walk is not None:
        for s_ in (-1, 1):
            fx = s_ * math.sin(walk * 5) * h * 0.07
            rrect(c, fx - h * 0.02, -h * 0.03, h * 0.08, h * 0.03, h * 0.012, col, a)
    if seat:
        pa = skia.Path(); pa.moveTo(-sh, ny + h * 0.03); pa.quadTo(-sh * 1.05, ny, -sh * 0.6, ny - h * 0.01)
        pa.lineTo(sh * 0.6, ny - h * 0.01); pa.quadTo(sh * 1.05, ny, sh, ny + h * 0.03)
        pa.lineTo(sh * 1.15, -h * 0.4); pa.lineTo(h * 0.32, -h * 0.4); pa.lineTo(h * 0.34, -h * 0.32)
        pa.lineTo(h * 0.27, -h * 0.3); pa.lineTo(h * 0.25, 0); pa.lineTo(h * 0.13, 0); pa.lineTo(h * 0.12, -h * 0.28)
        pa.lineTo(-sh * 1.2, -h * 0.3); pa.close()
        c.drawPath(pa, pt)
    else:
        pa = skia.Path(); pa.moveTo(-sh, ny + h * 0.03); pa.quadTo(-sh * 1.05, ny, -sh * 0.6, ny - h * 0.01)
        pa.lineTo(sh * 0.6, ny - h * 0.01); pa.quadTo(sh * 1.05, ny, sh, ny + h * 0.03)
        pa.lineTo(hem + sw * h * 0.02, -h * 0.02); pa.quadTo(0, h * 0.005, -hem + sw * h * 0.02, -h * 0.02); pa.close()
        c.drawPath(pa, pt)
    hy = -h * 0.87; hr = h * 0.075
    c.drawRect(skia.Rect(-h * 0.025, ny - h * 0.03, h * 0.025, ny + h * 0.01), pt)
    circle(c, h * 0.008, hy, hr, col, a)
    if beard or kind == 'scholar':
        poly(c, [(-hr * 0.5, hy + hr * 0.4), (hr * 0.95, hy + hr * 0.3), (hr * 0.45, hy + hr * 1.6)], col, a)
    if kind == 'crown':
        poly(c, [(-hr * 1.0, hy - hr * 0.35), (hr * 1.05, hy - hr * 0.35), (hr * 1.05, hy - hr * 1.0), (hr * 0.55, hy - hr * 0.7),
                 (0, hy - hr * 1.25), (-hr * 0.55, hy - hr * 0.7), (-hr * 1.0, hy - hr * 1.0)], accent, a)
    elif kind == 'diadem':
        c.drawRect(skia.Rect(-hr * 1.02, hy - hr * 0.55, hr * 1.02, hy - hr * 0.25), P(accent, a))
        poly(c, [(-hr * 0.9, hy - hr * 0.4), (-hr * 1.6, hy + hr * 0.3), (-hr * 1.3, hy + hr * 0.4)], accent, a)
    elif kind == 'queen':
        pa = skia.Path(); pa.moveTo(-hr * 1.05, hy - hr * 0.2); pa.quadTo(-hr * 1.6, hy + hr * 1.5, -hr * 0.9, hy + hr * 2.4)
        pa.lineTo(-hr * 0.2, hy + hr * 1.0); pa.close(); c.drawPath(pa, pt)
        poly(c, [(-hr * 1.0, hy - hr * 0.4), (hr * 1.0, hy - hr * 0.4), (hr * 0.9, hy - hr * 1.0), (hr * 0.45, hy - hr * 0.7),
                 (0, hy - hr * 1.3), (-hr * 0.45, hy - hr * 0.7), (-hr * 0.9, hy - hr * 1.0)], accent, a)
    elif kind == 'laurel':
        for k in range(7):
            ang = math.pi * (1.05 + k * 0.15)
            lx, ly = math.cos(ang) * hr * 1.05, hy + math.sin(ang) * hr * 1.05
            c.save(); c.translate(lx, ly); c.rotate(math.degrees(ang) + 60)
            c.drawOval(skia.Rect(-hr * 0.38, -hr * 0.16, hr * 0.38, hr * 0.16), P(accent, a)); c.restore()
    elif kind == 'turban':
        c.drawOval(skia.Rect(-hr * 1.25, hy - hr * 1.5, hr * 1.25, hy + hr * 0.05), pt)
        c.drawOval(skia.Rect(-hr * 1.25, hy - hr * 1.5, hr * 1.25, hy + hr * 0.05), P(accent, a * 0.7, stroke=max(1.5, hr * 0.14)))
        c.drawLine(-hr * 1.0, hy - hr * 0.3, hr * 1.0, hy - hr * 1.0, P(accent, a * 0.6, stroke=max(1.5, hr * 0.12)))
    elif kind == 'mitre':
        poly(c, [(-hr * 0.9, hy - hr * 0.4), (hr * 0.9, hy - hr * 0.4), (hr * 0.6, hy - hr * 2.0), (0, hy - hr * 2.6), (-hr * 0.6, hy - hr * 2.0)], col, a)
        c.drawLine(0, hy - hr * 0.5, 0, hy - hr * 2.4, P(accent, a, stroke=max(1.5, hr * 0.18)))
        c.drawLine(-hr * 0.8, hy - hr * 1.1, hr * 0.8, hy - hr * 1.1, P(accent, a, stroke=max(1.5, hr * 0.18)))
    elif kind == 'helmet':
        pa = skia.Path(); pa.addArc(skia.Rect(-hr * 1.15, hy - hr * 1.2, hr * 1.15, hy + hr * 0.9), 180, 180); pa.close()
        c.drawPath(pa, P(col, a))
        pa = skia.Path(); pa.moveTo(-hr * 1.1, hy - hr * 0.9); pa.quadTo(0, hy - hr * 2.6, hr * 1.2, hy - hr * 1.0)
        pa.quadTo(0, hy - hr * 1.6, -hr * 1.1, hy - hr * 0.9); c.drawPath(pa, P(ROMANRED, a))
    elif kind == 'hood':
        pa = skia.Path(); pa.addArc(skia.Rect(-hr * 1.3, hy - hr * 1.3, hr * 1.2, hy + hr * 1.6), 160, 200); pa.close()
        c.drawPath(pa, pt)
    elif kind == 'hat':
        c.drawRect(skia.Rect(-hr * 1.6, hy - hr * 0.7, hr * 1.6, hy - hr * 0.45), pt)
        rrect(c, -hr * 0.9, hy - hr * 1.6, hr * 1.8, hr * 1.1, hr * 0.2, col, a)
    # front arm
    sx_, sy_ = sh * 0.55, ny + h * 0.05
    if arm is None:
        ang = 1.25 + sw * 0.15
    else:
        ang = arm
    L = h * 0.33
    hx_, hy_ = sx_ + math.cos(ang) * L, sy_ + math.sin(ang) * L
    c.drawLine(sx_, sy_, hx_, hy_, P(col, a, stroke=h * 0.06))
    circle(c, hx_, hy_, h * 0.032, col, a)
    if staff in ('staff', 'crook', 'spear', 'stick'):
        top_ = -h * (1.12 if staff != 'stick' else 0.95)
        sxx = hx_ + h * 0.01
        c.drawLine(sxx, -h * 0.01, sxx, top_, P(WOODD if staff != 'crook' else accent, a, stroke=max(2, h * 0.022)))
        if staff == 'crook':
            pa = skia.Path(); pa.moveTo(sxx, top_); pa.quadTo(sxx, top_ - h * 0.1, sxx + h * 0.07, top_ - h * 0.08)
            pa.quadTo(sxx + h * 0.11, top_ - h * 0.03, sxx + h * 0.06, top_ + h * 0.02)
            c.drawPath(pa, P(accent, a, stroke=max(2, h * 0.022)))
        if staff == 'spear':
            poly(c, [(sxx - h * 0.025, top_), (sxx, top_ - h * 0.1), (sxx + h * 0.025, top_)], SILVER, a)
    if staff == 'torch':
        c.drawLine(hx_, hy_ + h * 0.05, hx_ + h * 0.04, hy_ - h * 0.2, P(WOODD, a, stroke=max(2, h * 0.03)))
    if held == 'scroll':
        roll(c, hx_ + h * 0.02, hy_ - h * 0.02, h * 0.22, h * 0.035, a, -0.4)
    elif held == 'quill':
        c.drawLine(hx_, hy_, hx_ + h * 0.05, hy_ - h * 0.12, P('cream', a, stroke=max(2, h * 0.012)))
    elif held == 'compass':
        c.drawLine(hx_, hy_, hx_ + h * 0.05, hy_ + h * 0.16, P(accent, a, stroke=max(2, h * 0.014)))
        c.drawLine(hx_, hy_, hx_ + h * 0.14, hy_ + h * 0.12, P(accent, a, stroke=max(2, h * 0.014)))
    elif held == 'shovel':
        c.drawLine(hx_ - h * 0.12, hy_ - h * 0.12, hx_ + h * 0.2, hy_ + h * 0.3, P(WOODD, a, stroke=max(2, h * 0.025)))
        poly(c, [(hx_ + h * 0.17, hy_ + h * 0.27), (hx_ + h * 0.3, hy_ + h * 0.33), (hx_ + h * 0.26, hy_ + h * 0.44), (hx_ + h * 0.15, hy_ + h * 0.38)], SILVER, a)
    c.restore()
    return (x + (hx_ if face > 0 else -hx_), y - bob + hy_)


def throne(c, x, y, h=260, a=1.0, col=(150, 110, 50)):
    rrect(c, x - h * 0.05, y - h * 1.15, h * 0.12, h * 1.15, 6, col, a)
    rrect(c, x - h * 0.08, y - h * 0.44, h * 0.55, h * 0.08, 4, col, a)
    rrect(c, x + h * 0.38, y - h * 0.44, h * 0.07, h * 0.44, 3, col, a)
    rrect(c, x - h * 0.05, y - h * 0.44, h * 0.07, h * 0.44, 3, col, a)
    circle(c, x + 0.01 * h, y - h * 1.18, h * 0.06, 'amber', a)


def flames(c, x0, x1, y, t, a=1.0, s=60, n=None, seed=1):
    n = n or max(2, int((x1 - x0) / (s * 0.9)))
    r = rng(seed).random(n)
    for k in range(n):
        fx = lerp(x0, x1, (k + 0.5) / n)
        flame(c, fx, y, s * (0.7 + 0.6 * r[k]) * (0.9 + 0.1 * math.sin(t * 5 + k)), t + k * 0.7, a)
    glow(c, (x0 + x1) / 2, y - s, (x1 - x0) * 0.7 + s, FIRE, 0.25 * a)


def smoke(c, x, y, t, a=1.0, n=8, s=50, seed=2, col=(60, 60, 64), rise=60):
    r = rng(seed).random((n, 3))
    for k, (dx, ph, ss) in enumerate(r):
        u = (t * 0.25 + ph) % 1
        circle(c, x + (dx - 0.5) * s + u * s * 1.6, y - u * rise * 4, s * (0.4 + u * 0.9) * (0.7 + 0.5 * ss), col, a * (1 - u) * 0.55)


def ash(c, t, a=1.0, n=60, seed=8, x0=0, x1=W, y0=0, y1=H, rev=False, col=(200, 190, 170)):
    r = rng(seed).random((n, 4))
    for k, (x, y, s, ph) in enumerate(r):
        tt = -t if rev else t
        xx = x0 + ((x * (x1 - x0) + tt * (30 + 40 * s)) % (x1 - x0))
        yy = y0 + ((y * (y1 - y0) - tt * (40 + 50 * s) + math.sin(tt + k) * 20) % (y1 - y0))
        ang = tt * (1 + s * 2) + k
        sz = 3 + s * 7
        c.save(); c.translate(xx, yy); c.rotate(math.degrees(ang))
        c.drawRect(skia.Rect(-sz, -sz * 0.4, sz, sz * 0.4), P(col if k % 4 else 'amber', a * (0.4 + 0.5 * s)))
        c.restore()


def mask(c, x, y, s=1.0, a=1.0, col='cream', sad=False, out=False):
    """Theatre mask (comedy / tragedy). out=True draws a grey outline only."""
    c.save(); c.translate(x, y); c.scale(s, s)
    if out:
        c.drawOval(skia.Rect(-40, -50, 40, 50), P(col, a, stroke=4))
    else:
        c.drawOval(skia.Rect(-40, -50, 40, 50), P(col, a))
    hole = (8, 24, 28) if not out else col
    for sx in (-1, 1):
        pa = skia.Path()
        if sad:
            pa.moveTo(sx * 26, -18); pa.quadTo(sx * 14, -32, sx * 6, -14); pa.quadTo(sx * 16, -10, sx * 26, -18)
        else:
            pa.moveTo(sx * 26, -12); pa.quadTo(sx * 14, -30, sx * 6, -12); pa.quadTo(sx * 16, -20, sx * 26, -12)
        c.drawPath(pa, P(hole, a) if not out else P(col, a, stroke=2))
    pa = skia.Path()
    if sad:
        pa.moveTo(-20, 28); pa.quadTo(0, 6, 20, 28); pa.quadTo(0, 18, -20, 28)
    else:
        pa.moveTo(-22, 12); pa.quadTo(0, 40, 22, 12); pa.quadTo(0, 24, -22, 12)
    c.drawPath(pa, P(hole, a) if not out else P(col, a, stroke=2))
    c.restore()


def coinbag(c, x, y, s=1.0, a=1.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    pa = skia.Path(); pa.moveTo(-20, -40); pa.quadTo(-70, 10, -50, 50); pa.lineTo(50, 50); pa.quadTo(70, 10, 20, -40); pa.close()
    c.drawPath(pa, P((176, 130, 70), a))
    c.drawLine(-24, -38, 24, -38, P(WOODD, a, stroke=6))
    text(c, '$', 0, 34, 54, 'black', 400, 'amber', alpha=0, shadow=False)
    circle(c, 0, 14, 18, 'amber', a); circle(c, 0, 14, 11, 'gold', a, stroke=3)
    c.restore()


def bowl(c, x, y, s=1.0, a=1.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    for k in range(3):
        u = (k * 0.33)
        polyline(c, [(-14 + k * 14, -18 - 8 * math.sin(k)), (-8 + k * 14, -40), (-14 + k * 14, -62)], 'cream', a * 0.5, 4)
    pa = skia.Path(); pa.moveTo(-60, -10); pa.quadTo(0, 80, 60, -10); pa.close()
    c.drawPath(pa, P((190, 120, 70), a))
    c.drawOval(skia.Rect(-60, -20, 60, 0), P((236, 200, 140), a))
    c.restore()


def bulb(c, x, y, s=1.0, a=1.0, on=1.0, t=0):
    if on > 0:
        glow(c, x, y, 200 * s, 'amber', 0.6 * a * on * (0.9 + 0.1 * math.sin(t * 5)))
    c.save(); c.translate(x, y); c.scale(s, s)
    circle(c, 0, 0, 52, lerp_col((120, 130, 120), (255, 222, 120), on), a)
    rrect(c, -24, 44, 48, 34, 6, (150, 150, 150), a)
    for k in range(3):
        c.drawLine(-24, 52 + k * 9, 24, 52 + k * 9, P((90, 90, 90), a, stroke=2))
    polyline(c, [(-14, 30), (-8, -6), (0, 8), (8, -6), (14, 30)], (200, 120, 30) if on > 0.5 else GREY, a, 4)
    c.restore()


def seal(c, x, y, r=80, a=1.0, col=(170, 40, 36)):
    pts = []
    for k in range(28):
        ang = k * math.pi * 2 / 28
        rr = r * (1 + 0.06 * math.sin(k * 2.7))
        pts.append((x + math.cos(ang) * rr, y + math.sin(ang) * rr))
    poly(c, pts, col, a)
    circle(c, x, y, r * 0.78, shade(col, 0.8), a, stroke=4)
    # 16-ray star
    for k in range(16):
        ang = k * math.pi / 8
        L = r * (0.6 if k % 2 == 0 else 0.42)
        poly(c, [(x + math.cos(ang - 0.1) * r * 0.12, y + math.sin(ang - 0.1) * r * 0.12), (x + math.cos(ang) * L, y + math.sin(ang) * L),
                 (x + math.cos(ang + 0.1) * r * 0.12, y + math.sin(ang + 0.1) * r * 0.12)], shade(col, 0.65), a)
    circle(c, x, y, r * 0.14, shade(col, 0.65), a)


def suspect(c, x, y, w, h, kind, a=1.0, flip=0.0, q=1.0, label=None, t=0, dim=0.0):
    """Lineup card with a silhouette; flip 0..1 turns it face down."""
    if a <= 0.003:
        return
    sx = abs(math.cos(clamp(flip) * math.pi))
    back_ = flip > 0.5
    c.save(); c.translate(x, y); c.scale(max(0.02, sx), 1)
    if back_:
        rrect(c, -w / 2, -h / 2, w, h, 20, (120, 78, 40), a, shadow=True)
        rrect(c, -w / 2 + 16, -h / 2 + 16, w - 32, h - 32, 14, None, a, stroke=('amber', 4))
        qmark(c, 0, 0, h * 0.4, 'amber', a * 0.8)
    else:
        rrect(c, -w / 2, -h / 2, w, h, 20, (30, 56, 60), a, shadow=True)
        c.save(); c.clipRect(skia.Rect(-w / 2, -h / 2, w / 2, h / 2))
        glow(c, 0, -h * 0.05, w * 0.8, 'amber', 0.22 * a)
        for k in range(1, 6):
            c.drawLine(-w / 2, -h / 2 + k * h / 6, w / 2, -h / 2 + k * h / 6, P('cream', a * 0.07, stroke=2))
        col = lerp_col(SIL, (60, 70, 72), dim)
        kw = dict(general=dict(kind='helmet', cloak=ROMANRED), bishop=dict(kind='mitre', staff='crook'),
                  emperor=dict(kind='laurel', cloak=ROYAL), caliph=dict(kind='turban'), king=dict(kind='crown'))[kind]
        fig(c, 0, h * 0.5 + h * 0.02, h * 0.82, col, a, **kw)
        c.restore()
        rrect(c, -w / 2, -h / 2, w, h, 20, None, a, stroke=('amber', 4))
        if label:
            rrect(c, -w / 2 + 14, h / 2 - 74, w - 28, 58, 10, 'ink', a * 0.8)
            text(c, label, 0, h / 2 - 32, 30 if len(label) < 14 else 25, 'sans', 800, 'cream', alpha=a, shadow=False, maxw=w - 40)
    c.restore()
    if q > 0 and not back_:
        qp = clamp(q)
        qmark(c, x + w * 0.38, y - h * 0.45, h * 0.32 * back(qp), 'amber', a * qp)


def calendar(c, x, y, s, page, a=1.0, label=None):
    c.save(); c.translate(x, y); c.scale(s, s)
    rrect(c, -110, -120, 220, 240, 16, 'cream', a, shadow=True)
    rrect(c, -110, -120, 220, 60, 16, 'red', a)
    c.drawRect(skia.Rect(-110, -80, 110, -60), P('red', a))
    for k in (-50, 50):
        rrect(c, k - 8, -140, 16, 44, 6, (80, 80, 80), a)
    text(c, label or 'MONTH', 0, -76, 26, 'sans', 800, 'cream', alpha=a, shadow=False)
    text(c, f'{page}', 0, 70, 120, 'black', 400, INK, alpha=a, shadow=False)
    c.restore()


def book_icon(c, x, y, w=120, h=160, a=1.0, col=(150, 60, 50), open_=0.0):
    if open_ > 0.01:
        ww = w * 1.0
        rrect(c, x - ww, y - h / 2, ww * 2, h, 6, 'cream', a, shadow=True)
        c.drawLine(x, y - h / 2, x, y + h / 2, P(GREY, a, stroke=3))
        return
    rrect(c, x - w / 2, y - h / 2, w, h, 8, col, a, shadow=True)
    rrect(c, x - w / 2, y - h / 2, 18, h, 6, shade(col, 0.7), a)
    rrect(c, x - w / 2 + 30, y - h / 2 + 22, w - 46, h - 44, 6, None, a, stroke=('gold', 2))


def tl_axis(c, x0, x1, y, a, p, ticks, lo, hi, col='muted', size=30, w=5):
    """Plain timeline axis with year ticks drawn progressively."""
    line(c, x0, y, lerp(x0, x1, clamp(p)), y, col, a, w)
    X = lambda yr: lerp(x0, x1, (yr - lo) / (hi - lo))
    for yr in ticks:
        x = X(yr)
        if (x - x0) / (x1 - x0) <= p:
            c.drawLine(x, y - 10, x, y + 10, P(col, a, stroke=3))
            text(c, yrs(yr), x, y + 48, size, 'sans', 700, col, alpha=a)
    return X


def bar(c, x, y_base, w, h, col, a=1.0, label=None, val=None, lsize=34):
    rrect(c, x - w / 2, y_base - h, w, h, 8, col, a)
    if label:
        text(c, label, x, y_base + 48, lsize, 'sans', 800, 'cream', alpha=a, maxw=w + 160)
    if val:
        text(c, val, x, y_base - h - 22, 56, 'black', 400, 'cream', alpha=a)


def alex_map(c, a=1.0, t=0, royal=0.0, rubble=0.0, sera=0.0, labels=1.0, fire=0.0, net=0.0, crackp=0.0, dim=0.0):
    """Stylised plan of ancient Alexandria (north up). Returns dict of key screen points."""
    seac = lerp_col((14, 66, 80), (10, 34, 44), dim); landc = lerp_col((214, 190, 146), (120, 110, 90), dim)
    c.drawRect(skia.Rect(-800, -800, W + 800, H + 800), P(seac, a))
    coast = [(-800, 520), (200, 500), (420, 520), (640, 520), (720, 470), (860, 470), (980, 520), (1180, 540), (1300, 470),
             (1380, 420), (1440, 440), (1460, 520), (1700, 560), (2800, 560)]
    poly(c, coast + [(2800, 1700), (-800, 1700)], landc, a)
    # Lake Mareotis
    pa = skia.Path(); pa.addOval(skia.Rect(-200, 930, 1900, 1400)); c.drawPath(pa, P(lerp_col((60, 120, 120), (50, 70, 70), dim), a))
    # Pharos island + causeway (Heptastadion)
    poly(c, [(300, 330), (620, 300), (900, 320), (960, 350), (700, 370), (380, 380)], landc, a)
    c.drawRect(skia.Rect(760, 350, 800, 480), P(landc, a))
    # street grid
    gp = P(shade(landc, 0.86), a, stroke=3)
    for k in range(-2, 22):
        xx = 200 + k * 70
        c.drawLine(xx, 540, xx + 30, 930, gp)
    for k in range(6):
        yy = 590 + k * 62
        c.drawLine(80, yy, 1800, yy + 30, gp)
    c.drawLine(60, 700, 1850, 735, P(shade(landc, 0.72), a, stroke=9))  # Canopic Way
    # royal quarter (Brucheion)
    rq = [(1000, 530), (1180, 548), (1300, 480), (1380, 430), (1440, 450), (1460, 530), (1500, 700), (1050, 690)]
    if royal > 0 or rubble > 0:
        if rubble > 0:
            r = rng(77)
            for k in range(70):
                bx = 1040 + r.random() * 430; by_ = 520 + r.random() * 170
                if r.random() < rubble:
                    rrect(c, bx, by_, 14 + r.random() * 22, 10 + r.random() * 14, 3, lerp_col((150, 140, 124), (100, 96, 90), r.random()), a)
        poly(c, rq, 'amber', a * 0.25 * royal)
        c.drawPath(path(rq), P('amber' if rubble < 0.5 else GREY, a * max(royal, 0.6 * rubble), stroke=6))
    # buildings in royal quarter
    if rubble < 0.6:
        for (bx, by_, bw) in ((1080, 600, 90), (1200, 570, 70), (1300, 520, 60), (1330, 620, 100), (1160, 650, 60)):
            rrect(c, bx, by_, bw, 40, 4, lerp_col((176, 150, 110), (120, 110, 90), dim), a * (1 - rubble / 0.6))
    # Serapeum hill (south-west)
    circle(c, 420, 820, 70, shade(landc, 0.9), a)
    rrect(c, 385, 790, 70, 40, 4, lerp_col(MARBLE, (130, 120, 100), dim), a)
    if sera > 0:
        circle(c, 420, 812, 100, 'amber', a * sera, stroke=5)
    # Pharos lighthouse
    pharos(c, 380, 345, 120, a, t, fire=1.0 - dim, sil=False)
    pts = dict(pharos=(380, 300), royal=(1250, 600), sera=(420, 810), harbor=(1080, 440), west=(500, 450), canopic=(900, 715))
    if labels > 0:
        la = a * labels
        tag(c, 'GREAT HARBOR', 1060, 430, 30, 'cream', 'ink', la)
        tag(c, 'PHAROS', 380, 410, 26, 'cream', 'ink', la * 0.9)
        tag(c, 'LAKE MAREOTIS', 900, 1020, 28, 'cream', 'ink', la * 0.8)
    if fire > 0:
        for (fx, fy) in ((1000, 520), (1080, 534), (1160, 546)):
            flame(c, fx, fy, 40 * fire, t + fx, a)
            smoke(c, fx, fy - 40, t, a * fire, 5, 40, int(fx))
    if net > 0:
        r = rng(55); nodes = [(700 + r.random() * 800, 560 + r.random() * 320) for _ in range(22)]
        for i, p_ in enumerate(nodes):
            for j in range(i + 1, len(nodes)):
                if math.dist(p_, nodes[j]) < 210:
                    ph = 0.5 + 0.5 * math.sin(t * 3 + i + j)
                    c.drawLine(*p_, *nodes[j], P('amber', a * net * (0.25 + 0.5 * ph), stroke=3))
        for i, p_ in enumerate(nodes):
            glow(c, *p_, 26, 'amber', a * net * 0.6)
            circle(c, *p_, 7, (255, 230, 170), a * net)
        if crackp > 0:
            crack(c, 31, (700, 520), (1500, 900), crackp, (10, 10, 12), 9, a, 3, 10, 0.25, glowc='red')
    return pts


def eureka_logo(c, x, y, s=1.0, a=1.0, t=0):
    """Original channel mark: an amber spark over an open scroll + wordmark."""
    c.save(); c.translate(x, y); c.scale(s, s)
    glow(c, 0, -110, 160, 'amber', 0.5 * a)
    for k in range(8):
        ang = k * math.pi / 4 + t * 0.3
        L = 60 if k % 2 == 0 else 34
        poly(c, [(math.cos(ang - 0.18) * 10, -110 + math.sin(ang - 0.18) * 10), (math.cos(ang) * L, -110 + math.sin(ang) * L),
                 (math.cos(ang + 0.18) * 10, -110 + math.sin(ang + 0.18) * 10)], 'amber', a)
    circle(c, 0, -110, 12, (255, 240, 200), a)
    text(c, 'The Eureka Archive', 0, 40, 96, 'serif', 400, 'cream', alpha=a)
    line(c, -260, 80, 260, 80, 'amber', a, 4)
    c.restore()


# =====================================================================================
# COLD OPEN
# =====================================================================================
def harbor_dawn(c, t, a=1.0, night=0.0, beam=0.6):
    top = lerp_col((16, 44, 66), (4, 14, 24), night); bot = lerp_col((236, 150, 84), (20, 50, 66), night)
    sky(c, top, bot, 700, a)
    stars(c, t, a * (0.25 + 0.75 * night), 70, 420)
    if night < 0.9:
        sun(c, 1260, 700 - 40 * clamp(t / 8), 64, a * (1 - night), (255, 196, 110))
    skyline(c, 930, 2400, 706, a, lerp_col((44, 50, 62), (8, 20, 28), night), seed=11, hmin=40, hmax=130, lit=0.5 + 0.5 * night, t=t)
    pharos(c, 380, 712, 470, a, t, col=lerp_col((120, 100, 92), (40, 52, 60), night), fire=1, beam=beam)
    poly(c, [(150, 712), (300, 690), (520, 694), (640, 712)], lerp_col((70, 62, 60), (14, 28, 34), night), a)
    sea(c, 700, t, a, lerp_col((40, 70, 84), (8, 34, 46), night), lerp_col((10, 34, 46), (2, 14, 20), night),
        sparkle=(1260, lerp_col((255, 200, 120), (255, 190, 90), night)) if night < 0.9 else None)


def ship(c, x, y, w=420, a=1.0, t=0, col=WOOD, sail=1.0, sail_col=(236, 222, 190), dir=1, bob=True, fire=0.0, stripe='amber'):
    """Greek merchant ship (swan-neck stern, square sail), facing right when dir=1."""
    if a <= 0.003:
        return
    b = math.sin(t * 1.8 + x * 0.01) * 5 if bob else 0
    c.save(); c.translate(x, y + b); c.scale(dir, 1)
    pa = skia.Path(); pa.moveTo(-0.46 * w, -0.06 * w); pa.lineTo(0.44 * w, -0.06 * w)
    pa.quadTo(0.47 * w, 0.02 * w, 0.36 * w, 0.1 * w); pa.lineTo(-0.3 * w, 0.1 * w)
    pa.quadTo(-0.5 * w, 0.06 * w, -0.52 * w, -0.12 * w); pa.quadTo(-0.53 * w, -0.24 * w, -0.44 * w, -0.25 * w)
    pa.quadTo(-0.47 * w, -0.14 * w, -0.46 * w, -0.06 * w); pa.close()
    c.drawPath(pa, P(col, a))
    c.drawLine(-0.44 * w, -0.0 * w, 0.42 * w, -0.0 * w, P(stripe, a * 0.8, stroke=max(2, w * 0.012)))
    c.drawLine(-0.4 * w, -0.05 * w, -0.52 * w, 0.14 * w, P(WOODD, a, stroke=max(2, w * 0.014)))
    c.drawLine(0.02 * w, -0.06 * w, 0.02 * w, -0.8 * w, P(WOODD, a, stroke=max(2, w * 0.016)))
    if sail > 0.02:
        yt = -0.74 * w; yb = lerp(-0.72 * w, -0.2 * w, sail)
        c.drawLine(-0.3 * w, yt, 0.34 * w, yt, P(WOODD, a, stroke=max(2, w * 0.012)))
        pa = skia.Path(); pa.moveTo(-0.28 * w, yt); pa.lineTo(0.32 * w, yt); pa.quadTo(0.38 * w, (yt + yb) / 2, 0.3 * w, yb)
        pa.lineTo(-0.26 * w, yb); pa.quadTo(-0.2 * w, (yt + yb) / 2, -0.28 * w, yt); pa.close()
        c.drawPath(pa, P(sail_col, a))
        for k in range(1, 4):
            c.drawLine(-0.27 * w + k * 0.14 * w, yt, -0.25 * w + k * 0.14 * w, yb, P(shade(sail_col, 0.85), a, stroke=2))
    else:
        rrect(c, -0.3 * w, -0.76 * w, 0.64 * w, 0.04 * w, 6, sail_col, a)
    if fire > 0:
        flames(c, -0.35 * w, 0.35 * w, -0.06 * w, t, a * fire, w * 0.12, seed=int(x) % 97)
    c.restore()


def pier(c, x0, x1, y, a=1.0):
    c.drawRect(skia.Rect(x0, y - 14, x1, y + 6), P(WOOD, a))
    for k in range(int((x1 - x0) / 60) + 1):
        xx = x0 + k * 60
        c.drawRect(skia.Rect(xx, y + 6, xx + 12, y + 120), P(WOODD, a))
        c.drawLine(xx, y - 14, xx, y + 6, P(WOODD, a * 0.5, stroke=2))


def b0(c, t, dur, ctx):
    ta = cue(ctx, dur, 'and royal officials')
    z = kf(t, [(0, 1.18), (dur, 1.0)], smooth)
    with look(c, z, kf(t, [(0, 820), (dur, 960)], smooth), kf(t, [(0, 620), (dur, 560)], smooth)):
        harbor_dawn(c, t)
        birds(c, t, 1, 6, 500, 220)
        sp = prog(t, 0.0, max(1.0, ta - 0.4), ease_out)
        sx = lerp(2400, 1330, sp)
        ship(c, sx, 820, 620, 1, t, sail=lerp(1.0, 0.0, prog(t, ta - 1.4, 1.2)), dir=-1)
        pier(c, 300, 1080, 846)
        # gangplank
        gp = prog(t, ta - 0.3, 0.5)
        if gp > 0:
            line(c, 1060, 832, lerp(1060, 1140, gp), lerp(832, 784, gp), WOOD, 1, 12)
        for k in range(3):
            wt = t - ta - k * 0.45
            if wt < -0.6:
                xx = 560 + k * 110
                fig(c, xx, 832, 150, SIL, prog(t, 0.6 + k * 0.2, 0.6), kind='hat', staff='staff')
                continue
            wp = clamp((wt + 0.6) / 2.6)
            pts = [(560 + k * 110, 832), (1060, 832), (1150, 782), (1260 - k * 50, 782)]
            px, py = mover(pts, smooth(wp))
            fig(c, px, py, 150, SIL, 1, kind='hat', staff='staff', walk=t if wp < 1 else None)
    a = prog(t, 0.4, 0.8)
    kicker(c, 'Alexandria, Egypt', W / 2, 120, t, a=a, size=34)
    text(c, '2,200 YEARS AGO', W / 2, 220, 92, 'black', 400, 'cream', alpha=a, reveal=prog(t, 0.5, 1.2, smooth))


def amphora(c, x, y, s=1.0, a=1.0, col=(176, 96, 60)):
    c.save(); c.translate(x, y); c.scale(s, s)
    pa = skia.Path(); pa.moveTo(-14, -100); pa.lineTo(14, -100); pa.quadTo(60, -60, 40, 20); pa.lineTo(4, 80); pa.lineTo(-4, 80)
    pa.lineTo(-40, 20); pa.quadTo(-60, -60, -14, -100); pa.close()
    c.drawPath(pa, P(col, a))
    for sx in (-1, 1):
        c.drawPath(path([(sx * 14, -92), (sx * 34, -88), (sx * 34, -60)], close=False), P(shade(col, 0.8), a, stroke=7))
    c.drawLine(-36, -30, 36, -30, P(shade(col, 1.2), a * 0.5, stroke=4))
    c.restore()


def crate(c, x, y, w=200, h=150, a=1.0):
    rrect(c, x, y, w, h, 6, WOOD, a)
    rrect(c, x, y, w, h, 6, None, a, stroke=(WOODD, 6))
    c.drawLine(x, y, x + w, y + h, P(WOODD, a, stroke=6)); c.drawLine(x + w, y, x, y + h, P(WOODD, a, stroke=6))


def b1(c, t, dur, ctx):
    tb = cue(ctx, dur, 'They want')
    with cam(c, t, dur, (1.04, 1.12), ((0, 0), (-30, -10))):
        c.drawRect(skia.Rect(-200, -200, W + 200, H + 200), P((40, 26, 18)))
        for k in range(12):
            c.drawRect(skia.Rect(-200, k * 100, W + 200, k * 100 + 92), P((58 + (k % 3) * 6, 38, 24)))
        for k in range(5):
            c.drawRect(skia.Rect(k * 460 - 30, -200, k * 460 + 10, H + 200), P((30, 18, 12)))
        glow(c, 960, 380, 900, 'amber', 0.25)
        crate(c, 160, 600, 300, 230); crate(c, 1470, 560, 280, 260)
        for k, x in enumerate((560, 650, 1280, 1370)):
            amphora(c, x, 760 + (k % 2) * 30, 1.3)
        # coin sack shoved aside, coins spill
        push = prog(t, 0.3, 0.6, ease_out)
        bx = lerp(960, 1160, push)
        for k in range(9):
            r = rng(k).random(3)
            cx = bx - 40 + push * (r[0] * 260 - 60); cy = 830 + push * (r[1] * 60)
            c.drawOval(skia.Rect(cx - 16, cy - 6, cx + 16, cy + 6), P('amber', 1))
        coinbag(c, bx, 770, 1.8, 1)
        # hand + arm lifting a scroll
        lp = prog(t, tb - 0.4, 0.9, ease_out)
        hx, hy = 900, lerp(820, 470, lp)
        roll(c, hx, hy, 300, 36, 1, -0.15, glow_=0.5 * lp)
        ex, ey = hx - 420, lerp(1250, 980, lp)
        c.drawLine(ex, ey, hx - 30, hy + 30, P((70, 50, 120), 1, stroke=70))
        c.drawLine(hx - 120, hy + 120, hx - 20, hy + 20, P((40, 28, 20), 1, stroke=46))
        circle(c, hx - 10, hy + 14, 34, (40, 28, 20), 1)
    big(c, 'NOT GOLD.', W / 2, 250, 130, 'cream', prog(t, 0.05, 0.3))
    s_, al = slam(t, tb)
    if al > 0:
        c.save(); c.translate(W / 2, 1000); c.scale(s_, s_)
        big(c, '*BOOKS.*', 0, 0, 150, 'amber', al)
        c.restore()


def b2(c, t, dur, ctx):
    t1 = cue(ctx, dur, 'The owners'); t2 = cue(ctx, dur, 'The king keeps')
    with cam(c, t, dur, (1.0, 1.04)):
        rrect(c, 60, 140, 880, 820, 26, 'panel', 0.6)
        rrect(c, 980, 140, 880, 820, 26, 'panel', 0.6)
        text(c, 'COPIED', 500, 220, 46, 'sans', 800, 'amber', alpha=prog(t, 0.1, 0.4), track=3)
        # scribe at desk
        rrect(c, 330, 740, 520, 26, 6, WOOD, 1)
        c.drawRect(skia.Rect(360, 766, 380, 900), P(WOODD)); c.drawRect(skia.Rect(800, 766, 820, 900), P(WOODD))
        hx, hy = fig(c, 250, 900, 330, SIL, 1, kind='scholar', seat=True, arm=0.3 + 0.08 * math.sin(t * 6))
        sheet(c, 350, 560, 220, 170, 1, 1, 4, seed=3, write=1, size=20)
        wp = prog(t, 0.3, max(1, t1 - 0.5), lin)
        sheet(c, 600, 560, 220, 170, 1, 1, 4, seed=3, write=wp, size=20, glow_=0.2)
        tag(c, 'ORIGINAL', 460, 535, 28, 'cream', 'ink', 1)
        tag(c, 'COPY', 710, 535, 28, 'amber', 'ink', 1)
        qx = 610 + (wp * 4 % 1) * 180; qy = 600 + int(wp * 4) * 34
        if wp < 1:
            c.drawLine(qx, qy, qx + 40, qy - 90, P('cream', 1, stroke=5))
        # right panel: two paths
        shelf(c, 1440, 260, 5, 3, 64, 1, 0.75, seed=4)
        tag(c, "KING'S LIBRARY", 1600, 500, 34, 'amber', 'ink', 1)
        water_y = 860
        sea(c, water_y, t, 1, SEA, SEAD, 990, 1850)
        ship(c, 1650, water_y + 4, 300, 1, t, sail=1, dir=1)
        tag(c, 'OWNER SAILS HOME', 1650, 950, 30, 'cream', 'ink', prog(t, t1, 0.4))
        p1 = prog(t, t1, 1.4, ease_io)
        if p1 > 0:
            arrow(c, 1050, 600, lerp(1050, 1540, p1), lerp(600, 780, p1), 'cream', 1, 6, 1)
            cp = mover([(1050, 600), (1300, 700), (1600, 760)], p1)
            roll(c, cp[0], cp[1], 120, 16, 1, 0.3)
            text(c, 'copy', 1260, 760, 34, 'sans', 700, 'cream', alpha=p1)
        p2 = prog(t, t2, 1.4, ease_io)
        if p2 > 0:
            arrow(c, 1050, 560, lerp(1050, 1420, p2), lerp(560, 420, p2), 'amber', 1, 7, 1)
            op = mover([(1050, 560), (1250, 480), (1500, 420)], p2)
            roll(c, op[0], op[1], 120, 16, 1, -0.3, glow_=0.4)
            text(c, 'original', 1210, 450, 34, 'sans', 800, 'amber', alpha=p2)


def b3(c, t, dur, ctx):
    tf = cue(ctx, dur, 'And most people'); tn = cue(ctx, dur, 'one terrible night')
    z = kf(t, [(0, 1.9), (tf - 0.2, 1.0)], ease_io)
    cy = kf(t, [(0, 880), (tf - 0.2, 560)], ease_io)
    fire = prog(t, tf + 0.3, 2.0, ease_in)
    with look(c, z, 960, cy):
        sky(c, lerp_col((10, 30, 44), (40, 12, 10), fire), lerp_col((40, 80, 90), (150, 50, 20), fire), 900)
        stars(c, t, 0.6 * (1 - fire), 60, 500)
        skyline(c, -400, 600, 900, 1, (18, 54, 58), seed=21, hmin=90, hmax=220, lit=0.6, t=t)
        skyline(c, 1330, 2400, 900, 1, (18, 54, 58), seed=22, hmin=90, hmax=220, lit=0.6, t=t)
        glow(c, 960, 640, 900, lerp_col((255, 182, 39), FIRE, fire), 0.3 + 0.2 * fire)
        facade(c, 960, 900, 740, 1, MARBLE, 8, 1, fire, t)
        skyline(c, -400, 2400, 1000, 1, (10, 34, 38), seed=23, hmin=60, hmax=140)
        c.drawRect(skia.Rect(-400, 1000, 2400, 1600), P((10, 34, 38)))
        if fire > 0:
            smoke(c, 960, 480, t, fire, 12, 160, 4, (40, 30, 30), 60)
    if fire > 0:
        ash(c, t, fire, 70, seed=3)
    ta = 1 - prog(t, tf, 0.5)
    text(c, 'THE LIBRARY OF', W / 2, 140, 44, 'sans', 800, 'amber', alpha=ta * prog(t, 0.5, 0.6), track=6, shadow=False)
    text(c, 'ALEXANDRIA', W / 2, 250, 120, 'serif', 400, 'cream', alpha=ta * prog(t, 0.6, 0.6), reveal=prog(t, 0.6, 1.0))
    s_, al = slam(t, tn + 0.2)
    if al > 0:
        c.save(); c.translate(W / 2, 220); c.scale(s_, s_)
        big(c, 'ONE NIGHT?', 0, 0, 150, 'cream', al)
        c.restore()


SUSPECTS = [('general', 'ROMAN GENERAL', 'a Roman general'), ('bishop', 'BISHOP', 'a bishop'), ('emperor', 'EMPEROR', 'an emperor'),
            ('caliph', 'CALIPH', 'a caliph')]


def lineup_bg(c, a=1.0):
    c.drawRect(skia.Rect(-200, 180, W + 200, 900), P((22, 40, 44), a))
    for k in range(7):
        y = 230 + k * 100
        c.drawLine(-200, y, W + 200, y, P('cream', a * 0.12, stroke=3))
        text(c, f"{7 - k}'", 70, y - 10, 26, 'mono', 700, 'cream', alpha=a * 0.3, shadow=False)


def b4(c, t, dur, ctx):
    tr = cue(ctx, dur, "They can't")
    with cam(c, t, dur, (1.0, 1.05)):
        lineup_bg(c, prog(t, 0, 0.4))
        kicker(c, 'The ancient sources blame...', W / 2, 140, t, size=34)
        for k, (kind, lab, ph) in enumerate(SUSPECTS):
            t0 = cue(ctx, dur, ph) - 0.15
            s_, al = slam(t, t0)
            if al <= 0:
                continue
            x = 330 + k * 420
            c.save(); c.translate(x, 560); c.scale(s_, s_)
            suspect(c, 0, 0, 360, 560, kind, al, q=prog(t, t0 + 0.35, 0.4), label=lab, t=t)
            c.restore()
    big(c, "THEY CAN'T *ALL* BE RIGHT", W / 2, 1000, 70, 'cream', prog(t, tr, 0.4))


def b5(c, t, dur, ctx):
    tl_ = cue(ctx, dur, 'and what we')
    with cam(c, t, dur, (1.0, 1.05)):
        ca = 1 - prog(t, 3.2, 0.4)
        if ca > 0:
            lineup_bg(c, ca)
            for k, (kind, lab, ph) in enumerate(SUSPECTS):
                fp = prog(t, 0.2 + k * 0.4, 0.5, ease_io)
                suspect(c, 330 + k * 420, 560 - (1 - ca) * 200, 360, 560, kind, ca, flip=fp, q=0, label=lab)
        up = prog(t, 3.3, 1.2, ease_io)
        if up > 0:
            r = sheet(c, 160, 380, 1600, 330, up, up, 0, seed=9, write=0, size=26)
            line(c, 260, 600, lerp(260, 1660, up), 600, INK, up, 4)
            for k, (s, x) in enumerate((('SLOWER.', 460), ('STRANGER.', 960), ('SADDER.', 1460))):
                tk = 3.9 + k * (max(1.5, dur - 4.9)) / 3
                p = prog(t, tk, 0.4, back)
                if p > 0:
                    circle(c, x, 600, 14, 'red', clamp(p))
                    text(c, s, x, 540, 76, 'black', 400, INK, alpha=clamp(p), shadow=False)
            text(c, 'centuries', 1660, 660, 30, 'hand', 700, INK, alpha=up, align='right', shadow=False)
    text(c, 'What really destroyed it?', W / 2, 220, 64, 'serif', 400, 'cream', alpha=prog(t, 3.3, 0.5))
    text(c, 'And what did we *lose?*', W / 2, 900, 64, 'serif', 400, 'cream', alpha=prog(t, tl_, 0.5))


# =====================================================================================
# CHAPTER 1: A king who wanted every book
# =====================================================================================
def b6(c, t, dur, ctx):
    with cam(c, t, dur, (1.0, 1.05)):
        # ash reassembles into a scroll
        r = rng(4).random((70, 3))
        cp = prog(t, 0.0, 1.8, ease_in)
        for k, (x, y, s) in enumerate(r):
            sx, sy = x * W, y * H
            tx_, ty_ = 760 + (k % 14) * 30, 860 + (k // 14) * 8 - 16
            px, py = lerp(sx, tx_, cp), lerp(sy, ty_, cp)
            c.drawRect(skia.Rect(px - 5, py - 2, px + 5, py + 2), P('amber' if k % 4 == 0 else (200, 190, 170), 0.8 * (1 - prog(t, 1.6, 0.4))))
        roll(c, 960, 860, 440, 40, prog(t, 1.5, 0.5), glow_=0.4)
        # dial spinning backwards
        dp = prog(t, 0.6, max(1.5, dur - 1.6), ease_io)
        cx, cy, R = 960, 430, 280
        circle(c, cx, cy, R + 18, 'ink', 0.7)
        circle(c, cx, cy, R, 'amber', 1, stroke=6)
        for k in range(60):
            ang = -k * math.pi / 30 - dp * 18
            L = 26 if k % 5 == 0 else 12
            c.drawLine(cx + math.cos(ang) * R, cy + math.sin(ang) * R, cx + math.cos(ang) * (R - L), cy + math.sin(ang) * (R - L), P('cream', 0.8, stroke=4 if k % 5 == 0 else 2))
        ang = -math.pi / 2 - dp * 40
        c.drawLine(cx, cy, cx + math.cos(ang) * (R - 50), cy + math.sin(ang) * (R - 50), P('amber', 1, stroke=8))
        circle(c, cx, cy, 14, 'amber', 1)
        v = int(round(lerp(2026, -331, dp)))
        v = -1 if v == 0 else v
        text(c, yrs(v), cx, cy + 130, 76, 'black', 400, 'cream', alpha=1)
        if dp >= 1:
            pulse_ring(c, cx, cy, t, 'amber', R, R + 120, 1.8, 4)
    text(c, 'Rewind', W / 2, 90, 34, 'sans', 800, 'muted', alpha=prog(t, 0.3, 0.4) * (1 - prog(t, dur - 0.8, 0.4)), track=6, upper=True)


def b7(c, t, dur, ctx):
    tf = cue(ctx, dur, 'founded'); td = cue(ctx, dur, 'Eight years later')
    s = 8.2 * (1 + 0.06 * t / dur)
    G = medmap(c, kf(t, [(0, (26.0, 34.0)), (dur, (28.0, 32.5))]), s, 1, hl={'eg': EGYPT})
    text(c, 'MEDITERRANEAN SEA', *G(20.5, 34.6), 44, 'serif', 400, 'cream', alpha=0.6 * prog(t, 0.2, 0.6))
    text(c, 'EGYPT', *G(29.0, 26.5), 70, 'serif', 400, 'cream', alpha=prog(t, 0.4, 0.6))
    x, y = G(*ALEX)
    pin(c, x, y, t, 'ALEXANDRIA', 1, tf, side='left', size=46)
    tag(c, 'c. 331 BC', x - 32, y + 80, 36, 'amber', 'ink', prog(t, tf + 0.3, 0.4), align='right')
    # Alexander medallion
    mp = prog(t, tf + 0.6, 0.6, back)
    if mp > 0:
        mx, my = x + 230, y - 250
        g = prog(t, td, 1.0)
        c.drawLine(x + 14, y - 14, mx - 60, my + 80, P('cream', 0.6 * clamp(mp), stroke=3))
        circle(c, mx, my, 120 * mp, lerp_col((30, 56, 60), (40, 44, 46), g), 1)
        circle(c, mx, my, 120 * mp, lerp_col((255, 182, 39), (120, 128, 128), g), 1, stroke=6)
        c.save(); c.clipRect(skia.Rect(mx - 118, my - 118, mx + 118, my + 118))
        fig(c, mx, my + 118 * mp, 200 * mp, lerp_col(SIL, (70, 76, 78), g), 1, kind='diadem', accent=lerp_col((255, 182, 39), GREY, g))
        c.restore()
        tag(c, 'ALEXANDER THE GREAT', mx, my + 175, 34, 'cream', 'ink', clamp(mp))
        tag(c, 'DIES 323 BC', mx, my + 230, 38, 'red', 'ink', prog(t, td + 0.4, 0.4), name='black', weight=400)


EMPIRE = {
    'mac': [(19.5, 42), (24, 42.3), (26.5, 41.3), (26, 40), (23.5, 39.5), (23, 37), (21.5, 36.8), (20.5, 39.5)],
    'ana': [(26.5, 41.3), (29, 41.2), (31, 41.2), (36, 41.8), (41, 41.2), (40, 38), (36, 36.6), (30, 36.3), (27, 37), (26, 40)],
    'asi': [(36, 36.6), (40, 38), (41, 41.2), (48, 40), (55, 38), (62, 37), (70, 37), (72, 33), (68, 26), (60, 25.5), (57, 27),
            (51, 28), (48, 30), (44, 31), (39, 32.5), (35.5, 33.2)],
    'egy': [(20, 32.5), (25, 31.6), (29.9, 31.2), (32.5, 31.3), (34.3, 31.3), (35, 29.5), (34.5, 28), (32.5, 24), (32.9, 22),
            (25, 22), (25, 29.5), (20, 30.5)],
}


def b8(c, t, dur, ctx):
    ts = cue(ctx, dur, 'shattered'); tp = cue(ctx, dur, 'One of them'); tfam = cue(ctx, dur, 'His family')
    s = 5.0 * (1 + 0.04 * t / dur)
    G = medmap(c, (46, 33), s, 1)
    sp = prog(t, ts, 1.6, ease_out)
    cols = {'mac': (110, 150, 200), 'ana': (150, 120, 190), 'asi': (190, 120, 110), 'egy': (255, 182, 39)}
    allc = (196, 170, 120)
    cen = G(40, 33)
    for k, (name, pts) in enumerate(EMPIRE.items()):
        sc = [G(*q) for q in pts]
        mx = sum(p[0] for p in sc) / len(sc); my = sum(p[1] for p in sc) / len(sc)
        dx, dy = (mx - cen[0]) * 0.12 * sp, (my - cen[1]) * 0.12 * sp
        col = lerp_col(allc, cols[name], sp)
        poly(c, [(x + dx, y + dy) for x, y in sc], col, 0.55 + 0.3 * (name == 'egy') * sp, stroke=(lerp_col(allc, (255, 240, 210), sp), 3))
    if sp > 0:
        for k in range(3):
            crack(c, 40 + k, G(*[(26.5, 41.3), (36, 36.6), (34.3, 31.3)][k]), G(*[(26, 37), (41, 41.2), (36, 33.5)][k]), sp, 'cream', 5, 1 - sp * 0.5, 1)
    text(c, "ALEXANDER'S EMPIRE", *G(52, 35.5), 56, 'serif', 400, 'cream', alpha=prog(t, 0.2, 0.5) * (1 - prog(t, tp, 0.5)))
    ex, ey = G(29.5, 27.5)
    pin_a = prog(t, tp, 0.5)
    if pin_a > 0:
        tag(c, 'PTOLEMY TAKES EGYPT', ex, ey + 30, 40, 'ink', 'amber', pin_a, bga=0.95)
    # family tree
    fp = prog(t, tfam - 0.2, 0.6)
    if fp > 0:
        x0 = 1350
        rrect(c, x0 - 60, 120, 600, 860, 26, 'ink', 0.85 * fp, shadow=True)
        text(c, 'THE PTOLEMIES', x0 + 240, 190, 40, 'sans', 800, 'amber', alpha=fp, track=3)
        names = ['PTOLEMY I', 'PTOLEMY II', 'PTOLEMY III', '...', 'CLEOPATRA']
        for k, nm in enumerate(names):
            p = prog(t, tfam + k * 0.55, 0.5, back)
            y = 290 + k * 150
            if k:
                line(c, x0 + 60, y - 110, x0 + 60, y - 40, 'cream', fp * clamp(p), 4)
            if nm == '...':
                for j in range(3):
                    circle(c, x0 + 60, y - 40 + j * 22, 6, 'cream', fp * clamp(p))
                continue
            fig(c, x0 + 60, y + 50, 140 * clamp(p), SIL if k < 4 else (60, 30, 60), fp, kind='queen' if k == 4 else 'crown')
            circle(c, x0 + 60, y - 10, 62, 'amber', fp * clamp(p) * 0.6, stroke=3)
            text(c, nm, x0 + 150, y + 4, 44, 'sans', 800, 'cream' if k < 4 else 'amber', align='left', alpha=fp * clamp(p))
        bp = prog(t, tfam + 2.5, 0.6)
        text(c, 'NEARLY 300 YEARS', x0 + 240, 236, 30, 'sans', 800, 'cream', alpha=fp * bp)


def palace_bg(c, a=1.0, col=(26, 70, 70)):
    c.drawRect(skia.Rect(-300, -300, W + 300, H + 300), P((14, 44, 46), a))
    for k in range(9):
        x = -100 + k * 270
        c.drawRect(skia.Rect(x, 60, x + 90, 900), P(col, a))
        c.drawRect(skia.Rect(x - 20, 40, x + 110, 80), P(shade(col, 1.15), a))
    c.drawRect(skia.Rect(-300, 880, W + 300, H + 300), P((30, 52, 50), a))
    for k in range(-2, 14):
        c.drawLine(k * 180, 880, k * 260 - 600, H + 40, P((20, 40, 40), a, stroke=3))


def b9(c, t, dur, ctx):
    tc = cue(ctx, dur, 'Ancient writers credit')
    with cam(c, t, dur, (1.0, 1.06), ((0, 0), (-30, 0))):
        palace_bg(c)
        glow(c, 1300, 600, 600, 'amber', 0.25)
        throne(c, 1320, 900, 330)
        fig(c, 1330, 900, 400, SIL, 1, kind='crown', seat=True, face=-1, arm=1.0)
        hx, hy = fig(c, 760, 905, 440, SIL, 1, kind='scholar', held='scroll', arm=0.2)
        bp = prog(t, tc - 0.2, 0.9, ease_out)
        if bp > 0:
            for k, (dx, dy, r) in enumerate(((30, -500, 16), (70, -560, 24), (120, -630, 32))):
                circle(c, 760 + dx, 905 + dy, r * clamp(bp * 3 - k), 'cream', 0.9)
            cx_, cy_ = 560, 230
            for (ox, oy, r) in ((-160, 0, 120), (0, -50, 150), (170, -10, 130), (60, 70, 130), (-90, 70, 110)):
                circle(c, cx_ + ox, cy_ + oy, r * bp, 'cream', 0.95)
            if bp > 0.6:
                shelf(c, cx_ - 170, cy_ - 110, 5, 3, 68, clamp((bp - 0.6) / 0.4), prog(t, tc + 0.6, 2.0, lin), seed=2)
    np_ = prog(t, 0.6, 0.6, ease_out)
    x = lerp(-700, 100, np_)
    rrect(c, x, 900, 900, 140, 18, 'amber', np_, shadow=True)
    text(c, 'DEMETRIUS OF PHALERUM', x + 40, 962, 52, 'black', 400, INK, align='left', alpha=np_, shadow=False)
    text(c, "Aristotle's school · once ruled Athens", x + 42, 1012, 32, 'sans', 700, INK, align='left', alpha=np_, shadow=False)


def magnifier2(c, x, y, r=110, a=1.0):
    glow(c, x, y, r, 'cream', 0.15 * a)
    magnifier(c, x, y, r, 'cream', a)


def b10(c, t, dur, ctx):
    tm = cue(ctx, dur, 'Many historians'); tg = cue(ctx, dur, 'and gets other')
    ta = 1 - prog(t, tm - 0.3, 0.5)
    if ta > 0:
        with cam(c, t, dur, (1.0, 1.06)):
            up = prog(t, 0.2, 1.0, ease_io)
            sheet(c, 360, 230, 1200, 620, ta, up, 8, seed=12, write=1, title_='LETTER OF ARISTEAS', size=34,
                  hl=(2, 5) if t > tg else (), hlcol='red')
            if t > tg:
                for k, row in enumerate((2, 5)):
                    cross(c, 1620, 230 + 50 + 34 * 2 + (row + 0.6) * ((620 - 30 - 118) / 8) - 10, 50, 'red', ta, prog(t, tg + 0.2 + k * 0.4, 0.4))
            mx = kf(t, [(0.8, 500), (tg, 1100), (tm, 1300)])
            magnifier2(c, mx, 520 + 60 * math.sin(t * 1.4), 110, ta * prog(t, 0.8, 0.4))
            tag(c, 'WRITTEN 100+ YEARS LATER', W / 2, 960, 46, 'amber', 'ink', ta * prog(t, cue(ctx, dur, 'was written'), 0.4))
    tb = prog(t, tm - 0.2, 0.5)
    if tb > 0:
        with cam(c, t - tm, dur - tm, (1.0, 1.04)):
            X = tl_axis(c, 200, 1720, 700, tb, prog(t, tm, 1.0), (-300, -250, -200, -150), -320, -140)
            # Ptolemy I -> II at 283 BC
            x283 = X(-283)
            circle(c, x283, 700, 14, 'amber', tb)
            tag(c, '283 BC', x283, 640, 40, 'amber', 'ink', tb, name='black', weight=400)
            cp = prog(t, cue(ctx, dur, 'who took the throne') - 0.3, 1.2, ease_io)
            fig(c, x283 - 180, 560, 260, SIL, tb, kind=None)
            tag(c, 'PTOLEMY I', x283 - 180, 620, 30, 'cream', 'ink', tb)
            fig(c, x283 + 180, 560, 260, SIL, tb * prog(t, tm + 0.6, 0.5), kind=None)
            tag(c, 'PTOLEMY II', x283 + 180, 620, 30, 'amber', 'ink', tb * prog(t, tm + 0.6, 0.5))
            hx = lerp(x283 - 180, x283 + 180, cp); hy = 560 - 260 * 0.95 - math.sin(cp * math.pi) * 120
            c.save(); c.translate(hx, hy)
            poly(c, [(-34, 0), (34, 0), (34, -40), (17, -22), (0, -50), (-17, -22), (-34, -40)], 'amber', tb)
            c.restore()
            # letter much later
            xl = X(-170)
            lp = prog(t, tm + 1.0, 0.6)
            roll(c, xl, 600, 130, 20, tb * lp, glow_=0.3)
            tag(c, 'LETTER', xl, 560, 30, 'cream', 'ink', tb * lp)
            gp = prog(t, tm + 1.4, 0.9)
            arrow(c, x283 + 20, 800, lerp(x283 + 20, xl - 20, gp), 800, 'red', tb, 6, 1)
            text(c, '100+ YEARS', (x283 + xl) / 2, 860, 44, 'black', 400, 'red', alpha=tb * gp)
            big(c, 'LIBRARY BUILT UNDER *PTOLEMY II?*', W / 2, 200, 64, 'cream', tb * prog(t, tm + 0.3, 0.5))


def muse(c, x, y, h, a, k):
    held = ['scroll', None, 'quill', None, 'scroll', None, 'compass', None, 'scroll'][k % 9]
    fig(c, x, y, h, SIL, a, kind='queen' if k % 3 == 0 else 'hood', held=held, arm=[-0.6, 0.6, 0.2, -1.0, 0.4, 1.0, 0.0, -0.4, 0.8][k % 9],
        accent=(255, 200, 90))


def b11(c, t, dur, ctx):
    tm = cue(ctx, dur, 'a shrine'); tw_ = cue(ctx, dur, 'where we get')
    with cam(c, t, dur, (1.0, 1.06), ((0, 20), (0, -10))):
        top, pk = facade(c, 960, 1090, 900, 1, MARBLE, 6, 0.7, 0, t, pediment=True)
        # frieze with nine muses
        c.drawRect(skia.Rect(960 - 477, top - 150, 960 + 477, top - 70), P(shade(MARBLE, 0.85)))
        for k in range(9):
            p = prog(t, tm + 0.1 + k * 0.18, 0.4, back)
            if p > 0:
                muse(c, 960 - 400 + k * 100, top - 74, 74 * clamp(p), clamp(p), k)
        tag(c, '9 MUSES', 960 + 560, top - 96, 34, 'amber', 'ink', prog(t, tm + 1.0, 0.4), align='left')
    # word morph
    f = font('black', 150, 400)
    src, dst = 'MOUSEION', 'MUSEUM'
    mp = prog(t, tw_ - 0.3, 1.2, lin)
    for word, sign in ((src, -1), (dst, 1)):
        ws = [tw(ch, f) for ch in word]; total = sum(ws) + 8 * (len(word) - 1)
        x = W / 2 - total / 2
        for k, ch in enumerate(word):
            lp = clamp(mp * (len(word) + 2) - k)
            al = (1 - lp) if sign < 0 else lp
            al *= prog(t, 0.2, 0.5)
            if al > 0.01:
                dy = (lp * 40) if sign < 0 else (1 - lp) * -40
                c.drawString(ch, x + 6, 200 + dy + 10, f, P('black', al * 0.5, blur=8))
                c.drawString(ch, x, 200 + dy, f, P('cream' if sign < 0 else 'amber', al))
            x += ws[k] + 8
    text(c, 'shrine to the Muses', W / 2, 290, 46, 'serif', 400, 'cream', alpha=prog(t, tm, 0.5) * (1 - mp))
    text(c, 'where we get the word', W / 2, 290, 46, 'serif', 400, 'cream', alpha=mp)


def hall(c, a=1.0, t=0):
    c.drawRect(skia.Rect(-300, -300, W + 300, H + 300), P((20, 54, 56), a))
    for k in range(7):
        x = -60 + k * 330
        pa = skia.Path(); pa.addArc(skia.Rect(x, 150, x + 240, 390), 180, 180)
        c.drawRect(skia.Rect(x, 270, x + 240, 720), P((12, 34, 36), a))
        c.drawPath(pa, P((12, 34, 36), a))
        glow(c, x + 120, 420, 140, 'amber', 0.12 * a)
    c.drawRect(skia.Rect(-300, 720, W + 300, H + 300), P((34, 62, 58), a))


def scholars_at_table(c, t, a=1.0, n=7, present=None):
    rrect(c, 180, 730, 1560, 30, 8, WOOD, a)
    c.drawRect(skia.Rect(220, 760, 250, 900), P(WOODD, a)); c.drawRect(skia.Rect(1670, 760, 1700, 900), P(WOODD, a))
    for k in range(n):
        x = 300 + k * 220
        if present is not None and not present[k]:
            continue
        fig(c, x, 900, 300, SIL, a, kind='scholar' if k % 2 else 'hood', seat=True, face=1 if k % 2 else -1,
            arm=0.3 + 0.15 * math.sin(t * 2 + k))
    for k in range(n):
        x = 300 + k * 220
        bowl(c, x + 60, 720, 0.5, a)


def b12(c, t, dur, ctx):
    ts = cue(ctx, dur, 'According'); t1 = cue(ctx, dur, 'salaries'); t2 = cue(ctx, dur, 'free meals'); t3 = cue(ctx, dur, 'no taxes')
    tj = cue(ctx, dur, 'Their only job')
    with cam(c, t, dur, (1.0, 1.05)):
        hall(c)
        scholars_at_table(c, t)
        for k, (tk, lab) in enumerate(((t1, 'SALARY'), (t2, 'FREE MEALS'), (t3, 'NO TAXES'))):
            p = prog(t, tk - 0.2, 0.5, back)
            if p <= 0:
                continue
            x = 480 + k * 480; y = 360
            circle(c, x, y, 110 * p, 'ink', 0.75)
            circle(c, x, y, 110 * p, 'amber', 1, stroke=4)
            if k == 0:
                coinbag(c, x, y, 1.3 * p, 1)
            elif k == 1:
                bowl(c, x, y + 10, 1.4 * p, 1)
            else:
                roll(c, x, y, 150 * p, 28 * p, 1, -0.3)
                cross(c, x, y, 120 * p, 'red', 1, prog(t, tk + 0.2, 0.4))
            text(c, lab, x, y + 170, 46, 'black', 400, 'cream', alpha=clamp(p))
        bp = prog(t, tj - 0.2, 0.5, back)
        if bp > 0:
            bulb(c, 960, 160, 1.1 * bp, 1, prog(t, tj + 0.3, 0.3), t)
    kicker(c, 'A think tank', W / 2, 1040, t, a=prog(t, 0.3, 0.4), size=32)
    tag(c, 'ACCORDING TO STRABO', 1700, 80, 30, 'amber', 'ink', prog(t, ts, 0.4) * (1 - prog(t, t1 + 1.5, 0.4)))


def globe(c, x, y, r, a=1.0, fill=0.0, t=0, seed=3):
    circle(c, x, y, r, (24, 80, 96), a)
    c.save(); pa = skia.Path(); pa.addCircle(x, y, r); c.clipPath(pa, doAntiAlias=True)
    for k in range(-3, 4):
        c.drawOval(skia.Rect(x - r * abs(math.cos(k * 0.45 + t * 0.2)), y - r, x + r * abs(math.cos(k * 0.45 + t * 0.2)), y + r), P('cream', a * 0.15, stroke=2))
        c.drawLine(x - r, y + k * r * 0.28, x + r, y + k * r * 0.28, P('cream', a * 0.15, stroke=2))
    rr = rng(seed).random((140, 2))
    for k, (u, v) in enumerate(rr):
        if k / 140 < fill:
            ang = u * 6.28; d = math.sqrt(v) * r * 0.92
            px, py = x + math.cos(ang) * d, y + math.sin(ang) * d
            rrect(c, px - 12, py - 5, 24, 10, 5, PAPY, a)
    c.restore()
    circle(c, x, y, r, 'cream', a * 0.6, stroke=4)


def b13(c, t, dur, ctx):
    tt = cue(ctx, dur, 'with a target'); tw_ = cue(ctx, dur, 'In effect')
    with cam(c, t, dur, (1.0, 1.04)):
        cp = prog(t, 0.6, max(1.2, tt - 1.0), ease_out)
        v = 200000 * cp
        text(c, fmtnum(v), 560, 520, 170, 'black', 400, 'amber', alpha=prog(t, 0.3, 0.4))
        text(c, 'SCROLLS', 560, 610, 54, 'sans', 800, 'cream', alpha=prog(t, 0.3, 0.4), track=4)
        roll(c, 560, 330, 280, 40, prog(t, 0.2, 0.4), glow_=0.3)
        tag(c, 'CLAIMED BY THE LETTER OF ARISTEAS', 560, 760, 32, 'muted', 'ink', prog(t, 1.0, 0.5))
        # gauge
        gx, gy0, gh = 1180, 900, 640
        rrect(c, gx - 50, gy0 - gh, 100, gh, 18, 'ink', 0.7)
        fh = gh * 0.4 * cp
        rrect(c, gx - 40, gy0 - fh - 6, 80, fh, 14, 'amber', 1)
        for k in range(6):
            y = gy0 - gh * k / 5
            text(c, f'{k * 100}k', gx - 70, y + 10, 26, 'sans', 700, 'muted', align='right', alpha=0.8)
        tp = prog(t, tt, 0.6)
        line(c, gx - 90, gy0 - gh, gx + 90 + 300 * tp, gy0 - gh, 'red', tp, 5, 1, dash=[16, 10])
        tag(c, 'TARGET 500,000', gx + 120, gy0 - gh + 60, 40, 'red', 'ink', tp, align='left', name='black', weight=400)
        gp = prog(t, tw_ - 0.3, 0.6, back)
        if gp > 0:
            globe(c, 1560, 640, 190 * gp, 1, prog(t, tw_, max(1, dur - tw_ - 0.6), lin), t)
            text(c, 'EVERY BOOK IN THE WORLD', 1560, 900, 38, 'sans', 800, 'cream', alpha=clamp(gp), maxw=520)


def b14(c, t, dur, ctx):
    ts = cue(ctx, dur, 'The Ptolemies had'); tn = cue(ctx, dur, "And it wasn't")
    sp = prog(t, ts, 0.25, ease_in)
    shake = (1 - clamp((t - ts - 0.25) / 0.4)) * 14 if t > ts + 0.25 else 0
    z = kf(t, [(0, 1.0), (ts, 1.04), (dur, 1.35)], ease_io)
    with look(c, z, 960 + math.sin(t * 70) * shake, 600 + math.cos(t * 60) * shake):
        glow(c, 960, 600, 700, 'amber', 0.18)
        sheet(c, 560, 360, 800, 480, 1, 1, 6, seed=21, write=0, size=30)
        if sp > 0:
            sc = lerp(3.0, 1.0, sp)
            c.save(); c.translate(960, 600); c.scale(sc, sc)
            seal(c, 0, 0, 120, clamp(sp * 1.5))
            c.restore()
    flash(c, t, ts + 0.25, 0.35, 'amber')
    dark = prog(t, ts + 0.6, 1.5)
    c.drawRect(skia.Rect(0, 0, W, H), P('black', 0.35 * dark))
    text(c, 'How do you collect *every book?*', W / 2, 170, 66, 'serif', 400, 'cream', alpha=prog(t, 0.2, 0.5) * (1 - prog(t, tn - 0.4, 0.4)))
    s_, al = slam(t, tn + 0.3)
    if al > 0:
        c.save(); c.translate(W / 2, 930); c.scale(s_, s_)
        big(c, 'NOT *POLITE.*', 0, 0, 140, 'cream', al)
        c.restore()


# =====================================================================================
# CHAPTER 2: The greatest book heist
# =====================================================================================
def mini_pharos(c, x, y, s=1.0, a=1.0, t=0):
    pharos(c, x, y, 160 * s, a, t, fire=1)


def acropolis(c, x, y, s=1.0, a=1.0, col=MARBLE):
    poly(c, [(x - 160 * s, y), (x - 110 * s, y - 60 * s), (x + 120 * s, y - 60 * s), (x + 170 * s, y)], (120, 110, 90), a)
    temple(c, x, y - 60 * s, 180 * s, a, col, 6)


def b15(c, t, dur, ctx):
    ta = cue(ctx, dur, 'writing roughly')
    with cam(c, t, dur, (1.0, 1.05), ((0, 0), (-20, 0))):
        palace_bg(c, 1, (24, 64, 64))
        glow(c, 1300, 640, 600, 'amber', 0.25)
        rrect(c, 1020, 700, 620, 28, 6, WOOD, 1)
        c.drawRect(skia.Rect(1050, 728, 1074, 880), P(WOODD)); c.drawRect(skia.Rect(1580, 728, 1604, 880), P(WOODD))
        sheet(c, 1120, 560, 260, 140, 1, 1, 3, seed=5, write=1, size=20)
        for k in range(3):
            rrect(c, 1430 + k * 50, 620 - k * 10, 36, 80 + k * 10, 8, [(120, 160, 170), (176, 96, 60), (200, 190, 150)][k], 1)
        c.drawLine(1400, 690, 1470, 670, P(SILVER, 1, stroke=5)); c.drawLine(1395, 680, 1460, 655, P(SILVER, 1, stroke=4))
        fig(c, 960, 880, 380, SIL, 1, kind='scholar', seat=True, arm=0.25 + 0.05 * math.sin(t * 3))
    np_ = prog(t, 0.4, 0.6, ease_out)
    x = lerp(-700, 90, np_)
    rrect(c, x, 110, 760, 150, 18, 'amber', np_, shadow=True)
    text(c, 'GALEN', x + 40, 190, 80, 'black', 400, INK, align='left', alpha=np_, shadow=False)
    text(c, 'most famous doctor of the Roman world', x + 42, 238, 32, 'sans', 700, INK, align='left', alpha=np_, shadow=False)
    ap = prog(t, ta - 0.3, 1.6, ease_io)
    if ap > 0:
        arrow(c, 900, 990, lerp(900, 330, ap), 990, 'cream', 1, 7, 1, 26)
        tag(c, '~400 YEARS EARLIER', 620, 960, 40, 'amber', 'ink', ap, name='black', weight=400)
        mp = prog(t, ta + 1.0, 0.5, back)
        if mp > 0:
            circle(c, 220, 900, 110 * mp, 'ink', 0.8)
            mini_pharos(c, 220, 985, 0.95 * mp, 1, t)
            tag(c, 'ALEXANDRIA', 220, 1050, 30, 'cream', 'ink', clamp(mp))


def b16(c, t, dur, ctx):
    tl_ = cue(ctx, dur, 'The originals went'); to_ = cue(ctx, dur, 'The owners sailed')
    with cam(c, t, dur, (1.0, 1.04)):
        sea(c, 720, t, 1, SEA, SEAD)
        ship(c, 260, 730, 380, 1, t, sail=0.0, dir=1)
        tag(c, 'ARRIVING SHIP', 260, 850, 30, 'cream', 'ink', 1)
        pier(c, 430, 1100, 650)
        # belt
        rrect(c, 430, 600, 560, 30, 12, (60, 66, 66), 1)
        for k in range(14):
            xx = 430 + ((k * 40 + t * 120) % 560)
            c.drawLine(xx, 604, xx, 626, P((100, 108, 108), 1, stroke=3))
        # scribe desk
        rrect(c, 960, 560, 240, 24, 6, WOOD, 1)
        fig(c, 1080, 640, 220, SIL, 1, kind='scholar', arm=-0.2 + 0.2 * math.sin(t * 7), held='quill')
        tag(c, 'COPIED', 1080, 690, 30, 'amber', 'ink', 1)
        shelf(c, 1450, 140, 6, 3, 62, 1, 0.4 + 0.5 * prog(t, tl_, dur - tl_, lin), seed=6)
        tag(c, 'ROYAL COLLECTION', 1636, 380, 32, 'amber', 'ink', 1)
        sea_ship_x = 1640 + prog(t, to_, dur - to_, lin) * 260
        ship(c, sea_ship_x, 900, 300, 1, t, sail=1, dir=1)
        tag(c, 'COPIES SAIL AWAY', 1640, 1010, 30, 'cream', 'ink', prog(t, to_, 0.4))
        for k in range(14):
            u = (t - k * 0.75) / 4.0
            if u < 0 or u > 1:
                continue
            p1 = [(300, 690), (440, 600), (990, 600)]
            if u < 0.45:
                x, y = mover(p1, u / 0.45)
                roll(c, x, y - 22, 120, 17, 1, 0.0)
                continue
            v = (u - 0.45) / 0.55
            if k % 2 == 0 or t < tl_:
                x, y = mover([(990, 600), (1250, 420), (1480, 300)], v)
                roll(c, x, y, 120, 17, 1, -0.4, glow_=0.25)
                if t > tl_ - 0.5:
                    rrect(c, x + 30, y + 16, 70, 22, 4, 'amber', 1)
            else:
                x, y = mover([(990, 600), (1300, 780), (sea_ship_x - 40, 860)], v)
                roll(c, x, y, 120, 17, 1, 0.4)
    tag(c, '"FROM THE SHIPS"', W / 2, 140, 58, INK, 'amber', prog(t, tl_ + 0.5, 0.4), name='black', weight=400, bga=0.95)


def archive_room(c, a=1.0, t=0, glowp=1.0):
    c.drawRect(skia.Rect(-300, -300, W + 300, H + 300), P((46, 52, 50), a))
    r = rng(9)
    for row in range(14):
        off = (row % 2) * 90
        for k in range(-1, 12):
            x = k * 180 + off - 60; y = row * 80 - 40
            rrect(c, x + 4, y + 4, 172, 72, 6, lerp_col((70, 74, 70), (86, 88, 82), r.random()), a)
    c.drawRect(skia.Rect(-300, 860, W + 300, H + 300), P((34, 38, 36), a))
    glow(c, 960, 640, 800, 'amber', 0.3 * glowp * a)


def capsa(c, x, y, s=1.0, a=1.0, label=None, glow_=0.0, col=(150, 96, 50), shiny=0.0, t=0):
    """Cylindrical scroll case."""
    if glow_ > 0:
        glow(c, x, y - 80 * s, 220 * s, 'amber', glow_ * a)
    c.save(); c.translate(x, y); c.scale(s, s)
    rrect(c, -70, -200, 140, 200, 14, col, a)
    c.drawOval(skia.Rect(-70, -222, 70, -178), P(shade(col, 1.25), a))
    for k in range(3):
        circle(c, -30 + k * 30, -200, 13, PAPY, a)
    for yy in (-150, -50):
        c.drawRect(skia.Rect(-70, yy, 70, yy + 12), P('gold', a))
    if shiny > 0:
        c.drawLine(-40, -180, -40, -20, P('white', a * shiny * 0.6, stroke=10))
        for k in range(3):
            ang = t * 2 + k * 2.1
            circle(c, math.cos(ang) * 90, -110 + math.sin(ang) * 80, 6, 'white', a * shiny)
    c.restore()
    if label:
        tag(c, label, x, y + 60 * s, 32 * s, 'cream', 'ink', a)


TRAG = ['AESCHYLUS', 'SOPHOCLES', 'EURIPIDES']


def b17(c, t, dur, ctx):
    ta = cue(ctx, dur, 'Athens kept')
    mp = 1 - prog(t, ta, 0.5)
    if mp > 0:
        fp = prog(t, 0.3, max(1.0, ta - 0.6), ease_io)
        G = medmap(c, kf(t, [(0, ALEX), (0.3, ALEX), (max(1.0, ta - 0.3), (26.0, 35.0))]), 9.0, mp, hl={'eg': EGYPT, 'gr': (90, 130, 170)})
        ax, ay = G(*ALEX); bx, by = G(*ATHENS)
        pts = arc_pts((ax, ay), (bx, by), 0.2)
        tip = route(c, pts, fp, mp)
        pin(c, ax, ay, t, 'ALEXANDRIA', mp, 0.0, side='right')
        pin(c, bx, by, t, 'ATHENS', mp, max(0.3, ta - 1.0), side='left')
    if t > ta - 0.2:
        a = prog(t, ta - 0.2, 0.5)
        with cam(c, t - ta, dur - ta, (1.0, 1.06)):
            archive_room(c, a, t)
            for k, nm in enumerate(TRAG):
                p = prog(t, ta + 0.4 + k * 0.5, 0.5, back)
                capsa(c, 560 + k * 400, 860, 1.2 * clamp(p) + 0.001, a * clamp(p), nm, 0.6)
            mask(c, 860, 300, 1.4, a * prog(t, ta + 1.8, 0.5), 'cream', sad=False)
            mask(c, 1060, 300, 1.4, a * prog(t, ta + 2.0, 0.5), 'cream', sad=True)
            text(c, 'OFFICIAL MASTER COPIES', W / 2, 160, 52, 'black', 400, 'cream', alpha=a)


def ingot2(c, x, y, s=1.0, a=1.0):
    poly(c, [(x - 40 * s, y), (x + 40 * s, y), (x + 30 * s, y - 22 * s), (x - 30 * s, y - 22 * s)], SILVER, a)
    poly(c, [(x - 30 * s, y - 22 * s), (x + 30 * s, y - 22 * s), (x + 24 * s, y - 28 * s), (x - 24 * s, y - 28 * s)], (240, 244, 246), a)


def silver_pile(c, x, y, s=1.0, a=1.0, n=10):
    k = 0
    for row in range(4):
        for j in range(4 - row):
            if k >= n:
                return
            ingot2(c, x + (j - (3 - row) / 2) * 84 * s, y - row * 26 * s, s, a); k += 1


def b18(c, t, dur, ctx):
    tb = cue(ctx, dur, 'asked to borrow'); td = cue(ctx, dur, 'security deposit'); tf = cue(ctx, dur, 'fifteen talents')
    tfo = cue(ctx, dur, 'A fortune')
    with cam(c, t, dur, (1.0, 1.04)):
        sky(c, (20, 60, 78), (120, 170, 170), 640)
        sea(c, 640, t, 1, SEA, SEAD)
        mini_pharos(c, 200, 660, 1.6, 1, t)
        tag(c, 'ALEXANDRIA', 200, 720, 34, 'cream', 'ink', 1)
        acropolis(c, 1720, 650, 1.2)
        tag(c, 'ATHENS', 1720, 720, 34, 'cream', 'ink', 1)
        sp = prog(t, td - 0.3, max(1.5, tfo - td + 0.5), ease_io)
        sx = lerp(560, 1380, sp)
        ship(c, sx, 760, 420, 1, t, sail=1)
        if sp < 0.98:
            silver_pile(c, sx + 10, 726, 0.6, 1, 6)
        else:
            silver_pile(c, 1600, 720, 0.6, 1, 10)
        # official with contract
        op = prog(t, td, 0.5)
        hx, hy = fig(c, 1610, 652, 190, SIL, op, kind=None, arm=-0.5 + 0.25 * math.sin(t * 6), face=-1)
        if op > 0:
            sheet(c, hx - 80, hy - 50, 76, 86, op, 1, 3, seed=4, write=1, size=11, rolls=False)
            tag(c, 'nervous Athens', 1610, 440, 30, 'cream', 'ink', op)
        cp = prog(t, tf - 0.2, 0.5, back)
        if cp > 0:
            c.save(); c.translate(W / 2, 260); c.scale(cp, cp)
            rrect(c, -330, -110, 660, 170, 24, 'ink', 0.85, shadow=True)
            text(c, f'{int(round(15 * prog(t, tf, 1.0))):d} TALENTS', 0, 10, 96, 'black', 400, SILVER, alpha=1, shadow=False)
            text(c, 'OF SILVER · DEPOSIT', 0, 50, 30, 'sans', 800, 'cream', alpha=1, shadow=False)
            c.restore()
        stamp(c, 'A FORTUNE', W / 2, 460, t, tfo, 64, 'amber', -6)
    tag(c, 'PTOLEMY III (most scholars think)', W / 2, 100, 36, 'cream', 'ink', win(t, tb - 0.4, tf - 0.3))
    for k in range(3):
        p = prog(t, tb + 0.4 + k * 0.3, 0.4)
        if p > 0 and t < tf:
            capsa(c, 1340 + k * 120, 980, 0.5, p * (1 - prog(t, tf - 0.5, 0.4)), None, 0.4)


def palace_door(c, x, y, w=420, h=560, close=0.0, a=1.0):
    rrect(c, x - w / 2 - 50, y - h - 60, w + 100, h + 60, 10, MARBLED, a)
    poly(c, [(x - w / 2 - 70, y - h - 60), (x, y - h - 160), (x + w / 2 + 70, y - h - 60)], MARBLED, a)
    c.drawRect(skia.Rect(x - w / 2, y - h, x + w / 2, y), P((10, 16, 18), a))
    glow(c, x, y - h / 2, w * 0.6, 'amber', 0.3 * a * (1 - close))
    dw = w / 2 * clamp(close)
    for s_ in (-1, 1):
        x0 = x + s_ * w / 2; x1 = x0 - s_ * dw
        c.drawRect(skia.Rect(min(x0, x1), y - h, max(x0, x1), y), P((120, 70, 34), a))
        if dw > 10:
            for k in range(4):
                c.drawRect(skia.Rect(min(x0, x1) + 14, y - h + 30 + k * 130, max(x0, x1) - 14, y - h + 140 + k * 130), P((100, 58, 28), a, stroke=4))
    if close >= 1:
        circle(c, x - 20, y - h / 2, 12, 'gold', a); circle(c, x + 20, y - h / 2, 12, 'gold', a)


def b19(c, t, dur, ctx):
    ts = cue(ctx, dur, 'Then he sent'); tk = cue(ctx, dur, 'kept the originals'); tv = cue(ctx, dur, 'and told')
    with cam(c, t, dur, (1.0, 1.04)):
        palace_bg(c, 1, (24, 62, 62))
        sea(c, 900, t, 1, SEA, SEAD)
        cl = prog(t, tk + 0.6, 0.35, ease_in)
        palace_door(c, 960, 880, 380, 520, cl)
        if t > tk + 0.95 and t < tk + 1.4:
            flash(c, t, tk + 0.95, 0.25)
        # old originals move into the doorway
        op = prog(t, tk - 0.2, 0.8, ease_io)
        for k in range(3):
            x = lerp(760 + k * 200, 900 + k * 60, op)
            capsa(c, x, 870, lerp(0.7, 0.45, op), 1 - prog(t, tk + 0.6, 0.3) if op >= 1 else 1, None, 0.3, col=(130, 86, 48))
        tag(c, 'ORIGINALS', 960, 260, 40, 'amber', 'ink', prog(t, tk, 0.4), name='black', weight=400)
        # new copies
        for k in range(3):
            p = prog(t, 0.4 + k * 0.4, 0.5, back)
            sp = prog(t, ts, 1.6, ease_in)
            x = lerp(260 + k * 120, 2300 + k * 120, sp); y = 1000 - 40 * math.sin(sp * math.pi)
            capsa(c, x, y, 0.55 * clamp(p), clamp(p), None, 0.5, col=(200, 150, 70), shiny=1, t=t)
        sp = prog(t, ts, 1.6, ease_in)
        ship(c, lerp(400, 2300, sp), 920, 360, 1, t, sail=1)
        tag(c, 'NEW COPIES → ATHENS', 380, 820, 34, 'cream', 'ink', prog(t, 0.4, 0.4) * (1 - prog(t, ts + 1.2, 0.4)))
        vp = prog(t, tv, 0.5, back)
        if vp > 0:
            rrect(c, 1380, 120, 460, 300, 24, 'ink', 0.85 * clamp(vp), shadow=True)
            silver_pile(c, 1610, 320, 0.8 * clamp(vp), 1, 10)
            text(c, '"KEEP THE SILVER"', 1610, 390, 40, 'black', 400, SILVER, alpha=clamp(vp))
    kicker(c, 'Back in Alexandria', W / 2, 80, t, size=30)


def b20(c, t, dur, ctx):
    ta = cue(ctx, dur, 'to keep'); tn = cue(ctx, dur, 'And Athens')
    with cam(c, t, dur, (1.0, 1.05)):
        text(c, 'HE PAID A *FORTUNE...*', W / 2, 200, 110, 'black', 400, INK, accent=(200, 110, 10), alpha=prog(t, 0.1, 0.4),
             reveal=prog(t, 0.1, 1.0), shadow=False)
        text(c, 'TO KEEP A LIBRARY BOOK.', W / 2, 330, 90, 'black', 400, INK, alpha=prog(t, ta, 0.4), reveal=prog(t, ta, 1.0), shadow=False)
        cp = prog(t, ta + 0.4, 0.6, back)
        if cp < 1:
            glow(c, 960, 700, 400, 'amber', 0.4 * (1 - clamp(cp)))
            silver_pile(c, 960, 760, 1.6, 1 - clamp(cp), 10)
            text(c, '15 TALENTS OF SILVER', 960, 860, 50, 'black', 400, INK, alpha=prog(t, 0.6, 0.4) * (1 - clamp(cp)), shadow=False)
        if cp > 0:
            c.save(); c.translate(960, 700); c.rotate(-4); c.scale(cp, cp)
            rrect(c, -460, -230, 920, 460, 10, (250, 244, 226), 1, shadow=True)
            rrect(c, -460, -230, 920, 80, 10, (196, 70, 56), 1)
            text(c, 'ROYAL LIBRARY OF ALEXANDRIA', 0, -176, 36, 'sans', 800, 'cream', alpha=1, shadow=False)
            for k, (l, v) in enumerate((('BORROWED BY', 'Ptolemy III'), ('TITLE', 'Aeschylus · Sophocles · Euripides'), ('DUE BACK', ''))):
                y = -80 + k * 90
                text(c, l, -420, y, 28, 'sans', 800, (120, 110, 100), align='left', alpha=1, shadow=False)
                text(c, v, -160, y, 40, 'hand', 700, (30, 40, 90), align='left', alpha=1, shadow=False)
                c.drawLine(-170, y + 14, 420, y + 14, P((170, 190, 210), 1, stroke=2))
            c.restore()
        stamp(c, 'NEVER', 1110, 900, t, tn - 0.1, 110, 'red', -12)
    text(c, 'Athens kept the silver.', W / 2, 1050, 44, 'serif', 400, INK, alpha=prog(t, tn + 0.5, 0.5), shadow=False)


def balance2(c, x, y, tilt, a=1.0, lfn=None, rfn=None, arm=380):
    rrect(c, x - 110, y + 400, 220, 30, 8, 'gold', a)
    c.drawLine(x, y + 400, x, y, P('gold', a, stroke=16))
    poly(c, [(x - 30, y - 10), (x + 30, y - 10), (x, y - 50)], 'gold', a)
    dx = math.cos(tilt) * arm; dy = math.sin(tilt) * arm
    lx, ly = x - dx, y + dy; rx, ry = x + dx, y - dy
    c.drawLine(lx, ly, rx, ry, P('gold', a, stroke=12))
    for (px, py, fn) in ((lx, ly, lfn), (rx, ry, rfn)):
        c.drawLine(px, py, px - 140, py + 200, P('gold', a * 0.8, stroke=3)); c.drawLine(px, py, px + 140, py + 200, P('gold', a * 0.8, stroke=3))
        pa = skia.Path(); pa.addArc(skia.Rect(px - 160, py + 160, px + 160, py + 250), 0, 180); pa.close()
        c.drawPath(pa, P('gold', a))
        if fn:
            fn(c, px, py + 196, a)


def b21(c, t, dur, ctx):
    tb = cue(ctx, dur, 'Some historians'); to_ = cue(ctx, dur, 'Others note'); th = cue(ctx, dur, 'editions of Homer')
    cities = ['MARSEILLE', 'CHIOS', 'SINOPE']
    def left(c, x, y, a):
        roll(c, x, y - 22, 160, 22, a, 0, glow_=0.2)
    def right(c, x, y, a):
        for k, nm in enumerate(cities):
            p = prog(t, th - 0.3 + k * 0.45, 0.4, ease_in)
            if p <= 0:
                continue
            yy = lerp(y - 500, y - 22 - k * 40, p)
            roll(c, x + (k - 1) * 30, yy, 150, 18, a)
            if p >= 1:
                tag(c, nm, x + 190, y - 22 - k * 40 + 10, 30, 'cream', 'ink', a, align='left')
    n = sum(prog(t, th - 0.3 + k * 0.45, 0.4) for k in range(3))
    tilt = 0.16 - n * 0.06 + math.sin(t * 2.2) * 0.03
    with cam(c, t, dur, (1.0, 1.04)):
        balance2(c, 960, 360, tilt, 1, left, right)
        tag(c, 'LEGEND?', 960 - 380, 740 + 0.16 * 380, 44, 'cream', 'ink', 1, name='black', weight=400)
        tag(c, 'PATTERN', 960 + 380, 760, 44, 'amber', 'ink', prog(t, to_, 0.4), name='black', weight=400)
    big(c, 'IS IT TRUE?', W / 2, 150, 100, 'cream', prog(t, 0.1, 0.4))
    tag(c, 'ROGER BAGNALL: HARD TO BELIEVE', 480, 1020, 34, 'cream', 'ink', prog(t, tb + 0.6, 0.4))
    tag(c, 'HOMER EDITIONS FROM ACROSS THE GREEK WORLD', 1340, 1020, 30, 'amber', 'ink', prog(t, th, 0.4))


def scroll_mountain(c, cx, by, wid, hgt, p, a=1.0, seed=3):
    r = rng(seed)
    rows = 14
    for row in range(rows):
        f = row / rows
        if f > p:
            break
        y = by - row * hgt / rows
        half = wid / 2 * (1 - f)
        n = max(1, int(half * 2 / 70))
        for k in range(n):
            x = cx - half + (k + 0.5) * half * 2 / n + (r.random() - 0.5) * 20
            roll(c, x, y, 80, 15, a, (r.random() - 0.5) * 0.4, col=lerp_col(PAPY, PAPYD, r.random()))


def b22(c, t, dur, ctx):
    tm = cue(ctx, dur, 'Then they gathered'); ti = cue(ctx, dur, 'including a man'); ts = cue(ctx, dur, 'with nothing more')
    z = kf(t, [(0, 1.0), (dur, 1.12)], smooth)
    with look(c, z, 960, kf(t, [(0, 640), (dur, 540)], smooth)):
        sky(c, (8, 24, 36), (60, 90, 100), 960)
        stars(c, t, 0.6, 80, 600)
        mp = prog(t, 0.1, max(1.5, tm - 0.2), ease_out)
        scroll_mountain(c, 960, 960, 1500, 640, mp)
        c.drawRect(skia.Rect(-400, 960, 2400, 1600), P((10, 30, 34)))
        sun(c, 200, 700, 50, prog(t, ti - 0.6, 0.8), (255, 196, 110))
        fp = prog(t, ti - 0.2, 0.5)
        if fp > 0:
            top = (960, 960 - 640 * 0.93)
            fig(c, top[0] - 50, top[1], 140, SIL, fp, kind='scholar', arm=-0.2)
            sp = prog(t, ti + 0.3, 0.4, ease_in)
            c.drawLine(top[0] + 10, top[1], top[0] + 10, top[1] - 120 * sp, P(WOODD, fp, stroke=7))
            shp = prog(t, ts - 0.5, max(1.0, dur - ts), ease_io)
            if shp > 0:
                L = lerp(0, 1100, shp)
                poly(c, [(top[0] + 6, top[1]), (top[0] + 14, top[1]), (top[0] + 14 + L, top[1] + 40 + L * 0.25), (top[0] + 6 + L, top[1] + 52 + L * 0.25)], 'amber', 0.85)
                glow(c, top[0] + L, top[1] + 46 + L * 0.25, 60, 'amber', 0.6)
    text(c, 'A MOUNTAIN OF BOOKS', W / 2, 150, 70, 'black', 400, 'cream', alpha=win(t, 0.4, ti))
    text(c, 'measured the planet with a *shadow*', W / 2, 150, 64, 'serif', 400, 'cream', alpha=prog(t, ts, 0.5))


# =====================================================================================
# CHAPTER 3: The minds inside
# =====================================================================================
def corridor(c, a=1.0, depth=1.0):
    """Library corridor in one-point perspective, lined with pigeonholes."""
    vx, vy = 960, 520
    c.drawRect(skia.Rect(-300, -300, W + 300, H + 300), P((18, 30, 30), a))
    poly(c, [(-300, H + 200), (W + 300, H + 200), (vx + 120, vy + 80), (vx - 120, vy + 80)], (54, 46, 36), a)
    poly(c, [(-300, -300), (W + 300, -300), (vx + 120, vy - 100), (vx - 120, vy - 100)], (14, 22, 24), a)
    for side in (-1, 1):
        for k in range(10):
            f0 = k / 10; f1 = (k + 1) / 10
            def pt(f, yy):
                x = lerp(960 + side * 1100, vx + side * 120, f)
                return (x, lerp(yy, vy + (yy - 540) * 0.16, f))
            q = [pt(f0, -100), pt(f1, -100), pt(f1, 1000), pt(f0, 1000)]
            poly(c, q, lerp_col(WOOD, (40, 34, 28), f0), a)
            for row in range(6):
                for j in range(2):
                    fa = lerp(f0, f1, 0.1 + j * 0.45); fb = lerp(f0, f1, 0.45 + j * 0.45)
                    ya = lerp(-60, 960, row / 6); yb = lerp(-60, 960, (row + 0.8) / 6)
                    cell = [pt(fa, ya), pt(fb, ya), pt(fb, yb), pt(fa, yb)]
                    poly(c, cell, (20, 16, 12), a)
                    cxm = sum(p[0] for p in cell) / 4; cym = sum(p[1] for p in cell) / 4
                    rr = abs(cell[1][0] - cell[0][0]) * 0.22
                    if rr > 2:
                        for dx in (-1, 1):
                            circle(c, cxm + dx * rr * 1.1, cym + rr * 0.5, rr, PAPY, a * (1 - f0 * 0.6))
    glow(c, vx, vy, 300, 'amber', 0.4 * a)


def b23(c, t, dur, ctx):
    tc = cue(ctx, dur, 'and he went on')
    with cam(c, t, dur, (1.0, 1.08)):
        corridor(c)
        wp = prog(t, 0.5, dur - 0.5, lin)
        s = lerp(1.0, 0.32, ease_out(wp))
        fig(c, 960 + 80 * (1 - wp), lerp(1060, 640, ease_out(wp)), 520 * s, SIL, 1, kind='scholar', walk=t, face=-1)
    np_ = prog(t, 0.3, 0.6, ease_out)
    x = lerp(-800, 90, np_)
    rrect(c, x, 110, 820, 160, 18, 'amber', np_, shadow=True)
    text(c, 'ERATOSTHENES', x + 40, 195, 84, 'black', 400, INK, align='left', alpha=np_, shadow=False)
    text(c, 'invited by Ptolemy III', x + 42, 246, 32, 'sans', 700, INK, align='left', alpha=np_, shadow=False)
    tag(c, 'CHIEF LIBRARIAN', 1500, 960, 56, INK, 'amber', prog(t, tc, 0.5), name='black', weight=400, bga=0.95)


def icon(c, kind, x, y, s=1.0, a=1.0, col='cream'):
    c.save(); c.translate(x, y); c.scale(s, s)
    if kind == 'map':
        poly(c, [(-50, -40), (-15, -50), (15, -40), (50, -50), (50, 40), (15, 50), (-15, 40), (-50, 50)], PAPY, a)
        c.drawLine(-15, -50, -15, 40, P(PAPYD, a, stroke=3)); c.drawLine(15, -40, 15, 50, P(PAPYD, a, stroke=3))
        polyline(c, [(-40, 20), (-10, -10), (20, 10), (40, -20)], 'red', a, 4, dash=[8, 6])
    elif kind == 'star':
        pts = []
        for k in range(10):
            ang = -math.pi / 2 + k * math.pi / 5; r = 50 if k % 2 == 0 else 22
            pts.append((math.cos(ang) * r, math.sin(ang) * r))
        poly(c, pts, 'amber', a)
    elif kind == 'lyre':
        c.drawPath(path([(-36, 40), (-46, -10), (-30, -50)], close=False), P('gold', a, stroke=8))
        c.drawPath(path([(36, 40), (46, -10), (30, -50)], close=False), P('gold', a, stroke=8))
        c.drawLine(-40, -24, 40, -24, P('gold', a, stroke=7)); rrect(c, -40, 34, 80, 14, 5, 'gold', a)
        for k in range(4):
            c.drawLine(-18 + k * 12, -24, -18 + k * 12, 36, P(col, a, stroke=2))
    elif kind == 'compass':
        c.drawLine(0, -50, -30, 46, P(SILVER, a, stroke=7)); c.drawLine(0, -50, 30, 46, P(SILVER, a, stroke=7))
        circle(c, 0, -50, 9, 'gold', a)
        pa = skia.Path(); pa.addArc(skia.Rect(-40, 10, 40, 70), 200, 140); c.drawPath(pa, P('amber', a, stroke=3))
    elif kind == 'quill':
        pa = skia.Path(); pa.moveTo(-34, 46); pa.cubicTo(-30, -10, 10, -40, 40, -54); pa.cubicTo(20, -20, 0, 20, -34, 46); c.drawPath(pa, P(col, a))
        c.drawLine(-34, 46, 30, -46, P(GREY, a, stroke=2))
    c.restore()


def b24(c, t, dur, ctx):
    tb = cue(ctx, dur, 'They also called'); ts = cue(ctx, dur, 'perhaps because')
    with cam(c, t, dur, (1.0, 1.05)):
        glow(c, 960, 640, 500, 'amber', 0.2)
        fig(c, 960, 1000, 440, SIL, 1, kind='scholar', held='scroll')
        ob = 1 - prog(t, tb, 0.5)
        for k, kd in enumerate(('map', 'star', 'lyre', 'compass', 'quill')):
            p = prog(t, 0.3 + k * 0.25, 0.5, back)
            ang = t * 0.6 + k * math.pi * 2 / 5
            x = 960 + math.cos(ang) * 560; y = 420 + math.sin(ang) * 120
            if p > 0:
                circle(c, x, y, 82 * clamp(p), 'ink', 0.75 * ob)
                circle(c, x, y, 82 * clamp(p), 'amber', ob, stroke=3)
                icon(c, kd, x, y, 1.0 * p, ob)
        big(c, 'PENTATHLOS', W / 2, 170, 110, 'amber', prog(t, 0.3, 0.4) * ob)
        text(c, '"the all-rounder"', W / 2, 240, 46, 'serif', 400, 'cream', alpha=prog(t, 0.8, 0.4) * ob)
        bp = prog(t, tb + 0.1, 0.5, ease_in)
        if bp > 0:
            y = lerp(-300, 520, bp)
            f = font('sans', 460, 800)
            c.drawString('β', 1240 - tw('β', f) / 2, y + 160, f, P('black', 0.5, blur=14))
            c.drawString('β', 1240 - tw('β', f) / 2, y + 150, f, P('amber', 1))
            text(c, '"BETA"', 1240, 900, 60, 'black', 400, 'cream', alpha=bp)
            rp = prog(t, ts, 0.5, back)
            if rp > 0:
                rx, ry = 1560, 420
                poly(c, [(rx - 40, ry + 40), (rx - 70, ry + 200), (rx - 20, ry + 170), (rx, ry + 220), (rx + 20, ry + 50)], 'blue', clamp(rp))
                poly(c, [(rx + 40, ry + 40), (rx + 70, ry + 200), (rx + 20, ry + 170), (rx, ry + 220), (rx - 20, ry + 50)], shade(PAL['blue'], 0.8), clamp(rp))
                circle(c, rx, ry, 90 * rp, (190, 196, 204), 1); circle(c, rx, ry, 70 * rp, (150, 158, 166), 1, stroke=5)
                text(c, '2nd', rx, ry + 22, 62, 'black', 400, INK, alpha=clamp(rp), shadow=False)
                qmark(c, 1700, 250, 180 * rp, 'amber', clamp(rp))
            tag(c, 'NOBODY IS QUITE SURE', 1240, 1010, 36, 'cream', 'ink', prog(t, cue(ctx, dur, 'Nobody'), 0.4))


def stick_scene(c, x, by, h, sun_ang, a=1.0, label=None, shadow_lbl=None, t=0, rays=True):
    """Upright gnomon; sun_ang = angle of rays from vertical (radians)."""
    if rays:
        for k in range(-3, 4):
            x0 = x + k * 90 - math.tan(sun_ang) * 600
            arrow(c, x0, by - 640, x0 + math.tan(sun_ang) * 520, by - 120, 'amber', a * 0.55, 4, 1, 16)
    c.drawRect(skia.Rect(x - 260, by, x + 260, by + 18), P((150, 110, 66), a))
    L = h * math.tan(sun_ang)
    if L > 1:
        poly(c, [(x, by), (x + L, by), (x + L, by + 6), (x, by + 6)], INK, a * 0.85)
    rrect(c, x - 7, by - h, 14, h, 4, WOODD, a)
    if label:
        tag(c, label, x, by + 80, 44, 'cream', 'ink', a, name='black', weight=400)
    if shadow_lbl:
        tag(c, shadow_lbl, x + 140, by - h * 0.5, 36, 'amber', 'ink', a, align='left')


def b25(c, t, dur, ctx):
    ts = cue(ctx, dur, 'at Syene'); tn = cue(ctx, dur, 'Upright sticks')
    with cam(c, t, dur, (1.0, 1.03)):
        G = medmap(c, (31.0, 27.6), 12.5, 1, hl={'eg': (206, 160, 92)})
        nile(c, G, 1, 7, prog(t, 0.2, 1.4))
        ax, ay = G(*ALEX); sx, sy = G(*SYENE)
        pin(c, ax, ay, t, 'ALEXANDRIA', 1, 0.3, side='left')
        pin(c, sx, sy, t, 'SYENE (ASWAN)', 1, ts, side='left')
        route(c, [(ax, ay), (sx, sy)], prog(t, ts + 0.3, 1.0), 0.6, 'cream', 3)
        tag(c, 'far to the south', (ax + sx) / 2 - 40, (ay + sy) / 2, 30, 'cream', 'ink', prog(t, ts + 0.8, 0.4), align='right')
    ip = prog(t, ts + 0.6, 0.6, back)
    if ip > 0:
        c.save(); c.translate(1500, 560); c.scale(ip, ip)
        rrect(c, -320, -380, 640, 760, 26, (20, 52, 60), 0.95, shadow=True)
        c.save(); c.clipRect(skia.Rect(-320, -380, 320, 380))
        sun(c, 0, -300, 46, 1, (255, 196, 110))
        stick_scene(c, 0, 200, 260, 0.0, 1, t=t)
        c.restore()
        rrect(c, -320, -380, 640, 760, 26, None, 1, stroke=('amber', 4))
        text(c, 'MIDSUMMER NOON', 0, 300, 40, 'sans', 800, 'cream', alpha=1, shadow=False)
        c.restore()
        tag(c, 'NO SHADOW', 1500, 700, 52, 'red', 'ink', prog(t, tn, 0.4), name='black', weight=400)


def angle_arc(c, x, y, r, a0, a1, a=1.0, col='amber', w=5, fill=False):
    pa = skia.Path(); pa.addArc(skia.Rect(x - r, y - r, x + r, y + r), math.degrees(a0), math.degrees(a1 - a0))
    if fill:
        pa.lineTo(x, y); pa.close(); c.drawPath(pa, P(col, a * 0.4))
    c.drawPath(pa, P(col, a, stroke=w))


def b26(c, t, dur, ctx):
    ta = cue(ctx, dur, 'The angle')
    ang = math.radians(7.2)
    with cam(c, t, dur, (1.0, 1.04)):
        for k, (lab, ax) in enumerate((('SYENE', 0.0), ('ALEXANDRIA', ang))):
            x = 520 + k * 880
            p = prog(t, 0.1 + k * 0.4, 0.6)
            rrect(c, x - 380, 140, 760, 820, 26, (24, 60, 66), 0.9 * p, shadow=True)
            c.save(); c.clipRect(skia.Rect(x - 380, 140, x + 380, 960))
            sky_ = (60, 110, 120)
            stick_scene(c, x - 60, 800, 420, ax, p, lab, t=t)
            c.restore()
            if k == 1:
                sp = prog(t, 1.0, 0.8)
                L = 420 * math.tan(ax)
                tag(c, 'SHADOW', x - 60 + L + 40, 760, 30, 'cream', 'ink', p * sp, align='left')
                apr = prog(t, ta, 0.8)
                if apr > 0:
                    # angle between stick and the ray through its tip
                    tx_, ty_ = x - 60, 800 - 420
                    c.drawLine(tx_, ty_, tx_ + L, 800, P('amber', apr, stroke=4))
                    angle_arc(c, tx_, ty_, 160, math.pi / 2 - ang, math.pi / 2, apr, 'amber', 6, fill=True)
                    tag(c, '1/50 OF A CIRCLE', x + 40, 340, 44, INK, 'amber', apr, name='black', weight=400, bga=0.95)
                    tag(c, 'about 7°', x + 40, 410, 38, 'cream', 'ink', prog(t, ta + 0.6, 0.4))
            else:
                tag(c, 'NO SHADOW', x - 60, 900, 34, 'cream', 'ink', p * 0.0)
    text(c, 'same moment, same sun', W / 2, 1040, 40, 'serif', 400, 'cream', alpha=prog(t, 0.6, 0.5))


def b27(c, t, dur, ctx):
    tp = cue(ctx, dur, 'that angle tells'); td = cue(ctx, dur, 'The distance'); tm = cue(ctx, dur, 'Multiply')
    cx, cy, R = 760, 560, 380
    ang = math.radians(7.2)
    with cam(c, t, dur, (1.0, 1.04)):
        # sun rays from the right
        for k in range(-5, 6):
            y = cy + k * 70
            arrow(c, 1880, y, 1250, y, 'amber', 0.45 * prog(t, 0.1, 0.5), 3, 1, 14)
        circle(c, cx, cy, R, (40, 104, 110), 1)
        circle(c, cx, cy, R, 'cream', 0.6, stroke=4)
        # copies of the wedge around the circle
        cp = prog(t, tm - 0.2, max(1.5, dur - tm - 0.5), lin)
        n = int(cp * 50)
        for k in range(n):
            a0 = -(k * ang)
            pa = skia.Path(); pa.moveTo(cx, cy)
            pa.lineTo(cx + math.cos(a0) * R, cy + math.sin(a0) * R)
            pa.arcTo(skia.Rect(cx - R, cy - R, cx + R, cy + R), math.degrees(a0), -math.degrees(ang), False); pa.close()
            c.drawPath(pa, P('amber' if k % 2 == 0 else 'gold', 0.55))
        # sticks and wedge
        sx, sy = cx + R, cy
        axx, ayy = cx + math.cos(-ang) * R, cy + math.sin(-ang) * R
        for (px, py, a_) in ((sx, sy, 0), (axx, ayy, -ang)):
            c.drawLine(px, py, px + math.cos(a_) * 60, py + math.sin(a_) * 60, P(WOODD, 1, stroke=8))
        wp = prog(t, tp, 0.8)
        if wp > 0:
            c.drawLine(cx, cy, lerp(cx, sx, wp), lerp(cy, sy, wp), P('cream', 1, stroke=3))
            c.drawLine(cx, cy, lerp(cx, axx, wp), lerp(cy, ayy, wp), P('cream', 1, stroke=3))
            angle_arc(c, cx, cy, 140, -ang, 0, wp, 'amber', 5, fill=True)
            tag(c, '7.2°', cx + 200, cy - 50, 34, 'amber', 'ink', wp)
        tag(c, 'SYENE', sx + 80, sy + 60, 34, 'cream', 'ink', prog(t, 0.4, 0.4), align='left')
        tag(c, 'ALEXANDRIA', axx + 80, ayy - 70, 34, 'cream', 'ink', prog(t, 0.6, 0.4), align='left')
        dp = prog(t, td, 0.6)
        if dp > 0:
            angle_arc(c, cx, cy, R + 24, -ang, 0, dp, 'red', 8)
            tag(c, '5,000 STADIA', sx + 80, cy - 4, 34, 'red', 'ink', dp, align='left')
    v = 5000 * max(1, int(cp * 50)) if cp > 0 else 0
    if cp > 0:
        rrect(c, 1290, 640, 580, 330, 26, 'ink', 0.85, shadow=True)
        text(c, f'× {max(1, int(cp * 50))}', 1580, 740, 64, 'black', 400, 'amber', alpha=1)
        text(c, fmtnum(v), 1580, 860, 100, 'black', 400, 'cream', alpha=1)
        text(c, 'STADIA AROUND THE EARTH', 1580, 920, 32, 'sans', 800, 'cream', alpha=prog(t, tm + 1.5, 0.5))
    text(c, 'parallel rays', 1560, 200, 40, 'serif', 400, 'amber', alpha=prog(t, 0.3, 0.5) * (1 - prog(t, tm, 0.4)))


def b28(c, t, dur, ctx):
    ts = cue(ctx, dur, 'On some'); to_ = cue(ctx, dur, 'On others'); te = cue(ctx, dur, 'Either way')
    x0 = 300; L = 1100
    with cam(c, t, dur, (1.0, 1.03)):
        text(c, 'How close was he?', W / 2, 160, 70, 'serif', 400, 'cream', alpha=prog(t, 0.1, 0.5))
        rows = [("EARTH'S REAL SIZE", 1.0, 'cream', 0.3), ('SHORT STADION', 1.02, 'amber', ts), ('LONG STADION', 1.15, 'red', to_)]
        for k, (lab, f, col, t0) in enumerate(rows):
            y = 360 + k * 190
            p = prog(t, t0, 1.0, ease_out)
            text(c, lab, x0, y - 30, 36, 'sans', 800, col, align='left', alpha=prog(t, t0, 0.4))
            rrect(c, x0, y, L * f * p, 60, 10, col, 0.9 * prog(t, t0, 0.2))
            for j in range(int(L * f * p / 50)):
                c.drawLine(x0 + j * 50, y, x0 + j * 50, y + (24 if j % 5 == 0 else 12), P(INK, 0.6, stroke=2))
        line(c, x0 + L, 300, x0 + L, 920, 'cream', 0.5, 3, dash=[12, 10])
        tag(c, 'within a few %', x0 + L * 1.02 + 30, 600, 34, 'amber', 'ink', prog(t, ts + 0.9, 0.4), align='left')
        tag(c, '~15% too high', x0 + L * 1.15 + 30, 790, 34, 'red', 'ink', prog(t, to_ + 0.9, 0.4), align='left')
    mp = prog(t, te, 0.4)
    big(c, 'THE *METHOD* WAS BRILLIANT', W / 2, 1010, 70, 'cream', mp)
    sp = prog(t, te + 0.4, 0.5, back)
    if sp > 0:
        icon(c, 'star', 1000, 920, 1.3 * sp, 1)


def drawers(c, x, y, labels, a=1.0, glowk=None):
    w, h = 420, 120
    rrect(c, x - 20, y - 20, w + 40, len(labels) * h + 40, 12, WOODD, a, shadow=True)
    for k, lab in enumerate(labels):
        yy = y + k * h
        rrect(c, x, yy + 8, w, h - 16, 8, WOOD, a)
        if glowk == k:
            rrect(c, x, yy + 8, w, h - 16, 8, None, a, stroke=('amber', 5))
        text(c, lab, x + w / 2, yy + 74, 40, 'black', 400, 'cream', alpha=a, shadow=False)
        circle(c, x + w - 40, yy + h / 2, 10, 'gold', a)


def b29(c, t, dur, ctx):
    tp = cue(ctx, dur, 'His Pinakes'); tc = cue(ctx, dur, 'The catalogue alone')
    labs = ['POETS', 'HISTORY', 'PHILOSOPHY', 'MEDICINE']
    with cam(c, t, dur, (1.0, 1.04)):
        hall(c)
        rrect(c, 260, 720, 900, 30, 8, WOOD, 1)
        fig(c, 420, 900, 330, SIL, 1, kind='scholar', seat=True, arm=0.2 + 0.1 * math.sin(t * 4))
        for k in range(30):
            r = rng(k).random(3)
            rrect(c, 640 + r[0] * 300, 680 - r[1] * 50, 60, 30, 4, PAPY if k % 3 else 'amber', 1)
        gk = None
        for k in range(16):
            u = (t - tp - k * 0.45) / 1.0
            if 0 < u < 1:
                d = k % 4
                pts = arc_pts((780, 660), (1380 + 120, 220 + d * 120 + 60), 0.35)
                x, y = mover(pts, ease_io(u))
                rrect(c, x - 30, y - 15, 60, 30, 4, 'amber', 1)
                if u > 0.85:
                    gk = d
        drawers(c, 1290, 220, labs, prog(t, tp - 0.4, 0.5) * (1 - prog(t, tc - 0.6, 0.4)), gk)
    np_ = prog(t, 0.4, 0.6, ease_out)
    x = lerp(-700, 80, np_)
    rrect(c, x, 90, 760, 150, 18, 'amber', np_, shadow=True)
    text(c, 'CALLIMACHUS', x + 40, 170, 72, 'black', 400, INK, align='left', alpha=np_, shadow=False)
    text(c, 'PINAKES = "TABLES"', x + 42, 218, 32, 'sans', 800, INK, align='left', alpha=np_ * prog(t, tp, 0.4), shadow=False)
    cp = prog(t, tc - 0.2, max(1.0, dur - tc - 0.6), ease_out)
    if cp > 0:
        n = int(120 * cp)
        for k in range(min(n, 40)):
            roll(c, 1500 + (k % 2) * 30, 1020 - k * 14, 200, 12, 1, 0, col=lerp_col(PAPY, PAPYD, (k * 37 % 10) / 10))
        rrect(c, 1240, 940 - 40 * 14, 220, 150, 20, 'ink', 0.85)
        text(c, f'{n}', 1350, 940 - 40 * 14 + 90, 90, 'black', 400, 'amber', alpha=1)
        text(c, 'SCROLLS', 1350, 940 - 40 * 14 + 132, 28, 'sans', 800, 'cream', alpha=1)
    text(c, 'authors · short biographies · opening words', W / 2, 1050, 36, 'sans', 700, 'cream', alpha=win(t, cue(ctx, dur, 'sorted authors'), tc + 0.2))


def b30(c, t, dur, ctx):
    tl_ = cue(ctx, dur, 'And, painfully'); tf = cue(ctx, dur, 'Only fragments')
    cp = prog(t, tl_, 2.0, ease_in)
    with cam(c, t, dur, (1.0, 1.05)):
        glow(c, 960, 700, 700, 'amber', 0.18 + 0.25 * cp)
        r = rng(5).random((40, 4))
        for k in range(40):
            delay = r[k, 0] * 0.6
            p = clamp((cp - delay) / 0.4)
            if p >= 1:
                continue
            y = 960 - k * 16 + p * p * 300
            if p > 0:
                for j in range(5):
                    circle(c, 960 + (r[k, 1] - 0.5) * 300 + (j - 2) * 30 * p, y + j * 8 * p, 6, PAPYD, (1 - p) * 0.8)
            else:
                roll(c, 960 + (k % 2) * 20 - 10, y, 280, 9, 1, 0, col=lerp_col(PAPY, PAPYD, r[k, 2]))
        sp = prog(t, tf - 0.3, 0.8)
        if sp > 0:
            for k in range(8):
                ang = k * 0.8 + t * 0.15
                x = 960 + math.cos(ang) * (260 + 60 * (k % 3)); y = 620 + math.sin(ang) * 170 + math.sin(t + k) * 14
                c.save(); c.translate(x, y); c.rotate(k * 23 + t * 6)
                poly(c, [(-34, -22), (20, -30), (36, -6), (26, 24), (-10, 30), (-30, 10)], PAPY, sp)
                c.drawLine(-20, -8, 18, -12, P(INK, sp * 0.6, stroke=3)); c.drawLine(-18, 6, 14, 2, P(INK, sp * 0.6, stroke=3))
                c.restore()
    text(c, 'ONE OF THE EARLIEST BIBLIOGRAPHIES', W / 2, 170, 52, 'black', 400, 'cream', alpha=prog(t, 0.2, 0.4) * (1 - prog(t, tl_, 0.4)))
    big(c, 'LOST TOO', W / 2, 200, 120, 'red', prog(t, tl_ + 0.3, 0.4))
    tag(c, 'ONLY FRAGMENTS SURVIVE', W / 2, 1000, 44, 'amber', 'ink', prog(t, tf, 0.4))


def b31(c, t, dur, ctx):
    tk = cue(ctx, dur, 'But we know'); tn = cue(ctx, dur, 'and no ancient')
    with cam(c, t, dur, (1.0, 1.05)):
        glow(c, 700, 600, 500, 'amber', 0.15)
        fig(c, 700, 960, 560, SIL, 1, kind=None, held='compass', arm=-0.3)
        qmark(c, 706, 960 - 560 * 0.87 - 20, 150, 'amber', prog(t, tk - 0.4, 0.5))
        bx, by_ = 1350, 560
        p1 = prog(t, 0.3, 1.2, lin); p2 = prog(t, 1.2, 1.2, lin); p3 = prog(t, 2.2, 1.0, lin)
        polyline(c, [(bx - 220, by_ + 180), (bx + 60, by_ + 180), (bx - 80, by_ - 60), (bx - 220, by_ + 180)], 'cream', 1, 5, p1)
        pa = skia.Path(); pa.addArc(skia.Rect(bx - 120, by_ - 320, bx + 220, by_ + 20), -90, 360 * p2); c.drawPath(pa, P('amber', 1, stroke=5))
        line(c, bx - 300, by_ - 400, bx + 320, by_ - 400, 'cream', 1, 5, p3)
        if p3 >= 1:
            line(c, bx + 10, by_ - 460, bx + 10, by_ - 340, 'amber', 1, 4, prog(t, 3.2, 0.5))
            circle(c, bx + 10, by_ - 400, 9, 'amber', 1)
        tag(c, 'THE ELEMENTS', bx + 50, 880, 40, 'amber', 'ink', prog(t, 0.6, 0.4))
    np_ = prog(t, 0.4, 0.6, ease_out)
    x = lerp(-800, 80, np_)
    rrect(c, x, 90, 900, 150, 18, 'amber', np_, shadow=True)
    text(c, 'EUCLID', x + 40, 170, 80, 'black', 400, INK, align='left', alpha=np_, shadow=False)
    text(c, 'WORK SURVIVES · MAN UNKNOWN', x + 42, 220, 34, 'sans', 800, INK, align='left', alpha=np_ * prog(t, tk, 0.4), shadow=False)
    tag(c, 'NO ANCIENT SOURCE PUTS HIM IN THE MOUSEION', W / 2, 1030, 38, 'cream', 'ink', prog(t, tn, 0.4))


def b32(c, t, dur, ctx):
    ts = cue(ctx, dur, 'and stories'); tw_ = cue(ctx, dur, 'But he did write'); tm = cue(ctx, dur, 'The Method')
    G = medmap(c, (23.0, 35.0), 8.6 * (1 + 0.03 * t / dur), 1, hl={'eg': EGYPT, 'it': (90, 130, 170)})
    sx, sy = G(*SYRACUSE); ax, ay = G(*ALEX)
    pin(c, sx, sy, t, 'SYRACUSE', 1, 0.2, side='left')
    tag(c, 'ARCHIMEDES', sx, sy - 60, 38, INK, 'amber', prog(t, 0.6, 0.4), name='black', weight=400, bga=0.95)
    pin(c, ax, ay, t, 'ALEXANDRIA', 1, 0.6, side='right')
    tag(c, 'ERATOSTHENES', ax, ay + 80, 34, 'amber', 'ink', prog(t, tw_, 0.4))
    tag(c, 'STUDIED IN EGYPT? HARD TO CONFIRM', W / 2, 140, 38, 'cream', 'ink', win(t, ts, tw_ + 0.3))
    pts = arc_pts((sx, sy), (ax, ay), 0.25)
    fp = prog(t, tw_, 1.6, ease_io)
    if fp > 0:
        route(c, pts, fp, 0.8, 'amber', 4)
        x, y = mover(pts, fp)
        if fp < 1:
            roll(c, x, y, 120, 16, 1, 0.3)
            circle(c, x, y, 14, (170, 40, 36), 1)
    up = prog(t, tw_ + 1.6, 0.8, ease_io)
    if up > 0:
        sheet(c, 1180, 380, 600, 420, 1, up, 5, seed=8, write=1, title_='TO ERATOSTHENES', size=30)
        seal(c, 1200, 800, 46, up)
        tag(c, 'THE METHOD', 1480, 900, 54, INK, 'amber', prog(t, tm, 0.4), name='black', weight=400, bga=0.95)


def b33(c, t, dur, ctx):
    tc = cue(ctx, dur, 'Most people'); tb = cue(ctx, dur, 'But the first blow'); tn = cue(ctx, dur, "And it wasn't")
    with cam(c, t, dur, (1.0, 1.06)):
        alex_map(c, 1, t, labels=0.0, net=prog(t, 0.2, 1.0), crackp=prog(t, tb, 1.2, ease_out), dim=0.4)
    text(c, 'THE BRAIN OF THE ANCIENT WORLD', W / 2, 140, 60, 'black', 400, 'cream', alpha=prog(t, 0.3, 0.5) * (1 - prog(t, tc - 0.6, 0.3)))
    tp = win(t, tc, tb + 0.2)
    if tp > 0:
        tag(c, "JULIUS CAESAR'S FIRE?", W / 2, 140, 56, 'cream', 'ink', tp, name='black', weight=400)
    tag(c, 'A CENTURY EARLIER', W / 2, 140, 56, 'amber', 'ink', win(t, tb + 0.2, tn), name='black', weight=400)
    s_, al = slam(t, tn + 0.1)
    if al > 0:
        c.save(); c.translate(W / 2, 980); c.scale(s_, s_)
        big(c, 'NOT *FIRE.*', 0, 0, 140, 'cream', al)
        c.restore()


# =====================================================================================
# CHAPTER 4: Exile and fire
# =====================================================================================
def b34(c, t, dur, ctx):
    tw_ = cue(ctx, dur, 'And the scholars')
    sp = prog(t, dur * 0.45, 0.6, ease_in)
    with cam(c, t, dur, (1.0, 1.05)):
        palace_bg(c)
        glow(c, 960, 640, 500, 'amber', 0.25)
        throne(c, 900, 900, 380)
        tug = math.sin(t * 3) * 18 * (1 - sp)
        fig(c, 1280 + tug, 905, 400, SIL, 1, kind='crown', arm=math.pi + 0.15, face=1)
        c.save()
        lx = 620 + tug - sp * 220
        c.translate(lx, 905); c.rotate(-sp * 32); c.translate(-lx, -905)
        fig(c, lx, 905, 400, SIL, 1 - sp * 0.4, kind='crown', arm=-0.15)
        c.restore()
        tag(c, 'PTOLEMY VIII', 1280, 980, 40, 'amber', 'ink', prog(t, dur * 0.35, 0.4), name='black', weight=400)
        rp = prog(t, tw_, 0.6)
        for k in range(5):
            fig(c, 140 + k * 70, 905, 200, (60, 36, 34), rp, kind='scholar')
        tag(c, 'THE SCHOLARS: WRONG SIDE', 280, 660, 32, 'red', 'ink', rp)
    stamp(c, '145 BC', W / 2, 200, t, 0.3, 110, 'red', -6)


def b35(c, t, dur, ctx):
    tf = cue(ctx, dur, 'He fled'); td = cue(ctx, dur, 'and died')
    G = medmap(c, (31.2, 33.2), 15.0 * (1 + 0.04 * t / dur), 1, hl={'eg': EGYPT, 'cy': (200, 150, 80)})
    ax, ay = G(*ALEX); px, py = G(*PAPHOS)
    pin(c, ax, ay, t, 'ALEXANDRIA', 1, 0.0, side='below')
    pin(c, px, py, t, 'CYPRUS', 1, tf, side='right')
    pts = arc_pts((ax, ay), (px, py), 0.12)
    bp = prog(t, tf, max(1.2, td - tf + 0.6), ease_io)
    route(c, pts, bp, 0.7, 'cream', 4)
    x, y = mover(pts, bp)
    ship(c, x, y + 6, 120, 1, t, sail=1)
    g = prog(t, td + 0.3, 1.0)
    cx_ = clamp(x, 330, W - 330)
    rrect(c, cx_ - 300, 120, 600, 150, 18, lerp_col((255, 182, 39), (120, 128, 128), g), prog(t, 0.3, 0.4), shadow=True)
    text(c, 'ARISTARCHUS', cx_, 200, 70, 'black', 400, INK, alpha=prog(t, 0.3, 0.4), shadow=False)
    text(c, 'head librarian · greatest Homer scholar', cx_, 248, 30, 'sans', 700, INK, alpha=prog(t, 0.3, 0.4), shadow=False)
    tag(c, 'BACKED THE LOSING SIDE', W / 2, 1000, 40, 'red', 'ink', win(t, 0.8, tf + 0.5))
    tag(c, 'DIED SOON AFTER', px + 40, py + 120, 40, 'cream', 'ink', g)


def b36(c, t, dur, ctx):
    tp = cue(ctx, dur, 'and foreign'); ts = cue(ctx, dur, 'scattering')
    G = medmap(c, (27.0, 35.6), 10.0 * (1 + 0.04 * t / dur), 1, hl={'eg': EGYPT})
    ax, ay = G(*ALEX)
    dests = [(RHODES, 'RHODES'), (ATHENS, 'ATHENS'), (PERGAMON, 'PERGAMUM')]
    bp = prog(t, tp, 2.4, ease_out)
    r = rng(12).random((46, 3))
    for k, (u, v, w_) in enumerate(r):
        if k < 30:
            d = dests[k % 3][0]
            tx_, ty_ = G(d[0] + (v - 0.5) * 1.2, d[1] + (w_ - 0.5) * 0.8)
        else:
            ang = -math.pi * (0.1 + 0.8 * u); L = 300 + 400 * v
            tx_, ty_ = ax + math.cos(ang) * L, ay + math.sin(ang) * L * 0.7
        p = clamp(bp * 1.3 - u * 0.3)
        if p <= 0:
            continue
        pts = arc_pts((ax, ay), (tx_, ty_), 0.15, 12)
        x, y = mover(pts, p)
        polyline(c, pts, 'amber', 0.25 * (1 - p * 0.5), 2, p)
        glow(c, x, y, 22, 'amber', 0.7)
        circle(c, x, y, 6, (255, 230, 170), 1)
    pin(c, ax, ay, t, 'ALEXANDRIA', 1, 0.0, side='below')
    for k, ((lo, la), nm) in enumerate(dests):
        x, y = G(lo, la)
        pin(c, x, y, t, nm, 1, ts + k * 0.3, side='left' if nm != 'RHODES' else 'right', size=40)
    text(c, 'PURGE', W / 2, 150, 110, 'black', 400, 'red', alpha=win(t, 0.2, tp + 0.4))
    text(c, 'SCHOLARS SCATTER', W / 2, 150, 90, 'black', 400, 'cream', alpha=prog(t, tp + 0.4, 0.4))


def b37(c, t, dur, ctx):
    tl_ = cue(ctx, dur, 'But the lesson'); tp = cue(ctx, dur, 'It was the people')
    with cam(c, t, dur, (1.0, 1.05)):
        c.drawRect(skia.Rect(-300, -300, W + 300, H + 300), P((18, 44, 44)))
        shelf(c, 220, 150, 10, 5, 70, 1, 1, seed=31)
        shelf(c, 1000, 150, 10, 5, 70, 1, 1, seed=32)
        c.drawRect(skia.Rect(-300, 560, W + 300, H + 300), P((36, 60, 56)))
        for k in range(6):
            x = 260 + k * 280
            gone = prog(t, tl_ + 0.3 + k * (max(2.0, dur - tl_ - 1.0) / 6), 0.5)
            rrect(c, x - 90, 800, 180, 18, 4, WOOD, 1)
            c.drawRect(skia.Rect(x - 80, 818, x - 68, 900), P(WOODD)); c.drawRect(skia.Rect(x + 68, 818, x + 80, 900), P(WOODD))
            sheet(c, x - 50, 760, 100, 40, 1, 1, 1, seed=k, write=1, size=10, rolls=False)
            chx = x + gone * 60
            c.save(); c.translate(chx, 900); c.rotate(gone * 12)
            rrect(c, -40, -70, 80, 12, 4, WOODD, 1); c.drawRect(skia.Rect(-36, -70, -28, 0), P(WOODD)); c.drawRect(skia.Rect(28, -70, 36, 0), P(WOODD))
            c.drawRect(skia.Rect(28, -150, 36, -70), P(WOODD))
            c.restore()
            if gone < 1:
                fig(c, x, 905 - gone * 30, 280, SIL, 1 - gone, kind='scholar' if k % 2 else 'hood', seat=True, arm=0.3)
    tag(c, 'CAVEAT: ANCIENT WRITERS HATED THIS KING', W / 2, 110, 40, 'cream', 'ink', win(t, 0.2, tl_))
    big(c, 'THE POWER WAS *THE PEOPLE*', W / 2, 1020, 80, 'cream', prog(t, tp, 0.4))


def b38(c, t, dur, ctx):
    tr = cue(ctx, dur, 'and he reached'); tg = cue(ctx, dur, 'a Roman general')
    with cam(c, t, dur, (1.0, 1.08), ((0, 0), (-40, 0))):
        harbor_dawn(c, t, night=1.0, beam=0.8)
        for k in range(4):
            ship(c, 1000 + k * 260, 820 + (k % 2) * 20, 260, 1, t + k, sail=0, col=(30, 40, 46), sail_col=(60, 70, 76), stripe=(60, 70, 76))
    tp = prog(t, tr - 0.2, 0.7, ease_out)
    if tp > 0:
        hx, hy = 1700, lerp(1300, 700, tp)
        c.drawLine(hx + 200, hy + 500, hx, hy, P((50, 40, 34), 1, stroke=90))
        c.drawLine(hx, hy, hx - 40, hy - 220, P(WOODD, 1, stroke=24))
        circle(c, hx, hy, 46, (40, 30, 26), 1)
        flame(c, hx - 46, hy - 210, 90, t, 1)
        glow(c, hx - 46, hy - 280, 500, FIRE, 0.4 * tp)
    text(c, 'A CENTURY LATER', W / 2, 160, 60, 'black', 400, 'cream', alpha=win(t, 0.3, tr))
    tag(c, 'A ROMAN GENERAL · TRAPPED', 560, 1000, 40, 'amber', 'ink', prog(t, tg, 0.4))


def b39(c, t, dur, ctx):
    tc = cue(ctx, dur, 'and gotten tangled')
    ma = 1 - prog(t, tc + 0.6, 0.5)
    if ma > 0:
        G = medmap(c, (22.0, 36.5), 7.6 * (1 + 0.05 * t / dur), ma, hl={'eg': EGYPT, 'it': (176, 52, 44)})
        rx, ry = G(*ROME); ax, ay = G(*ALEX)
        pin(c, rx, ry, t, 'ROME', ma, 0.0, side='left')
        pin(c, ax, ay, t, 'ALEXANDRIA', ma, 0.6, side='right')
        pts = arc_pts((rx, ry), (ax, ay), 0.18)
        fp = prog(t, 0.4, max(1.4, tc - 0.6), ease_io)
        polyline(c, pts, ROMANRED, ma, 10, fp)
        if fp > 0.05:
            tip = mover(pts, fp)
            arrow(c, *mover(pts, max(0, fp - 0.02)), *tip, ROMANRED, ma, 10, 1, 34)
            tag(c, 'CAESAR, 48 BC', tip[0] + 40, tip[1] - 30, 46, INK, 'amber', ma * clamp(fp * 3), align='left', name='black', weight=400, bga=0.95)
        tag(c, 'chasing his rival POMPEY', W / 2, 1010, 40, 'cream', 'ink', ma * prog(t, cue(ctx, dur, 'chased'), 0.4))
    if t > tc:
        a = prog(t, tc + 0.4, 0.5)
        with cam(c, t - tc, dur - tc, (1.0, 1.05)):
            palace_bg(c, a)
            glow(c, 960, 600, 600, 'amber', 0.25 * a)
            fig(c, 620, 920, 460, (60, 30, 60), a, kind='queen', face=1, arm=-0.1)
            fig(c, 1300, 920, 440, SIL, a, kind='crown', face=-1, arm=-0.1)
            tag(c, 'CLEOPATRA', 620, 1000, 46, 'amber', 'ink', a, name='black', weight=400)
            tag(c, 'HER BROTHER', 1300, 1000, 46, 'cream', 'ink', a, name='black', weight=400)
            for k in range(3):
                ph = (t * 2 + k * 0.33) % 1
                c.drawLine(840 + ph * 60, 500 - k * 30, 1080 - ph * 60, 500 - k * 30, P('red', a * (1 - ph), stroke=5))
            text(c, 'CIVIL WAR', W / 2, 200, 90, 'black', 400, 'red', alpha=a)


def topship(c, x, y, s=1.0, ang=0, a=1.0, col=(150, 110, 70), fire=0.0, t=0):
    c.save(); c.translate(x, y); c.rotate(ang); c.scale(s, s)
    pa = skia.Path(); pa.moveTo(-60, 0); pa.quadTo(-40, -18, 40, -14); pa.lineTo(70, 0); pa.lineTo(40, 14); pa.quadTo(-40, 18, -60, 0); pa.close()
    c.drawPath(pa, P(col, a))
    for k in range(5):
        c.drawLine(-36 + k * 16, -14, -40 + k * 16, -30, P(shade(col, 0.7), a, stroke=3))
        c.drawLine(-36 + k * 16, 14, -40 + k * 16, 30, P(shade(col, 0.7), a, stroke=3))
    c.restore()
    if fire > 0:
        glow(c, x, y, 90 * s, FIRE, 0.6 * a * fire)
        flame(c, x, y + 10, 40 * s * fire, t + x, a)


def b40(c, t, dur, ctx):
    tf = cue(ctx, dur, 'To stop'); ts = cue(ctx, dur, 'set fire')
    with cam(c, t, dur, (1.0, 1.03)):
        c.drawRect(skia.Rect(-300, -300, W + 300, H + 300), P((10, 44, 58)))
        for k in range(10):
            yy = 60 + k * 80
            c.drawPath(path([(x, yy + math.sin(x * 0.01 + t + k) * 6) for x in range(-200, W + 240, 40)], close=False), P('white', 0.05, stroke=2))
        poly(c, [(-300, 860), (500, 820), (900, 840), (1400, 800), (2300, 840), (2300, 1400), (-300, 1400)], (190, 168, 128))
        rrect(c, 780, 860, 360, 160, 12, (140, 120, 90), 1)
        for k in range(4):
            rrect(c, 800 + k * 84, 880, 64, 60, 4, (170, 150, 112), 1)
        tag(c, 'CAESAR · BESIEGED', 960, 1045, 36, 'cream', 'ink', prog(t, 0.3, 0.4))
        for k in range(26):
            ang = math.pi * (0.05 + 0.9 * k / 25)
            x = 960 - math.cos(ang) * 420
            if abs(x - 960) > 220:
                circle(c, x, 920 + (k % 3) * 30, 12, 'red', prog(t, 0.2 + k * 0.03, 0.3))
        tag(c, 'OUTNUMBERED', 300, 1000, 34, 'red', 'ink', prog(t, 1.0, 0.4))
        r = rng(41).random((14, 3))
        for k, (u, v, w_) in enumerate(r):
            sx, sy = 160 + u * 1600, 160 + v * 520
            fire_t = ts + 0.3 + k * 0.22
            ap = prog(t, fire_t - 0.6, 0.6, lin)
            if 0 < ap < 1:
                pts = arc_pts((960, 860), (sx, sy), 0.25, 16)
                x, y = mover(pts, ap)
                polyline(c, pts, FIRE, 0.5, 3, ap)
                glow(c, x, y, 30, FIRE, 0.8)
            topship(c, sx, sy, 1.1, (w_ - 0.5) * 0.8, 1, fire=prog(t, fire_t, 0.6), t=t)
        tag(c, 'EGYPTIAN FLEET', 960, 120, 40, 'cream', 'ink', win(t, tf - 0.3, ts + 1.0))
    big(c, 'THE HARBOR BURNS', W / 2, 140, 80, 'amber', prog(t, ts + 1.5, 0.4))


def waterfront(c, t, a=1.0, burn=0.0, seed=5, y=760, x0=-200, x1=2200):
    """Row of harbor buildings; burn 0..1 sets fire left to right."""
    r = rng(seed); x = x0; k = 0
    while x < x1:
        w = 140 + r.random() * 120; h = 140 + r.random() * 160
        f = (x - x0) / (x1 - x0)
        on = clamp((burn * 1.25 - f) * 5)
        col = lerp_col((40, 70, 76), (60, 30, 24), on)
        c.drawRect(skia.Rect(x, y - h, x + w - 10, y), P(col, a))
        for j in range(2):
            c.drawRect(skia.Rect(x + 20 + j * (w - 70) / 2, y - h + 30, x + 50 + j * (w - 70) / 2, y - h + 70), P(lerp_col((255, 190, 80), FIRE, on), a * (0.5 + 0.5 * on)))
        if on > 0:
            flames(c, x + 10, x + w - 20, y - h + 6, t + k, a * on, 50, n=2, seed=k)
            smoke(c, x + w / 2, y - h - 60, t + k, a * on, 5, 60, k)
        x += w; k += 1


def b41(c, t, dur, ctx):
    tsplit = cue(ctx, dur, 'And this is where')
    with cam(c, t, dur, (1.0, 1.05)):
        sky(c, (8, 18, 28), (90, 40, 30), 760)
        waterfront(c, t, 1, prog(t, 0.2, max(1.5, tsplit - 0.2), lin))
        sea(c, 760, t, 1, (10, 40, 52), (4, 16, 22), sparkle=(800, FIRE))
        for k in range(3):
            topship(c, 300 + k * 500, 900, 1.6, 0, 1, (60, 40, 30), 1, t)
    sp = prog(t, tsplit, 0.6, ease_io)
    if sp > 0:
        c.drawRect(skia.Rect(0, 0, W / 2 * sp, H), P((40, 20, 60), 0.35 * sp))
        c.drawRect(skia.Rect(W - W / 2 * sp, 0, W, H), P((20, 60, 70), 0.35 * sp))
        line(c, W / 2, 0, W / 2, H * sp, 'cream', 1, 6)
        tag(c, 'VERSION A', 480, 200, 70, INK, 'amber', sp, name='black', weight=400, bga=0.95)
        tag(c, 'VERSION B', 1440, 200, 70, INK, 'cream', sp, name='black', weight=400, bga=0.95)
    text(c, 'THE FLAMES SPREAD', W / 2, 150, 70, 'black', 400, 'cream', alpha=win(t, 0.3, tsplit))


def b42(c, t, dur, ctx):
    tc = cue(ctx, dur, 'Case closed')
    with cam(c, t, dur, (1.0, 1.05)):
        sky(c, (30, 10, 10), (150, 50, 20), 900)
        glow(c, 1150, 600, 800, FIRE, 0.35)
        facade(c, 1150, 900, 780, 1, MARBLE, 8, 1, prog(t, 0.2, 1.5), t)
        smoke(c, 1150, 400, t, 1, 12, 160, 4, (40, 30, 30), 60)
        c.drawRect(skia.Rect(-300, 900, W + 300, H + 300), P((20, 14, 14)))
        fig(c, 380, 960, 480, SIL, 1, kind='scholar', arm=-0.35)
        tag(c, 'PLUTARCH', 380, 1040, 46, 'cream', 'ink', 1, name='black', weight=400)
    ash(c, t, 0.8, 50, seed=11)
    tag(c, 'VERSION A', 200, 80, 40, INK, 'amber', 1, name='black', weight=400, bga=0.95)
    tag(c, 'WRITING WELL OVER A CENTURY LATER', 1100, 90, 36, 'cream', 'ink', prog(t, 0.3, 0.4))
    big(c, '"THE GREAT LIBRARY BURNED"', 1150, 230, 60, 'cream', prog(t, 0.8, 0.4) * (1 - prog(t, tc - 0.3, 0.3)))
    stamp(c, 'CASE CLOSED', 1150, 230, t, tc, 80, 'red', -6)
    qp = prog(t, tc + 0.4, 0.4, back)
    if qp > 0:
        c.save(); c.translate(1640, 190); c.rotate(math.sin(t * 5) * 14)
        qmark(c, 0, 0, 220 * qp, 'amber', 1)
        c.restore()


def warehouse(c, x, y, w=420, h=260, a=1.0, burn=1.0, t=0, kind='scroll', k=0):
    c.drawRect(skia.Rect(x, y - h, x + w, y), P((60, 36, 28), a))
    poly(c, [(x - 20, y - h), (x + w / 2, y - h - 70), (x + w + 20, y - h)], (80, 44, 30), a)
    c.drawRect(skia.Rect(x + 40, y - h + 60, x + w - 40, y), P((20, 10, 8), a))
    glow(c, x + w / 2, y - h / 2, w * 0.7, FIRE, 0.5 * a * burn)
    for j in range(3):
        if kind == 'scroll':
            crate(c, x + 60 + j * (w - 120) / 3, y - 100, 90 * w / 420, 90 * w / 420, a)
            for q in range(3):
                circle(c, x + 80 + j * (w - 120) / 3 + q * 24 * w / 420, y - 112, 10 * w / 420, PAPY, a)
        else:
            pa = skia.Path(); xx = x + 100 + j * 110
            pa.moveTo(xx - 40, y); pa.quadTo(xx - 52, y - 90, xx - 12, y - 110); pa.lineTo(xx + 12, y - 110); pa.quadTo(xx + 52, y - 90, xx + 40, y); pa.close()
            c.drawPath(pa, P((196, 170, 120), a))
            c.drawLine(xx - 14, y - 106, xx + 14, y - 106, P(WOODD, a, stroke=5))
    if burn > 0:
        flames(c, x, x + w, y - h + 4, t + k, a * burn, 70 * w / 420, seed=k + 3)
        smoke(c, x + w / 2, y - h - 90, t + k, a * burn, 7, 90, k)


def b43(c, t, dur, ctx):
    tn = cue(ctx, dur, 'And the historian')
    with cam(c, t, dur, (1.0, 1.05)):
        sky(c, (8, 18, 28), (70, 30, 24), 760)
        warehouse(c, 140, 760, 420, 250, 1, 1, t, 'grain', 0)
        warehouse(c, 680, 760, 420, 270, 1, 1, t, 'scroll', 1)
        warehouse(c, 1220, 760, 420, 250, 1, 1, t, 'scroll', 2)
        sea(c, 760, t, 1, (10, 40, 52), (4, 16, 22), sparkle=(900, FIRE))
    tag(c, 'VERSION B', 1720, 80, 40, INK, 'cream', 1, name='black', weight=400, bga=0.95)
    cp = prog(t, 0.6, 1.8, ease_out)
    rrect(c, 120, 100, 760, 200, 24, 'ink', 0.85 * prog(t, 0.3, 0.4), shadow=True)
    text(c, fmtnum(40000 * cp), 500, 220, 110, 'black', 400, 'amber', alpha=prog(t, 0.3, 0.4))
    text(c, 'BOOKS BURNED · SENECA (WRITING EARLIER)', 500, 275, 28, 'sans', 800, 'cream', alpha=prog(t, 0.3, 0.4))
    tp = prog(t, tn, 0.5)
    rrect(c, 960, 100, 760, 200, 24, 'ink', 0.85 * tp, shadow=True)
    text(c, 'CASSIUS DIO', 1340, 180, 56, 'black', 400, 'cream', alpha=tp)
    text(c, 'storehouses of grain and books, by the docks', 1340, 240, 30, 'sans', 700, 'amber', alpha=tp, maxw=700)


def b44(c, t, dur, ctx):
    z = kf(t, [(0, 1.7), (dur * 0.6, 1.0)], ease_io)
    with look(c, z, kf(t, [(0, 520), (dur * 0.6, 960)], ease_io), kf(t, [(0, 760), (dur * 0.6, 560)], ease_io)):
        sky(c, (8, 18, 28), (40, 40, 50), 820)
        stars(c, t, 0.5, 60, 500)
        poly(c, [(900, 820), (1200, 640), (1900, 600), (2400, 620), (2400, 820)], (24, 46, 48))
        facade(c, 1600, 640, 520, 1, MARBLE, 7, 0.8, 0, t)
        smoke(c, 1600, 300, t, 0.35, 4, 60, 9)
        for k in range(3):
            warehouse(c, 60 + k * 300, 820, 260, 160, 1, 0.25, t, 'scroll', k)
            smoke(c, 190 + k * 300, 560, t + k, 1, 6, 70, k + 20)
        sea(c, 820, t, 1, (10, 40, 52), (4, 16, 22))
        skyline(c, 960, 1300, 820, 1, (20, 40, 44), seed=8, hmin=40, hmax=110)
    la = prog(t, dur * 0.6, 0.5)
    tag(c, 'BOOKS STORED BY THE HARBOR', 420, 820, 38, 'amber', 'ink', la)
    tag(c, 'THE LIBRARY ITSELF?', 1500, 120, 40, 'cream', 'ink', la)
    text(c, 'smoke, not ruin', 1500, 180, 36, 'serif', 400, 'cream', alpha=prog(t, dur * 0.7, 0.5))


def b45(c, t, dur, ctx):
    th = cue(ctx, dur, 'with scholars dining')
    ph = prog(t, th - 0.4, 0.5)
    if ph < 1:
        with cam(c, t, dur, (1.0, 1.05)):
            sky(c, (110, 180, 210), (236, 214, 170), 900, 1 - ph)
            sun(c, 1600, 200, 60, 1 - ph)
            c.drawRect(skia.Rect(-300, 900, W + 300, H + 300), P((206, 180, 130), 1 - ph))
            facade(c, 1150, 900, 760, 1 - ph, MARBLE, 7, 0.6, 0, t)
            wp = prog(t, 0.3, max(1.5, th - 0.6), lin)
            fig(c, lerp(120, 900, wp), 905, 300, SIL, 1 - ph, kind='hood', staff='stick', walk=t)
            tag(c, 'STRABO', lerp(120, 900, wp), 970, 40, 'cream', 'ink', (1 - ph) * prog(t, 0.4, 0.4), name='black', weight=400)
            tag(c, 'A GENERATION LATER', 1150, 160, 44, INK, 'amber', (1 - ph) * prog(t, 0.6, 0.4), name='black', weight=400, bga=0.95)
    if ph > 0:
        with cam(c, t - th, dur - th, (1.0, 1.05)):
            hall(c, ph)
            scholars_at_table(c, t, ph)
            fig(c, 1780, 905, 300, SIL, ph, kind='hood', staff='stick', face=-1)
            fig(c, 960, 640, 230, (70, 50, 90), ph, kind='diadem', arm=-0.6)
            tag(c, 'A PRIEST IN CHARGE', 960, 330, 36, 'amber', 'ink', ph * prog(t, cue(ctx, dur, 'and a priest'), 0.4))
        big(c, 'STILL WORKING', W / 2, 180, 90, 'cream', ph)


def b46(c, t, dur, ctx):
    tg = cue(ctx, dur, 'Gone?'); tsh = cue(ctx, dur, 'Shrunken?'); tn = cue(ctx, dur, 'Not worth'); tk = cue(ctx, dur, "We don't")
    ink2 = (40, 50, 90)
    with cam(c, t, dur, (1.0, 1.05)):
        rrect(c, 330, 120, 1260, 860, 8, (244, 234, 210), 1, shadow=True)
        for k in range(18):
            c.drawLine(350, 170 + k * 46, 1570, 170 + k * 46, P((170, 190, 210), 0.5, stroke=2))
        text(c, "STRABO'S NOTES: THE MOUSEION", 960, 220, 44, 'hand', 700, ink2, alpha=1, shadow=False)
        p1 = prog(t, 0.2, 1.0)
        for k in range(3):
            x = 480 + k * 90
            line(c, x, 480, x, lerp(480, 380, p1), (40, 90, 50), 1, 6)
            circle(c, x, 360, 46 * p1, (60, 130, 70), 1, stroke=4)
        text(c, 'gardens', 570, 560, 40, 'hand', 700, ink2, alpha=p1, shadow=False)
        p2 = prog(t, 0.9, 1.0)
        for k in range(4):
            line(c, 820 + k * 60, 480, 820 + k * 60, lerp(480, 340, p2), ink2, 1, 6)
        line(c, 800, 330, lerp(800, 1020, p2), 330, ink2, 1, 6)
        text(c, 'covered walk, halls', 910, 560, 40, 'hand', 700, ink2, alpha=p2, shadow=False)
        p3 = prog(t, 1.6, 0.8)
        for k in range(4):
            fig(c, 1220 + k * 70, 480, 120, ink2, p3, kind='scholar', seat=True)
        text(c, 'shared dining hall', 1330, 560, 40, 'hand', 700, ink2, alpha=p3, shadow=False)
        bp = prog(t, 0.4, 0.6)
        pt = P('red', bp, stroke=5); pt.setPathEffect(skia.DashPathEffect.Make([20, 14], 0))
        c.drawRect(skia.Rect(700, 640, 1220, 920), pt)
        text(c, 'LIBRARY', 960, 700, 44, 'black', 400, 'red', alpha=bp, shadow=False)
        if (t * 1.6) % 1 < 0.6:
            qmark(c, 960, 800, 150, 'red', bp)
    for k, (tt, s) in enumerate(((tg, 'GONE?'), (tsh, 'SHRUNKEN?'), (tn, 'NOT WORTH MENTIONING?'))):
        tag(c, s, [250, 1670, 960][k], [700, 700, 1045][k], 46, 'cream', 'ink', prog(t, tt, 0.3), name='black', weight=400, bga=0.9)
    text(c, 'He never describes the library', W / 2, 90, 44, 'serif', 400, INK, alpha=prog(t, 0.2, 0.5) * (1 - prog(t, tk, 0.3)), shadow=False)
    text(c, "We don't know.", W / 2, 90, 50, 'serif', 400, (160, 40, 30), alpha=prog(t, tk, 0.3), shadow=False)


def b47(c, t, dur, ctx):
    tl_ = cue(ctx, dur, 'Later writers'); tsm = cue(ctx, dur, 'Same fire')
    base = 900
    with cam(c, t, dur, (1.0, 1.03)):
        line(c, 200, base, 1720, base, 'muted', 1, 4)
        p1 = prog(t, 0.4, 0.8, ease_out)
        bar(c, 560, base, 300, 40000 / 600 * p1, 'amber', prog(t, 0.3, 0.3), 'SENECA', fmtnum(40000 * p1), 40)
        p2 = prog(t, tl_ + 0.6, 1.6, ease_in)
        if p2 <= 0:
            pt = P('cream', 0.4, stroke=4); pt.setPathEffect(skia.DashPathEffect.Make([14, 10], 0))
            c.drawRect(skia.Rect(1210, base - 300, 1510, base), pt)
            text(c, 'LATER WRITERS?', 1360, base - 330, 34, 'sans', 800, 'muted', alpha=prog(t, 0.8, 0.4))
            qmark(c, 1360, base - 150, 160, 'muted', prog(t, 0.8, 0.4))
        h2 = 700000 / 600 * p2
        if p2 > 0:
            rrect(c, 1360 - 150, base - h2, 300, h2, 8, 'red', 1)
            text(c, 'GELLIUS / AMMIANUS', 1360, base + 48, 34, 'sans', 800, 'cream')
            v = fmtnum(700000 * p2)
            tag(c, v, 1360, base - h2 - 30 if h2 < 640 else 330, 64, 'cream', 'ink', 1, name='black', weight=400)
    big(c, 'SAME FIRE, *17x BIGGER*', W / 2, 160, 90, 'cream', prog(t, tsm, 0.4))


def b48(c, t, dur, ctx):
    tn = cue(ctx, dur, 'The next suspect')
    ta = 1 - prog(t, tn - 0.3, 0.5)
    if ta > 0:
        with cam(c, t, dur, (1.0, 1.05)):
            c.drawRect(skia.Rect(-300, -300, W + 300, H + 300), P((8, 18, 24), ta))
            out = prog(t, 0.8, 0.6)
            hx, hy = 960, 700
            c.drawLine(hx, hy + 300, hx, hy, P(WOODD, ta, stroke=30))
            if out < 1:
                flame(c, hx, hy, 120 * (1 - out), t, ta)
                glow(c, hx, hy - 100, 500 * (1 - out), FIRE, 0.4 * ta)
            smoke(c, hx, hy - 80, t, ta * out, 8, 70, 3, (120, 120, 120))
            big(c, 'SCORCHED. *NOT KILLED.*', W / 2, 230, 90, 'cream', ta * prog(t, 0.4, 0.4))
    if t > tn - 0.3:
        a = prog(t, tn - 0.3, 0.5)
        with cam(c, t - tn, dur - tn, (1.0, 1.06)):
            alex_map(c, a, t, royal=prog(t, tn + 1.0, 0.5), labels=0.6)
            for k in range(18):
                u = clamp((t - tn - 0.2) / 3.0)
                sx = lerp(2000 + (k % 6) * 44, 1500 + (k % 6) * 44, u) + math.sin(t * 8 + k) * 2; sy = 760 + (k // 6) * 50
                rrect(c, sx - 10, sy - 12, 20, 24, 4, ROMANRED, a)
                circle(c, sx, sy - 20, 8, ROMANRED, a)
            circle(c, 1250, 590, 260, 'red', a * prog(t, tn + 1.0, 0.5), stroke=8)
            tag(c, 'ROYAL QUARTER · LIBRARY HERE', 1250, 300, 38, 'red', 'ink', a * prog(t, tn + 1.2, 0.4))


# =====================================================================================
# CHAPTER 5: Death by a thousand cuts
# =====================================================================================
def b49(c, t, dur, ctx):
    tz = cue(ctx, dur, 'Egypt was caught'); tq = cue(ctx, dur, 'Queen Zenobia')
    G = medmap(c, (34.5, 31.0), 7.5 * (1 + 0.04 * t / dur), 1,
               hl={'eg': lerp_col(EGYPT, (150, 80, 160), prog(t, tq + 1.0, 1.5)), 'sy': (150, 80, 160)})
    px, py = G(*PALMYRA); ax, ay = G(*ALEX)
    pin(c, px, py, t, 'PALMYRA', 1, tq - 0.4, side='right')
    pin(c, ax, ay, t, 'ALEXANDRIA', 1, 0.4, side='left')
    mp = prog(t, tq, 0.6, back)
    if mp > 0:
        mx, my = px + 280, py + 60
        circle(c, mx, my, 110 * mp, (40, 30, 50), 1)
        circle(c, mx, my, 110 * mp, (200, 140, 220), 1, stroke=6)
        c.save(); c.clipRect(skia.Rect(mx - 108, my - 108, mx + 108, my + 108))
        fig(c, mx, my + 110 * mp, 190 * mp, SIL, 1, kind='queen', accent=(220, 170, 240))
        c.restore()
        tag(c, 'ZENOBIA', mx, my + 160, 40, (220, 170, 240), 'ink', clamp(mp), name='black', weight=400)
    sp = prog(t, tq + 1.0, 1.5, ease_io)
    if sp > 0:
        route(c, arc_pts((px, py), (ax + 60, ay + 40), 0.2), sp, 1, (220, 170, 240), 8, None)
    rrect(c, 160, 880, 1600, 150, 20, 'ink', 0.85)
    X = lambda y: lerp(260, 1660, (y + 100) / 450)
    line(c, 260, 960, 1660, 960, 'muted', 1, 4)
    for yy in (-48, 100, 272):
        c.drawLine(X(yy), 948, X(yy), 972, P('muted', 1, stroke=3))
    zp = prog(t, 0.2, 1.6, ease_io)
    cy_ = lerp(-48, 272, zp)
    text(c, '48 BC', X(-48), 1012, 28, 'sans', 700, 'muted')
    circle(c, X(cy_), 960, 14, 'amber', 1)
    text(c, 'AD 272' if zp > 0.97 else yrs(int(cy_) if int(cy_) != 0 else 1), X(cy_), 930, 40, 'black', 400, 'amber')
    tag(c, '~3 CENTURIES LATER', W / 2, 140, 44, 'cream', 'ink', prog(t, 1.6, 0.4) * (1 - prog(t, tz + 2, 0.4)), name='black', weight=400)


def legion(c, x, y, a=1.0, n=12, t=0, s=1.0):
    for k in range(n):
        xx = x + (k % 4) * 30 * s; yy = y + (k // 4) * 30 * s
        rrect(c, xx - 9 * s, yy - 10 * s, 18 * s, 22 * s, 4, ROMANRED, a)
        circle(c, xx, yy - 16 * s, 7 * s, (220, 200, 170), a)
    c.drawLine(x - 20 * s, y + 70 * s, x - 20 * s, y - 60 * s, P(WOODD, a, stroke=4))
    rrect(c, x - 18 * s, y - 60 * s, 40 * s, 30 * s, 3, 'amber', a)


def b50(c, t, dur, ctx):
    ta = cue(ctx, dur, 'According to'); tr = cue(ctx, dur, 'That was the royal')
    ma = 1 - prog(t, ta - 0.2, 0.5)
    if ma > 0:
        G = medmap(c, (33.0, 33.0), 8.5, ma, hl={'eg': (150, 80, 160), 'sy': (150, 80, 160), 'tr': (176, 52, 44)})
        mp = prog(t, 0.3, max(1.0, ta - 0.6), ease_io)
        pts = [G(33.0, 39.5), G(36.5, 36.6), G(35.5, 33.0), G(33.6, 31.1), G(30.2, 31.0)]
        polyline(c, pts, ROMANRED, ma, 12, mp)
        x, y = mover(pts, mp)
        legion(c, x - 40, y - 40, ma, 12, t, 1.0)
        tag(c, 'AURELIAN', x, y - 120, 50, 'cream', ROMANRED, ma, name='black', weight=400, bga=0.95)
        tag(c, 'ROME TAKES EGYPT BACK', W / 2, 1010, 40, 'cream', 'ink', ma * prog(t, 0.6, 0.4))
    if t > ta - 0.4:
        a = prog(t, ta - 0.4, 0.5)
        z = kf(t, [(ta, 1.0), (tr, 1.35)], ease_io)
        with look(c, z, kf(t, [(ta, 960), (tr, 1240)], ease_io), kf(t, [(ta, 560), (tr, 600)], ease_io)):
            alex_map(c, a, t, royal=prog(t, ta + 0.5, 0.6), rubble=prog(t, tr + 0.4, 2.0), labels=0.5)
        tag(c, 'THE BRUCHEION', W / 2, 140, 54, INK, 'amber', a * prog(t, ta + 0.6, 0.4), name='black', weight=400, bga=0.95)
        tag(c, 'ROYAL QUARTER: MOUSEION + LIBRARY', W / 2, 1000, 40, 'cream', 'ink', prog(t, tr, 0.4))


def b51(c, t, dur, ctx):
    tv = cue(ctx, dur, 'After the mid'); tl_ = cue(ctx, dur, 'The last known')
    with cam(c, t, dur, (1.0, 1.04)):
        up = prog(t, 0.2, 1.4, ease_io)
        sheet(c, 120, 300, 1680, 420, 1, up, 0, seed=3, write=0)
        x0, x1 = 220, 1700
        X = lambda yr: lerp(x0, x1, (yr + 300) / 800)
        line(c, x0, 600, lerp(x0, x1, up), 600, INK, 1, 4)
        for yr in (-300, -100, 100, 300, 500):
            if X(yr) < lerp(x0, x1, up):
                text(c, yrs(yr), X(yr), 660, 28, 'sans', 700, INK, alpha=1, shadow=False)
        r = rng(51)
        ys = sorted(set([int(-280 + r.random() * 340) for _ in range(30)] + [int(60 + r.random() * 200) for _ in range(9)] + [205, 230, 262]))
        sp = prog(t, 0.6, max(2.0, tv), lin)
        for yr in ys:
            x = X(yr)
            if x > lerp(x0, x1, sp):
                continue
            glow(c, x, 520, 26, 'amber', 0.7)
            circle(c, x, 520, 9, (200, 110, 10), 1)
        mk = prog(t, tl_ - 0.3, 0.5)
        line(c, X(265), 380, X(265), 640, 'red', mk, 5)
        tag(c, '260s: LAST KNOWN MOUSEION MEMBERS', X(265), 360, 32, 'red', 'ink', mk)
        sl = prog(t, tv + 0.5, 0.6)
        pt = P('red', sl * 0.6, stroke=4); pt.setPathEffect(skia.DashPathEffect.Make([16, 12], 0))
        c.drawRect(skia.Rect(X(275), 440, X(495), 560), pt)
        text(c, 'SILENCE', X(385), 515, 54, 'black', 400, (160, 40, 30), alpha=sl, shadow=False)
        text(c, 'MENTIONS OF THE LIBRARY', 600, 390, 32, 'sans', 800, INK, alpha=prog(t, 0.8, 0.4), shadow=False)
    tag(c, "AMMIANUS DOESN'T SAY THE LIBRARY BURNED", W / 2, 180, 40, 'cream', 'ink', win(t, 0.2, tv + 0.3))
    big(c, 'THEN IT *VANISHES*', W / 2, 180, 80, 'cream', prog(t, tv + 0.4, 0.4))


def b52(c, t, dur, ctx):
    tn = cue(ctx, dur, 'Not a famous'); ts = cue(ctx, dur, 'then silence')
    with cam(c, t, dur, (1.0, 1.06), ((0, 0), (0, -20))):
        sky(c, (16, 20, 24), (70, 70, 70), 760)
        c.drawRect(skia.Rect(-300, 760, W + 300, H + 300), P((90, 86, 80)))
        for k in range(12):
            c.drawLine(-300, 790 + k * k * 4, W + 300, 790 + k * k * 4, P((70, 66, 60), 1, stroke=2))
        r = rng(52).random((26, 4))
        for k, (u, v, w_, q) in enumerate(r):
            p = prog(t, q * 1.2, 0.8, ease_in)
            x = 200 + u * 1520; y = lerp(-100, 760 + v * 200, p)
            rrect(c, x, y - 30 - w_ * 30, 60 + w_ * 80, 30 + w_ * 30, 4, (140, 132, 120), 1)
        for x in (520, 760, 1180, 1420):
            c.drawRect(skia.Rect(x - 40, 560 + (x % 7) * 20, x + 40, 790), P((170, 160, 140)))
            poly(c, [(x - 40, 560 + (x % 7) * 20), (x + 40, 540 + (x % 5) * 20), (x + 40, 560 + (x % 7) * 20)], (170, 160, 140))
        dust = 1 - prog(t, 1.0, max(2.0, dur - 2), lin)
        for k in range(14):
            circle(c, 200 + k * 120, 700 + math.sin(t + k) * 30, 160, (150, 140, 130), 0.25 * dust)
    text(c, 'NOT A BLAZE.', W / 2, 260, 100, 'black', 400, 'cream', alpha=prog(t, tn + 0.3, 0.8))
    text(c, '*SILENCE.*', W / 2, 400, 120, 'black', 400, 'cream', alpha=prog(t, ts, 1.2))
    tag(c, 'THE LIKELIEST END OF THE MAIN LIBRARY', W / 2, 1000, 38, 'cream', 'ink', prog(t, 0.4, 0.5))


def b53(c, t, dur, ctx):
    tt = cue(ctx, dur, 'A twelfth')
    with cam(c, t, dur, (1.0, 1.04)):
        z = kf(t, [(0, 1.0), (1.6, 1.8)], ease_io)
        with look(c, z, kf(t, [(0, 960), (1.6, 520)], ease_io), kf(t, [(0, 560), (1.6, 780)], ease_io)):
            alex_map(c, 1, t, sera=prog(t, 1.0, 0.5), labels=0.0)
        ip = prog(t, 1.6, 0.6, back)
        if ip > 0:
            c.save(); c.translate(1200, 580); c.scale(ip, ip)
            rrect(c, -560, -380, 1120, 800, 26, (18, 44, 46), 0.95, shadow=True)
            temple(c, 0, 380, 760, 1, MARBLE, 6, t)
            shelf(c, -240, 60, 7, 3, 66, 1, prog(t, 2.0, 1.6), seed=53)
            c.restore()
        tag(c, 'SERAPEUM', 1200, 120, 54, INK, 'amber', clamp(ip), name='black', weight=400, bga=0.95)
        tag(c, 'a "daughter library"', 1200, 180, 36, 'cream', 'ink', prog(t, 2.0, 0.4))
    cp = prog(t, tt, 1.4, ease_out)
    if cp > 0:
        rrect(c, 80, 760, 620, 260, 24, 'ink', 0.9, shadow=True)
        text(c, fmtnum(42800 * cp), 390, 890, 120, 'black', 400, 'amber')
        text(c, 'SCROLLS', 390, 940, 32, 'sans', 800, 'cream')
        tag(c, 'figure from the 1100s (Tzetzes)', 390, 995, 28, 'muted', 'ink', prog(t, tt + 1.0, 0.4))


def b54(c, t, dur, ctx):
    tth = cue(ctx, dur, 'the bishop'); tv = cue(ctx, dur, 'After violent'); tc = cue(ctx, dur, 'a Christian crowd')
    tdn = cue(ctx, dur, 'tore the Serapeum')
    fall = prog(t, tdn - 1.2, 1.6, ease_in)
    with cam(c, t, dur, (1.0, 1.05)):
        sky(c, (8, 18, 28), (50, 60, 70), 800)
        stars(c, t, 0.5, 60, 500)
        poly(c, [(700, 860), (900, 700), (1700, 700), (1900, 860)], (60, 70, 66))
        for k in range(5):
            c.drawRect(skia.Rect(900 - k * 30, 700 + k * 32, 1700 + k * 30, 732 + k * 32), P((86 - k * 4, 96 - k * 4, 90 - k * 4)))
        c.drawRect(skia.Rect(-300, 860, W + 300, H + 300), P((40, 50, 48)))
        c.drawRect(skia.Rect(1000, 300, 1600, 700), P((24, 30, 32)))
        sx, sy = 1300, 700
        glow(c, sx, sy - 200, 300, 'amber', 0.2)
        fig(c, sx, sy, 380, (150, 140, 118), 1, kind='hat', seat=True)
        if fall > 0:
            crack(c, 7, (sx - 10, sy - 380), (sx + 30, sy - 40), fall, (10, 10, 12), 8, 1, 3, 9, 0.25, glowc='amber')
        for k in range(6):
            x = 1020 + k * 112
            ang = (60 + k * 12) * (1 if k >= 3 else -1) * clamp((fall - k * 0.08) * 1.6)
            c.save(); c.translate(x, 700); c.rotate(ang)
            c.drawRect(skia.Rect(-26, -400, 26, 0), P((196, 186, 160)))
            c.drawRect(skia.Rect(-36, -410, 36, -388), P((196, 186, 160)))
            c.restore()
        if fall < 0.5:
            c.drawRect(skia.Rect(990, 270, 1610, 300), P((196, 186, 160), 1 - fall * 2))
        cp = prog(t, tc - 0.3, max(1.5, dur - tc), lin)
        for k in range(16):
            u = clamp(cp * 1.4 - (k % 8) * 0.06)
            x = lerp(480 + (k % 8) * 80, 900 + (k % 8) * 70, u); y = lerp(1040, 870 - (k % 8) * 6, u) + (k // 8) * 50
            fig(c, x, y, 200, SIL, prog(t, tc - 0.3, 0.4), walk=t + k, staff='stick' if k % 3 == 0 else None)
        fig(c, 300, 1000, 420, SIL, prog(t, tth - 0.3, 0.4), kind='mitre', staff='crook', accent='amber')
        tag(c, 'BISHOP THEOPHILUS', 300, 1060, 34, 'amber', 'ink', prog(t, tth, 0.4))
    stamp(c, 'AD 391', W / 2, 160, t, 0.2, 90, 'amber', -4)
    tag(c, 'UNDER EMPEROR THEODOSIUS', W / 2, 270, 32, 'cream', 'ink', win(t, 0.6, tv + 0.5))
    tag(c, 'PAGANS VS CHRISTIANS', W / 2, 270, 32, 'red', 'ink', win(t, tv + 0.5, tdn))


def b55(c, t, dur, ctx):
    ts = cue(ctx, dur, 'The accounts focus'); tn = cue(ctx, dur, 'None clearly')
    srcs = ['RUFINUS', 'SOCRATES SCHOLASTICUS', 'THEODORET']
    with cam(c, t, dur, (1.0, 1.04)):
        for k, nm in enumerate(srcs):
            p = prog(t, 0.3 + k * 0.4, 0.8, ease_out)
            x = 200 + k * 540; y = lerp(1100, 240, p) + math.sin(t * 1.3 + k) * 8
            hlw = t > ts
            sheet(c, x, y, 460, 420, clamp(p * 2), 1, 6, seed=60 + k, write=1, title_=nm, size=24 if k != 1 else 19, hl=(1, 4) if hlw else (), hlcol='amber')
            if hlw:
                hp = prog(t, ts + k * 0.3, 0.4, back)
                tag(c, 'TEMPLE', x + 230, y + 200, 40 * max(hp, 0.01), 'cream', (150, 30, 24), clamp(hp), name='black', weight=400, bga=0.95)
                tag(c, 'STATUE', x + 230, y + 340, 40 * max(hp, 0.01), 'cream', (150, 30, 24), clamp(hp), name='black', weight=400, bga=0.95)
        sp = prog(t, tn - 0.5, 0.5)
        rrect(c, 520, 790, 880, 110, 55, 'cream', sp, shadow=True)
        rrect(c, 520, 790, 880, 110, 55, None, sp, stroke=(INK, 4))
        magnifier(c, 600, 842, 26, INK, sp)
        text(c, 'BOOKS', 680, 865, 54, 'black', 400, INK, align='left', alpha=sp, shadow=False)
        rp = prog(t, tn + 0.6, 0.4)
        text(c, '0 results', 1340, 862, 44, 'sans', 800, (176, 52, 44), align='right', alpha=rp, shadow=False)
    text(c, 'A cultural disaster. But...', W / 2, 150, 56, 'serif', 400, INK, alpha=prog(t, 0.2, 0.5) * (1 - prog(t, 1.0, 0.4)), shadow=False)
    text(c, 'no clear account of *books burning*', W / 2, 1010, 56, 'serif', 400, INK, accent=(176, 52, 44), alpha=prog(t, tn + 0.8, 0.5), shadow=False)


def bubble(c, x, y, w, h, s, a=1.0, col='cream', tail=1, tc=INK):
    rrect(c, x - w / 2, y - h / 2, w, h, h / 2, col, a, shadow=True)
    poly(c, [(x + tail * w * 0.2, y + h / 2 - 4), (x + tail * w * 0.32, y + h / 2 + 50), (x + tail * w * 0.05, y + h / 2 - 4)], col, a)
    text(c, s, x, y + h * 0.13, h * 0.34, 'black', 400, tc, alpha=a, shadow=False, maxw=w - 40)


def b56(c, t, dur, ctx):
    tj = cue(ctx, dur, 'The historian')
    with cam(c, t, dur, (1.0, 1.05)):
        temple(c, 960, 1000, 640, 1, MARBLE, 6, t, inner=0.3)
        c.save(); c.translate(960, 760); c.rotate(math.sin(t * 1.4) * 2.5)
        shelf(c, -165, -70, 5, 2, 66, 1, 0.15, seed=56)
        c.restore()
        p1 = prog(t, 0.6, 0.5, back)
        c.save(); c.translate(430, 380); c.scale(p1, p1); bubble(c, 0, 0, 640, 170, 'SOME SCROLLS?', 1, 'cream', 1); c.restore()
        p2 = prog(t, tj - 0.2, 0.5, back)
        c.save(); c.translate(1490, 380); c.scale(p2, p2); bubble(c, 0, 0, 640, 170, 'NOTHING LEFT', 1, 'amber', -1); c.restore()
        tag(c, 'JONATHAN THEODORE', 1490, 560, 36, 'cream', 'ink', prog(t, tj + 0.4, 0.4))
    text(c, 'GENUINELY DEBATED', W / 2, 140, 60, 'black', 400, 'cream', alpha=prog(t, 0.2, 0.4))


def b57(c, t, dur, ctx):
    tw_ = cue(ctx, dur, 'Which makes'); ts = cue(ctx, dur, 'because it supposedly')
    with cam(c, t, dur, (1.0, 1.03)):
        lo = -100; hi = kf(t, [(0, 420), (tw_, 420), (tw_ + 1.5, 720)])
        X = lambda yr: lerp(180, 1740, (yr - lo) / (hi - lo))
        line(c, 180, 640, 1740, 640, 'muted', 1, 5)
        for yr in (0, 200, 400, 600):
            x = X(yr)
            if 150 < x < 1780:
                c.drawLine(x, 628, x, 652, P('muted', 1, stroke=3))
                text(c, yrs(yr) if yr else 'AD 1', x, 700, 30, 'sans', 700, 'muted')
        p1 = prog(t, 0.4, 0.5, back)
        cross(c, X(272), 560, 120 * p1, 'amber', 1, prog(t, 0.4, 0.5))
        tag(c, '270s', X(272), 470, 40, 'amber', 'ink', p1, name='black', weight=400)
        p2 = prog(t, 1.2, 0.5, back)
        cross(c, X(391), 580, 70 * p2, 'amber', 1, prog(t, 1.2, 0.5))
        tag(c, '391', X(391), 500, 34, 'amber', 'ink', p2, name='black', weight=400)
        p3 = prog(t, ts - 0.3, 0.5, back)
        if p3 > 0:
            x = X(642)
            fl = 0.6 + 0.4 * math.sin(t * 8)
            glow(c, x, 640, 160, 'red', 0.6 * fl)
            circle(c, x, 640, 22, 'red', 1)
            tag(c, '640s?', x, 560, 50, 'red', 'ink', clamp(p3), name='black', weight=400)
            bp = prog(t, ts + 0.3, 0.8)
            line(c, X(391), 780, lerp(X(391), x, bp), 780, 'cream', 1, 4)
            text(c, '~250 YEARS LATER', (X(391) + x) / 2, 840, 40, 'black', 400, 'cream', alpha=bp)
    big(c, 'ALMOST CERTAINLY *GONE*', W / 2, 220, 80, 'cream', prog(t, 0.4, 0.4) * (1 - prog(t, ts - 0.4, 0.3)))
    big(c, 'THE MOST FAMOUS STORY: *LATER*', W / 2, 220, 70, 'cream', prog(t, ts + 0.2, 0.4))


# =====================================================================================
# CHAPTER 6: The caliph who wasn't there
# =====================================================================================
def rider(c, x, y, s=1.0, a=1.0, t=0, col=SIL, banner_col='green'):
    c.save(); c.translate(x, y); c.scale(s, s)
    gal = math.sin(t * 10) * 10
    # horse
    c.drawOval(skia.Rect(-110, -130, 110, -50), P(col, a))
    poly(c, [(80, -120), (150, -200), (175, -185), (120, -100)], col, a)
    c.drawOval(skia.Rect(140, -215, 200, -180), P(col, a))
    for k, ox in enumerate((-80, -50, 60, 90)):
        sw = gal if k % 2 else -gal
        c.drawLine(ox, -60, ox + sw, 0, P(col, a, stroke=14))
    c.drawPath(path([(-105, -110), (-150, -70), (-140, -40)], close=False), P(col, a, stroke=12))
    c.restore()
    fig(c, x - 10 * s, y - 100 * s, 170 * s, col, a, kind='turban', arm=-1.3, accent=(220, 210, 180))
    bx = x + 20 * s; by = y - 260 * s
    c.drawLine(bx, y - 140 * s, bx, by - 120 * s, P(WOODD, a, stroke=5 * s))
    wv = math.sin(t * 4) * 8 * s
    pa = skia.Path(); pa.moveTo(bx, by - 120 * s); pa.lineTo(bx + 140 * s, by - 110 * s + wv); pa.lineTo(bx + 140 * s, by - 40 * s + wv); pa.lineTo(bx, by - 50 * s); pa.close()
    c.drawPath(pa, P(banner_col, a))


def b58(c, t, dur, ctx):
    ta = cue(ctx, dur, 'under the general')
    G = medmap(c, (34.0, 28.5), 8.0 * (1 + 0.04 * t / dur), 1, hl={'eg': EGYPT, 'sa': (150, 130, 90)})
    mx, my = G(*MEDINA); ax, ay = G(*ALEX)
    pts = [(mx, my), G(36.0, 28.5), G(32.6, 30.0), G(30.6, 30.8), (ax + 10, ay + 10)]
    fp = prog(t, 0.3, max(1.6, dur * 0.6), ease_io)
    polyline(c, pts, 'green', 1, 12, fp)
    if fp > 0.03:
        tip = mover(pts, fp)
        arrow(c, *mover(pts, max(0, fp - 0.02)), *tip, 'green', 1, 12, 1, 36)
    pin(c, ax, ay, t, 'ALEXANDRIA', 1, 0.2, side='left')
    tag(c, 'ARABIA', mx - 40, my - 40, 36, 'cream', 'ink', prog(t, 0.2, 0.4), align='right')
    rp = prog(t, ta - 0.2, 0.6, ease_out)
    if rp > 0:
        rx_ = lerp(1900, 1450, rp)
        c.save(); c.translate(rx_, 0); c.scale(-1, 1); c.translate(-rx_, 0)
        rider(c, rx_, 800, 1.05, 1, t if rp < 1 else 0)
        c.restore()
        tag(c, 'AMR IBN AL-AS', 1450, 880, 46, INK, 'amber', rp, name='black', weight=400, bga=0.95)
    tag(c, 'EARLY 640s', W / 2, 120, 60, 'cream', 'ink', prog(t, 0.2, 0.4), name='black', weight=400)


def the_story(c, a=1.0):
    tag(c, 'THE STORY', 1760, 70, 34, INK, 'cream', a, name='black', weight=400, bga=0.9)


def b59(c, t, dur, ctx):
    tw_ = cue(ctx, dur, 'Amr writes'); tr = cue(ctx, dur, 'The reply'); tag_ = cue(ctx, dur, 'If they disagree')
    ma = 1 - prog(t, tr - 0.2, 0.5) * 0.65
    G = medmap(c, (34.5, 28.0), 8.0, ma, hl={'eg': EGYPT, 'sa': (150, 130, 90)})
    mx, my = G(*MEDINA); ax, ay = G(*ALEX)
    pin(c, ax, ay, t, 'ALEXANDRIA', ma, 0.0, side='left')
    pin(c, mx, my, t, 'MEDINA', ma, tw_ - 0.6, side='right')
    fig(c, ax - 60, ay + 260, 200, SIL, prog(t, 0.2, 0.5) * ma, kind='scholar', arm=-0.6)
    tag(c, 'A SCHOLAR BEGS', ax - 60, ay + 300, 30, 'cream', 'ink', prog(t, 0.3, 0.4) * ma)
    out = arc_pts((ax, ay), (mx, my), 0.25); back_ = arc_pts((mx, my), (ax, ay), -0.25)
    p1 = prog(t, tw_, 1.2, ease_io); p2 = prog(t, tw_ + 1.6, 1.2, ease_io)
    if 0 < p1 < 1:
        x, y = mover(out, p1); roll(c, x, y, 110, 15, 1, 0.3)
    if 0 < p2 < 1:
        x, y = mover(back_, p2); roll(c, x, y, 110, 15, 1, -0.3, glow_=0.3)
    tag(c, 'CALIPH UMAR (OMAR)', mx, my + 70, 34, 'amber', 'ink', prog(t, tw_ + 0.8, 0.4) * ma)
    up = prog(t, tr, 0.8, ease_io)
    if up > 0:
        sheet(c, 360, 240, 1200, 220, 1, up, 0, seed=59, write=0, size=26)
        bp = prog(t, tr + 0.6, 0.6)
        for k, (lab, res, col, tt) in enumerate((('AGREE', 'NOT NEEDED', 'cream', tr + 0.6), ('DISAGREE', 'DESTROY', 'red', tag_))):
            p = prog(t, tt, 0.6)
            y = 640 + k * 190
            tag(c, lab, 560, y, 64, INK, 'cream', p, name='black', weight=400, bga=0.95)
            arrow(c, 800, y - 20, lerp(800, 1080, p), y - 20, col, p, 8, 1, 28)
            tag(c, res, 1360, y, 64, 'cream' if k == 0 else 'cream', 'ink' if k == 0 else (150, 30, 24), prog(t, tt + 0.4, 0.4), name='black', weight=400, bga=0.95)
            polyline(c, [(960, 500), (960, 560), (480, 560), (480, y - 70)], 'cream', p * 0.6, 4, p)
        text(c, 'if the books agree with the Quran...', 960, 370, 50, 'serif', 400, INK, alpha=bp, shadow=False)
    the_story(c)


def bathhouse(c, t, a=1.0, feed=1.0, steam=1.0, sepia=0.0):
    def col(cc):
        return lerp_col(cc, (176, 150, 110), sepia)
    c.drawRect(skia.Rect(-300, -300, W + 300, H + 300), P(col((16, 30, 34)), a))
    for k in range(3):
        x = 260 + k * 560
        c.drawRect(skia.Rect(x, 360, x + 440, 700), P(col((196, 176, 140)), a))
        pa = skia.Path(); pa.addArc(skia.Rect(x + 40, 180, x + 400, 540), 180, 180); pa.close()
        c.drawPath(pa, P(col((210, 190, 150)), a))
        for j in range(3):
            pa = skia.Path(); pa.addArc(skia.Rect(x + 50 + j * 120, 480, x + 150 + j * 120, 580), 180, 180)
            c.drawRect(skia.Rect(x + 50 + j * 120, 530, x + 150 + j * 120, 700), P(col((40, 50, 54)), a)); c.drawPath(pa, P(col((40, 50, 54)), a))
        # furnace below
        c.drawRect(skia.Rect(x - 20, 700, x + 460, 1000), P(col((70, 50, 40)), a))
        rrect(c, x + 150, 780, 140, 120, 60, col((20, 10, 6)), a)
        if sepia < 0.3:
            glow(c, x + 220, 850, 160, FIRE, 0.7 * a)
            flame(c, x + 220, 890, 60, t + k, a)
        if steam > 0 and sepia < 0.3:
            smoke(c, x + 220, 200, t + k, a * steam, 7, 80, k + 5, (200, 210, 214), 70)
        if feed > 0:
            for j in range(3):
                u = ((t * 0.7 + j * 0.33 + k * 0.2) % 1)
                fx = lerp(x + 520, x + 260, u); fy = 850 - math.sin(u * math.pi) * 90
                if sepia < 0.3:
                    roll(c, fx, fy, 90, 13, a * feed * (1 - u * 0.5), u * 2)


def b60(c, t, dur, ctx):
    ts = cue(ctx, dur, 'and it took')
    with cam(c, t, dur, (1.0, 1.05)):
        c.save(); c.translate(-40, 90); c.scale(0.86, 0.86)
        bathhouse(c, t)
        c.restore()
    tag(c, 'BATHHOUSE FUEL', W / 2, 1050, 44, 'amber', 'ink', prog(t, 0.6, 0.4), name='black', weight=400)
    cp = prog(t, ts, max(1.0, dur - ts - 0.4), lin)
    if t > ts - 0.4:
        calendar(c, 1740, 330, 1.0, 1 + int(cp * 5.99), prog(t, ts - 0.4, 0.4), 'MONTH')
        text(c, '6 MONTHS', 1740, 520, 44, 'black', 400, 'cream', alpha=prog(t, ts + 1.2, 0.4))
    the_story(c)


def b61(c, t, dur, ctx):
    tl_ = cue(ctx, dur, 'Almost too'); th = cue(ctx, dur, "Here's why")
    sp = prog(t, 0.1, 1.0)
    with cam(c, t, dur, (1.0, 1.04)):
        c.save(); c.translate(960, 560); c.scale(lerp(1.0, 0.7, sp), lerp(1.0, 0.7, sp)); c.rotate(-3 * sp); c.translate(-960, -560)
        rrect(c, -40, -40, W + 80, H + 80, 10, PAPY, sp, shadow=True)
        c.save(); c.clipRect(skia.Rect(0, 0, W, H))
        bathhouse(c, 0, 1, 1, 0, sepia=0.6 * sp)
        c.restore()
        c.restore()
    text(c, 'A PERFECT STORY', W / 2, 140, 66, 'black', 400, INK, alpha=prog(t, 0.2, 0.4) * (1 - prog(t, th - 0.3, 0.3)), shadow=False)
    stamp(c, 'LEGEND', W / 2, 560, t, tl_, 170, 'red', -10)
    tag(c, 'FOUR PROBLEMS', W / 2, 1000, 70, 'cream', 'ink', prog(t, th, 0.4), name='black', weight=400, bga=0.9)


def badge(c, n, label, t, a=1.0):
    p = prog(t, 0.1, 0.5, back)
    c.save(); c.translate(150, 140); c.scale(p, p)
    circle(c, 0, 0, 80, 'red', a)
    text(c, str(n), 0, 34, 96, 'black', 400, 'cream', alpha=a, shadow=False)
    c.restore()
    text(c, 'PROBLEM ' + str(n), 260, 120, 34, 'sans', 800, (160, 40, 30), align='left', alpha=a * clamp(p), shadow=False, track=3)
    text(c, label, 260, 190, 70, 'black', 400, INK, align='left', alpha=a * clamp(p), shadow=False)


def b62(c, t, dur, ctx):
    ta = cue(ctx, dur, 'in a passing'); tq = cue(ctx, dur, 'The full version'); tg = cue(ctx, dur, "That's more")
    badge(c, 1, 'TIMING', t)
    with cam(c, t, dur, (1.0, 1.03)):
        X = lambda y: lerp(200, 1720, (y - 600) / 680)
        lp = prog(t, 0.3, 1.2)
        line(c, 200, 640, lerp(200, 1720, lp), 640, INK, 1, 5)
        for yr in (642, 800, 1000, 1200):
            if X(yr) <= lerp(200, 1720, lp):
                c.drawLine(X(yr), 626, X(yr), 654, P(INK, 1, stroke=3))
                text(c, str(yr) if yr != 642 else '642', X(yr), 700, 32, 'sans', 800, INK, shadow=False)
        circle(c, X(642), 640, 16, (40, 120, 70), prog(t, 0.4, 0.3))
        tag(c, 'CONQUEST', X(642), 590, 30, 'cream', (40, 100, 60), prog(t, 0.4, 0.3), bga=0.95)
        for k, (yr, nm, tt) in enumerate(((1200, 'ABD AL-LATIF', ta), (1235, 'IBN AL-QIFTI', tq))):
            p = prog(t, tt - 0.2, 0.5, back)
            if p > 0:
                x = X(yr)
                book_icon(c, x, 520 - k * 130, 70 * p, 90 * p, clamp(p), (60, 90, 120) if k == 0 else (120, 60, 50))
                tag(c, nm, x - 50, 480 - k * 130, 30, 'cream', 'ink', clamp(p), align='right')
                tag(c, 'c. 1200' if k == 0 else 'decades later', x, 760 + k * 50, 28, INK, 'cream', clamp(p), bga=0.9)
        gp = prog(t, tg - 0.3, 1.0)
        if gp > 0:
            x0, x1 = X(650), X(1190)
            polyline(c, [(x0, 880), (x0, 900), (lerp(x0, x1, gp), 900)], (160, 40, 30), 1, 5)
            if gp >= 1:
                c.drawLine(x1, 880, x1, 900, P((160, 40, 30), 1, stroke=5))
            text(c, '550+ YEARS OF SILENCE', (x0 + x1) / 2, 970, 60, 'black', 400, (160, 40, 30), alpha=gp, shadow=False)


def b63(c, t, dur, ctx):
    tm = cue(ctx, dur, 'say nothing')
    badge(c, 2, 'SILENCE', t)
    labs = ['CHRISTIAN', 'BYZANTINE', 'COPTIC', 'MUSLIM', 'JEWISH']
    with cam(c, t, dur, (1.0, 1.04)):
        for k, lab in enumerate(labs):
            x = 260 + k * 350
            p = prog(t, 0.4 + k * 0.25, 0.5, back)
            op = prog(t, tm - 0.6 + k * 0.25, 0.5)
            if op < 0.5:
                book_icon(c, x, 600, 200 * clamp(p), 270 * clamp(p), clamp(p), [(120, 50, 40), (90, 60, 120), (50, 100, 90), (40, 110, 70), (60, 80, 130)][k])
            else:
                book_icon(c, x, 600, 160, 230, 1, open_=1)
                for j in range(5):
                    c.drawLine(x - 130, 540 + j * 28, x - 20, 540 + j * 28, P((210, 200, 180), 1, stroke=4))
                tag(c, 'no mention', x, 830, 32, 'cream', (150, 30, 24), prog(t, tm - 0.2 + k * 0.25, 0.3), bga=0.95)
            text(c, lab, x, 930, 34, 'sans', 800, INK, alpha=clamp(p), shadow=False)
    text(c, 'chroniclers of every faith', W / 2, 1040, 40, 'serif', 400, INK, alpha=prog(t, 1.2, 0.5), shadow=False)


def b64(c, t, dur, ctx):
    tj = cue(ctx, dur, 'John the'); th = cue(ctx, dur, 'had most likely')
    badge(c, 3, 'THE CAST', t)
    with cam(c, t, dur, (1.0, 1.03)):
        fp = prog(t, dur - 1.6, 0.5, ease_io)
        cp = prog(t, 0.4, 0.5, back)
        if cp > 0:
            sx = abs(math.cos(fp * math.pi))
            c.save(); c.translate(560, 560); c.scale(max(0.02, sx) * cp, cp)
            if fp < 0.5:
                rrect(c, -250, -280, 500, 560, 22, (30, 56, 60), 1, shadow=True)
                fig(c, 0, 230, 400, SIL, 1, kind='scholar', held='scroll')
                rrect(c, -230, 180, 460, 80, 10, 'ink', 0.85)
                text(c, 'JOHN THE GRAMMARIAN' if t > tj - 0.3 else 'THE PLEADING SCHOLAR', 0, 234, 34, 'sans', 800, 'cream', alpha=1, shadow=False)
            else:
                rrect(c, -250, -280, 500, 560, 22, (150, 40, 30), 1, shadow=True)
                text(c, 'NOT', 0, -20, 110, 'black', 400, 'cream', alpha=1, shadow=False)
                text(c, 'AVAILABLE', 0, 90, 80, 'black', 400, 'cream', alpha=1, shadow=False)
            c.restore()
        X = lambda y: lerp(980, 1780, (y - 450) / 250)
        lp = prog(t, th - 0.3, 0.6)
        line(c, 980, 760, 1780, 760, INK, lp, 4)
        for yr in (500, 600, 700):
            text(c, str(yr), X(yr), 810, 30, 'sans', 800, INK, alpha=lp, shadow=False)
        bp = prog(t, th, 1.2)
        if bp > 0:
            x0, x1 = X(490), X(490) + (X(575) - X(490)) * bp
            pt = skia.Paint(AntiAlias=True)
            pt.setShader(skia.GradientShader.MakeLinear([(x0, 0), (X(575), 0)], [C((40, 90, 110)), C((40, 90, 110), 0.15)]))
            c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x0, 640, x1, 700), 10, 10), pt)
            text(c, 'his lifetime', (x0 + X(575)) / 2, 625, 30, 'sans', 800, INK, alpha=bp, shadow=False)
        mp = prog(t, th + 0.6, 0.4)
        line(c, X(642), 560, X(642), 780, (160, 40, 30), mp, 6)
        tag(c, '640s', X(642), 540, 40, 'cream', (150, 30, 24), mp, name='black', weight=400, bga=0.95)


def story_card(c, x, y, title_, a=1.0, t=0):
    rrect(c, x - 330, y - 300, 660, 600, 20, (244, 234, 210), a, shadow=True)
    text(c, title_, x, y - 220, 54, 'black', 400, INK, alpha=a, shadow=False)
    for k in range(3):
        roll(c, x - 120 + k * 50, y + 120 - k * 34, 200, 20, a)
    fig(c, x + 170, y + 230, 300, (60, 80, 70), a, kind='turban', accent=(200, 180, 120))
    sheet(c, x - 240, y - 150, 200, 130, a, 1, 3, seed=7, write=1, size=16, rolls=False)
    flame(c, x - 100, y + 260, 60, t, a)


def b65(c, t, dur, ctx):
    tk = cue(ctx, dur, 'Ibn Khaldun'); tp = cue(ctx, dur, 'conquered Persia')
    badge(c, 4, 'RECYCLED PLOT', t)
    with cam(c, t, dur, (1.0, 1.03)):
        p1 = prog(t, 0.4, 0.6, back)
        c.save(); c.translate(500, 640); c.scale(p1, p1); story_card(c, 0, 0, 'ALEXANDRIA', 1, t); c.restore()
        p2 = prog(t, tp - 0.4, 0.6, back)
        c.save(); c.translate(1420, 640); c.scale(p2, p2); story_card(c, 0, 0, 'PERSIA', 1, t); c.restore()
        lp = prog(t, tp + 0.3, 0.6)
        line(c, 830, 640, lerp(830, 1090, lp), 640, 'amber', 1, 10)
        stamp(c, 'COPY', 960, 560, t, tp + 0.7, 70, 'red', -8)
    tag(c, 'IBN KHALDUN TELLS IT TOO', W / 2, 1040, 40, 'cream', 'ink', prog(t, tk, 0.4))


def gavel(c, x, y, s=1.0, ang=0, a=1.0):
    c.save(); c.translate(x, y); c.rotate(math.degrees(ang)); c.scale(s, s)
    rrect(c, -10, -20, 20, 180, 8, WOOD, a)
    rrect(c, -70, -60, 140, 60, 14, WOODD, a)
    c.restore()


def b66(c, t, dur, ctx):
    ts = cue(ctx, dur, 'after Saladin'); tu = cue(ctx, dur, 'A tale of')
    with cam(c, t, dur, (1.0, 1.04)):
        palace_bg(c, 1, (30, 60, 56))
        empty = prog(t, ts + 0.3, max(1.5, tu - ts - 0.6), lin)
        shelf(c, 200, 220, 8, 4, 76, 1, 1 - empty * 0.85, seed=66)
        # stacks under the gavel
        for k in range(int(empty * 14)):
            roll(c, 1100 + (k % 2) * 40, 900 - k * 22, 220, 12, 1, 0)
        gp = abs(math.sin(t * 4)) * 0.5 if empty > 0 else 0
        gavel(c, 1540, 760, 1.2, -0.9 + gp, prog(t, ts + 0.3, 0.4))
        rrect(c, 1390, 860, 220, 40, 8, WOODD, prog(t, ts + 0.3, 0.4))
        tag(c, 'SOLD OFF', 1500, 960, 40, 'amber', 'ink', prog(t, ts + 0.6, 0.4), name='black', weight=400)
        up = prog(t, tu - 0.2, 1.4, ease_out)
        if up > 0:
            y = lerp(800, 360, up)
            glow(c, 1300, y, 200, 'amber', 0.5 * up)
            pa = skia.Path(); pa.moveTo(1180, y - 110); pa.lineTo(1420, y - 110); pa.lineTo(1420, y + 10)
            pa.quadTo(1420, y + 110, 1300, y + 150); pa.quadTo(1180, y + 110, 1180, y + 10); pa.close()
            c.drawPath(pa, P((60, 90, 110), up)); c.drawPath(pa, P('amber', up, stroke=5))
            roll(c, 1300, y, 180, 22, up)
            tag(c, '"UMAR STORY"', 1300, y + 200, 38, INK, 'amber', up, name='black', weight=400, bga=0.95)
    tag(c, 'CAIRO, 1170s', 220, 90, 40, 'cream', 'ink', prog(t, 0.3, 0.4), align='left', name='black', weight=400)
    tag(c, 'FATIMID LIBRARY', 504, 600, 36, 'amber', 'ink', prog(t, 0.6, 0.4))
    tag(c, 'SALADIN', 1500, 640, 38, 'cream', 'ink', prog(t, ts, 0.4), name='black', weight=400)
    tag(c, "BERNARD LEWIS'S IDEA", 1600, 90, 34, 'cream', 'ink', prog(t, 0.4, 0.4))


def b67(c, t, dur, ctx):
    tb = cue(ctx, dur, 'But on the main'); tc = cue(ctx, dur, 'The caliph story'); tl_ = cue(ctx, dur, 'The library was gone')
    with cam(c, t, dur, (1.0, 1.04)):
        ta = 1 - prog(t, tb, 0.4)
        if ta > 0:
            roll(c, 960, 520, 360, 44, ta)
            tag(c, "LEWIS'S EXPLANATION", 960, 400, 44, 'cream', 'ink', ta)
            stamp(c, 'THEORY', 960, 680, t, 0.4, 80, 'amber', -6, a=ta)
        sp = prog(t, tb + 0.2, 0.6, back)
        if sp > 0:
            c.save(); c.translate(960, 560); c.scale(sp, sp)
            rrect(c, -760, -300, 1520, 600, 30, 'ink', 0.9, shadow=True)
            rrect(c, -760, -300, 1520, 600, 30, None, 1, stroke=('amber', 4))
            text(c, 'MODERN HISTORIANS: NEAR-UNANIMOUS', 0, -200, 36, 'sans', 800, 'muted', alpha=1, shadow=False, track=3)
            p1 = prog(t, min(tc, tb + 0.9), 0.5)
            text(c, 'CALIPH STORY = *LATER LEGEND*', 0, -40, 74, 'black', 400, 'cream', alpha=p1, shadow=False, maxw=1460)
            p2 = prog(t, tl_, 0.5)
            text(c, 'LIBRARY = *ALREADY GONE*', 0, 140, 74, 'black', 400, 'cream', alpha=p2, shadow=False, maxw=1460)
            c.restore()


def b68(c, t, dur, ctx):
    th = cue(ctx, dur, 'how much'); tn = cue(ctx, dur, 'And here')
    with cam(c, t, dur, (1.0, 1.05)):
        fa = 1 - prog(t, th - 0.4, 0.8)
        if fa > 0:
            lineup_bg(c, fa)
            for k, (kind, lab, _) in enumerate(SUSPECTS):
                ka = fa * (1 - prog(t, (th - 0.6) * (0.35 + 0.15 * k), 0.5))
                suspect(c, 330 + k * 420, 560, 360, 560, kind, ka, q=0, label=lab, dim=prog(t, 0.2, 0.5))
            text(c, 'NO SINGLE VILLAIN', W / 2, 140, 70, 'black', 400, 'cream', alpha=fa * prog(t, 0.2, 0.4))
        np_ = prog(t, th - 0.2, 0.5)
        if np_ > 0:
            r = rng(int(t * 20))
            settle = 0
            v = int(r.random() * 900000)
            rrect(c, 360, 380, 1200, 320, 30, 'ink', 0.85 * np_, shadow=True)
            text(c, f'{v:,}', W / 2, 610, 190, 'black', 400, 'amber', alpha=np_)
            text(c, 'SCROLLS LOST?', W / 2, 800, 60, 'black', 400, 'cream', alpha=prog(t, th + 0.4, 0.4))
            tag(c, 'THE NUMBERS GET SLIPPERY', W / 2, 940, 40, 'cream', 'ink', prog(t, tn, 0.4))


# =====================================================================================
# CHAPTER 7: What we really lost
# =====================================================================================
def b69(c, t, dur, ctx):
    tt = cue(ctx, dur, 'Tzetzes'); tb = cue(ctx, dur, 'four hundred ninety')
    x0, x1 = 160, 1760
    X = lambda v: lerp(x0, x1, v / 750000)
    with cam(c, t, dur, (1.0, 1.03)):
        lp = prog(t, 0.2, 1.0)
        line(c, x0, 700, lerp(x0, x1, lp), 700, 'cream', 1, 6)
        for v in (0, 100000, 200000, 300000, 400000, 500000, 600000, 700000):
            if X(v) <= lerp(x0, x1, lp):
                c.drawLine(X(v), 688, X(v), 712, P('cream', 1, stroke=3))
                text(c, f'{v // 1000}k', X(v), 760, 28, 'sans', 700, 'muted')
        srcs = [(40000, 'SENECA', 0.8, 0), (200000, 'ARISTEAS', 1.4, 1), (532800, 'TZETZES', tt, 0), (700000, 'GELLIUS', 2.0, 0), (700000, 'AMMIANUS', 2.4, 1)]
        for k, (v, nm, t0, lvl) in enumerate(srcs):
            p = prog(t, t0, 0.5, ease_in)
            if p <= 0:
                continue
            x = X(v); y = lerp(-100, 600 - lvl * 90, p)
            c.drawLine(x, y + 30, x, 690, P('amber', clamp(p), stroke=3))
            tag(c, nm, x, y + 14, 34, INK, 'amber' if nm != 'TZETZES' else 'cream', 1, name='black', weight=400, bga=0.95)
        bp = prog(t, tb - 0.2, 0.6, back)
        if bp > 0:
            c.save(); c.translate(X(532800), 300); c.scale(bp, bp)
            rrect(c, -380, -110, 760, 200, 22, 'ink', 0.9, shadow=True)
            text(c, '490,000 + 42,800', 0, 0, 70, 'black', 400, 'cream', alpha=1, shadow=False)
            text(c, 'palace  +  Serapeum', 0, 60, 32, 'sans', 700, 'muted', alpha=1, shadow=False)
            c.restore()
            # raised eyebrow
            ex, ey = X(532800) + 430, 260
            circle(c, ex, ey, 50, 'cream', bp)
            c.drawLine(ex - 30, ey - 20, ex - 6, ey - 34, P(INK, bp, stroke=6)); c.drawLine(ex + 6, ey - 16, ex + 30, ey - 16, P(INK, bp, stroke=6))
            circle(c, ex - 18, ey - 4, 6, INK, bp); circle(c, ex + 18, ey - 2, 6, INK, bp)
            c.drawLine(ex - 14, ey + 24, ex + 16, ey + 20, P(INK, bp, stroke=5))
            tag(c, 'suspiciously precise', X(532800), 470, 32, 'cream', 'ink', prog(t, tb + 1.0, 0.4))
    text(c, '40,000 TO 700,000?', W / 2, 140, 80, 'black', 400, 'cream', alpha=prog(t, 0.3, 0.4) * (1 - prog(t, tb - 0.5, 0.3)))


def b70(c, t, dur, ctx):
    td = cue(ctx, dur, 'and libraries kept')
    with cam(c, t, dur, (1.0, 1.05)):
        sp = prog(t, 0.8, 1.2, ease_out)
        book_icon(c, 960, 520, 200, 280, 1 - sp)
        for k in range(24):
            ang = math.pi * (1.05 + 0.9 * k / 23)
            r = 420 * sp
            x = 960 + math.cos(ang) * r; y = 760 + math.sin(ang) * r
            roll(c, x, y, 130 * max(sp, 0.1), 15, sp, ang + math.pi / 2)
        dp = prog(t, td, 0.8)
        if dp > 0:
            for k in range(6):
                ang = math.pi * (1.05 + 0.9 * (k * 4 + 1) / 23)
                x = 960 + math.cos(ang) * 420 + 60 * dp; y = 760 + math.sin(ang) * 420 + 80 * dp
                roll(c, x, y, 130, 15, dp, ang + math.pi / 2, col=(206, 220, 214))
                tag(c, 'COPY', x + 40, y + 50, 26, 'cream', (150, 30, 24), dp, bga=0.95)
    big(c, 'A SCROLL IS NOT A BOOK', W / 2, 160, 90, 'cream', prog(t, 0.2, 0.4))
    tag(c, 'ONE WORK = DOZENS OF SCROLLS', W / 2, 960, 44, 'amber', 'ink', prog(t, 1.6, 0.4) * (1 - prog(t, td, 0.3)))
    tag(c, '+ DUPLICATES', W / 2, 960, 50, 'red', 'ink', prog(t, td + 0.4, 0.4), name='black', weight=400)


def b71(c, t, dur, ctx):
    tc = cue(ctx, dur, 'about six hundred'); te = cue(ctx, dur, 'Even if')
    with cam(c, t, dur, (1.0, 1.03)):
        gp = prog(t, 0.3, max(1.5, tc), lin)
        n = int(625 * gp)
        cols, cw, chh = 50, 31, 42
        for k in range(n):
            x = 200 + (k % cols) * cw; y = 250 + (k // cols) * chh
            mult = prog(t, te + (k % cols) * 0.02, 0.5)
            col = lerp_col((170, 200, 196), (255, 182, 39), mult)
            circle(c, x, y, 6, col, 1)
            rrect(c, x - 7, y + 8, 14, 16, 5, col, 1)
        text(c, 'KNOWN GREEK AUTHORS, TO c. 200 BC', W / 2, 160, 44, 'sans', 800, 'cream', alpha=prog(t, 0.3, 0.4), track=2)
    v = 625 * 50 * prog(t, te + 0.6, max(1.2, dur - te - 1.8), ease_out)
    tag(c, f'{fmtnum(625 * gp)} AUTHORS', 520, 1010, 50, 'cream', 'ink', prog(t, 0.5, 0.4) * (1 - prog(t, te, 0.3)), name='black', weight=400)
    if t > te:
        tag(c, '× 50 SCROLLS EACH', 520, 1010, 50, 'amber', 'ink', prog(t, te, 0.4), name='black', weight=400)
        rrect(c, 1040, 930, 700, 130, 24, 'ink', 0.9 * prog(t, te + 0.4, 0.4))
        text(c, f'= {fmtnum(v)}', 1390, 1020, 90, 'black', 400, 'amber', alpha=prog(t, te + 0.4, 0.4))


def b72(c, t, dur, ctx):
    tv = cue(ctx, dur, 'and the real'); to_ = cue(ctx, dur, 'Others put'); tn = cue(ctx, dur, 'The honest')
    base = 980
    with cam(c, t, dur, (1.0, 1.03)):
        sp = prog(t, tv, 1.6, ease_io)
        hgt = lerp(760, 76, sp)
        rrect(c, 1100, base - hgt, 260, hgt, 10, 'red', 1)
        text(c, '700,000' if sp < 0.5 else '÷ 10', 1230, base - hgt - 24, 52, 'black', 400, 'cream')
        if to_ < t:
            fl = 0.5 + 0.5 * math.sin(t * 9) * math.sin(t * 3.3)
            pt = P('amber', 0.5 + 0.4 * fl, stroke=5); pt.setPathEffect(skia.DashPathEffect.Make([18, 12], 0))
            c.drawRect(skia.Rect(1460, base - 520, 1700, base), pt)
            text(c, 'OTHER ESTIMATES', 1580, base - 540, 32, 'sans', 800, 'amber', alpha=prog(t, to_, 0.4))
        line(c, 1000, base, 1800, base, 'muted', 1, 4)
    qa = prog(t, 0.2, 0.5) * (1 - prog(t, tn - 0.3, 0.3))
    text(c, '\u201C', 120, 400, 220, 'serif', 400, 'amber', alpha=qa, align='left', shadow=False)
    text(c, 'do not deserve any credence', 520, 400, 76, 'serif', 400, 'cream', alpha=qa, maxw=800, reveal=prog(t, 0.3, 1.6))
    text(c, '\u2014 Roger Bagnall, on the ancient figures', 520, 620, 34, 'sans', 600, 'muted', alpha=qa, maxw=800)
    big(c, 'NOBODY *KNOWS*', 580, 520, 100, 'cream', prog(t, tn + 0.3, 0.4))


def mask_grid(c, x, y, n, lit, cols, s, gap, a, t, p=1.0):
    for k in range(n):
        xx = x + (k % cols) * gap; yy = y + (k // cols) * gap * 1.2
        on = k < lit
        if on:
            mask(c, xx, yy, s, a, 'amber', sad=(k % 2 == 1))
        else:
            fade = clamp(p * n * 1.0 - (n - k)) if False else p
            if fade < 1:
                mask(c, xx, yy, s, a * (1 - fade), 'cream', sad=(k % 2 == 1))
            mask(c, xx, yy, s, a * fade * 0.5, GREY, sad=(k % 2 == 1), out=True)


def b73(c, t, dur, ctx):
    plays = [('AESCHYLUS', 80, 7, '~80', 'Aeschylus'), ('SOPHOCLES', 120, 7, '120+', 'Sophocles'), ('EURIPIDES', 90, 18, '~90', 'Euripides')]
    with cam(c, t, dur, (1.0, 1.03)):
        for k, (nm, n, lit, wrote, ph) in enumerate(plays):
            t0 = cue(ctx, dur, ph)
            x0 = 120 + k * 590
            a = prog(t, t0 - 0.3, 0.5)
            rrect(c, x0, 140, 540, 820, 24, 'ink', 0.6 * a)
            text(c, nm, x0 + 270, 210, 46, 'black', 400, 'cream', alpha=a)
            text(c, f'wrote {wrote}', x0 + 270, 260, 32, 'sans', 700, 'muted', alpha=a)
            cols = 12; gap = 40
            fp = prog(t, t0 + 0.8, 1.0)
            mask_grid(c, x0 + 50, 330, n, lit, cols, 0.22, gap, a, t, fp)
            sp = prog(t, t0 + 1.3, 0.4, back)
            text(c, f'{lit}' if k < 2 else '~18', x0 + 270, 920, 70, 'black', 400, 'amber', alpha=clamp(sp))
            text(c, 'SURVIVE', x0 + 400, 910, 26, 'sans', 800, 'amber', alpha=clamp(sp), align='left')


def b74(c, t, dur, ctx):
    with cam(c, t, dur, (1.0, 1.06)):
        glow(c, 960, 500, 500, 'amber', 0.2)
        rrect(c, 760, 640, 400, 300, 10, MARBLED, 1)
        rrect(c, 720, 600, 480, 50, 10, MARBLE, 1)
        rrect(c, 720, 930, 480, 50, 10, MARBLE, 1)
        text(c, 'GEOGRAPHY', 960, 770, 50, 'black', 400, INK, alpha=prog(t, 0.2, 0.4), shadow=False)
        text(c, 'by Eratosthenes', 960, 830, 36, 'hand', 700, INK, alpha=prog(t, 0.4, 0.4), shadow=False)
        pt = P('cream', 0.4, stroke=3); pt.setPathEffect(skia.DashPathEffect.Make([14, 10], 0))
        c.drawRect(skia.Rect(820, 300, 1100, 590), pt)
        for k in range(5):
            ang = t * 0.6 + k * math.pi * 2 / 5
            x = 960 + math.cos(ang) * 420; y = 440 + math.sin(ang) * 180
            p = prog(t, 0.5 + k * 0.3, 0.5)
            text(c, '\u201C\u201D', x, y + 40, 120, 'serif', 400, 'cream', alpha=p * (0.4 + 0.3 * math.sin(t * 2 + k)))
            if k in (0, 2):
                tag(c, 'STRABO', x, y + 80, 28, 'amber', 'ink', p)
    big(c, '*LOST*', W / 2, 180, 120, 'cream', prog(t, 0.2, 0.4))
    tag(c, 'KNOWN ONLY THROUGH QUOTATIONS', W / 2, 1050, 40, 'cream', 'ink', prog(t, cue(ctx, dur, 'known only'), 0.4))


def decaying_scroll(c, x, y, w, h, d, a=1.0, seed=3):
    """d 0..1: fresh -> browned, holed, crumbling."""
    tint = lerp_col(PAPY, (120, 90, 54), d)
    sheet(c, x, y, w, h, a * (1 - clamp((d - 0.85) / 0.15)), 1, 5, seed=seed, write=1, tint=tint, size=26)
    r = rng(seed).random((12, 3))
    for k, (u, v, s) in enumerate(r):
        if k / 12 < (d - 0.3) / 0.6:
            circle(c, x + 40 + u * (w - 80), y + 30 + v * (h - 60), 14 + 40 * s * d, (8, 10, 12), a * (1 - clamp((d - 0.85) / 0.15)))
    if d > 0.75:
        for k in range(30):
            rr = rng(seed + k).random(2)
            circle(c, x + rr[0] * w, y + h + (d - 0.75) * 400 * rr[1], 5, tint, a * (1 - d) * 3)


def b75(c, t, dur, ctx):
    tp = cue(ctx, dur, 'Papyrus decays'); th = cue(ctx, dur, 'In a humid')
    with cam(c, t, dur, (1.0, 1.04)):
        t0 = 0.6; T0 = 3.2
        k = 0; tt = t - t0; per = T0
        while tt > per and k < 6:
            tt -= per; k += 1; per *= 0.7
        d = clamp(tt / per * 1.15)
        cp = clamp((tt / per - 0.6) / 0.4)
        decaying_scroll(c, 360, 300, 620, 420, d if t > t0 else 0, 1, seed=k + 3)
        if cp > 0:
            sheet(c, 1100, 300, 620, 420, 1, 1, 5, seed=k + 3, write=cp, size=26, glow_=0.25)
            hx = 1140 + (cp * 5 % 1) * 520; hy = 360 + int(cp * 5) * 70
            c.drawLine(hx, hy, hx + 60, hy - 120, P('cream', 1, stroke=6))
            c.drawLine(hx + 60, hy - 120, hx + 260, hy + 160, P((40, 28, 20), 1, stroke=46))
            arrow(c, 1000, 520, 1080, 520, 'amber', cp, 7, 1)
        for j in range(18):
            r = rng(j).random(3)
            yy = (r[1] * 900 + t * 80 * (0.5 + r[2])) % 1000
            circle(c, r[0] * W, yy, 4 + 4 * r[2], (140, 190, 210), 0.35 * prog(t, th, 0.6))
        tag(c, f'COPY #{k + 1}', 1410, 800, 36, 'amber', 'ink', 1 if cp > 0 else 0)
    big(c, 'PAPYRUS DECAYS', W / 2, 160, 90, 'cream', prog(t, tp, 0.4))
    tag(c, 'HUMID PORT CITY', 670, 830, 38, (140, 190, 210), 'ink', prog(t, th, 0.4))
    tag(c, 'RECOPY... OR LOSE IT', W / 2, 1010, 44, 'cream', 'ink', prog(t, cue(ctx, dur, 'or they crumbled'), 0.4), name='black', weight=400)


def b76(c, t, dur, ctx):
    n = 7; gapk = 5
    with cam(c, t, dur, (1.0, 1.04), ((40, 0), (-40, 0))):
        line(c, 120, 900, 1800, 900, 'muted', 0.6, 4)
        p = prog(t, 0.3, dur * 0.75, lin)
        pos = p * (n - 1)
        for k in range(n):
            x = 180 + k * 260
            if k == gapk:
                pt = P('muted', 0.5, stroke=4); pt.setPathEffect(skia.DashPathEffect.Make([12, 10], 0))
                c.drawOval(skia.Rect(x - 50, 560, x + 50, 900), pt)
                text(c, '?', x, 760, 80, 'serif', 400, 'muted', alpha=0.6)
                continue
            fig(c, x, 900, 300, SIL if k < gapk else (40, 60, 64), 1, kind='scholar' if k % 2 else 'hood', arm=-0.5 if abs(pos - k) < 0.6 else 0.6)
            text(c, ['200s BC', 'AD 1', 'AD 200', 'AD 400', 'AD 600', '', 'AD 1000'][k], x, 960, 30, 'sans', 700, 'muted')
        dropped = pos > gapk - 0.5
        if not dropped:
            sx = 180 + pos * 260 + 60; sy = 900 - 300 * 0.62
            roll(c, sx, sy, 120, 16, 1, 0, glow_=0.6)
        else:
            u = clamp((pos - (gapk - 0.5)) / 0.6)
            sx = 180 + (gapk - 0.5) * 260 + 60; sy = lerp(900 - 186, 880, ease_in(u))
            roll(c, sx, sy, 120, 16, 1, u * 1.2, glow_=0.6 * (1 - u), col=lerp_col(PAPY, (110, 100, 86), u))
    big(c, 'SOMEONE HAD TO CARE', W / 2, 180, 90, 'cream', prog(t, 0.3, 0.4))
    tag(c, 'GENERATION AFTER GENERATION', W / 2, 270, 36, 'amber', 'ink', prog(t, 0.8, 0.4))


def b77(c, t, dur, ctx):
    tg = cue(ctx, dur, 'Grenfell'); tm = cue(ctx, dur, 'dug into'); tp = cue(ctx, dur, 'and pulled out'); ts = cue(ctx, dur, 'including a lost')
    with cam(c, t, dur, (1.0, 1.06), ((0, 0), (-30, 0))):
        sky(c, (120, 180, 205), (240, 210, 160), 700)
        sun(c, 1650, 180, 60, 1)
        poly(c, [(-300, 760), (300, 700), (900, 720), (1500, 690), (2300, 730), (2300, 1400), (-300, 1400)], (214, 178, 120))
        pa = skia.Path(); pa.moveTo(400, 820); pa.quadTo(800, 380, 1260, 820); pa.close()
        c.drawPath(pa, P((190, 150, 96)))
        r = rng(77).random((50, 3))
        for k, (u, v, w_) in enumerate(r):
            x = 520 + u * 620; y = 560 + v * 250 + abs(x - 830) * 0.3
            if y < 820:
                rrect(c, x, y, 18 + w_ * 20, 10 + w_ * 8, 3, PAPYD, 0.7)
        sw = math.sin(t * 3)
        fig(c, 380, 840, 300, SIL, 1, kind='hat', held='shovel', arm=0.6 + 0.3 * sw)
        fig(c, 1330, 840, 300, SIL, 1, kind='hat', held='shovel', arm=0.6 - 0.3 * sw, face=-1)
        bp = prog(t, tp - 0.3, 0.6)
        for k in range(3):
            bx = 560 + k * 300; by_ = 940
            pa = skia.Path(); pa.moveTo(bx - 90, by_ - 100); pa.lineTo(bx + 90, by_ - 100); pa.lineTo(bx + 70, by_); pa.lineTo(bx - 70, by_); pa.close()
            c.drawPath(pa, P((150, 100, 50), bp))
            for j in range(9):
                rr = rng(k * 9 + j).random(3)
                c.save(); c.translate(bx - 70 + rr[0] * 140, by_ - 100 - rr[1] * 60 * bp); c.rotate(rr[2] * 60 - 30)
                rrect(c, -22, -12, 44, 24, 3, PAPY, bp)
                c.restore()
        sp = prog(t, ts - 0.2, 0.8, ease_out)
        if sp > 0:
            x, y = 860, lerp(840, 520, sp)
            glow(c, x, y, 220, 'amber', 0.7 * sp)
            c.save(); c.translate(x, y); c.rotate(-8 + math.sin(t * 2) * 3)
            poly(c, [(-80, -50), (60, -60), (90, -10), (70, 50), (-40, 60), (-90, 20)], (250, 226, 170), sp)
            for j in range(4):
                c.drawLine(-60, -30 + j * 22, 50 - j * 6, -32 + j * 22, P(INK, sp * 0.6, stroke=3))
            c.restore()
            tag(c, 'SAPPHO', x, y + 120, 54, INK, 'amber', sp, name='black', weight=400, bga=0.95)
    tag(c, 'OXYRHYNCHUS, EGYPT', 860, 120, 50, 'cream', 'ink', prog(t, tm - 0.3, 0.4), name='black', weight=400)
    tag(c, '1890s · GRENFELL & HUNT', 860, 200, 36, INK, 'cream', prog(t, tg - 0.2, 0.4), bga=0.85)
    text(c, 'ancient rubbish mounds', 830, 520, 34, 'hand', 700, INK, alpha=win(t, tm, ts - 0.2), shadow=False)


FINAL = [(-145, '145 BC', 'scholars scatter', 'scholars driven out'), (-48, '48 BC', 'harbor fire', 'by the harbor'),
         (272, '270s AD', 'Brucheion rubble', 'The royal quarter'), (391, '391 AD', 'Serapeum falls', 'The last great temple')]


def final_timeline(c, t, a=1.0, cues=(0.5, 1.0, 1.5, 2.0), lt=2.6, grey=0.0):
    X = lambda y: lerp(170, 1750, (y + 200) / 900)
    lc = lerp_col((255, 182, 39), (110, 116, 116), grey)
    if grey > 0:
        gx = lerp(170, 1750, grey)
        c.drawLine(170, 600, gx, 600, P(GREY, a, stroke=10))
        c.drawLine(gx, 600, 1750, 600, P('amber', a, stroke=10))
    else:
        c.drawLine(170, 600, 1750, 600, P('muted', a, stroke=6))
    for yr in (-200, 0, 200, 400, 600):
        c.drawLine(X(yr), 588, X(yr), 612, P('muted', a, stroke=3))
        text(c, yrs(yr) if yr else 'AD 1', X(yr), 660, 26, 'sans', 700, 'muted', alpha=a)
    for k, (yr, lab, note, _) in enumerate(FINAL):
        p = prog(t, cues[k], 0.5, back)
        if p <= 0:
            continue
        x = X(yr)
        g = clamp((grey * 1.6 - (x - 170) / 1580 * 1.2))
        col = lerp_col((255, 182, 39), (130, 134, 134), g)
        glow(c, x, 600, 80, col, 0.6 * a * clamp(p) * (1 - g))
        circle(c, x, 600, 20 * p, col, a)
        up = k % 2 == 0
        tag(c, lab, x, 520 if up else 740, 44, INK, col, a * clamp(p), name='black', weight=400, bga=0.95)
        text(c, note, x, 450 if up else 810, 32, 'sans', 700, 'cream', alpha=a * clamp(p))
    lp = prog(t, lt, 0.5)
    if lp > 0:
        x = X(642)
        circle(c, x, 600, 16, 'red', a * lp)
        cross(c, x, 600, 90, 'red', a * lp, lp)
        tag(c, '640s: LEGEND', x, 520, 40, 'cream', (150, 30, 24), a * lp, name='black', weight=400, bga=0.95)


def b78(c, t, dur, ctx):
    cues = [cue(ctx, dur, FINAL[k][3]) - 0.2 for k in range(4)]
    with cam(c, t, dur, (1.0, 1.04)):
        final_timeline(c, t, 1, cues, cues[3] + 1.6)
    big(c, 'A SLOW DEATH, *NOT ONE FIRE*', W / 2, 200, 76, 'cream', prog(t, cue(ctx, dur, 'The best evidence'), 0.4))


def b79(c, t, dur, ctx):
    tb = cue(ctx, dur, 'As Bagnall')
    gp = prog(t, 0.2, max(2.0, tb), lin)
    with cam(c, t, dur, (1.0, 1.04), ((0, -20), (0, -20))):
        final_timeline(c, 100, 1, (0, 0, 0, 0), 0, grey=gp)
    big(c, 'NOT ONE FIRE.', W / 2, 170, 100, 'cream', prog(t, 0.4, 0.4))
    big(c, '*CENTURIES OF NEGLECT.*', W / 2, 290, 90, 'cream', prog(t, 1.2, 0.4))
    qa = prog(t, tb, 0.5)
    rrect(c, 260, 860, 1400, 170, 22, 'ink', 0.85 * qa)
    text(c, '\u201CThe destruction simply is not important.\u201D', W / 2, 945, 54, 'serif', 400, 'cream', alpha=qa, reveal=prog(t, tb + 0.4, 1.4))
    text(c, '\u2014 Roger Bagnall', W / 2, 1005, 30, 'sans', 700, 'muted', alpha=prog(t, tb + 1.2, 0.4))


def modern_skyline(c, by, a=1.0, t=0, seed=80):
    r = rng(seed); x = -400
    while x < W + 400:
        w = 80 + r.random() * 140; h = 200 + r.random() * 500
        c.drawRect(skia.Rect(x, by - h, x + w, by), P((20, 40, 52), a))
        for row in range(int(h / 40)):
            for col_ in range(int(w / 30)):
                if r.random() < 0.3:
                    c.drawRect(skia.Rect(x + 8 + col_ * 30, by - h + 14 + row * 40, x + 22 + col_ * 30, by - h + 32 + row * 40), P((255, 210, 120), a * 0.6))
        x += w + 10


def b80(c, t, dur, ctx):
    t1 = cue(ctx, dur, 'They die when'); t2 = cue(ctx, dur, "The Library of Alexandria wasn't"); t3 = cue(ctx, dur, 'And that can')
    a1 = 1 - prog(t, t1, 0.6)
    if a1 > 0:
        with cam(c, t, t1 + 0.6, (1.15, 1.0)):
            sky(c, (10, 24, 36), (60, 70, 80), 760, a1)
            stars(c, t, 0.6 * a1, 60, 500)
            c.drawRect(skia.Rect(-300, 760, W + 300, H + 300), P((70, 70, 66), a1))
            for x in (700, 860, 1060, 1220):
                c.drawRect(skia.Rect(x - 30, 620 + (x % 5) * 20, x + 30, 760), P((130, 126, 116), a1))
            text(c, 'the empty site', W / 2, 900, 40, 'serif', 400, 'muted', alpha=a1)
    a2 = win(t, t1, t3, 0.6)
    if a2 > 0:
        with cam(c, t - t1, t3 - t1, (1.12, 1.0)):
            sky(c, (8, 18, 30), (40, 60, 80), 900, a2)
            modern_skyline(c, 900, a2, t)
            c.drawRect(skia.Rect(-300, 900, W + 300, H + 300), P((10, 20, 26), a2))
        big(c, 'FORGOTTEN OVER *CENTURIES*', W / 2, 180, 80, 'cream', a2 * prog(t, t2, 0.4))
    a3 = prog(t, t3 - 0.3, 0.6)
    if a3 > 0:
        with cam(c, t - t3, dur - t3, (1.0, 1.06)):
            c.drawRect(skia.Rect(-300, -300, W + 300, H + 300), P((12, 22, 26), a3))
            steady = prog(t, t3 + 1.2, 1.0)
            fl = lerp(0.2 + 0.8 * (math.sin(t * 23) > 0.2) * (0.6 + 0.4 * math.sin(t * 7)), 1.0, steady)
            glow(c, 1300, 300, 700, 'amber', 0.45 * fl * a3)
            # bookshelf
            rrect(c, 560, 260, 640, 760, 10, WOODD, a3, shadow=True)
            r = rng(8)
            for row in range(4):
                y = 290 + row * 180
                c.drawRect(skia.Rect(580, y + 150, 1180, y + 166), P(WOOD, a3))
                x = 590
                while x < 1160:
                    w = 22 + r.random() * 30; h = 100 + r.random() * 45
                    col = [(150, 60, 50), (60, 90, 120), (60, 110, 80), (200, 160, 80), (110, 70, 120)][int(r.random() * 5)]
                    c.drawRect(skia.Rect(x, y + 150 - h, x + w - 3, y + 150), P(lerp_col((30, 30, 30), col, fl * 0.7 + 0.3), a3))
                    x += w
            # lamp
            c.drawLine(1300, 1000, 1300, 380, P((40, 40, 40), a3, stroke=10))
            poly(c, [(1220, 380), (1380, 380), (1340, 290), (1260, 290)], (60, 60, 60), a3)
            circle(c, 1300, 392, 22, lerp_col((80, 80, 70), (255, 230, 160), fl), a3)
        big(c, 'IT CAN HAPPEN *ANYWHERE*', W / 2, 160, 76, 'cream', a3 * prog(t, t3 + 0.3, 0.4))


def b81(c, t, dur, ctx):
    rp = prog(t, 0.3, 1.2, ease_io)
    with cam(c, t, dur, (1.0, 1.04)):
        if rp < 1:
            sheet(c, 360, 380, 1200, 300, 1 - rp * 0.3, 1 - rp, 4, seed=81, write=1, size=30)
        else:
            roll(c, 960 - 600 + 30, 530, 60, 160, 1 - prog(t, 1.6, 0.4), math.pi / 2)
        lp = prog(t, 1.5, 0.8)
        if lp > 0:
            eureka_logo(c, W / 2, 560, 1.2, lp, t)
            text(c, 'More mysteries where the real story beats the legend', W / 2, 760, 40, 'sans', 600, 'muted', alpha=prog(t, 2.2, 0.5))


# =====================================================================================
# chapter cards, outro, thumbnail
# =====================================================================================
def chapter_card(c, t, dur, number, title_):
    a = fade_io(t, dur, 0.2, 0.3)
    text(c, f'{number:02d}', W / 2, 700, 520, 'black', 400, 'amber', alpha=a * 0.07 * prog(t, 0.0, 0.6), shadow=False)
    pr = prog(t, 0.1, 0.7)
    sp = back(prog(t, 0.0, 0.5))
    glow(c, W / 2, 320, 150, 'amber', 0.4 * a)
    c.save(); c.translate(W / 2, 330); c.scale(max(0.01, sp), max(0.01, sp))
    roll(c, 0, 0, 260, 34, a, -0.12)
    c.restore()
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
    for k in range(6):
        x = 160 + k * 320 + math.sin(t * 0.5 + k) * 20
        roll(c, x, 1040, 180, 20, a * 0.18, 0.1 * math.sin(t * 0.3 + k))


def thumbnail(c):
    TW, TH = 1280, 720
    p = skia.Paint()
    p.setShader(skia.GradientShader.MakeRadial((860, 380), 900, [C((26, 90, 88)), C((4, 20, 24))]))
    c.drawRect(skia.Rect(0, 0, TW, TH), p)
    # faint suspect lineup behind the building
    for k, kind in enumerate(['helmet', 'mitre', 'laurel', 'turban']):
        x = 800 + k * 130
        fig(c, x, 430, 330, (16, 56, 60), 1, kind=kind, staff='crook' if kind == 'mitre' else None,
            cloak=(60, 40, 40) if kind == 'helmet' else None, accent=(40, 90, 90))
        text(c, '?', x + 4, 112, 84, 'black', 400, 'amber', alpha=0.9, shadow=True)
    glow(c, 880, 470, 520, 'amber', 0.5)
    facade(c, 880, 690, 560, 1, (240, 212, 150), 7, 1.0, 0.0, 0)
    c.drawRect(skia.Rect(0, 688, TW, TH), P((6, 22, 26)))
    # foreground scroll crumbling into dust (not burning)
    c.save(); c.translate(250, 590); c.rotate(-10)
    rrect(c, -230, -48, 330, 96, 46, (236, 214, 160))
    c.drawOval(skia.Rect(-250, -48, -190, 48), P((200, 172, 120)))
    for k in range(3):
        c.drawOval(skia.Rect(-242 + k * 6, -38 + k * 10, -198 - k * 6, 38 - k * 10), P((150, 120, 80), 1, stroke=3))
    r = rng(5).random((90, 3))
    for k, (u, v, s) in enumerate(r):
        x = 90 + u ** 0.7 * 300; y = -44 + v * 88 - u * 60 + math.sin(k) * 10 * u
        sz = (1 - u) * 16 + 3
        if u < 0.15:
            rrect(c, x - sz, y - sz * 0.7, sz * 2, sz * 1.4, 2, (236, 214, 160))
        else:
            circle(c, x, y, sz * 0.5 * (0.5 + s), lerp_col((236, 214, 160), (180, 150, 100), u), 1 - u * 0.6)
    c.restore()
    # text
    f = font('black', 132, 400)
    for s, col, y in (('NOT ONE', 'white', 150), ('FIRE', 'amber', 290)):
        c.drawString(s, 40 + 7, y + 9, f, P('black', 0.7, blur=8))
        c.drawString(s, 40, y, f, P('black', 1, stroke=16))
        c.drawString(s, 40, y, f, P(col))


# @@BEATS
VIS = {i: globals()[f'b{i}'] for i in range(82) if f'b{i}' in globals()}
