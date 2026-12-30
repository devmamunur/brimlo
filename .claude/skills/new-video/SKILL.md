---
name: new-video
description: Plan the next Brimlo video BEFORE recording — YouTube sign (FIRST / EARLY / TAKEN), A/B/C draft titles, thumbnail prompt, recording script card with practice lines, description draft — then create the video file and add it to the log and calendar. Use when Mamunur says "new video", "plan a video", "prepare [game]", "I want to make a video about [game]", "next video is [game]", "set up [game]", "get ready for recording", or "/new-video".
argument-hint: "[game name] [optional upload date]"
---

# /new-video

Plan one video end to end and save it in the repo. Write in **simple English, short sentences** (Mamunur is a non-native speaker). Spoken lines sound like **telling a story to friends, not a presentation**, with correct tense (future = "will") — the full rules are in `/script` → "Simple English".

## Steps

1. **Read context** (only what you need):
   - `plan/calendar.md` — find the next open slot, or use the date given.
   - `games/backlog.md` — is the game owned/free? Mac or CrossOver? Tested?
   - `videos/log.md` — last 5 videos (avoid repeating the same title template or theme back to back).
   - `playbook/titles.md`, `playbook/hooks-and-scripts.md`, `playbook/phrase-bank.md`.

2. **Check the game** (if not already known):
   - Web search the Steam page: one-sentence idea, release status (demo / playtest / early access / full), price, developer video policy, any end date.
   - If Mac status is unknown or not tested → tell him to do the 10-minute test from `games/checklist.md` **before** recording.
   - If the game fails a "Must" in `games/checklist.md`, say so and suggest the next backlog game instead.
   - **YouTube sign** (CLAUDE.md rule 11): if `/pick-game` ran in the last few hours, reuse it; else `brimlo_youtube_search` for the game (`hours: 168`, `duration: any`). 🟢 FIRST / 🟡 EARLY → publish as soon as ready. 🔴 TAKEN → say so and suggest `/pick-game`. Say the hours since the game came out. Add a row to `research/reports/2026-12-31-be-first-results.md`.

