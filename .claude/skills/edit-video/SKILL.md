---
name: edit-video
description: Rough-cut a RAW Brimlo recording in DaVinci Resolve — transcribe it, review it (what to keep, what to cut, voice-over or not), then build the cut (hook retakes, repeated sentences, long pauses, boring/confusing parts, silent end) and load it into Resolve as a new timeline through the Console. Use when Mamunur sends a raw OBS recording (.mov in ~/Movies/OBS on the internal SSD; older ones in /Volumes/WD Black/Videos/obs) and says "edit it", "edit this video in DaVinci", "cut the boring parts", "remove silent parts", "make the rough cut", "check my recording, what should I cut", "/edit-video". After his hand edit and export, use /finish-video for titles and description.
argument-hint: "[path to the raw OBS recording] [game name]"
---

# /edit-video

Turns a raw recording (often 1.5–2 h) into a clean, natural rough cut on a new DaVinci timeline. **There is no target length** (Mamunur, 22 Dec 2026): the good parts decide it. Do not over-trim: keep every room, new tool, upgrade, joke and reaction so viewers miss nothing; cut only the boring parts (same action again and again, lost for a long time, frozen screen, wrong takes). Leave stutters under ~0.5 s in. Mamunur then watches the markers, fixes by hand, applies his audio preset and exports. Approved first on Move the Mountain (29 Nov 2026).

**Goal:** no boring or long silent parts (rule 5), and **no strange jumps** — the viewer must never be confused by a cut.

## Fast path (24 Dec 2026, Just Shovel It!: 3 h raw → 2 h 8 min)

1. **Clean the voice first, at the same time as the transcription:** voice track → mono 48 kHz WAV → `tools/denoise/.venv/bin/python tools/denoise/mf_full.py raw.wav clean.wav --mix-db -120` (MossFormer2, ~25 min for 3 h while the transcription runs too). `-120` = no raw sound mixed back. Check: same sample count, 0 lag, and listen to any loud part it removed. Save as `~/Movies/OBS/clean-voice/<raw name> - CLEAN VOICE.wav` (exact raw length, he can put it on A1 himself).
2. **Two recordings** (a short one with hook retakes + the long one): the hook = the LAST complete take. Put it into the voice WAV over quiet gameplay near the start (right after the loading screen, before he talks and before a game character talks). Picture and game sound stay as they are. Everything before that point is cut.
3. **Build the voice file** from the raw video + the patched clean voice (`<slug>-voice.mov`), game track → `<slug>-game.wav`; then `media.json` + `silences.json` from the CLEAN voice. Remove the pauses in the hook part so the opening scene is not cut.
4. **Boring parts by words:** read the whole transcript, write `h:mm:ss|first removed words|h:mm:ss|first kept words` per line, run `tools/edit/smart_cuts.py phrases`. Read both sides of every cut: the sentence before must be finished and the one after must make sense.
5. **Repeats:** `smart_cuts.py repeats` lists all (434 here, most are normal speech). Pick only real mistakes, then hear only those with `--only`. LEAVE = the cut does not sound right → do not cut. (`find_repeats.py --verify` hears all of them: too slow for 3 h.)
6. **Long pauses ≥ 6 s:** look at a picture of each one. A letter or a story scene on screen → keep ~7 s so viewers can read it.
7. **Goodbye:** cut "I'll continue in another video" / "part 2" (no series). Check the last screen for the real %: not 100% → no "100%" and no "every" in the titles.
8. **Read the finished cut:** `smart_cuts.py read` (4 parts), fix, rebuild.
9. **Length:** no target. Do Level 1 + Level 2 in one build (see "North Pole Grind additions"); list only really unsure places as markers.

## North Pole Grind additions (25 Dec 2026, 2 h 36 min raw → 1 h 51 min; Mamunur approved the result)

Do all of this **from the next video on, in ONE build** (Mamunur, 25 Dec 2026: "do Level 1 and Level 2 at once, I check Level 2, it was perfect, don't wait"). Do not stop after the safe cuts to ask.

