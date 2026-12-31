"""Shared drawing kit for videos 6+ : re-exports the best helpers from v01-v05 and adds new ones."""
import os, sys
_D = os.path.dirname(os.path.abspath(__file__))
for _p in (_D, os.path.dirname(_D)):
    if _p not in sys.path:
        sys.path.insert(0, _p)
from lf import *
import numpy as np
import v01, v02, v03, v04, v05
from v05 import (kf, win, look, tag, title, stamp, slam, flash, rng, lerp_col, cue, jag, crack, mover, bez, arc_pts, big, tw,
                 wmap, geo, gto, medmap, pin, route, sky, stars, sun, sea, birds, roll, shelf, sheet, fig, flames, smoke, ash,
                 bulb, seal, bar, eureka_logo, ship, amphora, crate, facade, coinbag, bowl, skyline, magnifier2, calendar,
                 book_icon, tl_axis, INK, SIL, PAPY, PAPYD, WOOD, WOODD, MARBLE, SEA, SEAD, FIRE, SILVER, GREY, LAND)
from v04 import (footprint, forest, pine, campfire, moon, name_card, date_box, folder, clipboard, speaker, wind_streaks, weight_icon)
from v03 import (scientist, microscope, truck, flask, quill, crane_icon, gauge, gold_badge, bubbles, fish, seabed, heap, rubble)
from v02 import (compass_rose, padlock, clock_icon, laptop, envelope, archive_box, figure, cloud, shovel, table, fingerprint, price_tag)
from v01 import (puller, haul_team, stopwatch, hourglass, balance, skull_icon, chisel, mallet, jar, sheep, ufo, bezier, pickup)

SAND1 = (216, 192, 140); SAND2 = (176, 146, 98); BARK = (92, 66, 46); BARKD = (62, 44, 32); PALE = (226, 200, 150)
TREE = (14, 52, 50); TREE2 = (20, 70, 64); SOIL = (104, 74, 50); SOILD = (72, 50, 36); ROCK = (132, 134, 130)
GOLDC = (240, 186, 70); BRASS = (150, 120, 66); LIME = (214, 196, 158); LIMED = (170, 150, 114)


# ---------------- small conveniences ----------------
class at:
    """with at(c, x, y, s, rot): draw in a local, scaled, rotated frame."""
    def __init__(self, c, x, y, s=1.0, rot=0.0, sy=None):
        self.c, self.v = c, (x, y, s, rot, s if sy is None else sy)
    def __enter__(self):
        x, y, s, r, sy = self.v; self.c.save(); self.c.translate(x, y); self.c.rotate(r); self.c.scale(s, sy); return self.c
    def __exit__(self, *a):
        self.c.restore()


def cuer(ctx, dur):
    return lambda ph, off=0.0: cue(ctx, dur, ph, off)


def pop(t, t0, L=0.45):
    """Overshooting 0..1 scale for something that pops in at t0."""
    return 0.0 if t <= t0 else max(0.0, prog(t, t0, L, back))


def fin(t, t0, L=0.45):
    return prog(t, t0, L)


def slamtext(c, s, t, t0, y, size=110, col='cream', x=W / 2, a=1.0):
    k, al = slam(t, t0)
    if al > 0:
        with at(c, x, y, k):
            big(c, s, 0, 0, size, col, al * a)


def cap(c, s, t, t0=0.2, y=1000, size=56, col='cream', a=1.0, t1=None):
    """Readable caption on a dark pill, fades up."""
    p = fin(t, t0) * a
    if t1 is not None:
        p *= 1 - prog(t, t1, 0.35)
    if p > 0:
        tag(c, s, W / 2, y + (1 - p) * 20, size, col, 'ink', p, weight=800, pad=30)


def full(c, col, a=1.0):
    c.drawRect(skia.Rect(-900, -900, W + 900, H + 900), P(col, a))


def vgrad(c, x0, y0, x1, y1, c0, c1, a=1.0):
    p = skia.Paint(); p.setShader(skia.GradientShader.MakeLinear([(0, y0), (0, y1)], [C(c0, a), C(c1, a)]))
    c.drawRect(skia.Rect(x0, y0, x1, y1), p)


def topfade(c, y1=480, a=0.8, col=(6, 22, 30)):
    """Dark gradient from the top edge so big titles stay readable over busy scenes."""
    p = skia.Paint(); p.setShader(skia.GradientShader.MakeLinear([(0, 0), (0, y1)], [C(col, a), C(col, 0)])); c.drawRect(skia.Rect(-300, -300, W + 300, y1), p)


