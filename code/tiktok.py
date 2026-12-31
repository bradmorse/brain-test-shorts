"""TikTok cuts in The Eureka Archive's brand look (same teal / amber / bulb logo as the YouTube channel).

  python tiktok.py stills            # QA stills -> stills_tt/
  python tiktok.py render            # out_tt/NN Name.mp4, numbered in posting order
  python tiktok.py render "09 Spot the Difference"

It reuses videos2/4/5.py and swaps the old navy/yellow for the brand colours, adds the logo badge
(TikTok has no channel watermark) and replaces the old black ending with a branded share + follow card.
"""
import sys, os, re, types
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
T = '(15, 59, 58)'
SWAP = {'(14, 18, 32)': T, '(16, 20, 38)': T, '(14, 14, 20)': T, '(14, 14, 22)': T, '(14, 16, 26)': T, '(16, 18, 28)': T,
        '(16, 18, 30)': T, '(18, 20, 34)': T, '(10, 10, 14)': T, '(12, 14, 24)': T,
        '(48, 54, 78)': '(22, 75, 73)', '(235, 235, 240)': '(207, 227, 225)', 'YELLOW = (255, 210, 63)': 'YELLOW = (255, 182, 39)',
        # sunset stare test: teal around the panel instead of black
        'f = np.zeros((H, W, 3), np.uint8); f[Y:Y + h, X:X + w] = (pic * mask).astype(np.uint8)':
        'f = plain((15, 59, 58)); f[Y:Y + h, X:X + w] = (pic * mask + np.array([15, 59, 58], np.float32) * (1 - mask)).astype(np.uint8)',
        '(205, 210, 222)': '(207, 227, 225)', '(150, 155, 170)': '(207, 227, 225)'}

def load(name):
    src = open(os.path.join(HERE, name + '.py')).read()
    for a, b in SWAP.items():
        src = src.replace(a, b)
    m = types.ModuleType(name); m.__file__ = os.path.join(HERE, name + '.py'); sys.modules[name] = m
    exec(compile(src, m.__file__, 'exec'), m.__dict__)
    return m

E = load('engine')
import numpy as np, cv2
from PIL import Image
E.FONTS['serif'] = os.path.join(HERE, 'longform', 'fonts', 'DMSerifDisplay-Regular.ttf')
TEAL = (15, 59, 58); AMBER = (255, 182, 39); MINT = (207, 227, 225); CX = E.CX

def badge(size):
    """The channel avatar as a round sprite."""
    S = 4; im = Image.open(os.path.join(HERE, '..', 'media', 'brand', 'eureka-archive-avatar.png')).convert('RGB').resize((size * S, size * S), Image.LANCZOS)
    m = np.zeros((size * S, size * S), np.uint8); cv2.circle(m, (size * S // 2,) * 2, size * S // 2 - 2, 255, -1, cv2.LINE_AA)
    a = np.dstack([np.array(im), m])
    return np.array(Image.fromarray(a, 'RGBA').resize((size, size), Image.LANCZOS))

BUG, BIG = badge(88), badge(250)
NAME = E.text_sprite('The Eureka Archive', 92, fname='serif', fill=AMBER, stroke=0, maxw=900)
FOLLOW = E.text_sprite('FOLLOW FOR A NEW ONE EVERY DAY', 42, fname='black', fill=MINT, stroke=0, maxw=900)

def end_card(f, t, t0, text):
    if t < t0:
        return
    p = E.ease_io((t - t0) / 0.3); f[:] = (f * (1 - p) + np.array(TEAL, np.float32) * p).astype(np.uint8)
    E.show(f, BIG, CX, 520, t, t0 + 0.05)
    E.show(f, E.text_sprite(text, 90, maxw=760, accent=AMBER), CX, 850, t, t0 + 0.12)
    E.show(f, NAME, CX, 1130, t, t0 + 0.3); E.show(f, FOLLOW, CX, 1225, t, t0 + 0.45)
E.end_card = end_card

mods = {n: load(n) for n in ('videos', 'videos2', 'videos3', 'videos4', 'videos5')}
v5 = mods['videos5']; TAIL5 = 2.5
LOOP5 = v5.TR; v5.D = v5.TR + TAIL5            # batch 5: end card replaces the loop-back frame

# posting order: strongest formats first, illusion / puzzle alternating (key, on-screen ending)
PLAN = [('09 Spot the Difference', None), ('28 Stare Test Sunset', None), ('34 Night City Differences', 'SEND THIS TO SOMEONE WHO MISSED ONE'),
        ('06 Pink Dots', None), ('24 Spinning Rings', None), ('35 Underwater Differences', 'SEND THIS TO SOMEONE WHO MISSED ONE'),
        ('07 Count the Squares', None), ('08 Say the Color', None), ('22 Count the Cubes', None), ('32 Sad Face', 'SAVE THIS & TEST YOUR FRIENDS'),
        ('26 Hidden Triangle', None), ('39 Space Differences', 'SEND THIS TO SOMEONE WHO MISSED ONE'),
        ('38 Odd Clock', 'SAVE THIS & TEST YOUR FRIENDS'), ('37 Count the Rectangles', 'SEND THIS TO SOMEONE WHO SAID 6')]

def make(key, cta):
    for n in ('videos2', 'videos4', 'videos5'):
        if key in mods[n].VIDEOS:
            mk, times = mods[n].VIDEOS[key]; break
    dur, inner, audio = mk('tt')
    if n == 'videos5':
        t0 = LOOP5
        audio = E.mix(dur, [(t0 + 0.12, 'pop', 1.0)], 52, 0.0) + audio
        def base(t):
            f = inner(min(t, t0 - 1e-3)); end_card(f, t, t0, cta); return f
    else:
        t0 = dur - mods['videos'].TT_EXTRA; base = inner
    def draw(t):
        f = base(t)
        if t < t0 + 0.05:
            E.blit(f, BUG, 66, 215)
        return f
    return dur, draw, audio, times, t0

if __name__ == '__main__':
    mode = sys.argv[1]; only = sys.argv[2:]
    os.makedirs('out_tt', exist_ok=True); os.makedirs('stills_tt', exist_ok=True)
    for i, (key, cta) in enumerate(PLAN, 1):
        if only and key not in only:
            continue
        dur, draw, audio, times, t0 = make(key, cta)
        name = f'{i:02d} {key[3:]}'
        if mode == 'stills':
            for k, t in enumerate([1.0, t0 * 0.55, t0 - 0.6, dur - 0.3]):
                cv2.imwrite(f'stills_tt/{name}_{k}.jpg', cv2.resize(cv2.cvtColor(draw(t), cv2.COLOR_RGB2BGR), (270, 480), interpolation=cv2.INTER_AREA))
        else:
            E.render(f'out_tt/{name}.mp4', dur, draw, audio)
        print('done', name, round(dur, 1), flush=True)
