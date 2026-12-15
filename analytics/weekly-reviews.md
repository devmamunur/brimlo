# Weekly reviews

Every Sunday (~20 min). Run `/weekly-review` — Claude will ask for the numbers and fill this in.

Where to find numbers in YouTube Studio:
- **Channel:** Analytics → Overview (views, watch time, subs) — set "Last 7 days".
- **Per video:** Content → video → Analytics → Reach (impressions, CTR, traffic sources) and Engagement (average view duration, retention at 30 s and 5 min).
- **YPP progress:** Earn tab.

## Template

```
## Week N · DD Mon – DD Mon YYYY

Channel (last 7 days): views __ · watch hours __ · subs +__ · total subs __ · 365-day watch hours __
Videos this week: __ (planned __)

| Video | 7-day views | CTR | Avg view | Ret. 30s | Ret. 5min | Subs | Top traffic source |
|---|---|---|---|---|---|---|---|

Best video & why:
Worst video & why:
Hours worked: __ · Energy (1–5): __
Decision for next week:
```

---

<!-- Reviews go below, newest first -->

## Week 8–10 · Wed 25 Nov – Mon 14 Dec 2026 (3 weeks, done Tue 15 Dec 2026)

Sources: YouTube Studio Advanced mode (17 Nov – 14 Dec, read in Chrome), Studio Earn tab (data as of 10 Dec), Brimlo Radar `brimlo_channel_analytics` (API, to 14 Dec), daily public-view snapshots (to 15 Dec), `channel_dump` of the five tracked channels (15 Dec).

Channel (28 days, Studio): **18,532 views** · **548.8 watch hours** · **+17 subs** · 129,886 impressions · CTR **4.0%** · avg ~1:47 (watch hours ÷ views)
Channel (last 7 API days, 8–14 Dec): 2,086 views (721 engaged) · 73.6 h · +4 subs. The newest two videos (Untangle, Scrap the Giant) are mostly not in the API yet: 48-hour views in Studio = 3,049.
Total subs **24** (was 11 on 26 Nov) · qualified watch hours **588** (Studio Earn, 10 Dec) · 365-day API hours 678
Videos in these 3 weeks: **11 long** (~3.7 a week; goal 6–7). This week (8–14 Dec): 4 (Goblin Must Clean, Unharvest, Untangle The Internet, Scrap the Giant). Drain It All was recorded and edited (77:42) but never published.

| Video | ~7-day views | Impressions (28 d) | CTR | Avg view* | Subs | Note |
|---|---|---|---|---|---|---|
| Put Out The Sun ⭐ | 2,450 | 19,453 | 3.7% | 1:40 | 3 | FOLLOW, best of the 3 weeks; 1,700 views on day 1 then flat |
| Every Last Grain (itch) ⭐ | 2,350 | 11,585 | 6.3% | 0:35 | 1 | best CTR, but Home viewers left very fast |
| Untangle The Internet (day 2) | 1,800 | 8,129 | 4.5% | 1:27 | 1 | game name in [brackets] test; 28% at ~2:08 |
| Every Last Grain (Mana) | 1,477 | 16,854 | 3.1% | **3:14** | 3 | longest watch (85.7 h, 2nd most hours on the channel) |
| Scrap the Giant (day 1) | 1,351 | 7,730 | 4.0% | 0:45 | 0 | "ONLY 2%" text thumbnail |
| Goblin Must Clean (day 6) | 1,155 | 9,496 | 3.0% | 1:15 | 3 | KitGain's Goblin video: 336 |
| Kick Rocks | 947 | 11,086 | 3.0% | 0:53 | 3 | |
| Heroll: IF | 565 | 4,922 | 2.3% | 0:53 | 0 | weak → OP combat game, not chore |
| Unharvest (day 4) | 383 | 5,164 | **2.2%** | 1:14 | 1 | Azrilich's Unharvest = 230K; ours did not get clicked |
| Move the Mountain | 321 | 1,789 | 2.7% | 1:24 | 1 | GO, but YouTube barely showed it |
| Mailed It! | 81 | 1,225 | 2.7% | 3:50 | 0 | GO with no real wave; title swap did not help |

*Avg view = Studio watch hours ÷ views. Views now count from the first frame, so this looks lower than the old Studio "avg view duration".
Retention (API): Goblin 27% at ~1:25, 12% at ~3:30 · Put Out The Sun 21% at ~1:51, 10% at ~4:38 · Untangle 28% at ~2:08, 15% at ~5:20 (small sample). **Still ~75% gone by 2 minutes.**

