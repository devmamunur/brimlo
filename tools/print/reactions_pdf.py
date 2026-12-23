"""Make a printable A4 practice book from playbook/reactions-list.md.

Run: python3 -I tools/print/reactions_pdf.py
Out: playbook/print/reactions-practice.pdf (uses headless Google Chrome + pdftotext)

Everything in the book comes from the .md file, so the PDF always matches it:
  Part 1  the sound rules   = "## How to read the pronunciation" section
  Part 2  practice plan     = night plan (one per category) + "## Quick card"
  Part 3  reaction cards    = "## 1." ... "## 14." sections
  Part 4  connected talk    = "## Connected sentences" section
  Sources                   = "## Sources" section
The book is built twice: the first build finds the page of each part for the contents page.
"""
import html, re, subprocess, sys, tempfile
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "playbook/reactions-list.md"
OUT = ROOT / "playbook/print/reactions-practice.pdf"

PARTS = [("p1", "Part 1", "The sound rules"), ("p2", "Part 2", "Practice plan and quick card"),
         ("p3", "Part 3", "Reaction cards"), ("p4", "Part 4", "Connected sentences"),
         ("p5", "", "Sources")]


def inline(s):
    """Markdown inline -> HTML (escape, links, bold, italic, emoji)."""
    for a, b in (("🔊 line", "sound line"), ("🔊 spelling", "sound spelling"), ("🔊 ", ""), ("🔊", ""), ("🎵 ", ""), ("💡 ", ""), ("⭐📈 ", "★ "), ("⭐", "★"), ("📈", ""), ("✔", "✓")):
        s = s.replace(a, b)
    links = []

    def keep(m):
        dom = urlparse(m.group(2)).netloc.replace("www.", "")
        links.append(f'{html.escape(m.group(1))} <span class="dom">({html.escape(dom)})</span>')
        return f"\x00{len(links) - 1}\x00"
    s = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", keep, s)
    s = html.escape(s, quote=False)
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
    s = re.sub(r"(?<![\w*])\*([^*]+?)\*(?!\w)", r"<i>\1</i>", s)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    return re.sub(r"\x00(\d+)\x00", lambda m: links[int(m.group(1))], s)


def say(s):
    """A sound line: escape, make the pause slash and (t) easy to see."""
    s = html.escape(s.replace("“", '"').replace("”", '"').replace("’", "'"), quote=False)
    s = s.replace(" / ", ' <span class="pause">/</span> ')
    return s.replace("(t)", '<span class="t">(t)</span>').replace("(T)", '<span class="t">(T)</span>')


def cells(line):
    return [c.strip() for c in line.strip().strip("|").split("|")]


def table_html(rows):
    head, body = rows[0], rows[2:]
    hl = [h.lower() for h in head]
    if "how it sounds" in hl:                       # connected sentences -> practice blocks
        si, ti = hl.index("sentence"), hl.index("how it sounds")
        ri = hl.index("rules") if "rules" in hl else None
        out = []
        for r in body:
            sent = inline(r[si]).replace(" / ", ' <span class="pause">/</span> ')
            rules = f'<span class="rules">{inline(r[ri])}</span>' if ri is not None else ""
            snd = "<br>".join(say(g.strip()) + (' <span class="pause">/</span>' if k < len(r[ti].split(" / ")) - 1 else "")
                              for k, g in enumerate(r[ti].split(" / ")))
            out.append(f'<div class="sent"><div class="sl"><span class="box"></span><span class="num">{inline(r[0])}</span>'
                       f'<span class="st">{sent}</span>{rules}</div><div class="say">{snd}</div></div>')
        return '<div class="sents">' + "".join(out) + "</div>"
    first = re.sub(r"[^a-z]", "", head[0].lower()) or "num"
    cls = f"t{len(head)} h-{first}"
    th = "".join(f"<th>{inline(h)}</th>" for h in head)
    tb = "".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>" for r in body)
    return f'<table class="{cls}"><thead><tr>{th}</tr></thead><tbody>{tb}</tbody></table>'


