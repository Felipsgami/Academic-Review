#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
review.py · local engine of the academic-review skill (Python 3.9+, standard library only)

The model reads and judges; this script extracts, counts, checks identifiers and refuses to let
a report through until its ledgers are complete.

  init <file> [--tag T] [--level light|standard|deep] [--lang xx] [--genre G] [--rewrite]
                                  workspace review/<tag>/ with the original frozen
  siblings                        which sister skills are installed, and where
  inventory <tag>                 checkable claims → claims.md; status sweeps → temp/inventory.md
  refs <tag> [--offline]          every reference: existence, metadata, retraction or correction;
                                  citations against the reference list → temp/references.md;
                                  registered trials behind them → temp/trials.md
  signals <tag>                   signs of AI writing → temp/ai-signals.md (Humanize-Text's meter
                                  when installed)
  score <tag>                     grades per dimension, computed from the ledgers
  facts <before> <after>          what entered and left between two versions
  gate <tag>                      the report (and the revision, if any) against every check
  resume [tag]                    where a review stands and what comes next

The workspace is ./review in the current folder, or REVIEW_DIR.
"""
import argparse, datetime, hashlib, html, json, os, re, subprocess, sys, time, unicodedata, zipfile
from pathlib import Path
from urllib.parse import quote, urlencode
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

HERE = Path(__file__).resolve().parent
VERSION = "1.1.0"
LEVELS = ("light", "standard", "deep")
VERDICTS = ("confirmed", "caveat-lost", "status-promoted", "disputed", "number-differs", "wrong-attribution",
            "source-does-not-say", "source-not-found", "outdated", "false", "unverifiable")
PROBLEM = tuple(v for v in VERDICTS if v not in ("confirmed", "unverifiable"))
MUST_FIX = ("false", "source-not-found", "source-does-not-say", "number-differs", "wrong-attribution",
            "status-promoted", "caveat-lost", "outdated", "disputed")
SECTIONS = ("summary", "scores", "claims", "references", "status", "controversies", "coherence",
            "ai-signals", "corrections", "unverified", "method")


def root():
    return Path(os.environ.get("REVIEW_DIR") or "review")


def ws(tag):
    p = root() / tag
    if not (p / "run.json").exists():
        sys.exit(f"no review '{tag}' in {root()} (run init first, or set REVIEW_DIR)")
    return p


def read(p):
    return Path(p).read_text(encoding="utf-8-sig", errors="replace")


def write(p, text):
    Path(p).parent.mkdir(parents=True, exist_ok=True)
    with open(p, "w", encoding="utf-8", newline="\n") as f:   # Path.write_text takes newline= only from 3.10
        f.write(text)


def load_run(w):
    return json.loads(read(w / "run.json"))


def save_run(w, run):
    write(w / "run.json", json.dumps(run, ensure_ascii=False, indent=1) + "\n")


def fold(t):
    return "".join(c for c in unicodedata.normalize("NFKD", t or "") if not unicodedata.combining(c)).lower()


def sha(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


# ─────────────── sister skills ───────────────
SIBLINGS = {"humanize-text": ("HUMANIZE_TEXT_DIR", "scripts/scan.py"),
            "rigorous-research": ("RIGOROUS_RESEARCH_DIR", "scripts/research.py")}


def sibling(name):
    """Folder of a sister skill, or None. Looked for: the environment variable, next to this skill
    (any capitalisation), the usual skills folders of each agent, then plugin caches."""
    env, rel = SIBLINGS[name]
    names = {name, "-".join(p.capitalize() for p in name.split("-"))}  # humanize-text, Humanize-Text (a GitHub clone)
    home = Path.home()
    cands = [os.environ.get(env)]
    cands += [HERE.parent.parent / n for n in names]
    for base in (".claude/skills", ".agents/skills", ".codex/skills", ".cursor/skills", ".gemini/skills", "skills"):
        cands += [home / base / n for n in names]
    for c in cands:
        if c and (Path(c) / rel).exists():
            return Path(c).resolve()
    plug = home / ".claude" / "plugins"
    if plug.is_dir():
        for dirpath, dirnames, _ in os.walk(plug):
            if dirpath.count(os.sep) - str(plug).count(os.sep) > 6:
                dirnames[:] = []
                continue
            for d in dirnames:
                if fold(d) == name and (Path(dirpath) / d / rel).exists():
                    return (Path(dirpath) / d).resolve()
    return None


def cmd_siblings(a):
    for name, (env, rel) in SIBLINGS.items():
        p = sibling(name)
        print(f"{name:<18} {'found: ' + str(p) if p else 'not found (set ' + env + ' or install it next to this skill)'}")
    print("\nWithout Humanize-Text the AI-signal pass uses the built-in hard rules only; without Rigorous-Research"
          "\nverification uses the agent's own web search and fetch, and full text is looked up by hand.")


def run_sibling(name, args, timeout=600):
    p = sibling(name)
    if not p:
        return None
    script = p / SIBLINGS[name][1]
    r = subprocess.run([sys.executable, str(script)] + [str(x) for x in args], capture_output=True, text=True,
                       encoding="utf-8", errors="replace", timeout=timeout)
    return r


# ─────────────── intake ───────────────
W_NS = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


def docx_md(path):
    import xml.etree.ElementTree as ET
    with zipfile.ZipFile(path) as z:
        root_el = ET.fromstring(z.read("word/document.xml"))
    out = []
    for p in root_el.iter(W_NS + "p"):
        style = ""
        ppr = p.find(W_NS + "pPr")
        if ppr is not None:
            ps = ppr.find(W_NS + "pStyle")
            if ps is not None:
                style = ps.get(W_NS + "val", "")
        parts = []
        for el in p.iter():
            if el.tag == W_NS + "t":
                parts.append(el.text or "")
            elif el.tag == W_NS + "tab":
                parts.append("\t")
            elif el.tag in (W_NS + "br", W_NS + "cr"):
                parts.append("\n")
        text = "".join(parts).strip()
        if not text:
            continue
        m = re.match(r"(?i)(heading|título|titulo|überschrift|titre)\s*(\d)", style)
        if m:
            text = "#" * min(6, int(m.group(2))) + " " + text
        elif re.match(r"(?i)^title$", style):
            text = "# " + text
        elif ppr is not None and ppr.find(W_NS + "numPr") is not None:
            text = "- " + text
        out.append(text)
    return "\n\n".join(out) + "\n"


def html_md(src):
    src = re.sub(r"(?is)<(script|style|nav|head)\b.*?</\1>", " ", src)
    src = re.sub(r"(?i)<h([1-6])[^>]*>", lambda m: "\n\n" + "#" * int(m.group(1)) + " ", src)
    src = re.sub(r"(?i)</?(p|div|br|li|tr|blockquote|section|article)\b[^>]*>", "\n\n", src)
    t = html.unescape(re.sub(r"<[^>]+>", "", src))
    t = re.sub(r"[ \t\r\f\v ]+", " ", t)
    return re.sub(r"\n\s*\n+", "\n\n", t).strip() + "\n"


def pdf_md(path):
    try:
        import fitz  # PyMuPDF
        with fitz.open(path) as doc:
            return "\n\n".join(b[4].strip() for page in doc for b in page.get_text("blocks") if b[6] == 0) + "\n"
    except ImportError:
        pass
    try:
        from markitdown import MarkItDown
        return MarkItDown().convert(str(path)).text_content
    except Exception:
        pass
    sys.exit("PDF needs PyMuPDF (pip install pymupdf) or markitdown, or convert it to .md first "
             "(Rigorous-Research: research.py read <file.pdf>).")


def to_markdown(path):
    ext = path.suffix.lower()
    if ext == ".docx":
        return docx_md(path)
    if ext in (".html", ".htm"):
        return html_md(read(path))
    if ext == ".pdf":
        return pdf_md(path)
    if ext in (".md", ".markdown", ".txt", ".text", ""):
        return read(path)
    sys.exit(f"unsupported format {ext}: convert to .md, .docx, .pdf, .html or .txt first")


def slug(s):
    s = re.sub(r"[^a-z0-9]+", "-", fold(s)).strip("-")
    return s[:40] or "review"


def cmd_init(a):
    src = Path(a.file)
    if not src.exists():
        sys.exit(f"not found: {src}")
    text = to_markdown(src)
    tag = a.tag or slug(src.stem)
    base = tag
    i = 2
    while (root() / tag).exists():
        tag = f"{base}-{i}"
        i += 1
    w = root() / tag
    (w / "sources").mkdir(parents=True)
    (w / "temp").mkdir()
    write(w / "original.md", text)
    run = {"tag": tag, "source": src.name, "sha256": sha(text), "level": a.level, "lang": a.lang or "",
           "genre": a.genre, "rewrite": bool(a.rewrite), "created": datetime.date.today().isoformat(),
           "version": VERSION, "words": len(re.findall(r"\w+", text))}
    save_run(w, run)
    if not (w / "query.md").exists():
        write(w / "query.md", "<!-- The user's request, word for word. It is law for every step. -->\n")
    print(f"review '{tag}' created in {w}\n  original.md: {run['words']} words, frozen (sha256 {run['sha256'][:12]}…)"
          f"\n  level {a.level} · genre {a.genre} · rewrite {'requested' if a.rewrite else 'not requested'}"
          f"\nnext: write the user's request in {w / 'query.md'}, then `review.py inventory {tag}`")


# ─────────────── text units ───────────────
REF_HEAD = re.compile(
    r"^(#{1,6})\s*(?:\d+[.)]?\s*)?(?:references?|reference list|bibliography|works cited|literature cited|sources|notes and references|"
    r"refer[eê]ncias(?: bibliogr[aá]ficas)?|bibliografia|fontes|referencias(?: bibliogr[aá]ficas)?|bibliograf[ií]a|obras citadas|"
    r"r[ée]f[ée]rences(?: bibliographiques)?|bibliographie|literatur(?:verzeichnis)?|quellen(?:verzeichnis)?|quellenangaben)\s*:?\s*$",
    re.I)
PROTECT = re.compile(r"\b(et al|e\.g|i\.e|cf|vs|pp?|vol|nos?|fig|figs|ed|eds|dr|mr|mrs|ms|prof|st|jr|sr|ca|approx|op|cit|ibid|"
                     r"etc|sra?|séc|sec|cap|art|ex|n\.d|s\.d|trad|org|orgs|coord|dir|hrsg|vgl|bzw|z\.b|u\.a|d\.h|S)\.", re.I)
SPLIT = re.compile(r"(?<=[.!?…])[\"”»’)\]]*\s+(?=[\"“«(\[¿¡]?[A-ZÀ-ÝÁÉÍÓÚÂÊÔÃÕÇ0-9])")


def body_and_refs(text):
    """(body lines with their numbers, reference lines). Front matter and code are blanked."""
    lines = text.splitlines()
    out, in_code, in_fm = [], False, False
    for i, ln in enumerate(lines):
        if i == 0 and ln.strip() == "---":
            in_fm = True
            out.append("")
            continue
        if in_fm:
            if ln.strip() in ("---", "..."):
                in_fm = False
            out.append("")
            continue
        if ln.lstrip().startswith(("```", "~~~")):
            in_code = not in_code
            out.append("")
            continue
        out.append("" if in_code else ln)
    start, level = None, 0
    for i, ln in enumerate(out):
        m = REF_HEAD.match(ln.strip())
        if m:
            start, level = i, len(m.group(1))
            break
    if start is None:
        return list(enumerate(out, 1)), []
    end = len(out)
    for j in range(start + 1, len(out)):
        m = re.match(r"^(#{1,6})\s", out[j])
        if m and len(m.group(1)) <= level:
            end = j
            break
    body = [(i + 1, ln) for i, ln in enumerate(out) if not (start <= i < end)]
    return body, [(i + 1, out[i]) for i in range(start + 1, end)]


def units(body):
    """Sentences (and table rows), each with the line it starts on. Headings are skipped."""
    res, para, starts = [], [], []

    def flush():
        nonlocal para, starts
        if para:
            t = " ".join(text for _, text in para)
            t = PROTECT.sub(lambda m: m.group(0).replace(".", "․"), t)
            pos = 0
            for s in SPLIT.split(t):
                at = t.find(s, pos)
                pos = at + len(s) if at >= 0 else pos
                line = para[0][0]
                for off, (n, _) in zip(starts, para):
                    if off <= max(at, 0):
                        line = n
                s = s.replace("․", ".").strip()
                if len(re.findall(r"\w+", s)) >= 3:
                    res.append((line, s))
        para, starts = [], []

    for n, ln in body:
        s = ln.strip()
        if not s or re.match(r"^#{1,6}\s", s) or re.match(r"^[-*_]{3,}$", s):
            flush()
            continue
        if s.startswith("|"):
            flush()
            if not re.match(r"^\|[\s:|-]+\|?$", s):
                res.append((n, re.sub(r"\s*\|\s*", " | ", s.strip("|")).strip()))
            continue
        s = re.sub(r"^(?:>\s*)+", "", s)
        s = re.sub(r"^(?:[-*+]|\d+[.)])\s+", "", s)
        starts.append(sum(len(x) + 1 for _, x in para))
        para.append((n, s))
    flush()
    return res


# ─────────────── inventory ───────────────
URL_RX = re.compile(r"https?://[^\s<>\"')\]]+")
DOI_RX = re.compile(r"\b10\.\d{4,9}/[^\s\"<>]+", re.I)
CITE_NUM = re.compile(r"\[(\d{1,3}(?:\s*[-–,]\s*\d{1,3})*)\]")
CITE_FOOT = re.compile(r"\[\^([\w-]+)\]")
PAREN = re.compile(r"\(([^()]*?\b(?:1[5-9]\d\d|20\d\d)[a-z]?\b[^()]*)\)")
SURNAME = r"[A-ZÀ-Ý][\w'’\-]+(?:\s(?:van|von|de|da|do|dos|das|del|della|di|du|le|la)\s[A-ZÀ-Ý][\w'’\-]+)?"
NARRATIVE = re.compile(rf"({SURNAME})(?:\s+et\s+al\.?|\s+(?:and|&|e|y|et|und)\s+{SURNAME}|"
                       r"\s+(?:and colleagues|and coworkers|e colegas|e colaboradores|y colaboradores|y colegas|et coll[eè]gues|und Kollegen))?\s+\(((?:1[5-9]\d\d|20\d\d)[a-z]?)[,)]")
NUM_RX = re.compile(r"(?<![\w\-/.^\[])(?:\d{1,3}(?:[.,   ]\d{3})+|\d+)(?:[.,]\d+)?(?!\w)")
QUOTE_RX = re.compile(r"[“\"«„]([^”\"»“]{12,400})[”\"»“]")
LABEL_RX = re.compile(
    r"\b(?:law|rule|principle|effect|syndrome|hypothesis|regra|hip[oó]tese|regla|hip[oó]tesis|r[eè]gle|hypoth[eè]se|Regel|Hypothese|paradox|theorem|lei|princ[ií]pio|efeito|s[ií]ndrome|paradoxo|teorema|ley|efecto|paradoja|"
    r"loi|principe|effet|paradoxe|th[ée]or[eè]me|gesetz|prinzip|effekt|syndrom|paradox|theorem)\b", re.I)
NUMWORD = (r"(?:\d+|two|three|four|five|six|seven|eight|nine|ten|twelve|dois|duas|tr[eê]s|quatro|cinco|seis|sete|oito|nove|dez|doze|"
           r"dos|cuatro|siete|ocho|nueve|diez|deux|trois|quatre|cinq|sept|huit|neuf|dix|douze|zwei|drei|vier|f[uü]nf|sechs|sieben|acht|neun|zehn|zw[oö]lf)")
SCHEME_RX = re.compile(
    rf"\b{NUMWORD}\s+(?:\w+\s+)?(?:stages?|steps?|phases?|levels?|types?|principles?|laws?|pillars?|dimensions?|kinds?|rules?|"
    r"est[aá]gios?|etapas?|fases?|n[ií]veis|n[ií]vel|tipos?|princ[ií]pios?|leis|pilares?|dimens[oõ]es|regras?|"
    r"niveles?|principios?|leyes|reglas?|[ée]tapes?|niveaux?|principes?|lois|piliers?|r[eè]gles?|"
    r"stufen|phasen|ebenen|typen|prinzipien|gesetze|s[aä]ulen|regeln)\b", re.I)
ANON_RX = re.compile(
    r"\b(?:studies|research|science|scientists|experts|researchers|evidence)\s+(?:has\s+|have\s+)?(?:shows?|showed|shown|suggests?|proves?|proved|says?|agrees?|confirms?|indicates?)\b|"
    r"\baccording to (?:science|experts|research|studies)\b|\bit is (?:well[- ])?known that\b|\bit has been (?:shown|proven)\b|"
    r"\b(?:estudos|pesquisas|a ci[eê]ncia|cientistas|especialistas|pesquisadores)\s+(?:j[aá]\s+)?(?:mostram|mostrou|comprovam|comprovou|dizem|afirmam|indicam|sugerem|apontam)\b|"
    r"\bsegundo (?:a ci[eê]ncia|especialistas|estudos)\b|\b[ée] sabido que\b|"
    r"\b(?:los estudios|las investigaciones|la ciencia|los cient[ií]ficos|los expertos)\s+(?:muestran|demuestran|dicen|indican|sugieren)\b|\bseg[uú]n la ciencia\b|"
    r"\b(?:des|les) (?:[ée]tudes|recherches|scientifiques|experts)\s+(?:montrent|d[ée]montrent|disent|indiquent|sugg[eè]rent)\b|\bselon la science\b|"
    r"\b(?:Studien|Forscher|Experten|die Wissenschaft|Untersuchungen)\s+(?:zeigen|belegen|sagen|beweisen|deuten)\b|\blaut (?:der )?Wissenschaft\b", re.I)
ATTRIB_RX = re.compile(
    rf"\b{SURNAME}['’]s\s+(?:[\w,\-]+\s+){{0,3}}(?:law|rule|theory|dialectic|pyramid|hierarchy|model|effect|principle|triad|curve|paradox)\b|"
    rf"\b(?:according to|as|segundo|conforme|de acordo com|seg[uú]n|como (?:dijo|escribi[oó]|disse|escreveu)|selon|comme (?:l'a dit|l'[ée]crit)|laut|wie)\s+({SURNAME})|"
    rf"({SURNAME})\s+(?:argued|showed|demonstrated|proved|claimed|wrote|said|found|coined|defined|famously|"
    r"argumentou|mostrou|demonstrou|provou|afirmou|escreveu|disse|cunhou|definiu|"
    r"argument[oó]|demostr[oó]|afirm[oó]|escribi[oó]|dijo|acu[nñ][oó]|"
    r"a montr[ée]|a d[ée]montr[ée]|a [ée]crit|a dit|a forg[ée]|"
    r"zeigte|bewies|schrieb|sagte|pr[aä]gte|argumentierte)\b")
ABSOLUTE_RX = re.compile(
    r"\b(?:the first|the only|always|never|all|no one|nobody|every|proves?|proven|undeniabl[ey]|definitively|"
    r"o primeiro|a primeira|o [uú]nico|a [uú]nica|sempre|nunca|todos|ningu[eé]m|comprova|prova definitivamente|inquestion[aá]vel|"
    r"el primero|la primera|el [uú]nico|siempre|jam[aá]s|nadie|demuestra definitivamente|"
    r"le premier|la premi[eè]re|le seul|toujours|jamais|personne|prouve|"
    r"der erste|die erste|der einzige|immer|niemals|alle|niemand|beweist)\b", re.I)
COPULA_RX = re.compile(
    r"\b(?:is|are|was|é|são|era|es|son|est|sont|ist|sind)\s+(?:literally\s+|simply\s+|nothing (?:but|more than)\s+|essentially\s+|"
    r"literalmente\s+|apenas\s+|nada mais (?:que|do que)\s+|essencialmente\s+|simplemente\s+|simplement\s+|einfach\s+)?"
    r"(?:a|an|the|um|uma|o|a|un|una|el|la|une|le|ein|eine|der|die|das)\s+(?:\w+\s+){0,2}"
    r"(?:machine|computer|code|program|software|algorithm|engine|switchboard|network|mirror|theater|theatre|map|hardware|"
    r"m[aá]quina|computador|c[oó]digo|programa|algoritmo|motor|rede|espelho|teatro|mapa|"
    r"m[aá]quina|ordenador|red|espejo|"
    r"machine|ordinateur|programme|algorithme|moteur|r[ée]seau|miroir|th[ée][aâ]tre|carte|"
    r"Maschine|Computer|Programm|Algorithmus|Motor|Netzwerk|Spiegel|Theater|Karte)\b", re.I)
AGENCY_RX = re.compile(
    r"\b(?:the |a |an |o |a |os |as |el |la |los |las |le |la |les |der |die |das )?"
    r"(?:genes?|algorithms?|evolution|nature|the brain|brain|market|system|model|dna|universe|"
    r"genes?|algoritmos?|evolu[çc][aã]o|natureza|c[eé]rebro|mercado|sistema|modelo|universo|"
    r"evoluci[oó]n|naturaleza|cerebro|"
    r"g[eè]nes?|algorithmes?|[ée]volution|cerveau|march[ée]|syst[eè]me|mod[eè]le|univers|"
    r"Gene?|Algorithm(?:us|en)|Evolution|Natur|Gehirn|Markt|System|Modell|Universum)\s+"
    r"(?:\w+\s+)?(?:wants?|seeks?|decides?|tries|chooses?|knows?|wishes|intends?|aims?|desires?|"
    r"quer(?:em)?|busca(?:m)?|decide(?:m)?|tenta(?:m)?|escolhe(?:m)?|sabe(?:m)?|deseja(?:m)?|pretende(?:m)?|"
    r"quiere(?:n)?|busca(?:n)?|decide(?:n)?|intenta(?:n)?|elige(?:n)?|"
    r"veut|veulent|cherche(?:nt)?|d[ée]cide(?:nt)?|choisit|sait|"
    r"will|wollen|sucht|suchen|entscheidet|entscheiden|w[aä]hlt|wei[sß])\b", re.I)
HEDGE_RX = re.compile(
    r"\b(?:may|might|could|suggests?|preliminary|limited|uncertain|unclear|tentative|debated|disputed|contested|"
    r"pode|podem|poderia|sugere|sugerem|preliminar(?:es)?|limitad[oa]s?|incert[oa]|controvers[oa]|disputad[oa]|"
    r"puede|pueden|podr[ií]a|sugiere|limitad[oa]s?|incierto|discutido|"
    r"peut|peuvent|pourrait|sugg[eè]re|pr[ée]liminaire|limit[ée]e?s?|incertain|d[ée]battu|contest[ée]|"
    r"kann|k[oö]nnte|deutet|vorl[aä]ufig|begrenzt|unsicher|umstritten)\b", re.I)
CLOSING_HEAD = re.compile(r"(?i)^#{1,6}\s*(?:\d+[.)]?\s*)?(?:limitations?|limits|gaps?|identified gap|caveats|conclusions?|"
                          r"limita[çc][oõ]es|lacunas?|lacuna identificada|ressalvas|conclus[aãoõ]es?|limitaciones|"
                          r"limites|conclusiones?|lacunes?|conclusion|limitationen|grenzen|fazit|schlussfolgerung)")
CHATBOT_RX = re.compile(
    r"oaicite|contentReference|turn\d+(?:search|news|view)\d+|【\d+†[^】]*】|utm_source=chatgpt\.com|\[cite:\s*\d+\]|\[web:\d+\]|"
    r":::writing\{|As an AI(?: language model)?|as of my (?:last|knowledge) (?:update|cutoff)|I hope this helps|"
    r"Certainly! Here|Great question|Como (?:um|uma) (?:modelo de linguagem|IA)|Espero que (?:isso|isto) ajude|Claro! Aqui", re.I)
PLACEHOLDER_RX = re.compile(r"\[(?:Your Name|Seu Nome|Author|Autor|Insert[^\]]{0,40}|Inserir[^\]]{0,40}|citation needed|"
                            r"fonte|source|ref)\]|\bINSERT_[A-Z_]+\b|\b(?:19|20)\d\d-XX-XX\b|\bXX/XX/(?:19|20)\d\d\b", re.I)
PROCESS_RX = re.compile(r"verbosity control|self-critique|cross-validation test|word count\s*:|tier [ABC] count|"
                        r"controle de prolixidade|autocr[ií]tica obrigat[oó]ria|teste de valida[çc][aã]o cruzada|"
                        r"contagem de tiers|note to (?:the )?(?:editor|AI|model)|nota para (?:o )?(?:editor|modelo)", re.I)


def norm_num(s):
    s = s.replace(" ", "").replace(" ", "").replace(" ", "")
    if re.fullmatch(r"\d{1,3}(?:[.,]\d{3})+", s):
        return s.replace(".", "").replace(",", "")
    return s.replace(",", ".")


def strip_ids(s):
    """Masks what is not a claim figure: URLs, DOIs, numeric citations, footnote marks, author-year citations."""
    s = URL_RX.sub(" ", s)
    s = DOI_RX.sub(" ", s)
    s = CITE_NUM.sub(" ", s)
    s = CITE_FOOT.sub(" ", s)
    s = PAREN.sub(lambda m: " " if re.search(r"[A-ZÀ-Ý]", m.group(1)) else m.group(0), s)
    return s


def triggers(s):
    kinds = []
    plain = strip_ids(s)
    nums = [n for n in NUM_RX.findall(plain)]
    years = [n for n in nums if re.fullmatch(r"1[5-9]\d\d|20\d\d", n)]
    if len(years) < len(nums):
        kinds.append("number")
    if years:
        kinds.append("date")
    if CITE_NUM.search(s) or CITE_FOOT.search(s) or any(re.search(r"[A-ZÀ-Ý]", m) for m in PAREN.findall(s)) or NARRATIVE.search(s):
        kinds.append("cited")
    if QUOTE_RX.search(s):
        kinds.append("quotation")
    if LABEL_RX.search(s) and re.search(r"[A-ZÀ-Ý]\w+", s[1:]):
        kinds.append("label")
    if SCHEME_RX.search(s):
        kinds.append("scheme")
    if ANON_RX.search(s):
        kinds.append("anonymous")
    if ATTRIB_RX.search(s):
        kinds.append("attribution")
    return kinds


def cell(s, n=240):
    s = re.sub(r"\s+", " ", s).strip()
    if len(s) > n:
        s = s[: n - 1] + "…"
    return s.replace("|", "\\|")


LEDGER_HEAD = ("| ID | Kind | Line | Claim | Verdict | Evidence | Note |\n"
               "|---|---|---|---|---|---|---|\n")


def cmd_inventory(a):
    w = ws(a.tag)
    text = read(w / "original.md")
    body, refl = body_and_refs(text)
    us = units(body)
    rows, sweeps = [], {"copula": [], "agency": [], "absolute": [], "label": [], "scheme": [], "anonymous": []}
    for line, s in us:
        k = triggers(s)
        if k:
            rows.append((line, k, s))
        for name, rx in (("copula", COPULA_RX), ("agency", AGENCY_RX), ("absolute", ABSOLUTE_RX),
                         ("label", LABEL_RX), ("scheme", SCHEME_RX), ("anonymous", ANON_RX)):
            m = rx.search(s)
            if m and (name != "label" or "label" in k):
                sweeps[name].append((line, m.group(0), s))
    path = w / "claims.md"
    if path.exists() and not a.force:
        old = parse_ledger(path)
        if any(r["verdict"] != "?" for r in old):
            sys.exit(f"{path} already has verdicts; rerun with --force to rebuild it (verdicts would be lost)")
    out = ["# Claims ledger", "",
           "<!-- One row per checkable sentence. Fill Verdict with one of: " + " · ".join(VERDICTS) + ".",
           "     Evidence: a source note id (s01), a reference row (R3), a DOI or a URL. 'unverifiable' needs a Note saying",
           "     where you looked (databases, languages, date). Mark central claims with * after the ID (X07*).",
           "     Add the text's central theses as rows of kind 'thesis' (IDs T1, T2...). -->", "", LEDGER_HEAD.rstrip()]
    for i, (line, k, s) in enumerate(rows, 1):
        out.append(f"| X{i:02d} | {', '.join(k)} | {line} | {cell(s)} | ? |  |  |")
    out.append("| T1 | thesis |  | (state the first central thesis here) | ? |  |  |")
    write(path, "\n".join(out) + "\n")

    # status sweeps, numbers, internal consistency, degradation
    rep = [f"# Inventory · {a.tag}", "",
           f"{len(us)} sentences · {len(rows)} checkable (claims.md) · {len(refl)} reference lines", ""]
    labels = {"copula": "Copula with a metaphor noun (is the source saying identity, or function?)",
              "agency": "Agency given to a gene, algorithm, system or abstraction",
              "absolute": "Absolutes (first, only, always, never, proves): check the scope",
              "label": "Named law, effect, principle, syndrome, paradox or theorem (pattern 3: does it exist under that name?)",
              "scheme": "Numbered scheme (pattern 7: does the list exist in the original, and whose is it?)",
              "anonymous": "Anonymous authority (name the source, or it goes)"}
    for name, items in sweeps.items():
        rep.append(f"## {labels[name]} · {len(items)}")
        rep += [f"- line {ln}: **{cell(m, 60)}** · {cell(s, 180)}" for ln, m, s in items[:80]] or ["- none"]
        rep.append("")
    rep += consistency(us)
    rep += caveat_position(text)
    rep += repetition(us)
    hard = [(n, m.group(0)) for n, ln in body for rx in (CHATBOT_RX, PLACEHOLDER_RX, PROCESS_RX) for m in rx.finditer(ln)]
    rep.append(f"## Chatbot residue, placeholders and process notes · {len(hard)}")
    rep += [f"- line {n}: `{cell(m, 80)}`" for n, m in hard] or ["- none"]
    write(w / "temp" / "inventory.md", "\n".join(rep) + "\n")
    print(f"{len(rows)} checkable sentences → {path}\nsweeps → {w / 'temp' / 'inventory.md'}: " +
          " · ".join(f"{k} {len(v)}" for k, v in sweeps.items()) + f" · residue {len(hard)}")


def consistency(us):
    """Same author with two years; names spelled two ways."""
    out = ["## Internal consistency (machine hints; confirm by reading)"]
    years = {}
    names = {}
    for line, s in us:
        for m in NARRATIVE.finditer(s):
            years.setdefault(m.group(1), {}).setdefault(m.group(2)[:4], []).append(line)
        for m in PAREN.finditer(s):
            for piece in m.group(1).split(";"):
                mm = re.search(rf"({SURNAME})[^;]*?\b((?:1[5-9]\d\d|20\d\d))", piece)
                if mm:
                    years.setdefault(mm.group(1), {}).setdefault(mm.group(2), []).append(line)
        for m in re.finditer(r"\b[A-ZÀ-Ý][a-zà-ÿ]{3,}\b", s):
            names.setdefault(m.group(0), []).append(line)
    found = 0
    for name, ys in years.items():
        if len(ys) > 1:
            found += 1
            out.append(f"- {name} cited with different years: " + "; ".join(f"{y} (lines {', '.join(map(str, ls[:4]))})" for y, ls in ys.items())
                       + " (two works, or a typo?)")
    keys = [k for k, v in names.items() if len(v) >= 1]
    seen = set()
    for i, x in enumerate(keys):
        for y in keys[i + 1:]:
            if (y, x) in seen or abs(len(x) - len(y)) > 1 or x[0] != y[0] or min(len(x), len(y)) < 5:
                continue
            if edit1(fold(x), fold(y)) and fold(x) != fold(y):
                seen.add((x, y))
                found += 1
                out.append(f"- spelled two ways? **{x}** (lines {', '.join(map(str, names[x][:3]))}) · **{y}** (lines {', '.join(map(str, names[y][:3]))})")
    if not found:
        out.append("- none found")
    return out + [""]


def edit1(a, b):
    if a == b:
        return False
    if len(a) == len(b):
        return sum(x != y for x, y in zip(a, b)) == 1
    if len(a) > len(b):
        a, b = b, a
    i = 0
    while i < len(a) and a[i] == b[i]:
        i += 1
    return a[i:] == b[i + 1:]


def caveat_position(text):
    """Where do the hedges live? If most of them sit in a closing 'limitations' section, the body asserts
    what the end retracts."""
    lines = text.splitlines()
    _, refl = body_and_refs(text)
    ref_start = refl[0][0] - 2 if refl else len(lines)
    tail_start = None
    for i, ln in enumerate(lines[:ref_start]):
        if CLOSING_HEAD.match(ln.strip()) and i > ref_start * 0.4:
            tail_start = i
            break
    out = ["## Where the caveats are"]
    if tail_start is None:
        return out + ["- no closing limitations/conclusion section found", ""]
    body_h = sum(len(HEDGE_RX.findall(l)) for l in lines[:tail_start])
    tail_h = sum(len(HEDGE_RX.findall(l)) for l in lines[tail_start:ref_start])
    bw = max(1, sum(len(l.split()) for l in lines[:tail_start]))
    tw = max(1, sum(len(l.split()) for l in lines[tail_start:ref_start]))
    rb, rt = 1000 * body_h / bw, 1000 * tail_h / tw
    flag = rt > 3 * max(rb, 0.5) and tail_h >= 3
    out.append(f"- body: {body_h} hedges ({rb:.1f} per 1,000 words) · closing section from line {tail_start + 1}: {tail_h} ({rt:.1f} per 1,000)")
    if flag:
        out.append("- **caveats concentrated at the end**: the body states with certainty what the closing section qualifies. "
                   "Move each caveat next to the claim it qualifies.")
    return out + [""]


def repetition(us):
    """Loops: a sentence that repeats most of the 5-word shingles of an earlier one."""
    out = ["## Repetition (possible loops or degradation)"]
    seen = []
    found = 0
    for line, s in us:
        w = re.findall(r"\w+", fold(s))
        sh = {tuple(w[i:i + 5]) for i in range(len(w) - 4)}
        if len(sh) < 4:
            continue
        for l2, sh2 in seen:
            if len(sh & sh2) / len(sh) >= 0.6:
                found += 1
                out.append(f"- line {line} repeats line {l2}: {cell(s, 150)}")
                break
        seen.append((line, sh))
    if not found:
        out.append("- none found")
    return out + [""]


# ─────────────── ledgers ───────────────
def split_row(line):
    cells = [c.strip().replace("\\|", "|") for c in re.split(r"(?<!\\)\|", line.strip())[1:-1]]
    return cells


def parse_ledger(path):
    rows = []
    if not Path(path).exists():
        return rows
    for ln in read(path).splitlines():
        if not re.match(r"^\|\s*[XT]\d+\*?\s*\|", ln):
            continue
        c = split_row(ln)
        c += [""] * (7 - len(c))
        rid = c[0]
        rows.append({"id": rid.rstrip("*"), "central": rid.endswith("*") or rid.startswith("T"), "kind": c[1],
                     "line": c[2], "claim": c[3], "verdict": (c[4] or "?").strip().lower(), "evidence": c[5], "note": c[6]})
    return rows


# ─────────────── references ───────────────
def parse_refs(refl):
    entries, cur = [], None
    for n, ln in refl:
        s = ln.strip()
        if not s:
            if cur and not re.match(r"^\s*(?:\[\d+\]|\d+[.)]|[-*+]|\[\^[\w-]+\]:)", s):
                cur = None if cur.get("marker") is None else cur
            continue
        m = re.match(r"^(?:\[(\d+)\]|(\d+)[.)]|[-*+]|\[\^([\w-]+)\]:)\s*(.*)$", s)
        if m:
            cur = {"line": n, "marker": m.group(1) or m.group(2) or m.group(3) or "", "raw": m.group(4)}
            entries.append(cur)
        elif cur is not None and (ln.startswith((" ", "\t")) or not entries[-1].get("closed")):
            cur["raw"] += " " + s
        else:
            cur = {"line": n, "marker": None, "raw": s}
            entries.append(cur)
    for i, e in enumerate(entries, 1):
        e["id"] = f"R{i}"
        e["raw"] = re.sub(r"\s+", " ", e["raw"]).strip()
        e.update(ref_fields(e["raw"]))
    return [e for e in entries if len(e["raw"]) > 8]


def clean_doi(d):
    d = d.rstrip(".,;:")
    while d.endswith(")") and d.count(")") > d.count("("):
        d = d[:-1]
    while d.endswith("]") and d.count("]") > d.count("["):
        d = d[:-1]
    return d.rstrip(".,;:")


def ref_fields(raw):
    doi = DOI_RX.search(raw)
    url = URL_RX.search(raw)
    yr = re.search(r"\b(1[5-9]\d\d|20\d\d)[a-z]?\b", raw)
    au = re.match(r"^[\s\[\]\d.)*-]*({})".format(SURNAME), raw)
    title = ""
    q = re.search(r"[“\"«]([^”\"»]{8,300})[”\"»]", raw)
    if q:
        title = q.group(1)
    elif yr:
        rest = raw[yr.end():].lstrip(" ).,:")
        title = re.split(r"(?<=[a-zà-ÿ0-9?!])\.\s", rest, maxsplit=1)[0]
    isbn = re.search(r"ISBN[:\s-]*([0-9Xx][0-9Xx\- ]{8,16}[0-9Xx])", raw)
    d = clean_doi(doi.group(0)) if doi else ""
    if d.lower().startswith("10.") and url and d.lower() in url.group(0).lower():
        url = None
    return {"doi": d, "url": url.group(0).rstrip(".,;") if url else "", "year": yr.group(1) if yr else "",
            "author": au.group(1) if au else "", "title": title.strip(" .,"), "isbn": isbn.group(1) if isbn else ""}


def isbn_ok(s):
    d = re.sub(r"[^0-9Xx]", "", s or "")
    if len(d) == 10:
        return sum((10 - i) * (10 if c in "Xx" else int(c)) for i, c in enumerate(d)) % 11 == 0
    if len(d) == 13 and d.isdigit():
        return sum((1 if i % 2 == 0 else 3) * int(c) for i, c in enumerate(d)) % 10 == 0
    return False


def tokens(t):
    return [x for x in re.findall(r"[a-z0-9]+", fold(t)) if len(x) > 2]


def title_match(cr_title, raw):
    """Share of the registered title's words found in the reference text (0..1)."""
    tt = tokens(cr_title)
    if not tt:
        return 0.0
    rr = set(tokens(raw))
    return sum(1 for x in tt if x in rr) / len(tt)


