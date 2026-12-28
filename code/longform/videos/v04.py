"""Video 4: Dyatlov Pass: Why Nine Hikers Cut Their Way Out of Their Tent (The Eureka Archive)."""
from lf import *
import numpy as np

DEFAULT_STYLE = 'night'
MOOD = 'mystery'
STYLE = {}

# =====================================================================================
# timing / camera helpers (from v01 / v03)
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


_RNGC = {}
def rng(seed):
    return np.random.default_rng(seed)


def rnd(seed, shape):
    """Cached random array (fast per frame)."""
    k = (seed, shape)
    if k not in _RNGC:
        _RNGC[k] = np.random.default_rng(seed).random(shape)
    return _RNGC[k]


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


def heading(pts, p):
    a_ = mover(pts, max(0, p - 0.01)); b_ = mover(pts, min(1, p + 0.01))
    return math.atan2(b_[1] - a_[1], b_[0] - a_[0])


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
        elif side == 'up':
            tag(c, label, x, y - 40, size, 'cream', 'ink', a * clamp(pr))
        else:
            tag(c, label, x, y + 40 + size * 0.7, size, 'cream', 'ink', a * clamp(pr))


def headline(c, s, y, t, t0=0.0, size=84, color='cream', a=1.0, name='black', maxw=1700):
    """Slam-in kinetic headline (black font)."""
    sc, al = slam(t, t0)
    if al <= 0:
        return
    c.save(); c.translate(W / 2, y); c.scale(sc, sc)
    text(c, s, 0, 0, size, name, 400, color, alpha=al * a, maxw=maxw)
    c.restore()


def kick(c, s, y, t, a=1.0, color='amber', size=32):
    text(c, s, W / 2, y, size, 'sans', 800, color, alpha=a * prog(t, 0.05, 0.5), upper=True, track=4, shadow=True)


# =====================================================================================
# palette
# =====================================================================================
SNOW = (226, 236, 242)
SNOW2 = (178, 204, 218)
SNOW3 = (122, 156, 176)
SNOWD = (72, 104, 124)
ICE = (150, 200, 225)
PINE = (16, 48, 52)
PINE2 = (26, 68, 70)
CEDARC = (12, 36, 38)
ROCK = (54, 60, 68)
ROCKD = (34, 38, 46)
WEAKC = (220, 176, 104)
NIGHT1 = (6, 16, 28)
NIGHT2 = (24, 58, 74)
TENTC = (255, 182, 39)
TENTD = (176, 112, 22)
INKC = (12, 24, 30)
WOOD = (130, 88, 52)
WOODD = (88, 58, 34)
PAPERC = (236, 224, 196)
INKP = (40, 34, 30)
RADC = (150, 230, 90)
MED = (120, 200, 220)


# =====================================================================================
# scenery
# =====================================================================================
def sky(c, top=NIGHT1, bot=NIGHT2, horizon=760, a=1.0, y0=-600):
    p = skia.Paint()
    p.setShader(skia.GradientShader.MakeLinear([(0, y0), (0, horizon)], [C(top, a), C(bot, a)]))
    c.drawRect(skia.Rect(-800, y0, W + 800, horizon + 2), p)


def stars(c, t, a=1.0, n=110, ymax=700, seed=5, x0=-200, x1=W + 200):
    r = rnd(seed, (n, 3))
    for i in range(n):
        x, y, s = r[i]
        tw_ = 0.5 + 0.5 * math.sin(t * (1 + s * 2) + i)
        circle(c, lerp(x0, x1, x), y * ymax, 0.8 + 2.2 * s * s, 'cream', a * (0.2 + 0.7 * tw_ * s))


def moon(c, x, y, r=46, a=1.0):
    glow(c, x, y, r * 6, (170, 210, 230), 0.22 * a)
    glow(c, x, y, r * 2.2, (200, 230, 240), 0.35 * a)
    circle(c, x, y, r, (232, 240, 236), a)
    circle(c, x + r * 0.3, y - r * 0.15, r * 0.22, (205, 215, 214), a * 0.6)
    circle(c, x - r * 0.35, y + r * 0.3, r * 0.14, (205, 215, 214), a * 0.6)


def ridge(c, y, amp, col, a=1.0, seed=0, x0=-800, x1=W + 800, step=30, light=None):
    """Rolling snowy ridge silhouette (filled to the bottom)."""
    r = rnd(seed + 900, (4,))
    def yy(x):
        return (y - amp * (0.55 * math.sin(x * 0.0021 + r[0] * 6) + 0.3 * math.sin(x * 0.0047 + r[1] * 6)
                           + 0.15 * math.sin(x * 0.011 + r[2] * 6)))
    pts = [(x, yy(x)) for x in range(int(x0), int(x1) + step, step)]
    poly(c, pts + [(x1, H + 900), (x0, H + 900)], col, a)
    if light:
        c.drawPath(path(pts, close=False), P(light, a * 0.6, stroke=3))
    return yy


def wind_streaks(c, t, a=1.0, y0=100, y1=900, n=26, speed=900, seed=11, col='cream', length=220, dirx=1):
    r = rnd(seed, (n, 4))
    for i in range(n):
        x, y, s, ph = r[i]
        L = length * (0.5 + s)
        xx = ((x * (W + 1200) + t * speed * (0.6 + s) * dirx) % (W + 1200)) - 600
        yy = lerp(y0, y1, y) + math.sin(t * 2 + ph * 6) * 6
        p = P(col, a * (0.08 + 0.14 * s), stroke=1.5 + 2 * s)
        c.drawLine(xx, yy, xx + L * dirx, yy - 4, p)


def blowing_snow(c, t, a=1.0, n=140, wind=260, fall=60, seed=3, x0=-100, x1=W + 100, y0=-60, y1=H + 60, size=1.0):
    r = rnd(seed, (n, 3))
    span = x1 - x0; hspan = y1 - y0
    for i in range(n):
        x, y, s = r[i]
        xx = x0 + (x * span + t * wind * (0.5 + s)) % span
        yy = y0 + (y * hspan + t * fall * (0.6 + s) + 20 * math.sin(t * 1.5 + i)) % hspan
        circle(c, xx, yy, (1.2 + 2.8 * s) * size, 'white', a * (0.3 + 0.6 * s))


def pine(c, x, y, h, col=PINE, a=1.0, snow=0.0):
    w = h * 0.42
    c.drawRect(skia.Rect(x - h * 0.03, y - h * 0.15, x + h * 0.03, y), P(WOODD, a))
    for k in range(3):
        yb = y - h * 0.12 - k * h * 0.26; ww = w * (1 - k * 0.26)
        poly(c, [(x - ww, yb), (x, yb - h * 0.42), (x + ww, yb)], col, a)
        if snow:
            poly(c, [(x - ww * 0.35, yb - h * 0.27), (x, yb - h * 0.42), (x + ww * 0.35, yb - h * 0.27)], SNOW, a * snow)


def forest(c, x0, x1, y, h=120, n=14, seed=4, col=PINE, a=1.0, snow=0.5):
    r = rnd(seed, (n, 3))
    for i in range(n):
        x = lerp(x0, x1, (i + r[i][0] * 0.6) / n)
        pine(c, x, y + r[i][1] * 18, h * (0.7 + 0.5 * r[i][2]), col, a, snow)


def cedar(c, x, y, h=520, a=1.0, col=CEDARC, stubs=0.0, glow_stubs=0.0, snow=0.6):
    """A tall Siberian cedar: thick trunk, layered dark branches; stubs = broken branch stubs on the lower trunk."""
    tw_ = h * 0.05
    poly(c, [(x - tw_, y), (x - tw_ * 0.5, y - h * 0.95), (x + tw_ * 0.5, y - h * 0.95), (x + tw_, y)], (40, 30, 26), a)
    for k in range(7):
        yb = y - h * 0.38 - k * h * 0.09; ww = h * (0.36 - k * 0.04)
        pa = skia.Path(); pa.moveTo(x - ww, yb)
        pa.quadTo(x - ww * 0.4, yb - h * 0.13, x, yb - h * 0.16); pa.quadTo(x + ww * 0.4, yb - h * 0.13, x + ww, yb)
        pa.quadTo(x, yb - h * 0.03, x - ww, yb); pa.close()
        c.drawPath(pa, P(shade(col, 1 + 0.12 * (k % 2)), a))
        if snow:
            c.drawLine(x - ww * 0.6, yb - h * 0.06, x - ww * 0.15, yb - h * 0.13, P(SNOW, a * snow * 0.7, stroke=h * 0.012))
    # broken stubs on the lower trunk (up to ~5 m)
    if stubs > 0:
        for k in range(6):
            yy = y - h * 0.1 - k * h * 0.045; side = 1 if k % 2 else -1
            L = h * 0.05
            col_ = lerp_col((90, 70, 50), 'amber', glow_stubs)
            c.drawLine(x + side * tw_ * 0.7, yy, x + side * (tw_ + L), yy - L * 0.35, P(col_, a * stubs, stroke=h * 0.014))
            if glow_stubs > 0:
                glow(c, x + side * (tw_ + L), yy - L * 0.35, h * 0.05, 'amber', 0.6 * a * glow_stubs * stubs)


def campfire(c, x, y, s=1.0, t=0, a=1.0, lit=1.0):
    for k in (-1, 1):
        c.save(); c.translate(x, y); c.rotate(k * 18)
        rrect(c, -46 * s, -8 * s, 92 * s, 16 * s, 8 * s, (60, 40, 30), a)
        c.restore()
    if lit > 0:
        glow(c, x, y - 30 * s, 160 * s, 'amber', 0.35 * a * lit)
        flame(c, x, y - 4 * s, 46 * s * lit, t, a * lit)
    else:
        for k in range(5):
            circle(c, x - 30 * s + k * 15 * s, y - 6 * s, 6 * s, (30, 26, 24), a)


def candle(c, x, y, s=1.0, t=0, a=1.0):
    rrect(c, x - 9 * s, y - 40 * s, 18 * s, 40 * s, 3 * s, (238, 228, 206), a)
    fl = 1 + 0.08 * math.sin(t * 11 + x)
    glow(c, x, y - 52 * s, 46 * s * fl, 'amber', 0.45 * a)
    pa = skia.Path(); pa.moveTo(x, y - 40 * s)
    pa.cubicTo(x - 7 * s, y - 46 * s, x - 3 * s, y - 58 * s * fl, x + math.sin(t * 7) * 1.5 * s, y - 64 * s * fl)
    pa.cubicTo(x + 3 * s, y - 58 * s * fl, x + 7 * s, y - 46 * s, x, y - 40 * s)
    c.drawPath(pa, P('amber', a)); circle(c, x, y - 47 * s, 3 * s, (255, 240, 200), a)


def skier(c, x, y, h=120, t=None, col='cream', a=1.0, d=1, pack=True, poles=True, lean=0.25, skis=True):
    """Skier silhouette standing on (x, y), facing direction d (+1 right, -1 left)."""
    sw = math.sin(t * 4) * 0.4 if t is not None else 0
    hr = h * 0.1; leg = h * 0.42; body = h * 0.36
    hip = (x, y - leg)
    neck = (x + d * body * math.sin(lean), hip[1] - body * math.cos(lean))
    pw = P(col, a, stroke=h * 0.075)
    f1 = (x + d * math.sin(sw) * leg * 0.55, y); f2 = (x - d * math.sin(sw) * leg * 0.55, y)
    c.drawLine(*hip, *f1, pw); c.drawLine(*hip, *f2, pw)
    c.drawLine(*hip, *neck, pw)
    circle(c, neck[0] + d * hr * 0.3, neck[1] - hr * 1.05, hr, col, a)
    if pack:
        bx = neck[0] - d * h * 0.09; by = neck[1] + body * 0.2
        rrect(c, bx - h * 0.08, by - h * 0.06, h * 0.16, h * 0.26, h * 0.04, col, a)
    if poles:
        sh = (neck[0], neck[1] + body * 0.15)
        for k, ph in enumerate((sw, -sw)):
            hx = sh[0] + d * h * (0.18 + 0.1 * ph); hy = sh[1] + body * 0.55
            c.drawLine(*sh, hx, hy, P(col, a, stroke=h * 0.055))
            c.drawLine(hx, hy, hx - d * h * 0.18, y + 2, P(col, a * 0.85, stroke=h * 0.02))
    if skis:
        for fx, fy in (f1, f2):
            c.drawLine(fx - h * 0.28, fy + 2, fx + h * 0.32, fy + 2 - d * 0, P(col, a, stroke=h * 0.035))
            c.drawLine(fx + d * h * 0.32, fy + 2, fx + d * h * 0.38, fy - h * 0.03, P(col, a, stroke=h * 0.03))


def silhouette(c, x, y, h=200, col='cream', a=1.0, fill=True, w=1.0):
    """A simple standing figure (rounded body + head). fill=False draws only an outline."""
    hr = h * 0.12
    bw = h * 0.3 * w
    pa = skia.Path()
    pa.addRRect(skia.RRect.MakeRectXY(skia.Rect(x - bw / 2, y - h * 0.74, x + bw / 2, y), bw * 0.45, bw * 0.45))
    pa.addCircle(x, y - h * 0.74 - hr * 1.15, hr)
    if fill:
        c.drawPath(pa, P(col, a))
    else:
        c.drawPath(pa, P(col, a, stroke=max(2, h * 0.02)))


# =====================================================================================
# the tent
# =====================================================================================
def tent_side(c, x, y, w=420, h=130, a=1.0, col=TENTC, sag=0.0, snow=0.0, cut=0.0, glow_in=0.0, outline=False,
              cut_col='ink', t=0, guys=True, interior=False):
    """Long ridge tent seen from the side, standing on y. sag = collapsed middle, snow = snow over the lower part,
    cut = 0..1 progress of a slash across the side wall."""
    sag = clamp(sag)
    ridge_y = y - h * (1 - 0.4 * sag)
    mid = ridge_y + h * 0.3 * sag
    pts = [(x - w / 2, y), (x - w / 2 + h * 0.25, ridge_y), (x - w * 0.1, lerp(ridge_y, mid, 0.8)), (x + w * 0.12, mid),
           (x + w / 2 - h * 0.25, lerp(ridge_y, mid, 0.3)), (x + w / 2, y)]
    if glow_in:
        glow(c, x, y - h * 0.4, w * 0.7, 'amber', 0.35 * glow_in * a)
    if outline:
        poly(c, pts, shade(col, 0.25), a * 0.9, stroke=(col, 6))
    else:
        poly(c, pts, col, a)
        poly(c, [(x - w / 2, y), pts[1], pts[2], pts[3], pts[4], (x + w / 2, y), (x + w / 2, y), (x - w / 2, y)],
             shade(col, 0.82), a * 0.35)
        c.drawPath(path(pts[1:5], close=False), P(shade(col, 1.2), a, stroke=4))
    # end poles
    for px in (x - w / 2 + h * 0.25, x + w / 2 - h * 0.25):
        c.drawLine(px, ridge_y - 18, px, ridge_y + 4, P(WOODD, a, stroke=6))
    if guys:
        c.drawLine(x - w / 2 + h * 0.25, ridge_y - 14, x - w / 2 - h * 0.5, y, P('cream', a * 0.45, stroke=2))
        c.drawLine(x + w / 2 - h * 0.25, ridge_y - 14, x + w / 2 + h * 0.5, y, P('cream', a * 0.45, stroke=2))
    if snow > 0:
        sp = [(x - w / 2 - 60, y + 4)]
        for k in range(11):
            fx = k / 10
            sp.append((x - w / 2 - 40 + fx * (w + 80), y - h * snow * (0.55 + 0.25 * math.sin(fx * 9 + 1))))
        sp.append((x + w / 2 + 60, y + 4))
        poly(c, sp, SNOW, a)
        c.drawPath(path(sp[1:-1], close=False), P(SNOW2, a * 0.8, stroke=3))
    if cut > 0:
        p1 = (x - w * 0.18, ridge_y + h * 0.3 + h * 0.2 * sag); p2 = (x + w * 0.16, y - h * 0.18)
        e = (lerp(p1[0], p2[0], cut), lerp(p1[1], p2[1], cut))
        poly(c, [p1, (lerp(p1[0], e[0], 0.5) + 10, lerp(p1[1], e[1], 0.5) - 12), e, (lerp(p1[0], e[0], 0.5) - 8, lerp(p1[1], e[1], 0.5) + 10)],
             'ink', a)
        c.drawLine(*p1, *e, P(cut_col if cut_col != 'ink' else (30, 18, 8), a, stroke=5))


def tent_top(c, x, y, w=120, h=46, a=1.0, ang=0, col=TENTC, cut=0.0):
    """Tent seen from above (rectangle with a ridge line)."""
    c.save(); c.translate(x, y); c.rotate(28)
    c.drawRect(skia.Rect(-w / 2 + 8, -h / 2 + 12, w / 2 + 8, h / 2 + 12), P('black', a * 0.3, blur=8))
    poly(c, [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, 0), (-w / 2, 0)], shade(col, 1.12), a)
    poly(c, [(-w / 2, 0), (w / 2, 0), (w / 2, h / 2), (-w / 2, h / 2)], shade(col, 0.72), a)
    c.drawLine(-w / 2 - 6, 0, w / 2 + 6, 0, P(WOODD, a, stroke=5))
    for d in (-1, 1):
        circle(c, d * (w / 2 + 8), 0, 5, WOODD, a)
    if cut > 0:
        line(c, -w * 0.25, h / 2 - 2, w * 0.2, h / 2 - 2, (30, 18, 8), a, 7, cut)
    c.restore()


# =====================================================================================
# footprints
# =====================================================================================
def footprint(c, x, y, ang, kind='bare', s=1.0, col=SNOWD, a=1.0):
    c.save(); c.translate(x, y); c.rotate(math.degrees(ang) + 90); c.scale(s, s)
    if kind == 'boot':
        rrect(c, -9, -16, 18, 22, 8, col, a); rrect(c, -8, 9, 16, 11, 5, col, a)
    elif kind == 'sock':
        c.drawOval(skia.Rect(-9, -17, 9, 17), P(col, a))
    else:
        c.drawOval(skia.Rect(-8, -11, 8, 17), P(col, a))
        for k, (dx, r) in enumerate(((-6, 3.4), (-1.5, 2.8), (2.5, 2.5), (6, 2.2))):
            circle(c, dx, -15 - (1.5 if k == 1 else 0), r, col, a)
    c.restore()


