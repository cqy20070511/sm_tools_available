"""Look up local method evidence, inventory untrusted inputs, or verify a workbench receipt."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re


def read_json(path):
    if path.stat().st_size >= 8 * 1024**2:
        raise ValueError("JSON must be smaller than 8 MiB")
    return json.loads(path.read_text(encoding="utf-8-sig"))


def lookup(term):
    methods = read_json(Path(__file__).resolve().parents[1] / "references" / "methods.json")
    key = term.strip().lower()
    if key in methods:
        return {"id": key, **methods[key]}
    candidates = {k:v["name"] for k,v in methods.items() if key in (k+" "+v["name"]).lower()}
    if not candidates:
        raise ValueError("Unknown method; run method without a name for a list")
    return candidates


def inventory(folder):
    if not folder.is_dir() or folder.is_symlink():
        raise ValueError("Choose a regular directory")
    rows = []
    for p in sorted(folder.rglob("*")):
        if p.is_symlink() or not p.is_file():
            continue
        if not p.resolve().is_relative_to(folder.resolve()):
            continue
        h = hashlib.sha256()
        with p.open("rb") as stream:
            for buf in iter(lambda:stream.read(1024 * 1024), b""):
                h.update(buf)
        rows.append({"file":p.relative_to(folder).as_posix(), "bytes":p.stat().st_size, "sha256":h.hexdigest()})
    if not rows:
        raise ValueError("No regular files found")
    return rows


def validate(source, reply):
    def rows(doc, expected=None):
        if not isinstance(doc, dict) or not isinstance(doc.get("id"), str) or not doc["id"].strip():
            raise ValueError("Missing batch id")
        schema = doc.get("schema")
        if schema not in ("mcm.acceptance/1","mcm.receipt/1") or expected and schema != expected:
            raise ValueError("Incorrect schema")
        items = doc.get("rows" if schema=="mcm.acceptance/1" else "items")
        if not isinstance(items, list) or not items:
            raise ValueError("Empty review batch")
        ids = set()
        for row in items:
            key = row.get("id") if isinstance(row, dict) else None
            if not isinstance(key,str) or not re.fullmatch(r"V[0-9]{3,5}",key) or key in ids:
                raise ValueError("Invalid or duplicate review item " + str(key))
            ids.add(key)
            if not expected:
                continue
            if row.get("verdict") not in ("pass","fix","unknown"):
                raise ValueError(f"{key}: verdict must be pass, fix or unknown")
            for field in ("evidence","suggestion"):
                s = row.get(field)
                if not isinstance(s,str) or not s.strip() or len(s.encode("utf-16-le"))//2>4000:
                    raise ValueError(f"{key}: provide 1–4000 UTF-16 units for {field}")
        return ids
    required = rows(source)
    present = rows(reply, "mcm.receipt/1")
    if source["id"] != reply["id"]:
        raise ValueError("Wrong review batch")
    if required != present:
        raise ValueError(f"Missing {sorted(required-present)}, unexpected {sorted(present-required)}")
    return {"id":reply["id"],"complete_items":len(required),
            "verdicts":dict(Counter(i["verdict"] for i in reply["items"])),
            "scope":"Receipt identifiers and required fields only. Evidence requires independent review."}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    cmds = p.add_subparsers(dest="action",required=True)
    cmds.add_parser("method").add_argument("term",nargs="?",default="")
    cmds.add_parser("inventory").add_argument("folder",type=Path)
    val = cmds.add_parser("validate")
    val.add_argument("source", type=Path, help="Original acceptance.json or unfilled receipt.json")
    val.add_argument("reply", type=Path, help="Completed receipt.json")
    for sub in cmds.choices.values():
        sub.add_argument("--out",type=Path,help="New JSON file, defaults to stdout")
    a = p.parse_args()
    try:
        if a.action == "inventory":
            obj = inventory(a.folder)
        elif a.action == "method":
            obj = lookup(a.term)
        else:
            if a.source.resolve()==a.reply.resolve():
                raise ValueError("Compare against an independent original batch file")
            obj = validate(read_json(a.source),read_json(a.reply))
        content = json.dumps(obj,ensure_ascii=False,indent=2,allow_nan=False)
        if a.out:
            with a.out.open("x",encoding="utf-8") as output:
                output.write(content+"\n")
        else:
            print(content)
    except (OSError,ValueError) as exc:
        p.error(str(exc))


if __name__ == "__main__":
    main()
