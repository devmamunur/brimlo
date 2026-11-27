import { z } from "zod";
import { analyticsReport, oauthConnected, rowsToObjects } from "../providers/oauth.ts";
import type { Envelope } from "../result.ts";

/**
 * Brimlo's own YouTube Studio numbers through the YouTube Analytics API (Google connection, Settings → Google connection).
 * Free: the Analytics API has its own quota, no YouTube Data units.
 * Impressions and CTR are NOT in any API: read them in YouTube Studio.
 */
export const REPORTS = ["summary", "daily", "per_video", "traffic_sources", "search_terms", "audience_retention", "geography", "devices"] as const;

export const channelAnalyticsInput = z.object({
  report: z.enum(REPORTS).default("summary").describe(
    "summary = totals for the window (views, engaged views, watch hours, avg view duration/percentage, subs) + 365-day watch hours for YPP · daily = one row per day · per_video = top videos · traffic_sources = views by source (Browse, Search, Suggested…) · search_terms = YouTube search words that brought viewers · audience_retention = retention curve of ONE video (needs `video`), with rewatch spikes for Shorts/hook picks · geography = by country · devices = by device",
  ),
  video: z.string().optional().describe("Video id (11 chars) or URL. Needed for audience_retention; filters the other reports to this one video"),
  days: z.number().int().min(1).max(365).default(28).describe("Window ending yesterday (the API is ~2 days behind)"),
  start_date: z.string().regex(/^\d{4}-\d{2}-\d{2}$/).optional().describe("YYYY-MM-DD, instead of days"),
  end_date: z.string().regex(/^\d{4}-\d{2}-\d{2}$/).optional().describe("YYYY-MM-DD, default yesterday"),
  limit: z.number().int().min(1).max(200).default(25),
});

/** Plain names for YouTube's traffic source codes (SUBSCRIBER = Browse features / Home). */
export const TRAFFIC_NAMES: Record<string, string> = {
  SUBSCRIBER: "Browse features (Home, Subscriptions)",
  YT_SEARCH: "YouTube search",
  RELATED_VIDEO: "Suggested videos",
  YT_CHANNEL: "Channel pages",
  PLAYLIST: "Playlists",
  YT_PLAYLIST_PAGE: "Playlist page",
  EXT_URL: "External",
  NO_LINK_OTHER: "Direct or unknown",
  END_SCREEN: "End screens",
  NOTIFICATION: "Notifications",
  SHORTS: "Shorts feed",
  YT_OTHER_PAGE: "Other YouTube pages",
  ANNOTATION: "Cards / annotations",
  HASHTAGS: "Hashtag pages",
};

const day = (d: Date) => d.toISOString().slice(0, 10);
const videoId = (v: string) => v.match(/(?:v=|youtu\.be\/|shorts\/|live\/)([\w-]{11})/)?.[1] ?? v.trim();

export interface AnalyticsDeps {
  report?: (params: Record<string, string>) => Promise<{ columnHeaders: { name: string }[]; rows?: (string | number)[][] }>;
  connected?: () => boolean;
}

/** Retention points where the watch ratio goes UP vs both neighbours = people skip to or rewatch this part (best moments). */
export function rewatchSpikes(curve: { at: number; watch_ratio: number }[], skipFirst = 0.02) {
  const out: { at: number; watch_ratio: number; rise: number }[] = [];
  for (let k = 1; k < curve.length - 1; k++) {
    const p = curve[k]!;
    if (p.at < skipFirst) continue;
    const rise = p.watch_ratio - Math.max(curve[k - 1]!.watch_ratio, curve[k + 1]!.watch_ratio);
    if (p.watch_ratio > curve[k - 1]!.watch_ratio && p.watch_ratio >= curve[k + 1]!.watch_ratio) out.push({ at: p.at, watch_ratio: p.watch_ratio, rise: Math.round(Math.max(rise, p.watch_ratio - curve[k - 1]!.watch_ratio) * 1000) / 1000 });
  }
  return out.sort((a, b) => b.rise - a.rise).slice(0, 8);
}

