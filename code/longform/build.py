"""Build a long-form video from scripts/<slug>.json + videos/v<NN>.py

  python build.py 01-pyramids --stills        # contact sheets of every beat (fast QA)
  python build.py 01-pyramids --stills --beats 10-20
  python build.py 01-pyramids                 # full render -> build/<slug>/video.mp4 (+ srt, chapters, meta, thumbnail)

Run with the TTS venv python (Python 3.12 with kokoro, skia-python, soundfile) and HF_HUB_DISABLE_XET=1.
"""
import os, sys, json, math, hashlib, importlib.util, subprocess, wave, argparse, time
import numpy as np
import skia
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lf
from lf import W, H, FPS

HERE = os.path.dirname(os.path.abspath(__file__))
VOICE, VSR = 'am_michael', 24000
SR = 48000
GAP = 0.32          # silence after each beat
CARD = 2.4          # chapter card length (no narration)
OUTRO = 16.0        # end-screen time
TRANS = 0.33        # crossfade between beats


def load(slug):
    script = json.load(open(os.path.join(HERE, 'scripts', slug + '.json')))
    nn = slug.split('-')[0]
    vpath = os.path.join(HERE, 'videos', f'v{nn}.py')
    mod = None
    if os.path.exists(vpath):
        spec = importlib.util.spec_from_file_location(f'v{nn}', vpath); mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
    return script, mod


# ---------------- narration ----------------
_pipe = None
def tts(text, out):
    global _pipe
    if os.path.exists(out):
        return
    if _pipe is None:
        import warnings; warnings.filterwarnings('ignore')
        from kokoro import KPipeline
        _pipe = KPipeline(lang_code='a', repo_id='hexgrad/Kokoro-82M')
    import soundfile as sf
    chunks = [np.asarray(a) for _, _, a in _pipe(text, voice=VOICE, speed=1.0)]
    audio = np.concatenate(chunks) if chunks else np.zeros(VSR // 2)
    sf.write(out, audio, VSR)

def spoken(say, pronounce):
    for k in sorted(pronounce, key=len, reverse=True):
        say = say.replace(k, pronounce[k])
    return say.replace('*', '')


def plan(script, workdir):
    """Return a list of segments: dict(kind, start, dur, beat_index, chapter, chapter_no, voice_path, voice_start)."""
    import soundfile as sf
    os.makedirs(os.path.join(workdir, 'tts'), exist_ok=True)
    pron = script.get('pronounce', {})
    segs, T, chap, chap_no = [], 0.0, None, 0
    for i, b in enumerate(script['beats']):
        if b['chapter'] != chap:
            chap = b['chapter']
            if i > 0:
                chap_no += 1
                segs.append(dict(kind='card', start=T, dur=CARD, chapter=chap, chapter_no=chap_no, beat_index=i))
                T += CARD
        txt = spoken(b['say'], pron)
        h = hashlib.md5((VOICE + txt).encode()).hexdigest()[:10]
        vp = os.path.join(workdir, 'tts', f'b{i:03d}_{h}.wav')
        tts(txt, vp)
        n = sf.info(vp).frames / VSR
        lead = 0.25 if i == 0 else 0.0
        segs.append(dict(kind='beat', start=T, dur=lead + n + GAP, chapter=chap, chapter_no=chap_no, beat_index=i,
                         voice=vp, voice_start=T + lead, voice_len=n))
        T += lead + n + GAP
    segs.append(dict(kind='outro', start=T, dur=OUTRO, chapter='End', chapter_no=chap_no, beat_index=len(script['beats'])))
    return segs


# ---------------- frames ----------------
def frame_drawer(script, mod, segs):
    vis = getattr(mod, 'VIS', {}) if mod else {}
    style = getattr(mod, 'STYLE', {}) if mod else {}
    default_style = getattr(mod, 'DEFAULT_STYLE', 'teal') if mod else 'teal'
    card_fn = getattr(mod, 'chapter_card', None)
    outro_fn = getattr(mod, 'outro', None)
    beats = script['beats']

    def draw(c, seg, t, T):
        if seg['kind'] == 'card':
            lf.background(c, T, style.get(('card', seg['beat_index']), default_style))
            (card_fn or lf.chapter_card)(c, t, seg['dur'], seg['chapter_no'], seg['chapter'])
            return
        if seg['kind'] == 'outro':
            lf.background(c, T, default_style)
            if outro_fn:
                outro_fn(c, t, seg['dur'])
            else:
                default_outro(c, t, seg['dur'])
            return
        i = seg['beat_index']
        lf.background(c, T, style.get(i, default_style))
        ctx = dict(beat=beats[i], i=i, chapter=seg['chapter'], T=T)
        fn = vis.get(i, lf.default_visual)
        try:
            fn(c, t, seg['dur'], ctx)
        except Exception as e:
            print(f'  beat {i} visual error: {e!r}', file=sys.stderr)
            lf.default_visual(c, t, seg['dur'], ctx)
    return draw

def default_outro(c, t, dur):
    a = lf.fade_io(t, dur, 0.5, 0.8)
    lf.text(c, 'The Eureka Archive', W / 2, 200, 84, 'serif', 400, 'amber', alpha=a)
    lf.text(c, 'More mysteries, decoded with evidence', W / 2, 270, 38, 'sans', 600, 'muted', alpha=a)
    # space for YouTube end-screen elements (two videos + subscribe)
    for k in range(2):
        lf.rrect(None or c, 250 + k * 760, 400, 660, 372, 20, None, a * 0.6, stroke=('amber', 3))
    lf.circle(c, W / 2, 920, 70, 'amber', a * 0.25, stroke=3)


def segment_at(segs, T, idx_hint=0):
    i = idx_hint
    while i < len(segs) - 1 and T >= segs[i]['start'] + segs[i]['dur']:
        i += 1
    return i


def render_video(script, mod, segs, out, only=None):
    draw = frame_drawer(script, mod, segs)
    buf = np.zeros((H, W, 4), np.uint8)
    surf = skia.Surface(buf, colorType=skia.kRGBA_8888_ColorType)
    c = surf.getCanvas()
    total = segs[-1]['start'] + segs[-1]['dur']
    nfr = int(math.ceil(total * FPS))
    ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x{H}', '-r', str(FPS),
                           '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', '-threads', '2', out],
                          stdin=subprocess.PIPE)
    prev_last = None; si = 0; cur = -1; t0 = time.time()
    for f in range(nfr):
        T = f / FPS
        si = segment_at(segs, T, si)
        seg = segs[si]
        if si != cur:
            prev_last = buf.copy() if f else None
            cur = si
        t = T - seg['start']
        c.save(); draw(c, seg, t, T); c.restore()
        lf.finish(c, T)
        c.flush()
        if prev_last is not None and t < TRANS:
            p = lf.smooth(t / TRANS)
            np.copyto(buf, (buf.astype(np.uint16) * int(p * 256) + prev_last.astype(np.uint16) * int((1 - p) * 256) >> 8).astype(np.uint8))
        ff.stdin.write(buf.tobytes())
        if f % (FPS * 60) == 0 and f:
            el = time.time() - t0
            print(f'  {T/60:.1f}/{total/60:.1f} min rendered ({f/el:.1f} fps)', flush=True)
    ff.stdin.close(); ff.wait()
    return total


