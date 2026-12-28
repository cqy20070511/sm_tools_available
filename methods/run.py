"""从项目根目录运行 .venv\\Scripts\\python.exe methods\\run.py --help。"""
if __name__ == "__main__":
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    from methods.cli import main
    raise SystemExit(main())
