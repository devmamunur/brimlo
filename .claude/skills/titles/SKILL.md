---
name: titles
description: Title and thumbnail ideas or reviews for a Brimlo video — A/B/C titles (A = live, B + C = swap titles) from the Brimlo title system (P1–P7), scored with brimlo_score_title, and thumbnail concepts / an AI image prompt in house style v4 (premium paint). Use for "title ideas", "give me titles", "better title", "is this title good", "review my title", "change the title", "thumbnail idea", "thumbnail prompt", "make a thumbnail", "A/B test titles", or "/titles". After a recording with a video path, prefer /finish-video.
argument-hint: "[game name or title to review]"
---

# /titles

All title rules live in `playbook/titles.md`. This skill is only the steps; do not repeat rules here.

## Steps

1. Read `playbook/titles.md`, `playbook/thumbnails.md`, and the last 5 rows of `videos/log.md` (and the "Title test log" in titles.md — prefer shapes that won there).
2. **Fill the title card** (titles.md → "Title recipe by game type"): game name, game type row, concept, hot right now (≤ 48 h?), core fact. Sources: the video file in `videos/`, `games/backlog.md`, the Steam page (`brimlo_steam_game`). Only facts that really happen in the video (check the transcript if it is recorded).
3. Write **6 titles**: at least 1 in the **house pattern** "I [did the chore] [100% of] [GIANT THING] With [tiny tool]" (titles.md rule 0 — this is title A when it fits), at least 2 **bold joke titles** (titles.md rule 6, Azrilich style: a radical, funny sentence from the game's core idea), the game type row's winning hook, at least 3 different patterns (P1–P7), **no game name** (titles.md rule 1). **Every title must pass the 3 MUST checks** (titles.md → Rules, rule 4): a true number of 1,000,000+ in digits (only when the video reaches one; under 1,000,000 the number is not needed), one clear goal, 30–55 characters. Drop any title that fails.
4. **Score all 6 with `brimlo_score_title`** (free; up to 5 per call). Pass `game` (the game name) so it checks "no game name". The scorer follows the 27 Nov 2026 rules (house pattern, P1–P7, no Demo/incremental, max 1 CAPS word); use the score only to compare, never to pick. Cross-check the final 2–3 against the real top titles of the genre (`brimlo_title_patterns` or `brimlo_youtube_search`). Scores measure click appeal, not honesty: never pick a title the video does not deliver.
5. Output the **A/B/C title set** (titles.md → "A/B/C title set"): A = live title, B + C = **swap titles** for a hand swap after 2–3 days (no Studio A/B test), each a different pattern, in one code block, with one line per title (pattern + why).
6. Give **2 thumbnail concepts** in **house style v6 semi-real (27 Dec 2026: NOT too cartoonish, polished semi-realistic look, high contrast, NO black outlines except on the hand and tool, huge messy real-looking pile, text space top-left; read the v6 section at the top of `playbook/thumbnails.md` FIRST and use its master prompt v6; where the v4 words below conflict, v6 wins)** (`playbook/thumbnails.md`: very thick even outlines, two-tone hard shading, clean saturated colors, simple background with no clutter, main object ~60%, natural grip; match the [v4 reference](../../../playbook/thumbnail-examples/2026-11-30-move-the-mountain-premium-v4.webp)). If he asks for an AI image prompt, give one filled master prompt **including the AVOID part and the TEXT SPACE part** (top 25% empty for the Canva text, main object in the lower 75%), list the files to attach (Attach only 1–2 frames from our own recording (never an old Brimlo thumbnail or another channel's). When he sends the image back, run the 10-second check (premium paint, empty top band, grip) and give the right fix prompt from "Fixing a result"), and give the 2–3 Canva words (white + gold, text style v3: Lilita One, thick outline, black 3D copy behind).
7. **Title review:** say what works and what to fix against titles.md → Rules (name rule, 3 MUST checks, hook first, Title Case, bold joke from the game's core idea — rule 6), then give a better version as A.
7b. Every thumbnail idea starts from the **biggest surprise** in the game or video (`playbook/thumbnails.md` → Step 0).
8. If a video file exists, update its Titles (A/B/C) + Thumbnail sections and the **Playlists** row.
9. **Reply format:** always end with the A/B/C block, then one line with the **playlist(s)** (exact names from `playbook/upload-checklist.md` → Settings).

## Optional: fresh shapes from the niche

`brimlo_title_patterns` for the genre (~102 units, CLAUDE.md rule 2) or `brimlo_outliers`. Use the shapes, never the exact words. Big-entertainment shapes (MrBeast "vs", "Win $X", "Every…") are only for a B swap test, never A (titles.md, 19 Nov 2026).
