# New games scan

Finds every new incremental game of the last 24–48 hours for `/pick-game` (new rules, 31 Dec 2026).

`python3 -I tools/new-games/scan.py --hours 48 --top 70` (~1 minute, free, no YouTube quota; `--no-steam` for browser sites only)

| Output (`out/`, not in git) | What |
|---|---|
| `latest.md` | ALL games, 3 groups: browser → free/cheap download → Steam |
| `latest.json` | the same with all facts |
| `sheet-1.jpg` … | pictures of the top games: cover + 2 screenshots, 10 games a sheet |
| `seen.json` | when we first saw each game (needed for patch.gg, Mana, Top Incremental: they give no release date). Do not delete |

Steam is read at most every 3 hours (it blocks too many requests); the last Steam list is kept in `steam.json`.

Sources: itch.io RSS · mana.gs (through `mana-watch`) · patch.gg · galaxy.click · incrementaldb.com · topincrementalgames.com · Steam (through Brimlo Radar `steam_discover`). All allowed by their robots.txt (checked 31 Dec 2026). Not read: Reddit (not allowed), Discord.

The score only sorts the list. It is a guess from the page text; look at the pictures.
