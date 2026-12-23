# -*- coding: utf-8 -*-
"""Draws the README charts from the repository's own data (the example review, examples/planted.md, review.py).

    python assets/make_charts.py

The SVGs follow the viewer's light or dark theme (prefers-color-scheme), so one file serves both.
"""
import json, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
EX = ROOT / "examples" / "review" / "sample"
sys.path.insert(0, str(ROOT / "scripts"))
import review as R  # noqa: E402

STYLE = """<style>
  :root { --bg:#FAF7F0; --ink:#1A1A1A; --muted:#6B6457; --rule:#D9D1C1; --red:#C42021; --gold:#A8842F; --teal:#2E5A55; --soft:#EFE8DA; }
  @media (prefers-color-scheme: dark) {
    :root { --bg:#111113; --ink:#EDE4D3; --muted:#A79F90; --rule:#34312C; --red:#E0473F; --gold:#C8A24A; --teal:#6FA39B; --soft:#1C1B19; }
  }
  .bg { fill: var(--bg); } .ink { fill: var(--ink); } .muted { fill: var(--muted); } .red { fill: var(--red); }
  .gold { fill: var(--gold); } .teal { fill: var(--teal); } .soft { fill: var(--soft); }
  .line { stroke: var(--rule); stroke-width: 1; fill: none; } .arrow { stroke: var(--muted); stroke-width: 1.5; fill: none; }
  .serif { font-family: Georgia, 'Times New Roman', 'Noto Serif', serif; }
  .sans { font-family: -apple-system, 'Segoe UI', Helvetica, Arial, 'Noto Sans', sans-serif; }
</style>"""


def svg(w, h, body, title):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" '
            f'aria-label="{title}"><title>{title}</title>{STYLE}<rect class="bg" width="{w}" height="{h}" rx="14"/>{body}</svg>\n')


def t(x, y, s, cls="ink sans", size=14, anchor="start", weight="normal"):
    s = s.replace("&", "&amp;").replace("<", "&lt;")
    return f'<text x="{x}" y="{y}" class="{cls}" font-size="{size}" text-anchor="{anchor}" font-weight="{weight}">{s}</text>'


def gate_checks():
    """Number of distinct checks the gate can run, read from the code."""
    src = (ROOT / "scripts" / "review.py").read_text(encoding="utf-8")
    body = src[src.index("def cmd_gate"):src.index("def cmd_resume")]
    return len(set(re.findall(r'check\("([a-z\-]+)"', body)))


def planted():
    rows = re.findall(r"^\| (\d+) \| ([^|]+?) \| [^|]*\| (engine|pointed|read) \|", (ROOT / "examples" / "planted.md").read_text(encoding="utf-8"), re.M)
    return [(int(n), name, how) for n, name, how in rows]


