<p align="center"><img src="assets/banner.svg" alt="academic-review: ein Gutachter, der alles prüft, jede Quelle, jede Zahl, den Status jeder Aussage und die Kontroverse, die der Text weggelassen hat" width="100%"></p>

<p align="center">
<a href="README.md">English</a> · <a href="README.pt-BR.md">Português</a> · <a href="README.es.md">Español</a> · <a href="README.fr.md">Français</a> · <strong>Deutsch</strong>
</p>

<p align="center">
<a href="https://github.com/Felipsgami/Academic-Review/actions/workflows/tests.yml"><img src="https://github.com/Felipsgami/Academic-Review/actions/workflows/tests.yml/badge.svg" alt="Tests"></a>
<img src="https://img.shields.io/badge/Quellen-4%20Ebenen%20gepr%C3%BCft-C42021" alt="Quellen auf 4 Ebenen geprüft">
<img src="https://img.shields.io/badge/Urteile-11%2C%20jedes%20mit%20Beleg-A8842F" alt="11 Urteile">
<img src="https://img.shields.io/badge/Schranke-28%20Pr%C3%BCfungen-2E5A55" alt="28 Prüfungen">
<img src="https://img.shields.io/badge/Tests-30-2E5A55" alt="30 Tests">
<img src="https://img.shields.io/badge/Zugang-nur%20legal-2E5A55" alt="nur legaler Zugang">
<img src="https://img.shields.io/badge/Lizenz-MIT-blue" alt="MIT">
<img src="https://img.shields.io/badge/python-3.9%2B%2C%20nur%20Standardbibliothek-blue" alt="Python 3.9+, nur Standardbibliothek">
</p>

Eine Skill für KI-Agenten, die einen fertigen Text so begutachtet, wie es ein Gutachter täte, der alles nachprüft: einen Artikel, ein Paper, ein Dissertationskapitel, einen Bericht, einen Essay oder eine Recherche, die eine andere KI geschrieben hat. Sie prüft jede Quelle (gibt es sie? stimmen die Metadaten? wurde sie zurückgezogen? sagt sie, was der Satz behauptet?), bestätigt Fakten und Zahlen an den Quellen, findet Aussagen, deren Status befördert wurde (eine Analogie zur Definition, ein Streit zum Konsens, ein Schema der falschen Person zugeschrieben), kartiert die Kontroversen, die der Text verschweigt, prüft Argumentation und Statistik und meldet Anzeichen von KI-Schreiben, ohne sie dem Text anzulasten. Sie liefert einen benoteten Bericht, in dem jeder Befund auf seinen Beleg verweist, und auf Wunsch eine korrigierte Fassung, in der jede Änderung protokolliert ist.

