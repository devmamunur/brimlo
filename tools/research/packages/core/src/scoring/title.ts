import { jaccard, tokens } from "./text.ts";

/**
 * Local title score, 0–100. No AI, no quota. It checks the rules in playbook/titles.md
 * (Brimlo house pattern + P1–P7, cleaned 19 Nov 2026, house pattern + no game name 27 Nov 2026).
 * It is a checklist, not a prediction: a high score does not promise views, and a bold joke title
 * with a lower score is fine (titles.md rule 6).
 */

export const FEELING_WORDS = ["satisfying", "addictive", "addicting", "disturbing", "broken", "insane", "out of hand", "godlike", "unstoppable", "relaxing"];
/** A true big number in digits: 1,000,000+ or "1 MILLION" / "100 Quintillion" (titles.md rule 4). */
export const BIG_NUMBER_RE = /\b\d{1,3}(,\d{3}){2,}\b|\b\d{7,}\b|\b\d+(\.\d+)?\s?(million|billion|trillion|quadrillion|quintillion|sextillion|septillion|octillion|decillion|googol)s?\b/i;
const SPELLED_BIG_RE = /\b(a|one)\s+(million|billion|trillion|quadrillion|quintillion)\b|\b(millions|billions|trillions)\b/i;
const EMOJI_RE = /\p{Extended_Pictographic}/u;

export type TemplateId = "HOUSE" | "P1" | "P2" | "P3" | "P4" | "P5" | "P6" | "P7" | "I";
export const TEMPLATE_NAMES: Record<TemplateId, string> = {
  HOUSE: "Brimlo house: I [did the chore] [100% of] [GIANT THING] With [tiny tool]",
  P1: "I [did] [BIG NUMBER] [thing] [short twist]",
  P2: "I [did a crazy thing] [funny result] / I [did X] Until I [funny result]",
  P3: "They Made Me [huge job] / They Gave Me [tiny tool] and Told Me to [huge job]",
  P4: "This [Thing] Isn't Going to [Verb] Itself",
  P5: "I Can't Leave Until I [goal] / I Had to [goal] Before [threat]",
  P6: "A Game Where Being [X] Gets You [Y]",
  P7: "You Must [Verb] the [Thing] / The [Thing] Must Be Fed",
  I: "First person, other shape: I [did a bold thing] (bold joke title, rule 6)",
};

