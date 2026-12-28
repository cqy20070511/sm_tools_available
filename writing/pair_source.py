"""Create a local index of English prose in verified, cached MCM/ICM papers.

Run with python -m writing.pair_source. The generated sentence corpus stays in
tmp/, outside the directory exposed by the local document server. The locator
(paper, page, n) uses physical PDF pages and one-based order within that page.
Only layout artefacts are normalized. The source PDFs are never modified.
"""
from __future__ import annotations

import hashlib
import json
import re
import unicodedata
from pathlib import Path

import pymupdf


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "tmp/source_rows.json"
VALID = {"Outstanding Winner", "Finalist", "Meritorious Winner"}
_STOP = re.compile(
    r"^(?:(?:\d+(?:\.\d+)*|[IVX]+)[.)]?\s*)?(?:references?(?:\s+list)?|bibliography|"
    r"works cited|appendi(?:x|ces)(?:\s+[A-Z])?|(?:report (?:on|of) (?:the )?use of |"
    r"report (?:on|of) )(?:AI|artificial intelligence)(?: tools?)?|"
    r"(?:AI|artificial intelligence) (?:usage|use) report)[\s.*:]*$", re.I)
_JUNK = re.compile(
    r"(?:\bteam\s*(?:#|control number)|\bpage\s*\d+\s*of\s*\d+|(?:\.\s*){4,}|"
    r"\b(?:https?|ftp)://|www\.|@\w|doi\s*:|arxiv|et al\.,?\s*\(?\d{4}|"
    r"\b(?:chatgpt|openai|language model prompt|AI use report|MCM/ICM|"
    r"problem chosen|summary sheet|keywords?|key words|for office use|"
    r"journal of|university press|vol\.\s*\d|copyright|bibliography)\b)", re.I)
_CAPTION = re.compile(r"^(?:fig(?:ure)?\.?|table|chart|equation|algorithm|listing)\s*[\dA-Z]+(?:[.:\-]|\s+(?!shows?\b|summari[sz]es?\b|presents?\b|illustrates?\b|compares?\b|indicates?\b|depicts?\b|displays?\b|reveals?\b|provides?\b|lists?\b|reports?\b|gives?\b))", re.I)
_SECTION = re.compile(r"^(?:[IVX]+\.\s+|\d+(?:\.\d+)*[.)]?\s+)[A-Z]|^(?:contents|summary|abstract|introduction|background|conclusion|acknowledg(?:e)?ments?)\s*[:.]?$", re.I)
_BULLET = re.compile(r"^(?:[•●◇○◆■◦·➢▪►▶➤※\ue000-\ufaff]|[-–—]\s+|\(?\d{1,2}[.)]\s+)\s*")
_END = re.compile(r"""[.!?](?:[’”"')\]]+)?(?=\s|$)""")
_ABBR = re.compile(r"(?i)\b(?:mr|mrs|ms|dr|prof|vs|i\.e|e\.g|figs?|eqs?|tab|no|st|etc|approx|al|[A-Z](?:\.[A-Z])+)\.$")
_WORDS = re.compile(r"[A-Za-z]+(?:[-'’][a-z]+)*")
_VERB = re.compile(
    r"\b(?:am|is|are|was|were|be|will|did|do|does|has|have|had|should|could|"
    r"may|must|can|would|might|need|use|take|consider|build|construct|observe|assume|"
    r"apply|develop|choose|define|obtain|analy[sz]e|present|calculate|compare|predict|"
    r"evaluate|propose|find|let|set|show|suggest|determine|select|estimate|recommend|"
    r"denote|provide|introduce|establish|adopt|collect|illustrate|include|identify|"
    r"conduct|examine|implement|reveal|treat|account|follow|derive|combine|employ|"
    r"simulate|address|investigate|focus|fit|model|rank|lead|indicate|capture|yield|"
    r"make|express|utilize|design|construct|obtain|give|seek|see|"
    r"[a-z]{3,}(?:ed|izes|ises|ates|ows|ects|ives|ains|eeds|nds|ems|nts|sts|rms))\b", re.I)


def _clean_line(line):
    return " ".join(unicodedata.normalize("NFKC", line).replace("\xad", "").split())


def _prose(section):
    """Yield complete same-page sentences without rewriting spelling or grammar."""
    text = re.sub(r"(?<=[a-z])-\s*\n\s*(?=[a-z])", "", section)
    text = " ".join(text.split())
    pos = 0
    for match in _END.finditer(text):
        segment = text[pos:match.end()].strip()
        if _ABBR.search(segment) and match.end() < len(text):
            continue
        pos = match.end()
        s = _BULLET.sub("", segment)
        if not 35 <= len(s) <= 530 or not re.match(r"^[A-Z]", s):
            continue
        if _JUNK.search(s) or _CAPTION.search(s) or re.search(
                r"[\u3400-\u9fff\ue000-\ufaff\ufffd]|[\x00-\x1f]|[=∑∫≥≤{}^<>|]|"
                r"\b(?:idx|import numpy|return np|def [a-z_])\b|(?:\b\d+\.?\d*\s+){3,}|"
                r"(?:\b[A-Z]\s+){3,}|(?:\b\w+\s+)\d+(?:\.\d+)+\s+[A-Z][a-z]", s):
            continue
        if s.count("(") != s.count(")") or s.count("[") != s.count("]"):
            continue
        words = _WORDS.findall(s)
        if not 7 <= len(words) <= 85 or len(re.findall("[a-z]", s)) < .48 * len(s):
            continue
        if not _VERB.search(s) and not s.endswith("?"):
            continue
        if len([w for w in words if w[0].isupper()]) > max(5, .55*len(words)):
            continue
        yield s