ALLOWED = {"api.crossref.org", "api.openalex.org", "www.ebi.ac.uk", "clinicaltrials.gov"}


class Net:
    def __init__(self, cache_path, offline=False):
        self.cache_path, self.offline = cache_path, offline
        self.limited = set()     # hosts that kept answering 429: asked once from then on, not three times
        self.cache = json.loads(read(cache_path)) if cache_path.exists() else {}
        email = (os.environ.get("REVIEW_CONTACT_EMAIL") or os.environ.get("RESEARCH_CONTACT_EMAIL") or "").strip()
        self.ua = f"academic-review/{VERSION} (+https://github.com/Felipsgami/Academic-Review" + (f"; mailto:{email}" if email else "") + ")"

    def get(self, host, path, params=None):
        assert host in ALLOWED
        url = f"https://{host}{path}" + ("?" + urlencode(params) if params else "")
        if url in self.cache:
            return self.cache[url]
        if self.offline:
            return {"status": "offline"}
        res = {"status": "error"}
        for attempt in range(3):
            try:
                with urlopen(Request(url, headers={"User-Agent": self.ua, "Accept": "application/json"}), timeout=25) as r:
                    res = {"status": 200, "data": json.loads(r.read().decode("utf-8"))}
                break
            except HTTPError as e:
                res = {"status": e.code}
                if e.code == 429 and (attempt == 2 or host in self.limited):
                    self.limited.add(host)
                    break
                if e.code in (429, 500, 502, 503, 504):
                    time.sleep(2 * (attempt + 1))
                    continue
                break
            except (URLError, TimeoutError, OSError) as e:
                res = {"status": f"network: {getattr(e, 'reason', e)}"}
                time.sleep(1)
        time.sleep(0.15)
        if res["status"] in (200, 404):
            self.cache[url] = res
            write(self.cache_path, json.dumps(self.cache, ensure_ascii=False))
        return res


