"""The Eureka Archive long-form animation engine (1920x1080, 30 fps, skia).

Every visual is a function  fn(c, t, dur, ctx)  that draws one beat on skia canvas `c`:
  t   = seconds since the beat started, dur = beat length in seconds,
  ctx = dict with 'beat' (script entry), 'i' (beat index), 'chapter', 'T' (global time).
Draw in a 1920x1080 coordinate space. The background is already painted when your function runs.
See README.md for the component list and conventions.
"""
import math, os, functools
import numpy as np
import skia

W, H, FPS = 1920, 1080, 30
HERE = os.path.dirname(os.path.abspath(__file__))
GF = '/usr/share/fonts/truetype/google-fonts/ofl'

# ---------------- palette ----------------
PAL = dict(
    bg=(15, 59, 58), bg2=(8, 34, 34), panel=(22, 75, 73), panel2=(30, 92, 89),
    amber=(255, 182, 39), gold=(232, 160, 30), cream=(245, 236, 216), paper=(232, 219, 190),
    text=(236, 243, 241), muted=(160, 197, 194), ink=(10, 28, 28), red=(233, 94, 72),
    blue=(110, 178, 222), green=(126, 201, 140), sand=(222, 186, 128), stone=(196, 170, 128),
    sky=(28, 84, 96), night=(6, 22, 30), white=(255, 255, 255), black=(0, 0, 0))


def C(c, a=1.0):
    if isinstance(c, str):
        c = PAL[c]
    return skia.Color(int(c[0]), int(c[1]), int(c[2]), int(max(0, min(1, a)) * (c[3] if len(c) > 3 else 255)))


def P(color='text', a=1.0, stroke=None, cap='round', join='round', blur=0, aa=True):
    p = skia.Paint(AntiAlias=aa)
    p.setColor(C(color, a))
    if stroke:
        p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(stroke)
        p.setStrokeCap({'round': skia.Paint.kRound_Cap, 'butt': skia.Paint.kButt_Cap, 'square': skia.Paint.kSquare_Cap}[cap])
        p.setStrokeJoin({'round': skia.Paint.kRound_Join, 'miter': skia.Paint.kMiter_Join, 'bevel': skia.Paint.kBevel_Join}[join])
    if blur:
        p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
    return p


# ---------------- easing / timing ----------------
def clamp(x, a=0.0, b=1.0):
    return a if x < a else b if x > b else x

def lerp(a, b, p):
    return a + (b - a) * p

def smooth(p):
    p = clamp(p); return p * p * (3 - 2 * p)

def ease_out(p):
    p = clamp(p); return 1 - (1 - p) ** 3

def ease_in(p):
    p = clamp(p); return p ** 3

def ease_io(p):
    p = clamp(p); return 4 * p ** 3 if p < 0.5 else 1 - (-2 * p + 2) ** 3 / 2

def back(p, s=1.6):
    p = clamp(p); return 1 + (s + 1) * (p - 1) ** 3 + s * (p - 1) ** 2

def prog(t, start, length=0.6, fn=ease_out):
    """0..1 progress of an animation that starts at `start` seconds and lasts `length`."""
    return fn((t - start) / length) if length > 0 else float(t >= start)

def fade_io(t, dur, fin=0.35, fout=0.35):
    """Alpha that fades in at the start of the beat and out at the end."""
    return clamp(min(t / fin if fin else 1, (dur - t) / fout if fout else 1))

def stagger(t, i, start=0.2, gap=0.12, length=0.5, fn=ease_out):
    return prog(t, start + i * gap, length, fn)


# ---------------- fonts & text ----------------
_tf = {}
def typeface(name='sans', weight=700):
    key = (name, weight)
    if key in _tf:
        return _tf[key]
    wname = {300: 'Light', 400: 'Regular', 500: 'Medium', 600: 'SemiBold', 700: 'Bold', 800: 'ExtraBold', 900: 'Black'}
    wn = wname.get(min(wname, key=lambda k: abs(k - weight)))
    files = {
        'sans': f'{GF}/firasans/FiraSans-{wn}.ttf',
        'sansi': f'{GF}/firasans/FiraSans-{wn}Italic.ttf' if wn != 'Regular' else f'{GF}/firasans/FiraSans-Italic.ttf',
        'serif': os.path.join(HERE, 'fonts', 'DMSerifDisplay-Regular.ttf'),
        'mono': f'{GF}/anonymouspro/AnonymousPro-' + ('Bold' if weight >= 600 else 'Regular') + '.ttf',
        'hand': f'{GF}/crimsontext/CrimsonText-' + ('Bold' if weight >= 700 else 'SemiBold' if weight >= 600 else 'Regular') + '.ttf',
        'black': f'{GF}/archivoblack/ArchivoBlack-Regular.ttf',
    }
    files['body'] = files['sans']
    tf = skia.Typeface.MakeFromFile(files[name])
    if tf is None:
        raise FileNotFoundError(files[name])
    _tf[key] = tf
    return tf

@functools.lru_cache(maxsize=4096)
def _font(name, weight, size):
    f = skia.Font(typeface(name, weight), size)
    f.setSubpixel(True); f.setEdging(skia.Font.Edging.kAntiAlias)
    return f

def font(name='sans', size=48, weight=700):
    return _font(name, weight, int(round(size)))

def measure(s, f):
    return f.measureText(s)

