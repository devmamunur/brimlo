# Game-picking checklist

Score every game before you plan a video. Record it only if it passes **all "Must"** and **at least 3 "Strong"**.

## Must (all)

- [ ] Incremental / idle / clicker / survivor-like / tower-defense game, **or a satisfying job-sim with upgrades** (cleaning, restoring, junkyard, mining…), on **Steam or itch.io** (itch.io HTML5 browser games run on the Mac with no CrossOver). Not Roblox, not mobile, not a fan game with someone else's brand.
- [ ] **Run check passed:** your own 10-minute test in **CrossOver Steam** worked (launch, one upgrade loop, smooth, OBS capture). CrossOver Steam is the main way; Mac Steam only if it is smoother. Windows-only is fine. No anti-cheat.
- [ ] Numbers or the world **visibly grow** on screen.
- [ ] It fits **one video**. No Part 2.
- [ ] The developer allows videos and monetization (Steam page, press kit, or Discussions; email if unsure).

## Strong (at least 3)

- [ ] **New:** demo, playtest or launch in the last 10 days, or coming soon.
- [ ] The idea fits in **one strange sentence** ("rats eat a city", "feed an AI").
- [ ] Hot theme: dark/horror · swarm/army from nothing · cozy cleanup · mining/digging/fishing.
- [ ] You can **100% it** in one 3–4 h session.
- [ ] Idle Cub, Dex and MOREQUIS have **not** covered it yet, and **no English video has 10K+ views** — or you have a clearly different angle.
- [ ] **Simple everyday idea** anyone gets in one second (emails, coins, dust, leaves, carrots). These were Ridiculously Random's hits (study 25 Oct 2026).
- [ ] A clear thumbnail exists: before/after or a giant number.

## Money

- [ ] Free (demo / playtest / F2P / key)? → good.
- [ ] Paid? → on sale, and this month's total stays under $15.

## Mac test (10 minutes)

1. **Start in CrossOver Steam** (the main way, Mamunur 25 Oct 2026: it often runs smoother than Mac Steam; Seabun failed on Mac Steam but runs in CrossOver). Use Mac Steam only if CrossOver has problems.
2. Problems in CrossOver? Check the CodeWeavers compatibility DB for tips.
3. CrossOver → Windows Steam → install → launch.
4. Play one upgrade loop. Check sound and mouse.
5. OBS: is the game window captured? Is the mic on its own track?
6. **Game crashes on launch?** CrossOver → Quit All Applications → Bottle → Graphics: try **DXMT** (fixed I Am Plague), then D3DMetal, DXVK, WineD3D. Max 30 minutes, then drop it.
6b. **Game starts, but the 3D world is blank / all one colour (menus and text work)?** Often a **Godot** game (folder has a `.pck` file and `libgodot…dll`) trying Vulkan, which fails on the Mac (log `%APPDATA%\<Game>\logs\godot.log`: "Couldn't create Vulkan graphics pipelines"). Fix (Peel These Walls, Tue 22 Dec 2026, worked first try): CrossOver → Quit All Applications → bottle **Graphics: D3DMetal** → Steam → game → Properties → Launch Options: `--rendering-driver d3d12` → Play **from Steam**. Still blank → `--rendering-driver opengl3`. (Mailed It, also Godot, ran on D3D12 too.)
7. Pass → write "CrossOver ✅ [date] + graphics mode" in [backlog.md](backlog.md). Fail → write ❌ and why.

---

## Satisfying job-sim picks — LATER QUEUE (from the Azrilich study)

**Decision 13 Oct 2026:** finish the owned and planned games first (see [plan/calendar.md](../plan/calendar.md), through ~Tue 24 Nov). Start buying/testing these only after that, or when a scout slot is open and the owned games are used up. Do not buy any of them now.

Source: game-scout, 13 Oct 2026. Game names were matched from video titles, **not confirmed by the creator** — look at the real video once before you rely on a match. Prices and reviews change: check Steam before buying. **Every Windows-only game needs a CrossOver test** (try Graphics = DXMT first). Budget rule still applies (free first, max $10–15/month).

| # | Game | Price | Mac | Why pick | Evidence (Azrilich video) | Match |
|---|---|---|---|---|---|---|
| 1 | **Carpet Cleaning Simulator** | $4.69 | **Native macOS** (check the Apple icon) | Run-based upgrades, ~3 h, cheap, no CrossOver risk | "clean this carpet before the world ends" 458K · "clean 100% of these dirty carpets" 98K | Likely |
| 2 | **Death by Taxes** (free demo now, full game Dec 2026) | Demo free | Windows → CrossOver | Time-sensitive demo; upgrades + skill trees; "spend $1 billion" idea | "spend $1 billion before the tax man took it" 230K | Likely |
| 3 | **I Need to Fix My Dream Car (But I Work at a Junkyard)** | ~$7.49 | Windows → CrossOver (demo exists: test first) | Clear end goal, cozy loop | "fix my dream car… junkyard" 129K | Confirmed by title |
| 4 | **WHERE the F$CK is my BITCOIN** | $4.69 | Windows → CrossOver | True incremental: dig, sell, upgrade, new landfills. Mixed reviews (61%) → try the demo/refund window | "bought a dump to find my lost bitcoin" 180K | Likely |
| 5 | **Museologist: Tidy Up the Museum!** | $4–6 | Windows → CrossOver | 90% positive; modest upgrades (puzzle-sim feel) | "restore every puzzle in this destroyed museum" 86K | Likely |
| 6 | **Black Friday Janitor** | $3.99 | Windows → CrossOver | Tagged Incremental, 97% positive; too long for one session (30,000+ tasks) → record the best 2–3 h | no video match | Guess |
| 7 | **Metal Detector Island** | $6.79 | Windows → CrossOver | Find, sell, upgrade. Only 5 reviews — risky | "upgraded my metal detector until it made me rich" 72K | Guess |
| 8 | **Restore Your Island** | ? | ? | Trash island → paradise, ~4–5 h | "trash island to a tropical paradise" 173K | Guess (low) |

**Still unknown (his biggest videos!)** — open these in a browser and read the description or pinned comment for the game name, then tell me:
- "I scammed a billionaire with fake art" — https://www.youtube.com/watch?v=UPoRC1XAbO0 (750K)
- "I turned my backyard into NASA" — https://www.youtube.com/watch?v=IlE77UYb3H0 (520K)
- also: "opened abandoned safes" JdTF1PDFxVg · "shredded old video games" vDBDMyWeTCU · "restored abandoned properties" NsJVM2wzGI8

### Extra rules for sim games

- [ ] **Progression test:** after 10 minutes, do you have upgrades, new tools or growing numbers? If not → skip (plain sims go on the one-video list).
- [ ] Can you reach a clear **end or 100%** in 3–4 hours (or does it have a natural "best 2–3 hours" cut)?
- [ ] Is there a **big goal for the title** ("clean the whole world", "spend $1 billion", "find the bitcoin")?
- [ ] Not more than 2 sim videos in a row — mix with classic incrementals (target ~60% incremental / 40% sim).
