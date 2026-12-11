#!/usr/bin/env python3
"""Audiobook read-along video (experiment): a full paragraph on screen, the word being said is gold.

  said = white, now = gold, coming = gray · calm navy-slate background (same as the practice videos)
  a page = as many whole sentences as fit in MAX_LINES lines; the next page comes with the next sentence

Word times: faster-whisper (cached in out/<name>.words.json).

Usage (from the repo root):
  uv run --project tools/practice-audio --with pillow python tools/audiobook-video/video.py "<book.mp3>" --duration 300 --name test-5min
"""
import argparse, json, os, subprocess

from PIL import ImageFont

DIR = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(DIR, "out")

W, H = 1920, 1080
BG = "0x1A2236"  # calm navy-slate, approved 2 Dec 2026
FONT = "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf"
FS = 68            # ASS font size (px at 1080p); ASS size = full line height, not the em size
MARGIN = 190       # left/right margin
MAX_LINES = 7
SPACE_LINES = 14   # extra px between lines


def ass_color(hex_rgb):
    r, g, b = hex_rgb[1:3], hex_rgb[3:5], hex_rgb[5:7]
    return f"&H00{b}{g}{r}".upper()


SAID, NOW, COMING = ass_color("#ECE8DF"), ass_color("#FFC83D"), ass_color("#7F89A0")


# ---------- words ----------

def transcribe(audio, start, duration, model_name, cache):
    if os.path.exists(cache):
        return json.load(open(cache))
    import numpy as np
    from faster_whisper import WhisperModel
    cmd = ["ffmpeg", "-nostdin", "-v", "error", "-ss", str(start)] + (["-t", str(duration)] if duration else []) \
        + ["-i", audio, "-ar", "16000", "-ac", "1", "-f", "s16le", "-"]
    pcm = subprocess.run(cmd, capture_output=True, check=True).stdout
    samples = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768
    model = WhisperModel(model_name, device="cpu", compute_type="int8")
    segs, _ = model.transcribe(samples, language="en", word_timestamps=True, beam_size=5,
                               condition_on_previous_text=True)
    words = []
    for s in segs:
        for w in s.words:
            if w.word.strip():
                words.append([round(w.start, 3), round(w.end, 3), w.word.strip()])
        print(f"  {s.end:7.1f} s  {s.text.strip()[:70]}", flush=True)
    json.dump(words, open(cache, "w"))
    return words


# ---------- pages ----------

_font = ImageFont.truetype(FONT, round(FS / 1.362))  # Noto Sans: ascender + descender = 1.362 em


def wrap(words):
    """Word indexes per line, greedy, measured with the real font."""
    lines, cur = [], []
    for i, w in words:
        test = " ".join(x for _, x in cur + [(i, w)])
        if cur and _font.getlength(test) > (W - 2 * MARGIN) * 0.98:
            lines.append(cur)
            cur = []
        cur.append((i, w))
    if cur:
        lines.append(cur)
    return lines


def sentences(words):
    out, cur = [], []
    for i, (_, _, w) in enumerate(words):
        cur.append((i, w))
        if w.rstrip('"\')”’').endswith((".", "?", "!")):
            out.append(cur)
            cur = []
    if cur:
        out.append(cur)
    return out


def pages(words, breaks=()):
    """breaks = word indexes that must start a new page (chapter starts)."""
    out, cur = [], []
    breaks = set(breaks)
    for s in sentences(words):
        if cur and s[0][0] in breaks:
            out.append(cur)
            cur = []
        if len(wrap(cur + s)) <= MAX_LINES:
            cur += s
            continue
        if cur:
            out.append(cur)
            cur = []
        while len(wrap(s)) > MAX_LINES:  # one very long sentence: cut it by lines
            first = [x for line in wrap(s)[:MAX_LINES] for x in line]
            out.append(first)
            s = s[len(first):]
        cur = s
    if cur:
        out.append(cur)
    return out


def clock(x):
    x = int(x)
    return f"{x // 3600}:{x % 3600 // 60:02d}:{x % 60:02d}" if x >= 3600 else f"{x // 60}:{x % 60:02d}"


def parse_clock(t):
    sec = 0
    for part in t.split(":"):
        sec = sec * 60 + float(part)
    return sec


