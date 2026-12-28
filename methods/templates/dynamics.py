"""连续过程、随机过程、个体仿真、排队与反演。时间单位必须统一。"""
from __future__ import annotations

import heapq
import numpy as np
from scipy.integrate import solve_ivp
from scipy.interpolate import PchipInterpolator
from scipy.optimize import least_squares
from scipy.stats import binomtest

from ._common import count, mat, prob, real, require, rng, square, vec


def ode(initial, power, k, horizon, threshold=0.0, points=41, rtol=1e-8):
    """dE/dt = -power - k E。输入依次为初始 Wh、恒定 W、损耗率 1/h、观察期 h、停止阈值 Wh。"""
    initial = real(initial, "initial", 0)
    threshold = real(threshold, "threshold", 0)
    require(initial >= threshold, "初值低于终止阈值。")
    power = real(power, "power", 0)
    k = real(k, "k", 0)
    horizon = real(horizon, "horizon", positive=True)
    rtol = prob(rtol, "rtol")
    count(points, "points", 2)

    def event(t, y):
        return y[0] - threshold

    event.terminal, event.direction = True, -1
    if initial == threshold:
        return {"time": [0.], "state": [initial], "hit_time": 0., "hit": True}
    result = solve_ivp(lambda t, y: -power - k * y, (0., horizon), [initial],
                       events=event, dense_output=True, atol=rtol * 1e-3, rtol=rtol)
    require(result.success, result.message)
    hit = len(result.t_events[0]) > 0
    times = np.linspace(0, result.t[-1], points)
    values = result.sol(times)[0]
    if hit:
        values[-1] = threshold
    return {"time": times, "state": values, "hit_time": result.t[-1] if hit else None,
            "hit": hit}


def pde(initial, length, alpha, dt, steps, snapshots=5):
    """均匀一维杆的显式热传导。初始剖面含两个固定温度端点，alpha 单位为长度²/时间。"""
    u = vec(initial, "initial").copy()
    require(len(u) >= 3, "至少需要两个边界点和一个内部点。")
    dx = real(length, "length", positive=True) / (len(u)-1)
    dt = real(dt, "dt", positive=True)
    r = real(alpha, "alpha", 0) * dt / dx**2
    require(r <= 0.5 + 1e-14, f"显式热传导不稳定，当前 r={r:.5g}，需小于等于 0.5。")
    count(steps, "steps")
    report = set(np.linspace(0, steps, min(count(snapshots, "snapshots", 2), steps+1), dtype=int))
    times, states = [0.], [u.copy()]
    # 整个右侧按上一时刻计算，避免边更新边使用新值。
    for i in range(1, steps+1):
        u[1:-1] += r * (u[:-2] - 2*u[1:-1] + u[2:])
        if i in report:
            times.append(i * dt)
            states.append(u.copy())
    return {"x": np.linspace(0, length, len(u)), "r": r, "time": times, "profiles": states}


def monte_carlo(demand_mean, demand_sd, capacity_mean, capacity_sd, n=10000, rho=0, seed=42):
    """需求与容量由相关正态变量生成，负值截为零。均值和标准差指截断前的参数。"""
    count(n, "n", 2)
    rho = real(rho, "rho")
    require(abs(rho) <= 1, "相关系数 rho 应在 [-1,1] 内。")
    z1, z2 = rng(seed).normal(size=(2, n))
    demand = np.maximum(0, real(demand_mean, "demand_mean", 0)
                        + real(demand_sd, "demand_sd", 0) * z1)
    capacity = np.maximum(0, real(capacity_mean, "capacity_mean", 0)
                          + real(capacity_sd, "capacity_sd", 0)
                          * (rho*z1 + np.sqrt(1-rho**2)*z2))
    gap = np.maximum(0, demand-capacity)
    failures = int(np.count_nonzero(gap))
    p = failures/n
    interval = binomtest(failures, n).proportion_ci(0.95, method="exact")
    return {"n": n, "seed": seed, "shortage_probability": p,
            "probability_mc_se": np.sqrt(p*(1-p)/n), "probability_ci95": list(interval),
            "mean_gap": np.mean(gap), "gap_mc_se": np.std(gap, ddof=1)/np.sqrt(n),
            "gap_quantiles_05_50_95": np.quantile(gap, [0.05, 0.5, 0.95])}


