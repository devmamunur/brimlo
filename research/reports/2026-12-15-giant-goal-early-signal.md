# Giant-goal names and early signals — Tue 15 Dec 2026

**Question (Mamunur):** should a game with a giant number / "Every Last" / "Too Many" in its name be GO earlier — e.g. one small English video with ~1K views in a day, before any big channel?

**Data (free, local Radar DB):** 24,095 stored videos, English long videos (≥ 10 min) grouped by game; views at 6–48 h from snapshots. "Early signal" = a channel under 10K subs got ≥ 1,000 views within 2 days, within 72 h of the game's first English video, before any 30K video. "Proven wave" = an English video ≥ 50K within 21 days, after the signal. Script: scratchpad `study.ts` (not kept).

**Result**
- 37 games had an early signal. **12 (32%) became proven waves** (Every Last Grain, Mycelarium, SCRAPSCRAP, The Longest Sword, Colonials, Bamboo Ronin, Put Out The Sun, One More Pop, Grape Stomper, Dice Hoarder…). 25 did not (Desert Cleaner 44K, Out Of The Woods 27K, Untangle The Internet 21K…).
- Only **1** of the 37 had a giant-goal name (Every Last Grain → wave). Quadrillion Carrots, 10 Million Pixels, SHRED A BILLION, Too Many Locks are stored without early snapshots, so they could not be tested.

**Our own videos (videos/log.md):** giant-goal/chore games with a wave 1,477–3,800 views (Drink the Ocean, Every Last Grain ×2); without a wave 46–321 (Deforest a Planet, SHRED A BILLION demo, Move the Mountain).

**Decision:** giant-goal = priority flag, re-check ~6 h, tie-breaker (tools + `/pick-game`). **No change to the GO thresholds** — 1 example is not 20+. Hand check for a 🔢 game marked LATE only because its first signal is 48–96 h old with no big video yet. Re-run when ~20 giant-goal games with early snapshots are stored.
