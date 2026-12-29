"""Run each workflow script from a standalone copy, with only its own fixtures."""
import csv
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]


class WorkflowScriptTest(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.work = Path(temporary.name)

    def detach(self, relative_path, script):
        self.skill = shutil.copytree(
            ROOT / relative_path, self.work / "独立 skill",
            ignore=shutil.ignore_patterns("__pycache__"),
        )
        self.script = "scripts/" + script

    def call(self, *args, code=0):
        # Isolated mode excludes the checkout and any inherited PYTHONPATH.
        result = subprocess.run(
            [sys.executable, "-I", "-B", "-X", "utf8", self.script, *map(str, args)],
            cwd=self.skill, capture_output=True, text=True, encoding="utf8", timeout=30,
        )
        self.assertEqual(result.returncode, code, (self.script, result.stdout, result.stderr))
        self.assertNotIn("Traceback (most recent call last)", result.stderr)
        return result.stdout + result.stderr

    def table(self, name, *rows):
        header = (self.skill / "assets" / name).read_text("utf-8-sig").splitlines()[0]
        path = self.work / name
        with path.open("w", encoding="utf-8-sig", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=header.split(","))
            writer.writeheader()
            writer.writerows(rows)
        return path

    def test_layout_report_boundary(self):
        import pymupdf

        self.detach("skills/mcm-layout", "audit_pdf.py")
        path = self.work / "2734567.pdf"
        with pymupdf.open() as doc:
            for n, title in enumerate(["Summary Sheet  Problem Chosen D", "Report on Use of AI"], 1):
                page = doc.new_page()
                page.insert_text((40, 45), f"Team # 2734567   Page {n} of 2", fontsize=12)
                page.insert_text((40, 120), title, fontsize=16)
            doc.save(str(path))
        args = (path, "--team", "2734567", "--problem", "D", "--page-limit", "1")
        initial = json.loads(self.call(*args))
        self.assertEqual(initial["counted"], 2)
        self.assertIn("count", [f["code"] for f in initial["findings"]])
        checked = json.loads(self.call(*args, "--ai-start", "2"))
        self.assertEqual(checked["counted"], 1)
        self.assertEqual(checked["heading_candidates"], [2])
        self.assertEqual([f["code"] for f in checked["findings"]], ["ai-heading"])

    def test_layout_practice_copy(self):
        self.detach("skills/mcm-layout", "audit_pdf.py")
        path = shutil.copy2(ROOT / "writing/demo.pdf", self.work / "demo.pdf")
        scan, images = self.work / "检查.json", self.work / "渲染页"
        self.call(path, "--team", "2734567", "--problem", "D", "--out", scan, "--render", images)
        report = json.loads(scan.read_text("utf8"))
        self.assertEqual((report["pages"], report["counted"]), (3, 3))
        self.assertEqual(report["pages_info"][1]["small_spans"], 6)
        issues = {(f["page"], f["code"]) for f in report["findings"]}
        self.assertTrue({(0, "filename"), (2, "total"), (2, "type"),
                         (3, "unresolved"), (3, "mixed-ai")} <= issues)
        self.assertFalse(any(code in ("problem", "control") for _, code in issues))
        for n in range(1, 4):
            self.assertTrue((images / f"p{n:03d}.png").read_bytes().startswith(b"\x89PNG"))
        wrong = json.loads(self.call(path, "--team", "9999999", "--problem", "A"))
        self.assertTrue({"control", "problem"} <= {f["code"] for f in wrong["findings"]})

    def test_layout_rejects_invalid_parameters_and_existing_output(self):
        self.detach("skills/mcm-layout", "audit_pdf.py")
        path = shutil.copy2(ROOT / "writing/demo.pdf", self.work / "demo.pdf")
        render = self.work / "pages"
        for option, value in [("--ai-start", 1), ("--ai-start", 4), ("--page-limit", 0),
                              ("--min-pt", "NaN"), ("--min-pt", -1)]:
            with self.subTest(option=option, value=value):
                error = self.call(path, option, value, "--render", render, code=2)
                self.assertIn(option, error.split("error:")[-1])
                self.assertFalse(render.exists())
        output = self.work / "scan.json"
        output.write_text("original", "utf8")
        message = self.call(path, "--out", output, "--render", render, code=2)
        self.assertIn("已存在", message)
        self.assertFalse(render.exists())
        self.assertEqual(output.read_text("utf8"), "original")
        path.write_bytes(b"")
        self.assertIn("PDF", self.call(path, code=2))

    def test_problem_dependency_order(self):
        self.detach("skills/mcm-problem", "order.py")
        a = dict(id="A", required_output="数据字典")
        b = dict(id="B", required_output="基线")
        c = dict(id="C", required_output="结果表", depends="A, B")
        self.assertEqual(self.call(self.table("tasks.csv", c, b, a)).splitlines(), ["1 A B", "2 C"])
        for case, rows in [
            ("cycle", [dict(a, depends="C"), b, c]),
            ("unknown", [a, c]),
            ("duplicate", [a, a]),
            ("blank output", [dict(a, required_output=" ")]),
        ]:
            with self.subTest(case=case):
                self.assertIn("tasks.csv", self.call(self.table("tasks.csv", *rows), code=1))

    def test_selection_intersection(self):
        self.detach("skills/mcm-selection", "lookup.py")
        cards = json.loads((self.skill / "references/methods.json").read_text("utf8"))
        self.assertEqual(len(cards), 85)
        self.assertEqual({line.split()[0] for line in self.call().splitlines()}, {c["id"] for c in cards})
        card = next(c for c in cards if c["id"] == "random_forest")
        hit = self.call("RANDOM_FOREST", "随机森林")
        self.assertIn(card["title"], hit)
        for key in ("inputs", "assumptions", "baseline", "validation", "pitfalls"):
            self.assertIn(card[key], hit)
        self.assertIn("未命中", self.call("random_forest", "no_such_keyword_123", code=1))

    def test_sources_require_read_located_evidence(self):
        self.detach("skills/mcm-sources", "coverage.py")
        source = dict(claim_id="Q1", claim="试验范围", source="记录表", version="v1",
                      locator="表 1", scope="首轮", status="read")
        alias = dict(source, locator="表 2")
        self.assertIn("Q1 有定位的来源数 1", self.call(self.table("sources.csv", source, alias)))
        for item in [dict(source, status="link"), dict(source, locator=" "), dict(source, scope="")]:
            with self.subTest(item=item):
                path = self.table("sources.csv", source, dict(item, claim_id="Q2"))
                self.assertIn("Q2 有定位的来源数 0", self.call(path, code=1))
        conflict = self.table("sources.csv", source, dict(source, claim="另一主张"))
        self.assertIn("冲突", self.call(conflict, code=1))

    def test_sources_report_missing_and_duplicate_headers(self):
        self.detach("skills/mcm-sources", "coverage.py")
        path = self.work / "incomplete.csv"
        path.write_text("claim_id,claim\nQ1,试验范围\n", "utf8")
        error = self.call(path, code=2)
        for field in ("status", "source", "locator", "version", "scope"):
            self.assertIn(field, error)
        path.write_text("claim_id,claim,source,version,locator,scope,status,status\n", "utf8")
        self.assertIn("重复", self.call(path, code=2))
        self.assertIn("至少一项", self.call(self.table("sources.csv"), code=1))

    def test_handoff_checks_paths_relative_to_manifest(self):
        self.detach("skills/mcm-handoff", "inventory.py")
        package = self.work / "交接包"
        (package / "results").mkdir(parents=True)
        (package / "input.csv").write_text("x,y\n1,2\n", "utf8")
        (package / "model.py").write_text("raise RuntimeError('must not run')", "utf8")
        path = package / "manifest.json"
        manifest = dict(files=["model.py"], inputs=["input.csv"], steps=[{"path": "results/"}])
        path.write_text(json.dumps(manifest), "utf8")
        self.assertIn("缺失或路径异常 0", self.call(path))
        (self.work / "outside.csv").write_text("outside", "utf8")
        manifest["inputs"] = ["missing.csv", "../outside.csv"]
        path.write_text(json.dumps(manifest), "utf8")
        bad = self.call(path, code=1)
        self.assertIn("missing.csv", bad)
        self.assertIn("../outside.csv", bad)
        snapshot = {"schema": "mcm-research/v1", "filenames": ["absent.csv"], "resources": []}
        path.write_text(json.dumps(snapshot), "utf8")
        self.assertIn("另行核对 1 项", self.call(path))

    def test_handoff_reports_invalid_fields(self):
        self.detach("skills/mcm-handoff", "inventory.py")
        path = self.work / "snapshot.json"
        snapshot = {"schema": "mcm-research/v1", "filenames": []}
        for value, field in [
            (snapshot, "resources"),
            (dict(snapshot, resources="two"), "resources"),
            (dict(snapshot, resources=[], filenames=[None]), "filenames"),
            ({"files": ["input.csv"], "steps": [{}]}, "steps[0].path"),
            ({"files": ["input.csv"], "inputs": [None]}, "inputs"),
            ([], "JSON"),
        ]:
            with self.subTest(value=value):
                path.write_text(json.dumps(value), "utf8")
                self.assertIn(field, self.call(path, code=2))
        path.write_text("{", "utf8")
        self.assertIn("研究档案", self.call(path, code=2))

    def test_disclosure_detects_gaps_without_echoing_dialogue(self):
        self.detach("skills/mcm-disclosure", "trace.py")
        entry = dict(id="A1", date="2026-02-01", tool="示例工具", version="v1", purpose="校对",
                     query="private-question", output="private-answer", adopted="no",
                     verification="对照原文", location="p.2", reference="[1]")
        ok = self.call(self.table("log.csv", entry))
        self.assertIn("待查行 0", ok)
        bad = self.call(self.table("log.csv", entry, dict(entry, version="TBD", location=" ")), code=1)
        for label in ("version", "location", "duplicate id"):
            self.assertIn(label, bad)
        for key in ("query", "output"):
            self.assertNotIn(entry[key], ok + bad)

    def test_modeling_prints_selected_fields_only(self):
        self.detach("methods/mcm-modeling", "read_method.py")
        path = self.work / "record.json"
        method = dict(id="demo", title="常数模型", inputs=["y"], validation="测试集误差",
                      baseline="训练集均值", theory="预测为常数", steps=["拟合", "预测"])
        path.write_text(json.dumps(dict(method, unrelated="private")), "utf-8-sig")
        self.assertEqual(json.loads(self.call(path)), method)
        for value in [dict(method, validation=""), [method], {"title": "缺少输入"}]:
            with self.subTest(value=value):
                path.write_text(json.dumps(value), "utf8")
                self.assertIn("record.json", self.call(path, code=1))

    def test_figures_grouped_keys_and_finite_values(self):
        self.detach("figures/mcm-figures", "series.py")
        path = self.work / "试验.csv"
        valid = "run,iteration,objective\na,1,3\nb,1,2\na,2,1\n"
        path.write_text(valid, "utf8")
        args = (path, "--x", "iteration", "--y", "objective")
        group = ("--group", "run")
        self.assertIn("唯一键 3 需核对记录 0", self.call(*args, *group))
        self.assertIn("重复键 True", self.call(*args, code=1))
        path.write_text(valid + "a,2,4\nb,3,NaN\n,4,1\nc,5,inf\n", "utf8")
        bad = self.call(*args, *group, code=1)
        self.assertIn("需核对记录 4", bad)
        self.assertEqual(bad.count("数值有效 False"), 2)
        self.assertIn("键完整 False", bad)
        self.assertIn("重复键 True", bad)
        self.assertIn("缺列", self.call(*args, "--group", "seed", code=1))


if __name__ == "__main__":
    unittest.main()
