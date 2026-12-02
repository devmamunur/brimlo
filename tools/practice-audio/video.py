#!/usr/bin/env python3
"""Caption video for a practice book (A-learn or B-practice): the book MP3 + 3 centered caption lines.

  line 1  the English line; the word being said is gold (said = white, coming = dim)
  line 2  pronunciation (captions.tsv), the matching chunk is gold too
  line 3  Bangla meaning (captions.tsv)
  bottom  LISTEN while the voice talks · YOUR TURN + a shrinking bar in the pause
  top     section name

Word times: faster-whisper on each cached clip (out/words/, cached). Timeline: rebuilt from make.plan()
with the same clip and pause lengths the audio was built from; each section starts where its MP3 starts.

Usage (from the repo root):
  uv run --project tools/practice-audio python tools/practice-audio/video.py [--start 0] [--duration 60] [--out test.mp4]
"""
import argparse, json, os, re, subprocess, sys

DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, DIR)
import make  # noqa: E402

OUT = make.OUT
WORDS = os.path.join(OUT, "words")
CAPTIONS = os.path.join(DIR, "captions.tsv")
BOOKS = {"A": ("A-learn", "A-learn-full.mp3"), "B": ("B-practice", "B-practice-full.mp3")}

W, H = 1920, 1080
BG = "0x1A2236"  # calm navy-slate, not black, not white


def ass_color(hex_rgb):
    r, g, b = hex_rgb[1:3], hex_rgb[3:5], hex_rgb[5:7]
    return f"&H00{b}{g}{r}".upper()


SAID, NOW, COMING = ass_color("#ECE8DF"), ass_color("#FFC83D"), ass_color("#7F89A0")
PRON, BANGLA, LABEL = ass_color("#6FD9CF"), ass_color("#C9CDEB"), ass_color("#7D879C")
LISTEN_C, TURN_C = ass_color("#6FD9CF"), ass_color("#FFC83D")


# ---------- data ----------

def load_captions():
    caps = {}
    if os.path.exists(CAPTIONS):
        for line in open(CAPTIONS, encoding="utf-8"):
            if line.startswith("#") or "\t" not in line:
                continue
            parts = line.rstrip("\n").split("\t")
            caps[parts[0].strip()] = (parts[1].strip() if len(parts) > 1 else "", parts[2].strip() if len(parts) > 2 else "")
    return caps


_model = None


def word_times(wav, text):
    """Start/end of each script word inside the clip (seconds)."""
    os.makedirs(WORDS, exist_ok=True)
    cache = os.path.join(WORDS, os.path.basename(wav)[:-4] + ".json")
    if os.path.exists(cache):
        heard = json.load(open(cache))
    else:
        global _model
        if _model is None:
            from faster_whisper import WhisperModel
            _model = WhisperModel("small.en", device="cpu", compute_type="int8")
        import numpy as np  # pass samples directly: faster-whisper's own file reader breaks with this PyAV version
        pcm = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", wav, "-ar", "16000", "-ac", "1", "-f", "s16le", "-"],
                             capture_output=True, check=True).stdout
        audio = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768
        segs, _ = _model.transcribe(audio, language="en", word_timestamps=True, beam_size=5)
        heard = [(w.start, w.end, w.word.strip()) for s in segs for w in s.words]
        json.dump(heard, open(cache, "w"))
    words = text.split()
    if len(heard) == len(words):
        return [(s, e) for s, e, _ in heard]
    # counts differ (e.g. "C'mon" heard as 2 words): spread the words over the spoken part by length
    a = heard[0][0] if heard else 0.05
    b = heard[-1][1] if heard else make.dur(wav) - 0.05
    total = sum(len(w) + 1 for w in words)
    out, t = [], a
    for w in words:
        d = (b - a) * (len(w) + 1) / total
        out.append((t, t + d))
        t += d
    return out


