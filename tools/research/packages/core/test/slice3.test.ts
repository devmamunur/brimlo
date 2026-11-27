import { beforeEach, describe, expect, it } from "vitest";
import { useMemoryDb } from "../src/db/client.ts";
import { competitorsAdd } from "../src/features/competitors.ts";
import { ideaEngine } from "../src/features/ideaEngine.ts";
import { ideaSave, ideasList, ideaUpdate } from "../src/features/ideas.ts";
import { descriptionAndTags, fitTags } from "../src/features/tags.ts";
import { scoreTitleTool, titlePatterns } from "../src/features/titles.ts";
import { trending } from "../src/features/trending.ts";
import { demoProvider } from "../src/providers/demo.ts";
import { quotaStatus } from "../src/quota/guard.ts";
import { detectTemplate, findCreatorNames, scoreTitle } from "../src/scoring/title.ts";

const deps = { yt: demoProvider };
const ctx = { creatorNames: ["azrilich", "idle cub"], suggestions: ["incremental game steam", "best incremental games"], reference: null };
beforeEach(() => {
  process.env.BRIMLO_DEMO = "1";
  useMemoryDb();
});

describe("detectTemplate (examples from playbook/titles.md)", () => {
  it.each([
    ["I Drank 100% of the OCEAN With a Straw", "HOUSE"],
    ["I Emptied 100% of a DESERT With a Spoon", "HOUSE"],
    ["I Pressed This Button 1 MILLION Times", "P1"],
    ["I can't leave until I pick up 1,000,000 coins", "P5"],
    ["I Flipped Bottles Until I Lost My Mind", "P2"],
    ["They Gave Me A Toothbrush And Told Me To Clean The Moon", "P3"],
    ["This Lake Isn't Going to Empty Itself", "P4"],
    ["I Had to Spend $1 Billion Before the Tax Man Took It", "P5"],
    ["A Game Where Being Adorable Gets You Canned", "P6"],
    ["The Fire Must Be Fed", "P7"],
    ["I Kicked a Rock and Broke Reality", "I"],
    ["random words here", null],
  ])("%s → %s", (t, id) => expect(detectTemplate(t)).toBe(id));
});

describe("scoreTitle (27 Nov 2026 rules)", () => {
  it("scores the house pattern far above an old-style title", () => {
    const good = scoreTitle("I Drank 100% of the OCEAN With a Straw", { ...ctx, game: "Drink the Ocean" });
    const bad = scoreTitle("🔥🔥 game video part 1 AZRILICH PLAYS EVERYTHING IN THE WORLD RIGHT NOW!!!", ctx);
    expect(good.template).toBe("HOUSE");
    expect(good.score).toBeGreaterThanOrEqual(80);
    expect(good.score).toBeGreaterThan(bad.score + 30);
    expect(bad.problems.join(" ")).toMatch(/banned/);
  });
  it("flags game name, Demo, incremental, creator names and emoji", () => {
    const r = scoreTitle("Drink the Ocean Demo incremental game Idle Cub 🔥", { ...ctx, game: "Drink the Ocean" });
    const banned = r.parts.find((p) => p.name === "banned")!;
    expect(banned.points).toBe(2);
    expect(banned.note).toMatch(/game name/);
    expect(findCreatorNames("Azrilich made this", ["azrilich"])).toEqual(["azrilich"]);
  });
  it("max one CAPS word, Title Case", () => {
    expect(scoreTitle("I Drank the OCEAN With a STRAW and a SPOON", ctx).parts.find((p) => p.name === "style")!.points).toBe(2);
    expect(scoreTitle("i drank the ocean with a straw today", ctx).parts.find((p) => p.name === "style")!.points).toBe(3);
  });
  it("big number must be digits", () => {
    expect(scoreTitle("I Pressed This Button 1,000,000 Times", ctx).parts.find((p) => p.name === "hook")!.note).toMatch(/digits/);
    expect(scoreTitle("I Pressed This Button a Million Times", ctx).fixes.join(" ")).toMatch(/digits/);
  });
  it("returns max 3 fixes and rescales when parts are unavailable", () => {
    const r = scoreTitle("some title", { creatorNames: [], suggestions: null, reference: null });
    expect(r.fixes.length).toBeLessThanOrEqual(3);
    expect(r.scored_out_of).toBe(100);
    expect(r.score).toBeLessThanOrEqual(100);
  });
  it("tool compares up to 5 titles and ranks them", async () => {
    const env = await scoreTitleTool({ titles: ["I Emptied 100% of a DESERT With a Spoon", "play game", "Every Last Grain Demo | incremental"], game: "Every Last Grain", keyword: "sand game", check_demand: true }, { suggest: async () => ["sand game"] });
    const d: any = env.data;
    expect(d.results).toHaveLength(3);
    expect(d.ranking[0].title).toBe("I Emptied 100% of a DESERT With a Spoon");
    expect(env.quota_used).toBe(0);
  });
  it("tool needs a title", async () => {
    await expect(scoreTitleTool({ check_demand: false }, {})).rejects.toThrow();
  });
});

