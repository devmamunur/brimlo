import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useMemo, useState } from "react";
import { Bot, Play, Search, Terminal, Wrench } from "lucide-react";
import { api, runTool } from "../api";
import { Badge, Btn, Card, cx, Empty, ErrorBox, Input, Loading, PageTitle, Warnings, useToolToast } from "../ui";

interface ToolInfo { name: string; title: string; description: string; primary: string | null; mcp_name: string; input_schema: any }

const GROUPS: [string, (n: string) => boolean][] = [
  ["Pick a game", (n) => ["wave_scan", "follow_scan", "youtube_search", "trending"].includes(n)],
  ["Games outside YouTube", (n) => n.startsWith("steam_") || ["itch_new", "reddit_search", "web_fetch"].includes(n)],
  ["Titles, tags, ideas", (n) => ["score_title", "title_patterns", "description_and_tags", "idea_engine", "ideas_list", "idea_save", "idea_update", "keyword_research"].includes(n)],
  ["Channels and videos", (n) => n.startsWith("channel_") || n.startsWith("video_") || n.startsWith("similar_") || n.startsWith("competitors_") || n.startsWith("own_channel") || n === "outliers"],
  ["Automation and health", () => true],
];
const groupOf = (n: string) => GROUPS.find(([, f]) => f(n))![0];
/** Rough cost from the description ("~102 units", "Free"). */
const BIG_COST: Record<string, string> = { wave_scan: "1,200", follow_scan: "1,070", daily_update: "300" };
const costOf = (d: string, name = "") => BIG_COST[name] ?? (/^free\b|\bfree\b.*no (youtube )?quota|\b0 units/i.test(d) ? "free" : d.match(/~\s?([\d,]+)\s*(api )?units?/i)?.[1] ?? null);

export function AllTools() {
  const { data, isLoading, error } = useQuery({ queryKey: ["tools"], queryFn: () => api<ToolInfo[]>("/api/tools"), staleTime: 5 * 60_000 });
  const [filter, setFilter] = useState("");
  const [pick, setPick] = useState<string | null>(null);
  const list = (data ?? []).filter((t) => !filter || `${t.name} ${t.title} ${t.description}`.toLowerCase().includes(filter.toLowerCase()));
  const tool = data?.find((t) => t.name === pick) ?? null;
  return (
    <>
      <PageTitle title="All tools" icon={Wrench} sub={`Every Brimlo Radar tool (${data?.length ?? "…"}). The same list Claude uses as brimlo_* (MCP) and the CLI uses. Run any of them here. Tools that spend YouTube units say so in their text.`} />
      {error && <ErrorBox error={error} />}
      {isLoading ? <Loading rows={4} /> : (
        <div className="grid gap-5 lg:grid-cols-[340px_1fr]">
          <Card bodyClass="p-3">
            <Input value={filter} onChange={(e) => setFilter(e.target.value)} placeholder="Filter tools…" icon={Search} aria-label="Filter tools" />
            <div className="mt-3 max-h-[70vh] space-y-4 overflow-y-auto pr-1">
              {GROUPS.map(([g]) => {
                const items = list.filter((t) => groupOf(t.name) === g);
                if (!items.length) return null;
                return (
                  <div key={g}>
                    <div className="px-2 pb-1 text-xs font-medium uppercase tracking-wider text-muted">{g}</div>
                    {items.map((t) => {
                      const c = costOf(t.description, t.name);
                      return (
                        <button key={t.name} onClick={() => setPick(t.name)} className={cx("flex w-full items-center justify-between gap-2 rounded-lg px-2 py-2 text-left text-sm transition", pick === t.name ? "bg-gold/15 text-ink" : "text-ink2 hover:bg-white/[0.05]")}>
                          <span className="min-w-0 truncate">{t.title}</span>
                          {c && <Badge tone={c === "free" ? "teal" : "gold"}>{c === "free" ? "free" : `~${c}`}</Badge>}
                        </button>
                      );
                    })}
                  </div>
                );
              })}
            </div>
          </Card>
          {tool ? <Runner key={tool.name} tool={tool} /> : <Card><Empty icon={Wrench}>Pick a tool on the left.</Empty></Card>}
        </div>
      )}
    </>
  );
}

