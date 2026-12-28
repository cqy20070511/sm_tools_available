"""Run with python -m unittest lab.test_lab -v. No files are created by these tests."""
import csv
import hashlib
import io
import json
import math
from pathlib import Path
from contextlib import nullcontext
from unittest import TestCase
from unittest.mock import patch

from . import _safe, _save_table, analyze, inspect_table
from ._read import load
from .demo import OPTIONS, SOURCE, derive

FIXTURES = Path(__file__).resolve().parent / "example"
EXAMPLE = FIXTURES / "lake_ontario.csv"
RESULTS = FIXTURES / "results"


def virtual(text, ext=".csv", enc="utf-8", **roles):
    """Exercise the normal parser from an in-memory byte stream."""
    data = text.encode(enc)
    with patch.object(Path, "is_file", return_value=True), \
            patch.object(Path, "read_bytes", return_value=data), \
            patch.object(Path, "stat") as stat:
        stat.return_value.st_size = len(data)
        result = analyze("virtual"+ext, None, **roles)
    json.dumps(result, ensure_ascii=False, allow_nan=False)
    return result


class InputTests(TestCase):
    def test_supported_encodings(self):
        for enc in ("utf-8", "utf-8-sig", "gb18030", "utf-16"):
            with self.subTest(enc):
                r=virtual("日期\t数值\n1\t2.5\n2\t3.5", ".tsv", enc, target="数值")
                self.assertEqual(r["source"]["encoding"], enc)
                self.assertEqual(r["columns"], ["日期","数值"])
                self.assertEqual(r["profile"][1]["mean"], 3)

    def test_headers_and_delimiter(self):
        r=virtual("name;value;value;\na;2;3;r\nb;3;4;s\n")
        self.assertEqual(r["columns"], ["name","value","value__2","column_4"])
        self.assertEqual(r["source"]["delimiter"], ";")
        self.assertEqual(r["rows"], 2)

    def test_physical_rows_and_quoted_text(self):
        data=b'key,value\n"line\nbreak",2\n\nplain,4\n'
        with patch.object(Path,"read_bytes",return_value=data):
            frame, info, _ = load(EXAMPLE)
        self.assertEqual(list(frame.index), [2,5])
        self.assertEqual(info["blank_rows"], 1)

    def test_mixed_numbers_and_percentages(self):
        r=virtual('id,y,rate\n00001,"1,000.50",80%\n00002,−2,40％\n')
        self.assertEqual(r["profile"][0]["kind"], "text")
        self.assertAlmostEqual(r["profile"][1]["mean"], 499.25)
        self.assertAlmostEqual(r["profile"][2]["mean"], .6)
        with self.assertRaises(ValueError):
            virtual("rate,x\n2%,a\n.3,b", target="rate")
        with self.assertRaises(ValueError):
            virtual("rate,x\n15%,a\n20%,b", target="rate",unit="%")

    def test_hard_failures(self):
        for txt,roles in [
            ("a,b\n1",{}), ("a,b\n1,2,3",{}), ("a,b\n1,2",{"target":"unknown"}),
            ("a,b\n1,2",{"predicted":"b"}), ("a,b\n1,2",{"baseline":"b"}),
            ("a,b\n1,2",{"actual":"a","predicted":"a"}),
            ("a,b\n1,2",{"group":"a","time_col":"a"}),
            ("a,b\nx,y",{"target":"a"}), ("a,b\nx,wrong",{"time_col":"b"}),
            ("a,b\n1,2",{"sheet":"Sheet1"}), ("title",{}),
            ("a,b\n1,18646998609544960123",{"time_col":"b"})]:
            with self.subTest(txt=txt,roles=roles), self.assertRaises(ValueError):
                virtual(txt, **roles)

    def test_xlsx_preamble_and_sheet_selection(self):
        if not SOURCE.exists():
            self.skipTest("Optional 2024 D workbook was not downloaded")
        table=inspect_table(SOURCE, "Lake Ontario")
        self.assertEqual((table["rows"],table["header_row"]), (23,7))
        self.assertEqual(table["columns"][:3], ["Year","Jan","Feb"])
        self.assertEqual(len(table["sheets"]),11)
        with self.assertRaises(ValueError):
            inspect_table(SOURCE,"no such sheet")

    def test_formula_text_and_markdown(self):
        for x in ("=1+2", "+abc", "-abc", " @test", "＝1"):
            self.assertEqual(_safe(x), "'"+x)
        self.assertEqual(_safe("-2.5e-3"), "-2.5e-3")
        r=virtual("name,y\n<b>|[a],3\nz,1",group="name",target="y")
        self.assertNotIn("<b>", r["markdown"])
        self.assertIn(r"&lt;b&gt;\|", r["markdown"])

    def test_safe_csv_and_nulls(self):
        buf=io.StringIO(newline="")
        with patch.object(Path, "open", return_value=nullcontext(buf)) as writer:
            _save_table(Path("test.csv"), [{"@field":"=1+2","number":-2.5,"empty":None}])
            writer.assert_called_with("x",encoding="utf-8-sig",newline="")
        self.assertEqual(list(csv.reader(io.StringIO(buf.getvalue()))),[
            ["'@field","number","empty"],["'=1+2","-2.5",""]])


