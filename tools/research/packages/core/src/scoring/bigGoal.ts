/**
 * "Giant goal" game names (Mamunur, 15 Dec 2026): a huge number or a "do it to all of them" phrase in the
 * game's own name — Quadrillion Carrots, 10 Million Pixels, SHRED A BILLION, Every Last Grain, Too Many Locks.
 * A PRIORITY BOOST, never a GO by itself: our own videos of such games with no wave got ~50–320 views
 * (SHRED A BILLION demo ~160, Move the Mountain 321), with a wave 1,500–3,800 (Every Last Grain, Drink the Ocean).
 * Used to sort them first, re-check them more often and break ties.
 */
const PATTERNS: [RegExp, string][] = [
  [/\b(thousand|million|billion|trillion|quadrillion|quintillion|sextillion|septillion|octillion|zillion|gazillion|bajillion|googol)\w*/i, "giant number word"],
  [/\b\d{1,3}(?:[,.]\d{3})+\b|\b\d{4,}\b/, "giant number"],
  [/\b\d+\s*[kmb]\b/i, "giant number"],
  [/\bevery\s+(last|single)\b/i, "\"every last\""],
  [/\b(way\s+)?too\s+many\b/i, "\"too many\""],
  [/\bso\s+many\b/i, "\"so many\""],
  [/\b100\s*%/, "\"100%\""],
  [/\b(infinite|endless)\b/i, "endless amount"],
];

export interface BigGoal {
  big_goal: boolean;
  /** Why it was flagged, or null. */
  big_goal_reason: string | null;
}

export function bigGoalOf(name: string | null | undefined): BigGoal {
  // years and "Steam app 12345" placeholder names are not giant numbers
  const n = (name ?? "").replace(/\bsteam\s+app\s+\d+\b/gi, " ").replace(/\b(19|20)\d{2}\b/g, " ");
  for (const [re, why] of PATTERNS) if (re.test(n)) return { big_goal: true, big_goal_reason: why };
  return { big_goal: false, big_goal_reason: null };
}
