#!/usr/bin/env python3
"""Phrase cuts + listening checks for /edit-video (made for Just Shovel It!, 24 Dec 2026). Fast: works on a WAV in memory.

Run with: uv run --quiet --project tools/transcribe python tools/edit/smart_cuts.py <command> ...
  phrases --voice v.wav --transcript <name> --list big.txt --out cuts.json
      big.txt, one cut per line:  h:mm:ss|first removed words|h:mm:ss|first kept words
      Finds both places in the transcript, snaps to a real pause, then hears the 4 s before and after every cut.
  repeats --voice v.wav --transcript <name> [--only 1,8,34 --out ret.json]
      Without --only: prints every repeat with a number (no listening, 1 second). Read them, pick the real mistakes.
      With --only: hears only those; prints CUT (sounds right) or LEAVE.
  read --voice v.wav --fcpxml x.fcpxml --out edited.txt [--part 0 --parts 4]
      Transcribes the finished cut, with edit time and raw time on every line. Read it once from start to end.
v.wav = mono 48 kHz 16-bit voice (the cleaned one).
"""
import argparse, json, re, sys, wave
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import find_repeats as fr

MODEL = "mlx-community/whisper-large-v3-turbo"
hms = lambda t: f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{int(t % 60):02d}"


def load(p):
    w = wave.open(p)
    if (w.getnchannels(), w.getsampwidth(), w.getframerate()) != (1, 2, 48000):
        sys.exit("voice must be mono 16-bit 48 kHz: ffmpeg -i in -ac 1 -ar 48000 -c:a pcm_s16le v.wav")
    return np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768


def low(x):
    n = len(x) // 3
    return x[:n * 3].reshape(n, 3).mean(1) * 4  # 16 kHz, louder for Whisper


def text(audio):
    import mlx_whisper
    return mlx_whisper.transcribe(audio, path_or_hf_repo=MODEL, language="en", condition_on_previous_text=False)


def pauses(x, db=-48, shortest=0.08):
    H = 480; k = len(x) // H
    q = 20 * np.log10(np.sqrt((x[:k * H].reshape(k, H) ** 2).mean(1)) + 1e-7) < db
    d = np.flatnonzero(np.diff(np.r_[0, q.astype(int), 0]))
    return [(a / 100, b / 100) for a, b in zip(d[::2], d[1::2]) if (b - a) / 100 >= shortest]


def words(name):
    return fr.words_of(json.loads((fr.ROOT / "tools/transcribe/out" / name / "segments.json").read_text()))


def phrases(a):
    x = load(a.voice); W = words(a.transcript); G = pauses(x); out = []
    sec = lambda t: sum(float(v) * m for v, m in zip(t.split(":"), (3600, 60, 1)))

    def find(p, t):
        p = [fr.norm(v) for v in p.split()]
        c = [i for i in range(1, len(W) - len(p) + 1) if [w["w"] for w in W[i:i + len(p)]] == p and abs(W[i]["s"] - t) < 14]
        return min(c, key=lambda i: abs(W[i]["s"] - t)) if c else None

    def pause(i):
        p, w = W[i - 1], W[i]
        c = [g for g in G if g[1] > max(p["e"] - .7, p["s"] + .1) and g[1] < w["s"] + 1]
        return max(c, key=lambda g: min(g[1] - g[0], 1.5) - 1.2 * abs(g[1] - w["s"])) if c else None

    for line in Path(a.list).read_text().splitlines():
        if not line.strip(): continue
        t0, p0, t1, p1 = line.split("|")
        i, j = find(p0, sec(t0)), find(p1, sec(t1))
        g, h = (pause(i) if i else None), (pause(j) if j else None)
        if not g or not h:
            print("NOT PLACED (do by hand):", line); continue
        c0 = min(g[0] + .35, (g[0] + g[1]) / 2); c1 = max(h[1] - .25, (h[0] + h[1]) / 2)
        out.append([round(c0, 3), round(c1, 3)])
        s = lambda b, e: text(low(x[int(b * 48000):int(e * 48000)]))["text"].strip()
        print(f"{hms(c0)} > {hms(c1)} ({c1 - c0:.0f} s) | {s(c0 - 4, c0)}  ✂  {s(c1, c1 + 4)}", flush=True)
    Path(a.out).write_text(json.dumps(out))
    print(f"{len(out)} cuts, {sum(e - b for b, e in out) / 60:.1f} min -> {a.out}")


