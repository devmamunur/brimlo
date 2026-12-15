---
name: edit-video
description: Rough-cut a RAW Brimlo recording in DaVinci Resolve — transcribe it, review it (what to keep, what to cut, voice-over or not), then build the cut (hook retakes, repeated sentences, long pauses, boring/confusing parts, silent end) and load it into Resolve as a new timeline through the Console. Use when Mamunur sends a raw OBS recording (.mov in ~/Movies/OBS on the internal SSD; older ones in /Volumes/WD Black/Videos/obs) and says "edit it", "edit this video in DaVinci", "cut the boring parts", "remove silent parts", "make the rough cut", "check my recording, what should I cut", "/edit-video". After his hand edit and export, use /finish-video for titles and description.
argument-hint: "[path to the raw OBS recording] [game name]"
---

# /edit-video

Turns a raw recording (often 1.5–2 h) into a 40–70 min rough cut on a new DaVinci timeline. Mamunur then watches the markers, fixes by hand, applies his audio preset and exports. Approved first on Move the Mountain (29 Nov 2026).

**Goal:** no boring or long silent parts (rule 5), and **no strange jumps** — the viewer must never be confused by a cut.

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

- Tool: `tools/edit/build_edit.py` (prep + build). Outputs in `tools/edit/out/<slug>/` (not in git).
- Resolve details and past crashes: memory `resolve-editing-by-console`.
