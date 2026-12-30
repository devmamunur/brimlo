#!/usr/bin/env python3
"""New games scan (31 Dec 2026): every NEW incremental game of the last 24-48 h, for /pick-game "be first".

Order of sources (Mamunur): browser first, then other free games, then Steam.
  itch.io RSS (incremental, idle, clicker + chore tags) · mana.gs · patch.gg · galaxy.click ·
  incrementaldb.com · topincrementalgames.com · Steam (new releases + demos, through Brimlo Radar)
Nothing is hidden: ALL games go to out/latest.md. `score` only sorts the list (a guess from the page:
goal, chore, 3D, screenshots, engine). A person or Claude must look at the pictures (out/sheet-*.jpg) to rank.

Run:  python3 -I tools/new-games/scan.py [--hours 48] [--top 40] [--no-steam]
Free, no YouTube quota. Takes about 1 minute. State (first seen): out/seen.json
"""
import argparse, json, re, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from html import unescape
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
OUT = HERE / "out"
STATE = OUT / "seen.json"
UA = "Mozilla/5.0 (brimlo-new-games)"
CORE_TAGS = {"incremental": 3, "idle": 2, "clicker": 2}          # tag -> pages (36 games a page)
CHORE_TAGS = ["cleaning", "satisfying", "mining", "destruction", "digging", "job-simulator"]  # kept only if the text looks incremental
NOW = datetime.now(timezone.utc)
WARN = []
BASE = "2000-01-01T00:00:00+00:00"

INCR = re.compile(r"\b(incremental|idle|clicker|upgrade[sd]?|prestige|automat\w+|skill tree|number go up|numbers go up)\b", re.I)
GIANT = re.compile(r"\b\w*(thousand|million|billion|trillion|quadrillion|quintillion)\w*\b|\b\d{1,3}(?:[,. ]\d{3})+\b|\bevery (last|single)\b|\btoo many\b|\b(entire|whole) (planet|world|ocean|city|earth|house|mountain|island|sea|town|moon)\b|\b100\s?%", re.I)
CHORE = re.compile(r"\b(dig|digging|clean|cleaning|crush|peel|cut|cutting|slice|slicing|eat|drain|empty|shovel|sweep|vacuum|wash|scrub|burn|smash|break|mine|mining|collect|pop|squeeze|chop|shred|melt|scoop|sand|pile|mountain|destroy|dismantle|pluck|stomp|unravel|pull|harvest|mow|polish|carve)\w*\b", re.I)
MENU = re.compile(r"\b(rpg|deck ?build\w*|card game|visual novel|text[- ]based|cultivation|auto[- ]?battler|autobattler|tower defen[cs]e|management sim\w*|stock market|crypto)\b", re.I)
ADULT = re.compile(r"\b(nsfw|18\+|adult|hentai|erotic|lewd|porn\w*)\b", re.I)


def get(url, tries=2, binary=False, wait=1.5):
    # curl, because python.org Python on this Mac has no SSL certificates
    for i in range(tries):
        r = subprocess.run(["curl", "-sfL", "--max-time", "25", "-A", UA, url], capture_output=True)
        if r.returncode == 0:
            return r.stdout if binary else r.stdout.decode("utf-8", "replace")
        if i + 1 < tries: time.sleep(wait)
    WARN.append(f"could not read {url}")
    return None


def clean(html):
    return re.sub(r"\s+", " ", unescape(re.sub(r"<[^>]+>", " ", html or ""))).strip()


def game(name, url, source, **k):
    g = dict(name=name, url=url, source=source, price="Free", browser=False, published=None, about="", image=None, shots=[],
             tags=[], made=[], ratings=0, rating=None, extra="", platforms=[])
    g.update(k)
    return g


