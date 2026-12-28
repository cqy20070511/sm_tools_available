"""Check a locally generated figure bundle for stale inputs, manual changes and print legibility."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path
from xml.etree import ElementTree

from PIL import Image


def _digest(path):
    with path.open("rb") as stream:
        digest = hashlib.sha256()
        for chunk in iter(lambda: stream.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _pdf(path, width_mm):
    import pymupdf
    with pymupdf.open(path) as doc:
        if len(doc) != 1:
            raise ValueError("绘图 PDF 应只有一页。")
        page = doc[0]
        width = float(page.rect.width)
        spans = [s for block in page.get_text("dict", flags=pymupdf.TEXT_PRESERVE_WHITESPACE)["blocks"]
                 for line in block.get("lines", []) for s in line["spans"] if s["text"].strip()]
        if not spans:
            raise ValueError("PDF 没有可提取文本，无法核对字号。")
        minimum = min(span["size"] for span in spans)
        width_at_12 = width / 72 * 25.4 * (12 / minimum)
        fonts = []
        for font in page.get_fonts():
            xref, _, kind, name = font[:4]
            fonts.append(dict(name=name, type=kind, embedded=bool(xref and doc.extract_font(xref)[3])))
        return dict(width_mm=round(width / 72 * 25.4, 3),
                    min_source_font_pt=round(minimum, 4),
                    min_width_mm_for_12pt=math.ceil(100 * width_at_12) / 100,
                    min_placed_font_pt=round(minimum * width_mm / 25.4 * 72 / width, 4) if width_mm else None,
                    text_runs=len(spans), fonts=fonts)


def audit_bundle(metadata, csv_path=None, width_mm=None):
    """Do not resolve any paths from metadata. Check only siblings with the same stem."""
    if width_mm is not None and (not math.isfinite(width_mm) or width_mm <= 0):
        raise ValueError("--width-mm 需要正数，单位毫米。")
    path = Path(metadata)
    meta = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(meta, dict) or not isinstance(meta.get("artifacts"), dict):
        raise ValueError("请选用 figures 工具生成的同名 JSON。")
    hashes = meta["artifacts"]
    if not hashes or set(hashes) - {"png", "pdf", "svg"}:
        raise ValueError("元数据中的文件类型异常。")
    result = {"metadata": path.name, "source_type": meta.get("source_type"),
              "csv_verified": False, "verified_exports": [], "errors": [], "warnings": []}
    errors, hints = result["errors"], result["warnings"]
    if csv_path:
        result["csv_verified"] = _digest(Path(csv_path)) == meta.get("sha256")
        if not result["csv_verified"]:
            errors.append("提供的 CSV 与制图时的字节不一致。换行或编码改变也会造成此差异。")
    else:
        hints.append("没有提供 --csv，未核对原始文件。")
    for fmt, expected in hashes.items():
        artifact = path.with_suffix("." + fmt)
        if not artifact.is_file():
            errors.append(f"缺少 {artifact.name}。")
            continue
        if _digest(artifact) != expected:
            errors.append(f"{artifact.name} 自导出后发生了变化。")
            continue
        result["verified_exports"].append(artifact.name)
        if fmt == "png":
            with Image.open(artifact) as image:
                w, h = image.size
                image.verify()
            result["png"] = {"width_px": w, "height_px": h}
            if width_mm:
                result["png"]["placed_dpi"] = round(w * 25.4 / width_mm, 1)
                if result["png"]["placed_dpi"] < 240:
                    hints.append("PNG 当前插入宽度下小于 240 dpi。细线较多时优先采用 PDF。")
        if fmt == "svg":
            svg = ElementTree.parse(artifact).getroot()
            result["svg"] = {"text_tags": len(svg.findall(".//{*}text")),
                             "raster_layers": len(svg.findall(".//{*}image"))}
            if not result["svg"]["text_tags"]:
                hints.append("SVG 未发现可编辑文字。")
        if fmt == "pdf":
            result["pdf"] = f = _pdf(artifact, width_mm)
            if any(not row["embedded"] for row in f["fonts"]):
                hints.append("部分字体可能未嵌入，请跨设备检查字形。")
            if width_mm and f["min_placed_font_pt"] < 12:
                hints.append(f"估算图内最小字号 {f['min_placed_font_pt']:.2f} pt。可用 --paper 重绘或放宽图片。")
            elif not width_mm:
                hints.append("未给 --width-mm，PDF 只报告源文件字号与插图宽度建议。")
    if "pdf" not in hashes:
        hints.append("该组仅有预览文件或缺少 PDF，暂无 PDF 字号检查。")
    if result["source_type"] in ("模拟实验", "示意流程"):
        hints.append("示例来自模拟或示意，不可直接作为真实赛题证据。")
    result["render_notes"] = meta.get("warnings", [])
    result["file_integrity"] = "mismatch" if errors else ("exports_and_input_match" if csv_path else "exports_match")
    return result


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="核对制图输入、输出文件与估算排版字号。")
    p.add_argument("metadata", help="图的同名 JSON")
    p.add_argument("--csv", help="当前版本的原始 CSV")
    p.add_argument("--width-mm", type=float, help="论文中实际插图宽度（mm）")
    opt = p.parse_args()
    try:
        info = audit_bundle(opt.metadata, opt.csv, opt.width_mm)
    except (OSError, ValueError, ElementTree.ParseError) as e:
        p.error(str(e))
    print(json.dumps(info, ensure_ascii=False, indent=2))
    raise SystemExit(1 if info["errors"] else 0)
