#!/usr/bin/env python3
"""Find self-corrections in a Brimlo recording: repeated sentences, half sentences and stuck words.

Used by /edit-video (step "sentence pass"). Reads the word times of tools/transcribe/out/<name>/segments.json
and the voice track, and writes tools/edit/out/<slug>/repeats.md + repeats.json.

  uv run --quiet --project tools/transcribe python tools/edit/find_repeats.py --transcript <transcribe-name> --name <slug> --verify

Rule (Mamunur, 30 Nov 2026): a phrase he says 2-3 times = he corrected himself -> keep the LAST take,
cut the earlier ones. A single excited word repeated ("oh my god oh my god", "yes yes") = emotion -> keep.
A small mispronounced word inside a finished sentence ("font" for "front") is fine -> keep.

Each candidate gets a cut [from, to] that starts and ends in a real voice pause
(fine check: -45 dB, >= 0.08 s) close to the word times; if no clean pause is found it is MARKER (hand edit).
"""
import argparse, json, re, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent / "out"
EMOTION = {"oh", "my", "god", "yes", "no", "wow", "wait", "what", "yeah", "nice", "come", "on", "go",
           "lets", "let's", "ok", "okay", "whoa", "huge", "big", "omg", "haha", "ha", "please", "money"}
FILLER = {"uh", "um", "ah", "er", "hmm"}


def norm(w):
    return re.sub(r"[^a-z0-9']", "", w.lower())


def words_of(segs):
    out = []
    for s in segs:
        toks = s["text"].split()
        times = s.get("words") or []
        if len(times) != len(toks):
            step = (s["end"] - s["start"]) / max(1, len(toks))
            times = [[s["start"] + k * step, s["start"] + (k + 1) * step] for k in range(len(toks))]
        for t, (a, b) in zip(toks, times):
            n = norm(t)
            if n:
                out.append({"w": n, "raw": t, "s": a, "e": b})
    return out


def restart_at(words, i, max_tail=6, max_cut_s=7.0):
    """Is there a restart that begins at word i? Returns (j, k, tail) or None.
    Restart: the first k words at i come again at j right after (k >= 2, or a stuck single word),
    with at most `max_tail` abandoned words in between and the first take not longer than max_cut_s."""
    n, best = len(words), None
    for j in range(i + 1, min(n, i + max_tail + 7)):
        if words[j]["s"] - words[i]["s"] > max_cut_s:
            break
        k = 0
        while j + k < n and i + k < j and words[i + k]["w"] == words[j + k]["w"]:
            k += 1
        tail = j - i - k  # words said after the first take before starting again
        ok = (k >= 2 and tail <= max_tail) or \
             (k == 1 and tail <= 1 and words[i]["w"] not in EMOTION and
              all(words[x]["w"] in FILLER for x in range(i + 1, j)))
        if ok and (best is None or k > best[1] or (k == best[1] and tail < best[2])):
            best = (j, k, tail)
    return best


def sure(k, tail):
    """high = almost surely a self-correction; check = Claude reads it and decides."""
    return "high" if (k >= 3 and tail <= 6) or (k == 2 and tail <= 2) or (k == 1) else "check"


def find(words):
    """Cut from the first take to the start of the LAST take (2 or 3 takes)."""
    raw, n, i, last_end = [], len(words), 0, 0
    while i < n - 1:
        r = restart_at(words, i)
        if not r:
            i += 1
            continue
        j, k, tail = r
        # grow the match backward: the take really starts where both takes start the same way
        while i - 1 >= last_end and j - 1 > i and words[i - 1]["w"] == words[j - 1]["w"]:
            i -= 1; j -= 1; k += 1
        conf = sure(k, tail)
        while True:  # 3rd take? keep the last one
            r2 = restart_at(words, j)
            if not r2 or r2[1] < 2:
                break
            j = r2[0]
        raw.append({"i": i, "j": j, "k": k, "conf": conf})
        last_end = j
        i = j
    # merge takes that touch: take1 -> take2 and take2 -> take3 = one cut from take1 to take3
    cands = []
    for c in raw:
        if cands and c["i"] <= cands[-1]["j"] + 1:
            cands[-1]["j"] = max(cands[-1]["j"], c["j"])
            if c["conf"] != "high": cands[-1]["conf"] = "check"
        else:
            cands.append(dict(c))
    for c in cands:
        phrase = [words[x]["w"] for x in range(c["i"], c["j"])]
        c["emotion"] = all(p in EMOTION or p in FILLER for p in phrase)
    return cands


def gaps(voice, t0, t1):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-ss", f"{max(0, t0):.3f}", "-t", f"{t1 - t0:.3f}",
                        "-i", voice, "-map", "0:a:0", "-af", "silencedetect=noise=-45dB:d=0.08", "-f", "null", "-"],
                       capture_output=True, text=True)
    out, st = [], None
    for m in re.finditer(r"silence_(start|end): ([0-9.]+)", r.stderr):
        v = float(m.group(2)) + max(0, t0)
        if m.group(1) == "start": st = v
        elif st is not None: out.append((st, v)); st = None
    if st is not None: out.append((st, t1))
    return out


def snap(gs, t, before=0.8, after=0.8):
    """A pause that ends near word start t (the word starts right after the pause)."""
    best = None
    for a, b in gs:
        if t - before <= b <= t + after and a < t + after:
            if best is None or abs(b - t) < abs(best[1] - t):
                best = (a, b)
    return best


def near(gs, t, before=0.9, after=0.9):
    """All pauses that end near word start t, closest first."""
    c = [(a, b) for a, b in gs if t - before <= b <= t + after]
    return sorted(c, key=lambda g: abs(g[1] - t))[:3]