# ---------- sources ----------
def itch_feed(args):
    tag, page, core, kind = args
    xml = get(f"https://itch.io/games/{kind}/tag-{tag}.xml" + (f"?page={page}" if page > 1 else ""))
    out = []
    for rank, it in enumerate(re.findall(r"<item>(.*?)</item>", xml or "", re.S), 1):
        def f(n):
            m = re.search(rf"<{n}>(.*?)</{n}>", it, re.S)
            return unescape(re.sub(r"^<!\[CDATA\[|\]\]>$", "", m.group(1).strip())) if m else ""
        try:
            pub = parsedate_to_datetime(f("pubDate")).astimezone(timezone.utc)
        except (TypeError, ValueError):
            continue
        plat = re.findall(r"<(\w+)>yes</\1>", it)
        about = clean(f("description"))
        if not core and not INCR.search(f("title") + " " + about):
            continue
        p = re.search(r"[\d.]+", f("price") or "")
        p = float(p.group()) if p else 0.0
        out.append(game(f("plainTitle") or f("title"), f("link"), "itch.io", price="Free" if p == 0 else f"${p:.2f}", browser="html" in plat,
                        platforms=plat, published=pub.isoformat(), about=about[:300], image=f("imageurl") or None, tags=[tag],
                        extra=f"itch popular #{rank}" if kind == "new-and-popular" else ""))
    return out


def itch_page(g):
    """Rating, engine, tags, screenshots from the game page (allowed by robots.txt)."""
    h = get(g["url"], tries=2, wait=4)
    if not h:
        return
    m = re.search(r'ratingCount[^\d]{1,12}(\d+)', h); g["ratings"] = int(m.group(1)) if m else 0
    m = re.search(r'ratingValue[^\d]{1,12}([\d.]+)', h); g["rating"] = float(m.group(1)) if m else None
    i = h.find('class="game_info_panel_widget')
    info = re.sub(r"\s+", " ", unescape(re.sub(r"<[^>]+>", "|", h[i:i + 9000]))) if i > 0 else ""
    cells = [c.strip() for c in info.split("|") if c.strip() and c.strip() != ","]
    heads = {"Updated", "Published", "Status", "Platforms", "Rating", "Author", "Authors", "Genre", "Made with", "Tags", "Average session", "Languages", "Inputs", "AI Disclosure", "Download", "Multiplayer", "Release date", "Accessibility", "Links", "Content", "Leave a comment", "Log in with itch.io"}
    cur = None; d = {}
    for c in cells:
        if c in heads: cur = c; d.setdefault(c, [])
        elif cur: d[cur].append(c)
    g["made"] = d.get("Made with", [])[:4]; g["tags"] = sorted(set(g["tags"]) | set([t for t in d.get("Tags", [])[:14] if "%" not in t]))
    g["session"] = " ".join(d.get("Average session", [])[:1])
    j = h.find("formatted_description")
    t = clean(re.sub(r"^[^>]*>", "", h[j:j + 6000])) if j > 0 else ""
    g["long_about"] = t[:700]
    g["shots"] = [unescape(x) for x in re.findall(r'<img src="([^"]+)"[^>]*class="screenshot"', h)][:4]
    g["n_shots"] = h.count('class="screenshot"')
    g["trailer"] = "youtube.com/embed" in h or "video_embed" in h


def mana():
    r = subprocess.run([sys.executable, "-I", str(HERE.parent / "mana-watch/check.py"), "--json"], capture_output=True, text=True)
    try:
        j = json.loads(r.stdout)
    except ValueError:
        WARN.append("mana.gs not checked"); return []
    out = []
    for s, g in j["games"].items():
        if g["status"] != "playable": continue
        fs = datetime.strptime(g["first_seen"], "%Y-%m-%d %H:%M UTC").replace(tzinfo=timezone.utc)
        out.append(game(g["name"], g["url"], "Mana", browser=True, published=fs.isoformat(), extra="date = first seen by us"))
    return out


def patch(seen):
    xml = get("https://patch.gg/sitemap.xml")
    out = []
    first = not any(u.startswith("https://patch.gg/") for u in seen)
    for u, mod in re.findall(r"<loc>(https://patch\.gg/games/[^<]+)</loc>\s*<lastmod>([^<]+)</lastmod>", xml or ""):
        # the site gives no release date: new = we never saw it. First run: only games changed inside the window, marked.
        out.append(game(u.split("/")[-1].replace("-", " ").title(), u, "patch.gg", browser=True,
                        published=seen.get(u) or mod, extra="updated (release date unknown)" if first else "date = first seen by us", _first=first))
    return out


