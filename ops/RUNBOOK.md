# Restock runbook: YouTube Shorts (The Eureka Archive, @TheEurekaArchive; formerly Scary Sleeping Stories)

Goal: keep two Shorts a day scheduled (12:00 PM and 5:00 PM Central) at least 5 days ahead, with videos built for maximum views.

## What works (research, Dec 2026)
- Shorts are tested on a small seed audience, then pushed wider if viewers watch instead of swiping and stay to the end.
- 11–20 second Shorts earn the most median views; stare tests can run 20–30s because the countdown holds people.
- Question or instruction on screen from frame 0. No intro, no fade from black.
- End on the same frame the video starts on so replays loop seamlessly (every replay counts as a view).
- Comment bait that is honest: "comment your answer before the reveal", "comment your score". No made-up statistics ("only 1% can…").
- Brand: The Eureka Archive (teal #0F3B3A, amber #FFB627, light-bulb logo). Where it fits, give a test its history in one honest line (who discovered it and when), checked before it goes on screen.
- Stay in the niche: eye tests, optical illusions, brain teasers. Vary the format every video; YouTube can demonetize near-identical template videos.

## Algorithm reassessment (Dec 30, 2026)
- Our numbers: every Short tops out at ~1.2-1.4K views, the size of the seed test audience. None has been pushed wider. Stayed-to-watch is 30-59%, about the average for Shorts. Creator guides (gyre.pro, quso.ai, outlierkit; YouTube says only that the seed audience decides) put the bar for wider push at roughly 65-70%+ stayed, plus high completion and replays.
- What wins for us: timed find-it formats (Spot the Difference 58.6%, Find the 6 54.6%, Find the N 52.0%). Counting puzzles get the comments. Text-reading tricks, size/length comparisons and flicker grids lose (16-38%).
- New rules for every video from batch 5 on (code/videos5.py):
  1. The puzzle fills the screen on frame 0 and the timer is already running. No static title card or intro.
  2. ~12 s total: 8 s timer, ~3 s reveal, then the last 1 s is the exact first frame (assert it in code) so the replay loops seamlessly.
  3. Mostly find-it, spot-the-difference and counting puzzles; change the object or scene every time.
  4. Search now surfaces Shorts, so titles are plain keyword phrases ("Find the Q in 8 seconds", "Find 3 differences").
  5. Eureka Archive teal/amber on every video.
- Next check: compare batch 5's stayed % against the old 15-16 s versions. If it doesn't beat ~55%, try 6 s timers and harder targets.

## Give people a reason to follow (Brad, Dec 31)
New videos only. Never edit scheduled or published ones for this.
- Every new Short ends its reveal with one honest, specific reason to follow, on screen for at least 1.5 s before the loop frame. One ask per video: put "comment your time" in the description instead of on screen.
- Levels series (code/levels.py): numbered daily find-it puzzles, each with more items than the last (asserted), ending on a locked, blurred peek at tomorrow's level. Levels 1-7 are rendered in media/levels; titles and descriptions come from levels.text(n). APPROVED by Brad Dec 31, 2:56 PM: Levels 1-7 go in the 12:00 PM slots, Jan 9-15, one a day in order. DONE Jan 1: all seven are uploaded and scheduled. Other new Shorts fill only the 5:00 PM slots on Jan 9-15. Brad has not approved levels after 7: make level 8 only after asking, but he should be asked before Jan 15, because Level 7 ends by promising Level 8 for Jan 16.
- Any other new Short: end with levels.pill(f, 'NEW PUZZLE EVERY DAY - FOLLOW', ...) or a more specific line. "Tomorrow" may only be used if that video is really scheduled for the next day.
- First line of the description or the last: "A new one every day. Follow The Eureka Archive so you don't miss it."
- The mix of puzzles and other formats is unchanged (Brad said not yet on Dec 31).
- Check after 7 days: subscribers gained per 1,000 views (was about 0.3) and stayed-to-watch against batch 5. If stayed-to-watch drops by more than 5 points, shorten the ending.

## Fallback when GitHub push is refused
If `git push` is refused (the repo isn't authorized for the session), save the MP4s to the user's laptop in C:\Users\bradl\Videos\Shorts with the device tools. Open Create > Upload videos in the built-in browser, ask the user to drag the files in, then do titles and scheduling as in step 6. Tell the user to re-add the repo in a new claude.ai chat and recreate the scheduled task.

## Steps for each run
1. Read ops/state.json. First upload anything in youtube_pending_upload (oldest first).
2. Work out how many open slots there are from the last scheduled slot up to 6 days from today. Make that many new videos (at most 10 per run, which is YouTube's daily upload cap for this channel), each a format not in formats_used, or a fresh variation of a strong one.
3. Build videos with code/engine.py (see code/videos*.py for examples). 1080x1920, 30 fps. Draw test stills and look at them before rendering. Check every fact and answer in code (e.g. assert counts).
4. Copy the MP4s into media/yt/ with lowercase dashed names, commit and push to main.
5. In the built-in browser, open https://studio.youtube.com/channel/UCk9wxpWWnSyOWL4i8Noctrw/videos/upload?d=ud and load the files with JS: fetch each https://raw.githubusercontent.com/bradmorse/brain-test-shorts/main/media/yt/NAME.mp4, wrap as File, put them all in a DataTransfer, set it on the dialog's input[type=file] and dispatch a change event.
6. For each uploaded file: real-click its "Edit video NAME.mp4" pencil in the uploads panel (a JS click does not open it). Then, in page JS: set title and description by focusing each #textbox in ytcp-uploads-dialog and using document.execCommand('selectAll') + execCommand('insertText'); click #step-badge-3; click #second-container-expand-button; click #datepicker-trigger; focus the ytcp-date-picker input, select it and insertText the date ("Dec 25, 2026"); press a REAL Enter key with the browser tool. Then focus #time-of-day-container input, select, insertText the time ("12:00 PM"), and press a REAL Enter. Check #datepicker-trigger text and the time value (normalize whitespace; YouTube uses U+202F), click #done-button, and confirm the "Video scheduled … on <date> at <time>" dialog. Close it via ytcp-video-share-dialog #close-button.
7. If an upload shows "Daily upload limit reached", leave it in youtube_pending_upload for the next run.
8. Update ops/state.json (move items to youtube_scheduled, add new formats to formats_used), commit and push.
9. Finish with a short summary for the user: what was scheduled and for when, and anything that needs them.

## Reading performance quickly (learned Dec 31)
- Views and comments: the Content > Shorts list (30 rows a page; #navigate-after goes to the next page).
- Everything else for one Short is on https://studio.youtube.com/video/VIDEO_ID/analytics/hub_engagement: engaged views, average view duration, average % viewed, likes, shares, stayed to watch vs. swiped away. Wait for "Swiped away" to appear, then read the main element's text. About 8 Shorts fit in one browser_batch.
- Exact scheduled times: each ytcp-video-row element's .video.scheduledPublishingDetails (read only).

## Upload quirks (learned Dec 21)
- The built-in browser pane must be showing: while it is hidden, uploads stall at "Uploading 2 of 10", screenshots come back black and execCommand text edits silently fail. Calling tabs_select on the tab brought it back.
- Open the upload dialog with Create > Upload videos rather than ?d=ud; the URL rewrite can close the dialog. Never navigate the tab (preview_start reuses it too) until every file shows "100% uploaded".
- Never press Escape in the upload dialog: it closes the dialog (video stays a private draft; reopen it with its pencil).
- After the first video, the pencil reopens each video on the Visibility step. Set date/time there first, then go to Details (#step-badge-0) for title/description, then back to #step-badge-3 and check before #done-button.
- Date: if typing into the date field doesn't stick, click the day in the open calendar instead. Time: focus #time-of-day-container input with JS (focus + select), then type for real and press Enter.
- The hashtag suggestion box can stay painted on screen after it has closed; ignore it. Click pencils by screenshot coordinates, not by ref (ref clicks missed).

Never: post anything not scheduled into a slot, change channel settings, delete videos, touch TikTok uploads (those need the user), or use any repo other than this one.

## Two channels on one login (since Dec 31)
The browser login now also holds TheHandyOtter (UC41ZB3oyrgy3lPj-MjffK5Q). For Eureka Archive work, open https://studio.youtube.com/channel/UCk9wxpWWnSyOWL4i8Noctrw/... and check that Studio shows "The Eureka Archive" before uploading anything.

If Studio says "Oops, you don't have permission to view this page" (HTTP 403), it is usually NOT signed out: the login is just on the other channel. Open https://www.youtube.com/channel_switcher, wait about 10 s for the list, click the right channel (@TheEurekaArchive), then open https://studio.youtube.com/ (the root address first; the deep link can still fail once) and check the channel name. Only stop and tell Brad if the channel is not in that list or a sign-in page appears.

Upload dialog notes (Jan 1): the Create menu opens slowly, so wait for the "Upload videos" item and retry once. On the second and later uploads in one tab, title/description/tags may not take on the first try: click #step-badge-1, then #step-badge-0, fill them again, click "Show more", and read everything back. Never schedule while the title still equals the file name. If typing the date doesn't stick, click the day in the open calendar. Do not open another tab during an upload without fronting the upload tab again (tabs_select). The "Video scheduled" box can come up blank: confirm through .video.scheduledPublishingDetails in the content list.

Batch upload notes (Jan 1, 3:30 PM, 7 files at once worked; all reached 100% in about 10 s):
- The first click on a pencil after closing a "Video scheduled" box is usually ignored. Take a screenshot, then click again. Before filling anything, check that the URL has udvid= and that the dialog's text shows the right file name, or the script writes into the previous video's closed dialog.
- The first title/description fill on a newly opened video fails (everything turns blue). Take a screenshot, really click the title box, then fill again: this worked every time.
- Time first (focus with JS, type for real, Enter), then really click the date box and the day in the calendar. A JS click on the date box can open the calendar in the wrong place. Read date, time and title back before clicking #done-button.
