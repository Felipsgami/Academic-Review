# -*- coding: utf-8 -*-
"""Offline tests for review.py: the network is mocked and the sister skills are switched off."""
import io, json, os, sys, tempfile, unittest, zipfile
from argparse import Namespace
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import review as R  # noqa: E402

ARTICLE = """# Music and the brain

## Introduction

In today's fast-paced world, parents want every advantage. The human brain contains 100 billion neurons [1].
Studies show that the brain is literally a computer. Azevedo and colleagues (2007) counted the cells [1].
The Mozart effect is one of the best-established findings in psychology [2].
The three stages of learning follow Hegel's dialectic of thesis, antithesis and synthesis.
Early reports linked the vaccine to autism [3], which shows how fragile childhood is [8].

## Conclusion and limitations

These results may be preliminary, the effects could be smaller, the samples are limited and uncertain,
and replication may fail; the evidence remains debated and contested.

## References

[1] Azevedo, F. A. C., & Herculano-Houzel, S. (2009). Equal numbers of neuronal and nonneuronal cells make the human brain an isometrically scaled-up primate brain. Journal of Comparative Neurology, 513(5), 532–541. https://doi.org/10.1002/cne.21974

[2] Smith, J. (2021). Cognitive enhancement through classical music exposure. Nature Neuroscience, 24, 1–9. https://doi.org/10.1038/s41593-021-99871-4

[3] Wakefield, A. J., et al. (1998). Ileal-lymphoid-nodular hyperplasia, non-specific colitis, and pervasive developmental disorder in children. The Lancet, 351(9103), 637–641. https://doi.org/10.1016/S0140-6736(97)11096-0

[4] Azevedo, F. A. C., & Herculano-Houzel, S. (2009). Equal numbers of neuronal and nonneuronal cells make the human brain an isometrically scaled-up primate brain. Journal of Comparative Neurology, 513(5), 532–541. https://doi.org/10.1002/cne.21974
"""

CROSSREF = {
    "10.1002/cne.21974": {"title": ["Equal numbers of neuronal and nonneuronal cells make the human brain an isometrically scaled-up primate brain"],
                          "issued": {"date-parts": [[2009]]}, "author": [{"family": "Azevedo"}]},
    "10.1016/S0140-6736(97)11096-0": {"title": ["Ileal-lymphoid-nodular hyperplasia, non-specific colitis, and pervasive developmental disorder in children"],
                                      "issued": {"date-parts": [[1998]]}, "author": [{"family": "Wakefield"}],
                                      "updated-by": [{"type": "retraction", "DOI": "10.1016/s0140-6736(10)60175-4"}]},
}


def fake_get(self, host, path, params=None):
    if host == "api.crossref.org" and path.startswith("/works/"):
        from urllib.parse import unquote
        doi = unquote(path[len("/works/"):])
        if doi in CROSSREF:
            return {"status": 200, "data": {"message": CROSSREF[doi]}}
        return {"status": 404}
    if host == "api.crossref.org":
        return {"status": 200, "data": {"message": {"items": []}}}
    if host == "api.openalex.org":
        return {"status": 200, "data": {"is_retracted": False}}
    return {"status": 404}


TRIAL = {"hasResults": True, "protocolSection": {
    "identificationModule": {"nctId": "NCT01234567", "briefTitle": "A trial"},
    "statusModule": {"overallStatus": "COMPLETED", "studyFirstSubmitDate": "2019-05-01", "startDateStruct": {"date": "2019-01"}},
    "designModule": {"enrollmentInfo": {"count": 59, "type": "ACTUAL"}},
    "outcomesModule": {"primaryOutcomes": [{"measure": "Change in score A", "timeFrame": "6 weeks"}], "secondaryOutcomes": [{"measure": "Score B"}]},
    "referencesModule": {"references": [{"pmid": "111", "type": "RESULT"}, {"pmid": "222", "type": "BACKGROUND"}]}}}