def patch_page(g):
    h = get(g["url"], tries=1)
    if not h: return
    m = re.search(r'"@type":"VideoGame","name":"([^"]+)".*?"description":"([^"]*)".*?"image":"([^"]+)"', h)
    if m: g["name"], g["about"], g["image"] = unescape(m.group(1)), m.group(2), m.group(3)
    m = re.search(r'"genre":\[([^\]]*)\]', h); g["tags"] = re.findall(r'"([^"]+)"', m.group(1)) if m else []
    m = re.search(r'tabular-nums">([\d.,KMB]+)</span><span>plays', h); g["plays"] = m.group(1) if m else "?"
    g["extra"] = f'{g["plays"]} plays · ' + g["extra"]


def galaxy():
    h = get("https://galaxy.click/explore/new")
    out = []
    for path, body in re.findall(r'<a href="(/play/\d+)"[^>]*>(.*?)</a>', h or "", re.S)[:20]:
        m = re.search(r"-(\d{13})\.webp", body); n = re.search(r"<h3[^>]*>(.*?)</h3>", body, re.S); s = re.search(r'screenreader">(.*?)</span>', body, re.S)
        if not (m and n): continue
        im = re.search(r'src="(/thumb/small[^"]+)"', body)
        out.append(game(clean(n.group(1)), "https://galaxy.click" + path, "galaxy.click", browser=True, published=datetime.fromtimestamp(int(m.group(1)) / 1000, timezone.utc).isoformat(),
                        extra=clean(s.group(1)).split(",", 1)[-1].strip() if s else "", image="https://galaxy.click" + im.group(1) if im else None))
    return out


def incdb():
    h = get("https://www.incrementaldb.com/")
    m = re.search(r'__NEXT_DATA__" type="application/json">(.*?)</script>', h or "", re.S)
    if not m: WARN.append("incrementaldb.com not checked"); return []
    out = []
    for g in json.loads(m.group(1))["props"]["pageProps"].get("newGames", []):
        plats = [str(x) for x in g.get("tags_platforms") or []]
        out.append(game(g["name"], "https://www.incrementaldb.com/game/" + g["urlid"], "IncrementalDB", price="?", browser=any("web" in p.lower() or "browser" in p.lower() for p in plats),
                        published=g["created_at"], about=(g.get("desc") or "")[:300], image=g.get("ss0_url") or g.get("logo_url"), platforms=plats,
                        shots=[x for x in (g.get("ss1_url"), g.get("ss2_url")) if x], extra=f'votes +{g.get("upvotes", 0)}/-{g.get("downvotes", 0)} · date = added to the site'))
    return out


def topinc(seen):
    x = get("https://www.topincrementalgames.com/games/feed.xml")
    first = not any("topincrementalgames.com" in u for u in seen)
    out = []
    for it in re.findall(r"<item>(.*?)</item>", x or "", re.S):
        t, l, d = (re.search(rf"<{n}>(.*?)</{n}>", it, re.S) for n in ("title", "link", "description"))
        if t and l:
            u = l.group(1)
            out.append(game(unescape(t.group(1)), u, "TopIncremental", price="?", about=clean(d.group(1)) if d else "", published=seen.get(u) or (None if first else NOW.isoformat()), extra="no date on the site"))
    return out


def steam(kind_tags):
    kind, tags = kind_tags
    cmd = ["pnpm", "-s", "research:cli", "steam_discover", "--kind", kind, "--limit", "60", "--json"] + (["--tags", json.dumps(tags)] if tags else [])
    r = subprocess.run(cmd, capture_output=True, text=True, cwd=ROOT / "tools/research")
    try:
        games = json.loads(r.stdout[r.stdout.index("{"):])["data"]["games"]
    except (ValueError, KeyError):
        WARN.append(f"Steam {kind} {tags or 'incremental+idler'} not checked"); return []
    out = []
    for g in games:
        try:
            d = datetime.strptime(g.get("released") or "", "%d %b, %Y").replace(tzinfo=timezone.utc)
        except ValueError:
            continue
        p = g.get("price_usd"); demo = g.get("is_demo") or kind == "demos"
        out.append(game(g["name"], g["url"], "Steam demo" if demo else "Steam", price="Free" if demo or not p else f"${p:.2f}", published=d.isoformat(), image=g.get("image"), appid=g["appid"],
                        day_only=True, core=not tags, extra=f'{g["review_pct"]}% of {g["review_count"]} reviews' if g.get("review_pct") else ""))
    return out


