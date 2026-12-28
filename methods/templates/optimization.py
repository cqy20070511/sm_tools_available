"""线性、整数、非线性、多目标、组合和仿真优化。成本一般按最小化处理。"""
from __future__ import annotations

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, linprog, milp as solve_milp, minimize

from ._common import count, mat, paired_stats, real, require, rng, square, vec


def _constraint(A, b, n, label):
    if A is None and b is None:
        return None, None
    require(A is not None and b is not None, f"{label} 的约束矩阵和右端需同时提供。")
    A = mat(A, label)
    require(A.shape[1] == n, f"{label} 的列数须等于决策变量个数。")
    return A, vec(b, label+" RHS", length=len(A))


def _bounds(bounds, n):
    if bounds is None:
        return np.zeros(n), np.full(n, np.inf)
    require(len(bounds) == n and all(len(x) == 2 for x in bounds), "每个变量需要 [下界, 上界]。")
    lo = np.array([real(x[0], "lower") if x[0] is not None else -np.inf for x in bounds])
    hi = np.array([real(x[1], "upper") if x[1] is not None else np.inf for x in bounds])
    require(np.all(lo <= hi), "变量下界不可超过上界。")
    return lo, hi


def _linear_check(x, c, A, b, E, d, lo, hi):
    slack = b - A @ x if A is not None else np.array([])
    residual = E @ x - d if E is not None else np.array([])
    violation = max(0., np.max(lo-x), np.max(x-hi), np.max(-slack, initial=0.),
                    np.max(np.abs(residual), initial=0.))
    require(violation <= 1e-6, f"候选解违反约束 {violation:g}，请检查数量级与精度。")
    return {"x": x, "objective": c @ x, "slack": slack, "equality_residual": residual,
            "max_violation": violation}


def lp(c, A_ub=None, b_ub=None, A_eq=None, b_eq=None, bounds=None):
    """最小化 c·x。默认 x≥0。每个变量可给 [下界,上界]，null 表示无此界。"""
    c = vec(c, "c")
    A, b = _constraint(A_ub, b_ub, len(c), "A_ub")
    E, d = _constraint(A_eq, b_eq, len(c), "A_eq")
    lo, hi = _bounds(bounds, len(c))
    fit = linprog(c, A_ub=A, b_ub=b, A_eq=E, b_eq=d, bounds=np.c_[lo, hi], method="highs")
    require(fit.success, f"线性规划未得到最优解。{fit.message}")
    result = _linear_check(fit.x, c, A, b, E, d, lo, hi)
    # 符号为最小目标对 RHS 的局部导数，原题若为最大化收益须反号。
    return dict(result, status="optimal", ub_marginal=fit.ineqlin.marginals,
                eq_marginal=fit.eqlin.marginals)


def milp(c, integrality, A_ub=None, b_ub=None, A_eq=None, b_eq=None, bounds=None,
         time_limit=30., relative_gap=0.):
    """线性混合整数规划。integrality 的 0 表示连续、1 表示整数。二元变量另加 [0,1]。"""
    c = vec(c, "c")
    integer = vec(integrality, "integrality", integer=True, length=len(c))
    require(np.all(np.isin(integer, [0, 1])) and integer.any(), "需提供 0/1 标记且至少一个变量为整数。")
    A, b = _constraint(A_ub, b_ub, len(c), "A_ub")
    E, d = _constraint(A_eq, b_eq, len(c), "A_eq")
    lo, hi = _bounds(bounds, len(c))
    constraints = []
    if A is not None:
        constraints.append(LinearConstraint(A, -np.inf, b))
    if E is not None:
        constraints.append(LinearConstraint(E, d, d))
    fit = solve_milp(c, integrality=integer, bounds=Bounds(lo, hi), constraints=constraints,
                     options={"time_limit": real(time_limit, "time_limit", positive=True),
                              "mip_rel_gap": real(relative_gap, "relative_gap", 0)})
    require(fit.x is not None, f"未获得可行整数解。{fit.message}")
    ints = integer.astype(bool)
    x = fit.x.copy()
    require(np.max(np.abs(x[ints] - np.rint(x[ints]))) <= 1e-6, "整数误差超过容许值。")
    x[ints] = np.rint(x[ints])
    result = _linear_check(x, c, A, b, E, d, lo, hi)

    def finite(value):
        return value if value is not None and np.isfinite(value) else None

    return dict(result, status="solver_tolerance_met" if fit.success else "incumbent_only",
                solver_message=fit.message, bound=finite(fit.mip_dual_bound),
                relative_gap=finite(fit.mip_gap))


