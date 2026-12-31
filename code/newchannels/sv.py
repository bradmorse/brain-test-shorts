"""Vertical video engine for the two mascot channels: 1080x1920, 30 fps, skia + Kokoro narration.
A video = dict(name, brand, title, desc, tags, sources, beats=[(spoken text, scene_fn), ...]). The mascot talks (mouth follows the
audio) and captions appear word by word in its speech bubble. scene_fn(c, t, dur) draws into the stage area x 60-1020, y 250-1190."""
import os, sys, math, hashlib, json, subprocess, functools
import numpy as np, skia, soundfile as sf
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'longform'))
from lf import P, C, clamp, lerp, prog, back, ease_io, ease_out, rrect, circle, poly, line, polyline, glow
W, H, FPS, SR = 1080, 1920, 30, 48000
NAVY = (24, 42, 78); CREAM = (255, 243, 222); CORAL = (255, 107, 61); TEAL = (30, 158, 146); SUN = (255, 200, 60); WHITE = (255, 255, 255)
VIOLET = (52, 20, 98); INK = (20, 8, 44); PINK = (255, 61, 127); LEMON = (255, 225, 53); CYAN = (72, 218, 235); RED = (226, 58, 58); GREEN = (70, 180, 100)
FF = {'lilita': 'LilitaOne-Regular.ttf', 'bowlby': 'BowlbyOne-Regular.ttf', 'body': 'Poppins-Bold.ttf'}

@functools.lru_cache(None)
def font(n, s):
    f = skia.Font(skia.Typeface.MakeFromFile(os.path.join(HERE, 'fonts', FF[n])), s); f.setSubpixel(True); f.setEdging(skia.Font.Edging.kAntiAlias); return f

def tw(s, n, size): return font(n, size).measureText(s)

def txt(c, s, x, y, size=64, n='body', col=NAVY, a=1.0, out=None, ow=14, align='center', sc=1.0):
    """One line; y is the baseline."""
    f = font(n, size); w = f.measureText(s); x0 = {'center': -w / 2, 'left': 0, 'right': -w}[align]
    c.save(); c.translate(x, y); c.scale(sc, sc)
    if out: c.drawString(s, x0, 0, f, P(out, a, stroke=ow))
    c.drawString(s, x0, 0, f, P(col, a)); c.restore()

def lines(c, ls, x, y, size, n, col, lh=1.08, **k):
    for i, s in enumerate(ls): txt(c, s, x, y + i * size * lh, size, n, col[i % len(col)] if isinstance(col, list) else col, **k)

class at:
    def __init__(s, c, x, y, sc=1.0, rot=0.0): s.c, s.x, s.y, s.sc, s.r = c, x, y, sc, rot
    def __enter__(s): s.c.save(); s.c.translate(s.x, s.y); s.c.rotate(math.degrees(s.r)); s.c.scale(s.sc, s.sc)
    def __exit__(s, *a): s.c.restore()

def pop(t, t0, L=0.4): return back(clamp((t - t0) / L)) if t > t0 else 0.0
def fin(t, t0, L=0.3): return clamp((t - t0) / L)
def oval(c, x, y, rx, ry, col, a=1.0, stroke=None): c.drawOval(skia.Rect(x - rx, y - ry, x + rx, y + ry), P(col, a, stroke=stroke))
def rect(c, x0, y0, x1, y1, col, a=1.0): c.drawRect(skia.Rect(x0, y0, x1, y1), P(col, a))
def svg(c, d, col, a=1.0, stroke=None): c.drawPath(skia.ParsePath.FromSVGString(d) if hasattr(skia.ParsePath, 'FromSVGString') else skia.Path(d), P(col, a, stroke=stroke))
def curve(c, pts, col, w, a=1.0):
    p = skia.Path(); p.moveTo(*pts[0])
    for i in range(1, len(pts) - 1, 2): p.quadTo(*pts[i], *pts[i + 1])
    c.drawPath(p, P(col, a, stroke=w))
def shape(c, pts, col, a=1.0, stroke=None):
    """closed smooth blob: pts = [start, ctrl, end, ctrl, end ...]"""
    p = skia.Path(); p.moveTo(*pts[0])
    for i in range(1, len(pts) - 1, 2): p.quadTo(*pts[i], *pts[i + 1])
    p.close(); c.drawPath(p, P(col, a, stroke=stroke))
