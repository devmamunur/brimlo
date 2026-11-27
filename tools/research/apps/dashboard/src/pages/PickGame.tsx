import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useState } from "react";
import { Crosshair, ExternalLink, Globe, Radar, RefreshCw, Search, Sparkles, Users } from "lucide-react";
import { ago, api, compact, n, post, runTool, type Envelope } from "../api";
import { Badge, Btn, Card, CostButton, cx, Empty, ErrorBox, Input, Loading, PageTitle, Warnings, useToolToast, type Tone } from "../ui";

const VERDICT_TONE: Record<string, Tone> = { GO: "teal", FOLLOW: "gold", CHECK: "gold", LATE: "muted", ONLY_LATE: "muted", NO: "bad", NO_GAME: "bad" };
const verdictTone = (v: string) => VERDICT_TONE[v.split(" ")[0]!.replace(/\W/g, "")] ?? "muted";
const hoursAgo = (iso?: string) => (iso ? Math.round((Date.now() - Date.parse(iso)) / 3600000) : null);
const ytSearch = (q: string) => `https://www.youtube.com/results?search_query=${encodeURIComponent(q)}&sp=CAI%253D`;

/** Last answer of a remembered tool (wave_scan / follow_scan), from Claude, the CLI or this page. */
const useLast = (name: string) => useQuery({ queryKey: ["last", name], queryFn: () => api<{ result: (Envelope & { input: any }) | null }>(`/api/last/${name}`), staleTime: 30_000 });

function Stamp({ env }: { env?: Envelope | null }) {
  if (!env) return null;
  const h = hoursAgo(env.fetched_at);
  return <Badge tone={h !== null && h <= 12 ? "teal" : "bad"} dot>checked {ago(env.fetched_at)}{h !== null && h > 12 ? " · old, scan again" : ""}</Badge>;
}

export function PickGame() {
  return (
    <>
      <PageTitle
        title="Pick a Game"
        icon={Crosshair}
        sub="The /pick-game data in one place. ⭐ BEST = a GO game (before the big channels), else a FOLLOW game (proven wave, new angle), else rest and scan again in 6–12 h. Claude still checks the 4 gates: price, fit (simple one-goal chore games first), runs in CrossOver Steam, not used before."
      />
      <div className="space-y-5">
        <WaveScan />
        <div className="grid gap-5 xl:grid-cols-2">
          <NewGames />
          <FollowList />
        </div>
        <QuickSearch />
      </div>
    </>
  );
}