1. **Level 1 + Level 2 together.** Level 1 = clean voice, hook, retakes, pauses ≥3 s → 1 s, long quiet parts. Level 2 = remove whole **repeated cycles** (the same chore loop again with nothing new). Tell him the cut list with raw times and the length after the build, not before.
2. **Start at the first gameplay frame.** Cut the title screen, menu, loading and desktop. The hook voice goes over the first gameplay seconds (patched voice file, picture and game sound stay in sync). Remove one spoken line if it must make room for the hook.
3. **Long quiet parts ≥ 18 s:** keep the first 7 s and the last 8 s (12 + 20 s for ≥ 120 s) and put a yellow marker "LONG QUIET PART SHORTENED". Never cut from the middle of an action.
4. **Story rule (Mamunur):** a try that failed 5 times → show 1 fail + the last success. Fail-then-win stories stay.
5. **Cycle cuts, how:** find each cycle by its anchor word ("depart", "deliver", "done"), snap both ends to the nearest voice-silence mid-point (`silences.json`), cut the **whole** cycle. Keep a cycle when it holds a story, a joke, a new tool, an upgrade, a menu, a fail-then-win, a new paper/colour, or the finale. Marker "L2 CUT" on every one.
6. **Plain-wrap cuts (v4 pass):** read the transcript line by line; a wrap with nothing new in it can go. When in doubt keep it: the video must feel like **one continuous story with no cut felt**.
7. **Check every big cut by words:** transcribe 10 s before and 10 s after (`cutcheck.wav`). The sentence before must be finished and the next one must make sense. Fix and rebuild if not.
8. **Estimate the length from measured cycle times**, never from a guess (I said 1:45, real 1:55). Say "about" and the range.
9. **RAM (16 GB Mac):** never run Whisper, MossFormer2 and DaVinci together (swap thrash, Whisper 60 frames/s). Pause one job (`kill -STOP` / `-CONT`) or ask him to close DaVinci.
10. **Fresh timelines are OK:** this time we did not copy his timeline. Import as a **new** timeline ("<Game> - EDIT vN"), add the markers, run the sync check. He applies his voice preset + Normalize on A1 and saves himself. Name versions v1, v2… and keep the old ones.
11. **Console quirks:** the Console may open on **either** monitor (LG FULL HD or LG IPS FULLHD): `switch_display` until you see it. `app_key Return` fails when another Resolve window has focus: release the app, use full-screen `computer_batch` (click the input line, type, Return). Reopen it with `app_menu ["Workspace","Console"]` if minimized. Markers: send one Lua line with all `tl:AddMarker(...)` calls (read them from `import.lua`).
12. **Music (25 Dec 2026):** game sound is very quiet (about -41 LUFS): keep it and raise it (+12 to +15 dB), then add calm Christmas/seasonal music without vocals on A3 at about -26 dB under his voice, 4–7 tracks cross-faded, from the YouTube Audio Library. He picks and downloads the tracks.

## Steps

1. **Transcribe the raw file** in the background (~8 min per 100 min):
   `tools/transcribe/run.sh "<raw.mov>" --game "<game>" --name <video-file-name>-raw --gap 8 --frames 30`
   At the same time: `python3 -I tools/edit/build_edit.py prep "<raw.mov>" --name <slug>` — finds which track is the voice (A1 voice, A2 game), makes a PCM voice copy + game `.m4a` next to the raw file, and saves every voice pause ≥ 0.5 s.
2. **Read the whole transcript** (`transcript.txt`, `silences.txt`, `contact.jpg`) and the HUD in a few frames (`ffmpeg -ss <t> -frames:v 1`): how far the game got (%, money), where the story is strong, where it gets confusing.
3. **Repeat finder** (after prep; ~10–20 min, run in the background):
   `uv run --quiet --project tools/transcribe python tools/edit/find_repeats.py --transcript <video-file-name>-raw --name <slug> --verify`
   It finds every restart (same words again right after: a sentence, half sentence or stuck word), snaps each cut to a real voice pause, then **hears every cut with Whisper** (the audio before + after the cut, joined). Labels: `CUT` (sure + sounds right) · `CHECK` (maybe normal speech, cut ready) · `MARKER` (no clean pause, or the cut did not sound right) · `KEEP (emotion)`. Output: `tools/edit/out/<slug>/repeats.md` + `.json`.
4. **Sentence pass — read EVERY sentence** of `transcript.txt`, in order, together with `repeats.md` (Mamunur, 30 Nov 2026: the silence-only edit was ~30–40% of the job; he did the other 60% by hand). For each sentence decide **keep or cut**, and write why for every cut:
   - a **retake** (he said it again, the next take is the good one) → cut the earlier take(s), keep the LAST one. Most `CUT` lines from the finder are right; check that the kept text still makes a full sentence.
   - every **`CHECK` line**: read it in context. A real self-correction → cut. A normal sentence that just repeats a few words ("so he can't build it… so he hired me") → keep.
   - a **single word said 2–3 times with feeling** (wow, yes, no, oh my god, money) → keep.
   - a **small mispronounced word inside a finished sentence** ("font" for "front", "jog" for "jug") → keep. Whisper may spell it differently than he said it. He did not repeat the sentence, so it was fine.
   - **menus and upgrades → always KEEP** (Mamunur, 30 Nov 2026): reading the shop/upgrade menu, choosing and buying upgrades. Many viewers play the game too and want to see what he upgrades and when.
   - **stuck loops → cut down:** when he does the same thing again and again (stuck on the controls, the same failed try 3 times, "how can I remove this" over and over), keep one try, or only the part that is needed to understand what happened.
   - The finder misses some repeats (Whisper sometimes writes a retake only once, or spells the two takes differently). While reading, look for a sentence that starts, stops and starts again; find its pause with `silencedetect=noise=-45dB:d=0.08` on a few seconds and hear the cut (the `hear` function in `find_repeats.py`).
   Every cut must land in a pause and sound right when heard. When it cannot, add a **marker** with the words to cut, so he can do it by hand. Expect **100–250 small cuts** in a 90-minute recording.