def nonlinear(Q, c, starts, bounds, A_ub=None, b_ub=None):
    """多起点 SLSQP 最小化 0.5*xᵀQx+cᵀx。替换 objective、gradient 可扩展到其他光滑函数。"""
    Q = square(Q, "Q")
    n = len(Q)
    require(np.allclose(Q, Q.T, rtol=0, atol=1e-10), "Q 必须对称。")
    c = vec(c, "c", length=n)
    starts = mat(starts, "starts")
    lo, hi = _bounds(bounds, n)
    require(starts.shape[1] == n and np.all((starts >= lo) & (starts <= hi)),
            "初值维数应正确且位于变量边界内。")
    A, b = _constraint(A_ub, b_ub, n, "A_ub")
    constraints = [] if A is None else [LinearConstraint(A, -np.inf, b)]

    def objective(x):
        return .5*x @ Q @ x + c @ x

    def gradient(x):
        return Q @ x + c

    trials = []
    for start in starts:
        fit = minimize(objective, start, method="SLSQP", jac=gradient,
                       bounds=Bounds(lo, hi), constraints=constraints,
                       options={"ftol": 1e-10, "maxiter": 1000})
        if not np.all(np.isfinite(fit.x)) or not np.isfinite(fit.fun):
            trials.append({"accepted": False, "message": str(fit.message)})
            continue
        violation = max(0., np.max(lo-fit.x), np.max(fit.x-hi),
                        np.max(A @ fit.x-b) if A is not None else 0.)
        trials.append({"accepted": bool(fit.success and violation <= 1e-6), "x": fit.x,
                       "objective": fit.fun, "max_violation": violation, "message": str(fit.message)})
    feasible = [row for row in trials if row["accepted"]]
    require(feasible, "未获得收敛且满足约束的候选，请检查模型与初值。")
    return {"best_found": min(feasible, key=lambda row: row["objective"]), "trials": trials,
            "minimum_eigenvalue_Q": np.linalg.eigvalsh(Q).min()}


def multiobjective(values, directions):
    """有限可行候选的非支配前沿。每列方向是 min 或 max，返回从 0 开始的行号。"""
    y = mat(values, "values")
    require(len(directions) == y.shape[1] and all(x in ("min", "max") for x in directions),
            "每个目标须指定 min 或 max。")
    losses = y * np.array([1 if sign == "min" else -1 for sign in directions])
    front, dominated_by = [], []
    for i, row in enumerate(losses):
        indices = np.flatnonzero(np.all(losses <= row, axis=1) & np.any(losses < row, axis=1))
        dominated_by.append(int(indices[0]) if len(indices) else None)
        if not len(indices):
            front.append(i)
    return {"front_indices": front, "front_values": y[front],
            "one_dominator_per_row": dominated_by}


def heuristic(distance, start=0, initial_route=None, max_passes=1000):
    """对称距离闭合巡回。若指定初始路径，请给不重复的 n 个节点并从 start 开始。"""
    D = square(distance, "distance", nonnegative=True)
    n = len(D)
    start = count(start, "start", 0)
    require(start < n and n >= 3, "至少三个点，起点须在范围内。")
    require(np.allclose(D, D.T, rtol=0, atol=1e-12) and np.allclose(np.diag(D), 0),
            "2-opt 模板要求距离矩阵对称且对角线为 0。")
    if initial_route is None:
        tour = [start]
        remaining = set(range(n)) - {start}
        while remaining:
            node = min(remaining, key=lambda j: (D[tour[-1], j], j))
            tour.append(node)
            remaining.remove(node)
    else:
        tour = vec(initial_route, "initial_route", integer=True, length=n).tolist()
        require(set(tour) == set(range(n)) and tour[0] == start, "初始路径须含每个点恰好一次并从指定起点开始。")
    tour.append(start)

    def length(route):
        return sum(D[a, b] for a, b in zip(route, route[1:]))

    first = tour.copy()
    gains = []
    reason = "pass_limit"
    for _ in range(count(max_passes, "max_passes")):
        best_gain, pair = 1e-10, None
        for i in range(1, n-1):
            for j in range(i+1, n):
                a, b, c, d = tour[i-1], tour[i], tour[j], tour[j+1]
                gain = D[a,b]+D[c,d]-D[a,c]-D[b,d]
                if gain > best_gain:
                    best_gain, pair = gain, (i, j)
        if pair is None:
            reason = "no_improving_2opt_move"
            break
        i, j = pair
        tour[i:j+1] = reversed(tour[i:j+1])
        gains.append(best_gain)
    return {"initial_route": first, "initial_cost": length(first), "route": tour,
            "cost": length(tour), "improvements": len(gains), "reason": reason}


