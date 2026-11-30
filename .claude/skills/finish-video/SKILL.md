---
name: finish-video
description: After a Brimlo video is recorded or edited — read the video file (transcript, quiet parts, screenshots), then write the A/B/C titles (live + swap), the description, chapters, tags and the thumbnail prompt from what really happens in the video. Use when Mamunur sends a video path (.mov/.mp4), says "I recorded", "I finished editing", "video is ready", "make title and description", "write the description", "make chapters", "thumbnail prompt for this video", "read my video", "check my video", "/finish-video".
argument-hint: "[path to the edited export] [game name]"
---

# /finish-video

Turns a finished recording into everything needed for upload. Description, chapters and tags must be **true to the video**. **Titles are bold joke titles** built from the game's core idea, not a report of what was said (titles.md rule 6, Mamunur 27 Nov 2026).

## Steps

1. **Find the video file** in `videos/` (by game name). If none exists, create it from `videos/_template.md`.
2. **Read the video** (skip if `videos/transcripts/<name>.md` already exists for this export):
   `tools/transcribe/run.sh "<path>" --game "<game>" --name <video-file-name>` (run in the background; ~5 min per hour of video). Use the **edited export**, so times match YouTube.
   Then read `tools/transcribe/out/<name>/by-minute.md`, `summary.json`, `silences.txt` and look at `contact.jpg`.
3. **Write down the facts** (in the video file, "What really happened"): the goal said at the start, the biggest true numbers, the end result, the funniest moment, the running joke, what the first 15 seconds show.
4. **Check the opening** against `playbook/hooks-and-scripts.md`: is the goal + action in the first 15 seconds? (Home viewers leave after ~15 s — analytics 6 Nov 2026.) If not, suggest a fix (cut the start, or `/hook`).
5. **Long quiet parts** (`silences.txt`, rule 5): list stretches over ~20 s with times, to speed up or cut. Never cut inside speech (memory: cut only in real silence).
6. **Titles: A/B/C title set** (`playbook/titles.md` → rules 0, 1, 6 + "A/B/C title set"; A = live title, B + C = swap titles). **A = the house pattern** "I [did the chore] [100% of] [GIANT THING] With [tiny tool]" (rule 0; "100%" only when true), or a bold joke title (rule 6) when the game has no tiny tool. B and C use other patterns (one may be the bold joke, one may be 100% / a result). **No game name in any title** (rule 1). Each passes the 3 MUST checks (rule 4). One code block.
7. **Thumbnail:** one filled master prompt in **house style v4 premium paint** (`playbook/thumbnails.md`: very thick even outlines, two-tone hard shading, clean saturated colors, simple background with no clutter, main object ~60%, natural grip; match the [v4 reference](../../../playbook/thumbnail-examples/2026-11-30-move-the-mountain-premium-v4.webp)), with the AVOID part, + which frames from `frames/` to attach. Attach only 1–2 frames from our own recording (never an old Brimlo thumbnail or another channel's). When he sends the image back, run the 10-second check (premium paint, empty top band, grip) and give the right fix prompt from "Fixing a result". The prompt always has the **TEXT SPACE** part: top 25% empty, main object in the lower 75% (`playbook/thumbnails.md` → "Empty top band"). Then give the Canva words (2–3, the chore) for the template: first words white, last word gold (text style v3: Lilita One, thick outline, black 3D copy behind). Text test from 28 Nov 2026: 2–3 big words at the top for 5 videos (`playbook/thumbnails.md` → "Text test").
8. **Description** in the format of `playbook/upload-checklist.md` → Description. Game name + "demo" in the first lines (search brings 1/3 of watch time). Real numbers only.
9. **Chapters:** max 10, only from the transcript times (never guessed), named by progress. If the export may still change, say the chapters are final only after the edit is final.
10. **Playlists:** pick them by the rule in `playbook/upload-checklist.md` → Settings (1 genre list + "New Steam Demos Played to 100%" if it is a demo, playtest or itch.io game). Exact names only, never new ones. Fill the **Playlists** row of the video file. Check the genre against what really happens in the video.
11. **Tags:** per the checklist (game name forms, genre words, "relaxing gameplay", "gameplay to fall asleep to", brimlo).
12. Save it all in the video file (Titles, Playlists, Thumbnail, Description, Chapters, Tags) and reply with: A/B/C block, **playlist(s) in one line** (+ "End screen: import from [a video in the same genre playlist]"), thumbnail prompt, description (with chapters) ready to paste, quiet parts to fix. Plain text, no HTML.
13. **Mascot (test phase, from 13 Nov 2026):** offer `/add-mascot` on this same export (it reuses the transcript from step 2). Upload the "- mascot.mov" file; the Short comes from the normal export. Guide: `playbook/mascot.md`.
14. Remind him: after upload run `/publish`. No Studio A/B test; check the title after 2–3 days and swap to B by hand if the video is weak.