# Europe PMC's labels for a notice ABOUT the paper (MEDLINE's indexing). "Retraction of" and the like mean
# that the record is itself the notice, and are left out.
NOTICE_IN = {"retraction in": "RETRACTION", "partial retraction in": "PARTIAL RETRACTION", "retracted and republished in": "RETRACTION",
             "expression of concern in": "EXPRESSION OF CONCERN", "erratum in": "ERRATUM",
             "corrected and republished in": "CORRECTED AND REPUBLISHED", "republished in": "REPUBLISHED", "update in": "UPDATE"}
NOTICE_WORDS = ("RETRACT", "CORRECT", "ERRAT", "CONCERN", "WITHDRAW", "REPUBLISHED", "UPDATE")
NCT_RX = re.compile(r"\bNCT\d{8}\b", re.I)


def epmc(net, query, n=5):
    """(records, problem). A service that does not answer is a problem to report, never an empty result."""
    res = net.get("www.ebi.ac.uk", "/europepmc/webservices/rest/search",
                  {"query": query, "format": "json", "resultType": "core", "pageSize": n})
    if res["status"] != 200:
        return [], f"Europe PMC not checked ({res['status']})"
    return (res["data"].get("resultList") or {}).get("result", []), ""


def second_opinion(r, doi, net):
    """Notices, published comments and trial numbers that MEDLINE links to the paper, through Europe PMC."""
    recs, problem = epmc(net, f'DOI:"{doi}"')
    if problem:
        r["notes"].append(problem)
        return
    if not recs:
        return
    x = next((y for y in recs if y.get("source") == "MED"), recs[0])
    types = (x.get("pubTypeList") or {}).get("pubType", [])
    known, found, comments = r["editorial"].lower(), [], []
    for c in (x.get("commentCorrectionList") or {}).get("commentCorrection", []):
        label, ref = (c.get("type") or "").strip().lower(), c.get("reference") or ""
        m = DOI_RX.search(ref)
        ident = clean_doi(m.group(0)) if m else f"PMID {c['id']}" if c.get("id") else ref[:60]
        if label in NOTICE_IN and ident.lower() not in known:
            found.append(f"{NOTICE_IN[label]} {ident}")
        elif label == "comment in":
            comments.append(ident)
    if "Retracted Publication" in types and "retract" not in known and not any("RETRACT" in f for f in found):
        found.append("RETRACTION (MEDLINE)")
    if found:
        have = [] if r["editorial"] in ("clean", "?") else r["editorial"].split("; ")
        r["editorial"] = "; ".join(sorted(have + found, key=lambda s: "RETRACT" not in s))
    if comments:
        r["comments"] = list(dict.fromkeys(comments))
        r["notes"].append(f"{len(r['comments'])} published comment(s), leads to a dispute: " + ", ".join(r["comments"][:3]))
    if x.get("source") == "PPR":
        r["preprint"] = True
    r["pmid"], r["pub_year"] = x.get("pmid", ""), x.get("pubYear", "")
    r["is_trial"] = any("trial" in t.lower() for t in types)
    r["ncts"] = sorted({n.upper() for n in NCT_RX.findall(x.get("abstractText") or "")})