def md_html(lines):
    """Small Markdown renderer for the rule, quick-card, connected and sources sections."""
    out, i = [], 0
    while i < len(lines):
        ln = lines[i]
        if not ln.strip() or ln.strip() == "---":
            i += 1
        elif ln.startswith("### "):
            out.append(f"<h3>{inline(ln[4:])}</h3>"); i += 1
        elif ln.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                rows.append(cells(lines[i])); i += 1
            out.append(table_html(rows))
        elif ln.startswith("- "):
            items = []
            while i < len(lines) and lines[i].startswith("- "):
                items.append(f"<li>{inline(lines[i][2:])}</li>"); i += 1
            out.append(f"<ul class='dots'>{''.join(items)}</ul>")
        else:
            para = [ln]; i += 1
            while i < len(lines) and lines[i].strip() and not lines[i].startswith(("|", "- ", "#")):
                para.append(lines[i]); i += 1
            out.append(f"<p>{inline(' '.join(para))}</p>")
    return "\n".join(out)


def section(md, title_start):
    """Lines of the '## <title_start>...' section, up to the next '## '."""
    lines, on = [], False
    for ln in md.split("\n"):
        if ln.startswith("## "):
            if on:
                break
            on = ln.startswith("## " + title_start)
            continue
        if on:
            lines.append(ln)
    if not on and not lines:
        sys.exit(f"section not found: {title_start}")
    return lines


def parse_cards(md):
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
    note = f'<div class="note">{inline(c["note"])}</div>' if c["note"] else ""
    ex = "".join(f'<li><span class="box"></span>{inline(e)}</li>' for e in c["ex"])
    return f'''<div class="card{' sig' if c['star'] else ''}">
<div class="head">{inline(c['head'])}{badges}</div>{note}
<div class="say">{say(' · '.join(sounds))}</div>
<div class="tt"><b>Tone:</b> {inline(tone)}</div>
<div class="tt"><b>Tip:</b> {inline(tip)}</div>
<ul class="ex">{ex}</ul></div>'''


