"""Make a printable A4 PDF from playbook/reactions-list.md.

Run: python3 -I tools/print/reactions_pdf.py
Out: playbook/print/reactions-practice.pdf (uses headless Google Chrome)
"""
import html, re, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "playbook/reactions-list.md"
OUT = ROOT / "playbook/print/reactions-practice.pdf"


def esc(s):
    s = html.escape(s.replace("“", '"').replace("”", '"').replace("’", "'"))
    return re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)


def parse(md):
    cats, cur, card = [], None, None
    for line in md.split("\n"):
        m = re.match(r"^## (\d+)\. (.+)$", line)
        if m:
            cur = {"n": m.group(1), "title": m.group(2), "cards": []}
            cats.append(cur)
            continue
        if line.startswith("## ") and cur:
            cur = None
            continue
        if not cur:
            continue
        if line.startswith("**"):
            head = line.strip()
            star, top = "⭐" in head, "📈" in head
            head = head.replace("⭐", "").replace("📈", "").replace("**", "").strip()
            note = ""
            m2 = re.match(r"^(.*?[.!?])\s*(\(.+\))$", head)
            if m2:
                head, note = m2.group(1), m2.group(2)[1:-1]
            card = {"head": head, "note": note, "star": star, "top": top, "say": "", "ex": []}
            cur["cards"].append(card)
        elif line.startswith("🔊") and card:
            card["say"] = line[1:].strip()
        elif line.startswith("- ") and card:
            card["ex"].append(line[2:])
    return cats


def card_html(c):
    parts = [p.strip() for p in c["say"].split("·")]
    sounds = [p for p in parts if not p.startswith(("🎵", "💡"))]
    tone = next((p[1:].strip() for p in parts if p.startswith("🎵")), "")
    tip = next((p[1:].strip() for p in parts if p.startswith("💡")), "")
    badges = ('<span class="b star">MY WORD</span>' if c["star"] else "") + \
             ('<span class="b top">US TOP</span>' if c["top"] else "")
    note = f'<div class="note">{esc(c["note"])}</div>' if c["note"] else ""
    ex = "".join(f'<li><span class="box"></span>{esc(e)}</li>' for e in c["ex"])
    return f'''<div class="card{' sig' if c['star'] else ''}">
<div class="head">{esc(c['head'])}{badges}</div>{note}
<div class="say">{esc(' · '.join(sounds))}</div>
<div class="tt"><span>Tone:</span> {esc(tone)}</div>
<div class="tt"><span>Tip:</span> {esc(tip)}</div>
<ul>{ex}</ul></div>'''