def preprint_note(r, msg, net):
    """Was the cited preprint published since? Crossref's link first, then a title search in MEDLINE, whose
    hits are candidates to open. Finding nothing proves nothing."""
    title = (msg.get("title") or [""])[0]
    rel = (msg.get("relation") or {}).get("is-preprint-of") or []
    if rel:
        r["notes"].insert(0, f"preprint, published as {rel[0].get('id', '')}: cite and check the published version")
        return
    want = set(tokens(title))
    core = " ".join(sorted((t for t in want if len(t) > 4), key=lambda t: (-len(t), t))[:5])
    fam = ((msg.get("author") or [{}])[0] or {}).get("family", "").replace('"', "")
    recs, problem = epmc(net, f"TITLE:({core})" + (f' AND AUTH:"{fam}"' if fam else "") + " AND SRC:MED", 10) if core else ([], "")
    cand = [x for x in recs if x.get("doi") and len(want & set(tokens(x.get("title")))) >= 0.6 * len(want | set(tokens(x.get("title"))))]
    r["notes"].insert(0, "preprint, " + (f"possibly published as {cand[0]['doi']} ({cand[0].get('pubYear', '')}): open it and compare" if cand
                                         else problem or "no published version found, which does not prove there is none"))


def trial_record(nct, net):
    res = net.get("clinicaltrials.gov", f"/api/v2/studies/{nct}")
    if res["status"] != 200:
        return {"nct": nct, "problem": "NOT FOUND in ClinicalTrials.gov" if res["status"] in (400, 404) else f"not checked ({res['status']})"}
    p = res["data"].get("protocolSection", {})
    st, des = p.get("statusModule", {}), p.get("designModule", {})
    start, first = (st.get("startDateStruct") or {}).get("date", ""), st.get("studyFirstSubmitDate", "")
    enr = des.get("enrollmentInfo", {})
    pick = lambda k: [o.get("measure", "") + (f" [{o['timeFrame']}]" if o.get("timeFrame") else "") for o in p.get("outcomesModule", {}).get(k, [])]
    return {"nct": nct, "title": p.get("identificationModule", {}).get("briefTitle", ""), "status": st.get("overallStatus", ""),
            "enrolment": f"{enr.get('count', '?')} ({(enr.get('type') or '?').lower()})", "registered": first, "start": start,
            # compared at the precision both dates have
            "late": bool(first and start and first[:len(start)] > start),
            "results": bool(res["data"].get("hasResults")), "primary": pick("primaryOutcomes"), "secondary": pick("secondaryOutcomes")}