def steam_page(g):
    h = get(f"https://store.steampowered.com/api/appdetails?appids={g['appid']}&cc=us&l=english", tries=1)
    try:
        d = json.loads(h)[str(g["appid"])]["data"]
    except (TypeError, ValueError, KeyError):
        return
    g["about"] = clean(d.get("short_description"))[:300]
    g["shots"] = [s["path_thumbnail"] for s in d.get("screenshots", [])[:4]]; g["n_shots"] = len(d.get("screenshots", []))
    g["trailer"] = bool(d.get("movies")); g["tags"] = [x["description"] for x in d.get("genres", [])]
    g["long_about"] = clean(d.get("about_the_game"))[:700]


def steam_all(kinds):
    """Steam blocks us (403) for a while after many requests: read it at most every 3 h, and reuse the saved list."""
    f = OUT / "steam.json"
    old = json.loads(f.read_text()) if f.exists() else None
    age = (NOW - datetime.fromisoformat(old["checked"])).total_seconds() / 3600 if old else 999
    if not kinds: return []
    if age < 3: return old["games"]
    n = len(WARN); games = []
    for k in kinds:                              # one after another: same database
        games += steam(k)
        if len(WARN) > n: break
    if len(WARN) > n and old:
        WARN.append(f"Steam did not answer: using the saved Steam list from {age:.0f} h ago"); return old["games"]
    known = {g["url"]: g for g in (old or {"games": []})["games"] if g.get("details")}
    return [known.get(g["url"], g) for g in games]


# ---------- score = sort help only ----------
def score(g):
    t = " ".join([g["name"], g["about"], g.get("long_about", "")]); tags = " ".join(g["tags"]).lower(); s = 30; why = []
    def add(n, w):
        nonlocal s; s += n; why.append(f"{'+' if n > 0 else ''}{n} {w}")
    if GIANT.search(g["name"]): add(18, "giant goal in the name")
    elif GIANT.search(t): add(12, "giant goal")
    if CHORE.search(g["name"] + " " + g["about"]): add(12, "chore")
    if re.search(r"\b(3d|first[- ]person|fps|voxel|low[- ]poly)\b", tags + " " + t.lower()): add(12, "3D")
    if any(e in " ".join(g["made"]) for e in ("Unity", "Unreal", "Godot", "Blender", "Three")): add(5, "game engine")
    n = g.get("n_shots", len(g["shots"]))
    if n >= 4: add(7, f"{n} screenshots")
    elif g.get("details") and g["source"].startswith(("itch", "Steam")) and n == 0: add(-10, "no screenshots")
    if g.get("trailer"): add(6, "trailer")
    if g["ratings"] >= 3: add(min(12, 3 + g["ratings"]), f'{g["ratings"]} ratings')
    if "popular" in g["extra"]: add(10, g["extra"])
    if g["source"] in ("Mana", "patch.gg"): add(8, "site with past hits")
    if g["browser"]: add(8, "browser")
    if g["price"] == "Free": add(4, "free")
    if MENU.search(t + " " + tags): add(-14, "menus / RPG / cards")
    if re.search(r"\b(text based|pixel art)\b", tags): add(-4, "2D pixel / text")
    if re.search(r"multiplayer only|co-op only", t, re.I): add(-10, "co-op")
    g["score"], g["why"] = max(0, min(100, s)), why


