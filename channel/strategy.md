# Strategy — how Brimlo wins

Last updated: 27 Nov 2026 (niche, length, frequency, GO/FOLLOW). First version 13 Oct 2026. Based on [the deep research report](../research/reports/Idle%20gaming%20channel%20playbook.md) (vidIQ data 12–13 Oct 2026).

## The big idea

Long, calm, live-commentary videos of **new incremental games**, posted **early**, packaged with a clear **"tiny → huge"** promise.

Growth in this niche comes from **hits**: 1–3 videos that do 10–40x better than normal. You can't predict which one. So:
1. Make **more good chances** (more videos, each with a good game + title + thumbnail).
2. Be **early** on new games (demos, playtests, launches). For a launch or playtest, "early" means **day 0–2 (≤ 48 hours)** (Mycelarium lesson 8 Nov, widened 10 Nov 2026 — see "48-hour launch check"). For a demo, the clock starts when its YouTube wave starts ([study](../research/reports/2026-11-10-fresh-game-timing.md)).
3. Make each video **easy to click**: one strange idea, one clear promise.

## Niche (changed 27 Nov 2026)

**One clear type: simple one-goal incrementals, chore games first.** Collect / clean / dig / empty / destroy / punch / shred a **giant amount** of something, with upgrades that make the numbers explode. A viewer must understand the video in one second (Drink the Ocean, Every Last Grain, Punch The Walls, One Million Coins, Bean In A Ball Pit).

- **Swarm / horde games** (I Am Plague 1,740 views + 3 subs, Wait They Can Climb, Ant Mill Inc): OK, 1–2 a week.
- **"Weak → OP" combat upgrade games** (Outbreak Z 840, Heroll): only as a GO game (early), max ~1 a week, never FOLLOW.
- **Out:** games that need long menus, story or deck building to understand; plain sims with no progression. Judge how the game plays, not its store genre label.
- **Why:** [four-channel study](../research/reports/2026-11-27-four-channel-study/README.md) (27 Nov 2026). LuckyLemon, IdleAlex, Ridiculously Random and KitGain started Sep–Oct 2026 like Brimlo; most of their videos are simple one-goal games (57–76% chore games by title), and YouTube recommends them next to every big video of the game, even days late. On the same games Brimlo got 10–100× fewer views, even when earlier: the mixed niche (Heroll, Seabun, Outbreak Z, Pack Ripper…) means YouTube does not know Brimlo's audience. Brimlo's two best videos (Ocean 3,991, Desert 1,974) are exactly this type.
- Old niche (13 Oct – 27 Nov 2026): incremental / idle / survivor-like + satisfying job-sim, 60/40.

**First 30 videos goal:** 30 chore videos by ~early January 2027, then judge with real numbers. Do not change the niche again before that. (The four channels reached 1–2K subs after 30–42 tight-niche videos.)

## Format rules

- **One game per video, 40–70 min** (27 Nov 2026; was 60–120). Stop when the game's main goal is done. Never stretch. The four channels' median is 44–59 min; shorter also makes daily uploads possible.
- **Live commentary.** Talk about what's on screen and why you choose things. Silence is fine for a few seconds, not minutes.
- **Light edit:** cut loading, menus, mistakes, dead time. Speed up idle waits (x4–x16) with a small label.
- **No multi-part series.** (Idle Niv stalled after a 15-part series; none of the four channels make series.)
- Second video from one game only if it's different: demo now → "100% full release" later, or a big update.

## Frequency

| Period | Videos / week | How |
|---|---|---|
| From 28 Nov 2026 | **6–7** | Mamunur's decision (27 Nov 2026). 1–2 rest days are fine. Publish **in the morning, as soon as ready, ~7–10 AM Dhaka** (~8–11 PM ET; from 19 Dec 2026; was 2:30–4 AM); FOLLOW videos may be scheduled for the next morning to cover a rest day |
| 26 Oct – 27 Nov 2026 | 3–4 | old rule |

## GO / FOLLOW (replaces the 🔥/🟡/🟢 upload speed labels, 27 Nov 2026)

Every pick gets one label (CLAUDE.md rules 11–12, `/pick-game`, tool `brimlo_wave_scan`):

| Label | When | Publish |
|---|---|---|
| ✅ **GO** | Live English wave, first outlier ≤ 48 h (best ≤ 24 h), **0 big English videos (≥ 30K)** or exactly 1 that is ≤ 24 h old, not cooling | **The same night** |
| 🥈 **FOLLOW** | After the big channels, but the wave is **proven and live**: 1+ English video ≥ 50K in the last 21 days, not cooling. Needs a new angle (100% / ending / full game) | Same night, or the next night for a rest day |
| ❌ LATE / NO | Old or small wave (no ≥ 50K video in 21 days), cooling (3+ channels with 500–50K subs from the last 1–4 days all < 500 views), or no English wave. A new Mana game that fits is GO right away | Do not record. No GO/FOLLOW → a 🎒 BACKUP DEMO (below); none → "No game now, rest" |

| 🎒 **BACKUP DEMO** (6 Dec 2026) | No GO and no FOLLOW game. A free demo ($0) with a real English wave (1+ video ≥ 10K), first outlier ≤ 14 days old, newest small-channel videos still get views (1+ ≥ ~200), chore/swarm fit. Never a game with no wave. Exception: full game launches in ≤ ~3 days → older wave OK | Same night. Expect ~100–300 views: better than no upload |

