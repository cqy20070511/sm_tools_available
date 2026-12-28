"""Offline tests. Run python -m unittest figures.test_figures from the project root."""
import itertools
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np

from ._core import BASE, CATALOG, CHARTS, CJK, STYLES, render_chart
from .audit import audit_bundle


class RealInputs(unittest.TestCase):
    def test_every_gallery_asset(self):
        for c, s in itertools.product(CHARTS.values(), STYLES):
            with self.subTest(chart=c["id"], style=s):
                path = BASE / "gallery" / s / (c["id"] + ".json")
                info = audit_bundle(path, BASE.parent / c["sample"], 160)
                self.assertFalse(info["errors"])
                self.assertGreater(info["png"]["width_px"], 650)
                self.assertEqual(info["source_type"], c["source"])
                if s == c["example"]:
                    self.assertIn("pdf", info)
                    self.assertGreater(info["svg"]["text_tags"], 0)
                    self.assertTrue(all(f["embedded"] for f in info["pdf"]["fonts"]))
                else:
                    self.assertEqual(len(info["verified_exports"]), 1)

    def test_catalog_synced(self):
        target = (BASE / "gallery" / "catalog.js").read_text(encoding="utf-8")
        obj = json.loads(target.removeprefix("window.MCM_ATLAS=").rstrip().removesuffix(";"))
        prompts = obj.pop("prompts")
        self.assertEqual(prompts, json.loads((BASE / "prompts.json").read_text(encoding="utf-8")))
        self.assertEqual(obj, CATALOG)
        self.assertEqual(len(STYLES), len(set(c["id"] for c in CATALOG["styles"])))
        for ref in [*STYLES.values(), *CHARTS.values()]:
            self.assertTrue((BASE.parent / ref["preview"]).is_file())
        for c in CHARTS.values():
            self.assertEqual(set(c["mapping"]), {item["key"] for item in c["fields"]})

    def test_metrics_from_source_tsv(self):
        records = {}
        with (BASE / "sources" / "gapminder.tsv").open(encoding="utf-8") as stream:
            next(stream)
            for line in stream:
                country, _, year, value, *_ = line.split("\t")
                records[(country, int(year))] = float(value)
        self.assertEqual(len(records), 1704)
        errors = np.array([v - records[(k, 2002)] for (k, t), v in records.items() if t == 2007])
        self.assertEqual(len(errors), 142)
        for name in ("parity", "residual"):
            meta = (BASE.parent / CHARTS[name]["preview"]).with_suffix(".json")
            data = json.loads(meta.read_text(encoding="utf8"))
            self.assertAlmostEqual(data["metrics"]["MAE"], np.mean(np.abs(errors)), places=8)
            self.assertAlmostEqual(data["metrics"]["RMSE"], np.sqrt((errors**2).mean()), places=8)
            self.assertAlmostEqual(data["metrics"]["mean_observed_minus_predicted"], errors.mean())

    def test_summaries(self):
        def summary(name):
            path = (BASE.parent / CHARTS[name]["preview"]).with_suffix(".json")
            return json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual(summary("sankey")["sankey"]["total"], 590)
        self.assertEqual(summary("hexbin")["hexbin"]["total"], 1704)
        self.assertEqual(sum(summary("hist")["histogram"]["counts"]), 142)
        self.assertEqual(sum(b["n"] for b in summary("calibration")["calibration"]), 2000)
        self.assertEqual(len(summary("flow")["flow"]["layers"]), 5)
        self.assertEqual(summary("box")["box"]["Oceania"]["n"], 2)