def stills(script, mod, segs, outdir, beats=None):
    """Contact sheets: each beat at 35% and 85% of its length."""
    os.makedirs(outdir, exist_ok=True)
    draw = frame_drawer(script, mod, segs)
    buf = np.zeros((H, W, 4), np.uint8)
    surf = skia.Surface(buf, colorType=skia.kRGBA_8888_ColorType); c = surf.getCanvas()
    import cv2
    tiles = []
    for seg in segs:
        if beats and not (seg['kind'] == 'beat' and seg['beat_index'] in beats):
            continue
        for fr in (0.35, 0.85):
            t = seg['dur'] * fr; T = seg['start'] + t
            c.save(); draw(c, seg, t, T); c.restore(); lf.finish(c, T); c.flush()
            img = cv2.resize(cv2.cvtColor(buf, cv2.COLOR_RGBA2BGR), (640, 360), interpolation=cv2.INTER_AREA)
            lab = f"{seg['kind']} {seg['beat_index']} @{fr:.2f}"
            cv2.putText(img, lab, (8, 22), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 3); cv2.putText(img, lab, (8, 22), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)
            tiles.append(img)
    files = []
    for k in range(0, len(tiles), 12):
        grp = tiles[k:k + 12]
        while len(grp) < 12:
            grp.append(np.zeros_like(tiles[0]))
        rows = [np.hstack(grp[r * 3:(r + 1) * 3]) for r in range(4)]
        fn = os.path.join(outdir, f'sheet_{k // 12:02d}.jpg'); cv2.imwrite(fn, np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 82]); files.append(fn)
    return files