def xmark(c, x, y, s, col, p=1.0, w=34):
    p1, p2 = clamp(p * 2), clamp(p * 2 - 1)
    if p1 > 0: line(c, x - s, y - s, x - s + 2 * s * p1, y - s + 2 * s * p1, col, 1, w)
    if p2 > 0: line(c, x + s, y - s, x + s - 2 * s * p2, y - s + 2 * s * p2, col, 1, w)
def tick(c, x, y, s, col, p=1.0, w=28):
    polyline(c, [(x - s, y), (x - s * 0.25, y + s * 0.7), (x + s, y - s * 0.7)], col, 1, w, p)
def star(c, x, y, r, col, a=1.0, rot=0.0, n=5, k=0.45):
    poly(c, [(x + (r if i % 2 == 0 else r * k) * math.sin(rot + math.pi * i / n), y - (r if i % 2 == 0 else r * k) * math.cos(rot + math.pi * i / n)) for i in range(2 * n)], col, a)
def flake(c, x, y, r, col, a=1.0, rot=0.0, w=8):
    for i in range(6):
        u = rot + i * math.pi / 3; ex, ey = x + r * math.cos(u), y + r * math.sin(u); line(c, x, y, ex, ey, col, a, w)
        for s in (-1, 1): line(c, x + 0.62 * r * math.cos(u), y + 0.62 * r * math.sin(u), x + 0.62 * r * math.cos(u) + 0.32 * r * math.cos(u + s * 0.8), y + 0.62 * r * math.sin(u) + 0.32 * r * math.sin(u + s * 0.8), col, a, w * 0.8)

# ------------------------------------------------ mascots
BR = (134, 86, 54); BRD = (104, 64, 40); TAN = (240, 212, 172)
def otter(c, x, y, s=1.0, t=0.0, talk=0.0, wave=False, wink=False):
    """Handy Otter: feet at (x, y), about 420 px tall at s=1."""
    bob = 5 * math.sin(t * 3.2); blink = (t % 3.4) < 0.12
    with at(c, x, y, s):
        curve(c, [(70, -40), (190, -30), (200, -140)], BRD, 46)                                  # tail
        oval(c, -52, -10, 46, 20, BRD); oval(c, 52, -10, 46, 20, BRD)
        shape(c, [(-105, -20), (-140, -170), (-78, -262), (0, -300), (78, -262), (140, -170), (105, -20), (0, 10), (-105, -20)], BR)
        oval(c, 0, -118, 72, 104, TAN)
        rrect(c, -118, -98, 236, 40, 14, CORAL); rrect(c, -26, -104, 52, 52, 10, SUN); rrect(c, -100, -74, 44, 56, 10, (214, 84, 44)); rrect(c, 62, -74, 44, 56, 10, (214, 84, 44))
        rect(c, 74, -112, 84, -70, (150, 160, 172)); rrect(c, 68, -134, 22, 30, 6, SUN)          # screwdriver in the pouch
        with at(c, -104, -205 + bob * 0.4, 1, 0.5 + 0.08 * math.sin(t * 5)): oval(c, 0, 42, 25, 58, BRD)
        r = (-2.3 + 0.35 * math.sin(t * 9)) if wave else -0.95 + 0.1 * math.sin(t * 4)
        with at(c, 104, -205 + bob * 0.4, 1, r):                                                 # arm + wrench
            oval(c, 0, 46, 25, 62, BRD); rrect(c, -9, 78, 18, 96, 8, (150, 160, 172)); circle(c, 0, 186, 27, (150, 160, 172)); rect(c, -10, 186, 10, 220, CREAM if False else (150, 160, 172)); circle(c, 0, 198, 13, BRD, 0)
        with at(c, 0, -335 + bob, 1, 0.04 * math.sin(t * 2.2)):                                  # head
            for k in (-1, 1): circle(c, k * 92, -62, 28, BRD); circle(c, k * 92, -60, 14, TAN)
            oval(c, 0, 0, 118, 98, BR); oval(c, 0, 40, 74, 50, TAN)
            for k in (-1, 1):
                if blink or (wink and k == 1): curve(c, [(k * 46 - 16, -14), (k * 46, -26), (k * 46 + 16, -14)], NAVY, 8)
                else: circle(c, k * 46, -16, 16, NAVY); circle(c, k * 46 + 5, -22, 5.5, WHITE)
                for j in (-1, 0, 1): line(c, k * 52, 36 + j * 9, k * 118, 28 + j * 20, WHITE, 0.75, 4)
            oval(c, 0, 14, 22, 15, NAVY)
            m = clamp(talk)
            if m > 0.08: oval(c, 0, 52 + m * 5, 21, 6 + 21 * m, (120, 34, 40)); oval(c, 0, 58 + m * 14, 12, 8 * m, (240, 120, 120))
            else: curve(c, [(-24, 42), (-12, 58), (0, 44), (12, 58), (24, 42)], NAVY, 6)