def trail(c, pts, p, a=1.0, kinds=('bare', 'sock', 'boot'), s=1.0, col=SNOWD, spacing=34, lanes=3, fade_from=None, lane_gap=26, seed=8):
    """Several parallel lines of footprints following pts, revealed up to progress p (0..1).
    fade_from = fraction after which prints fade out (tracks fading)."""
    seg = [math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
    tot = sum(seg); n = int(tot / spacing)
    r = rnd(seed, (n + 1, lanes))
    for k in range(n):
        f = k / n
        if f > p:
            break
        x, y = mover(pts, f); hd = heading(pts, f)
        nx, ny = -math.sin(hd), math.cos(hd)
        fa = 1.0
        if fade_from is not None and f > fade_from:
            fa = clamp(1 - (f - fade_from) / max(0.01, 1 - fade_from)) ** 0.7
            if k % 2:
                fa *= 0.4
        for ln in range(lanes):
            off = (ln - (lanes - 1) / 2) * lane_gap + (6 if k % 2 else -6) + (r[k][ln] - 0.5) * 8
            kind = kinds[(ln + k // 7) % len(kinds)]
            footprint(c, x + nx * off, y + ny * off, hd, kind, s, col, a * fa * clamp((p - f) * n * 0.5 + 0.3))


# =====================================================================================
# CROSS-SECTION OF THE SLOPE (the notch, the drift, the slab)
# =====================================================================================
TANA = math.tan(math.radians(24))
COS24, SIN24 = math.cos(math.radians(24)), math.sin(math.radians(24))
NX0, NX1, CRX = 880, 1140, 1560


def g_y(x):
    return 700 - (x - 960) * TANA


def wk_y(x):
    return g_y(x) - 26


def sf_y(x):
    return g_y(x) - 176


FLOOR = wk_y(NX1) - 8


def drift_h(x, drift):
    if drift <= 0:
        return 0.0
    return drift * 78 * math.exp(-((x - 1330) / 250) ** 2) + drift * 16 * clamp((x - NX1) / 400) * clamp((2100 - x) / 300)


def top_y(x, dig, drift):
    y = sf_y(x)
    if NX0 <= x <= NX1:
        y = lerp(y, FLOOR, dig)
    elif NX0 - 40 < x < NX0:
        y = lerp(y, lerp(sf_y(x), FLOOR, (x - (NX0 - 40)) / 40), dig)
    if x > NX1:
        y -= drift_h(x, drift)
    return y


def xsec(c, t, a=1.0, dig=1.0, tent=1.0, wind=0.0, drift=0.0, crack=0.0, slide=0.0, weak_hl=0.0, notch_glow=0.0,
         tent_glow=0.0, cut=0.0, interior=0.0, skis_glow=0.0, cover=0.0, wind_dir=-1, x0=-900, x1=2900, particles=0.0,
         impact=0.0, strata=True, sleepers=1.0, load_glow=0.0):
    """Side cross-section of the snowy slope at the campsite (uphill = right)."""
    xs = list(range(x0, x1 + 1, 40))
    # rock / ground
    gp = [(x, g_y(x)) for x in xs]
    poly(c, gp + [(x1, g_y(x0) + 1400), (x0, g_y(x0) + 1400)], ROCK, a)
    for k in range(1, 5):
        c.drawPath(path([(x, g_y(x) + k * 70 + 14 * math.sin(x * 0.01 + k)) for x in xs], close=False), P(ROCKD, a * 0.7, stroke=5))
    c.drawPath(path(gp, close=False), P(ROCKD, a, stroke=4))
    # weak layer (sugary depth hoar)
    wpts = [(x, wk_y(x)) for x in xs]
    wc = lerp_col(SNOW3, WEAKC, weak_hl)
    poly(c, wpts + gp[::-1], wc, a)
    if weak_hl > 0:
        r = rnd(41, (260, 2))
        for i in range(260):
            x = lerp(x0 + 600, x1 - 600, r[i][0]); y = lerp(wk_y(x) + 5, g_y(x) - 5, r[i][1])
            circle(c, x, y, 4.5, (250, 214, 150), a * weak_hl * 0.9)
            circle(c, x - 1.5, y - 1.5, 1.6, 'white', a * weak_hl * 0.6)

    def slab_poly(xa, xb, step=20):
        top = [(x, top_y(x, dig, drift)) for x in list(range(int(xa), int(xb), step)) + [xb]]
        bot = [(x, wk_y(x)) for x in [xb] + list(range(int(xb) - step, int(xa), -step)) + [xa]]
        return top + bot

    def draw_slab(pts, ox=0, oy=0, rot=0, piv=(0, 0)):
        c.save()
        if ox or oy or rot:
            c.translate(ox, oy); c.translate(*piv); c.rotate(rot); c.translate(-piv[0], -piv[1])
        poly(c, pts, SNOW, a)
        c.restore()

    moving = slide > 0 or crack > 0
    left = slab_poly(x0, NX1)
    right = slab_poly(CRX if moving else NX1, x1)
    draw_slab(left)
    draw_slab(right)
    # drift tint (fresh wind-blown snow)
    if drift > 0:
        dp = [(x, top_y(x, dig, drift)) for x in range(NX1, 2160, 20)] + [(x, sf_y(x)) for x in range(2140, NX1 - 20, -20)]
        poly(c, dp, (246, 250, 255), a)
        if load_glow:
            poly(c, dp, 'amber', a * 0.45 * load_glow)
    if strata:
        for k, (frac, al) in enumerate(((0.35, 0.5), (0.62, 0.4), (0.85, 0.35))):
            pts = []
            for x in range(x0, x1, 40):
                if (NX0 - 40) < x < NX1 + 1 and dig > 0:
                    ty = top_y(x, dig, 0); yy = lerp(wk_y(x), sf_y(x), frac)
                    if yy < ty + 4:
                        if len(pts) > 1:
                            c.drawPath(path(pts, close=False), P(SNOW2, a * al, stroke=3))
                        pts = []; continue
                if moving and NX1 < x < CRX:
                    if len(pts) > 1:
                        c.drawPath(path(pts, close=False), P(SNOW2, a * al, stroke=3))
                    pts = []; continue
                pts.append((x, lerp(wk_y(x), sf_y(x), frac)))
            if len(pts) > 1:
                c.drawPath(path(pts, close=False), P(SNOW2, a * al, stroke=3))
    # surface rim
    c.drawPath(path([(x, top_y(x, dig, drift)) for x in range(x0, NX0 - 40, 40)], close=False), P('white', a * 0.8, stroke=3))
    # notch glow
    if notch_glow > 0:
        npts = [(NX0 - 40, sf_y(NX0 - 40)), (NX0, FLOOR), (NX1, FLOOR), (NX1, top_y(NX1 + 1, dig, drift))]
        c.drawPath(path(npts, close=False), P('amber', a * notch_glow, stroke=9))
        glow(c, (NX0 + NX1) / 2, FLOOR - 60, 260, 'amber', 0.25 * a * notch_glow)
    # tent on the platform
    tx = (NX0 + NX1) / 2 - 6
    if tent > 0:
        ty = FLOOR + 40 * (1 - ease_out(tent))
        ta = a * clamp(tent * 2)
        if interior > 0:
            glow(c, tx, ty - 50, 220, 'amber', 0.35 * ta * interior)
            tent_side(c, tx, ty, 210, 78, ta, sag=slide * 0.9, outline=True, guys=False, cut=cut)
            # skis on the floor + bedding + sleepers
            for k in range(2):
                c.drawLine(tx - 96, ty - 4 - k * 6, tx + 96, ty - 4 - k * 6, P(lerp_col((150, 110, 70), 'amber', skis_glow), ta * interior, stroke=5))
            if skis_glow:
                glow(c, tx, ty - 6, 140, 'amber', 0.4 * ta * skis_glow)
            c.drawRect(skia.Rect(tx - 92, ty - 17, tx + 92, ty - 12), P((120, 90, 70), ta * interior))
            for k in range(4):
                sx = tx - 66 + k * 44
                c.drawOval(skia.Rect(sx - 20, ty - 34 + slide * 6, sx + 20, ty - 16), P('cream', ta * interior * sleepers * 0.9))
        else:
            if tent_glow:
                glow(c, tx, ty - 40, 240, 'amber', 0.45 * ta * tent_glow)
            tent_side(c, tx, ty, 210, 78, ta, sag=slide * 0.9, guys=False, cut=cut, glow_in=tent_glow)
    # moving slab (between the cut wall and the crack)
    if moving or True:
        mid = slab_poly(NX1, CRX)
        s = ease_in(clamp(slide))
        dd = 150 * s
        ox = -COS24 * dd; oy = SIN24 * dd
        draw_slab(mid, ox, oy, -2 * s, (NX1, FLOOR))
        if strata and moving:
            for frac in (0.35, 0.62, 0.85):
                pts = [(x + ox, lerp(wk_y(x), sf_y(x), frac) + oy) for x in range(NX1, CRX + 1, 40)]
                c.drawPath(path(pts, close=False), P(SNOW2, a * 0.45, stroke=3))
        if load_glow and not moving:
            pass
    # crack
    if crack > 0:
        cp = [(CRX, top_y(CRX, dig, drift)), (CRX - 10, lerp(top_y(CRX, dig, drift), wk_y(CRX), 0.3)), (CRX + 8, lerp(top_y(CRX, dig, drift), wk_y(CRX), 0.6)),
              (CRX - 4, wk_y(CRX))]
        pp = clamp(crack * 1.6)
        polyline(c, cp, (20, 30, 40), a, 7, pp)
        if crack > 0.6:
            q = clamp((crack - 0.6) / 0.4)
            polyline(c, [(CRX - 4, wk_y(CRX)), (NX1, wk_y(NX1))], (20, 30, 40), a * (1 - s if slide else 1), 5, q)
            if slide <= 0:
                glow(c, CRX, wk_y(CRX) - 60, 120, 'red', 0.35 * a * (1 - q * 0.5))
    if impact > 0:
        for k in range(9):
            ang = math.pi * (1.05 + k * 0.12)
            r0, r1 = 120, 120 + 140 * impact
            cx_, cy_ = tx + 40, FLOOR - 60
            c.drawLine(cx_ + math.cos(ang) * r0, cy_ + math.sin(ang) * r0, cx_ + math.cos(ang) * r1, cy_ + math.sin(ang) * r1,
                       P('amber', a * (1 - impact) * 0.9, stroke=6))
    # wind (katabatic: downhill)
    if wind > 0:
        for k in range(6):
            off = 60 + k * 46
            pts = [(x, sf_y(x) - drift_h(x, drift) - off - 18 * math.sin(x * 0.006 + k)) for x in range(-300, 2300, 60)]
            pe = P('cream', a * wind * (0.25 + 0.1 * (k % 2)), stroke=4)
            pe.setPathEffect(skia.DashPathEffect.Make([90, 60], (t * 260 * (1 if wind_dir < 0 else -1) + k * 37) % 150))
            c.drawPath(path(pts, close=False), pe)
        for k in range(4):
            ph = (t * 0.45 + k * 0.25) % 1
            xx = lerp(2000, 200, ph) if wind_dir < 0 else lerp(200, 2000, ph)
            yy = sf_y(xx) - drift_h(xx, drift) - 120 - k * 30
            hd = math.atan2(TANA, -1) if wind_dir < 0 else math.atan2(-TANA, 1)
            arrow(c, xx, yy, xx + math.cos(hd) * 90, yy + math.sin(hd) * 90, 'cream', a * wind * clamp(min(ph, 1 - ph) * 6), 6, 1, 24)
    if particles > 0:
        r = rnd(77, (170, 3))
        for i in range(170):
            x0_, y0_, s_ = r[i]
            ph = (t * (0.18 + 0.12 * s_) + x0_) % 1
            xx = lerp(2300, 1150, ph) if wind_dir < 0 else lerp(400, 2300, ph)
            yy = top_y(xx, dig, drift) - 30 - 180 * y0_ * (1 - ph * 0.8)
            circle(c, xx, yy, 2 + 3 * s_, 'white', a * particles * (0.5 + 0.5 * s_) * clamp((1 - ph) * 5))
    if cover > 0:
        def tgt(x):
            return sf_y(x) - 30 - 110 * math.exp(-((x - 1150) / 330) ** 2) * clamp((x - (NX0 - 300)) / 300)
        cpts = [(x, lerp(sf_y(x) + 40, tgt(x), ease_out(cover))) for x in range(x0, x1, 40)]
        poly(c, cpts + [(x1, g_y(x1) + 60), (x0, g_y(x0) + 60)], (236, 244, 250), a * clamp(cover * 2))
        c.drawPath(path(cpts, close=False), P('white', a * clamp(cover * 2), stroke=3))
    return tx


def weight_icon(c, x, y, s=1.0, a=1.0, label='', col='amber'):
    poly(c, [(x - 40 * s, y), (x - 28 * s, y - 60 * s), (x + 28 * s, y - 60 * s), (x + 40 * s, y)], col, a)
    circle(c, x, y - 70 * s, 14 * s, None or col, a, stroke=6 * s)
    if label:
        text(c, label, x, y - 18 * s, 26 * s, 'black', 400, 'ink', alpha=a, shadow=False)


# =====================================================================================
# TOP-DOWN MAP OF THE SLOPE (tent -> cedar -> ravine)
# =====================================================================================
TENT_P = (380, 250)
CEDAR_P = (1480, 780)
RAVINE_P = (1610, 905)
ROUTE = [(380, 250), (520, 315), (690, 395), (880, 480), (1060, 565), (1250, 660), (1400, 735), (1480, 780)]
F_DYA, F_SLO, F_KOL = 0.83, 0.69, 0.56
ROCK_P = (540, 372)


def td_field(c, a=1.0, x0=-800, x1=W + 800, y0=-600, y1=H + 600):
    p = skia.Paint()
    p.setShader(skia.GradientShader.MakeLinear([(0, 0), (W, H)], [C((150, 182, 200), a), C((88, 120, 140), a)]))
    c.drawRect(skia.Rect(x0, y0, x1, y1), p)
    # contour lines (run across the slope)
    for k in range(-6, 16):
        pts = []
        for j in range(0, 26):
            u = j / 25
            x = lerp(-700, 1500, u) + k * 160; y = lerp(1500, -500, u) + k * 40
            y += 30 * math.sin(u * 7 + k)
            pts.append((x, y))
        c.drawPath(path(pts, close=False), P((200, 222, 234), a * 0.28, stroke=2.5))
    # sastrugi streaks
    r = rnd(19, (60, 3))
    for i in range(60):
        x, y, s = r[i]
        xx = lerp(-200, W + 200, x); yy = lerp(-100, H + 100, y)
        c.drawLine(xx, yy, xx + 40 + 50 * s, yy + 18 + 20 * s, P('white', a * 0.15, stroke=2))


def td_tree(c, x, y, r, a=1.0, col=PINE, snow=0.4):
    for k in range(6):
        ang = k * 1.047
        circle(c, x + math.cos(ang) * r * 0.45, y + math.sin(ang) * r * 0.45, r * 0.62, col, a)
    circle(c, x, y, r * 0.6, shade(col, 1.25), a)
    if snow:
        circle(c, x - r * 0.25, y - r * 0.25, r * 0.22, SNOW, a * snow)


def td_forest(c, a=1.0):
    r = rnd(23, (90, 3))
    for i in range(90):
        u, v, s = r[i]
        x = lerp(1000, 2300, u); y = lerp(560, 1400, v)
        # forest edge runs diagonally below the cedar
        if y < 1720 - x * 0.62:
            continue
        td_tree(c, x, y, 26 + 20 * s, a, PINE if i % 3 else PINE2, 0.35)


def td_cedar(c, a=1.0, hl=0.0, t=0, x=None, y=None):
    x = CEDAR_P[0] if x is None else x; y = CEDAR_P[1] if y is None else y
    if hl:
        glow(c, x, y, 160, 'amber', 0.45 * a * hl)
        circle(c, x, y, 84, 'amber', a * hl, stroke=5)
    td_tree(c, x, y, 70, a, CEDARC, 0.3)


def td_ravine(c, a=1.0, hl=0.0):
    pts = [(1360, 1120), (1460, 1000), (1560, 950), RAVINE_P, (1700, 870), (1820, 820), (2000, 790)]
    c.drawPath(path(pts, close=False), P((60, 86, 104), a, stroke=46))
    c.drawPath(path(pts, close=False), P((40, 62, 80), a, stroke=20))
    if hl:
        c.drawPath(path(pts, close=False), P('amber', a * hl * 0.8, stroke=6))


def td_rocks(c, a=1.0):
    for k, (dx, dy, s) in enumerate(((0, 0, 1), (34, 18, 0.7), (-30, 22, 0.8), (60, -10, 0.55), (-62, -8, 0.6))):
        x, y = ROCK_P[0] + dx, ROCK_P[1] + dy
        poly(c, [(x - 22 * s, y + 10 * s), (x - 12 * s, y - 16 * s), (x + 14 * s, y - 20 * s), (x + 24 * s, y + 8 * s)], ROCK, a)
        c.drawLine(x - 10 * s, y - 14 * s, x + 12 * s, y - 18 * s, P(SNOW, a * 0.7, stroke=4 * s))


def topdown(c, t, a=1.0, trail_p=0.0, fade_from=None, tent_cut=1.0, cedar_hl=0.0, ravine=1.0, rocks=False, route=0.0,
            route_col='cream', forest_=True, tent_hl=0.0, kinds=('bare', 'sock', 'boot'), trail_a=1.0):
    td_field(c, a)
    if ravine:
        td_ravine(c, a * ravine)
    if forest_:
        td_forest(c, a)
    if rocks:
        td_rocks(c, a)
    if trail_p > 0:
        trail(c, ROUTE, trail_p, a * trail_a, kinds, 1.0, (60, 88, 106), 44, 3, fade_from, 30)
    if route > 0:
        polyline(c, ROUTE, route_col, a * 0.85, 5, route, dash=[16, 12])
    td_cedar(c, a, cedar_hl, t)
    if tent_hl:
        glow(c, *TENT_P, 150, 'amber', 0.5 * a * tent_hl)
    tent_top(c, TENT_P[0], TENT_P[1], 130, 50, a, -0.45, cut=tent_cut)


def route_pt(f):
    return mover(ROUTE, f)


# =====================================================================================
# name cards
# =====================================================================================
def name_card(c, x, y, name, a=1.0, sub=None, candle_=False, t=0, size=30, col='cream', bg=INKC, w=None, outline=None, sc=1.0):
    if a <= 0.003:
        return
    c.save(); c.translate(x, y); c.scale(sc, sc)
    f = font('sans', size, 700)
    ww = w or max(tw(name, f), tw(sub, font('sans', size * 0.7, 600)) if sub else 0) + 44
    hh = size * (2.2 if sub else 1.6)
    rrect(c, -ww / 2, -hh / 2, ww, hh, 12, bg, a * 0.85, shadow=True)
    rrect(c, -ww / 2, -hh / 2, ww, hh, 12, None, a, stroke=(outline or (120, 150, 160), 2.5))
    if sub:
        text(c, name, 0, -hh / 2 + size * 1.05, size, 'sans', 700, col, alpha=a, shadow=False, maxw=9999)
        text(c, sub, 0, -hh / 2 + size * 1.85, size * 0.7, 'sans', 600, 'muted', alpha=a, shadow=False, maxw=9999)
    else:
        text(c, name, 0, size * 0.36, size, 'sans', 700, col, alpha=a, shadow=False, maxw=9999)
    if candle_:
        candle(c, ww / 2 + 22, hh / 2, 0.7, t, a)
    c.restore()


NINE = ['Igor Dyatlov', 'Zinaida Kolmogorova', 'Lyudmila Dubinina', 'Alexander Kolevatov', 'Rustem Slobodin',
        'Yuri Krivonischenko', 'Yuri Doroshenko', 'Nikolai Thibeaux-Brignolle', 'Semyon Zolotaryov']


def date_box(c, s, x, y, a=1.0, size=56, col='amber', sub=None):
    if a <= 0.003:
        return
    f = font('black', size, 400); w = tw(s, f)
    rrect(c, x - w / 2 - 28, y - size * 1.05, w + 56, size * 1.45 + (size * 0.5 if sub else 0), 16, 'ink', a * 0.7)
    rrect(c, x - w / 2 - 28, y - size * 1.05, w + 56, size * 1.45 + (size * 0.5 if sub else 0), 16, None, a, stroke=(col, 3))
    text(c, s, x, y, size, 'black', 400, col, alpha=a, shadow=False, maxw=9999)
    if sub:
        text(c, sub, x, y + size * 0.62, size * 0.36, 'sans', 800, 'cream', alpha=a, shadow=False, track=3, maxw=9999)


MONTHS = ['JAN', 'FEB', 'MAR', 'APR', 'MAY', 'JUN', 'JUL', 'AUG', 'SEP', 'OCT', 'NOV', 'DEC']


def date_roll(c, t, t0, t1, d0, d1, x, y, a=1.0, size=56, month='FEB', year='1959'):
    """Day counter rolling from d0 to d1 between t0 and t1."""
    d = int(round(lerp(d0, d1, prog(t, t0, max(0.01, t1 - t0), ease_io))))
    date_box(c, f'{d} {month} {year}', x, y, a, size)


# =====================================================================================
# world map (Robinson projection calibration from v03)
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


def wmap(c, mx, my, s, a=1.0, hl=None, land=(36, 84, 92), sea_col=(7, 26, 38), border=(10, 30, 40)):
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


SVERD = (60.6, 56.84)
IVDEL = (60.42, 60.69)
VIZHAY = (60.25, 61.23)
KHOLAT = (59.45, 61.75)
OTORTEN = (59.42, 61.87)
KAPYAR = (45.75, 48.57)
KYSHTYM = (60.55, 55.7)
ZURICH = (8.54, 47.37)
LAUSANNE = (6.63, 46.52)
RU_HL = (58, 96, 100)


def urals_ridge(c, to, a=1.0, col=(150, 180, 190)):
    """Stylised line of the Ural mountains (small peaks along ~59-60E)."""
    for k in range(26):
        lat = 50.5 + k * 0.72
        lon = 59.0 + 1.6 * math.sin(k * 0.45) - (0.0 if lat < 60 else (lat - 60) * 0.25)
        x, y = gto(to, lon, lat)
        s = 7
        poly(c, [(x - s * 1.4, y + s), (x, y - s * 1.3), (x + s * 1.4, y + s)], col, a * 0.55)


def mountain_icon(c, x, y, s=1.0, a=1.0, col=SNOW):
    poly(c, [(x - 44 * s, y), (x - 6 * s, y - 56 * s), (x + 10 * s, y - 36 * s), (x + 22 * s, y - 50 * s), (x + 50 * s, y)], (90, 120, 136), a)
    poly(c, [(x - 16 * s, y - 42 * s), (x - 6 * s, y - 56 * s), (x + 4 * s, y - 42 * s)], col, a)


# =====================================================================================
# props / icons
# =====================================================================================
def jagged_blob(cx, cy, rx, ry, n=40, amp=0.12, seed=1):
    r = rnd(seed + 300, (n,))
    pts = []
    for k in range(n):
        ang = k * 2 * math.pi / n
        f = 1 + (amp if k % 2 else -amp * 0.4) * (0.6 + 0.8 * r[k])
        pts.append((cx + math.cos(ang) * rx * f, cy + math.sin(ang) * ry * f))
    return pts


def yeti(c, x, y, h=400, a=1.0, col=(40, 52, 58), eyes=0.0):
    """Shaggy looming silhouette standing on y."""
    poly(c, jagged_blob(x, y - h * 0.42, h * 0.27, h * 0.36, 48, 0.1, 2), col, a)
    poly(c, jagged_blob(x, y - h * 0.86, h * 0.13, h * 0.13, 28, 0.12, 3), col, a)
    for k in (-1, 1):
        poly(c, jagged_blob(x + k * h * 0.27, y - h * 0.4, h * 0.07, h * 0.26, 24, 0.15, 4 + k), col, a)
        poly(c, jagged_blob(x + k * h * 0.11, y - h * 0.06, h * 0.08, h * 0.1, 20, 0.12, 6 + k), col, a)
    if eyes:
        for k in (-1, 1):
            glow(c, x + k * h * 0.045, y - h * 0.87, h * 0.05, 'amber', 0.8 * a * eyes)
            circle(c, x + k * h * 0.045, y - h * 0.87, h * 0.012, (255, 230, 160), a * eyes)


def yeti_print(c, x, y, s=1.0, a=1.0, col=(60, 76, 86)):
    poly(c, jagged_blob(x, y, 46 * s, 80 * s, 30, 0.08, 9), col, a)
    for k in range(5):
        ang = -math.pi / 2 + (k - 2) * 0.36
        circle(c, x + math.cos(ang) * 92 * s, y - 20 * s + math.sin(ang) * 88 * s, (15 - abs(k - 2) * 2) * s, col, a)


def rocket(c, x, y, s=1.0, ang=0.0, a=1.0, t=0, flame_=True, col=(220, 228, 230)):
    c.save(); c.translate(x, y); c.rotate(math.degrees(ang)); c.scale(s, s)
    if flame_:
        glow(c, -70, 0, 70, 'amber', 0.7 * a)
        fl = 1 + 0.15 * math.sin(t * 30)
        poly(c, [(-50, -12), (-50 - 60 * fl, 0), (-50, 12)], 'amber', a)
        poly(c, [(-50, -6), (-50 - 30 * fl, 0), (-50, 6)], (255, 240, 200), a)
    rrect(c, -50, -16, 90, 32, 14, col, a)
    poly(c, [(40, -16), (72, 0), (40, 16)], 'red', a)
    poly(c, [(-50, -16), (-66, -32), (-30, -16)], 'red', a); poly(c, [(-50, 16), (-66, 32), (-30, 16)], 'red', a)
    circle(c, 14, 0, 7, (60, 110, 140), a)
    c.restore()


def orb(c, x, y, r=40, a=1.0, t=0, col='amber'):
    pl = 1 + 0.08 * math.sin(t * 3 + x * 0.01)
    glow(c, x, y, r * 4 * pl, col, 0.25 * a)
    glow(c, x, y, r * 1.8 * pl, col, 0.55 * a)
    circle(c, x, y, r * 0.7, (255, 236, 190), a)


def speaker(c, x, y, s=1.0, a=1.0, t=0, col='cream'):
    poly(c, [(x - 50 * s, y - 24 * s), (x - 20 * s, y - 24 * s), (x + 20 * s, y - 56 * s), (x + 20 * s, y + 56 * s),
             (x - 20 * s, y + 24 * s), (x - 50 * s, y + 24 * s)], col, a)
    for k in range(3):
        ph = (t * 0.7 + k / 3) % 1
        r = (50 + ph * 110) * s
        pa = skia.Path(); pa.addArc(skia.Rect(x + 10 * s - r, y - r, x + 10 * s + r, y + r), -40, 80)
        c.drawPath(pa, P(col, a * (1 - ph) * 0.8, stroke=6 * s))


def radiation(c, x, y, r=60, a=1.0, col=RADC, bg=INKC, ring=True):
    if ring:
        circle(c, x, y, r * 1.12, col, a)
        circle(c, x, y, r * 1.0, bg, a)
    for k in range(3):
        a0 = -90 + k * 120 - 30
        pa = skia.Path(); pa.moveTo(x, y)
        pa.arcTo(skia.Rect(x - r * 0.86, y - r * 0.86, x + r * 0.86, y + r * 0.86), a0, 60, False); pa.close()
        c.drawPath(pa, P(col, a))
    circle(c, x, y, r * 0.24, bg, a); circle(c, x, y, r * 0.15, col, a)


def padlock(c, x, y, s=1.0, a=1.0, shut=1.0, col='amber'):
    sh = (1 - shut) * 26 * s
    pa = skia.Path(); pa.addArc(skia.Rect(x - 34 * s, y - 70 * s - sh, x + 34 * s, y - 2 * s - sh), 180, 180)
    c.drawPath(pa, P(col, a, stroke=13 * s, cap='butt'))
    c.drawLine(x - 34 * s, y - 36 * s - sh, x - 34 * s, y - 10 * s - sh, P(col, a, stroke=13 * s, cap='butt'))
    c.drawLine(x + 34 * s, y - 36 * s - sh, x + 34 * s, y - 10 * s - sh, P(col, a, stroke=13 * s, cap='butt'))
    rrect(c, x - 52 * s, y - 20 * s, 104 * s, 84 * s, 12 * s, col, a, shadow=True)
    circle(c, x, y + 14 * s, 10 * s, 'ink', a); c.drawLine(x, y + 16 * s, x, y + 40 * s, P('ink', a, stroke=8 * s))


def folder(c, x, y, w=520, h=360, a=1.0, open_=0.0, label='', col=(196, 160, 96), sub=None, rot=0):
    """Case folder centred on (x, y). open_ 0 closed .. 1 open (front cover swings up)."""
    c.save(); c.translate(x, y); c.rotate(rot)
    rrect(c, -w / 2, -h / 2 - 30, w * 0.36, 60, 10, shade(col, 0.85), a)
    rrect(c, -w / 2, -h / 2, w, h, 12, shade(col, 0.85), a, shadow=True)
    if open_ > 0:
        rrect(c, -w / 2 + 24, -h / 2 + 18, w - 48, h - 30, 6, PAPERC, a)
        for k in range(6):
            c.drawLine(-w / 2 + 60, -h / 2 + 70 + k * 40, w / 2 - 60 - (k % 3) * 40, -h / 2 + 70 + k * 40, P(INKP, a * 0.35, stroke=5))
    hh = h * (1 - 0.92 * open_)
    rrect(c, -w / 2, h / 2 - hh, w, hh, 12, col, a)
    if label and open_ < 0.6:
        text(c, label, 0, h / 2 - hh / 2 + 18, min(60, w * 0.11), 'black', 400, INKP, alpha=a * (1 - open_ / 0.6), shadow=False, maxw=w - 40)
    if sub and open_ < 0.6:
        text(c, sub, 0, h / 2 - hh / 2 + 70, 30, 'sans', 700, INKP, alpha=a * 0.8 * (1 - open_ / 0.6), shadow=False, maxw=w - 40)
    c.restore()


def clipboard(c, x, y, w=440, h=560, a=1.0, title_=''):
    rrect(c, x - w / 2, y - h / 2, w, h, 16, WOOD, a, shadow=True)
    rrect(c, x - w / 2 + 22, y - h / 2 + 40, w - 44, h - 62, 6, PAPERC, a)
    rrect(c, x - 70, y - h / 2 - 18, 140, 56, 12, (170, 176, 180), a)
    if title_:
        text(c, title_, x, y - h / 2 + 110, 40, 'black', 400, INKP, alpha=a, shadow=False, maxw=w - 60)


def calendar(c, x, y, w=300, h=320, month='FEB', day='1', a=1.0, flip=0.0, col='red'):
    rrect(c, x - w / 2, y - h / 2, w, h, 16, PAPERC, a, shadow=True)
    rrect(c, x - w / 2, y - h / 2, w, h * 0.26, 16, col, a)
    c.drawRect(skia.Rect(x - w / 2, y - h / 2 + h * 0.15, x + w / 2, y - h / 2 + h * 0.26), P(col, a))
    text(c, month, x, y - h / 2 + h * 0.19, h * 0.13, 'black', 400, 'cream', alpha=a, shadow=False)
    for k in (-1, 1):
        rrect(c, x + k * w * 0.25 - 8, y - h / 2 - 18, 16, 40, 8, (90, 90, 96), a)
    sy = 1 - abs(math.sin(flip * math.pi)) * 0.9
    c.save(); c.translate(x, y + h * 0.13); c.scale(1, max(0.05, sy))
    text(c, str(day), 0, h * 0.18, h * 0.5, 'black', 400, INKP, alpha=a, shadow=False)
    c.restore()


def clock(c, x, y, r=110, hours=12.0, a=1.0, col='cream', face=INKC):
    circle(c, x, y, r, face, a * 0.9); circle(c, x, y, r, col, a, stroke=r * 0.07)
    for k in range(12):
        ang = k * math.pi / 6
        c.drawLine(x + math.cos(ang) * r * 0.78, y + math.sin(ang) * r * 0.78, x + math.cos(ang) * r * 0.9, y + math.sin(ang) * r * 0.9,
                   P(col, a, stroke=r * 0.04))
    ah = (hours % 12) / 12 * 2 * math.pi - math.pi / 2; am = (hours % 1) * 2 * math.pi - math.pi / 2
    c.drawLine(x, y, x + math.cos(ah) * r * 0.5, y + math.sin(ah) * r * 0.5, P(col, a, stroke=r * 0.08))
    c.drawLine(x, y, x + math.cos(am) * r * 0.75, y + math.sin(am) * r * 0.75, P('amber', a, stroke=r * 0.05))
    circle(c, x, y, r * 0.07, 'amber', a)


def thermometer(c, x, y, h=420, frac=0.5, a=1.0, label=None, col=(110, 190, 240)):
    """Thermometer standing at bulb centre (x, y). frac = 0..1 fill."""
    w = h * 0.13
    rrect(c, x - w / 2 - 6, y - h - 6, w + 12, h + 12, w / 2 + 6, 'cream', a)
    circle(c, x, y, w * 1.05 + 6, 'cream', a)
    rrect(c, x - w / 2, y - h, w, h, w / 2, INKC, a)
    circle(c, x, y, w * 1.05, col, a)
    fh = (h - w) * clamp(frac)
    rrect(c, x - w * 0.28, y - w * 0.5 - fh, w * 0.56, fh + w * 0.5, w * 0.28, col, a)
    for k in range(9):
        yy = y - w - k * (h - w * 1.6) / 8
        c.drawLine(x + w / 2 + 10, yy, x + w / 2 + (30 if k % 2 == 0 else 20), yy, P('cream', a * 0.8, stroke=3))
    if label:
        tag(c, label, x + w / 2 + 50, y - w * 0.5 - fh + 14, 44, 'cream', 'ink', a, align='left', name='black', weight=400)


def telegram(c, x, y, w=360, h=230, a=1.0, rot=0):
    c.save(); c.translate(x, y); c.rotate(rot)
    rrect(c, -w / 2, -h / 2, w, h, 8, PAPERC, a, shadow=True)
    text(c, 'TELEGRAM', 0, -h / 2 + 54, 40, 'black', 400, INKP, alpha=a, shadow=False)
    c.drawLine(-w / 2 + 30, -h / 2 + 76, w / 2 - 30, -h / 2 + 76, P(INKP, a * 0.6, stroke=3))
    for k in range(3):
        c.drawLine(-w / 2 + 40, -h / 2 + 120 + k * 34, w / 2 - 40, -h / 2 + 120 + k * 34, P((200, 186, 160), a, stroke=3, cap='butt'))
    c.restore()


def institute(c, x, y, s=1.0, a=1.0, col=(120, 150, 160)):
    """Neoclassical institute building standing on y."""
    w = 520 * s; h = 220 * s
    rrect(c, x - w / 2, y - h, w, h, 4, col, a)
    poly(c, [(x - w * 0.22, y - h), (x, y - h - 90 * s), (x + w * 0.22, y - h)], shade(col, 1.15), a)
    for k in range(6):
        cx_ = x - w * 0.2 + k * w * 0.08
        c.drawRect(skia.Rect(cx_ - 9 * s, y - h + 10 * s, cx_ + 9 * s, y), P(shade(col, 1.25), a))
    for side in (-1, 1):
        for row in range(2):
            for k in range(3):
                wx = x + side * (w * 0.3 + k * 50 * s) - 14 * s; wy = y - h + 40 * s + row * 80 * s
                c.drawRect(skia.Rect(wx, wy, wx + 28 * s, wy + 44 * s), P('amber' if (row + k) % 2 else (40, 60, 70), a * 0.9))
    c.drawRect(skia.Rect(x - w / 2 - 20 * s, y - 8 * s, x + w / 2 + 20 * s, y + 8 * s), P(shade(col, 0.8), a))


def notebook(c, x, y, w=300, h=380, a=1.0, write=1.0, rot=0, col=(120, 60, 50)):
    c.save(); c.translate(x, y); c.rotate(rot)
    rrect(c, -w / 2 - 12, -h / 2 - 8, w + 24, h + 16, 12, col, a, shadow=True)
    rrect(c, -w / 2, -h / 2, w, h, 6, PAPERC, a)
    for k in range(9):
        yy = -h / 2 + 50 + k * 36
        c.drawLine(-w / 2 + 24, yy, w / 2 - 24, yy, P((170, 190, 210), a * 0.6, stroke=2))
        q = clamp(write * 9 - k)
        if q > 0:
            pts = [(-w / 2 + 30 + j * 12, yy - 8 + 5 * math.sin(j * 1.7 + k)) for j in range(int(q * (14 + (k * 5) % 7)))]
            if len(pts) > 1:
                c.drawPath(path(pts, close=False), P(INKP, a * 0.85, stroke=2.5))
    c.restore()


def film_can(c, x, y, s=1.0, a=1.0):
    circle(c, x, y, 70 * s, (150, 156, 160), a); circle(c, x, y, 58 * s, (110, 116, 120), a)
    circle(c, x, y, 18 * s, (60, 64, 68), a)
    for k in range(6):
        ang = k * math.pi / 3
        circle(c, x + math.cos(ang) * 38 * s, y + math.sin(ang) * 38 * s, 9 * s, (80, 84, 88), a)


def film_strip(c, x0, y, L, a=1.0, h=110, off=0.0, frames=None, t=0):
    """Horizontal strip of film from x0 to x0+L with sprocket holes; frames = list of fns(c, cx, cy, w, h, a)."""
    c.drawRect(skia.Rect(x0, y - h / 2, x0 + L, y + h / 2), P((28, 26, 24), a))
    k = 0; xx = x0 - (off % 28)
    while xx < x0 + L:
        if xx > x0:
            c.drawRect(skia.Rect(xx, y - h / 2 + 7, xx + 12, y - h / 2 + 17), P((200, 190, 170), a * 0.8))
            c.drawRect(skia.Rect(xx, y + h / 2 - 17, xx + 12, y + h / 2 - 7), P((200, 190, 170), a * 0.8))
        xx += 28


def photo(c, x, y, w=420, h=300, a=1.0, kind='file', t=0, rot=0):
    """Hand-drawn 'photo frame' (flat illustration, no real photos): kind file|laugh|tent|forest."""
    c.save(); c.translate(x, y); c.rotate(rot)
    rrect(c, -w / 2 - 16, -h / 2 - 16, w + 32, h + 60, 6, (240, 234, 220), a, shadow=True)
    c.save(); c.clipRect(skia.Rect(-w / 2, -h / 2, w / 2, h / 2))
    p = skia.Paint(); p.setShader(skia.GradientShader.MakeLinear([(0, -h / 2), (0, h / 2)], [C((150, 160, 160), a), C((70, 80, 84), a)]))
    c.drawRect(skia.Rect(-w / 2, -h / 2, w / 2, h / 2), p)
    gcol = (210, 214, 210); fcol = (40, 44, 48)
    if kind == 'file':
        poly(c, [(-w / 2, h * 0.1), (w / 2, -h * 0.15), (w / 2, h / 2), (-w / 2, h / 2)], gcol, a)
        for k in range(6):
            fx = -w * 0.38 + k * w * 0.15; fy = h * 0.08 - (fx + w / 2) / w * h * 0.25 + 4
            skier(c, fx, fy + 8, h * 0.3 * (0.7 + 0.06 * k), None, fcol, a, 1, True, True, 0.35)
        for k in range(4):
            pine(c, -w * 0.45 + k * 60, -h * 0.05 - k * 6, h * 0.45, (60, 70, 70), a)
    elif kind == 'laugh':
        poly(c, [(-w / 2, h * 0.2), (w / 2, h * 0.2), (w / 2, h / 2), (-w / 2, h / 2)], gcol, a)
        for k in range(4):
            xx = -w * 0.3 + k * w * 0.2; bob = math.sin(t * 6 + k * 1.3) * 3
            silhouette(c, xx, h * 0.3 + bob, h * 0.55, fcol, a)
            c.save(); c.translate(xx, h * 0.3 - h * 0.55 * 0.9 + bob)
            c.restore()
        for k in range(3):
            text(c, 'ha', -w * 0.25 + k * w * 0.25, -h * 0.28 + math.sin(t * 4 + k) * 4, 34, 'hand', 700, (240, 230, 200), alpha=a * 0.9, shadow=False)
    elif kind == 'tent':
        poly(c, [(-w / 2, h * 0.15), (w / 2, h * 0.0), (w / 2, h / 2), (-w / 2, h / 2)], gcol, a)
        tent_side(c, 0, h * 0.2, w * 0.6, h * 0.3, a, (90, 90, 80), guys=False)
        for k in range(3):
            silhouette(c, -w * 0.35 + k * w * 0.3 + (w * 0.15 if k == 2 else 0), h * 0.4, h * 0.45, fcol, a)
    else:
        poly(c, [(-w / 2, h * 0.25), (w / 2, h * 0.25), (w / 2, h / 2), (-w / 2, h / 2)], gcol, a)
        for k in range(7):
            pine(c, -w / 2 + k * w / 6, h * 0.3, h * (0.5 + 0.2 * (k % 2)), (50, 60, 60), a)
        skier(c, 0, h * 0.4, h * 0.35, None, fcol, a, -1, True, True, 0.3)
    c.restore()
    c.restore()


def snowman(c, x, y, s=1.0, a=1.0, col=INKP, t=0, wig=0.0):
    c.save(); c.translate(x, y); c.rotate(math.sin(t * 5) * 6 * wig)
    pe = P(col, a, stroke=4 * s)
    for (yy, r) in ((0, 44), (-70, 32), (-120, 22)):
        c.drawCircle(0, yy * s, r * s, pe)
    c.drawLine(-30 * s, -76 * s, -70 * s, -100 * s, pe); c.drawLine(30 * s, -76 * s, 70 * s, -96 * s, pe)
    for k in (-1, 1):
        circle(c, k * 8 * s, -124 * s, 3 * s, col, a)
    pa = skia.Path(); pa.addArc(skia.Rect(-10 * s, -122 * s, 10 * s, -108 * s), 20, 140); c.drawPath(pa, pe)
    # shaggy hair tufts (the "abominable" joke)
    for k in range(5):
        c.drawLine((-14 + k * 7) * s, -140 * s, (-18 + k * 9) * s, -154 * s, pe)
    c.restore()


def newspaper(c, x, y, w=760, h=520, a=1.0, unfold=1.0, t=0, wig=1.0, rot=-3):
    sx = max(0.04, unfold)
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(sx, 1)
    rrect(c, -w / 2, -h / 2, w, h, 4, (238, 230, 208), a, shadow=True)
    c.drawLine(0, -h / 2 + 10, 0, h / 2 - 10, P((200, 190, 170), a, stroke=2))
    text(c, 'EVENING OTORTEN', 0, -h / 2 + 86, 68, 'black', 400, INKP, alpha=a, shadow=False, maxw=w - 40)
    c.drawLine(-w / 2 + 30, -h / 2 + 112, w / 2 - 30, -h / 2 + 112, P(INKP, a, stroke=4))
    c.drawLine(-w / 2 + 30, -h / 2 + 122, w / 2 - 30, -h / 2 + 122, P(INKP, a, stroke=1.5))
    for col_ in range(2):
        for k in range(8):
            xx = -w / 2 + 40 + col_ * (w * 0.5 - 10)
            ln = w * 0.5 - 90 - (k * 37 % 60)
            if col_ == 1 and k > 3:
                break
            c.drawLine(xx, -h / 2 + 170 + k * 38, xx + ln, -h / 2 + 170 + k * 38, P((120, 110, 100), a * 0.55, stroke=6, cap='butt'))
    snowman(c, w * 0.24, h / 2 - 70, 1.25, a, INKP, t, wig)
    c.restore()


def cache_platform(c, x, y, s=1.0, a=1.0, p=1.0):
    """Wooden storage platform in the trees; p = build progress."""
    for k in (-1, 1):
        if p > 0.05:
            c.drawLine(x + k * 110 * s, y, x + k * 110 * s, y - 150 * s * clamp(p * 3), P(WOODD, a, stroke=14 * s))
    if p > 0.35:
        q = clamp((p - 0.35) * 3)
        rrect(c, x - 150 * s, y - 166 * s, 300 * s * q, 22 * s, 4, WOOD, a)
    if p > 0.6:
        q = prog(p, 0.6, 0.2, back)
        rrect(c, x - 120 * s, y - 166 * s - 70 * s * q, 100 * s, 70 * s * q, 6, (150, 110, 70), a)
        c.drawLine(x - 120 * s, y - 166 * s - 35 * s * q, x - 20 * s, y - 166 * s - 35 * s * q, P(WOODD, a, stroke=3))
    if p > 0.75:
        q = prog(p, 0.75, 0.2, back)
        rrect(c, x + 0 * s, y - 166 * s - 55 * s * q, 90 * s, 55 * s * q, 6, (170, 130, 80), a)
    if p > 0.82:
        q = clamp((p - 0.82) * 7)
        for k in range(2):
            yy = y - 172 * s - 8 * k * s - 260 * s * (1 - ease_in(q))
            c.drawLine(x - 150 * s, yy, x + 150 * s, yy - 4 * s, P('amber', a * clamp(q * 3), stroke=7 * s))
            c.drawLine(x + 150 * s, yy - 4 * s, x + 162 * s, yy - 16 * s, P('amber', a * clamp(q * 3), stroke=7 * s))


def medal(c, x, y, s=1.0, a=1.0):
    poly(c, [(x - 20 * s, y - 70 * s), (x - 6 * s, y - 10 * s), (x + 6 * s, y - 10 * s), (x + 20 * s, y - 70 * s)], 'red', a)
    pts = []
    for k in range(10):
        ang = -math.pi / 2 + k * math.pi / 5; r = (34 if k % 2 == 0 else 15) * s
        pts.append((x + math.cos(ang) * r, y + 22 * s + math.sin(ang) * r))
    poly(c, pts, 'amber', a)


def ribcage(c, x, y, s=1.0, a=1.0, crack=0.0, col=MED, hl='amber'):
    pe = P(col, a, stroke=6 * s)
    c.drawLine(x, y - 150 * s, x, y + 130 * s, P(col, a, stroke=10 * s))
    for k in range(6):
        yy = y - 120 * s + k * 42 * s; rw = (110 + 25 * math.sin(k / 5 * math.pi)) * s
        for d in (-1, 1):
            pa = skia.Path(); pa.moveTo(x, yy)
            pa.cubicTo(x + d * rw * 0.7, yy - 26 * s, x + d * rw, yy + 10 * s, x + d * rw * 0.85, yy + 40 * s)
            c.drawPath(pa, pe)
    if crack > 0:
        for k, (d, kk) in enumerate(((-1, 2), (-1, 3), (1, 2), (1, 4))):
            q = clamp(crack * 4 - k)
            if q <= 0:
                continue
            yy = y - 120 * s + kk * 42 * s; xx = x + d * 100 * s
            pts = [(xx - 12 * s, yy - 14 * s), (xx + 6 * s, yy - 2 * s), (xx - 6 * s, yy + 8 * s), (xx + 12 * s, yy + 20 * s)]
            polyline(c, pts, hl, a, 5 * s, q)
            glow(c, xx, yy + 4 * s, 40 * s, hl, 0.5 * a * q)


def skull(c, x, y, s=1.0, a=1.0, crack=0.0, col=MED, hl='amber'):
    pa = skia.Path()
    pa.addOval(skia.Rect(x - 80 * s, y - 100 * s, x + 80 * s, y + 50 * s))
    c.drawPath(pa, P(col, a, stroke=6 * s))
    rrect(c, x - 46 * s, y + 30 * s, 92 * s, 54 * s, 14 * s, None, a, stroke=(col, 6 * s))
    for k in (-1, 1):
        c.drawOval(skia.Rect(x + k * 36 * s - 22 * s, y - 20 * s, x + k * 36 * s + 22 * s, y + 14 * s), P(col, a, stroke=5 * s))
    if crack > 0:
        pts = [(x + 10 * s, y - 98 * s), (x + 24 * s, y - 70 * s), (x + 8 * s, y - 52 * s), (x + 30 * s, y - 30 * s)]
        polyline(c, pts, hl, a, 6 * s, crack)
        glow(c, x + 20 * s, y - 64 * s, 60 * s, hl, 0.5 * a * crack)


def body_outline(c, x, y, h=420, a=1.0, col=MED, fill=None):
    """Clinical neutral body outline standing on y."""
    hr = h * 0.09
    pa = skia.Path()
    pa.addCircle(x, y - h + hr, hr)
    pa.addRRect(skia.RRect.MakeRectXY(skia.Rect(x - h * 0.12, y - h + hr * 2.2, x + h * 0.12, y - h * 0.45), h * 0.06, h * 0.06))
    for k in (-1, 1):
        pa.addRRect(skia.RRect.MakeRectXY(skia.Rect(x + k * h * 0.135 - h * 0.035, y - h + hr * 2.4, x + k * h * 0.135 + h * 0.035, y - h * 0.48), h * 0.03, h * 0.03))
        pa.addRRect(skia.RRect.MakeRectXY(skia.Rect(x + k * h * 0.06 - h * 0.045, y - h * 0.47, x + k * h * 0.06 + h * 0.045, y), h * 0.04, h * 0.04))
    if fill:
        c.drawPath(pa, P(fill, a))
    c.drawPath(pa, P(col, a, stroke=4))


def car(c, x, y, w=300, a=1.0, col=(190, 80, 70)):
    """Side view of a simple car (wheels on y)."""
    h = w * 0.3
    pa = skia.Path(); pa.moveTo(x - w / 2, y - h * 0.3)
    pa.lineTo(x - w / 2, y - h * 0.75); pa.lineTo(x - w * 0.28, y - h * 0.8); pa.lineTo(x - w * 0.15, y - h * 1.35)
    pa.lineTo(x + w * 0.2, y - h * 1.35); pa.lineTo(x + w * 0.33, y - h * 0.82); pa.lineTo(x + w / 2, y - h * 0.7)
    pa.lineTo(x + w / 2, y - h * 0.3); pa.close()
    c.drawPath(pa, P(col, a))
    poly(c, [(x - w * 0.12, y - h * 1.25), (x + w * 0.02, y - h * 1.25), (x + w * 0.02, y - h * 0.85), (x - w * 0.24, y - h * 0.85)], (170, 210, 230), a)
    poly(c, [(x + w * 0.06, y - h * 1.25), (x + w * 0.18, y - h * 1.25), (x + w * 0.28, y - h * 0.85), (x + w * 0.06, y - h * 0.85)], (170, 210, 230), a)
    for k in (-1, 1):
        circle(c, x + k * w * 0.3, y - h * 0.25, h * 0.32, (30, 32, 36), a); circle(c, x + k * w * 0.3, y - h * 0.25, h * 0.14, (150, 150, 150), a)


def suv(c, x, y, w=420, a=1.0, col=(110, 130, 140), outline=False):
    h = w * 0.42
    pts = [(x - w / 2, y - h * 0.2), (x - w / 2, y - h * 0.62), (x - w * 0.36, y - h * 0.7), (x - w * 0.24, y - h), (x + w * 0.36, y - h),
           (x + w * 0.42, y - h * 0.7), (x + w / 2, y - h * 0.62), (x + w / 2, y - h * 0.2)]
    if outline:
        c.drawPath(path(pts), P(col, a, stroke=4))
    else:
        poly(c, pts, col, a)
        poly(c, [(x - w * 0.2, y - h * 0.94), (x + w * 0.1, y - h * 0.94), (x + w * 0.1, y - h * 0.7), (x - w * 0.31, y - h * 0.7)], (170, 210, 230), a)
        poly(c, [(x + w * 0.14, y - h * 0.94), (x + w * 0.33, y - h * 0.94), (x + w * 0.38, y - h * 0.7), (x + w * 0.14, y - h * 0.7)], (170, 210, 230), a)
    for k in (-1, 1):
        circle(c, x + k * w * 0.3, y - h * 0.15, h * 0.24, (30, 32, 36) if not outline else col, a, stroke=None if not outline else 4)


def geiger(c, x, y, s=1.0, a=1.0, t=0, level=0.5):
    rrect(c, x - 130 * s, y - 90 * s, 260 * s, 180 * s, 18 * s, (90, 100, 84), a, shadow=True)
    rrect(c, x - 104 * s, y - 70 * s, 140 * s, 100 * s, 10 * s, (230, 224, 196), a)
    ang = math.radians(lerp(-150, -30, clamp(level + 0.05 * math.sin(t * 17) * level)))
    c.drawLine(x - 34 * s, y + 20 * s, x - 34 * s + math.cos(ang) * 80 * s, y + 20 * s + math.sin(ang) * 80 * s, P('red', a, stroke=4 * s))
    pa = skia.Path(); pa.addArc(skia.Rect(x - 104 * s, y - 50 * s, x + 36 * s, y + 90 * s), -150, 120); c.drawPath(pa, P(INKP, a * 0.6, stroke=3 * s))
    circle(c, x + 80 * s, y - 30 * s, 16 * s, (40, 40, 40), a); circle(c, x + 80 * s, y + 30 * s, 16 * s, (40, 40, 40), a)
    # probe on a cable
    bezier(c, [(x + 130 * s, y + 40 * s), (x + 220 * s, y + 80 * s), (x + 200 * s, y + 160 * s), (x + 260 * s, y + 150 * s)], (40, 40, 40), a, 6 * s)
    rrect(c, x + 250 * s, y + 130 * s, 120 * s, 36 * s, 12 * s, (120, 120, 110), a)


def garment(c, x, y, s=1.0, a=1.0, kind='sweater', col=(150, 80, 70), rot=0):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s)
    if kind == 'sweater' or kind == 'coat':
        L = 1.35 if kind == 'coat' else 1.0
        poly(c, [(-60, -70), (-20, -80), (0, -66), (20, -80), (60, -70), (110, -10), (84, 14), (55, -20), (55, 80 * L), (-55, 80 * L),
                 (-55, -20), (-84, 14), (-110, -10)], col, a)
        if kind == 'coat':
            c.drawLine(0, -66, 0, 80 * L, P(shade(col, 0.6), a, stroke=4))
            for k in range(4):
                circle(c, 10, -40 + k * 34, 5, shade(col, 0.5), a)
        else:
            for k in range(3):
                c.drawLine(-50, -10 + k * 26, 50, -10 + k * 26, P(shade(col, 1.3), a * 0.6, stroke=5))
    elif kind == 'hat':
        pa = skia.Path(); pa.addArc(skia.Rect(-60, -70, 60, 50), 180, 180); pa.close(); c.drawPath(pa, P(col, a))
        rrect(c, -66, -14, 132, 26, 10, shade(col, 0.8), a); circle(c, 0, -74, 14, shade(col, 1.2), a)
    elif kind == 'strip':
        pa = skia.Path(); pa.moveTo(-90, -14)
        pa.cubicTo(-30, -34, 30, 6, 90, -16); pa.lineTo(90, 18); pa.cubicTo(30, 40, -30, 0, -90, 20); pa.close()
        c.drawPath(pa, P(col, a))
        for k in range(5):
            c.drawLine(-70 + k * 34, -10, -70 + k * 34, 14, P(shade(col, 0.7), a * 0.6, stroke=3))
    c.restore()


def sticky(c, x, y, w, h, col, rot, a, s='', size=30, ink=INKP):
    c.save(); c.translate(x, y); c.rotate(rot)
    rrect(c, -w / 2, -h / 2, w, h, 4, col, a, shadow=True)
    c.drawRect(skia.Rect(-w * 0.18, -h / 2 - 8, w * 0.18, -h / 2 + 12), P((230, 230, 220), a * 0.55))
    if s:
        text(c, s, 0, -h / 2 + h * 0.48, size, 'hand', 700, ink, alpha=a, shadow=False, maxw=w - 20, lh=1.05)
    c.restore()


def tv(c, x, y, s=1.0, a=1.0, t=0, label='', glow_=1.0):
    rrect(c, x - 170 * s, y - 130 * s, 340 * s, 250 * s, 26 * s, (110, 80, 56), a, shadow=True)
    rrect(c, x - 140 * s, y - 104 * s, 230 * s, 190 * s, 30 * s, (30, 50, 54), a)
    fl = 0.75 + 0.25 * math.sin(t * 23) * math.sin(t * 7)
    rrect(c, x - 140 * s, y - 104 * s, 230 * s, 190 * s, 30 * s, (140, 200, 200), a * 0.35 * fl * glow_)
    for k in range(2):
        circle(c, x + 128 * s, y - 60 * s + k * 50 * s, 12 * s, (60, 40, 30), a)
    c.drawLine(x - 40 * s, y - 130 * s, x - 90 * s, y - 210 * s, P((80, 80, 80), a, stroke=4 * s))
    c.drawLine(x + 10 * s, y - 130 * s, x + 60 * s, y - 210 * s, P((80, 80, 80), a, stroke=4 * s))
    if label:
        text(c, label, x - 25 * s, y + 10 * s, 64 * s, 'black', 400, 'cream', alpha=a * fl, shadow=False)


def factory(c, x, y, s=1.0, a=1.0, col=(110, 120, 128), t=0):
    for k in range(3):
        poly(c, [(x - 150 * s + k * 100 * s, y - 100 * s), (x - 50 * s + k * 100 * s, y - 150 * s), (x - 50 * s + k * 100 * s, y - 100 * s)], col, a)
    rrect(c, x - 150 * s, y - 100 * s, 300 * s, 100 * s, 4, col, a)
    rrect(c, x + 100 * s, y - 240 * s, 36 * s, 140 * s, 4, shade(col, 0.85), a)
    for k in range(3):
        ph = (t * 0.4 + k / 3) % 1
        circle(c, x + 118 * s + ph * 40 * s, y - 260 * s - ph * 90 * s, (14 + 20 * ph) * s, (150, 160, 166), a * (1 - ph) * 0.6)
    for k in range(4):
        c.drawRect(skia.Rect(x - 130 * s + k * 62 * s, y - 70 * s, x - 100 * s + k * 62 * s, y - 40 * s), P('amber', a * 0.8))


def lantern(c, x, y, s=1.0, a=1.0, t=0, lit=1.0):
    glow(c, x, y - 60 * s, 140 * s, 'amber', 0.4 * a * lit)
    pa = skia.Path(); pa.addArc(skia.Rect(x - 40 * s, y - 180 * s, x + 40 * s, y - 100 * s), 180, 180)
    c.drawPath(pa, P((120, 120, 120), a, stroke=6 * s))
    rrect(c, x - 50 * s, y - 140 * s, 100 * s, 24 * s, 6 * s, (90, 100, 90), a)
    rrect(c, x - 40 * s, y - 116 * s, 80 * s, 90 * s, 20 * s, (255, 220, 150), a * (0.4 + 0.6 * lit))
    c.drawOval(skia.Rect(x - 16 * s, y - 96 * s, x + 16 * s, y - 50 * s), P((255, 250, 230), a * lit))
    rrect(c, x - 56 * s, y - 28 * s, 112 * s, 30 * s, 8 * s, (90, 100, 90), a)


def podium(c, x, y, s=1.0, a=1.0, col=(90, 70, 52)):
    poly(c, [(x - 110 * s, y), (x - 90 * s, y - 220 * s), (x + 90 * s, y - 220 * s), (x + 110 * s, y)], col, a)
    rrect(c, x - 130 * s, y - 250 * s, 260 * s, 34 * s, 6, shade(col, 1.2), a)
    c.drawLine(x + 40 * s, y - 250 * s, x + 70 * s, y - 320 * s, P((60, 60, 60), a, stroke=6 * s))
    circle(c, x + 74 * s, y - 330 * s, 14 * s, (40, 40, 40), a)
    medal(c, x, y - 130 * s, 1.2 * s, a)


def bubble(c, x, y, w, h, a=1.0, s='', size=60, col='cream', ink=INKC, tail=(-1, 1), name='black'):
    if a <= 0.003:
        return
    rrect(c, x - w / 2, y - h / 2, w, h, h * 0.3, col, a, shadow=True)
    tx, ty = tail
    poly(c, [(x + tx * w * 0.18, y + h / 2 - 2), (x + tx * w * 0.32, y + h / 2 + 50 * ty), (x + tx * w * 0.05, y + h / 2 - 2)], col, a)
    if s:
        text(c, s, x, y + size * 0.36, size, name, 400 if name == 'black' else 700, ink, alpha=a, shadow=False, maxw=w - 30)


def hardhat(c, x, y, s=1.0, a=1.0, col='amber'):
    pa = skia.Path(); pa.addArc(skia.Rect(x - 90 * s, y - 100 * s, x + 90 * s, y + 70 * s), 180, 180); pa.close()
    c.drawPath(pa, P(col, a))
    rrect(c, x - 120 * s, y - 20 * s, 240 * s, 30 * s, 12 * s, shade(col, 0.85), a)
    rrect(c, x - 14 * s, y - 104 * s, 28 * s, 90 * s, 10 * s, shade(col, 1.15), a)


def warn_sign(c, x, y, s=1.0, a=1.0, t=0):
    poly(c, [(x, y - 120 * s), (x + 130 * s, y + 100 * s), (x - 130 * s, y + 100 * s)], 'amber', a)
    poly(c, [(x, y - 90 * s), (x + 104 * s, y + 84 * s), (x - 104 * s, y + 84 * s)], (30, 30, 30), a)
    poly(c, [(x - 70 * s, y + 70 * s), (x + 50 * s, y - 30 * s), (x + 70 * s, y + 70 * s)], (230, 230, 230), a)
    for k in range(4):
        circle(c, x - 20 * s + k * 18 * s, y + 20 * s + (k % 2) * 14 * s, 10 * s, (230, 230, 230), a)


def snowflake(c, x, y, r=60, a=1.0, ang=0.0, col='white', w=None):
    w = w or max(2, r * 0.1)
    pe = P(col, a, stroke=w)
    for k in range(6):
        aa = ang + k * math.pi / 3
        ex, ey = x + math.cos(aa) * r, y + math.sin(aa) * r
        c.drawLine(x, y, ex, ey, pe)
        for f in (0.5, 0.75):
            bx, by = x + math.cos(aa) * r * f, y + math.sin(aa) * r * f
            for d in (-1, 1):
                c.drawLine(bx, by, bx + math.cos(aa + d * 0.8) * r * 0.25, by + math.sin(aa + d * 0.8) * r * 0.25, pe)


def journal(c, x, y, w=360, h=480, a=1.0, title_='Communications\nEarth & Environment', date='JAN 2021', rot=0):
    c.save(); c.translate(x, y); c.rotate(rot)
    rrect(c, -w / 2, -h / 2, w, h, 10, (236, 238, 240), a, shadow=True)
    rrect(c, -w / 2, -h / 2, w, h * 0.3, 10, (30, 90, 110), a)
    c.drawRect(skia.Rect(-w / 2, -h / 2 + h * 0.2, w / 2, -h / 2 + h * 0.3), P((30, 90, 110), a))
    text(c, title_, 0, -h / 2 + 52, 30, 'serif', 400, 'cream', alpha=a, shadow=False, maxw=w - 30, lh=1.1)
    # cover art: a slope with a slab
    poly(c, [(-w * 0.4, h * 0.25), (w * 0.4, -h * 0.05), (w * 0.4, h * 0.25)], (180, 200, 214), a)
    poly(c, [(w * 0.05, h * 0.1), (w * 0.3, h * 0.02), (w * 0.32, h * 0.08), (w * 0.07, h * 0.16)], (255, 255, 255), a)
    text(c, date, 0, h / 2 - 40, 40, 'black', 400, (30, 90, 110), alpha=a, shadow=False)
    c.restore()


def drone(c, x, y, s=1.0, a=1.0, t=0, col='cream'):
    rrect(c, x - 40 * s, y - 14 * s, 80 * s, 28 * s, 10 * s, col, a)
    for k in (-1, 1):
        c.drawLine(x, y, x + k * 80 * s, y - 20 * s, P(col, a, stroke=6 * s))
        w_ = abs(math.sin(t * 40 + k)) * 46 * s + 8 * s
        c.drawLine(x + k * 80 * s - w_, y - 26 * s, x + k * 80 * s + w_, y - 26 * s, P(col, a * 0.8, stroke=4 * s))
    circle(c, x, y + 18 * s, 8 * s, 'red', a)


def studio(c, x, y, s=1.0, a=1.0, col=(120, 110, 150)):
    for k in range(3):
        bx = x - 220 * s + k * 150 * s
        pa = skia.Path(); pa.addArc(skia.Rect(bx, y - 230 * s, bx + 140 * s, y - 90 * s), 180, 180); pa.lineTo(bx + 140 * s, y); pa.lineTo(bx, y); pa.close()
        c.drawPath(pa, P(shade(col, 1 + 0.08 * k), a))
        rrect(c, bx + 50 * s, y - 70 * s, 40 * s, 70 * s, 6, (40, 36, 50), a)
    text(c, 'STUDIO', x - 70 * s + 70 * s, y - 120 * s, 40 * s, 'black', 400, 'cream', alpha=a, shadow=False)


def laptop(c, x, y, s=1.0, a=1.0, t=0, code=1.0):
    rrect(c, x - 200 * s, y - 260 * s, 400 * s, 250 * s, 14 * s, (60, 66, 72), a, shadow=True)
    rrect(c, x - 184 * s, y - 244 * s, 368 * s, 218 * s, 6 * s, (14, 22, 28), a)
    poly(c, [(x - 240 * s, y), (x + 240 * s, y), (x + 200 * s, y - 14 * s), (x - 200 * s, y - 14 * s)], (90, 96, 102), a)
    cols = [(120, 200, 230), 'amber', (150, 220, 140), 'cream']
    for k in range(8):
        q = clamp(code * 8 - k)
        if q <= 0:
            break
        ind = (k * 3) % 4
        L = (100 + (k * 53) % 180) * q
        c.drawLine(x - 160 * s + ind * 18 * s, y - 220 * s + k * 24 * s, x - 160 * s + ind * 18 * s + L * s, y - 220 * s + k * 24 * s,
                   P(cols[k % 4], a, stroke=8 * s))


def crash_sled(c, x, y, s=1.0, a=1.0, t=0, move=0.0):
    """1970s crash-test sled on rails with a seat and a belt (no body)."""
    c.drawLine(x - 400 * s, y + 30 * s, x + 400 * s, y + 30 * s, P((120, 120, 120), a, stroke=8 * s))
    for k in range(9):
        c.drawLine(x - 380 * s + k * 95 * s, y + 30 * s, x - 380 * s + k * 95 * s, y + 46 * s, P((90, 90, 90), a, stroke=8 * s))
    sx = x + move * 120 * s
    rrect(c, sx - 160 * s, y - 30 * s, 320 * s, 50 * s, 8 * s, (170, 150, 60), a)
    for k in range(6):
        if k % 2 == 0:
            c.drawRect(skia.Rect(sx - 160 * s + k * 53 * s, y - 30 * s, sx - 107 * s + k * 53 * s, y + 20 * s), P((30, 30, 30), a * 0.9))
    # seat
    rrect(c, sx - 60 * s, y - 90 * s, 120 * s, 60 * s, 12 * s, (90, 100, 110), a)
    rrect(c, sx - 80 * s, y - 230 * s, 40 * s, 200 * s, 14 * s, (90, 100, 110), a)
    # belt (diagonal + lap)
    c.drawLine(sx - 60 * s, y - 210 * s, sx + 40 * s, y - 70 * s, P('amber', a, stroke=14 * s))
    c.drawLine(sx - 64 * s, y - 70 * s, sx + 60 * s, y - 70 * s, P('amber', a, stroke=14 * s))
    rrect(c, sx + 30 * s, y - 84 * s, 30 * s, 28 * s, 4 * s, (200, 200, 200), a)
    # wall / barrier
    rrect(c, x + 340 * s, y - 220 * s, 50 * s, 260 * s, 6, (100, 60, 50), a)


def dial(c, x, y, r=150, frac=0.0, a=1.0, label='', zone=0.7, t=0):
    pa = skia.Path(); pa.addArc(skia.Rect(x - r, y - r, x + r, y + r), 180, 180 * zone)
    c.drawPath(pa, P((60, 110, 120), a, stroke=r * 0.16, cap='butt'))
    pa = skia.Path(); pa.addArc(skia.Rect(x - r, y - r, x + r, y + r), 180 + 180 * zone, 180 * (1 - zone))
    c.drawPath(pa, P('red', a, stroke=r * 0.16, cap='butt'))
    ang = math.pi + math.pi * clamp(frac + 0.01 * math.sin(t * 9))
    c.drawLine(x, y, x + math.cos(ang) * r * 0.86, y + math.sin(ang) * r * 0.86, P('cream', a, stroke=r * 0.05))
    circle(c, x, y, r * 0.09, 'cream', a)
    if label:
        text(c, label, x, y + r * 0.42, r * 0.22, 'sans', 800, 'cream', alpha=a, track=2, maxw=r * 2.6)


def balance(c, x, y, tilt, a=1.0, lfn=None, rfn=None, arm=360, col='cream'):
    poly(c, [(x - 60, y + 300), (x + 60, y + 300), (x + 14, y), (x - 14, y)], col, a)
    ang = tilt * 0.25
    lx, ly = x - math.cos(ang) * arm, y - math.sin(ang) * arm
    rx, ry = x + math.cos(ang) * arm, y + math.sin(ang) * arm
    c.drawLine(lx, ly, rx, ry, P(col, a, stroke=12))
    circle(c, x, y, 18, 'amber', a)
    for (px, py, fn) in ((lx, ly, lfn), (rx, ry, rfn)):
        c.drawLine(px, py, px - 80, py + 140, P(col, a * 0.8, stroke=3)); c.drawLine(px, py, px + 80, py + 140, P(col, a * 0.8, stroke=3))
        pa = skia.Path(); pa.addArc(skia.Rect(px - 110, py + 90, px + 110, py + 190), 0, 180); pa.close()
        c.drawPath(pa, P(col, a))
        if fn:
            fn(c, px, py + 140)


def fox(c, x, y, s=1.0, a=1.0, col=(40, 50, 56)):
    c.drawOval(skia.Rect(x - 60 * s, y - 50 * s, x + 40 * s, y - 10 * s), P(col, a))
    poly(c, [(x + 30 * s, y - 50 * s), (x + 80 * s, y - 64 * s), (x + 92 * s, y - 44 * s), (x + 40 * s, y - 24 * s)], col, a)
    poly(c, [(x + 56 * s, y - 60 * s), (x + 62 * s, y - 86 * s), (x + 74 * s, y - 62 * s)], col, a)
    for k in (-40, -20, 10, 26):
        c.drawLine(x + k * s, y - 20 * s, x + k * s, y, P(col, a, stroke=7 * s))
    bezier(c, [(x - 56 * s, y - 34 * s), (x - 110 * s, y - 40 * s), (x - 130 * s, y - 10 * s)], col, a, 18 * s)


def protractor(c, x, y, r, ang_deg, a=1.0, label=None, col='amber', ref=None, size=56, base_dir=-1):
    """Angle arc at vertex (x, y) between the horizontal (towards base_dir) and a line rising at ang_deg."""
    c.drawLine(x, y, x + base_dir * r * 1.25, y, P('cream', a * 0.7, stroke=3))
    ex = x + base_dir * math.cos(math.radians(ang_deg)) * r * 1.25; ey = y - math.sin(math.radians(ang_deg)) * r * 1.25
    pa = skia.Path()
    if base_dir < 0:
        pa.addArc(skia.Rect(x - r, y - r, x + r, y + r), 180, ang_deg)
    else:
        pa.addArc(skia.Rect(x - r, y - r, x + r, y + r), -ang_deg, ang_deg)
    c.drawPath(pa, P(col, a, stroke=7))
    if ref:
        rx = x + base_dir * math.cos(math.radians(ref)) * r * 1.6; ry = y - math.sin(math.radians(ref)) * r * 1.6
        line(c, x, y, rx, ry, 'red', a, 4, 1, dash=[16, 10])
    if label:
        mid = math.radians(ang_deg / 2)
        tag(c, label, x + base_dir * math.cos(mid) * (r + 90), y - math.sin(mid) * (r + 60) + 16, size, col, 'ink', a, name='black', weight=400)


def knife(c, x, y, s=1.0, ang=0.0, a=1.0):
    c.save(); c.translate(x, y); c.rotate(math.degrees(ang)); c.scale(s, s)
    rrect(c, -120, -14, 90, 28, 10, (80, 54, 36), a)
    poly(c, [(-30, -12), (90, -6), (120, 4), (-30, 12)], (210, 220, 226), a)
    c.drawLine(-28, -4, 100, -1, P('white', a * 0.6, stroke=2))
    c.restore()


def shovel(c, x, y, s=1.0, ang=0.0, a=1.0):
    c.save(); c.translate(x, y); c.rotate(math.degrees(ang)); c.scale(s, s)
    c.drawLine(0, -170, 0, 0, P(WOOD, a, stroke=12))
    rrect(c, -28, -194, 56, 24, 8, WOODD, a)
    poly(c, [(-40, 0), (40, 0), (34, 70), (0, 92), (-34, 70)], (170, 180, 186), a)
    c.restore()


def knot(c, x, y, s=1.0, a=1.0, col=(220, 200, 160)):
    pe = P(col, a, stroke=10 * s)
    for k in range(3):
        c.drawOval(skia.Rect(x - 40 * s + k * 20 * s, y - 30 * s, x + 0 * s + k * 20 * s, y + 30 * s), pe)
    c.drawLine(x - 90 * s, y + 10 * s, x - 40 * s, y, pe); c.drawLine(x + 40 * s, y, x + 90 * s, y + 16 * s, pe)


def memorial(c, x, y, s=1.0, a=1.0):
    rrect(c, x - 70 * s, y - 40 * s, 140 * s, 40 * s, 6, (90, 96, 100), a)
    poly(c, [(x - 50 * s, y - 40 * s), (x - 40 * s, y - 220 * s), (x + 40 * s, y - 220 * s), (x + 50 * s, y - 40 * s)], (120, 128, 132), a)
    rrect(c, x - 32 * s, y - 190 * s, 64 * s, 80 * s, 6, (210, 200, 170), a * 0.9)
    for k in range(4):
        c.drawLine(x - 22 * s, y - 172 * s + k * 16 * s, x + 22 * s, y - 172 * s + k * 16 * s, P(INKP, a * 0.5, stroke=3 * s))


def researcher(c, x, y, h=360, a=1.0, col=(150, 186, 196), glasses=False):
    silhouette(c, x, y, h, col, a)
    if glasses:
        for k in (-1, 1):
            circle(c, x + k * h * 0.045, y - h * 0.74 - h * 0.12 * 1.15, h * 0.035, INKC, a, stroke=3)


def quote_card(c, t, dur, s, who='', y=430, size=60, a=None, maxw=1300, t0=0.0, rv=None, col='cream', qcol='amber', box=True, h=None):
    a = fade_io(t, dur, 0.25, 0.3) if a is None else a
    th = text_height(s, size, 'serif', 400, maxw)
    if box:
        hh = h or th + 170
        rrect(c, W / 2 - maxw / 2 - 90, y - size - 70, maxw + 180, hh, 26, INKC, a * 0.78, shadow=True)
        rrect(c, W / 2 - maxw / 2 - 90, y - size - 70, maxw + 180, hh, 26, None, a, stroke=(qcol, 3))
    text(c, '\u201C', W / 2 - maxw / 2 - 40, y + 70, 220, 'serif', 400, qcol, alpha=a * 0.9, align='left', shadow=False)
    rv = clamp((t - t0) / max(1.2, dur * 0.55)) if rv is None else rv
    text(c, s, W / 2, y, size, 'serif', 400, col, alpha=a, maxw=maxw, reveal=rv)
    if who:
        text(c, '\u2014 ' + who, W / 2, y + th + 30, 38, 'sans', 700, 'muted', alpha=a * prog(t, t0 + 0.8, 0.5))
    return th


def particles_block(c, cx, cy, t, phase, n_x=44, n_y=18, sp=13, a=1.0, col=SNOW, push=0.0, seed=5):
    """MPM-style snow block made of particles. phase 0..1: intact -> fractured chunks -> flowing powder."""
    r = rnd(seed, (n_x * n_y, 3))
    pts_by_col = {}
    w = n_x * sp; h = n_y * sp
    for j in range(n_y):
        for i in range(n_x):
            k = j * n_x + i
            x = cx - w / 2 + i * sp; y = cy - h / 2 + j * sp
            # chunk id (4 x 2 chunks)
            ch = (i * 4 // n_x) + 4 * (j * 2 // n_y)
            f1 = clamp(phase * 3)          # crack apart
            f2 = clamp(phase * 3 - 1)      # drift apart / tumble
            f3 = clamp(phase * 3 - 2)      # flow
            chx = (ch % 4 - 1.5) * 18 * f1 + (ch % 4) * 60 * f2
            chy = (ch // 4) * 14 * f1 + (ch % 4) * 20 * f2
            fx = (r[k][0] - 0.3) * 520 * f3 + push * 60 * (j / n_y)
            fy = (1 - j / n_y) * 160 * f3 * r[k][1] + 40 * f3 * math.sin(t * 2 + k)
            pts_by_col.setdefault(k % 3, []).append(skia.Point(x + chx + fx, y + chy + fy))
    for kk, pts in pts_by_col.items():
        pe = P(lerp_col(col, ICE, kk * 0.25), a, stroke=sp * 0.72, cap='round')
        c.drawPoints(skia.Canvas.kPoints_PointMode, pts, pe)


def snow_cloud(c, cx, cy, t, a=1.0, n=420, r=300, col=SNOW, seed=17):
    """A tumbling cloud of snow particles (generic simulation look)."""
    q = rnd(seed, (n, 4))
    groups = {0: [], 1: [], 2: []}
    for i in range(n):
        rr, ang0, sp, z = q[i]
        rad = r * (0.15 + 0.85 * rr ** 0.7)
        ang = ang0 * 6.283 + t * (0.6 + sp * 0.8) * (1.4 - rr)
        x = cx + math.cos(ang) * rad * 1.25 + 30 * math.sin(t * 1.3 + i)
        y = cy + math.sin(ang) * rad * 0.55 + rad * 0.25 * math.sin(ang * 2 + t) + 40 * math.sin(t * 0.7 + rr * 5)
        groups[int(z * 3)].append(skia.Point(x, y))
    for k, pts in groups.items():
        c.drawPoints(skia.Canvas.kPoints_PointMode, pts, P(lerp_col(col, ICE, k * 0.3), a * (0.55 + 0.2 * k), stroke=5 + k * 3))


def boot(c, x, y, s=1.0, a=1.0, col=(96, 64, 42)):
    poly(c, [(x - 30 * s, y - 110 * s), (x + 22 * s, y - 110 * s), (x + 24 * s, y - 40 * s), (x + 80 * s, y - 24 * s), (x + 86 * s, y), (x - 34 * s, y)], col, a)
    c.drawRect(skia.Rect(x - 36 * s, y - 8 * s, x + 88 * s, y + 4 * s), P((40, 28, 20), a))
    for k in range(3):
        c.drawLine(x - 20 * s, y - 92 * s + k * 18 * s, x + 14 * s, y - 92 * s + k * 18 * s, P((220, 200, 160), a * 0.8, stroke=3 * s))


def plate(c, x, y, s=1.0, a=1.0):
    c.drawOval(skia.Rect(x - 110 * s, y - 34 * s, x + 110 * s, y + 34 * s), P((220, 226, 228), a))
    c.drawOval(skia.Rect(x - 80 * s, y - 22 * s, x + 80 * s, y + 22 * s), P((196, 204, 208), a))
    for k in range(4):
        rrect(c, x - 60 * s + k * 30 * s, y - 26 * s - (k % 2) * 4 * s, 26 * s, 34 * s, 6 * s, (226, 150, 120) if k % 2 else (210, 170, 110), a)


def jackets(c, x, y, s=1.0, a=1.0):
    cols = [(70, 96, 120), (120, 70, 64), (90, 110, 80)]
    for k in range(3):
        rrect(c, x - 100 * s, y - 40 * s - k * 40 * s, 200 * s, 40 * s, 10 * s, cols[k], a)
        c.drawLine(x - 70 * s, y - 20 * s - k * 40 * s, x + 70 * s, y - 20 * s - k * 40 * s, P(shade(cols[k], 1.3), a * 0.6, stroke=3 * s))


def near_y(x):
    return 1000 - (x - 0) * 0.16 + 26 * math.sin(x * 0.004 + 0.5)


def winter_night(c, t, horizon=780, moon_=(1560, 190), star_a=0.9):
    sky(c, (4, 12, 24), (28, 66, 84), horizon)
    stars(c, t, star_a, 120, horizon - 120)
    if moon_:
        moon(c, moon_[0], moon_[1], 42, 0.9)


# =====================================================================================
# COLD OPEN
# =====================================================================================
def b0(c, t, dur, ctx):
    u = t / dur
    z = kf(t, [(0, 1.0), (dur * 0.35, 1.05), (dur, 1.9)], smooth)
    cx_ = kf(t, [(0, 960), (dur * 0.35, 980), (dur, 1340)], smooth)
    cy_ = kf(t, [(0, 540), (dur * 0.35, 560), (dur, 700)], smooth)
    with look(c, z, cx_, cy_):
        winter_night(c, t, 820)
        ridge(c, 600, 70, (64, 96, 116), 1, seed=1, light=(120, 150, 170))
        ridge(c, 690, 50, (96, 128, 148), 1, seed=2, light=(150, 180, 196))
        wind_streaks(c, t, 0.9, 300, 700, 18, 700, 12)
        # near slope
        pts = [(x, near_y(x)) for x in range(-800, 2800, 40)]
        poly(c, pts + [(2800, 2200), (-800, 2200)], (178, 202, 216), 1)
        c.drawPath(path(pts, close=False), P('white', 0.8, stroke=4))
        for k in range(1, 5):
            c.drawPath(path([(x, near_y(x) + k * 60 + 12 * math.sin(x * 0.01 + k)) for x in range(-800, 2800, 60)], close=False),
                       P((150, 178, 196), 0.6, stroke=3))
        # half-buried tent
        tx = 1350; ty = near_y(tx) + 6
        gl = 0.5 + 0.5 * math.sin(t * 2.5)
        glow(c, tx, ty - 40, 260, 'amber', 0.25 + 0.15 * gl)
        tent_side(c, tx, ty, 260, 86, 1, (60, 52, 40), sag=0.85, snow=0.55, outline=True)
        # five searchers skiing up in a line
        for k in range(5):
            x = lerp(300, 1150, smooth(clamp(u * 1.05))) - k * 150
            skier(c, x, near_y(x) + 4, 125, t + k * 0.4, (22, 36, 48), 1, 1, True, True, 0.35)
        blowing_snow(c, t, 0.8, 120, 320, 50, x0=-400, x1=2400, y0=-200, y1=1300)
    # big out-of-focus flakes in the foreground (depth)
    r = rnd(404, (18, 3))
    for i in range(18):
        x, y, s = r[i]
        xx = (x * (W + 400) + t * (420 + 200 * s)) % (W + 400) - 200
        yy = (y * (H + 300) + t * (90 + 60 * s)) % (H + 300) - 150
        c.drawCircle(xx, yy, 8 + 14 * s, P('white', 0.25 + 0.2 * s, blur=6 + 6 * s))
    a1 = win(t, 0.2, dur - 0.4)
    date_box(c, '26 FEB 1959', 260, 140, a1 * prog(t, 0.2, 0.4), 62)
    kick(c, 'Northern Ural Mountains', 1000, t, win(t, cue(ctx, dur, "Russia's"), dur - 0.3), 'cream', 34)
    if t > cue(ctx, dur, 'and find a tent'):
        tag(c, 'A TENT, HALF BURIED', W / 2, 900, 58, 'amber', 'ink', prog(t, cue(ctx, dur, 'and find a tent'), 0.4), name='black', weight=400)


def tent_end(c, cx, by, w, h, a=1.0, glow_=1.0, t=0, ground=True):
    """End view of the tent as a big triangle cutaway."""
    glow(c, cx, by - h * 0.4, w * 0.9, 'amber', 0.35 * a * glow_)
    poly(c, [(cx - w / 2, by), (cx, by - h), (cx + w / 2, by)], (70, 44, 20), a)
    p = skia.Paint(); p.setShader(skia.GradientShader.MakeRadial((cx, by - h * 0.3), w * 0.6, [C((150, 96, 34), a * glow_), C((70, 44, 20), a * 0.0)]))
    c.drawPath(path([(cx - w / 2, by), (cx, by - h), (cx + w / 2, by)]), p)
    c.drawPath(path([(cx - w / 2, by), (cx, by - h), (cx + w / 2, by)]), P('amber', a, stroke=10))
    c.drawLine(cx, by - h - 40, cx, by - h + 10, P(WOODD, a, stroke=12))
    if ground:
        c.drawRect(skia.Rect(-600, by, W + 600, by + 600), P((150, 180, 198), a))
        c.drawLine(-600, by, W + 600, by, P('white', a * 0.7, stroke=4))


def b1(c, t, dur, ctx):
    with cam(c, t, dur, (1.0, 1.06), ((0, 0), (0, -10))):
        blowing_snow(c, t, 0.7, 90, 300, 40)
        tent_end(c, 960, 900, 1240, 600, 1, 1, t)
        items = [('Boots', 'BOOTS', boot), ('Food', 'FOOD', plate), ('Warm clothes', 'WARM CLOTHES', jackets)]
        for k, (ph, lab, fn) in enumerate(items):
            t0 = cue(ctx, dur, ph) - 0.1
            p = prog(t, t0, 0.45, back)
            if p <= 0:
                continue
            x = 600 + k * 360; y = 840
            c.save(); c.translate(x, y); c.scale(p * 1.25, p * 1.25)
            if fn is boot:
                boot(c, -60, 0, 0.9, 1); boot(c, 40, 0, 0.9, 1, (80, 54, 36))
            elif fn is plate:
                plate(c, 0, -20, 0.95, 1)
            else:
                jackets(c, 0, 0, 0.9, 1)
            c.restore()
            text(c, lab, x, 990, 46, 'black', 400, INKC, alpha=clamp(p), shadow=False)
    tl = cue(ctx, dur, 'all left behind')
    kick(c, 'Inside the tent', 120, t, win(t, 0, tl), 'amber', 36)
    if t > tl - 0.2:
        headline(c, 'ALL LEFT BEHIND', 190, t, tl - 0.1, 96, 'cream')


def b2(c, t, dur, ctx):
    tc = cue(ctx, dur, 'Investigators')
    cp = prog(t, 0.3, max(0.8, tc - 0.4), ease_io)
    shake = 6 * math.sin(t * 50) * clamp(1 - abs(cp - 0.5) * 2.5) if 0 < cp < 1 else 0
    with cam(c, t, dur, (1.04, 1.14), ((shake, 0), (shake - 30, 10))):
        # fabric close-up (seen from the inside)
        p = skia.Paint(); p.setShader(skia.GradientShader.MakeRadial((960, 540), 1200, [C((150, 100, 40)), C((70, 44, 20))]))
        c.drawRect(skia.Rect(-300, -300, W + 300, H + 300), p)
        for k in range(-20, 80):
            c.drawLine(-300, k * 22, W + 300, k * 22 + 40, P((110, 72, 30), 0.35, stroke=2))
        for k in range(-20, 110):
            c.drawLine(k * 22, -300, k * 22 - 40, H + 300, P((180, 124, 56), 0.15, stroke=2))
        A = (420, 260); B = (1500, 800)
        L = math.dist(A, B); ang = math.atan2(B[1] - A[1], B[0] - A[0])
        nx, ny = -math.sin(ang), math.cos(ang)
        if cp > 0:
            open_ = 70 * ease_out(prog(t, tc - 0.3, 1.2)) + 18
            pts_a = []; pts_b = []
            n = 24
            for k in range(n + 1):
                f = k / n * cp
                bx, by = lerp(A[0], B[0], f), lerp(A[1], B[1], f)
                wv = math.sin(math.pi * (k / n)) * open_ * (1 + 0.25 * math.sin(k * 2.3))
                jag = (6 if k % 2 else -6)
                pts_a.append((bx + nx * (wv + jag), by + ny * (wv + jag))); pts_b.append((bx - nx * (wv - jag), by - ny * (wv - jag)))
            hole = path(pts_a + pts_b[::-1])
            c.save(); c.clipPath(hole, doAntiAlias=True)
            sky(c, (4, 12, 24), (28, 66, 84), 1100, 1, -100)
            stars(c, t, 1, 80, 1000)
            blowing_snow(c, t, 1, 80, 500, 60)
            c.restore()
            c.drawPath(hole, P('amber', 1, stroke=7))
            glow(c, *mover([A, B], cp), 120, 'amber', 0.6)
            # torn threads
            for k in range(0, n, 2):
                q = pts_a[k]; r_ = pts_b[k]
                c.drawLine(q[0], q[1], q[0] + nx * 14, q[1] + ny * 14, P((200, 150, 80), 0.8, stroke=2))
                c.drawLine(r_[0], r_[1], r_[0] - nx * 14, r_[1] - ny * 14, P((200, 150, 80), 0.8, stroke=2))
            tip = mover([A, B], cp)
            if cp < 1:
                knife(c, tip[0] - math.cos(ang) * 60, tip[1] - math.sin(ang) * 60, 1.4, ang, 1)
            # outward arrows
            ap = prog(t, tc, 0.6)
            for k in range(4):
                f = 0.2 + k * 0.2
                bx, by = lerp(A[0], B[0], f), lerp(A[1], B[1], f)
                for d in (-1, 1):
                    sx, sy = bx + d * nx * 40, by + d * ny * 40
                    arrow(c, sx, sy, sx + d * nx * 140, sy + d * ny * 140, 'cream', ap * 0.9, 7, ap, 26)
    kick(c, 'One wall slashed open', 110, t, win(t, 0.1, tc), 'amber', 36)
    ts = cue(ctx, dur, 'cut from the inside')
    stamp(c, 'CUT FROM THE INSIDE', W / 2, 960, t, ts - 0.1, 76, 'amber', -4)


def b3(c, t, dur, ctx):
    tp = prog(t, 0.2, dur * 0.8, smooth)
    zz = kf(t, [(0, 1.6), (dur, 1.05)], smooth)
    fx, fy = mover(ROUTE, min(0.9, tp * 0.95 + 0.05))
    cxw = lerp(TENT_P[0] + 300, 960, smooth(t / dur)); cyw = lerp(TENT_P[1] + 200, 560, smooth(t / dur))
    with look(c, zz, cxw, cyw):
        topdown(c, t, 1, tp, None, 1, 0, 0.6)
    kick(c, 'Tracks of eight or nine people', 90, t, fade_io(t, dur), 'cream', 36)
    for k, (ph, lab, kind) in enumerate((('Some in socks', 'SOCKS', 'sock'), ('Some in socks', 'ONE BOOT', 'boot'), ('barefoot', 'BARE FOOT', 'bare'))):
        t0 = cue(ctx, dur, ph) - 0.1 + (0.35 if k == 1 else 0)
        p = prog(t, t0, 0.45, back)
        if p <= 0:
            continue
        x = 1340 + k * 190; y = 230
        circle(c, x, y, 80 * p, INKC, 0.85); circle(c, x, y, 80 * p, 'amber', 1, stroke=4)
        footprint(c, x - 18, y + 8, -math.pi / 2, kind, 2.4 * p, (170, 200, 216), 1)
        footprint(c, x + 18, y - 10, -math.pi / 2, kind, 2.4 * p, (170, 200, 216), 1)
        text(c, lab, x, y + 125, 32, 'black', 400, 'cream', alpha=clamp(p), maxw=240)


def b4(c, t, dur, ctx):
    tn = cue(ctx, dur, 'None came back')
    with cam(c, t, dur, (1.0, 1.05)):
        winter_night(c, t, 760, (300, 180))
        ridge(c, 640, 40, (64, 96, 116), 1, seed=5, light=(120, 150, 170))
        pts = [(x, 760 + 20 * math.sin(x * 0.003)) for x in range(-300, 2300, 40)]
        poly(c, pts + [(2300, 1500), (-300, 1500)], (150, 178, 196), 1)
        c.drawPath(path(pts, close=False), P('white', 0.8, stroke=4))
        blowing_snow(c, t, 0.7, 110, 380, 40)
        for k in range(9):
            x = 330 + k * 150
            y = 760 + 20 * math.sin(x * 0.003) + 4
            p = prog(t, 0.1 + k * 0.08, 0.4, back)
            fo = prog(t, tn - 0.6 + k * (dur - tn) / 11, 0.7)
            if p <= 0:
                continue
            c.save(); c.translate(x, y); c.scale(1, p)
            silhouette(c, 0, 0, 230, 'cream', (1 - fo) * 0.95)
            silhouette(c, 0, 0, 230, 'cream', fo * 0.6, fill=False)
            c.restore()
        thermometer(c, 1780, 900, 560, lerp(0.62, 0.06, prog(t, 0.5, dur - 0.8, smooth)), 1, None, (110, 190, 240))
    text(c, 'NINE EXPERIENCED HIKERS', W / 2, 180, 72, 'black', 400, 'cream', alpha=win(t, 0.1, tn + 0.2), reveal=prog(t, 0.1, 1.2))
    if t > tn - 0.1:
        headline(c, 'NONE CAME BACK', 200, t, tn - 0.1, 96, 'amber')


def b5(c, t, dur, ctx):
    with cam(c, t, dur, (1.0, 1.07)):
        cards = [('Yetis', 'YETI?', 'yeti'), ('rockets', 'ROCKETS?', 'rocket'), ('silent sound', 'SILENT SOUND?', 'sound')]
        for k, (ph, lab, kind) in enumerate(cards):
            t0 = cue(ctx, dur, ph) - 0.2
            p = prog(t, t0, 0.5, ease_out)
            if p <= 0:
                continue
            x = 400 + k * 560; y = 560
            c.save(); c.translate(x, y); c.rotate((1 - p) * 30); c.scale(max(0.02, abs(math.cos((1 - p) * math.pi / 2))), 1)
            rrect(c, -230, -290, 460, 560, 26, (18, 34, 44), 1, shadow=True)
            rrect(c, -230, -290, 460, 560, 26, None, 1, stroke=('amber', 4))
            if kind == 'yeti':
                yeti_print(c, 0, -10, 1.3, 1, (170, 196, 210))
            elif kind == 'rocket':
                for j in range(14):
                    circle(c, -150 + j * 12, 120 - j * 14 - (j * j) * 0.4, 12 - j * 0.5, 'amber', 0.08 + j * 0.03)
                rocket(c, 60, -110, 1.6, -0.85, 1, t)
            else:
                speaker(c, -40, -20, 1.6, 1, t)
            text(c, lab, 0, 215, 44 if len(lab) < 10 else 36, 'black', 400, 'cream', shadow=False, maxw=430)
            c.restore()
            qp = prog(t, t0 + 0.3, 0.4, back)
            qmark(c, x + 190, y - 270, 160 * qp, 'amber', clamp(qp))
    text(c, 'BLAMED FOR 60 YEARS', W / 2, 150, 54, 'sans', 800, 'muted', alpha=fade_io(t, dur) * prog(t, 0.2, 0.5), track=4)


def b6(c, t, dur, ctx):
    a = fade_io(t, dur, 0.2, 0.3)
    tf = cue(ctx, dur, 'with snow code')
    with cam(c, t, dur, (1.0, 1.05)):
        for k in range(2):
            pr = prog(t, 0.15 + k * 0.3, 0.6)
            cx = 520 + k * 880
            rrect(c, cx - 400, 250 + (1 - pr) * 40, 800, 620, 24, (14, 30, 40), a * pr * 0.92, shadow=True)
            rrect(c, cx - 400, 250 + (1 - pr) * 40, 800, 620, 24, None, a * pr, stroke=((90, 130, 140), 2))
        # left: tumbling snow particles
        pl = prog(t, 0.2, 0.6)
        c.save(); c.clipRect(skia.Rect(130, 260, 910, 860))
        snow_cloud(c, 520, 540, t, a * pl)
        c.restore()
        text(c, 'ANIMATION SNOW CODE', 520, 820, 40, 'black', 400, 'cream', alpha=a * prog(t, tf, 0.5))
        # right: crash-test sled + 1970s stamp
        pr = prog(t, 0.5, 0.6)
        c.save(); c.translate(1380, 660); c.scale(0.92, 0.92)
        crash_sled(c, 0, 0, 1.0, a * pr, t, 0.5 + 0.5 * math.sin(t * 1.6))
        c.restore()
        stamp(c, '1970s', 1400, 420, t, 0.9, 64, 'amber', -6, a)
        text(c, 'CRASH TESTS', 1400, 820, 40, 'black', 400, 'cream', alpha=a * pr)
    headline(c, '2021 STUDY', 170, t, cue(ctx, dur, 'in 2021') - 0.1, 100, 'amber')


def b7(c, t, dur, ctx):
    tq = cue(ctx, dur, 'what still')
    end = clamp((t - (dur - 0.45)) / 0.3)
    with cam(c, t, dur, (1.0, 1.1)):
        c.drawRect(skia.Rect(-200, -200, W + 200, H + 200), P((6, 16, 24)))
        # dark map of the slope
        c.save(); c.translate(W / 2, H / 2); c.scale(0.8, 0.8); c.translate(-W / 2, -H / 2)
        c.translate(W / 2 - TENT_P[0] * 1.0, H / 2 - 40 - TENT_P[1])
        topdown(c, t, 0.35, 1.0, 0.7, 1, 0, 0.6)
        c.restore()
        c.drawRect(skia.Rect(-200, -200, W + 200, H + 200), P((4, 10, 18), 0.55))
        tx, ty = W / 2, H / 2 - 40
        glow(c, tx, ty, 140, 'amber', 0.5)
        tent_top(c, tx, ty, 110, 42, 1, -0.45, cut=1)
        ang = t * 1.3
        mx = lerp(1550, tx + 40, prog(t, 0.2, dur * 0.6, ease_io)) + math.cos(ang) * 30
        my = lerp(260, ty + 20, prog(t, 0.2, dur * 0.6, ease_io)) + math.sin(ang) * 20
        glow(c, mx, my, 150, 'cream', 0.15)
        magnifier(c, mx, my, 120, 'cream', 1)
    headline(c, 'WHAT REALLY HAPPENED?', 930, t, cue(ctx, dur, 'what the best') - 0.2, 92, 'cream')
    if t > tq:
        tag(c, '...and what still doesn\u2019t fit', W / 2, 1010, 44, 'amber', 'ink', prog(t, tq, 0.4))
    if end > 0:
        c.drawRect(skia.Rect(-10, -10, W + 10, H + 10), P('black', end))


# =====================================================================================
# CHAPTER 1: Ten friends, one mountain
# =====================================================================================
def russia_view(c, t, dur, a=1.0, z0=(80.0, 61.0, 1.35), z1=(61.0, 59.0, 5.2), t0=0.0, t1=None, fn=ease_io):
    t1 = dur if t1 is None else t1
    p = fn(clamp((t - t0) / max(0.01, t1 - t0)))
    lon = lerp(z0[0], z1[0], p); lat = lerp(z0[1], z1[1], p)
    s = math.exp(lerp(math.log(z0[2]), math.log(z1[2]), p))
    to = wmap(c, *geo(lon, lat), s, a, hl={'ru': RU_HL})
    return to, s


def b8(c, t, dur, ctx):
    a = fade_io(t, dur, 0.2, 0.3)
    tp = cue(ctx, dur, 'ten people')
    to, s = russia_view(c, t, dur, a, (85.0, 62.0, 1.3), (60.0, 59.3, 9.0), 0.2, tp + 1.2)
    urals_ridge(c, to, a * prog(t, 0.3, 0.8))
    if s < 4.0:
        x, y = gto(to, 90, 62)
        text(c, 'RUSSIA', x, y, 90, 'black', 400, 'cream', alpha=a * 0.6 * clamp((4.0 - s) / 1.0))
    ux, uy = gto(to, 57.5, 60.5)
    text(c, 'URAL MOUNTAINS', ux - 40, uy, 40, 'sans', 800, (190, 215, 220), align='right', alpha=a * 0.8 * prog(t, 0.6, 0.6) * clamp((7.0 - s) / 2.0), track=3)
    sx, sy = gto(to, *SVERD)
    tpin = cue(ctx, dur, 'Sverdlovsk') - 0.2
    pin(c, sx, sy, t, None, a, tpin)
    if t > tpin:
        pr = prog(t, tpin, 0.4)
        tag(c, 'Sverdlovsk', sx + 34, sy + 16, 46, 'cream', 'ink', a * pr, align='left', name='black', weight=400)
        tag(c, '(now Yekaterinburg)', sx + 34, sy + 70, 34, 'muted', 'ink', a * prog(t, cue(ctx, dur, 'now called'), 0.4), align='left')
    # dotted train line north
    route = [gto(to, *SVERD), gto(to, 60.7, 58.5), gto(to, *IVDEL), gto(to, *VIZHAY), gto(to, *KHOLAT)]
    rp = prog(t, tpin + 0.8, max(1.0, dur - tpin - 1.5), smooth)
    tip = polyline(c, route, 'amber', a, 7, rp, dash=[18, 12])
    if rp > 0 and tip:
        circle(c, tip[0], tip[1], 10, 'amber', a); glow(c, tip[0], tip[1], 50, 'amber', 0.5 * a)
    if rp > 0.97:
        kx, ky = gto(to, *KHOLAT)
        tag(c, 'Northern Urals', kx - 30, ky - 40, 40, 'amber', 'ink', a * prog(t, tpin + 0.8 + max(1.0, dur - tpin - 1.5), 0.4), align='right')
    date_box(c, '23 JAN 1959', 1620, 150, a * prog(t, 0.3, 0.4), 56)


def ten_line(c, t, x0, y, gap=130, h=170, n=10, col='cream', a=1.0, lead=-1, lead_p=0.0, old=-1, old_p=0.0, walk=None,
             women=(3, 7), hl_col='amber'):
    for k in range(n):
        x = x0 + k * gap
        yy = y
        hh = h
        cc = col
        if k == lead:
            yy += 0; x += 0
            yy -= 0
            yy = y + 30 * ease_out(lead_p); hh = h * (1 + 0.15 * ease_out(lead_p))
        if k == old:
            hh = h * (1.12 + 0.12 * ease_out(old_p)); yy = y + 30 * ease_out(old_p)
        skier(c, x, yy, hh, walk if walk is None else walk + k * 0.3, cc, a, 1, True, True, 0.2)
        if k == lead and lead_p > 0:
            neck_y = yy - hh * 0.42 - hh * 0.36 * 0.8
            c.drawLine(x + 6, neck_y + 10, x + 22, neck_y + 22, P(hl_col, a * lead_p, stroke=hh * 0.09))
            glow(c, x, yy - hh * 0.5, hh * 0.9, hl_col, 0.25 * a * lead_p)


def b9(c, t, dur, ctx):
    t8 = cue(ctx, dur, 'Eight men') - 0.2
    tc = cue(ctx, dur, 'skiing a demanding') - 0.1
    with cam(c, t, dur, (1.0, 1.05)):
        sky(c, (16, 40, 56), (60, 96, 112), 800)
        c.drawRect(skia.Rect(-200, 800, W + 200, H + 300), P((160, 188, 204)))
        c.drawLine(-200, 800, W + 200, 800, P('white', 0.8, stroke=4))
        ia = win(t, 0.1, t8 + 0.6)
        ip = prog(t, 0.1, 0.6, back)
        if ia > 0:
            c.save(); c.translate(960, 800); c.scale(ip, ip)
            institute(c, 0, 0, 1.6, ia)
            c.restore()
            tag(c, 'Ural Polytechnic Institute', 960, 300, 52, 'cream', 'ink', ia * prog(t, 0.4, 0.5), name='serif', weight=400)
        for k in range(10):
            p = prog(t, t8 - 0.4 + k * 0.12, 0.5, ease_out)
            if p <= 0:
                continue
            x = lerp(-200, 260 + k * 150, p)
            skier(c, x, 800, 190, t * 0.7 + k, (20, 34, 44), 1, 1, True, True, 0.2)
        text(c, '8 MEN \u00b7 2 WOMEN', W / 2, 190, 70, 'black', 400, 'cream', alpha=win(t, t8 + 0.3, dur + 1))
        bp = prog(t, tc, 0.6, ease_out)
        if bp > 0:
            c.save(); c.translate(1640, 300); c.scale(max(0.02, abs(math.cos((1 - bp) * math.pi))), 1)
            circle(c, 0, 0, 150, 'amber', 1); circle(c, 0, 0, 132, INKC, 1, stroke=6)
            text(c, 'ROUTE', 0, -50, 32, 'sans', 800, INKC, shadow=False, track=3)
            text(c, 'CATEGORY', 0, -12, 28, 'sans', 800, INKC, shadow=False, track=2)
            text(c, 'III', 0, 92, 110, 'black', 400, INKC, shadow=False)
            c.restore()
            if bp >= 1:
                tag(c, 'a demanding winter route', 1640, 520, 32, 'cream', 'ink', prog(t, tc + 0.6, 0.4))


def b10(c, t, dur, ctx):
    tg = cue(ctx, dur, 'Their goal')
    a1 = win(t, -1, tg + 0.2)
    if a1 > 0:
        with cam(c, t, dur, (1.0, 1.06)):
            sky(c, (16, 40, 56), (60, 96, 112), 800, a1)
            c.drawRect(skia.Rect(-200, 800, W + 200, H + 300), P((160, 188, 204), a1))
            lp = prog(t, 0.2, 0.8)
            ten_line(c, t, 280, 800, 150, 180, 10, (20, 34, 44), a1, lead=0, lead_p=lp, hl_col='amber')
            name_card(c, 430, 380, 'IGOR DYATLOV, 23', a1 * prog(t, 0.5, 0.5), 'leader \u00b7 engineering student', size=44, outline='amber')
            c.drawLine(330, 440, 290, 560, P('amber', a1 * prog(t, 0.6, 0.4), stroke=3))
    a2 = win(t, tg - 0.2, dur + 1)
    if a2 > 0:
        tt = t - tg
        to = wmap(c, *geo(lerp(60.6, 60.0, clamp(tt / 2)), lerp(58.5, 59.9, smooth(clamp(tt / 2.2)))), lerp(7, 11, smooth(clamp(tt / 2.2))), a2, hl={'ru': RU_HL})
        urals_ridge(c, to, a2)
        sx_, sy_ = gto(to, *SVERD)
        pin(c, sx_, sy_, tt, 'Sverdlovsk', a2, 0.1, size=36)
        polyline(c, [(sx_, sy_), gto(to, *IVDEL), gto(to, *VIZHAY), gto(to, *OTORTEN)], 'amber', a2 * 0.8, 5, prog(tt, 0.3, 1.5, smooth), dash=[16, 12])
        ox, oy = gto(to, *OTORTEN)
        p = prog(tt, 0.4, 0.5, back)
        c.save(); c.translate(ox, oy); c.scale(p * 2.2, p * 2.2)
        glow(c, 0, -30, 70, 'amber', 0.5 * a2)
        mountain_icon(c, 0, 0, 1, a2)
        c.restore()
        tag(c, 'OTORTEN', ox + 120, oy - 40, 56, 'amber', 'ink', a2 * clamp(p), align='left', name='black', weight=400)
        kick(c, 'The goal', 120, tt, a2, 'cream', 34)


def b11(c, t, dur, ctx):
    tz = cue(ctx, dur, 'Semyon')
    tw_ = cue(ctx, dur, 'fought')
    with cam(c, t, dur, (1.0, 1.05), ((0, 0), (-20, 0))):
        sky(c, (16, 40, 56), (60, 96, 112), 800)
        c.drawRect(skia.Rect(-200, 800, W + 200, H + 300), P((160, 188, 204)))
        op = prog(t, 0.3, 0.8)
        ten_line(c, t, 280, 800, 150, 170, 10, (20, 34, 44), 1, old=6, old_p=op, hl_col='amber')
        x = 280 + 6 * 150
        glow(c, x, 640, 220, 'cream', 0.15 * op)
        name_card(c, x - 200, 300, 'SEMYON ZOLOTARYOV', prog(t, tz, 0.5), 'sports instructor \u00b7 late thirties', size=44, outline='amber')
        mp = prog(t, tw_ - 0.2, 0.5, back)
        if mp > 0:
            c.save(); c.translate(x - 130, 560); c.scale(mp, mp); medal(c, 0, 0, 1.4, 1); c.restore()
        # 1941-1945 strip
        sp = prog(t, tw_, 0.8)
        if sp > 0:
            x0, x1, y = 1330, 1800, 470
            line(c, x0, y, x1, y, 'cream', sp, 5, sp)
            for k, (yr, f) in enumerate((('1941', 0.0), ('1945', 1.0))):
                xx = lerp(x0, x1, f)
                circle(c, xx, y, 12, 'amber', clamp(sp * 2 - f))
                text(c, yr, xx, y - 30, 40, 'black', 400, 'cream', alpha=clamp(sp * 2 - f))
            text(c, 'Second World War', (x0 + x1) / 2, y + 60, 34, 'sans', 700, 'muted', alpha=sp)


def b12(c, t, dur, ctx):
    tt = cue(ctx, dur, 'He turns back')
    ty = cue(ctx, dur, 'Yuri Yudin')
    with cam(c, t, dur, (1.0, 1.05)):
        sky(c, (16, 40, 56), (60, 96, 112), 820)
        forest(c, -100, 2000, 760, 210, 22, 4, PINE2, 1, 0.6)
        c.drawRect(skia.Rect(-200, 820, W + 200, H + 300), P((160, 188, 204)))
        c.drawLine(-200, 820, W + 200, 820, P('white', 0.8, stroke=4))
        forest(c, -100, 2000, 1060, 260, 12, 9, PINE, 1, 0.6)
        march = t * 70
        for k in range(10):
            x = 150 + k * 130 + march
            if k == 4:
                tp = prog(t, tt - 0.4, 0.6)
                xb = 150 + 4 * 130 + march - (t - tt + 0.4) * 260 * clamp(t - tt + 0.4) if t > tt - 0.4 else x
                d = 1 if tp < 0.5 else -1
                skier(c, xb, 820, 170, t, 'amber', 1, d, True, True, 0.2)
                if t > tt:
                    wv = math.sin(t * 9) * 0.6
                    c.drawLine(xb, 820 - 140, xb - 30 + math.cos(-1.2 + wv) * 60, 820 - 140 + math.sin(-1.6 + wv) * 60, P('amber', 1, stroke=12))
                name_card(c, xb, 540, 'YURI YUDIN', prog(t, ty, 0.5), size=40, outline='amber')
                continue
            skier(c, x, 820, 170, t + k * 0.3, (20, 34, 44), 1, 1, True, True, 0.2)
    date_roll(c, t, 0.2, 1.0, 24, 28, 1600, 150, fade_io(t, dur) * prog(t, 0.1, 0.3), 56, 'JAN')


def b13(c, t, dur, ctx):
    a = fade_io(t, dur, 0.2, 0.3)
    td = cue(ctx, dur, 'He died')
    with cam(c, t, dur, (1.0, 1.04)):
        x0, x1, y = 240, 1680, 720
        p = prog(t, 0.4, max(1.0, td - 0.2), smooth)
        line(c, x0, y, x1, y, 'muted', a, 5)
        for yr in (1959, 1970, 1980, 1990, 2000, 2013):
            xx = lerp(x0, x1, (yr - 1959) / (2013 - 1959))
            line(c, xx, y - 12, xx, y + 12, 'cream', a, 4)
            text(c, str(yr), xx, y + 64, 38 if yr in (1959, 2013) else 30, 'black' if yr in (1959, 2013) else 'sans', 400 if yr in (1959, 2013) else 600,
                 'amber' if yr in (1959, 2013) else 'muted', alpha=a)
        line(c, x0, y, lerp(x0, x1, p), y, 'amber', a, 7)
        xx = lerp(x0, x1, p)
        fa = 1 - prog(t, td + 0.6, 1.2)
        skier(c, xx, y - 6, 160, t, 'amber', a * fa, 1, True, True, 0.2)
        glow(c, xx, y - 80, 140, 'amber', 0.25 * a * fa)
        if t > td:
            candle(c, x1, y - 30, 1.2, t, a * prog(t, td + 0.5, 0.6))
    text(c, 'THE ONLY ONE TO GROW OLD', W / 2, 300, 72, 'black', 400, 'cream', alpha=a * prog(t, cue(ctx, dur, 'Yudin was') - 0.2, 0.5),
         reveal=prog(t, cue(ctx, dur, 'Yudin was') - 0.2, 1.2))
    kick(c, 'Yuri Yudin', 190, t, a, 'amber', 34)


def b14(c, t, dur, ctx):
    tf = cue(ctx, dur, 'rolls of film')
    tp = cue(ctx, dur, 'and photos')
    with cam(c, t, dur, (1.0, 1.05), ((0, 0), (-20, -10))):
        poly(c, [(-300, 640), (W + 300, 640), (W + 500, H + 200), (-500, H + 200)], (74, 50, 34), 1)
        for k in range(7):
            c.drawLine(-300, 670 + k * 60, W + 300, 690 + k * 60, P((92, 64, 44), 0.6, stroke=3))
        glow(c, W / 2, 400, 900, 'amber', 0.12)
        p1 = prog(t, 0.1, 0.6, ease_out)
        notebook(c, lerp(-300, 360, p1), 700, 300, 380, 1, prog(t, 0.4, 2.5), -8)
        text(c, 'DIARIES', 360, 950, 40, 'black', 400, 'cream', alpha=p1)
        p2 = prog(t, tf - 0.3, 0.6, ease_out)
        if p2 > 0:
            film_can(c, lerp(-200, 760, p2), 780, 1.1, 1)
            L = 520 * prog(t, tf, 1.5)
            film_strip(c, 820, 860, L, 1, 90, -t * 30)
            text(c, 'FILM', 760, 950, 40, 'black', 400, 'cream', alpha=p2)
        kinds = ['file', 'laugh', 'tent', 'forest']
        if t > tp - 0.3:
            n = len(kinds)
            span = max(0.6, (dur - tp) / n)
            for k in range(n):
                tk = tp - 0.3 + k * span
                pp = prog(t, tk, 0.45, ease_out)
                if pp <= 0:
                    continue
                photo(c, lerp(2300, 1340 + k * 18, pp), 410 + k * 12, 500, 340, 1, kinds[k], t, lerp(20, -4 + k * 3, pp))
            tag(c, 'friends laughing, skiing in single file', 1380, 980, 36, 'cream', 'ink', prog(t, tp + 0.4, 0.4))
    kick(c, 'An amazing record', 110, t, fade_io(t, dur), 'amber', 34)


def b15(c, t, dur, ctx):
    tc = cue(ctx, dur, 'leave a cache')
    with cam(c, t, dur, (1.0, 1.06)):
        sky(c, (16, 40, 56), (60, 96, 112), 840)
        forest(c, -100, 2000, 800, 240, 20, 14, PINE2, 1, 0.6)
        c.drawRect(skia.Rect(-200, 840, W + 200, H + 300), P((160, 188, 204)))
        c.drawLine(-200, 840, W + 200, 840, P('white', 0.8, stroke=4))
        cache_platform(c, 960, 860, 1.6, 1, prog(t, tc - 0.4, max(1.0, (dur - tc) * 0.7), clamp))
        for k in range(9):
            x = lerp(-150, 760, prog(t, 0.0, max(1.0, tc), ease_out)) - k * 95
            skier(c, x, 850, 120, t + k * 0.3, (20, 34, 44), 1, 1, True, True, 0.25)
        forest(c, -200, 400, 1060, 320, 3, 31, PINE, 1, 0.6)
        forest(c, 1500, 2150, 1060, 320, 3, 32, PINE, 1, 0.6)
        if t > tc + 0.8:
            tag(c, 'spare food & gear for the way back', 960, 360, 44, 'cream', 'ink', prog(t, tc + 0.8, 0.4))
    date_box(c, '1 FEB 1959', 1620, 150, fade_io(t, dur) * prog(t, 0.1, 0.4), 56)
    tag(c, 'A LATE START', 300, 150, 44, 'amber', 'ink', win(t, cue(ctx, dur, 'start late') - 0.2, tc + 0.4), name='black', weight=400)


def b16(c, t, dur, ctx):
    ts = cue(ctx, dur, 'abominable')
    with cam(c, t, dur, (1.0, 1.08)):
        glow(c, W / 2, 560, 900, 'amber', 0.1)
        newspaper(c, W / 2, 580, 900, 600, 1, prog(t, 0.1, 0.7, ease_out), t, 1.0 if t > ts - 0.3 else 0.0)
        if t > ts - 0.3:
            sx, sy = W / 2 + 900 * 0.24 * 0.99, 580 + 300 - 70 - 70
            circle(c, sx, sy, 150, 'red', prog(t, ts, 0.4), stroke=8)
    tag(c, 'A JOKE NEWSPAPER', W / 2, 160, 50, 'amber', 'ink', fade_io(t, dur) * prog(t, 0.3, 0.4), name='black', weight=400)
    if t > dur - 1.4:
        tag(c, 'remember this', 1500, 960, 50, 'cream', 'ink', prog(t, dur - 1.4, 0.4))


def dome_mountain(c, cx, by, w=2000, h=520, a=1.0, col=(176, 200, 214), shade_col=(132, 160, 178)):
    pa = skia.Path(); pa.moveTo(cx - w / 2, by)
    pa.cubicTo(cx - w * 0.3, by - h * 0.3, cx - w * 0.18, by - h, cx + w * 0.02, by - h)
    pa.cubicTo(cx + w * 0.22, by - h, cx + w * 0.32, by - h * 0.3, cx + w / 2, by); pa.close()
    c.drawPath(pa, P(col, a))
    pa2 = skia.Path(); pa2.moveTo(cx + w * 0.02, by - h)
    pa2.cubicTo(cx + w * 0.22, by - h, cx + w * 0.32, by - h * 0.3, cx + w / 2, by); pa2.lineTo(cx + w * 0.1, by); pa2.close()
    c.drawPath(pa2, P(shade_col, a * 0.7))


def dome_y(x, cx=960, by=900, w=2000, h=520):
    """Approximate height of dome_mountain surface at x (for placing objects)."""
    u = (x - (cx - w / 2)) / w
    u = clamp(u)
    return by - h * math.sin(math.pi * u) ** 1.25


def b17(c, t, dur, ctx):
    tk = cue(ctx, dur, 'Kholat Syakhl')
    td = cue(ctx, dur, 'Dead Mountain')
    with cam(c, t, dur, (1.15, 1.35), ((200, 60), (240, 120))):
        winter_night(c, t, 900, (1650, 160), 0.7)
        ridge(c, 700, 50, (60, 92, 112), 1, seed=7)
        dome_mountain(c, 1000, 940, 2100, 560)
        wind_streaks(c, t, 0.7, 380, 700, 14, 700, 3)
        # tree line at the foot
        forest(c, -200, 700, 980, 170, 16, 41, PINE, 1, 0.5)
        c.drawRect(skia.Rect(-300, 960, W + 300, H + 300), P((150, 178, 196)))
        forest(c, -300, 500, 1100, 220, 8, 42, PINE2, 1, 0.5)
        # skiers climbing the bare slope
        for k in range(9):
            pr = clamp(t / dur * 0.85 - k * 0.025)
            x = lerp(380, 860, pr) - k * 58
            y = dome_y(x, 1000, 940, 2100, 560)
            skier(c, x, y + 4, 84, t + k * 0.3, (22, 36, 48), 1, 1, True, True, 0.35)
    a = fade_io(t, dur)
    tag(c, 'KHOLAT SYAKHL', W / 2, 190, 78, 'cream', 'ink', a * prog(t, tk - 0.2, 0.4), name='black', weight=400)
    tag(c, '\u201CDEAD MOUNTAIN\u201D', W / 2, 290, 50, 'amber', 'ink', a * prog(t, td - 0.2, 0.4), name='serif', weight=400)
    tag(c, 'what the local Mansi people call it', W / 2, 1010, 36, 'cream', 'ink', a * prog(t, cue(ctx, dur, 'Mansi'), 0.5))


def b18(c, t, dur, ctx):
    tn = cue(ctx, dur, 'No forest')
    dig = prog(t, 0.3, max(1.2, tn * 0.55), smooth)
    tentp = prog(t, tn * 0.6, 0.8, ease_out)
    with look(c, kf(t, [(0, 1.3), (dur, 1.42)]), 1080, kf(t, [(0, 540), (dur, 530)])):
        sky(c, (10, 26, 40), (50, 86, 104), 900, 1, -300)
        xsec(c, t, 1, dig, tentp, wind=prog(t, tn, 0.8), particles=prog(t, tn, 0.8) * 0.6)
        if 0 < dig < 1:
            sx = lerp(NX0 + 40, NX1 - 30, dig); sy = top_y(sx, dig, 0) - 10
            shovel(c, sx, sy, 1.1, -0.5 + 0.25 * math.sin(t * 8), 1)
    a = fade_io(t, dur)
    kick(c, 'Late afternoon: dig a platform, pitch the tent', 120, t, a, 'cream', 32)
    for k, (ph, s) in enumerate((('No forest', 'NO FOREST.'), ('No firewood', 'NO FIREWOOD.'), ('Just wind', 'JUST WIND.'))):
        t0 = cue(ctx, dur, ph) - 0.1
        sc, al = slam(t, t0)
        if al > 0:
            c.save(); c.translate(1500, 820 + k * 80); c.scale(sc, sc)
            text(c, s, 0, 0, 60, 'black', 400, 'amber' if k == 2 else 'cream', alpha=al * a)
            c.restore()


def b19(c, t, dur, ctx):
    with look(c, kf(t, [(0, 1.45), (dur, 1.75)]), 1040, 520):
        sky(c, (10, 26, 40), (50, 86, 104), 900, 1, -300)
        xsec(c, t, 1, 1, 1, wind=0.4, notch_glow=0.6 + 0.4 * math.sin(t * 4))
        pulse_ring(c, (NX0 + NX1) / 2, FLOOR - 40, t, 'amber', 80, 260, 1.8, 4)
        c.drawRect(skia.Rect(-400, -400, W + 400, H + 400), P((4, 10, 18), 0.15))
    stamp(c, 'REMEMBER THIS CUT', W / 2, 190, t, cue(ctx, dur, 'Remember it') - 0.2, 80, 'amber', -3)
    tag(c, 'it may be the most important thing they did', W / 2, 1000, 40, 'cream', 'ink', prog(t, cue(ctx, dur, 'It may be') - 0.1, 0.4))


# =====================================================================================
# CHAPTER 2: The tent cut from inside
# =====================================================================================
def room(c, a=1.0, dim=0.0):
    p = skia.Paint(); p.setShader(skia.GradientShader.MakeLinear([(0, 0), (0, 700)], [C((58, 66, 70), a), C((40, 46, 50), a)]))
    c.drawRect(skia.Rect(-300, -300, W + 300, 700), p)
    poly(c, [(-300, 700), (W + 300, 700), (W + 500, H + 300), (-500, H + 300)], (74, 50, 34), a)
    c.drawLine(-300, 700, W + 300, 700, P((50, 34, 24), a, stroke=6))
    if dim:
        c.drawRect(skia.Rect(-400, -400, W + 400, H + 400), P((6, 30, 36), 0.6 * dim * a))


def b20(c, t, dur, ctx):
    ts = cue(ctx, dur, 'Silence')
    dim = prog(t, ts - 1.0, 1.4, smooth)
    with cam(c, t, dur, (1.0, 1.06)):
        room(c, 1, 0)
        d = int(lerp(1, 18, prog(t, 0.2, ts - 0.4, ease_in)))
        fl = (t * 3) % 1 if t < ts - 0.4 else 0
        calendar(c, 520, 380, 340, 380, 'FEB', d, 1, fl)
        if d >= 12:
            circle(c, 520, 450, 120, 'red', prog(t, 0.2 + (12 / 18) * (ts - 0.6), 0.3), stroke=7)
            tag(c, 'word due home', 520, 650, 34, 'cream', 'ink', prog(t, 0.2 + (12 / 18) * (ts - 0.6), 0.3))
        telegram(c, 1240, 790, 420, 260, 1, -6)
        tag(c, '(no message)', 1240, 980, 34, 'muted', 'ink', prog(t, 1.0, 0.5))
        clock(c, 1500, 300, 120, 9 + t * 1.6, 1)
        room(c, 0, 0)
        c.drawRect(skia.Rect(-400, -400, W + 400, H + 400), P((6, 30, 36), 0.6 * dim))
    headline(c, 'SILENCE.', 560, t, ts - 0.1, 160, 'cream')


SEARCH_ORIGINS = [(1900, 1060), (1780, 1120), (2000, 920), (1650, 1150), (2050, 1050)]


def b21(c, t, dur, ctx):
    tf = cue(ctx, dur, 'searchers find the tent')
    with cam(c, t, dur, (1.0, 1.06), ((0, 0), (20, 20))):
        topdown(c, t, 1, 0, None, 1, 0, 1)
        targets = [(900, 520), (1300, 300), (700, 760), (1500, 520), TENT_P]
        for k, (o, tg) in enumerate(zip(SEARCH_ORIGINS, targets)):
            mid = ((o[0] + tg[0]) / 2 + (k - 2) * 80, (o[1] + tg[1]) / 2 - 60)
            pts = [o, mid, tg]
            end = 1.0 if k == 4 else 0.8
            pp = prog(t, 0.3 + k * 0.25, max(1.0, tf - 0.5 - k * 0.25), smooth) * end
            tip = polyline(c, pts, 'amber' if k == 4 else 'cream', 0.9, 6, pp, dash=[16, 12])
            if pp > 0 and tip:
                skier(c, tip[0], tip[1], 54, t + k, INKC, 1, -1, True, True, 0.3)
        if t > tf:
            pin(c, TENT_P[0], TENT_P[1] - 10, t, None, 1, tf)
            tag(c, 'THE TENT', TENT_P[0] + 60, TENT_P[1] - 60, 50, 'amber', 'ink', prog(t, tf + 0.2, 0.4), align='left', name='black', weight=400)
    d = int(round(lerp(20, 26, prog(t, cue(ctx, dur, 'Six days') - 0.2, max(0.5, tf - cue(ctx, dur, 'Six days')), ease_io))))
    date_box(c, f'{d} FEB 1959', 1600, 150, fade_io(t, dur) * prog(t, 0.1, 0.4), 56, sub='SEARCH BEGINS' if d < 26 else 'TENT FOUND')


def b22(c, t, dur, ctx):
    with cam(c, t, dur, (1.0, 1.06)):
        winter_night(c, t, 760, None, 0.6)
        # collapsed tent cutaway, half filled with snow
        cx, by = 960, 900
        poly(c, [(cx - 660, by), (cx - 300, by - 380), (cx - 40, by - 250), (cx + 300, by - 400), (cx + 660, by)], (66, 44, 22), 1)
        c.drawPath(path([(cx - 660, by), (cx - 300, by - 380), (cx - 40, by - 250), (cx + 300, by - 400), (cx + 660, by)], close=False), P('amber', 1, stroke=9))
        sp = [(cx - 640, by)] + [(cx - 640 + k * 64, by - 95 - 40 * math.sin(k * 0.7) - 25 * math.sin(k * 1.9)) for k in range(21)] + [(cx + 640, by)]
        c.drawRect(skia.Rect(-300, by, W + 300, H + 300), P((150, 180, 198)))
        items = [('boots', 'BOOTS'), ('food', 'FOOD'), ('warm clothing', 'WARM CLOTHING')]
        for k, (ph, lab) in enumerate(items):
            t0 = cue(ctx, dur, ph) - 0.2
            x = 560 + k * 400; y = by - 40
            hl = prog(t, t0, 0.4)
            c.save(); c.translate(x, y); c.scale(1.2, 1.2)
            if k == 0:
                boot(c, -60, 0, 0.9, 0.9); boot(c, 40, 0, 0.9, 0.9, (80, 54, 36))
            elif k == 1:
                plate(c, 0, -20, 0.95, 0.9)
            else:
                jackets(c, 0, 0, 0.9, 0.9)
            c.restore()
        # snow fill in front
        poly(c, sp, SNOW, 0.85)
        c.drawPath(path(sp[1:-1], close=False), P('white', 0.9, stroke=4))
        for k, (ph, lab) in enumerate(items):
            t0 = cue(ctx, dur, ph) - 0.2
            x = 560 + k * 400; y = by - 40
            hl = prog(t, t0, 0.4)
            if hl > 0:
                glow(c, x, y - 70, 200, 'amber', 0.3 * hl)
                rrect(c, x - 150, y - 175, 300, 210, 20, None, hl, stroke=('amber', 6))
                tag(c, lab, x, y - 205, 44, 'amber', 'ink', hl, name='black', weight=400)
        blowing_snow(c, t, 0.6, 80, 260, 30)
    kick(c, 'Collapsed under snow', 120, t, fade_io(t, dur), 'cream', 36)


def b23(c, t, dur, ctx):
    tcut = cue(ctx, dur, 'slashed open') - 0.3
    ti = cue(ctx, dur, 'investigators concluded')
    with cam(c, t, dur, (1.0, 1.05)):
        # inside (warm) | wall | outside (cold)
        p = skia.Paint(); p.setShader(skia.GradientShader.MakeRadial((460, 560), 900, [C((120, 76, 28)), C((40, 26, 14))]))
        c.drawRect(skia.Rect(-300, -300, 960, H + 300), p)
        sky(c, (6, 18, 30), (30, 66, 84), H + 300, 1, -300)
        c.save(); c.clipRect(skia.Rect(-300, -300, 960, H + 300)); c.drawRect(skia.Rect(-300, -300, 960, H + 300), p); c.restore()
        c.save(); c.clipRect(skia.Rect(960, -300, W + 300, H + 300)); blowing_snow(c, t, 0.8, 90, 300, 40); c.restore()
        text(c, 'INSIDE', 460, 190, 64, 'black', 400, 'amber', alpha=prog(t, 0.2, 0.4))
        text(c, 'OUTSIDE', 1460, 190, 64, 'black', 400, (150, 200, 225), alpha=prog(t, 0.2, 0.4))
        cp = prog(t, tcut, 1.2, ease_io)
        gy0, gy1 = 320, 320 + 520 * cp
        # fabric wall with a slit opening
        c.drawLine(960, 120, 960, 980, P(TENTC, 1, stroke=22))
        if cp > 0:
            c.drawRect(skia.Rect(940, gy0, 980, gy1), P(lerp_col((40, 26, 14), (30, 66, 84), 0.5)))
            for d in (-1, 1):
                c.drawPath(path([(960 + d * 10, gy0), (960 + d * (16 + 30 * cp), (gy0 + gy1) / 2), (960 + d * 10, gy1)], close=False), P(TENTC, 1, stroke=12))
        # knife on the inside
        ky = lerp(gy0, 840, cp)
        knife(c, 900, ky, 1.5, -0.15, prog(t, 0.3, 0.5))
        # dashed arrows outward
        ap = prog(t, ti - 0.2, 0.9)
        for k in range(3):
            y = 430 + k * 150
            pe = P('cream', ap * 0.9, stroke=6); pe.setPathEffect(skia.DashPathEffect.Make([22, 14], -t * 60 % 36))
            if ap > 0:
                c.drawLine(640, y, lerp(640, 1240, ap), y, pe)
                arrow(c, lerp(640, 1240, ap) - 1, y, lerp(640, 1240, ap) + 30, y, 'cream', ap, 6, 1, 30)
    tag(c, 'investigators\u2019 conclusion: cut from the inside', W / 2, 1010, 42, 'cream', 'ink', prog(t, ti, 0.5))


def b24(c, t, dur, ctx):
    a = fade_io(t, dur, 0.2, 0.3)
    tc = cue(ctx, dur, 'They cut')
    with cam(c, t, dur, (1.0, 1.04)):
        for k in range(2):
            pr = prog(t, (0.1 if k == 0 else tc - 0.3), 0.6)
            cx = 520 + k * 880
            rrect(c, cx - 390, 230 + (1 - pr) * 40, 780, 600, 24, (14, 30, 40), a * pr * 0.92, shadow=True)
            rrect(c, cx - 390, 230 + (1 - pr) * 40, 780, 600, 24, None, a * pr, stroke=((90, 130, 140), 2))
        # left: tied entrance (slow)
        pl = prog(t, 0.1, 0.6)
        tent_end(c, 520, 700, 420, 330, a * pl, 0.6, ground=False)
        c.drawLine(520, 380, 520, 700, P((40, 26, 14), a * pl, stroke=6))
        knot(c, 520, 560, 0.9, a * pl)
        clock(c, 760, 360, 56, 3 + t * 0.3, a * pl)
        text(c, 'UNTIE THE ENTRANCE', 520, 800, 38, 'black', 400, 'cream', alpha=a * pl)
        cross(c, 520, 540, 220, 'red', a, prog(t, cue(ctx, dur, "didn't untie") - 0.1 if cue(ctx, dur, "didn't untie") else 1.5, 0.5))
        # right: slashed wall (fast)
        pr = prog(t, tc - 0.3, 0.6)
        if pr > 0:
            tent_side(c, 1400, 690, 440, 200, a * pr, cut=prog(t, tc, 0.5), guys=False)
            c.drawLine(1080, 692, 1720, 692, P('cream', a * pr * 0.5, stroke=3))
            for j in range(3):
                ph = (t * 1.6 + j / 3) % 1
                arrow(c, 1300 + ph * 200, 480 + j * 50, 1420 + ph * 260, 480 + j * 50 + 30, 'amber', a * pr * (1 - ph), 8, 1, 28)
            text(c, 'CUT THE WALL', 1400, 800, 38, 'black', 400, 'amber', alpha=a * pr)
            check(c, 1700, 330, 80, 'amber', a * pr, prog(t, tc + 0.3, 0.4))
    headline(c, 'WHY THE RUSH?', 150, t, cue(ctx, dur, 'as if they') - 0.1, 92, 'amber')


def b25(c, t, dur, ctx):
    tt = cue(ctx, dur, 'minus twenty-five')
    with cam(c, t, dur, (1.12, 1.0), ((80, 40), (0, 0))):
        topdown(c, t, 1, prog(t, 0.0, dur * 0.95, smooth) * 0.7, None, 1, 0, 1)
        blowing_snow(c, t, 0.85, 160, 420, 50, size=1.2)
    tv_ = lerp(-5, -25, prog(t, 0.4, max(1.0, tt - 0.2), smooth))
    thermometer(c, 1620, 960, 620, lerp(0.55, 0.05, prog(t, 0.4, max(1.0, tt - 0.2), smooth)), 1, f'{tv_:.0f}\u00b0C', (110, 190, 240))
    kick(c, 'Barely dressed, in snow and wind', 1030, t, fade_io(t, dur), 'cream', 34)


def b26(c, t, dur, ctx):
    with cam(c, t, dur, (1.05, 1.1)):
        topdown(c, t, 1, prog(t, 0.0, dur * 0.7, smooth) * 0.6 + 0.2, 0.42, 1, 0, 1)
        rp = prog(t, 0.6, 1.4, smooth)
        f_end = 0.42
        pts = [mover(ROUTE, f * f_end) for f in np.linspace(0, 1, 12)]
        off = [(x - 70, y + 120) for x, y in pts]
        polyline(c, off, 'amber', 1, 6, rp)
        if rp > 0:
            for q in (off[0], off[-1]):
                c.drawLine(q[0] - 14, q[1] - 24, q[0] + 14, q[1] + 24, P('amber', rp, stroke=6))
        mx, my = off[6]
        tag(c, '\u2248 500 m', mx - 30, my + 90, 64, 'amber', 'ink', prog(t, 1.4, 0.4), name='black', weight=400)
        fx, fy = mover(ROUTE, 0.5)
        tag(c, 'then the tracks faded', fx + 160, fy - 40, 38, 'cream', 'ink', prog(t, dur * 0.6, 0.4), align='left')


def b27(c, t, dur, ctx):
    with cam(c, t, dur, (1.25, 0.95), ((-120, -60), (0, 0))):
        topdown(c, t, 1, 0.45, 0.42, 1, prog(t, 1.2, 0.6), 1, route=prog(t, 0.6, 1.6, smooth))
        tc = cue(ctx, dur, 'stands a tall')
        mx, my = mover(ROUTE, 0.55)
        tag(c, 'about 1.5 km', mx + 40, my - 30, 56, 'cream', 'ink', prog(t, 1.6, 0.4), align='left', name='black', weight=400)
        tag(c, 'A TALL SIBERIAN CEDAR', CEDAR_P[0] - 40, CEDAR_P[1] - 130, 46, 'amber', 'ink', prog(t, tc, 0.4), name='black', weight=400)
        tag(c, 'edge of the forest', CEDAR_P[0] + 30, CEDAR_P[1] + 130, 36, 'cream', 'ink', prog(t, tc + 0.6, 0.4))


def cedar_scene(c, t, a=1.0, stubs=0.0, glow_stubs=0.0, fire=0.0, fire_lit=0.0, x=1040, gy=900, h=760):
    winter_night(c, t, gy, (300, 170), 0.8)
    ridge(c, gy - 120, 40, (40, 70, 86), a, seed=12)
    forest(c, -200, 2200, gy - 20, 220, 18, 51, PINE2, a, 0.5)
    c.drawRect(skia.Rect(-400, gy, W + 400, H + 400), P((150, 178, 196), a))
    c.drawLine(-400, gy, W + 400, gy, P('white', a * 0.8, stroke=4))
    cedar(c, x, gy + 6, h, a, CEDARC, stubs, glow_stubs, 0.5)
    if fire > 0:
        campfire(c, x + 160, gy + 10, 1.3, t, a * fire, fire_lit)


def b28(c, t, dur, ctx):
    tb = cue(ctx, dur, 'and branches')
    with cam(c, t, dur, (1.0, 1.08), ((0, 0), (-40, 30))):
        cedar_scene(c, t, 1, prog(t, tb - 0.3, 0.6), prog(t, tb + 0.3, 0.8), prog(t, 0.3, 0.5), 0.0)
        tag(c, 'remains of a small fire', 1200, 1000, 38, 'cream', 'ink', prog(t, 0.9, 0.4), align='left')
        hp = prog(t, cue(ctx, dur, 'five metres') - 0.3, 0.8, smooth)
        if hp > 0:
            x = 820; y0 = 906; y1 = 906 - 760 * 0.1 - 5 * 760 * 0.045 - 30
            line(c, x, y0, x, lerp(y0, y1, hp), 'amber', 1, 6)
            for yy in (y0, y1):
                c.drawLine(x - 18, yy, x + 18, yy, P('amber', hp, stroke=6))
            tag(c, '5 m', x - 40, lerp(y0, y1, 0.5) + 20, 64, 'amber', 'ink', hp, align='right', name='black', weight=400)
    kick(c, 'At the cedar', 120, t, fade_io(t, dur), 'cream', 36)


def b29(c, t, dur, ctx):
    t1 = cue(ctx, dur, 'Yuri Doroshenko') - 0.2
    t2 = cue(ctx, dur, 'Yuri Krivonischenko') - 0.2
    with cam(c, t, dur, (1.0, 1.05)):
        cedar_scene(c, t, 1, 1, 0.3, 1, 0, 700, 900, 700)
        c.drawRect(skia.Rect(-400, -400, W + 400, H + 400), P((4, 12, 20), 0.35))
        name_card(c, 1300, 520, 'YURI DOROSHENKO', prog(t, t1, 0.5), size=46, candle_=True, t=t, outline='amber')
        name_card(c, 1300, 700, 'YURI KRIVONISCHENKO', prog(t, t2, 0.5), size=46, candle_=True, t=t, outline='amber')
    kick(c, 'The first two hikers', 150, t, fade_io(t, dur), 'amber', 36)
    tag(c, 'dressed only in their underwear', W / 2, 1000, 40, 'cream', 'ink', prog(t, cue(ctx, dur, 'dressed only'), 0.4))


def slope_cards(c, t, which=(), a=1.0, arrows=0.0, stop=0.0, date_slo=0.0, cedar_cards=0.0, sc=1.0):
    pos = {'Dyatlov': F_DYA, 'Slobodin': F_SLO, 'Kolmogorova': F_KOL}
    names = {'Dyatlov': 'IGOR DYATLOV', 'Slobodin': 'RUSTEM SLOBODIN', 'Kolmogorova': 'ZINAIDA KOLMOGOROVA'}
    for k, (nm, pa) in enumerate(which):
        if pa <= 0:
            continue
        x, y = route_pt(pos[nm])
        circle(c, x, y, 12, 'amber', a * pa)
        cx_, cy_ = x + (150 if k % 2 == 0 else -150), y + (-80 if k % 2 == 0 else 70)
        c.drawLine(x, y, cx_, cy_, P('amber', a * pa * 0.7, stroke=3))
        name_card(c, cx_, cy_, names[nm], a * pa, size=34, outline='amber', sc=sc)
        if nm == 'Slobodin' and date_slo > 0:
            date_box(c, '5 MAR', cx_, cy_ + 100, a * date_slo, 40)
        if arrows > 0:
            hd = heading(ROUTE, pos[nm])
            L = 60 + 90 * stop
            ex, ey = x - math.cos(hd) * L, y - math.sin(hd) * L
            arrow(c, x - math.cos(hd) * 20, y - math.sin(hd) * 20, ex, ey, 'amber', a * arrows, 8, clamp(arrows * 1.5), 26)


def b30(c, t, dur, ctx):
    td = cue(ctx, dur, 'Igor Dyatlov') - 0.2
    tz = cue(ctx, dur, 'Zinaida') - 0.2
    ts = cue(ctx, dur, 'Rustem') - 0.2
    with cam(c, t, dur, (1.0, 1.06), ((40, 40), (0, 30))):
        topdown(c, t, 1, 0.45, 0.42, 1, 0.6, 1, route=1)
        name_card(c, CEDAR_P[0] + 200, CEDAR_P[1] - 30, '2 at the cedar', 0.85, size=30)
        slope_cards(c, t, (('Dyatlov', prog(t, td, 0.5, back)), ('Slobodin', prog(t, ts, 0.5, back)), ('Kolmogorova', prog(t, tz, 0.5, back))),
                    1, date_slo=prog(t, cue(ctx, dur, 'March 5') - 0.2, 0.4))
        tag(c, 'THE TENT', TENT_P[0], TENT_P[1] - 60, 40, 'amber', 'ink', 0.9, name='black', weight=400)
    kick(c, 'Between the cedar and the tent', 1030, t, fade_io(t, dur), 'cream', 34)


def b31(c, t, dur, ctx):
    with cam(c, t, dur, (1.12, 1.18), ((-90, -40), (-110, -40))):
        topdown(c, t, 1, 0.45, 0.42, 1, 0.3, 1, route=1, tent_hl=0.6 + 0.4 * math.sin(t * 3))
        ap = prog(t, 0.6, 1.0)
        st = prog(t, 0.6, dur * 0.5, ease_out)
        slope_cards(c, t, (('Dyatlov', 1), ('Slobodin', 1), ('Kolmogorova', 1)), 1, arrows=ap, stop=st)
    tag(c, 'trying to get back to the tent?', W / 2, 1010, 46, 'amber', 'ink', prog(t, 1.0, 0.5), name='black', weight=400)


def b32(c, t, dur, ctx):
    tsk = cue(ctx, dur, 'Slobodin also')
    with cam(c, t, dur, (1.0, 1.05)):
        clipboard(c, 760, 560, 640, 820, 1, 'HYPOTHERMIA')
        names = ['Yuri Doroshenko', 'Yuri Krivonischenko', 'Igor Dyatlov', 'Zinaida Kolmogorova', 'Rustem Slobodin']
        for k, nm in enumerate(names):
            p = prog(t, 0.5 + k * 0.45, 0.4)
            y = 350 + k * 100
            text(c, nm, 560, y + 14, 40, 'hand', 700, INKP, align='left', alpha=p, shadow=False)
            check(c, 500, y, 50, (40, 130, 70), p, p)
        sp = prog(t, tsk - 0.2, 0.5, back)
        if sp > 0:
            c.drawLine(1080, 764, 1180, 700, P('amber', sp, stroke=4))
            c.save(); c.translate(1420, 660); c.rotate(3); c.scale(sp, sp)
            rrect(c, -230, -110, 460, 220, 14, (250, 236, 170), 1, shadow=True)
            skull(c, -150, 10, 0.55, 1, prog(t, tsk + 0.3, 0.6), INKP, 'red')
            text(c, 'skull fracture', 60, -20, 40, 'hand', 700, INKP, alpha=1, shadow=False)
            text(c, 'not judged fatal', 60, 36, 40, 'hand', 700, 'red', alpha=1, shadow=False)
            c.restore()
    kick(c, 'The doctors\u2019 conclusion', 110, t, fade_io(t, dur), 'amber', 34)


def ravine_section(c, t, a=1.0, snow_h=1.0, x0=360, x1=1560, floor=930, top=330, stream=0.0, layers=7):
    """Cross-section of the ravine: V-shaped banks filled with snow up to `top` (scaled by snow_h)."""
    poly(c, [(-300, 300), (x0, 300), (x0 + 160, floor), (x1 - 160, floor), (x1, 300), (W + 300, 300), (W + 300, H + 300), (-300, H + 300)], ROCK, a)
    st = lerp(floor, top, snow_h)
    def bank_x(y, side):
        f = (y - 300) / (floor - 300)
        return lerp(x0, x0 + 160, f) if side < 0 else lerp(x1, x1 - 160, f)
    if snow_h > 0:
        pts = [(bank_x(st, -1), st), (bank_x(st, 1), st), (x1 - 160, floor), (x0 + 160, floor)]
        poly(c, pts, SNOW, a)
        for k in range(1, layers):
            y = lerp(st, floor, k / layers)
            c.drawLine(bank_x(y, -1) + 4, y, bank_x(y, 1) - 4, y, P(SNOW2, a * 0.7, stroke=3))
    c.drawRect(skia.Rect(-300, 260, x0 + 2, 304), P(SNOW, a)); c.drawRect(skia.Rect(x1 - 2, 260, W + 300, 304), P(SNOW, a))
    if stream > 0:
        pe = P((90, 170, 220), a * stream, stroke=10); pe.setPathEffect(skia.DashPathEffect.Make([40, 20], -t * 80 % 60))
        c.drawLine(x0 + 170, floor - 8, x1 - 170, floor - 8, pe)
    return st


def b33(c, t, dur, ctx):
    tm = cue(ctx, dur, 'And when')
    with cam(c, t, dur, (1.0, 1.05)):
        winter_night(c, t, 300, None, 0.6)
        ravine_section(c, t, 1, 1.0)
        for k in range(4):
            bl = 0.35 + 0.35 * (0.5 + 0.5 * math.sin(t * 3 + k * 1.4))
            x = 630 + k * 220; y = 800
            rrect(c, x - 100, y - 55, 200, 110, 14, INKC, 0.8 * prog(t, 0.3 + k * 0.2, 0.4))
            rrect(c, x - 100, y - 55, 200, 110, 14, None, bl * prog(t, 0.3 + k * 0.2, 0.4), stroke=('amber', 5))
            qmark(c, x, y - 22, 90, 'amber', bl * prog(t, 0.3 + k * 0.2, 0.4))
    headline(c, '4 STILL MISSING', 170, t, 0.2, 100, 'cream')
    tag(c, 'a tragedy turned into a mystery', W / 2, 1020, 44, 'amber', 'ink', prog(t, tm + 0.6, 0.5))


# =====================================================================================
# CHAPTER 3: What the snow gave back
# =====================================================================================
def b34(c, t, dur, ctx):
    a = fade_io(t, dur)
    mp = prog(t, 0.3, max(1.0, cue(ctx, dur, 'into a ravine') - 0.3), smooth)
    with cam(c, t, dur, (1.0, 1.04)):
        c.save(); c.translate(W / 2, 600); c.scale(1.5, 1.5); c.translate(-CEDAR_P[0] - 40, -CEDAR_P[1] - 40)
        topdown(c, t, 1, 0.45, 0.42, 1, 0, 1)
        td_ravine(c, 1, prog(t, cue(ctx, dur, 'into a ravine') - 0.2, 0.5))
        rp = prog(t, cue(ctx, dur, 'seventy-five') - 0.3, 0.8, smooth)
        if rp > 0:
            line(c, CEDAR_P[0], CEDAR_P[1], lerp(CEDAR_P[0], RAVINE_P[0], rp), lerp(CEDAR_P[1], RAVINE_P[1], rp), 'amber', 1, 5, 1, dash=[12, 8])
            tag(c, '75 m', (CEDAR_P[0] + RAVINE_P[0]) / 2 + 70, (CEDAR_P[1] + RAVINE_P[1]) / 2, 40, 'amber', 'ink', rp, name='black', weight=400)
        c.drawRect(skia.Rect(-2000, -2000, 4000, 4000), P(SNOW, 0.55 * (1 - mp)))
        c.restore()
    # season bar
    x0, x1, y = 360, 1560, 150
    rrect(c, x0 - 60, y - 70, x1 - x0 + 120, 130, 20, 'ink', 0.7 * a)
    line(c, x0, y, x1, y, 'muted', a, 6)
    for k, m in enumerate(('FEB', 'MAR', 'APR', 'MAY')):
        xx = lerp(x0, x1, k / 3)
        text(c, m, xx, y + 46, 30, 'sans', 800, 'cream', alpha=a, track=2)
        circle(c, xx, y, 8, 'cream', a)
    line(c, x0, y, lerp(x0, x1, mp), y, 'amber', a, 8)
    circle(c, lerp(x0, x1, mp), y, 16, 'amber', a)
    text(c, 'SNOW MELTING', lerp(x0, x1, mp), y - 26, 26, 'sans', 800, 'amber', alpha=a * 0.9, track=2)


def b35(c, t, dur, ctx):
    names = [('Lyudmila Dubinina', 'LYUDMILA DUBININA'), ('Semyon Zolotaryov', 'SEMYON ZOLOTARYOV'),
             ('Alexander Kolevatov', 'ALEXANDER KOLEVATOV'), ('Nikolai', 'NIKOLAI THIBEAUX-BRIGNOLLE')]
    tf = cue(ctx, dur, 'they found')
    dig = prog(t, 0.4, max(1.0, tf), smooth)
    with cam(c, t, dur, (1.0, 1.05)):
        winter_night(c, t, 300, None, 0.6)
        st = ravine_section(c, t, 1, 1.0 - 0.0 * dig)
        # dug shaft
        c.drawRect(skia.Rect(560, st, lerp(560, 1360, dig), 930), P((40, 62, 80), 0.9))
        hp = prog(t, 0.3, 0.8)
        line(c, 300, st, 300, 930, 'amber', hp, 6)
        for yy in (st, 930):
            c.drawLine(282, yy, 318, yy, P('amber', hp, stroke=6))
        tag(c, '4 m', 250, (st + 930) / 2 + 20, 64, 'amber', 'ink', hp, align='right', name='black', weight=400)
        for k, (ph, nm) in enumerate(names):
            p = prog(t, cue(ctx, dur, ph) - 0.3, 0.5, back)
            if p <= 0:
                continue
            x = 950; y = 520 + k * 105
            name_card(c, x, y, nm, clamp(p), size=36, candle_=True, t=t, outline='amber', w=620)
    kick(c, 'In the ravine, early May', 120, t, fade_io(t, dur), 'cream', 36)
    tag(c, 'THE LAST FOUR', W / 2, 220, 56, 'amber', 'ink', prog(t, tf, 0.4), name='black', weight=400)


def b36(c, t, dur, ctx):
    tc = cue(ctx, dur, 'And some')
    with cam(c, t, dur, (1.0, 1.04)):
        ltxt = ['YURI DOROSHENKO', 'YURI KRIVONISCHENKO']
        rtxt = ['DUBININA', 'ZOLOTARYOV', 'KOLEVATOV', 'THIBEAUX-BRIGNOLLE']
        text(c, 'AT THE CEDAR', 420, 330, 40, 'sans', 800, 'muted', alpha=prog(t, 0.1, 0.4), track=3)
        text(c, 'IN THE RAVINE', 1480, 220, 40, 'sans', 800, 'muted', alpha=prog(t, 0.1, 0.4), track=3)
        for k, s in enumerate(ltxt):
            name_card(c, 420, 450 + k * 150, s, prog(t, 0.2 + k * 0.15, 0.4), size=42, w=560)
        for k, s in enumerate(rtxt):
            name_card(c, 1480, 330 + k * 150, s, prog(t, 0.3 + k * 0.15, 0.4), size=42, w=560, outline='amber')
        tag(c, 'better dressed', 1480, 960, 50, 'amber', 'ink', prog(t, cue(ctx, dur, 'better dressed') - 0.3, 0.4), name='black', weight=400)
        items = [('coat', (120, 70, 64)), ('hat', (90, 110, 150)), ('strip', (110, 100, 80))]
        for k, (kind, col) in enumerate(items):
            p = prog(t, tc + k * 0.45, 1.5, ease_io)
            if p <= 0:
                continue
            sx, sy = 720, 450 + (k % 2) * 150; ex, ey = 1130, 330 + k * 150
            x = lerp(sx, ex, p); y = lerp(sy, ey, p) - math.sin(p * math.pi) * 200
            glow(c, x, y, 120, 'amber', 0.25)
            garment(c, x, y, 0.85, 1, kind, col, math.sin(p * 6) * 10)


def b37(c, t, dur, ctx):
    tw_ = cue(ctx, dur, 'The living')
    with cam(c, t, dur, (1.0, 1.08)):
        glow(c, 900, 600, 700, 'amber', 0.25 + 0.1 * prog(t, tw_, 1.0))
        # a foot (side view), gently wrapped in a strip of fabric
        foot = skia.Path(); foot.moveTo(700, 380)
        foot.lineTo(860, 380); foot.lineTo(870, 640); foot.cubicTo(900, 680, 1080, 690, 1140, 730)
        foot.cubicTo(1175, 755, 1160, 800, 1110, 805); foot.lineTo(700, 805); foot.cubicTo(650, 805, 640, 740, 690, 700); foot.close()
        c.drawPath(foot, P((40, 52, 60), 1))
        c.drawPath(foot, P('cream', 1, stroke=6))
        wp = prog(t, 0.6, max(1.2, tw_ - 0.6), ease_io)
        c.save(); c.clipPath(foot, doAntiAlias=True)
        for k in range(6):
            q = clamp(wp * 6 - k)
            if q <= 0:
                continue
            y = 790 - k * 70
            c.save(); c.translate(620, y); c.rotate(-14)
            c.drawRect(skia.Rect(0, -30, 600 * q, 30), P((132, 118, 92), 1))
            c.drawLine(0, -30, 600 * q, -30, P((90, 80, 60), 1, stroke=4))
            for j in range(int(14 * q)):
                c.drawLine(20 + j * 42, -26, 20 + j * 42, 26, P((100, 90, 70), 0.7, stroke=3))
            c.restore()
        c.restore()
        tag(c, 'Krivonischenko\u2019s trousers', 1220, 470, 44, 'cream', 'ink', prog(t, 0.4, 0.5), align='left')
        tag(c, 'around Dubinina\u2019s foot', 1220, 545, 44, 'cream', 'ink', prog(t, 1.2, 0.5), align='left')
        c.drawLine(1200, 500, 1080, 600, P('amber', prog(t, 0.6, 0.5), stroke=3))
    headline(c, 'THEY KEPT EACH OTHER WARM', 180, t, tw_ - 0.1, 86, 'amber')


def b38(c, t, dur, ctx):
    with cam(c, t, dur, (1.0, 1.1)):
        c.drawRect(skia.Rect(-300, -300, W + 300, H + 300), P('black', 0.5 * prog(t, 0, 0.8)))
        pl = 1 + 0.06 * math.sin(t * 4)
        glow(c, W / 2, 500, 420 * pl, 'amber', 0.35)
        qmark(c, W / 2, 470, 460 * pl, 'amber', prog(t, 0.2, 0.5))
    headline(c, 'INJURIES NO ONE EXPECTED', 960, t, cue(ctx, dur, 'These four') - 0.1, 76, 'cream')


def b39(c, t, dur, ctx):
    ts = cue(ctx, dur, 'Thibeaux')
    with cam(c, t, dur, (1.0, 1.04)):
        for k in range(2):
            pr = prog(t, 0.1 + k * (ts - 0.4), 0.6)
            cx = 540 + k * 840
            rrect(c, cx - 380, 220, 760, 700, 24, (14, 34, 44), pr * 0.9, shadow=True)
            rrect(c, cx - 380, 220, 760, 700, 24, None, pr, stroke=(MED, 2))
        p1 = prog(t, 0.1, 0.6)
        ribcage(c, 540, 560, 1.6, p1, prog(t, 0.8, 1.6))
        text(c, 'MULTIPLE BROKEN RIBS', 540, 860, 40, 'black', 400, 'cream', alpha=p1)
        text(c, 'Dubinina \u00b7 Zolotaryov', 540, 300, 36, 'sans', 700, 'muted', alpha=p1)
        p2 = prog(t, ts - 0.3, 0.6)
        skull(c, 1380, 600, 1.8, p2, prog(t, ts + 0.2, 0.8))
        text(c, 'SEVERE SKULL FRACTURE', 1380, 860, 40, 'black', 400, 'cream', alpha=p2)
        text(c, 'Thibeaux-Brignolle', 1380, 300, 36, 'sans', 700, 'muted', alpha=p2)
    kick(c, 'Clinical diagram', 140, t, fade_io(t, dur) * 0.8, 'muted', 28)


def b40(c, t, dur, ctx):
    ty = cue(ctx, dur, 'Yet there')
    with cam(c, t, dur, (1.0, 1.05)):
        cp = prog(t, 0.2, 0.8, ease_in)
        car(c, lerp(-100, 560, cp), 760, 460, 1)
        fa = win(t, 0.8, ty + 0.2)
        if t > 0.7:
            for k in range(3):
                arrow(c, 820, 520 + k * 60, 1110, 520 + k * 60, 'amber', fa, 12, prog(t, 0.7 + k * 0.1, 0.4), 34)
            tag(c, 'force like a car crash', 960, 380, 50, 'amber', 'ink', fa, name='black', weight=400)
        body_outline(c, 1360, 900, 600, 1, MED)
        if t > ty:
            q = prog(t, ty, 0.6)
            glow(c, 1360, 600, 340, (120, 220, 200), 0.25 * q)
            check(c, 1620, 420, 80, 'green', q, q)
            tag(c, 'few external wounds', 1360, 1010, 46, 'cream', 'ink', q)
    kick(c, 'The medical examiner', 140, t, fade_io(t, dur), 'muted', 32)


def bookmark(c, x, y, s=1.0, a=1.0, col='amber'):
    poly(c, [(x - 40 * s, y - 80 * s), (x + 40 * s, y - 80 * s), (x + 40 * s, y + 80 * s), (x, y + 50 * s), (x - 40 * s, y + 80 * s)], col, a)


def b41(c, t, dur, ctx):
    tb = cue(ctx, dur, "We'll come back")
    with cam(c, t, dur, (1.0, 1.06)):
        headline(c, 'MISSING TISSUE', 520, t, 0.2, 150, 'cream')
        text(c, 'some soft tissue of the face, including eyes', W / 2, 640, 42, 'sans', 600, 'muted', alpha=prog(t, 0.8, 0.5))
        bp = prog(t, tb - 0.2, 0.5, back)
        if bp > 0:
            c.save(); c.translate(560, 810); c.scale(bp * 0.6, bp * 0.6); c.rotate(-8)
            bookmark(c, 0, 0, 1.4, 1)
            c.restore()
            tag(c, 'WE\u2019LL RETURN TO THIS', W / 2, 820, 50, 'amber', 'ink', clamp(bp), name='black', weight=400)


def b42(c, t, dur, ctx):
    tt = cue(ctx, dur, 'tested their clothing')
    with cam(c, t, dur, (1.0, 1.05)):
        room(c)
        geiger(c, 420, 600, 1.3, prog(t, 0.2, 0.5), t, 0.2 + 0.6 * prog(t, tt, 1.0))
        items = [('sweater', (150, 80, 70)), ('coat', (90, 110, 130)), ('strip', (110, 100, 80)), ('hat', (120, 120, 90))]
        for k, (kind, col) in enumerate(items):
            p = prog(t, tt - 0.3 + k * 0.3, 0.5, back)
            if p <= 0:
                continue
            x = 960 + k * 230; y = 800
            garment(c, x, y, 0.85 * p, 1, kind, col)
            rrect(c, x - 30, y + 90, 60, 50, 8, PAPERC, clamp(p))
            text(c, str(k + 1), x, y + 128, 36, 'black', 400, INKP, alpha=clamp(p), shadow=False)
        if t > tt:
            ph = (t * 4) % 1
            for k in range(3):
                text(c, 'click', 470 + k * 50, 460 - ph * 60 - k * 26, 36, 'hand', 700, 'cream', alpha=(1 - ph) * 0.8)
    date_box(c, 'MAY 1959', W / 2, 300, fade_io(t, dur) * prog(t, 0.2, 0.4), 56)
    kick(c, 'The city\u2019s chief radiologist', 1030, t, fade_io(t, dur), 'cream', 32)
    headline(c, 'THE STRANGEST RESULT', 160, t, 0.1, 72, 'amber')


def rad_chart(c, t, a=1.0, sweater=9900, others=(2600, 1800, 3900, 1200), wash=0.0, label=True, title_=True):
    x0, x1, y0, y1 = 360, 1600, 900, 240
    vmax = 11000
    Y = lambda v: lerp(y0, y1, v / vmax)
    c.drawLine(x0, y0, x1, y0, P('cream', a, stroke=4)); c.drawLine(x0, y0, x0, y1, P('cream', a, stroke=4))
    for v in (0, 5000, 10000):
        text(c, f'{v:,}', x0 - 20, Y(v) + 12, 30, 'sans', 600, 'muted', align='right', alpha=a)
    # bars
    vals = [sweater] + list(others)
    for k, v in enumerate(vals):
        bx = x0 + 120 + k * 230
        vv = v if k else lerp(sweater, 5200, wash)
        if k:
            vv = v * (1 - 0.4 * wash)
        col = 'amber' if k == 0 else (120, 170, 180)
        rrect(c, bx, Y(vv), 150, y0 - Y(vv), 8, col, a)
        if k == 0 and vv > 300:
            text(c, f'{int(vv):,}', bx + 75, Y(vv) - 24, 46, 'black', 400, 'amber', alpha=a)
            garment(c, bx + 75, y0 + 70, 0.4, a, 'sweater', (150, 80, 70))
    # limit
    ly = Y(5000)
    line(c, x0, ly, x1, ly, 'red', a, 5, 1, dash=[22, 12])
    if label:
        tag(c, 'SANITARY LIMIT \u2248 5,000', x1 - 10, ly - 22, 34, 'red', 'ink', a, align='right', name='black', weight=400)
    if title_:
        text(c, 'BETA RADIATION ON CLOTHING', (x0 + x1) / 2, 170, 40, 'sans', 800, 'cream', alpha=a, track=3)


def b43(c, t, dur, ctx):
    tw_ = cue(ctx, dur, 'before it was washed')
    grow = prog(t, 0.3, max(1.0, cue(ctx, dur, 'One sweater')), ease_out)
    sw = lerp(0, 9900, prog(t, cue(ctx, dur, 'One sweater') - 0.3, 1.4, ease_out))
    wash = prog(t, tw_, 1.4, ease_io)
    with cam(c, t, dur, (1.0, 1.04)):
        rad_chart(c, t, prog(t, 0.1, 0.5), max(sw, 1), [v * grow for v in (2600, 1800, 3900, 1200)], wash)
        if wash > 0:
            for k in range(8):
                ph = (t * 1.3 + k / 8) % 1
                circle(c, 555 + math.sin(k * 3) * 60, lerp(260, 900, ph), 8 + 6 * (k % 3), (130, 200, 240), wash * (1 - ph) * 0.9)
            tag(c, 'after washing', 555, 1010, 40, (130, 200, 240), 'ink', wash)
        if sw > 9000:
            tag(c, 'nearly twice the limit', 1080, 300, 44, 'amber', 'ink', prog(t, cue(ctx, dur, 'nearly twice') - 0.2, 0.4) * (1 - wash))


def b44(c, t, dur, ctx):
    tc = cue(ctx, dur, 'The official cause')
    with cam(c, t, dur, (1.0, 1.05)):
        op = 1 - prog(t, 0.5, 0.6, ease_in)
        folder(c, W / 2, 790, 700, 400, 1, op, 'CASE CLOSED' if op < 0.5 else '', sub='Sverdlovsk, 1959')
        if op <= 0:
            flash(c, t, 1.1, 0.25)
        stamp(c, 'CLOSED', W / 2 + 240, 920, t, 1.1, 60, 'red', -10)
    date_box(c, '28 MAY 1959', W / 2, 200, fade_io(t, dur) * prog(t, 0.2, 0.4), 56)
    qa = prog(t, tc + 0.3, 0.4)
    if qa > 0:
        rrect(c, 200, 340, 1520, 150, 20, 'ink', 0.82 * qa * fade_io(t, dur))
        text(c, '\u201CA COMPELLING NATURAL FORCE\u201D', W / 2, 440, 72, 'black', 400, 'amber', alpha=qa * fade_io(t, dur), reveal=prog(t, tc + 0.3, 1.2), maxw=1500)


def b45(c, t, dur, ctx):
    tclose = cue(ctx, dur, 'and the area')
    with cam(c, t, dur, (1.0, 1.04)):
        folder(c, 520, 600, 600, 400, 1, 0, 'CLASSIFIED', rot=-3)
        lp = prog(t, 0.3, 0.5, ease_in)
        padlock(c, 790, lerp(200, 700, lp), 1.4, clamp(lp * 3), shut=prog(t, 0.8, 0.3))
        if lp >= 1:
            flash(c, t, 0.8, 0.2)
        # small map with a closed zone
        mp = prog(t, tclose - 0.4, 0.6)
        if mp > 0:
            rrect(c, 1060, 260, 720, 640, 24, (10, 28, 40), mp, shadow=True)
            c.save(); c.clipRect(skia.Rect(1060, 260, 1780, 900))
            c.translate(1420, 580); c.scale(0.5, 0.5); c.translate(-W / 2, -H / 2)
            dome_mountain(c, 960, 800, 1300, 420, mp)
            forest(c, 200, 1700, 820, 140, 14, 61, PINE, mp, 0.4)
            c.restore()
            rp = prog(t, tclose, 1.0, smooth)
            pa = skia.Path(); pa.addArc(skia.Rect(1160, 360, 1680, 800), -90, 360 * rp)
            pe = P('red', mp, stroke=10); pe.setPathEffect(skia.DashPathEffect.Make([30, 16], 0)); c.drawPath(pa, pe)
            yrs = 3 - int(clamp((t - tclose - 1.0) / max(0.5, dur - tclose - 1.4)) * 2.999) if t > tclose + 1.0 else 3
            tag(c, 'CLOSED TO HIKERS: 3 YEARS', 1420, 970, 44, 'red', 'ink', prog(t, tclose + 0.6, 0.4), name='black', weight=400)


def bone_icon(c, x, y, s=1.0, a=1.0, col='cream', crack=1.0):
    c.drawLine(x - 90 * s, y, x + 90 * s, y, P(col, a, stroke=34 * s))
    for d in (-1, 1):
        circle(c, x + d * 100 * s, y - 20 * s, 26 * s, col, a); circle(c, x + d * 100 * s, y + 20 * s, 26 * s, col, a)
    if crack:
        polyline(c, [(x - 6 * s, y - 20 * s), (x + 8 * s, y - 4 * s), (x - 8 * s, y + 6 * s), (x + 6 * s, y + 20 * s)], 'red', a, 6 * s, crack)


def evidence_row(c, t, t0s, y=560, a=1.0, gap=380, merge=0.0, size=1.0):
    kinds = ['q', 'bone', 'rad', 'lock']
    labs = ['VAGUE VERDICT', 'BROKEN BONES', 'RADIATION', 'SECRET FILE']
    for k, kind in enumerate(kinds):
        p = prog(t, t0s[k], 0.4, back)
        if p <= 0:
            continue
        x = W / 2 + (k - 1.5) * gap; yy = y
        x = lerp(x, W / 2 + math.cos(t * 2 + k * 1.57) * 80, merge); yy = lerp(yy, y + math.sin(t * 2 + k * 1.57) * 50, merge)
        al = a * clamp(p) * (1 - merge)
        circle(c, x, yy, 130 * p * size, INKC, al * 0.9); circle(c, x, yy, 130 * p * size, 'amber', al, stroke=4)
        if kind == 'q':
            qmark(c, x, yy - 20, 170 * p * size, 'amber', al)
        elif kind == 'bone':
            bone_icon(c, x, yy, 0.9 * p * size, al)
        elif kind == 'rad':
            radiation(c, x, yy, 80 * p * size, al)
        else:
            padlock(c, x, yy + 10 * size, 0.9 * p * size, al)
        text(c, labs[k], x, yy + 190 * size, 36 * size, 'black', 400, 'cream', alpha=al)


def b46(c, t, dur, ctx):
    phr = ['A vague', 'Broken bones', 'Radioactive', 'A secret']
    t0s = [cue(ctx, dur, p) - 0.15 for p in phr]
    tg = cue(ctx, dur, 'You can guess')
    mg = prog(t, tg - 0.1, 1.0, ease_io)
    with cam(c, t, dur, (1.0, 1.06)):
        evidence_row(c, t, t0s, 520, 1, 400, mg)
        if mg > 0:
            r = rnd(81, (40, 4))
            for i in range(40):
                ang = r[i][0] * 6.28 + t * (0.8 + r[i][1])
                rad = (80 + 520 * r[i][2]) * mg
                qmark(c, W / 2 + math.cos(ang) * rad * 1.3, 540 + math.sin(ang) * rad * 0.6, 40 + 70 * r[i][3], 'amber' if i % 4 == 0 else 'cream', mg * (0.3 + 0.5 * r[i][3]))
    if mg > 0.5:
        tag(c, 'you can guess what happened next', W / 2, 1000, 46, 'cream', 'ink', prog(t, tg + 0.4, 0.4))


# =====================================================================================
# CHAPTER 4: Yetis, rockets and silent sound
# =====================================================================================
NOTE_COLS = [(250, 226, 120), (250, 190, 150), (180, 226, 200), (190, 210, 250), (240, 240, 230)]
NOTE_WORDS = ['YETI', 'ROCKETS', 'INFRASOUND', 'AVALANCHE', 'MANSI?', 'RADIATION', 'WIND', 'LIGHTS IN THE SKY', 'SECRET TEST', 'SNOW SLAB',
              'HURRICANE', '?', '?', '?', '?']


def theory_wall(c, t, n, a=1.0, seed=31, cols=13, rows=7, size=26):
    r = rnd(seed, (cols * rows, 4))
    order = np.argsort(r[:, 3])
    for j in range(min(n, cols * rows)):
        k = int(order[j])
        i, jj = k % cols, k // cols
        x = 110 + i * 142 + (r[k][0] - 0.5) * 30; y = 170 + jj * 128 + (r[k][1] - 0.5) * 24
        word = NOTE_WORDS[k % len(NOTE_WORDS)]
        sticky(c, x, y, 128, 108, NOTE_COLS[k % 5], (r[k][2] - 0.5) * 14, a, word, size if len(word) < 9 else 20)


def b47(c, t, dur, ctx):
    t75 = cue(ctx, dur, 'seventy-five')
    with cam(c, t, dur, (1.0, 1.05)):
        c.drawRect(skia.Rect(-200, -200, W + 200, H + 200), P((54, 44, 36)))
        for k in range(30):
            circle(c, (k * 397) % W, (k * 211) % H, 3, (40, 32, 26), 0.8)
        n = int(91 * prog(t, 0.2, max(1.0, t75), ease_in))
        theory_wall(c, t, n, 1)
    v = int(75 * prog(t, 0.3, max(1.0, t75 + 0.3), ease_out))
    rrect(c, W / 2 - 300, 400, 600, 300, 30, 'ink', 0.85)
    rrect(c, W / 2 - 300, 400, 600, 300, 30, None, 1, stroke=('amber', 4))
    text(c, str(v), W / 2, 610, 200, 'black', 400, 'amber', shadow=False)
    text(c, 'EXPLANATIONS', W / 2, 670, 38, 'sans', 800, 'cream', shadow=False, track=4)
    tag(c, 'counted by Russian prosecutors', W / 2, 800, 40, 'cream', 'ink', prog(t, t75 - 0.6, 0.4))


def b48(c, t, dur, ctx):
    tg = cue(ctx, dur, 'got retold')
    td = cue(ctx, dur, 'in 2014')
    gp = prog(t, 0.3, max(1.0, tg), ease_io)
    with cam(c, t, dur, (1.0, 1.06)):
        winter_night(c, t, 900, None, 0.6)
        c.drawRect(skia.Rect(-200, 900, W + 200, H + 300), P((140, 168, 186)))
        # the doodle grows into a looming silhouette
        if gp < 1:
            snowman(c, 760, 900 - gp * 40, 1.4 + gp * 2, 1 - gp, 'cream', t, 1)
        if gp > 0:
            glow(c, 760, 905 - lerp(200, 720, gp) * 0.5, lerp(200, 720, gp) * 0.8, (150, 190, 210), 0.18 * clamp(gp * 1.5))
            yeti(c, 760, 905, lerp(200, 720, gp), clamp(gp * 1.5), (52, 68, 80), eyes=prog(t, tg, 0.6))
        tp = prog(t, td - 0.4, 0.6, back)
        if tp > 0:
            c.save(); c.translate(1450, 600); c.scale(tp * 1.4, tp * 1.4)
            tv(c, 0, 0, 1, 1, t, '2014')
            c.restore()
            tag(c, 'a TV special ran with the idea', 1450, 900, 40, 'cream', 'ink', clamp(tp))
    headline(c, 'THE YETI', 170, t, 0.2, 110, 'cream')
    tag(c, 'from the hikers\u2019 own snowman joke', W / 2, 270, 40, 'amber', 'ink', prog(t, cue(ctx, dur, "hikers' own") - 0.2, 0.4))


def b49(c, t, dur, ctx):
    tp = cue(ctx, dur, 'A photo')
    ta = cue(ctx, dur, 'and an animal')
    dp = prog(t, tp, 1.4, ease_io)
    with cam(c, t, dur, (1.0, 1.04)):
        winter_night(c, t, 900, None, 0.6)
        c.drawRect(skia.Rect(-200, 900, W + 200, H + 300), P((140, 168, 186)))
        if dp < 1:
            yeti(c, 560, 905, 720, 1 - dp, (52, 68, 80))
        if dp > 0:
            silhouette(c, 560, 905, 560, 'cream', dp, fill=False)
            tag(c, 'an ordinary man', 560, 280, 44, 'cream', 'ink', prog(t, tp + 0.8, 0.4))
        cp = prog(t, ta - 0.3, 0.5)
        if cp > 0:
            clipboard(c, 1360, 560, 620, 600, cp, 'AN ANIMAL ATTACK?')
            for k, (q, mk) in enumerate((('claw or bite wounds?', 'cross'), ('external wounds?', 'few'))):
                y = 520 + k * 140
                p = prog(t, ta + 0.4 + k * 0.7, 0.4)
                text(c, q, 1130, y + 12, 38, 'hand', 700, INKP, align='left', alpha=cp * p, shadow=False)
                if mk == 'cross':
                    cross(c, 1580, y, 60, 'red', cp, p)
                else:
                    text(c, 'FEW', 1580, y + 16, 40, 'black', 400, 'red', alpha=cp * p, shadow=False)
    headline(c, 'THE EVIDENCE DOESN\u2019T FIT', 160, t, 0.15, 74, 'amber')


def b50(c, t, dur, ctx):
    tr = cue(ctx, dur, 'That idea was rejected')
    a = fade_io(t, dur)
    to = wmap(c, *geo(62.0, lerp(61.0, 61.5, smooth(t / dur))), lerp(14, 16, smooth(t / dur)), a, hl={'ru': RU_HL})
    urals_ridge(c, to, a)
    # soft region east of the northern Urals
    cx, cy = gto(to, 62.5, 61.8)
    glow(c, cx, cy, 380, 'amber', 0.25 * a * prog(t, 0.3, 0.6))
    pa = skia.Path(); pa.addOval(skia.Rect(cx - 330, cy - 240, cx + 330, cy + 240))
    pe = P('amber', a * prog(t, 0.3, 0.6), stroke=4); pe.setPathEffect(skia.DashPathEffect.Make([18, 12], 0)); c.drawPath(pa, pe)
    tag(c, 'Mansi homeland', cx + 80, cy + 160, 44, 'amber', 'ink', a * prog(t, 0.5, 0.5), name='serif', weight=400)
    kx, ky = gto(to, *KHOLAT)
    pin(c, kx, ky, t, 'the pass', a, 0.3, side='left', size=36)
    sp = prog(t, 0.9, 1.0, ease_out) * (1 - prog(t, tr + 0.4, 0.8))
    if sp > 0:
        arrow(c, cx + 200, cy + 40, kx + 40, ky + 10, 'red', a * sp, 10, sp, 34)
        tag(c, 'SUSPECTED', (cx + kx) / 2 + 120, (cy + ky) / 2 + 60, 40, 'red', 'ink', a * sp, name='black', weight=400)
    stamp(c, 'REJECTED', W / 2, 520, t, tr, 110, 'red', -8, a)
    if t > tr + 0.8:
        for k, s in enumerate(('no sign of an attack', 'the mountain was not sacred to them')):
            tag(c, s, W / 2, 790 + k * 80, 42, 'cream', 'ink', a * prog(t, tr + 0.8 + k * 1.2, 0.4))


def b51(c, t, dur, ctx):
    tc = cue(ctx, dur, 'including a group')
    with cam(c, t, dur, (1.0, 1.06)):
        winter_night(c, t, 820, None, 1)
        ridge(c, 760, 40, (40, 70, 90), 1, seed=3)
        dome_mountain(c, 640, 860, 900, 260, 1, (120, 150, 170), (90, 120, 140))
        c.drawRect(skia.Rect(-200, 850, W + 200, H + 300), P((90, 120, 140)))
        for k in range(4):
            ph = (t * 0.05 + k * 0.23) % 1
            x = lerp(-100, W + 100, ph); y = 260 + 90 * math.sin(ph * 6 + k) + k * 50
            orb(c, x, y, 26 + 8 * k, 1, t)
        cp = prog(t, tc - 0.2, 0.5, back)
        if cp > 0:
            cx_, cy_ = 1500, 900
            c.save(); c.translate(cx_, cy_); c.scale(cp, cp)
            tent_side(c, 0, 0, 120, 50, 1, (150, 130, 90), guys=False)
            campfire(c, 110, 4, 0.6, t, 1, 1)
            c.restore()
            for k in range(3):
                line(c, cx_, cy_ - 60, 640 + (k - 1) * 120, 600 - k * 60, 'cream', 0.7 * cp, 3, prog(t, tc + 0.3 + k * 0.2, 0.8), dash=[12, 10])
            tag(c, 'another group, ~50 km south', cx_, cy_ + 110, 38, 'cream', 'ink', clamp(cp))
    headline(c, 'BRIGHT SPHERES IN THE SKY', 150, t, cue(ctx, dur, 'bright spheres') - 0.2, 72, 'amber')
    tag(c, 'reported that winter', W / 2, 240, 38, 'cream', 'ink', prog(t, cue(ctx, dur, 'That winter') + 0.3, 0.4))


def b52(c, t, dur, ctx):
    ts = cue(ctx, dur, 'one of those spheres')
    with cam(c, t, dur, (1.0, 1.05)):
        # left: sphere bursts above the tent
        sky(c, (4, 12, 24), (28, 66, 84), 760)
        c.save(); c.clipRect(skia.Rect(-300, -300, 900, H + 300))
        stars(c, t, 0.8, 50, 700, x0=0, x1=900)
        c.drawRect(skia.Rect(-300, 760, 900, H + 300), P((140, 168, 186)))
        tent_side(c, 430, 780, 300, 100, 1)
        bp = prog(t, ts, 0.8, ease_out)
        orb(c, 430, 330, 50 + 30 * bp, 1, t)
        if bp > 0:
            for k in range(14):
                ang = k * math.pi / 7
                line(c, 430 + math.cos(ang) * 70, 330 + math.sin(ang) * 70, 430 + math.cos(ang) * (70 + 280 * bp), 330 + math.sin(ang) * (70 + 280 * bp),
                     'amber', (1 - bp * 0.6), 6)
            flash(c, t, ts, 0.3, 'amber')
        c.restore()
        c.drawRect(skia.Rect(900, -300, W + 300, H + 300), P((10, 22, 30)))
        # right: typewritten note
        pp = prog(t, 0.2, 0.6, ease_out)
        c.save(); c.translate(1400, lerp(700, 560, pp)); c.rotate(2)
        rrect(c, -390, -320, 780, 640, 8, PAPERC, pp, shadow=True)
        text(c, '1990', 0, -220, 70, 'mono', 700, INKP, alpha=pp, shadow=False)
        text(c, 'LEV IVANOV', 0, -140, 46, 'mono', 700, INKP, alpha=pp, shadow=False, track=4)
        text(c, 'original investigator', 0, -90, 34, 'mono', 400, (110, 100, 90), alpha=pp, shadow=False)
        text(c, 'suspected one of the spheres exploded near the group', 0, 20, 48, 'mono', 700, INKP, alpha=pp,
             shadow=False, maxw=640, reveal=prog(t, ts - 0.4, 2.0, clamp))
        c.restore()


def b53(c, t, dur, ctx):
    tr = cue(ctx, dur, 'And the radioactive')
    with cam(c, t, dur, (1.0, 1.05)):
        winter_night(c, t, 900, None, 0.8)
        c.drawRect(skia.Rect(-200, 900, W + 200, H + 300), P((90, 120, 140)))
        rp = prog(t, 0.2, max(1.5, tr), ease_io)
        pts = [(200 + 1300 * f, 900 - 820 * f + 520 * f * f) for f in np.linspace(0, rp, 40)]
        if len(pts) > 1:
            c.drawPath(path(pts, close=False), P('amber', 0.25, stroke=40, blur=12))
            c.drawPath(path(pts, close=False), P((255, 230, 170), 0.7, stroke=8))
            ex, ey = pts[-1]
            glow(c, ex - 40, ey + 10, 200, 'amber', 0.35)
            circle(c, ex - 40, ey + 10, 70, (255, 220, 150), 0.25)
            hd = math.atan2(pts[-1][1] - pts[-2][1], pts[-1][0] - pts[-2][0])
            rocket(c, ex, ey, 1.1, hd, 1, t)
            tag(c, 'a glowing \u201Csphere\u201D', ex - 40, ey + 140, 38, 'cream', 'ink', prog(t, 1.2, 0.5))
        lp = prog(t, tr - 0.2, 0.6)
        if lp > 0:
            radiation(c, 1720, 800, 90, lp)
            line(c, 1650, 730, pts[-1][0] + 20 if len(pts) > 1 else 1200, pts[-1][1] + 40 if len(pts) > 1 else 400, 'cream', lp, 4, lp, dash=[14, 10])
            tag(c, 'radioactive clothing?', 1700, 960, 40, RADC, 'ink', lp)
    headline(c, 'SOVIET ROCKET LAUNCHES?', 160, t, 0.2, 72, 'amber')


def b54(c, t, dur, ctx):
    tw_ = cue(ctx, dur, 'because washing')
    wash = prog(t, tw_ - 0.3, 1.5, ease_io)
    with cam(c, t, dur, (1.0, 1.04)):
        rad_chart(c, t, 1, 9900, (2600, 1800, 3900, 1200), wash)
        if wash > 0:
            for k in range(10):
                ph = (t * 1.2 + k / 10) % 1
                circle(c, 555 + k * 110, lerp(260, 900, ph), 8 + 6 * (k % 3), (130, 200, 240), wash * (1 - ph) * 0.9)
        tag(c, 'surface contamination on a few garments', W / 2, 1010, 42, 'cream', 'ink', prog(t, 0.6, 0.4))
    stamp(c, 'CONTAMINATION, NOT A BLAST', W / 2 + 160, 360, t, cue(ctx, dur, 'ruled out') - 0.1, 56, 'amber', -4)


def b55(c, t, dur, ctx):
    a = fade_io(t, dur)
    tb = cue(ctx, dur, 'could not have been seen')
    # left: map with the two sites
    c.save(); c.clipRect(skia.Rect(0, 0, 1000, H))
    c.translate(-460, 0)
    to = wmap(c, *geo(53, 55.5), 1.9 * lerp(1.0, 1.08, t / dur), a, hl={'ru': RU_HL})
    kx, ky = gto(to, *KAPYAR); px, py = gto(to, *KHOLAT)
    c.restore()
    kx -= 460; px -= 460
    pin(c, kx, ky, t, 'Kapustin Yar rocket site', a, 0.3, side='right', size=34)
    pin(c, px, py, t, 'the pass', a, 0.6, side='right', size=34)
    line(c, kx, ky, px, py, 'amber', a, 4, prog(t, 0.8, 1.0), dash=[14, 10])
    c.drawRect(skia.Rect(1000, 0, 1006, H), P('amber', a))
    # right: the curve of the Earth blocks the view
    c.drawRect(skia.Rect(1006, 0, W, H), P((8, 20, 30), a))
    cx, cy, R = 1460, 2300, 1500
    c.drawCircle(cx, cy, R, P((40, 84, 92), a)); c.drawCircle(cx, cy, R, P('cream', a * 0.4, stroke=3))
    ax = 1120; ay = cy - math.sqrt(R * R - (ax - cx) ** 2)
    bx = 1800; by = cy - math.sqrt(R * R - (bx - cx) ** 2)
    rocket(c, ax, ay - 40 - 20 * prog(t, 1.0, 1.5), 0.6, -1.2, a, t)
    text(c, 'launch', ax, ay + 50, 30, 'sans', 700, 'cream', alpha=a)
    tent_side(c, bx, by, 80, 30, a, guys=False)
    text(c, 'pass', bx, by + 50, 30, 'sans', 700, 'cream', alpha=a)
    sp = prog(t, tb - 0.6, 1.2, smooth)
    if sp > 0:
        # sight line from the pass toward the launch: it runs into the bulge of the Earth
        ex_, ey_ = bx, by - 20
        hx, hy = cx + 40, cy - R + 4
        line(c, ex_, ey_, lerp(ex_, hx, sp), lerp(ey_, hy, sp), 'amber', a, 6, 1, dash=[16, 10])
        line(c, hx, hy, ax, ay - 50, 'red', a * 0.5 * clamp(sp * 2 - 1), 4, 1, dash=[10, 12])
        if sp > 0.9:
            cross(c, hx, hy - 10, 70, 'red', a, prog(t, tb + 0.4, 0.4))
            tag(c, 'blocked', hx, hy - 70, 32, 'red', 'ink', a * prog(t, tb + 0.5, 0.4))
    tag(c, 'CURVE OF THE EARTH', 1460, 1000, 40, 'cream', 'ink', a * prog(t, 0.5, 0.4), name='black', weight=400)
    text(c, 'NOT VISIBLE FROM THE PASS', 1460, 140, 48, 'black', 400, 'amber', alpha=a * prog(t, tb, 0.5), maxw=850)


def b56(c, t, dur, ctx):
    tk = cue(ctx, dur, 'a nuclear accident')
    tl = cue(ctx, dur, 'or thorium')
    tn = cue(ctx, dur, 'None is confirmed')
    with cam(c, t, dur, (1.0, 1.05)):
        text(c, 'OTHER SOURCES OF THE RADIATION?', W / 2, 170, 54, 'black', 400, 'cream', alpha=prog(t, 0.1, 0.5))
        p1 = prog(t, tk - 0.3, 0.6, back)
        if p1 > 0:
            c.save(); c.translate(560, 640); c.scale(p1 * 1.6, p1 * 1.6); factory(c, 0, 0, 1, 1, t=t); c.restore()
            tag(c, 'KYSHTYM, 1957', 560, 820, 50, 'cream', 'ink', clamp(p1), name='black', weight=400)
            text(c, 'nuclear accident in the region', 560, 890, 34, 'sans', 600, 'muted', alpha=clamp(p1))
        p2 = prog(t, tl - 0.3, 0.6, back)
        if p2 > 0:
            c.save(); c.translate(1360, 680); c.scale(p2 * 1.8, p2 * 1.8); lantern(c, 0, 0, 1, 1, t); c.restore()
            tag(c, 'THORIUM IN LANTERNS', 1360, 820, 50, 'cream', 'ink', clamp(p2), name='black', weight=400)
            text(c, 'used in camping lanterns', 1360, 890, 34, 'sans', 600, 'muted', alpha=clamp(p2))
        stamp(c, 'UNCONFIRMED', 560, 420, t, tn - 0.1, 54, 'red', -8)
        stamp(c, 'UNCONFIRMED', 1360, 420, t, tn + 0.25, 54, 'red', 6)


def b57(c, t, dur, ctx):
    ti = cue(ctx, dur, 'infrasound')
    tb = cue(ctx, dur, 'In his 2013 book')
    tv_ = cue(ctx, dur, 'wind swirling') - 0.4
    with cam(c, t, dur, (1.0, 1.05), ((0, 0), (-30, 0))):
        winter_night(c, t, 900, (1700, 140), 0.7)
        dome_mountain(c, 760, 900, 1100, 400)
        c.drawRect(skia.Rect(-200, 890, W + 200, H + 300), P((150, 178, 196)))
        wp = prog(t, tv_, 1.0)
        # wind arriving from the left
        for k in range(5):
            y = 360 + k * 90
            pe = P('cream', 0.45 * wp, stroke=4); pe.setPathEffect(skia.DashPathEffect.Make([80, 40], -(t * 300 + k * 30) % 120))
            c.drawLine(-100, y, 420 + k * 40, y + 10, pe)
        # alternating vortices behind the mountain (a vortex street)
        for k in range(5):
            ph = (t * 0.25 + k / 5) % 1
            x = lerp(1180, 1900, ph); y = 560 + (110 if k % 2 else -110) * (0.6 + 0.4 * ph)
            r = 50 + 40 * ph
            al = wp * (1 - ph) * 0.9
            pa = skia.Path(); sgn = 1 if k % 2 else -1
            pts = [(x + math.cos(sgn * (t * 3 + j * 0.35)) * r * (1 - j / 26), y + math.sin(sgn * (t * 3 + j * 0.35)) * r * (1 - j / 26)) for j in range(26)]
            c.drawPath(path(pts, close=False), P('cream', al, stroke=5))
        # slow low waves toward the tent
        wv = prog(t, ti - 0.3, 0.8)
        tx, ty = 980, 880 - 2
        for k in range(4):
            ph = (t * 0.22 + k / 4) % 1
            r = 60 + ph * 900
            pa = skia.Path(); pa.addArc(skia.Rect(1500 - r, 600 - r, 1500 + r, 600 + r), 140, 70)
            c.drawPath(pa, P('amber', wv * (1 - ph) * 0.7, stroke=10))
        tent_side(c, 560, 690, 120, 44, 1, guys=False)
    headline(c, 'INFRASOUND', 150, t, ti - 0.2, 110, 'amber')
    tag(c, 'sound too low to hear', W / 2, 250, 40, 'cream', 'ink', prog(t, ti + 0.8, 0.4))
    bp = prog(t, tb - 0.2, 0.5, back)
    if bp > 0:
        c.save(); c.translate(260, 760); c.scale(bp, bp); c.rotate(-6)
        rrect(c, -130, -180, 260, 360, 10, (40, 50, 60), 1, shadow=True)
        rrect(c, -130, -180, 30, 360, 6, (30, 36, 44), 1)
        text(c, 'DEAD', 15, -60, 54, 'black', 400, 'cream', shadow=False)
        text(c, 'MOUNTAIN', 15, 0, 30, 'black', 400, 'cream', shadow=False)
        text(c, '2013', 15, 120, 40, 'sans', 800, 'amber', shadow=False)
        c.restore()
        tag(c, 'Donnie Eichar', 260, 990, 36, 'cream', 'ink', clamp(bp))


def b58(c, t, dur, ctx):
    tw_ = cue(ctx, dur, 'But acoustic')
    with cam(c, t, dur, (1.0, 1.05)):
        text(c, 'IT\u2019S ELEGANT...', W / 2, 220, 72, 'black', 400, 'cream', alpha=win(t, 0.1, tw_ + 1.0))
        fr = 0.05 + 0.04 * math.sin(t * 5) + 0.02 * math.sin(t * 13)
        dial(c, W / 2, 700, 330, fr, prog(t, 0.3, 0.5), '', 0.75, t)
        text(c, 'EFFECT ON PEOPLE', W / 2, 820, 46, 'sans', 800, 'cream', alpha=prog(t, 0.3, 0.5), track=4)
        text(c, 'none', W / 2 - 330, 760, 34, 'sans', 700, 'muted', alpha=prog(t, 0.3, 0.5))
        text(c, 'terror', W / 2 + 330, 760, 34, 'sans', 700, 'red', alpha=prog(t, 0.3, 0.5))
    stamp(c, 'EVIDENCE WEAK', W / 2, 960, t, cue(ctx, dur, 'let alone') - 0.2, 70, 'red', -4)


def puzzle_piece(c, x, y, s, col, a=1.0, missing=False):
    pa = skia.Path()
    pa.moveTo(x - s / 2, y - s / 2); pa.lineTo(x - s * 0.12, y - s / 2)
    pa.arcTo(skia.Rect(x - s * 0.15, y - s * 0.7, x + s * 0.15, y - s * 0.4), 180, 180, False)
    pa.lineTo(x + s / 2, y - s / 2); pa.lineTo(x + s / 2, y - s * 0.12)
    pa.arcTo(skia.Rect(x + s * 0.4, y - s * 0.15, x + s * 0.7, y + s * 0.15), 270, 180, False)
    pa.lineTo(x + s / 2, y + s / 2); pa.lineTo(x - s / 2, y + s / 2); pa.close()
    if missing:
        pe = P('muted', a * 0.6, stroke=4); pe.setPathEffect(skia.DashPathEffect.Make([14, 10], 0)); c.drawPath(pa, pe)
    else:
        c.drawPath(pa, P(col, a)); c.drawPath(pa, P(shade(col, 0.7), a, stroke=3))


def b59(c, t, dur, ctx):
    t19 = cue(ctx, dur, 'And in 2019')
    with cam(c, t, dur, (1.0, 1.05)):
        s = 230; x0 = W / 2 - 2 * s; y0 = 330
        icons = {(0, 0): 'yeti', (3, 0): 'rocket', (0, 2): 'sound', (3, 2): 'rad'}
        for i in range(4):
            for j in range(3):
                x = x0 + i * s + s / 2; y = y0 + j * s
                if (i, j) in icons:
                    k = list(icons).index((i, j))
                    p = prog(t, 0.3 + k * 0.5, 0.5, back)
                    puzzle_piece(c, x, y, s * 0.98 * p, (60, 110, 120), clamp(p))
                    kind = icons[(i, j)]
                    if p > 0.5:
                        if kind == 'yeti':
                            yeti(c, x, y + 80, 160, 1, (200, 220, 230))
                        elif kind == 'rocket':
                            rocket(c, x, y, 0.9, -0.7, 1, t)
                        elif kind == 'sound':
                            speaker(c, x - 20, y, 0.9, 1, t)
                        else:
                            radiation(c, x, y, 60, 1)
                else:
                    puzzle_piece(c, x, y, s * 0.98, None, prog(t, 0.2, 0.5), missing=True)
        tag(c, 'the fear', x0 + 40, y0 - 150, 40, 'cream', 'ink', prog(t, cue(ctx, dur, 'the fear') - 0.2, 0.4), align='left')
        tag(c, 'or the injuries', x0 + 4 * s - 40, y0 - 150, 40, 'cream', 'ink', prog(t, cue(ctx, dur, 'or the injuries') - 0.2, 0.4), align='right')
        tag(c, 'none explains the whole night', W / 2, 1010, 46, 'amber', 'ink', prog(t, cue(ctx, dur, 'but none') - 0.2, 0.4) * (1 - prog(t, t19, 0.3)))
    stamp(c, '2019', W / 2, 560, t, t19 + 0.2, 150, 'amber', -6)


# =====================================================================================
# CHAPTER 5: Russia reopens the case
# =====================================================================================
def b60(c, t, dur, ctx):
    with cam(c, t, dur, (1.0, 1.05)):
        folder(c, W / 2 - 60, 640, 720, 440, 1, 0, '1959', (150, 120, 76), rot=-4)
        p = prog(t, 0.3, 0.6, ease_out)
        folder(c, W / 2 + 60, lerp(1300, 600, p), 720, 440, 1, prog(t, 1.4, 1.0), 'DYATLOV CASE', (110, 150, 170), sub='reopened', rot=3)
    stamp(c, 'FEB 2019', W / 2 + 330, 300, t, 1.0, 70, 'amber', -8)
    kick(c, 'Russia\u2019s prosecutors', 1020, t, fade_io(t, dur), 'cream', 34)


def b61(c, t, dur, ctx):
    tc = cue(ctx, dur, 'They said crime')
    to_ = cue(ctx, dur, 'Only three')
    with cam(c, t, dur, (1.0, 1.04)):
        cp = prog(t, 0.2, 0.5, back)
        off = prog(t, tc + 1.2, 0.9, ease_in)
        x = 960 + off * 1400
        if cp > 0:
            c.save(); c.translate(x, 560); c.rotate(off * 25); c.scale(cp, cp)
            rrect(c, -230, -160, 460, 320, 22, (60, 40, 40), 1, shadow=True)
            text(c, 'CRIME', 0, 26, 84, 'black', 400, 'cream', shadow=False)
            c.restore()
            cross(c, x, 560, 300, 'red', 1 - off, prog(t, tc + 0.3, 0.5))
        labs = ['AVALANCHE', 'SNOW SLAB', 'HURRICANE']
        for k, lab in enumerate(labs):
            p = prog(t, to_ + 0.4 + k * 0.6, 0.5, back)
            if p <= 0:
                continue
            xx = 420 + k * 540
            c.save(); c.translate(xx, 600); c.scale(p, p)
            rrect(c, -230, -220, 460, 440, 24, (14, 40, 52), 1, shadow=True)
            rrect(c, -230, -220, 460, 440, 24, None, 1, stroke=('amber', 4))
            if k == 0:
                mountain(c, 0, 60, 300, 220, (110, 150, 170))
                for j in range(5):
                    circle(c, -60 + j * 30, 30 + j * 8, 22, SNOW, 0.9)
            elif k == 1:
                poly(c, [(-170, 80), (170, -60), (170, 80)], (110, 150, 170), 1)
                poly(c, [(-20, 10), (110, -44), (130, -20), (0, 34)], SNOW, 1)
                c.drawLine(110, -44, 130, -20, P('red', 1, stroke=4))
            else:
                for j in range(4):
                    pa = skia.Path(); pa.addArc(skia.Rect(-120 + j * 20, -80 + j * 20, 120 - j * 20, 120 - j * 20), j * 60, 250)
                    c.drawPath(pa, P('cream', 0.8, stroke=8))
            text(c, lab, 0, 170, 46, 'black', 400, 'cream', shadow=False)
            c.restore()
    text(c, 'ONLY 3 EXPLANATIONS LEFT', W / 2, 180, 62, 'black', 400, 'amber', alpha=prog(t, to_, 0.5) * fade_io(t, dur))


def b62(c, t, dur, ctx):
    tk = cue(ctx, dur, 'Andrei')
    ta = cue(ctx, dur, 'an avalanche')
    with cam(c, t, dur, (1.0, 1.05)):
        glow(c, 700, 600, 600, 'amber', 0.12)
        p = prog(t, 0.3, 0.6, back)
        c.save(); c.translate(700, 940); c.scale(p * 1.5, p * 1.5)
        silhouette(c, 0, -230, 300, (130, 160, 172), 1)
        podium(c, 0, 0, 1, 1)
        c.restore()
        name_card(c, 1380, 330, 'ANDREI KURYAKOV', prog(t, tk, 0.5), 'prosecutor\u2019s office, Urals', size=44, outline='amber')
        bp = prog(t, ta - 0.2, 0.5, back)
        if bp > 0:
            c.save(); c.translate(1380, 640); c.scale(bp, bp)
            bubble(c, 0, 0, 620, 200, 1, 'AVALANCHE', 90, 'cream', INKC, (-1, 1))
            c.restore()
    date_box(c, '11 JUL 2020', 1500, 170, fade_io(t, dur) * prog(t, 0.1, 0.4), 60)


def nine_dots(c, pts, a=1.0, r=11, col='cream'):
    for (x, y) in pts:
        circle(c, x, y, r + 3, INKC, a * 0.6); circle(c, x, y, r, col, a)


def group_pts(cx, cy, n=9, spread=28, seed=2, t=0):
    q = rnd(seed, (n, 2))
    return [(cx + (q[i][0] - 0.5) * spread * 2.4 + 3 * math.sin(t * 2 + i), cy + (q[i][1] - 0.5) * spread * 1.6 + 3 * math.cos(t * 2 + i)) for i in range(n)]


def b63(c, t, dur, ctx):
    ts = cue(ctx, dur, 'Snow slid')
    tf = cue(ctx, dur, 'The hikers fled')
    tl = cue(ctx, dur, 'and then lost sight')
    with look(c, kf(t, [(0, 2.1), (dur, 2.3)]), 470, 330):
        topdown(c, t, 1, 0, None, 0, 0, 1, rocks=True)
        # snow sliding onto the tent
        sp = prog(t, ts, 1.2, ease_out)
        if sp > 0:
            for k in range(8):
                poly(c, jagged_blob(TENT_P[0] - 40 + k * 14 - 160 * (1 - sp), TENT_P[1] - 60 + k * 6 - 120 * (1 - sp), 40, 24, 14, 0.2, k), SNOW, sp)
            tag(c, 'snow slid onto the tent', TENT_P[0] - 95, TENT_P[1] + 8, 22, 'cream', 'ink', sp, align='right')
        mp = prog(t, tf, 1.6, ease_io)
        gx = lerp(TENT_P[0] + 30, ROCK_P[0] - 10, mp); gy = lerp(TENT_P[1] + 30, ROCK_P[1] - 30, mp)
        if t > tf - 0.3:
            nine_dots(c, group_pts(gx, gy, 9, 24, 2, t), prog(t, tf - 0.3, 0.3), 8)
        if mp > 0.3:
            line(c, TENT_P[0] + 20, TENT_P[1] + 50, ROCK_P[0] - 30, ROCK_P[1] + 10, 'amber', 1, 4, 1, dash=[10, 8])
            tag(c, '50 m', (TENT_P[0] + ROCK_P[0]) / 2 - 50, (TENT_P[1] + ROCK_P[1]) / 2 + 50, 26, 'amber', 'ink', prog(t, tf + 0.6, 0.4), name='black', weight=400)
            tag(c, 'stone ridge', ROCK_P[0] + 40, ROCK_P[1] + 60, 22, 'cream', 'ink', prog(t, tf + 0.8, 0.4))
        # fog rolls in
        fp = prog(t, tl - 0.3, 2.0, smooth)
        if fp > 0:
            r = rnd(91, (30, 3))
            for i in range(30):
                x = lerp(0, 1000, r[i][0]) + math.sin(t * 0.4 + i) * 40; y = lerp(80, 520, r[i][1])
                glow(c, x, y, 120 + 80 * r[i][2], (210, 226, 236), 0.75 * fp)
            c.drawRect(skia.Rect(-400, -400, W + 400, H + 400), P((200, 216, 226), 0.55 * fp))
    tag(c, 'visibility: a few metres', W / 2, 1000, 46, 'cream', 'ink', prog(t, tl + 0.8, 0.5), name='black', weight=400)
    kick(c, 'The prosecutors\u2019 version', 110, t, fade_io(t, dur), 'amber', 34)


def b64(c, t, dur, ctx):
    tsp = cue(ctx, dur, 'Then the group split')
    with cam(c, t, dur, (1.0, 1.05)):
        cedar_scene(c, t, 1, 0.6, 0, 1, 1, 760, 900, 700)
        tp = prog(t, 0.3, max(1.0, tsp - 0.5), clamp)
        clock(c, 1500, 330, 120, 1 + 1.5 * tp, 1)
        tag(c, f'{1.5 * tp:.1f} hours', 1500, 530, 50, 'amber', 'ink', 1, name='black', weight=400)
        sp = prog(t, tsp - 0.2, 1.0, ease_io)
        g1 = group_pts(1000 - 260 * sp, 960, 5, 70, 3, t)
        g2 = group_pts(1060 + 340 * sp, 960 + 20 * sp, 4, 70, 4, t)
        for k, (x, y) in enumerate(g1 + g2):
            person(c, x + (k % 3) * 8, y + 40, 120, 'cream', 0.95)
    kick(c, 'A fire by the cedar', 120, t, fade_io(t, dur), 'cream', 36)


def b65(c, t, dur, ctx):
    to_ = cue(ctx, dur, 'The others')
    with cam(c, t, dur, (1.25, 1.3), ((-260, -200), (-280, -210))):
        topdown(c, t, 1, 0, None, 1, 0.4, 1, route=1)
        up = prog(t, 0.2, max(1.5, to_ - 0.4), ease_io)
        for k, f in enumerate((F_DYA, F_SLO, F_KOL)):
            ff = lerp(0.97, f, up)
            x, y = route_pt(ff)
            fade = prog(t, to_ - 0.6 + k * 0.2, 0.8)
            circle(c, x, y, 11, 'cream', 1 - fade * 0.75)
            circle(c, x, y, 18, 'cream', 0.5 * (1 - fade), stroke=3)
        nine_dots(c, group_pts(RAVINE_P[0], RAVINE_P[1] - 10, 4, 24, 5, t), 1, 9)
        slp = prog(t, to_ + 0.5, 1.4, ease_out)
        if slp > 0:
            for k in range(6):
                poly(c, jagged_blob(RAVINE_P[0] - 90 + k * 30, RAVINE_P[1] - 60 - 60 * (1 - slp) + (k % 2) * 30, 34, 22, 14, 0.2, k + 3), SNOW, slp)
            tag(c, 'a second slide of snow', RAVINE_P[0] - 60, RAVINE_P[1] + 110, 34, 'cream', 'ink', slp)
        tag(c, 'tried to go back up', route_pt(F_SLO)[0] - 120, route_pt(F_SLO)[1] - 70, 34, 'cream', 'ink', prog(t, 0.6, 0.4), align='right')


def b66(c, t, dur, ctx):
    a = fade_io(t, dur, 0.25, 0.3)
    with cam(c, t, dur, (1.0, 1.03)):
        quote_card(c, t, dur, 'It was a heroic struggle. There was no panic. But, in those circumstances, they had no chance of escape.',
                   'Andrei Kuryakov, 2020', y=380, size=56, maxw=1300)
        nine_row(c, t, a, 860)


def b67(c, t, dur, ctx):
    tb = cue(ctx, dur, 'But hardly')
    with cam(c, t, dur, (1.0, 1.05)):
        op = 1 - prog(t, 0.2, 0.6, ease_in)
        folder(c, W / 2, 600, 720, 440, 1, op, 'CASE CLOSED', (110, 150, 170), sub='2020')
        r = rnd(55, (8, 3))
        for k in range(8):
            p = prog(t, tb - 0.2 + k * 0.15, 0.35, back)
            if p <= 0:
                continue
            ang = k / 8 * 6.28 + 0.3
            x = W / 2 + math.cos(ang) * 620; y = 580 + math.sin(ang) * 360
            c.save(); c.translate(x, y); c.scale(p, p)
            bubble(c, 0, 0, 160, 120, 1, '?', 80, 'cream', INKC, (1 if math.cos(ang) < 0 else -1, 1))
            c.restore()
    kick(c, 'Formally closed', 120, t, fade_io(t, dur), 'cream', 36)


def b68(c, t, dur, ctx):
    tm = cue(ctx, dur, "The hikers' memorial")
    with cam(c, t, dur, (1.0, 1.04)):
        clipboard(c, 720, 580, 760, 700, 1, 'THE 2020 REPORT')
        items = ['Evidence of the avalanche', 'Key scientific detail']
        for k, it in enumerate(items):
            p = prog(t, 0.4 + k * 0.8, 0.4)
            y = 520 + k * 150
            rrect(c, 400, y - 40, 60, 60, 8, None, p, stroke=(INKP, 5))
            text(c, it, 490, y + 4, 42, 'hand', 700, INKP, align='left', alpha=p, shadow=False)
            text(c, 'missing', 490, y + 52, 32, 'hand', 700, 'red', align='left', alpha=p * prog(t, 1.2 + k * 0.8, 0.4), shadow=False)
        mp = prog(t, tm - 0.2, 0.5, back)
        if mp > 0:
            c.save(); c.translate(1450, 720); c.scale(mp, mp)
            memorial(c, 0, 0, 1.3, 1)
            silhouette(c, 170, 0, 280, (130, 160, 172), 1)
            c.drawLine(170 + 30, -200, 170 + 80, -330 + 10 * math.sin(t * 4), P((130, 160, 172), 1, stroke=24))
            c.restore()
            tag(c, 'memorial foundation: push for a new inquiry', 1450, 960, 36, 'cream', 'ink', clamp(mp))
    kick(c, 'Critics said', 120, t, fade_io(t, dur), 'amber', 36)


OBJ = ['GENTLE SLOPE', 'NO SNOWFALL', 'STRANGE INJURIES', 'HOURS OF DELAY']


def objection_cards(c, t, t0s, a=1.0, y=560, hl=-1, done=(), scale=1.0, x0=None, gap=440):
    for k, s in enumerate(OBJ):
        p = prog(t, t0s[k], 0.45, ease_out) if t0s[k] is not None else 1
        if p <= 0:
            continue
        x = (x0 if x0 is not None else W / 2 - 1.5 * gap) + k * gap
        yy = lerp(y - 400, y, p) if t0s[k] is not None else y
        c.save(); c.translate(x, yy); c.scale(scale, scale); c.rotate((k - 1.5) * 2 * (1 - p))
        col = (40, 30, 30) if k not in done else (20, 50, 40)
        rrect(c, -190, -200, 380, 400, 22, col, a, shadow=True)
        rrect(c, -190, -200, 380, 400, 22, None, a, stroke=('amber' if k == hl else (150, 110, 100), 6 if k == hl else 3))
        text(c, str(k + 1), 0, -40, 160, 'black', 400, 'amber' if k == hl else (200, 150, 130), alpha=a, shadow=False)
        text(c, s, 0, 120, 42, 'black', 400, 'cream', alpha=a, shadow=False, maxw=340)
        c.restore()
        if k in done:
            check(c, x + 130 * scale, yy - 160 * scale, 70 * scale, 'green', a, 1)


def b69(c, t, dur, ctx):
    phr = ['The slope', 'No snow fell', "The injuries weren't", 'And the hikers seem']
    t0s = [cue(ctx, dur, p) - 0.3 for p in phr]
    with cam(c, t, dur, (1.0, 1.04)):
        objection_cards(c, t, t0s, 1, 600)
    text(c, 'FOUR OLD OBJECTIONS', W / 2, 190, 66, 'black', 400, 'amber', alpha=fade_io(t, dur) * prog(t, 0.1, 0.5))


def b70(c, t, dur, ctx):
    phr = ['a soil engineer', 'an avalanche scientist', 'and an animated']
    z = 1 + 0.08 * prog(t, dur - 2.2, 2.0, ease_in) + 0.01 * math.sin(t * 30) * prog(t, dur - 1.5, 1.0)
    with cam(c, t, dur, (z, z)):
        for k, ph in enumerate(phr):
            p = prog(t, cue(ctx, dur, ph) - 0.2, 0.5, back)
            if p <= 0:
                continue
            x = 420 + k * 540; y = 560
            glow(c, x, y, 260, 'amber', 0.2 * clamp(p))
            c.save(); c.translate(x, y); c.scale(p, p)
            if k == 0:
                hardhat(c, 0, 40, 1.3, 1)
            elif k == 1:
                warn_sign(c, 0, 0, 1.1, 1, t)
            else:
                snowflake(c, 0, 0, 140, 1, t * 0.6, 'white', 12)
                for j in range(6):
                    ang = t * 2 + j
                    circle(c, math.cos(ang) * 170, math.sin(ang) * 170, 6, 'amber', 0.5 + 0.5 * math.sin(t * 6 + j))
            c.restore()
            text(c, ['SOIL ENGINEER', 'AVALANCHE SCIENTIST', 'A MOVIE ABOUT A SNOW QUEEN'][k], x, 840, 40, 'black', 400, 'cream', alpha=clamp(p), maxw=500)
    text(c, 'TO ANSWER THEM, YOU\u2019D NEED...', W / 2, 200, 60, 'black', 400, 'amber', alpha=fade_io(t, dur) * prog(t, 0.1, 0.5))


def nine_row(c, t, a=1.0, y=860, candles=False, t0=0.6, gap=0.12, size=26):
    rows = [NINE[:5], NINE[5:]]
    k = 0
    for r_, names in enumerate(rows):
        n = len(names)
        for j, nm in enumerate(names):
            p = prog(t, t0 + k * gap, 0.4)
            x = W / 2 + (j - (n - 1) / 2) * 370
            name_card(c, x, y + r_ * 100, nm.split(' ')[-1].upper(), a * p, size=size, w=310, candle_=candles, t=t + k)
            k += 1


# =====================================================================================
# CHAPTER 6: Frozen's snow and a hidden slab
# =====================================================================================
def b71(c, t, dur, ctx):
    a = fade_io(t, dur)
    tg = cue(ctx, dur, 'and Johan Gaume')
    to = wmap(c, *geo(8.1, 46.85), lerp(34, 38, smooth(t / dur)), a, hl={'ch': (58, 104, 108)})
    zx, zy = gto(to, *ZURICH); lx, ly = gto(to, *LAUSANNE)
    pin(c, zx, zy, t, 'Zurich', a, cue(ctx, dur, 'ETH Zurich') - 0.3, side='up', size=40)
    pin(c, lx, ly, t, 'Lausanne', a, cue(ctx, dur, 'EPFL') - 0.3, side='up', size=40)
    text(c, 'SWITZERLAND', W / 2, 1000, 44, 'sans', 800, 'cream', alpha=a * 0.6, track=8)
    # researchers
    p1 = prog(t, cue(ctx, dur, 'Alexander Puzrin') - 0.3, 0.6, ease_out)
    if p1 > 0:
        researcher(c, lerp(-200, 260, p1), 1080, 520, a, (150, 186, 196), True)
        name_card(c, lerp(-200, 330, p1) + 120, 300, 'ALEXANDER PUZRIN', a * clamp(p1), 'geotechnical engineer \u00b7 ETH Zurich', size=40, outline='amber')
    p2 = prog(t, tg - 0.2, 0.6, ease_out)
    if p2 > 0:
        researcher(c, lerp(2100, 1660, p2), 1080, 520, a, (150, 186, 196), False)
        name_card(c, lerp(2100, 1560, p2) - 120, 300, 'JOHAN GAUME', a * clamp(p2), 'avalanche simulation lab \u00b7 EPFL', size=40, outline='amber')


def b72(c, t, dur, ctx):
    to_ = cue(ctx, dur, 'they took on')
    with cam(c, t, dur, (1.0, 1.04)):
        jp = prog(t, 0.2, 0.6, ease_out)
        journal(c, lerp(W / 2, 330, prog(t, to_ - 0.4, 0.8, ease_io)), 560, 400, 540, jp, rot=-3)
        cp = prog(t, to_ - 0.2, 0.6)
        if cp > 0:
            objection_cards(c, t, [to_ - 0.2 + k * 0.2 for k in range(4)], cp, 560, hl=0 if t > to_ + 1.2 else -1, scale=0.62, x0=760, gap=290)
            if t > to_ + 1.2:
                mx = 760; my = 330 + 10 * math.sin(t * 5)
                poly(c, [(mx - 26, my - 40), (mx + 26, my - 40), (mx, my)], 'amber', prog(t, to_ + 1.2, 0.3))
    date_box(c, 'JAN 2021', 330, 190, fade_io(t, dur) * prog(t, 0.4, 0.4), 50)
    tag(c, 'one by one', 1200, 960, 46, 'amber', 'ink', prog(t, cue(ctx, dur, 'one by one') - 0.2, 0.4), name='black', weight=400)


def profile_y(x, wav=0.0):
    base = 940 - (x - 60) * math.tan(math.radians(23))
    return base - wav * (60 * math.sin((x - 360) * 0.0062) + 18 * math.sin(x * 0.019))


def profile_angle(x, wav):
    d = (profile_y(x - 4, wav) - profile_y(x + 4, wav)) / 8
    return math.degrees(math.atan(d))


def profile(c, t, a=1.0, wav=0.0, x0=-200, x1=2200, snow=True):
    pts = [(x, profile_y(x, wav)) for x in range(x0, x1 + 1, 20)]
    poly(c, pts + [(x1, H + 600), (x0, H + 600)], ROCK, a)
    if snow:
        sp = [(x, y - 40) for x, y in pts]
        poly(c, sp + pts[::-1], SNOW, a)
        c.drawPath(path(sp, close=False), P('white', a, stroke=3))
    return pts


def b73(c, t, dur, ctx):
    t30 = cue(ctx, dur, 'below the roughly')
    with cam(c, t, dur, (1.0, 1.04)):
        sky(c, (8, 22, 36), (40, 76, 94), 1000, 1, -300)
        profile(c, t, 1, 0)
        vx, vy = 260, profile_y(260) - 40
        pp = prog(t, 0.5, 0.8)
        protractor(c, vx, vy, 300, 23 * pp, 1, None, 'amber', ref=30 if t > t30 else None, base_dir=1)
        tag(c, f'{23 * pp:.0f}\u00b0 average', vx + 420, vy - 40, 62, 'amber', 'ink', pp, name='black', weight=400, align='left')
        if t > t30:
            q = prog(t, t30, 0.5)
            ex = vx + math.cos(math.radians(30)) * 480; ey = vy - math.sin(math.radians(30)) * 480
            tag(c, '30\u00b0: typical slab threshold', ex - 20, ey - 30, 40, 'red', 'ink', q, align='left')
    text(c, 'OBJECTION 1: THE SLOPE', W / 2, 160, 60, 'black', 400, 'cream', alpha=fade_io(t, dur) * prog(t, 0.1, 0.4))
    tag(c, 'on average: gentle', W / 2, 250, 40, 'cream', 'ink', prog(t, cue(ctx, dur, 'On average') - 0.2, 0.4))


def b74(c, t, dur, ctx):
    t28 = cue(ctx, dur, 'twenty-eight degrees')
    td = cue(ctx, dur, 'and a later drone')
    wav = prog(t, 0.2, max(1.0, t28 - 0.6), ease_io)
    with cam(c, t, dur, (1.0, 1.04)):
        sky(c, (8, 22, 36), (40, 76, 94), 1000, 1, -300)
        profile(c, t, 1, wav)
        tx = 900
        ty = profile_y(tx, wav) - 40
        tent_side(c, tx, ty + 4, 120, 46, 1, guys=False)
        ang = profile_angle(tx + 40, wav)
        show = 28 if t < td else lerp(28, 31, prog(t, td, 0.8))
        pp = prog(t, t28 - 0.5, 0.6)
        if pp > 0:
            vx, vy = tx + 70, ty
            c.drawLine(vx, vy, vx + 300, vy - math.tan(math.radians(ang)) * 300, P('amber', pp, stroke=5))
            protractor(c, vx, vy, 220, ang * pp, 1, None, 'amber', base_dir=1)
            tag(c, ('over 30\u00b0' if t > td + 0.6 else f'{show:.0f}\u00b0') + ' at the campsite', tx - 60, vy + 150, 56, 'amber', 'ink', pp,
                name='black', weight=400)
        dp = prog(t, td - 0.2, 0.8, ease_out)
        if dp > 0:
            dx = lerp(2100, 1240, dp); dy = 300 + 12 * math.sin(t * 2)
            drone(c, dx, dy, 1.6, 1, t)
            pe = P('cream', 0.5 * dp, stroke=3); pe.setPathEffect(skia.DashPathEffect.Make([10, 8], 0))
            c.drawLine(dx, dy + 30, tx + 40, ty - 20, pe)
            tag(c, 'later drone survey', dx, dy - 70, 36, 'cream', 'ink', dp)
    text(c, 'BUT THE GROUND UNDULATES', W / 2, 160, 60, 'black', 400, 'cream', alpha=fade_io(t, dur) * prog(t, 0.1, 0.4))


def b75(c, t, dur, ctx):
    ts = cue(ctx, dur, 'A slippery base')
    with look(c, kf(t, [(0, 1.9), (dur, 2.05)]), 1350, 430):
        sky(c, (8, 22, 36), (40, 76, 94), 900, 1, -300)
        xsec(c, t, 1, 0, 0, weak_hl=prog(t, 0.4, 0.8))
        gp = prog(t, ts - 0.4, 1.0, ease_io)
        if gp > 0:
            for k in range(3):
                x0 = 1500 + k * 120
                y0 = lerp(wk_y(x0), sf_y(x0), 0.5)
                arrow(c, x0, y0, x0 - COS24 * 120 * gp, y0 + SIN24 * 120 * gp, 'amber', gp, 7, 1, 22)
    tag(c, 'weak, sugary layer: poorly bonded', W / 2, 840, 46, 'amber', 'ink', prog(t, 0.8, 0.5), name='black', weight=400)
    tag(c, 'the slab above can glide on it', W / 2, 940, 40, 'cream', 'ink', prog(t, ts - 0.3, 0.4))
    kick(c, 'Underneath', 120, t, fade_io(t, dur), 'cream', 36)


def b76(c, t, dur, ctx):
    tk = cue(ctx, dur, 'But katabatic')
    tc = cue(ctx, dur, 'can carry snow')
    with look(c, kf(t, [(0, 1.3), (dur, 1.42)]), 1180, 500):
        sky(c, (8, 22, 36), (40, 76, 94), 900, 1, -300)
        dr = prog(t, tc, max(1.0, dur - tc - 0.5), smooth)
        xsec(c, t, 1, 1, 1, wind=prog(t, tk - 0.3, 0.6), particles=prog(t, tk, 0.8), drift=dr * 0.8)
    text(c, 'OBJECTION 2: NO SNOWFALL', W / 2, 130, 56, 'black', 400, 'cream', alpha=fade_io(t, dur) * prog(t, 0.1, 0.4))
    tag(c, 'TRUE.', W / 2, 220, 50, 'amber', 'ink', prog(t, cue(ctx, dur, 'True.') - 0.2, 0.3) * win(t, 0, tk + 0.6), name='black', weight=400)
    tag(c, 'katabatic wind: cold air pouring downhill', W / 2, 220, 42, 'cream', 'ink', prog(t, tk + 0.4, 0.4))
    tag(c, 'drops snow in sheltered spots', 1340, 980, 42, 'amber', 'ink', prog(t, tc + 0.8, 0.4))


def b77(c, t, dur, ctx):
    tr = cue(ctx, dur, 'By digging')
    tw_ = cue(ctx, dur, 'The new drift')
    with look(c, kf(t, [(0, 1.2), (dur, 1.28)]), 1260, 470):
        sky(c, (8, 22, 36), (40, 76, 94), 900, 1, -300)
        ng = 0.6 + 0.4 * math.sin(t * 4)
        dr = 0.55 + 0.45 * prog(t, tw_, max(1.0, dur - tw_ - 0.4), smooth)
        xsec(c, t, 1, 1, 1, notch_glow=ng * prog(t, 0, 0.4), drift=dr, load_glow=0.4 * prog(t, tw_, 0.6), wind=0.4, particles=0.5)
        sp = prog(t, tr + 0.5, 0.8)
        if sp > 0:
            # support removed: downhill support arrows vanish
            for k in range(3):
                x = NX0 + 80 + k * 70
                y = lerp(FLOOR, sf_y(x), 0.5)
                c.drawLine(x, y - 26, x + 60, y - 50, P('red', sp * (1 - prog(t, tr + 1.5, 0.6)), stroke=8))
            tag(c, 'support removed', NX1 + 10, FLOOR + 90, 26, 'red', 'ink', sp, name='black', weight=400)
        n = int(1 + 4 * prog(t, tw_, max(1.0, dur - tw_ - 0.6)))
        if t > tw_:
            for k in range(n):
                x = 1260 + k * 70
                weight_icon(c, x, top_y(x, 1, dr) - 10 - (k % 2) * 4, 0.8, prog(t, tw_ + k * 0.5, 0.3, back), 't')
    tag(c, 'REMEMBER THAT CUT?', W / 2, 150, 66, 'amber', 'ink', fade_io(t, dur) * prog(t, 0.1, 0.3), name='black', weight=400)
    tag(c, 'the new drift kept adding weight', W / 2, 990, 42, 'cream', 'ink', prog(t, tw_, 0.4))


def load_meter(c, x, y, w, h, frac, a=1.0, label='LOAD'):
    rrect(c, x, y, w, h, 12, INKC, a * 0.85)
    rrect(c, x + 6, y + 6 + (h - 12) * (1 - frac), w - 12, (h - 12) * frac, 8, lerp_col('amber', 'red', frac), a)
    rrect(c, x, y, w, h, 12, None, a, stroke=('cream', 3))
    text(c, label, x + w / 2, y + h + 44, 32, 'sans', 800, 'cream', alpha=a, track=3)


def b78(c, t, dur, ctx):
    tn = cue(ctx, dur, 'roughly nine')
    tcr = cue(ctx, dur, 'before a crack')
    hp = prog(t, 0.5, max(1.5, tcr - 0.5), ease_io)
    with look(c, 1.35, 1180, 520):
        sky(c, lerp_col((40, 70, 96), (4, 12, 24), hp), lerp_col((150, 120, 100), (24, 52, 70), hp), 900, 1, -300)
        stars(c, t, hp * 0.8, 60, 400, x0=0, x1=2200)
        xsec(c, t, 1, 1, 1, drift=0.55 + 0.45 * hp, crack=prog(t, tcr, 1.2), load_glow=0.3 * hp, wind=0.3, particles=0.4 * (1 - hp * 0.5),
             tent_glow=hp)
    clock(c, 260, 260, 130, 16.5 + 9 * hp, 1)
    tag(c, 'late afternoon' if hp < 0.5 else 'night', 260, 460, 40, 'cream', 'ink', 1)
    load_meter(c, 1700, 200, 90, 380, 0.15 + 0.85 * hp, 1, 'LOAD')
    tag(c, '\u2248 9.5 \u2013 13.5 HOURS', W / 2, 180, 66, 'amber', 'ink', prog(t, tn - 0.2, 0.4), name='black', weight=400)
    text(c, 'OBJECTION 3: THE DELAY', W / 2, 90, 40, 'sans', 800, 'cream', alpha=fade_io(t, dur) * 0.9, track=4)
    if t > tcr:
        tag(c, 'CRACK', CRX * 1.35 - 1180 * 1.35 + W / 2 + 60, 360, 50, 'red', 'ink', prog(t, tcr + 0.3, 0.3), name='black', weight=400)


def b79(c, t, dur, ctx):
    with look(c, kf(t, [(0, 1.35), (dur, 1.5)]), 1160, 500):
        sky(c, (4, 12, 24), (24, 52, 70), 900, 1, -300)
        stars(c, t, 0.9, 80, 450, x0=0, x1=2200)
        moon(c, 1650, 150, 34, 0.9)
        xsec(c, t, 1, 1, 1, drift=1.0, crack=1.0, slide=0.18 * prog(t, 0.6, dur - 0.8), tent_glow=0.8)
    headline(c, 'MIDNIGHT TIMING', 170, t, cue(ctx, dur, 'Exactly') - 0.2, 100, 'amber')
    tag(c, 'in the middle of the night', W / 2, 980, 44, 'cream', 'ink', prog(t, 0.2, 0.4))


def b80(c, t, dur, ctx):
    with look(c, 1.3, 1100, 560):
        sky(c, (8, 22, 36), (40, 76, 94), 900, 1, -300)
        fl = clamp(1 - abs(t - dur * 0.6) / 0.4)
        xsec(c, t, 1, 1, 1, notch_glow=fl, drift=0.8)
    c.drawRect(skia.Rect(0, 0, W, H), P((4, 12, 20), 0.35))
    quote_card(c, t, dur, 'If they hadn\u2019t made a cut in the slope, nothing would have happened.', 'Alexander Puzrin', y=330, size=62, maxw=1300)


def sparkle_snow(c, t, a=1.0, n=160, seed=21):
    r = rnd(seed, (n, 4))
    for i in range(n):
        x, y, s, ph = r[i]
        xx = (x * (W + 200) + math.sin(t * 0.6 + i) * 60) % (W + 200) - 100
        yy = (y * (H + 200) + t * (40 + 70 * s)) % (H + 200) - 100
        tw_ = 0.5 + 0.5 * math.sin(t * 4 + ph * 10)
        if s > 0.75:
            snowflake(c, xx, yy, 10 + 18 * s, a * (0.4 + 0.6 * tw_), t * 0.5 + i, (220, 240, 255), 2.5)
        else:
            circle(c, xx, yy, 1.5 + 4 * s, (230, 244, 255), a * (0.3 + 0.6 * tw_))
        if tw_ > 0.92 and s > 0.5:
            glow(c, xx, yy, 26, (220, 240, 255), 0.6 * a)


def b81(c, t, dur, ctx):
    tf = cue(ctx, dur, 'This is where Frozen')
    tg = cue(ctx, dur, 'Gaume had been')
    with cam(c, t, dur, (1.0, 1.06)):
        a1 = win(t, -1, tf + 0.1)
        if a1 > 0:
            objection_cards(c, t, [None] * 4, a1, 600, hl=2)
            text(c, 'OBJECTION 4: THE INJURIES', W / 2, 200, 60, 'black', 400, 'cream', alpha=a1)
        a2 = prog(t, tf - 0.1, 0.6)
        if a2 > 0:
            glow(c, W / 2, 540, 800, (120, 180, 230), 0.25 * a2)
            sparkle_snow(c, t, a2)
            snowflake(c, W / 2, 470, 150, a2, t * 0.3, 'white', 12)
            glow(c, W / 2, 470, 260, (200, 230, 255), 0.35 * a2)
            text(c, 'ANIMATION', W / 2, 760, 96, 'black', 400, 'cream', alpha=a2)
            stamp(c, '2013', W / 2 + 330, 300, t, tg - 0.2, 70, 'amber', -8)
            tag(c, 'how snow moved in a 2013 animated film', W / 2, 880, 42, 'cream', 'ink', prog(t, tg + 0.4, 0.5))


def b82(c, t, dur, ctx):
    tm = cue(ctx, dur, 'met a snow')
    ta = cue(ctx, dur, 'and adapted')
    with cam(c, t, dur, (1.0, 1.05)):
        sp = prog(t, 0.2, 0.6, back)
        c.save(); c.translate(460, 760); c.scale(sp * 1.3, sp * 1.3); studio(c, 0, 0, 1, 1); c.restore()
        tag(c, 'HOLLYWOOD', 460, 860, 44, 'amber', 'ink', clamp(sp), name='black', weight=400)
        if t > tm - 0.2:
            q = prog(t, tm - 0.2, 0.5, back)
            c.save(); c.translate(860, 560); c.scale(q, q)
            silhouette(c, 0, 200, 260, (150, 186, 196), 1)
            c.restore()
            tag(c, 'a snow-effects specialist', 860, 380, 34, 'cream', 'ink', clamp(q))
        lp = prog(t, ta - 0.4, 0.6, back)
        if lp > 0:
            c.save(); c.translate(1420, 900); c.scale(lp * 1.1, lp * 1.1)
            laptop(c, 0, 0, 1, 1, t, prog(t, ta, 1.0))
            c.restore()
            mp = prog(t, ta + 1.0, 1.6, ease_io)
            if mp > 0:
                c.save(); c.translate(1420, 430 - 30 * mp)
                c.scale(0.62, 0.62)
                poly(c, [(-420, 260), (420, -40), (420, 260)], (120, 150, 170), mp)
                particles_block(c, 60, 0, t, 0.0, 26, 10, 12, mp)
                c.restore()
                tag(c, 'snow code \u2192 avalanche model', 1420, 250, 40, 'amber', 'ink', mp)


def b83(c, t, dur, ctx):
    tp = cue(ctx, dur, 'treats snow')
    ph = prog(t, tp + 0.6, max(1.5, dur - tp - 1.2), clamp)
    with cam(c, t, dur, (1.0, 1.05)):
        poly(c, [(-200, 900), (W + 200, 560), (W + 200, H + 200), (-200, H + 200)], (60, 84, 100), 1)
        c.save(); c.translate(W / 2 + 120, 520); c.rotate(-10)
        particles_block(c, 0, 0, t, ph, 52, 20, 14, 1)
        c.restore()
    text(c, 'THE MATERIAL POINT METHOD', W / 2, 160, 64, 'black', 400, 'amber', alpha=fade_io(t, dur) * prog(t, 0.1, 0.4))
    labs = [('pack', 0.0), ('crack', 0.34), ('flow', 0.67)]
    for k, (s, th) in enumerate(labs):
        al = prog(t, 0.6 + k * 0.4, 0.4)
        on = ph >= th
        tag(c, s.upper(), 660 + k * 300, 1000, 50, 'amber' if on else 'muted', 'ink', al, name='black', weight=400)
    tag(c, 'snow as millions of tiny particles', W / 2, 250, 40, 'cream', 'ink', prog(t, tp, 0.4))


def b84(c, t, dur, ctx):
    tg = cue(ctx, dur, 'General Motors')
    th = cue(ctx, dur, 'about a hundred')
    with cam(c, t, dur, (1.0, 1.04)):
        sp = prog(t, 0.2, 0.6)
        c.save(); c.translate(760, 720); c.scale(1.15, 1.15)
        crash_sled(c, 0, 0, 1, sp, t, prog(t, tg, 1.2, ease_in) * 1.8 if t < tg + 1.4 else 1.8)
        c.restore()
        stamp(c, '1970s', 420, 300, t, 0.5, 70, 'amber', -6)
        tag(c, 'General Motors crash tests', 760, 960, 44, 'cream', 'ink', prog(t, tg - 0.2, 0.4))
        cp = prog(t, th - 0.4, 1.0, ease_out)
        if cp > 0:
            rrect(c, 1360, 300, 420, 360, 24, 'ink', 0.8 * clamp(cp * 2))
            text(c, f'~{int(100 * cp)}', 1570, 500, 150, 'black', 400, 'amber', alpha=clamp(cp * 2), shadow=False)
            text(c, 'donated cadavers', 1570, 580, 36, 'sans', 700, 'cream', alpha=clamp(cp * 2), shadow=False)
            text(c, 'used to design', 1570, 620, 28, 'sans', 600, 'muted', alpha=clamp(cp * 2), shadow=False)
        tag(c, 'safer seat belts', 1570, 720, 44, 'amber', 'ink', prog(t, cue(ctx, dur, 'safer seat belts') - 0.2, 0.4), name='black', weight=400)
    kick(c, 'What would a slab do to people?', 120, t, fade_io(t, dur), 'cream', 34)


def b85(c, t, dur, ctx):
    tr = cue(ctx, dur, 'a rigid base')
    with look(c, kf(t, [(0, 3.2), (dur, 3.5)]), (NX0 + NX1) / 2 - 6, FLOOR - 50):
        sky(c, (8, 22, 36), (40, 76, 94), 900, 1, -300)
        xsec(c, t, 1, 1, 1, interior=prog(t, 0.2, 0.6), skis_glow=prog(t, 0.6, 0.6) * (0.7 + 0.3 * math.sin(t * 4)), strata=True)
    tag(c, 'SKIS UNDER THE BEDDING', W / 2, 200, 64, 'amber', 'ink', prog(t, 0.5, 0.4), name='black', weight=400)
    tag(c, 'RIGID BASE', W / 2, 960, 70, 'amber', 'ink', prog(t, tr - 0.2, 0.4), name='black', weight=400)
    tag(c, 'like the supports in some of those tests', W / 2, 1040, 34, 'cream', 'ink', prog(t, tr + 0.6, 0.4))


def b86(c, t, dur, ctx):
    ts = cue(ctx, dur, 'roughly the size')
    tl = cue(ctx, dur, 'landing on people')
    tb = cue(ctx, dur, 'could break ribs')
    sl = prog(t, tl - 0.3, 1.3, clamp)
    with look(c, kf(t, [(0, 1.6), (tl, 1.7), (dur, 2.1)]), kf(t, [(0, 1300), (tl, 1250), (dur, 1080)]), kf(t, [(0, 470), (dur, 500)])):
        sky(c, (4, 12, 24), (24, 52, 70), 900, 1, -300)
        xsec(c, t, 1, 1, 1, drift=1.0, crack=1.0, slide=sl, interior=0.6, impact=prog(t, tl + 0.9, 0.6) if t > tl + 0.9 else 0, tent_glow=0.4)
        if sl <= 0.05:
            # SUV-sized outline over the slab, for scale
            qp = prog(t, ts - 0.3, 0.5)
            mx = (NX1 + CRX) / 2; my = (wk_y(mx) + sf_y(mx)) / 2
            c.save(); c.translate(mx, my + 20); c.rotate(-24)
            suv(c, 0, 50, 300, qp, 'amber', outline=True)
            c.restore()
            rp = prog(t, cue(ctx, dur, 'five metres') - 0.3, 0.6)
            ax, ay = NX1 + 10, g_y(NX1) + 40; bx, by = CRX, g_y(CRX) + 40
            line(c, ax, ay, lerp(ax, bx, rp), lerp(ay, by, rp), 'amber', 1, 5)
            for qx, qy in ((ax, ay), (bx, by)):
                c.drawLine(qx, qy - 14, qx, qy + 14, P('amber', rp, stroke=5))
            tag(c, '\u2248 5 m', (ax + bx) / 2 + 20, (ay + by) / 2 + 60, 34, 'amber', 'ink', rp, name='black', weight=400)
    ip = prog(t, tb - 0.2, 0.5, back)
    if ip > 0:
        for k in range(2):
            x = 1500 + k * 220; y = 860
            circle(c, x, y, 95 * ip, INKC, 0.9); circle(c, x, y, 95 * ip, 'amber', 1, stroke=4)
            if k == 0:
                ribcage(c, x, y + 10, 0.42 * ip, 1, 1)
            else:
                skull(c, x, y + 10, 0.5 * ip, 1, 1)
    tag(c, 'A BLOCK THE SIZE OF AN SUV', W / 2, 140, 60, 'cream', 'ink', prog(t, ts - 0.2, 0.4), name='black', weight=400)


def b87(c, t, dur, ctx):
    tm = cue(ctx, dur, 'And in the weeks')
    cv = prog(t, tm, max(1.5, dur - tm - 0.8), smooth)
    with look(c, kf(t, [(0, 2.0), (dur, 1.5)]), kf(t, [(0, 1080), (dur, 1120)]), 500):
        sky(c, (8, 22, 36), (40, 76, 94), 900, 1, -300)
        xsec(c, t, 1, 1, 1, drift=1.0, crack=1.0, slide=1.0, interior=0.5 * (1 - cv), cover=cv, wind=cv * 0.6, particles=cv)
    tag(c, 'severe injuries, but not instantly fatal', W / 2, 160, 50, 'cream', 'ink', win(t, 0.2, tm + 0.4), name='black', weight=400)
    d = int(lerp(2, 26, prog(t, tm + 0.6, max(1.0, dur - tm - 1.4), ease_io)))
    if t > tm:
        calendar(c, 1700, 280, 240, 260, 'FEB', d, prog(t, tm, 0.4), (t * 3) % 1 if d < 26 else 0)
        tag(c, 'drifting snow hid the evidence', W / 2, 980, 44, 'amber', 'ink', prog(t, tm + 0.8, 0.4))


def b88(c, t, dur, ctx):
    th = cue(ctx, dur, 'a slab hits')
    tc = cue(ctx, dur, 'they cut their way out')
    sl = prog(t, th - 0.3, 1.1, clamp)
    cutp = prog(t, tc - 0.4, 0.6)
    with look(c, kf(t, [(0, 1.45), (dur, 1.7)]), kf(t, [(0, 1200), (dur, 1020)]), 520):
        sky(c, (4, 12, 24), (24, 52, 70), 900, 1, -300)
        stars(c, t, 0.8, 60, 400, x0=0, x1=2200)
        xsec(c, t, 1, 1, 1, drift=1.0, crack=clamp(sl * 3 + (1 if t > th - 0.6 else 0)), slide=sl, tent_glow=1 - 0.5 * sl, cut=cutp,
             impact=prog(t, th + 0.8, 0.6) if t > th + 0.8 else 0)
        if t > tc:
            ep = prog(t, tc, max(1.0, dur - tc - 0.4), ease_out)
            for k in range(9):
                f = clamp(ep * 1.3 - k * 0.05)
                x = lerp((NX0 + NX1) / 2 - 40, NX0 - 380, f) + (k % 3) * 18; y = lerp(FLOOR - 30, sf_y(NX0 - 380) - 14, f) - (k // 3) * 16
                circle(c, x, y, 9, 'cream', clamp(f * 4))
    clock(c, 250, 250, 110, 23.5 + 0.6 * prog(t, 0, dur), 1)
    tag(c, 'night', 250, 420, 38, 'cream', 'ink', 1)
    for k, (ph, s) in enumerate((('Hours after', 'HOURS LATER'), ('a slab hits', 'A SLAB HITS'), ('Some are badly', 'SOME BADLY HURT'), ('they cut', 'THEY CUT THEIR WAY OUT'))):
        t0 = cue(ctx, dur, ph) - 0.15
        nxt = [cue(ctx, dur, p) for p in ('a slab hits', 'Some are badly', 'In the dark', 'zzz')][k] if k < 3 else dur + 1
        tag(c, s, W / 2, 980, 56, 'amber', 'ink', win(t, t0, nxt + 0.1, 0.2), name='black', weight=400)
    kick(c, 'The night they propose', 110, t, fade_io(t, dur), 'cream', 34)


def b89(c, t, dur, ctx):
    tq = cue(ctx, dur, "In Puzrin's words")
    with cam(c, t, dur, (1.05, 1.0), ((0, 0), (0, 0))):
        topdown(c, t, 1, 0, None, 1, 0.5 * prog(t, 1.0, 1.0), 0.6, route=1)
        mp = prog(t, 0.3, max(2.0, tq - 0.2), ease_io)
        x, y = route_pt(mp * 0.98)
        pts = group_pts(x, y, 9, 22, 7, t)
        nine_dots(c, pts, 1, 10)
        for k in range(3):
            c.drawLine(pts[k][0], pts[k][1], pts[k + 3][0], pts[k + 3][1], P('amber', 0.7, stroke=4))
        glow(c, x, y, 120, 'amber', 0.3)
    qa = prog(t, tq - 0.1, 0.5)
    if qa > 0:
        c.drawRect(skia.Rect(0, 0, W, H), P((4, 12, 20), 0.55 * qa))
        quote_card(c, t, dur, 'This is a story of courage and friendship.', 'Alexander Puzrin', y=520, size=70, maxw=1200, a=qa * fade_io(t, dur),
                   rv=prog(t, tq + 0.3, 1.4))
    tag(c, 'supporting the injured', W / 2, 1000, 44, 'cream', 'ink', win(t, 0.8, tq))


def b90(c, t, dur, ctx):
    tf = cue(ctx, dur, 'filmed two')
    with cam(c, t, dur, (1.0, 1.05)):
        winter_night(c, t, 900, None, 0.6)
        sl_y = lambda x: 860 - (x - 300) * 0.38
        pts = [(x, sl_y(x)) for x in range(-200, 2300, 40)]
        poly(c, pts + [(2300, 1400), (-200, 1400)], (170, 196, 210), 1)
        c.drawPath(path(pts, close=False), P('white', 0.8, stroke=4))
        for k in range(2):
            sp = prog(t, tf + k * 0.9, 1.6, ease_in)
            x0 = 1150 + k * 420; x1 = x0 + 230
            y0 = sl_y(x0); y1 = sl_y(x1)
            dx = -340 * sp; dy = 340 * 0.38 * sp
            if sp > 0:
                poly(c, [(x0, y0), (x1, y1), (x1, y1 + 26), (x0, y0 + 26)], (130, 156, 172), 1)
            sl = [(x0 + dx, y0 + dy + 2), (x1 + dx, y1 + dy + 2), (x1 + dx, y1 + dy - 30), (x0 + dx, y0 + dy - 30)]
            poly(c, sl, (244, 250, 255), 1)
            c.drawPath(path(sl), P(SNOW3, 1, stroke=3))
            if sp > 0:
                c.drawLine(x1, y1 + 4, x1, y1 - 34, P('red', clamp(sp * 5) * (1 - sp), stroke=5))
        ep = prog(t, 0.3, 0.6, back)
        c.save(); c.translate(380, 900); c.scale(ep, ep)
        tent_side(c, 0, 0, 180, 70, 1, (220, 100, 70), guys=True)
        # camera on a tripod
        for d in (-1, 1):
            c.drawLine(260, -40, 260 + d * 40, 30, P((40, 40, 40), 1, stroke=6))
        rrect(c, 220, -100, 90, 60, 10, (40, 40, 40), 1); circle(c, 320, -70, 20, (80, 80, 90), 1)
        c.restore()
        if t > tf:
            circle(c, 380 + 320 * ep, 830, 8, 'red', 0.5 + 0.5 * math.sin(t * 8))
    date_box(c, 'JAN 2022', 1600, 160, fade_io(t, dur) * prog(t, 0.2, 0.4), 56)
    tag(c, 'an expedition to the pass', 520, 160, 44, 'cream', 'ink', prog(t, 0.6, 0.4))
    tag(c, 'TWO FRESH SLAB AVALANCHES', W / 2, 1000, 56, 'amber', 'ink', prog(t, tf + 0.6, 0.4), name='black', weight=400)


def b91(c, t, dur, ctx):
    with cam(c, t, dur, (1.0, 1.06)):
        op = 1 - 0.5 * prog(t, 0.2, 0.7, ease_out) + 0.03 * math.sin(t * 20) * prog(t, 0.9, 0.2)
        folder(c, W / 2, 620, 720, 440, 1, op, 'CASE CLOSED?', (110, 150, 170))
    text(c, 'SO, CASE CLOSED?', W / 2, 200, 60, 'black', 400, 'cream', alpha=fade_io(t, dur) * prog(t, 0, 0.3))
    stamp(c, 'NOT SO FAST', W / 2, 920, t, cue(ctx, dur, 'The scientists') - 0.1, 110, 'amber', -6)


# =====================================================================================
# CHAPTER 7: What still doesn't fit
# =====================================================================================
def b92(c, t, dur, ctx):
    with cam(c, t, dur, (1.0, 1.04)):
        winter_night(c, t, 900, (1650, 160), 0.8)
        dome_mountain(c, 960, 960, 2000, 420, 1, (40, 70, 86), (30, 56, 70))
    quote_card(c, t, dur, 'We do not claim to have solved the Dyatlov Pass mystery, as no one survived to tell the story.', 'Johan Gaume',
               y=420, size=58, maxw=1300)


def b93(c, t, dur, ctx):
    ts = cue(ctx, dur, 'very stiff')
    tf = cue(ctx, dur, 'moving fast')
    with cam(c, t, dur, (1.0, 1.04)):
        researcher(c, 260, 1080, 460, prog(t, 0.2, 0.5), (150, 186, 196))
        name_card(c, 420, 300, 'JIM McELWAINE', prog(t, 0.3, 0.5), 'avalanche expert \u00b7 Durham University', size=44, outline='amber')
        f1 = lerp(0.15, 0.92, prog(t, ts - 0.2, 1.2, ease_io))
        f2 = lerp(0.15, 0.94, prog(t, tf - 0.2, 1.2, ease_io))
        dial(c, 1020, 720, 230, f1, prog(t, 0.4, 0.5), 'SNOW STIFFNESS', 0.62, t)
        dial(c, 1560, 720, 230, f2, prog(t, 0.6, 0.5), 'SPEED', 0.62, t)
    tag(c, 'needed to cause such injuries', 1290, 960, 44, 'cream', 'ink', prog(t, tf + 0.6, 0.4))


def b94(c, t, dur, ctx):
    tilt = 0.6 * prog(t, 1.0, 1.6, ease_io)
    def lfn(c_, x, y):
        for k in range(6):
            qmark(c_, x - 80 + k * 32, y - 20 - (k % 2) * 16, 46, 'cream', 0.8)
        text(c_, 'alternatives', x, y + 80, 28, 'sans', 700, 'muted', alpha=1)
    def rfn(c_, x, y):
        rrect(c_, x - 90, y - 70, 180, 80, 10, SNOW, 1, shadow=True)
        text(c_, 'AVALANCHE', x, y + 70, 30, 'black', 400, 'amber', alpha=1)
    with cam(c, t, dur, (1.0, 1.03)):
        c.save(); c.translate(0, 380); c.scale(1, 1)
        balance(c, W / 2, 230, tilt * 0.5, prog(t, 0.2, 0.5), lfn, rfn, 360)
        c.restore()
    quote_card(c, t, dur, 'It\u2019s unlikely, but that doesn\u2019t stop it being the best explanation.', 'Jim McElwaine', y=230, size=54, maxw=1300)


def b95(c, t, dur, ctx):
    tp = cue(ctx, dur, 'One idea')
    tu = cue(ctx, dur, "It's unproven")
    with cam(c, t, dur, (1.0, 1.04)):
        a1 = win(t, -1, tp + 0.1)
        if a1 > 0:
            silhouette(c, 760, 900, 520, 'cream', a1 * 0.9, fill=False)
            for k in range(3):
                qmark(c, 1150 + k * 160, 560 - (k % 2) * 60, 140, 'amber', a1 * prog(t, 0.6 + k * 0.3, 0.4))
            text(c, 'WHY RUN OUT WITHOUT CLOTHES?', W / 2, 200, 64, 'black', 400, 'cream', alpha=a1)
        a2 = prog(t, tp - 0.1, 0.5)
        if a2 > 0:
            thermometer(c, 460, 880, 560, 0.08, a2, None, (110, 190, 240))
            text(c, 'BODY COLD', 460, 1000, 34, 'sans', 800, (110, 190, 240), alpha=a2, track=2)
            ap = prog(t, tp + 0.8, 0.8)
            arrow(c, 560, 700, 820, 420, 'red', a2 * ap, 10, ap, 34)
            tag(c, 'FEELS HOT', 870, 400, 50, 'red', 'ink', a2 * ap, name='black', weight=400, align='left')
            body_outline(c, 1380, 940, 560, a2, MED)
            cp = prog(t, tp + 1.6, 1.6, ease_in)
            garment(c, 1380 + 240 * cp, 640 + 360 * cp, 1.3, a2 * (1 - cp * 0.3), 'coat', (120, 70, 64), cp * 40)
            text(c, 'PARADOXICAL UNDRESSING', W / 2, 200, 64, 'black', 400, 'amber', alpha=a2)
    stamp(c, 'UNPROVEN', 1500, 320, t, tu - 0.1, 70, 'red', -8)


def b96(c, t, dur, ctx):
    tw_ = cue(ctx, dur, 'thinks katabatic')
    tm = cue(ctx, dur, 'and that most injuries')
    with cam(c, t, dur, (1.0, 1.05)):
        winter_night(c, t, 820, None, 0.8)
        pts = [(x, near_y(x) - 120) for x in range(-300, 2300, 40)]
        poly(c, pts + [(2300, 1400), (-300, 1400)], (170, 196, 210), 1)
        c.drawPath(path(pts, close=False), P('white', 0.8, stroke=4))
        tx = 1360; ty = near_y(tx) - 120 + 4
        tent_side(c, tx, ty, 260, 90, 1, (220, 120, 70))
        sp = prog(t, 0.2, max(1.5, tw_), ease_io)
        sx = lerp(200, 1080, sp)
        skier(c, sx, near_y(sx) - 118, 120, t, (230, 140, 90), 1, 1, True, True, 0.3)
        tag(c, 'Richard Holmgren \u00b7 recreated the trip, winter 2019', 560, 180, 40, 'cream', 'ink', prog(t, 0.4, 0.5))
        wp = prog(t, tw_ - 0.2, 0.6)
        if wp > 0:
            wind_streaks(c, t, wp * 1.5, 300, 760, 30, 1100, 44, 'cream', 260, -1)
            for k in range(4):
                ph = (t * 0.9 + k / 4) % 1
                x = lerp(2000, 1500, ph); y = ty - 60 - k * 40
                arrow(c, x, y, x - 150, y + 20, 'cream', wp * (1 - ph), 8, 1, 28)
            shake = math.sin(t * 40) * 4 * wp
            c.drawLine(tx - 80 + shake, ty - 100, tx + 60 + shake, ty - 96, P('amber', 0.0))
        cp = prog(t, tw_ + 0.4, 0.5, back)
        if cp > 0:
            c.save(); c.translate(1500, 380); c.rotate(4); c.scale(cp, cp)
            rrect(c, -220, -90, 440, 180, 18, (60, 40, 40), 1, shadow=True)
            rrect(c, -220, -90, 440, 180, 18, None, 1, stroke=('amber', 4))
            text(c, 'WIND ALONE', 0, 20, 64, 'black', 400, 'cream', shadow=False)
            text(c, 'alternate theory', 0, 66, 28, 'sans', 700, 'muted', shadow=False)
            c.restore()
    tag(c, 'most injuries after death', W / 2, 1000, 46, 'amber', 'ink', prog(t, tm, 0.4), name='black', weight=400)


def b97(c, t, dur, ctx):
    tp = cue(ctx, dur, 'Russian prosecutors placed')
    ts = cue(ctx, dur, 'The Swiss study')
    a = fade_io(t, dur)
    for k in range(2):
        c.save(); c.clipRect(skia.Rect(k * 962, 0, k * 962 + 958, H))
        c.translate(k * 962 - 480, 0)
        c.translate(W / 2, H / 2); c.scale(0.95, 0.95)
        if k == 0:
            c.translate(-RAVINE_P[0] + 60, -RAVINE_P[1] + 80)
        else:
            c.translate(-TENT_P[0] - 120, -TENT_P[1] - 60)
        topdown(c, t, a, 0.45, 0.42, 1, 0, 1, route=0.0)
        if k == 0:
            td_ravine(c, a, prog(t, tp, 0.5))
            glow(c, *RAVINE_P, 200, 'red', 0.3 * prog(t, tp, 0.5))
        else:
            glow(c, *TENT_P, 200, 'red', 0.4 * prog(t, ts, 0.5))
            circle(c, *TENT_P, 100, 'red', a * prog(t, ts, 0.5), stroke=6)
        c.restore()
    c.drawRect(skia.Rect(957, 0, 963, H), P('amber', a))
    tag(c, 'THE RUSSIAN PROSECUTORS', 480, 120, 44, 'cream', 'ink', a * prog(t, tp - 0.2, 0.4), name='black', weight=400)
    tag(c, 'worst injuries: in the ravine', 480, 980, 40, 'amber', 'ink', a * prog(t, tp + 0.4, 0.4))
    tag(c, 'GAUME AND PUZRIN', 1440, 120, 44, 'cream', 'ink', a * prog(t, ts - 0.2, 0.4), name='black', weight=400)
    tag(c, 'worst injuries: in the tent', 1440, 980, 40, 'amber', 'ink', a * prog(t, ts + 0.4, 0.4))
    qp = prog(t, ts + 1.0, 0.5, back)
    if qp > 0:
        circle(c, W / 2, H / 2, 90 * qp, INKC, a * 0.9); circle(c, W / 2, H / 2, 90 * qp, 'amber', a, stroke=4)
        qmark(c, W / 2, H / 2 - 24, 140 * qp, 'amber', a)
    text(c, 'EVEN THE AVALANCHE CAMP DISAGREES', W / 2, 60, 1, 'sans', 800, 'cream', alpha=0)


def b98(c, t, dur, ctx):
    ts = cue(ctx, dur, 'Scavengers')
    tu = cue(ctx, dur, 'though unconfirmed')
    with cam(c, t, dur, (1.0, 1.04)):
        winter_night(c, t, 300, None, 0.6)
        mp = prog(t, 0.5, max(1.5, ts - 0.8), smooth)
        st = ravine_section(c, t, 1, lerp(1.0, 0.35, mp), stream=1.0)
        for k in range(4):
            rrect(c, 640 + k * 220 - 90, 870, 180, 46, 10, None, 0.7, stroke=('amber', 3))
        fp = prog(t, ts - 0.3, 0.8, ease_out)
        if fp > 0:
            fox(c, lerp(1750, 1600, fp), 300, 1.3, fp)
        tag(c, 'a stream under the snow', W / 2, 980, 40, (130, 200, 240), 'ink', prog(t, 0.6, 0.4))
        tag(c, 'scavengers or decomposition', 1500, 200, 42, 'cream', 'ink', prog(t, ts, 0.4))
    m = ['FEB', 'MAR', 'APR', 'MAY'][min(3, int(mp * 3.999))]
    stamp(c, 'UNCONFIRMED', W / 2, 560, t, tu - 0.1, 64, 'red', -6)
    calendar(c, 260, 260, 220, 240, m, '', fade_io(t, dur), 0)
    kick(c, 'The missing tissue', 120, t, fade_io(t, dur), 'amber', 36)



def b99(c, t, dur, ctx):
    with cam(c, t, dur, (1.0, 1.04)):
        rx, ry = W / 2, 560
        radiation(c, rx, ry, 110, prog(t, 0.2, 0.5))
        srcs = [(400, 300, 'rocket'), (1520, 300, 'factory'), (W / 2, 940, 'lantern')]
        for k, (x, y, kind) in enumerate(srcs):
            p = prog(t, 0.6 + k * 0.4, 0.5, back)
            if p <= 0:
                continue
            c.save(); c.translate(x, y); c.scale(p, p)
            if kind == 'rocket':
                rocket(c, 0, 0, 1.2, -0.6, 1, t)
            elif kind == 'factory':
                factory(c, 0, 80, 0.8, 1, t=t)
            else:
                lantern(c, 0, 60, 0.9, 1, t)
            c.restore()
            # loose thread that never quite connects
            lp = prog(t, 0.9 + k * 0.4, 1.2)
            ex, ey = lerp(rx, x, 0.78), lerp(ry, y, 0.78)
            sway = math.sin(t * 2 + k) * 14
            pts = [(rx + (ex - rx) * f + sway * math.sin(f * 6), ry + (ey - ry) * f + sway * math.cos(f * 5)) for f in np.linspace(0.18, 1, 14)]
            polyline(c, pts, 'cream', 0.8, 4, lp, dash=[12, 10])
            if lp >= 1:
                circle(c, pts[-1][0], pts[-1][1], 8, 'red', 0.9)
    text(c, 'A LOOSE THREAD', W / 2, 160, 70, 'black', 400, 'amber', alpha=fade_io(t, dur) * prog(t, 0.1, 0.4))
    tag(c, 'contamination is real; its source never proven', W / 2, 1040, 38, 'cream', 'ink', prog(t, cue(ctx, dur, 'Contamination') - 0.2, 0.4))


def wild_icons(c, t, a=1.0, glow_=1.0):
    pos = [(260, 300), (560, 220), (900, 260), (1240, 220), (1580, 300), (360, 620), (1560, 620)]
    for k, (x, y) in enumerate(pos):
        pl = 0.5 + 0.5 * math.sin(t * 2 + k)
        glow(c, x, y, 150, ['amber', 'red', (150, 230, 90)][k % 3], 0.3 * a * glow_ * (0.6 + 0.4 * pl))
        kind = k % 5
        if kind == 0:
            yeti(c, x, y + 90, 180, a, (90, 110, 120))
        elif kind == 1:
            rocket(c, x, y, 0.9, -0.7, a, t)
        elif kind == 2:
            orb(c, x, y, 34, a, t)
        elif kind == 3:
            radiation(c, x, y, 50, a)
        else:
            speaker(c, x - 20, y, 0.8, a, t)


def b100(c, t, dur, ctx):
    tq = cue(ctx, dur, 'People don')
    with cam(c, t, dur, (1.0, 1.04)):
        wild_icons(c, t, 1 - 0.6 * prog(t, tq, 0.8), 1)
        sp = prog(t, 0.6, 0.5, back)
        c.save(); c.translate(W / 2, 640); c.scale(sp, sp)
        poly(c, [(-150, 60), (150, -40), (160, 0), (-140, 100)], SNOW, 1)
        c.drawPath(path([(-150, 60), (150, -40), (160, 0), (-140, 100)]), P(SNOW3, 1, stroke=4))
        c.restore()
        tag(c, 'a small slab of snow', W / 2, 800, 36, 'cream', 'ink', clamp(sp))
    qa = prog(t, tq - 0.2, 0.5)
    if qa > 0:
        quote_card(c, t, dur, 'People don\u2019t want it to be an avalanche. It\u2019s too normal.', 'Johan Gaume', y=470, size=64, maxw=1200,
                   a=qa * fade_io(t, dur), rv=prog(t, tq, 1.6))


def b101(c, t, dur, ctx):
    phr = [('small, delayed slab', 'slab'), ("hikers' own cut", 'cut'), ('loaded by the wind', 'wind')]
    t_slab = cue(ctx, dur, 'small, delayed slab') - 0.2
    t_cut = cue(ctx, dur, "hikers' own cut") - 0.2
    t_wind = cue(ctx, dur, 'loaded by the wind') - 0.2
    with look(c, 1.3, 1180, 500):
        sky(c, (8, 22, 36), (40, 76, 94), 900, 1, -300)
        sl = prog(t, t_wind + 1.0, 1.2, clamp) * 0.9
        xsec(c, t, 1, 1, 1, notch_glow=prog(t, t_cut, 0.4) * (0.6 + 0.4 * math.sin(t * 4)), wind=prog(t, t_wind, 0.5), particles=prog(t, t_wind, 0.5),
             drift=0.6 + 0.4 * prog(t, t_wind, 1.0), load_glow=0.4 * prog(t, t_slab, 0.4) * (1 - sl), crack=prog(t, t_wind + 0.6, 0.5), slide=sl)
    labs = [('A SMALL, DELAYED SLAB', t_slab), ('SET UP BY THEIR OWN CUT', t_cut), ('LOADED BY THE WIND', t_wind)]
    for k, (s, t0) in enumerate(labs):
        p = prog(t, t0, 0.4)
        y = 140 + k * 80
        if p > 0:
            check(c, 560, y - 18, 50, 'amber', p, p)
            text(c, s, 610, y, 50, 'black', 400, 'cream', align='left', alpha=p)
    kick(c, 'The best evidence', 1030, t, fade_io(t, dur) * prog(t, 0.0, 0.4), 'amber', 34)
    text(c, 'SO HERE IS THE ANSWER...', W / 2, 200, 76, 'black', 400, 'cream', alpha=win(t, 0.1, t_slab + 0.1) * fade_io(t, dur))


def b102(c, t, dur, ctx):
    tn = cue(ctx, dur, 'Not monsters')
    tm = cue(ctx, dur, 'Not missiles')
    ts = cue(ctx, dur, 'Snow, wind')
    with cam(c, t, dur, (1.0, 1.05)):
        winter_night(c, t, 900, None, 0.7)
        c.drawRect(skia.Rect(-200, 880, W + 200, H + 300), P((150, 178, 196)))
        c.drawLine(-200, 880, W + 200, 880, P('white', 0.8, stroke=4))
        ya = 1 - prog(t, tn, 0.8)
        ra = 1 - prog(t, tm, 0.8)
        if ya > 0:
            yeti(c, 420, 885, 460, ya, (52, 68, 80))
            cross(c, 420, 640, 200, 'red', ya, prog(t, tn - 0.2, 0.4))
        if ra > 0:
            rocket(c, 1500, 400, 1.6, -0.8, ra, t)
            cross(c, 1500, 400, 200, 'red', ra, prog(t, tm - 0.2, 0.4))
        tent_side(c, W / 2, 884, 240, 80, 1, guys=True)
        wp = prog(t, ts - 0.3, 0.6)
        wind_streaks(c, t, 0.5 + wp, 200, 820, 24, 700, 5)
        blowing_snow(c, t, 0.4 + 0.5 * wp, 120, 220, 50)
        text(c, 'MOST DIED OF THE COLD', W / 2, 200, 60, 'black', 400, 'cream', alpha=win(t, cue(ctx, dur, 'Most died') - 0.2, tn + 0.3))
    headline(c, 'SNOW, WIND, AND BAD LUCK', 220, t, ts - 0.1, 86, 'amber')


def b103(c, t, dur, ctx):
    a = fade_io(t, dur)
    with cam(c, t, dur, (1.0, 1.04)):
        topdown(c, t, a, 0, None, 1, 0.3, 1, route=0.0)
        c.drawRect(skia.Rect(-400, -400, W + 400, H + 400), P((6, 16, 26), 0.45 * a))
        pts = [TENT_P, CEDAR_P, RAVINE_P]
        line(c, *TENT_P, *CEDAR_P, 'cream', a * 0.5, 4, prog(t, 0.2, 1.0), dash=[10, 12])
        line(c, *CEDAR_P, *RAVINE_P, 'cream', a * 0.5, 4, prog(t, 0.6, 0.6), dash=[10, 12])
        for k, (x, y) in enumerate(pts):
            bob = math.sin(t * 2 + k) * 10
            qmark(c, x, y - 110 + bob, 110, 'amber', a * prog(t, 0.4 + k * 0.3, 0.4))
        labels = [('who cut the tent?', TENT_P, 'cut the tent'), ('who climbed the cedar?', CEDAR_P, 'climbed the cedar'),
                  ('who gave up their clothes?', RAVINE_P, 'gave up their clothes')]
        for k, (s, (x, y), ph) in enumerate(labels):
            tag(c, s, x + (250 if k == 0 else -260), y + (90 if k == 0 else -20 if k == 1 else 40), 40, 'cream', 'ink',
                a * prog(t, cue(ctx, dur, ph) - 0.3, 0.4))
    kick(c, 'What we\u2019ll probably never know', 1030, t, a, 'amber', 34)


def b104(c, t, dur, ctx):
    tf = cue(ctx, dur, 'People who built')
    with cam(c, t, dur, (1.0, 1.04)):
        cedar_scene(c, t, 1, 0.6, 0.2, 1, prog(t, tf, 0.6), 960, 700, 560)
        c.drawRect(skia.Rect(-400, 700, W + 400, H + 400), P((10, 24, 34), 0.75))
        glow(c, W / 2, 900, 900, 'amber', 0.12 + 0.2 * prog(t, 0.5, dur - 1.0))
        nine_row(c, t, 1, 860, True, 0.3, 0.15, 26)
    labs = [('built a fire', 'built a fire'), ('shared what they had', 'shared what'), ('tried to get each other home', 'tried to get')]
    for k, (s, ph) in enumerate(labs):
        p = prog(t, cue(ctx, dur, ph) - 0.2, 0.4)
        if p > 0:
            tag(c, s.upper(), W / 2, 120 + k * 76, 46, 'amber' if k == 2 else 'cream', 'ink', p, name='black', weight=400)


def b105(c, t, dur, ctx):
    with cam(c, t, dur, (1.0, 1.06), ((0, 0), (0, -20))):
        sky(c, (10, 20, 40), (120, 90, 100), 860)
        stars(c, t, 0.6, 80, 500)
        glow(c, 1500, 840, 600, (230, 150, 110), 0.25)
        dome_mountain(c, 960, 920, 2200, 520, 1, (150, 164, 186), (110, 124, 150))
        forest(c, -200, 2200, 960, 150, 22, 71, PINE, 1, 0.4)
        c.drawRect(skia.Rect(-300, 950, W + 300, H + 300), P((120, 140, 160)))
        mx = 1180; my = dome_y(mx, 960, 920, 2200, 520) + 8
        memorial(c, mx, my, 0.5, 1)
        glow(c, mx, my - 60, 120, 'amber', 0.3)
        blowing_snow(c, t, 0.7, 120, 40, 50)
    tag(c, 'DYATLOV PASS', W / 2, 180, 96, 'cream', 'ink', prog(t, 0.6, 0.8), name='black', weight=400)
    tag(c, 'nine friends \u00b7 the youngest just twenty', W / 2, 280, 40, 'amber', 'ink', prog(t, cue(ctx, dur, 'the youngest') - 0.3, 0.5))


def mystery_icons(c, t, y, a=1.0, speed=60):
    kinds = ['tent', 'q', 'snow', 'rad', 'pyr', 'scroll', 'q', 'tent', 'snow']
    for k, kind in enumerate(kinds):
        x = (k * 260 - t * speed) % (len(kinds) * 260) - 130
        circle(c, x, y, 70, INKC, a * 0.8); circle(c, x, y, 70, 'amber', a * 0.8, stroke=3)
        if kind == 'tent':
            tent_side(c, x, y + 30, 90, 46, a, guys=False)
        elif kind == 'q':
            qmark(c, x, y - 10, 90, 'amber', a)
        elif kind == 'snow':
            snowflake(c, x, y, 42, a, t * 0.5, 'white', 5)
        elif kind == 'rad':
            radiation(c, x, y, 34, a)
        elif kind == 'pyr':
            poly(c, [(x - 44, y + 30), (x, y - 36), (x + 44, y + 30)], 'amber', a)
        else:
            scroll(c, x, y, 100, 36, 'paper', a)


def b106(c, t, dur, ctx):
    with cam(c, t, dur, (1.0, 1.04)):
        p = prog(t, 0.1, 0.6, back)
        c.save(); c.translate(W / 2, 400); c.scale(p, p)
        text(c, 'THE EUREKA ARCHIVE', 0, 0, 110, 'black', 400, 'amber', maxw=1800)
        c.restore()
        text(c, 'where the truth is smaller, and stranger, than the legend', W / 2, 500, 44, 'serif', 400, 'cream', alpha=prog(t, 0.8, 0.6))
        mystery_icons(c, t, 760, prog(t, 0.6, 0.6))
    tag(c, 'the next one is waiting', W / 2, 980, 44, 'cream', 'ink', prog(t, cue(ctx, dur, 'The next one') - 0.2, 0.4))
    end = clamp((t - (dur - 0.5)) / 0.4)
    if end > 0:
        c.drawRect(skia.Rect(-10, -10, W + 10, H + 10), P('bg2', end * 0.5))


# =====================================================================================
# chapter card, outro, thumbnail
# =====================================================================================
def chapter_card(c, t, dur, number, title_):
    a = fade_io(t, dur, 0.2, 0.3)
    blowing_snow(c, t, 0.5 * a, 80, 180, 40)
    text(c, f'{number:02d}', W / 2, 700, 520, 'black', 400, 'amber', alpha=a * 0.07 * prog(t, 0.0, 0.6), shadow=False)
    pr = prog(t, 0.1, 0.7)
    sc = back(prog(t, 0.0, 0.5))
    c.save(); c.translate(W / 2, 380); c.scale(sc * 1.5, sc * 1.5)
    glow(c, 0, -40, 110, 'amber', 0.4 * a)
    tent_side(c, 0, 0, 160, 64, a, guys=False, cut=prog(t, 0.4, 0.5))
    c.restore()
    line(c, W / 2 - 300 * pr, 470, W / 2 + 300 * pr, 470, 'amber', a, 4)
    kicker(c, f'Chapter {number}', W / 2, 440, t, a=a, size=34)
    text(c, title_, W / 2, 590, 110, 'serif', 400, 'cream', alpha=a, reveal=clamp((t - 0.2) / 0.9), maxw=1700)


def outro(c, t, dur):
    a = fade_io(t, dur, 0.5, 0.8)
    blowing_snow(c, t, 0.35 * a, 70, 120, 30)
    text(c, 'The Eureka Archive', W / 2, 200, 84, 'serif', 400, 'amber', alpha=a)
    text(c, 'More mysteries, decoded with evidence', W / 2, 270, 38, 'sans', 600, 'muted', alpha=a)
    for k in range(2):
        rrect(c, 250 + k * 760, 400, 660, 372, 20, 'panel2', a * 0.5, stroke=('amber', 3))
    circle(c, W / 2, 920, 70, 'amber', a * 0.25, stroke=3)
    for k in range(5):
        x = 200 + k * 380 + math.sin(t * 0.5 + k) * 20
        tent_side(c, x, 1060, 150, 56, a * 0.15, guys=False)


def thumbnail(c):
    TW, TH = 1280, 720
    p = skia.Paint()
    p.setShader(skia.GradientShader.MakeLinear([(0, 0), (0, TH)], [C((4, 16, 26)), C((22, 70, 78))]))
    c.drawRect(skia.Rect(0, 0, TW, TH), p)
    r = rnd(301, (90, 3))
    for i in range(90):
        x, y, s = r[i]
        circle(c, x * TW, y * 360, 0.8 + 2 * s * s, 'cream', 0.25 + 0.6 * s)
    glow(c, 1130, 90, 220, (190, 225, 235), 0.25)
    circle(c, 1130, 90, 38, (232, 240, 236))
    # slope (dark teal snow)
    def sy(x):
        return 470 + (x - 640) * 0.22 + 14 * math.sin(x * 0.006)
    pts = [(x, sy(x)) for x in range(-40, TW + 60, 20)]
    poly(c, pts + [(TW + 60, TH + 40), (-40, TH + 40)], (66, 112, 128))
    c.drawPath(path(pts, close=False), P((190, 220, 230), 0.9, stroke=4))
    for k in range(1, 4):
        c.drawPath(path([(x, sy(x) + k * 50 + 8 * math.sin(x * 0.01 + k)) for x in range(-40, TW + 60, 30)], close=False), P((96, 140, 156), 0.6, stroke=3))
    # cedar at the bottom right
    c.save(); c.translate(1150, 720); c.scale(0.62, 0.62)
    cedar(c, 0, 0, 520, 1, (8, 26, 30), 0, 0, 0.3)
    c.restore()
    # footprints from the slash down toward the cedar
    route = [(880, 560), (950, 598), (1020, 632), (1080, 664), (1140, 712)]
    seg = sum(math.dist(route[i], route[i + 1]) for i in range(len(route) - 1)); n = int(seg / 26)
    for k in range(n):
        f = k / n
        x, y = mover(route, f); hd = heading(route, f)
        nx, ny = -math.sin(hd), math.cos(hd)
        off = 9 if k % 2 else -9
        footprint(c, x + nx * off, y + ny * off, hd, 'bare', 1.1, (20, 42, 54), 1)
    # tent (3/4 view) with a glowing amber slash in its side wall
    fx, gy = 560, sy(560) + 10
    glow(c, fx + 200, gy - 110, 420, 'amber', 0.5)
    fa = (fx, gy - 200); fl = (fx - 120, gy); fr = (fx + 120, gy + 6)
    ba = (fx + 330, gy - 150); br = (fx + 420, gy + 40)
    c.drawLine(fl[0], fl[1], fl[0] - 70, fl[1] + 30, P((150, 190, 200), 0.7, stroke=3))
    c.drawLine(fa[0], fa[1], fa[0] - 150, gy + 10, P((150, 190, 200), 0.6, stroke=3))
    c.drawLine(ba[0], ba[1], ba[0] + 160, ba[1] + 140, P((150, 190, 200), 0.6, stroke=3))
    poly(c, [fa, ba, br, fr], (54, 84, 94), 1)
    poly(c, [fl, fa, fr], (36, 60, 68), 1)
    c.drawPath(path([fl, fa, fr]), P((150, 196, 206), 0.9, stroke=4))
    c.drawPath(path([fa, ba, br, fr]), P((150, 196, 206), 0.9, stroke=4))
    c.drawLine(fa[0], fa[1] - 26, fa[0], fa[1] + 4, P((150, 120, 80), 1, stroke=7))
    c.drawLine(ba[0], ba[1] - 24, ba[0], ba[1] + 4, P((150, 120, 80), 1, stroke=7))
    tx, ty = fx + 210, gy + 30
    A = (fx + 120, gy - 140); B = (fx + 300, gy - 10)
    ang = math.atan2(B[1] - A[1], B[0] - A[0]); nx, ny = -math.sin(ang), math.cos(ang)
    ptsa, ptsb = [], []
    for k in range(13):
        f = k / 12
        bx, by = lerp(A[0], B[0], f), lerp(A[1], B[1], f)
        wv = math.sin(math.pi * f) * 24 * (1 + 0.3 * math.sin(k * 2.1))
        ptsa.append((bx + nx * wv, by + ny * wv)); ptsb.append((bx - nx * wv, by - ny * wv))
    hole = path(ptsa + ptsb[::-1])
    glow(c, (A[0] + B[0]) / 2, (A[1] + B[1]) / 2, 220, (255, 200, 80), 0.75)
    c.drawPath(hole, P((255, 214, 120)))
    c.drawPath(hole, P('amber', 1, stroke=7))
    c.drawPath(path([A, B], close=False), P((255, 246, 220), 1, stroke=5))
    # red circle on the slash
    circle(c, (A[0] + B[0]) / 2, (A[1] + B[1]) / 2, 150, (235, 40, 40), 1, stroke=10)
    # snow
    r = rnd(302, (60, 3))
    for i in range(60):
        x, y, s = r[i]
        circle(c, x * TW, y * TH, 1.5 + 3 * s, 'white', 0.35 + 0.5 * s)
    # text, top left
    f = font('black', 120, 400)
    for s, col, x, y in (('CUT FROM', 'white', 36, 140), ('INSIDE', 'amber', 36, 270)):
        c.drawString(s, x + 6, y + 8, f, P('black', 0.7, blur=8))
        c.drawString(s, x, y, f, P('black', 1, stroke=16))
        c.drawString(s, x, y, f, P(col))


VIS = {i: globals()[f"b{i}"] for i in range(107) if f"b{i}" in globals()}
