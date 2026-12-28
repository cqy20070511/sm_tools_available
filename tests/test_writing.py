"""Run with python -m unittest discover -s tests -p test_writing.py -v.

Every generated document and preview is confined to a per-test temporary folder.
The optional local peer PDF is only read and is never modified.
"""
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unicodedata
import unittest
from unittest.mock import patch

import pymupdf as fitz
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen.canvas import Canvas

from writing.check import check, plain_tex
from writing.demo import build as build_demo
from writing.language import profile
from writing.layout import inspect, report as layout_report
from writing.review import repair, review, report as review_report

TEAM = "2734567"
HOME = ("2027 MCM/ICM Summary Sheet\nProblem Chosen D\nSummary\n"
        "Our team models the cost of water supplies in three cities.")
BODY = "We revise the monthly demand estimate after reviewing the latest meter readings."
AI = "Report on Use of AI\nWe used OpenAI [1] to review grammar. We checked each suggestion."
WEAK = """# Summary
We estimate monthly demand for three cities to guide water allocation decisions.
It is worth noting that our model was highly accurate.
Our study proves that the policy is superior.

## 1 Model Development
We fit a trend model to 36 months of readings [4].
"""
REVISED = """# Summary
We estimate monthly demand to help the water utility plan storage.
On 12 held-out months, the MAE fell from 3.4 to 2.3 m relative to the baseline [4].

## 1 Assumptions
We assume that inflows are constant because the gauges use monthly averages.

## 2 Model Development
We implement a rolling trend model.

## 3 Validation
We evaluated results on the held-out test set.
We estimated a 95% confidence interval by resampling months.

## 4 Sensitivity Analysis
Varying storage by 2% did not alter the policy.

## 5 Limitations
The model may underestimate peaks during storms.

## 6 Conclusion
We recommend a monthly review before choosing the policy.

## References
[4] Report on demand.
"""


def rules(data):
    return {item["rule"]:item for item in data["issues"]}


def signals(data):
    return {item["id"]:item for item in data["signals"]}


class Documents(unittest.TestCase):
    def setUp(self):
        temporary=TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.folder=Path(temporary.name)

    def pdf(self, pages, *, headers=None, extra=None, filename=TEAM+".pdf", author=""):
        path=self.folder / filename
        canvas=Canvas(str(path),pagesize=letter)
        canvas.setAuthor(author)
        for n,body in enumerate(pages,1):
            header=(headers or {}).get(n,f"Team # {TEAM}      Page {n} of {len(pages)}")
            if header:
                canvas.drawString(50,750,header)
            for i,line in enumerate(body.splitlines()):
                canvas.drawString(50,693-i*20,line)
            if extra:
                extra(canvas,n)
            canvas.showPage()
        canvas.save()
        return path


