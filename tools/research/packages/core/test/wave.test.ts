import { describe, expect, it } from "vitest";
import { gameFromVideo, groupWaves, judgeHistory, keepRow, stageOf, toRow, verdictOf, videoLanguage } from "../src/features/youtubeSearch.ts";
import type { ChannelInfo, VideoInfo } from "../src/providers/types.ts";

const now = new Date("2026-11-14T15:00:00Z");
const ch = (id: string, subs: number, views = subs * 20, videos = 100): ChannelInfo => ({ id, title: id, subscribers: subs, viewCount: views, videoCount: videos });
const vid = (id: string, channelId: string, title: string, description: string, views: number, hoursAgo: number, min = 60, language: string | null = null): VideoInfo => ({
  id, channelId, title, description, tags: [], views, likes: 0, comments: 0, thumbnail: "", durationSec: min * 60, language,
  publishedAt: new Date(now.getTime() - hoursAgo * 3600000).toISOString(),
});

describe("gameFromVideo", () => {
  it("reads 'The game is called …' from the description when the title has no name", () => {
    const g = gameFromVideo({ title: "I drank the entire ocean with a straw", description: "In this game I drank the entire ocean with a straw, I completed the full game. The game is called drink the ocean.\n\nI go live on https://www.twitch.tv/x" });
    expect(g.name).toBe("Drink The Ocean");
    expect(g.source).toBe("description");
  });
  it("reads 'Game ➞ X' and does not jump to the next line when it is empty (mcveety / azrilich, 14 Dec 2026)", () => {
    expect(gameFromVideo({ title: "I finally found it...", description: "so many balls\n\nGame ➞ 10 Million Pixels\nThumbnail Artist ➞ @El_Estofado" }).name).toBe("10 Million Pixels");
    expect(gameFromVideo({ title: "the trees bullied me, so i killed their entire family", description: "★ Discord\n\nGame ➞ \nThumbnail Artist ➞ https://x.com/Hisu_Art" }).source).toBe("none");
    expect(gameFromVideo({ title: "x", description: "Game -> Directive: Deforest" }).name).toMatch(/Directive/);
  });
  it("prefers a Steam link and skips self-promo links", () => {
    const g = gameFromVideo({ title: "Numbers go up", description: "twitch: https://twitch.tv/me\nWishlist: https://store.steampowered.com/app/5401660/Diversion/ " });
    expect(g).toMatchObject({ key: "steam:5401660", name: "Diversion", source: "steam_link" });
  });
  it("reads itch and browser game sites", () => {
    expect(gameFromVideo({ title: "x", description: "play: https://dev.itch.io/moon-cleaner" }).key).toBe("itch:dev/moon-cleaner");
    expect(gameFromVideo({ title: "x", description: "https://mana.gs/drink-the-ocean" })).toMatchObject({ key: "web:mana.gs/drink-the-ocean", name: "Drink The Ocean" });
  });
  it("uses the title end and ignores noise", () => {
    expect(gameFromVideo({ title: "I Became Unstoppable | Wipe Them Out!", description: "" }).name).toBe("Wipe Them Out");
    expect(gameFromVideo({ title: "My run - Part 2", description: "" }).source).toBe("none");
    expect(gameFromVideo({ title: "Snake Challenge Live - 42", description: "" }).source).toBe("none");
  });
});

describe("gameFromVideo: played / gameplay / demo", () => {
  it("reads 'I played 100% of X, a …' and 'X Gameplay: …'", () => {
    expect(gameFromVideo({ title: "I Took Over the World As a Mushroom", description: "I played 100% of Mycelarium, a cozy incremental game about the planet." }).name).toBe("Mycelarium");
    expect(gameFromVideo({ title: "We March as One Gameplay: Day 1 of Release", description: "" }).name).toBe("We March as One");
  });
  it("drops 'Demo' from the shown name", () => {
    expect(gameFromVideo({ title: "x", description: "https://store.steampowered.com/app/123/SHRED_A_BILLION_Demo/" }).name).toBe("SHRED A BILLION");
  });
});

describe("videoLanguage", () => {
  it("uses the API field, else guesses from the title", () => {
    expect(videoLanguage({ title: "x", language: "es-419" }).english).toBe(false);
    expect(videoLanguage({ title: "Bebí todo el océano con una pajita", language: null }).english).toBe(false);
    expect(videoLanguage({ title: "Ich trinke das Meer", language: null }).english).toBe(false);
    expect(videoLanguage({ title: "I drank the ocean", language: null }).english).toBe(true);
  });
});