def skull(c, x, y, s=1.0, a=1.0, col='cream'):
    with at(c, x, y, s):
        circle(c, 0, -12, 56, col, a); rrect(c, -32, 24, 64, 42, 12, col, a)
        for g in (-1, 1): oval(c, g * 23, -6, 15, 17, (24, 40, 42), a)
        poly(c, [(0, 12), (-8, 28), (8, 28)], (24, 40, 42), a); [line(c, -16 + j * 11, 46, -16 + j * 11, 64, (24, 40, 42), a, 3) for j in range(4)]


def cpath(c, d, col, a=1.0, stroke=None):
    """Tiny path language: [('M',x,y),('L',x,y),('Q',x1,y1,x,y),('C',x1,y1,x2,y2,x,y),('Z',)]."""
    pa = skia.Path()
    for s in d:
        k = s[0]
        if k == 'M': pa.moveTo(*s[1:])
        elif k == 'L': pa.lineTo(*s[1:])
        elif k == 'Q': pa.quadTo(*s[1:])
        elif k == 'C': pa.cubicTo(*s[1:])
        else: pa.close()
    c.drawPath(pa, P(col, a, stroke=stroke) if stroke else P(col, a))
    return pa


def oval(c, x, y, rx, ry, col, a=1.0, stroke=None):
    c.drawOval(skia.Rect(x - rx, y - ry, x + rx, y + ry), P(col, a, stroke=stroke))


def rect(c, x0, y0, x1, y1, col, a=1.0):
    c.drawRect(skia.Rect(x0, y0, x1, y1), P(col, a))


def checkbox(c, x, y, s=60, state=None, p=1.0, a=1.0):
    rrect(c, x - s / 2, y - s / 2, s, s, 8, 'ink', a * 0.6, stroke=('cream', 4))
    if state == 'check': check(c, x, y, s * 0.7, 'green', a, p)
    elif state == 'cross': cross(c, x, y, s * 0.6, 'red', a, p)


def news(c, x, y, w, lines, a=1.0, rot=0, s=1.0, hl='BREAKING'):
    """Generic newspaper card (no real mastheads)."""
    if a <= 0.003: return
    with at(c, x, y, s, rot):
        h = 150 + 74 * len(lines)
        rrect(c, -w / 2, -h / 2, w, h, 6, (238, 232, 216), a, shadow=True)
        text(c, hl, 0, -h / 2 + 46, 26, 'sans', 800, (120, 110, 90), alpha=a, shadow=False, track=6)
        rect(c, -w / 2 + 30, -h / 2 + 62, w / 2 - 30, -h / 2 + 66, INK, a)
        for i, l in enumerate(lines):
            text(c, l, 0, -h / 2 + 132 + i * 74, 62, 'black', 400, INK, alpha=a, shadow=False, maxw=w * 2)
        for k in range(2):
            rect(c, -w / 2 + 40, h / 2 - 44 + k * 18, w / 2 - 40 - k * 120, h / 2 - 38 + k * 18, INK, a * 0.3)


def soil(c, y0, layers, x0=-400, x1=W + 400, a=1.0, seed=3, t=0):
    """Soil cross-section. layers = [(depth, colour)], from y0 downwards, with wavy borders and speckles."""
    y = y0; r = rng(seed)
    for i, (d, col) in enumerate(layers):
        pts = [(x, y + math.sin(x * 0.006 + i * 2.1) * 12 + math.sin(x * 0.021 + i) * 4) for x in range(int(x0), int(x1) + 40, 40)]
        poly(c, pts + [(x1, y + d + 60), (x0, y + d + 60)], col, a)
        for k in range(int((x1 - x0) * d / 16000)):
            q = r.random(3); oval(c, x0 + q[0] * (x1 - x0), y + 20 + q[1] * d, 3 + q[2] * 8, 2 + q[2] * 5, shade(col, 0.82 if k % 2 else 1.15), a * 0.7)
        y += d


def notes(c, t, x0, y0, x1, y1, n=8, a=1.0, col='amber', speed=0.22):
    """Musical notes drifting from (x0,y0) to (x1,y1) and dying out."""
    for k in range(n):
        u = (t * speed + k / n) % 1
        x = lerp(x0, x1, u) + math.sin(u * 9 + k) * 24; y = lerp(y0, y1, u) - math.sin(u * math.pi) * 90 + math.sin(t * 2 + k) * 8
        al = a * clamp(u * 6) * clamp((1 - u) * 1.6); s = 0.9 + 0.3 * (k % 3)
        oval(c, x, y, 11 * s, 8 * s, col, al); line(c, x + 9 * s, y, x + 9 * s, y - 42 * s, col, al, 4)
        if k % 2: line(c, x + 9 * s, y - 42 * s, x + 26 * s, y - 32 * s, col, al, 6)


_person = person
def person(c, x, y, h=120, color='cream', a=1.0, walk=None, carry=False):
    """lf.person with a natural standing stance instead of a stick when not walking."""
    _person(c, x, y, h, color, a, 0.2 if walk is None else walk, carry)