def with_registries(records, trials=None, down=()):
    """fake_get plus Europe PMC records (by a piece of the query) and ClinicalTrials.gov studies."""
    def get(self, host, path, params=None):
        if host in down:
            return {"status": 503}
        if host == "www.ebi.ac.uk":
            q = params["query"].lower()
            return {"status": 200, "data": {"resultList": {"result": [r for k, r in records if k.lower() in q]}}}
        if host == "clinicaltrials.gov":
            if path.endswith("/studies"):
                return {"status": 200, "data": {"studies": list((trials or {}).values())}}
            t = (trials or {}).get(path.rsplit("/", 1)[1])
            return {"status": 200, "data": t} if t else {"status": 404}
        return fake_get(self, host, path, params)
    return get


def quiet(fn, *a):
    buf = io.StringIO()
    code = 0
    with redirect_stdout(buf):
        try:
            fn(*a)
        except SystemExit as e:
            code = e.code if isinstance(e.code, int) else 1
    return code, buf.getvalue()


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        self.env = mock.patch.dict(os.environ, {"REVIEW_DIR": str(self.dir / "review")})
        self.env.start()
        self.nosib = mock.patch.object(R, "sibling", lambda name: None)
        self.nosib.start()
        self.net = mock.patch.object(R.Net, "get", fake_get)
        self.net.start()

    def tearDown(self):
        self.net.stop()
        self.nosib.stop()
        self.env.stop()
        self.tmp.cleanup()

    def make(self, text=ARTICLE, name="article.md", rewrite=False, level="standard"):
        p = self.dir / name
        p.write_text(text, encoding="utf-8")
        quiet(R.cmd_init, Namespace(file=str(p), tag="t", level=level, lang="", genre="academic", rewrite=rewrite))
        return self.dir / "review" / "t"


class Intake(Base):
    def test_init_freezes_original(self):
        w = self.make()
        run = json.loads((w / "run.json").read_text(encoding="utf-8"))
        self.assertEqual(run["sha256"], R.sha((w / "original.md").read_text(encoding="utf-8")))
        self.assertTrue((w / "sources").is_dir() and (w / "query.md").exists())

    def test_docx_conversion(self):
        p = self.dir / "a.docx"
        W = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'
        xml = (f'<w:document {W}><w:body>'
               '<w:p><w:pPr><w:pStyle w:val="Heading1"/></w:pPr><w:r><w:t>Title here</w:t></w:r></w:p>'
               '<w:p><w:r><w:t>The brain has 86 billion neurons.</w:t></w:r></w:p></w:body></w:document>')
        with zipfile.ZipFile(p, "w") as z:
            z.writestr("word/document.xml", xml)
        md = R.to_markdown(p)
        self.assertIn("# Title here", md)
        self.assertIn("86 billion", md)

    def test_html_conversion(self):
        md = R.html_md("<html><head><title>x</title></head><body><h2>Results</h2><p>One &amp; two.</p><script>bad()</script></body></html>")
        self.assertIn("## Results", md)
        self.assertIn("One & two.", md)
        self.assertNotIn("bad()", md)


