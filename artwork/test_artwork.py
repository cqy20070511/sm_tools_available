"""Offline checks. No model or network calls are made by these tests."""
from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from xml.etree import ElementTree

import pymupdf

from . import CATALOG, generate
from ._parse import ICONS, parse
from ._ink import wrap, width

HERE = Path(__file__).resolve().parent


class ArtworkTests(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory(dir=HERE)
        self.addCleanup(folder.cleanup)
        self.tmp = folder.name

    def check_files(self, rec):
        files = [Path(s) for s in rec["files"]]
        self.assertEqual([p.suffix for p in files], [".png", ".svg", ".pdf", ".json"])
        self.assertTrue(all(p.is_absolute() and p.is_file() for p in files))
        self.assertTrue(files[0].read_bytes().startswith(b"\x89PNG\r\n\x1a\n"))
        self.assertEqual(json.loads(files[3].read_text(encoding="utf-8")), rec["spec"])
        mat = ElementTree.parse(files[1])
        ns = "{http://www.w3.org/2000/svg}"
        self.assertIsNotNone(mat.find(".//"+ns+"path"))
        self.assertIsNone(mat.find(".//"+ns+"script"))
        with pymupdf.open(files[2]) as doc:
            self.assertEqual(len(doc), 1)
            page = doc[0]
            self.assertFalse(page.get_images())
            text = "".join(page.get_text().split())
            for n in rec["spec"]["nodes"]:
                self.assertIn("".join(n["label"].split()),text)
            for x,y,r,b,*_ in page.get_text("words"):
                self.assertGreaterEqual(min(x,y),0)
                self.assertLessEqual(r,page.rect.width)
                self.assertLessEqual(b,page.rect.height)
        return files

    def test_catalog(self):
        for diagram in CATALOG["kinds"]:
            for style in CATALOG["styles"]:
                with self.subTest(kind=diagram["id"],style=style["id"]):
                    result=generate(diagram["example"],self.tmp,diagram["id"],style["id"])
                    self.assertIsNone(result["log"])
                    self.assertEqual(result["warnings"],[])
                    self.check_files(result)

    def test_plain_and_natural_language(self):
        chinese="标题：径流模型\n先收集降水数据，然后检查缺失值，最后评估积水风险。"
        spec,warnings,_=parse(chinese)
        self.assertEqual(spec["title"],"径流模型")
        self.assertEqual([n["label"] for n in spec["nodes"]],["收集降水数据","检查缺失值","评估积水风险"])
        self.assertTrue(warnings)
        spec,_,_=parse("First collect samples, then fit a model, finally verify residuals.")
        self.assertEqual(len(spec["nodes"]),3)
        seq,_,_=parse("Load -> Fit -> Holdout")
        self.assertEqual(len(seq["edges"]),2)
        self.assertEqual(parse("A <- B → C")[0]["edges"][0]["source"],"n2")
        spec,_,_=parse("A -> B，A -> C\nB -> D\nC -> D","branch")
        self.assertEqual((len(spec["nodes"]),len(spec["edges"])),(4,4))

    def test_cycles_and_branches(self):
        for s in ["A -[x]-> B -[y]-> A","A -> B -> C -> D -> E -> F","A -[重试]-> A",
                  "A -[No]-> B -> C\nA -[Yes]-> C\nC -[Restart]-> A\nC -[Done]-> D",
                  "A -> B; C -> D", "起点 -[条件成立时允许继续向下执行]-> 后续步骤"]:
            self.check_files(generate(s,self.tmp,"feedback","accessible"))
        self.assertEqual(len(parse("a\nb\nc","feedback")[0]["edges"]),3)
        self.assertEqual({e["source"] for e in parse("a\nb\nc","branch")[0]["edges"]},{"n1"})

    def test_verbal_edges(self):
        spec,_,_=parse("植被覆盖抑制地表径流，地表径流加剧积水风险。","mechanism")
        self.assertEqual([e["label"] for e in spec["edges"]],["抑制","加剧"])
        self.assertEqual(len(spec["nodes"]),3)
        spec,_,_=parse("如果数据完整，则直接拟合，否则先处理缺失值。","branch")
        self.assertEqual([e["label"] for e in spec["edges"]],["是","否"])
        self.assertEqual(spec["nodes"][2]["label"],"先处理缺失值")
        spec,_,_=parse("Rainfall drives runoff. Runoff increases flood risk.","mechanism")
        self.assertEqual(len(spec["nodes"]),3)
        self.assertEqual([e["label"] for e in spec["edges"]],["drives","increases"])
        self.assertEqual(parse("降水不会导致缺水。","mechanism")[0]["edges"][0]["label"],"不会导致")
        spec,_,_=parse("If records overlap, group by ID, otherwise split at random.","branch")
        self.assertEqual([e["label"] for e in spec["edges"]],["Yes","No"])

    def test_text_and_roundtrip(self):
        title="标题：模型校验与稳健性分析"
        sample="传感设备观测 | 每小时流量 (m³/s) -> 清洗记录 -> Cross-validation -> Analysis and recommendations"
        first=generate(title+"\n"+sample,self.tmp)
        files=self.check_files(first)
        edited=json.loads(files[-1].read_text(encoding="utf-8"))
        edited["nodes"][1]["label"]="去除重复记录"
        edited["nodes"][1]["icon"]="filter"
        second=generate(json.dumps(edited),self.tmp,style="mono")
        self.assertEqual(second["spec"]["style"],"mono")
        self.assertEqual(second["spec"]["nodes"][1]["label"],"去除重复记录")
        self.check_files(second)
        self.assertEqual(len(list(Path(self.tmp).glob("*"))),8)

    def test_long_words_and_bidi(self):
        for raw in ["Mixed English 和中文附加说明", "A"*88, "异常样本是否来自同一台仪器？"]:
            lines=wrap(raw,21,175,True)
            self.assertTrue(all(width(s,21,True)<=175.01 for s in lines))
            self.assertEqual("".join(raw.split()),"".join("".join(lines).split()))
        self.check_files(generate(" -> ".join(f"step {i}" for i in range(18)),self.tmp,"abstract"))
        self.assertRaises(ValueError,generate,"A -> B\u202eC",self.tmp)

    def test_input_errors(self):
        for prompt in ["", "A -> ", " -> B", "{bad", {"nodes":[{"id":"n","label":"A"}],"edges":[{"source":"n","target":"x"}]},
                       {"nodes":[{"id":"n","label":"A"},{"id":"n","label":"B"}],"edges":[]},
                       " -> ".join("step "+str(i) for i in range(19)), "A | X -> A | Y"]:
            with self.subTest(prompt=prompt):
                self.assertRaises(ValueError,generate,prompt,self.tmp)
        self.assertRaises(ValueError,generate,"A -> B",self.tmp,style="../a")
        self.check_files(generate("标题：<script>alert(1)</script>\nA & B -> C < D",self.tmp))

    def test_all_icons(self):
        for i in range(0,len(ICONS),6):
            names=ICONS[i:i+6]
            obj={"nodes":[dict(id=k,label=k,icon=k) for k in names],
                 "edges":[dict(source=a,target=b) for a,b in zip(names,names[1:])]}
            self.check_files(generate(obj,self.tmp,"abstract"))

    def test_ai_extract_once_and_reject_invented_claims(self):
        log={"model":"mock"}
        with patch("app.ai.ask",return_value={"result":{"steps":["收集资料","验证模型"]},"log":log}) as mock:
            res=generate("先收集资料，最后验证模型。",self.tmp,model="mock")
            self.assertEqual(mock.call_count,1)
            self.assertEqual(res["log"],log)
            self.check_files(res)
        with patch("app.ai.ask",return_value={"result":{"steps":["收集资料","提高97%"]},"log":log}) as mock:
            res=generate("先收集资料，最后验证模型。",self.tmp,model="mock")
            self.assertEqual(mock.call_count,1)
            self.assertNotIn("97",json.dumps(res["spec"]))
            self.assertTrue(any("切回" in msg for msg in res["warnings"]))
        with patch("app.ai.ask",side_effect=ValueError("service unavailable")) as mock:
            res=generate("A -> B",self.tmp,model="offline")
            self.assertEqual(mock.call_count,1)
            self.assertEqual(len(res["spec"]["nodes"]),2)
            self.check_files(res)

    def test_concurrent_repeated_runs(self):
        with ThreadPoolExecutor(max_workers=3) as pool:
            results=list(pool.map(lambda i:generate(f"观测{i} -> 拟合 -> 检验",self.tmp),range(4)))
        paths=[path for result in results for path in result["files"]]
        self.assertEqual(len(set(paths)),16)
        for result in results:
            self.check_files(result)


if __name__=="__main__":
    unittest.main()
