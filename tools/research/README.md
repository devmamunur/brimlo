# Brimlo Radar

**Brimlo Radar** = our own free research tool, the vidIQ replacement since 28 Nov 2026 (folder `tools/research/`). Say "open Radar" / "run Radar" to start the website. It finds keywords, outlier videos, competitor uploads, title and tag ideas, and tracks the channel. It also researches **outside YouTube**: Steam games, demos and reviews, itch.io, Reddit (official API) and any web page (polite scraper). Claude Code can use it directly (MCP), you can use it in the terminal (CLI), and you can look at the same data in a dashboard.

| Way | How |
|---|---|
| **Claude Code (MCP)** | Registered in the repo's `.mcp.json`. Tools are named `brimlo_*`. Restart Claude Code once to load them. |
| **Terminal (CLI)** | `pnpm research:cli <command> "<text>" [--flag value] [--json]` |
| **Website** | `pnpm radar` (same as `pnpm research:dev`) → http://localhost:5173 · Claude Desktop: preview `brimlo-radar` |

All three read and write one SQLite file in `data/`. What Claude finds shows up in the dashboard.

## Setup (once)

```bash
cd tools/research
pnpm install
cp .env.example .env        # then add your key, see "Get a YouTube API key"
pnpm test                   # 70+ tests
pnpm research:cli quota_status
```

Needs Node 24 or newer (uses the built-in `node:sqlite`).

### Get a YouTube API key

1. Open https://console.cloud.google.com and pick (or create) a project.
2. **APIs & Services → Library** → search **YouTube Data API v3** → **Enable**.
3. **APIs & Services → Credentials → Create credentials → API key**.
4. In **API restrictions** choose **Restrict key** → tick only **YouTube Data API v3** (type `YouTube` in the filter). Leave application restrictions on **None**.
5. Put it in `tools/research/.env`: `YOUTUBE_API_KEY=your_key`.
6. `pnpm research:cli quota_status` must say `Mode: live`.

Never put the key in git or in a chat. `.env` is ignored by git.

### Demo mode

With an empty `YOUTUBE_API_KEY` the tool uses **fake** video/channel data and a separate file (`data/brimlo.demo.sqlite`), so fake numbers never mix with real ones. Every answer says `source: demo`. Autocomplete suggestions are still real. The dashboard shows a red banner.

### yt-dlp (only for transcripts)

The system yt-dlp is often too old and fails. Install a private copy (does not touch your system):

```bash
python3 -m venv .venv && .venv/bin/pip install -U yt-dlp
```

The tool uses `.venv/bin/yt-dlp` automatically (or the path in `YT_DLP_PATH`). Update it now and then with `.venv/bin/pip install -U yt-dlp`.

## Quota (important)

Free limit: **10,000 units per day**, reset at midnight Pacific time.

| Call | Cost |
|---|---|
| Search for videos (`search.list`) | **100** |
| Videos, channels, uploads, comments (`*.list`) | 1 per call (up to 50 items) |
| Autocomplete, transcripts, scoring titles | 0 |

- About **88 searches per day**. A keyword search is ~102 units. A channel check is ~3.
- The tool **warns at 70% and stops at 90%** (enforced in `quota/guard.ts`, with tests).
- Everything is cached for 24 hours. A cache hit costs 0. The same niche query is shared by `outliers`, `title_patterns`, `description_and_tags`, `trending` and `idea_engine`.
- Use `--estimate_only` (keyword_research, idea_engine) to see the cost first. The dashboard asks you to confirm before it spends units.

## Tools