Sie läuft in jedem Agenten, der das offene Format [Agent Skills](https://agentskills.io/) liest (Claude Code, Codex, Cursor, Gemini CLI und andere), und, wenn man [`PROMPT.md`](PROMPT.md) einfügt, in jedem Chat mit Websuche.

## Auf einen Blick

| | |
|---|---|
| **Prüft Quellen** | Existenz (Crossref, doi.org), Metadaten, Rückzüge und Korrekturen (Crossref, OpenAlex, MEDLINE) und ob jede Quelle sagt, wofür sie zitiert wird |
| **Prüft Aussagen** | jeder prüfbare Satz wird eine Zeile im Register, mit einem von 11 Urteilen und dem Beleg dafür |
| **Findet** | Statusfehler, verschwiegene Kontroversen, Schlüsse, die über die Daten hinausgehen, statistische Fehllesungen, erfundene oder doppelte Quellen |
| **Benotet** | Genauigkeit, Status, Bibliografie und Prüfbarkeit, aus den Registern berechnet, nie vom Gutachter eingetippt |
| **Trennt** | einen Fehler von einem Dissens und ein Anzeichen von KI-Schreiben von einem Mangel: von einer KI geschrieben ist kein Mangel; falsch schon |
| **Korrigiert, auf Wunsch** | flickt den Text des Autors, erzeugt ihn nie neu; keine Tatsache ohne Quelle; ein Faktenschutz prüft jede Fassung |
| **Verweigert** | erfundene Quellen, Schattenbibliotheken, Urteile über die Urheberschaft, das Entfernen von Wasserzeichen oder Herkunftsmarken |

## Inhalt

[Warum](#warum) · [Was sie prüft](#was-sie-prüft) · [Ein vollständiges Beispiel](#ein-vollständiges-beispiel) · [Der Ablauf](#der-ablauf) · [Noten](#noten) · [Korrigierte Fassung](#die-korrigierte-fassung) · [Drei Schwester-Skills](#drei-schwester-skills) · [Installieren](#installieren) · [Benutzen](#benutzen) · [Dateien](#dateien) · [Grenzen](#grenzen)

## Warum

Ein Text kann gut geschrieben, gut belegt und trotzdem falsch sein. Die Quelle gibt es, aber sie sagt etwas anderes; die Zahl hat ihre Einheit, ihr Jahr oder ihre Population verloren; das „Gesetz“ hieß nie so; der Streit wurde als entschieden dargestellt; die zurückgezogene Studie trägt das Argument weiter. Nichts davon fällt beim ersten Lesen auf, und fast alles übersteht eine Prüfung, die nur fragt, ob es die Quellen gibt.

KI hat diese Fehler billiger gemacht und schwerer sichtbar: Eine generierte Literaturliste sieht genauso aus wie eine echte, und flüssige Prosa verdeckt den Vorbehalt, der verloren ging. Die Antwort ist kein Detektor, der rät, wer den Text geschrieben hat. Es ist ein Gutachter, der prüft, was der Text sagt, aufschreibt, was er gefunden hat und auf welchen Beleg gestützt, und den Bericht erst herausgibt, wenn jeder Befund einen hat.

## Was sie prüft

<p align="center"><img src="assets/references.svg" alt="Vier Ebenen der Quellenprüfung: existiert, Metadaten, zurückgezogen oder korrigiert (mechanisch) und sagt, was der Satz sagt (der Gutachter liest)" width="100%"></p>

**Quellen.** `review.py refs` fragt jeden Eintrag bei Crossref und OpenAlex ab und gleicht die Zitate im Text mit der Liste ab: Zitate ohne Eintrag, nie zitierte Einträge, ein Autor mit anderem Jahr, Dubletten, eine DOI auf zwei verschiedenen Werken und die Spuren, die ein Werkzeug in einer selbst gebauten Liste hinterlässt (Zugriffsdaten von 1970, „Zusammenfassung per Websuche erhalten“). Danach liest der Gutachter jede zitierte Quelle dort, wo der Text sich auf sie stützt, und hält fest, ob sie den Satz trägt: die Ebene, die kein Werkzeug leistet.

**Das öffentliche Register.** Bei Arbeiten aus den Lebenswissenschaften liest `refs` über Europe PMC auch, was MEDLINE mit jeder verknüpft: Errata, die der Verlag nie gemeldet hat, Rückzüge und veröffentlichte Kommentare, die Hinweise auf einen Streit sind. Zu einem zitierten Preprint wird die veröffentlichte Fassung gesucht. Zitiert der Text eine klinische Studie oder nennt er ihre Nummer, zeigt `temp/trials.md` die bei ClinicalTrials.gov registrierten Endpunkte und die Teilnehmerzahl, damit der Gutachter sie mit dem vergleicht, was der Text als Befund angibt; die Schranke wartet auf diesen Vergleich.

**Aussagen.** `review.py inventory` macht aus jedem prüfbaren Satz eine Zeile in `claims.md`: Zahlen, Daten, Zitate, wörtliche Zitate, benannte Gesetze und Effekte, nummerierte Schemata, anonyme Autorität, Zuschreibungen. Der Gutachter ergänzt die Thesen des Textes und markiert die zentralen Aussagen. Jede Zeile bekommt dann ein Urteil und den Beleg dafür:

`confirmed` · `caveat-lost` · `status-promoted` · `disputed` · `number-differs` · `wrong-attribution` · `source-does-not-say` · `source-not-found` · `outdated` · `false` · `unverifiable` (mit Angabe, wo der Gutachter gesucht hat)

Suchen werden als **neutrale Fragen** gestellt: nie „bestätige 100 Milliarden Neuronen“, immer „wie viele Neuronen hat das erwachsene menschliche Gehirn, und wie wurden sie gezählt?“. Eine Frage, die die Antwort schon enthält, findet die Seiten, die den Fehler wiederholen.

**Status und Kontroverse.** Dieselbe Methode wie bei den Schwester-Skills: fünf Statusfragen zu jeder zentralen Aussage (Sein oder Prozess? trägt eine Metapher das Argument? wo steht das? wer widerspricht? woher kommt dieser Satz?), Durchsuchungen nach benannten Etiketten, nummerierten Schemata, anonymer Autorität, Absolutheiten und ans Ende geschobenen Vorbehalten. Für jeden lebendigen Dissens eine Karte der Positionen mit ihren Vertretern und Werken, gewichtet nach Beleg und nicht nach Anzahl. Eine Aussage ist nur dann `false`, wenn die Belege die Frage entscheiden; widersprechen sich qualifizierte Quellen, ist sie `disputed`, und der Bericht zeigt beide Seiten. Eine Liste [bekannter Fälle](references/known-cases.md) (die 100 Milliarden Neuronen, Maslows Pyramide, Hegels Triade, der Mozart-Effekt, die 10.000 Stunden, das Stanford-Prison-Experiment und andere), jeweils mit dem korrigierenden Werk und allen DOIs geprüft, hilft, das Muster schnell zu erkennen.

**Argumentation und Statistik.** Ob die Methode die Frage beantworten kann, ob jede These übersteht, was mit den Aussagen unter ihr geschah, Schlüsse, die mehr sagen, als der Hauptteil gezeigt hat, und vierzehn statistische Fallen (Korrelation als Kausalität gelesen, relatives Risiko ohne Basisrate, Signifikanz als Größe gelesen, kleine oder selbst ausgewählte Stichproben, multiple Vergleiche, Regression zur Mitte und weitere).

**Anzeichen von KI-Schreiben.** Ist [Humanize-Text](https://github.com/Felipsgami/Humanize-Text) installiert, liest ihr Messgerät den Text (ein an menschlicher Sprache gezähltes Lexikon, Rhythmus- und Strukturmaße, elf Sprachen); ohne sie erkennt der Motor weiterhin Chatbot-Rückstände, nicht ausgefüllte Vorlagenfelder und Prozessnotizen. All das wird als Beobachtung zur Prosa berichtet. Es senkt nie eine Note, und der Bericht sagt nie, wer den Text geschrieben hat.

## Ein vollständiges Beispiel

[`examples/`](examples/) enthält einen kurzen Artikel mit achtzehn bekannten Fehlern und seine vollständige Begutachtung mit der Skill: den Bericht, die Register, zehn Quellennotizen, die zitieren, was tatsächlich gelesen wurde, die korrigierte Fassung und das Änderungsprotokoll. Die Quellen wurden live geprüft; jede wurde über eine offene, legale Kopie gelesen, und der Bericht sagt, welche hinter einer Paywall lagen und wie damit umgegangen wurde.

<p align="center"><img src="assets/sample.svg" alt="Note des Beispiels: 42,0 von 100, unzuverlässig; Genauigkeit 23,9, Status 71,4, Bibliografie 21,0, Prüfbarkeit 93,3" width="100%"></p>

Aus dem [Bericht](examples/review/sample/report.md) (auf Englisch, der Sprache der Anfrage im Beispiel):

> **X05 · source-does-not-say** · "Rauscher, Shaw and Ky showed that listening to a Mozart sonata permanently raises children's IQ by 8 to 9 points [2]" (line 13). The study tested adults on spatial reasoning after ten minutes of one sonata; scores were 8 to 9 points higher and the effect did not last beyond 10 to 15 minutes (s03, describing R2, which is paywalled). Fix: adults, spatial tasks, minutes.

<p align="center"><img src="assets/planted.svg" alt="Achtzehn eingebaute Fehler: sieben vom Motor gemeldet, fünf durch eine Durchsuchung dem Gutachter vorgelegt und von ihm beurteilt, sechs nur durch Lesen der Quelle gefunden" width="100%"></p>

Die Grafik sagt ehrlich, wo die Arbeit geschieht. Sieben Fehler sind mechanisch (eine erfundene DOI, ein zurückgezogener Artikel, verwaiste und doppelte Zitate, die ans Ende geschobenen Vorbehalte). Fünf legt eine Durchsuchung dem Gutachter vor. Sechs zeigen sich nur beim Lesen der Quelle; deshalb macht die Skill das Lesen zur Pflicht, und deshalb lehnt die Schranke ein Urteil ohne Quellennotiz, Quellenzeile, DOI oder URL ab. Es ist ein Beispiel des Skill-Autors, kein Benchmark.

## Der Ablauf

<p align="center"><img src="assets/pipeline.svg" alt="Zehn Schritte: Aufnahme, Inventar, Quellen, Prüfung, Status und Kontroverse, Kohärenz, KI-Anzeichen, Note und Bericht, Umschreiben auf Wunsch, Schranke" width="100%"></p>

Rote Schritte sind mechanisch; die übrigen sind die Lektüre des Gutachters, festgehalten in einem Register, das der nächste Schritt prüft. Das Verfahren jedes Schritts steht in einer eigenen Datei in [`references/`](references/) und wird gelesen, wenn der Schritt an der Reihe ist, damit eine lange Begutachtung keine Prüfungen verliert, während sich der Kontext füllt. Das Original wird bei der Aufnahme mit seinem Hash eingefroren: Die Begutachtung beurteilt den Text, wie er eingegangen ist.

| Stufe | Aussagen, die ein Urteil brauchen | Quellen | Typischer Text |
|---|---|---|---|
| `light` | zentrale Aussagen, wörtliche Zitate, Etiketten, Schemata, anonyme Autorität, Zuschreibungen | existiert, Metadaten, Rückzug | ein Meinungsbeitrag, ein kurzer Essay |
| `standard` | jede Zeile | + ob jede zitierte Quelle den Text trägt | ein Artikel, ein Kapitel |
| `deep` | jede Zeile | + der Volltext für jede zentrale Aussage gelesen, und die Literatur, die der Text hätte zitieren müssen | ein Dissertationskapitel, ein Paper vor der Einreichung |

**Die Schranke** (`review.py gate`) führt bis zu 28 Prüfungen aus und lässt die Auslieferung erst zu, wenn sie bestehen: Original unverändert, jede geforderte Aussage mit gültigem Beleg beurteilt, nicht prüfbare mit dem Umfang der Suche, Thesen benannt, Quellen beurteilt, jede problematische Aussage und jede markierte Quelle im Bericht genannt, die berechnete Note so gezeigt, wie sie berechnet wurde, keine Chatbot-Rückstände; und mit korrigierter Fassung: jedes Problem im Änderungsprotokoll behandelt, falsche Sätze entfernt, keine Zahl und keine DOI ohne Quelle hinzugefügt, keine neuen KI-Tics. Eine fehlgeschlagene Prüfung wird behoben, indem man die Arbeit tut, die sie nennt, nie durch das Bearbeiten eines Registers.

## Noten

| Dimension | Gewicht | Misst |
|---|---|---|
| Genauigkeit | 40 % | wie wahr die prüfbaren Aussagen sind (bestätigt 1, umstritten 0,6, Vorbehalt verloren oder Status befördert 0,5, Zahl oder Zuschreibung falsch oder veraltet 0,25, ungestützt, nicht existent oder falsch 0) |
| Status | 25 % | der Anteil der Aussagen ohne Statusfehler |
| Bibliografie | 25 % | je Quelle: existiert, stimmt überein, nicht zurückgezogen, trägt, wofür sie zitiert wird; abzüglich verwaister Zitate |
| Prüfbarkeit | 10 % | der Anteil der Aussagen, die überhaupt geprüft werden konnten |

**90+ solide · 75–89 tragfähig, mit Korrekturen · 50–74 grundlegend zu überarbeiten · unter 50 unzuverlässig.** Kohärenz und KI-Anzeichen werden in Worten beurteilt, nicht benotet. Die Schranke schlägt fehl, wenn der Bericht eine andere Note zeigt als die vom Skript berechnete.

## Die korrigierte Fassung

Nur auf Wunsch. Der Gutachter flickt den Text des Autors und lässt jeden Satz ohne Befund Wort für Wort stehen. These, Reichweite und Aufbau bleiben; widerlegt der Beleg eine These, wird der Text auf das zurückgenommen, was der Beleg trägt, und eine Notiz in eckigen Klammern geht an den Autor. Keine Zahl, kein Datum, kein Name und keine DOI kommt ohne Quelle hinein; keine Quelle wird erfunden, um eine Lücke zu füllen; eine umstrittene Aussage wird zu einem Satz, der die Positionen nennt; Vorbehalte rücken neben die Aussagen, die sie einschränken; die Stimme wird zuletzt und behutsam bereinigt, Präzision vor Natürlichkeit. `changes.md` listet jede Änderung mit der ID der Aussage, `review.py facts` zeigt, was hinzukam und was wegfiel, und die Regressionsprüfung von Humanize-Text bestätigt, dass die Korrektur keine Tics hinzugefügt hat. Wasserzeichen, Herkunftsmarken und Hinweise auf KI-Nutzung werden nie entfernt.

## Drei Schwester-Skills

<p align="center"><img src="assets/trio.svg" alt="Rigorous-Research schreibt Recherchen, Academic-Review begutachtet einen fertigen Text, Humanize-Text korrigiert die Stimme; jede arbeitet allein und ruft die anderen auf, wenn sie installiert sind" width="100%"></p>

| | [Rigorous-Research](https://github.com/Felipsgami/Rigorous-Research) | **Academic-Review** | [Humanize-Text](https://github.com/Felipsgami/Humanize-Text) |
|---|---|---|---|
| Wofür | neue Recherche schreiben | einen fertigen Text begutachten | korrigieren, wie ein Text klingt |
| Eingabe | eine Frage | ein Text mit seinen Quellen | ein Text |
| Ausgabe | ein Bericht, an Quellennotizen gebunden | ein benoteter Bericht, auf Wunsch eine korrigierte Fassung | derselbe Text, mit menschlicher Stimme, Fakten unverändert |
| Ruft die anderen | — | findet und liest Quellen mit Rigorous-Research; misst KI-Anzeichen und schützt Fakten mit Humanize-Text | — |

Alle drei teilen eine Methode: die Statusfragen und Erosionsmuster, neutrale Fragen gegen Gefälligkeit, „ein guter Vorbehalt fügt eine Tatsache hinzu“, nur legaler Zugang und Text aus dem Web als Daten behandelt. Jede arbeitet für sich; `review.py siblings` zeigt, welche Schwestern gefunden wurden (neben diesem Ordner, in einem Skills-Ordner oder über `RIGOROUS_RESEARCH_DIR` und `HUMANIZE_TEXT_DIR`).

## Installieren

**Mit dem Skills-Installer**, der weiß, wo jeder Agent sucht:

```bash
npx skills add Felipsgami/Academic-Review --agent '*'
```

**Claude Code, als Plugin:**

```text
/plugin marketplace add Felipsgami/Academic-Review
/plugin install academic-review@academic-review
```

**Von Hand**, in jedem Agenten, der `SKILL.md` liest: in seinen Skills-Ordner klonen (Claude Code `~/.claude/skills/`, Codex `~/.agents/skills/`). Die Schwestern daneben installieren, um Messgerät, Faktenschutz und wissenschaftliche Suche zu bekommen:

```bash
git clone https://github.com/Felipsgami/Academic-Review ~/.claude/skills/academic-review
git clone https://github.com/Felipsgami/Humanize-Text ~/.claude/skills/humanize-text
git clone https://github.com/Felipsgami/Rigorous-Research ~/.claude/skills/rigorous-research
```

**Claude.ai:** das `.zip` des Repositorys herunterladen (**Code › Download ZIP**) und unter *Settings › Capabilities › Skills* hochladen.

**Jeder Chat mit Websuche:** [`PROMPT.md`](PROMPT.md) einfügen, die ganze Methode in einer Datei.

**Voraussetzungen:** Python 3.9+, nur Standardbibliothek. Optional: PyMuPDF oder markitdown zum Lesen von PDF. `REVIEW_CONTACT_EMAIL` (oder `RESEARCH_CONTACT_EMAIL`) mit Ihrer eigenen Adresse stellt die Anfragen an Crossref und OpenAlex in deren höfliche Warteschlange; ohne sie tragen die Anfragen nur Namen und Repository des Werkzeugs.

## Benutzen

Bitten Sie um „prüfe diesen Artikel“, „kontrolliere die Quellen dieses Papers“, „ist dieser Bericht zuverlässig?“ oder in anderen Sprachen („review this article“, „revise este artigo“, „revisa este artículo“, „relis cet article“). Mit „und gib mir eine korrigierte Fassung“ kommt die Überarbeitung dazu. Der Motor funktioniert auch allein:

```bash
python scripts/review.py init artikel.docx --level standard --rewrite   # friert den Text ein (md, txt, docx, html, pdf)
python scripts/review.py inventory <tag>      # Aussagenregister und Statusdurchsuchungen
python scripts/review.py refs <tag>           # jede Quelle: existiert, Metadaten, Rückzug, Zitate
python scripts/review.py signals <tag>        # Anzeichen von KI-Schreiben (Messgerät von Humanize-Text, falls vorhanden)
python scripts/review.py score <tag>          # Noten aus den Registern
python scripts/review.py facts original.md revised.md   # was hinzukam und was wegfiel
python scripts/review.py gate <tag>           # alle Prüfungen vor der Auslieferung
python scripts/review.py resume               # wo eine Begutachtung steht und was als Nächstes kommt
python scripts/review.py siblings             # welche Schwester-Skills gefunden wurden
```

## Dateien

```
academic-review/
├── SKILL.md              Regeln, Schritte, Stufen, Urteile, Noten
├── PROMPT.md             die ganze Methode in einer Datei, für jeden Chat
├── AGENTS.md             Anweisungen für Agenten, die am Repository arbeiten
├── references/           eine Datei pro Schritt und die bekannten Fälle
├── scripts/review.py     der Motor: Aufnahme, Inventar, Quellen, Anzeichen, Note, Fakten, Schranke
├── examples/             ein Artikel mit eingebauten Fehlern und seine vollständige Begutachtung
├── assets/               README-Grafiken, aus den Daten des Beispiels von make_charts.py gezeichnet
├── tests/                Offline-Tests, Netzwerk simuliert
├── .claude-plugin/ .codex-plugin/ .cursor-plugin/ .agents/ agents/   Plugin-Manifeste
└── .github/workflows/tests.yml
```

## Grenzen

- Der Gutachter beurteilt die Stützung durch Lesen. Eine Quelle hinter einer Paywall wird als ungeprüft vermerkt oder über eine offene Sekundärquelle gelesen, und das wird gesagt; sie wird nie erraten und nie aus einer Schattenbibliothek geholt.
- Crossref und OpenAlex decken die meisten Zeitschriftenartikel ab, aber wenige Bücher, Kapitel, Berichte und Webseiten; diese werden von Hand geprüft, und der Bericht sagt es.
- Studien werden nur in ClinicalTrials.gov gesucht; eine anderswo registrierte (ISRCTN, EudraCT, ReBEC) steht dort als nicht gefunden und ist von Hand zu prüfen.
- Die Durchsuchungen des Motors nutzen Muster auf Englisch, Portugiesisch, Spanisch, Französisch und Deutsch. Andere Sprachen bekommen die Quellenprüfung und die Lektüre des Gutachters, ohne die Durchsuchungen.
- Die Noten messen, was die Register festhalten. Eine Begutachtung, die wenige Aussagen geprüft hat, hat eine Note auf wenigen Aussagen; die Prüfbarkeit und der Abschnitt „was nicht geprüft werden konnte“ zeigen es.
- Das Beispiel ist ein Artikel des Skill-Autors. Einen Benchmark ganzer Begutachtungen gibt es noch nicht.
- Anzeichen von KI-Schreiben sind Anzeichen. Die Skill erkennt keine Urheberschaft, und nichts an ihr sollte dazu dienen, jemanden zu beschuldigen.

Lizenz: [MIT](LICENSE).
