import { describe, expect, it } from "vitest";
import { bigGoalOf } from "../src/scoring/bigGoal.ts";

describe("bigGoalOf (giant-goal game names, 15 Dec 2026)", () => {
  it.each([
    "Quadrillion Carrots",
    "10 Million Pixels",
    "SHRED A BILLION",
    "Every Last Grain",
    "Too Many Locks",
    "Way Too Many Fish!",
    "One Billion Ducks",
    "BURN ONE MILLION TIRES",
    "Steal 100 Million Gems",
    "Pick 10,000 Apples",
    "I Played 100% of It",
    "Trillionaire Idle: Life Tycoon",
  ])("flags %s", (name) => expect(bigGoalOf(name).big_goal).toBe(true));
  it.each(["Squeegee Crew", "Sardoinky", "Hairy Guy", "Drink The Ocean", "SCRAPSCRAP", "Untangle The Internet", "Mycelarium", "Snowfall 2026", "3D Miner", "Steam app 5181520", ""])(
    "does not flag %s",
    (name) => expect(bigGoalOf(name).big_goal).toBe(false),
  );
  it("gives a reason", () => expect(bigGoalOf("Too Many Locks").big_goal_reason).toBe('"too many"'));
});
