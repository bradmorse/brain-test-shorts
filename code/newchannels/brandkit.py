"""Avatar (800), banner (2560x1440, text inside the 1546x423 safe area) and watermark (150) for both channels -> media/newchannels/<brand>/"""
from sv import *
OUT = os.path.join(HERE, '..', '..', 'media', 'newchannels')
def save(w, h, fn, path, clear=False):
    s = skia.Surface(w, h); c = s.getCanvas(); fn(c); s.makeImageSnapshot().save(path, skia.kPNG)
for b, bgc, ring, mp in (('otter', TEAL, SUN, (400, 1090, 1.95)), ('magpie', VIOLET, PINK, (330, 1020, 1.95))):
    B = BR_[b]; d = os.path.join(OUT, b); os.makedirs(d, exist_ok=True)
    def av(c, b=b, B=B):
        c.drawPaint(P(bgc)); circle(c, 400, 400, 330, ring); circle(c, 400, 400, 300, CREAM if b == 'otter' else (120, 60, 190)); B['fn'](c, *mp[:2], mp[2], 0.5, 0.35)
    def bn(c, b=b, B=B):
        c.drawPaint(P(bgc)); n = 24
        for i in range(n): u = i * 2 * math.pi / n; poly(c, [(1280, 720), (1280 + 2200 * math.cos(u), 720 + 2200 * math.sin(u)), (1280 + 2200 * math.cos(u + 0.13), 720 + 2200 * math.sin(u + 0.13))], ring, 0.13)
        c.save(); c.clipRect(skia.Rect(0, 0, 2560, 932)); B['fn'](c, 725, 960, 0.98, 0.5, 0.3, wave=True); c.restore()
        sz = 170 if b == 'otter' else 128; txt(c, B['name'], 1470, 735, sz, B['head'], WHITE, 1, INK if b == 'magpie' else NAVY, 26); w = tw(B['tag'], 'body', 42) + 70; rrect(c, 1470 - w / 2, 790, w, 80, 40, B['acc']); txt(c, B['tag'], 1470, 845, 42, 'body', WHITE if b == 'otter' else INK)
    save(800, 800, av, f'{d}/avatar.png'); save(2560, 1440, bn, f'{d}/banner.png')
    save(150, 150, lambda c: (c.scale(150 / 800, 150 / 800), av(c)), f'{d}/watermark.png'); print(d)