def _paragraphs(blocks, page_no):
    # No cross-page stitching. Every sentence must be verifiable on one PDF page.
    for block in blocks:
        if block[6] != 0:
            continue
        buf = []
        for raw in block[4].splitlines():
            line = _clean_line(raw)
            if not line:
                continue
            # Several papers have a second contents page with a bare
            # "References" entry. Lowercase "reference." also ends body lines.
            if page_no >= 8 and line not in ("reference:", "reference.") and _STOP.fullmatch(line):
                if buf:
                    yield "\n".join(buf)
                yield None
                return
            if _JUNK.search(line) or re.match(r"^(?:#?\d{1,3}|Page \d+|[\d.\s]+|Team\s*\d+)$", line, re.I):
                if buf:
                    yield "\n".join(buf)
                buf = []
                continue
            if len(line) < 94 and _SECTION.search(line) and not re.search(r"[.!?]$", line):
                if buf:
                    yield "\n".join(buf)
                buf = []
                continue
            if _BULLET.match(line):
                if buf:
                    yield "\n".join(buf)
                buf = []
            buf.append(line)
        if buf:
            yield "\n".join(buf)


def _sentences(doc, ident):
    seen = set()
    for page_no, page in enumerate(doc, 1):
        blocks = page.get_text("blocks")
        raw = "\n".join(b[4] for b in blocks if b[6] == 0)
        if re.search(r"(?im)^\s*(?:table of )?contents\s*$", raw[:600]) or len(re.findall(r"(?:\.\s*){5,}", raw)) > (0 if page_no < 5 else 3):
            continue
        if page_no > 4 and re.search(r"(?im)^\s*(?:appendix\s+[A-Z]\s*[:.]|(?:report on|report of)\s+(?:the )?use of AI)", raw[:300]):
            break
        n = 0
        for paragraph in _paragraphs(blocks, page_no):
            if paragraph is None:
                return
            for sentence in _prose(paragraph):
                if sentence in seen:
                    continue
                seen.add(sentence)
                # Keep pre-filter candidate IDs stable. Some embedded PDF
                # fonts use supplementary private areas for ordinary letters.
                n += 1
                if re.search(r"[\U000f0000-\U0010ffff]", sentence):
                    continue
                yield {"paper": ident, "page": page_no, "n": n, "en": sentence}


def _check(item, doc):
    if not item.get("verified") or item["award"] not in VALID:
        return "缺少可核验的 O/F/M 赛果。"
    if item["id"] == "2025-C-2514137":
        return "作者提供的是中文版本，不纳入英文句库。"
    if len(doc) < 5:
        return "篇幅不足，无法确认是完整参赛论文。"
    head = "\n".join(doc[i].get_text() for i in range(3))
    if len(re.findall("[a-zA-Z]", head)) < 400 or len(re.findall("[一-鿿]", head)) > 300:
        return "正文语言或文字层不符合英文句库要求。"
    if item["team"] not in re.sub(r"\s+", "", head):
        # This author's public version masks the control number. The certificate
        # in that same repository and the official award list both show 2413552.
        if item["id"] == "2024-E-2413552":
            cert = ROOT / "library/tmp/owners/ydchen0806_24ICM.pdf"
            if cert.is_file():
                with pymupdf.open(cert) as c:
                    if item["team"] in c[0].get_text() and "Sustainability Study of the Property Insurance Industry" in " ".join(head.split()):
                        return ""
        return "未能在原稿中复核队号。"
    return ""


def build():
    """Inspect only catalogued local PDFs. Never follow catalogue URLs."""
    catalog = json.loads((ROOT / "library/catalog.json").read_text("utf-8"))
    papers, rows, files = [], [], set()
    base = (ROOT / "library/output/pdf").resolve()
    for item in catalog:
        rel = item.get("local_path")
        if not rel:
            continue
        ident = item["id"]
        meta = {key: item[key] for key in ("id", "year", "problem", "award", "title")}
        meta.update(path=rel, topic=item["topic_zh"], pages=0, reason="")
        papers.append(meta)
        path = (ROOT / rel).resolve()
        if not path.is_relative_to(base) or path.name != ident + ".pdf" or not path.is_file():
            meta["reason"] = "未找到对应的本地原稿。"
            continue
        digest = hashlib.sha256(path.read_bytes()).digest()
        if digest in files:
            meta["reason"] = "与已处理原稿内容重复。"
            continue
        files.add(digest)
        with pymupdf.open(path) as doc:
            meta["pages"] = len(doc)
            meta["reason"] = _check(item, doc)
            if not meta["reason"]:
                candidates = list(_sentences(doc, ident))
                if not candidates:
                    meta["reason"] = "无法提取可回查的英文完整句。"
                rows.extend(candidates)
    return {"papers": papers, "rows": rows}


if __name__ == "__main__":
    data = build()
    OUTPUT.parent.mkdir(exist_ok=True)
    OUTPUT.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(len(data["papers"]), "local PDFs,", len(data["rows"]), "candidate sentences")
