"""Read the workbench's published study indexes without starting the web app.

Only metadata is cached. Local originals stay as paths so the MCP caller can
filter them with is_private() before reading or including them in a bundle.
"""
from __future__ import annotations

import json
import re
import stat
from functools import cache
from pathlib import Path

from app.principles import principles

ROOT = Path(__file__).resolve().parents[1]
_PRIVATE = ("corpus/raw", "corpus/text", "library/output", "writing/official")
_MODULES = {
    "decision": "scipy",
    "dynamics": "scipy",
    "forecast": "scipy statsmodels",
    "networks": "networkx",
    "optimization": "scipy",
    "statistics": "scipy statsmodels scikit-learn networkx threadpoolctl",
}
# The desk is a menu, not permission to read arbitrary files it might reference.
_DOCUMENTS = {
    "README.md", "guide/美赛读题与算法讲义.html", "docs/validation.md", "corpus/lessons.txt",
    "writing/format.md", "writing/starter.tex", "writing/memo.md", "writing/english.md",
    "writing/demo.pdf", "writing/official/Contest_AI_Policy.pdf",
    "writing/official/MCM-ICM_Summary.docx", "writing/official/MCM-ICM_Summary.tex",
    "methods/README.md", "methods/guide.md", "methods/extended.md", "methods/sources.md",
    "methods/studies/README.md", "methods/studies/2023Y/README.md",
    "methods/studies/2024C/README.md", "methods/studies/2025C/README.md",
    "methods/studies/2026C/README.md", "artwork/README.md", "lab/README.md",
    "lab/example/results/report.md", "lab/example/lake_ontario.csv",
    "figures/gallery/index.html", "figures/guide.md", "figures/prompts.json",
    "figures/cases.md", "figures/research.md", "figures/qa/index.md",
    "library/index.html", "library/close_reading.md", "library/README.md",
}
_HEADINGS = dict(summary="摘要", contents="目录", intro="问题重述", assume="假设依据",
                 notation="符号", data="数据与参数", model="模型建立", validation="验证与评价",
                 sensitivity="敏感性", limits="优缺点与边界", conclusion="结论建议",
                 memo="备忘录", ref="参考文献", appendix="附录", ai="AI 报告")
_CLUES = dict(aim="研究目标", premise="假设陈述", basis="假设理由", definition="变量定义",
              dataSource="数据来源", clean="数据处理", calibrate="参数标定", build="建模步骤",
              bridge="前后衔接", number="百分比或金额", plot="引用图表", baseline="基线对照",
              holdout="样本划分与回测", error="误差指标", interval="区间估计", perturb="扰动设置",
              converge="迭代与收敛", limit="局限表述", advice="提出建议")


def is_private(path: Path) -> bool:
    """Classify a path returned by files(), without opening the file."""
    return any(path.is_relative_to(ROOT / prefix) for prefix in _PRIVATE)


def _file(relative: str) -> Path | None:
    """Reject traversal, symlinks and Windows junctions, including in ancestors."""
    path = ROOT
    for part in relative.split("/"):
        if not part or part.endswith((".", " ")) or re.search(r'[\\:*?"<>|\x00-\x1f]', part):
            return None
        path = path / part
        try:
            info = path.lstat()
        except OSError:
            return None
        if (stat.S_ISLNK(info.st_mode)
                or getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT):
            return None
    # The private figure-study PDF cache uses ordinary NTFS hard links.
    if info.st_nlink > 1 and not relative.startswith("library/output/figure-study/papers/"):
        return None
    return path if stat.S_ISREG(info.st_mode) else None


def _required(relative: str) -> Path:
    path = _file(relative)
    if not path:
        raise FileNotFoundError(f"缺少可用的工作台资料 {relative}")
    return path


def _load(relative: str):
    return json.loads(_required(relative).read_text("utf-8-sig"))


def _group(directory: str, names: str) -> dict:
    return {key: data for name in names.split()
            for key, data in _load(f"{directory}/{name}.json").items()}


class _PrincipleFiles:
    """Give the shared principle parser only the six published text files."""
    @staticmethod
    def glob(pattern):
        if pattern != "*.txt":
            raise ValueError(pattern)
        return [_required(f"methods/principles/{name}.txt") for name in
                ("advanced", "decision", "dynamics", "optimization", "stats", "swarm")]


