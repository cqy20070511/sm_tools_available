"""偏好、综合评价、博弈和单因素敏感性。先筛硬约束，再比较软目标。"""
from __future__ import annotations

from itertools import combinations

import numpy as np
from scipy.special import xlogy
from scipy.stats import rankdata

from ._common import mat, real, require, square, vec


def _weights(weights, size):
    w = vec(weights, "weights", length=size, nonnegative=True)
    require(w.sum() > 0, "至少有一个权重应为正。")
    return w / w.sum()


def _criteria(values, directions):
    X = mat(values, "values")
    require(len(X) >= 2, "至少要有两个可行方案。")
    require(len(directions) == X.shape[1] and all(x in ("min", "max") for x in directions),
            "每列方向应为 min 或 max。")
    return X, np.asarray(directions) == "max"


def ahp(comparison, random_index=None):
    """特征向量法。CR 用小数表示。默认 RI 取自 Asian Productivity Organization 报告表 1。"""
    A = square(comparison, "comparison", positive=True)
    n = len(A)
    require(n >= 2 and np.allclose(A*A.T, 1, rtol=1e-6) and np.allclose(np.diag(A), 1),
            "至少两项，矩阵须满足 a_ij·a_ji=1 且对角线为 1。")
    # https://www.apo-tokyo.org/wp-content/uploads/2017/06/eReport-Assessing-Green-Business-in-Asia-final_15June2015.pdf#page=16
    table = {2:0., 3:.58, 4:.90, 5:1.12, 6:1.24, 7:1.32, 8:1.41, 9:1.45, 10:1.49}
    require(n in table or random_index is not None, "超过 10 项需另提供有来源的正 RI。")
    ri = table.get(n) if random_index is None else real(random_index, "random_index", positive=True)
    vals, vectors = np.linalg.eig(A)
    i = np.argmax(vals.real)
    maximum = vals[i].real
    v = np.abs(vectors[:, i].real)
    ci = max(0., (maximum-n)/(n-1))
    triples = [(abs(np.log(A[i,j])+np.log(A[j,k])-np.log(A[i,k])), [i,j,k])
               for i,j,k in combinations(range(n), 3)]
    worst = max(triples, default=(0., None))
    return {"weights": v/v.sum(), "lambda_max": maximum, "ci": ci, "ri": ri,
            "cr": ci/ri if n>2 else None, "worst_triad": worst[1] if worst[0] > 1e-9 else None,
            "worst_log_inconsistency": worst[0]}


def entropy(values, directions):
    """极差同向化后的熵权。常量列权重置零，若全是常量则停止。"""
    X, benefit = _criteria(values, directions)
    spans = np.ptp(X, axis=0)
    require((spans>0).any(), "所有列均为常量，无法依据离散度赋权。")
    oriented = np.where(benefit, X-X.min(axis=0), X.max(axis=0)-X)
    normalized = np.divide(oriented, spans, out=np.zeros_like(X), where=spans>0)
    proportions = np.divide(normalized, normalized.sum(axis=0), out=np.zeros_like(X), where=spans>0)
    H = -np.sum(xlogy(proportions, proportions), axis=0)/np.log(len(X))
    H[spans == 0] = 1.
    info = np.maximum(0., 1-H)
    return {"oriented": normalized, "entropy": H, "variation": info, "weights": info/info.sum(),
            "constant_columns": np.flatnonzero(spans == 0)}


def topsis(values, weights, directions):
    """向量归一化 TOPSIS。方向 min 为成本，max 为效益。相同距离的方案保留并列。"""
    X, benefit = _criteria(values, directions)
    w = _weights(weights, X.shape[1])
    norm = np.linalg.norm(X, axis=0)
    Z = np.divide(X, norm, out=np.zeros_like(X), where=norm>0) * w
    high, low = Z.max(axis=0), Z.min(axis=0)
    ideal, anti = np.where(benefit, high, low), np.where(benefit, low, high)
    d_pos, d_neg = np.linalg.norm(Z-ideal, axis=1), np.linalg.norm(Z-anti, axis=1)
    total = d_pos+d_neg
    score = np.divide(d_neg, total, out=np.full(len(X), .5), where=total>0)
    return {"ideal": ideal, "anti_ideal": anti, "distance_ideal": d_pos, "distance_anti": d_neg,
            "closeness": score, "ranks": rankdata(-score, method="min"),
            "no_discrimination": bool((total == 0).all())}


