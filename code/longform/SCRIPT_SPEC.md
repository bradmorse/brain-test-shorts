# Long-form script spec (The Eureka Archive)

Channel: The Eureka Archive (@TheEurekaArchive): history of discoveries, codes, mysteries and great minds, told with evidence.
Narrator: an AI voice (Kokoro "am_michael", US male, ~146 words/min). Visuals are animated flat 2D illustrations,
maps, diagrams and kinetic text drawn in code (teal #0F3B3A / amber #FFB627 palette). No photos or film footage.

## Goals
Reach the largest possible audience and keep viewers watching to the end.

## Length and pacing
- 1,900-2,300 words of narration (about 13-16 minutes).
- Cold open (first 30-45 s): start inside the mystery with a vivid concrete image, state the question, raise the stakes,
  promise the answer ("by the end of this video you'll know..."). No channel intro, no "welcome back", no subscribe ask here.
- Then 5-7 chapters. Each chapter opens with a mini-hook and ends with an open loop that pulls into the next one.
- Re-hook roughly every 60-90 seconds ("but that's not the strangest part", a surprising number, a twist).
- Payoff: answer the question clearly near the end, with the evidence. Final 20-30 s: a satisfying closing line and a
  one-sentence tease that the channel has more mysteries like this (no long outro).

## Writing for the ear
- Short sentences, active voice, concrete images, second person where natural ("Imagine you're standing...").
- Spell out anything a voice engine might misread: write "about two and a half million" not "~2.5M"; write years as numbers (1889 is fine).
- Put hard names in `pronounce` with a phonetic respelling the narrator should say (e.g. "Müller-Lyer": "Mueller Leer").

## Accuracy (non-negotiable)
- Every factual claim must be supported by a reliable source (peer-reviewed paper, museum/university, major news outlet,
  reputable reference). List sources with URLs in `sources`.
- Present fringe ideas only as claims, and say what the evidence shows. Never overclaim ("finally solved") when the
  evidence is suggestive; say "the best evidence points to...".
- No invented quotes. Quote real people only with sourced wording; otherwise paraphrase.

## Visual direction (for each beat)
Each beat is 1-3 sentences (6-15 s of narration) with a `visual` that a programmer can draw as flat 2D animation:
diagrams, cutaways, maps (country outlines from a world map), timelines, counters, kinetic text, simple silhouettes,
icons and props (blocks, ramps, boats, papyrus, tents, scrolls, gears...). Be specific about what appears and what
moves. Change the picture at least every beat. Never require real photos, real faces or copyrighted artwork.

## Output: one JSON file
{
  "slug": "01-pyramids",
  "title_options": ["...5 honest, curiosity-driven titles under 70 characters..."],
  "title": "the best one",
  "thumbnail": {"text": "2-4 punchy words", "concept": "one bold central image, high contrast, what to draw"},
  "description_hook": "2-3 sentence YouTube description opening (no hashtags spam; 3 relevant hashtags at end)",
  "tags": ["10-15 search tags"],
  "pronounce": {"Name as written": "phonetic respelling"},
  "beats": [{"chapter": "Cold open", "say": "narration", "visual": "what to draw and animate"}, ...],
  "sources": [{"claim": "short", "title": "page title", "url": "https://..."}]
}
`chapter` repeats the same name for every beat in that chapter; use "Cold open" for the first chapter.