@cache
def _index() -> dict[str, tuple[dict, dict]]:
    items = {}

    def add(kind, key, data, title, summary, terms, source, **extra):
        item_id = f"{kind}:{key}"
        if item_id in items:
            raise ValueError(f"重复资料编号 {item_id}")
        record = dict(id=item_id, kind=kind, title=title, summary=summary,
                      keywords=" ".join(str(t) for t in terms if t), source=source, **extra)
        items[item_id] = record, data

    theory = principles(_PrincipleFiles())
    lectures = _group("methods/lectures", "decision dynamics optimization stats")
    methods = {}
    for m in _load("methods/catalog.json") + _load("methods/extended.json"):
        key = m["id"]
        methods[key] = m["title"]
        m.update(theory=theory[key], lecture=lectures[key])
        add("method", key, m, m["title"], m["plain"],
            [*m["types"], *m["tags"], *m["keywords"], theory[key]["title"], lectures[key]["title"]],
            m["sources"][0], template=m["template"])
    for t in _load("methods/types.json"):
        add("type", t["id"], t, t['id'] + " · " + t["title"], t["plain"],
            [t["focus"], *t["examples"], *t["methods"], *(methods[k] for k in t["methods"])],
            t["sources"][0])

    lessons = {}
    for line in _required("corpus/lessons.txt").read_text("utf-8-sig").splitlines():
        if line.strip():
            key, name, tags, models, hint = line.split("|")
            lessons[key] = dict(name=name, tags=tags.split(), methods=models.split(), hint=hint)
    guides = _group("corpus/guides", "recent y1985 y1994 y2001 y2006 y2016 y2020")
    downloads = {x["file"]: x["source"] for x in _load("corpus/downloads.json")
                 if x["source"].startswith(("https://", "http://"))}
    for c in reversed(_load("corpus/problems.json")):
        key = c["id"]
        names = [c["file"], *c["attachments"]]
        c.update(lessons[key], guide=guides[key],
                 originals={n: downloads[n] for n in names if n in downloads})
        add("case", key, c, key + " · " + c["name"], c["hint"],
            [c["title"], c["contest"], *c["tags"], *c["methods"], *c["attachments"],
             guides[key]["title"], guides[key]["route"]], c["url"],
            year=c["year"], problem=c["problem"])

    anatomy = _load("library/anatomy-index.json")
    for p in _load("library/catalog.json"):
        key = p["id"]
        p.pop("local_path", None)  # local files are resolved by ID, never by index paths
        loc = anatomy["papers"].get(key, {})
        if key in anatomy["external"]:
            loc = {"figures": anatomy["external"][key]}
        p["anatomy"] = loc
        heads = {h: _HEADINGS[h] for labels in loc.get("heads", {}).values() for h in labels}
        clues = {k: _CLUES[k] for k in loc.get("clues", {})}
        figures = {kind: anatomy["kinds"][kind] for _, kind, *_ in loc.get("figures", [])}
        p["labels"] = {**heads, **clues}
        p["figure_kinds"] = figures
        signals = loc.get("methods", {})
        # Page numbers for author manuscripts refer to that version, even
        # when a second copy happens to appear in the archive.
        source = p["pdf_url"] or p["archive_url"] or p["source_url"]
        add("paper", key, p, key + " · " + (p["title"] or p["topic_zh"]),
            " · ".join(filter(None, [p["award"], p["topic_zh"], p.get("focus")])),
            [str(p["year"]) + p["problem"], p["contest"], p["problem_title"], *p["tags"],
             *p["labels"], *p["labels"].values(), *figures.values(),
             *signals, *(methods[k] for k in signals)], source,
            year=p["year"], problem=p["problem"], award=p["award"], pages=loc.get("pages"))
    for r in _load("library/close_reading.json"):
        paper = items["paper:" + r["id"]][0]
        add("reading", r["id"], r, r["id"] + " · " + r["title"], r["takeaway"],
            [paper["title"], r["question"], r["exercise"]], paper["source"])
    for i, x in enumerate(_load("library/reading.json")):
        add("other", i, x, f"{x['year']}{x['problem']} · {x['title']}", x["note"],
            [x["kind"], x["topic_zh"]], x["source_url"])
    for x in _load("writing/phrases.json"):
        add("phrase", x["id"], x, x["after"], x["before"], [x["group"], x["reason"]], x["source"])
    resources = _load("docs/resources.json")
    for x in resources:
        add("url", x["id"], x, x["title"], x["purpose"],
            [x["group"], x["types"], *x["tags"], x["note"]], x["url"])
    for x in _load("docs/desk.json"):
        rel = x["path"]
        if rel in _DOCUMENTS:
            source = rel
            if rel.startswith("writing/official/"):
                source = next((r["url"] for r in resources if r["url"].endswith("/" + Path(rel).name)), rel)
            entry = "README.md"
            if (Path(rel).suffix in {".txt", ".md", ".tex", ".csv", ".json"}
                    and not is_private(ROOT / rel) and _file(rel)):
                entry = "document/" + Path(rel).name
            add("doc", rel, x, x["title"], x["note"], [x["group"], rel], source, entry=entry)
    return items


