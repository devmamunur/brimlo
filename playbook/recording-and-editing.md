# Recording and editing

Goal: one finished video in one day (record 3–4 h → edit 2 h → package 1 h).

## OBS setup (once)

Full, checked OBS + Resolve audio setup: **[voice-presets.md](voice-presets.md)** (24 Oct 2026). Short version:

1. **Output mode: Advanced. Recording format: Hybrid MOV.** Recording path on the **Mac's internal SSD**: `~/Movies/OBS` (Mamunur, 5 Dec 2026: the external SSD sometimes disconnects and breaks the recording, so OBS never records to it). ~10 GB per 90 min (Mailed It raw), so delete or move old raw files after the video is published.
2. **Settings → Hotkeys → "Add Chapter Marker"** → choose a key you can press easily (e.g. F9).
3. **Audio:** mic on **Track 1 (Voice)** only, game on **Track 2 (Game)** only. Mic filters: RNNoise → Limiter -3 dB. No EQ/pitch/compressor in OBS.
4. Video: 1920×1080, **30 fps** (Mamunur, 5 Dec 2026), **Apple VT HEVC (H.265)** hardware encoder, CBR **6000 Kbps** (from Thu 24 Dec 2026, Mamunur wants smaller files; before 10000), keyframe 2 s, profile main. Size: ~3.7 GB per hour (video 2.7 + lossless ALAC sound ~1, estimate); before ~6.6 GB. Test on the Peel These Walls raw (3 clips × 20 s): SSIM 0.983–0.998 against the 10000 file. Old setting: `recordEncoder.json.bak-10000-2026-12-24` in the OBS profile folder. At 10000 a 94-min recording was ~10 GB (Mailed It raw, 4 Dec 2026). If a recording ever looks blocky, go back to Apple VT H.264, 12000 Kbps.
   - Why: the **bitrate** sets the file size, not the fps. 30 fps at 12000 Kbps gives about the same file size. Seabun (60 fps, H.264 12000 Kbps) was ~16 GB raw. Why 10000 and not 8000: the video is compressed 3 times (OBS → Resolve export → YouTube), and OBS forum users advise more data for recordings you edit than for streams. HEVC 10000 should look better than the old H.264 12000 and be ~1/6 smaller (estimate). **30 fps since 5 Dec 2026** (Mamunur): chore games are calm, 30 fps looks fine and is lighter for the Mac. (Before: 60 fps for fast survivor-likes; YouTube plays 1080p60 at a higher bitrate — only worth it for fast games.)
5. Sources: macOS Screen Capture (game window) for Mac games; for CrossOver games, capture the window or the display.
6. Test once: record 2 minutes, press the marker, check in DaVinci that the marker is in the right place (one user saw markers ~65 s late).
7. **Stop recording cleanly.** If OBS crashes, markers are lost.

## Before EVERY recording (2 minutes) — added 18 Nov 2026

Why: on Tue 17 Nov 2026 at 22:51 the display went to sleep (Mac display sleep = 30 min). macOS stopped both OBS captures: the screen and **macOS Audio Capture** (game sound). They do not come back by themselves. We lost one recording with only the wallpaper and one with no game sound (Night of the Idle Horde, 18 Nov).

1. Open OBS and the game.
2. Run: `python3 tools/obs-check/check.py`. It checks the OBS log and **keeps the display awake for 5 hours**. If it says "lost its capture", quit OBS (Cmd+Q) and open it again.
3. Play the game: the **macOS Audio Capture** bar must move in the Audio Mixer.
4. Record 10 seconds with game sound playing, stop, then run: `python3 tools/obs-check/check.py --last`. You need two ✅ (voice + game sound).
5. Record for real. After it ends, run `--last` again to check the full file before you edit.
6. Done recording for the day: run `python3 tools/obs-check/check.py --stop`. Without this, the display stays on for the full 5 hours, even after you choose Sleep (you only see the lock screen).

If the display sleeps anyway, or you change monitors: **quit and reopen OBS**. Re-selecting the display brings back the video only, not the game sound.

## SSD folders

```
Brimlo/
  01-Raw/          OBS recordings
  02-Projects/     DaVinci / CapCut projects
  03-Exports/      final videos
  04-Thumbnails/   Canva exports + screenshots
```

Storage: ~5.4 GB per recorded hour at H.264 12000 Kbps (~4.5 GB/h at HEVC 10000 Kbps, estimate) → ~60–70 GB per week. The 1 TB SSD holds ~15 weeks of raw files at 4 videos a week. **Delete raw files 1–4 weeks after a video is live**; keep the export.

