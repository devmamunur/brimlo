# Upload checklist

Run through this before every upload. After uploading, run `/publish`.

## Video

- [ ] Start = Reason → Goal → Go (goal said once, in the first ~10 s)
- [ ] Real gameplay by 0:05
- [ ] No menus, store page, story text or "what is this?" tour in the first 2 minutes
- [ ] Subscribe line after the first big upgrade (not before 5:00)
- [ ] No silence longer than ~3 s; grind sped up or cut
- [ ] Voice clear over game sound
- [ ] Ending = the 4 warm lines (good part only)

## Title

- [ ] Title A uses the house pattern "I [did the chore] [100% of] [GIANT THING] With [tiny tool]" (titles.md rule 0); B/C use P1–P7
- [ ] **No game name in the title** (titles.md rule 1, 27 Nov 2026). No "incremental", no "Demo". Game name + "demo" always go in the first description line and tags
- [ ] True to the video (every number/claim happens on screen)
- [ ] Title Case, 30–55 characters, max one CAPS word, no emoji
- [ ] Go live with title A, no Studio A/B test (10 Nov 2026). Note the 2–3 day swap-check date in the video file (B + C are swap titles)
- [ ] No other creators' names

## Thumbnail

- [ ] House style v4 premium paint (`playbook/thumbnails.md`): thick even outlines, two-tone shading, clean bright colors, simple background, pure white POV hand with a black outline, real hand anatomy and one light grey shadow, no sleeve (the Brimlo character v5, 17 Dec 2026; no hand image attached) **doing the job** with a natural grip, one big object close up, top 25% empty; text added in Canva in text style v3 (Lilita One, outline 85, black 3D copy), never the title's words
- [ ] Made with the master prompt + AVOID part in [thumbnails.md](thumbnails.md); object looks like the real game
- [ ] Readable at phone size
- [ ] No corner boxes and no mascot/logo stamp in any corner
- [ ] No number on it that I did not read on screen
- [ ] Title, thumbnail and first 30 seconds promise the same thing

## Description

**Final template (Mamunur, 23 Dec 2026), use it for every new video.** Never add: subscriber count, "subscribe" or "help us reach X subs" text, the developer name, or any link. Only the game name.

**No-link experiment (Mamunur, started 23 Dec 2026 with Peel These Walls):** keep the link out and count how many viewers ask for the link or the game name in the comments. `/weekly-review` checks it with `brimlo_video_comments` on every video since 23 Dec. Decide after 10 videos (starting limits, a guess): 3 or more different viewers ask → add one Steam link line; fewer → keep it out. When someone asks, reply with the game name.

| Video | Checked | Asked for link / name |
|---|---|---|
| Peel These Walls (23 Dec 2026) | | |

```
[Line 1: one short story line about the game's job, e.g. "My landlord painted this mansion for 150 years, and I only had a credit card."]

I played [Game name], a new [type] incremental game: [the chore + the goal, one sentence]. [Full game / demo, from the start to the ending.]

🎮 Game name: [Game name]

Chapters
00:00 [Hook title]
...

#[GameName] #IncrementalGame #SatisfyingGames
```

## Chapters

- [ ] First one is **00:00**
- [ ] At least **3** chapters, each at least **10 seconds**
- [ ] **Max 10 chapters, only the important moments**, made from the real captions after publish (Mamunur, 25 Oct 2026). Never guess times.
- [ ] Named by progress ("First Prestige", "1 Million Gold"), not "Part 1"

## Settings