class Inventory(Base):
    def test_rows_and_kinds(self):
        w = self.make()
        quiet(R.cmd_inventory, Namespace(tag="t", force=False))
        rows = R.parse_ledger(w / "claims.md")
        kinds = {r["claim"][:20]: r["kind"] for r in rows}
        text = " ".join(r["kind"] for r in rows)
        for k in ("number", "cited", "label", "scheme", "anonymous", "attribution"):
            self.assertIn(k, text, k)
        self.assertTrue(any(r["id"] == "T1" and r["kind"] == "thesis" for r in rows))
        self.assertFalse(any("Equal numbers" in r["claim"] for r in rows), "reference list leaked into claims")
        inv = (w / "temp" / "inventory.md").read_text(encoding="utf-8")
        self.assertIn("caveats concentrated at the end", inv)
        self.assertIn("is literally a computer", inv)
        self.assertTrue(kinds)
        lines = {r["claim"][:12]: r["line"] for r in rows}
        self.assertEqual(lines["The human br"], "5")
        self.assertEqual(lines["The Mozart e"], "7")

    def test_refuses_to_overwrite_verdicts(self):
        w = self.make()
        quiet(R.cmd_inventory, Namespace(tag="t", force=False))
        p = w / "claims.md"
        p.write_text(p.read_text(encoding="utf-8").replace("| ? |", "| confirmed |", 1), encoding="utf-8")
        code, _ = quiet(R.cmd_inventory, Namespace(tag="t", force=False))
        self.assertNotEqual(code, 0)

    def test_sentence_split_keeps_et_al(self):
        us = R.units([(1, "Smith et al. (2020) found it. Then e.g. this one held, and the second sentence follows.")])
        self.assertEqual(len(us), 2)
        self.assertIn("et al.", us[0][1])

    def test_repetition_loop(self):
        us = [(1, "The model predicts the outcome of every trial with high accuracy in all samples."),
              (5, "The model predicts the outcome of every trial with high accuracy in all samples tested.")]
        self.assertTrue(any("repeats line 1" in x for x in R.repetition(us)))

    def test_residue_patterns(self):
        for s in ("see oaicite:3", "turn0search2", "As an AI language model", "【4†source】", "[Your Name]", "2025-XX-XX"):
            self.assertTrue(R.CHATBOT_RX.search(s) or R.PLACEHOLDER_RX.search(s), s)


class References(Base):
    def test_fields_and_isbn(self):
        f = R.ref_fields("Wakefield, A. J. (1998). Title here. The Lancet. https://doi.org/10.1016/S0140-6736(97)11096-0).")
        self.assertEqual(f["doi"], "10.1016/S0140-6736(97)11096-0")
        self.assertEqual(f["year"], "1998")
        self.assertTrue(R.isbn_ok("978-0-306-40615-7"))
        self.assertFalse(R.isbn_ok("978-0-306-40615-8"))

    def test_refs_flags(self):
        w = self.make()
        code, out = quiet(R.cmd_refs, Namespace(tag="t", offline=False))
        self.assertEqual(code, 0, out)
        d = json.loads((w / "temp" / "references.json").read_text(encoding="utf-8"))
        by = {x["id"]: x for x in d["refs"]}
        self.assertEqual(by["R1"]["exists"], "yes")
        self.assertEqual(by["R1"]["metadata"], "ok")
        self.assertTrue(by["R2"]["exists"].startswith("DOI NOT FOUND"))
        self.assertIn("RETRACTION", by["R3"]["editorial"])
        self.assertTrue(any("same DOI as R1" in f or "duplicate of R1" in f for f in by["R4"]["flags"]))
        orphans = " ".join(d["orphans"])
        self.assertIn("[8]", orphans)
        self.assertIn("Azevedo (2007)", orphans)
        self.assertIn("R1 (2009)", orphans)

    def test_doi_of_another_work(self):
        text = ARTICLE.replace("Equal numbers of neuronal and nonneuronal cells make the human brain an isometrically scaled-up primate brain",
                               "Gut microbiota and mood in older adults", 1)
        w = self.make(text)
        quiet(R.cmd_refs, Namespace(tag="t", offline=False))
        d = json.loads((w / "temp" / "references.json").read_text(encoding="utf-8"))
        self.assertIn("another work", d["refs"][0]["metadata"])


