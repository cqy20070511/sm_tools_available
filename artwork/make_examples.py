"""Rebuild the gallery from the exact examples exposed to the workbench."""
from pathlib import Path
from tempfile import TemporaryDirectory
import shutil

import pymupdf

from . import CATALOG, generate

HERE=Path(__file__).resolve().parent
PALETTES=dict(flow="ocean",mechanism="forest",branch="ember",feedback="iris",abstract="accessible")


def main():
    gallery=HERE/"examples"
    gallery.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=HERE) as folder:
        for item in CATALOG["kinds"]:
            name=item["id"]
            out=generate(item["example"],folder,kind=name,style=PALETTES[name])
            if out["warnings"]:
                raise RuntimeError(out["warnings"])
            png,svg,pdf,spec=out["files"]
            for source in [svg,pdf,spec]:
                shutil.copyfile(source,gallery/(name+Path(source).suffix))
            with pymupdf.open(pdf) as doc:
                p=doc[0]
                zoom=1000/p.rect.width
                p.get_pixmap(matrix=pymupdf.Matrix(zoom,zoom)).save(HERE/f"qa_{name}.png")


if __name__=="__main__":
    main()