class SubmissionTests(Documents):
    def test_twenty_five_pages_plus_ai(self):
        path=self.pdf([HOME]+[BODY]*23+[
            "We used OpenAI to edit the summary [1].\nReferences\n[1] OpenAI. Model documentation.",
            AI, "Output 2. The team reviewed the proposed phrasing for the executive summary."])
        r=check(path,team=TEAM,problem="D",used_ai="yes")
        self.assertEqual((r["pages"],r["core_pages"],r["ai_start"]),(27,25,26))
        self.assertFalse(r["ai_shared_page"])
        self.assertEqual(r["features"]["section_pages"]["ai_report"],26)
        for rule in ("计页","AI 文献","AI 文内标注","AI 披露","页码","页眉队号"):
            self.assertNotIn(rule,rules(r))
        self.assertEqual(r["features"]["pages"],25)

    def test_ordinary_appendix_counts(self):
        r=inspect(self.pdf([HOME]+[BODY]*24+["Appendix A\n"+BODY,AI]),used_ai="yes")
        self.assertEqual(r["core_pages"],26)
        self.assertEqual(rules(r)["计页"]["level"],"error")

    def test_toc_alone_is_not_disclosure(self):
        path=self.pdf([HOME,"Table of Contents\n1 Introduction .... 3\nReport on Use of AI\n4",BODY])
        r=check(path,used_ai="yes")
        self.assertIsNone(r["ai_start"])
        self.assertEqual(r["core_pages"],3)
        self.assertIn("AI 披露",rules(r))
        self.assertNotIn("ai_report",r["features"]["sections"])

    def test_wrapped_heading_after_toc(self):
        path=self.pdf([HOME,"Contents\nReport on Use of AI .... 4",BODY,
                       "9.2 Report   on Use\nof AI\nWe recorded and checked all prompts and responses."])
        r=inspect(path,used_ai="yes")
        self.assertEqual((r["ai_start"],r["core_pages"]),(4,3))
        self.assertNotIn("AI 披露",rules(r))

    def test_mixed_page_excludes_only_ai_remainder(self):
        path=self.pdf([HOME,BODY+"\n"+AI,"We adjusted the final draft after consulting a dictionary."])
        r=check(path,used_ai="yes")
        self.assertEqual((r["core_pages"],r["ai_start"],r["ai_shared_page"]),(2,2,True))
        self.assertEqual(rules(r)["AI 报告共页"]["pages"],[2])
        self.assertIn("AI 文内标注",rules(r))
        self.assertIn("AI 文献",rules(r))

    def test_solution_after_ai_header_not_silently_waived(self):
        for title in ("6. Appendix A: Additional code", "5.2 Sensitivity Analysis", "References"):
            with self.subTest(title=title):
                r=inspect(self.pdf([HOME,BODY,AI,title+"\n"+BODY]),used_ai="yes")
                self.assertIsNone(r["ai_start"])
                self.assertEqual(r["core_pages"],4)
                self.assertIn("报告边界",rules(r))

    def test_empty_ai_record_or_conflicting_declaration(self):
        r=inspect(self.pdf([HOME,BODY,"Report on Use of AI"]),used_ai="no")
        self.assertIn("AI 记录内容",rules(r))
        self.assertIn("AI 使用",rules(r))

    def test_no_ai_prose_in_check_features(self):
        r=check(self.pdf([HOME,BODY,AI+"\nValidation\nIt is worth noting that the fit is perfect."]))
        self.assertNotIn("validation",r["features"]["sections"])
        self.assertFalse(r["editing"])

    def test_wrong_team_page_and_anonymity(self):
        path=self.pdf([HOME,"Prepared by Doe Research\n"+BODY],headers={2:"Team # 2745678  Page 7 of 10"},
                      filename="wrong-name.pdf",author="Fixture Author")
        r=inspect(path,problem="A",team=TEAM,year=2026,names="Doe Research",used_ai="no")
        seen=rules(r)
        self.assertEqual(seen["文件名"]["level"],"error")
        self.assertEqual(seen["题号"]["pages"],[1])
        self.assertIn("年份",seen)
        self.assertIn("文件属性",seen)
        for criterion in ("页眉队号","页码顺序","总页数","匿名词表","匿名线索"):
            self.assertEqual(seen[criterion]["pages"],[2])

    def test_draft_latex_and_no_physical_page_claim(self):
        text=(r"\begin{abstract}We study monthly water demand and local costs.\end{abstract}"
              "\n"+r"\section{Model Development}"+"\n"+BODY+"\n"
              +r"\section*{Report on Use of AI}"+"\nWe reviewed the proposed alternatives.")
        path=self.folder/"draft.tex"
        path.write_text(text,encoding="utf-8")
        self.assertEqual(plain_tex(text).count('Summary'),1)
        r=check(path,used_ai='yes')
        self.assertIsNone(r["pages"])
        self.assertIsNone(r["core_pages"])
        self.assertIn("终稿",rules(r))
        self.assertIn("model",r["features"]["sections"])
        self.assertNotIn("AI 披露",rules(r))

    def test_bad_inputs(self):
        for args in ({"text":""},{"text":BODY,"team":"secret"},{"text":BODY,"problem":"X"},
                     {"text":BODY,"year":999},{"text":BODY,"used_ai":"sometimes"}):
            with self.subTest(args=args), self.assertRaises(ValueError):
                check(**args)