class Registries(Base):
    AZ = "10.1002/cne.21974"

    def refs(self, records, trials=None, down=(), text=ARTICLE):
        w = self.make(text)
        with mock.patch.object(R.Net, "get", with_registries(records, trials, down)):
            code, out = quiet(R.cmd_refs, Namespace(tag="t", offline=False))
        self.assertEqual(code, 0, out)
        d = json.loads((w / "temp" / "references.json").read_text(encoding="utf-8"))
        return w, d, {x["id"]: x for x in d["refs"]}

    def test_notice_only_medline_has(self):
        rec = {"source": "MED", "id": "1", "pmid": "1", "commentCorrectionList": {"commentCorrection": [
            {"type": "Erratum in", "reference": "J Comp Neurol. 2010. doi: 10.1002/err.1"},
            {"type": "Retraction of", "reference": "Other. doi: 10.1002/other"},
            {"type": "Comment in", "reference": "Nature. 2011. doi: 10.1038/com.1", "id": "9"}]}}
        _, _, by = self.refs([(self.AZ, rec)])
        self.assertEqual(by["R1"]["editorial"], "ERRATUM 10.1002/err.1")
        self.assertTrue(any("10.1038/com.1" in n for n in by["R1"]["notes"]))

    def test_same_notice_not_listed_twice(self):
        rec = {"source": "MED", "id": "2", "pubTypeList": {"pubType": ["Retracted Publication"]}, "commentCorrectionList": {"commentCorrection": [
            {"type": "Retraction in", "reference": "Lancet. 2010. doi: 10.1016/S0140-6736(10)60175-4"}]}}
        _, _, by = self.refs([("s0140-6736(97)11096-0", rec)])
        self.assertEqual(by["R3"]["editorial"].count("RETRACT"), 1)

    def test_service_down_is_said(self):
        _, _, by = self.refs([], down=("www.ebi.ac.uk",))
        self.assertTrue(any("Europe PMC not checked (503)" in n for n in by["R1"]["notes"]))

    def test_openalex_refusal_is_said(self):
        w, _, _ = self.refs([], down=("api.openalex.org",))
        self.assertIn("was not checked (503) for R1", (w / "temp" / "references.md").read_text(encoding="utf-8"))

    def test_trial_table_and_background_link(self):
        rec = lambda pmid: {"source": "MED", "id": pmid, "pmid": pmid, "pubTypeList": {"pubType": ["Randomized Controlled Trial"]}}
        w, d, _ = self.refs([(self.AZ, rec("111"))], {"NCT01234567": TRIAL})
        self.assertEqual([t["nct"] for t in d["trials"]], ["NCT01234567"])
        self.assertTrue(d["trials"][0]["late"])
        self.assertIn("Change in score A [6 weeks]", (w / "temp" / "trials.md").read_text(encoding="utf-8"))
        _, d, _ = self.refs([(self.AZ, {**rec("111"), "pubYear": "2009"})], {"NCT01234567": TRIAL})
        self.assertEqual(d["trials"], [], "a trial cannot start after its own report")
        w, d, _ = self.refs([(self.AZ, rec("222"))], {"NCT01234567": TRIAL})
        self.assertEqual(d["trials"], [])
        self.assertIn("no registration found", (w / "temp" / "trials.md").read_text(encoding="utf-8"))

    def test_number_in_the_text_that_does_not_exist(self):
        w, d, _ = self.refs([], {}, text=ARTICLE.replace("Studies show", "In NCT09999999, studies show"))
        self.assertIn("NOT FOUND", d["trials"][0]["problem"])
        self.assertEqual(R.parse_trials(w / "temp" / "trials.md")["NCT09999999"]["agrees"], "?")

    def test_preprint_candidate_and_silence(self):
        msg = {"title": ["Large preprint about cortical neuron counting methods"], "type": "posted-content", "author": [{"family": "Doe"}]}
        pub = {"source": "MED", "id": "3", "doi": "10.1000/final", "pubYear": "2022", "title": "Preprint about cortical neuron counting methods, large"}
        for recs, want in (([("cortical", pub)], "possibly published as 10.1000/final"), ([], "does not prove")):
            r = {"notes": []}
            net = R.Net(self.dir / "c.json")
            with mock.patch.object(R.Net, "get", with_registries(recs)):
                R.preprint_note(r, msg, net)
            self.assertIn(want, r["notes"][0])