Traffic, 28 days (Studio): **Browse 12,007 views (65%) but only 126.5 h (23%), ~38 s per view, CTR 4.0%** · **Suggested 3,100 views but 301.7 h (55% of all watch time), ~5:50 per view, CTR 3.2%** · Search 2,749 views, 42.3 h, CTR 9.1% · Direct 226 views, 42.4 h.

Best video & why: **Put Out The Sun** — a FOLLOW game with a live wave (FloppySims 123K), a clear chore joke, 19.5K impressions. Close second: **Every Last Grain (Mana)** — fewer views but the most watch time of the 3 weeks (85.7 h): long, calm 100% run that Suggested viewers stayed with.
Worst video & why: **Mailed It!** (81 views) — the wave was thin and the first title did not show a giant job. **Unharvest** is the big miss: the game's wave was huge (Azrilich 230K) but our CTR was 2.2% — a packaging problem, not a game problem.
Pattern 1 (sure, now ~30 videos): **wave = views.** The 7-day median went from ~180 to ~950 since we only play wave games.
Pattern 2 (new, fairly sure): **Browse brings views, Suggested brings hours.** Home viewers stay ~38 s; Suggested viewers stay ~6 min. Videos placed next to the big channels' videos of the same game (Every Last Grain Mana, Drink the Ocean) earn the hours.
Pattern 3 (sure): views come in a 2–3 day burst, then almost stop (Put Out The Sun: 2,408 by day 3, 2,481 by day 12).
YPP pace: 548.8 h in 28 days = **~137 h/week** (need ~154). Close, but the last API week was only 73.6 h. 588 qualified hours = 7.4% of 8,000.
Subs: 17 from 18.5K views (~0.9 per 1,000) — still very low.
Thumbnail text test: **text did not win** (text videos avg 3.1% CTR vs no-text median 3.9%; weak proof). Now optional (`playbook/thumbnails.md`).
Niche + volume: 9 of 11 videos were chore games (Heroll + Untangle are not pure chore). Toward 30 chore videos: ~16 since 27 Nov (guess from the log). Game budget December: Unharvest $3.43 (SCRAPSCRAP not bought) → ~$3.43 of $10–15.
Five tracked channels this week (8–14 Dec): **LuckyLemon** 3,130 subs, 5 videos, best AMMO DUMP 7.0K — and replays of older wave games still get 2.7–5.8K (Drink the Ocean 5.3K, Quadrillion Carrots 5.8K, Every Last Grain 2.7K). **IdleAlex** 1,620 subs, 7 videos, best The Longest Sword 5.8K, 10 Million Pixels 5.1K. **Ridiculously Random** 1,800 subs, 2 videos (drifting to Terraria), best 759. **KitGain** 407 subs, 1 video (Goblin Must Clean 336). **Azrilich** 111K subs, 7 videos, Unharvest 230K, Rice And Shine 87K, Quadrillion Carrots 64K. FOLLOW list task: not checked this time (?).
Hours worked: ? · Energy (1–5): ?