| Tool | What it does | Cost |
|---|---|---|
| `quota_status` | Units used today, searches left | 0 |
| `keyword_research` | Autocomplete + top 50 videos + competition & opportunity scores | ~102 |
| `outliers` | Videos far above their channel's normal views. Modes: `query` (niche), `channels`, or tracked competitors | ~102 / ~3 per channel |
| `competitors_seed / _add / _remove / _list / _refresh` | Track channels; refresh = new uploads + outliers | ~3 per channel |
| `channel_stats`, `channel_videos` | One channel's numbers and recent uploads | ~3 |
| `video_stats`, `video_tags`, `video_comments` | One video | 1–4 |
| `video_transcript` | Captions with timestamps (yt-dlp) | 0 |
| `similar_videos`, `similar_channels` | By title words and tags. Local DB is free; `online` adds a search | 0 / 100 |
| `score_title` | Scores 1–5 titles 0–100 against `playbook/titles.md` (27 Nov 2026: house pattern + P1–P7, no game name — pass `game`, no Demo/incremental, 30–55 chars, max 1 CAPS word) | 0 |
| `title_patterns` | Which title shapes win in a niche | ~102 |
| `description_and_tags` | Common tags (≤500 chars), hashtags, description keywords | ~102 |
| `trending` | Fast-growing videos in a niche | ~102 |
| `youtube_search` | One YouTube search with research numbers: last N hours (`hours: 0` = all time), sort by views/date, long/medium/short, Gaming category, English bias. Each video: subs, age in hours, views per hour, outlier score (estimate), language, live yes/no and the **game name** (from Steam/itch/browser-game links → "The game is called …" / "I played 100% of X" in the description → title). Cached 2 h | ~102 |
| `wave_scan` | For /pick-game: 7 searches (last 48 h) grouped **by game**; each game gets OPEN / CROWDED / OLD / NO_ENGLISH_SIGNAL, hours since the English wave started, English long videos, best outlier, English views per hour. Then a **history check** (game name, all time) for every OPEN or CROWDED game (up to 10): older videos of the same game → OLD; same name but maybe another game (Roblox…) → `possible_name_clash`. Signal videos with no game name are listed in `unknown_game_signals`. `shortlist` = up to 3 OPEN games. `estimate_only` first | ~102 per search (≈700–1,700) |
| `idea_engine` | Evidence pack for a game/topic. Claude writes the ideas | ~204 cold |
| `ideas_list / idea_save / idea_update` | Saved ideas (idea → planned → recorded) | 0 |
| `own_channel` | Your channel's subs, views, recent uploads, YPP progress; watch hours with Google connected | ~3 |
| `channel_analytics` | Your Studio numbers (Google connection): summary + 365-day watch hours, daily, per video, traffic sources, search terms, retention curve with rewatch spikes, countries, devices | 0 (Analytics API) |
| `own_channel_set` | Choose which channel is yours | ~1 |
| `steam_game` | One game: price, Mac build, demo, reviews, players now, owner estimate, news, Brimlo rule checks, stored YouTube coverage | 0 |
| `steam_discover` | New releases / demos / coming soon / popular new / top rated by niche tag; Mac and price filters | 0 |
| `steam_reviews` | Review sentiment: % positive, praise and complaint themes, quotes | 0 |
| `steam_playtest` | Playtests from the developer's own announcements (Steam hides the Request Access button when logged out): one game's state (live / ended / announced) and end date, or a scan of coming-soon niche games. Confirm on the store page | 0 |
| `itch_new` | Newest / top-rated itch.io games for a tag | 0 |
| `reddit_search` | Reddit posts and mood (official API, optional key) | 0 |
| `web_fetch` | Read one public page as clean text (obeys robots.txt) | 0 |
| `daily_update` | Run the daily update now (or `dry_run` to see the plan) | ~36 + 102 per due keyword |
| `watch_add` / `watch_remove` / `watch_list` | Watch a keyword (refreshed weekly) or a Steam game (daily) | 0 |
| `health_check` | Test every data source and page parser | ~1 |
| `backup_now` | Copy the database to `data/backups` (keeps 10) | 0 |

Examples:

```bash
pnpm research:cli keyword_research "incremental game" --limit 10
pnpm research:cli outliers "idle mining game" --days 30 --max_subs 20000
pnpm research:cli score_title "The mining incremental game where you dig until the numbers BREAK"
pnpm research:seed                       # track everyone in research/competitors.md (~11 units)
pnpm research:cli competitors_refresh    # weekly check (~33 units)
pnpm research:demo "idle mining game"    # full session through the MCP server
```

Tip: `pnpm` can break arguments that contain an apostrophe. For those, run `node_modules/.bin/tsx packages/cli/src/index.ts <command> ...` directly.

## Automation (daily update)

The **daily update** refreshes everything in one go. If "Update by itself" is on (Settings → Automation), it runs the first time you open the dashboard each day, after the hour you pick (default 9:00 AM). Or press **Update data** in the top bar whenever you start research:

1. Your channel (subs, views, uploads; watch hours if Google is connected) — 3 units
2. Competitors: new uploads and outliers — about 3 units per channel
3. Watched Steam games: players, reviews, price — free
4. Watched keywords, once a week each — about 102 units each
5. Source health check — free
6. Backup of the database (newest 10 kept in `data/backups`)

