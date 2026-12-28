"""时序、隐状态、生存、贝叶斯更新、重抽样和干预分析。"""
from __future__ import annotations

import numpy as np
from scipy.stats import beta, betabinom
from statsmodels.tsa.arima.model import ARIMA

from ._common import count, mae, mat, prob, real, require, rng, vec


def time_series(series, initial_train, horizon=1, order=(1, 0, 0), period=1, level=.95):
    """扩展窗口回测固定阶 ARIMA。period 仅为朴素基线周期，模型本身不含季节项。"""
    y = vec(series, "series")
    start = count(initial_train, "initial_train", 3)
    h = count(horizon, "horizon")
    m = count(period, "period")
    order = tuple(count(t, "order", 0) for t in order)
    require(len(order) == 3 and start >= m and start > sum(order)+2 and start+h <= len(y),
            "请检查 ARIMA 阶数、训练长度、基线周期及可用验证窗口。")
    level = prob(level)

    def forecast(history):
        fit = ARIMA(history, order=order).fit()
        require(fit.mle_retvals.get("converged", False),
                f"训练长度为 {len(history)} 时未收敛。请降低阶数或核查数据。")
        result = fit.get_forecast(steps=h)
        return np.asarray(result.predicted_mean), np.asarray(result.conf_int(alpha=1-level))

    origins, pred, actual, baseline, covered = [], [], [], [], []
    for t in range(start, len(y)-h+1):
        future, interval = forecast(y[:t])
        truth = y[t:t+h]
        origins.append(t)
        pred.append(future)
        actual.append(truth)
        baseline.append(y[t-m+(np.arange(h) % m)])
        covered.append((truth>=interval[:,0]) & (truth<=interval[:,1]))
    pred, actual, baseline = map(np.asarray, (pred, actual, baseline))
    future, interval = forecast(y)
    return {"train_lengths": origins, "rolling_predictions": pred, "actual": actual,
            "naive_predictions": baseline, "rolling_mae": mae(actual, pred),
            "naive_mae": mae(actual, baseline), "mae_by_horizon": np.abs(actual-pred).mean(axis=0),
            "naive_mae_by_horizon": np.abs(actual-baseline).mean(axis=0),
            "coverage_by_horizon": np.mean(covered, axis=0), "level": level,
            "next_forecast": future, "model_based_prediction_intervals": interval}


def state_space(observations, initial, initial_variance, Q, R):
    """标量随机游走。先作一步预测，再按可用观测滤波。缺测用 null，方差随缺测增大。"""
    require(len(observations) > 0, "观测不能为空。")
    x, P = real(initial, "initial"), real(initial_variance, "initial_variance", 0)
    Q, R = real(Q, "Q", 0), real(R, "R", positive=True)
    predicted, updated, var, innovations, std_innovations = [], [], [], [], []
    for y in observations:
        P += Q
        predicted.append(x)
        if y is not None:
            diff = real(y, "observation")-x
            gain = P/(P+R)
            innovations.append(diff)
            std_innovations.append(diff/np.sqrt(P+R))
            x += gain*diff
            P = R*gain
        else:
            innovations.append(None)
            std_innovations.append(None)
        updated.append(x)
        var.append(P)
    return {"prior_means": predicted, "filtered_means": updated, "filtered_variances": var,
            "innovations": innovations, "standardized_innovations": std_innovations}


def survival(durations, events):
    """Kaplan–Meier。1 为事件，0 为右删失。同一时刻先计事件，再移除删失。"""
    times = vec(durations, "durations", nonnegative=True)
    e = vec(events, "events", integer=True, length=len(times))
    require(np.all(np.isin(e, [0, 1])), "事件标记只允许 0 或 1。")
    points, ids, totals = np.unique(times, return_inverse=True, return_counts=True)
    failures = np.bincount(ids, weights=e, minlength=len(points)).astype(int)
    at_risk = len(times)-np.cumsum(totals)+totals
    S = np.cumprod(1-failures/at_risk)
    reached = np.flatnonzero(S <= .5)
    return {"times": points, "at_risk": at_risk, "events": failures, "censored": totals-failures,
            "survival": S, "median": points[reached[0]] if reached.size else None}


def bayesian(successes, trials, prior_a=1., prior_b=1., future_trials=10, level=.95,
             threshold=.5):
    """Beta–二项共轭更新。区分潜在概率的可信区间与下一批成功数量的预测区间。"""
    k, n = count(successes, "successes", 0), count(trials, "trials", 0)
    require(k <= n, "成功数不得大于试验数。")
    a = real(prior_a, "prior_a", positive=True)+k
    b = real(prior_b, "prior_b", positive=True)+n-k
    level = prob(level)
    m = count(future_trials, "future_trials")
    return {"posterior_parameters": [a,b], "posterior_mean": a/(a+b), "level": level,
            "credible_interval_p": beta.interval(level, a, b),
            "probability_above_threshold": beta.sf(prob(threshold, "threshold", closed=True), a, b),
            "predictive_interval_success_count": betabinom.interval(level, m, a, b),
            "expected_future_success_count": m*a/(a+b)}


