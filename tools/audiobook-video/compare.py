#!/usr/bin/env python3
"""Find likely transcript mistakes: line up our Whisper words with a second transcript (YouTube captions of the
same recording) and list every place they differ, in chunks for review.

  compare.py diff  <name> <other.txt> [--chunks 8]   -> out/<name>.review/chunk-NN.json
  compare.py apply <name>                            -> reads out/<name>.review/fix-NN.json, rewrites <name>.words.json
                                                        (the original is kept as <name>.words.orig.json)

Fix file: [{"id": 12, "text": "United States? George W. Bush?"}, ...]  text = the correct words for OUR span.
"""
import difflib, json, os, re, shutil, sys

DIR = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(DIR, "out")
NUM = {"zero": "0", "one": "1", "two": "2", "three": "3", "four": "4", "five": "5", "six": "6", "seven": "7",
       "eight": "8", "nine": "9", "ten": "10", "first": "1st", "second": "2nd", "third": "3rd", "fourth": "4th"}


def norm_tokens(text):
    out = []
    for t in re.split(r"[\s\-–—/]+", text.lower()):
        t = re.sub(r"[^a-z0-9']", "", t.replace("’", "'"))
        if t:
            out.append(NUM.get(t, t))
    return out


def diff(name, other, n_chunks):
    words = json.load(open(os.path.join(OUT, name + ".words.json")))
    ours, owner = [], []  # comparison tokens + the word index each came from
    for i, (_, _, w) in enumerate(words):
        for t in norm_tokens(w):
            ours.append(t)
            owner.append(i)
    theirs_raw = re.sub(r"\[\d+:\d+(?::\d+)?\]", " ", open(other, encoding="utf-8").read())
    theirs_words = theirs_raw.split()
    theirs, towner = [], []
    for i, w in enumerate(theirs_words):
        for t in norm_tokens(w):
            theirs.append(t)
            towner.append(i)
    sm = difflib.SequenceMatcher(None, ours, theirs, autojunk=False)
    items = []
    for op, a1, a2, b1, b2 in sm.get_opcodes():
        if op == "equal":
            continue
        # our word span (whole words) + their word span
        w1 = owner[a1] if a1 < len(owner) else len(words)
        w2 = owner[a2 - 1] + 1 if a2 > a1 else w1
        t1 = towner[b1] if b1 < len(towner) else len(theirs_words)
        t2 = towner[b2 - 1] + 1 if b2 > b1 else t1
        if items and w1 <= items[-1]["w2"] + 2:  # merge close differences
            prev = items[-1]
            prev["w2"], prev["t2"] = max(prev["w2"], w2), max(prev["t2"], t2)
            continue
        items.append({"w1": w1, "w2": w2, "t1": t1, "t2": t2})
    out = []
    for k, it in enumerate(items):
        w1, w2, t1, t2 = it["w1"], it["w2"], it["t1"], it["t2"]
        t = words[min(w1, len(words) - 1)][0]
        out.append({
            "id": k,
            "time": f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{int(t % 60):02d}",
            "ours": " ".join(w for _, _, w in words[w1:w2]),
            "youtube": " ".join(theirs_words[t1:t2]),
            "before": " ".join(w for _, _, w in words[max(0, w1 - 15):w1]),
            "after": " ".join(w for _, _, w in words[w2:w2 + 15]),
            "w1": w1, "w2": w2,
        })
    rdir = os.path.join(OUT, name + ".review")
    os.makedirs(rdir, exist_ok=True)
    size = -(-len(out) // n_chunks)
    for c in range(n_chunks):
        part = out[c * size:(c + 1) * size]
        if part:
            json.dump(part, open(os.path.join(rdir, f"chunk-{c + 1:02d}.json"), "w"), indent=1, ensure_ascii=False)
    print(f"{len(words)} words, {len(out)} differences -> {rdir} ({n_chunks} chunks of ~{size})")


def apply(name):
    path = os.path.join(OUT, name + ".words.json")
    orig = os.path.join(OUT, name + ".words.orig.json")
    if not os.path.exists(orig):
        shutil.copy(path, orig)
    words = json.load(open(orig))
    rdir = os.path.join(OUT, name + ".review")
    spans = {}
    for f in sorted(os.listdir(rdir)):
        if f.startswith("chunk-"):
            for it in json.load(open(os.path.join(rdir, f))):
                spans[it["id"]] = it
    fixes = {}
    for f in sorted(os.listdir(rdir)):
        if f.startswith("fix-"):
            for fx in json.load(open(os.path.join(rdir, f))):
                fixes[fx["id"]] = fx["text"]
    # apply from the end so earlier word indexes stay valid
    for fid in sorted(fixes, key=lambda i: spans[i]["w1"], reverse=True):
        it, new = spans[fid], fixes[fid].split()
        w1, w2 = it["w1"], it["w2"]
        if w2 > w1:
            a, b = words[w1][0], words[w2 - 1][1]
        else:  # pure insertion (Whisper skipped words): spread over the neighbours + the gap between them
            lo, hi = max(0, w1 - 1), min(len(words), w1 + 1)
            new = [w for _, _, w in words[lo:w1]] + new + [w for _, _, w in words[w1:hi]]
            w1, w2 = lo, hi
            a, b = words[lo][0], words[hi - 1][1]
        if not new:
            del words[w1:w2]
            continue
        total = sum(len(w) + 1 for w in new)
        rep, t = [], a
        for w in new:
            d = (b - a) * (len(w) + 1) / total
            rep.append([round(t, 3), round(t + d, 3), w])
            t += d
        words[w1:w2] = rep
    words, joined = cleanup(words)
    json.dump(words, open(path, "w"))
    print(f"applied {len(fixes)} fixes, joined {joined} broken words -> {path}")


def cleanup(words):
    """Join pieces Whisper split with a stray space: 'U -shape', '1 ,000', 'a .m.', '6 '4"', 'atomichabits.com/ media.'"""
    out, joined = [], 0
    for w in words:
        t = w[2]
        glue = out and (re.match(r"^(-\w|\.\w|,\d|'\d|%)", t) or out[-1][2].endswith("/"))
        if glue:
            out[-1] = [out[-1][0], w[1], out[-1][2] + t]
            joined += 1
        else:
            out.append(list(w))
    return out, joined


if __name__ == "__main__":
    cmd, name = sys.argv[1], sys.argv[2]
    if cmd == "diff":
        n = int(sys.argv[sys.argv.index("--chunks") + 1]) if "--chunks" in sys.argv else 8
        diff(name, sys.argv[3], n)
    else:
        apply(name)