class LayoutTests(Documents):
    def test_no_dependency_on_peer_analysis(self):
        with patch("writing.check.compare",side_effect=AssertionError("unexpected comparison")), \
             patch("writing.check.analyze_pages",side_effect=AssertionError("unexpected content analysis")):
            r=inspect(self.pdf([HOME,BODY]))
        for key in ("comparison","reading","notes","features","editing","signals"):
            self.assertNotIn(key,r)
        self.assertNotIn("suggest",r["counts"])
        self.assertNotIn("结构对照",layout_report(r))
        json.dumps(r,ensure_ascii=False,allow_nan=False)

    def test_thumb_pages_orphans_captions_crop_and_overlap(self):
        def add(canvas,page):
            if page==2:
                canvas.setFont("Helvetica",11.90)
                canvas.drawString(50,600,"At the rounding threshold.")
                canvas.setFont("Helvetica-Bold",16)
                canvas.drawString(50,72,"4 Model Validation")
            if page==3:
                canvas.setFont("Helvetica",10)
                canvas.drawString(50,610,"These lines overlap in this example.")
                canvas.drawString(50,610,"Additional overlapping text for geometry detection.")
                canvas.drawString(2,426,"Close to left edge.")
                canvas.drawString(50,64,"Table 1. Average cost each month.")
        path=self.pdf([HOME,BODY,BODY,BODY],extra=add)
        digest=hashlib.sha256(path.read_bytes()).hexdigest()
        output=self.folder/"preview"
        r=inspect(path,folder=output)
        self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(),digest)
        self.assertEqual(rules(r)["字号"]["pages"],[3])
        self.assertEqual(r["small_fonts"][0]["smallest"],10)
        self.assertEqual(len(r["thumbnails"]),4)
        self.assertIn("孤立",str(r["thumbnails"][1]["notes"]))
        for key in ("裁切边","重叠","图表标题位于页底"):
            self.assertIn(key,str(r["thumbnails"][2]["notes"]))
        for n,item in enumerate(r["thumbnails"],1):
            self.assertEqual(item["page"],n)
            pic=fitz.Pixmap(str(output/item["preview"]))
            self.assertIn(max(pic.width,pic.height), (380,381))
        self.assertIn("版面定位",layout_report(r))

    def test_sparse_pdf_gets_layout_without_content_claims(self):
        path=self.pdf([""],headers={1:""})
        r=inspect(path,folder=self.folder/"preview")
        self.assertIn("文本提取",rules(r))
        self.assertIn("空白",str(r["thumbnails"][0]["notes"]))
        self.assertTrue((self.folder/"preview"/r["thumbnails"][0]["preview"]).exists())
        with self.assertRaises(ValueError):
            check(path)

    def test_rotated_page_size_and_annotations(self):
        original=self.pdf([HOME,BODY,BODY])
        path=self.folder/"rotated.pdf"
        with fitz.open(original) as document:
            document[1].add_text_annot((100,100),"Review this note.")
            document[1].set_rotation(90)
            document.save(path)
        r=inspect(path)
        notes=str(r["thumbnails"][1]["notes"])
        for part in ("批注","旋转","尺寸"):
            self.assertIn(part,notes)
        self.assertNotIn("裁切边",notes)


