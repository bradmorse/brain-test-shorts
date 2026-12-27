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

## Upload quirks (learned Dec 21)
- The built-in browser pane must be showing: while it is hidden, uploads stall at "Uploading 2 of 10", screenshots come back black and execCommand text edits silently fail. Calling tabs_select on the tab brought it back.
- Open the upload dialog with Create > Upload videos rather than ?d=ud; the URL rewrite can close the dialog. Never navigate the tab (preview_start reuses it too) until every file shows "100% uploaded".
- Never press Escape in the upload dialog: it closes the dialog (video stays a private draft; reopen it with its pencil).
- After the first video, the pencil reopens each video on the Visibility step. Set date/time there first, then go to Details (#step-badge-0) for title/description, then back to #step-badge-3 and check before #done-button.
- Date: if typing into the date field doesn't stick, click the day in the open calendar instead. Time: focus #time-of-day-container input with JS (focus + select), then type for real and press Enter.
- The hashtag suggestion box can stay painted on screen after it has closed; ignore it. Click pencils by screenshot coordinates, not by ref (ref clicks missed).

Never: post anything not scheduled into a slot, change channel settings, delete videos, touch TikTok uploads (those need the user), or use any repo other than this one.
