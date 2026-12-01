# Audio check: OBS raw voice + new DaVinci presets (Tue 1 Dec 2026)

Mic: FIFINE AmpliGame AM8 (USB). Tool: `tools/audio-check/` (Python numbers + AI ear on OpenRouter, Gemini).
OpenRouter key: **working** (each check cost about $0.05).

## 1. Raw OBS recording, before fixes

File: `/Volumes/WD Black/Videos/obs/2026-12-01 21-27-50.mov` (4:35). Full reports: `tools/audio-check/out/2026-12-01-obs-raw-test/`.

| | Python numbers | AI ear |
|---|---|---|
| Overall | "no problems found" | **OK** |
| Level | normal talk -35 dBFS (low), peaks -9.8 dBFS, no clipping | — |
| Noise | -75 dB between words (very clean) | 9/10 |
| Tone | presence 2–6 kHz weak (-16 dB vs -5 dB clarity) | crispness 6/10, "dull, heavy in the bass" |
| Gate | 0 hard cuts | "gate cuts word starts and soft endings" |
| Other | 50 Hz hum small (1.5–7.6 dB) | air pops on "p" words |

**Who was right about the gate:** the AI. The gate opened at -31 dB, which is the same as the normal talking level before the fader (about -30 dB). So soft starts and endings were lost. The Python check only counts very short cuts, so it missed this.

## 2. OBS changes (made 1 Dec 2026, approved by Mamunur)

| | Before | After |
|---|---|---|
| Noise Gate | Close -41 / Open -31, attack 25, hold 250, release 150 | Close **-52** / Open **-44**, attack **5**, hold 250, release **250** |
| Recording audio encoder | CoreAudio AAC 160 kbps | **FFmpeg PCM 24-bit** (lossless, works with Hybrid MOV) |
| Mic fader | -5 dB | **0 dB** |

Not changed (already correct): RNNoise → Noise Gate → Limiter -3 dB (60 ms), mic mono on Track 1 only, game on Track 2 only (-10 dB).
Side note: OBS video is **30 fps**, but `recording-and-editing.md` says 60. Not changed.

## 3. Test after the fixes

File: `2026-12-01 21-41-03.mov` (1:23, audio = pcm_s24le). Reports: `tools/audio-check/out/2026-12-01-obs-test-after/`.

| | Before | After |
|---|---|---|
| AI overall | OK | **Good** |
| Clarity | 7 | **8** |
| Natural voice | 6 | **7** |
| Pleasant for 1 h | 6 | **8** |
| Gate cuts | several | none clear (one "maybe" on "world") |
| Top frequency | 14–16 kHz | **19.7 kHz** (lossless audio) |
| Voice level | -35 dBFS | -31 dBFS |

What is left is not an OBS setting: breaths, "p" pops, throat clears, volume jumps between soft and excited talk, slightly dull tone. Breaths and pops → mic technique (mic a little to the side, talk past it). Throat clears → cut in edit. Volume and tone → DaVinci presets.

**Do not add compressor or EQ in OBS** (the AI suggested it). OBS bakes it into the file. It goes in DaVinci.

## 4. Three new DaVinci voice presets (tested in ffmpeg first)

Each preset was copied in ffmpeg, applied to the after-fix voice, set to the same loudness (-16 LUFS), and sent through the audio check. Reports: `tools/audio-check/out/2026-12-01-preset-*/`.

Before the preset: the voice clip is normalized to **-20 LUFS** in Resolve, so the compressor numbers fit every recording.

| | No preset | **A Clear** ⭐ | B Radio | C Bright | (A2 = A + more mud cut) |
|---|---|---|---|---|---|
| AI overall | Good | **Good** | OK | OK | Good |
| Clarity | 8 | **8** | 8 | 7 | 8 |
| Crispness | 6 | **7** | 6 | 5 | 7 |
| Natural voice | 7 | **8** | 8 | 6 | 6 ("hollow") |
| Steady volume | 7 | **8** | 7 | 8 | 8 |
| Pleasant 1 h | 7 | **8** | 6 | 6 | 7 |
| Presence 2–6 kHz | -16.3 | **-10.1** | -10.1 | -10.6 | -9.7 |

The AI ear changes by about ±1 point between runs. A is the best or tied for best on every score, so it wins.

The old presets (A Natural / B Warm / C Deep) cut 4 kHz and the highs and lowered the pitch. Your voice is already a little dull, so they made it duller. All 3 new presets do the opposite: they open up the presence and use **no pitch change**.

### A — Brimlo Clear ⭐ (winner)
Clean, close, natural YouTube voice. Best for every video.
- EQ: high-pass **90 Hz** (steep) · bell **250 Hz −3 dB Q 1.2** (box/mud) · bell **3.5 kHz +3 dB Q 0.9** (clarity) · high shelf **10 kHz +2.5 dB** (air)
- De-esser around 6.5 kHz, medium
- Compressor: threshold **−26 dB**, ratio **3:1**, attack **5 ms**, release **80 ms**, soft knee
- Limiter **−1.5 dB**

### B — Brimlo Radio
Warmer, thicker "radio host" voice, stronger compression.
- EQ: high-pass **75 Hz** · low shelf **120 Hz +2 dB** · bell **300 Hz −2.5 dB Q 1.2** · bell **2.5 kHz +2 dB Q 1.0** · bell **5 kHz +1.5 dB Q 1.2** · high shelf **12 kHz +1.5 dB**
- De-esser light
- Compressor: **−28 dB, 4:1**, attack **3 ms**, release **60 ms**
- Limiter **−1.5 dB**
- AI: "a little boomy". Use only if A ever sounds thin.