- [ ] Tags (10–15, they matter little): game name in 3–4 forms + 1–2 common misspellings + "[game] gameplay / full playthrough" + genre words (incremental game, idle game, bullet heaven / tower defense if true) + "relaxing gameplay" + "gameplay to fall asleep to" (true for every Brimlo video: calm, full-length; matches the description line) + brimlo. No junk tags. Never "ASMR", "no talking" or "sleep" alone: we talk all video.
- [ ] Category: Gaming · Language: English · **Not made for kids**
- [ ] Altered/synthetic content: No (unless you used AI visuals)
- [ ] **End screen** (set on all 11 public videos, Fri 6 Nov 2026). Same 3 elements on every video, last 20 seconds:
  1. Video → **Best for viewer** (YouTube picks the best next video for this person)
  2. Playlist → the video's **genre playlist** (the first name in its Playlists row; never the demo list)
  3. Subscribe
  - Fast way: End screen → **Import from video** → pick a video that is in the same genre playlist → Save.
  - The last 20 seconds must not hide anything important: keep talking ("thanks for watching…") over gameplay, no text there.
- [ ] Add to playlists — the video file's **Playlists** row says which. Use the 4 names below **exactly** (made in Studio 6 Nov 2026). Never rename them and never invent a new one; if a game fits none, ask Mamunur before making a 5th. Rule: **1 genre list** + the demo list if it is a demo, playtest or itch.io game:
  - **Incremental Games: Numbers Go UP** — idle, incremental, clicker
  - **Satisfying Upgrade Games** — cleaning, restoring, digging, sorting, job sims with upgrades
  - **Survivor-Like Games: Weak to OP** — survivor-like, bullet heaven (rarely used from 27 Nov 2026: the niche is chore incrementals; keep the list, do not delete it)
  - **New Steam Demos Played to 100%** — every demo, playtest or itch.io game (extra list, on top of the genre list)
- [ ] Test & Compare (if available): 2–3 thumbnails or titles
- [ ] **Published as soon as ready in the morning, ~7–10 AM Dhaka** (= ~8–11 PM ET the evening before; from 19 Dec 2026). Not ready by ~10:15 AM → schedule the next morning ~7–9 AM. FOLLOW video for a rest day → schedule the next night 2:30 AM

## After it's live

- [ ] **Captions: upload our own, before publish** (23 Dec 2026, worked on Peel These Walls; no need to wait for YouTube's automatic ones): `python3 -I tools/subtitles/seg2srt.py tools/transcribe/out/<name>/segments.json tools/subtitles/out/<slug>.srt <fixes.json>` (transcript must be from the **final export**). Copy `fixes-peel-these-walls.json` and change the words for this game (misheard verbs, names). Studio → Languages → Edit subtitles → Upload file → With timing → Publish. Chapters come from the same transcript.
- [ ] **Studio check before publish:** title, description, thumbnail, playlist, tags (easy to forget: empty on 22 Dec), captions, end screen ("Import from latest video" if it has the same playlist), not made for kids, AI use = No, Gaming, language English, schedule time.
- [ ] **Pin your own comment** right after publishing. **Short version from 23 Dec 2026 (Mamunur): ONE line, about 6–12 words, a RIDICULOUS joke that fits this game's job and vibe + subscribing, 1 emoji.** Model: VLTPlays "Smoking kills, but subscribing to the channel heals. :)" (4 likes). Ours: "I peeled my landlord like a banana. Subscribe or you're next 🍌". The sub goal number is optional now. Older 2-line version: **Test from Tue 22 Dec 2026** (Mamunur, idea from VLTPlays' pinned "few spots left before 50 subs" comment): line 1 = a funny joke about **this game's chore** (new every video, like the running joke); line 2 = a light subscribe joke with a **real small goal** (50 → 100 → 250 → 500 as we grow). Example: "I squeezed a BILLION lemons and still didn't get one glass of lemonade 🍋 / Help me reach 50 subs — I promise not to squeeze you." Never "sub for sub", never begging. `/finish-video` writes it. Say the same small goal once in the video (after the first big upgrade, ~minute 3–5) and at the end. **Measure:** subs per 1,000 views (before the test ~1.3, 21 Dec 2026) in `/weekly-review` after ~10 videos.
- [ ] **Reply to every comment** in the first 48 h, short and friendly. marqujj does this and gets 150–376 comments per video.
- [ ] Game suggestions from comments → write them in `games/backlog.md`. When you play one, say "You suggested this one" in the video and the description.
- [ ] Run `/publish` so the log and calendar stay true
