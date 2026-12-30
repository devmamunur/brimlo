# Audio setup — OBS + DaVinci Resolve (voice presets)

Set up and checked: Sat 24 Oct 2026.
Goal: a calm, warm voice that is easy to listen to for 90 minutes, steady volume, YouTube-ready loudness.
Signal flow: **OBS (record) → Resolve A1 track (voice presets) → Bus 1 (master limiter) → Deliver (YouTube loudness)**.

---

## 1. Every new video — quick steps

**Before recording (OBS):**
1. Turn on **Do Not Disturb** (Control Center → Focus). Close Telegram, WhatsApp, browser. (OBS records *all* Mac sound on the Game track.)
2. Sit one hand (10–15 cm) from the mic. Turn the mic a little to the side and talk past it (stops "p" pops).
3. Record 20 seconds, talk normally, play it back. Voice bar mostly **yellow**, never **red**.

**In Resolve — order for every video:** normalize **first**, on the timeline you will really edit, **then** cut. (Cut pieces keep the gain. With `/edit-video`, normalize on the new rough-cut timeline, because a newly built timeline starts without it.)

1. **Edit page** (Normalize Audio Levels is only on the Edit page, not Fairlight). Select **only the voice on A1**: **Option-click** the A1 clip, or turn off **Linked Selection** (chain icon in the Edit toolbar, Cmd+Shift+L) and turn it back on after. Only the A1 clip(s) should have the red outline — not the video, not A2 (game). Right-click → **Normalize Audio Levels**. The presets were tuned for a -20 LUFS voice. Fill the window like this:

   | Field in the window | Set to | Why |
   |---|---|---|
   | Normalization Mode | **ITU-R BS.1770-4** | Loudness the way ears hear it (LUFS). Other choices: Sample Peak Program, True Peak, EBU R128 — don't use them here. |
   | Target Level | **0.0** dBTP (default is -2.0) | This is a peak limit. At -2.0 the short clicks/"p" peaks can stop Resolve before the voice reaches -20. The A Clear limiter catches the peaks later. |
   | Target Loudness | **-20** LKFS (default is -23) | LKFS = LUFS (same thing). This is the "-20 LUFS". |
   | Set Level | **Relative** | All selected pieces get the same gain, so the volume stays even between cuts. "Independent" changes each piece on its own — don't use it. |

   Then **Normalize**. Check: click one voice clip → Inspector → **Volume** should go up about **+10 to +13 dB** (raw OBS voice is about -33 LUFS, measured 1 Dec 2026). Only about +3 dB = the peak limit stopped it → check Target Level is 0.0. (Not yet checked if Resolve really uses Target Level as a cap in this mode — confirm on the next video.)
2. **Fairlight page** → top menu **Fairlight → Presets Library…** → filter **Global Track Presets** → click **Brimlo Studio A Clear** ⭐ → click **Audio 1** (white border) → **Apply**.
3. Filter by **Global Bus Presets** → click **Brimlo Master Loud** (5 Dec 2026; makes the export reach -14 LUFS) → click **Bus 1** → **Apply**.
4. Check track **A2** (game) is **not muted** (the **M** button must be grey).
5. Now edit and cut (Edit page).
6. Deliver page → render preset **Brimlo YouTube** → check video settings → Audio tab → **Normalize Audio ✓, Standard = YouTube** (it jumps back to "Sample Peak Program" when you untick and tick it) → render.

Do **not** turn on Leveler / Pitch / EQ in the Inspector for the clip. Everything lives on the A1 track.

---

## 2. All saved presets in Resolve (new set: Tue 1 Dec 2026)

