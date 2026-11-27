import { describe, expect, it } from "vitest";
import { channelAnalytics, rewatchSpikes } from "../src/features/channelAnalytics.ts";

const table = (cols: string[], rows: (string | number)[][]) => ({ columnHeaders: cols.map((name) => ({ name })), rows });

describe("channel_analytics", () => {
  it("needs the Google connection", async () => {
    await expect(channelAnalytics({ report: "summary" } as any, { connected: () => false })).rejects.toThrow(/Google is not connected/);
  });
  it("summary gives watch hours for the window and 365 days", async () => {
    const env = await channelAnalytics({ report: "summary" } as any, {
      connected: () => true,
      report: async (p) => (p.metrics!.startsWith("views") ? table(["views", "engagedViews", "estimatedMinutesWatched", "averageViewDuration", "averageViewPercentage", "subscribersGained", "subscribersLost"], [[1000, 400, 6000, 300, 12, 5, 1]]) : table(["estimatedMinutesWatched", "views", "subscribersGained", "subscribersLost"], [[30000, 13000, 14, 1]])),
    });
    const d: any = env.data;
    expect(d.window.watch_hours).toBe(100);
    expect(d.last_365_days.watch_hours).toBe(500);
    expect(env.summary).toMatch(/500 of 8,000/);
  });
  it("traffic sources get plain names; engagedViews falls back when rejected", async () => {
    let calls = 0;
    const env = await channelAnalytics({ report: "traffic_sources" } as any, {
      connected: () => true,
      report: async (p) => {
        calls++;
        if (p.metrics!.includes("engagedViews")) throw new Error("YouTube Analytics error: The query is not supported.");
        return table(["insightTrafficSourceType", "views", "estimatedMinutesWatched", "averageViewDuration"], [["SUBSCRIBER", 60, 100, 90], ["YT_SEARCH", 40, 300, 400]]);
      },
    });
    expect(calls).toBe(2);
    expect((env.data as any).rows[0].source).toMatch(/Browse/);
    expect((env.data as any).rows[0].share).toBe(60);
    expect(env.warnings.join()).toMatch(/engagedViews/);
  });
  it("retention needs a video and finds rewatch spikes", async () => {
    await expect(channelAnalytics({ report: "audience_retention" } as any, { connected: () => true, report: async () => table([], []) })).rejects.toThrow(/video/);
    const curve = [0.01, 0.05, 0.1, 0.2, 0.3, 0.4].map((at, k) => [at, [1, 0.6, 0.5, 0.62, 0.45, 0.4][k]!, 0.5]);
    const env = await channelAnalytics({ report: "audience_retention", video: "https://youtu.be/abcdefghijk" } as any, { connected: () => true, report: async (p) => (expect(p.filters).toBe("video==abcdefghijk"), table(["elapsedVideoTimeRatio", "audienceWatchRatio", "relativeRetentionPerformance"], curve)) });
    expect((env.data as any).rewatch_spikes[0].at).toBe(0.2);
    expect(rewatchSpikes([{ at: 0.1, watch_ratio: 1 }, { at: 0.2, watch_ratio: 0.9 }])).toEqual([]);
  });
});