## While recording

- Press the **marker** at every milestone (new upgrade type, prestige, big number, funny moment, mistake).
- Take a **screenshot** at the start (tiny) and at the biggest moment (huge) for the thumbnail.
- Voice break every hour. Water nearby.
- If a sentence goes wrong: pause 2 s, say it again.

## Light edit (DaVinci Resolve free) — ~2 hours

New to Resolve? Watch the short video list in [learn-davinci.md](learn-davinci.md) first (~50 min, only what we need).

1. Import. Markers appear on the clip.
2. **Cut the first 2 minutes hard** (see "The start: Reason → Goal → Go" in [hooks-and-scripts.md](hooks-and-scripts.md)). Remove every title/settings menu, language screen, story text, store page and "what is this?" tour before the first real action. The video must start on gameplay plus your reason line.
3. **Cut:** loading screens, settings/pause menus, mistakes (retakes: keep the last take), stuck loops, and **every silence longer than ~3 seconds**, in the whole video. Winners have no gaps; our videos had 9–20 gaps each (28 Oct review). You don't need to talk faster. Just remove the quiet parts. **Keep the upgrade/shop menus and every upgrade you buy** (Mamunur, 30 Nov 2026): viewers who play the game want to see what you upgrade and when.
4. **Speed up the grind and idle waits** 4x–16x and add a small "x8" label. Say "Let me skip ahead a bit" live before it. Never leave minutes of silent waiting (monetization risk).
5. **Cold open (optional, usually skip):** none of the 50 videos in the 5-minute study use one (19 Nov 2026). If you want something, use `/hook` mode A (a ~2 s gold text pop over your goal line). Max 10 s, gameplay right after.
6. Audio: Fairlight → Presets Library → apply **Brimlo Voice B Warm** to Audio 1 and **Brimlo Master** to Bus 1 (see [voice-presets.md](voice-presets.md)). Check A2 (game) is not muted. Voice clear over game sound (lower the game track if needed).
7. Write chapters from your markers.
8. **First 2 minutes check before export:** watch 0:00–2:00 once. ✅ Reason → goal in the first ~10 s, said once. ✅ The first real action is by 0:05. ✅ No menu, no store page, no tour. ✅ First upgrade before ~1:30. ✅ No subscribe line before 5:00. If any check fails, cut more.
9. Export: render preset **Brimlo YouTube** (YouTube loudness -14 LUFS): QuickTime, **H.265, Quality "Restrict to" 12000 Kb/s**, hardware acceleration on (updated Mon 9 Nov 2026; before it was H.264 "Automatic" = ~24 Mbps, 16 GB for 89 min, bigger file with no extra quality). ~8.5 GB for 79 min. **Before you render, check the timeline frame rate matches the recording** (Deliver → Frame rate line). Wait, They Can Climb?! was recorded at 30 fps but "New Project 6" timeline is 24 fps.


Silence removal: one source says Resolve 20.2+/21 free has *Clip → Audio Operations → Ripple Delete Silence* — check your version. Run it on the voice track (Audio 1) so it finds the gaps in your talking, then watch the result for jumpy cuts in the middle of a big moment. If it is not in your version, cut gaps by hand with the blade tool (B). CapCut's auto silence removal is mostly a paid feature.

**After 7 days, check:** Studio → video → Engagement → hover the retention curve at 1:00. Before the new rules it was 17–45%; the target is **60%+**.

## Length guide

- **No fixed length** (Mamunur, 22 Dec 2026; was 40–70 min). Keep every good part, cut the boring parts. Stop when the game's main goal is done. **Never stretch.**
- The length is whatever is left **after** the cuts above. Do not keep quiet parts just to reach a length. A busy 50 min video is better than a 90 min video with gaps.
- From 9 Nov: the Saturday session makes **two** 60–90 min videos on **two different games**.

## Upload

- Big files can take hours on slow internet → start in the evening, let it run overnight.
- Publish **as soon as the video is ready in the morning, ~7–10 AM Dhaka** (= ~8–11 PM ET the evening before; from Sat 19 Dec 2026). Not ready by ~10:15 AM → schedule the next morning ~7–9 AM.
- **Record 4–7 AM on weekdays** (quiet roads). Daytime weekend recordings have horns: clean the voice track with MossFormer2 (`tools/denoise/mf_full.py`) and swap it into Resolve.
- After it is live: fix the English subtitles in Studio (see [upload-checklist.md](upload-checklist.md) → "After it's live").
