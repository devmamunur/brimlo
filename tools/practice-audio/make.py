#!/usr/bin/env python3
"""Brimlo practice audio: English practice audiobooks from script.md (Gemini TTS on OpenRouter).

Two books from the same clips:
  A-learn    each gamer line: slow -> pause -> normal -> pause -> normal -> pause
  B-practice each gamer line: normal -> pause
The pause is for Mamunur to say the line out loud (shadowing).

Usage:
  python3 make.py voices                      # 1 test line in a few voices -> out/voice-test/
  python3 make.py build [--section 3] [--book A|B|both]
  python3 make.py check --section 3           # AI ear: does the audio say exactly the script?

script.md format:  "## 03 slug | Title"  ·  "T: teacher line"  ·  "- gamer line"  ·  "-5 gamer line" (A repeats it 5x)
Needs OPENROUTER_API_KEY in the repo's .env and ffmpeg. Clips are cached by text, so a changed line is the only new cost.
"""
import argparse, base64, concurrent.futures as cf, hashlib, json, os, re, subprocess, sys, time, urllib.error, urllib.request, wave

DIR = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(DIR, "..", ".."))
OUT = os.path.join(DIR, "out")
CACHE = os.path.join(OUT, "cache")
SCRIPT = os.path.join(DIR, "script.md")

# Model test 2 Dec 2026 (7 voices, AI ear + Mamunur's ears): ElevenLabs v4 Liam and Gemini 3.8 Flash Umbriel were best.
CONFIG = os.path.join(DIR, "voices.json")  # override after Mamunur picks: {"model": ..., "gamer": ..., "teacher": ...}
DEFAULT_VOICES = {"model": "elevenlabs/eleven-v4", "gamer": "Liam", "teacher": "Jessica"}

GAMER_STYLE = ("Say this like a relaxed young American guy with a General American accent, playing a calm video game "
               "at home and talking to his viewers. Everyday casual speech: natural contractions and reductions "
               "(gonna, wanna, kinda, lemme), flap T, words linked together, real conversational rhythm. "
               "Not a narrator, not a teacher, not reading")
RETRIES = 5  # tries per clip; waits 6-48 s between tries
SLOW_TEMPO = 0.8  # slow = the normal clip at 80% speed (same pitch); asking the model to slow down barely works
TEACHER_STYLE = "Say this like a warm, friendly American English teacher talking to a class. Calm and clear, normal speed"

VOICE_TEST_LINE = ("Hey everyone, good to see you again. Today I'm gonna play Put the Sun. "
                   "Lemme try this... oh, nice. That's kinda crazy. I wanna see what happens.")
VOICE_TEST = {"gamer": ["Umbriel", "Achird", "Zubenelgenubi", "Puck"], "teacher": ["Kore", "Charon"]}


def find_key():
    if os.environ.get("OPENROUTER_API_KEY"):
        return os.environ["OPENROUTER_API_KEY"]
    env = os.path.join(REPO, ".env")
    if os.path.exists(env):
        for line in open(env):
            if line.strip().startswith("OPENROUTER_API_KEY="):
                return line.split("=", 1)[1].strip().strip('"').strip("'")
    sys.exit("No OPENROUTER_API_KEY in the repo's .env")


def voices():
    v = dict(DEFAULT_VOICES)
    if os.path.exists(CONFIG):
        v.update(json.load(open(CONFIG)))
    return v


# ---------- TTS ----------

def tts(text, voice, style, key, model):
    """One clip -> cached 24 kHz mono wav path."""
    h = hashlib.sha1(f"{model}|{voice}|{style}|{text}".encode()).hexdigest()[:16]
    path = os.path.join(CACHE, f"{h}.wav")
    if os.path.exists(path):
        return path
    # style goes in "instructions": put inside "input", the voice reads it out loud (tested 2 Dec 2026)
    gemini = model.startswith("google/")
    body = {"model": model, "voice": voice, "input": text, "response_format": "wav" if gemini else "mp3"}
    if gemini:
        body["instructions"] = style  # ElevenLabs / others take no style text; the voice itself sets the style
    body = json.dumps(body).encode()
    req = urllib.request.Request("https://openrouter.ai/api/v1/audio/speech", data=body, headers={
        "Authorization": f"Bearer {key}", "Content-Type": "application/json", "X-Title": "Brimlo practice audio"})
    os.makedirs(CACHE, exist_ok=True)
    tmp, last = path + ".tmp", ""
    for attempt in range(RETRIES):
        if attempt:
            time.sleep(min(60, 3 * 2 ** attempt))  # 6, 12, 24, 48 s
        try:
            with urllib.request.urlopen(req, timeout=180) as r:
                data = r.read()
            if len(data) < 1000:
                raise ValueError(f"audio too small ({len(data)} bytes): {data[:200]!r}")
            open(tmp, "wb").write(data)
            if not gemini:  # mp3 -> same 24 kHz mono wav as Gemini
                subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", tmp, "-ar", "24000", "-ac", "1",
                                "-c:a", "pcm_s16le", "-f", "wav", tmp + ".wav"], check=True, capture_output=True)
                os.replace(tmp + ".wav", tmp)
            if dur(tmp) < 0.3:
                raise ValueError("audio shorter than 0.3 s")
            os.replace(tmp, path)
            return path
        except urllib.error.HTTPError as e:
            last = f"HTTP {e.code}: {e.read().decode(errors='ignore')[:300]}"
            if e.code in (400, 401, 402, 403):  # bad request / key / credits: retrying won't help
                break
        except Exception as e:  # timeout, network, broken audio: try again
            last = f"{type(e).__name__}: {e}"
        print(f"  retry {attempt + 1}/{RETRIES - 1}: {text[:50]!r} ({last[:120]})", file=sys.stderr, flush=True)
    raise RuntimeError(f"TTS failed for {text!r}: {last}")


