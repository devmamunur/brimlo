# Squeegee Crew — wash every window on a 100-floor skyscraper

| | |
|---|---|
| Status | 📝 planned — record Tue 15 Dec 2026 evening |
| Upload | Wed 16 Dec 2026, 2:30–4 AM Dhaka (publish as soon as ready) |
| Label | ✅ **GO** — new Mana game (posted ~14:32 UTC Tue 15 Dec), 0 YouTube videos of it when checked 9:33 PM Dhaka. Mana rule = GO right away. Same-name warning: "SqueeGee: Window Cleaning Simulator" (Steam) is a different game, its videos got 14–57 views. |
| Game | Squeegee Crew — https://mana.gs/game/squeegee-crew (free browser game, desktop, keyboard + mouse, 1 player or co-op, "about 2 hours") |
| Source | Free browser game (Mana) |
| End screen | Best for viewer + Satisfying Upgrade Games + Subscribe — set: no |
| Playlists | Satisfying Upgrade Games + New Steam Demos Played to 100% (free browser game, like Drink the Ocean) |
| Runs on | Chrome (desktop browser) — play 2 minutes before OBS |
| Mascot | no |
| Target length | 40–70 min (the game is ~2 h: speed up slow floors) |
| YouTube link | |

## Game in one sentence

> I wash every window on a dirty 100-floor skyscraper, floor by floor, from the street to above the clouds.

- Theme: cozy cleanup (chore game)
- Description + tags must say **"Squeegee Crew (mana.gs)"** clearly — the Steam game "SqueeGee" has a similar name.

## Game facts (from the Mana page, not played yet — check in your 2-minute test)

- Soap each window, pull the squeegee through the foam. A clean floor → crank the platform up.
- Two hand winches (one each end). One side faster → the platform tips and loose things slide. Hold the rail: a fall takes you back to the last save.
- Clean windows pay coins. Between groups of floors there is a **ledge**: the game saves, and a **stall** sells gear: soap sprayer, motor winch, grapple line, boots that walk on glass.
- New dirt as you go up: bird poop, open windows that hit the platform, pigeons, wind and rain, ice above the clouds.
- Behind some windows: a boss in a panic, a cat on the glass, a man asleep in a duck float. Balconies have things to grab.
- The tower turns from brown to shiny; the street gets small, then goes under the clouds.
- The top: all dirt at once, the strongest wind, and a hawk that steals loose tools. Last window clean → the whole tower is clean.
- No YouTube videos to learn from yet → no timing table. Guess: first stall at the first ledge (maybe floor 5–10).

## Titles

```
A (live): I Cleaned 100% of a GIANT Skyscraper With One Squeegee
B (swap): My Boss Made Me Clean a 100-Floor Skyscraper
C (swap): I Washed Windows Until the Street Disappeared
```

- A needs the **last window clean** (whole tower). If you don't finish: "I Cleaned a GIANT Skyscraper With One Tiny Squeegee" (no 100%).
- B is true from the start line. C is true once you are above the clouds.
- Scores (brimlo_score_title, estimate): A 91 · "I Washed Every Window on a 100-Floor Skyscraper" 77 · B-style 58 (a joke swap, fine).
- Playlists: Satisfying Upgrade Games + New Steam Demos Played to 100%.

## Thumbnail idea

- Type: before → after (one half brown dirty glass, one half shiny) + giant tower
- Words: "100 FLOORS" (or "ONLY 1 SQUEEGEE")
- Picture: tiny me on a tilting platform, white hand with black outline holding a squeegee, a tall tower going into the clouds, bright blue sky (house style v4, top 25% empty).

## Recording script (short card)

