"""Numerical input guards shared by the examples. Errors explain the failed assumption."""
from numbers import Integral

import numpy as np


def require(test, explanation):
    if not test:
        raise ValueError(explanation)


def count(x, name, minimum=1):
    require(isinstance(x, Integral) and not isinstance(x, bool) and x >= minimum,
            f"{name} 必须为不小于 {minimum} 的整数。")
    return int(x)


def real(x, name, minimum=None, positive=False):
    require(np.ndim(x) == 0 and not isinstance(x, bool), f"{name} 应是单个数值。")
    x = float(x)
    require(np.isfinite(x), f"{name} 需为有限数。")
    if minimum is not None:
        require(x >= minimum, f"{name} 不得小于 {minimum}。")
    if positive:
        require(x > 0, f"{name} 应为正数。")
    return x


def prob(x, name="level", closed=False):
    p = real(x, name)
    require((0 <= p <= 1) if closed else (0 < p < 1), f"{name} 超出允许的概率范围。")
    return p


def arr(x, name, ndim, length=None, nonnegative=False, positive=False, integer=False):
    values = np.asarray(x, dtype=float)
    require(values.ndim == ndim and values.size, f"{name} 需要非空 {ndim} 维数值数组。")
    require(np.all(np.isfinite(values)), f"{name} 包含空值或无穷值。")
    if length is not None:
        require(len(values) == length, f"{name} 的长度应为 {length}。")
    if nonnegative:
        require(np.all(values >= 0), f"{name} 不得含负数。")
    if positive:
        require(np.all(values > 0), f"{name} 各值须为正。")
    if integer:
        require(np.all(values == np.round(values)), f"{name} 须为整数。")
        return values.astype(int)
    return values


def vec(x, name, **kwargs):
    return arr(x, name, 1, **kwargs)


def mat(x, name, **kwargs):
    return arr(x, name, 2, **kwargs)


def square(x, name, **kwargs):
    values = mat(x, name, **kwargs)
    require(values.shape[0] == values.shape[1], f"{name} 要求为方阵。")
    return values


def rng(seed):
    return np.random.default_rng(count(seed, "seed", 0))


def valid_design(X, name="X"):
    """Prevent reporting arbitrary coefficients of rank-deficient designs."""
    require(X.shape[0] > X.shape[1], f"{name} 的样本数须大于参数数目。")
    require(np.linalg.matrix_rank(X) == X.shape[1],
            f"{name} 存在完全共线的列，请去掉常量或重复特征。")


def mae(y, pred):
    return float(np.mean(np.abs(np.asarray(y) - np.asarray(pred))))


def paired_stats(differences):
    return {"mean_delta": np.mean(differences),
            "delta_se": np.std(differences, ddof=1) / np.sqrt(len(differences))}
