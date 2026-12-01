#!/usr/bin/env python3
"""Brimlo audio check (made 1 Dec 2026).

Takes 3 clips of 2 minutes (start, middle, end) from a video and measures the sound:
loudness, peaks, noise, choppy cuts (noise gate), tone (spectrum), hum, voice vs game
balance (all local: ffmpeg + numpy, no AI model). Then an AI "ear" on OpenRouter
(Gemini) listens to the same 3 clips and says how the voice sounds to a person.
Writes report.md + report.json + ai-listen.md + spectrogram pictures for Claude to read.

Usage:
  tools/audio-check/run.sh "<video>" [--name <video-file-name>] [--clip 120] [--mode auto|raw|final]
                                     [--no-ai] [--model <openrouter model id>]
Needs OPENROUTER_API_KEY in the environment or in the repo's .env (only for the AI part).

raw   = OBS recording with 2+ audio tracks (Track 1 voice, Track 2 game)
final = DaVinci export (one mixed track, what viewers hear)
"""
import argparse
import json
import os
import re
import subprocess
import sys
import base64
import urllib.error
import urllib.request

import numpy as np

DIR = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(DIR))
AI_MODEL = "~google/gemini-pro-latest"  # OpenRouter: Gemini can listen to audio

SR = 48000
FRAME = SR // 100          # 10 ms frames
ACTIVE_DB = -45.0          # frame louder than this = sound (voice or game)
DIGITAL_SILENT_DB = -80.0  # frame quieter than this = gate closed / nothing
OK, WARN, BAD, INFO = "OK", "WARN", "BAD", "INFO"


# ---------- ffmpeg helpers ----------

def probe(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration:stream=codec_type,channels",
                          "-of", "json", path], capture_output=True, text=True, check=True).stdout
    d = json.loads(out)
    audio = [s for s in d["streams"] if s.get("codec_type") == "audio"]
    return float(d["format"]["duration"]), len(audio)


def read_audio(path, track, start, dur, sr=SR):
    """Mono float32 samples of one audio track: the AVERAGE of its channels.
    (ffmpeg's "-ac 1" adds about +3 dB when both channels are the same, as in every DaVinci export,
    which gave false "Clipping" and levels 3 dB too high. Fixed 1 Dec 2026.)"""
    r = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-ss", f"{start:.2f}", "-t", f"{dur:.2f}", "-i", path,
                        "-map", f"0:a:{track}", "-ar", str(sr), "-f", "f32le", "-"],
                       capture_output=True, check=True)
    x = np.frombuffer(r.stdout, dtype=np.float32)
    ch = channels(path, track)
    if ch > 1:
        x = x[: len(x) // ch * ch].reshape(-1, ch).mean(axis=1)
    return x.copy()


def channels(path, track):
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", f"a:{track}", "-show_entries", "stream=channels",
                          "-of", "csv=p=0", path], capture_output=True, text=True, check=True).stdout.strip()
    return int(out.splitlines()[0]) if out else 1


def ebur128(path, track, start, dur):
    r = subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-ss", f"{start:.2f}", "-t", f"{dur:.2f}", "-i", path,
                        "-map", f"0:a:{track}", "-af", "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True)
    summary = r.stderr[r.stderr.rfind("Summary:"):]
    def num(pat):
        m = re.search(pat, summary)
        return float(m.group(1)) if m else None
    return {"lufs": num(r"I:\s+(-?[\d.]+) LUFS"), "lra": num(r"LRA:\s+(-?[\d.]+) LU"),
            "true_peak": num(r"Peak:\s+(-?[\d.]+|-inf) dBFS")}


def spectrogram(path, track, start, dur, png, width=1600):
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-ss", f"{start:.2f}", "-t", f"{dur:.2f}", "-i", path,
                    "-filter_complex", f"[0:a:{track}]aformat=channel_layouts=mono,"
                    f"showspectrumpic=s={width}x500:legend=1:stop=16000:drange=100", png], check=True)


# ---------- measurements ----------

def frame_db(x):
    n = len(x) // FRAME
    f = x[: n * FRAME].reshape(n, FRAME)
    rms = np.sqrt(np.mean(f.astype(np.float64) ** 2, axis=1))
    return 20 * np.log10(np.maximum(rms, 1e-10))


