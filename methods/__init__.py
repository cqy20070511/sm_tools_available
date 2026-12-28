"""MCM methods. Example: from methods import run; run("ode")."""
from __future__ import annotations

import importlib
import inspect
import json
from functools import lru_cache
from pathlib import Path

BASE = Path(__file__).resolve().parent
_TEMPLATES = {"dynamics", "optimization", "networks", "statistics", "forecast", "decision"}


@lru_cache
def catalog():
    return {c["id"]: c for c in json.loads((BASE / "catalog.json").read_text("utf-8"))}


def example(method_id: str) -> dict:
    return json.loads((BASE / "examples" / "inputs.json").read_text("utf-8"))[method_id]


def model_function(method_id: str):
    if method_id not in catalog():
        raise ValueError(f"没有这个方法。可选项为 {', '.join(catalog())}")
    module = Path(catalog()[method_id]["template"]).stem
    if module not in _TEMPLATES or not method_id.isidentifier() or method_id.startswith("_"):
        raise ValueError("无效的方法配置。")
    return getattr(importlib.import_module(f"{__name__}.templates.{module}"), method_id)


def serializable(x):
    import numpy as np
    if isinstance(x, dict):
        return {str(k): serializable(v) for k, v in x.items()}
    if isinstance(x, (tuple, list)):
        return [serializable(v) for v in x]
    if isinstance(x, np.ndarray):
        return serializable(x.tolist())
    if isinstance(x, np.generic):
        return serializable(x.item())
    if isinstance(x, float) and not np.isfinite(x):
        raise ArithmeticError("结果含无穷值或缺失，请检查输入、拟合与范围。")
    return x


def run(method_id: str, params: dict | None = None) -> dict:
    """Use the synthetic teaching case only when the caller omits params."""
    fn = model_function(method_id)
    params = example(method_id) if params is None else params
    if not isinstance(params, dict):
        raise TypeError("方法参数需要 JSON 对象。")
    inspect.signature(fn).bind(**params)
    result = serializable(fn(**params))
    if not isinstance(result, dict):
        raise TypeError("算法结果必须是字典。")
    return result
