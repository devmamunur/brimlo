"""Clean .srt from our own transcript (tools/transcribe/out/<name>/segments.json), no YouTube captions needed.
Use: python3 -I tools/subtitles/seg2srt.py <segments.json> <out.srt> <fixes.json>
fixes.json = [[regex, replacement], ...] applied to the whole text; word times stay right."""
import json, re, sys
segs = json.load(open(sys.argv[1])); fixes = json.load(open(sys.argv[3]))
words = []                                   # (start, end, word, last word of a segment)
for s in segs:
    t = s["text"].split(); w = s["words"]
    if len(t) != len(w):                     # spread evenly when counts differ
        n = len(t); d = (s["end"] - s["start"]) / max(1, n); w = [[s["start"] + i*d, s["start"] + (i+1)*d] for i in range(n)]
    words += [(a, b, x, i == len(t)-1) for i, ((a, b), x) in enumerate(zip(w, t))]
text = ""; pos = []
for a, b, x, e in words: pos.append(len(text)); text += x + " "
# run each fix on the full text, then map every char back to its word
idx = [i for i, (a, b, x, e) in enumerate(words) for _ in range(len(x)+1)]
count = 0
for pat, rep in fixes:
    out = []; oi = []; last = 0
    for m in re.finditer(pat, text):
        new = m.expand(rep); count += 1
        out.append(text[last:m.start()]); oi += idx[last:m.start()]
        old = idx[m.start():m.end()] or [idx[m.start()]]
        out.append(new); oi += [old[min(len(old)-1, int(k*len(old)/max(1, len(new))))] for k in range(len(new))]
        last = m.end()
    out.append(text[last:]); oi += idx[last:]; text = "".join(out); idx = oi
toks = [(m.group(), idx[m.start()], idx[m.end()-1]) for m in re.finditer(r"\S+", text)]
cues = []; cur = []
def flush():
    global cur
    if cur: cues.append([words[cur[0][1]][0], words[cur[-1][2]][1], " ".join(c[0] for c in cur)]); cur = []
for t in toks:
    if cur:
        gap = words[t[1]][0] - words[cur[-1][2]][1]
        L = sum(len(c[0])+1 for c in cur)
        if gap > .7 or L + len(t[0]) > 76 or words[t[2]][1] - words[cur[0][1]][0] > 5.5 or (cur[-1][0][-1] in ".?!" and L > 24): flush()
    cur.append(t)
flush()
for i, c in enumerate(cues):
    nxt = cues[i+1][0] if i+1 < len(cues) else c[1] + 1
    c[1] = min(max(c[1], c[0] + 1.0), nxt); c[1] = max(c[1], c[0] + .3)
    if len(c[2]) > 40:
        w = c[2].split(); k = min(range(1, len(w)), key=lambda k: abs(len(" ".join(w[:k])) - len(" ".join(w[k:])))); c[2] = " ".join(w[:k]) + "\n" + " ".join(w[k:])
f = lambda t: "%02d:%02d:%02d,%03d" % (t//3600, t%3600//60, t%60, round(t%1*1000) % 1000)
open(sys.argv[2], "w").write("\n".join(f"{i+1}\n{f(a)} --> {f(b)}\n{x}\n" for i, (a, b, x) in enumerate(cues)))
print(len(cues), "subtitles,", count, "fixes, last ends", f(cues[-1][1]))