def choppy_cuts(db):
    """Short holes of total silence (20-150 ms) inside talking = noise gate cutting words."""
    silent = db < DIGITAL_SILENT_DB
    active = db > ACTIVE_DB
    count, i, n = 0, 0, len(db)
    while i < n:
        if silent[i]:
            j = i
            while j < n and silent[j]:
                j += 1
            if 2 <= j - i <= 15 and active[max(0, i - 5):i].any() and active[j:j + 5].any():
                count += 1
            i = j
        else:
            i += 1
    return count


def spectrum(x, db, mask):
    """Average power spectrum (dB) over the frames in mask, 4096-point FFT."""
    nfft = 4096
    idx = np.flatnonzero(mask)
    idx = idx[idx * FRAME + nfft < len(x)]
    if len(idx) < 50:
        return None, None
    idx = idx[:: max(1, len(idx) // 1500)]
    win = np.hanning(nfft)
    acc = np.zeros(nfft // 2 + 1)
    for k in idx:
        seg = x[k * FRAME: k * FRAME + nfft] * win
        acc += np.abs(np.fft.rfft(seg)) ** 2
    freqs = np.fft.rfftfreq(nfft, 1 / SR)
    return freqs, 10 * np.log10(acc / len(idx) + 1e-20)


BANDS = [("rumble <80 Hz", 0, 80), ("body 80-250", 80, 250), ("mud 250-500", 250, 500),
         ("clarity 500-2k", 500, 2000), ("presence 2-6k", 2000, 6000), ("air 6-12k", 6000, 12000),
         ("top 12-20k", 12000, 20000)]


def tone(freqs, p):
    lin = 10 ** (p / 10)
    total = lin[(freqs >= 20) & (freqs <= 20000)].sum()
    bands = {name: round(10 * np.log10(lin[(freqs >= lo) & (freqs < hi)].sum() / total + 1e-20), 1)
             for name, lo, hi in BANDS}
    # highest frequency still within 60 dB of the loudest part: low = muffled / cut top
    peak = p[(freqs >= 80) & (freqs <= 4000)].max()
    above = np.flatnonzero((p > peak - 60) & (freqs <= 20000))
    return bands, int(freqs[above[-1]]) if len(above) else 0


def hum(x):
    """Mains hum (50 Hz in Bangladesh, 60 Hz US gear): a thin steady peak, dB above nearby frequencies.
    Long FFT (1.5 Hz steps) averaged over the whole clip, so moving voice pitch averages out."""
    nfft = 32768
    win = np.hanning(nfft)
    starts = range(0, len(x) - nfft, nfft // 2)
    if not starts:
        return None
    acc = sum(np.abs(np.fft.rfft(x[s:s + nfft] * win)) ** 2 for s in starts)
    p = 10 * np.log10(acc + 1e-20)
    freqs = np.fft.rfftfreq(nfft, 1 / SR)
    res = {}
    for base in (50, 60):
        vals = []
        for h in (base, base * 2, base * 3):
            k = int(np.argmin(np.abs(freqs - h)))
            near = np.r_[p[k - 20:k - 4], p[k + 5:k + 21]]
            vals.append(p[k - 1:k + 2].max() - np.median(near))
        res[f"{base} Hz"] = round(float(max(vals)), 1)
    return res


# ---------- one clip ----------

def analyze_clip(path, mode, start, dur, out_dir, label):
    voice_track = 0
    x = read_audio(path, voice_track, start, dur)
    db = frame_db(x)
    act = db > ACTIVE_DB
    silent = db < DIGITAL_SILENT_DB
    quiet = ~act & ~silent
    minutes = len(db) / 6000
    r = {"label": label, "start_s": round(start), "length_s": round(len(x) / SR)}

    r["loudness"] = ebur128(path, voice_track, start, dur)
    r["sound_pct"] = round(100 * act.mean(), 1)
    r["total_silence_pct"] = round(100 * silent.mean(), 1)
    r["talk_level_db"] = round(float(np.median(db[act])), 1) if act.any() else None
    r["noise_floor_db"] = round(float(np.percentile(db[quiet], 10)), 1) if quiet.sum() > 100 else None
    a = np.abs(x)
    r["clipped_samples"] = int((a >= 0.999).sum())
    r["near_limit_pct"] = round(100 * float((a > 10 ** (-3.2 / 20)).mean()), 3)  # OBS limiter is -3 dB
    r["choppy_cuts_per_min"] = round(choppy_cuts(db) / minutes, 1) if minutes else 0

    freqs, p = spectrum(x, db, act)
    if freqs is not None:
        r["tone_bands_db"], r["top_freq_hz"] = tone(freqs, p)
    r["hum_db"] = hum(x)

    if mode == "raw":
        g = read_audio(path, 1, start, dur)
        gdb = frame_db(g)[: len(db)]
        both = act[: len(gdb)] & (gdb > DIGITAL_SILENT_DB)
        r["game_level_db"] = round(float(np.median(gdb[gdb > ACTIVE_DB])), 1) if (gdb > ACTIVE_DB).any() else None
        r["voice_over_game_db"] = round(float(np.median(db[: len(gdb)][both] - gdb[both])), 1) if both.sum() > 100 else None

    png = os.path.join(out_dir, f"spec-{label}.png")
    spectrogram(path, voice_track, start, dur, png)
    r["spectrogram"] = os.path.basename(png)
    return r


# ---------- grading ----------

def grade(c, mode):
    """List of (status, check, value, meaning). Thresholds are rules of thumb (guesses), not law."""
    g = []
    L = c["loudness"]
    if mode == "final":
        v = L["lufs"]
        if v is not None:
            s = OK if -15.5 <= v <= -12.5 else WARN if -18 <= v <= -11 else BAD
            g.append((s, "Loudness", f"{v} LUFS", "YouTube target -14. Lower = quieter than other videos."))
        v = L["true_peak"]
        if v is not None:
            s = OK if v <= -1.0 else WARN if v <= -0.1 else BAD
            g.append((s, "True peak", f"{v} dBFS", "Keep at -1 or lower, or YouTube's encoder can distort."))
        v = L["lra"]
        if v is not None:
            s = OK if v <= 10 else WARN if v <= 14 else BAD
            g.append((s, "Volume jumps (LRA)", f"{v} LU", "Higher = loud and soft parts far apart."))
    else:
        v = c["talk_level_db"]
        if v is not None:
            s = OK if -38 <= v <= -16 else WARN
            g.append((s, "Voice level (raw)", f"{v} dBFS", "Normal talk in OBS. Too low = more noise after DaVinci lifts it."))
    v = c["clipped_samples"]
    g.append((OK if v == 0 else WARN if v < 50 else BAD, "Clipping", f"{v} samples", "Any = harsh crackle on loud words."))
    if mode == "raw":
        v = c["near_limit_pct"]
        g.append((OK if v < 0.05 else WARN if v < 0.5 else BAD, "Hits OBS limiter", f"{v}%", "Often = mic gain too high, loud words get squashed."))
    v = c["choppy_cuts_per_min"]
    g.append((OK if v <= 6 else WARN if v <= 15 else BAD, "Choppy cuts", f"{v}/min",
              "Noise gate closing inside words. Many = 'chopped' or robotic sound."))
    v = c["noise_floor_db"]
    if v is not None:
        s = OK if v <= -60 else WARN if v <= -50 else BAD
        g.append((s, "Background noise", f"{v} dBFS", "Hiss/fan between words. (Final video: game sound counts here too.)"))
    elif c["total_silence_pct"] > 20:
        g.append((INFO, "Background noise", "none", f"{c['total_silence_pct']}% total silence: gate or noise removal makes pure silence."))
    v = c.get("top_freq_hz")
    if v:
        s = OK if v >= 12000 else WARN if v >= 7500 else BAD
        g.append((s, "Top frequency", f"{v} Hz", "Low = muffled or 'phone' sound (low bitrate, heavy noise removal)."))
    h = c.get("hum_db")
    if h:
        v = max(h.values())
        g.append((OK if v < 8 else WARN if v < 15 else BAD, "Hum", f"{v} dB ({h})", "Electric hum from power or USB."))
    if mode == "raw":
        v = c.get("voice_over_game_db")
        if v is not None:
            s = OK if v >= 10 else WARN if v >= 5 else BAD
            g.append((s, "Voice over game (raw)", f"{v} dB", "Voice louder than game while you talk. DaVinci faders change this."))
    return g


# ---------- AI ear (OpenRouter) ----------

AI_PROMPT = """You are an audio engineer checking the sound of a YouTube gaming video.
Creator: a calm solo creator who talks live while playing idle/incremental games.
English is his second language: do NOT judge accent, grammar or word choice. Judge only the SOUND.
You get {n} clips ({labels}) of {track}.

Listen carefully and answer in very simple English, short sentences:

0. First line, exactly: "Overall: Poor / OK / Good / Professional" (pick one), then one sentence why.
   Professional = sounds like a well-set-up YouTube creator with a good mic. OK = fine to watch, some
   problems. Poor = people may leave because of the sound.
1. Scores 1-10 (10 = studio quality) with one short reason each:
   clarity (easy to understand), crispness (clean, detailed, not dull or muffled), natural voice (not robotic / metallic / phone-like / underwater), background noise,
   steady volume, {balance}, pleasant to listen to for 1 hour.
2. Problems you really hear: for each, the clip name and time (mm:ss inside the clip), what you hear,
   and how sure you are (sure / maybe). Look for: robotic or warbly voice (strong noise removal or
   pitch shift), words cut at the start or end (noise gate), pumping, clipping or crackle, hiss, hum,
   echo/room sound, boomy/muddy, harsh "s" sounds, mouth clicks, loud breaths, volume jumps,
   game louder than voice.
3. The top 3 fixes, most important first.
If something sounds good, say so. Do not invent problems you do not hear."""


def find_key():
    k = os.environ.get("OPENROUTER_API_KEY")
    if k:
        return k
    for env in (os.path.join(REPO, ".env"), os.path.join(DIR, ".env"), os.path.join(REPO, "tools", "research", ".env")):
        if os.path.exists(env):
            for line in open(env):
                if line.strip().startswith("OPENROUTER_API_KEY="):
                    return line.split("=", 1)[1].strip().strip('"').strip("'")
    return None


def clip_mp3(path, track, start, dur):
    ch = channels(path, track)
    mix = ["-af", "pan=mono|c0=" + "+".join(f"{1 / ch:.4f}*c{i}" for i in range(ch))] if ch > 1 else []
    r = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-ss", f"{start:.2f}", "-t", f"{dur:.2f}", "-i", path,
                        "-map", f"0:a:{track}", *mix, "-ac", "1", "-ar", "44100", "-c:a", "libmp3lame", "-b:a", "128k",
                        "-f", "mp3", "-"], capture_output=True, check=True)
    return base64.b64encode(r.stdout).decode()


def ai_listen(path, mode, starts, model, key):
    track = "the VOICE track only (raw OBS recording, before any editing)" if mode == "raw" \
        else "the final mixed audio (voice + game sound) that viewers hear"
    balance = "voice vs game balance (say 'n/a': this is the voice track only)" if mode == "raw" \
        else "voice clearly above the game sound"
    content = [{"type": "text", "text": AI_PROMPT.format(n=len(starts), labels=", ".join(l for l, _, _ in starts),
                                                         track=track, balance=balance)}]
    for label, s, d in starts:
        content.append({"type": "text", "text": f"Clip '{label}' (from {int(s)//60}:{int(s)%60:02d} in the video):"})
        content.append({"type": "input_audio", "input_audio": {"data": clip_mp3(path, 0, s, d), "format": "mp3"}})
    body = json.dumps({"model": model, "messages": [{"role": "user", "content": content}]}).encode()
    req = urllib.request.Request("https://openrouter.ai/api/v1/chat/completions", data=body, headers={
        "Authorization": f"Bearer {key}", "Content-Type": "application/json", "X-Title": "Brimlo audio check"})
    try:
        with urllib.request.urlopen(req, timeout=600) as r:
            d = json.load(r)
    except urllib.error.HTTPError as e:
        return None, f"OpenRouter error {e.code}: {e.read().decode(errors='ignore')[:400]}"
    if "choices" not in d:
        return None, f"OpenRouter gave no answer: {str(d)[:400]}"
    return d["choices"][0]["message"]["content"], d.get("usage")


# ---------- main ----------

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("--name")
    ap.add_argument("--clip", type=float, default=120, help="seconds per clip (default 120)")
    ap.add_argument("--mode", choices=["auto", "raw", "final"], default="auto")
    ap.add_argument("--no-ai", action="store_true", help="skip the OpenRouter AI ear (numbers only)")
    ap.add_argument("--model", default=AI_MODEL, help=f"OpenRouter model (default {AI_MODEL})")
    a = ap.parse_args()

    if not os.path.exists(a.video):
        sys.exit(f"File not found: {a.video}")
    dur, n_audio = probe(a.video)
    if n_audio == 0:
        sys.exit("This file has no audio.")
    mode = a.mode if a.mode != "auto" else ("raw" if n_audio >= 2 else "final")
    if mode == "raw" and n_audio < 2:
        sys.exit("raw mode needs 2 audio tracks (voice + game).")

    name = a.name or os.path.splitext(os.path.basename(a.video))[0]
    out_dir = os.path.join(DIR, "out", name)
    os.makedirs(out_dir, exist_ok=True)

    clip = min(a.clip, dur)
    if dur <= 3 * clip:
        starts = [("whole", 0.0, dur)]
    else:
        starts = [("start", 0.0, clip), ("middle", dur / 2 - clip / 2, clip), ("end", dur - clip, clip)]

    print(f"{os.path.basename(a.video)}: {dur/60:.1f} min, {n_audio} audio track(s), mode = {mode}", flush=True)
    clips = []
    for label, s, d in starts:
        print(f"  checking {label} ({s/60:.1f}-{(s+d)/60:.1f} min)...", flush=True)
        clips.append(analyze_clip(a.video, mode, s, d, out_dir, label))

    report = {"video": a.video, "mode": mode, "duration_min": round(dur / 60, 1), "audio_tracks": n_audio, "clips": clips}
    with open(os.path.join(out_dir, "report.json"), "w") as f:
        json.dump(report, f, indent=1)

    lines = [f"# Audio check: {name}", "",
             f"File: `{a.video}`  ",
             f"Mode: **{mode}** ({'OBS raw: Track 1 voice checked, Track 2 game for balance' if mode == 'raw' else 'final export: the mix viewers hear'}) · "
             f"{report['duration_min']} min · {n_audio} audio track(s)", "",
             "Thresholds are rules of thumb (guesses). Trust your ears for the final call.", ""]
    worst = {}
    for c in clips:
        lines += [f"## {c['label']} ({c['start_s']//60}:{c['start_s']%60:02d}, {c['length_s']} s)", "",
                  "| | Check | Value | Meaning |", "|---|---|---|---|"]
        for s, chk, val, mean in grade(c, mode):
            lines.append(f"| {s} | {chk} | {val} | {mean} |")
            order = {OK: 0, INFO: 0, WARN: 1, BAD: 2}
            if order[s] > order.get(worst.get(chk, OK), 0):
                worst[chk] = s
        if c.get("tone_bands_db"):
            lines += ["", "Tone (share of energy while talking, dB): " +
                      " · ".join(f"{k} {v}" for k, v in c["tone_bands_db"].items())]
        lines += ["", f"Spectrogram: `{c['spectrogram']}`", ""]
    problems = [f"{s} {k}" for k, s in worst.items() if s in (WARN, BAD)]
    lines[6:6] = ["**Summary:** " + ("no problems found." if not problems else ", ".join(problems)), ""]
    with open(os.path.join(out_dir, "report.md"), "w") as f:
        f.write("\n".join(lines) + "\n")
    print("\n".join(lines[6:8]))
    print(f"Report: {os.path.join(out_dir, 'report.md')}")

    if a.no_ai:
        return
    key = find_key()
    if not key:
        print("AI ear skipped: no OPENROUTER_API_KEY (add it to the repo's .env).")
        return
    print(f"AI ear: sending {sum(d for _, _, d in starts)/60:.0f} min of audio to {a.model} on OpenRouter...", flush=True)
    text, usage = ai_listen(a.video, mode, starts, a.model, key)
    if text is None:
        print(f"AI ear failed: {usage}")
        return
    with open(os.path.join(out_dir, "ai-listen.md"), "w") as f:
        f.write(f"# AI ear: {name}\n\nModel: `{a.model}` (OpenRouter) · usage: {json.dumps(usage)}\n\n{text}\n")
    cost = (usage or {}).get("cost")
    print(f"AI ear: {os.path.join(out_dir, 'ai-listen.md')}" + (f" (cost ${cost:.4f})" if cost else ""))


if __name__ == "__main__":
    main()