describe("groupWaves", () => {
  it("groups by game across name and link, and marks a fresh small wave OPEN", () => {
    const chans = new Map([["a", ch("a", 28_700, 28_700 * 5)], ["b", ch("b", 70_000)], ["c", ch("c", 26, 300, 10)]]);
    const vids = [
      vid("v1", "a", "I drank the entire ocean with a straw", "The game is called drink the ocean.", 19_600, 21),
      vid("v2", "b", "This Straw Game Is Weird", "Play it: https://mana.gs/drink-the-ocean", 18_000, 14),
      vid("v3", "c", "Drinking the sea", "game: Drink the Ocean", 10_500, 23),
    ];
    const rows = vids.map((v) => ({ ...toRow(v, chans.get(v.channelId), now), query: "incremental game" }));
    const { games } = groupWaves(rows, 3);
    expect(games).toHaveLength(1);
    expect(games[0]).toMatchObject({ key: "web:mana.gs/drink-the-ocean", videos: 3, status: "OPEN", inside_48h: true });
    expect(games[0]!.english_wave_age_hours).toBe(23);
  });
  it("merges a Steam demo app with the main app by name", () => {
    const chans = new Map([["a", ch("a", 1_000, 10_000)], ["b", ch("b", 2_000, 20_000)]]);
    const rows = [
      vid("m1", "a", "x", "https://store.steampowered.com/app/111/Shred_It/", 9_000, 10),
      vid("m2", "b", "y", "https://store.steampowered.com/app/222/Shred_It_Demo/", 8_000, 20),
    ].map((v) => ({ ...toRow(v, chans.get(v.channelId), now), query: "q" }));
    const { games } = groupWaves(rows, 3);
    expect(games).toHaveLength(1);
    expect(games[0]!.videos).toBe(2);
  });
  it("puts signal videos with no game name in unknown, and marks big-channel waves CROWDED and old waves OLD", () => {
    const chans = new Map([["s", ch("s", 1_000, 10_000)], ["big", ch("big", 1_190_000, 1_190_000 * 10)], ["t", ch("t", 5_000, 50_000)]]);
    const rows = [
      vid("u1", "s", "I did something crazy", "subscribe!", 50_000, 10),
      vid("d1", "big", "Feed the wall | Diversion", "", 97_000, 13),
      vid("d2", "t", "Wall game | Diversion", "", 9_000, 20),
      vid("o1", "t", "Old one | Old Game", "", 20_000, 100),
    ].map((v) => ({ ...toRow(v, chans.get(v.channelId), now), query: "q" }));
    const { games, unknown } = groupWaves(rows, 3);
    expect(unknown.map((u) => u.id)).toEqual(["u1"]);
    expect(games.find((g) => g.game === "Diversion")!.status).toBe("CROWDED");
    expect(games.find((g) => g.game === "Old Game")!.status).toBe("OLD");
  });
  it("lists a big watched-channel video with no game name even below the channel's normal views (azrilich, 14 Dec 2026)", () => {
    // 110K subs, ~82K average views: 50K in 27 h is only ~0.6×, and the game name is only in a comment
    const chans = new Map([["az", ch("az", 110_000, 82_000 * 400, 400)], ["s", ch("s", 1_000, 10_000)]]);
    const rows = [
      { ...toRow(vid("az1", "az", "the trees bullied me, so i killed their entire family", "Game ➞ \nThumbnail Artist ➞ x", 50_359, 27), chans.get("az"), now), query: "channel:azrilich" },
      { ...toRow(vid("s1", "s", "I did something crazy", "subscribe!", 2_000, 10), chans.get("s"), now), query: "q" },
      { ...toRow(vid("az2", "az", "another normal one", "Game ➞ ", 9_000, 20), chans.get("az"), now), query: "channel:azrilich" },
    ];
    const { unknown } = groupWaves(rows, 2);
    expect(unknown[0]!.id).toBe("az1"); // biggest first
    expect(unknown.map((u) => u.id)).not.toContain("az2"); // small + below average: still not listed
  });
  it("keeps the watched mark when a search found the same video first", () => {
    const chans = new Map([["az", ch("az", 110_000, 82_000 * 400, 400)]]);
    const v = vid("az1", "az", "the trees bullied me, so i killed their entire family", "Game ➞ ", 50_359, 27);
    const rows = [
      { ...toRow(v, chans.get("az"), now), query: "incremental game" },
      { ...toRow(v, chans.get("az"), now), query: "channel:azrilich" },
    ];
    expect(groupWaves(rows, 2).unknown.map((u) => u.id)).toEqual(["az1"]);
  });
  it("counts a big watched-channel video as a wave signal for a named game", () => {
    const chans = new Map([["az", ch("az", 110_000, 82_000 * 400, 400)]]);
    const rows = [{ ...toRow(vid("az1", "az", "trees | Directive: Deforest", "", 50_000, 27), chans.get("az"), now), query: "channel:azrilich" }];
    expect(groupWaves(rows, 2).games.map((g) => g.game)).toContain("Directive: Deforest");
  });
});

