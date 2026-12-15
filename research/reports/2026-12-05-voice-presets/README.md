# Voice preset test — all 6 Brimlo Studio presets (Sat 5 Dec 2026)

Same 80 s clip of the Mailed It raw voice (raw 2:00–3:20), normalized to -20 LUFS like the Resolve step, then each preset **simulated in ffmpeg** with the same EQ / expander / compressor / de-esser / limiter / pitch values, loudness matched (-15.5 ±0.4 LUFS). Simulation = close, not exact (ffmpeg filters are not Resolve's).

## Our tool (tools/audio-check, numbers, mean of 3 clips; dB share of energy while talking)

| Preset | Body 80–250 | Mud 250–500 | Clarity 500–2k | Presence 2–6k | Air 6–12k | Clipping |
|---|---|---|---|---|---|---|
| A Clear | -4.5 | -5.8 | -5.8 | -9.9 | -20.1 | 0 |
| A2 Warm | -3.1 | -6.9 | -6.6 | -11.3 | -21.2 | 0 |
| A3 Deep (-40 ct) | -2.7 | -7.2 | -7.0 | -11.8 | -21.8 | 0 |
| A4 Night Radio (-80 ct) | -2.2 | -7.8 | -7.7 | -12.3 | -22.8 | 0 |
| B Radio | -3.4 | -6.8 | -6.6 | -10.4 | -19.0 | 0 |
| C Bright | -4.6 | -5.9 | -5.5 | -9.9 | -20.3 | 0 |

## Gemini (one request per preset, 50 s each, 6 requests = 5 min; `gemini-solo.md`)

| Preset | Pitch shift heard (truth) | Brightness | Depth | Clarity | Natural | Soothing | Studio |
|---|---|---|---|---|---|---|---|
| A Clear | none (none ✓) | 8 | 4 | 8 | 9 | 5 | 6 |
| A2 Warm | none (none ✓) | 7 | 4 | 8 | 9 | 5 | **7** |
| A3 Deep | none (-40 ct ✗) | 6 | **6** | 8 | 9 | **6** | **7** |
| A4 Night Radio | none (-80 ct ✗) | 7 | 5 | 8 | 8 | 5 | 6 |
| B Radio | none (none ✓) | 7 | 4 | 8 | 8 | 5 | 6 |
| C Bright | small (none ✗) | 8 | 5 | 8 | 7 | 4 | 6 |

Earlier the same day: 2 blind runs with all 4 A-presets in ONE request mixed up the clips (different winner each time) → only send one preset per request.

## Do they agree?

- **Brightness: mostly yes.** Both say A Clear and C Bright are the brightest, A3 darker. (Gemini put A4 too bright.)
- **Depth: partly.** Both put A3 deeper than A Clear / A2 / B. Gemini gave A2 the same depth as A Clear, while the numbers show +1.4 dB more body.
- **Pitch: no.** Gemini found the pitch change in 0 of 2 presets that have one and "heard" one in C Bright, which has none → Gemini cannot judge small pitch changes. Good news: at -40 / -80 cents it did not hear "fake" sounds this time.
- **Same in all 6 Gemini answers:** sharp "S" sounds, "p" pops, a gate cut at 0:29, a loud jump at 0:12, mouse clicks. Pops, gate, jump and clicks are recording problems (no preset fixes them). The "S" note may be partly the simulation (ffmpeg de-esser is weaker than Resolve's); the real Mailed It export check did not list sharp "S".

## Ranking (for: deeper, calm, natural, clean)

1. **A2 Warm** — natural 9, studio 7, +1.4 dB chest with no pitch risk, still clear.
2. **A3 Deep** — deepest that stays natural (depth 6, natural 9, studio 7); -40 ct was not noticed.
3. **A Clear** — proven with a real export, the clearest, but the least deep.

Not top 3: A4 (darkest, least clear; fake/boomy in the earlier blind runs), B Radio (no better than A2 on any score), C Bright (brightest, least soothing).

Next: use A2 Warm on a real video + Brimlo Master Loud, then check the real export (our tool + max 5–6 min Gemini).