Decision for next week:
1. **Swap Unharvest to title B now** ("I'm Allergic to Wheat, So I Killed Every Field"): 2.2% on 5.2K impressions, the wave is still huge. (Not done yet — waiting for Mamunur's OK.)
2. **Fill the gap to 6–7 a week with finished work first:** Drain It All is edited (77:42) and sits unpublished. Its wave is old, so expect few views, but it is ~free watch time. Publish it on a rest night.
3. **Aim for Suggested, not only Browse:** play the 100% run of the game the big channels just played (FOLLOW), and in the first 2 minutes show the giant goal + first upgrade fast. Watch "Ret. ~2 min" every review (now 21–28%; target 30%+).
4. **Watch for Quadrillion Carrots (full game):** Azrilich 64K + LuckyLemon 5.8K this week = live FOLLOW wave. We played only the old demo (60 views). Check it in tonight's `/pick-game`.


## Week 6–7 · Wed 11 – Tue 24 Nov 2026 (full audit, done Thu 26 Nov 2026)

Sources: YouTube Studio Advanced mode (28 Oct – 24 Nov), Studio Earn tab (data as of 20 Nov), vidIQ / YouTube Analytics API (to 22 Nov), daily public-view snapshots (brimlo tool, to 25 Nov).

Channel (28 days, Studio): **11,444 views** · **360.3 watch hours** · **+9 subs** · 60,097 impressions · CTR **5.4%** · avg view 4:28
Channel (last 7 API days, 16–22 Nov): 5,674 views · **183 h** · +4 subs. Week before (9–15 Nov): 3,131 views · 89 h. Week before that (2–8 Nov): 1,110 views · 35 h.
Total subs **11** · qualified watch hours **306** (Studio Earn, 20 Nov) · 365-day API hours 368 (incl. now-private Shorts)
Videos in these 2 weeks: 6 long (Shred a Billion, Wipe Them Out!, Drink the Ocean, Big Ice, The Pool Problem, Every Last Grain). Shorts stopped 18 Nov.

| Video | ~7-day views | Impressions (28 d) | CTR | Avg view | Ret. ~2 min | Subs | Note |
|---|---|---|---|---|---|---|---|
| Drink the Ocean ⭐ | ~3,800 | 20,014 | 6.5% | 4:17 | 17% at 1:55 | 2 | wave game, best ever; 133 h = 37% of all watch time |
| Every Last Grain (day 1) | 810 | 2,183 (day 0) | 7.7% | ? | too early | ? | wave game, best start ever |
| Mycelarium ⭐ | 636 | 5,458 | 3.7% | 4:06 | | 0 | launch wave |
| Wait, They Can Climb?! | 468 | 3,563 | 4.9% | 6:15 | | 0 | |
| Big Ice | ~425 | 2,686 | 2.9% | 3:18 | 20% at 1:31 | 0 | CTR lowest of the new ones |
| Wipe Them Out! | ~200 (est.) | 2,740 | 4.1% | 4:29 | | 0 | grew late (442 by day 12) |
| Shred a Billion | ~160 (est.) | 2,149 | 4.8% | 2:28 | | 1 | |
| The Pool Problem | 14 (day 4) | **79** | 5.1% | 0:15 | | 0 | no wave → YouTube barely showed it |

Traffic, 28 days (Studio): **Suggested 1,039 views but 140 h (39% of watch time), avg 8:04, CTR 4.5%** · Search 3,878 views, 92 h, avg 3:03, CTR 8.9% · Browse 5,262 views, 82 h, avg 3:48, CTR 3.7% · Shorts feed 844 views, 1.6 h, 0 subs (confirms the stop).
After the Drink the Ocean spike (19–22 Nov), views fell to ~250/day but watch time **rose** to ~1,400 min/day (~23 h/day): suggested viewers watch long.

Best video & why: **Drink the Ocean** — free browser game with a fresh English YouTube wave (~23 h old at pick), a clear "100%" goal in the title, 6.5% CTR on 20K impressions.
Worst video & why: **The Pool Problem** — 79 impressions in 4 days. No YouTube wave (0 videos on the game), published at 1 PM Dhaka, viewers left in 15 s. Title swap could not help: the problem is reach, not CTR.
Pattern (now sure, 18 videos): **wave = views.** Every top video had a live YouTube wave. No-wave videos: 14–160 views.
Pattern 2 (sure): **~80% leave in the first 2 minutes** on every video. This is still the biggest leak.
Pattern 3 (new): **subs are very low** — 9 subs from 11,444 views (~0.8 per 1,000 views).
YPP pace: ~150–180 h/week in the last week (was ~30). 8,000 h needs ~154 h/week for a full year. For the first time we are near pace — but only because of one hit. 306 qualified hours now (3.8%).
Hours worked: ? · Energy (1–5): ?

Decision for next week:
1. **Wave games only** (keep rule 12). The Pool Problem proved it again. No "first video on a quiet game" picks.
2. **Fix the first 2 minutes** (`/hook` on every video): show the end result in the first 10 s; goal in one sentence by 0:20; first upgrade by 1:00. Target: 30% still watching at 2 min (now ~17–20%).
3. **Ask for the subscribe once, at the first big win** (not at the start), and pin a comment that links the next wave video. Track subs per video.
4. **Publish time review due ~27 Nov** (Drink the Ocean and Every Last Grain both went out late night Dhaka and did well — check before changing).

## Week 5 · Wed 4 – Tue 10 Nov 2026 (first review, done Wed 11 Nov 2026)

Sources: vidIQ / YouTube Analytics API (whole days, ~2 days behind), YouTube Studio Advanced mode (13 Oct – 9 Nov 2026), Studio Earn tab (data as of 5 Nov), public view snapshots (brimlo tool).

Channel (last 7 days, 4–10 Nov): views **840** (engaged 359) · watch hours **29.6** · subs **+1** · total subs **3** · 365-day watch hours **75 qualified** (Studio Earn, as of 5 Nov) / 99.4 (API, to 10 Nov)
Channel (28 days, Studio): 19,181 impressions · CTR **4.5%** · 3,463 views · avg view 5:25 · 114.6 watch hours
Videos this week: 4 (Ant Mill Inc, Way Too Many Fish, Mycelarium, Wait They Can Climb) (planned 3–4)

| Video | ~7-day views | Impressions (28 d) | CTR | Avg view | Ret. ~40 s–2 min | Ret. 5 min | Subs | Top traffic source |
|---|---|---|---|---|---|---|---|---|
| I Am Plague ⭐ | ~540 | 4,671 | 6.5% | 7:10 | ? | ? | 3 | Browse + Search |
| Seabun ⭐ | ~420 | 2,161 | 3.5% | 5:33 | ? | ? | 0 | ? |
| Ant Mill Inc ⭐ | ~360 | 2,423 | 4.1% | 2:06 | 38% at 0:39 | ~7% | 0 | ? |
| Outbreak Z ⭐ | ~314 | 2,933 | 6.2% | 5:43 | ? | ? | 0 | ? |
| Mycelarium (day 3) | 344 | 1,454 | 3.9% | 3:26 | 34% at 1:55 | ~24% | 0 | ? |
| Way Too Many Fish (day 5) | 145 | 939 | 3.0% | 11:28 | 23% at 1:43 | ~17% | 0 | ? |
| Pack Ripper | ~110 | 952 | **1.0%** | 1:56 | ? | ? | 0 | Browse (Home viewers ~15 s, 6 Nov) |
| Quadrillion Carrots | ~60 | 739 | 3.7% | 4:11 | ? | ? | 0 | ? |
| Deforest a Planet | ~46 | 438 | 5.7% | 1:32 | ? | ? | 0 | ? |
| Rust & Shine | ~44 | 328 | 7.3% | 2:26 | ? | ? | 0 | ? |
| Scrapecremental | ~39 | 327 | 1.5% | 3:57 | ? | ? | 0 | ? |
| Digging a Hole | ~23 | 1,360 | 1.7% | 0:35 | ? | ? | 0 | ? |
| Wait, They Can Climb?! (day 1.5) | 77 | 71 | 5.6% | 23:35 | too early | | 0 | |

Retention numbers are from the API curve (1% steps), small samples (30–122 viewers): rough.

Traffic, 28 days (Studio): Browse 10,195 impressions, CTR 3.3%, 2,306 views, avg 4:01 · **Search 2,275 impressions, CTR 11.7%**, 692 views, avg 7:03 (33% of watch time) · Suggested 6,322 impressions, CTR 3.8%, 331 views, avg 6:34. Browse impressions climbed to ~1,500/day by 9 Nov.

Best video & why: **I Am Plague** (1,109 views, 52 of 115 watch hours in 28 days). Playtest played during its YouTube wave, clear "100%" goal, 6.5% CTR, 7:10 avg. Still ~45 views/day at day 24.
Worst video & why: **Pack Ripper** (CTR 1.0% on 952 impressions, avg 1:56). The title/thumbnail did not make people click, and the few who clicked left fast. Digging a Hole (1.7%, 0:35) and Scrapecremental (1.5%) are also weak packaging.
Pattern (fairly sure, 11 videos): **all 4 hits (+ Mycelarium) came out while their game had a YouTube wave.** Wave videos: ~314–540 views in 7 days. No-wave videos: ~23–110. Title pattern and length matter less than this.
Pattern 2 (sure): **most viewers leave in the first 1–2 minutes** (only 23–38% still there). The few who stay, stay long (Fish 11:28 avg, Wait 23:35).
YPP pace: ~30 h/week now. 8,000 h in 365 days needs ~154 h/week. At this pace: ~1,500 h/year. Gap ×5.
Hours worked: ? · Energy (1–5): ?

Decision for next week:
1. **Only wave games.** Keep rule 12 (fresh-first). No "quiet day" filler videos with no wave (they get ~45 views).
2. **Fix the first 60 seconds on every video** with `/hook`: show the end result in the first 10 s, say the goal in one sentence, cut menus/tutorial talk. Target: 50% still watching at 1 min.
3. **Done Wed 11 Nov:** titles swapped in Studio for Pack Ripper, Scrapecremental (game name kept for search) and Digging a Hole (see video files). Pack Ripper also needs a new thumbnail (Mamunur). Check CTR again Wed 18 Nov.