BK = (22, 24, 40); SHEEN = (40, 96, 190); SHEEN2 = (38, 168, 170)
def magpie(c, x, y, s=1.0, t=0.0, talk=0.0, wave=False, wink=False):
    """Pop Magpie: feet at (x, y), faces right."""
    bob = 5 * math.sin(t * 3.6); blink = (t % 3.1) < 0.11; m = clamp(talk)
    with at(c, x, y, s):
        with at(c, -70, -120, 1, 0.12 + 0.05 * math.sin(t * 3)):                                 # tail
            poly(c, [(-20, -30), (-250, 90), (-262, 130), (-214, 134), (30, 40)], BK); poly(c, [(-40, 0), (-236, 104), (-226, 122), (10, 34)], SHEEN)
        for k in (-26, 34): line(c, k, -50, k + 4, -6, (90, 90, 110), 1, 11); line(c, k - 22, -4, k + 30, -4, (90, 90, 110), 1, 11)
        shape(c, [(-110, -150), (-120, -40), (0, -38), (130, -40), (124, -180), (120, -300), (20, -300), (-90, -290), (-110, -150)], BK)
        oval(c, 34, -112, 76, 70, WHITE)
        with at(c, -48, -218, 1, (-0.9 + 0.35 * math.sin(t * 9)) if wave else 0.05 * math.sin(t * 4)):   # wing
            shape(c, [(0, -20), (-90, 20), (-96, 128), (-20, 120), (30, 40), (30, -10), (0, -20)], SHEEN); shape(c, [(0, -18), (-52, 6), (-62, 66), (-6, 60), (24, 18), (24, -10), (0, -18)], WHITE); poly(c, [(-60, 88), (-94, 128), (-40, 116)], SHEEN2)
        with at(c, 34, -322 + bob, 1, 0.05 * math.sin(t * 2.4)):                                 # head
            circle(c, 0, 0, 92, BK); poly(c, [(-40, -78), (-66, -122), (-14, -92), (-10, -128), (20, -86)], BK)
            up, dn = -0.1 - 0.16 * m, 0.06 + 0.3 * m
            with at(c, 76, 14, 1, dn): poly(c, [(0, -4), (104, 6), (0, 24)], (190, 120, 20))
            with at(c, 76, 10, 1, up): poly(c, [(-4, -30), (122, 4), (0, 12)], SUN)
            for ex in (-20, 44):                                                                 # pop-star glasses
                circle(c, ex, -14, 33, WHITE); 
                if blink or (wink and ex == 44): line(c, ex - 14, -12, ex + 14, -12, BK, 1, 7)
                else: circle(c, ex + 7, -12, 14, BK); circle(c, ex + 12, -18, 5, WHITE)
                circle(c, ex, -14, 35, PINK, 1, 10)
            line(c, 12, -18, 14, -18, PINK, 1, 10); line(c, -54, -18, -84, -24, PINK, 1, 10)
        star(c, 116, -196 + bob, 34, LEMON, rot=0.2 * math.sin(t * 3)); 

# ------------------------------------------------ brands
def bg_otter(c, T):
    c.drawPaint(P(CREAM))
    for r in range(13):
        for k in range(8):
            u = (k * 160 + (80 if r % 2 else 0) ) % 1240 - 80; circle(c, u, r * 160 + 20, 9, (250, 226, 190))
    rect(c, 0, 1660, W, H, TEAL); rect(c, 0, 1660, W, 1676, (22, 128, 118))