def load_chapters(path, words):
    """Chapter file lines: '1:02:03 Title'. Returns word indexes of the sentences that start each chapter."""
    starts = []
    for line in open(path, encoding="utf-8"):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        t = parse_clock(line.split()[0])
        if t > 0:
            sent = [s[0][0] for s in sentences(words)]
            starts.append(min(sent, key=lambda i: abs(words[i][0] - t)))
    return starts


def timed_text(words, path):
    """One sentence per line with its start time (for reading and making chapters)."""
    with open(path, "w", encoding="utf-8") as f:
        for s in sentences(words):
            f.write(f"[{clock(words[s[0][0]][0])}] " + " ".join(w for _, w in s) + "\n")


# ---------- ASS ----------

def ts(x):
    x = max(0, x)
    return f"{int(x // 3600)}:{int(x % 3600 // 60):02d}:{x % 60:05.2f}"


def esc(t):
    return t.replace("\\", "\\\\").replace("{", "(").replace("}", ")")


def page_text(lines, cur):
    """cur = index of the word being said (global index)."""
    out = []
    for line in lines:
        parts = []
        for i, w in line:
            c = SAID if i < cur else NOW if i == cur else COMING
            parts.append(f"{{\\c{c}}}{esc(w)}")
        out.append(" ".join(parts))
    return r"\N".join(out)


def build_ass(words, pgs, end, path):
    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Page,Noto Sans,{FS},{SAID},{SAID},&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,4,{MARGIN},{MARGIN},0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    ev = []
    for p, pg in enumerate(pgs):
        lines = wrap(pg)
        first, last = pg[0][0], pg[-1][0]
        page_start = 0 if p == 0 else words[first][0]
        page_end = words[pgs[p + 1][0][0]][0] if p + 1 < len(pgs) else end
        marks = [page_start] + [words[i][0] for i in range(first, last + 1)] + [page_end]
        for k in range(len(marks) - 1):
            a, b = marks[k], marks[k + 1]
            if b - a < 0.005:
                continue
            cur = first - 1 + k  # k = 0: before the first word, nothing gold yet
            text = page_text(lines, cur).replace(r"\N", r"\N{\fs" + str(SPACE_LINES) + r"}\N{\fs" + str(FS) + "}")
            ev.append(f"Dialogue: 0,{ts(a)},{ts(b)},Page,,0,0,0,,{text}")
    open(path, "w", encoding="utf-8").write(head + "\n".join(ev) + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("audio")
    ap.add_argument("--start", type=float, default=0)
    ap.add_argument("--duration", type=float)
    ap.add_argument("--model", default="medium.en")
    ap.add_argument("--name", default="audiobook")
    ap.add_argument("--chapters", help="chapter file ('1:02:03 Title' per line): each chapter starts a new page")
    ap.add_argument("--transcribe-only", action="store_true")
    a = ap.parse_args()
    os.makedirs(OUT, exist_ok=True)
    base = os.path.join(OUT, a.name)
    print(f"transcribe ({a.model})...", flush=True)
    words = transcribe(a.audio, a.start, a.duration, a.model, base + ".words.json")
    timed_text(words, base + ".timed.txt")
    if a.transcribe_only:
        print("done:", base + ".timed.txt")
        return
    if a.duration:
        end = a.duration
    else:
        end = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                    a.audio], capture_output=True, text=True).stdout) - a.start
    pgs = pages(words, load_chapters(a.chapters, words) if a.chapters else ())
    open(base + ".txt", "w").write("\n\n".join(" ".join(w for _, w in pg) for pg in pgs) + "\n")
    build_ass(words, pgs, end, base + ".ass")
    print(f"{len(words)} words, {len(pgs)} pages -> render {end:.0f} s", flush=True)
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "lavfi", "-i", f"color=c={BG}:s={W}x{H}:r=30",
                    "-ss", str(a.start), "-t", str(end), "-i", a.audio,
                    "-vf", f"ass={base}.ass", "-map", "0:v", "-map", "1:a", "-shortest",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-tune", "stillimage", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", base + ".mp4"], check=True)
    print("done:", base + ".mp4")


if __name__ == "__main__":
    main()