def repeats(a):
    W = words(a.transcript); C = fr.find(W); ws = lambda b, e: " ".join(w["w"] for w in W[b:e])
    if not a.only:
        for n, c in enumerate(C):
            print(n, hms(W[c["i"]]["s"]), ws(max(0, c["i"] - 3), c["i"]), "[[", ws(c["i"], c["j"]), "]]", ws(c["j"], c["j"] + c["k"] + 3))
        return
    x = load(a.voice); G = pauses(x); out = []
    for n in map(int, a.only.split(",")):
        c = C[n]; i, j = c["i"], c["j"]; wi, wj = W[i], W[j]
        gs = [g for g in G if g[1] > wi["s"] - 1.3 and g[0] < wj["s"] + 1.1]
        pairs = [(fr.mid(p), fr.mid(q)) for p in fr.near(gs, wi["s"]) for q in fr.near(gs, wj["s"]) if fr.mid(q) - fr.mid(p) > .15]
        ok = None
        for f, t in pairs[:6]:
            pre = min(6., max(1.6, f - W[max(0, i - 3)]["s"] + .3))
            h = text(low(np.r_[x[int(max(0, f - pre) * 48000):int(f * 48000)], x[int(t * 48000):int((t + 2.2) * 48000)]]))["text"]
            if fr.sounds_right([fr.norm(v) for v in h.split() if fr.norm(v)], [w["w"] for w in W[max(0, i - 3):i]], [w["w"] for w in W[j:j + 4]]):
                ok = (round(f, 3), round(t, 3)); break
        if ok: out.append(ok)
        print(n, hms(wi["s"]), "CUT" if ok else "LEAVE", ws(i, j), flush=True)
    Path(a.out).write_text(json.dumps(out)); print(f"{len(out)} retakes -> {a.out}")


def read(a):
    x = load(a.voice); t = Path(a.fcpxml).read_text()
    c = [tuple(eval_frac(v) for v in m) for m in re.findall(r'<asset-clip ref="r2" offset="(\d+/\d+)s" start="(\d+/\d+)s" duration="(\d+/\d+)s"', t)]
    e = np.concatenate([x[int(s * 48000):int((s + d) * 48000)] for _, s, d in c]); L = len(e) // a.parts; b = a.part * L
    with open(a.out, "w") as f:
        for s in text(low(e[b:b + L + 5 * 48000]))["segments"]:
            t0 = b / 48000 + s["start"]; k = max((q for q in c if q[0] <= t0), key=lambda q: q[0])
            f.write(f"{hms(t0)} (raw {hms(t0 - k[0] + k[1])}) {s['text'].strip()}\n")
    print("->", a.out)


def eval_frac(v):
    n, d = v.split("/"); return int(n) / int(d)


p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
s = p.add_subparsers(dest="cmd", required=True)
q = s.add_parser("phrases"); [q.add_argument("--" + k, required=True) for k in ("voice", "transcript", "list", "out")]
q = s.add_parser("repeats"); q.add_argument("--voice"); q.add_argument("--transcript", required=True); q.add_argument("--only"); q.add_argument("--out", default="ret.json")
q = s.add_parser("read"); [q.add_argument("--" + k, required=True) for k in ("voice", "fcpxml", "out")]; q.add_argument("--part", type=int, default=0); q.add_argument("--parts", type=int, default=1)
if __name__ == "__main__":
    a = p.parse_args(); globals()[a.cmd](a)