def records() -> dict[str, dict]:
    """Return searchable summaries, independent of any installed private library."""
    return {key: record.copy() for key, (record, _) in _index().items()}


def _json(data) -> bytes:
    return (json.dumps(data, ensure_ascii=False, indent=2) + "\n").encode()


def _md(lines) -> bytes:
    return ("\n\n".join(filter(None, lines)) + "\n").encode()


def _bullets(lines) -> str:
    return "\n".join("- " + line for line in lines)


@cache
def _requirements() -> dict[str, str]:
    versions = {}
    for line in _required("requirements.txt").read_text("utf-8-sig").splitlines():
        if match := re.fullmatch(r"([\w-]+)>=(\d[\d.]*)", line):
            versions[match[1]] = line
    return versions


def _lesson(d: dict) -> bytes:
    lines = ["# " + d["title"], d.get("idea"), d.get("symbols"), d.get("story"), d.get("setup")]
    for step in d["steps"]:
        lines.append("## " + step["title"])
        if "blocks" in step:
            for block in step["blocks"]:
                lines.append(block.get("text") or "$$\n" + block["math"] + "\n$$")
        else:
            lines.extend([step["why"], "$$\n" + step["math"] + "\n$$", step["read"]])
    lines.extend([d.get("example"), "## 验证与复核", d["check"], _bullets(d["ask"]),
                  "## 论文表述示例", d["cn"], d["en"], d.get("avoid")])
    return _md(lines)


def _method(d, out, lines):
    out["原理.md"] = _lesson(d["theory"])
    out["讲义.md"] = _lesson(d["lecture"])
    lines.extend([d["principle"], "## 输入与输出", d["inputs"], d["outputs"], "## 假设与步骤",
                  d["assumptions"], _bullets(d["steps"]), "## 基线与验证", d["baseline"],
                  d["validation"], d["sensitivity"], d["pitfalls"], "## 推导与示例",
                  "参阅 [原理](原理.md) 和 [算例讲义](讲义.md)。"])
    if d["template"]:
        module = Path(d["template"]).stem
        if module not in _MODULES or d["template"] != f"templates/{module}.py":
            raise ValueError("未收录的算法模块")
        for name in (d["template"], "templates/_common.py", "templates/__init__.py"):
            out[name] = _required("methods/" + name)
        requirements = ["numpy", *_MODULES[module].split()]
        out["requirements.txt"] = "".join(_requirements().get(k, k) + "\n" for k in requirements).encode()
        out["example.json"] = _json(_load("methods/examples/inputs.json")[d["id"]])
        lines.extend(["## Python 调用", "在本目录运行。依赖见 requirements.txt。"
                      "example.json 仅用于试算，实际输入应按题目和数据重新确定。",
                      f"```python\nimport json\nfrom templates.{module} import {d['function']}\n"
                      "with open('example.json', encoding='utf-8') as f:\n"
                      f"    result = {d['function']}(**json.load(f))\nprint(result)\n```"])
    else:
        lines.append("此扩展方法不含独立代码模板。")
        if d["parent"]:
            lines.append("相关方法 · method:" + d["parent"])
    lines.extend(["## 参考资料", _bullets(d["sources"])])


def _case(d, out, lines):
    key, guide = d["id"], d["guide"]
    if not re.fullmatch(r"[0-9]{4}[A-FYZ]", key):
        raise ValueError("无效题号")
    lines.extend([d["title"], "## " + guide["title"], guide["lead"], guide["route"]])
    for part in guide["parts"]:
        lines.extend(["### " + part["title"], part["body"],
                      f"题面语句 {part['refs']} · 相关方法 method:{part['method']}"])
    lines.extend(["## 交付建议", guide["finish"], "## 原题与附件",
                  "导读为学习资料。请按题面原文核对条件，缺失原件可从下列来源查找。",
                  _bullets(f"{n} · {url}" for n, url in d["originals"].items())])
    out["导读.json"] = _json(guide)
    if path := _file(f"corpus/text/{key}.txt"):
        out["题面.txt"] = path
    for name in d["originals"]:
        if (re.fullmatch(key[:4] + r"[A-Za-z0-9_. -]*\.(?:pdf|zip|xlsx|csv|tsv)", name)
                and (path := _file("corpus/raw/" + name))):
            out[name] = path