def _tokens(s):
    """'normal *accent words* normal' -> [(word, accent)]"""
    out, acc = [], False
    for w in s.split(' '):
        if not w:
            continue
        a = acc
        if w.startswith('*'):
            a = acc = True; w = w[1:]
        if w.endswith('*'):
            w = w[:-1]; out.append((w, True)); acc = False; continue
        out.append((w, a))
    return out

def wrap(s, f, maxw):
    lines = []
    for para in s.split('\n'):
        cur = []
        for tok in _tokens(para):
            test = cur + [tok]
            if cur and measure(' '.join(w for w, _ in test), f) > maxw:
                lines.append(cur); cur = [tok]
            else:
                cur = test
        lines.append(cur)
    return lines

def text(c, s, x, y, size=56, name='sans', weight=700, color='text', accent='amber', align='center',
         alpha=1.0, maxw=1500, lh=1.18, shadow=True, reveal=None, upper=False, track=0):
    """Draw (wrapped) text. y is the baseline of the first line. '*word*' renders in the accent colour.
    reveal = 0..1 progress for a word-by-word reveal. Returns the total height used."""
    if alpha <= 0.003:
        return 0
    if upper:
        s = s.upper()
    f = font(name, size, weight)
    lines = wrap(s, f, maxw)
    nwords = sum(len(l) for l in lines) or 1
    sp = measure(' ', f)
    k = 0
    for li, line in enumerate(lines):
        widths = [measure(w, f) + track * len(w) for w, _ in line]
        lw = sum(widths) + sp * max(0, len(line) - 1)
        xx = x - lw / 2 if align == 'center' else x - lw if align == 'right' else x
        yy = y + li * size * lh
        for (w, acc), ww in zip(line, widths):
            a = alpha
            dy = 0
            if reveal is not None:
                pw = clamp(reveal * (nwords + 2) - k)
                a *= pw; dy = (1 - ease_out(pw)) * size * 0.35
            if a > 0.003:
                if shadow:
                    c.drawString(w, xx + size * 0.03, yy + dy + size * 0.05, f, P('black', a * 0.45, blur=size * 0.06))
                if track:
                    cx_ = xx
                    for ch in w:
                        c.drawString(ch, cx_, yy + dy, f, P(accent if acc else color, a)); cx_ += measure(ch, f) + track
                else:
                    c.drawString(w, xx, yy + dy, f, P(accent if acc else color, a))
            xx += ww + sp; k += 1
    return len(lines) * size * lh

def text_height(s, size=56, name='sans', weight=700, maxw=1500, lh=1.18):
    return len(wrap(s, font(name, size, weight), maxw)) * size * lh


# ---------------- background ----------------
_rng = np.random.default_rng(7)
_grain = None
_dust = _rng.random((70, 4))

_bg_cache = {}

def _grain_imgs():
    """Six full-size, mostly transparent noise frames (light and dark specks), pre-multiplied for a cheap src-over draw."""
    global _grain
    if _grain is None:
        _grain = []
        for _ in range(6):
            n = _rng.normal(0, 1, (H, W))
            a = (np.abs(n) * 5.5).clip(0, 22).astype(np.uint8)          # alpha up to ~9%
            v = np.where(n > 0, a, 0).astype(np.uint8)                   # light specks: premultiplied white
            rgba = np.dstack([v, v, v, a])
            img = skia.Image.fromarray(np.ascontiguousarray(rgba), colorType=skia.kRGBA_8888_ColorType,
                                       alphaType=skia.kPremul_AlphaType)
            _grain.append(img)
    return _grain

def background(c, T, style='teal', dust=True):
    """Gradient + vignette + floating dust. style: teal | night | paper | sand | red | dark"""
    top, bot = {
        'teal': (PAL['panel'], PAL['bg2']), 'night': ((18, 40, 58), PAL['night']), 'paper': ((240, 228, 200), (205, 186, 150)),
        'sand': ((236, 200, 140), (170, 120, 70)), 'red': ((90, 30, 28), (30, 10, 10)), 'dark': ((24, 30, 32), (6, 8, 10)),
        'snow': ((70, 98, 120), (20, 32, 44)), 'sky': ((120, 180, 205), (232, 206, 160)),
    }[style]
    k = 0  # static grain: per-frame noise makes files ~13x bigger
    img = _bg_cache.get((style, k))
    if img is None:
        img = _bg_cache[(style, k)] = _compose_bg(top, bot, k)
    c.drawImage(img, 0, 0)
    if dust and style not in ('paper', 'sky'):
        for i, (x, y, s, sp) in enumerate(_dust):
            xx = (x * W + T * (8 + sp * 14)) % W
            yy = (y * H - T * (5 + sp * 9) + 30 * math.sin(T * 0.3 + i)) % H
            c.drawCircle(xx, yy, 1.2 + s * 2.4, P('amber' if i % 5 == 0 else 'cream', 0.06 + 0.10 * s, blur=1.5))

def finish(c, T, grain=False, vignette=False):
    """Vignette and grain are baked into background() (opaque blits are ~10x cheaper than translucent overlays).
    Pass grain/vignette=True to also overlay them on top of the content (slower)."""
    if vignette:
        img = _bg_cache.get('_vignette')
        if img is None:
            s = skia.Surface(W, H); cc = s.getCanvas(); cc.clear(skia.ColorTRANSPARENT)
            p = skia.Paint()
            p.setShader(skia.GradientShader.MakeRadial((W / 2, H / 2), W * 0.72, [C('black', 0), C('black', 0), C('black', 0.55)], [0, 0.55, 1]))
            cc.drawRect(skia.Rect(0, 0, W, H), p)
            img = _bg_cache['_vignette'] = s.makeImageSnapshot()
        c.drawImage(img, 0, 0)
    if grain:
        c.drawImage(_grain_imgs()[int(T * FPS) % 6], 0, 0)