def timeline(v, book, start=0, end=1e9):
    """[(kind, start, end, data)] for the whole book, kind = section / line / pause.
    Book A: each gamer line is slow (1/N) then normal (2/N ... N/N); the label says which one."""
    ev, t0 = [], 0.0
    for s in make.parse_script():
        seq, t = make.plan(s, book, v), t0
        ev.append(("section", t0, None, f"{s['num']} · {s['title']}"))
        normal_dur = {}
        for it in seq:
            if it[0] in ("clip", "slow") and it[3] == make.GAMER_STYLE:
                normal_dur[it[1]] = make.dur(make.tts(it[1], it[2], it[3], None, v["model"]))
        rep, total, label = 0, 0, ""
        for i, it in enumerate(seq):
            if it[0] in ("clip", "slow"):
                wav = make.tts(it[1], it[2], it[3], None, v["model"])
                teacher = it[2] == v["teacher"]
                if it[0] == "slow":  # the slowed copy: same words, times stretched
                    d = make.dur(make.slowed(wav))
                    wt = [(a / make.SLOW_TEMPO, b / make.SLOW_TEMPO) for a, b in word_times(wav, it[1])] \
                        if t < end and t + d > start else []
                else:
                    d = make.dur(wav)
                    wt = word_times(wav, it[1]) if t < end and t + d > start else []  # Whisper only where needed
                if book == "A" and not teacher:
                    if it[0] == "slow":  # new group: slow + the normal repeats that follow it
                        rep, total = 1, 1
                        for x in seq[i + 1:]:  # count up to the short gap that ends the group
                            if x[0] == "sil":
                                break
                            total += x[0] == "clip"
                    else:
                        rep += 1
                    label = f"{'SLOW · ' if it[0] == 'slow' else ''}{rep}/{total}"
                else:
                    label = ""
                ev.append(("line", t, t + d, (it[1], teacher, wt, label)))
                t += d
            else:
                sec = it[1] if it[0] == "sil" else round(1.5 * normal_dur.get(it[1], 2) * it[2] + 1.0, 1)
                if it[0] == "pause":
                    ev.append(("pause", t, t + sec, (it[1], label)))
                t += sec
        t0 += make.mp3_dur(os.path.join(OUT, BOOKS[book][0], f"{s['slug']}.mp3"))
    return ev


# ---------- ASS ----------

def ts(x):
    x = max(0, x)
    return f"{int(x // 3600)}:{int(x % 3600 // 60):02d}:{x % 60:05.2f}"


def esc(t):
    return t.replace("\\", "\\\\").replace("{", "(").replace("}", ")")


def block(text, pron, bn, cur):
    """The 3 centered lines; cur = index of the word being said, None = no marker (pause)."""
    words, chunks = text.split(), pron.split()
    def paint(tokens, base):
        out = []
        for i, w in enumerate(tokens):
            if cur is None:
                c = base
            elif i < cur:
                c = SAID if base == SAID else base
            elif i == cur:
                c = NOW
            else:
                c = COMING if base == SAID else base
            out.append(f"{{\\c{c}}}{esc(w)}")
        return " ".join(out)
    l1 = r"{\fnNoto Sans\b1\fs68}" + paint(words, SAID)
    parts = [l1]
    if pron:
        # marker follows the pronunciation only when it has one chunk per word
        p = paint(chunks, PRON) if cur is None or len(chunks) == len(words) else f"{{\\c{PRON}}}{esc(pron)}"
        parts.append(r"{\fs22} ")
        parts.append(r"{\fnNoto Sans\b0\fs46}" + p)
    if bn:
        parts.append(r"{\fs22} ")
        parts.append(r"{\fnNoto Sans Bengali\b0\fs50\c" + BANGLA + "}" + esc(bn))
    return r"\N".join(parts)


def build_ass(ev, caps, start, end, path):
    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Main,Noto Sans,60,{SAID},{SAID},&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,5,170,170,0,1