def dur(path):
    with wave.open(path) as w:
        return w.getnframes() / w.getframerate()


# ---------- script ----------

def parse_script():
    sections, cur = [], None
    for raw in open(SCRIPT, encoding="utf-8"):
        line = raw.rstrip()
        m = re.match(r"^## (\d+) (\S+) \| (.+)$", line)
        if m:
            cur = {"num": int(m[1]), "slug": f"{int(m[1]):02d}-{m[2]}", "title": m[3], "items": []}
            sections.append(cur)
        elif cur and line.startswith("T: "):
            cur["items"].append(("teacher", line[3:].strip(), 1))
        elif cur and (m := re.match(r"^-(\d*) (.+)$", line)):
            cur["items"].append(("gamer", m[2].strip(), int(m[1]) if m[1] else 3))
    return sections


# ---------- build ----------

def silence(sec):
    return ("sil", round(max(sec, 0), 2))


def plan(section, book, v):
    """List of (kind, text, voice, style) clips and silences in play order."""
    seq = []
    for kind, text, reps in section["items"]:
        if kind == "teacher":
            seq += [("clip", text, v["teacher"], TEACHER_STYLE), silence(0.8)]
            continue
        normal = ("clip", text, v["gamer"], GAMER_STYLE)
        if book == "A":
            seq += [("slow", text, v["gamer"], GAMER_STYLE), ("pause", text, 1 / SLOW_TEMPO)]
            for _ in range(reps - 1):
                seq += [normal, ("pause", text, 1)]
            seq.append(silence(0.6))
        else:
            seq += [normal, ("pause", text, 1)]
    return seq


def slowed(path):
    out = path[:-4] + f"-x{SLOW_TEMPO}.wav"
    if not os.path.exists(out):
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", path, "-af", f"atempo={SLOW_TEMPO}",
                        "-c:a", "pcm_s16le", out], check=True)
    return out


def render(seq, key, out_mp3, model):
    clips = {s[1:] for s in seq if s[0] in ("clip", "slow")}
    paths, failed = {}, []
    with cf.ThreadPoolExecutor(6) as ex:
        futs = {ex.submit(tts, c[0], c[1], c[2], key, model): c for c in clips}
        for f in cf.as_completed(futs):
            try:
                paths[futs[f]] = f.result()
            except Exception as e:
                failed.append(str(e))
    if failed:  # every other clip is cached, so running build again only retries these
        raise RuntimeError(f"{len(failed)} clip(s) failed after {RETRIES} tries:\n" + "\n".join(failed))
    normal_dur = {}
    for (t, vo, st), p in paths.items():
        if st == GAMER_STYLE:
            normal_dur[t] = dur(p)
    # concat list of wav files; silences made once per length
    os.makedirs(os.path.join(OUT, "sil"), exist_ok=True)
    lst = []
    for s in seq:
        if s[0] in ("clip", "slow"):
            p = paths[(s[1], s[2], s[3])]
            lst.append(slowed(p) if s[0] == "slow" else p)
            continue
        sec = s[1] if s[0] == "sil" else round(1.5 * normal_dur.get(s[1], 2) * s[2] + 1.0, 1)
        sp = os.path.join(OUT, "sil", f"{sec:.2f}.wav")
        if not os.path.exists(sp):
            subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "lavfi", "-i", "anullsrc=r=24000:cl=mono",
                            "-t", f"{sec}", "-c:a", "pcm_s16le", sp], check=True)
        lst.append(sp)
    os.makedirs(os.path.dirname(out_mp3), exist_ok=True)
    listfile = out_mp3 + ".txt"
    with open(listfile, "w") as f:
        f.writelines(f"file '{p}'\n" for p in lst)
    os.makedirs(os.path.dirname(out_mp3), exist_ok=True)
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", listfile,
                    "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", "44100", "-ac", "1",
                    "-c:a", "libmp3lame", "-b:a", "96k", out_mp3], check=True)
    os.remove(listfile)
    return out_mp3


def mp3_dur(p):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p],
                                capture_output=True, text=True).stdout)