describe("fitTags", () => {
  it("stays within 500 characters including commas", () => {
    const tags = Array.from({ length: 80 }, (_, i) => `incremental game tag number ${i}`);
    const fit = fitTags(tags);
    expect(fit.join(",").length).toBeLessThanOrEqual(500);
    expect(fit.length).toBeGreaterThan(5);
    expect(fit[0]).toBe(tags[0]);
  });
});

describe("tools on the demo provider", () => {
  it("title_patterns", async () => {
    const d: any = (await titlePatterns({ query: "idle mining", days: 365, min_multiplier: 1, refresh: false }, deps)).data;
    expect(d.titles_analyzed).toBeGreaterThan(0);
    expect(d.patterns.length).toBeGreaterThan(0);
  });
  it("description_and_tags needs keyword or video, filters creator names", async () => {
    await expect(descriptionAndTags({ days: 180, top: 25, refresh: false }, deps)).rejects.toThrow();
    await competitorsAdd({ channel: "@idleminingx" }, deps);
    const d: any = (await descriptionAndTags({ keyword: "idle mining", days: 365, top: 25, refresh: false }, deps)).data;
    expect(d.suggested_tags[0]).toBe("idle mining");
    expect(d.suggested_tags_characters).toBeLessThanOrEqual(500);
    expect(d.description_first_lines_draft).toHaveLength(2);
    expect(JSON.stringify(d.suggested_tags)).not.toMatch(/demo channel/i);
  });
  it("trending sorts by views per day", async () => {
    const d: any = (await trending({ query: "idle mining", days: 30, limit: 10, refresh: false }, deps)).data;
    const v = d.videos.map((x: any) => x.views_per_day);
    expect([...v].sort((a, b) => b - a)).toEqual(v);
  });
  it("idea_engine builds a pack, estimates, and saves", async () => {
    const est = await ideaEngine({ topic: "idle mining", days: 90, estimate_only: true, refresh: false }, deps);
    expect((est.data as any).full_cost).toBe(204);
    const env = await ideaEngine({ topic: "idle mining", days: 365, save_as: "Idle mining idea", estimate_only: false, refresh: false }, deps);
    const d: any = env.data;
    expect(d.evidence.keyword.competition).toBeGreaterThanOrEqual(0);
    expect(d.rules.join(" ")).toMatch(/No multi-part/);
    expect(d.saved_idea.id).toBe(1);
    expect(quotaStatus().used).toBe(0);
  });
});

describe("ideas", () => {
  it("save, list by status, update, delete", async () => {
    await ideaSave({ title: "Rock Crusher", game: "Rock Crusher", status: "idea", evidence: { a: 1 } });
    await ideaUpdate({ id: 1, status: "planned", delete: false });
    expect(((await ideasList({ status: "planned" })).data as any).ideas[0].evidence).toEqual({ a: 1 });
    expect(((await ideasList({ status: "idea" })).data as any).ideas).toHaveLength(0);
    await ideaUpdate({ id: 1, delete: true });
    expect(((await ideasList({})).data as any).ideas).toHaveLength(0);
    await expect(ideaUpdate({ id: 99, delete: false })).rejects.toThrow(/not found/);
  });
});