def bg_magpie(c, T):
    p = skia.Paint(); p.setShader(skia.GradientShader.MakeLinear([(0, 0), (0, H)], [C(VIOLET), C(INK)])); c.drawPaint(p)
    for i in range(10):
        u = T * 0.05 + i * math.pi / 5; poly(c, [(540, 760), (540 + 1700 * math.cos(u), 760 + 1700 * math.sin(u)), (540 + 1700 * math.cos(u + 0.3), 760 + 1700 * math.sin(u + 0.3))], (96, 40, 160), 0.35)
    rect(c, 0, 1660, W, H, PINK); rect(c, 0, 1660, W, 1676, (200, 34, 96))

BR_ = {
 'otter': dict(name='Handy Otter', tag='ONE USEFUL THING A DAY', fn=otter, bg=bg_otter, head='lilita', hc=NAVY, hout=WHITE, acc=CORAL, bub=WHITE, btx=NAVY, voice='am_puck', speed=1.06, mx=205),
 'magpie': dict(name='Pop Magpie', tag='POP CULTURE. JUST THE SHINY BITS.', fn=magpie, bg=bg_magpie, head='bowlby', hc=WHITE, hout=INK, acc=LEMON, bub=WHITE, btx=INK, voice='af_heart', speed=1.08, mx=215)}

# ------------------------------------------------ narration
_pipe = None
def say(text, voice, speed):
    """-> (audio 24k, [(word, start, end)]), cached"""
    global _pipe
    d = os.path.join(HERE, 'build', 'tts'); os.makedirs(d, exist_ok=True); k = os.path.join(d, hashlib.md5(f'{voice}{speed}{text}'.encode()).hexdigest()[:12])
    if not os.path.exists(k + '.json'):
        if _pipe is None:
            import warnings; warnings.filterwarnings('ignore'); from kokoro import KPipeline; _pipe = KPipeline(lang_code='a', repo_id='hexgrad/Kokoro-82M')
        au, wd, off = [], [], 0.0
        for r in _pipe(text, voice=voice, speed=speed):
            a = np.asarray(r.audio)
            for tk in r.tokens:
                if tk.start_ts is None: 
                    if wd: wd[-1][0] += tk.text
                    continue
                if not any(ch.isalnum() for ch in tk.text) and wd: wd[-1][0] += tk.text
                elif wd and not wd[-1][3]: wd[-1][0] += tk.text; wd[-1][2] = off + tk.end_ts; wd[-1][3] = bool(tk.whitespace)
                else: wd.append([tk.text, off + tk.start_ts, off + tk.end_ts, bool(tk.whitespace)])
                if wd and tk.whitespace: wd[-1][3] = True
            au.append(a); off += len(a) / 24000
        a = np.concatenate(au); sf.write(k + '.wav', a, 24000); json.dump([w[:3] for w in wd], open(k + '.json', 'w'))
    return sf.read(k + '.wav')[0], json.load(open(k + '.json'))

def groups(words, n='body', size=62, maxw=500):
    """caption cards of up to 2 short lines, split evenly inside each sentence so no word is left alone"""
    out, sent = [], []
    for i, w in enumerate(words):
        sent.append(w)
        if w[0][-1] in '.?!:' or i == len(words) - 1:
            for k in range(1, len(sent) + 1):
                sz = len(sent) / k; cs = [sent[round(j * sz):round((j + 1) * sz)] for j in range(k)]
                if all(x and len(wrap(x, n, size, maxw)) <= 2 for x in cs): break
            out += cs; sent = []
    return out
def wrap(ws, n, size, maxw):
    ls, cur = [], []
    for w in ws:
        if cur and tw(' '.join(x[0] for x in cur + [w]), n, size) > maxw: ls.append(cur); cur = [w]
        else: cur = cur + [w]
    return ls + [cur]

GAP, END = 0.22, 1.7
FULL = False   # True while the opening scene must be complete from frame 0
def plan(v):
    b = BR_[v['brand']]; segs, T = [], 0.0; gap = 0.1 if v.get('loop') else GAP
    for s, fn in v['beats']:
        a, w = say(s, b['voice'], b['speed']); 
        nz = np.where(np.abs(a) > 0.01)[0]; i0 = max(0, nz[0] - 1200); a = a[i0:nz[-1] + 1800]; w = [[x, max(0, p - i0 / 24000), q - i0 / 24000] for x, p, q in w]
        segs.append(dict(t0=T, dur=len(a) / 24000 + gap, audio=a, words=w, cards=groups(w), fn=fn)); T += segs[-1]['dur']
    return segs, T + (0 if v.get('loop') else END)