def banner():
    sc = json.loads((EX / "temp" / "score.json").read_text(encoding="utf-8"))
    b = [t(48, 92, "academic-review", "ink serif", 52, weight="bold"),
         t(50, 128, "A referee who checks everything: every reference, every number,", "muted sans", 18),
         t(50, 152, "every claim's status, and the controversy the text left out.", "muted sans", 18),
         '<rect class="red" x="50" y="172" width="64" height="3"/>',
         t(50, 214, "exists · metadata · retracted · supports · status · disputed · reasoning · AI signals", "ink serif", 15)]
    stats = [(str(len(R.VERDICTS)), "verdicts, each with evidence"), (str(gate_checks()), "checks in the final gate"),
             ("4", "levels per reference"), (f"{sc['overall']:.0f}/100", "the example's computed grade")]
    for i, (n, lab) in enumerate(stats):
        cx = 820 + (i % 2) * 190
        cy = 52 + (i // 2) * 92
        b.append(t(cx, cy + 36, n, "red serif", 40, weight="bold"))
        b.append(t(cx, cy + 58, lab, "muted sans", 13))
    return svg(1200, 250, "".join(b), "academic-review: what it checks and key numbers")


def pipeline():
    steps = [("0", "Intake", "freeze the text"), ("1", "Inventory", "claims ledger"), ("2", "References", "4 levels"),
             ("3", "Verify", "neutral questions"), ("4", "Status", "and controversy"), ("5", "Coherence", "and statistics"),
             ("6", "AI signals", "not in the grade"), ("7", "Score", "and report"), ("8", "Rewrite", "only if asked"),
             ("9", "Gate", f"{gate_checks()} checks")]
    W = 1200
    b = [t(40, 46, "Ten steps: the script counts, the model judges", "ink serif", 24, weight="bold"),
         t(40, 70, "Red steps are mechanical (review.py); the rest are the reviewer's reading, written to a ledger the next step checks.",
           "muted sans", 13)]
    hard = {"0", "1", "2", "6", "7", "9"}
    per_row = 5
    for i, (n, name, sub) in enumerate(steps):
        r, c = divmod(i, per_row)
        x = 40 + c * 228
        y = 100 + r * 98
        b.append(f'<rect x="{x}" y="{y}" width="208" height="70" rx="10" class="{"red" if n in hard else "soft"}"/>')
        tc = "bg" if n in hard else "ink"
        b.append(t(x + 14, y + 26, n, f"{tc} serif", 18, weight="bold"))
        b.append(t(x + 42, y + 26, name, f"{tc} sans", 15, weight="bold"))
        b.append(t(x + 14, y + 54, sub, f"{tc} sans", 12))
        if c < per_row - 1 and i < len(steps) - 1:
            b.append(f'<path d="M{x + 209} {y + 35} l18 0" class="arrow"/>')
    b.append(t(40, 300, "Light checks central claims, labels, schemes, quotations and anonymous authority; standard checks every row; "
                        "deep also reads every central source in full.", "muted sans", 12))
    return svg(W, 320, "".join(b), "The review pipeline")


def references():
    levels = [("1", "Exists?", "Crossref by DOI, or a bibliographic match; doi.org for DataCite", "engine", "R6: DOI registered nowhere"),
              ("2", "Metadata match?", "authors, year, title and venue belong to one work", "engine", "Azevedo cited as 2007, entry 2009"),
              ("3", "Retracted or corrected?", "Crossref, OpenAlex and MEDLINE notices", "engine", "R3 retracted 2010; R4 corrected 2018"),
              ("4", "Says what the sentence says?", "the reviewer reads the source where the text leans on it", "reviewer", "R1, R4, R5 cited for what they do not say")]
    W, H = 1200, 400
    b = [t(40, 46, "Four ways a reference fails, from easy to find to the one that matters most", "ink serif", 24, weight="bold"),
         t(40, 70, "Levels 1 to 3 are mechanical. Level 4 needs a reader: a real paper cited for what it does not say passes every other check.", "muted sans", 13)]
    for i, (n, q, how, who, ex) in enumerate(levels):
        y = 100 + i * 72
        mech = who == "engine"
        b.append(f'<rect x="40" y="{y}" width="1120" height="60" rx="10" class="{"soft" if mech else "red"}"/>')
        tc = "ink" if mech else "bg"
        b.append(t(60, y + 38, n, f"{tc} serif", 26, weight="bold"))
        b.append(t(100, y + 26, q, f"{tc} sans", 16, weight="bold"))
        b.append(t(100, y + 47, how, f"{tc} sans", 12))
        b.append(t(700, y + 26, "checked by the " + who, f"{tc} sans", 12, weight="bold"))
        b.append(t(700, y + 47, "in the example: " + ex, f"{tc} sans", 12))
    b.append(t(40, 392, "Plus, for every list: citations with no entry, entries never cited, duplicates, one DOI on two works, "
                        "access dates of 1970: signatures of a list built by a tool.", "muted sans", 12))
    return svg(W, H + 10, "".join(b), "Four levels of reference checking")


def planted_chart():
    rows = planted()
    groups = [("engine", "The engine flags it", "teal"), ("pointed", "A sweep points, the reviewer judges", "gold"),
              ("read", "Only reading the source finds it", "red")]
    W = 1200
    H = 110 + 26 * len(rows) + 3 * 34 + 30
    b = [t(40, 46, f"The example: {len(rows)} planted errors, and what found each one", "ink serif", 24, weight="bold"),
         t(40, 70, "One article written with known errors (examples/planted.md). It shows where the work is done; it is not a benchmark.",
           "muted sans", 13)]
    y = 104
    for key, label, col in groups:
        items = [r for r in rows if r[2] == key]
        b.append(f'<rect x="40" y="{y - 16}" width="12" height="20" rx="3" class="{col}"/>')
        b.append(t(62, y, f"{label} · {len(items)}", "ink sans", 15, weight="bold"))
        y += 30
        for n, name, _ in items:
            b.append(t(62, y, f"{n}.", "muted sans", 13))
            b.append(t(92, y, name, "ink sans", 13))
            b.append(f'<line x1="62" y1="{y + 8}" x2="1160" y2="{y + 8}" class="line"/>')
            y += 26
        y += 8
    return svg(W, y + 10, "".join(b), "Planted errors in the example and how each was found")


def sample_chart():
    sc = json.loads((EX / "temp" / "score.json").read_text(encoding="utf-8"))
    dims = [("Accuracy", "accuracy", "40%"), ("Status", "status", "25%"), ("Bibliography", "bibliography", "25%"),
            ("Verifiability", "verifiability", "10%")]
    W, H = 1200, 480
    b = [t(40, 46, f"The example's grade: {sc['overall']} of 100, {sc['label']}", "ink serif", 24, weight="bold"),
         t(40, 70, "Computed by review.py score from the ledgers, never typed by the reviewer. Bands: 90 solid · 75 sound, with fixes · "
                   "50 needs major revision.", "muted sans", 13)]
    x0, bw = 250, 820
    for i, (name, key, wt) in enumerate(dims):
        y = 104 + i * 46
        v = sc["dimensions"][key] or 0
        col = "teal" if v >= 75 else ("gold" if v >= 50 else "red")
        b.append(t(40, y + 20, f"{name} ({wt})", "ink sans", 14))
        b.append(f'<rect x="{x0}" y="{y + 4}" width="{bw}" height="22" rx="4" class="soft"/>')
        b.append(f'<rect x="{x0}" y="{y + 4}" width="{bw * v / 100:.1f}" height="22" rx="4" class="{col}"/>')
        b.append(t(x0 + bw + 14, y + 21, f"{v:.1f}", "ink sans", 14, weight="bold"))
    for g in (50, 75, 90):
        gx = x0 + bw * g / 100
        b.append(f'<line x1="{gx:.1f}" y1="100" x2="{gx:.1f}" y2="290" class="line" stroke-dasharray="3 4"/>')
    counts = [(k, v) for k, v in sc["counts"].items() if v and k != "?"]
    total = sum(v for _, v in counts)
    b.append(t(40, 330, f"{total} claims and theses, by verdict", "ink sans", 15, weight="bold"))
    x = 40
    pal = {"confirmed": "teal", "unverifiable": "soft", "disputed": "gold", "status-promoted": "gold", "caveat-lost": "gold"}
    for k, v in counts:
        w = 1120 * v / total
        b.append(f'<rect x="{x:.1f}" y="344" width="{w - 3:.1f}" height="30" rx="4" class="{pal.get(k, "red")}"/>')
        x += w
    lx, ly = 40, 400
    for k, v in counts:
        label = f"{k} {v}"
        wd = 26 + 7.2 * len(label)
        if lx + wd > 1160:
            lx, ly = 40, ly + 22
        b.append(f'<rect x="{lx}" y="{ly - 11}" width="12" height="12" rx="2" class="{pal.get(k, "red")}"/>')
        b.append(t(lx + 18, ly, label, "ink sans", 12))
        lx += wd
    b.append(t(40, 456, "Signs of AI writing (meter: " + str((sc.get("ai_signals") or {}).get("per_1000")) +
                        " points per 1,000 words) are reported in their own section and never enter the grade.", "muted sans", 12))
    return svg(W, H, "".join(b), "Grades of the example review")


def trio():
    W, H = 1200, 360
    b = [t(40, 46, "Three sister skills, one standard of evidence", "ink serif", 24, weight="bold"),
         t(40, 70, "Each works alone. Installed together, each calls the others where they are better.", "muted sans", 13)]
    boxes = [(40, "Rigorous-Research", "writes research", ["22 scholarly indexes", "legal open-access full text", "every claim tied to a note"]),
             (430, "Academic-Review", "reviews a finished text", ["references at 4 levels", "claims, status, controversy", "graded report, gate"]),
             (820, "Humanize-Text", "fixes the voice", ["AI-tell meter, 11 languages", "fact guard between versions", "status test"])]
    for x, name, role, items in boxes:
        mid = name == "Academic-Review"
        b.append(f'<rect x="{x}" y="100" width="340" height="170" rx="12" class="{"red" if mid else "soft"}"/>')
        tc = "bg" if mid else "ink"
        b.append(t(x + 20, 134, name, f"{tc} serif", 22, weight="bold"))
        b.append(t(x + 20, 158, role, f"{tc} sans", 13))
        for j, it in enumerate(items):
            b.append(t(x + 20, 196 + j * 24, "· " + it, f"{tc} sans", 13))
    b.append('<path d="M380 160 l50 0" class="arrow"/><path d="M422 154 l8 6 l-8 6" class="arrow"/>')
    b.append('<path d="M820 160 l-50 0" class="arrow"/><path d="M778 154 l-8 6 l8 6" class="arrow"/>')
    b.append(t(40, 304, "Research → review: the reviewer finds and reads sources with Rigorous-Research (scholar, fulltext, fetch); "
                        "its cross-check profile uses the same verdicts.", "muted sans", 12))
    b.append(t(40, 324, "Review → voice: the reviewer measures AI signals with Humanize-Text's meter, and the corrected version must pass "
                        "its fact guard and regression check.", "muted sans", 12))
    b.append(t(40, 344, "Same method in all three: status questions, erosion patterns, neutral questions, a caveat that adds a fact.",
               "muted sans", 12))
    return svg(W, H + 10, "".join(b), "The three sister skills")


def main():
    out = {"banner.svg": banner(), "pipeline.svg": pipeline(), "references.svg": references(),
           "planted.svg": planted_chart(), "sample.svg": sample_chart(), "trio.svg": trio()}
    for name, s in out.items():
        with open(HERE / name, "w", encoding="utf-8", newline="\n") as f:
            f.write(s)
        print("wrote", name)


if __name__ == "__main__":
    main()
