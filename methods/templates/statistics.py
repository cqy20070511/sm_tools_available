"""统计学习。输入 train/test 由调用者按实际预测时点或分组提前冻结，模板不随机拆分。"""
from __future__ import annotations

import numpy as np
import statsmodels.api as sm
from scipy.optimize import minimize
from scipy.special import expit
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.ensemble import RandomForestRegressor
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import brier_score_loss, log_loss, silhouette_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from threadpoolctl import threadpool_limits
import networkx as nx

from ._common import count, mae, mat, real, require, valid_design, vec


def _split(X, y, X_test, y_test, intercept=False):
    X = mat(X, "X")
    y = vec(y, "y", length=len(X))
    Z = mat(X_test, "X_test")
    w = vec(y_test, "y_test", length=len(Z))
    require(X.shape[1] == Z.shape[1], "训练和评估特征列数、含义与顺序应相同。")
    if intercept:
        X, Z = np.c_[np.ones(len(X)), X], np.c_[np.ones(len(Z)), Z]
        valid_design(X)
    return X, y, Z, w


def regression(X, y, X_test, y_test):
    """OLS 加截距，HC3 标准误。y_test 仅用于评估。"""
    X, y, Z, w = _split(X, y, X_test, y_test, intercept=True)
    fit = sm.OLS(y, X).fit(cov_type="HC3")
    require(np.all(fit.get_influence().hat_matrix_diag < 1-1e-10),
            "存在杠杆值为 1 的样本，无法可靠计算 HC3 标准误。")
    pred = fit.predict(Z)
    return {"coefficients_intercept_first": fit.params, "hc3_se": fit.bse,
            "train_residuals": fit.resid, "test_predictions": pred, "test_mae": mae(w, pred),
            "mean_baseline_mae": mae(w, y.mean()), "median_baseline_mae": mae(w, np.median(y))}


def glm(X, y, exposure, X_test, y_test, exposure_test):
    """泊松对数链接，暴露量传原始正数，函数内部由 statsmodels 取对数。"""
    X, y, Z, w = _split(X, y, X_test, y_test, intercept=True)
    e = vec(exposure, "exposure", length=len(X), positive=True)
    f = vec(exposure_test, "exposure_test", length=len(Z), positive=True)
    for counts in [y, w]:
        require(np.all((counts >= 0) & (counts == np.round(counts))), "泊松目标必须是非负整数。")
    require(np.sum(y) > 0, "训练期无事件，无法估计有限的对数发生率。")
    fit = sm.GLM(y, X, family=sm.families.Poisson(), exposure=e).fit()
    require(fit.converged, "泊松回归未收敛。")
    pred = fit.predict(Z, exposure=f)
    return {"log_rate_coefficients_intercept_first": fit.params,
            "rate_ratios": np.exp(fit.params[1:]), "pearson_dispersion": fit.pearson_chi2/fit.df_resid,
            "test_predictions": pred, "test_mae": mae(w, pred),
            "constant_rate_baseline_mae": mae(w, f*y.sum()/e.sum())}


def mixed_effects(X, y, groups, X_test, y_test, groups_test):
    """随机截距模型。已见组加上估计个体偏移，未见组只使用固定效应。"""
    X, y, Z, w = _split(X, y, X_test, y_test, intercept=True)
    require(len(groups) == len(y) and len(groups_test) == len(w), "组别与对应行数必须相同。")
    labels = list(groups)+list(groups_test)
    require(all(isinstance(g, (str, int)) and str(g).strip() for g in labels), "组别需为非空名称或编号。")
    require(len({type(v) for v in labels}) == 1, "组别 ID 请统一使用字符串或整数。")
    require(2 <= len(set(groups)) < len(groups), "至少需两个组，且有组内重复观测。")
    model = sm.MixedLM(y, X, groups=np.asarray(groups))
    fit = model.fit(reml=True, method=["powell", "lbfgs"], disp=False)
    require(fit.converged, "随机截距模型未收敛，建议检查分组或简化模型。")
    between = float(fit.cov_re[0, 0])
    within = float(fit.scale)
    require(between+within > 0, "总残差方差退化。")
    # 单随机截距的条件均值可直接由分组残差和方差比计算，避免奇异协方差求逆。
    effects = {}
    residual = y - X @ fit.fe_params
    for group in dict.fromkeys(groups):
        group_errors = residual[np.asarray(groups) == group]
        effects[group] = between * group_errors.sum() / (within + len(group_errors)*between)
    pred = Z @ fit.fe_params + np.array([effects.get(g, 0.) for g in groups_test])
    unseen = np.array([g not in effects for g in groups_test])
    return {"fixed_coefficients_intercept_first": fit.fe_params, "random_intercepts": effects,
            "group_variance": between, "residual_variance": within, "icc": between/(between+within),
            "test_predictions": pred, "unseen_group": unseen, "test_mae": mae(w, pred),
            "new_group_mae": mae(w[unseen], pred[unseen]) if unseen.any() else None,
            "known_group_mae": mae(w[~unseen], pred[~unseen]) if (~unseen).any() else None}


def tree(X, y, X_test, y_test, seed=42, trees=160, min_leaf=3, repeats=10):
    """回归随机森林，返回评估集置换各列引起的 MAE 增量。评估集仅用于最终核验。"""
    X, y, Z, w = _split(X, y, X_test, y_test)
    require(len(Z) >= 2, "置换至少需两行评估数据。")
    fit = RandomForestRegressor(n_estimators=count(trees, "trees"), random_state=count(seed, "seed", 0),
                                min_samples_leaf=count(min_leaf, "min_leaf"), n_jobs=1).fit(X, y)
    pred = fit.predict(Z)
    p = permutation_importance(fit, Z, w, n_repeats=count(repeats, "repeats"),
                               random_state=seed, scoring="neg_mean_absolute_error", n_jobs=1)
    return {"test_predictions": pred, "test_mae": mae(w, pred), "train_mae": mae(y, fit.predict(X)),
            "median_baseline_mae": mae(w, np.median(y)), "permutation_delta_mae": p.importances_mean,
            "permutation_delta_sd": p.importances_std, "seed": seed}