def mid(g):
    a, b = g
    return (a + b) / 2 if b - a < 0.6 else b - 0.15


_model = None


def hear(voice, frm, to, pre=1.6, post=2.2):
    """Transcribe the audio as it would sound after the cut: [frm-pre, frm] + [to, to+post]."""
    global _model
    import tempfile, mlx_whisper
    with tempfile.TemporaryDirectory() as td:
        w = f"{td}/x.wav"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{max(0, frm - pre):.3f}", "-t", f"{min(pre, frm):.3f}",
                        "-i", voice, "-ss", f"{to:.3f}", "-t", f"{post:.3f}", "-i", voice,
                        "-filter_complex", "[0:a:0][1:a:0]concat=n=2:v=0:a=1,aresample=16000,pan=mono|c0=c0",
                        "-c:a", "pcm_s16le", w], check=True)
        r = mlx_whisper.transcribe(w, path_or_hf_repo="mlx-community/whisper-large-v3-turbo", language="en",
                                   condition_on_previous_text=False)
    return [norm(x) for x in r["text"].split() if norm(x)]


def sounds_right(heard, before, keep):
    """Good cut: the kept take's first words are heard once, right after the words before the cut."""
    import difflib
    k2 = keep[:2]
    if len(k2) < 2:
        return False
    hits = [x for x in range(len(heard) - 1) if heard[x:x + 2] == k2]
    if len(hits) != 1:
        return False  # still repeated, or the kept take lost its start
    if before and before[-1] not in heard[max(0, hits[0] - 2):hits[0]]:
        return False  # the word right before the cut must still be heard right before the kept take
    want = before[-3:] + keep[:4]
    got = heard[max(0, hits[0] - 3):hits[0] + 4]
    return difflib.SequenceMatcher(None, want, got).ratio() >= 0.85


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--transcript", required=True, help="name in tools/transcribe/out/")
    p.add_argument("--name", required=True, help="slug in tools/edit/out/ (after build_edit.py prep)")
    p.add_argument("--verify", action="store_true", help="hear every cut with Whisper (needs: uv run --project tools/transcribe)")
    a = p.parse_args()
    segs = json.loads((ROOT / "tools/transcribe/out" / a.transcript / "segments.json").read_text())
    media = json.loads((OUT / a.name / "media.json").read_text())
    voice = media["voice_mov"]
    W = words_of(segs)
    res = []
    for c in find(W):
        wi, wj = W[c["i"]], W[c["j"]]
        ctx_before = " ".join(w["raw"] for w in W[max(0, c["i"] - 6):c["i"]])
        cut_txt = " ".join(w["raw"] for w in W[c["i"]:c["j"]])
        keep_txt = " ".join(w["raw"] for w in W[c["j"]:c["j"] + 10])
        item = {"t": round(wi["s"], 2), "cut_text": cut_txt, "before": ctx_before, "keep_text": keep_txt, "conf": c["conf"]}
        if c["emotion"]:
            item["decision"] = "KEEP (emotion)"
        else:
            gs = gaps(voice, wi["s"] - 1.2, wj["s"] + 1.0)
            starts, ends = near(gs, wi["s"]), near(gs, wj["s"])
            pairs = [(mid(g1), mid(g2)) for g1 in starts for g2 in ends if mid(g2) - mid(g1) > 0.2]
            if not pairs:
                item["decision"] = "MARKER (no clean pause)"
            elif not a.verify:
                frm, to = pairs[0]
                item.update(decision="CUT" if c["conf"] == "high" else "CHECK (cut ready)", cut=[round(frm, 3), round(to, 3)])
            else:
                before = [w["w"] for w in W[max(0, c["i"] - 3):c["i"]]]
                keep = [w["w"] for w in W[c["j"]:c["j"] + 4]]
                good = None
                for frm, to in pairs[:6]:
                    # hear from the start of the words before the cut (a long pause before the cut must not hide them)
                    pre = min(6.0, max(1.6, frm - W[max(0, c["i"] - 3)]["s"] + 0.3))
                    heard = hear(voice, frm, to, pre=pre)
                    if sounds_right(heard, before, keep):
                        good = (frm, to, " ".join(heard)); break
                if good:
                    item.update(decision="CUT" if c["conf"] == "high" else "CHECK (cut ready)",
                                cut=[round(good[0], 3), round(good[1], 3)], heard=good[2])
                else:
                    item["decision"] = "MARKER (cut did not sound right)"
        res.append(item)
    d = OUT / a.name; d.mkdir(parents=True, exist_ok=True)
    (d / "repeats.json").write_text(json.dumps(res, indent=1))
    hm = lambda t: f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:04.1f}"
    lines = ["# Repeats found (check every line: Claude decides, the tool only suggests)", "",
             "| raw time | decision | sure? | cut (said first, removed) | kept take starts with |", "|---|---|---|---|---|"]
    for r in res:
        lines.append(f"| {hm(r['t'])} | {r['decision']} | {r['conf']} | ~~{r['cut_text']}~~ | {r['keep_text']} |")
    (d / "repeats.md").write_text("\n".join(lines) + "\n")
    n = {k: sum(1 for r in res if r["decision"].startswith(k)) for k in ("CUT", "CHECK", "MARKER", "KEEP")}
    print(f"{len(res)} repeats: {n['CUT']} CUT, {n['CHECK']} CHECK, {n['MARKER']} MARKER, {n['KEEP']} KEEP (emotion) -> {d}/repeats.md")


if __name__ == "__main__":
    main()