# ---------------- people / Roanoke-era props ----------------
def folk(c, x, y, h=200, a=1.0, i=0, col=None, walk=None, face=1, kind=None, **k):
    """English settler silhouette; variety by index i."""
    kinds = ['hat', None, 'hood', 'hat', None, 'hood', None]
    return fig(c, x, y, h * (0.9 + 0.05 * ((i * 7) % 4)), col or SIL, a, kind=kind or kinds[i % 7], walk=walk, face=face, **k)


def crowd117(c, cx, by, n=117, a=1.0, col='cream', gone=0.0, cols=26, gap=50, h=88, hl=(), shift=None):
    """Grid crowd of simple people. gone 0..1 removes them one by one. shift(k) -> (dx, dy)."""
    order = rng(17).permutation(n)
    for k in range(n):
        rr_, cc_ = divmod(k, cols)
        x = cx + (cc_ - (cols - 1) / 2) * gap + (rr_ % 2) * gap * 0.4; y = by - (n // cols - rr_) * 74 * h / 88
        if shift: dx, dy = shift(k); x += dx; y += dy
        al = a * clamp(1 - (gone * (n + 8) - order[k]) / 8)
        if al > 0.01:
            person(c, x, y, h * (0.86 + 0.07 * ((k * 5) % 4)), 'amber' if k in hl else col, al)


def galleon(c, x, y, w=420, a=1.0, t=0, dir=1, hull=WOOD, sailc=(236, 226, 200), flag=None, sails=1.0, tilt=0, cross_=None):
    """Three-masted Elizabethan ship; waterline at y."""
    if a <= 0.003: return
    b = math.sin(t * 1.7 + x * 0.01) * w * 0.01
    with at(c, x, y + b, w / 400, tilt + math.sin(t * 1.3) * 1.2):
        c.scale(dir, 1)
        for mx, mh, sw in ((-105, 190, 78), (10, 250, 104), (112, 180, 78)):
            line(c, mx, -30, mx, -mh - 30, WOODD, a, 7)
            for k, (f0, f1, k_) in enumerate(((0.28, 0.62, 1.0), (0.66, 0.93, 0.7))):
                y1 = -30 - mh * f0; y0 = -30 - mh * f1; hw = sw * k_ / 2 * 1.15
                if sails > 0.05:
                    yb = lerp(y0 + 6, y1, sails)
                    cpath(c, [('M', mx - hw, y0), ('L', mx + hw, y0), ('Q', mx + hw + 20, (y0 + yb) / 2, mx + hw * 1.1, yb),
                              ('Q', mx, yb - 10, mx - hw * 1.1 + 6, yb), ('Q', mx - hw + 16, (y0 + yb) / 2, mx - hw, y0), ('Z',)], sailc, a)
                    if cross_ and k == 0:
                        line(c, mx + 4, y0 + 10, mx + 4, yb - 12, cross_, a, 8); line(c, mx - hw * 0.6, (y0 + yb) / 2, mx + hw * 0.7, (y0 + yb) / 2, cross_, a, 8)
                line(c, mx - hw - 4, y0, mx + hw + 4, y0, WOODD, a, 5)
            fl = math.sin(t * 5 + mx) * 5
            poly(c, [(mx, -mh - 30), (mx - 40, -mh - 24 + fl), (mx, -mh - 12)], flag or 'amber', a)
        line(c, 160, -40, 235, -92, WOODD, a, 7)
        cpath(c, [('M', -196, -96), ('L', -120, -88), ('L', -112, -46), ('L', 110, -40), ('L', 118, -66), ('L', 180, -72), ('L', 176, -30),
                  ('Q', 158, 26, 110, 34), ('L', -140, 34), ('Q', -184, 10, -196, -96), ('Z',)], hull, a)
        line(c, -180, -34, 172, -26, 'amber', a * 0.8, 4); line(c, -174, -14, 164, -8, shade(hull, 0.7), a, 4)
        for k in range(7): rect(c, -130 + k * 40, -10 + k * 0.6, -118 + k * 40, 2 + k * 0.6, WOODD, a)


def rowboat(c, x, y, w=300, a=1.0, t=0, n=4, col=WOODD, crew=SIL, row=True, lantern_=False):
    b = math.sin(t * 1.9) * 4
    with at(c, x, y + b, w / 300, math.sin(t * 1.4) * 1.5):
        for k in range(n):
            px = -90 + k * 180 / max(1, n - 1)
            fig(c, px, 16, 120, crew, a, kind='hat' if k % 2 == 0 else None, arm=0.5 + 0.3 * math.sin(t * 2.4 + k) if row else None)
            if row and k % 2 == 0:
                ang = math.sin(t * 2.4) * 0.35
                line(c, px + 20, -30, px + 40 + 90 * math.sin(0.5 + ang), 40 + 20 * math.cos(ang), WOOD, a, 6)
        if lantern_: glow(c, 130, -40, 120, 'amber', 0.7 * a); circle(c, 130, -40, 9, (255, 230, 160), a)
        cpath(c, [('M', -150, -30), ('Q', 0, 0, 150, -34), ('Q', 130, 34, 80, 38), ('L', -90, 38), ('Q', -140, 30, -150, -30), ('Z',)], col, a)
        cpath(c, [('M', -150, -30), ('Q', 0, 0, 150, -34)], shade(col, 1.6), a, 6)


def longhouse(c, x, by, w=260, h=130, a=1.0, col=(150, 118, 76), lit=0.0, t=0):
    """Bark-covered, barrel-roofed coastal Algonquian house."""
    cpath(c, [('M', x - w / 2, by), ('L', x - w / 2, by - h * 0.45), ('Q', x - w / 2, by - h, x - w * 0.2, by - h),
              ('L', x + w * 0.2, by - h), ('Q', x + w / 2, by - h, x + w / 2, by - h * 0.45), ('L', x + w / 2, by), ('Z',)], col, a)
    for k in range(1, 7):
        xx = x - w / 2 + k * w / 7
        line(c, xx, by, xx, by - h * (0.97 if 1 < k < 6 else 0.82), shade(col, 0.72), a, 4)
    for f in (0.3, 0.6): line(c, x - w / 2 + 3, by - h * f, x + w / 2 - 3, by - h * f, shade(col, 0.78), a, 3)
    dc = lerp_col((40, 28, 20), (255, 184, 70), lit)
    cpath(c, [('M', x - w * 0.09, by), ('L', x - w * 0.09, by - h * 0.4), ('Q', x, by - h * 0.62, x + w * 0.09, by - h * 0.4), ('L', x + w * 0.09, by), ('Z',)], dc, a)
    if lit > 0: glow(c, x, by - h * 0.25, w * 0.5, 'amber', 0.45 * lit * a * (0.9 + 0.1 * math.sin(t * 6 + x)))


def cottage(c, x, by, w=200, h=170, a=1.0, col=(120, 92, 64), roof=(160, 130, 80), p=1.0):
    """English timber cottage; p < 1 = partly dismantled (roof goes first)."""
    wh = h * 0.55 * clamp(p * 1.6)
    if wh > 2:
        rect(c, x - w / 2, by - wh, x + w / 2, by, col, a)
        for k in range(5): line(c, x - w / 2 + k * w / 4, by, x - w / 2 + k * w / 4, by - wh, BARKD, a, 7)
        if p > 0.6: rrect(c, x - w * 0.1, by - h * 0.36, w * 0.2, h * 0.36, 3, BARKD, a)
    rp = clamp((p - 0.55) / 0.45)
    if rp > 0:
        poly(c, [(x - w * 0.6, by - wh), (x, by - wh - h * 0.5 * rp), (x + w * 0.6, by - wh)], roof, a * rp)


def tree(c, x, by, h=700, w=90, a=1.0, col=BARK, seed=1, crown=True):
    """Big oak trunk with roots and a dark canopy blob."""
    cpath(c, [('M', x - w * 0.95, by), ('Q', x - w * 0.5, by - h * 0.08, x - w * 0.45, by - h * 0.3), ('L', x - w * 0.36, by - h), ('L', x + w * 0.36, by - h),
              ('L', x + w * 0.45, by - h * 0.3), ('Q', x + w * 0.5, by - h * 0.08, x + w * 1.0, by), ('Z',)], col, a)
    r = rng(seed)
    for k in range(12):
        q = r.random(3); xx = x + (q[0] - 0.5) * w * 0.7; y0 = by - 30 - q[1] * h * 0.8
        line(c, xx, y0, xx + (q[2] - 0.5) * 8, y0 - 40 - 60 * q[2], shade(col, 0.7), a, 5)
    if crown:
        for k in range(9):
            q = r.random(3); circle(c, x + (k - 4) * h * 0.12, by - h - q[1] * h * 0.22 + abs(k - 4) * h * 0.03, h * (0.15 + 0.07 * q[2]), TREE if k % 2 else TREE2, a)


def carved(c, s, x, y, size, p=1.0, a=1.0, col='amber', vertical=False, glow_=0.6, t=0, gap=1.02):
    """Letters carved in wood: dark groove, amber glow. p reveals letter by letter. x,y = first letter centre baseline."""
    f = font('serif', size, 400); n = len(s); xx = x
    if not vertical: xx = x - sum(tw(ch, f) + size * 0.08 for ch in s) / 2
    for k, ch in enumerate(s):
        q = clamp(p * n - k); w_ = tw(ch, f)
        lx, ly = (x - w_ / 2, y + k * size * gap) if vertical else (xx, y)
        if q > 0:
            if glow_: glow(c, lx + w_ / 2, ly - size * 0.35, size * 0.95, col, glow_ * a * q * (0.75 + 0.25 * math.sin(t * 2.2 + k)))
            c.drawString(ch, lx, ly + size * 0.02, f, P((46, 24, 10), a * q, stroke=size * 0.13)); c.drawString(ch, lx, ly, f, P(lerp_col((60, 38, 22), PAL[col] if isinstance(col, str) else col, q), a * q))
            if q < 1:
                r = rng(k + 5)
                for j in range(8):
                    z = r.random(2); u = q
                    circle(c, lx + w_ / 2 + (z[0] - 0.5) * size * 2 * u, ly - size * 0.3 + z[1] * size * 1.4 * u, 4 * (1 - u) + 1, PALE, a * (1 - u))
        xx += w_ + size * 0.08


def thepost(c, x, by, h=700, w=150, a=1.0, p=1.0, t=0, word='CROATOAN', size=None, glow_=0.6, col='amber'):
    """The palisade post with its bark stripped and the word carved down it."""
    rrect(c, x - w / 2, by - h, w, h + 20, 14, BARK, a)
    poly(c, [(x - w / 2, by - h + 10), (x - w * 0.1, by - h - w * 0.35), (x + w / 2, by - h + 10)], shade(BARK, 1.15), a)
    r = rng(8)
    for k in range(14):
        q = r.random(3); yy = by - q[1] * h; line(c, x + (q[0] - 0.5) * w * 0.9, yy, x + (q[0] - 0.5) * w * 0.9, yy - 50, BARKD, a, 5)
    y0, y1 = by - h * 0.95, by - h * 0.16
    cpath(c, [('M', x - w * 0.34, y0 + 14), ('Q', x, y0 - 16, x + w * 0.34, y0 + 10), ('L', x + w * 0.37, y1), ('Q', x + 4, y1 + 24, x - w * 0.36, y1 - 6), ('Z',)], PALE, a)
    for k in range(4): line(c, x - w * 0.24 + k * w * 0.16, y0 + 30, x - w * 0.22 + k * w * 0.155, y1 - 16, shade(PALE, 0.88), a, 2)
    n = len(word); sz = size or min(w * 0.66, (y1 - y0 - 40) / n * 1.18)
    carved(c, word, x, y0 + sz * 0.98, sz, p, a, col, True, glow_, t, gap=(y1 - y0 - sz * 0.35) / n / sz)


def palisade(c, x0, x1, by, h=360, a=1.0, col=BARK, seed=2, p=1.0, w=42):
    r = rng(seed); n = int((x1 - x0) / w)
    for k in range(n):
        q = r.random(2); hh = h * (0.9 + 0.16 * q[0]) * ease_out(clamp(p * n * 0.25 - k * 0.2 + 0.2) if p < 1 else 1)
        if hh < 3: continue
        x = x0 + k * w; cc = shade(col, 0.85 + 0.3 * q[1])
        rect(c, x + 1, by - hh, x + w - 1, by, cc, a); poly(c, [(x + 1, by - hh), (x + w / 2, by - hh - 26), (x + w - 1, by - hh)], shade(cc, 1.12), a)
        line(c, x + w * 0.7, by - 4, x + w * 0.7, by - hh + 6, shade(cc, 0.72), a, 4)


def grass(c, x0, x1, y, t, n=60, h=46, a=1.0, col=(54, 96, 70), seed=6):
    r = rng(seed).random((n, 3))
    for q in r:
        x = lerp(x0, x1, q[0]); hh = h * (0.5 + 0.8 * q[1]); sw = math.sin(t * 1.6 + x * 0.01) * hh * 0.22
        line(c, x, y + q[2] * 14, x + sw + (q[2] - 0.5) * 14, y - hh, shade(col, 0.8 + 0.5 * q[2]), a, 4)


def woods(c, y, t=0, a=1.0, cols=((10, 40, 42), (8, 30, 34), (6, 22, 26)), x0=-300, x1=W + 300, h=300, seed=3, firelight=0.0, fx=1300):
    """Layered dark coastal treeline with an optional fire glowing between the trunks."""
    for L, col in enumerate(cols):
        r = rng(seed + L); yy = y + L * 26
        if L == 1 and firelight > 0:
            fl = 0.85 + 0.15 * math.sin(t * 7) * math.sin(t * 2.3)
            glow(c, fx, yy - 60, 520, FIRE, 0.55 * a * firelight * fl); glow(c, fx, yy - 40, 180, 'amber', 0.9 * a * firelight * fl)
        x = x0
        while x < x1:
            q = r.random(3); ww = 90 + 110 * q[0]; hh = h * (0.6 + 0.5 * q[1]) * (1 - L * 0.14)
            rect(c, x + ww * 0.44, yy - hh * 0.6, x + ww * 0.56, yy, shade(col, 0.8), a)
            for j in range(4): circle(c, x + ww * (0.2 + 0.2 * j), yy - hh * (0.72 + 0.16 * math.sin(j * 2 + q[2] * 6)), ww * 0.36, col, a)
            x += ww * 0.72
        rect(c, x0, yy - 34, x1, yy + 120, col, a)


def chest(c, x, by, w=200, a=1.0, open_=0.0, col=WOOD, broken=False, rot=0):
    with at(c, x, by, w / 200, rot):
        if open_ > 0:
            poly(c, [(-100, -80), (100, -80), (86, -80 - 60 * open_), (-86, -80 - 60 * open_)], shade(col, 0.6), a); rect(c, -94, -84, 94, -70, (20, 14, 10), a)
        rrect(c, -100, -80, 200, 80, 6, col, a)
        if open_ <= 0: cpath(c, [('M', -100, -78), ('Q', -100, -124, 0, -124), ('Q', 100, -124, 100, -78), ('Z',)], shade(col, 1.12), a)
        for k in (-66, 66): rect(c, k - 8, -80 if open_ > 0 else -112, k + 8, 0, (60, 60, 62), a)
        rrect(c, -14, -72, 28, 32, 4, GOLDC, a)
        if broken: crack(c, 5, (-60, -76), (40, -4), 1, (20, 14, 10), 5, a, 1)


def feather_arrow(c, x, y, L=300, ang=0, a=1.0, col='cream'):
    with at(c, x, y, 1, ang):
        line(c, -L, 0, 0, 0, (170, 130, 84), a, 7); poly(c, [(0, -13), (34, 0), (0, 13)], (90, 96, 100), a)
        for s in (-1, 1): poly(c, [(-L, 0), (-L - 26, s * 20), (-L + 40, s * 20), (-L + 62, 0)], col, a)


def dare_stone(c, x, y, s=1.0, a=1.0, p=1.0, back_=False, seed=4, col=(118, 118, 112), letters=True, rot=0):
    """Rough carved slab (original scribble lines, not a copy of the real inscription)."""
    with at(c, x, y, s, rot):
        pts = [(-190, -150), (-60, -196), (110, -180), (206, -90), (214, 60), (150, 170), (-10, 196), (-160, 160), (-220, 40)]
        if back_: pts = [(-px, py) for px, py in pts]
        poly(c, [(px + 14, py + 22) for px, py in pts], 'black', a * 0.35); poly(c, pts, col, a)
        r = rng(seed)
        for k in range(60):
            q = r.random(3); xx = (q[0] - 0.5) * 340; yy = (q[1] - 0.5) * 300; circle(c, xx, yy, 2 + 5 * q[2], shade(col, 0.85 if k % 2 else 1.12), a * 0.6)
        if letters:
            for i in range(8):
                yy = -120 + i * 34; w_ = 260 - abs(i - 3.5) * 18; q = clamp(p * 8 - i); xx = -w_ / 2
                while xx < -w_ / 2 + w_ * q:
                    L = 14 + r.random() * 26
                    polyline(c, [(xx, yy + 6), (xx + L * 0.3, yy - 8), (xx + L * 0.6, yy + 7), (xx + L, yy - 5)], (52, 52, 50), a, 4); xx += L + 10


def ring3d(c, x, y, r=110, t=0, a=1.0, col=GOLDC, lion=1.0):
    k = 0.35 + 0.65 * abs(math.cos(t * 0.7))
    with at(c, x, y, 1):
        oval(c, 0, 40, r * k, r, col, a, r * 0.24); oval(c, 0, 40, r * k * 0.98, r * 0.98, shade(col, 1.25), a * 0.6, r * 0.05)
        rrect(c, -r * 0.62 * max(k, 0.5), -r * 0.96, r * 1.24 * max(k, 0.5), r * 0.72, r * 0.2, shade(col, 1.08), a, stroke=(shade(col, 0.7), 4))
        if lion > 0:
            q = max(k, 0.5); d = shade(col, 0.5)
            with at(c, 0, -r * 0.58, r / 110 * q, 0, r / 110):
                for j in range(10):
                    an = j * math.pi / 5; circle(c, 34 + math.cos(an) * 13, -8 + math.sin(an) * 13, 7, d, a * lion)
                circle(c, 34, -8, 11, shade(col, 0.8), a * lion)
                cpath(c, [('M', 26, -4), ('L', -30, -8), ('Q', -40, 4, -34, 24), ('L', -26, 24), ('L', -22, 8), ('L', 12, 8), ('L', 14, 24), ('L', 24, 24), ('Z',)], d, a * lion)
                cpath(c, [('M', -32, -4), ('Q', -54, -14, -46, -28)], d, a * lion, 5)


def rapier(c, x, y, L=520, ang=0, a=1.0, broken=0.45, ghost=0.35):
    with at(c, x, y, 1, ang):
        line(c, 0, 0, L, 0, SILVER, a * ghost, 6, dash=[14, 12]) if broken < 1 else None
        poly(c, [(0, -8), (L * broken, -7), (L * broken + 16, 2), (L * broken, 8), (0, 8)], (150, 128, 104), a)
        cpath(c, [('M', 4, -52), ('Q', 40, 0, 4, 52)], (170, 140, 90), a, 10); cpath(c, [('M', 0, 40), ('Q', -70, 84, -112, 14)], (170, 140, 90), a, 9)
        rrect(c, -104, -10, 104, 20, 8, (86, 64, 48), a); circle(c, -118, 0, 20, (170, 140, 90), a)


def anvil(c, x, by, s=1.0, a=1.0, col=(62, 70, 76)):
    with at(c, x, by, s):
        cpath(c, [('M', -150, -150), ('L', 120, -150), ('L', 120, -108), ('Q', 50, -100, 46, -64), ('L', 78, -14), ('L', 78, 0), ('L', -78, 0),
                  ('L', -78, -14), ('L', -46, -64), ('Q', -50, -104, -150, -132), ('Z',)], col, a)
        rect(c, -150, -152, 120, -140, shade(col, 1.4), a)


def flakes(c, x, y, w, h, n=60, a=1.0, seed=2, t=0, col=(52, 58, 64)):
    r = rng(seed).random((n, 4))
    for k, q in enumerate(r):
        u = (q[0] - 0.5) * 2; yy = y - (1 - abs(u)) * h * q[1]
        with at(c, x + u * w / 2, yy, 1, q[2] * 180):
            poly(c, [(-7, -2), (2, -6), (9, 1), (0, 5)], col, a)
            gl = max(0, math.sin(t * 3 + k * 1.7)) ** 6
            if gl > 0.05: circle(c, 0, 0, 4, 'cream', a * gl)


# ---------------- Carolina coast map ----------------
OBX = [(-75.99, 36.92), (-75.93, 36.7), (-75.85, 36.45), (-75.77, 36.22), (-75.66, 36.0), (-75.56, 35.83), (-75.48, 35.65), (-75.47, 35.45),
       (-75.51, 35.26), (-75.6, 35.21), (-75.78, 35.19), (-75.98, 35.09), (-76.15, 34.98), (-76.34, 34.84), (-76.53, 34.6)]
MAIN = [(-80, 38.6), (-76.45, 38.6), (-76.4, 38.0), (-76.3, 37.7), (-76.33, 37.3), (-76.3, 37.02), (-76.1, 36.93), (-76.02, 36.9), (-76.02, 36.6), (-75.96, 36.4), (-75.88, 36.25),
        (-75.81, 36.12), (-75.92, 36.16), (-76.05, 36.15), (-76.2, 36.12), (-76.4, 36.08), (-76.6, 36.05), (-76.68, 36.12), (-76.72, 36.25), (-76.84, 36.42), (-76.88, 36.42),
        (-76.76, 36.22), (-76.72, 36.06), (-76.75, 35.97), (-76.7, 35.93), (-76.5, 35.94), (-76.35, 35.96), (-76.2, 35.98), (-76.05, 35.97), (-76.03, 35.8), (-75.98, 35.96),
        (-75.86, 35.97), (-75.76, 35.88), (-75.75, 35.7), (-75.78, 35.55), (-75.95, 35.5), (-76.05, 35.35), (-76.3, 35.34), (-76.5, 35.36), (-76.75, 35.46), (-76.95, 35.47),
        (-76.7, 35.38), (-76.5, 35.28), (-76.48, 35.12), (-76.65, 35.0), (-76.95, 35.08), (-76.75, 34.93), (-76.45, 34.97), (-76.35, 34.88), (-76.5, 34.72), (-77.0, 34.66), (-77.5, 34.42), (-78.0, 33.9), (-80, 33.4)]
EASTERN = [(-76.05, 38.6), (-75.95, 38.0), (-75.98, 37.4), (-75.97, 37.15), (-75.85, 37.2), (-75.6, 37.6), (-75.3, 38.0), (-75.05, 38.6)]
ROAN = [(-75.72, 35.945), (-75.68, 35.94), (-75.63, 35.87), (-75.60, 35.80), (-75.64, 35.80), (-75.69, 35.86)]
CROA = [(-75.505, 35.30), (-75.5, 35.24), (-75.6, 35.195), (-75.78, 35.175), (-76.0, 35.07), (-76.02, 35.095), (-75.8, 35.215), (-75.62, 35.24), (-75.54, 35.30)]
P_ROAN, P_CROA, P_X, P_CHES = (-75.66, 35.88), (-75.74, 35.2), (-76.765, 36.0), (-76.15, 37.1)


def ncmap(c, lon0, lat0, s, a=1.0, t=0, sea_=(12, 58, 70), land=(52, 112, 96), croa=0.0, roan=0.0, dim=0.0, waves=True, old=False, clear=True):
    """Outer Banks map centred on (lon0, lat0), s px per degree of latitude. Returns G(lon, lat) -> screen."""
    if old: sea_, land = (222, 200, 152), (196, 160, 104)
    sea_ = lerp_col(sea_, (26, 40, 44), dim); land = lerp_col(land, (60, 74, 72), dim); edge = shade(land, 0.55 if old else 1.3)
    if clear: full(c, sea_, a)
    k = math.cos(math.radians(35.9))
    G = lambda lon, lat: (W / 2 + (lon - lon0) * k * s, H / 2 - (lat - lat0) * s)
    if waves:
        r = rng(12).random((60, 2))
        for i, q in enumerate(r):
            x, y = G(-75.6 + q[0] * 4 - 0.6, 33.8 + q[1] * 4.6); d = math.sin(t * 0.8 + i) * 8
            if x > -50 and y > -50 and x < W + 50 and y < H + 50:
                cpath(c, [('M', x - 20 + d, y), ('Q', x - 10 + d, y - 9, x + d, y), ('Q', x + 10 + d, y + 9, x + 20 + d, y)], 'cream' if not old else (120, 90, 50), a * 0.16, 3)
    for shp in (MAIN, EASTERN):
        pts = [G(*q) for q in shp]; poly(c, pts, land, a); c.drawPath(path(pts), P(edge, a * 0.8, stroke=3))
    ob = [G(*q) for q in OBX]
    c.drawPath(path(ob, close=False), P(lerp_col(SAND1, (120, 120, 110), dim) if not old else (170, 130, 80), a, stroke=max(6, s * 0.032)))
    for q in ((-75.53, 35.78), (-76.0, 35.075), (-75.56, 35.84)): circle(c, *G(*q), max(3, s * 0.018), sea_, a)
    pr = [G(*q) for q in ROAN]; poly(c, pr, lerp_col(land, PAL['amber'], roan), a, stroke=(lerp_col(edge, (255, 236, 190), roan), 3))
    if croa > 0:
        pc = [G(*q) for q in CROA]
        x, y = G(*P_CROA); glow(c, x, y, s * 0.42, 'amber', 0.45 * croa * a * (0.85 + 0.15 * math.sin(t * 2.5))); poly(c, pc, 'amber', a * croa, stroke=((255, 240, 200), 3))
    return G


def maparrow(c, p0, p1, p, col='amber', a=1.0, w=12, lift=0.18, dash=None, head=40):
    if p <= 0: return
    pts = arc_pts(p0, p1, lift); tip = polyline(c, pts, col, a, w, p, dash=dash); q = mover(pts, max(0, p - 0.05))
    an = math.atan2(tip[1] - q[1], tip[0] - q[0])
    poly(c, [(tip[0] + math.cos(an) * head * 0.7, tip[1] + math.sin(an) * head * 0.7), (tip[0] + math.cos(an + 2.4) * head * 0.7, tip[1] + math.sin(an + 2.4) * head * 0.7),
             (tip[0] + math.cos(an - 2.4) * head * 0.7, tip[1] + math.sin(an - 2.4) * head * 0.7)], col, a)
    return tip


def boatpath(pts, p):
    """Point and heading sign along a path (for ship icons)."""
    a, b = mover(pts, clamp(p)), mover(pts, clamp(p + 0.02)); return a, (1 if b[0] >= a[0] else -1)


def end_outro(c, t, dur, prop=None):
    a = fade_io(t, dur, 0.5, 0.8)
    text(c, 'The Eureka Archive', W / 2, 200, 84, 'serif', 400, 'amber', alpha=a)
    text(c, 'More mysteries, decoded with evidence', W / 2, 270, 38, 'sans', 600, 'muted', alpha=a)
    for k in range(2):
        rrect(c, 250 + k * 760, 400, 660, 372, 20, 'panel2', a * 0.5, stroke=('amber', 3))
    circle(c, W / 2, 920, 70, 'amber', a * 0.25, stroke=3)
    if prop:
        for k in range(6): prop(c, 160 + k * 320 + math.sin(t * 0.5 + k) * 20, 1030, k, t, a * 0.22)


def thumb_text(c, lines, x=44, y=150, size=132, gap=140, stroke=16):
    f = font('black', size, 400)
    for k, (s, col) in enumerate(lines):
        yy = y + k * gap
        c.drawString(s, x + 7, yy + 9, f, P('black', 0.7, blur=8)); c.drawString(s, x, yy, f, P('black', 1, stroke=stroke)); c.drawString(s, x, yy, f, P(col))