### C — Brimlo Bright
Brightest, cuts through loud game sound.
- EQ: high-pass **100 Hz** · bell **200 Hz −2 dB** · bell **400 Hz −2 dB Q 1.4** · bell **4.5 kHz +4 dB Q 0.8** · high shelf **8 kHz +3.5 dB**
- De-esser strong
- Compressor: **−24 dB, 2.5:1**, attack **8 ms**, release **100 ms**
- Limiter **−1.5 dB**
- AI: "dull, boxy" (odd, since the numbers show it is the brightest; maybe the cut low mids made it hollow). Use only for very loud games.

## 5. Built in DaVinci (1 Dec 2026)

Saved as Global Track Presets: **Brimlo Studio A Clear** ⭐, **Brimlo Studio B Radio**, **Brimlo Studio C Bright** (exact values: `playbook/voice-presets.md` §3). Old Brimlo Voice A/B/C deleted. Also added in Resolve: an **expander** for breaths (-45 dB, 1:2) and the chain order EQ → Dynamics → De-Esser. Small differences from the ffmpeg test: B has a 7 kHz shelf instead of 5 kHz bell + 12 kHz shelf (Resolve has only 4 shaping bands).
In Resolve, the compressor worked on the test voice: about 2–3 dB of gain reduction on loud words.

Listen: project "New Project 8" → timelines **Test A Clear / Test B Radio / Test C Bright** (voice normalized to -20 LUFS).

## 6. Next

- Mamunur listens and picks the winner. Write it in `playbook/voice-presets.md` §8.
- After the first real video: run the audio check on the final export.

## 7. Real Resolve export with Brimlo Studio A Clear (1 Dec 2026, 10:28 PM)

File: `/Volumes/WD Black/Videos/da-vinci/audio-test/A Clear test export.mov` (A1 = Brimlo Studio A Clear, Bus 1 = Brimlo Master, Deliver → Normalize to standard: YouTube). Reports: `tools/audio-check/out/2026-12-01-resolve-A-clear/`.

| | ffmpeg test of A | **Real Resolve export** |
|---|---|---|
| AI overall | Good | **Good** |
| Clarity / Crispness / Natural | 8 / 7 / 8 | **8 / 7 / 8** |
| Steady volume / Pleasant 1 h | 8 / 8 | 7 / 8 |
| Presence 2–6 kHz | -10.1 | -11.7 |
| Background noise | — | -64 to -72 dB (OK) |
| **Loudness** | (set to -16 by hand) | **-23.6 LUFS (BAD, target -14)** |
| True peak | — | -0.9 dBFS |

**Tone: the preset works in Resolve the same way as in the test.** The AI gives the same scores.

**Big finding: loudness.** Resolve's "Normalize to standard: YouTube" will not raise a file past the -1 dBTP peak limit. One sharp click at 0:00 peaks at -0.9 dBFS, while the voice body is about 23 dB lower. So normalization stopped at -23.6 LUFS. This is also the likely cause of the old "exports measure about -20 LUFS, not -14" note. Fix: a lower limiter threshold on A1 (or Bus 1) so short peaks are caught before normalization. Not changed yet.

Still from the AI ear: breaths, mouth clicks, one "p" pop, a throat clear → mic to the side, water before recording, cut throat sounds in the edit.

## 8. Loudness fix and re-test (1 Dec 2026, 10:35 PM)

What I found while fixing:
1. **My test file was clipped.** I raised the raw voice +13.5 dB into a 24-bit file, so peaks were cut flat at 0 dBFS. I made a float version (`voice test -20LUFS float.wav`, no clipping) and used it from here on. The OBS recording itself is fine (peak -9.8 dB).
2. **The A Clear chain lets short peaks through.** Render without normalization: -22.2 LUFS, peaks 0 dBFS. The Dynamics limiter (-1.5, and also tried at -11) was too slow for clicks and pops.
3. **Fix:** Fairlight FX Limiter at the end of A1: input +9.5 dB, ceiling -1.5 dBTP, release 50 ms. Saved into **Brimlo Studio A Clear** (Update).
4. **Tool bug fixed:** `check.py` turned stereo into mono with `-ac 1`, which adds +3 dB when both channels are the same. That gave false "Clipping" and levels 3 dB too high on every DaVinci export (and on OBS tracks). It now averages the channels. Numbers from earlier in this report (sections 1, 3, 7) are about 3 dB too high on level/noise readings. The tone shares and AI scores are not affected.

| Export | Loudness | True peak | Clipping (fixed tool) | AI overall | Clarity / Crisp / Natural / Steady / Pleasant |
|---|---|---|---|---|---|
| v1 (A Clear, old) | -23.6 LUFS ❌ | -0.9 | — | Good | 8 / 7 / 8 / 7 / 8 |
| **v3 (A Clear + FX limiter)** | **-14.3 LUFS ✅** | **-1.2 dBTP ✅** | **0 ✅** | **Good** | **8 / 7 / 9 / 7 / 7** |

Reports: `tools/audio-check/out/2026-12-01-resolve-A-clear-v2-fixed/`. Files: `/Volumes/WD Black/Videos/da-vinci/audio-test/` (v1, v2, diag renders, final `FINAL - A Clear best (listen to this).mov`).

Left (not settings): breaths, "p" pops, sharp "s" on some words, a sigh/throat clear. The background noise reading between words is -58 to -70 dB: higher than before because the limiter adds +9.5 dB, but still quiet, and the game sound covers it in a real video.