function Runner({ tool }: { tool: ToolInfo }) {
  const qc = useQueryClient();
  const toast = useToolToast();
  const props: Record<string, any> = tool.input_schema?.properties ?? {};
  const required: string[] = tool.input_schema?.required ?? [];
  const [vals, setVals] = useState<Record<string, string | boolean>>({});
  const input = useMemo(() => {
    const out: Record<string, unknown> = {};
    for (const [k, v] of Object.entries(vals)) {
      const p = props[k] ?? {};
      if (v === "" || v === undefined) continue;
      const type = p.type ?? p.anyOf?.find((x: any) => x.type !== "null")?.type;
      if (type === "boolean") out[k] = v;
      else if (type === "number" || type === "integer") out[k] = Number(v);
      else if (type === "array") out[k] = String(v).split(",").map((s) => s.trim()).filter(Boolean);
      else if (type === "object") { try { out[k] = JSON.parse(String(v)); } catch { out[k] = v; } }
      else out[k] = v;
    }
    return out;
  }, [vals, props]);
  const [armed, setArmed] = useState(false);
  const c = costOf(tool.description, tool.name);
  const spends = c !== null && c !== "free";
  const run = useMutation({ mutationFn: () => runTool(tool.name, input), onSuccess: (env) => { toast(tool.title, env); qc.invalidateQueries({ queryKey: ["settings"] }); qc.invalidateQueries({ queryKey: ["last"] }); } });
  const cli = `pnpm -s research:cli ${tool.name}${tool.primary && input[tool.primary] !== undefined ? ` "${input[tool.primary]}"` : ""}${Object.entries(input).filter(([k]) => k !== tool.primary).map(([k, v]) => ` --${k} ${Array.isArray(v) ? `"${v.join(",")}"` : JSON.stringify(v)}`).join("")}`;
  return (
    <div className="space-y-5">
      <Card title={tool.title} subtitle={tool.name} icon={Wrench}>
        <p className="text-[15px] leading-relaxed text-ink2">{tool.description}</p>
        <div className="mt-3 flex flex-wrap gap-2 text-sm">
          <Badge tone="teal"><Bot className="size-3.5" aria-hidden />Claude: {tool.mcp_name}</Badge>
          <Badge><Terminal className="size-3.5" aria-hidden />CLI: {tool.name}</Badge>
        </div>
        <form className="mt-5 grid gap-4 sm:grid-cols-2" onSubmit={(e) => e.preventDefault()}>
          {Object.entries(props).map(([k, p]: [string, any]) => {
            const type = p.type ?? p.anyOf?.find((x: any) => x.type !== "null")?.type;
            const label = <span className="text-sm font-medium text-ink">{k}{required.includes(k) && p.default === undefined ? <span className="text-gold"> *</span> : null}</span>;
            const help = <span className="mt-1 block text-xs leading-relaxed text-muted">{p.description}{p.default !== undefined ? ` (default: ${JSON.stringify(p.default)})` : ""}</span>;
            if (type === "boolean")
              return <label key={k} className="flex items-start gap-3"><input type="checkbox" checked={Boolean(vals[k] ?? p.default)} onChange={(e) => setVals({ ...vals, [k]: e.target.checked })} className="mt-1 size-5 accent-[var(--color-gold)]" /><span>{label}{help}</span></label>;
            if (p.enum)
              return <label key={k} className="block">{label}<select value={String(vals[k] ?? p.default ?? "")} onChange={(e) => setVals({ ...vals, [k]: e.target.value })} className="mt-1 min-h-11 w-full rounded-xl border border-white/10 bg-bg/60 px-3 text-ink">{p.default === undefined && <option value="">–</option>}{p.enum.map((o: string) => <option key={o} value={o}>{o}</option>)}</select>{help}</label>;
            return <label key={k} className="block">{label}<Input value={String(vals[k] ?? "")} onChange={(e) => setVals({ ...vals, [k]: e.target.value })} placeholder={type === "array" ? "comma, separated" : p.default !== undefined ? String(p.default) : ""} className="mt-1" />{help}</label>;
          })}
        </form>
        <div className="mt-5 flex flex-wrap items-center gap-3">
          <Btn
            variant={armed ? "danger" : "primary"}
            icon={Play}
            loading={run.isPending}
            disabled={run.isPending}
            onClick={() => {
              if (spends && !armed) { setArmed(true); setTimeout(() => setArmed(false), 6000); return; }
              setArmed(false);
              run.mutate();
            }}
          >
            {armed ? `Confirm · uses ~${c} units` : "Run"}
          </Btn>
          <code className="min-w-0 flex-1 truncate rounded-lg bg-white/[0.04] px-3 py-2 text-xs text-ink2" title="Same thing in the terminal (from tools/research)">{cli}</code>
        </div>
        {run.error && <div className="mt-3"><ErrorBox error={run.error} /></div>}
      </Card>
      {run.data && (
        <Card title="Answer" subtitle={`${run.data.source} · ${run.data.cached ? "from cache" : `${run.data.quota_used} units`}`} icon={Bot}>
          <p className="text-[15px] leading-relaxed text-ink">{run.data.summary}</p>
          <div className="mt-3"><Warnings list={run.data.warnings} /></div>
          <details className="mt-3" open>
            <summary className="cursor-pointer text-sm text-muted hover:text-ink">Full data (JSON)</summary>
            <pre className="mt-2 max-h-[60vh] overflow-auto rounded-xl bg-bg/70 p-4 text-xs leading-relaxed text-ink2 ring-1 ring-inset ring-white/[0.06]">{JSON.stringify(run.data.data, null, 2)}</pre>
          </details>
        </Card>
      )}
    </div>
  );
}
