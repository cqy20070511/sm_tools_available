"""2024 C. Does a lagged running surprise improve out-of-match Brier scores?"""
from pathlib import Path
import sys
import pandas as pd
import numpy as np
from scipy.optimize import minimize_scalar
from scipy.special import logit, expit

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from common import RAW, SEED, BLUE, TEAL, AMBER, MUTED, figure, save
from methods import run as method

SOURCE = RAW/"2024_Wimbledon_featured_matches.csv"


def features(group, serve_rate, span):
    # 第 t 分只能使用 t−1 分之前已观测结果，发球方在该分开局时可知。
    y = group.point_victor.eq(1).to_numpy(float)
    base = np.where(group.server==1,serve_rate,1-serve_rate)
    previous = pd.Series(np.r_[0.,y-base]).ewm(span=span,adjust=False).mean().to_numpy()[:-1]
    return previous, y, base


def evaluate(d,span):
    # 按赛事轮次前推，禁止使用后面轮次估计当时的发球率与模型。
    result = []
    for rnd in range(4,8):
        tr = d[d["round"]<rnd]
        te = d[d["round"]==rnd]
        rate = tr.server.eq(tr.point_victor).mean()
        train = [features(g,rate,span) for _,g in tr.groupby("match_id")]
        X = np.concatenate([f[0] for f in train])
        y = np.concatenate([f[1] for f in train])
        offset = logit(np.concatenate([f[2] for f in train]))

        def neg_log_likelihood(beta):
            eta = offset+beta*X
            return np.sum(np.logaddexp(0.,eta)-y*eta)+.5*beta**2

        model = minimize_scalar(neg_log_likelihood)
        assert model.success
        for key,g in te.groupby("match_id"):
            x,w,baseline = features(g,rate,span)
            p = expit(logit(baseline)+model.x*x)
            assert x[0] == 0 and len(w)==len(p)
            result.append({"match":key,"n":len(g),"train_rate":rate,"form_coefficient":model.x,
                           "baseline":np.mean((w-baseline)**2),"augmented":np.mean((w-p)**2)})
    scores = pd.DataFrame(result)
    diff = scores.augmented-scores.baseline
    paired = method("bootstrap",dict(values=diff,seed=SEED,repetitions=5000))
    return scores, {"n_matches":len(scores),"n_points":scores.n.sum(),
                    "baseline_brier":scores.baseline.mean(),"with_form_brier":scores.augmented.mean(),
                    "matches_improved":(diff<0).sum(),"paired_difference":paired}


def conditional_runs(d, repetitions=1999):
    """保持每场内两方发球位置和分组胜分总数，随机打乱同一发球方位置的胜者标签。"""
    generator = np.random.default_rng(SEED)
    observed = []
    null = []
    for _, match in d.groupby("match_id"):
        victor = match.point_victor.to_numpy()
        server = match.server.to_numpy()
        observed.append(np.mean(victor[1:]==victor[:-1]))
        simulated = np.empty((repetitions,len(match)),dtype=np.int8)
        for s in [1,2]:
            scores = victor[server==s]
            simulated[:,server==s] = generator.permuted(np.tile(scores,(repetitions,1)),axis=1)
        null.append(np.mean(simulated[:,1:]==simulated[:,:-1],axis=1))
    stats = np.mean(null,axis=0)
    value = np.mean(observed)
    return {"same_winner_adjacent":value,"null_mean":np.mean(stats),
            "null_middle_95":np.quantile(stats,[.025,.975]),"permutations":repetitions,
            "one_sided_excess_p":(1+np.sum(stats>=value))/(repetitions+1)}


def main():
    d = pd.read_csv(SOURCE)
    assert not d.duplicated(["match_id","point_no"]).any()
    assert d.server.isin([1,2]).all() and d.point_victor.isin([1,2]).all()
    d = d.sort_values(["match_id","point_no"])
    d["round"] = d.match_id.str[-3].astype(int)
    scores, summary = evaluate(d,12)
    assert len(scores)==15 and scores.n.sum()==len(d[d["round"]>3])
    scores.to_csv(HERE/"matches.csv",index=False)
    variations = {str(k):evaluate(d,k)[1]["paired_difference"]["estimate"] for k in [6,24]}
    final = d[d["round"]==7]
    rate = scores.train_rate.iloc[-1]
    x,_,_ = features(final,rate,12)
    fig,(a,b) = figure("2024 C    /    Wimbledon",
        "Does recent form help predict the next point?",
        "Earlier rounds train the model. Each match in rounds 4–7 contributes equally to the evaluation.",
        "Source  COMAP 2024 C   •   Running form uses only earlier points in the current match. Negative score differences favor the added feature.",
        widths=(1.2,1),gap=.34)
    a.set_title("Final  /  recent excess wins by player 1",loc="left",pad=17)
    a.axhline(0,color=MUTED,lw=1)
    a.plot(final.point_no,x,color=BLUE,lw=1.4)
    for _,g in list(final.groupby("set_no"))[1:]:
        a.axvline(g.point_no.iloc[0],color=MUTED,ls="--",lw=.8)
    a.set_xlabel("Point number    /    dashed lines mark new sets")
    a.set_ylabel("Lagged residual average")
    b.set_title("Match-level Brier change",loc="left",pad=17)
    delta = 1000*(scores.augmented-scores.baseline)
    b.scatter(delta,np.arange(1,len(scores)+1),c=np.where(delta<0,TEAL,AMBER),s=48)
    b.axvline(0,color=MUTED,lw=1)
    b.set_ylabel("Held-out match index")
    b.set_xlabel("Added form minus serve baseline (× 1,000)")
    save(HERE,[SOURCE],{"total_points":len(d),"total_matches":d.match_id.nunique(),
        "span_12":summary,"sensitivity_mean_brier_delta":variations,
        "conditional_runs":conditional_runs(d)},fig)


if __name__=="__main__":
    main()