def cmd_build(a):
    key, v = find_key(), voices()
    secs = [s for s in parse_script() if a.section is None or s["num"] == a.section]
    if not secs:
        sys.exit("No such section in script.md")
    books = ["A", "B"] if a.book == "both" else [a.book]
    for book in books:
        folder = os.path.join(OUT, "A-learn" if book == "A" else "B-practice")
        for s in secs:
            out = os.path.join(folder, f"{s['slug']}.mp3")
            try:
                p = render(plan(s, book, v), key, out, v["model"])
            except RuntimeError as e:  # one more round for the failed clips after a short rest
                print(f"{book}  {s['slug']}: {e}\n  trying the failed clips again in 60 s...", file=sys.stderr, flush=True)
                time.sleep(60)
                p = render(plan(s, book, v), key, out, v["model"])
            print(f"{book}  {s['slug']}.mp3  {mp3_dur(p)/60:.1f} min")
        if a.section is None:
            full(folder, secs, book)


def full(folder, secs, book):
    """One .m4b with chapters (Apple Books)."""
    files = [os.path.join(folder, f"{s['slug']}.mp3") for s in secs]
    meta, t = [";FFMETADATA1", f"title=Brimlo English practice {'A Learn' if book == 'A' else 'B Practice'}"], 0
    for s, f in zip(secs, files):
        d = mp3_dur(f)
        meta += ["[CHAPTER]", "TIMEBASE=1/1000", f"START={int(t*1000)}", f"END={int((t+d)*1000)}", f"title={s['title']}"]
        t += d
    mf, lf = folder + ".meta.txt", folder + ".list.txt"
    open(mf, "w").write("\n".join(meta) + "\n")
    open(lf, "w").writelines(f"file '{f}'\n" for f in files)
    out = folder + "-full.m4b"
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lf, "-i", mf,
                    "-map_metadata", "1", "-c:a", "aac", "-b:a", "96k", out], check=True)
    # same book as one MP3 too (plays everywhere, also in VS Code; MP3 has no chapters)
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lf,
                    "-c", "copy", folder + "-full.mp3"], check=True)
    os.remove(mf), os.remove(lf)
    print(f"{book}  full book: {out} + .mp3  {t/60:.0f} min")


def cmd_voices(a):
    key = find_key()
    folder = os.path.join(OUT, "voice-test")
    os.makedirs(folder, exist_ok=True)
    jobs = [("gamer", vo, GAMER_STYLE) for vo in VOICE_TEST["gamer"]] + \
           [("teacher", vo, TEACHER_STYLE) for vo in VOICE_TEST["teacher"]]
    for role, vo, st in jobs:
        line = VOICE_TEST_LINE if role != "teacher" else "Section three. The twenty useful phrases. Listen, then say it after me."
        p = tts(line, vo, st, key, "google/gemini-3.8-flash-tts")
        out = os.path.join(folder, f"{role}-{vo}.mp3")
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", p, "-c:a", "libmp3lame", "-b:a", "128k", out], check=True)
        print(f"{out}  {dur(p):.1f}s")


def cmd_check(a):
    """AI ear: transcribe each normal gamer clip and compare with the script (catches read-aloud style text)."""
    key, v = find_key(), voices()
    s = next(x for x in parse_script() if x["num"] == a.section)
    lines = [t for k, t, _ in s["items"] if k == "gamer"][: a.limit]
    content = [{"type": "text", "text": "For each numbered clip, write exactly what is said, one line per clip: "
                                        "'N: words'. Then a last line 'accent: ' with one short opinion on how American it sounds."}]
    for i, t in enumerate(lines, 1):
        mp3 = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", tts(t, v["gamer"], GAMER_STYLE, key, v["model"]),
                              "-f", "mp3", "-"], capture_output=True, check=True).stdout
        content += [{"type": "text", "text": f"Clip {i}:"},
                    {"type": "input_audio", "input_audio": {"data": base64.b64encode(mp3).decode(), "format": "mp3"}}]
    body = json.dumps({"model": "~google/gemini-pro-latest", "messages": [{"role": "user", "content": content}]}).encode()
    req = urllib.request.Request("https://openrouter.ai/api/v1/chat/completions", data=body, headers={
        "Authorization": f"Bearer {key}", "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=600) as r:
        heard = json.load(r)["choices"][0]["message"]["content"]
    for i, t in enumerate(lines, 1):
        print(f"{i}. script: {t}")
    print("\n--- heard ---\n" + heard)


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("voices")
    b = sub.add_parser("build")
    b.add_argument("--section", type=int)
    b.add_argument("--book", choices=["A", "B", "both"], default="both")
    c = sub.add_parser("check")
    c.add_argument("--section", type=int, required=True)
    c.add_argument("--limit", type=int, default=8)
    a = ap.parse_args()
    {"voices": cmd_voices, "build": cmd_build, "check": cmd_check}[a.cmd](a)


if __name__ == "__main__":
    main()