def sheet(games, path, first):
    """Cover + first 2 screenshots per game, 2 games a row, numbered by position."""
    tmp = OUT / "img"; tmp.mkdir(exist_ok=True)
    for f in tmp.glob("*"): f.unlink()
    def one(a):
        i, k, u = a
        raw = tmp / f"r{i:02d}_{k}"; cell = tmp / f"c{i * 3 + k:03d}.png"
        b = get(u, tries=1, binary=True) if u else None
        vf = "scale=360:202:force_original_aspect_ratio=decrease,pad=360:202:(ow-iw)/2:(oh-ih)/2:color=0x202020,setsar=1,format=rgb24"
        ok = False
        if b:
            raw.write_bytes(b)
            ok = subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(raw), "-frames:v", "1", "-vf", vf, str(cell)], capture_output=True).returncode == 0
        if not ok:
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "color=0x202020:s=360x202", "-frames:v", "1", "-pix_fmt", "rgb24", str(cell)], capture_output=True)
    jobs = []
    for i, g in enumerate(games):
        pics = ([g["image"]] + g["shots"] + [None] * 3)[:3]
        jobs += [(i, k, u) for k, u in enumerate(pics)]
    with ThreadPoolExecutor(8) as ex: list(ex.map(one, jobs))
    rows = -(-len(games) // 2)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(tmp / "c%03d.png"), "-vf", f"tile=6x{rows}:padding=4:color=0x000000", "-frames:v", "1", "-q:v", "4", str(path)], capture_output=True)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--hours", type=float, default=48); ap.add_argument("--top", type=int, default=40); ap.add_argument("--no-steam", action="store_true")
    a = ap.parse_args(); OUT.mkdir(exist_ok=True)
    seen = json.loads(STATE.read_text()) if STATE.exists() else {}
    feeds = [(t, p, True, "newest") for t, n in CORE_TAGS.items() for p in range(1, n + 1)] + [(t, 1, False, "newest") for t in CHORE_TAGS] + [(t, 1, True, "new-and-popular") for t in CORE_TAGS]
    st = [] if a.no_steam else [("new", None), ("demos", None), ("new", ["simulation", "cleaning", "mining"]), ("demos", ["simulation", "cleaning", "mining"])]
    with ThreadPoolExecutor(6) as ex:
        fi = [ex.submit(itch_feed, f) for f in feeds]; fo = [ex.submit(f) for f in (mana, galaxy, incdb)] + [ex.submit(patch, seen), ex.submit(topinc, seen)]
        fs = ex.submit(steam_all, st)
        raw = [g for f in fi + fo for g in f.result()] + fs.result()
    games, by_name = {}, {}
    cut = NOW - timedelta(hours=a.hours)
    for g in raw:
        new_here = g["url"] not in seen
        # sites without release dates: everything seen on the very first run is "old" (baseline), only later arrivals are new
        seen.setdefault(g["url"], BASE if (g.get("_first") or (g["source"] == "TopIncremental" and not g["published"])) else NOW.isoformat())
        if g["source"] == "patch.gg" and not g.pop("_first", False) and new_here: g["published"] = NOW.isoformat()
        if not g["published"] or ADULT.search(g["name"] + " " + g["about"]): continue
        pub = datetime.fromisoformat(g["published"].replace("Z", "+00:00"))
        if pub.tzinfo is None: pub = pub.replace(tzinfo=timezone.utc)
        if pub + timedelta(hours=24 if g.get("day_only") else 0) < cut or pub > NOW + timedelta(hours=26): continue
        g["age_h"] = max(0, round((NOW - pub).total_seconds() / 3600))
        old = games.get(g["url"]) or games.get(by_name.get(re.sub(r"\W+|demo", "", g["name"].lower()), ""))
        if old:                                  # same game twice: keep the first, join the facts
            old["tags"] = sorted(set(old["tags"]) | set(g["tags"]))
            if g["extra"] and g["extra"] not in old["extra"]: old["extra"] = " · ".join(x for x in (old["extra"], g["extra"]) if x)
            if g["source"] != old["source"] and g["source"] not in old.get("also", []): old.setdefault("also", []).append(g["source"])
            continue
        games[g["url"]] = g; by_name[re.sub(r"\W+|demo", "", g["name"].lower())] = g["url"]
    L = list(games.values())
    # Details (ratings, engine, screenshots) only for the most promising ones per site: fast, and polite to the sites.
    for g in L: score(g)
    pre = lambda src, n: sorted((g for g in L if g["source"].startswith(src)), key=lambda g: -g["score"])[:n]
    jobs = [(itch_page, pre("itch.io", 180), 7), (patch_page, pre("patch.gg", 110), 8), (steam_page, [g for g in pre("Steam", 60) if not g.get("details")][:40], 2)]
    def run(j):
        with ThreadPoolExecutor(j[2]) as ex: list(ex.map(j[0], j[1]))
        for g in j[1]: g["details"] = True
    with ThreadPoolExecutor(3) as ex: list(ex.map(run, jobs))
    L = [g for g in L if not (g["source"].startswith("Steam") and not g.get("core") and not INCR.search(g["about"] + " " + g.get("long_about", "")))
         and not (g["source"] == "patch.gg" and not (INCR.search(g["about"]) or CHORE.search(g["name"] + " " + g["about"])))]
    log = (ROOT / "videos/log.md").read_text().lower()
    for g in L:
        score(g); n = re.sub(r"\s*\(?demo\)?$", "", g["name"].lower()).strip(); g["used"] = len(n) > 4 and f"[{n}" in log or f"| {n} (" in log
    group = lambda g: 0 if g["browser"] else 1 if g["price"] == "Free" and not g["source"].startswith("Steam") else 2
    L.sort(key=lambda g: -g["score"])
    SG = [g for g in L if g["source"].startswith("Steam")]
    if SG and not any("Steam did not answer" in w for w in WARN):
        f = OUT / "steam.json"; old = json.loads(f.read_text()) if f.exists() else {"checked": "2000-01-01T00:00:00+00:00"}
        fresh = (NOW - datetime.fromisoformat(old["checked"])).total_seconds() < 3 * 3600
        f.write_text(json.dumps({"checked": old["checked"] if fresh else NOW.isoformat(), "games": SG}))
    STATE.write_text(json.dumps(seen)); stamp = NOW.strftime("%Y-%m-%d %H:%M UTC")
    (OUT / "latest.json").write_text(json.dumps({"checked": stamp, "hours": a.hours, "warnings": WARN, "games": L}, indent=1, ensure_ascii=False))
    names = ["1. Browser (free, play now)", "2. Free or cheap download (itch.io and others)", "3. Steam (demos and new releases)"]
    md = [f"# New incremental games, last {a.hours:g} h", "", f"Checked {stamp}. {len(L)} games. Sorted by a page score (a guess, not a verdict). Not YouTube-checked.", ""]
    for k in range(3):
        G = [g for g in L if group(g) == k]; md += [f"## {names[k]} ({len(G)})", "", "| Score | Game | Where | Price | Age | What you do |", "|---|---|---|---|---|---|"]
        md += [f"| {g['score']} | [{g['name'].replace('|', '/')}]({g['url']}){' (already used)' if g['used'] else ''} | {g['source']} | {g['price']} | {g['age_h']} h | {(g['about'] or g.get('long_about', ''))[:140].replace('|', '/')} |" for g in G] + [""]
    (OUT / "latest.md").write_text("\n".join(md))
    top = L[:a.top]
    for f in OUT.glob("sheet-*.jpg"): f.unlink()
    for i in range(0, len(top), 10): sheet(top[i:i + 10], OUT / f"sheet-{i // 10 + 1}.jpg", i)
    print(f"Checked {stamp} · {len(L)} new games in {a.hours:g} h · by source: " + ", ".join(f"{s} {sum(g['source'] == s for g in L)}" for s in dict.fromkeys(g["source"] for g in L)))
    miss = [w for w in WARN if ".itch.io/" in w]
    if miss: print(f"NOTE: {len(miss)} itch pages did not answer (still in the list, without details)")
    for w in WARN:
        if w not in miss: print("WARNING:", w)
    for i, g in enumerate(top):
        print(f"\n#{i + 1} (sheet {i // 10 + 1}, cell {i % 10 + 1}) [{g['score']}] {g['name']}{' (USED)' if g['used'] else ''} · {g['source']}{' +' + ','.join(g['also']) if g.get('also') else ''} · {g['price']} · {'browser' if g['browser'] else 'download'} · {g['age_h']} h · {g['extra']}\n  {g['url']}\n  {(g['about'] or '')[:200]} // {g.get('long_about', '')[:260]}\n  made: {', '.join(g['made'])} · tags: {', '.join(g['tags'][:10])} · ratings {g['ratings']} · {' '.join(g['why'])}")


if __name__ == "__main__":
    main()