def trials_of(results, text, net):
    """Registered trials behind the text: numbers it prints, numbers in the abstracts of the trials it cites,
    and records that list a cited trial report as their publication."""
    links = {}
    for m in NCT_RX.finditer(text):
        links.setdefault(m.group(0).upper(), []).append("text")
    problems = []
    for x in results:
        ncts = list(x.get("ncts") or []) if x.get("is_trial") else []
        if x.get("is_trial") and not ncts and x.get("pmid"):
            res = net.get("clinicaltrials.gov", "/api/v2/studies", {"query.term": f"AREA[ReferencePMID]{x['pmid']}", "pageSize": 20})
            if res["status"] != 200:
                problems.append(f"{x['id']}: registry not searched ({res['status']})")
            for s in (res.get("data") or {}).get("studies", []):
                ps = s.get("protocolSection", {})
                begun = (ps.get("statusModule", {}).get("startDateStruct") or {}).get("date", "")
                if begun and x.get("pub_year") and begun[:4] > x["pub_year"]:
                    continue     # started after the paper came out: another study that cites it, whatever its label
                # BACKGROUND means that another study only cites the paper
                if any(str(r.get("pmid")) == str(x["pmid"]) and r.get("type") in ("RESULT", "DERIVED")
                       for r in (ps.get("referencesModule") or {}).get("references", [])):
                    ncts.append(ps.get("identificationModule", {}).get("nctId", ""))
        for n in filter(None, ncts):
            links.setdefault(n, []).append(x["id"])
        if x.get("is_trial") and not ncts and not any(p.startswith(x["id"] + ":") for p in problems):
            problems.append(f"{x['id']}: a trial with no registration found in ClinicalTrials.gov (it may be in another registry, or older than registration)")
    return [{**trial_record(n, net), "linked": sorted(set(v))} for n, v in sorted(links.items())], problems


def check_ref(e, net):
    """Existence, metadata and editorial state of one reference."""
    r = {"exists": "?", "metadata": "?", "editorial": "?", "found_doi": "", "notes": []}
    if e["isbn"]:
        r["notes"].append("ISBN check digit " + ("ok" if isbn_ok(e["isbn"]) else "WRONG"))
    msg = None
    if e["doi"]:
        res = net.get("api.crossref.org", "/works/" + quote(e["doi"], safe="/:;()"))
        if res["status"] == 200:
            msg = res["data"]["message"]
            r["exists"] = "yes"
        elif res["status"] == 404:
            r["exists"] = "DOI NOT FOUND"
            r["notes"].append("the DOI does not resolve in Crossref (check DataCite at doi.org by hand before calling it fabricated)")
        else:
            r["exists"] = f"not checked ({res['status']})"
    elif e["title"] or e["author"]:
        q = " ".join(x for x in (e["author"], e["year"], e["title"] or e["raw"][:200]) if x)
        res = net.get("api.crossref.org", "/works", {"query.bibliographic": q[:300], "rows": 3,
                                                      "select": "DOI,title,issued,author,type,container-title,updated-by,relation"})
        if res["status"] == 200:
            best, score = None, 0.0
            for it in res["data"]["message"].get("items", []):
                t = (it.get("title") or [""])[0]
                s = title_match(t, e["raw"])
                y = str(((it.get("issued") or {}).get("date-parts") or [[None]])[0][0] or "")
                if e["year"] and y and abs(int(y) - int(e["year"])) > 1:
                    s -= 0.25
                if s > score:
                    best, score = it, s
            if best and score >= 0.75:
                r["exists"], r["found_doi"] = f"likely (match {score:.2f})", best.get("DOI", "")
                msg = best
            elif best and score >= 0.5:
                r["exists"], r["found_doi"] = f"?? weak match {score:.2f}", best.get("DOI", "")
                r["notes"].append(f"weak match, open it before using: {(best.get('title') or [''])[0][:90]}")
            elif (alt := epmc_by_title(e, net)):
                r["exists"], r["found_doi"] = "likely (Europe PMC)", alt.get("doi", "")
                r["notes"].append(f"found in Europe PMC, not in Crossref: {alt['source']}/{alt['id']}")
            else:
                r["exists"] = "not in Crossref"
                r["notes"].append("books, chapters, web pages and grey literature are often outside Crossref: check by hand")
        else:
            r["exists"] = f"not checked ({res['status']})"
    else:
        r["exists"] = "no identifier"
    if msg:
        t = (msg.get("title") or [""])[0]
        y = str(((msg.get("issued") or {}).get("date-parts") or [[None]])[0][0] or "")
        fam = fold(((msg.get("author") or [{}])[0] or {}).get("family", ""))
        tm = title_match(t, e["raw"])
        probs = []
        if e["doi"] and tm < 0.4:
            probs.append(f"DOI points to another work: \"{t[:80]}\"")
        elif tm < 0.7:
            probs.append(f"title differs from the record: \"{t[:80]}\"")
        if e["year"] and y and abs(int(y) - int(e["year"])) > 1:
            probs.append(f"year {e['year']} vs record {y}")
        if fam and e["author"] and fold(e["author"]) not in fam and fam not in fold(e["raw"]):
            probs.append(f"first author in the record: {((msg.get('author') or [{}])[0]).get('family', '')}")
        r["metadata"] = "ok" if not probs else "; ".join(probs)
        upd = [(u.get("type", "?"), u.get("DOI", "?")) for u in (msg.get("updated-by") or [])]
        r["editorial"] = "clean" if not upd else "; ".join(f"{k.upper()} {d}" for k, d in upd)
        doi = e["doi"] or r["found_doi"]
        if doi:
            oa = net.get("api.openalex.org", "/works/https://doi.org/" + quote(doi, safe="/:;()"), {"select": "is_retracted"})
            if oa["status"] not in (200, 404):
                r["openalex"] = f"not checked ({oa['status']})"
            if oa["status"] == 200 and oa["data"].get("is_retracted") and "RETRACT" not in r["editorial"]:
                r["editorial"] = ("RETRACTION (OpenAlex)" if r["editorial"] == "clean" else r["editorial"] + "; RETRACTION (OpenAlex)")
            # A weak match may be another work: its notices and trials would be pinned on the wrong entry
            if not r["exists"].startswith("??"):
                second_opinion(r, doi, net)
        if not r["exists"].startswith("??") and (msg.get("type") == "posted-content" or r.get("preprint")):
            preprint_note(r, msg, net)
    return r


