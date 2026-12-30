"""Run from any directory with python3 -B tests/test_review.py."""
import csv
import gzip
import importlib.util
import json
import random
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
FRONT = ROOT / "solvers/frontier"
NOTES = ROOT / "research-notes/repair-proofs"
BENCH = ROOT / "benchmarks"
WIDE = BENCH / "unified-256"
sys.path[:0] = list(map(str, [FRONT, NOTES, BENCH]))
from check import check
import run_flagships as flags
import measure
import crosscheck
import corrupt_test
import verify
import summarize


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def csv_rows(path):
    with path.open(newline="") as stream:
        return list(csv.DictReader(stream))


class Review(unittest.TestCase):
    def test_certificate_contract(self):
        check(1, [(1,)], dict(status="SAT", key="1"))
        for key in ("?", " ", [0], "00"):
            with self.assertRaises(AssertionError):
                check(1, [(-1,)], dict(status="SAT", key=key))
        for ids in ([1, 1], [0], [2], [-1], [True], [1.0]):
            eqs = [dict(vars=ids, rhs=0, clauses=[[1]]),
                   dict(vars=[1], rhs=1, clauses=[[1]])]
            with self.assertRaisesRegex(AssertionError, "XOR variable"):
                check(1, [(1,)], dict(status="UNSAT", proof=[], xor=dict(equations=eqs)))
        with self.assertRaisesRegex(AssertionError, "right-hand side"):
            check(1, [(1,)], dict(status="UNSAT", proof=[], xor=dict(
                equations=[dict(vars=[1], rhs=True, clauses=[[1]])])))
        for opt in ("-O", "-OO"):
            proc = subprocess.run([sys.executable, "-B", opt, "-c",
                "from check import check; check(1, [(1,)], dict(status='SAT',key='0'))"],
                cwd=FRONT, capture_output=True, text=True)
            self.assertNotEqual(proc.returncode, 0)
            self.assertIn("requires assertions", proc.stderr)

    def test_damage(self):
        self.assertEqual(crosscheck.external_status("s DERIVATION\nc time", 1), "DERIVATION")
        self.assertEqual(crosscheck.external_status("s VERIFIED\nc time", 0), "VERIFIED")
        self.assertTrue(crosscheck.external_status("s VERIFIED", -11).startswith("ERROR"))
        self.assertEqual(corrupt_test.corrupt("1 1 2 0\n0\n", "witness-drop",
                                              random.Random(1), 2), "1 0\n0\n")
        rows = csv_rows(NOTES / "corrupt.csv")
        cases = [r for r in rows if r["compat"] == "True" and r["dpr_trim"] == "NOT VERIFIED"]
        self.assertEqual(len(cases), 53)
        self.assertEqual([(r["case"], r["kind"]) for r in cases if r["no_deletions"] == "False"],
                         [("uuf50-0381", "literal-swap")])
        self.assertIn("52 of 53", (NOTES / "corrupt-summary.md").read_text())

    def test_paper_counts(self):
        import statistics
        rows = [r for r in csv_rows(NOTES / "proofs.csv") if r["verified"] == "True"]
        parity = [r for r in rows if r["family"] == "Parity"]
        self.assertEqual([statistics.median(int(r[k]) for r in parity)
                          for k in ("nodes", "lines")], [4351, 6591])
        self.assertIn("4351 | 8191 | 6591", (NOTES / "proofs-summary.md").read_text())
        with gzip.open(BENCH / "data/certificates.jsonl.gz", "rt") as stream:
            rup = {case: len(proof) for case, kind, proof in map(json.loads, stream) if kind == "RUP"}
        for family, counts in [("SATLIB", (199, 454, 984)), ("Mixed", (2, 3, 24))]:
            group = [r for r in rows if r["family"] == family]
            self.assertEqual((*[sum(int(r[k]) > 0 for r in group) for k in ("repairs", "pr")],
                              sum(int(r["lines"]) < rup[r["case"]] for r in group)), counts)

    def test_join(self):
        task = ("g", "f", "case", 2, [(1, 2)])
        row = dict(group="g", family="f", name="case", n="2", m="1",
                   frontier="UNSAT", input_sha256=measure.input_digest(*task[3:]))
        self.assertEqual(flags.matched(flags.indexed([row]), task), row)
        with self.assertRaises(ValueError):
            flags.indexed([row, row])
        for change in [dict(n="1"), dict(m="0"), dict(input_sha256=""),
                       dict(input_sha256=measure.input_digest(2, [(-1, 2)]))]:
            with self.assertRaises(ValueError):
                flags.matched(flags.indexed([row | change]), task)

    def test_saved_unsat_cannot_override_checked_key(self):
        task = ("g", "f", "case", 1, [(1,)])
        row = dict(group="g", family="f", name="case", n="1", m="1",
                   frontier="UNSAT", input_sha256=measure.input_digest(*task[3:]))
        with patch.object(flags, "Slot") as worker, patch.object(flags, "tasks", return_value=[task]), \
                patch.object(flags, "frontier_verdicts", return_value=flags.indexed([row])), \
                patch.object(sys, "argv", ["run_flagships.py", "--workers", "1"]), \
                tempfile.TemporaryDirectory() as directory, patch.object(flags, "HERE", Path(directory)):
            worker.return_value.run.return_value = ("ok", "SAT", "1", 0.01)
            with self.assertRaisesRegex(ValueError, "contradicts saved proof"):
                flags.main()

    def test_ledger(self):
        saved = flags.frontier_verdicts("runs")
        tasks = measure.tasks(False)
        self.assertEqual(len(saved), 2855)
        self.assertEqual({t[:3] for t in tasks}, set(saved))
        self.assertEqual(sum(flags.matched(saved, task)["frontier"] != "UNKNOWN"
                             for task in tasks), 543)

    def test_bad_runs(self):
        env = json.loads((BENCH / "results/environment.json").read_text())
        with tempfile.TemporaryDirectory() as d:
            folder = Path(d)
            (folder / "runs.csv").write_text("case,solver\n")
            for change in (dict(repeats=0), dict(repeats=-1), dict(repeats=True),
                           dict(versions={}), dict(versions={"bogus": "v1"})):
                (folder / "environment.json").write_text(json.dumps(env | change))
                with self.assertRaises(AssertionError):
                    verify.runs(folder, {"dummy": None})
        self.assertNotIn("bogus", verify.allowed_paths("direct", "SAT"))
        self.assertNotIn("xor", verify.allowed_paths("direct", "SAT"))
        self.assertEqual(verify.allowed_paths("direct", "TIMEOUT"), {"cutoff"})

    def test_checker_exit_and_report(self):
        with patch.object(sys, "path", [str(WIDE)] + sys.path):
            cert = load("wide_cert", WIDE / "certify.py")
            report = load("wide_report", WIDE / "report.py")
        for code in (0, 1, 2, -11, 127):
            with patch.object(cert.subprocess, "run", side_effect=[
                    subprocess.CompletedProcess([], 0), subprocess.CompletedProcess([], code)]):
                with self.assertRaises((ValueError, RuntimeError)):
                    cert.reject_corruption(None)
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)
            for f in ("scores", "comparisons", "work", "trends"):
                (p / (f + ".csv")).write_text("col\n")
            (p / "system.json").write_text(json.dumps(dict(rounds=1, cpus=[7])))
            report.render(p, p / "result")
            self.assertIn("One block ran at a time", (p / "result").read_text())

    def test_scorecards(self):
        for base in (BENCH, BENCH / "unified/competition"):
            env = json.loads((base / "results/environment.json").read_text())
            names = dict.fromkeys(env["versions"], "label")
            with tempfile.TemporaryDirectory() as d, patch.object(summarize, "NAMES", names), \
                    patch.object(summarize, "HERE", base):
                p = Path(d)
                (p / "environment.json").write_text(json.dumps(env | {"repeats": 1}))
                with gzip.open(base / "results/runs.csv.gz", "rt") as h:
                    (p / "runs.csv").write_text("".join(h.readline() for _ in range(2160 * len(names)+1)))
                summarize.aggregate(p, quiet=True)
                self.assertIn("in one round.", (p / "Lock-Lab-Scorecard.html").read_text())

    def test_current_pdf_links(self):
        import shutil
        if not shutil.which("pdfinfo"):
            self.skipTest("Install Poppler for PDF link checks")
        directory = ROOT / "research-notes"
        files = ["LockLab-Full-Studies", "LockLab-Originality-Shortlist", "LockLab-Unified"]
        files += ["LockLab-Note-" + str(i) for i in (13, 32, 33, 34, 35)]
        seen = set()
        for name in files:
            listing = subprocess.check_output(["pdfinfo", "-url", directory / (name + ".pdf")],
                                              text=True)
            self.assertNotIn("/main/papers/", listing)
            for target in re.findall(r"/main/research-notes/([^\s]+)", listing):
                self.assertTrue((directory / target.split("#")[0]).exists(), target)
                seen.add(target)
        self.assertGreaterEqual(len(seen), 22)

    def test_documentation(self):
        paper = ROOT / "research-papers/09"
        entries = re.findall(r"\]\((studies/[^)]+\.zip)\)", (paper / "LockLab-09-Source-Index.md").read_text())
        self.assertEqual(len(set(entries)), 44)
        self.assertTrue(all((paper / entry).is_file() for entry in entries))
        self.assertIn("44 entries", (paper / "README.md").read_text())
        anchors = set(re.findall(r'<a (?:name|id)="(.*?)"', (ROOT / "README.md").read_text()))
        for file in ROOT.rglob("*.md"):
            if "archive" in file.relative_to(ROOT).parts:
                continue
            for dest, anchor in re.findall(r'\]\(([^)#]*README.md)#([^)]+)\)', file.read_text()):
                if (file.parent / dest).resolve() == ROOT / "README.md":
                    self.assertIn(anchor, anchors, file)
        self.assertNotIn("papers/Hidden-Links.md", (ROOT / "experiments/hidden-links/walkthrough.html.in").read_text())
        for folder in (ROOT / "solvers/scc", paper, BENCH, WIDE):
            manifest = "SHA256SUMS.txt" if folder in (BENCH, WIDE) else "SHA256SUMS"
            subprocess.run(["sha256sum", "--quiet", "-c", manifest], cwd=folder, check=True)


if __name__ == "__main__":
    unittest.main()