def _compose_bg(top, bot, k):
    """Opaque background: radial gradient * vignette + film grain (variant k), as an RGBA image."""
    arr = np.zeros((H, W, 4), np.uint8)
    s = skia.Surface(arr, colorType=skia.kRGBA_8888_ColorType); cc = s.getCanvas()
    p = skia.Paint()
    p.setShader(skia.GradientShader.MakeRadial((W * 0.5, H * 0.38), W * 0.75, [C(top), C(bot)]))
    cc.drawRect(skia.Rect(0, 0, W, H), p); cc.flush()
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.sqrt(((xx - W / 2) / (W * 0.72)) ** 2 + ((yy - H / 2) / (W * 0.72)) ** 2)
    vig = 1 - 0.55 * np.clip((d - 0.55) / 0.45, 0, 1) ** 1.6
    rng = np.random.default_rng(100 + k)
    g = rng.normal(0, 4.5, (H, W)).astype(np.float32)
    rgb = arr[..., :3].astype(np.float32) * vig[..., None] + g[..., None]
    arr[..., :3] = rgb.clip(0, 255).astype(np.uint8); arr[..., 3] = 255
    return skia.Image.fromarray(np.ascontiguousarray(arr), colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kOpaque_AlphaType)


class cam:
    """Slow camera move for a beat:  with cam(c, t, dur, zoom=(1, 1.08), pan=((0,0),(-40,10))): ...
    pan is in screen pixels; the move eases across the whole beat (keeps every shot alive)."""
    def __init__(self, c, t, dur, zoom=(1.0, 1.06), pan=((0, 0), (0, 0)), center=(W / 2, H / 2), fn=smooth):
        self.c = c; p = fn(t / max(dur, 0.01))
        self.z = lerp(zoom[0], zoom[1], p)
        self.dx = lerp(pan[0][0], pan[1][0], p); self.dy = lerp(pan[0][1], pan[1][1], p)
        self.cx, self.cy = center
    def __enter__(self):
        c = self.c; c.save()
        c.translate(self.cx + self.dx, self.cy + self.dy); c.scale(self.z, self.z); c.translate(-self.cx, -self.cy)
        return self
    def __exit__(self, *a):
        self.c.restore()


# ---------------- shapes ----------------
def path(points, close=True):
    pa = skia.Path()
    if not points:
        return pa
    pa.moveTo(*points[0])
    for q in points[1:]:
        pa.lineTo(*q)
    if close:
        pa.close()
    return pa

def poly(c, points, color='amber', a=1.0, stroke=None, fill=True):
    pa = path(points, close=True)
    if fill:
        c.drawPath(pa, P(color, a))
    if stroke:
        c.drawPath(pa, P(stroke[0], a, stroke=stroke[1]))

def rrect(c, x, y, w, h, r=18, color='panel', a=1.0, stroke=None, shadow=False):
    rr = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, w, h), r, r)
    if shadow:
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x + 8, y + 14, w, h), r, r), P('black', a * 0.35, blur=18))
    if color:
        c.drawRRect(rr, P(color, a))
    if stroke:
        c.drawRRect(rr, P(stroke[0], a, stroke=stroke[1]))

def line(c, x1, y1, x2, y2, color='text', a=1.0, w=4, p=1.0, dash=None):
    """Line drawn from (x1,y1) towards (x2,y2) up to progress p."""
    if p <= 0:
        return
    pt = P(color, a, stroke=w)
    if dash:
        pt.setPathEffect(skia.DashPathEffect.Make(dash, 0))
    c.drawLine(x1, y1, lerp(x1, x2, p), lerp(y1, y2, p), pt)