def epmc_by_title(e, net):
    """For an entry Crossref does not know: the one Europe PMC record with its title, year and first author."""
    if len(tokens(e["title"])) < 3 or not (e["year"] and e["author"]):
        return None
    recs, _ = epmc(net, 'TITLE:"' + re.sub(r'[\\"]', " ", e["title"]) + f'" AND PUB_YEAR:{e["year"]}')
    hits = [x for x in recs if title_match(x.get("title"), e["raw"]) >= 0.9 and fold(e["author"]) in fold(x.get("authorString"))]
    return hits[0] if len(hits) == 1 else None


def citations(body_units):
    nums, ay = {}, []
    for line, s in body_units:
        for m in CITE_NUM.finditer(s):
            for part in re.split(r"\s*,\s*", m.group(1)):
                if re.search(r"[-–]", part):
                    a_, b_ = [int(x) for x in re.split(r"\s*[-–]\s*", part)]
                    rng = range(a_, b_ + 1) if 0 < b_ - a_ < 50 else (a_, b_)
                else:
                    rng = (int(part),)
                for k in rng:
                    nums.setdefault(k, []).append(line)
        for m in CITE_FOOT.finditer(s):
            nums.setdefault(m.group(1), []).append(line)
        for m in PAREN.finditer(s):
            for piece in m.group(1).split(";"):
                mm = re.search(rf"({SURNAME})[^;]*?\b((?:1[5-9]\d\d|20\d\d)[a-z]?)\b", piece)
                if mm and not re.match(r"(?i)^(?:see|cf|e\.g|ver|vgl|voir)$", mm.group(1)):
                    ay.append((mm.group(1), mm.group(2), line))
        for m in NARRATIVE.finditer(s):
            ay.append((m.group(1), m.group(2), line))
    return nums, ay


def cmd_refs(a):
    w = ws(a.tag)
    text = read(w / "original.md")
    body, refl = body_and_refs(text)
    refs = parse_refs(refl)
    net = Net(w / "temp" / "http-cache.json", offline=a.offline)
    nums, ay = citations(units(body))
    # reconciliation
    by_marker = {e["marker"]: e for e in refs if e.get("marker")}
    cited = {e["id"]: [] for e in refs}
    orphans = []
    for k, lines in nums.items():
        e = by_marker.get(str(k))
        if e:
            cited[e["id"]] += lines
        else:
            orphans.append(f"[{k}] cited on line(s) {', '.join(map(str, lines[:5]))}, not in the reference list")
    for sur, yr, line in ay:
        hit = [e for e in refs if e["year"] and e["year"] == yr[:4] and (fold(sur) in fold(e["raw"][:120]))]
        if hit:
            for e in hit:
                cited[e["id"]].append(line)
        else:
            near = [e for e in refs if fold(sur) in fold(e["raw"][:120])]
            hint = ("; the list has " + ", ".join(f"{e['id']} ({e['year'] or 'no year'})" for e in near[:3]) + ": wrong year, or another work?") if near else ""
            orphans.append(f"{sur} ({yr}) on line {line}, not in the reference list{hint}")
    # duplicates and fabrication signatures
    flags = {e["id"]: [] for e in refs}
    seen_doi, seen_raw = {}, {}
    for e in refs:
        key = re.sub(r"\W+", "", fold(e["raw"]))[:120]
        if key in seen_raw:
            flags[e["id"]].append(f"duplicate of {seen_raw[key]}")
        seen_raw.setdefault(key, e["id"])
        if e["doi"]:
            d = e["doi"].lower()
            if d in seen_doi:
                other = next(x for x in refs if x["id"] == seen_doi[d])
                same = title_match(other["title"] or other["raw"], e["raw"]) > 0.6
                flags[e["id"]].append(f"same DOI as {seen_doi[d]}" + ("" if same else ": two different works with one DOI, a signature of a fabricated citation"))
            seen_doi.setdefault(d, e["id"])
        if re.search(r"(?i)1970-01-01|01/01/1970|accessed (?:on )?\[?date|a conferir|to verify|via websearch|via web search|"
                     r"resumo obtido|summary obtained|autor n[aã]o identificado|unknown author", e["raw"]):
            flags[e["id"]].append("process trace or placeholder in the entry")
    results = []
    for i, e in enumerate(refs):
        r = check_ref(e, net)
        r["flags"] = flags[e["id"]]
        r["cited_lines"] = sorted(set(cited[e["id"]]))[:12]
        results.append({**e, **r})
        if not a.offline:
            print(f"  {e['id']:<4} {r['exists'][:28]:<28} {r['metadata'][:40]:<40} {r['editorial'][:30]}")
    any_cites = bool(nums or ay)
    out = [f"# References · {a.tag}", "",
           f"{len(refs)} entries · {len(nums) + len(ay)} citations in the body · {len(orphans)} citations with no entry"
           + (" · checked offline from cache only" if a.offline else ""), "",
           "<!-- Supports: after reading the source where the body cites it, write yes · partly · no · not-cited · unchecked (with a note). -->", "",
           "| R | Entry | DOI / ID | Exists | Metadata | Editorial | Cited (lines) | Supports | Note |",
           "|---|---|---|---|---|---|---|---|---|"]
    for x in results:
        ident = x["doi"] or (f"found: {x['found_doi']}" if x["found_doi"] else "") or x["isbn"] or ("URL" if x["url"] else "")
        cl = ", ".join(map(str, x["cited_lines"])) if x["cited_lines"] else ("NEVER CITED" if any_cites else "")
        note = "; ".join(x["flags"] + x["notes"])
        out.append(f"| {x['id']} | {cell(x['raw'], 160)} | {cell(ident, 60)} | {cell(x['exists'], 40)} | {cell(x['metadata'], 120)} | "
                   f"{cell(x['editorial'], 80)} | {cl} | ? | {cell(note, 200)} |")
    silent = [x["id"] for x in results if x.get("openalex")]
    if silent and not a.offline:
        out += ["", f"OpenAlex's retraction flag was {next(x['openalex'] for x in results if x.get('openalex'))} for {', '.join(silent)}: "
                    "for those rows the editorial state rests on Crossref and MEDLINE alone."]
    out += ["", "## Citations with no entry"] + ([f"- {o}" for o in orphans] or ["- none"])
    trials, trial_problems = trials_of(results, text, net)
    if trials or trial_problems:
        write_trials(w, a.tag, trials, trial_problems)
    write(w / "temp" / "references.md", "\n".join(out) + "\n")
    write(w / "temp" / "references.json", json.dumps({"offline": a.offline, "refs": results, "orphans": orphans, "trials": trials,
                                                      "citations": len(nums) + len(ay)}, ensure_ascii=False, indent=1))
    bad = [x for x in results if x["exists"].startswith(("DOI NOT", "not in")) or "another work" in x["metadata"]
           or any(k in x["editorial"] for k in NOTICE_WORDS)]
    print(f"{len(refs)} references · {len(bad)} to look at · {len(orphans)} orphan citations → {w / 'temp' / 'references.md'}")
    if trials or trial_problems:
        print(f"{len(trials)} registered trial(s) to compare with the text → {w / 'temp' / 'trials.md'}")


def write_trials(w, tag, trials, problems):
    path = w / "temp" / "trials.md"
    kept = parse_trials(path)          # a second run of refs keeps the judgements already written
    out = [f"# Registered trials · {tag}", "",
           "What was planned, to compare with what the text says was found. Agrees: yes · partly · no · unchecked (with a note). A registry",
           "entry can be edited: when an outcome matters, open the record's history.", "",
           "| Trial | Linked to | Registered primary outcomes | Enrolment | Registered / started | Status | Agrees | Note |",
           "|---|---|---|---|---|---|---|---|"]
    for t in trials:
        old = kept.get(t["nct"], {})
        if t.get("problem"):
            mid = f"{t['problem']} | | | "
        else:
            mid = (f"{cell('; '.join(t['primary']) or 'none registered', 400)} | {t['enrolment']} | {t['registered'] or '?'} / {t['start'] or '?'}"
                   + (" REGISTERED AFTER THE START" if t["late"] else "") + f" | {t['status']}, results {'posted' if t['results'] else 'not posted'}")
        out.append(f"| {t['nct']} | {', '.join(t['linked'])} | {mid} | {old.get('agrees') or '?'} | {cell(old.get('note', ''), 400)} |")
    sec = [t for t in trials if t.get("secondary")]
    if sec:
        out += ["", "## Registered secondary outcomes"] + [f"- **{t['nct']}**: {cell('; '.join(t['secondary']), 1200)}" for t in sec]
    if problems:
        out += ["", "## Not settled"] + [f"- {p}" for p in problems]
    write(path, "\n".join(out) + "\n")


def parse_trials(path):
    out = {}
    for ln in read(path).splitlines() if Path(path).exists() else []:
        if re.match(r"^\|\s*NCT\d{8}\s*\|", ln):
            c = split_row(ln)
            if len(c) >= 8:
                out[c[0]] = {"agrees": c[6].strip().lower(), "note": c[7]}
    return out


def parse_refs_ledger(path):
    """Supports column (filled by the agent) from temp/references.md."""
    out = {}
    if not Path(path).exists():
        return out
    for ln in read(path).splitlines():
        if re.match(r"^\|\s*R\d+\s*\|", ln):
            c = split_row(ln)
            if len(c) >= 9:
                out[c[0]] = {"supports": c[7].strip().lower(), "note": c[8]}
    return out


# ─────────────── AI signals ───────────────
SCAN_TYPE = {"academic": "technical", "technical": "technical", "essay": "literary", "literary": "literary",
             "general": "general", "script": "script", "post": "short", "chat": "chat"}


