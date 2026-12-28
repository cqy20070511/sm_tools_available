"""Offline text-to-diagram generation, with optional extractive local AI."""
from __future__ import annotations

import json
from pathlib import Path
from threading import RLock
from uuid import uuid4
from xml.sax.saxutils import escape

import pymupdf

from ._parse import CATALOG, parse
from ._render import Diagram

__all__ = ["CATALOG", "generate"]

_RENDER_LOCK = RLock()


def generate(prompt, out_dir, kind="flow", style="ocean", model=""):
    """Create PNG, SVG, PDF and editable JSON; return absolute paths in that order.

    prompt may be natural text, explicit arrow rules, or an existing spec (dict or
    JSON object text). Explicit kind/style arguments control the new rendering.
    """
    spec, warnings, log = parse(prompt, kind, style, model)
    with _RENDER_LOCK:
        pdf = Diagram(spec, warnings).render()
        with pymupdf.open(stream=pdf, filetype="pdf") as doc:
            page = doc[0]
            # Keep raster previews bounded even for very long graphs.
            zoom = min(4.25, 4096/max(page.rect.width, page.rect.height))
            png = page.get_pixmap(matrix=pymupdf.Matrix(zoom, zoom), alpha=False)
            png.set_dpi(round(zoom*72),round(zoom*72))
            raster = png.tobytes("png")
            svg = page.get_svg_image(text_as_path=True)
    # Named nodes remain accessible even though SVG text is outlined for portability.
    desc = " · ".join(n["label"] + (" — "+n["detail"] if n["detail"] else "") for n in spec["nodes"])
    caption = spec["title"] or desc
    head, sep, body = svg.partition(">")
    svg = head + sep + "<title>" + escape(caption) + "</title><desc>" + escape(desc) + "</desc>" + body
    spec_json = json.dumps(spec, ensure_ascii=False, indent=2) + "\n"
    folder = Path(out_dir).expanduser().resolve()
    folder.mkdir(parents=True, exist_ok=True)
    name = f"diagram-{kind}-{style}-{uuid4().hex[:10]}"
    files = []
    for ext, content in [("png",raster),("svg",svg.encode("utf-8")),("pdf",pdf),("json",spec_json.encode("utf-8"))]:
        p = folder / f"{name}.{ext}"
        with p.open("xb") as f:
            f.write(content)
        files.append(str(p))
    return {"files":files, "spec":spec, "warnings":warnings, "log":log}
