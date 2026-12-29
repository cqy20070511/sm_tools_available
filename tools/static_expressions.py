"""Export the public phrasebook and glossary without importing the desktop engine."""
import hashlib
import json
from pathlib import Path
import unicodedata


def build(root: Path, dest: Path) -> None:
    folder = Path(root) / "writing"
    # Only read the redacted release, even on machines with an installed full corpus.
    data = (folder / "phrasebook.public.json").read_text("utf-8-sig")
    glossary = (folder / "phrase_terms.txt").read_text("utf-8-sig")
    pack = json.loads(data)
    if pack.get("publicEdition") is not True:
        raise ValueError("缺少可发布的中英表达库")
    for paper in pack["papers"]:
        paper.pop("path", None)
    for entry in [*pack["styles"], *pack["pairs"]]:
        for example in entry.get("examples", []):
            # Keep the page reference and search cues, never a cached full quotation.
            example.pop("en", None)
    terms = {}
    for line in glossary.splitlines():
        if line.strip():
            keys, en = line.split("|")
            for key in keys.split():
                terms[unicodedata.normalize("NFKC", key).lower()] = en
    pack["terms"] = terms
    pack["version"] = hashlib.sha256((data + glossary).encode()).hexdigest()[:16]
    pack.pop("embeddingVersion", None)
    pack.pop("usageIndices", None)
    pack["usageCount"] = sum(len(p["bits"]) + bool(p.get("frame"))
                             for p in pack["pairs"] if p["kind"] == "original")
    if pack["usageCount"] != pack["bitCount"] + pack["frameCount"]:
        raise ValueError("表达索引中的搭配与提炼句式数量不一致")
    out = Path(dest) / "data" / "expressions.json"
    out.parent.mkdir(exist_ok=True, parents=True)
    out.write_bytes(json.dumps(pack, ensure_ascii=False, separators=(",", ":")).encode("utf8"))
