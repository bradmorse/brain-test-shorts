# Two new mascot channels (prepared Dec 31, 2026; NOT launched)

Status (Dec 31, 12:24 PM): Brad CONFIRMED the name Handy Otter. Pop Magpie is SHELVED; don't work on it unless he asks. Handy Otter has a brand kit and 3 sample videos. YouTube channel created by Brad Dec 31: name Handy Otter (renamed from TheHandyOtter Dec 31; one more name change allowed within 14 days), handle @TheHandyOtter, id UC41ZB3oyrgy3lPj-MjffK5Q. Banner, picture, description published; no watermark set (Brad wasn't asked). TikTok account not created yet. Both channels are on the same login, so always open Studio with the full /channel/ID/ address (checked: Eureka's still opens while Handy Otter is the active channel) and check the channel name before uploading. Rejected after checks: Awesome Otter (plain handles taken), Handy Panda (7+ channels, businesses). 'HANDY' alone has US trademark registrations: suggest a proper check before merch.

| | Handy Otter | Pop Magpie |
|---|---|---|
| Topic | One tested, sourced household tip a day | Daily pop culture news, "just the shiny bits" |
| Voice / look | Kokoro am_puck; cream, teal, coral; Lilita One | Kokoro af_heart; violet, pink, lemon; Bowlby One |
| Name check Dec 31 | No exact match on YouTube; @handyotter free on YouTube and not found on TikTok | No exact match on YouTube; @popmagpie free on YouTube and not found on TikTok |
| Kit | media/newchannels/otter | media/newchannels/magpie |

The name check was a search, not a trademark clearance. "Popcorn Dispatch" was dropped: TikTok already has one with the same concept.

## How to make videos
code/newchannels: `python shows.py stills|render [name]` with the TTS venv python and HF_HUB_DISABLE_XET=1. sv.py = engine, mascots, captions. shows.py = scripts + scenes + sources. brandkit.py = avatar, banner, watermark.

## Rules
Both: a new drawing and a real angle for every video. YouTube's July 2026 "inauthentic content" guidance blocks monetization of content that looks templated or repetitive across a channel. Do not batch near-identical videos.

Handy Otter: at least two independent sources per tip, prefer food science, universities, test kitchens, utilities. Skip disputed hacks (tomato stem-down storage is disputed). No mixing cleaning chemicals, no electrical work beyond switches, no health, money or legal tips. Say the safety step out loud.

Pop Magpie: two reputable sources per story, one of them primary where possible (studio, network, chart owner), published within 48 hours; put the "as of" date in the description. Zeitblatt's Dec 31 page looked unreliable, so do not use it. Released work, dates, charts, box office, awards. No rumors, private lives, health, deaths, crimes or minors. No clips, posters, logos, character art, song audio, lyrics or likenesses: original drawings only. Stories go stale: publish the same day or drop them.

## Suggested pace
Handy Otter: 1 a day, can be made a week ahead. Pop Magpie: 1 a day, made that morning, so it needs a daily run. The 10-a-day upload cap seen on The Eureka Archive has not been tested on new channels.

## Tip ideas (check sources before making)
Binder clip bag seal; mark tape end; freeze leftover stock in ice trays; label chargers; phone photo of the parking spot; stop a sliding cutting board with a damp towel; revive limp celery in water; clean dryer lint path; flip mattress vs rotate; read a tire's age code; reset a tripped GFCI outlet; stop a door squeak; pack a suitcase heavy side to wheels; keep onions away from potatoes; unstick a jar lid.

## Samples and when they expire
otter-1-bread, otter-2-herbs: any time. otter-3-fan: best before March. magpie-1-boxoffice: figures as of Dec 30, refresh or drop after about Jan 3. magpie-3-mariah: only until the next Hot 100 (about Jan 5). magpie-2-netflix: until Jan 13.

## Handy Otter reach rules (Dec 31, from the Eureka Shorts results)
About 13 s; the full hook and picture on frame 0; one idea per 2-3 s; no end card; the last line runs into the first line so the replay is seamless (loop=True in shows.py); small name tag at the top instead of a logo ending. Brad approved the voice, pace and look on Dec 31. Judge by stayed-to-watch % and average % viewed after 48 hours; drop or rework tip types under about 45%.

## Reason to follow (from the Jan 8 video on; the Jan 1-7 videos stay as they are)
Set next='...' (up to about 25 characters) on each video: a "TOMORROW" card with the next tip shows during the last line and is gone before the loop frame. It must match what is really scheduled the next day, so plan each batch in order and make the last one's follow-up first. End descriptions with "One useful tip a day. Follow Handy Otter for tomorrow's."

## Handy Otter schedule (YouTube, 12:00 PM Central daily)
- Jan 1: bread, KPHxLg5V2hk
- Jan 2: herbs, ITN6CBqrqtU
- Jan 3: ceiling fan, px_rBPVVfwU
- Jan 4: dishwasher filter, FMfGa5_1FIo
- Jan 5: limp celery, TDcMZ28WWbI
- Jan 6: sliding cutting board, JzYgEnv2DbU
- Jan 7: steam-clean microwave, pFMEz9Ln3Lo
- Jan 8 on: OPEN. All seven checked in Studio Dec 31 (12:00 PM Central). Used from the ideas list: damp towel under cutting board, limp celery.
- Jan 4-7 scenes and text: code/newchannels/week1.py (imports shows.py), media/newchannels/week1.json. Brad said Dec 31 these go straight to YouTube without review.
- Upload note: in the last step read the title from #dialog-title (the #textbox reads empty) and normalise spaces in the time field before comparing.
Settings used: not made for kids, altered content No, tags typed for real. The upload limit on this channel was not hit by 3 uploads on Dec 31, even though Eureka's was used up.
TikTok copies, captions and picture: laptop folder Videos\TikTok\Handy Otter - post these. TikTok account created Dec 31: @handyotter, name Handy Otter (NOT @thehandyotter, which is a different account). The built-in browser is now signed in to TikTok as Handy Otter; TikTok's website has no account switcher, so Brad has to log out and in (QR code) to go back to @eurekaarchiveofficial. Check which account is signed in before scheduling anything.
TikTok (@handyotter): bread, herbs and ceiling fan scheduled Jan 1, 2, 3 at 12:00 PM Central, confirmed in the content list. Bio set. Profile photo set. Jan 4-7 (dishwasher, celery, board, microwave) also scheduled at 12:00 PM Central and confirmed in the content list, Dec 31. Next open TikTok day: Jan 8. Upload page now uses .DatePicker__day buttons (aria-label 'Monday, January 4th, 2027') and 'Hours 12' / 'Minutes 00' buttons; open the pickers with a real click. On a new account every upload page asks once to 'Allow your video to be saved for scheduled posting'. If an upload page is left by mistake, 'Continue' on the upload page restores it.
