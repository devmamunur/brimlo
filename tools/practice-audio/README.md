# Practice audio (English practice audiobooks)

Makes two English practice audiobooks for Mamunur from [script.md](script.md), a casual American spoken version of [playbook/phrase-bank-practice.md](../../playbook/phrase-bank-practice.md). Made 2 Dec 2026. Plan and reasons: [playbook/phrase-bank-audio-plan.md](../../playbook/phrase-bank-audio-plan.md).

| Book | Each gamer line | Use |
|---|---|---|
| **A-learn** | slow (80%) → pause → normal → pause → normal → pause (`-5` lines: 5×) | Learn new lines, copy the accent |
| **B-practice** | normal → pause | Fast review |

The pause (1.5 × the line + 1 s) is for saying the line out loud. Teacher lines (`T:`) play once.

**Voices:** ElevenLabs v4 on OpenRouter, gamer **Liam**, teacher **Jessica** (picked by Mamunur, 2 Dec 2026, after a test of 7 voices on Gemini, ElevenLabs and Microsoft). Change them in `make.py` → `DEFAULT_VOICES`, or with a `voices.json` next to it.

## Use it

```bash
python3 -I tools/practice-audio/make.py build                 # all sections, both books + .m4b
python3 -I tools/practice-audio/make.py build --section 3     # one section
python3 -I tools/practice-audio/make.py check --section 3     # AI ear: is every line said right?
```

Output in `tools/practice-audio/out/` (not in git): `A-learn/NN-name.mp3`, `B-practice/NN-name.mp3`, and `A-learn-full.m4b` / `B-practice-full.m4b` (one file with chapters, for Apple Books).

**Change a line:** edit `script.md`, run `build` again. Clips are cached by their text, so only changed lines cost money.

**Failures:** each clip is tried up to 5 times (waits 6–48 s between tries; timeouts, network errors, server errors and broken or empty audio all count). A section with failed clips gets one more round after 60 s. If it still fails, the error names the lines. Run `build` again: finished clips are cached, so only the failed ones are made again. Bad key, no credits or a bad request (HTTP 400–403) stop right away, because a retry would not help.

**Cost:** ElevenLabs v4 ≈ $0.08 per 1,000 characters. The full script (~15K characters) ≈ $1.20 the first time.

Needs `OPENROUTER_API_KEY` in the repo's `.env`, and ffmpeg. Python standard library only.

## Caption videos (A-learn and B-practice)

`video.py --book A|B` turns `out/A-learn-full.mp3` / `out/B-practice-full.mp3` into `out/A-learn-video.mp4` / `out/B-practice-video.mp4`. In book A the bottom line also counts the repeats (`LISTEN · SLOW · 1/3`, `2/3`, `3/3`; the greeting is `1/5`…). The videos are (1080p, one calm navy-slate background; approved by Mamunur from a 1-minute test, 2 Dec 2026):

- Center, 3 lines: **English** (the word being said is gold, said = white, coming = gray) · **pronunciation** (teal, STRESSED part in capitals, the matching chunk is gold too) · **Bangla meaning**.
- Bottom: `● TEACHER` / `● LISTEN` while the voice talks, `● YOUR TURN · SAY IT OUT LOUD` + a shrinking gold bar in the pause. Top: section name.
- Pronunciation + Bangla live in [captions.tsv](captions.tsv) (one row per line, text exactly as in `script.md`; the pronunciation needs one chunk per word so the marker can follow it).
- Word times: faster-whisper `small.en` on each clip (cached in `out/words/`).

```bash
uv run --project tools/practice-audio python tools/practice-audio/video.py --book B        # full video (A or B)
uv run --project tools/practice-audio python tools/practice-audio/video.py --duration 60 --out tools/practice-audio/out/video-test/test.mp4
```

After changing `script.md`: rebuild the audio (`make.py build`), add the new lines to `captions.tsv`, then run `video.py`.

## Notes

- **Gemini TTS:** put the style text in the `instructions` field, never inside `input`. Inside `input`, Gemini reads it out loud (tested 2 Dec 2026). ElevenLabs takes no style text: the voice sets the style.
- Asking a model to speak slowly barely works, so the slow version is the normal clip at 80% speed (ffmpeg `atempo`, same pitch).