3. **Write the plan** using `videos/_template.md`. Save as `videos/YYYY-MM-DD-game-slug.md` (upload date, lowercase, hyphens). Fill:
   - Header table (including the **Upload speed** row, now filled with the YouTube sign + hours since release, and the **Playlists** row) and "Game in one sentence". **Playlists:** pick them by the rule in `playbook/upload-checklist.md` → Settings (1 genre list + "New Steam Demos Played to 100%" if it is a demo, playtest or itch.io game). Exact names only, never new ones. Fill the **Playlists** row of the video file.
   - **A/B/C title set** (`playbook/titles.md` → "A/B/C title set"): 3 titles; **A = the house pattern** "I [did the chore] [100% of] [GIANT THING] With [tiny tool]" (titles.md rule 0), B and C = swap titles with other patterns (P1–P7), one-line reason each. **No game name in the title** (titles.md rule 1). Rules: no "Demo", no "incremental" in the title (game name + "demo" always go in the description and tags), Title Case, 30–55 characters, no creator names. These are **drafts**: mark the number/claim to confirm after recording.
   - Thumbnail: **FIRST: the scene comes from the game, not a formula (31 Dec 2026, top of `playbook/thumbnails.md`): keep the game's own best scene; a pile or a hand + tiny tool only when the game is really about that.** first pick the **biggest surprise** of the game from Steam screenshots + trailer (`playbook/thumbnails.md` → Step 0) as the main object. Idea in **house style v6 semi-real (27 Dec 2026: NOT too cartoonish, polished semi-realistic look, high contrast, NO black outlines except on the hand and tool, huge messy real-looking pile, text space top-left; read the v6 section at the top of `playbook/thumbnails.md` FIRST and use its master prompt v6; where the v4 words below conflict, v6 wins)** (`playbook/thumbnails.md`: very thick even outlines, two-tone hard shading, clean saturated colors, simple background with no clutter, main object ~60%, natural grip; match the [v4 reference](../../../playbook/thumbnail-examples/2026-11-30-move-the-mountain-premium-v4.webp)): first-person hands of the Brimlo character: **pure white with a thick black outline, real hand anatomy (long fingers, knuckles, nails, palm, wrist) and one light grey hard shadow shape; bare white arm, no sleeve** (v5, 17 Dec 2026; no hand image attached — the master prompt describes it) **doing the game's main action**, one big object close up, simple clean background, **text test from 28 Nov 2026: 2–3 big words at the top for 5 videos** (`playbook/thumbnails.md` → "Text test"; never the title's words). Fill the **master prompt (with its AVOID part and the TEXT SPACE part: top 25% empty for the Canva text, main object in the lower 75%)** for this game, give the 2–3 Canva words (white + gold, text style v3: Lilita One, thick outline, black 3D copy behind) and say which screenshots to attach. Attach only 1–2 frames from our own recording (never an old Brimlo thumbnail or another channel's). When he sends the image back, run the 10-second check (premium paint, empty top band, grip) and give the right fix prompt from "Fixing a result". **No inset boxes, no corner stamps, no "100%" badge for demos**, no counts he cannot read on screen.
   - **Recording script card** — **short card by default** (27 Nov 2026, daily uploads): see `/script` → "Short card". Full card only for a game that looks big or when he asks. **Write it like the `/script` skill** (`.claude/skills/script/SKILL.md`): fill `playbook/script-card/template.md` (examples in `playbook/script-card/examples/`) (story, Bangla word list, Reason → Goal → Go start, first loop with the first upgrade before 1:30 and "Not yet" promises, timing table from 1–2 real YouTube transcripts of the game), in **very simple English** (`playbook/hooks-and-scripts.md` → "Simple words"). Short version of the rules:
     - Follow `playbook/hooks-and-scripts.md` → "The start: Reason → Goal → Go": a silly reason **with a funny excuse for doing the chore** (the "why?" check: a friend must never ask "Wait, why?"), "So…" + the goal with a number (first action starts here), tiny tool now + "Let's get [verb]-ing". What to finish before pressing record (menus, settings, story text, new save). No tour, no store page.
     - Subscribe line after the first big upgrade (~5–10 min, never in the first 5 min), one running joke.
     - 6–8 milestone lines specific to this game's mechanics (first upgrade, new resource, prestige, big number, speed-up…). Use `[X]` placeholders for numbers.
     - Ending: the 4 warm lines from `playbook/hooks-and-scripts.md` → "Ending" (good part only, no price).
     - **5 practice lines** to say 3 times each before recording.
   - Chapter skeleton (names by progress), description draft (final template in `playbook/upload-checklist.md`: no sub count, no subscribe text, no developer, no links), tags (game name, genre words, "relaxing gameplay", "gameplay to fall asleep to", brimlo — never other creators; see `playbook/upload-checklist.md`).

4. **Update the repo:**
   - Add/update the row in `videos/log.md` (status 📝 planned, link to the file).
   - Update the slot in `plan/calendar.md` (game name, status 📝).
   - Update the game's row in `games/backlog.md` (planned slot).

5. **Reply** briefly: **the YouTube sign line first** (e.g. "🟢 FIRST — game out 9 h ago, 0 English videos → publish as soon as ready"), then the **A/B/C titles in one code block** (A = live, B + C = swap titles; each passes the 3 MUST checks in `playbook/titles.md` rule 4), the **playlist(s)** in one line, the hook to practice, what to test before recording, and the file path. Don't paste the whole file.

## Rules

- One game = one video. Never plan a "Part 2".
- If the game is a demo/playtest with an end date, put the deadline in bold at the top; that usually makes it 🔥 FAST (publish within 1–2 days).
- Publish time: morning, as soon as the video is ready, ~7–10 AM Dhaka (~8–11 PM ET the evening before; from 19 Dec 2026). No fixed upload days, and never write upload days in the description.
- Score the title options with `brimlo_score_title` (free, no quota; pass `game` so it checks the no-game-name rule) and note the score next to each option. For a deeper check use `brimlo_idea_engine` (about 204 units, say the cost first).