class StatisticalTests(TestCase):
    def test_duplicate_missing_outlier_and_nonnumeric(self):
        r=virtual("g,y\ns,1\ns,1\ns,1\ns,1\ns,98\ns,NA\ns,bad\n",group="g",target="y")
        self.assertEqual(r["quality"],dict(missing_cells=1,duplicate_rows=3,invalid_numeric=1,flagged_outliers=1))
        self.assertEqual(r["groups"][0]["n"],5)
        self.assertEqual(r["groups"][0]["unavailable"],2)
        self.assertAlmostEqual(r["groups"][0]["mean"], 20.4)

    def test_group_intervals_and_missing_labels(self):
        r=virtual("g,v\nA,1\nA,2\nA,3\nB,3\nNA,4\n",group="g",target="v")
        a,b,c=r["groups"]
        self.assertAlmostEqual(a["sd"],1)
        self.assertAlmostEqual(a["ci95_low"],2-4.30265272975/math.sqrt(3))
        self.assertIsNone(b["ci95_low"])
        self.assertEqual(c["mean"],4)
        self.assertEqual(sum(d["rows"] for d in r["groups"]),5)

    def test_paired_metrics_exclude_same_rows(self):
        r=virtual("y,p,b\n0,2,1\n2,1,5\n3,,0\n4,999,\n",actual="y",predicted="p",baseline="b")
        score=r["evaluation"]
        self.assertEqual(score["excluded"],2)
        self.assertEqual(score["model"]["n"],score["baseline"]["n"])
        self.assertEqual(score["model"]["mae"],1.5)
        self.assertAlmostEqual(score["model"]["rmse"], math.sqrt(2.5))
        self.assertEqual(score["model"]["r2"], -1.5)
        self.assertEqual(score["model"]["mape_n"],1)
        self.assertEqual(score["model"]["mape_pct"],50)
        self.assertEqual(score["model"]["bias_actual_minus_predicted"],-.5)
        self.assertEqual(score["improvement"]["delta_mae"],.5)
        self.assertEqual(score["improvement"]["pct"],25)
        self.assertEqual(score["improvement"]["wins"],1)
        self.assertEqual(score["improvement"]["losses"],1)

    def test_zero_and_constant(self):
        s=virtual("y,p,b\n0,1,0\n0,2,0",target="y",predicted="p",baseline="b")["evaluation"]
        self.assertIsNone(s["model"]["r2"])
        self.assertIsNone(s["model"]["mape_pct"])
        self.assertIsNone(s["improvement"]["pct"])
        self.assertEqual(s["model"]["n"],2)

    def test_missing_pair_all(self):
        s=virtual("y,p,b\n1,1,NA\n0,2,NA",actual="y",predicted="p",baseline="b")["evaluation"]
        self.assertEqual(s["excluded"],2)
        self.assertIsNone(s["model"]["mae"])
        self.assertIsNone(s["improvement"]["ci95_high"])

    def test_decimal_errors_tie(self):
        s=virtual("y,p,b\n.3,.1,.5",actual="y",predicted="p",baseline="b")["evaluation"]
        self.assertEqual(s["improvement"]["ties"],1)

    def test_invalid_timestamps_and_overlap(self):
        r=virtual("s,t,y,p,split\nA,2,5,4,train\nA,1,4,4,train\nA,1,4,5,test\nB,3,6,5,test\nB,bad,5,5,test",
                  group="s",time_col="t",actual="y",predicted="p")
        checks=r["time"]
        self.assertTrue(checks["split_order_overlap"])
        self.assertEqual((checks["repeats"],checks["reversals"],checks["invalid"]), (1,1,1))
        self.assertEqual(checks["slices"][0]["rows"],2)
        self.assertEqual(sum(d["model_n"] for d in r["metrics"] if d["scope"]=="time"),4)
        self.assertEqual(sum(d["model_n"] for d in r["metrics"] if d["scope"]=="split"),5)
        self.assertEqual(r["evaluation"]["model"]["n"],5)

    def test_valid_split_and_timezone(self):
        r=virtual("t,split,y\n2024-01-02T01:00:00+02:00,train,5\n2024-01-02T00:00:00Z,test,5",
                  time_col="t",target="y")
        self.assertFalse(r["time"]["split_order_overlap"])
        self.assertEqual(r["time"]["distinct"],2)

    def test_risk_prompt_and_limits(self):
        r=virtual("y,p,copy,future_value,private_note\n" +
                  "".join(f"{i},{i},{i},7,shouldnotappear\n" for i in range(1,10)),
                  actual="y",predicted="p")
        self.assertEqual(set(r["leakage_candidates"]),{"copy","future_value"})
        self.assertNotIn("shouldnotappear",r["prompt"])
        self.assertLessEqual(len(r["prompt"]),2900)
        self.assertIn("泄漏"," ".join(r["warnings"]))
        self.assertFalse(r["files"])