def cmd_signals(a):
    w = ws(a.tag)
    run = load_run(w)
    orig = w / "original.md"
    text = read(orig)
    data = {"meter": None, "hard": []}
    args = [orig, "--json", "--type", SCAN_TYPE.get(run.get("genre", "academic"), "technical")]
    if run.get("lang"):
        args += ["--lang", run["lang"].split("-")[0]]
    r = run_sibling("humanize-text", args)
    if r is not None and r.returncode in (0, 1) and r.stdout.strip().startswith("["):
        d = json.loads(r.stdout)[0]
        data["meter"] = {k: d.get(k) for k in ("lang", "type", "words", "per_1000", "verdict", "hard_rules", "weak_in_clusters", "loaded")}
        data["meter"]["strong"] = d.get("hits", {}).get("strong", [])
        data["meter"]["flags"] = d.get("structure", {}).get("flags", [])
    for n, ln in enumerate(text.splitlines(), 1):
        for kind, rx in (("chatbot residue", CHATBOT_RX), ("unfilled placeholder", PLACEHOLDER_RX), ("process note", PROCESS_RX)):
            for m in rx.finditer(ln):
                data["hard"].append({"line": n, "kind": kind, "text": m.group(0)})
    write(w / "temp" / "ai-signals.json", json.dumps(data, ensure_ascii=False, indent=1))
    out = [f"# Signs of AI writing · {a.tag}", "",
           "Signals are not proof of authorship, and AI-written is not a defect: what is false is. These findings go to the",
           "report's writing section and never lower the quality grades.", ""]
    m = data["meter"]
    if m:
        out += [f"**Humanize-Text meter** ({m['lang']} · regime {m['type']}): {m['words']} words · **{m['per_1000']} points per 1,000** · **{m['verdict']}**", ""]
        out += [f"- line {h['line']} · `{h['id']}` · {cell(h.get('snippet', ''), 140)}" for h in m["strong"][:60]] or ["- no strong tells"]
        if m["flags"]:
            out += ["", "Structure flags: " + ", ".join(m["flags"])]
        if m.get("hard_rules"):
            out += ["", "Hard rules: " + ", ".join(str(x) for x in m["hard_rules"])[:600]]
    else:
        out += ["Humanize-Text is not installed: only the hard rules below were checked. Install it next to this skill for the",
                "graded lexicon, rhythm and structure measures in eleven languages (`review.py siblings`)."]
    out += ["", f"## Hard rules · {len(data['hard'])}"]
    out += [f"- line {h['line']} · {h['kind']} · `{cell(h['text'], 80)}`" for h in data["hard"]] or ["- none"]
    write(w / "temp" / "ai-signals.md", "\n".join(out) + "\n")
    print(("meter: " + f"{m['per_1000']} pts/1000 · {m['verdict']}" if m else "meter: not installed") +
          f" · hard rules {len(data['hard'])} → {w / 'temp' / 'ai-signals.md'}")


# ─────────────── score ───────────────
WEIGHT = {"confirmed": 1.0, "caveat-lost": 0.5, "status-promoted": 0.5, "disputed": 0.6, "number-differs": 0.25,
          "wrong-attribution": 0.25, "outdated": 0.25, "source-does-not-say": 0.0, "source-not-found": 0.0, "false": 0.0}


def label(x):
    if x is None:
        return "not measured"
    return ("solid" if x >= 90 else "sound, with fixes" if x >= 75 else "needs major revision" if x >= 50 else "unreliable")


def compute_score(w):
    rows = parse_ledger(w / "claims.md")
    judged = [r for r in rows if r["verdict"] in VERDICTS]
    checked = [r for r in judged if r["verdict"] != "unverifiable"]
    acc = round(100 * sum(WEIGHT[r["verdict"]] for r in checked) / len(checked), 1) if checked else None
    ver = round(100 * len(checked) / len(judged), 1) if judged else None
    st_err = sum(r["verdict"] in ("status-promoted", "caveat-lost", "disputed") for r in checked)
    status = round(100 * (1 - st_err / len(checked)), 1) if checked else None
    bib = None
    rj = w / "temp" / "references.json"
    nref = 0
    if rj.exists():
        d = json.loads(read(rj))
        refs = d["refs"]
        nref = len(refs)
        sup = parse_refs_ledger(w / "temp" / "references.md")
        if refs and not d.get("offline"):
            pts = 0.0
            for x in refs:
                p = 1.0
                if x["exists"].startswith(("DOI NOT", "not in", "no identifier")) or "another work" in x["metadata"]:
                    p = 0.0 if x["exists"].startswith("DOI NOT") or "another work" in x["metadata"] else 0.5
                elif x["metadata"] not in ("ok", "?"):
                    p = 0.75
                if any(k in x["editorial"] for k in ("RETRACT", "WITHDRAW")):
                    p = 0.0
                if x["flags"]:
                    p -= 0.25
                s = sup.get(x["id"], {}).get("supports", "?")
                if s == "no":
                    p = 0.0
                elif s == "partly":
                    p -= 0.25
                pts += max(0.0, p)
            pen = 2.0 * len(d["orphans"])
            bib = round(max(0.0, 100 * pts / len(refs) - pen), 1)
    dims = {"accuracy": acc, "status": status, "bibliography": bib, "verifiability": ver}
    wts = {"accuracy": 0.4, "status": 0.25, "bibliography": 0.25, "verifiability": 0.1}
    have = {k: v for k, v in dims.items() if v is not None}
    overall = round(sum(v * wts[k] for k, v in have.items()) / sum(wts[k] for k in have), 1) if have else None
    sig = None
    sj = w / "temp" / "ai-signals.json"
    if sj.exists():
        s = json.loads(read(sj))
        sig = {"verdict": (s["meter"] or {}).get("verdict"), "per_1000": (s["meter"] or {}).get("per_1000"), "hard": len(s["hard"])}
    counts = {v: sum(r["verdict"] == v for r in rows) for v in VERDICTS}
    counts["?"] = sum(r["verdict"] == "?" for r in rows)
    return {"overall": overall, "label": label(overall), "dimensions": dims, "labels": {k: label(v) for k, v in dims.items()},
            "claims": len(rows), "judged": len(judged), "counts": counts, "references": nref, "ai_signals": sig,
            "weights": wts}


def cmd_score(a):
    w = ws(a.tag)
    s = compute_score(w)
    write(w / "temp" / "score.json", json.dumps(s, ensure_ascii=False, indent=1))
    print(f"overall {s['overall']} · {s['label']}")
    for k, v in s["dimensions"].items():
        print(f"  {k:<14} {'' if v is None else v:>6}  {s['labels'][k]}")
    print("  claims " + " · ".join(f"{k} {v}" for k, v in s["counts"].items() if v))
    if s["ai_signals"]:
        print(f"  AI signals (not in the grade): {s['ai_signals']}")
    print(f"→ {w / 'temp' / 'score.json'}")


# ─────────────── facts ───────────────
def fact_sets(text):
    t = re.sub(r"(?s)```.*?```", " ", text)
    return {"numbers": {norm_num(n) for n in NUM_RX.findall(URL_RX.sub(" ", DOI_RX.sub(" ", t)))},
            "dois": {clean_doi(d).lower() for d in DOI_RX.findall(t)},
            "urls": {u.rstrip(".,;") for u in URL_RX.findall(t)},
            "names": set(re.findall(r"(?<![.!?]\s)(?<!^)\b[A-ZÀ-Ý][a-zà-ÿ]{2,}(?:\s[A-ZÀ-Ý][a-zà-ÿ]{2,})*", t, re.M))}


def cmd_facts(a):
    r = run_sibling("humanize-text", ["--facts", a.before, a.after])
    if r is not None and r.stdout.strip():
        print(r.stdout.rstrip())
        return
    b, c = fact_sets(read(a.before)), fact_sets(read(a.after))
    changed = False
    for k in b:
        rem, add = sorted(b[k] - c[k]), sorted(c[k] - b[k])
        changed |= bool(rem or add)
        print(f"[{k}] removed {len(rem)} · added {len(add)}")
        if rem:
            print("   removed: " + ", ".join(rem[:30]))
        if add:
            print("   ADDED (each needs a source): " + ", ".join(add[:30]))
    print("Facts changed: every item above needs a justification." if changed else "No facts entered or left.")


# ─────────────── gate ───────────────
def evidence_ok(ev, w, refs_ids):
    toks = [t for t in re.split(r"[\s,;]+", ev or "") if t]
    good = []
    for t in toks:
        if re.fullmatch(r"s\d+", t, re.I) and list((w / "sources").glob(t.lower() + "*.md")):
            good.append(t)
        elif re.fullmatch(r"R\d+", t) and t in refs_ids:
            good.append(t)
        elif DOI_RX.fullmatch(t) or t.lower().startswith("doi:10."):
            good.append(t)
        elif URL_RX.fullmatch(t):
            good.append(t)
    return good