def markov(P, initial, steps):
    """P[i,j] 是从 i 到 j 的概率，每行和为 1。initial 是初始行分布。"""
    P = square(P, "P", nonnegative=True)
    p = vec(initial, "initial", length=len(P), nonnegative=True)
    require(np.allclose(P.sum(axis=1), 1, rtol=0, atol=1e-9)
            and abs(p.sum()-1) <= 1e-9, "转移矩阵的每行和及初始概率和必须为 1。")
    P = P / P.sum(axis=1, keepdims=True)
    rows = [p / p.sum()]
    for _ in range(count(steps, "steps", 0)):
        rows.append(rows[-1] @ P)
    return {"distributions": rows, "mean_occupancy_including_initial": np.mean(rows, axis=0),
            "absorbing": np.where(np.diag(P) == 1)[0]}


def agent_based(adjacency, thresholds, initial, steps):
    """同步、不可逆阈值采纳。第 i 行是 i 对其他人的关注权重。孤点不会自发采纳。"""
    W = square(adjacency, "adjacency", nonnegative=True)
    require(not np.any(np.diag(W)), "邻接矩阵的对角线必须为零。")
    thresholds = vec(thresholds, "thresholds", length=len(W))
    require(np.all((thresholds >= 0) & (thresholds <= 1)), "阈值范围为 [0,1]。")
    active = vec(initial, "initial", length=len(W), integer=True)
    require(np.all(np.isin(active, [0, 1])), "初始采纳状态仅允许 0 或 1。")
    row_sums = W.sum(axis=1)
    states = [active.copy()]
    for _ in range(count(steps, "steps", 0)):
        exposure = np.divide(W @ active, row_sums, out=np.zeros(len(W)), where=row_sums>0)
        active = active | ((exposure >= thresholds) & (row_sums > 0))
        states.append(active.copy())
    return {"states": states, "shares": np.mean(states, axis=1)}


def system_dynamics(initial_capacity, visitors, reinvestment, conversion, decay, lag, dt=1.,
                    initial_pipeline=0.):
    """维护资金形成待投产能力 M，再流入服务容量 K。客流为每期需求率，超载持续期按期初容量算。"""
    K = real(initial_capacity, "initial_capacity", 0)
    M = real(initial_pipeline, "initial_pipeline", 0)
    visitors = vec(visitors, "visitors", nonnegative=True)
    share = prob(reinvestment, "reinvestment", closed=True)
    conversion = real(conversion, "conversion", 0)
    decay = real(decay, "decay", 0)
    lag = real(lag, "lag", positive=True)
    dt = real(dt, "dt", positive=True)
    require(dt <= lag and dt * decay <= 1, "时间步须不长于时滞，且每步流失不得超过现有容量。")
    capacity, pipeline, balance = [K], [M], []
    # 实际服务量由需求与容量中较小者决定。conversion 已含每访客收入的换算。
    for demand in visitors:
        inflow = min(demand, K) * share * conversion
        completion = M / lag
        loss = K * decay
        new_K, new_M = K + (completion-loss)*dt, M + (inflow-completion)*dt
        balance.append((new_K+new_M) - (K+M) - dt*(inflow-loss))
        K, M = new_K, new_M
        capacity.append(K)
        pipeline.append(M)
    unmet = np.maximum(visitors-np.asarray(capacity[:-1]), 0.)
    return {"capacity": capacity, "pipeline": pipeline, "unmet_rate": unmet,
            "overloaded_time": np.sum(unmet > 0)*dt, "max_balance_error": max(map(abs, balance))}