def drawer(v):
    b = BR_[v['brand']]; segs, total = plan(v); envs = []
    for s in segs:
        a = np.abs(s['audio']); k = 800; e = np.array([a[i:i + k].mean() for i in range(0, len(a), k)]); envs.append(e / (np.percentile(e, 92) + 1e-6))
    body = segs[-1]['t0'] + segs[-1]['dur']
    def draw(c, T):
        b['bg'](c, T)
        if T >= body: return card(c, T - body)
        i = max(k for k, s in enumerate(segs) if T >= s['t0']); s = segs[i]; t = T - s['t0']
        global FULL
        loop = v.get('loop'); FULL = bool(loop) and i in (0, len(segs) - 1)
        if loop and i == len(segs) - 1: segs[0]['fn'](c, 0.0, segs[0]['dur'])      # closing line plays over the opening frame, so the replay is seamless
        else: s['fn'](c, t, s['dur'])
        FULL = False
        if loop: w_ = tw(b['name'].upper(), 'body', 34) + 44; rrect(c, 500 - w_ / 2, 150, w_, 56, 28, b['acc']); txt(c, b['name'].upper(), 500, 190, 34, 'body', WHITE if v['brand'] == 'otter' else INK)
        if loop and v.get('next') and i == len(segs) - 1:                          # reason to follow: tomorrow's tip, gone again before the loop frame
            k_ = max(0.0, min(pop(t, 0.05, 0.3), clamp((s['dur'] - t - 0.04) / 0.12)))
            if k_ > 0:
                w1, w2 = tw('TOMORROW', 'body', 38), tw(v['next'], 'body', 44); W_ = max(w1, w2) + 90; assert W_ < 900, 'next: too long'
                with at(c, 520, 1175, k_): rrect(c, -W_ / 2, -82 + 8, W_, 164, 40, (0, 0, 0), 0.18); rrect(c, -W_ / 2, -82, W_, 164, 40, b['hc']); txt(c, 'TOMORROW', 0, -22, 38, 'body', SUN); txt(c, v['next'], 0, 44, 44, 'body', WHITE)
        e = envs[i]; j = int(t * 30); talk = float(clamp(e[j] * 0.8 if j < len(e) else 0))
        b['fn'](c, b['mx'], 1700, 1.0, T, talk)
        # speech bubble
        y0, y1 = 1300, 1490; rrect(c, 408, y0 + 8, 560, y1 - y0, 44, (0, 0, 0), 0.18); poly(c, [(430, 1400), (352, 1452), (440, 1450)], b['bub']); rrect(c, 408, y0, 560, y1 - y0, 44, b['bub'])
        cd = [g for g in s['cards'] if g[0][1] <= t + 0.06]; cd = cd[-1] if cd else s['cards'][0]; ls = wrap(cd, 'body', 62, 500)
        for r, l in enumerate(ls):
            w_ = tw(' '.join(x[0] for x in l), 'body', 62); x = 688 - w_ / 2; yy = 1395 + 22 + (r - (len(ls) - 1) / 2) * 76
            for wd in l:
                on = wd[1] - 0.04 <= t
                hot = on and t < wd[2] + 0.06
                if hot: rrect(c, x - 9, yy - 53, tw(wd[0], 'body', 62) + 18, 70, 14, b['acc'], 0.9)
                txt(c, wd[0], x, yy, 62, 'body', (WHITE if v['brand'] == 'otter' else INK) if hot else b['btx'], 1.0 if on else 0.28, align='left'); x += tw(wd[0] + ' ', 'body', 62)
    def card(c, t):
        with at(c, 540, 1120, 1.75 * max(0.01, pop(t, -0.1, 0.4))): b['fn'](c, -10 if v['brand'] == 'otter' else 10, 0, 1.0, t, 0, wave=True, wink=t > 0.8)
        txt(c, b['name'], 540, 1320, 128 if v['brand'] == 'otter' else 104, b['head'], b['hc'], 1, b['hout'], 22, sc=max(0.01, pop(t, 0.12)))
        w = tw(b['tag'], 'body', 40) + 60; rrect(c, 540 - w / 2, 1372, w, 74, 37, b['acc'], fin(t, 0.3)); txt(c, b['tag'], 540, 1423, 40, 'body', WHITE if v['brand'] == 'otter' else INK, fin(t, 0.3))
    return draw, segs, total