describe("keepRow", () => {
  it("drops live streams and non-gaming videos without a game link", () => {
    const base = toRow(vid("x", "a", "AI model full test", "", 1000, 5), ch("a", 100), now);
    expect(keepRow({ ...base, category: "28" }, { includeLive: false })).toBe(false);
    expect(keepRow({ ...base, category: "20" }, { includeLive: false })).toBe(true);
    expect(keepRow({ ...base, category: "20", live: true }, { includeLive: false })).toBe(false);
    expect(keepRow({ ...base, category: "24", game_link: "https://mana.gs/x" }, { includeLive: false })).toBe(true);
  });
});

describe("judgeHistory", () => {
  it("marks a game OLD when older English videos with views exist", () => {
    const chans = new Map([["a", ch("a", 5_000, 50_000)], ["b", ch("b", 300_000, 3_000_000)]]);
    const fresh = [vid("n1", "a", "I Took Over the World | Mycelarium", "", 9_000, 30)].map((v) => ({ ...toRow(v, chans.get(v.channelId), now), query: "q" }));
    const g = groupWaves(fresh, 3).games[0]!;
    expect(g.status).toBe("OPEN");
    const hist = [vid("o1", "b", "Mycelarium is great | Mycelarium", "", 186_000, 24 * 8)].map((v) => toRow(v, chans.get(v.channelId), now));
    const j = judgeHistory(g, hist, 3, 48);
    expect(j.status).toBe("OLD");
    expect(j.history!.first_english_signal_days_ago).toBe(8);
    // new English signal in the window → a re-wave label, not a drop
    expect(j.re_wave).toBe(true);
    expect(j.history!.note).toMatch(/re-wave/);
  });
  it("does not mark OLD for a different game with the same name (Roblox / other link)", () => {
    const chans = new Map([["a", ch("a", 28_700, 28_700 * 5)], ["r", ch("r", 5_950_000, 5_950_000 * 50)]]);
    const rows = [vid("n1", "a", "I drank the entire ocean with a straw", "The game is called drink the ocean.", 19_600, 21)].map((v) => ({ ...toRow(v, chans.get(v.channelId), now), query: "q" }));
    const g = groupWaves(rows, 3).games[0]!;
    const hist = [
      ...rows,
      toRow(vid("r1", "r", "Drink the Ocean in Roblox!", "", 900_000, 24 * 190), chans.get("r"), now),
      toRow(vid("r2", "r", "DRINK THE OCEAN challenge", "", 500_000, 24 * 191), chans.get("r"), now),
    ];
    const j = judgeHistory(g, hist, 3, 48);
    expect(j.status).toBe("OPEN");
    expect(j.history!.possible_name_clash).toHaveLength(1);
    expect(j.history!.note).toMatch(/name clash/);
  });
  it("keeps a fresh game OPEN", () => {
    const chans = new Map([["a", ch("a", 5_000, 50_000)]]);
    const rows = [vid("n1", "a", "Sip | Drink the Ocean", "", 9_000, 20)].map((v) => ({ ...toRow(v, chans.get(v.channelId), now), query: "q" }));
    const g = groupWaves(rows, 3).games[0]!;
    const j = judgeHistory(g, rows, 3, 48);
    expect(j.status).toBe("OPEN");
    expect(j.history!.english_long_videos_all_time).toBe(1);
  });
});