# ---------------- audio ----------------
def music_bed(total, seed=1, mood='mystery'):
    """Soft evolving pad (procedural, original). Returns stereo float32 at 48 kHz."""
    n = int(total * SR); t = np.arange(n) / SR
    out = np.zeros((n, 2), np.float32)
    A = 220.0
    prog_ = {'mystery': [[0, 3, 7], [-4, 0, 3], [-2, 2, 5], [-5, -1, 2]],
             'wonder': [[0, 4, 7], [-3, 0, 4], [5, 9, 12], [2, 5, 9]]}[mood]
    bar = 8.0
    rng = np.random.default_rng(seed)
    for k in range(int(total / bar) + 2):
        ch = prog_[k % len(prog_)]
        s0 = int((k * bar - 1.5) * SR); s1 = int(((k + 1) * bar + 2.5) * SR)
        s0c, s1c = max(0, s0), min(n, s1)
        if s1c <= s0c:
            continue
        tt = (np.arange(s0c, s1c) - s0) / SR; L = (s1 - s0) / SR
        envl = np.clip(np.minimum(tt / 2.5, (L - tt) / 2.5), 0, 1) ** 1.5
        sig = np.zeros((len(tt), 2), np.float32)
        for j, semi in enumerate(ch + [ch[0] - 12]):
            f = A / 2 * 2 ** (semi / 12)
            for det, pan in ((-0.15, 0.3), (0.15, 0.7)):
                ph = rng.random() * 6.28
                w = np.sin(2 * np.pi * (f + det) * tt + ph) + 0.25 * np.sin(2 * np.pi * 2 * (f + det) * tt + ph) + 0.08 * np.sin(2 * np.pi * 3 * (f + det) * tt)
                sig[:, 0] += w * (1 - pan); sig[:, 1] += w * pan
        lfo = 0.8 + 0.2 * np.sin(2 * np.pi * 0.07 * tt)[:, None]
        out[s0c:s1c] += sig * envl[:, None] * lfo * 0.05
    # slow low pulse for momentum
    beat = 2.0
    for k in range(int(total / beat)):
        s = int(k * beat * SR); m = min(n - s, int(0.5 * SR))
        if m <= 0:
            break
        tt = np.arange(m) / SR
        out[s:s + m] += (np.sin(2 * np.pi * (55 * np.exp(-tt * 3)) * tt) * np.exp(-tt * 7) * 0.05)[:, None]
    return out

def whoosh(dur=0.9, seed=2):
    n = int(dur * SR); rng = np.random.default_rng(seed)
    x = np.convolve(rng.normal(0, 1, n), np.ones(12) / 12, 'same')
    tt = np.arange(n) / n
    return (x * np.sin(np.pi * tt) ** 2 * 0.25).astype(np.float32)

def boom(dur=1.6):
    n = int(dur * SR); tt = np.arange(n) / SR
    return (np.sin(2 * np.pi * np.cumsum(70 * np.exp(-tt * 3) + 35) / SR) * np.exp(-tt * 2.2) * 0.35).astype(np.float32)

def build_audio(segs, total, workdir, mood):
    import soundfile as sf
    n = int(total * SR) + SR
    voice = np.zeros(n, np.float32); sfx = np.zeros(n, np.float32)
    for s in segs:
        if s['kind'] == 'beat':
            a, sr = sf.read(s['voice'], dtype='float32')
            if a.ndim > 1:
                a = a.mean(1)
            a = np.interp(np.arange(int(len(a) * SR / sr)) * sr / SR, np.arange(len(a)), a).astype(np.float32)
            st = int(s['voice_start'] * SR); voice[st:st + len(a)] += a[:n - st]
        elif s['kind'] == 'card':
            st = int(max(0, s['start'] - 0.35) * SR); w = whoosh(); sfx[st:st + len(w)] += w[:n - st]
            st = int(s['start'] * SR); b = boom(); sfx[st:st + len(b)] += b[:n - st] * 0.8
    mus = music_bed(n / SR, mood=mood)[:n]
    # duck music under narration (envelope follower)
    env = np.abs(voice)
    k = int(0.25 * SR); env = np.convolve(env, np.ones(k) / k, 'same')
    duck = 1.0 - 0.55 * np.clip(env / 0.02, 0, 1)
    duck = np.convolve(duck, np.ones(int(0.3 * SR)) / int(0.3 * SR), 'same')
    mix = mus * duck[:, None] + (voice * 1.0 + sfx)[:, None]
    path = os.path.join(workdir, 'mix.wav')
    sf.write(path, mix, SR)
    final = os.path.join(workdir, 'mix_norm.wav')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', path, '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', str(SR), final], check=True)
    return final


# ---------------- text outputs ----------------
def fmt_ts(x, srt=False):
    h, r = divmod(x, 3600); m, s = divmod(r, 60)
    if srt:
        return f'{int(h):02d}:{int(m):02d}:{int(s):02d},{int((s - int(s)) * 1000):03d}'
    return f'{int(h)}:{int(m):02d}:{int(s):02d}' if h else f'{int(m)}:{int(s):02d}'