Style: Small,Noto Sans,34,{LABEL},{LABEL},&H00000000,&H00000000,0,0,0,0,100,100,1,0,1,0,0,8,60,60,70,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    lines, missing = [], set()
    def add(a, b, style, text, layer=0):
        a, b = max(a, start), min(b, end)
        if b - a > 0.005:
            lines.append(f"Dialogue: {layer},{ts(a - start)},{ts(b - start)},{style},,0,0,0,,{text}")
    sections = [e for e in ev if e[0] == "section"]
    for i, (_, a, _, name) in enumerate(sections):
        b = sections[i + 1][1] if i + 1 < len(sections) else 1e9
        add(a, b, "Small", esc(name.upper()))
    items = [e for e in ev if e[0] in ("line", "pause")]
    for i, (kind, a, b, data) in enumerate(items):
        if kind == "line":
            text, teacher, wt, label = data
            pron, bn = caps.get(text, ("", ""))
            if text not in caps:
                missing.add(text)
            # stretch the line to the next item so the screen is never empty
            nxt = items[i + 1][1] if i + 1 < len(items) else b
            who = "TEACHER" if teacher else "LISTEN" + (f"  ·  {label}" if label else "")
            add(a, nxt, "Small", r"{\an2\fs40\c" + LISTEN_C + r"\b1\fsp4}" + ("●  " + who), 1)
            marks = [a] + [a + s for s, _ in wt] + [nxt]
            add(marks[0], marks[1], "Main", block(text, pron, bn, -1))
            for k in range(len(wt)):
                add(marks[k + 1], marks[k + 2], "Main", block(text, pron, bn, k))
        else:
            text, label = data
            pron, bn = caps.get(text, ("", ""))
            add(a, b, "Main", block(text, pron, bn, None))
            add(a, b, "Small", r"{\an2\fs40\c" + TURN_C + r"\b1\fsp4}●  YOUR TURN · SAY IT OUT LOUD"
                + (f"  ·  {label.replace('SLOW · ', '')}" if label else ""), 1)
            # shrinking bar = time left to speak
            x0, x1, y0, y1 = 660, 1260, 1032, 1040
            bar = (r"{\an7\pos(0,0)\bord0\shad0\c" + TURN_C + rf"\clip({x0},{y0},{x1},{y1})"
                   + rf"\t(0,{int((b - a) * 1000)},\clip({x0},{y0},{x0},{y1}))}}{{\p1}}m {x0} {y0} l {x1} {y0} {x1} {y1} {x0} {y1}")
            add(a, b, "Small", bar, 2)
    open(path, "w", encoding="utf-8").write(head + "\n".join(lines) + "\n")
    return missing


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--book", choices=["A", "B"], default="B")
    ap.add_argument("--start", type=float, default=0)
    ap.add_argument("--duration", type=float)
    ap.add_argument("--out")
    a = ap.parse_args()
    v = make.voices()
    folder, audio = BOOKS[a.book]
    AUDIO = os.path.join(OUT, audio)
    a.out = a.out or os.path.join(OUT, f"{folder}-video.mp4")
    total = make.mp3_dur(AUDIO)
    end = min(total, a.start + a.duration) if a.duration else total
    print("word times + timeline...", flush=True)
    ev = timeline(v, a.book, a.start, end)
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    ass = os.path.splitext(a.out)[0] + ".ass"
    missing = build_ass(ev, load_captions(), a.start, end, ass)
    if missing:
        print(f"{len(missing)} line(s) have no pronunciation/Bangla yet in captions.tsv (shown without them)")
    print(f"render {end - a.start:.0f} s -> {a.out}", flush=True)
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "lavfi", "-i", f"color=c={BG}:s={W}x{H}:r=30",
                    "-ss", f"{a.start}", "-t", f"{end - a.start}", "-i", AUDIO,
                    "-vf", f"ass={ass}", "-map", "0:v", "-map", "1:a", "-shortest",
                    "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-tune", "stillimage", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", a.out], check=True)
    print("done:", a.out)


if __name__ == "__main__":
    main()