**Before you press record**
- Open the game in Chrome, play 2 minutes: learn the soap + squeegee keys and the winch. Then **start a new save** (or reload) before OBS.
- Don't read the help text or the Mana page on video.
- First upgrade: the first thing you can buy at the first ledge stall (soap sprayer if it's there). If no stall before 1:30, say the "Not yet" line and keep washing.
- OBS: `python3 tools/obs-check/check.py` before, `--last` after a 20-second test.

**The start (0:00–0:15)**

| Time | On screen | Say |
|---|---|---|
| 0:00 | On the platform, at the first window | "Hey everyone, good to see you again. Today I'm gonna play Squeegee Crew." |
| 0:04 | **Start soaping the first window** | "My boss called me. He said: clean every window on this building… or you're fired." |
| 0:09 | Pull the squeegee | "His office is on floor 100. So I'm washing all 100 floors." |
| 0:13 | First window clean | "With one squeegee. Let's go." |

Why check: a friend asks "why?" → "Or I'm fired." OK — and funny, because his boss could just call a company.

**First loop (0:15–1:30)**
- First coins: "[X] coins. One window. Only… a lot more to go."
- First floor clean, crank up: "Floor 1, done. Up we go."
- Tilt: "Wait, wait — left side, right side. Slowly."
- "Not yet" #1 — look up: "Floor 100 is up there. I can't even see it. …Not yet."
- "Not yet" #2 — look down: "I can still see the cars down there. For now."
- First stall: "[Item] — it makes me faster. Buying it." → test: "Before: [X] seconds a window. Now: [X]. Nice."

**Running joke — "Don't mind me"** (new; from the game: people and animals behind the windows). Use it 4–5 times:
- First person inside: "Hi! Just cleaning. Don't mind me."
- The cat: "Hi, cat. You're my best customer."
- The man in the duck float: "Sir? …Sir? Okay. He's sleeping. Don't mind me."
- The boss in a panic: "Hi, boss! Look, I'm working!" (payoff of the start)
- Late: "Hello again, everyone. Yes, still me."

**Big moments**

| Moment | Say |
|---|---|
| Score | "Floor [X] of 100. [X] coins." |
| Bird poop | "Who did this? …Oh. Pigeons." |
| Window opens into the platform | "Hey! Closed, please. I'm cleaning here." |
| Fall | "Nooo. Okay. Back to the last save. Hold the rail, Brimlo." |
| New gear | "[Item]. This changes everything. Let's test it." |
| Wind / rain | "It's raining. Great. Free water." |
| Remember payoff | "Remember the cars down there? Now I only see clouds." |
| Ice | "Ice on the windows. Floor [X]. It's cold up here." |
| Hawk takes a tool | "Hey! Give it back! That's my [tool]!" |
| Slow part | "Okay. Slowly. Let me skip ahead a bit." |
| Before → after | "Look down. Brown at the start… shiny now." |

**Subscribe line** (after the first big gear, ~5–10 min): "Want to see if I can reach my boss on floor 100? Subscribe and stay with me."

**Ending**
1. "And that's it! I was just one guy with one squeegee. And look at me now. All 100 floors, clean."
2. "My favorite part? [X]."
3. "If you like calm games where something small gets really big, you'll like this one."
4. "Thanks for watching. See you next time."
- (Not finished? Line 1: "I was just one guy with one squeegee. Now I'm on floor [X], above the clouds.")

**Practice lines (say each 3 times)**
1. "My boss called me. He said: clean every window on this building… or you're fired."
2. "His office is on floor 100. So I'm washing all 100 floors."
3. "With one squeegee. Let's go."
4. "Wait, wait — left side, right side. Slowly."
5. "Remember the cars down there? Now I only see clouds."

**Words (with Bangla)**

| Word | Bangla | Say it like |
|---|---|---|
| squeegee | কাচ মোছার রাবার ব্লেড | SKWEE-jee |
| Squeegee Crew | স্কুইজি দল (গেমের নাম) | SKWEE-jee KROO |
| skyscraper | আকাশচুম্বী ভবন | SKY-skray-per |
| window / pane | জানালা / কাচ | WIN-doh / payn |
| platform | ঝোলানো মাচা | PLAT-form |
| winch | দড়ি টানার চাকা | winch |
| ledge | ভবনের কিনারা | lej |
| pigeon | কবুতর | PIJ-in |
| hawk | বাজপাখি | hawk |
| fired | চাকরি থেকে বরখাস্ত | FY-erd |

## Chapters

```
00:00 
```

## Description

```
(after recording — /finish-video)
Game: Squeegee Crew (free browser game on mana.gs) — https://mana.gs/game/squeegee-crew
```

## Tags

Squeegee Crew, squeegee crew mana, mana.gs, window cleaning game, skyscraper cleaning game, incremental game, cleaning game, relaxing gameplay, brimlo

## Results

| Check | 7 days | 28 days |
|---|---|---|
| Views | | |
| Impressions CTR | | |
| Average view duration | | |
| Subs gained | | |
| Watch hours | | |

**Lessons:** 