CSS = """
@page { size: A4; margin: 15mm 15mm 16mm 15mm;
  @bottom-center { content: counter(page); font: 10pt "DejaVu Sans", sans-serif; color: #555; } }
@page cover { @bottom-center { content: none; } }
* { box-sizing: border-box; }
body { font-family: "DejaVu Sans", "Noto Sans", Arial, sans-serif; color: #111; font-size: 11.5pt;
  line-height: 1.45; margin: 0; }
b { font-weight: bold; }
.dom { font-size: 8.5pt; color: #666; }
code { font-family: "DejaVu Sans Mono", monospace; font-size: 9.5pt; }
/* cover */
.cover { page: cover; break-after: page; padding-top: 30mm; }
.cover h1 { font-size: 34pt; line-height: 1.1; margin: 0 0 4mm; }
.cover .sub { font-size: 14pt; color: #333; margin: 0 0 3mm; }
.cover .ver { font-size: 10pt; color: #666; margin-bottom: 14mm; }
.cover h3 { margin-top: 10mm; }
.toc { width: 100%; border-collapse: collapse; font-size: 13pt; }
.toc td { border: none; border-bottom: 0.6pt dotted #999; padding: 2.2mm 1mm; }
.toc td.pg { text-align: right; width: 18mm; font-weight: bold; }
.steps li { margin: 1.5mm 0; font-size: 11.5pt; }
/* part title pages and headings */
.part { break-before: page; }
.ptitle { border-bottom: 3pt solid #111; margin: 0 0 6mm; padding-bottom: 2mm; }
.ptitle .pn { font-size: 11pt; letter-spacing: 1.5pt; text-transform: uppercase; color: #555; }
.ptitle h2 { font-size: 24pt; margin: 0; line-height: 1.15; }
h3 { font-size: 15pt; margin: 7mm 0 2.5mm; padding-bottom: 1mm; border-bottom: 1pt solid #111;
  break-after: avoid; }
p { margin: 0 0 2.8mm; }
ul.dots { margin: 0 0 3mm; padding-left: 6mm; }
ul.dots li { margin: 0.8mm 0; }
/* tables */
table { border-collapse: collapse; width: 100%; margin: 1mm 0 4mm; font-size: 10.5pt; }
th, td { border: 0.8pt solid #888; padding: 1.8mm 2.4mm; vertical-align: top; text-align: left; }
th { background: #e8e8e8; font-size: 10pt; }
tr { break-inside: avoid; }
thead { display: table-header-group; }
td:first-child { font-weight: bold; }
table.t4 td:nth-child(1) { width: 17%; } table.t4 td:nth-child(2) { width: 27%; }
table.t4 td:nth-child(3) { width: 20%; }
table.h-num td:nth-child(1) { width: 7%; text-align: center; }
table.h-num td:nth-child(3) { width: 44%; }
table.h-sound td:nth-child(1) { width: 20%; }
table.h-moment td:nth-child(1) { width: 32%; }
/* night plan + quick card */
.plan td { font-size: 11pt; padding: 1.6mm 2.4mm; }
.plan td.ck { width: 9mm; }
.ck::before { content: ""; display: inline-block; width: 4.2mm; height: 4.2mm; border: 1pt solid #111; }
/* reaction cards */
.cat { break-before: page; }
.cat h2.cath { font-size: 17pt; margin: 0 0 4mm; padding: 2.2mm 3.5mm; background: #111; color: #fff;
  border-radius: 2mm; }
.cat h2.cath span { display: inline-block; background: #fff; color: #111; border-radius: 1.5mm;
  padding: 0 2.4mm; margin-right: 3mm; }
.grid { columns: 2; column-gap: 7mm; }
.card { break-inside: avoid; border: 1pt solid #999; border-radius: 2mm; padding: 2.4mm 3mm;
  margin: 0 0 3.4mm; line-height: 1.32; }
.card.sig { border: 2.2pt solid #111; }
.head { font-size: 14pt; font-weight: bold; line-height: 1.25; }
.b { font-size: 7.5pt; font-weight: bold; border: 1pt solid #111; border-radius: 1mm;
  padding: 0.3mm 1.3mm; margin-left: 2mm; vertical-align: middle; }
.b.star { background: #111; color: #fff; }
.note { font-size: 9.5pt; color: #444; font-style: italic; }
.say { font-family: "DejaVu Sans Mono", monospace; font-size: 12pt; font-weight: bold;
  background: #ececec; border-radius: 1.5mm; padding: 1.3mm 2.4mm; margin: 1.8mm 0;
  overflow-wrap: anywhere; }
.say .pause { font-size: 15pt; padding: 0 1.2mm; }
.say .t { font-weight: normal; }
.tt { font-size: 10pt; color: #222; }
ul.ex { list-style: none; padding: 0; margin: 2mm 0 0; }
ul.ex li { margin: 0.7mm 0; font-size: 11pt; }
.box { display: inline-block; width: 3.4mm; height: 3.4mm; border: 0.8pt solid #444;
  margin-right: 2.2mm; vertical-align: -0.3mm; flex: none; }
/* connected sentences */
.sent { break-inside: avoid; border-bottom: 0.6pt solid #bbb; padding: 2.4mm 0 2.6mm; }
.sl { display: flex; align-items: baseline; gap: 0; }
.sl .num { font-weight: bold; width: 7mm; flex: none; }
.sl .st { font-size: 12.5pt; font-weight: bold; flex: 1; }
.sl .st .pause { font-size: 14pt; padding: 0 1mm; color: #000; }
.sl .rules { font-size: 8.5pt; color: #555; border: 0.6pt solid #999; border-radius: 1mm;
  padding: 0.2mm 1.4mm; margin-left: 2mm; white-space: nowrap; }
.sent .say { margin: 1.4mm 0 0 12mm; font-size: 11.5pt; }
/* sources */
.src p, .src li { font-size: 9.5pt; }
"""