def _pages(numbers):
    return "、".join(map(str, numbers))


def _paper(d, out, lines):
    key, loc = d["id"], d["anatomy"]
    if not re.fullmatch(r"[0-9]{4}-[A-FYZ]-[0-9]+", key):
        raise ValueError("无效论文编号")
    folder = {"author_local": "library/output/pdf",
              "filename_index": "library/output/figure-study/papers"}.get(d["access"])
    if folder and (path := _file(f"{folder}/{key}.pdf")):
        out[path.name] = path
    lines.extend([d["problem_title"], f"赛果核对（成绩单页码） · {d['source_url']}",
                  d.get("identity_note"), "若包内没有 PDF，请按来源核对原文。原件限个人学习，请勿转发。"])
    if not loc:
        lines.append("仅有赛果和来源索引，未收录论文正文页码。")
        return
    out["anatomy.json"] = _json(loc)
    lines.extend(["## 论文 PDF 页码", "以下页码按文件顺序计数。标题和关键词只用于定位，"
                  "请核对原文后判断是否实际采用了相应方法。"])
    labels = d["labels"]
    if "pages" in loc:
        lines.append(f"共 {loc['pages']} 页。")
        if loc["ocr"]:
            lines.append("OCR 页需核对识别结果 · " + _pages(loc["ocr"]))
        lines.append(_bullets(f"第 {n} 页 · " + "、".join(labels[h] for h in heads)
                              for n, heads in loc["heads"].items()))
        for name, title in (("methods", "方法词"), ("clues", "证据线索")):
            if loc[name]:
                lines.append("### " + title)
                for k, pages in loc[name].items():
                    label = labels[k] if name == "clues" else _index()["method:" + k][0]["title"] + f" (method:{k})"
                    lines.append(f"{label} · {_pages(pages)}")
        if loc["tables"]:
            lines.append("表格页 · " + _pages(loc["tables"]))
    if loc.get("figures"):
        lines.append("### 插图定位")
        lines.append(_bullets(f"第 {page} 页 · {d['figure_kinds'][kind]} · {key}-{suffix}"
                              for page, kind, suffix, _ in loc["figures"]))
    if "reading:" + key in _index():
        lines.append("对应精读笔记 · reading:" + key)


def files(item_id: str) -> dict[str, Path | bytes]:
    """Resolve a published ID only. Never open originals or evaluate scripts."""
    item, d = _index()[item_id]
    kind = item["kind"]
    out = {"README.md": b"", "record.json": _json(d)}
    lines = ["# " + item["title"], item["summary"], "来源 · " + item["source"]]
    if kind == "method":
        _method(d, out, lines)
    elif kind == "case":
        _case(d, out, lines)
    elif kind == "paper":
        _paper(d, out, lines)
    elif kind == "type":
        lines.extend([d["focus"], d["difficulty"], "## 工作步骤", _bullets(d["workflow"]),
                      d["algorithm"], _bullets("method:" + k for k in d["methods"]),
                      "## 交付物", _bullets(d["deliverables"]), "## 例题", _bullets(d["examples"]),
                      "## 参考资料", _bullets(d["sources"])])
    elif kind == "reading":
        lines.extend([f"对应论文 paper:{d['id']} · PDF 页码 {_pages(d['pages'])}",
                      "## 证据与局限", d["evidence"], d["limit"], "## 复核练习",
                      d["question"], d["exercise"], "## 英文表达", d["english"]])
    elif kind == "doc":
        if path := _file(d["path"]):
            name = "document/" + path.name
            out[name] = path
            if is_private(path):
                lines.append(f"选择附带原件后，请查阅 `{name}`。也可按上方来源核对原件。")
            else:
                lines.append("[" + item["title"] + "](" + name + ")")
        else:
            lines.append("本机没有安装该文档，请按上方来源核对原件。")
    elif kind == "url":
        lines.extend([d["note"], f"索引核对日期 {d['checked']}。使用前请确认来源的最新内容。"])
    elif kind == "phrase":
        lines = ["# " + d["group"], "## 原句", d["before"], "## 改写", d["after"],
                 "## 理由", d["reason"], "示例依据 · " + d["source"]]
    elif kind == "other":
        lines.extend([d["kind"], d["topic_zh"], d["portal_url"]])
    out["README.md"] = _md(lines)
    return out