def write_srt(script, segs, path):
    import re
    out, k = [], 1
    for s in segs:
        if s['kind'] != 'beat':
            continue
        say = script['beats'][s['beat_index']]['say'].replace('*', '')
        sents = [x for x in re.split(r'(?<=[.!?])\s+', say) if x]
        chunks = []
        for x in sents:  # split long sentences for readability
            words = x.split()
            while len(words) > 16:
                chunks.append(' '.join(words[:12])); words = words[12:]
            chunks.append(' '.join(words))
        tot = sum(len(x) for x in chunks) or 1; t = s['voice_start']
        for x in chunks:
            d = s['voice_len'] * len(x) / tot
            out.append(f'{k}\n{fmt_ts(t, True)} --> {fmt_ts(t + d, True)}\n{x}\n'); k += 1; t += d
    open(path, 'w').write('\n'.join(out))

def chapters(script, segs):
    res = []
    for s in segs:
        if s['kind'] == 'card' or (s['kind'] == 'beat' and s['beat_index'] == 0):
            name = s['chapter'] if s['chapter'] != 'Cold open' else script.get('cold_open_chapter', 'The mystery')
            res.append((0.0 if not res else s['start'], name))
    return res

def write_meta(script, segs, workdir):
    ch = chapters(script, segs)
    chap_txt = '\n'.join(f'{fmt_ts(t)} {n}' for t, n in ch)
    hook = script['description_hook'].strip()
    tags_line = ''
    if '#' in hook:
        pass
    src = [f"- {s['title']}: {s['url']}" for s in script.get('sources', [])]
    desc = f"{hook}\n\nChapters\n{chap_txt}\n\nSources\n" + '\n'.join(src)
    desc += "\n\nNarration is AI-generated. Animation by The Eureka Archive."
    if len(desc) > 4900:
        keep = []
        for line_ in src:
            if len(f"{hook}\n\nChapters\n{chap_txt}\n\nSources\n" + '\n'.join(keep + [line_])) > 4700:
                break
            keep.append(line_)
        desc = f"{hook}\n\nChapters\n{chap_txt}\n\nSources\n" + '\n'.join(keep) + "\n\nNarration is AI-generated. Animation by The Eureka Archive."
    meta = dict(title=script['title'], description=desc, tags=script.get('tags', []), chapters=ch,
                duration=segs[-1]['start'] + segs[-1]['dur'])
    json.dump(meta, open(os.path.join(workdir, 'meta.json'), 'w'), indent=2, ensure_ascii=False)
    open(os.path.join(workdir, 'description.txt'), 'w').write(desc)
    return meta

def render_thumbnail(mod, path):
    if not mod or not hasattr(mod, 'thumbnail'):
        return None
    TW, TH = 1280, 720
    buf = np.zeros((TH, TW, 4), np.uint8)
    surf = skia.Surface(buf, colorType=skia.kRGBA_8888_ColorType); c = surf.getCanvas()
    mod.thumbnail(c); c.flush()
    import cv2
    cv2.imwrite(path, cv2.cvtColor(buf, cv2.COLOR_RGBA2BGR))
    return path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('slug'); ap.add_argument('--stills', action='store_true'); ap.add_argument('--beats', default='')
    ap.add_argument('--mood', default=None)
    a = ap.parse_args()
    script, mod = load(a.slug)
    workdir = os.path.join(HERE, 'build', a.slug); os.makedirs(workdir, exist_ok=True)
    t0 = time.time()
    segs = plan(script, workdir)
    total = segs[-1]['start'] + segs[-1]['dur']
    print(f'planned {len(segs)} segments, {total/60:.1f} min (tts {time.time()-t0:.0f}s)', flush=True)
    render_thumbnail(mod, os.path.join(workdir, 'thumbnail.png'))
    if a.stills:
        beats = None
        if a.beats:
            lo, hi = (int(x) for x in a.beats.split('-')); beats = set(range(lo, hi + 1))
        for fn in stills(script, mod, segs, os.path.join(workdir, 'stills'), beats):
            print(fn)
        return
    mood = a.mood or (getattr(mod, 'MOOD', 'mystery') if mod else 'mystery')
    vid = os.path.join(workdir, 'video_noaudio.mp4')
    render_video(script, mod, segs, vid)
    aud = build_audio(segs, total, workdir, mood)
    final = os.path.join(workdir, 'video.mp4')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', vid, '-i', aud, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac',
                    '-b:a', '192k', '-shortest', '-movflags', '+faststart', final], check=True)
    write_srt(script, segs, os.path.join(workdir, 'captions.srt'))
    meta = write_meta(script, segs, workdir)
    print(f'done: {final} ({meta["duration"]/60:.1f} min) in {(time.time()-t0)/60:.1f} min')


if __name__ == '__main__':
    main()