| Preset | Type (where) | Use |
|---|---|---|
| **Brimlo Studio A Clear** ⭐ | Global Track Preset | **Recommended.** Clean, close, natural YouTube voice. Every video. |
| **Brimlo Studio A2 Warm** | Global Track Preset | Warmer, a bit deeper copy of A Clear (more chest, no pitch). Ranked #1 in the 5 Dec 2026 test. |
| **Brimlo Studio A5 Grown Up** (test) | Global Track Preset | Made Tue 15 Dec 2026: more bass, warmer top, pitch -50 cents for a mid-age man voice. Mamunur tests by ear. |
| **new test** (Mamunur's) | Global Track Preset | His hand test of A2 Warm, 15 Dec 2026: Band 2 +5.0, Band 4 -2.1, Band 5 -1.0. |
| **Brimlo Master Loud** | Global Bus Preset | Bus 1 limiter (+4 dB in, -1.5 dBTP) so the export reaches -14 LUFS. Use with every video. |
| **Brimlo Master** | Global Bus Preset | Whole Bus 1 setup = master limiter |
| **Brimlo YouTube** | Render preset (Deliver page) | Export with YouTube loudness |
| **Brimlo YouTube Shorts** | Render preset (Deliver page) | Same as Brimlo YouTube but **1080×1920** |

**Kept: only A Clear and A2 Warm (Mamunur, Sat 5 Dec 2026).** A3 Deep, A4 Night Radio, B Radio and C Bright were removed ("not that impressive"); backup of all preset files: `~/Documents/Resolve-backup-2026-12-05-presets/`. Test report: [research/reports/2026-12-05-voice-presets](../research/reports/2026-12-05-voice-presets/README.md).

**Made Sat 5 Dec 2026 (Mamunur asked for a deeper, grown-up, soothing voice):** three clones of A Clear (same expander, compressor, de-esser and FX limiter; only EQ and pitch change). Test them and pick by ear.

| Preset | Band 1 HPF | Band 2 (chest) | Band 3 (mud) | Band 4 (presence) | Band 5 shelf | Pitch | Compressor |
|---|---|---|---|---|---|---|---|
| **Brimlo Studio A2 Warm** | 80 Hz | bell 120 Hz **+2.5**, Q 0.9 | bell 300 Hz **-3**, Q 1.2 | 3 kHz +2 | 10 kHz +1.5 | none | same as A |
| **Brimlo Studio A3 Deep** | 75 Hz | bell 110 Hz **+3.5**, Q 0.9 | bell 300 Hz -3.5, Q 1.2 | 2.8 kHz +1.5 | 9 kHz +1 | **-40 cents** | same as A |
| **Brimlo Studio A4 Night Radio** | 70 Hz | bell 120 Hz **+4.5**, Q 0.8 | bell 320 Hz -4, Q 1.4 | 2.5 kHz +1.5 | 8 kHz +0.5 | **-80 cents** | threshold -28, release 100 |
| **Brimlo Studio A5 Grown Up** (15 Dec 2026, made from the A3 Deep backup file) | **70 Hz** | bell 110 Hz **+4.5**, Q 0.9 | bell 300 Hz **-4**, Q 1.2 | 2.8 kHz **+1** | **8 kHz -1** | **-50 cents** | same as A |
| **Brimlo Master Loud** (Global **Bus** Preset) | Bus 1: Fairlight FX Limiter, input **+4 dB**, ceiling **-1.5 dBTP**, release 50 ms | | | | | | |

- Test (simulation in ffmpeg, same 80 s clip, loudness matched): bass/"body" rises A -4.5 → A2 -3.1 → A3 -2.7 → A4 -2.2 dB; clarity drops a little in A4. Gemini (blind, 2 runs + solo) was **not reliable** on small tone differences (mixed up which clip had pitch). Both blind runs agreed only on one thing: **A4 at -80 cents sounds fake/boomy** → try A2 and A3 first; if A4 stays fake, lower its pitch to -50/-60 cents and Band 2 to +3.5.
- **Why exports were quiet (-17.8 LUFS, Mailed It):** the true peak was exactly -1.0 dBTP, so Deliver's YouTube normalization could not lift the file. Fix: apply **Brimlo Master Loud** to Bus 1 (instead of Brimlo Master). Checked with a real Resolve render (Mailed It timeline, 3 min, A Clear + Brimlo Master Loud, Sat 5 Dec 2026): **-14.0 LUFS, -1.2 dBTP**. The bus limiter works for every track preset (A, A2, A3, A4).
- No "auto-tune" for speech: Resolve free has no pitch correction, and pitch correction on talking sounds robotic.

The old presets (Brimlo Voice A Natural / B Warm / C Deep, 24 Oct 2026) were **deleted on 1 Dec 2026**. They cut the highs and lowered the pitch, which made an already dull voice duller. The new set has **no pitch change** and **no AI Dialogue Leveler**.
How they were chosen: [research/reports/2026-12-01-audio-check](../research/reports/2026-12-01-audio-check/README.md) (tested with the audio-check tool before building).

---

## 3. What is inside the presets (A1 track)

Order on the track: **EQ → Dynamics → Effects (De-Esser)** (mixer "Order" = EQ DY FX).

**Same in all 3:**
- Expander: threshold **-45 dB**, range ~10 dB, ratio **1:2.0**, attack 1.4 ms, release **200 ms** (softens breaths between words).
- Limiter: **-1.5 dB**.
- De-Esser (Fairlight FX → Restoration): **6.5 kHz**, reaction Medium.

**A Clear only (added 1 Dec 2026 after the export test): Fairlight FX → Dynamics → Limiter** in effect slot 2 (after the De-Esser): input level **+9.5 dB**, ceiling **-1.5 dBTP**, release **50 ms**. Why: the built-in Dynamics limiter is too slow for short clicks and "p" pops. They reached 0 dBFS while the voice was at -22 LUFS, so Deliver's YouTube normalization could not lift the file (it never goes past -1 dBTP) and exports came out at -20 to -24 LUFS. With this limiter: export **-14.3 LUFS, -1.2 dBTP**, AI ear "Good", natural voice 9/10. B Radio and C Bright do **not** have it yet.

| | A Clear ⭐ | B Radio | C Bright |
|---|---|---|---|
| Band 1 high-pass (24 dB/oct) | **90 Hz** | 75 Hz | 100 Hz |
| Band 2 | bell 250 Hz **-3 dB**, Q 1.2 | low shelf 120 Hz **+2 dB**, Q 0.8 | bell 200 Hz -2 dB, Q 1.0 |
| Band 3 | **off** | bell 300 Hz -2.5 dB, Q 1.2 | bell 400 Hz -2 dB, Q 1.4 |
| Band 4 | bell **3.5 kHz +3 dB**, Q 0.9 | bell 2.5 kHz +2 dB, Q 1.0 | bell 4.5 kHz +4 dB, Q 0.8 |
| Band 5 (high shelf) | **10 kHz +2.5 dB** | 7 kHz +2 dB | 8 kHz +3.5 dB |
| Compressor | -26 dB, **3:1**, knee 30, attack 5 ms, release 80 ms | -28 dB, **4:1**, attack 3 ms, release 60 ms | -24 dB, **2.5:1**, attack 8 ms, release 100 ms |
| Make-up | +2 dB | +3 dB | 0 dB |
| De-Esser amount | 50 % | 40 % | 60 % |

Test copies in the project "New Project 8" (timelines Test A Clear / Test B Radio / Test C Bright, voice clip on `/Volumes/WD Black/Videos/da-vinci/audio-test/`).

---

## 4. Bus 1 and export

- **Bus 1:** limiter -1.5 dB (preset "Brimlo Master"). Bus volume 0 dB. Stops overload.
- **Deliver → "Brimlo YouTube":** Audio → Audio Normalization ✓ → Normalize to standard → Standard **YouTube** (-14 LUFS, -1 dBTP).

---

## 5. How to check it is working (Fairlight mixer, column A1)

| Look at | Should be |
|---|---|
| Track FX row | "Dial Lev" in **yellow** (A2's grey is correct) |
| Effects row | "Pitch" |
| Effects In row | "In" in **yellow** |
| Timeline A1 name | small "fx" |

- Exact numbers: double-click "Pitch" in the Effects row; double-click the EQ or Dynamics graph; click "Audio 1" at the bottom of the strip → Inspector shows the leveler.
- Hear it: while playing, click "In" or "Dial Lev" off (grey) and on (yellow). Leave both **yellow** after.
- If the leveler makes no difference, it may need Resolve Studio. Then make the compressor stronger instead.

---

## 6. OBS setup (checked 24 Oct 2026)

| Area | Setting |
|---|---|
| Output mode | **Advanced** (Simple mode records only one mixed audio track) |
| Recording path | `~/Movies/OBS` on the Mac's internal SSD (5 Dec 2026; was `/Volumes/WD Black/Videos/obs` — the external SSD sometimes disconnects and breaks the recording) |
| Format | Hybrid MOV |
| Video encoder | Apple VT **HEVC** Hardware, CBR **10000 Kbps**, keyframe 2 s, **30 fps** (30 fps since 5 Dec 2026; was 60). Old setting if the test fails: Apple VT H.264 Hardware, CBR 12000 Kbps. See [recording-and-editing.md](recording-and-editing.md). |
| Recording audio tracks | **1 + 2** on. Names: 1 = **Voice**, 2 = **Game** |
| Recording audio encoder | **FFmpeg ALAC (24-bit)**, lossless (set Thu 24 Dec 2026; was FFmpeg PCM 24-bit from 1 Dec 2026). ~1 GB per hour instead of 2.1; the voice track is bit-identical in a 10-minute test. ⚠ Not tested in DaVinci yet. Back to PCM: `basic.ini.bak-pcm-2026-12-24` in the OBS profile folder. |
| Video | 1920×1080 canvas and output, **30 fps** (5 Dec 2026) |
| Audio | 48 kHz, stereo. Global audio devices disabled (sources used instead) |
| Advanced | NV12, Rec.709, Limited (standard) |
| Mic "Audio Input Capture" (FIFINE AmpliGame AM8, USB) | Track 1 only, **Mono**, fader **0 dB** (was -5 until 1 Dec 2026) |
| Mic filters | Noise Suppression (**RNNoise**) → **Noise Gate** → **Limiter -3 dB** (release 60 ms) |
| Noise Gate (changed Fri 11 Dec 2026, after the gain went up) | Close **-48 dB** · Open **-40 dB** (was -52/-44 from 1 Dec) · Attack **5 ms** · Hold 250 ms · Release **250 ms**. The old -41/-31 opened at the normal talking level and cut word starts and soft endings (audio check, 1 Dec). Breaths come through → raise both by 3 dB. |
| Mic gain knob (AM8) | About **70%** (11 Dec 2026; was ~45%), mouth **1–2 inches** from the top foam end. Raw voice now **-30 LUFS** (was -41) |
| Road noise test (Fri 11 Dec 2026) | Knob ~45%: raw voice only **-41 LUFS**, room/road noise **-58 to -66 dB** (car spikes to -40). OBS gate made the silent parts **fully silent**, so horns/breaths are heard **only while talking**, made loud by Resolve Normalize (+21 dB). The **Mac input volume does nothing** for the AM8 (44% → 75% = no change): gain is the knob only. Fix: knob up to ~70% + mouth **2–3 inches** from the top foam end (dynamic mic: closer = voice louder, road the same). Goal: raw voice about **-30 LUFS** (Normalize adds ≤ +10 dB). After raising the gain, re-test the gate (open/close move up by the same dB). **Result (same night):** knob ~70% + mic 1–1.5 inches → raw voice **-30 LUFS**, road ~-55 dB, gate -48/-40: silence stays fully silent, no words cut (Whisper read every word). Normalize now adds only ~+10 dB. |
| Horns while talking (tested Sun 13 Dec 2026) | The gate keeps silence clean; horns get in only **while talking** (gate open). DeepFilterNet (free AI cleaner; test tool deleted 13 Dec) was tested on the 12 Dec recording, once and twice: Mamunur could **still hear the noise** → not used. Already done (Mamunur, 13 Dec): mic back toward window/door, window + door closed and sealed. Left to try: mouth ~1 inch + knob ~60% (voice same, road lower), soft things in the room (blanket/curtain on the wall behind the mic), game sound a little louder under the voice in Resolve to hide small horns. Optional small gate step: close -46 / open -38, hold 200 ms. |
| Old recordings (before the gate) | Resolve → Fairlight → Mixer → A1 **Dynamics** → Expander/Gate on, Gate mode, threshold about **-40 dB** |
| Game "macOS Audio Capture" | Desktop Audio Capture (all Mac sound), Track 2 only, fader -10 dB, no filters |
| Screen "Left Display Full" | No audio tracks |

In Resolve: **A1 = Voice, A2 = Game.**

**Do not add EQ, pitch or compressor in OBS.** OBS bakes them into the file and you cannot undo it. Tone work happens in Resolve.

Optional: OBS → Profile → Rename the profile from "Untitled" to "Brimlo", then Profile → Export to keep a backup.

---

## 7. Voice target and free tips

Brimlo videos are long and relaxing ("You rest. I'll keep going."). The voice must be easy on the ears, warm and close, steady in volume, and still sound like you. A voice that sounds fake is worse than a slightly young one.

EQ and pitch change **tone**, not **accent**. The biggest free wins:
- One hand from the mic (closer = warmer, deeper).
- Talk slower and a little softer. Short sentences. Small pauses.
- Smile a little when you talk.

**If something sounds wrong:**
- Fake / robotic → less pitch: C → B → A.
- Boomy / muddy → lower Band 2 gain by 1 dB.
- "S" sounds hurt → lower Band 5 gain by 1 dB.
- Voice hard to hear over the game → lower the A2 fader, not more EQ.
- Change one thing at a time. To keep a change: Presets Library → Global Track Presets → Save New → **Create New** (never "Update" by mistake).

---

## 8. Open items

- [ ] Mamunur listens to A / B / C in "New Project 8" and picks the winner (my pick: **A Clear**).
- [ ] After the first real video with A: run `tools/audio-check/run.sh` on the final export (mode final).
- [x] "Mamun-Voice" track preset deleted (1 Dec 2026, Mamunur asked). Resolve now has only the 3 Brimlo Studio presets.
- [ ] Optional: make a "Brimlo Template" project so nothing needs to be applied per video.

**Winner preset:** _______________  (date: __________)

## Where the presets live (backup before a Resolve update)

- Fairlight presets (Brimlo Studio A/B/C, Brimlo Master, Brimlo Voice Calm, Brimlo Master Safety): `~/Library/Preferences/Blackmagic Design/DaVinci Resolve/Fairlight/Presets/`
- Projects + the "Brimlo YouTube" render preset: `~/Library/Application Support/Blackmagic Design/DaVinci Resolve/Resolve Project Library/`
- Before any Resolve update, copy **both** folders. Last backup: `~/Documents/Resolve-backup-2026-12-03/` (before the 21.1.1 → 21.2.1 update, Thu 3 Dec 2026; all presets were kept).