- **Budget:** never more than 300 units a day (change it in Settings → Automation). Steps that do not fit are skipped and the run is marked "partial".
- **Highlights** list only *new* things (a competitor outlier is shown the first day it appears, a game with +10% reviews, a keyword whose opportunity moved 10+ points).
- Turn it off in Settings → Automation. Run it now with the **Run now** button, `daily_update` in Claude, or the CLI.
- **Local use (no server, no cron needed):** press **Update data** in the top bar when you start research. It shows "Updated 2h ago" when today's data is fresh; a second click is needed before it spends units. Or run `pnpm research:update` in a terminal.
- **Runs by itself every day (28 Nov 2026):** the Claude scheduled task `radar-daily-update` runs `scripts/daily.sh` at 9:15 AM, with 9:15 PM as a backup (Claude app open; a missed run happens when the app opens). Log: `data/daily.log`. macOS blocks cron/launchd from the Documents folder, so a cron line does not work here.
- **Restore a backup:** stop the dashboard and Claude Code, then copy a file from `data/backups/` over `data/brimlo.sqlite`.

## Research outside YouTube

| Source | How | Rules we follow |
|---|---|---|
| Steam store + reviews | Store JSON and search pages, no key | Allowed by Steam's robots.txt. 1.2 s between requests, cached 6–12 h |
| Steam players + news | Official Steam Web API (documented, keyless) | Only these two methods |
| SteamSpy | Public API | Owner numbers are **rough ranges** |
| itch.io | RSS feeds | Allowed; itch's `/search` is disallowed, so we never use it |
| Reddit | **Official API only** (free app key, Settings → Reddit) | Reddit's robots.txt forbids scraping. Without a key the tool just says "not connected" |
| ProtonDB | **Not fetched**: link only | Its robots.txt blocks AI assistants, so we respect that |
| Any page | `web_fetch`: Readability text extraction | Obeys robots.txt on every redirect hop, blocks local/private addresses (also after redirects), 3 MB cap, rate-limited, cached 24 h |
| JavaScript pages | `playwright` MCP (in `.mcp.json`, Chrome headless, blocked from the local dashboard/API) | Use for pages `web_fetch` cannot read |

The dashboard **Games** page shows all of this: Discover (new demos/releases by tag, Mac and price filters, "no YouTube yet" badge) and Check a game (rule checks, review sentiment, Reddit, news, players trend).

The pause between requests to one site is shared by the dashboard and Claude (stored in the database), so using both at once does not double the rate.

Sentiment is a small game-review word list with negation plus theme keywords (grind, bugs, price, satisfying progression…). It is an estimate: read the quotes.

## How the scores work (all estimates)

The exact formula comes back with every score. Code: `packages/core/src/scoring/`.

- **Competition (0–100)**: how strong the ranking videos and channels are. Higher = harder. 40% share of channels with 100K+ subs, 30% median views, 30% median channel size.
- **Opportunity (0–100)**: 40% demand (median views per day), 40% small channels (<50K subs) whose video has 3× more views than they have subs, 20% fresh videos (<90 days).
- **Outlier ×** = views ÷ channel baseline. Baseline = median of the channel's last ~20 long-form uploads, or (rough fallback in niche search) total views ÷ video count. Videos under 3 days old are flagged `young`. Shorts are excluded by default.
- **Title score**: a checklist from `playbook/titles.md` (27 Nov 2026): pattern 20 (house "I [did the chore] 100% of [GIANT THING] With [tiny tool]" > P1–P7 > other "I…"), length 15 (30–55 chars, 5–9 words), banned 20 (game name, Demo, incremental, emoji, creator names, "part 1"), style 10 (Title Case, max 1 CAPS word), first person 10, hook 15 (true 1,000,000+ in digits / giant vs tiny / twist), clarity 10, autocomplete demand 5 (only with `keyword`), shape vs stored high-view titles 5. It is **not** a prediction of views; a bold joke title with a lower score is fine.

Search volume does not exist in the free YouTube API. These are proxies built from what ranks and how it performs.

## Website (dashboard)

```bash
pnpm radar               # API on :8787 + website on :5173 (same as pnpm research:dev)
pnpm research:build      # build the dashboard, then pnpm research:api serves everything on :8787
```