def cmd_gate(a):
    w = ws(a.tag)
    run = load_run(w)
    level = run.get("level", "standard")
    res = []

    def check(name, ok, detail=""):
        res.append((name, ok, detail))

    orig = read(w / "original.md")
    check("original-unchanged", sha(orig) == run["sha256"], "original.md was edited: the review must judge the text as received")
    q = read(w / "query.md") if (w / "query.md").exists() else ""
    check("request-recorded", len(re.sub(r"<!--.*?-->", "", q, flags=re.S).strip()) > 0, "write the user's request in query.md")
    check("inventory-ran", (w / "claims.md").exists() and (w / "temp" / "inventory.md").exists(), "run inventory")
    rows = parse_ledger(w / "claims.md")
    rj = w / "temp" / "references.json"
    refs = json.loads(read(rj)) if rj.exists() else None
    check("references-checked", refs is not None, "run refs")
    if refs is not None:
        check("references-online", not refs.get("offline") or a.allow_offline,
              "references were only checked offline: run refs without --offline (or --allow-offline and say so in the report)")
    check("signals-ran", (w / "temp" / "ai-signals.json").exists(), "run signals")
    refs_ids = {x["id"] for x in (refs or {}).get("refs", [])}
    bad_v = [r["id"] for r in rows if r["verdict"] not in VERDICTS + ("?",)]
    check("verdicts-in-vocabulary", not bad_v, "unknown verdicts: " + ", ".join(bad_v[:15]))

    def required(r):
        if level != "light":
            return True
        return r["central"] or any(k in r["kind"] for k in ("quotation", "label", "scheme", "anonymous", "thesis", "attribution"))

    open_ = [r["id"] for r in rows if required(r) and r["verdict"] == "?"]
    check("claims-judged", not open_, f"{len(open_)} required claims without a verdict: " + ", ".join(open_[:20]))
    theses = [r for r in rows if r["kind"].strip() == "thesis" and "(state the first" not in r["claim"]]
    check("theses-stated", bool(theses) or level == "light", "add the text's central theses as rows of kind 'thesis' (T1, T2...)")
    no_ev = [r["id"] for r in rows if r["verdict"] in VERDICTS and r["verdict"] != "unverifiable" and not evidence_ok(r["evidence"], w, refs_ids)]
    check("evidence-for-verdicts", not no_ev, "verdicts without valid evidence (sNN note that exists, R-row, DOI or URL): " + ", ".join(no_ev[:20]))
    no_scope = [r["id"] for r in rows if r["verdict"] == "unverifiable" and len(r["note"]) < 15]
    check("unverifiable-has-scope", not no_scope, "say where you searched for: " + ", ".join(no_scope[:20]))
    if level == "deep":
        weak = [r["id"] for r in rows if r["central"] and r["verdict"] == "confirmed" and not re.search(r"\bs\d+\b", r["evidence"], re.I)]
        check("central-claims-read", not weak, "deep level: central confirmed claims need a source note you read (sNN): " + ", ".join(weak[:15]))
    sup = parse_refs_ledger(w / "temp" / "references.md")
    if level != "light" and refs:
        unj = [k for k, v in sup.items() if v["supports"] in ("", "?")]
        check("references-judged", not unj, "fill 'Supports' for: " + ", ".join(unj[:20]))
    if level != "light" and (refs or {}).get("trials"):
        tr = parse_trials(w / "temp" / "trials.md")
        unj = [t["nct"] for t in refs["trials"] if tr.get(t["nct"], {}).get("agrees", "?") not in ("yes", "partly", "no", "unchecked")
               or (tr[t["nct"]]["agrees"] != "yes" and len(tr[t["nct"]]["note"]) < 10)]
        check("trials-compared", not unj, "in temp/trials.md, fill 'Agrees' (and a note unless it is yes) for: " + ", ".join(unj[:20]))
    rp = w / "report.md"
    check("report-exists", rp.exists(), "write report.md from references/report.md")
    if rp.exists():
        rep = read(rp)
        miss = [s for s in SECTIONS if f"<!-- ar:{s} -->" not in rep]
        check("report-sections", not miss, "missing section markers: " + ", ".join(f"<!-- ar:{s} -->" for s in miss))
        probs = [r["id"] for r in rows if r["verdict"] in PROBLEM + ("unverifiable",)]
        absent = [i for i in probs if not re.search(rf"\b{re.escape(i)}\b", rep)]
        check("report-covers-problems", not absent, "problem claims not mentioned in the report: " + ", ".join(absent[:20]))
        bad_refs = [x["id"] for x in (refs or {}).get("refs", []) if x["exists"].startswith(("DOI NOT", "not in")) or "another work" in x["metadata"]
                    or any(k in x["editorial"] for k in NOTICE_WORDS) or x["flags"]]
        absent_r = [i for i in bad_refs if not re.search(rf"\b{re.escape(i)}\b", rep)]
        check("report-covers-references", not absent_r, "flagged references not mentioned in the report: " + ", ".join(absent_r[:20]))
        sp = w / "temp" / "score.json"
        sc = json.loads(read(sp)) if sp.exists() else None
        fresh = sc is not None and sc == compute_score(w)
        check("score-current", fresh, "run score after the last ledger change")
        if sc and sc.get("overall") is not None:
            o = sc["overall"]
            shown = any(x in rep for x in {f"{o}", f"{o:.1f}", f"{o:.1f}".replace(".", ","), f"{round(o)}"})
            check("score-in-report", shown, f"the report must show the computed overall score ({o}), not a felt one")
        leaks = [m.group(0) for rx in (CHATBOT_RX, PROCESS_RX, PLACEHOLDER_RX) for m in rx.finditer(re.sub(r"`[^`]*`", "", rep))]
        check("report-clean", not leaks, "residue in the report: " + ", ".join(leaks[:5]))
    rv = w / "revised.md"
    if run.get("rewrite") or rv.exists():
        check("revision-exists", rv.exists(), "the user asked for a rewrite: write revised.md")
        if rv.exists():
            new = read(rv)
            ch = read(w / "changes.md") if (w / "changes.md").exists() else ""
            check("changes-logged", bool(ch.strip()), "write changes.md: every change with its claim ID and reason")
            need = [r["id"] for r in rows if r["verdict"] in MUST_FIX]
            unlogged = [i for i in need if not re.search(rf"\b{re.escape(i)}\b", ch)]
            check("every-problem-handled", not unlogged, "problem claims with no entry in changes.md: " + ", ".join(unlogged[:20]))
            still = [r["id"] for r in rows if r["verdict"] in ("false", "source-not-found") and len(r["claim"]) > 30
                     and fold(r["claim"].rstrip("…"))[:120] in fold(new)]
            check("false-claims-gone", not still, "sentences judged false or sourceless still in revised.md: " + ", ".join(still))
            notes = " ".join(read(p) for p in (w / "sources").glob("*.md")) + " " + ch + " " + orig
            fb, fa = fact_sets(orig), fact_sets(new)
            pool = fact_sets(notes)
            added = sorted((fa["numbers"] - fb["numbers"]) - pool["numbers"])
            added_d = sorted((fa["dois"] - fb["dois"]) - pool["dois"])
            check("new-facts-sourced", not added and not added_d,
                  "numbers or DOIs added with no source note or changes.md entry: " + ", ".join((added + added_d)[:15]))
            r = run_sibling("humanize-text", ["--regress", w / "original.md", rv])
            if r is not None:
                check("no-new-ai-tells", r.returncode == 0, (r.stdout.strip().splitlines() or ["regression"])[-1][:200])
            leaks = [m.group(0) for rx in (CHATBOT_RX, PROCESS_RX, PLACEHOLDER_RX) for m in rx.finditer(new)]
            check("revision-clean", not leaks, "residue in revised.md: " + ", ".join(leaks[:5]))
    fails = [x for x in res if not x[1]]
    for name, ok, detail in res:
        print(f"{'PASS' if ok else 'FAIL'}  {name}" + ("" if ok else f"  · {detail}"))
    print(f"--- {len(res) - len(fails)}/{len(res)} checks passed" + (" · REVIEW READY" if not fails else ""))
    run.setdefault("gate_runs", []).append({"date": datetime.datetime.now().isoformat(timespec="seconds"), "failed": [f[0] for f in fails]})
    save_run(w, run)
    sys.exit(1 if fails else 0)


# ─────────────── resume ───────────────
def cmd_resume(a):
    tags = [a.tag] if a.tag else sorted((p.name for p in root().glob("*/run.json") for p in [p.parent]),
                                        key=lambda t: (root() / t / "run.json").stat().st_mtime)
    if not tags:
        sys.exit(f"no reviews in {root()}")
    tag = tags[-1]
    w = ws(tag)
    run = load_run(w)
    rows = parse_ledger(w / "claims.md")
    steps = [("inventory", (w / "claims.md").exists(), "review.py inventory " + tag, "references/intake.md"),
             ("references", (w / "temp" / "references.json").exists(), "review.py refs " + tag, "references/bibliography.md"),
             ("verification", rows and all(r["verdict"] != "?" for r in rows if r["central"]), "fill claims.md", "references/verification.md"),
             ("status and controversy", (w / "temp" / "status.md").exists(), "write temp/status.md", "references/status-and-controversy.md"),
             ("coherence", (w / "temp" / "coherence.md").exists(), "write temp/coherence.md", "references/coherence.md"),
             ("AI signals", (w / "temp" / "ai-signals.json").exists(), "review.py signals " + tag, "references/ai-signals.md"),
             ("score and report", (w / "report.md").exists(), "review.py score " + tag + ", then report.md", "references/report.md")]
    if run.get("rewrite"):
        steps.append(("rewrite", (w / "revised.md").exists(), "revised.md + changes.md", "references/rewrite.md"))
    steps.append(("gate", bool(run.get("gate_runs")) and not run["gate_runs"][-1]["failed"], "review.py gate " + tag, "references/report.md"))
    print(f"review {tag} · {run['source']} · level {run['level']} · rewrite {'yes' if run.get('rewrite') else 'no'}")
    nxt = None
    for name, done, how, ref in steps:
        print(f"  [{'x' if done else ' '}] {name}")
        if not done and nxt is None:
            nxt = (name, how, ref)
    if rows:
        print(f"  claims: {len(rows)} · judged {sum(r['verdict'] != '?' for r in rows)}")
    print(f"next: {nxt[0]} → {nxt[1]} (read {nxt[2]})" if nxt else "done")


def main():
    ap = argparse.ArgumentParser(description="local engine of the academic-review skill")
    sp = ap.add_subparsers(dest="cmd", required=True)
    x = sp.add_parser("init", aliases=["iniciar"]); x.add_argument("file"); x.add_argument("--tag")
    x.add_argument("--level", choices=LEVELS, default="standard"); x.add_argument("--lang", default="")
    x.add_argument("--genre", default="academic", help="academic · essay · general · script · post · chat")
    x.add_argument("--rewrite", action="store_true", help="the user asked for a corrected version"); x.set_defaults(f=cmd_init)
    x = sp.add_parser("siblings", aliases=["irmas"]); x.set_defaults(f=cmd_siblings)
    x = sp.add_parser("inventory", aliases=["inventario"]); x.add_argument("tag"); x.add_argument("--force", action="store_true"); x.set_defaults(f=cmd_inventory)
    x = sp.add_parser("refs", aliases=["referencias"]); x.add_argument("tag"); x.add_argument("--offline", action="store_true"); x.set_defaults(f=cmd_refs)
    x = sp.add_parser("signals", aliases=["sinais"]); x.add_argument("tag"); x.set_defaults(f=cmd_signals)
    x = sp.add_parser("score", aliases=["nota"]); x.add_argument("tag"); x.set_defaults(f=cmd_score)
    x = sp.add_parser("facts", aliases=["fatos"]); x.add_argument("before"); x.add_argument("after"); x.set_defaults(f=cmd_facts)
    x = sp.add_parser("gate", aliases=["portao"]); x.add_argument("tag"); x.add_argument("--allow-offline", action="store_true"); x.set_defaults(f=cmd_gate)
    x = sp.add_parser("resume", aliases=["retomar"]); x.add_argument("tag", nargs="?"); x.set_defaults(f=cmd_resume)
    a = ap.parse_args()
    a.f(a)


if __name__ == "__main__":
    main()