def polyline(c, pts, color='amber', a=1.0, w=5, p=1.0, dash=None):
    """Draw a polyline progressively (p = 0..1 of its length). Returns the tip point."""
    if p <= 0 or len(pts) < 2:
        return pts[0] if pts else None
    seg = [math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
    total = sum(seg) * clamp(p); acc = 0; out = [pts[0]]
    for i, L in enumerate(seg):
        if acc + L >= total:
            f = (total - acc) / L if L else 0
            out.append((lerp(pts[i][0], pts[i + 1][0], f), lerp(pts[i][1], pts[i + 1][1], f))); break
        out.append(pts[i + 1]); acc += L
    pt = P(color, a, stroke=w)
    if dash:
        pt.setPathEffect(skia.DashPathEffect.Make(dash, 0))
    c.drawPath(path(out, close=False), pt)
    return out[-1]

def arrow(c, x1, y1, x2, y2, color='amber', a=1.0, w=6, p=1.0, head=22):
    if p <= 0:
        return
    ex, ey = lerp(x1, x2, p), lerp(y1, y2, p)
    c.drawLine(x1, y1, ex, ey, P(color, a, stroke=w))
    ang = math.atan2(ey - y1, ex - x1)
    poly(c, [(ex + math.cos(ang) * head * 0.4, ey + math.sin(ang) * head * 0.4),
             (ex + math.cos(ang + 2.5) * head, ey + math.sin(ang + 2.5) * head),
             (ex + math.cos(ang - 2.5) * head, ey + math.sin(ang - 2.5) * head)], color, a)

def circle(c, x, y, r, color='amber', a=1.0, stroke=None):
    c.drawCircle(x, y, r, P(color, a, stroke=stroke))

def glow(c, x, y, r, color='amber', a=0.5):
    p = skia.Paint(AntiAlias=True)
    p.setShader(skia.GradientShader.MakeRadial((x, y), max(r, 1), [C(color, a), C(color, 0)]))
    c.drawCircle(x, y, r, p)

def pulse_ring(c, x, y, t, color='amber', r0=20, r1=90, period=1.6, w=4):
    for k in range(2):
        ph = ((t / period) + k * 0.5) % 1
        circle(c, x, y, lerp(r0, r1, ph), color, (1 - ph) * 0.8, stroke=w)


# ---------------- props ----------------
def person(c, x, y, h=120, color='cream', a=1.0, walk=None, carry=False):
    """Simple silhouette standing on (x, y). walk = time in seconds to animate legs."""
    hr = h * 0.11; body = h * 0.38; leg = h * 0.42
    sw = math.sin(walk * 6) * 0.35 if walk is not None else 0
    pw = P(color, a, stroke=h * 0.075)
    hip = (x, y - leg); neck = (x, y - leg - body)
    c.drawLine(*hip, x + math.sin(sw) * leg, y, pw); c.drawLine(*hip, x - math.sin(sw) * leg, y, pw)
    c.drawLine(*hip, *neck, pw)
    if carry:
        c.drawLine(neck[0], neck[1] + body * 0.2, x + h * 0.22, neck[1] - h * 0.05, pw)
        c.drawLine(neck[0], neck[1] + body * 0.2, x - h * 0.1, neck[1] - h * 0.08, pw)
    else:
        c.drawLine(neck[0], neck[1] + body * 0.2, x + math.sin(-sw) * h * 0.25, neck[1] + body * 0.85, pw)
        c.drawLine(neck[0], neck[1] + body * 0.2, x - math.sin(-sw) * h * 0.25, neck[1] + body * 0.85, pw)
    circle(c, x, neck[1] - hr * 1.1, hr, color, a)

def crowd(c, x0, y, n, spacing=60, h=100, color='cream', a=1.0, t=None):
    for i in range(n):
        person(c, x0 + i * spacing, y + (i % 3) * 6, h * (0.9 + 0.1 * ((i * 7) % 3)), color, a, walk=None if t is None else t + i * 0.3)

def block(c, x, y, w=90, h=60, color='stone', a=1.0, depth=0.35):
    """An isometric-ish stone block with its top-left at (x, y)."""
    d = w * depth
    top = [(x, y), (x + w, y), (x + w + d * 0.6, y - d * 0.5), (x + d * 0.6, y - d * 0.5)]
    side = [(x + w, y), (x + w + d * 0.6, y - d * 0.5), (x + w + d * 0.6, y + h - d * 0.5), (x + w, y + h)]
    poly(c, side, shade(color, 0.7), a); poly(c, [(x, y), (x + w, y), (x + w, y + h), (x, y + h)], color, a)
    poly(c, top, shade(color, 1.15), a)

def shade(color, k):
    col = PAL[color] if isinstance(color, str) else color
    return tuple(int(clamp(v * k, 0, 255)) for v in col[:3])

def pyramid(c, cx, base_y, size=600, p=1.0, color='sand', a=1.0, layers=None, side_shade=0.72, outline=True):
    """Side-lit pyramid. p = build progress 0..1 (fills from the bottom). layers = draw course lines."""
    hgt = size * 0.64
    L = (cx - size / 2, base_y); R = (cx + size / 2, base_y); A = (cx + size * 0.08, base_y - hgt); M = (cx + size * 0.08, base_y)
    c.save()
    clip = skia.Rect(cx - size, base_y - hgt * clamp(p) - 1, cx + size, base_y + 2)
    c.clipRect(clip)
    poly(c, [L, A, M], color, a); poly(c, [M, A, R], shade(color, side_shade), a)
    if layers:
        for k in range(1, layers):
            yy = base_y - hgt * k / layers
            f = (base_y - yy) / hgt
            c.drawLine(lerp(L[0], A[0], f), yy, lerp(R[0], A[0], f), yy, P(shade(color, 0.6), a * 0.5, stroke=1.5))
    c.restore()
    if outline and p >= 0.999:
        c.drawPath(path([L, A, R]), P(shade(color, 0.55), a * 0.6, stroke=2))

def boat(c, x, y, w=260, color='stone', a=1.0, sail=True, t=0):
    bob = math.sin(t * 2) * 4
    poly(c, [(x - w / 2, y - 20 + bob), (x + w / 2, y - 20 + bob), (x + w * 0.38, y + 18 + bob), (x - w * 0.38, y + 18 + bob)], color, a)
    if sail:
        c.drawLine(x, y - 20 + bob, x, y - w * 0.75 + bob, P('ink', a, stroke=5))
        poly(c, [(x + 4, y - w * 0.72 + bob), (x + w * 0.34, y - w * 0.3 + bob), (x + 4, y - w * 0.18 + bob)], 'cream', a * 0.95)

def water(c, y, t, color='blue', a=0.9, amp=8, h=200, x0=0, x1=W):
    pts = [(x, y + math.sin(x * 0.012 + t * 1.6) * amp) for x in range(int(x0), int(x1) + 20, 20)]
    poly(c, pts + [(x1, y + h), (x0, y + h)], color, a)
    for k in range(3):
        wl = [(x, y + 25 + k * 40 + math.sin(x * 0.02 + t * 2 + k) * 4) for x in range(int(x0), int(x1) + 30, 30)]
        c.drawPath(path(wl, close=False), P('white', a * 0.15, stroke=2))

def paper(c, x, y, w, h, title=None, lines=(), a=1.0, p=1.0, rot=0, color='paper', ink='ink', size=34, name='hand'):
    """A document/papyrus card. lines appear as p goes 0..1."""
    c.save(); c.translate(x + w / 2, y + h / 2); c.rotate(rot); c.translate(-w / 2, -h / 2)
    rrect(c, 0, 0, w, h, 6, color, a, shadow=True)
    c.drawRect(skia.Rect(0, 0, w, h), P(shade(color, 0.85), a * 0.5, stroke=3))
    yy = 70
    if title:
        text(c, title, w / 2, yy, size * 1.25, 'serif', 400, ink, align='center', alpha=a, shadow=False, maxw=w - 60); yy += size * 1.9
    n = len(lines)
    for i, ln in enumerate(lines):
        la = a * clamp(p * (n + 1) - i)
        yy += text(c, ln, 40, yy, size, name, 600, ink, align='left', alpha=la, shadow=False, maxw=w - 80, lh=1.25) + 8
    c.restore()

def qmark(c, x, y, size=200, color='amber', a=1.0):
    text(c, '?', x, y + size * 0.36, size, 'serif', 400, color, alpha=a)

def magnifier(c, x, y, r=70, color='cream', a=1.0):
    circle(c, x, y, r, color, a, stroke=r * 0.16); circle(c, x, y, r * 0.9, 'white', a * 0.08)
    c.drawLine(x + r * 0.72, y + r * 0.72, x + r * 1.6, y + r * 1.6, P(color, a, stroke=r * 0.26))

def check(c, x, y, s=60, color='green', a=1.0, p=1.0):
    polyline(c, [(x - s * 0.5, y), (x - s * 0.12, y + s * 0.4), (x + s * 0.6, y - s * 0.45)], color, a, s * 0.18, p)

def cross(c, x, y, s=60, color='red', a=1.0, p=1.0):
    line(c, x - s / 2, y - s / 2, x + s / 2, y + s / 2, color, a, s * 0.18, clamp(p * 2))
    line(c, x + s / 2, y - s / 2, x - s / 2, y + s / 2, color, a, s * 0.18, clamp(p * 2 - 1))

def gear(c, x, y, r, teeth=12, angle=0, color='gold', a=1.0, hole=0.35):
    pts = []
    for i in range(teeth * 2):
        ang = angle + i * math.pi / teeth
        rr = r if i % 2 == 0 else r * 0.82
        pts += [(x + math.cos(ang - 0.12) * rr, y + math.sin(ang - 0.12) * rr), (x + math.cos(ang + 0.12) * rr, y + math.sin(ang + 0.12) * rr)]
    poly(c, pts, color, a); circle(c, x, y, r * hole, 'ink', a)

def mountain(c, x, base_y, w, h, color='panel2', a=1.0, snow=True):
    poly(c, [(x - w / 2, base_y), (x, base_y - h), (x + w / 2, base_y)], color, a)
    if snow:
        poly(c, [(x - w * 0.12, base_y - h * 0.76), (x, base_y - h), (x + w * 0.12, base_y - h * 0.76), (x + w * 0.04, base_y - h * 0.8), (x - w * 0.03, base_y - h * 0.72)], 'white', a * 0.9)

def tent(c, x, y, w=260, h=120, color='amber', a=1.0, cut=0.0):
    poly(c, [(x - w / 2, y), (x - w * 0.42, y - h), (x + w * 0.42, y - h), (x + w / 2, y)], color, a)
    poly(c, [(x - w * 0.42, y - h), (x + w * 0.42, y - h), (x + w * 0.36, y - h - 22), (x - w * 0.36, y - h - 22)], shade(color, 1.15), a)
    if cut > 0:
        line(c, x - w * 0.2, y - h * 0.85, x - w * 0.2 + w * 0.15, y - h * 0.2, 'ink', a, 6, cut)
        line(c, x + w * 0.05, y - h * 0.8, x + w * 0.12, y - h * 0.15, 'ink', a, 6, clamp(cut * 1.3 - 0.3))

def snowfall(c, T, a=0.8, n=120, wind=40):
    rng = np.random.default_rng(3)
    for i, (x, y, s) in enumerate(rng.random((n, 3))):
        xx = (x * W + T * wind * (0.5 + s)) % W; yy = (y * H + T * (60 + 80 * s)) % H
        circle(c, xx, yy, 1.5 + 3 * s, 'white', a * (0.4 + 0.6 * s))

def column(c, x, base_y, h=420, w=70, color='cream', a=1.0):
    rrect(c, x - w * 0.75, base_y - 26, w * 1.5, 26, 4, color, a)
    rrect(c, x - w * 0.75, base_y - h, w * 1.5, 26, 4, color, a)
    c.drawRect(skia.Rect(x - w / 2, base_y - h + 26, x + w / 2, base_y - 26), P(color, a))
    for k in (-0.25, 0, 0.25):
        line(c, x + k * w, base_y - h + 34, x + k * w, base_y - 34, shade(color, 0.8), a, 3)

def arch(c, x, base_y, w=300, h=320, thick=50, color='stone', a=1.0, p=1.0):
    """Semicircular arch with voussoirs; p builds stones left to right."""
    r_out = w / 2; r_in = w / 2 - thick; cy = base_y - (h - r_out)
    c.drawRect(skia.Rect(x - r_out, cy, x - r_in, base_y), P(color, a)); c.drawRect(skia.Rect(x + r_in, cy, x + r_out, base_y), P(color, a))
    n = 11
    for k in range(n):
        if k / n > p:
            break
        a0 = math.pi + k * math.pi / n; a1 = a0 + math.pi / n
        pts = [(x + math.cos(a0) * r_out, cy + math.sin(a0) * r_out), (x + math.cos(a1) * r_out, cy + math.sin(a1) * r_out),
               (x + math.cos(a1) * r_in, cy + math.sin(a1) * r_in), (x + math.cos(a0) * r_in, cy + math.sin(a0) * r_in)]
        poly(c, pts, shade(color, 1.1 if k == n // 2 else 1.0), a, stroke=(shade(color, 0.6), 2))

def flame(c, x, y, s=80, t=0, a=1.0):
    for k, (col, sc) in enumerate([('red', 1.0), ('amber', 0.7), ('cream', 0.4)]):
        w = s * sc; f = math.sin(t * 9 + k) * s * 0.06
        pa = skia.Path(); pa.moveTo(x, y)
        pa.cubicTo(x - w * 0.6, y - w * 0.3, x - w * 0.3 + f, y - w * 1.1, x + f, y - w * 1.6)
        pa.cubicTo(x + w * 0.3 + f, y - w * 1.1, x + w * 0.6, y - w * 0.3, x, y)
        c.drawPath(pa, P(col, a))

def scroll(c, x, y, w=220, h=60, color='paper', a=1.0):
    rrect(c, x - w / 2, y - h / 2, w, h, h / 2, color, a); circle(c, x - w / 2 + h / 2, y, h * 0.32, shade(color, 0.7), a)

def letters_grid(c, x, y, rows, size=40, color='amber', a=1.0, highlight=None, hl_color='red', p=1.0, name='mono'):
    """Grid of cipher letters (rows = list of strings). highlight = set of (row, col)."""
    f = font(name, size, 700); cw = size * 0.72; n = sum(len(r) for r in rows); k = 0
    for ri, rw in enumerate(rows):
        for ci, ch in enumerate(rw):
            if k / max(n, 1) <= p:
                hl = highlight and (ri, ci) in highlight
                c.drawString(ch, x + ci * cw, y + ri * size * 1.2, f, P(hl_color if hl else color, a))
            k += 1


# ---------------- components (full-beat layouts) ----------------
def kicker(c, s, x, y, t=10, color='amber', a=1.0, size=30):
    pr = prog(t, 0.05, 0.5)
    text(c, s, x, y, size, 'sans', 800, color, alpha=a * pr, upper=True, track=4, shadow=False)

def big_text(c, t, dur, s, y=None, size=92, name='sans', weight=800, k=None, color='text', maxw=1500, start=0.15, speed=1.0):
    """Word-by-word statement in the centre. Optional kicker line above."""
    h = text_height(s, size, name, weight, maxw)
    y0 = (H - h) / 2 + size * 0.85 if y is None else y
    a = fade_io(t, dur, 0.2, 0.3)
    if k:
        kicker(c, k, W / 2, y0 - size * 1.15, t, a=a)
    text(c, s, W / 2, y0, size, name, weight, color, alpha=a, maxw=maxw, reveal=clamp((t - start) * speed / max(0.6, min(dur * 0.45, 2.2))))

def counter(c, t, dur, value, label='', prefix='', suffix='', decimals=0, y=540, size=190, k=None, color='amber', count_time=1.6):
    a = fade_io(t, dur, 0.2, 0.3)
    v = value * ease_out(clamp((t - 0.1) / count_time))
    s = f'{prefix}{v:,.{decimals}f}{suffix}'
    if k:
        kicker(c, k, W / 2, y - size * 0.95, t, a=a)
    text(c, s, W / 2, y + size * 0.3, size, 'black', 400, color, alpha=a, maxw=1800)
    if label:
        text(c, label, W / 2, y + size * 0.3 + 95, 50, 'sans', 600, 'text', alpha=a * prog(t, 0.6, 0.5), maxw=1400)

def chapter_card(c, t, dur, number, title):
    a = fade_io(t, dur, 0.25, 0.35)
    pr = prog(t, 0.1, 0.8)
    line(c, W / 2 - 260 * pr, 455, W / 2 + 260 * pr, 455, 'amber', a, 4)
    kicker(c, f'Chapter {number}', W / 2, 420, t, a=a, size=34)
    text(c, title, W / 2, 565, 104, 'serif', 400, 'cream', alpha=a, reveal=clamp((t - 0.25) / 1.0), maxw=1600)

def lower_third(c, t, title, number=None, show=4.0):
    if t > show:
        return
    a = min(prog(t, 0.0, 0.4), clamp((show - t) / 0.5))
    x = 90 - (1 - ease_out(prog(t, 0, 0.5))) * 60
    rrect(c, x, 905, 14, 86, 4, 'amber', a)
    if number:
        text(c, f'CHAPTER {number}', x + 36, 937, 24, 'sans', 800, 'amber', align='left', alpha=a, shadow=True, track=3)
    text(c, title, x + 36, 980, 40, 'serif', 400, 'cream', align='left', alpha=a, maxw=1200)

def quote(c, t, dur, s, who='', size=60):
    a = fade_io(t, dur, 0.25, 0.3)
    text(c, '\u201C', 330, 420, 260, 'serif', 400, 'amber', alpha=a * 0.9, align='left', shadow=False)
    h = text(c, s, W / 2, 430, size, 'serif', 400, 'cream', alpha=a, maxw=1250, reveal=clamp(t / max(1.2, dur * 0.5)))
    if who:
        text(c, '\u2014 ' + who, W / 2, 430 + h + 50, 36, 'sans', 600, 'muted', alpha=a * prog(t, 0.8, 0.5))

def bullet_list(c, t, dur, items, title=None, x=360, y=330, size=54, gap=None, marks=None):
    """marks: list of 'check'|'cross'|None per item."""
    a = fade_io(t, dur, 0.2, 0.3)
    if title:
        text(c, title, W / 2, y - 90, 64, 'serif', 400, 'cream', alpha=a)
    gap = gap or size * 1.9
    each = max(0.35, min(1.1, (dur - 1.2) / max(1, len(items))))
    for i, it in enumerate(items):
        pr = prog(t, 0.3 + i * each, 0.45)
        yy = y + i * gap
        mk = marks[i] if marks else None
        if mk == 'check':
            check(c, x - 20, yy - size * 0.3, size * 0.8, a=a * pr, p=pr)
        elif mk == 'cross':
            cross(c, x - 20, yy - size * 0.3, size * 0.7, a=a * pr, p=pr)
        else:
            circle(c, x - 20, yy - size * 0.32, size * 0.14, 'amber', a * pr)
        text(c, it, x + 30 + (1 - pr) * 40, yy, size, 'sans', 600, 'text', align='left', alpha=a * pr, maxw=1250)

def timeline(c, t, dur, events, focus=None, y=560, x0=200, x1=1720, span=None):
    """events: [(year_number, 'label', 'short note')]; focus = index to highlight (camera does not move).
    Negative years are BCE. Draws progressively."""
    a = fade_io(t, dur, 0.2, 0.3)
    ys = [e[0] for e in events]; lo, hi = span or (min(ys), max(ys))
    if hi == lo:
        hi = lo + 1
    pr = prog(t, 0.1, 1.0)
    line(c, x0, y, x0 + (x1 - x0) * pr, y, 'muted', a, 5)
    for i, (yr, lab, note) in enumerate(events):
        x = lerp(x0, x1, (yr - lo) / (hi - lo))
        ep = prog(t, 0.4 + i * 0.35, 0.5)
        hl = focus == i
        circle(c, x, y, 16 if hl else 11, 'amber' if hl else 'cream', a * ep)
        if hl:
            pulse_ring(c, x, y, t, r0=18, r1=60)
        up = i % 2 == 0
        yrs = f'{abs(yr)} BCE' if yr < 0 else f'{yr}'
        text(c, yrs, x, y - 60 if up else y + 80, 40 if hl else 34, 'sans', 800, 'amber' if hl else 'text', alpha=a * ep, maxw=380)
        text(c, lab, x, y - 110 if up else y + 125, 30, 'sans', 600, 'muted' if not hl else 'cream', alpha=a * ep, maxw=330)
        if note and hl:
            text(c, note, W / 2, y + 260, 40, 'sans', 500, 'cream', alpha=a * prog(t, 0.9, 0.5), maxw=1300)

def compare(c, t, dur, left, right, ltitle='', rtitle='', vs='vs'):
    """Two panels side by side: left/right are functions f(c, cx, cy, t, a) or strings."""
    a = fade_io(t, dur, 0.2, 0.3)
    for k, (fn, ttl) in enumerate([(left, ltitle), (right, rtitle)]):
        pr = prog(t, 0.1 + k * 0.35, 0.6)
        cx = 520 + k * 880
        rrect(c, cx - 380, 220 + (1 - pr) * 40, 760, 640, 22, 'panel', a * pr * 0.9, shadow=True)
        if ttl:
            text(c, ttl, cx, 300 + (1 - pr) * 40, 46, 'sans', 800, 'amber', alpha=a * pr, upper=True, track=2)
        if callable(fn):
            fn(c, cx, 580, t, a * pr)
        elif fn:
            text(c, fn, cx, 500, 50, 'sans', 600, 'text', alpha=a * pr, maxw=640)
    text(c, vs, W / 2, 560, 54, 'serif', 400, 'muted', alpha=a * prog(t, 0.5, 0.4))

def stat_row(c, t, dur, stats, y=520):
    """stats: [(big, small)] up to 4, counted in from left."""
    a = fade_io(t, dur, 0.2, 0.3); n = len(stats)
    for i, (big, small) in enumerate(stats):
        pr = stagger(t, i, 0.2, 0.3, 0.5)
        x = W / 2 + (i - (n - 1) / 2) * (1500 / n)
        text(c, big, x, y + (1 - pr) * 30, 110, 'black', 400, 'amber', alpha=a * pr, maxw=1500 / n - 30)
        text(c, small, x, y + 80, 36, 'sans', 600, 'text', alpha=a * pr, maxw=1500 / n - 40)


# ---------------- world map ----------------
_world = None
def world():
    """{iso2: [skia.Path,...]} from pygal's world map (viewBox 2475x1388)."""
    global _world
    if _world is not None:
        return _world
    cache = os.path.join(HERE, 'fonts', 'world_paths.npz')
    import re
    try:
        import pygal_maps_world
        svg = open(os.path.join(os.path.dirname(pygal_maps_world.__file__), 'worldmap.svg')).read()
    except Exception:
        _world = {}; return _world
    _world = {}
    for code, body in re.findall(r'<g class="([a-z]{2}) country[^"]*">(.*?)</g>', svg, re.S):
        _world[code] = [p for p in (skia.Path.FromSVGString(d) if hasattr(skia.Path, 'FromSVGString') else _svgpath(d)
                                    for d in re.findall(r'd="([^"]+)"', body)) if p is not None]
    return _world

def _svgpath(d):
    try:
        from svg.path import parse_path
    except ImportError:
        return None
    pp = parse_path(d); pa = skia.Path(); start = None
    for seg in pp:
        nm = type(seg).__name__
        if nm == 'Move':
            pa.moveTo(seg.end.real, seg.end.imag)
        elif nm in ('Line', 'Close'):
            pa.lineTo(seg.end.real, seg.end.imag)
            if nm == 'Close':
                pa.close()
        elif nm == 'CubicBezier':
            pa.cubicTo(seg.control1.real, seg.control1.imag, seg.control2.real, seg.control2.imag, seg.end.real, seg.end.imag)
        elif nm == 'QuadraticBezier':
            pa.quadTo(seg.control.real, seg.control.imag, seg.end.real, seg.end.imag)
        else:
            pa.lineTo(seg.end.real, seg.end.imag)
    return pa

def country_bounds(codes):
    r = None
    for cd in codes:
        for pa in world().get(cd, []):
            b = pa.computeTightBounds()
            r = b if r is None else skia.Rect(min(r.left(), b.left()), min(r.top(), b.top()), max(r.right(), b.right()), max(r.bottom(), b.bottom()))
    return r

def map_view(c, t, dur, focus=('eg',), highlight=None, zoom_from=1.0, zoom_to=None, pins=(), routes=(), labels=(),
             land='panel2', sea=None, hl='amber', margin=2.6):
    """Draw the world map framed on `focus` countries (iso2 codes) with a slow zoom.
    pins: [(fx, fy, 'label')] where fx, fy are 0..1 fractions of the FOCUS bounding box (fx=0 west, fy=0 north).
    routes: [[(fx,fy),...], ...] drawn progressively. labels: [(fx, fy, 'text', size)].
    Returns a function to convert (fx, fy) -> screen xy (inside the camera)."""
    a = fade_io(t, dur, 0.25, 0.3)
    b = country_bounds(focus) or skia.Rect(0, 0, 2475, 1388)
    bw, bh = b.width(), b.height(); cxm, cym = b.centerX(), b.centerY()
    base = min(W / (bw * margin), H / (bh * margin))
    z = base * lerp(zoom_from, zoom_to or zoom_from * 1.12, smooth(t / max(dur, 0.01)))
    c.save(); c.translate(W / 2, H / 2); c.scale(z, z); c.translate(-cxm, -cym)
    hlset = set(highlight or focus)
    lp = P(land, a); bp = P('bg2', a * 0.9, stroke=1.2 / z)
    for code, paths in world().items():
        for pa in paths:
            c.drawPath(pa, P(hl, a * 0.95) if code in hlset else lp); c.drawPath(pa, bp)
    c.restore()
    def to_xy(fx, fy):
        mx = b.left() + fx * bw; my = b.top() + fy * bh
        return (W / 2 + (mx - cxm) * z, H / 2 + (my - cym) * z)
    for k, rt in enumerate(routes):
        pts = [to_xy(*q) for q in rt]
        tip = polyline(c, pts, 'cream', a, 6, prog(t, 0.5 + k * 0.4, 1.6, smooth), dash=[18, 12])
        if tip:
            circle(c, tip[0], tip[1], 9, 'cream', a)
    for i, (fx, fy, lab) in enumerate(pins):
        x, y = to_xy(fx, fy); pr = prog(t, 0.4 + i * 0.3, 0.5, back)
        pulse_ring(c, x, y, t, 'cream', 12, 50)
        circle(c, x, y, 12 * pr, 'cream', a); circle(c, x, y, 6 * pr, 'red', a)
        if lab:
            text(c, lab, x + 26, y + 14, 40, 'sans', 700, 'cream', align='left', alpha=a * pr, maxw=600)
    for (fx, fy, lab, sz) in labels:
        x, y = to_xy(fx, fy)
        text(c, lab, x, y, sz, 'serif', 400, 'cream', alpha=a * prog(t, 0.6, 0.6), maxw=700)
    return to_xy


# ---------------- default visual ----------------
def default_visual(c, t, dur, ctx):
    """Fallback: the beat's first sentence as a centred statement."""
    s = ctx['beat']['say'].split('. ')[0].strip()
    if len(s) > 110:
        s = s[:107].rsplit(' ', 1)[0] + '...'
    with cam(c, t, dur, (1.0, 1.04)):
        big_text(c, t, dur, s, size=70, weight=700, maxw=1400)