Pages: Overview (YPP progress, quota, subscriber trend, new outliers), **Pick a Game** (last `wave_scan` with GO / FOLLOW / LATE per game, the FOLLOW list from `follow_scan`, new Mana + itch.io games from the two Python watchers with a free "Check now", and a quick `youtube_search`; scans Claude runs show up here too, so nothing is spent twice), Games, Keywords, Outliers (sortable, save as idea), Competitors, Title Lab (score the A/B/C set; give the game name so it checks "no game name"), Video detail, Ideas (idea → planned → recorded), **All tools** (every tool in the registry with a form, its `brimlo_*` name and the CLI line — a new tool appears here by itself), Settings (status, CSV/JSON export). Anything that spends quota asks you to confirm first. The API only accepts requests from your own computer.

## Your channel and Google connection

**Pick your channel** (no Google login needed): Dashboard → **Settings → My channel** → paste `@handle` or the channel link → **Set as my channel** (~1 unit). Or ask Claude (`own_channel_set`), or run `pnpm research:cli own_channel_set @YourHandle`. Default: Brimlo (`@brimloidle`). `YOUTUBE_OWN_CHANNEL` in `.env` overrides the choice.

Without Google login you get subscribers, views and recent uploads. **Connecting Google adds watch hours (365 days) and per-video average view duration/percentage.**

**Connect Google (one time, all in the dashboard):** Settings → **Google connection** shows these 3 steps with direct links:

1. Enable **YouTube Analytics API** in the same Google Cloud project as your API key.
2. **Consent screen** (Google Auth Platform → Audience): add your Gmail as a **Test user**.
3. **Credentials → Create credentials → OAuth client ID → Desktop app**. Paste the Client ID and Client secret into the dashboard and press **Save client**.

Then press **Connect with Google**, pick **Brimlo** (not your personal channel), and allow. The tool asks Google which channel you picked and makes that your channel. You may see "Google hasn't verified this app": normal for your own app in testing. Click Continue.

- Terminal alternative: put `YOUTUBE_OAUTH_CLIENT_ID` / `YOUTUBE_OAUTH_CLIENT_SECRET` in `.env` and run `pnpm research:cli auth`.
- Secrets are saved only on this computer, with permission 600: `data/oauth-client.json` and `data/oauth.json` (ignored by git). The dashboard never shows them again.
- **Disconnect** deletes the tokens and revokes access at Google.
- Scopes are read-only. **Not tested against real Google yet** (tested with a mocked Google and in a browser up to the Google login page), so expect small fixes on the first real login.

**Not available anywhere:** impressions and click-through rate (CTR). The YouTube Analytics API does not offer them. Read them in YouTube Studio.

## How Claude should use this

- `brimlo_*` is the only research tool (vidIQ dropped 28 Nov 2026). Cross-check key decisions with a second Radar tool or the real YouTube search in Chrome.
- Start big jobs with `brimlo_quota_status`. Use the quota as needed (no need to ask, CLAUDE.md rule 2); say the cost in one line when a task spends more than ~300 units.
- Read `source`. `demo` means fake numbers: never use them for decisions.
- Say that scores are estimates.
- Lists are capped (top 20 by default). Use `limit` for more. Long texts (transcripts) come in parts.
- Never put other creators' names in titles, tags or descriptions.

## Code map

```
packages/core/src/
  tools.ts          the one tool list (CLI, MCP and API all read it)
  features/         one file per feature
  providers/        youtube-api.ts (real), demo.ts (fake), autocomplete.ts, oauth.ts
  quota/guard.ts    unit costs, 70% warn, 90% stop
  cache.ts          24h cache in SQLite
  scoring/          pure score functions (tested)
  dashboard.ts      read-only queries for the dashboard
  db/               schema.sql, client, repo
packages/cli/       terminal
packages/mcp/       MCP server (stdio) and the demo
packages/api/       local HTTP API (Fastify)
apps/dashboard/     React + Vite + Tailwind + Recharts + TanStack
```

To add a feature: write it in `features/`, add it to `tools.ts`. It appears in the CLI, MCP and API automatically.

## Known limits

- OAuth against real Google is untested (see above). YouTube Analytics access may need your OAuth app to be verified or in "testing" mode with you as a test user.
- Query-mode outliers use a rough baseline (channel average). Use `channels` mode or competitors for a median baseline.
- The first-week view count is not available; `views_per_day` is total views ÷ age (minimum 6 hours).
- `description_and_tags` can pick up sponsor or affiliate text and game names from other videos. The first description lines are only a draft.
- The API quota counter counts calls made through this tool only. Other uses of the same key are not counted.
