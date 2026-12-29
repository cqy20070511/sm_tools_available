"""Study materials remain usable on a checkout with no private libraries."""
import ast
from collections import Counter
import json
from pathlib import Path, PurePosixPath
import stat
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from app import mcp_study as study


class StudyMaterials(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = study.records()

    def test_public_catalog(self):
        counts = Counter(r["kind"] for r in self.catalog.values())
        self.assertEqual(counts, dict(method=85, type=6, case=148, paper=713, reading=12,
                                      other=222, url=65, phrase=30, doc=34))
        for item_id, item in self.catalog.items():
            self.assertEqual(item["id"], item_id)
            self.assertTrue(item_id.startswith(item["kind"] + ":"))
            for field in ("title", "summary", "keywords", "source"):
                self.assertIsInstance(item[field], str)
                self.assertTrue(item[field].strip(), item_id)
        self.assertNotIn(str(study.ROOT), json.dumps(self.catalog, ensure_ascii=False))
        self.assertNotIn("doc:skills/mcm-edit/SKILL.md", self.catalog)

    def test_method_content_and_dependencies(self):
        for key, item in self.catalog.items():
            if item["kind"] != "method":
                continue
            bundle = study.files(key)
            data = json.loads(bundle["record.json"])
            self.assertIn(data["theory"]["symbols"], bundle["原理.md"].decode())
            self.assertIn(data["lecture"]["steps"][-1]["math"], bundle["讲义.md"].decode())
            if item["template"]:
                self.assertIn("templates/__init__.py", bundle)
                self.assertIn("templates/_common.py", bundle)
                self.assertIsInstance(json.loads(bundle["example.json"]), dict)
                code = bundle[item["template"]].read_text(encoding="utf-8-sig")
                names = {node.name for node in ast.parse(code).body if isinstance(node, ast.FunctionDef)}
                self.assertIn(data["function"], names)
                self.assertIn("numpy", bundle["requirements.txt"].decode())
            else:
                self.assertFalse(any(name.endswith(".py") for name in bundle))
                self.assertNotIn("method:。", bundle["README.md"].decode())
        model = study.files("method:regression")
        self.assertIn("scikit-learn", model["requirements.txt"].decode())
        self.assertIn("numpy>=", model["requirements.txt"].decode())
        self.assertIn("from templates.statistics import regression", model["README.md"].decode())

    def test_distinguish_results_and_manuscript_pages(self):
        paper = study.files("paper:2025-C-2522127")
        data = json.loads(paper["record.json"])
        loc = json.loads(paper["anatomy.json"])
        self.assertIn("#page=13", data["source_url"])
        self.assertIn("validation", loc["heads"]["12"])
        self.assertEqual(loc["methods"]["regression"], [6, 12, 22, 23])
        self.assertIn("第 12 页 · 验证", paper["README.md"].decode())
        self.assertNotIn("local_path", data)
        self.assertNotIn("anatomy.json", study.files("paper:2026-A-2604991"))
        external = study.files("paper:2025-E-2521959")
        self.assertEqual(set(json.loads(external["anatomy.json"])), {"figures"})
        self.assertFalse(any(name.endswith(".pdf") for name in external))

    def test_useful_content_without_originals(self):
        with patch.object(study, "_file", return_value=None):
            for key in ("case:2025C", "paper:2025-C-2522127", "doc:writing/official/Contest_AI_Policy.pdf"):
                self.assertTrue(all(isinstance(v, bytes) for v in study.files(key).values()))
            guide = study.files("case:2025C")["README.md"].decode()
            self.assertIn("method:glm", guide)
            self.assertIn("R14–R18", guide)
            self.assertIn("2025_Problem_C_Data.zip", guide)
            self.assertIn("anatomy.json", study.files("paper:2025-C-2522127"))
        for key, term in [("type:C", "method:regression"), ("other:0", "点评线索"),
                          ("reading:2025-C-2510006", "paper:2025-C-2510006"),
                          ("phrase:en-01", "50,294"), ("url:L001", "https://")]:
            self.assertIn(term, study.files(key)["README.md"].decode())

    def test_originals_are_optional_paths(self):
        case = study.files("case:2025C")
        for name, rel in [
            ("题面.txt", "corpus/text/2025C.txt"),
            ("2025_2025_MCM_Problem_C.pdf", "corpus/raw/2025_2025_MCM_Problem_C.pdf"),
            ("2025_2025_Problem_C_Data.zip", "corpus/raw/2025_2025_Problem_C_Data.zip"),
        ]:
            self.assertEqual(case.get(name), study._file(rel))
            self.assertTrue(study.is_private(study.ROOT / rel))
        for key, folder in [("2025-C-2522127", "pdf"), ("2025-A-2500836", "figure-study/papers")]:
            name = key + ".pdf"
            path = study.ROOT / "library/output" / folder / name
            self.assertTrue(study.is_private(path))
            if path.is_file() and path.resolve() == path:
                self.assertEqual(study.files("paper:" + key)[name], path)
        self.assertFalse(study.is_private(study.ROOT / "writing/format.md"))
        self.assertTrue(study.is_private(study.ROOT / "writing/official/MCM-ICM_Summary.tex"))

    def test_all_bundle_names_and_originals(self):
        for item_id, item in self.catalog.items():
            bundle = study.files(item_id)
            entry = bundle[item.get("entry", "README.md")]
            self.assertFalse(isinstance(entry, Path) and study.is_private(entry))
            self.assertTrue(bundle["README.md"].decode().strip())
            self.assertIsInstance(json.loads(bundle["record.json"]), dict)
            for name, data in bundle.items():
                self.assertFalse(PurePosixPath(name).is_absolute())
                self.assertNotIn("..", name.split("/"))
                self.assertNotRegex(name, r"[:\\]")
                if isinstance(data, Path):
                    rel = data.relative_to(study.ROOT).as_posix()
                    self.assertFalse(rel.startswith(("output/", ".team/", "tmp/", "inbox/")))
                    self.assertEqual(data.resolve(strict=True), data)
                    if item_id.startswith(("paper:", "case:")):
                        self.assertTrue(study.is_private(data))
                else:
                    self.assertIsInstance(data, bytes)

    def test_unknown_ids_and_redirects(self):
        for item_id in ("doc:../README.md", "doc:output/work.json", "job:history", "doc:.team/users.json",
                        "paper:../../config", "case:2025C/../2026C", "method:__init__", "url:L000"):
            with self.assertRaises(KeyError):
                study.files(item_id)
        for name in ("../file", "/absolute", "C:/file", "x\\..\\path", "test:stream"):
            self.assertIsNone(study._file(name))
        for kind, flags in [(stat.S_IFLNK, 0), (stat.S_IFDIR, stat.FILE_ATTRIBUTE_REPARSE_POINT)]:
            redirect = SimpleNamespace(st_mode=kind, st_file_attributes=flags)
            with patch.object(Path, "lstat", return_value=redirect) as probe:
                self.assertIsNone(study._file("corpus/raw/test.pdf"))
                probe.assert_called_once()


if __name__ == "__main__":
    unittest.main()
