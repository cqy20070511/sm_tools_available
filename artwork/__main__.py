"""Run from the project root with python -m artwork."""
import argparse
import json
from pathlib import Path
from . import generate, CATALOG


def main():
    parser = argparse.ArgumentParser(description="从文字或 JSON 制作论文示意图，输出 PNG / SVG / PDF / JSON。")
    src = parser.add_mutually_exclusive_group(required=True)
    src.add_argument("prompt", nargs="?", help="节点用箭头相连，例如 A -> B -> C")
    src.add_argument("--input", type=Path, help="UTF-8 文本或现有编辑源 JSON")
    src.add_argument("--example", choices=[k["id"] for k in CATALOG["kinds"]], help="运行内置示例")
    parser.add_argument("--kind", choices=[k["id"] for k in CATALOG["kinds"]])
    parser.add_argument("--style", choices=[s["id"] for s in CATALOG["styles"]])
    parser.add_argument("--model", default="", help="可选的本机 Ollama 模型，默认关闭")
    parser.add_argument("--out", type=Path, default=Path("output/artwork"))
    args = parser.parse_args()
    try:
        if args.input:
            text = args.input.read_text(encoding="utf-8-sig")
        elif args.example:
            text = next(t["example"] for t in CATALOG["kinds"] if t["id"]==args.example)
        else:
            text = args.prompt
        obj = json.loads(text) if text.lstrip().startswith("{") else {}
        result = generate(text, args.out, args.kind or args.example or obj.get("kind", "flow"),
                          args.style or obj.get("style", "ocean"), args.model)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    print(json.dumps(result,ensure_ascii=False,indent=2))


if __name__ == "__main__":
    main()