def dynamic_programming(rewards, budget):
    """rewards[t,a] 为第 t 期用 a 个预算单位的收益。允许未花完预算，终端残值为 0。"""
    R = mat(rewards, "rewards")
    b = count(budget, "budget", 0)
    T, actions = R.shape
    V = np.zeros((T+1, b+1))
    policy = np.zeros((T, b+1), dtype=int)
    for t in range(T-1, -1, -1):
        for s in range(b+1):
            allowed = np.arange(min(actions, s+1))
            outcomes = R[t, allowed] + V[t+1, s-allowed]
            policy[t, s] = np.argmax(outcomes)
            V[t, s] = np.max(outcomes)
    remaining, allocation = b, []
    for t in range(T):
        a = policy[t, remaining]
        allocation.append(a)
        remaining -= a
    return {"allocation": allocation, "value": V[0,b], "remaining": remaining,
            "policy_by_remaining_budget": policy}


def robust(losses, feasible=None):
    """行是决策，列是情景。仅比较所有情景均可行的方案，遗憾参照允许各情景单独选择。"""
    losses = mat(losses, "losses")
    ok = np.ones_like(losses, dtype=bool)
    if feasible is not None:
        valid = mat(feasible, "feasible", integer=True)
        require(valid.shape == losses.shape and np.isin(valid, [0, 1]).all(),
                "feasible 应是与损失矩阵同形的 0/1 矩阵。")
        ok = valid.astype(bool)
    common = np.flatnonzero(np.all(ok, axis=1))
    require(len(common), "没有在全部情景下均可行的决策。")
    benchmark = np.where(ok, losses, np.inf).min(axis=0)
    regret = losses[common] - benchmark

    def choose(matrix):
        worst = matrix.max(axis=1)
        best = np.min(worst)
        winners = np.flatnonzero(worst == best)
        return {"indices": common[winners], "value": best,
                "worst_scenarios": [np.flatnonzero(matrix[i] == best) for i in winners]}

    return {"eligible_indices": common, "minimax_loss": choose(losses[common]),
            "minimax_regret": choose(regret), "scenario_optima": benchmark}


def simulation_optimization(levels, demand_mean, demand_sd, underage_cost, overage_cost,
                            baseline, n_train=1000, n_test=3000, seed=42):
    """单期库存。各策略共享训练需求，选定后用新需求与指定基线比较。正差代表成本更高。"""
    levels = vec(levels, "levels", nonnegative=True)
    mu = real(demand_mean, "demand_mean", 0)
    sigma = real(demand_sd, "demand_sd", 0)
    b = real(baseline, "baseline", 0)
    low = real(underage_cost, "underage_cost", positive=True)
    high = real(overage_cost, "overage_cost", positive=True)
    generator = rng(seed)
    train = np.maximum(0, generator.normal(mu, sigma, count(n_train, "n_train", 2)))
    test = np.maximum(0, generator.normal(mu, sigma, count(n_test, "n_test", 2)))

    def loss(q, demand):
        return low * np.maximum(demand-q, 0) + high * np.maximum(q-demand, 0)

    scores = [np.mean(loss(q, train)) for q in levels]
    winner = levels[np.argmin(scores)]
    candidate, reference = loss(winner, test), loss(b, test)
    return {"training_mean_losses": scores, "selected_level": winner, "baseline": b,
            "test_loss": candidate.mean(), "baseline_test_loss": reference.mean(),
            "paired_candidate_minus_baseline": paired_stats(candidate-reference),
            "n_train": n_train, "n_test": n_test, "seed": seed}
