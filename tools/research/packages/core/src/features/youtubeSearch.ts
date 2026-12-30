import { z } from "zod";
import { cached } from "../cache.ts";
import { upsertChannel, upsertVideo } from "../db/repo.ts";
import { getYouTube, type ChannelInfo, type VideoInfo } from "../providers/index.ts";
import { COSTS, quotaStatus, unitsCounter } from "../quota/guard.ts";
import type { Envelope } from "../result.ts";
import { channelAverage, isShort } from "../scoring/outlier.ts";
import { truncate } from "../scoring/text.ts";
import { bigGoalOf } from "../scoring/bigGoal.ts";
import { loadChannel, loadUploads, type Deps } from "./channels.ts";

/**
 * YouTube search with research numbers: last N hours, sort by views, long only, with
 * channel size, views per hour, outlier score, language and the GAME NAME
 * (read from links and the description, not only the title).
 * wave_scan runs several searches and groups the results by game.
 */

const SEARCH_TTL_SEC = 2 * 3600; // waves move fast: keep searches 2 hours only
const ONE_SEARCH_COST = COSTS.search + COSTS.videos + COSTS.channels; // ~102

// ---------- game name from a video (pure, tested) ----------

export interface GameGuess {
  name: string | null;
  /** Grouping key: steam:<appid>, itch:<dev>/<slug>, web:<host>/<slug> or name:<words> */
  key: string | null;
  link: string | null;
  source: "steam_link" | "itch_link" | "web_link" | "description" | "title" | "none";
}

const titleCase = (s: string) => s.replace(/\s+/g, " ").trim().replace(/\b([a-z])/g, (m) => m.toUpperCase());
const stripEdition = (n: string) => n.replace(/\s*[(\[]?\b(demo|playtest|prologue|full release|early access)\b[)\]]?\s*$/i, "").trim() || n;
const slugName = (slug: string) => {
  let raw = slug;
  try {
    raw = decodeURIComponent(slug);
  } catch {
    /* keep raw */
  }
  return stripEdition(titleCase(raw.replace(/[_+-]+/g, " ")));
};
export const nameKey = (n: string) =>
  "name:" +
  n
    .toLowerCase()
    .replace(/\b(demo|full game|full release|gameplay|playtest|early access|steam|game)\b/g, " ")
    .replace(/[^a-z0-9]+/g, " ")
    .trim();

/** Browser game sites: <url> → host + slug. Add more sites here. */
const WEB_GAME_SITES: RegExp[] = [
  /https?:\/\/(?:www\.)?(mana\.gs)\/([\w-]+)/i,
  /https?:\/\/(?:www\.)?(crazygames\.com)\/game\/([\w-]+)/i,
  /https?:\/\/(?:www\.)?(poki\.com)\/[a-z]{2}\/g\/([\w-]+)/i,
  /https?:\/\/(?:www\.)?(roblox\.com)\/games\/\d+\/([\w-]+)/i,
  /https?:\/\/(?:www\.)?(gamejolt\.com)\/games\/([\w-]+)/i,
  /https?:\/\/(?:www\.)?(armorgames\.com)\/(?:play\/\d+\/)?([\w-]+)/i,
  /https?:\/\/(?:www\.)?(kongregate\.com)\/(?:[a-z]{2}\/)?games\/[\w-]+\/([\w-]+)/i,
  /https?:\/\/(?:www\.)?(newgrounds\.com)\/portal\/view\/(\d+)/i,
];

