"""Read the workbench's public atlas and the optional local paper illustration index."""
from __future__ import annotations

import json
import re
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ATLAS = ROOT / "figures/mcp-styles.json"
WINNERS = ROOT / "library/output/figure-study/index.json"
_IMAGE = re.compile(r"(?:figures/(?:atlas|gallery)|artwork/previews)/(?:[\w-]+/)?[\w-]+\.(?:png|jpg)", re.ASCII)
_PART = re.compile(r"[\w-]+", re.ASCII)


def _local_file(path: Path) -> bool:
    # All paths are absolute, rooted at the resolved project, with allowlisted
    # components. Also reject redirection through a symlink or Windows junction.
    try:
        return path.is_relative_to(ROOT) and path.resolve(strict=True) == path and path.is_file()
    except (OSError, RuntimeError):
        return False


def _styles(charts):
    for chart in charts:
        for style in chart["styles"]:
            if not (_PART.fullmatch(chart["id"]) and _PART.fullmatch(style["id"])
                    and _IMAGE.fullmatch(style["image"])):
                continue
            key = chart["id"] + "~" + style["id"]
            title = chart["name"] + " · " + style["name"]
            skill_name = f"mcm-{chart['id']}-{style['id']}-style"
            record = dict(
                id="fig:" + key, kind="figure", title=title, skill_name=skill_name,
                summary=chart["category"] + " · " + chart["data"],
                keywords=f"科研生图 外观 Skill {skill_name} {chart['keywords']} {style['keywords']}",
                source=style.get("source") or "#figures/" + key,
            )
            image = ROOT / style["image"]
            # Same filenames and source fallback as app/web/taskkit.js.
            yield record, {"SKILL.md": style["skill"].encode(),
                           "SOURCE.txt": (style.get("note") or title).encode(),
                           "reference" + image.suffix: image}


def _winners(index):
    for row in index.get("items", []):
        slug, kind = row.get("file", ""), row.get("kind", "")
        if not (_PART.fullmatch(slug) and _PART.fullmatch(kind)):
            continue
        paper = index["papers"][row["id"]]
        chart = index["kinds"][kind]
        link_only = bool(row.get("linkOnly"))
        status = "仅原文定位" if link_only else "待复核" if row.get("review") else ""
        title = f"{chart['name']} · {row['id']} p.{row['page']}"
        if row.get("num"):
            title += f" Fig. {row['num']}"
        details = [status, "组合版式" if row.get("combo") else "", paper.get("award"),
                   paper.get("topic_zh"), row.get("title"), chart.get("fit")]
        record = dict(
            id="winner:" + slug, kind="winner", title=title,
            summary=" · ".join(filter(None, details)),
            keywords=f"美赛 获奖论文插图 外观 Skill mcm-paper-{slug.lower()} {kind} "
                     f"{paper.get('title') or ''} {' '.join(row.get('colors', []))}",
            source=f"{paper['link']}#page={row['page']}" if paper.get("link") else "#figures/winners~" + slug,
            paper_id=row["id"], page=row["page"], link_only=link_only, skill_name="mcm-paper-"+slug.lower(),
        )
        folder = WINNERS.parent / "figures" / kind / slug
        names = ["SKILL.md", "SOURCE.txt"]
        if not link_only:
            names.append("reference.png")
        yield record, {name: folder / name for name in names}


@lru_cache(maxsize=2)
def _load(path: Path, modified_ns: int):
    """Cache just the inventories. Resolve and check individual assets on demand."""
    if not _local_file(path):
        return {}
    data = json.loads(path.read_text(encoding="utf-8"))
    entries = _styles(data) if path == ATLAS else _winners(data)
    return {row["id"]: (row, assets) for row, assets in entries}


def _index(path: Path):
    try:
        return _load(path, path.stat().st_mtime_ns)
    except FileNotFoundError:
        return {}


def records() -> dict[str, dict]:
    """Return searchable records for the currently installed indexes."""
    return {key: row.copy() for path in (ATLAS, WINNERS)
            for key, (row, _) in _index(path).items()}


def files(item_id: str) -> dict[str, Path | bytes]:
    """Named assets for a catalog ID. Never interpret the caller's ID as a path."""
    path = ATLAS if item_id.startswith("fig:") else WINNERS
    row, expected = _index(path)[item_id]
    assets = {name: value for name, value in expected.items()
              if isinstance(value, bytes) or _local_file(value)}
    if not assets:
        assets["METADATA.json"] = json.dumps(row, ensure_ascii=False, indent=2).encode()
    return assets