def fill(w, verdicts, evidence="R1", note=""):
    lines = []
    for ln in (w / "claims.md").read_text(encoding="utf-8").splitlines():
        c = R.split_row(ln) if ln.startswith("| X") or ln.startswith("| T") else None
        if c and len(c) >= 7:
            rid = c[0].rstrip("*")
            v = verdicts.get(rid, "confirmed")
            if rid == "T1":
                c[3] = "Music and practice shape the developing brain"
            c[4], c[5], c[6] = v, evidence, note or ("searched Crossref and PubMed, en, 2026-12-06" if v == "unverifiable" else "")
            ln = "| " + " | ".join(x.replace("|", "\\|") for x in c) + " |"
        lines.append(ln)
    (w / "claims.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def judge_refs(w):
    p = w / "temp" / "references.md"
    out = []
    for ln in p.read_text(encoding="utf-8").splitlines():
        if ln.startswith("| R") and not ln.startswith("| R |"):
            c = R.split_row(ln)
            c[7] = "yes"
            ln = "| " + " | ".join(x.replace("|", "\\|") for x in c) + " |"
        out.append(ln)
    p.write_text("\n".join(out) + "\n", encoding="utf-8")


def report(w, extra=""):
    s = json.loads((w / "temp" / "score.json").read_text(encoding="utf-8"))
    rows = R.parse_ledger(w / "claims.md")
    ids = " ".join(r["id"] for r in rows if r["verdict"] not in ("confirmed",))
    body = "\n".join(f"<!-- ar:{x} -->\n## {x}\ntext\n" for x in R.SECTIONS)
    (w / "report.md").write_text(f"# Review\n{body}\nOverall {s['overall']}. Problems: {ids}. R2 R3 R4.\n{extra}", encoding="utf-8")


class Scoring(Base):
    def test_weights(self):
        w = self.make()
        quiet(R.cmd_inventory, Namespace(tag="t", force=False))
        rows = R.parse_ledger(w / "claims.md")
        ids = [r["id"] for r in rows if r["id"].startswith("X")]
        fill(w, {ids[0]: "false", ids[1]: "unverifiable"})
        s = R.compute_score(w)
        checked = len(rows) - 1
        self.assertAlmostEqual(s["dimensions"]["accuracy"], round(100 * (checked - 1) / checked, 1))
        self.assertAlmostEqual(s["dimensions"]["verifiability"], round(100 * checked / len(rows), 1))
        self.assertIsNone(s["dimensions"]["bibliography"])
        self.assertEqual(s["label"], R.label(s["overall"]))


class Gate(Base):
    def full(self, rewrite=False, verdicts=None):
        w = self.make(rewrite=rewrite)
        (w / "query.md").write_text("Review this article and check the references.", encoding="utf-8")
        quiet(R.cmd_inventory, Namespace(tag="t", force=False))
        quiet(R.cmd_refs, Namespace(tag="t", offline=False))
        quiet(R.cmd_signals, Namespace(tag="t"))
        fill(w, verdicts or {})
        judge_refs(w)
        quiet(R.cmd_score, Namespace(tag="t"))
        report(w)
        return w

    def gate(self, allow=False):
        return quiet(R.cmd_gate, Namespace(tag="t", allow_offline=allow))

    def test_complete_review_passes(self):
        self.full()
        code, out = self.gate()
        self.assertEqual(code, 0, out)
        self.assertIn("REVIEW READY", out)

    def test_original_edited_fails(self):
        w = self.full()
        (w / "original.md").write_text("changed", encoding="utf-8")
        code, out = self.gate()
        self.assertIn("FAIL  original-unchanged", out)

    def test_missing_evidence_fails(self):
        w = self.full()
        p = w / "claims.md"
        p.write_text(p.read_text(encoding="utf-8").replace("| confirmed | R1 |", "| confirmed | trust me |", 1), encoding="utf-8")
        quiet(R.cmd_score, Namespace(tag="t"))
        code, out = self.gate()
        self.assertIn("FAIL  evidence-for-verdicts", out)

    def test_source_note_counts_as_evidence(self):
        w = self.full()
        (w / "sources" / "s01-azevedo.md").write_text("---\nid: s01\n---\n> quote", encoding="utf-8")
        self.assertEqual(R.evidence_ok("s01", w, set()), ["s01"])
        self.assertEqual(R.evidence_ok("s02", w, set()), [])

    def test_stale_score_and_felt_grade_fail(self):
        w = self.full()
        fill(w, {"X01": "false"})
        code, out = self.gate()
        self.assertIn("FAIL  score-current", out)
        quiet(R.cmd_score, Namespace(tag="t"))
        (w / "report.md").write_text((w / "report.md").read_text(encoding="utf-8").replace("Overall", "Felt 99, was"), encoding="utf-8")
        code, out = self.gate()
        self.assertIn("FAIL  score-in-report", out)

    def test_report_must_name_problem_rows(self):
        w = self.full(verdicts={"X02": "false"})
        rep = (w / "report.md").read_text(encoding="utf-8").replace("X02", "")
        (w / "report.md").write_text(rep, encoding="utf-8")
        code, out = self.gate()
        self.assertIn("FAIL  report-covers-problems", out)

    def test_trials_must_be_compared(self):
        w = self.full()
        p = w / "temp" / "references.json"
        d = json.loads(p.read_text(encoding="utf-8"))
        d["trials"] = [{"nct": "NCT01234567", "linked": ["R1"], "primary": ["A"], "secondary": [], "enrolment": "59", "registered": "", "start": "",
                        "late": False, "status": "COMPLETED", "results": True}]
        p.write_text(json.dumps(d), encoding="utf-8")
        R.write_trials(w, "t", d["trials"], [])
        self.assertIn("FAIL  trials-compared", self.gate()[1])
        t = w / "temp" / "trials.md"
        t.write_text(t.read_text(encoding="utf-8").replace("| ? |  |", "| no | the text leads with a secondary outcome |"), encoding="utf-8")
        self.assertIn("PASS  trials-compared", self.gate()[1])
        R.write_trials(w, "t", d["trials"], [])   # a second run of refs keeps the judgement
        self.assertEqual(R.parse_trials(t)["NCT01234567"]["agrees"], "no")

    def test_offline_refs_need_permission(self):
        w = self.full()
        quiet(R.cmd_refs, Namespace(tag="t", offline=True))
        judge_refs(w)
        quiet(R.cmd_score, Namespace(tag="t"))
        report(w)
        code, out = self.gate()
        self.assertIn("FAIL  references-online", out)
        code, out = self.gate(allow=True)
        self.assertNotIn("FAIL  references-online", out)

    def test_rewrite_checks(self):
        w = self.full(rewrite=True, verdicts={"X01": "number-differs"})
        quiet(R.cmd_score, Namespace(tag="t"))
        report(w)
        code, out = self.gate()
        self.assertIn("FAIL  revision-exists", out)
        orig = (w / "original.md").read_text(encoding="utf-8")
        (w / "revised.md").write_text(orig.replace("100 billion", "86 billion").replace("[8]", "[3] in 2010"), encoding="utf-8")
        code, out = self.gate()
        self.assertIn("FAIL  changes-logged", out)
        self.assertIn("FAIL  new-facts-sourced", out)
        (w / "changes.md").write_text("## X01 · number-differs\nAzevedo 2009 counted 86 billion. Retracted in 2010.\n", encoding="utf-8")
        code, out = self.gate()
        self.assertEqual(code, 0, out)

    def test_false_claim_must_go(self):
        w = self.full(rewrite=True, verdicts={"X02": "false"})
        quiet(R.cmd_score, Namespace(tag="t"))
        report(w)
        (w / "revised.md").write_text((w / "original.md").read_text(encoding="utf-8"), encoding="utf-8")
        (w / "changes.md").write_text("X02 kept\n", encoding="utf-8")
        code, out = self.gate()
        self.assertIn("FAIL  false-claims-gone", out)


class Facts(Base):
    def test_fallback_diff(self):
        a, b = self.dir / "a.md", self.dir / "b.md"
        a.write_text("There are 100 billion neurons (doi 10.1002/cne.21974).", encoding="utf-8")
        b.write_text("There are 86 billion neurons (doi 10.1002/cne.21974).", encoding="utf-8")
        _, out = quiet(R.cmd_facts, Namespace(before=str(a), after=str(b)))
        self.assertIn("removed: 100", out)
        self.assertIn("86", out)


if __name__ == "__main__":
    unittest.main()