def queue(arrivals, service_times, servers):
    """先到先服务、同质并行服务台。到达时刻非递减且初始时为空队。"""
    arrivals = vec(arrivals, "arrivals", nonnegative=True)
    require(np.all(np.diff(arrivals) >= 0), "到达时间应升序，服务时长也须按同样顺序排列。")
    durations = vec(service_times, "service_times", length=len(arrivals), positive=True)
    heap = [(0., i) for i in range(count(servers, "servers"))]
    starts, ends, assigned = [], [], []
    loads = np.zeros(servers)
    for t, duration in zip(arrivals, durations):
        available, i = heapq.heappop(heap)
        start = max(available, t)
        starts.append(start)
        ends.append(start+duration)
        assigned.append(i)
        loads[i] += duration
        heapq.heappush(heap, (ends[-1], i))
    waiting = np.asarray(starts)-arrivals
    return {"server": assigned, "start": starts, "finish": ends, "waiting": waiting,
            "mean_wait": waiting.mean(), "p95_wait": np.quantile(waiting, .95),
            "busy_time": loads, "utilization_since_time_zero": loads/max(ends)}


def inverse(time, observed, starts, lower, upper, sigma=None, ambient=0.):
    """拟合 y(t)=ambient+A exp(-k t)。starts 每行是 [A,k] 初值，sigma 是各观测标准差。"""
    t = vec(time, "time", nonnegative=True)
    y = vec(observed, "observed", length=len(t))
    require(len(np.unique(t)) >= 2, "至少需要两个不同时间点。")
    lo, hi = vec(lower, "lower", length=2), vec(upper, "upper", length=2)
    require(lo[1] >= 0 and (lo < hi).all(), "要求上下界有序且衰减率非负。")
    guesses = mat(starts, "starts")
    require(guesses.shape[1] == 2 and np.all((guesses >= lo) & (guesses <= hi)),
            "每对初值 [A,k] 必须在可行边界内。")
    ambient = real(ambient, "ambient")
    weights = np.ones_like(t) if sigma is None else vec(sigma, "sigma", length=len(t), positive=True)

    def predict(x):
        return ambient + x[0]*np.exp(-x[1]*t)

    fits = [least_squares(lambda x: (predict(x)-y)/weights, x0, bounds=(lo, hi))
            for x0 in guesses]
    valid = [f for f in fits if f.success]
    require(valid, "所有初值均未收敛，请核对观测、边界与尺度。")
    best = min(valid, key=lambda f: f.cost)
    return {"parameters_A_k": best.x, "predicted": predict(best.x),
            "residual_observed_minus_fitted": y-predict(best.x), "weighted_sse": 2*best.cost,
            "jacobian_rank": np.linalg.matrix_rank(best.jac),
            "singular_values": np.linalg.svd(best.jac, compute_uv=False),
            "active_bound": best.active_mask, "converged_starts": len(valid),
            "all_converged_estimates": [f.x for f in valid]}


def interpolation(x, y, query, max_gap=None):
    """PCHIP 内插。超过 max_gap 的整段内部查询标为 null，所有原观测点均保留。"""
    x = vec(x, "x")
    require(len(x) >= 2 and np.all(np.diff(x) > 0), "至少需要两个严格递增且无重复的坐标。")
    y = vec(y, "y", length=len(x))
    q = vec(query, "query")
    require(np.all((q >= x[0]) & (q <= x[-1])), "PCHIP 模板禁止在观测区间外外推。")
    width = np.inf if max_gap is None else real(max_gap, "max_gap", positive=True)
    idx = np.searchsorted(x, q)
    measured = x[idx] == q
    gap = np.where(measured, 0, x[idx]-x[np.maximum(0, idx-1)])
    pred = PchipInterpolator(x, y, extrapolate=False)(q)
    pred[measured] = y[idx[measured]]
    return {"query": q, "gap": gap,
            "values": [v if g <= width else None for v, g in zip(pred, gap)],
            "status": np.where(measured, "observed",
                               np.where(gap <= width, "interpolated", "gap_too_long"))}