**Demo → full game (6 Dec 2026):** free demo before launch, then the full game 1–3 days after launch if the demo video got ~1,000+ views in 2 days, price ≤ $5 (or the $10 GO slot), the full game has new things, one recording reaches the goal. Different title + thumbnail; demo end screen → full video. `/pick-game` Step 2c.

**Data:** [wave timing study](../research/reports/2026-11-27-wave-timing-study.md): Brimlo before the big channels avg ~1,800 views, after 2+ big videos ~400, no wave ~110. [Four-channel study](../research/reports/2026-11-27-four-channel-study/README.md): their hits came from GO (KitGain first on Drink the Ocean 105K) **and** FOLLOW (LuckyLemon Punch The Walls 353K four days after the first big video; IdleAlex AMMO DUMP 93K). Brimlo gets ~300–900 from FOLLOW now; it should grow once the niche is tight.

Always say the hours since the first English outlier video; over 48 h → "the launch window has passed". Only English waves count.

**Sources of FOLLOW games:** what Azrilich, ImCade, DangerouslyFunny, Idle cub and the four channels played in the last 10 days (weekly `channel_dump` in `/weekly-review`), kept in the FOLLOW list in `games/backlog.md`.

## Who to learn from

- **CG Grows** — same 1–2h format; one title shape on every video. → copy the system, not the words.
- **Nerfed Reflexes** — "chill" brand, replies to every comment, developers pitch games to them.
- **MOREQUIS** — "I 100% …" and giant-number titles; 1.5–2h videos tripled the channel.
- **Idle Niv** — warning: drifted into long series, stalled.

- **The four growing small channels (27 Nov 2026 study)** — LuckyLemon (huge exact numbers), IdleAlex (daily, calm story titles, fixed time), Ridiculously Random (CAPS + numbers), KitGain (first on browser games). Same start date as Brimlo; tracked every Sunday with `channel_dump`.

Full list: [research/competitors.md](../research/competitors.md).

## Packaging

- **Title A house pattern (27 Nov 2026):** "I [did the chore] [100% of] [GIANT THING] With [tiny tool]" — our two best videos ("I Drank 100% of the OCEAN With a Straw", "I Emptied 100% of a DESERT With a Spoon"). Each growing channel has one fixed title style people recognize. B/C use other patterns.
- **Titles from 6 Nov 2026 (Mamunur): the Brimlo title system** — short first-person story or joke titles like Azrilich and LuckyLemon (patterns P1–P7), **no game name, no "incremental", no "|"**, Title Case, 30–55 characters. Game name in the description and tags. Test on the next 3 videos, then review. Details: [playbook/titles.md](../playbook/titles.md).
- **Never the word "Demo" in a title** (Mamunur, 26 Oct 2026); "demo" goes in the description and tags.
- Thumbnails: one idea, POV hand + giant pile. **Test from 28 Nov 2026:** 2–3 big words at the top on 5 videos (IdleAlex/KitGain style, "DRINK THE OCEAN"), then compare CTR with the no-text videos.

Details: [playbook/titles.md](../playbook/titles.md), [playbook/thumbnails.md](../playbook/thumbnails.md).

## Games

- Themes that break out: **a giant amount of one thing** (ocean, desert, 1,000,000 coins, 10,000 nails, a wall you punch 7 million times), **cozy satisfying cleanup**, **mining/digging**.
- Free first: Steam demos, playtests, browser games, developer keys (Keymailer, email).
- **Budget (27 Nov 2026): up to $10–15/month**, for GO or FOLLOW games ≤ $5, plus one GO game a month up to $10.

Details: [games/backlog.md](../games/backlog.md), [games/checklist.md](../games/checklist.md).

## Money path (honest)

- YPP for new applicants from 1 Feb 2027: **1,000 subs + 8,000 watch hours** (365 days). Brimlo will not reach the old 4,000-hour bar before then.
- 8,000 hours ≈ 35,600 views at 90 min and ~15% watched. That is ~340 views per video at 2/week — **or one big hit**.
- Expect 12–18 months without a hit, 3–6 months with one. Plan energy for the long case.
- RPM for US gaming long-form ≈ $2–6 per 1,000 views (median ~$3.50).

Details: [playbook/monetization-and-policy.md](../playbook/monetization-and-policy.md).

## Sim games "in my own way"

Azrilich is the **game-choice and title-shape model**, not the copy target. Brimlo does it differently:

| Azrilich | Brimlo (my way) |
|---|---|
| Fast edit, jokes, ~20–50 min, ~1 video/day | Calm live commentary, 40–70 min, 6–7 videos/week |
| Skits and fast-talking | Explain what's on screen, why I choose, honest verdict |
| Shows the "wow" result | Shows the **whole journey** and tells viewers if the game is worth buying |

Brimlo's promise: *calm, honest, full-length — no fast cuts, see everything. Good to relax or fall asleep to.* This is also the lower-risk path for monetization (real commentary, real gameplay).
- Use his **title shapes** (Brimlo title system P1–P7 in playbook/titles.md) and **game ideas**, in my own words.
- Do not copy his exact titles or thumbnails.
- Keep the first-30-seconds hook and the "tiny → huge" promise.