class RealDataTests(TestCase):
    def test_non_destructive_second_export(self):
        # Re-use a real directory in this test with all writes redirected into memory.
        buffers={}
        opener=Path.open
        def fake_open(path,mode,**kwargs):
            if mode=="rb":
                return opener(path,mode,**kwargs)
            self.assertEqual(mode,"x")
            buffers[path.name]=io.StringIO(newline="")
            return nullcontext(buffers[path.name])
        with patch.object(Path,"open",fake_open), patch.object(Path,"mkdir"):
            r=analyze(EXAMPLE,RESULTS,**OPTIONS)
        self.assertEqual(len(r["files"]),11)
        for filename in r["files"]:
            f=Path(filename)
            self.assertTrue(f.is_absolute())
            self.assertEqual(f.parent.parent,RESULTS)
            self.assertTrue(f.parent.name.startswith("run_"))
        portable=json.loads(buffers["results.json"].getvalue())
        self.assertEqual(set(portable["files"]),set(buffers))
        self.assertEqual(buffers["report.md"].getvalue(),r["markdown"])
        self.assertEqual(len(list(csv.DictReader(io.StringIO(buffers["residuals.csv"].getvalue())))),72)

    def test_original_rebuild(self):
        if not SOURCE.exists():
            self.skipTest("Optional 2024 D workbook was not downloaded")
        data, digest = derive()
        self.assertEqual(digest,"e853fc4f090df40e8bd19beda511a4d6a96376e74346d73dd5759cafcbc1cfd0")
        self.assertEqual(EXAMPLE.read_bytes(),data)

    def test_recompute_reports_and_files(self):
        digest=hashlib.sha256(EXAMPLE.read_bytes()).hexdigest()
        r=analyze(EXAMPLE,None,**OPTIONS)
        self.assertEqual(digest,hashlib.sha256(EXAMPLE.read_bytes()).hexdigest())
        self.assertEqual(digest,r["source"]["sha256"])
        self.assertEqual(r["evaluation"]["model"]["n"],72)
        self.assertAlmostEqual(r["evaluation"]["model"]["mae"],.088125)
        self.assertAlmostEqual(r["evaluation"]["baseline"]["mae"],8.71/72)
        self.assertEqual([d["n"] for d in r["groups"]],[18]*4)
        self.assertLess(r["metrics"][-1]["improvement_delta_mae"],0)
        self.assertLessEqual(len(r["prompt"]),2900)
        saved=json.loads((RESULTS/"results.json").read_text(encoding="utf-8"))
        for key in ("columns","rows","quality","roles","warnings","time"):
            self.assertEqual(r[key],saved[key])
        self.assertEqual(len(saved["files"]),11)
        for name in saved["files"]:
            self.assertTrue((RESULTS/name).is_file())
        with (RESULTS/"residuals.csv").open(encoding="utf-8-sig",newline="") as f:
            vals=list(csv.DictReader(f))
        self.assertEqual(len(vals),72)
        self.assertAlmostEqual(sum(float(d["abs_error"]) for d in vals)/72,.088125)
        self.assertEqual([int(v["source_row"]) for v in vals], list(range(2,74)))
        self.assertEqual({d["paired"] for d in vals},{"True"})