export async function channelAnalytics(input: z.infer<typeof channelAnalyticsInput>, deps: AnalyticsDeps = {}): Promise<Envelope> {
  const i = channelAnalyticsInput.parse(input);
  if (!(deps.connected ?? oauthConnected)()) {
    throw new Error("Google is not connected, so own-channel analytics are not available. One-time setup: Brimlo Radar website → Settings → Google connection (3 steps, ~10 min). Until then, read the numbers in YouTube Studio.");
  }
  const report = deps.report ?? analyticsReport;
  const now = new Date();
  const endDate = i.end_date ?? day(new Date(now.getTime() - 86400000));
  const startDate = i.start_date ?? day(new Date(Date.parse(endDate) - (i.days - 1) * 86400000));
  const vid = i.video ? videoId(i.video) : null;
  const filters = vid ? `video==${vid}` : undefined;
  const warnings: string[] = [];

  /** engagedViews is newer than the rest of the API; if a report shape rejects it, run again without it. */
  const run = async (p: Record<string, string>) => {
    const params: Record<string, string> = { startDate, endDate, ...(filters && !p.filters ? { filters } : {}), ...p };
    try {
      return rowsToObjects(await report(params));
    } catch (e) {
      if (params.metrics?.includes("engagedViews") && e instanceof Error && /engagedViews|metric|not supported|query is not supported/i.test(e.message)) {
        warnings.push("engagedViews is not available for this report: shown without it.");
        return rowsToObjects(await report({ ...params, metrics: params.metrics.split(",").filter((m: string) => m !== "engagedViews").join(",") }));
      }
      throw e;
    }
  };
  const BASE = "views,engagedViews,estimatedMinutesWatched,averageViewDuration,averageViewPercentage,subscribersGained,subscribersLost";
  const hours = (min: unknown) => (typeof min === "number" ? Math.round((min / 60) * 10) / 10 : null);
  let data: any;
  let summary: string;

  switch (i.report) {
    case "summary": {
      const [w] = await run({ metrics: BASE });
      const [y] = vid ? [null] : await run({ startDate: day(new Date(Date.parse(endDate) - 364 * 86400000)), metrics: "estimatedMinutesWatched,views,subscribersGained,subscribersLost" });
      data = { window: { ...w, watch_hours: hours(w?.estimatedMinutesWatched) }, last_365_days: y ? { ...y, watch_hours: hours(y.estimatedMinutesWatched), ypp_watch_hours_goal: 8000 } : null };
      summary = `${startDate} → ${endDate}${vid ? ` (video ${vid})` : ""}: ${w?.views ?? 0} views${w?.engagedViews !== undefined ? ` (${w.engagedViews} engaged)` : ""}, ${hours(w?.estimatedMinutesWatched) ?? 0} watch hours, avg ${Math.round(Number(w?.averageViewDuration ?? 0))} s (${Math.round(Number(w?.averageViewPercentage ?? 0))}%), +${w?.subscribersGained ?? 0}/−${w?.subscribersLost ?? 0} subs.${y ? ` Last 365 days: ${hours(y.estimatedMinutesWatched)} of 8,000 watch hours.` : ""}`;
      break;
    }
    case "daily": {
      const rows = await run({ dimensions: "day", metrics: BASE, sort: "day" });
      data = { rows: rows.map((r) => ({ ...r, watch_hours: hours(r.estimatedMinutesWatched) })) };
      summary = `${rows.length} days, ${startDate} → ${endDate}.`;
      break;
    }
    case "per_video": {
      const rows = await run({ dimensions: "video", metrics: BASE, sort: "-views", maxResults: String(Math.min(i.limit, 200)) });
      data = { rows: rows.map((r) => ({ ...r, watch_hours: hours(r.estimatedMinutesWatched), url: `https://www.youtube.com/watch?v=${r.video}` })) };
      summary = `${rows.length} videos by views, ${startDate} → ${endDate}. Use engagedViews to compare videos (views count from the first frame since Aug 2026).`;
      break;
    }
    case "traffic_sources": {
      const rows = await run({ dimensions: "insightTrafficSourceType", metrics: "views,engagedViews,estimatedMinutesWatched,averageViewDuration", sort: "-views" });
      const total = rows.reduce((a, r) => a + Number(r.views ?? 0), 0) || 1;
      data = { rows: rows.map((r) => ({ source: TRAFFIC_NAMES[String(r.insightTrafficSourceType)] ?? r.insightTrafficSourceType, code: r.insightTrafficSourceType, ...r, share: Math.round((Number(r.views) / total) * 1000) / 10, watch_hours: hours(r.estimatedMinutesWatched) })) };
      summary = rows.length ? `Top source: ${data.rows[0].source} ${data.rows[0].share}% of views${vid ? ` (video ${vid})` : ""}.` : "No traffic data in this window.";
      break;
    }
    case "search_terms": {
      const rows = await run({ dimensions: "insightTrafficSourceDetail", filters: [filters, "insightTrafficSourceType==YT_SEARCH"].filter(Boolean).join(";"), metrics: "views,estimatedMinutesWatched", sort: "-views", maxResults: String(Math.min(i.limit, 25)) });
      data = { rows: rows.map((r) => ({ search_term: r.insightTrafficSourceDetail, views: r.views, watch_hours: hours(r.estimatedMinutesWatched) })) };
      summary = rows.length ? `Top search: "${rows[0]!.insightTrafficSourceDetail}" (${rows[0]!.views} views).` : "No search traffic in this window.";
      break;
    }
    case "audience_retention": {
      if (!vid) throw new Error("audience_retention needs `video` (id or URL).");
      const rows = await run({ dimensions: "elapsedVideoTimeRatio", metrics: "audienceWatchRatio,relativeRetentionPerformance", sort: "elapsedVideoTimeRatio", maxResults: "200" });
      const curve = rows.map((r) => ({ at: Number(r.elapsedVideoTimeRatio), watch_ratio: Number(r.audienceWatchRatio), vs_similar: Number(r.relativeRetentionPerformance) }));
      const near = (x: number) => curve.reduce((b, p) => (Math.abs(p.at - x) < Math.abs(b.at - x) ? p : b), curve[0] ?? { at: 0, watch_ratio: 0, vs_similar: 0 });
      data = {
        video: vid,
        note: "at = share of the video (0.1 = 10%). watch_ratio = viewers still watching (can be > 1 where people rewatch). vs_similar = 0.5 is average for videos of the same length. Multiply `at` by the video length to get the time.",
        checkpoints: curve.length ? { at_1pct: near(0.01).watch_ratio, at_5pct: near(0.05).watch_ratio, at_10pct: near(0.1).watch_ratio, at_25pct: near(0.25).watch_ratio, at_50pct: near(0.5).watch_ratio } : null,
        rewatch_spikes: rewatchSpikes(curve),
        curve,
      };
      summary = curve.length ? `Retention of ${vid}: ${Math.round(near(0.05).watch_ratio * 100)}% at 5%, ${Math.round(near(0.25).watch_ratio * 100)}% at 25%, ${Math.round(near(0.5).watch_ratio * 100)}% at 50%. ${data.rewatch_spikes.length} rewatch spikes.` : `No retention data yet for ${vid} (needs some views; the API is ~2 days behind).`;
      break;
    }
    case "geography": {
      const rows = await run({ dimensions: "country", metrics: "views,estimatedMinutesWatched,averageViewDuration", sort: "-views", maxResults: String(Math.min(i.limit, 50)) });
      data = { rows };
      summary = rows.length ? `Top country: ${rows[0]!.country} (${rows[0]!.views} views).` : "No data.";
      break;
    }
    case "devices": {
      const rows = await run({ dimensions: "deviceType", metrics: "views,estimatedMinutesWatched,averageViewDuration", sort: "-views" });
      data = { rows };
      summary = rows.length ? `Top device: ${rows[0]!.deviceType} (${rows[0]!.views} views).` : "No data.";
      break;
    }
  }
  return {
    data: { report: i.report, start_date: startDate, end_date: endDate, video: vid, ...data, not_available: "Impressions and click-through rate (CTR) are not in any API: read them in YouTube Studio." },
    summary: summary!,
    source: "youtube-analytics",
    fetched_at: now.toISOString(),
    cached: false,
    quota_used: 0,
    warnings,
  };
}
