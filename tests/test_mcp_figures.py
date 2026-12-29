"""Exercise the MCP figure catalog with and without the private image collection."""
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from app import mcp_figures as figures


class FigureTests(unittest.TestCase):
    @unittest.skipUnless(shutil.which("node"), "Node is optional at runtime")
    def test_export_matches_browser(self):
        subprocess.run(["node", "tools/build_mcp_figures.cjs", "--check"], cwd=figures.ROOT, check=True)

    def test_public_checkout(self):
        with tempfile.TemporaryDirectory() as temp, patch.object(figures, "WINNERS", Path(temp) / "absent"):
            catalog = figures.records()
            self.assertEqual(len(catalog), 414)
            self.assertEqual(len({key.split("~")[0] for key in catalog}), 56)
            self.assertIn("遗传算法", catalog["fig:convergence~lagoon"]["keywords"])
            self.assertIn("MIT License", figures.files("fig:network~awe12")["SOURCE.txt"].decode())
            seen = set()
            for key, row in catalog.items():
                self.assertEqual(row["kind"], "figure")
                self.assertEqual(row["id"], key)
                assets = figures.files(key)
                image, = set(assets) - {"SKILL.md", "SOURCE.txt"}
                self.assertIn(image, {"reference.png", "reference.jpg"})
                self.assertEqual(image, "reference" + assets[image].suffix)
                self.assertGreater(assets[image].stat().st_size, 0)
                self.assertIn(image, assets["SKILL.md"].decode())
                self.assertTrue(assets["SOURCE.txt"])
                seen.add(assets["SKILL.md"])
            self.assertEqual(len(seen), len(catalog))
            for bad in ["fig:../README.md", "winner:2026-D-2608869-022-1", "fig:missing", ""]:
                with self.assertRaises(KeyError):
                    figures.files(bad)

    @unittest.skipUnless(figures.WINNERS.is_file(), "Local winner collection only")
    def test_installed_winners(self):
        rows = json.loads(figures.WINNERS.read_text(encoding="utf-8"))["items"]
        catalog = figures.records()
        self.assertEqual({key for key in catalog if key.startswith("winner:")},
                         {"winner:" + row["file"] for row in rows})
        for link_only in (False, True):
            row = next((r for r in rows if bool(r.get("linkOnly")) == link_only), None)
            if not row:
                continue
            key = "winner:" + row["file"]
            self.assertEqual(catalog[key]["link_only"], link_only)
            self.assertIn(row["id"], catalog[key]["title"])
            assets = figures.files(key)
            self.assertEqual("reference.png" in assets, not link_only)
            self.assertIn("mcm-paper-" + row["file"].lower(), assets["SKILL.md"].read_text("utf-8"))
            self.assertIn(row["id"], assets["SOURCE.txt"].read_text("utf-8"))

    def test_partial_and_restricted_collection(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp).resolve()
            index = root / "index.json"
            row = dict(file="sample", id="paper", page=1, kind="bar", linkOnly=True)
            payload = dict(items=[row, dict(row, file="../hidden"), dict(row, kind="..", file="bad")],
                           papers={"paper": {"title": "Example"}}, kinds={"bar": {"name": "柱状图"}})
            index.write_text(json.dumps(payload), encoding="utf-8")
            with patch.multiple(figures, ROOT=root, ATLAS=root / "absent", WINNERS=index):
                self.assertEqual(list(figures.records()), ["winner:sample"])
                self.assertEqual(set(figures.files("winner:sample")), {"METADATA.json"})
                folder = root / "figures/bar/sample"
                folder.mkdir(parents=True)
                for name in ("SKILL.md", "SOURCE.txt", "reference.png"):
                    (folder / name).write_bytes(b"example")
                self.assertEqual(set(figures.files("winner:sample")), {"SKILL.md", "SOURCE.txt"})
                self.assertFalse(figures._local_file(root / "figures/../index.json"))
                self.assertFalse(figures._local_file(Path(__file__).resolve()))


if __name__ == "__main__":
    unittest.main()