5. **Tell Mamunur first (short):** is it OK · what to keep · what to cut (big parts with raw times + "N retakes / repeated lines") · voice-over needed or not (usually **not**: he does not want voice-over later; end on a natural line instead) · if the game was not finished, the title must not say "100%".
6. **Write the plan** `tools/edit/out/<slug>/plan.json`: `keep` (big ranges, raw seconds), `cuts` (all small removals from steps 3–4), `markers` (big jumps + every cut you could not make).
7. **Build:** `python3 -I tools/edit/build_edit.py build --name <slug> --plan tools/edit/out/<slug>/plan.json` → FCPXML + `import.lua` + `check.lua`. It also shortens every pause ≥ 3 s inside the keep ranges to 1 s.
8. **Load into Resolve — ask first** ("Is DaVinci free?"; never act in Resolve while he is hand-editing, Mamunur 30 Nov 2026). Computer use, Resolve is granted at full tier: Workspace → Console (opens on the LG IPS FULLHD monitor), type `dofile('<…>/import.lua')`, Enter; then `dofile('<…>/check.lua')`. Need: `problems 0`, A1 = voice file, A2 = game file in every clip. It makes a **new** timeline and never touches the old ones. Never use `AppendToTimeline` with `trackIndex` (it crashed Resolve).
   **Keep his audio setup (22 Dec 2026, worked first try on Peel These Walls).** He often imports the raw file and applies normalization + presets first; then do **only cuts and alignment, never touch the sound**. (1) `DuplicateTimeline` his timeline → "<Game> - EDIT"; (2) import the FCPXML into a new bin as "(temp)", with his A1 clip volume written as `<adjust-volume amount="6.6dB"/>` in each voice asset-clip; (3) sync check; (4) on the temp timeline Cmd+A, Cmd+C; (5) switch to the copy, check its name, `DeleteClips` all, playhead to 0, Cmd+V; (6) sync check again, add markers, play the hook and look at the meters. Track and bus FX stay. `dofile` and `io` are nil in the Console: type one-line Lua. **Click the Console input before EVERY command:** `DuplicateTimeline`, import and `SetCurrentTimeline` move the focus to the timeline, and the next typed line runs as shortcuts there (24 Dec 2026, nothing was changed). If he says "edit in the current timeline": duplicate it as "… - BACKUP", then empty and paste into his own one. Red markers = fix by hand, yellow = big jumps. Take a new screenshot first: if the layout changed since the last one, he may be using it.
   **Hook or ending spoken off-screen:** put the good take into a patched copy of the voice track at the raw time of the matching picture (video and game stay in sync), then cut as normal.
9. **Self-check before replying:** export the edited voice only (ffmpeg concat of the kept ranges), transcribe it, and read it once from start to end. Any sentence still said twice, any broken sentence → fix the plan and rebuild.
10. **Update the repo:** video file Status row, `videos/log.md`, `plan/calendar.md` (✂️ recorded + edit v1, length, what was cut).
11. **Reply:** length raw → edit, number of retakes cut, big parts cut (with times), the yellow markers to check, and "save the project + apply your audio preset". Offer `/finish-video` after export.

## Cut rules

**Repeats (Mamunur, 30 Nov 2026):**
- He repeats a **sentence or half sentence 2–3 times** when the first try came out wrong. → **Keep only the LAST take**, cut the earlier ones.
- He repeats a **single word because he is excited, happy or sad** ("oh my god, oh my god", "yes, yes, yes!", "no no no"). → **KEEP it.** That emotion is the moment.
- How to tell: a repeated *phrase that restarts* ("yesterday I was… yesterday I was picking up…") = retake → cut. A repeated *short exclamation* = emotion → keep.
- He also repeats **half sentences and small words that are not exciting** ("i i", "they they said", "i need to… i need to check") only to correct himself. → **Cut the first try** — this is most of the cutting work.
- A **small mispronounced word inside a finished sentence** that he did not repeat → **keep** (it sounded fine; only the transcript spells it oddly).
- **Where to cut a retake:** in the small pause just before the last take starts, never by Whisper word times alone (they can be 0.6 s early). Hear every cut (`find_repeats.py --verify` does it). No clean pause or it does not sound right → do not cut; put a marker for his hand edit.
- **Hook retakes at the start:** he often says the opening line several times. Keep the **last** take; cut everything before it.

**Silence and boring parts:**
- Cut only where the voice track is really silent (memory: cut only in real silence). Pauses ≥ 3 s → 1 s (0.5 s kept on each side). Shorter pauses stay: cutting every breath makes the video jumpy.
- Cut the silent start, the silent end, and stuck loops (the same failed action again and again, fighting the controls). From a loop keep one try or the part needed to understand it, plus the result ("it works!"), with markers on the jumps.
- **Never cut menus or upgrades** (reading the shop, choosing and buying upgrades): viewers who play the game want to see what he upgrades and when.
- End on a natural closing line or a big moment — never mid-action.

**Never:** cut inside a word · replace or move his speech · add a voice-over without asking · leave a multi-minute jump without a marker.

## Files

- Tools: `tools/edit/build_edit.py` (prep + build), `tools/edit/smart_cuts.py` (phrases, repeats, read). Outputs in `tools/edit/out/<slug>/` (not in git).
- Resolve details and past crashes: memory `resolve-editing-by-console`.