describe("judgeHistory: game first seen only in another language (Ball Picker, 28 Nov 2026)", () => {
  it("finds the older English wave under the long Steam name and gives FOLLOW", () => {
    const chans = new Map([["de", ch("de", 88_600, 88_600 * 4)], ["ds", ch("ds", 588_000, 588_000 * 80)], ["st", ch("st", 5_460, 5_460)], ["pe", ch("pe", 5_550, 5_550 * 20)]]);
    const rows = [vid("g1", "de", "1.000.000 Golfbälle mit BLOSSEN Händen sammeln?! | Ball Picker", "", 63_000, 26, 60, "de")].map((v) => ({ ...toRow(v, chans.get(v.channelId), now), query: "q" }));
    const g = groupWaves(rows, 2).games[0]!;
    expect(g.status).toBe("NO_ENGLISH_SIGNAL");
    const steam = "https://store.steampowered.com/app/5035380/BALL_PICKER_Clean_Up_the_Golf_Yard/";
    const hist = [
      vid("e1", "ds", "I PICKED UP 250,000 GOLF BALLS FOR 3 HOURS!!!", steam, 58_900, 159, 168, "en"),
      vid("e2", "st", "BALL PICKER FULL GAME", steam, 39_000, 211, 184, "en"),
      vid("e3", "pe", "I 100%'d Ball Picker", steam, 2_900, 57, 77, "en"),
      // no Steam link, name only in the title, same weeks → same game; a 2-year-old clash stays a clash
      vid("e4", "ds", "BALL PICKER - Clean Up the Golf Yard is HARD", "", 51_000, 110, 170, "en"),
      vid("e5", "ds", "Old ball picker machine at the range", "", 900_000, 24 * 700, 20, "en"),
    ].map((v) => toRow(v, chans.get(v.channelId), now));
    const j = judgeHistory(g, hist, 2, 48);
    expect(j.history!.english_long_videos_all_time).toBe(4);
    expect(j.proven_videos_21d).toBe(2);
    expect(j.history!.possible_name_clash).toHaveLength(1);
    expect(j.status).toBe("OLD");
    expect(j.verdict).toBe("FOLLOW");
  });
  it("a fresh English wave of a game first seen in another language becomes OPEN", () => {
    const chans = new Map([["jp", ch("jp", 50_400, 50_400 * 5)], ["a", ch("a", 3_000, 30_000)]]);
    const rows = [vid("j1", "jp", "【Just Weeding】草を抜く | Just Weeding", "", 8_000, 22, 60, "ja")].map((v) => ({ ...toRow(v, chans.get(v.channelId), now), query: "q" }));
    const g = groupWaves(rows, 2).games[0]!;
    const hist = [vid("e1", "a", "I Pulled 100,000 Weeds | Just Weeding", "", 6_000, 20, 60, "en")].map((v) => toRow(v, chans.get(v.channelId), now));
    const j = judgeHistory(g, hist, 2, 48);
    expect(j.status).toBe("OPEN");
  });
});

describe("isSignal floor", () => {
  it("a 5-view video on a 3-sub channel is not a wave", () => {
    const chans = new Map([["z", ch("z", 3, 10, 10)]]);
    const rows = [vid("z1", "z", "I Tried to Collect Coins | One Million Coins", "", 5, 30)].map((v) => ({ ...toRow(v, chans.get(v.channelId), now), query: "q" }));
    expect(groupWaves(rows, 3).games).toHaveLength(0);
  });
});

describe("stageOf + verdictOf (wave-timing study 27 Nov 2026)", () => {
  const row = (id: string, subs: number, views: number, hoursAgo: number, min = 60) => toRow(vid(id, id, "x", "", views, hoursAgo, min, "en"), ch(id, subs), now);
  const live = { status: "OPEN" as const, re_wave: false };
  it("Heroll on 26 Nov: two big videos ~46 h old → LATE stage; views say FOLLOW, the fit gate (not a chore game) drops it", () => {
    const st = stageOf([row("gohjoe", 202_000, 77_000, 46), row("dabble", 18_000, 61_000, 46), row("beelz", 100_000, 28_000, 120), row("moon", 15, 1_000, 18)]);
    expect(st).toMatchObject({ stage: "LATE", big_videos: 2 });
    expect(verdictOf({ ...live, ...st, english_wave_age_hours: 40 }).verdict).toBe("FOLLOW");
  });
  it("Every Last Grain on 24 Nov: one big video 6 h old → BIG_JUST_POSTED, GO", () => {
    const st = stageOf([row("bonsai", 56_000, 35_000, 6), row("rr", 1_780, 15_000, 16), row("yummy", 175, 3_000, 30)]);
    expect(st.stage).toBe("BIG_JUST_POSTED");
    expect(verdictOf({ ...live, ...st, english_wave_age_hours: 30 }).verdict).toBe("GO");
  });
  it("Drink the Ocean on 14 Nov: no big video yet → EARLY, GO", () => {
    const st = stageOf([row("jayify", 28_000, 19_600, 21), row("kit", 26, 10_500, 23), row("short", 75_000, 500_000, 13, 2)]);
    expect(st).toMatchObject({ stage: "EARLY", big_videos: 0 });
    expect(verdictOf({ ...live, ...st, english_wave_age_hours: 23 }).verdict).toBe("GO");
  });
  it("small channels from the last days all under 500 views → cooling, NO", () => {
    const st = stageOf([row("a", 2_000, 3_000, 110), row("b", 3_000, 120, 40), row("c", 900, 60, 30), row("d", 5_000, 300, 70)]);
    expect(st.cooling).toBe(true);
    expect(verdictOf({ ...live, ...st, english_wave_age_hours: 70 }).verdict).toBe("NO");
  });
  it("old wave with no re-wave → NO", () => {
    expect(verdictOf({ status: "OLD", re_wave: false, stage: "EARLY", cooling: false, english_wave_age_hours: 300, big_videos: 0, first_big_video_hours_ago: null }).verdict).toBe("NO");
  });
});