/** Which Brimlo pattern (house, P1–P7, other first person) the title looks like, if any. */
export function detectTemplate(title: string): TemplateId | null {
  const t = title.trim();
  if (/^they\s+(made|gave|paid|told|hired|forced)\s+me\b/i.test(t)) return "P3";
  if (/\bisn'?t\s+going\s+to\s+\w+\s+itself\b/i.test(t)) return "P4";
  if (/^a\s+game\s+where\s+being\b/i.test(t)) return "P6";
  if (/^you\s+must\b/i.test(t) || /\bmust\s+be\s+\w+\s*[.!]?$/i.test(t)) return "P7";
  if (/^i\s+(can'?t|cannot)\s+leave\s+until\b/i.test(t) || /^i\s+(had|have)\s+to\b.*\bbefore\b/i.test(t)) return "P5";
  if (/^i\s+/i.test(t) && /\bwith\s+(a|an|my|one|only|just|this|the)?\s*\w+/i.test(t) && /(100\s?%|\bgiant\b|\bentire\b|\bwhole\b|\ball\s+of\b|\b[A-Z]{3,}\b)/.test(t)) return "HOUSE";
  if (/^i\s+/i.test(t) && BIG_NUMBER_RE.test(t)) return "P1";
  if (/^i\s+/i.test(t) && (/\buntil\s+(i|it|the|my)\b/i.test(t) || /\bso\s+\w+.*\b(that\s+)?(i|it)\b/i.test(t))) return "P2";
  if (/^i(\s|'m\s|'ve\s)/i.test(t)) return "I";
  return null;
}

export interface TitleContext {
  /** The game's name: titles must NOT contain it (titles.md rule 1). */
  game?: string;
  /** Search phrase used only for the autocomplete demand check. */
  keyword?: string;
  /** Names to avoid (tracked competitors and known creators). */
  creatorNames: string[];
  /** Autocomplete suggestions for the keyword. null = could not load. */
  suggestions: string[] | null;
  /** Known well-performing titles to compare shape with. null = none stored. */
  reference: { id: string; title: string; views: number }[] | null;
}

export interface Part {
  name: string;
  points: number;
  max: number;
  available: boolean;
  note: string;
  fix?: string;
}

export function findCreatorNames(title: string, names: string[]): string[] {
  const t = ` ${title.toLowerCase().replace(/[^a-z0-9@ ]+/g, " ")} `;
  const hits = names.filter((n) => n.length >= 4 && t.includes(` ${n.toLowerCase().replace(/^@/, "")} `));
  return [...new Set(hits)];
}

const capsWords = (words: string[]) => words.filter((w) => /[A-Z]{3,}/.test(w) && w.replace(/[^A-Za-z]/g, "") === w.replace(/[^A-Za-z]/g, "").toUpperCase());

export function scoreTitle(title: string, ctx: TitleContext) {
  const t = title.trim();
  const tpl = detectTemplate(t);
  const lower = t.toLowerCase();
  const words = t.split(/\s+/).filter(Boolean);
  const parts: Part[] = [];

  // 1. pattern (20): house pattern or P1–P7 (titles.md "The 7 Brimlo patterns" + rule 0)
  {
    const pts = tpl === "HOUSE" ? 20 : tpl && tpl !== "I" ? 17 : tpl === "I" ? 12 : 4;
    parts.push({ name: "pattern", points: pts, max: 20, available: true, note: tpl ? `${tpl === "HOUSE" ? "House pattern" : tpl === "I" ? "First person, other shape" : `Pattern ${tpl}`}: ${TEMPLATE_NAMES[tpl]}` : "No Brimlo pattern (house or P1–P7)", fix: "Title A: 'I [did the chore] [100% of] [GIANT THING] With [tiny tool]'. B and C: another pattern P1–P7 (playbook/titles.md)." });
  }

  // 2. length (15): 30–55 characters, 5–9 words (rule 4)
  {
    const n = t.length;
    const w = words.length;
    const okLen = n >= 30 && n <= 55;
    const okWords = w >= 5 && w <= 9;
    const nearLen = n >= 24 && n <= 65;
    const pts = (okLen ? 10 : nearLen ? 6 : 2) + (okWords ? 5 : w >= 4 && w <= 11 ? 3 : 0);
    parts.push({ name: "length", points: pts, max: 15, available: true, note: `${n} characters, ${w} words (rule: 30–55 characters, 5–9 words)`, fix: n > 55 || w > 9 ? "Shorten it: 30–55 characters, 5–9 words. One idea." : "Add a little detail: 30–55 characters, 5–9 words." });
  }

  // 3. banned (20): no game name, no "Demo", no "incremental", no emoji, no creator names, no series (rules 1, 2, 10 + CLAUDE.md)
  {
    const g = ctx.game?.trim().toLowerCase();
    const gameHit = Boolean(g && g.length >= 3 && lower.includes(g));
    const demo = /\bdemo\b/i.test(t);
    const incremental = /\bincremental\b/i.test(t);
    const emoji = EMOJI_RE.test(t);
    const creators = findCreatorNames(t, ctx.creatorNames);
    const series = /\b(part|pt|episode|ep|day)\s*#?\d+\b|\bpart\s+(one|two|three)\b/i.test(t);
    const pts = (gameHit ? 0 : 6) + (demo ? 0 : 3) + (incremental ? 0 : 3) + (emoji ? 0 : 2) + (creators.length ? 0 : 4) + (series ? 0 : 2);
    const bad = [gameHit && `has the game name "${ctx.game}" (rule 1: name goes in description, tags, chapters)`, demo && `has "Demo" (rule 2)`, incremental && `has "incremental" (rule 2)`, emoji && "has emoji", creators.length && `mentions creator name(s): ${creators.join(", ")}`, series && "looks like a series ('part 1'): one game = one video"].filter(Boolean) as string[];
    parts.push({ name: "banned", points: pts, max: 20, available: true, note: bad.length ? bad.join("; ") : `Clean: no game name${g ? "" : " (not checked: give `game`)"}, no Demo/incremental, no emoji, no creator names, no series`, fix: bad.length ? `Remove: ${bad.join("; ")}.` : undefined });
  }

  // 4. style (10): Title Case, max ONE CAPS word (rule 3)
  {
    const caps = capsWords(words);
    const allCaps = t === t.toUpperCase() && /[A-Z]/.test(t);
    const allLower = t === t.toLowerCase();
    const pts = allCaps ? 0 : allLower ? 3 : caps.length <= 1 ? 10 : caps.length === 2 ? 5 : 2;
    parts.push({ name: "style", points: pts, max: 10, available: true, note: allCaps ? "Whole title in CAPS" : allLower ? "All lowercase (that is Azrilich's look, not ours)" : `Title Case, ${caps.length} CAPS word(s) (max 1)`, fix: allLower ? "Use Title Case." : "Keep at most ONE word in CAPS (the giant thing)." });
  }

  // 5. first person (10): "I …" past tense in most titles (rule 5)
  {
    const first = /^(i\b|i'm\b|i've\b|they\s+(made|gave|paid|told)\s+me\b)/i.test(t);
    const pts = first ? 10 : tpl === "P4" || tpl === "P6" || tpl === "P7" ? 7 : 2;
    parts.push({ name: "first-person", points: pts, max: 10, available: true, note: first ? "First person" : pts === 7 ? "Not first person, but a P4/P6/P7 shape allows it" : "Not first person", fix: "Start with 'I' in past tense: 'I Drank…', 'I Emptied…'." });
  }

  // 6. hook (15): a true 1,000,000+ number in digits, or the giant-thing / tiny-tool contrast, or a funny result (rules 0, 4, 6)
  {
    const big = BIG_NUMBER_RE.test(t);
    const spelled = !big && SPELLED_BIG_RE.test(t);
    const contrast = /\bwith\s+(a|an|my|one|only|just)\s+\w+/i.test(t) && /(100\s?%|\bgiant\b|\bentire\b|\bwhole\b|\ball\s+of\b|\bevery\b|\b[A-Z]{3,}\b)/.test(t);
    const twist = /\buntil\b|\bbefore\b|\bso\s+(big|much|many|hard|fast|long)\b|\bbroke\b|\bscared\b|\bregret\b|\?|…|\.\.\./i.test(t);
    // one strong hook is enough (12); a second one tops it up. P3/P4 shapes carry the hook themselves.
    const strong = (big ? 1 : 0) + (contrast ? 1 : 0) + (tpl === "P3" || tpl === "P4" || tpl === "P6" || tpl === "P7" ? 1 : 0);
    const pts = Math.min(15, (strong ? 12 : 0) + (strong > 1 ? 3 : 0) + (twist ? (strong ? 3 : 8) : 0) + (spelled ? 3 : 0));
    parts.push({ name: "hook", points: pts, max: 15, available: true, note: [big && "big number in digits", spelled && "big number in words (use digits: '1,000,000' or '1 MILLION')", contrast && "giant thing vs tiny tool", (tpl === "P3" || tpl === "P4" || tpl === "P6" || tpl === "P7") && "the pattern itself is the hook", twist && "funny result / twist"].filter(Boolean).join(", ") || "No big number, no giant-vs-tiny contrast, no twist", fix: spelled ? "Write the number in digits: '1,000,000 Coins' or '1 MILLION Times' — only if it is true." : strong ? "Optional: add a short funny result ('…Until It Broke Reality')." : twist ? "Optional: add the giant thing vs a tiny tool, or a true 1,000,000+ number. A bold joke title is fine as it is (rule 6)." : "Add the giant thing vs the tiny tool ('…the OCEAN With a Straw'), or a true 1,000,000+ number, or a funny result ('…Until It Broke Reality')." });
  }

  // 7. clarity (10)
  {
    let pts = 10;
    const notes: string[] = [];
    if (words.some((w) => w.replace(/\W/g, "").length >= 13)) (pts -= 4), notes.push("has a very long word");
    if (/[!?]{2,}|\.{4,}/.test(t)) (pts -= 3), notes.push("too much punctuation");
    if (/[|:]/.test(t)) (pts -= 3), notes.push("has '|' or ':' (one sentence reads better)");
    parts.push({ name: "clarity", points: Math.max(0, pts), max: 10, available: true, note: notes.join(", ") || "Short, simple words", fix: "One simple sentence he can say out loud. No long words." });
  }

  // 8. demand (5)
  if (ctx.suggestions) {
    const tt = new Set(tokens(t));
    const full = ctx.suggestions.find((s) => { const st = tokens(s); return st.length >= 2 && st.every((w) => tt.has(w)); });
    const kwTokens = tokens(ctx.keyword ?? "");
    const some = kwTokens.some((w) => tt.has(w));
    const pts = full ? 5 : some ? 2.5 : 0;
    parts.push({ name: "demand", points: pts, max: 5, available: true, note: full ? `Matches a real search: "${full}"` : some ? "Shares a word with the keyword, but not a full autocomplete phrase" : "No match with YouTube autocomplete (fine for a joke title)", fix: "Optional: use a phrase people search (keyword_research)." });
  } else parts.push({ name: "demand", points: 0, max: 5, available: false, note: "Autocomplete not checked (give `keyword`)" });

  // 9. similarity to proven titles (5)
  let similar: { title: string; views: number; similarity: number }[] = [];
  if (ctx.reference?.length) {
    const tt = tokens(t);
    similar = ctx.reference.map((r) => ({ title: r.title, views: r.views, similarity: Math.round(jaccard(tt, tokens(r.title)) * 100) / 100 })).sort((a, b) => b.similarity - a.similarity).slice(0, 3);
    const top = similar[0]?.similarity ?? 0;
    const pts = top > 0.7 ? 1 : top >= 0.08 ? 5 : 2;
    parts.push({ name: "proven-shape", points: pts, max: 5, available: true, note: top > 0.7 ? "Almost a copy of a stored title. Copy the shape, not the words." : top >= 0.08 ? "Related to stored high-view titles, but not a copy" : "Nothing like the stored high-view titles", fix: top > 0.7 ? "Change the words. Rule 7: copy the shape, not the exact words." : "Compare with proven title shapes (title_patterns)." });
  } else parts.push({ name: "proven-shape", points: 0, max: 5, available: false, note: "No stored titles to compare yet (run outliers/keyword_research first)" });

  const avail = parts.filter((p) => p.available);
  const got = avail.reduce((a, p) => a + p.points, 0);
  const max = avail.reduce((a, p) => a + p.max, 0);
  const score = Math.round((got / max) * 100);
  // a broken hard rule (banned) always comes first
  const fixes = [...avail].filter((p) => p.fix && p.points < p.max).sort((a, b) => Number(b.name === "banned") - Number(a.name === "banned") || a.points / a.max - b.points / b.max).slice(0, 3).map((p) => `${p.name}: ${p.fix}`);
  const label = score >= 80 ? "strong" : score >= 60 ? "ok" : score >= 40 ? "weak" : "poor";
  return { title: t, score, label, template: tpl, parts, reasons: avail.filter((p) => p.points >= p.max * 0.8).map((p) => `${p.name}: ${p.note}`), problems: avail.filter((p) => p.points < p.max * 0.5 || (p.name === "banned" && p.points < p.max)).map((p) => `${p.name}: ${p.note}`), fixes, similar_known_titles: similar, scored_out_of: max };
}