class ContentTests(Documents):
    def test_demo_footer_is_not_a_numerical_result(self):
        path=build_demo(self.folder/"demo.pdf")
        r=review(path)
        numeric=signals(r)["quantity"]
        self.assertIn("第 3 页",numeric["where"])
        self.assertIn("60 loads",numeric["sample"])
        self.assertFalse(any("Deliberate errors" in i["original"] for i in r["notes"]))
        summary=next(i for i in r["notes"] if "摘要" in i["title"])
        self.assertIn("We study",summary["original"])
        self.assertNotIn("Problem Chosen",summary["original"])
        self.assertIn("字号",rules(inspect(path)))

    def test_repeated_margin_does_not_hide_actual_results(self):
        first="The shift reduced energy use by 3.7 kWh."
        pages=[first+"\nForecast error review\nAB / 01",
               first+"\nForecast error review\nAB / 02"]
        p=profile(pages)
        self.assertEqual([v["text"] for v in p["matches"]["quantity"]],[first,first])
        no_results=profile(["We check the original assumptions for our model.\nForecast error review\nAB / 01"])
        self.assertNotIn("quantity",no_results["matches"])
        continued=profile(["The new policy is highly\nForecast error review\nAB / 01",
                           "accurate with a 3.7 kWh reduction.\nForecast error review\nAB / 02"])
        self.assertIn("highly accurate",continued["rows"][0]["text"])
        self.assertEqual(continued["rows"][0]["end_page"],2)

    def test_actionable_difference_and_content_only(self):
        weak=review(text=WEAK,problem="D")
        complete=review(text=REVISED,problem="D")
        self.assertGreater(weak["summary"]["urgent"],complete["summary"]["urgent"])
        self.assertTrue({"英文","论证","结构"} <= {item["group"] for item in weak["notes"]})
        self.assertIn("validation",complete["features"]["sections"])
        self.assertNotIn("validation",weak["features"]["sections"])
        for key in ("validation","quantity","baseline","sensitivity","uncertainty","limitation"):
            self.assertGreater(signals(complete)[key]["count"],0)
        self.assertTrue(any("摘要" in item["title"] for item in weak["notes"]))
        for item in weak["notes"]:
            for key in ("where","difference","action","test","priority"):
                self.assertTrue(item[key])
        for key in ("issues","small_fonts","thumbnails","counts","ai_start"):
            self.assertNotIn(key,weak)
        self.assertIn("英文表达功能对比",review_report(weak))
        json.dumps(weak,ensure_ascii=False,allow_nan=False)

    def test_repair_preserves_evidence(self):
        s="It is worth noting that we utilized 37 samples in order to assess costs [4]."
        self.assertEqual(repair(s),"We used 37 samples to assess costs [4].")
        self.assertFalse(repair("We tested the model on seven cases."))
        r=review(text=WEAK,problem="D")
        matches=[i for i in r["notes"] if i["group"]=="英文" and i["original"]]
        self.assertTrue(any("proves" in i["original"] and "proves" not in i["example"]
                            and "因果" in i["action"] for i in matches))
        self.assertTrue(any("[" in i["example"] and "]" in i["example"] for i in matches))

    def test_shared_references_preserve_prior_result(self):
        prior="The held-out MAE fell from 3.8 to 2.5 L relative to our baseline [7]."
        ref="[4] Our uncertainty estimates used a confidence interval of 95%."
        for pages in ([HOME,prior+"\nReferences\n"+ref],[HOME+"\n"+prior+"\nReferences\n"+ref]):
            with self.subTest(length=len(pages)):
                matches=profile(pages)["matches"]
                self.assertIn("baseline",matches)
                self.assertEqual(matches["baseline"][0]["page"],len(pages))
                self.assertNotIn("uncertainty",matches)

    def test_sentence_split_over_a_page_break(self):
        path=self.pdf([HOME,"The effective method is reported to be highly",
                       "accurate on the largest hold-out set. We compare baseline predictions.\n"+BODY])
        r=review(path,problem="D")
        note=next(i for i in r["notes"] if "highly accurate" in i["original"])
        self.assertIn("第 2 页",note["where"])
        self.assertIn("第 3 页",signals(r)["baseline"]["where"])

    def test_body_and_wrapped_disclosure_on_same_page(self):
        text=("The test set MAE fell from 3.8 to 2.5 L relative to our baseline [7].\n"
              "Report on Use\nof AI\nWe generated excellent proposals using a confidence interval.")
        path=self.pdf([HOME,text,"We discuss the limitations of the generated proposals."])
        r=review(path,problem="D")
        self.assertGreater(signals(r)["baseline"]["count"],0)
        self.assertEqual(signals(r)["uncertainty"]["count"],0)
        self.assertEqual(signals(r)["limitation"]["count"],0)
        self.assertFalse(any("excellent proposals" in i["original"] for i in r["notes"]))

    def test_peer_anchor_points_to_real_text_and_excludes_self(self):
        r=review(text=WEAK,problem="D")
        ref=signals(r)["quantity"]["example"]
        if not ref:
            self.skipTest("Optional local English peer index unavailable")
        path=Path(__file__).resolve().parents[1]/ref["path"]
        if not path.is_file():
            self.skipTest("Optional peer PDF unavailable")
        with fitz.open(path) as doc:
            self.assertTrue(1<=ref["page"]<=len(doc))
            text=unicodedata.normalize("NFKC",doc[ref["page"]-1].get_text())
            self.assertIn(ref["locator"].casefold()," ".join(text.split()).casefold())
        self.assertIn(ref["id"],r["comparison"]["sample_ids"])
        selected=review(text=WEAK,problem="D",ids=[ref["id"]])
        self.assertEqual(selected["summary"]["n"],1)
        self.assertEqual(selected["comparison"]["sample_ids"],[ref["id"]])
        duplicate=review(path=path,problem="D",ids=[ref["id"]])
        self.assertEqual(duplicate["summary"]["n"],0)
        self.assertNotIn(ref["id"],duplicate["comparison"]["sample_ids"])
        self.assertFalse(duplicate["reading"])
        self.assertFalse(any(i["reference"] for i in duplicate["notes"]))


if __name__=="__main__":
    unittest.main()