def _resample(x, generator, repetitions, statistic):
    """按行重抽，分批限制临时内存，不物化 B×n 个索引。"""
    batch = max(1, min(512, 1000000 // len(x)))
    result = np.empty(repetitions)
    for i in range(0, repetitions, batch):
        size = min(batch, repetitions-i)
        sample = generator.choice(x, size=(size, len(x)), replace=True)
        result[i:i+size] = statistic(sample, axis=1)
    return result


def _interval(draws, level):
    tail = (1-level)/2
    return np.quantile(draws, [tail, 1-tail])


def bootstrap(values, paired=None, statistic="mean", repetitions=3000, level=.95, seed=42):
    """独立观察的百分位区间。有 paired 时统计逐行差 values−paired 的均值或中位数。"""
    x = vec(values, "values")
    require(len(x) >= 2, "至少两个独立观测。")
    if paired is not None:
        x = x-vec(paired, "paired", length=len(x))
    require(statistic in {"mean", "median"}, "statistic 可选 mean 或 median。")
    fn = np.mean if statistic == "mean" else np.median
    draws = _resample(x, rng(seed), count(repetitions, "repetitions", 2), fn)
    return {"estimate": fn(x), "bootstrap_se": np.std(draws, ddof=1),
            "percentile_interval": _interval(draws, prob(level)), "level": level,
            "repetitions": repetitions, "seed": seed, "degenerate": bool(np.ptp(draws) == 0)}


def causal(treated, control, repetitions=3000, level=.95, seed=42):
    """两期双重差分。每行一个独立实施单位的 [前,后]，在组内对完整单位重抽。"""
    T, C = mat(treated, "treated"), mat(control, "control")
    require(T.shape[1] == C.shape[1] == 2 and min(len(T),len(C)) >= 2,
            "两组分别至少两个独立实施单位，每行 [政策前,政策后]。")
    count(repetitions, "repetitions", 2)
    a, b = T[:,1]-T[:,0], C[:,1]-C[:,0]
    gen = rng(seed)
    diff = _resample(a, gen, repetitions, np.mean) - _resample(b, gen, repetitions, np.mean)
    return {"treated_pre_post": T.mean(axis=0), "control_pre_post": C.mean(axis=0),
            "difference_in_differences": a.mean()-b.mean(),
            "unit_bootstrap_interval": _interval(diff, prob(level)), "level": level,
            "treated_units": len(T), "control_units": len(C), "seed": seed,
            "assumption": "两期数据无法核验平行趋势。区间要求实施单位独立，单位很少时只作探索。"}


def hypothesis(group_a, group_b, permutations=4999, seed=42):
    """条件可交换的两个独立组，均值差绝对值的双侧置换检验。"""
    a = vec(group_a, "group_a")
    b = vec(group_b, "group_b")
    count(permutations, "permutations")
    x = np.r_[a, b]
    observed = a.mean()-b.mean()
    generator = rng(seed)
    distribution = np.empty(permutations)
    for i in range(permutations):
        mixed = generator.permutation(x)
        distribution[i] = mixed[:len(a)].mean()-mixed[len(a):].mean()
    tol = 100*np.finfo(float).eps*max(1., np.max(np.abs(x)))
    extreme = np.sum(np.abs(distribution) >= abs(observed)-tol)
    return {"mean_delta_a_minus_b": observed, "extreme": extreme, "permutations": permutations,
            "p_two_sided": (1+extreme)/(1+permutations),
            "null_quantiles_025_50_975": np.quantile(distribution, [.025,.5,.975]), "seed": seed}


def grey(series, horizon=1, background=.5, min_train=4):
    """等间隔正序列 GM(1,1)，用滚动一步误差对照末值基线。background 为后项权重。"""
    y = vec(series, "series", positive=True)
    h = count(horizon, "horizon")
    w = prob(background, "background", closed=True)
    start = count(min_train, "min_train", 4)
    require(len(y) > start, "训练窗外至少留出一个观测用于诊断。")

    def extrapolate(history, steps):
        cumulative = np.cumsum(history)
        z = w*cumulative[1:] + (1-w)*cumulative[:-1]
        design = np.c_[-z, np.ones_like(z)]
        params, _, rank, _ = np.linalg.lstsq(design, history[1:], rcond=None)
        require(rank == 2, "灰色预测回归矩阵退化。")
        a, b = params
        t = np.arange(len(history)-1, len(history)-1+steps)
        # X(t+1)-X(t) 的稳定写法，a 接近 0 时避免大数相减。
        factor = 1. if a == 0 else -np.expm1(-a)/a
        with np.errstate(over="raise", invalid="raise"):
            pred = (b-a*history[0]) * factor * np.exp(-a*t)
        require(np.all(pred > 0), "外推出现非正值，请放弃指数趋势假设。")
        return params, pred

    one_step = [extrapolate(y[:i], 1)[1][0] for i in range(start, len(y))]
    params, forecast = extrapolate(y, h)
    return {"a_b": params, "forecast": forecast, "one_step_predictions": one_step,
            "one_step_mae": mae(y[start:], one_step), "last_value_mae": mae(y[start:], y[start-1:-1]),
            "evaluation_points": len(y)-start}