describe("live-test fixes (27 Nov 2026)", () => {
  it("a line of dashes is not a game name", () => {
    expect(gameFromVideo({ title: "I 100%'d Your Party Died Again and It Was Amazing", description: "Game: --------------------------------------------------\nmore" }).name ?? "").not.toMatch(/^-+$/);
  });
  it("big English channels with no small outliers → LATE, not 'no wave'", () => {
    expect(verdictOf({ status: "NO_ENGLISH_SIGNAL", re_wave: false, stage: "LATE", cooling: false, english_wave_age_hours: null, big_videos: 2, first_big_video_hours_ago: 22 }).verdict).toBe("LATE");
  });
});

describe("FOLLOW: proven live waves (channel study 27 Nov 2026)", () => {
  const row = (id: string, subs: number, views: number, hoursAgo: number) => toRow(vid(id, id, "x", "", views, hoursAgo, 60, "en"), ch(id, subs), now);
  const live = { status: "OPEN" as const, re_wave: false };
  it("Punch The Walls on 16 Nov: one 107K video 4 days old → FOLLOW (LuckyLemon got 353K)", () => {
    const st = stageOf([row("fungal", 10_900, 107_000, 96), row("other", 3_000, 4_000, 60)]);
    expect(st.proven_videos_21d).toBe(1);
    expect(verdictOf({ ...live, ...st, english_wave_age_hours: 96 }).verdict).toBe("FOLLOW");
  });
  it("big videos only 30–49K and old → LATE", () => {
    const st = stageOf([row("a", 100_000, 40_000, 200), row("b", 20_000, 35_000, 600)]);
    expect(verdictOf({ ...live, ...st, english_wave_age_hours: 600 }).verdict).toBe("LATE");
  });
  it("cooling ignores tiny channels (< 500 subs)", () => {
    const st = stageOf([row("big", 200_000, 80_000, 100), row("t1", 15, 40, 30), row("t2", 50, 90, 50)]);
    expect(st.cooling).toBe(false);
  });
});

describe("giant-goal flag in groupWaves (15 Dec 2026)", () => {
  it("flags the game and lists a giant-goal game with no signal on big_goal_watch", async () => {
    const { groupWaves: gw, toRow: tr } = await import("../src/features/youtubeSearch.ts");
    const now = new Date();
    const mk = (id: string, title: string, desc: string, views: number, ageH: number, subs: number, avg: number) =>
      tr(
        { id, channelId: `c${id}`, title, description: desc, publishedAt: new Date(now.getTime() - ageH * 3600_000).toISOString(), durationSec: 40 * 60, views, likes: 0, comments: 0, tags: [], categoryId: "20", language: "en", live: false } as any,
        { id: `c${id}`, title: `ch${id}`, subscribers: subs, videoCount: 50, totalViews: avg * 50 } as any,
        now,
      );
    const rows = [
      { ...mk("a", "I broke 20,000 locks", "Play: https://xmasquerade.itch.io/too-many-locks", 30_000, 20, 300, 800), query: "q" },
      { ...mk("b", "cleaning windows", "Play: https://foo.itch.io/one-million-windows", 40, 5, 200, 100), query: "q" },
    ];
    const r = gw(rows, 2);
    const locks = r.games.find((g) => /locks/i.test(g.game));
    expect(locks?.big_goal).toBe(true);
    expect(r.big_goal_watch.map((w) => w.key)).toContain("itch:foo/one-million-windows");
  });
});
