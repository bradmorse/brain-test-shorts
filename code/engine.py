import os, subprocess, wave
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
CX = 510  # centre of the area both apps leave clear (x 120-900)
FONTS = {
    'anton': '/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf',
    'black': '/usr/share/fonts/opentype/inter/InterDisplay-Black.otf',
}
YELLOW = (255, 210, 63); RED = (255, 72, 72); GREEN = (70, 235, 140); WHITE = (255, 255, 255)
_fc = {}

def font(name, size):
    k = (name, size)
    if k not in _fc:
        _fc[k] = ImageFont.truetype(FONTS[name], size)
    return _fc[k]

def parse(text):
    lines = []
    for raw in text.split('|'):
        words, acc = [], False
        for w in raw.split():
            if w.startswith('*'):
                acc = True; w = w[1:]
            a = acc
            if '*' in w:
                w = w.replace('*', ''); acc = False
            words.append((w, a))
        lines.append(words)
    return lines

_sc = {}
def text_sprite(text, size, fname='anton', fill=WHITE, accent=YELLOW, maxw=780, lh=1.06, stroke=None):
    key = (text, size, fname, fill, accent, maxw, lh, stroke)
    if key in _sc:
        return _sc[key]
    if fname == 'anton':
        text = text.upper()
    f = font(fname, size)
    sw = stroke if stroke is not None else max(2, int(size * 0.075))
    sp = f.getlength(' ')
    lines = []
    for words in parse(text):
        cur = []
        for wd in words:
            test = cur + [wd]
            if cur and sum(f.getlength(w) for w, _ in test) + sp * (len(test) - 1) > maxw:
                lines.append(cur); cur = [wd]
            else:
                cur = test
        if cur:
            lines.append(cur)
    lw = [sum(f.getlength(w) for w, _ in l) + sp * (len(l) - 1) for l in lines]
    asc, desc = f.getmetrics()
    pad = int(sw + size * 0.15)
    step = size * lh
    Wd = int(max(lw) + 2 * pad); Hd = int(step * (len(lines) - 1) + asc + desc * 0.4 + 2 * pad)
    txt = Image.new('RGBA', (Wd, Hd), (0, 0, 0, 0))
    sh = Image.new('RGBA', (Wd, Hd), (0, 0, 0, 0))
    dt, ds = ImageDraw.Draw(txt), ImageDraw.Draw(sh)
    off = int(size * 0.06)
    for i, l in enumerate(lines):
        x = (Wd - lw[i]) / 2; yb = pad + asc + i * step
        for w, a in l:
            c = accent if a else fill
            ds.text((x, yb + off), w, font=f, anchor='ls', fill=(0, 0, 0, 170), stroke_width=sw, stroke_fill=(0, 0, 0, 170))
            dt.text((x, yb), w, font=f, anchor='ls', fill=c + (255,), stroke_width=sw, stroke_fill=(0, 0, 0, 255))
            x += f.getlength(w) + sp
    sh = sh.filter(ImageFilter.GaussianBlur(max(1, size * 0.05)))
    out = Image.alpha_composite(sh, txt)
    arr = np.array(out)
    _sc[key] = arr
    return arr

def blit(frame, spr, cx, cy, scale=1.0, alpha=1.0):
    if alpha <= 0.004 or scale <= 0.01:
        return
    if abs(scale - 1) > 1e-3:
        h, w = spr.shape[:2]
        spr = cv2.resize(spr, (max(1, int(w * scale)), max(1, int(h * scale))), interpolation=cv2.INTER_LINEAR)
    h, w = spr.shape[:2]
    x0 = int(round(cx - w / 2)); y0 = int(round(cy - h / 2))
    X0, Y0 = max(0, x0), max(0, y0); X1, Y1 = min(W, x0 + w), min(H, y0 + h)
    if X1 <= X0 or Y1 <= Y0:
        return
    s = spr[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0]
    a = s[..., 3:4].astype(np.float32) * (alpha / 255.0)
    reg = frame[Y0:Y1, X0:X1]
    reg[:] = (s[..., :3] * a + reg * (1 - a)).astype(np.uint8)

def clip01(x):
    return max(0.0, min(1.0, x))

def ease_back(p):
    c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (p - 1) ** 3 + c1 * (p - 1) ** 2

def ease_io(p):
    p = clip01(p); return p * p * (3 - 2 * p)

def show(frame, spr, cx, cy, t, t0, t1=1e9, anim='pop', d=0.26):
    """Draw a sprite that appears at t0 (with a pop unless anim='none') and leaves at t1."""
    if t < t0 or t >= t1:
        return
    sc, al = 1.0, 1.0
    if anim == 'pop':
        p = clip01((t - t0) / d)
        sc = 0.55 + 0.45 * ease_back(p); al = clip01(p * 3)
    elif anim == 'slam':
        p = clip01((t - t0) / 0.2)
        sc = 1.5 - 0.5 * ease_io(p); al = clip01(p * 2.5)
    blit(frame, spr, cx, cy, sc, al)