def build(cats):
    nights = "".join(
        f'<tr><td class="ck"></td><td>Night {i+1}</td><td><b>{c["n"]}. {esc(c["title"])}</b></td></tr>'
        for i, c in enumerate(cats))
    body = "".join(
        f'<section><h2><span>{c["n"]}</span>{esc(c["title"])}</h2><div class="grid">'
        + "".join(card_html(x) for x in c["cards"]) + "</div></section>" for c in cats)
    quick = [
        ("It worked", "There we go · Nice"), ("Next step", "All right · Let's see"),
        ("Small surprise", "Wait · Hold up · Ooh"), ("Looks good", "Look at that · Beautiful · So satisfying"),
        ("Big surprise", "Oh my gosh · That's crazy · Dude"), ("Before unlock", "Almost... · Come on, come on · Here we go"),
        ("Breaks / pops", "Boom · Bye bye"), ("Strange", "What the heck? · What is that?"),
        ("Mistake", "Oops · My bad · Well, that didn't work"), ("Bad luck", "Oh no · Ugh · Dang it"),
        ("Big win (1-5 times)", "Let's go! · We did it! · Finally!")]
    qrows = "".join(f"<tr><td>{a}</td><td><b>{esc(b)}</b></td></tr>" for a, b in quick)
    return f'''<!doctype html><html><head><meta charset="utf-8"><title>Brimlo Reactions</title><style>
@page {{ size: A4; margin: 14mm 13mm 14mm 13mm;
  @bottom-center {{ content: counter(page); font: 9pt sans-serif; color:#666; }} }}
* {{ box-sizing: border-box; }}
body {{ font-family: "DejaVu Sans", "Noto Sans", Arial, sans-serif; color:#111; font-size: 11.5pt; line-height: 1.35; margin:0; }}
h1 {{ font-size: 26pt; margin: 0 0 2mm; }}
.sub {{ font-size: 12pt; color:#444; margin-bottom: 6mm; }}
h3 {{ font-size: 14pt; margin: 6mm 0 2mm; border-bottom: 1.5pt solid #111; padding-bottom: 1mm; }}
.cover p, .cover li {{ font-size: 12pt; }}
table {{ border-collapse: collapse; width: 100%; }}
td, th {{ border: 0.8pt solid #999; padding: 1.6mm 2.4mm; vertical-align: top; text-align:left; }}
th {{ background:#eee; }}
.ck {{ width: 7mm; }}
.tight td {{ padding: 1.1mm 2.4mm; font-size: 11pt; }}
.ck::before {{ content:""; display:inline-block; width:4mm; height:4mm; border:1pt solid #111; }}
.page {{ break-after: page; }}
section {{ break-before: page; }}
h2 {{ font-size: 17pt; margin: 0 0 4mm; padding: 2mm 3mm; background:#111; color:#fff; border-radius: 2mm; }}
h2 span {{ display:inline-block; background:#fff; color:#111; border-radius:1.5mm; padding:0 2.2mm; margin-right:3mm; }}
.grid {{ columns: 2; column-gap: 6mm; }}
.card {{ break-inside: avoid; border: 1pt solid #999; border-radius: 2mm; padding: 2.6mm 3mm; margin: 0 0 4mm; }}
.card.sig {{ border: 2pt solid #111; }}
.head {{ font-size: 14.5pt; font-weight: bold; }}
.b {{ font-size: 7.5pt; font-weight: bold; border: 1pt solid #111; border-radius: 1mm; padding: 0.3mm 1.2mm; margin-left: 2mm; vertical-align: middle; }}
.b.star {{ background:#111; color:#fff; }}
.note {{ font-size: 9.5pt; color:#444; font-style: italic; }}
.say {{ font-family: "DejaVu Sans Mono", monospace; font-size: 12pt; font-weight:bold; background:#eee; border-radius:1.5mm; padding: 1mm 2mm; margin: 1.5mm 0; }}
.tt {{ font-size: 9.8pt; color:#222; }}
.tt span {{ font-weight: bold; }}
ul {{ list-style:none; padding:0; margin: 1.8mm 0 0; }}
li {{ margin: 0.9mm 0; font-size: 11.5pt; }}
.box {{ display:inline-block; width:3.2mm; height:3.2mm; border:0.8pt solid #555; margin-right:2mm; vertical-align: -0.3mm; }}
</style></head><body>
<div class="page cover">
<h3 style="margin-top:0">How to read each card</h3>
<ul style="list-style:disc;padding-left:6mm">
<li><b>Grey box = how it sounds.</b> CAPS = the strong part (say it louder and longer). Dashes = say it as one word.</li>
<li><b>Tone:</b> "down" = calm and sure. "up" = surprised or asking.</li>
<li><b>MY WORD</b> = your 4 signature words. Say these the most. <b>US TOP</b> = the US channels use it a lot.</li>
<li>Small boxes = tick each example after you say it out loud 3 times.</li>
<li>The rule: <b>say the word, then say what you see.</b> "Look at that. The whole floor is clean."</li>
</ul>
<h3>6 sounds to practice</h3>
<table><tr><th>Sound</th><th>Do this</th><th>Practice words</th></tr>
<tr><td><b>W</b></td><td>Round your lips like a kiss. Teeth do NOT touch the lip. (Not V.)</td><td>wait, wow, whoa, no way, we did it</td></tr>
<tr><td><b>Z</b></td><td>A buzz, like a bee: "zzzz". Not "j".</td><td>crazy, zoom, easy, is, excuse me</td></tr>
<tr><td><b>American R</b></td><td>Curl your tongue back. Always say the R.</td><td>there, perfect, right, rich, work</td></tr>
<tr><td><b>Short O = "ah"</b></td><td>Open your mouth wide: "ah".</td><td>gosh (gahsh), got (gaht), on (ahn), not (naht)</td></tr>
<tr><td><b>Soft T</b></td><td>A T between two vowels = a quick soft D.</td><td>got it (gah-dit), what is (wuh-diz), little (lid-ul)</td></tr>
<tr><td><b>Soft TH</b></td><td>Tongue tip lightly between your teeth.</td><td>that, this, there, thank you</td></tr></table>
<h3>Targets per video (about 1 hour)</h3>
<p>"oh my god" under 10 · "let's go" under 10 · "yes" under 20 · <b>"there we go" 15+</b> · <b>"all right" 20+</b></p>
</div>
<div class="page"><h3 style="margin-top:0">14-night plan: one category a night</h3>
<p>Read each card out loud. Say every example 3 times: slow, normal, then with feeling. Tick the night when done.</p>
<table class="tight">{nights}</table>
<h3>Quick card: keep this next to your screen</h3>
<table class="tight">{qrows}</table></div>
{body}
</body></html>'''


def main():
    cats = parse(SRC.read_text())
    if not cats:
        sys.exit("no categories found")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False) as f:
        f.write(build(cats))
        tmp = f.name
    subprocess.run(["google-chrome", "--headless=new", "--no-pdf-header-footer",
                    f"--print-to-pdf={OUT}", f"file://{tmp}"],
                   check=True, capture_output=True, timeout=120)
    print(f"{OUT} ({sum(len(c['cards']) for c in cats)} cards, {len(cats)} categories)")


if __name__ == "__main__":
    main()