def fuzzy(values, anchors, weights):
    """每个指标对应 [低,中,高] 三个递增锚点，外侧饱和。所有指标均统一为数值越大风险越高。"""
    x = vec(values, "values")
    w = _weights(weights, len(x))
    anchors = mat(anchors, "anchors", length=len(x))
    require(anchors.shape[1] == 3 and np.all(np.diff(anchors, axis=1) > 0),
            "每个指标要有严格递增的三个锚点。")
    membership = np.array([[np.interp(v, points, label) for label in np.eye(3)]
                           for v, points in zip(x, anchors)])
    overall = w @ membership
    names = np.array(["low","medium","high"])
    highest = np.isclose(overall, overall.max(), atol=1e-12, rtol=0)
    return {"memberships": membership, "aggregate": overall, "top_grades": names[highest],
            "top_gap": np.sort(overall)[-1]-np.sort(overall)[-2]}


def game_theory(row_payoff, col_payoff):
    """同时行动双矩阵博弈。返回全部纯均衡与非退化 2×2 严格内部混合解。"""
    A = mat(row_payoff, "row_payoff")
    B = mat(col_payoff, "col_payoff")
    require(A.shape == B.shape, "两方收益矩阵形状必须完全相同。")
    gain_a = A.max(axis=0, keepdims=True)-A
    gain_b = B.max(axis=1, keepdims=True)-B
    pure = np.argwhere((gain_a <= 1e-10) & (gain_b <= 1e-10))
    mixed = None
    if A.shape == (2,2):
        # q 使行玩家无差异，p 使列玩家无差异。p 与 q 分别为选择首行动的概率。
        da = A[0,0]-A[0,1]-A[1,0]+A[1,1]
        db = B[0,0]-B[0,1]-B[1,0]+B[1,1]
        if abs(da)>1e-12 and abs(db)>1e-12:
            q = (A[1,1]-A[0,1])/da
            p = (B[1,1]-B[1,0])/db
            if 0 < p < 1 and 0 < q < 1:
                u, v = np.array([p, 1-p]), np.array([q,1-q])
                mixed = {"row": u, "column": v, "expected_payoffs": [u @ A @ v, u @ B @ v],
                         "indifference_residual": max(np.ptp(A @ v), np.ptp(u @ B))}
    return {"pure_equilibria": pure, "row_deviation_gain": gain_a, "col_deviation_gain": gain_b,
            "interior_2x2": mixed,
            "scope": "仅枚举纯策略和非退化 2×2 严格内部混合解，null 表示此范围内没有返回混合解。"}


def sensitivity(base, lower, upper, step_fraction=.01, threshold=None, function=None):
    """中心差分。默认计算电量/负载，也可在 Python 调用时传可调用对象 function(x)，不得传表达式。"""
    x = vec(base, "base")
    lo = vec(lower, "lower", length=len(x))
    hi = vec(upper, "upper", length=len(x))
    require(np.all((lo < x) & (x < hi)), "中心差分要求基准严格位于上下界之间。")
    frac = real(step_fraction, "step_fraction", positive=True)
    require(frac <= 1, "step_fraction 不得超过 1。")
    if function is None:
        require(len(x) == 2 and lo[0] >= 0 and lo[1] > 0, "默认模型为 [容量,负载]，负载必须为正。")

        def function(v):
            return v[0]/v[1]

    require(callable(function), "请直接从 Python 传入函数，不接受字符串表达式。")
    if threshold is not None:
        threshold = real(threshold, "threshold")
    baseline = real(function(x.copy()), "output")
    rows = []
    for i in range(len(x)):
        def evaluate(value):
            point = x.copy()
            point[i] = value
            return real(function(point), "output")

        h = min(frac*(hi[i]-lo[i]), x[i]-lo[i], hi[i]-x[i])
        require(x[i]+h > x[i] and x[i]-h < x[i], "差分步长过小，无法分辨相邻输入。")
        derivative = (evaluate(x[i]+h) - evaluate(x[i]-h))/(2*h)
        left, right = evaluate(lo[i]), evaluate(hi[i])
        points = [left, baseline, right]
        crosses = min(points) < threshold <= max(points) if threshold is not None else None
        rows.append({"index": i, "step": h, "slope": derivative,
                     "elasticity": derivative*x[i]/baseline if baseline != 0 and x[i] != 0 else None,
                     "at_lower": left, "at_upper": right, "sampled_span": max(points)-min(points),
                     "decision_changes_at_sampled_points": crosses})
    return {"baseline_output": baseline, "effects": rows,
            "rank_by_sampled_span": sorted(range(len(x)), key=lambda i: -rows[i]["sampled_span"])}