def head(c, brand, ls, t, y=330, size=112, t0=0.0, x=500, cols=None):
    b = BR_[brand]
    if FULL: t = t + 2
    for i, s in enumerate(ls):
        sz = size
        while tw(s, b['head'], sz) > 860: sz -= 4
        p = 1 if t0 == 0 and i == 0 and False else max(0.01, pop(t, t0 + i * 0.1 - 0.12, 0.3)); txt(c, s, x, y + i * size * 1.02, sz, b['head'], (cols or [b['hc'], b['acc']])[i % 2], 1, b['hout'], 20, sc=p)

def audio(v, segs, total):
    n = int(total * SR); vo = np.zeros(n); fx = np.zeros(n); rng = np.random.default_rng(1)
    def add(buf, s, t, g):
        i = int(t * SR); m = min(len(s), n - i)
        if m > 0 and i >= 0: buf[i:i + m] += s[:m] * g
    for s in segs:
        a = np.interp(np.arange(int(len(s['audio']) * SR / 24000)) * 24000 / SR, np.arange(len(s['audio'])), s['audio']); add(vo, a, s['t0'], 1.0)
        q = np.arange(int(0.16 * SR)) / SR; add(fx, np.sin(2 * np.pi * (420 + 900 * np.exp(-q * 30)) * q) * np.exp(-q * 28), max(0, s['t0'] - 0.02), 0.22)
    # light plucked bed
    scale = [0, 4, 7, 9, 12, 9, 7, 4] if v['brand'] == 'otter' else [0, 3, 7, 10, 12, 10, 7, 3]; root = 196 if v['brand'] == 'otter' else 220; step = 0.27 if v['brand'] == 'otter' else 0.24; ch = [0, 5, -3, 7] if v['brand'] == 'otter' else [0, -4, 3, -2]
    k = 0
    while k * step < total:
        f = root * 2 ** ((scale[k % 8] + ch[(k // 16) % 4]) / 12); q = np.arange(int(0.5 * SR)) / SR
        add(fx, (np.sin(2 * np.pi * f * q) + 0.4 * np.sin(4 * np.pi * f * q)) * np.exp(-q * 9), k * step, 0.045)
        if k % 4 == 0: q2 = np.arange(int(0.2 * SR)) / SR; add(fx, np.sin(2 * np.pi * (52 * q2 + 5 * (1 - np.exp(-q2 * 40)))) * np.exp(-q2 * 16), k * step, 0.14)
        if k % 4 == 2: q3 = rng.normal(0, 1, int(0.05 * SR)); add(fx, q3 * np.exp(-np.arange(len(q3)) / SR * 90), k * step, 0.03)
        k += 1
    vo = vo / (np.abs(vo).max() + 1e-6) * 0.85; m = np.tanh((vo + fx) * 1.05); k = int((0.03 if v.get('loop') else 0.15) * SR); m[-k:] *= np.linspace(1, 0, k); return m

def render(v, out):
    draw, segs, total = drawer(v); buf = np.zeros((H, W, 4), np.uint8); c = skia.Surface(buf, colorType=skia.kRGBA_8888_ColorType).getCanvas()
    wav = out + '.wav'; sf.write(wav, audio(v, segs, total), SR)
    ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', wav, '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', '48000',
                           '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
    for f in range(int(total * FPS)): draw(c, f / FPS); ff.stdin.write(buf.tobytes())
    ff.stdin.close(); assert ff.wait() == 0; os.remove(wav); return total

def frame(v, T):
    draw, segs, total = v.setdefault('_d', drawer(v)); buf = np.zeros((H, W, 4), np.uint8); c = skia.Surface(buf, colorType=skia.kRGBA_8888_ColorType).getCanvas(); draw(c, T if T >= 0 else total + T); return buf[:, :, :3].copy()