def end_card(frame, t, t0, text):
    """TikTok ending: dim the picture and ask for a share or a save."""
    if t < t0:
        return
    p = ease_io((t - t0) / 0.3)
    frame[:] = (frame * (1 - 0.8 * p)).astype(np.uint8)
    show(frame, text_sprite(text, 96, maxw=760), CX, 900, t, t0 + 0.12)

def render(out, dur, draw, audio):
    tmp = out[:-4] + '.part.mp4'
    wav = out[:-4] + '.wav'
    write_wav(wav, audio)
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24',
                          '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', wav,
                          '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19',
                          '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest',
                          '-movflags', '+faststart', tmp], stdin=subprocess.PIPE)
    for i in range(int(round(dur * FPS))):
        p.stdin.write(draw(i / FPS).tobytes())
    p.stdin.close()
    if p.wait() == 0:
        os.replace(tmp, out)
    os.remove(wav)

def stills(prefix, draw, times):
    for t in times:
        cv2.imwrite(f'{prefix}_{t:05.2f}.jpg', cv2.cvtColor(draw(t), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 85])

# ---------------- sound ----------------
SR = 48000

def write_wav(path, x):
    x = np.tanh(x * 1.1) * 0.95
    st = np.stack([x, x], 1)
    with wave.open(path, 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((st * 32767).astype(np.int16).tobytes())

def env(n, a, d):
    t = np.arange(n) / SR
    return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / d)

def sfx(kind):
    rng = np.random.default_rng(len(kind))
    if kind == 'tick':
        n = int(0.05 * SR); t = np.arange(n) / SR
        return (np.sin(2 * np.pi * 1800 * t) * 0.5 + rng.normal(0, 0.3, n)) * env(n, 0.0005, 0.008) * 0.45
    if kind == 'tock':
        n = int(0.06 * SR); t = np.arange(n) / SR
        return np.sin(2 * np.pi * 1200 * t) * env(n, 0.0005, 0.012) * 0.5
    if kind == 'pop':
        n = int(0.12 * SR); t = np.arange(n) / SR
        f = 700 * np.exp(-t * 18) + 380
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.001, 0.04) * 0.55
    if kind == 'boom':
        n = int(1.2 * SR); t = np.arange(n) / SR
        f = 90 * np.exp(-t * 4) + 38
        body = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.002, 0.45)
        hit = rng.normal(0, 1, n) * env(n, 0.0005, 0.03) * 0.4
        return (body + hit) * 0.85
    if kind == 'ding':
        n = int(1.6 * SR); t = np.arange(n) / SR
        s = sum(np.sin(2 * np.pi * f * t) * g for f, g in [(1046.5, 0.5), (1568, 0.3), (2093, 0.15), (3136, 0.06)])
        return s * env(n, 0.002, 0.45) * 0.5
    if kind == 'whoosh':
        n = int(0.6 * SR); t = np.arange(n) / SR
        noise = rng.normal(0, 1, n)
        k = np.ones(9) / 9; noise = np.convolve(noise, k, 'same')
        shape = np.sin(np.pi * t / t[-1]) ** 2
        return noise * shape * 0.35
    if kind == 'riser':
        n = int(1.1 * SR); t = np.arange(n) / SR
        f = 220 * 2 ** (t / t[-1] * 2)
        tone = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.25
        noise = np.convolve(rng.normal(0, 1, n), np.ones(5) / 5, 'same') * 0.25
        return (tone + noise) * (t / t[-1]) ** 2
    if kind == 'shimmer':
        out = np.zeros(int(2.2 * SR))
        for i, f in enumerate([880, 1108.7, 1318.5, 1760, 2217.5]):
            n = int(1.6 * SR); t = np.arange(n) / SR; s0 = int(i * 0.09 * SR)
            out[s0:s0 + n] += np.sin(2 * np.pi * f * t) * env(n, 0.003, 0.5) * 0.22
        return out
    raise ValueError(kind)

def drone(dur, base=55.0, gain=0.12):
    n = int(dur * SR); t = np.arange(n) / SR
    lfo = 0.6 + 0.4 * np.sin(2 * np.pi * 0.11 * t)
    s = (np.sin(2 * np.pi * base * t) + 0.6 * np.sin(2 * np.pi * base * 1.5 * t + 1)
         + 0.35 * np.sin(2 * np.pi * base * 2.003 * t) + 0.2 * np.sin(2 * np.pi * base * 3.01 * t))
    fade = np.minimum(1, t / 0.02) * np.minimum(1, (dur - t) / 0.05)
    return s * lfo * fade * gain

def mix(dur, events, base=55.0, bed=0.12):
    out = drone(dur, base, bed)
    n = len(out)
    for tm, kind, g in events:
        s = sfx(kind) * g; i = int(tm * SR)
        if i >= n:
            continue
        m = min(len(s), n - i); out[i:i + m] += s[:m]
    return out