const DESC_PHRASES =
  /(?:the game is called|this game is called|game is called|name of the game(?: is)?|game name|game title|game|juego|jogo|spiel)[ \t]*[:=\-–➞→➜►>]+[ \t]*["“']?([^\n"”'!?|(\[]{2,50})|(?:the game is called|this game is called|game is called|name of the game is)\s+["“']?([^\n"”'.!?|(\[]{2,50})/i;

const TITLE_NOISE = /\b(part|ep\.?|episode|day|#\d|full game|gameplay|walkthrough|let'?s play|no commentary|100%|ending|review|live|stream|test|reaction|tutorial|guide|shorts?)\b/i;

/** Self-promo links that are not the game. */
const NOT_A_GAME = /(twitch\.tv|tiktok\.com|twitter\.com|x\.com|instagram\.com|discord\.gg|discord\.com|patreon\.com|youtube\.com|youtu\.be|ko-fi\.com|amzn|amazon\.|streamlabs|throne\.com|merch)/i;

export function gameFromVideo(v: Pick<VideoInfo, "title" | "description">): GameGuess {
  const d = v.description ?? "";
  // 1. Steam store link (first one; usually the game)
  const st = /store\.steampowered\.com\/app\/(\d+)(?:\/([^/\s?#)]+))?/i.exec(d);
  if (st) return { name: st[2] ? slugName(st[2]) : `Steam app ${st[1]}`, key: `steam:${st[1]}`, link: `https://store.steampowered.com/app/${st[1]}`, source: "steam_link" };
  // 2. itch.io game page
  const it = /https?:\/\/([\w-]+)\.itch\.io\/([\w-]+)/i.exec(d);
  if (it) return { name: slugName(it[2]!), key: `itch:${it[1]!.toLowerCase()}/${it[2]!.toLowerCase()}`, link: it[0], source: "itch_link" };
  // 3. browser game sites
  for (const re of WEB_GAME_SITES) {
    const m = re.exec(d);
    if (m && !NOT_A_GAME.test(m[0])) return { name: /^\d+$/.test(m[2]!) ? null : slugName(m[2]!), key: `web:${m[1]!.toLowerCase()}/${m[2]!.toLowerCase()}`, link: m[0], source: "web_link" };
  }
  // 4. "The game is called X" / "Game: X" in the description
  const dp = DESC_PHRASES.exec(d);
  const fromDesc = (dp?.[1] ?? dp?.[2])?.replace(/\s+(on steam|by .*|here.*|link.*)$/i, "").replace(/[.,:;]+$/, "").trim();
  if (fromDesc && fromDesc.length >= 2 && /[a-z]{2}/i.test(fromDesc) && !NOT_A_GAME.test(fromDesc) && !/^https?:/i.test(fromDesc)) {
    const name = stripEdition(titleCase(fromDesc));
    return { name, key: nameKey(name), link: null, source: "description" };
  }
  // 5. "I played 100% of X, a cozy …" / "X gameplay" in the description start
  const pl = /\b(?:i )?played (?:100% of |all of |through |the full game of )?([A-Z][\w'’!&:. ]{2,40}?)(?=,| -| –|\.|\s+(?:a|an|the|and|which|until|from|to)\b)/.exec(d.slice(0, 300));
  if (pl && !/^(this|it|the game|a game|every|all)\b/i.test(pl[1]!)) {
    const name = stripEdition(pl[1]!.trim());
    return { name, key: nameKey(name), link: null, source: "description" };
  }
  // 6. Title start: "X Gameplay …" / "X Demo …"
  const ts = /^([A-Z][\w'’!&:. ]{2,40}?)\s+(?:gameplay|playthrough|first look|demo)\b/i.exec(v.title);
  if (ts && !TITLE_NOISE.test(ts[1]!) && !/^(i|my|this|new|the best|best)\b/i.test(ts[1]!)) {
    const name = stripEdition(ts[1]!.trim());
    return { name, key: nameKey(name), link: null, source: "title" };
  }
  // 7. Title end: "... | Game Name" or "... - Game Name"
  const parts = v.title.split(/\s+[|–—-]\s+|\s*\|\s*/).map((p) => p.trim()).filter(Boolean);
  if (parts.length > 1) {
    const last = parts[parts.length - 1]!.replace(/[#!?]+$/, "").replace(/\((?:demo|full game)\)/i, "").trim();
    if (last.length >= 3 && last.length <= 40 && /[a-z]{2}/i.test(last) && !TITLE_NOISE.test(last)) return { name: stripEdition(last), key: nameKey(last), link: null, source: "title" };
  }
  return { name: null, key: null, link: null, source: "none" };
}

// ---------- language (pure) ----------

const NON_LATIN = /[Ѐ-ӿ؀-ۿऀ-ॿঀ-৿฀-๿぀-ヿ一-鿿가-힯]/;
const OTHER_LANG_WORDS =
  /\b(jogo|juego|jugando|joguei|spiel|ich|und|das|der|mit|eine|el|los|las|una|con|pero|para|é|não|você|um|uma|mais|très|avec|une|je|oyun|oynadım|bir|ve|gra|grę|jest|nie)\b/i;

/** "en", another code, or "en?"/"other?" when guessed from the title. */
export function videoLanguage(v: Pick<VideoInfo, "title" | "language">): { lang: string; english: boolean; guessed: boolean } {
  if (v.language) {
    const lang = v.language.toLowerCase();
    return { lang, english: lang.startsWith("en"), guessed: false };
  }
  if (NON_LATIN.test(v.title) || OTHER_LANG_WORDS.test(v.title)) return { lang: "other?", english: false, guessed: true };
  return { lang: "en?", english: true, guessed: true };
}

// ---------- shared row builder ----------

export interface SearchRow {
  id: string;
  title: string;
  channel: string;
  channel_id: string;
  channel_subs: number;
  views: number;
  age_hours: number;
  views_per_hour: number;
  /** views ÷ channel average views per video. Estimate. */
  outlier_score: number;
  duration_min: number;
  language: string;
  english: boolean;
  game: string | null;
  game_key: string | null;
  game_link: string | null;
  game_source: GameGuess["source"];
  live: boolean;
  /** YouTube category id; "20" = Gaming. */
  category: string | null;
  published_at: string;
  url: string;
  description_start: string;
}

export function toRow(v: VideoInfo, ch: ChannelInfo | undefined, now = new Date()): SearchRow {
  const hours = Math.max(1, (now.getTime() - Date.parse(v.publishedAt)) / 3600000);
  const avg = ch ? channelAverage(ch.viewCount, ch.videoCount) : 0;
  const g = gameFromVideo(v);
  const l = videoLanguage(v);
  return {
    id: v.id,
    title: v.title,
    channel: ch?.title ?? v.channelId,
    channel_id: v.channelId,
    channel_subs: ch?.subscribers ?? 0,
    views: v.views,
    age_hours: Math.round(hours * 10) / 10,
    views_per_hour: Math.round(v.views / hours),
    outlier_score: avg > 0 ? Math.round((v.views / avg) * 10) / 10 : 0,
    duration_min: Math.round(v.durationSec / 6) / 10,
    language: l.lang,
    english: l.english,
    game: g.name,
    game_key: g.key,
    game_link: g.link,
    game_source: g.source,
    live: Boolean(v.live),
    category: v.categoryId ?? null,
    published_at: v.publishedAt,
    url: `https://www.youtube.com/watch?v=${v.id}`,
    description_start: truncate((v.description ?? "").replace(/\s+/g, " "), 160),
  };
}

/** Drop live streams (not comparable) and non-gaming videos without a game link. */
export function keepRow(r: SearchRow, o: { includeLive: boolean }): boolean {
  if (!o.includeLive && r.live) return false;
  if (r.category && r.category !== "20" && !r.game_link) return false;
  return true;
}

// ---------- fetch (cached search + videos + channels) ----------

interface SearchPool {
  videos: VideoInfo[];
  channels: ChannelInfo[];
}

export async function searchPool(query: string, o: { hours: number; order: "viewCount" | "date" | "relevance"; duration: "any" | "short" | "medium" | "long"; english: boolean; gaming: boolean }, deps: Deps, refresh: boolean) {
  const yt = deps.yt ?? getYouTube();
  const q = query.trim().toLowerCase();
  return cached<SearchPool>(
    `yts:v2:${yt.name}:${q}:${o.hours}:${o.order}:${o.duration}:${o.english ? "en" : "all"}:${o.gaming ? "g" : "any"}`,
    SEARCH_TTL_SEC,
    async () => {
      const publishedAfter = o.hours > 0 ? new Date(Date.now() - o.hours * 3600000).toISOString() : undefined;
      const ids = await yt.searchVideoIds(q, { maxResults: 50, publishedAfter, order: o.order, videoDuration: o.duration, relevanceLanguage: o.english ? "en" : "", videoCategoryId: o.gaming ? "20" : undefined });
      const videos = await yt.getVideos(ids);
      const channels = await yt.getChannels([...new Set(videos.map((v) => v.channelId))]);
      for (const c of channels) upsertChannel(c, yt.name);
      for (const v of videos) upsertVideo(v, yt.name);
      return { value: { videos, channels }, source: yt.name };
    },
    { refresh },
  );
}

function warningsFor(source: string): string[] {
  const w: string[] = [];
  const s = quotaStatus();
  if (s.level !== "ok") w.push(`Quota at ${s.percent}% (${s.used}/${s.limit}).`);
  if (source === "demo") w.push("DEMO DATA: fake numbers. Add YOUTUBE_API_KEY to tools/research/.env.");
  return w;
}

// ---------- youtube_search ----------

export const youtubeSearchInput = z.object({
  query: z.string().min(2).describe("Search words, e.g. 'incremental game'"),
  hours: z.number().int().min(0).max(24 * 365).default(48).describe("Only videos from the last N hours (48 = the launch/wave window). 0 = all time"),
  order: z.enum(["viewCount", "date", "relevance"]).default("viewCount"),
  duration: z.enum(["any", "short", "medium", "long"]).default("long").describe("YouTube filter: long > 20 min, medium 4–20 min, short < 4 min"),
  english_only: z.boolean().default(true).describe("Bias the search to English (relevanceLanguage=en) and drop videos that are clearly not English"),
  min_outlier: z.number().min(0).default(0).describe("Keep only videos with outlier_score ≥ N"),
  gaming_only: z.boolean().default(true).describe("Search only the YouTube Gaming category"),
  include_live: z.boolean().default(false).describe("Keep live streams (off: they are not comparable)"),
  limit: z.number().int().min(1).max(50).default(25),
  estimate_only: z.boolean().default(false),
  refresh: z.boolean().default(false),
});

export async function youtubeSearch(input: z.infer<typeof youtubeSearchInput>, deps: Deps = {}): Promise<Envelope> {
  const i = youtubeSearchInput.parse(input);
  const yt = deps.yt ?? getYouTube();
  if (i.estimate_only) {
    return { data: { estimated_units: ONE_SEARCH_COST, note: "0 if the same search ran in the last 2 hours (cache)." }, summary: `This search costs about ${ONE_SEARCH_COST} units (0 if cached).`, source: yt.name, fetched_at: new Date().toISOString(), cached: false, quota_used: 0, warnings: [] };
  }
  const before = unitsCounter();
  const res = await searchPool(i.query, { hours: i.hours, order: i.order, duration: i.duration, english: i.english_only, gaming: i.gaming_only }, deps, i.refresh);
  const ch = new Map(res.value.channels.map((c) => [c.id, c]));
  const now = new Date();
  let rows = res.value.videos
    .filter((v) => i.duration === "short" || !isShort(v.durationSec))
    .map((v) => toRow(v, ch.get(v.channelId), now))
    .filter((r) => keepRow(r, { includeLive: i.include_live }));
  if (i.english_only) rows = rows.filter((r) => r.english);
  rows = rows.filter((r) => r.outlier_score >= i.min_outlier);
  if (i.order === "viewCount") rows.sort((a, b) => b.views - a.views);
  rows = rows.slice(0, i.limit);
  const top = rows[0];
  return {
    data: {
      query: i.query,
      window_hours: i.hours,
      note: "outlier_score = views ÷ the channel's average views per video (rough estimate). views_per_hour = views ÷ age. game = read from Steam/itch/browser-game links, then the description ('The game is called …'), then the title end. Check games marked source 'title' or null by opening the video.",
      videos: rows,
    },
    summary: `${rows.length} videos for "${i.query}" ${i.hours ? `in the last ${i.hours} h` : "(all time)"} (${i.order}, ${i.duration}).${top ? ` Top: "${truncate(top.title, 60)}" ${top.views.toLocaleString("en-US")} views, ${top.outlier_score}x, game: ${top.game ?? "?"}.` : ""}`,
    source: res.source,
    fetched_at: res.fetchedAt,
    cached: res.cached,
    quota_used: unitsCounter() - before,
    warnings: warningsFor(res.source),
  };
}

// ---------- wave_scan ----------

export const DEFAULT_WAVE_QUERIES = [
  "incremental game",
  "idle game",
  "satisfying game upgrades",
  "zombie incremental",
  "survivor incremental",
  "browser game",
  "free game",
];

/** Channel watch: niche channels whose new uploads show which games are waving, whatever the title says.
 * Set by Mamunur on Mon 14 Dec 2026: the 4 growing small channels, 9 big incremental channels, and 2 small channels with big hits
 * (VitaminGames: Every Last Grain 100% 326K; 미니즈TV (Korean): Every Last Grain 23K). ~2 units each per scan (2-h cache). */
export const WATCH_CHANNELS: Record<string, string> = {
  // the 4 growing small channels (role models)
  LuckyLemon: "UCFiYAfmsb0rDd-K9zmepKJg",
  IdleAlex: "UCzGxm5yyLLed_4vgbHUzoNA",
  "Ridiculously Random": "UCDKejJPw0vqH7dmsMNnWe6Q",
  KitGain: "UCnsLYk1uwjsmgP-7j3YlDtw",
  // big incremental channels
  Azrilich: "UC-6l1LiHsSI67Q9xEXxjghg",
  ImCade: "UCo8F0MWDvuVK21VMC2PHcZQ",
  DangerouslyFunny: "UCudlnfkmb1LgK4tSgctPNOQ",
  "Idle cub": "UCDD9T_c6VD6g1yRXPXW5stw",
  mcveety: "UC2AZdI8C4RNBlE6vsG2_-fQ",
  GrayStillPlays: "UCzEy7pi3B7TIS9cn_sdKK9A",
  Skoottie: "UCI_NMOUQwdBGLw-PlcdcWsw",
  "Sonoket Gaming": "UCtnriB4rkC67ZFzOEBd96-g",
  Yusterday: "UCT7FUINjh296Tcz0SzUPFUg",
  // added 14 Dec 2026
  VitaminGames: "UCyfAVY3G6ppVX_VKs330wZA",
  "미니즈TV": "UCtKUEfrCSnQAC9be3iNLeWA",
  // added 21 Dec 2026 (Mamunur): new small channels that grew fast by playing new Steam chore games ~1 day after launch.
  // /pick-game checks their newest uploads FIRST.
  GamesAboutNothing: "UCSKJww_2LDQFsaxNxvxLNVg",
  "vilton (VLTPlays)": "UCD9FZnG_cHAAPKauRR5d1Bg",
};

/** New small channels /pick-game reads first (Mamunur, 21 Dec 2026). */
export const NEW_SMALL_CHANNELS = ["GamesAboutNothing", "vilton (VLTPlays)"];

export const waveScanInput = z.object({
  queries: z.array(z.string().min(2)).min(1).max(12).default(DEFAULT_WAVE_QUERIES).describe("Searches to run. Each costs ~102 units (0 if run in the last 2 hours)"),
  hours: z.number().int().min(6).max(24 * 14).default(48).describe("Window. 48 = the Brimlo launch/wave window"),
  duration: z.enum(["any", "medium", "long"]).default("long"),
  min_outlier: z.number().min(0).default(2).describe("A video counts as a wave signal at outlier_score ≥ N (or very high views per hour on a small channel)"),
  gaming_only: z.boolean().default(true).describe("Search only the YouTube Gaming category"),
  include_live: z.boolean().default(false),
  watch_channels: z.array(z.string().min(2)).max(60).default(Object.values(WATCH_CHANNELS)).describe("Channel watch: channel ids (UC…) or @handles whose newest uploads join the scan, so a game is found even when no search query matches its title. ~2 units each (2-h cache). [] = off"),
  channel_uploads: z.number().int().min(1).max(50).default(8).describe("Newest uploads read per watched channel"),
  history_check: z.number().int().min(0).max(15).default(5).describe("For the top N candidates with a live English wave (the shortlist size by default), search the game name with NO time limit (~102 units each) to find when the English wave really started and how many English videos exist in total. A 48-h search alone cannot see older videos"),
  foreign_check: z.number().int().min(0).max(10).default(5).describe("Also history-check up to N games seen only in non-English videos with strong views (≥ 5,000 or outlier ≥ min_outlier): their English wave may be older than the window (Ball Picker, 28 Nov 2026: one German video in 48 h, but Dead Squirrel 59K + 8 more English videos 2–9 days old). ~102 units each"),
  limit: z.number().int().min(1).max(40).default(15),
  estimate_only: z.boolean().default(false),
  refresh: z.boolean().default(false),
});

export interface WaveGame {
  game: string;
  key: string;
  link: string | null;
  name_source: GameGuess["source"];
  videos: number;
  english_long_videos: number;
  other_language_videos: number;
  total_views: number;
  best_outlier: number;
  best_views_per_hour: number;
  /** Sum of views per hour of the English videos: how hot the English wave is right now. */
  english_views_per_hour: number;
  biggest_channel_subs: number;
  /** Hours since the first English signal video (outlier or fast) — the Brimlo clock. null = no English signal. */
  english_wave_age_hours: number | null;
  inside_48h: boolean;
  crowded: boolean;
  status: "OPEN" | "CROWDED" | "OLD" | "NO_ENGLISH_SIGNAL";
  /** OLD by history, but English signal videos in the window: a second wave (e.g. Diversion, 14 Nov 2026). A label, not a drop. */
  re_wave: boolean;
  /** Where the wave is for a small channel (wave-timing study 27 Nov 2026): EARLY = no big English video yet; BIG_JUST_POSTED = exactly 1 big video, ≤ 24 h old (its viewers now search the game: still GO); LATE = 2+ big videos or the first big one > 24 h old. */
  stage: Stage;
  /** Big = English long video (≥ 10 min) with ≥ 30K views. */
  big_videos: number;
  first_big_video_hours_ago: number | null;
  /** Small English channels (< 10K subs) that posted 24–96 h ago all got < 500 views → the wave is cooling. */
  cooling: boolean;
  /** English long videos ≥ 50K in the last 21 days (FOLLOW needs ≥ 1). */
  proven_videos_21d: number;
  /** GO = record now (EARLY / BIG_JUST_POSTED, wave ≤ window, not cooling). LATE = only with a "more than them" plan (100% / full ending), expect ~400 views. NO = old or cooling. */
  verdict: Verdict;
  verdict_reason: string;
  /** Filled by the history check (all time, not only the window). */
  history?: { checked: boolean; english_long_videos_all_time: number; first_english_signal_days_ago: number | null; oldest_english_video_days_ago: number | null; biggest_english_channel_subs: number; note: string; possible_name_clash: { title: string; channel: string; channel_subs: number; views: number; days_ago: number | null; url: string }[] };
  top: Pick<SearchRow, "title" | "channel" | "channel_subs" | "views" | "age_hours" | "outlier_score" | "views_per_hour" | "language" | "url">[];
  found_by: string[];
  /** Giant number / "every last" / "too many" in the game name (Mamunur, 15 Dec 2026): sorted first inside its verdict, a tie-breaker, never a GO by itself. */
  big_goal: boolean;
  big_goal_reason: string | null;
}

/** A giant-goal game seen in the window with English videos but no wave signal yet: re-check it every ~6 h. */
export interface BigGoalWatch {
  game: string;
  key: string;
  link: string | null;
  big_goal_reason: string | null;
  english_videos: number;
  best_views: number;
  best_views_per_hour: number;
  newest_hours_ago: number;
  top: Pick<SearchRow, "title" | "channel" | "channel_subs" | "views" | "age_hours" | "url">[];
}

export type Stage = "EARLY" | "BIG_JUST_POSTED" | "LATE";
export type Verdict = "GO" | "FOLLOW" | "LATE" | "NO";
export const PROVEN_VIDEO_VIEWS = 50_000;
export const BIG_VIDEO_VIEWS = 30_000;
const BIG_JUST_POSTED_HOURS = 24;

/** Pure: wave stage of one game from its English long videos (wave-timing study, research/reports/2026-11-27-wave-timing-study.md).
 * Brimlo before the big channels: avg ~1,800 views; after 2+ big videos: avg ~400; no wave: ~110. */
export function stageOf(list: SearchRow[]): { stage: Stage; big_videos: number; first_big_video_hours_ago: number | null; cooling: boolean; proven_videos_21d: number } {
  const en = list.filter((r) => r.english && r.duration_min >= 10 && !r.live);
  const big = en.filter((r) => r.views >= BIG_VIDEO_VIEWS);
  const firstBig = big.length ? Math.max(...big.map((r) => r.age_hours)) : null;
  const stage: Stage = big.length === 0 ? "EARLY" : big.length === 1 && firstBig! <= BIG_JUST_POSTED_HOURS ? "BIG_JUST_POSTED" : "LATE";
  // cooling: 3+ small English channels (500–50K subs; tinier channels get few views even in a hot wave) posted 1–4 days ago and all got < 500 views
  const recentSmall = en.filter((r) => r.channel_subs >= 500 && r.channel_subs < 50_000 && r.age_hours >= 24 && r.age_hours <= 96);
  const cooling = recentSmall.length >= 3 && recentSmall.every((r) => r.views < 500);
  // proven live wave: English long videos ≥ 50K posted in the last 21 days. Tested on the four channels' follower hits
  // (Punch The Walls 353K, Quadrillion Carrots 152K, AMMO DUMP 93K, Cozy Banker 66K, Shred 65K all had 0–1 videos ≥ 100K before them).
  const proven = en.filter((r) => r.views >= PROVEN_VIDEO_VIEWS && r.age_hours <= 21 * 24).length;
  return { stage, big_videos: big.length, first_big_video_hours_ago: firstBig === null ? null : Math.round(firstBig), cooling, proven_videos_21d: proven };
}

/** Pure: the GO / LATE / NO verdict for a game. */
export function verdictOf(g: Pick<WaveGame, "status" | "re_wave" | "stage" | "cooling" | "english_wave_age_hours" | "big_videos" | "first_big_video_hours_ago"> & Partial<Pick<WaveGame, "proven_videos_21d">>, windowHours = 48): { verdict: Verdict; verdict_reason: string } {
  const age = g.english_wave_age_hours;
  // FOLLOW first: a proven live wave counts even when its first signal is older than the window
  if (g.stage === "LATE" && !g.cooling && (g.proven_videos_21d ?? 0) >= 1)
    return { verdict: "FOLLOW", verdict_reason: `Proven live wave (${g.proven_videos_21d} English video(s) ≥ 50K in 21 days), not cooling: follow it with a new angle (100% / ending). Only for simple one-goal games (fit gate). Brimlo now ~300–900; channels with niche authority get 10K–350K.` };
  if (g.status === "NO_ENGLISH_SIGNAL")
    return g.big_videos > 0
      ? { verdict: "LATE", verdict_reason: `Big English channels posted it (${g.big_videos} video(s) ≥ 30K, normal views for them, first ${g.first_big_video_hours_ago} h ago) but no small-channel outliers: we would come after them.` }
      : { verdict: "NO", verdict_reason: "No English wave." };
  if (g.status === "OLD" && !g.re_wave) return { verdict: "NO", verdict_reason: `English wave started ${age !== null ? Math.round(age / 24) + " days" : "long"} ago.` };
  if (g.cooling) return { verdict: "NO", verdict_reason: "Wave is cooling: small English channels from the last 1–4 days got under 500 views." };
  if (g.stage === "LATE") return { verdict: "LATE", verdict_reason: `${g.big_videos} big English video(s) (≥ 30K), the first ${g.first_big_video_hours_ago} h ago: we would come after the big channels (Brimlo avg ~400). Only with a 'more than them' plan (100% / full ending).` };
  if (age !== null && age > windowHours) return { verdict: "LATE", verdict_reason: `Re-wave, but the first English signal is ${Math.round(age)} h old.` };
  return {
    verdict: "GO",
    verdict_reason: g.stage === "BIG_JUST_POSTED" ? `One big video ${g.first_big_video_hours_ago} h ago: its viewers are searching the game now. Record now.` : `No big English video yet; wave ${age ?? "?"} h old. Before the big channels (Brimlo avg ~1,800).`,
  };
}

/** A wave signal needs real views (≥ 1,000) AND a high outlier score or fast growth on a small channel. */
const isSignal = (r: SearchRow, minOutlier: number) => r.views >= 1_000 && (r.outlier_score >= minOutlier || (r.channel_subs < 50_000 && r.views_per_hour >= 300));
/** A big video (≥ 20,000 views) from a watched niche channel is a signal even below the channel's normal views (azrilich "the trees bullied me…" 50K in 27 h at 0.6× his median, no game name in title or description — missed on 14 Dec 2026). */
export const BIG_WATCHED_VIEWS = 20_000;
const isBigWatched = (r: SearchRow & { query?: string }) => r.views >= BIG_WATCHED_VIEWS && (r.query ?? "").includes("channel:");

/** Pure: group search rows by game and judge each wave. */
export function groupWaves(rows: (SearchRow & { query: string })[], minOutlier: number, windowHours = 48): { games: WaveGame[]; unknown: SearchRow[]; big_goal_watch: BigGoalWatch[] } {
  const groups = new Map<string, (SearchRow & { query: string })[]>();
  const unknown: SearchRow[] = [];
  const seen = new Set<string>();
  // merge the queries of the same video first, so a watched-channel video also found by a search keeps its "channel:" mark
  const queriesById = new Map<string, Set<string>>();
  for (const r of rows) for (const q of r.query.split(",")) (queriesById.get(r.id) ?? queriesById.set(r.id, new Set()).get(r.id)!).add(q);
  rows = rows.map((r) => ({ ...r, query: [...queriesById.get(r.id)!].join(",") }));
  for (const r of rows) {
    if (seen.has(r.id)) {
      // same video found by another query: remember the query
      for (const list of groups.values()) list.filter((x) => x.id === r.id).forEach((x) => (x.query = [...new Set(`${x.query},${r.query}`.split(","))].join(",")));
      continue;
    }
    seen.add(r.id);
    if (!r.game_key) {
      // no game name: list it when it is a signal, or a big video (≥ 20K) from a watched niche channel — the game name may be only in a comment
      if (isSignal(r, minOutlier) || isBigWatched(r)) unknown.push(r);
      continue;
    }
    const list = groups.get(r.game_key) ?? [];
    list.push(r);
    groups.set(r.game_key, list);
  }
  // merge groups that are the same game: name key + link key, or a Steam demo app + the main app
  const byName = new Map<string, string>();
  for (const k of [...groups.keys()].sort((a, b) => Number(a.startsWith("name:")) - Number(b.startsWith("name:")))) {
    const list = groups.get(k)!;
    const nk = nameKey(list.find((r) => r.game)?.game ?? "");
    if (nk === "name:") continue;
    const target = byName.get(nk);
    if (target && target !== k) {
      groups.get(target)!.push(...list);
      groups.delete(k);
    } else byName.set(nk, k);
  }
  const games: WaveGame[] = [];
  const bigGoalWatch: BigGoalWatch[] = [];
  for (const [key, list] of groups) {
    const signals = list.filter((r) => isSignal(r, minOutlier) || isBigWatched(r));
    if (!signals.length) {
      // a giant-goal game with English videos but no signal yet: keep it on a watch list (catch it early)
      const name = list.find((r) => r.game_link)?.game ?? list[0]!.game ?? key;
      const bg = bigGoalOf(name);
      const en = list.filter((r) => r.english && r.age_hours <= windowHours);
      if (bg.big_goal && en.length)
        bigGoalWatch.push({
          game: name,
          key,
          link: list.find((r) => r.game_link)?.game_link ?? null,
          big_goal_reason: bg.big_goal_reason,
          english_videos: en.length,
          best_views: Math.max(...en.map((r) => r.views)),
          best_views_per_hour: Math.max(...en.map((r) => r.views_per_hour)),
          newest_hours_ago: Math.min(...en.map((r) => r.age_hours)),
          top: [...en].sort((a, b) => b.views - a.views).slice(0, 3).map((r) => ({ title: r.title, channel: r.channel, channel_subs: r.channel_subs, views: r.views, age_hours: r.age_hours, url: r.url })),
        });
      continue;
    }
    const english = list.filter((r) => r.english);
    const englishSignals = signals.filter((r) => r.english);
    const firstEnglish = englishSignals.length ? Math.max(...englishSignals.map((r) => r.age_hours)) : null;
    const englishLong = english.filter((r) => r.duration_min >= 10).length;
    const biggest = Math.max(...list.map((r) => r.channel_subs));
    const crowded = englishLong > 5 || english.some((r) => r.channel_subs > 100_000 && r.duration_min >= 10);
    const inside = firstEnglish !== null && firstEnglish <= windowHours;
    const linked = list.find((r) => r.game_link);
    games.push({
      game: (linked ?? list[0]!).game ?? key,
      key,
      link: linked?.game_link ?? null,
      name_source: (linked ?? list[0]!).game_source,
      videos: list.length,
      english_long_videos: englishLong,
      other_language_videos: list.length - english.length,
      total_views: list.reduce((s, r) => s + r.views, 0),
      best_outlier: Math.max(...list.map((r) => r.outlier_score)),
      best_views_per_hour: Math.max(...list.map((r) => r.views_per_hour)),
      english_views_per_hour: english.reduce((s, r) => s + r.views_per_hour, 0),
      biggest_channel_subs: biggest,
      english_wave_age_hours: firstEnglish,
      inside_48h: inside,
      crowded,
      re_wave: false,
      status: firstEnglish === null ? "NO_ENGLISH_SIGNAL" : !inside ? "OLD" : crowded ? "CROWDED" : "OPEN",
      ...stageOf(list),
      verdict: "NO",
      verdict_reason: "",
      top: [...list]
        .sort((a, b) => b.views - a.views)
        .slice(0, 4)
        .map((r) => ({ title: r.title, channel: r.channel, channel_subs: r.channel_subs, views: r.views, age_hours: r.age_hours, outlier_score: r.outlier_score, views_per_hour: r.views_per_hour, language: r.language, url: r.url })),
      found_by: [...new Set(list.flatMap((r) => r.query.split(",")))],
      ...bigGoalOf((linked ?? list[0]!).game ?? key),
    });
  }
  for (const g of games) Object.assign(g, verdictOf(g, windowHours));
  const rank = { OPEN: 0, CROWDED: 1, NO_ENGLISH_SIGNAL: 2, OLD: 3 } as const;
  games.sort((a, b) => rank[a.status] - rank[b.status] || Number(b.big_goal) - Number(a.big_goal) || b.english_views_per_hour - a.english_views_per_hour || b.best_outlier - a.best_outlier);
  // big watched-channel videos first (a 50K niche video at 0.6× must not fall out of the top 10), then by outlier score
  unknown.sort((a, b) => Number(isBigWatched(b)) - Number(isBigWatched(a)) || (isBigWatched(a) ? b.views - a.views : b.outlier_score - a.outlier_score));
  bigGoalWatch.sort((a, b) => b.best_views_per_hour - a.best_views_per_hour);
  return { games, unknown, big_goal_watch: bigGoalWatch };
}

/** Pure: judge a game's all-time English history from a no-time-limit search of its name.
 * Strong match = same link key, or the same game name read from the video's link/description/title. Only strong matches can make a game OLD.
 * Videos that only contain the words (no game name read) are "possible name clash" (shown, not counted). Roblox/Minecraft/Fortnite are skipped. */
export function judgeHistory(g: WaveGame, rows: SearchRow[], minOutlier: number, windowHours: number): WaveGame {
  const nk = nameKey(g.game);
  const words = g.game.toLowerCase().replace(/[^a-z0-9 ]+/g, " ").replace(/\s+/g, " ").trim();
  const text = (r: SearchRow) => (r.title + " " + r.description_start).toLowerCase().replace(/[^a-z0-9 ]+/g, " ").replace(/\s+/g, " ");
  const strong: SearchRow[] = [];
  const weak: SearchRow[] = [];
  for (const r of rows) {
    if (r.game_key === g.key) {
      strong.push(r);
      continue;
    }
    // a different game that shares the name (Roblox / Minecraft maps, other platforms)
    if (/roblox|minecraft|fortnite/i.test(r.title + " " + r.description_start + " " + (r.game_link ?? ""))) continue;
    // the game name read from the video (link, description, title) is the same → same game (e.g. Steam demo + main app)
    if (r.game && (nameKey(r.game) === nk || (nk.length >= 9 && nameKey(r.game).startsWith(nk + " ")))) strong.push(r);
    // the words only appear in the title/description → maybe the same game, maybe a name clash
    else if (words.length >= 4 && text(r).includes(words)) weak.push(r);
  }
  const enOf = (list: SearchRow[]) => list.filter((r) => r.english && r.duration_min >= 10);
  // a "maybe" video from the same weeks as the sure ones is the same game (Dead Squirrel's Ball Picker video had no Steam link,
  // 28 Nov 2026); name clashes are usually much older (real gold paydirt, other games from years ago)
  const sureOldestH = enOf(strong).length ? Math.max(...enOf(strong).map((r) => r.age_hours)) : null;
  if (sureOldestH !== null) {
    for (let k = weak.length - 1; k >= 0; k--) if (weak[k]!.age_hours <= sureOldestH + 7 * 24) strong.push(...weak.splice(k, 1));
  }
  const en = enOf(strong);
  const enWeak = enOf(weak);
  const sig = (list: SearchRow[]) => list.filter((r) => isSignal(r, minOutlier) || r.views >= 5_000);
  const firstSignalH = sig(en).length ? Math.max(...sig(en).map((r) => r.age_hours)) : null;
  const oldestH = en.length ? Math.max(...en.map((r) => r.age_hours)) : null;
  const biggest = en.length ? Math.max(...en.map((r) => r.channel_subs)) : 0;
  const days = (h: number | null) => (h === null ? null : Math.round((h / 24) * 10) / 10);
  const olderWeak = sig(enWeak).filter((r) => r.age_hours > windowHours).sort((a, b) => b.views - a.views);
  const history = {
    checked: true,
    english_long_videos_all_time: en.length,
    first_english_signal_days_ago: days(firstSignalH),
    oldest_english_video_days_ago: days(oldestH),
    biggest_english_channel_subs: biggest,
    note: "",
    possible_name_clash: olderWeak.slice(0, 3).map((r) => ({ title: r.title, channel: r.channel, channel_subs: r.channel_subs, views: r.views, days_ago: days(r.age_hours), url: r.url })),
  };
  let status = g.status;
  if (firstSignalH !== null && firstSignalH > windowHours) {
    status = "OLD";
    history.note = `English wave started ~${days(firstSignalH)} days ago (older videos of the same game found). Not a fresh wave — only a re-wave.`;
  } else if (en.length > 5 || biggest > 100_000) {
    status = status === "OLD" ? "OLD" : "CROWDED";
    history.note = `${en.length} English long videos in total, biggest channel ${biggest.toLocaleString("en-US")} subs.`;
  } else {
    if (status === "NO_ENGLISH_SIGNAL" && firstSignalH !== null) status = "OPEN";
    history.note = `Fresh: ${en.length} English long videos of this game in total, first signal ${days(firstSignalH) ?? "-"} days ago.`;
  }
  if (olderWeak.length) history.note += ` ${olderWeak.length} older video(s) share the name but may be a different game (name clash) — check in Chrome.`;
  const firstH = Math.max(firstSignalH ?? 0, g.english_wave_age_hours ?? 0);
  const reWave = status === "OLD" && g.inside_48h;
  if (reWave) history.note += " But English signal videos are in the window now: a re-wave (label, not a drop).";
  const st = stageOf(strong);
  const out = { ...g, status, re_wave: reWave, english_wave_age_hours: firstH || g.english_wave_age_hours, inside_48h: status !== "OLD" && g.inside_48h, crowded: status === "CROWDED", history, ...st };
  return { ...out, ...verdictOf(out, windowHours) };
}

/** A game with English signal videos in the scan window right now (OPEN, CROWDED or a re-wave). Status is a label, not a drop. */
const isLive = (g: WaveGame) => g.status === "OPEN" || g.status === "CROWDED" || g.re_wave;

export async function waveScan(input: z.infer<typeof waveScanInput>, deps: Deps = {}): Promise<Envelope> {
  const i = waveScanInput.parse(input);
  const yt = deps.yt ?? getYouTube();
  const queries = [...new Set(i.queries.map((q) => q.trim().toLowerCase()))];
  if (i.estimate_only) {
    const units = (queries.length + i.history_check + i.foreign_check) * ONE_SEARCH_COST + i.watch_channels.length * 2;
    return { data: { queries, estimated_units: units, note: "Searches run in the last 2 hours cost 0 (cache)." }, summary: `Wave scan: ${queries.length} searches ≈ ${units} units (less if cached).`, source: yt.name, fetched_at: new Date().toISOString(), cached: false, quota_used: 0, warnings: [] };
  }
  const before = unitsCounter();
  const now = new Date();
  const rows: (SearchRow & { query: string })[] = [];
  let allCached = true;
  let source: string = yt.name;
  const failed: string[] = [];
  for (const q of queries) {
    try {
      const res = await searchPool(q, { hours: i.hours, order: "viewCount", duration: i.duration, english: false, gaming: i.gaming_only }, deps, i.refresh);
      allCached &&= res.cached;
      source = res.source;
      const ch = new Map(res.value.channels.map((c) => [c.id, c]));
      for (const v of res.value.videos) {
        if (isShort(v.durationSec)) continue;
        const r = toRow(v, ch.get(v.channelId), now);
        if (keepRow(r, { includeLive: i.include_live })) rows.push({ ...r, query: q });
      }
    } catch (e) {
      failed.push(`${q}: ${e instanceof Error ? e.message : String(e)}`);
      if (e instanceof Error && /quota/i.test(e.message)) break;
    }
  }
  // channel watch: newest uploads of niche channels inside the window, grouped like search results
  const watchSeen: string[] = [];
  for (const ref of i.watch_channels) {
    try {
      const ch = await loadChannel(ref, deps, i.refresh);
      const up = await loadUploads(ch, i.channel_uploads, deps, { refresh: i.refresh, ttlSec: 2 * 3600 });
      allCached &&= up.cached;
      let n = 0;
      for (const v of up.value) {
        if (isShort(v.durationSec)) continue;
        const r = toRow(v, ch, now);
        if (r.age_hours > i.hours || !keepRow(r, { includeLive: i.include_live })) continue;
        rows.push({ ...r, query: `channel:${ch.title}` });
        n++;
      }
      if (n) watchSeen.push(`${ch.title} (${n})`);
    } catch (e) {
      failed.push(`channel ${ref}: ${e instanceof Error ? e.message : String(e)}`);
      if (e instanceof Error && /quota/i.test(e.message)) break;
    }
  }
  const grouped = groupWaves(rows, i.min_outlier, i.hours);
  let games = grouped.games;
  const unknown = grouped.unknown;
  // history check: the hottest live candidates first, up to history_check
  // likely GO games first (no big English video seen in the window), then the hottest
  const candidates = games.filter(isLive).sort((a, b) => Number(a.stage !== "EARLY") - Number(b.stage !== "EARLY") || Number(b.big_goal) - Number(a.big_goal) || b.english_views_per_hour - a.english_views_per_hour);
  // games seen only in other languages with strong views: the English wave can be older than the window (Ball Picker, 28 Nov 2026)
  const foreign = games
    .filter((g) => g.status === "NO_ENGLISH_SIGNAL" && g.top.some((t) => t.views >= 5_000 || t.outlier_score >= i.min_outlier))
    .sort((a, b) => b.total_views - a.total_views)
    .slice(0, i.foreign_check);
  const toCheck: WaveGame[] = [];
  const queue = [...candidates.slice(0, i.history_check), ...foreign];
  for (const g of queue) {
    toCheck.push(g);
    try {
      const res = await searchPool(g.game, { hours: 0, order: "relevance", duration: "any", english: true, gaming: false }, deps, i.refresh);
      const ch = new Map(res.value.channels.map((c) => [c.id, c]));
      const hist = res.value.videos.filter((v) => !isShort(v.durationSec)).map((v) => toRow(v, ch.get(v.channelId), now)).filter((r) => !r.live);
      games = games.map((x) => (x.key === g.key ? judgeHistory(x, hist, i.min_outlier, i.hours) : x));
    } catch (e) {
      failed.push(`history ${g.game}: ${e instanceof Error ? e.message : String(e)}`);
      if (e instanceof Error && /quota/i.test(e.message)) break;
    }
  }
  // live English waves first, hottest first; status is only a label
  const vRank = { GO: 0, FOLLOW: 1, LATE: 2, NO: 3 } as const;
  // giant-goal games first inside the same verdict (tie-breaker, Mamunur 15 Dec 2026)
  games.sort((a, b) => Number(isLive(b)) - Number(isLive(a)) || vRank[a.verdict] - vRank[b.verdict] || Number(b.big_goal) - Number(a.big_goal) || b.english_views_per_hour - a.english_views_per_hour);
  const live = games.filter(isLive);
  const found = (g: WaveGame) => Boolean(g.history && g.history.english_long_videos_all_time > 0);
  const go = live.filter((g) => g.verdict === "GO" && found(g));
  // GO without a history check, or the history search could not find the game itself (bad name read) → check by hand
  const goUnchecked = live.filter((g) => g.verdict === "GO" && !found(g));
  const follow = games.filter((g) => g.verdict === "FOLLOW");
  const late = live.filter((g) => g.verdict === "LATE");
  const overall = go.length ? "GO" : goUnchecked.length ? "CHECK" : follow.length ? "FOLLOW" : late.length ? "ONLY_LATE" : "NO_GAME";
  const overallText =
    overall === "GO" ? `GO: ${go.map((g) => g.game).join(", ")} — before the big channels. Record now.`
    : overall === "CHECK" ? `Maybe: ${goUnchecked.map((g) => g.game).join(", ")} look early but their history was not checked — check in Chrome before calling one GO.`
    : overall === "FOLLOW" ? `No early wave. Follow a proven wave: ${follow.map((g) => g.game).join(", ")} (new angle, 100% / ending; simple one-goal games only). Good for a daily upload; a GO game is still better.`
    : overall === "ONLY_LATE" ? `No early wave. Only late waves (${late.map((g) => g.game).join(", ")}): play one only with a 'more than them' plan, or rest and scan again in ~6–12 h.`
    : "NO GAME NOW: no live English wave. Rest, and scan again in ~6–12 h.";
  const warnings = warningsFor(source);
  if (failed.length) warnings.push(`Some searches failed: ${failed.join(" | ")}`);
  if (unknown.length) warnings.push(`${unknown.length} signal videos have no game name found. Open them (description, top comments, first minute) — a hit game can hide here; big videos (≥ 20K) from watched niche channels are listed first, even at a low outlier score.`);
  return {
    data: {
      checked_at: now.toISOString(),
      window_hours: i.hours,
      queries,
      channel_watch: { channels: i.watch_channels.length, with_new_videos: watchSeen },
      rules:
        "Status is a LABEL, not a filter. OPEN = first English signal video ≤ window AND ≤ 5 English long videos AND no English long video from a channel over 100K. CROWDED = inside the window but many/big English videos (= proven demand). OLD = first English signal older than the window; re_wave = OLD but new English signal videos in the window now. Signal = ≥ 1,000 views AND (outlier_score ≥ min_outlier, or a channel under 50K with ≥ 300 views/hour). All scores are estimates. Only searched videos are seen: always confirm the pick with the real YouTube search in Chrome.",
      shortlist_note: "Up to 3 games with a live English wave (OPEN, CROWDED or re-wave), hottest first (English views per hour). Claude runs the hard gates (free/owned, niche, runs, not used) before calling one BEST.",
      verdict: overall,
      verdict_text: overallText,
      verdict_rules: "GO = live English wave ≤ window AND (0 big English videos ≥ 30K, or exactly 1 that is ≤ 24 h old) AND not cooling, history checked. FOLLOW = after the big channels, but the wave is proven and live (1+ English video ≥ 50K in the last 21 days) and not cooling. LATE = 2+ big videos or the first > 24 h old. NO = old or cooling. From the wave-timing study 27 Nov 2026 (Brimlo before big channels ~1,800 avg, after ~400, no wave ~110). Claude still runs the hard gates and the Brimlo fit gate.",
      shortlist: live.slice(0, 3).map((g) => ({ game: g.game, verdict: g.verdict, verdict_reason: g.verdict_reason, stage: g.stage, big_videos: g.big_videos, proven_videos_21d: g.proven_videos_21d, first_big_video_hours_ago: g.first_big_video_hours_ago, cooling: g.cooling, label: g.re_wave ? "RE_WAVE" : g.status, history_checked: Boolean(g.history), english_wave_age_hours: g.english_wave_age_hours, english_views_per_hour: g.english_views_per_hour, english_long_videos: g.history?.english_long_videos_all_time ?? g.english_long_videos, link: g.link, big_goal: g.big_goal, big_goal_reason: g.big_goal_reason })),
      big_goal_note: "big_goal = a giant number, 'every last', 'too many' or '100%' in the game name (Brimlo's best type: Drink the Ocean, Every Last Grain). A tie-breaker and a reason to re-check every ~6 h, never a GO by itself (no wave ≈ 50–320 views). big_goal_watch = such games with English videos in the window but no wave signal yet.",
      big_goal_watch: grouped.big_goal_watch.slice(0, 10),
      history_note: i.history_check || i.foreign_check ? `History checked for ${toCheck.length} games (top live candidates + ${foreign.length} seen only in other languages). Games without 'history' were only seen in the ${i.hours}-h window: run wave_scan again with more history_check or check them in Chrome.` : "No history check: a game can look fresh but have older videos.",
      games: games.slice(0, i.limit),
      unknown_game_signals: unknown.slice(0, 10).map((r) => ({ title: r.title, channel: r.channel, channel_subs: r.channel_subs, views: r.views, age_hours: r.age_hours, outlier_score: r.outlier_score, language: r.language, url: r.url, description_start: r.description_start })),
    },
    summary: `${overallText} | Wave scan (${queries.length} searches + ${i.watch_channels.length} watched channels + ${toCheck.length} history checks, last ${i.hours} h): ${games.length} games with signals, ${live.length} with a live English wave${live.length ? `: ${live.slice(0, 3).map((g) => `${g.game} [${g.re_wave ? "RE_WAVE" : g.status}] (${g.big_goal ? "🔢 giant goal, " : ""}wave ${g.english_wave_age_hours} h, ${g.history ? `${g.history.english_long_videos_all_time} EN long all time` : "history not checked"}, ${g.verdict})`).join("; ")}` : ""}. ${unknown.length} signal videos without a game name.${grouped.big_goal_watch.length ? ` 🔢 Giant-goal games, no wave yet (re-check ~6 h): ${grouped.big_goal_watch.slice(0, 5).map((g) => `${g.game} (${g.english_videos} EN, best ${g.best_views})`).join("; ")}.` : ""}`,
    source,
    fetched_at: now.toISOString(),
    cached: allCached,
    quota_used: unitsCounter() - before,
    warnings,
  };
}