def clustering(X, k, seed=42):
    """K-means，每列标准化。返回原始特征尺度下的簇中心和标准化空间的轮廓系数。"""
    X = mat(X, "X")
    k = count(k, "k", 2)
    require(k < len(X) and len(np.unique(X, axis=0)) >= k, "组数须小于样本数且不超过不同样本数。")
    scale = StandardScaler()
    Z = scale.fit_transform(X)
    with threadpool_limits(limits=1):
        fit = KMeans(n_clusters=k, n_init=20, random_state=count(seed, "seed", 0)).fit(Z)
        score = silhouette_score(Z, fit.labels_)
    return {"cluster": fit.labels_, "size": np.bincount(fit.labels_, minlength=k),
            "centers_original_units": scale.inverse_transform(fit.cluster_centers_),
            "silhouette": score, "inertia": fit.inertia_, "seed": seed}


def pca(X, components, X_test=None):
    """在 X 拟合标准化与主方向。额外 X_test 只做变换和重构检查。"""
    X = mat(X, "X")
    k = count(components, "components")
    require(k <= min(len(X)-1, X.shape[1]), "保留维数不得超过特征数和样本数减一。")
    require(np.all(X.std(axis=0) > 0), "应先删除常量特征。")
    scaler = StandardScaler().fit(X)
    Z = scaler.transform(X)
    fit = PCA(n_components=k, svd_solver="full").fit(Z)

    def assess(a):
        coords = fit.transform(a)
        err = fit.inverse_transform(coords) - a
        return {"scores": coords, "standardized_reconstruction_rmse": np.sqrt(np.mean(err**2))}

    info = {"axes": fit.components_, "variance_ratios": fit.explained_variance_ratio_,
            "retained": fit.explained_variance_ratio_.sum(), "training": assess(Z)}
    if X_test is not None:
        info["heldout"] = assess(scaler.transform(mat(X_test, "X_test")))
    return info


def ranking(n, matches, matches_test, penalty=1.):
    """Bradley–Terry。每行 [胜者编号,负者编号]，不处理平局。不同连通分量不作跨组能力比较。"""
    count(n, "n", 2)
    penalty = real(penalty, "penalty", positive=True)

    def pairs(raw):
        M = mat(raw, "matches", integer=True, nonnegative=True)
        require(M.shape[1] == 2 and np.all(M<n) and np.all(M[:, 0] != M[:, 1]),
                "每行应为两个不同且有效的选手编号。")
        return M[:, 0], M[:, 1]

    winners, losers = pairs(matches)
    a, b = pairs(matches_test)
    G = nx.Graph()
    G.add_nodes_from(range(n))
    G.add_edges_from(zip(winners, losers))
    components = [sorted(c) for c in nx.connected_components(G)]
    require(len(components) == 1, f"对战图不连通，不能合并排名。请分开拟合 {components}。")

    def objective(theta):
        diff = theta[losers]-theta[winners]
        value = np.logaddexp(0, diff).sum()+.5*penalty*(theta@theta)
        g = penalty*theta
        grad = expit(diff)
        np.add.at(g, winners, -grad)
        np.add.at(g, losers, grad)
        return value, g

    opt = minimize(objective, np.zeros(n), jac=True, method="L-BFGS-B")
    require(opt.success, "实力估计未收敛，请检查数据和惩罚项。")
    skill = opt.x-opt.x.mean()
    return {"connected": True, "abilities": skill, "ranking": np.argsort(-skill, kind="stable"),
            "p_row_beats_column": expit(skill[:, None]-skill[None, :]),
            "test_log_loss": np.logaddexp(0, skill[b]-skill[a]).mean(),
            "equal_skill_log_loss": np.log(2.)}


def logistic(X, y, X_test, y_test, inverse_strength=1., bins=5):
    """输出标签 1 的概率。训练内标准化，固定等宽概率箱仅用于校准核验。"""
    X, y, Z, w = _split(X, y, X_test, y_test)
    require(set(y) == {0., 1.} and np.isin(w, [0, 1]).all(), "训练必须含 0 和 1，评估标签仅允许 0/1。")
    count(bins, "bins", 2)
    strength = real(inverse_strength, "inverse_strength", positive=True)
    # scikit-learn 1.10 开始使用 alpha，兼容较早版本的 C。
    options = {"alpha": 1 / strength} if "alpha" in LogisticRegression().get_params() else {"C": strength}
    fit = make_pipeline(StandardScaler(), LogisticRegression(max_iter=2000, **options)).fit(X, y)
    pred = fit.predict_proba(Z)[:, 1]
    assignment = np.minimum((pred*bins).astype(int), bins-1)
    calibration = []
    for i in range(bins):
        mask = assignment == i
        if mask.any():
            calibration.append({"bin": [i/bins, (i+1)/bins], "n": np.sum(mask),
                                "mean_prediction": pred[mask].mean(), "observed": w[mask].mean()})
    return {"standardized_slopes": fit[-1].coef_[0], "intercept": fit[-1].intercept_[0],
            "test_probability": pred, "test_brier": brier_score_loss(w, pred, pos_label=1),
            "test_log_loss": log_loss(w, pred, labels=[0,1]), "calibration": calibration,
            "baseline_brier": np.mean((w-y.mean())**2)}
