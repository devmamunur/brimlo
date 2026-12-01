# Audio check (sound quality of a video)

Checks how a Brimlo video **sounds**, not what is said. Made 1 Dec 2026.

It takes **3 clips of 2 minutes** (start, middle, end = 6 minutes) and does two things:

1. **Numbers (local, free, no AI model):** ffmpeg + numpy measure loudness, peaks, clipping, background noise, choppy cuts from the noise gate, tone (bass / mud / clarity / "s" sounds), top frequency (muffled?), electric hum, and voice vs game balance. Plus one spectrogram picture per clip. Takes ~10 seconds.
2. **AI ear (OpenRouter):** sends the same 6 minutes as MP3 to Gemini on OpenRouter. It listens like a person and gives an **overall grade (Poor / OK / Good / Professional)**, scores (clarity, crispness, natural voice / robotic, noise, steady volume, balance), problems with times, and the top 3 fixes. Accent and grammar are **not** judged. Cost: a few cents per check (guess: 6 min ≈ 12K audio tokens).

Claude reads both and tells Mamunur what to change in OBS / DaVinci ([voice-presets.md](../../playbook/voice-presets.md)).

## Use it

Tell Claude: *"check my audio: /Volumes/WD Black/Videos/da-vinci/Game.mov"*. Or run it:

```bash
tools/audio-check/run.sh "/Volumes/WD Black/Videos/da-vinci/Game.mov" --name 2026-12-01-game
```

- **Final export** (1 audio track) → checks what viewers hear (target -14 LUFS, true peak ≤ -1).
- **Raw OBS recording** (2 tracks) → checks Track 1 voice alone + voice vs game balance. Best for finding the cause of a voice problem (mic, RNNoise, noise gate).

Options: `--no-ai` (numbers only) · `--model <OpenRouter id>` (default `~google/gemini-pro-latest`) · `--clip 120` (seconds per clip) · `--mode raw|final`.

**API key:** put this line in the repo's `.env` (not in git): `OPENROUTER_API_KEY=sk-or-...`. Without it the numbers still work.

## What you get

In `tools/audio-check/out/<name>/` (not in git): `report.md` (OK / WARN / BAD table per clip), `report.json`, `spec-start|middle|end.png`, `ai-listen.md`.

The thresholds are **rules of thumb (guesses)**. The AI ear can be wrong too. If both say the same thing, trust it. Your own ears decide in the end.