def build(md, pages):
    cats = parse_cards(md)
    if not cats:
        sys.exit("no categories found")
    pg = lambda k: str(pages.get(k, "")) if pages else ""
    toc = "".join(f'<tr><td>{(a + " · ") if a else ""}{b}</td><td class="pg">{pg(k)}</td></tr>'
                  for k, a, b in PARTS)
    cover = f'''<div class="cover">
<h1>American Reactions</h1>
<div class="sub">A pronunciation practice book for live game commentary</div>
<div class="ver">Made from playbook/reactions-list.md · checked 23 Dec 2026</div>
<h3>Contents</h3><table class="toc">{toc}</table>
<h3>How to use this book</h3>
<ol class="steps">
<li><b>Read Part 1 once.</b> It explains every mark you see in the grey sound boxes.</li>
<li><b>One page a night</b> (Part 2 has the plan). Say every example 3 times: slow, normal, then with feeling.</li>
<li><b>Tick the small box</b> next to each line after you say it out loud.</li>
<li><b>Use your ears.</b> If a real American on YouGlish (youglish.com, set to US) sounds different from this book, copy the American.</li>
</ol></div>'''

    def ptitle(k):
        a, b = next((a, b) for kk, a, b in PARTS if kk == k)
        return f'<div class="ptitle"><div class="pn">{a or "&nbsp;"}</div><h2>{b}</h2></div>'

    rules = md_html(section(md, "How to read the pronunciation"))
    p1 = f'<div class="part">{ptitle("p1")}{rules}</div>'

    nights = [f"{c['n']}. {inline(c['title'])}" for c in cats] + \
             ["Connected sentences: A. 20 short sentences", "Connected sentences: B. 10 long sentences + C"]
    nrows = "".join(f'<tr><td class="ck"></td><td>Night {i + 1}</td><td><b>{t}</b></td></tr>'
                    for i, t in enumerate(nights))
    quick = md_html(section(md, "Quick card"))
    p2 = (f'<div class="part">{ptitle("p2")}<h3>{len(nights)}-night plan</h3>'
          '<p>One part a night. Say every example 3 times: slow, normal, then with feeling. Tick the night when it is done. '
          'Then start again from Night 1: the second round is faster.</p>'
          f'<table class="plan">{nrows}</table>'
          f'<div style="break-before: page"></div><h3>Quick card: keep this next to your screen while you record</h3>{quick}</div>')

    p3 = (f'<div class="part">{ptitle("p3")}'
          '<p>86 reactions in 14 groups, one group per page. This is how to read a card:</p>'
          '<ul class="dots">'
          '<li><b>Big word at the top</b> = the reaction. <b>MY WORD</b> = one of your 4 signature words: say these the most. '
          '<b>US TOP</b> = the growing US channels use it a lot. A thick border = a signature word.</li>'
          '<li><b>Grey box</b> = how it sounds. CAPS = the strong part. Dashes = say it as one word. '
          '(t) = stop T. All the marks are explained in Part 1.</li>'
          '<li><b>Tone</b> = voice down (calm, sure) or up (surprised, asking). <b>Tip</b> = the one thing to watch.</li>'
          '<li><b>3 example lines</b> with a box: say each one out loud 3 times, then tick it.</li>'
          '<li>The rule for every reaction: <b>say the word, then say what you see.</b> '
          '"Look at that. The whole floor is clean."</li></ul></div>')
    body = p3 + "".join(
        '<section class="cat">'
        + f'<h2 class="cath"><span>{c["n"]}</span>{inline(c["title"])}</h2><div class="grid">'
        + "".join(card_html(x) for x in c["cards"]) + "</div></section>"
        for i, c in enumerate(cats))

    con = md_html(section(md, "Connected sentences"))
    p4 = f'<div class="part">{ptitle("p4")}{con}</div>'
    src = md_html(section(md, "Sources"))
    p5 = f'<div class="part src">{ptitle("p5")}{src}</div>'
    return (f'<!doctype html><html><head><meta charset="utf-8"><title>American Reactions</title>'
            f'<style>{CSS}</style></head><body>{cover}{p1}{p2}{body}{p4}{p5}</body></html>'), cats


def render(doc):
    with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False) as f:
        f.write(doc)
        tmp = f.name
    subprocess.run(["google-chrome", "--headless=new", "--no-pdf-header-footer",
                    f"--print-to-pdf={OUT}", f"file://{tmp}"],
                   check=True, capture_output=True, timeout=180)


def find_pages():
    """Page number where each part title appears (from the first build)."""
    txt = subprocess.run(["pdftotext", "-layout", str(OUT), "-"], capture_output=True, text=True,
                         check=True).stdout
    pages, found = txt.split("\f"), {}
    for k, a, b in PARTS:
        for i, p in enumerate(pages[1:], start=2):         # page 1 is the cover (contents)
            if re.search(r"^\s*" + re.escape(b) + r"\s*$", p, re.M):
                found[k] = i
                break
    return found


def main():
    md = SRC.read_text()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    doc, cats = build(md, None)
    render(doc)
    pages = find_pages()
    doc, cats = build(md, pages)
    render(doc)
    if find_pages() != pages:
        print("warning: contents page numbers moved on the second build")
    print(f"{OUT} ({sum(len(c['cards']) for c in cats)} cards, {len(cats)} categories, parts at pages {pages})")


if __name__ == "__main__":
    main()
