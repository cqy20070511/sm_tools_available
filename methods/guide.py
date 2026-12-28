"""Regenerate the offline reading guide from catalog.json, types.json and function docstrings."""
from __future__ import annotations

import ast
import json
from pathlib import Path
from urllib.parse import urlparse

BASE = Path(__file__).resolve().parent


def docs(path):
    tree = ast.parse(path.read_text(encoding="utf8"))
    return {node.name:(ast.get_docstring(node), ast.unparse(node.args),node.lineno)
            for node in tree.body if isinstance(node,ast.FunctionDef)}


def render(extended=False):
    cards = json.loads((BASE/"catalog.json").read_text("utf8"))
    types = json.loads((BASE/"types.json").read_text("utf8"))
    templates = {c["template"]:docs(BASE/c["template"]) for c in cards}
    links = {c["id"]:f"[{c['title']}](#{c['id']})" for c in cards}
    lines = ["# 美赛算法手册", "",
             "先按任务查找方法。每一节都给出方法原理和本地代码实际实现的范围。"
             "例如蒙特卡洛可以使用多种分布，库里的短例只计算相关需求与运力产生的缺口。", "",
             "[使用说明](README.md) · [扩展 40 讲](extended.md) · [真实赛题实验](studies/README.md) · [开源资源选择](sources.md)", "",
             "## 根据问题选择", "",
             "[COMAP 官方题型说明第 13 页](https://www.comap.com/images/blog/MCM-ICM_InfoSession_1-2026.pdf#page=13)给出近年类别。"
             "以下工作建议和模型映射由本项目整理。题面要求优先于字母。", ""]
    for item in types:
        lines.extend([f"### {item['id']} · {item['title']}", "", item["plain"], "", item["focus"], "",
                      "**难点**　"+item["difficulty"], "", "**算法要求**　"+item["algorithm"], "",
                      "**步骤**　"+" → ".join(item["workflow"]), "", "**交付**　"+"、".join(item["deliverables"]), "",
                      "**可尝试**　"+"、".join(links[x] for x in item["methods"]), ""])
        for example,url in zip(item["examples"],item["sources"][1:]):
            lines.append(f"- [{example}]({url})")
        lines.append("")
    if extended:
        parent = {c["id"]:f"[{c['title']}](guide.md#{c['id']})" for c in cards}
        cards = json.loads((BASE/"extended.json").read_text("utf8"))
        links = {c["id"]:f"[{c['title']}](#{c['id']})" for c in cards}
        lines = ["# 常用算法扩展 40 讲","",
                 "这里细分具体算法、适用场景与验证方式。若某节列出关联模板，它可能只实现了方法的一部分或相邻的基线。"
                 "请以模板函数说明为准。扩展卡可直接查阅和搜索，没有单独的可执行命令。","",
                 "[核心 45 种方法与可运行样例](guide.md) · [使用说明](README.md) · [真实赛题实验](studies/README.md)",""]
    lines += ["## 按方法查找", "", "| 方法 | 解决什么问题 | 对照方案 |", "|---|---|---|"]
    for c in cards:
        lines.append(f"| {links[c['id']]} | {c['plain']} | {c['baseline']} |")
    lines.append("")
    for c in cards:
        lines.extend([f"## {c['id']}", "", f"### {c['title']}", "", c["plain"], "",
                      "**练习情境**　"+c["example"], "", "**原理**　"+c["principle"], "",
                      "**前提**　"+c["assumptions"], "", "**输入**　"+c["inputs"], "", "**输出**　"+c["outputs"], ""])
        for i, step in enumerate(c["steps"]):
            lines.append(f"{i+1}. {step}")
        lines.append("")
        for key,label in [("baseline","对照"),("pitfalls","易错处"),("validation","怎样核验"),
                          ("sensitivity","怎样检查敏感性"),("cost","计算代价")]:
            lines.extend([f"**{label}**　"+c[key],""])
        if c["template"]:
            doc,args,number = templates[c["template"]][c["id"]]
            lines.extend([f"**本地函数**　[{c['template']}]({c['template']}#L{number})","",
                          f"`{c['id']}({args})`","",doc,""])
        elif c.get("parent"):
            lines.extend(["**关联模板**　"+parent[c["parent"]],""])
        lines.extend(["**英文句式**　用实际输出填空。未做的实验不要写入。", "", "> "+c["writing"], "",
                      " · ".join(f"[{urlparse(url).netloc} · {i+1}]({url})" for i,url in enumerate(c["sources"])),
                      "", "[回到索引](#按方法查找)", ""])
    return "\n".join(lines)


if __name__=="__main__":
    (BASE/"guide.md").write_text(render(),encoding="utf8")
    (BASE/"extended.md").write_text(render(extended=True),encoding="utf8")