// ---------------- wave scan ----------------
function WaveScan() {
  const qc = useQueryClient();
  const toast = useToolToast();
  const last = useLast("wave_scan");
  const est = useQuery({ queryKey: ["wave_scan_est"], queryFn: () => runTool("wave_scan", { estimate_only: true }), staleTime: 10 * 60_000 });
  const run = useMutation({
    mutationFn: () => runTool("wave_scan", {}),
    onSuccess: (env) => { toast("Wave scan done", env); qc.invalidateQueries({ queryKey: ["last", "wave_scan"] }); qc.invalidateQueries({ queryKey: ["settings"] }); },
  });
  const env = run.data ?? last.data?.result ?? null;
  const d: any = env?.data;
  const games: any[] = d?.games ?? [];
  const cost = est.data?.data.estimated_units ?? 1200;
  return (
    <Card
      title="Wave scan · GO / FOLLOW"
      subtitle="YouTube searches + channel watch, last 48 h, grouped by game (brimlo_wave_scan)"
      icon={Radar}
      right={<div className="flex flex-wrap items-center gap-2"><Stamp env={env} /><CostButton cost={cost} loading={run.isPending} disabled={run.isPending} icon={RefreshCw} onRun={() => run.mutate()}>Scan now</CostButton></div>}
    >
      {run.error && <div className="mb-4"><ErrorBox error={run.error} /></div>}
      {last.isLoading ? <Loading rows={3} /> : !env ? (
        <Empty icon={Radar}>No scan yet. Press <b>Scan now</b>, or ask Claude “pick a game” — its scan shows up here too.</Empty>
      ) : (
        <div className="space-y-4">
          <div className={cx("rounded-xl p-4 ring-1 ring-inset", d.verdict === "GO" ? "bg-teal/10 ring-teal/30" : d.verdict === "FOLLOW" || d.verdict === "CHECK" ? "bg-gold/10 ring-gold/30" : "bg-white/[0.03] ring-white/10")}>
            <div className="flex flex-wrap items-center gap-2"><Badge tone={verdictTone(d.verdict)} dot>{d.verdict}</Badge><span className="text-sm text-muted">window {d.window_hours} h · {d.queries?.length ?? 0} searches · {d.channel_watch?.channels ?? 0} watched channels</span></div>
            <p className="mt-2 text-[15px] leading-relaxed text-ink">{d.verdict_text}</p>
          </div>
          <Warnings list={env.warnings} />
          {!games.length ? <Empty>No games with signals in this window.</Empty> : (
            <div className="overflow-x-auto">
              <table className="w-full min-w-[820px] text-left text-sm">
                <thead className="text-xs uppercase tracking-wider text-muted">
                  <tr><th className="py-2 pr-3">Verdict</th><th className="pr-3">Game</th><th className="pr-3">Stage</th><th className="pr-3 text-right">Wave age</th><th className="pr-3 text-right">EN long</th><th className="pr-3 text-right">Big ≥30K</th><th className="pr-3 text-right">EN views/h</th><th>Why</th></tr>
                </thead>
                <tbody>
                  {games.map((g) => (
                    <tr key={g.key} className="border-t border-white/[0.06] align-top">
                      <td className="py-2.5 pr-3"><Badge tone={verdictTone(g.verdict)} dot>{g.verdict}</Badge></td>
                      <td className="pr-3">
                        <div className="font-semibold text-ink">{g.game}</div>
                        <div className="mt-0.5 flex flex-wrap gap-2 text-xs">
                          <span className="text-muted">{g.re_wave ? "RE_WAVE" : g.status}{g.cooling ? " · cooling" : ""}</span>
                          {g.link && <a href={g.link} target="_blank" rel="noreferrer noopener" className="inline-flex items-center gap-1">store<ExternalLink className="size-3" aria-hidden /></a>}
                          <a href={ytSearch(g.game)} target="_blank" rel="noreferrer noopener" className="inline-flex items-center gap-1">YouTube newest<ExternalLink className="size-3" aria-hidden /></a>
                        </div>
                      </td>
                      <td className="pr-3 text-ink2">{g.stage}</td>
                      <td className="pr-3 text-right tabular-nums text-ink2">{g.english_wave_age_hours === null ? "–" : `${g.english_wave_age_hours} h`}</td>
                      <td className="pr-3 text-right tabular-nums text-ink2">{g.history?.english_long_videos_all_time ?? g.english_long_videos}</td>
                      <td className="pr-3 text-right tabular-nums text-ink2">{g.big_videos}</td>
                      <td className="pr-3 text-right tabular-nums text-ink2">{compact(g.english_views_per_hour)}</td>
                      <td className="max-w-md text-ink2">{g.verdict_reason}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
          {d.unknown_game_signals?.length > 0 && (
            <details className="text-sm text-ink2">
              <summary className="cursor-pointer text-muted hover:text-ink">{d.unknown_game_signals.length} signal videos without a game name (open them: a hit game can hide here)</summary>
              <ul className="mt-2 space-y-1.5">{d.unknown_game_signals.map((v: any) => <li key={v.url}><a href={v.url} target="_blank" rel="noreferrer noopener">{v.title}</a> <span className="text-muted">· {v.channel} · {n(v.views)} views · {v.age_hours} h</span></li>)}</ul>
            </details>
          )}
          <p className="text-xs leading-relaxed text-muted">{d.verdict_rules} All scores are estimates: confirm the BEST game with a newest-first YouTube search.</p>
        </div>
      )}
    </Card>
  );
}

// ---------------- FOLLOW list ----------------
function FollowList() {
  const qc = useQueryClient();
  const toast = useToolToast();
  const last = useLast("follow_scan");
  const run = useMutation({
    mutationFn: () => runTool("follow_scan", {}),
    onSuccess: (env) => { toast("FOLLOW list updated", env); qc.invalidateQueries({ queryKey: ["last", "follow_scan"] }); qc.invalidateQueries({ queryKey: ["settings"] }); },
  });
  const env = run.data ?? last.data?.result ?? null;
  const games: any[] = (env?.data as any)?.games ?? [];
  return (
    <Card
      title="FOLLOW list"
      subtitle="Games niche channels played in 21 days (Sat, Mon + Wed refresh)"
      icon={Users}
      right={<div className="flex flex-wrap items-center gap-2"><Stamp env={env} /><CostButton cost={1070} loading={run.isPending} disabled={run.isPending} icon={RefreshCw} variant="secondary" onRun={() => run.mutate()}>Refresh</CostButton></div>}
    >
      {run.error && <div className="mb-3"><ErrorBox error={run.error} /></div>}
      {last.isLoading ? <Loading rows={3} /> : !games.length ? <Empty icon={Users}>No FOLLOW scan stored yet.</Empty> : (
        <ul className="space-y-2.5">
          {games.map((g) => (
            <li key={g.game} className="rounded-xl bg-white/[0.03] p-3 ring-1 ring-inset ring-white/[0.07]">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <span className="font-semibold text-ink">{g.game}</span>
                <Badge tone={verdictTone(g.verdict)} dot>{g.verdict}</Badge>
              </div>
              <div className="mt-1 text-sm text-ink2">
                {g.proven_videos_21d} video(s) ≥ 50K · {g.big_videos} ≥ 30K · first EN video {g.first_english_video_days_ago ?? "?"} days ago
              </div>
              <div className="mt-1 text-xs text-muted">Played by: {[...new Set(g.played_by.map((p: any) => p.channel))].join(", ")}</div>
            </li>
          ))}
        </ul>
      )}
    </Card>
  );
}

// ---------------- Mana + itch.io ----------------
function NewGames() {
  const qc = useQueryClient();
  const w = useQuery({ queryKey: ["watchers"], queryFn: () => api<any>("/api/watchers"), staleTime: 60_000 });
  const run = useMutation({ mutationFn: () => post<any>("/api/watchers/run", {}), onSuccess: (d) => qc.setQueryData(["watchers"], d) });
  const mana: any[] = w.data?.mana.games ?? [];
  const itch: any[] = [...(w.data?.itch.games ?? [])].sort((a, b) => a.age_days - b.age_days);
  return (
    <Card title="New games · Mana + itch.io" subtitle="A new Mana game that fits = GO right away" icon={Sparkles} right={<Btn size="sm" icon={RefreshCw} loading={run.isPending} disabled={run.isPending} onClick={() => run.mutate()}>Check now · free</Btn>}>
      {w.error && <ErrorBox error={w.error} />}
      {run.data?.run && (run.data.run.mana?.error || run.data.run.itch?.error) && <div className="mb-3"><Warnings list={[run.data.run.mana?.error && `Mana: ${run.data.run.mana.error}`, run.data.run.itch?.error && `itch: ${run.data.run.itch.error}`].filter(Boolean)} /></div>}
      {!w.data ? <Loading rows={2} /> : (
        <div className="space-y-4">
          <div>
            <div className="mb-2 flex items-center justify-between text-sm"><b className="text-ink">mana.gs</b><span className="text-muted">checked {w.data.mana.checked ?? "never"}</span></div>
            {!mana.length ? <p className="text-sm text-muted">No games stored yet.</p> : (
              <ul className="space-y-1.5 text-sm">{mana.slice(0, 8).map((g) => <li key={g.url} className="flex flex-wrap items-center justify-between gap-2"><a href={g.url} target="_blank" rel="noreferrer noopener">{g.name}</a><span className="flex items-center gap-2"><Badge tone={g.status === "playable" ? "teal" : "muted"}>{g.status === "playable" ? "Play now" : g.status === "coming_soon" ? "Coming soon" : "?"}</Badge><span className="text-xs text-muted">{g.lastmod ? `updated ${g.lastmod.slice(0, 10)}` : `first seen ${g.first_seen}`}</span></span></li>)}</ul>
            )}
          </div>
          <div className="border-t border-white/[0.06] pt-3">
            <div className="mb-2 flex items-center justify-between text-sm"><b className="text-ink">itch.io (new + popular, ≤ $5, 14 days)</b><span className="text-muted">checked {w.data.itch.checked ?? "never"}</span></div>
            {!itch.length ? <p className="text-sm text-muted">No games stored yet.</p> : (
              <ul className="space-y-1.5 text-sm">{itch.slice(0, 10).map((g) => <li key={g.url} className="flex flex-wrap items-center justify-between gap-2"><a href={g.url} target="_blank" rel="noreferrer noopener">{g.name}</a><span className="flex items-center gap-2"><Badge>{g.price === "$0.00" || g.price === "?" ? "free" : g.price}</Badge>{g.browser && <Badge tone="teal">browser</Badge>}<span className="text-xs text-muted">{g.age_days} d</span></span></li>)}</ul>
            )}
          </div>
          <p className="flex items-center gap-1.5 text-xs text-muted"><Globe className="size-3.5" aria-hidden />Also runs by itself: Mana 9 AM + 7 PM, itch 9:30 AM + 7:30 PM Dhaka.</p>
        </div>
      )}
    </Card>
  );
}

// ---------------- quick YouTube search ----------------
function QuickSearch() {
  const qc = useQueryClient();
  const toast = useToolToast();
  const [q, setQ] = useState("");
  const [hours, setHours] = useState(48);
  const run = useMutation({
    mutationFn: () => runTool("youtube_search", { query: q.trim(), hours }),
    onSuccess: (env) => { toast("Search done", env); qc.invalidateQueries({ queryKey: ["settings"] }); },
  });
  const rows: any[] = (run.data?.data as any)?.videos ?? [];
  return (
    <Card title="Check one game on YouTube" subtitle="Like vidIQ search: views/hour, outlier score (estimate), game name (brimlo_youtube_search)" icon={Search}>
      <form className="flex flex-col gap-3 sm:flex-row" onSubmit={(e) => e.preventDefault()}>
        <Input value={q} onChange={(e) => setQ(e.target.value)} placeholder="Game name or search words" icon={Search} className="flex-1" aria-label="Search words" />
        <select value={hours} onChange={(e) => setHours(Number(e.target.value))} className="min-h-11 rounded-xl border border-white/10 bg-bg/60 px-3 text-ink" aria-label="Time window">
          <option value={48}>Last 48 h</option><option value={168}>Last 7 days</option><option value={504}>Last 21 days</option><option value={0}>All time</option>
        </select>
        <CostButton cost={102} loading={run.isPending} disabled={q.trim().length < 2 || run.isPending} icon={Search} onRun={() => run.mutate()}>Search</CostButton>
      </form>
      {run.error && <div className="mt-3"><ErrorBox error={run.error} /></div>}
      {run.data && (
        <div className="mt-4 space-y-3">
          <p className="text-sm text-ink2">{run.data.summary}</p>
          {!rows.length ? <Empty>No videos.</Empty> : (
            <div className="overflow-x-auto">
              <table className="w-full min-w-[760px] text-left text-sm">
                <thead className="text-xs uppercase tracking-wider text-muted"><tr><th className="py-2 pr-3">Video</th><th className="pr-3 text-right">Subs</th><th className="pr-3 text-right">Views</th><th className="pr-3 text-right">Age</th><th className="pr-3 text-right">Views/h</th><th className="pr-3 text-right">Outlier</th><th>Game</th></tr></thead>
                <tbody>
                  {rows.map((v) => (
                    <tr key={v.id} className="border-t border-white/[0.06] align-top">
                      <td className="py-2 pr-3"><a href={v.url} target="_blank" rel="noreferrer noopener" className="line-clamp-2">{v.title}</a><div className="text-xs text-muted">{v.channel} · {v.language}</div></td>
                      <td className="pr-3 text-right tabular-nums">{compact(v.channel_subs)}</td>
                      <td className="pr-3 text-right tabular-nums">{compact(v.views)}</td>
                      <td className="pr-3 text-right tabular-nums">{Math.round(v.age_hours)} h</td>
                      <td className="pr-3 text-right tabular-nums">{compact(v.views_per_hour)}</td>
                      <td className="pr-3 text-right tabular-nums">{v.outlier_score}×</td>
                      <td className="text-ink2">{v.game ?? "?"}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      )}
    </Card>
  );
}
