# Long-form video pipeline (The Eureka Archive)

Narrated, animated 16:9 history videos (13-16 min). Everything is drawn in code with skia; narration is Kokoro TTS
(voice am_michael). Scripts live in `scripts/NN-slug.json` (see SCRIPT_SPEC.md); visuals in `videos/vNN.py`.

## Environment
    PY=/tmp/claude-0/-home-claude-brain-test-shorts/af1793d0-3a00-532c-9377-5fd603bca41b/scratchpad/ttsenv/bin/python
    cd /home/claude/brain-test-shorts/code/longform
    HF_HUB_DISABLE_XET=1 $PY build.py 01-pyramids --stills            # TTS (cached) + contact sheets in build/<slug>/stills/
    HF_HUB_DISABLE_XET=1 $PY build.py 01-pyramids --stills --beats 0-12
    HF_HUB_DISABLE_XET=1 $PY build.py 01-pyramids                     # full render (~10-15 min) -> build/<slug>/video.mp4
Outputs in build/<slug>/: video.mp4, thumbnail.png (1280x720), captions.srt, description.txt, meta.json (title, tags, chapters).
Only ONE full render may run at a time on this 2-CPU machine.

## The video module videos/vNN.py
    from lf import *            # everything below
    DEFAULT_STYLE = 'teal'      # background per beat: teal night paper sand red dark snow sky
    STYLE = {3: 'sand', 4: 'sand'}
    MOOD = 'mystery'            # music: 'mystery' or 'wonder'
    def b0(c, t, dur, ctx): ...  # draw beat 0 (index into script['beats'])
    VIS = {0: b0, 1: b1, ...}    # every beat should have a visual; missing ones fall back to a plain text statement
    def thumbnail(c): ...        # 1280x720 canvas
    # optional: chapter_card(c, t, dur, number, title) and outro(c, t, dur) to override the defaults

A visual is `fn(c, t, dur, ctx)`: draw on skia canvas `c` (1920x1080) at time `t` seconds into a beat lasting `dur`.
`ctx` = {'beat': script entry, 'i': index, 'chapter': name, 'T': global seconds}. The background, grain, vignette,
crossfades between beats and chapter cards are added by the builder. Keep drawing code fast (it runs 30x per second).

## lf.py toolkit (read lf.py for signatures)
Timing: `prog(t, start, length, fn)`, `stagger(t, i, ...)`, `fade_io(t, dur)`, easings `smooth ease_out ease_in ease_io back`, `lerp clamp`.
Camera: `with cam(c, t, dur, zoom=(1, 1.08), pan=((0,0),(-40,10))):` wrap every beat in a slow move.
Text: `text(c, s, x, y, size, name='sans'|'serif'|'black'|'hand'|'mono', weight, color, align, alpha, maxw, reveal=0..1)`
  ('*word*' = amber accent; y is the first baseline), `kicker`, `text_height`.
Layouts: `big_text`, `counter`, `stat_row`, `quote`, `bullet_list(marks=['check','cross',None])`, `timeline`,
  `compare(left_fn, right_fn)`, `chapter_card`, `lower_third`.
Map: `to_xy = map_view(c, t, dur, focus=('eg',), highlight=..., pins=[(fx, fy, 'label')], routes=[[(fx,fy),...]], labels=[...])`
  (fx, fy are 0..1 fractions of the focus countries' bounding box; iso2 codes like 'eg','us','ru','it','gr','tr','gb','fr','de').
Shapes: `poly rrect line polyline arrow circle glow pulse_ring path shade`.
Props: `person crowd block pyramid boat water paper qmark magnifier check cross gear mountain tent snowfall column arch flame scroll letters_grid`.
Colours: PAL keys bg bg2 panel panel2 amber gold cream paper text muted ink red blue green sand stone sky night white black
  (or any (r,g,b) tuple). `P(color, alpha, stroke=w)` makes a paint for raw skia calls (c.drawPath, c.drawCircle...).
Add your own helper props inside your vNN.py; if a prop is generally useful, it may be added to lf.py (do not break existing signatures).

## Quality bar (reach + retention)
- Something moves on screen at all times; a new visual element at least every 4-6 seconds; wrap every beat in `cam()`.
- Illustrate what the narrator is saying at that moment (the noun, the place, the number). Generic text cards are the
  fallback, not the norm: aim for at most ~20% of beats as pure text. Use maps for places, timelines for dates,
  counters for numbers, diagrams/cutaways for "how it works", myth-vs-evidence with cross/check marks.
- On-screen text: short (max ~8 words) except quotes. Big, high contrast, never clipped or overlapping.
- The cold open must be the most visually striking minute of the video.
- Keep the look consistent: flat shapes, teal/amber palette, cream text, soft shadows; no photo-realism, no real faces,
  no logos, no copyrighted artwork.
- Thumbnail: one bold central image + the script's 2-4 thumbnail words, huge (black font), high contrast, readable at
  160 px wide; add one curiosity cue (red circle/arrow, question mark, crack, glow). Not cluttered.

## QA before a full render
Run `--stills`, then open every contact sheet image (Read tool) and fix: clipped or overlapping text, empty or
dull frames, visuals that don't match the narration, beats that fell back to the default, error lines printed as
"beat N visual error". Re-run stills for the beats you changed. Then render, then spot-check a few frames of the final
video with ffmpeg (`ffmpeg -ss 123 -i build/<slug>/video.mp4 -frames:v 1 /tmp/x.jpg`).