class CustomInputs(unittest.TestCase):
    def setUp(self):
        self.scratch = tempfile.TemporaryDirectory(dir=BASE)
        self.root = Path(self.scratch.name)

    def tearDown(self):
        self.scratch.cleanup()

    def render(self, text, chart, encoding="utf-8-sig", **kw):
        source = self.root / "input.csv"
        source.write_bytes(text.encode(encoding))
        kw.setdefault("formats", ("png",))
        kwargs = dict(csv_path=source, out_dir=self.root, chart=chart, dpi=100)
        paths = render_chart(**kwargs, **kw)
        return json.loads(Path(paths["meta"]).read_text(encoding="utf-8"))

    @unittest.skipUnless(CJK, "CJK font not available")
    def test_iso_dates_gbk_and_print_size(self):
        data = "日期,预测值,组别\n2026-02-17,2.4,方案甲\n2026-02-16,5.3,方案甲\n"
        meta = self.render(data, "line", "gb18030", mapping={"x":"日期", "y":"预测值", "group":"组别"},
                           title="方案比较", xlabel="日期", ylabel="输出值", note="单位为小时", paper=True,
                           formats=("png", "svg", "pdf"))
        info = audit_bundle(self.root / "figure.json", self.root / "input.csv", 160)
        self.assertFalse(info["errors"])
        self.assertGreaterEqual(info["pdf"]["min_source_font_pt"], 12.49)
        self.assertGreaterEqual(info["pdf"]["min_placed_font_pt"], 12)
        self.assertEqual(meta["ranges"]["y"], [2.4, 5.3])
        self.assertEqual(meta["encoding"], "gb18030")

    def test_pareto_ties_vs_quadratic_oracle(self):
        pts = np.random.default_rng(161).integers(0, 12, (90, 2))
        expected = [i for i, p in enumerate(pts)
                    if not any((q <= p).all() and (q < p).any() for q in pts)]
        body = "x,y\n" + "\n".join(f"{a},{b}" for a,b in pts)
        self.assertEqual(self.render(body,"pareto")["pareto"]["zero_based_rows"], expected)
        self.assertEqual(self.render("x,y\n1,1\n1,2\n1,1\n2,0\n3,0","pareto")["pareto"]["zero_based_rows"],
                         [0, 2, 3])

    def test_calibration_and_matrix(self):
        cal = self.render("prob,actual\n0,1\n1,1\n0.1,0\n0.99,1", "calibration")
        self.assertEqual([k["bin_index"] for k in cal["calibration"]], [0,1,9])
        self.assertAlmostEqual(cal["brier"], (1+.01+.0001)/4)
        matrix = self.render("x;y;z\na;c;1\nb;d;-4", "heatmap")
        self.assertEqual(matrix["missing_cells"], 2)
        self.assertIn("symmetric", matrix["scale"])

    def test_mixed_graph_and_flow(self):
        edges = "source,target\na,b\nb,c\na,c\nc,d"
        flow = self.render(edges, "flow")
        self.assertEqual(flow["flow"]["layers"], [["a"],["b"],["c"],["d"]])
        sankey = self.render("source,target,weight\na,b,2\na,b,1\na,c,0\nc,b,2", "sankey")
        self.assertEqual(sankey["sankey"]["by_target"], {"b":5.})
        self.assertEqual(sankey["sankey"]["unique_links"], 2)
        self.assertEqual(sankey["sankey"]["zero_weight_rows"], 1)

    def test_ordered_visits(self):
        obj = self.render("x,y,step\n3,0,2\n0,0,1\n3,4,3","route")
        self.assertEqual(obj["route"][""]["polyline_length"], 7)

    def test_mutations_are_detected(self):
        self.render("x,y\n1,1\n2,4", "line")
        csv = self.root / "input.csv"
        csv.write_text("x,y\n1,2",encoding="utf-8")
        (self.root / "figure.png").write_bytes(b"x")
        self.assertEqual(len(audit_bundle(self.root/"figure.json", csv)["errors"]), 2)

    def test_no_partial_update_if_render_fails(self):
        self.render("x,y\n1,1\n2,4", "line")
        png = self.root / "figure.png"
        before = png.read_bytes()
        with patch("matplotlib.figure.Figure.savefig", side_effect=OSError("disk full")):
            with self.assertRaises(OSError):
                self.render("x,y\n1,5\n2,6", "line")
        self.assertEqual(png.read_bytes(), before)

    def test_deny_malformed_inputs(self):
        checks = [
            ("line","x,x\n1,1",{}), ("line","x,y\n1,1,2\n2,3",{}),
            ("line","x,y\n1,\n2,3",{}), ("line","x,y\n1,NaN\n2,3",{}),
            ("line","x,y\n1,inf\n2,3",{}), ("line","x,y\n1,1\n1,3",{}),
            ("line","x,y\n1,1\n2,3",{"mapping":{"x":"y","y":"y"}}),
            ("line","x,y\n1,1\n2,3",{"stem":"../escape"}),
            ("line","x,y\n1,1\n2,3",{"mapping":{"bad":"y"}}),
            ("line","x,y\n2024-02-30,1\n2024-03-01,2",{}),
            ("band","x,y,low,high\n1,2,4,5\n2,5,3,4",{}),
            ("interval","label,y,low,high\nA,1,8,10",{}),
            ("box","group,y\n",{}), ("flow","source,target\na,b\nb,a",{}),
            ("sankey","source,target,weight\na,b,-1",{}),
            ("heatmap","x,y,z\na,b,1\na,b,2",{}),
            ("route","x,y,step\n1,2,1\n2,1,1",{}),
            ("calibration","prob,actual\n.1,2",{}), ("calibration","prob,actual\n1.5,1",{}),
            ("bar","label,y\na,2\na,1",{}), ("line","x,y\n1,2",{})]
        for chart, text, kw in checks:
            with self.subTest(chart=chart, data=text, kwargs=kw):
                with self.assertRaises(ValueError):
                    self.render(text, chart, **kw)


if __name__ == "__main__":
    unittest.main()
