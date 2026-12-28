"""2026 C. Identify fan share bounds, rather than treating inverse solutions as observations."""
from pathlib import Path
import sys
import numpy as np
import pandas as pd
from scipy.optimize import brentq

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from common import RAW, BLUE, TEAL, AMBER, MUTED, figure, save
from methods import run as method

SOURCE = RAW/"2026_2026_MCM_Problem_C_Data.csv"


def bounds(j, e, margin=0., check_all=False):
    """Solve the simplex with f_e − f_i ≤ j_i − j_e − margin, i ≠ e."""
    n = len(j)
    rivals = np.arange(n)!=e
    delta = j[e]-j[rivals]+margin
    A = np.eye(n)[e]-np.eye(n)[rivals]
    rhs = -delta
    config = dict(A_ub=A,b_ub=rhs,A_eq=[np.ones(n)],b_eq=[1.])
    if np.maximum(0.,delta).sum() > 1.+1e-12:
        return None

    def required(z):
        # 若出局者给定 z，所有人的最小份额和必须不超过 1。
        return z+np.maximum(0.,z+delta).sum()

    upper_e = brentq(lambda z: required(z)-1.,0.,1.)
    lower = np.zeros(n)
    lower[rivals] = np.maximum(0.,delta)
    upper = lower+(1.-lower.sum())
    upper[e] = upper_e
    # n>=3 时，幸存者的下界可把所有剩余量交给另一名幸存者达到。
    assert n >= 3 and np.all(lower <= upper+1e-9)
    for i in (range(n) if check_all else [e]):
        for sign,expected in [(1.,lower[i]),(-1.,upper[i])]:
            r = method("lp",dict(config,c=sign*np.eye(n)[i]))
            assert abs(sign*r["objective"]-expected)<1e-7 and r["max_violation"]<1e-7
    # 一个可行示例。它没有概率意义，也不表示对真实投票的无偏估计。
    example = np.zeros(n)
    example[e] = upper_e/2
    example[rivals] = np.maximum(0.,example[e]+delta)
    example[rivals] += (1-example.sum())/(n-1)
    assert abs(example.sum()-1)<1e-9 and np.all(example>=-1e-9)
    assert np.all(A@example <= rhs + 1e-9)
    assert np.all((lower-1e-9<=example)&(example<=upper+1e-9))
    return lower,upper,example


def eligible(df):
    counts = {"no_exit":0,"multiple_exit":0,"withdrawal_overlap":0,"accepted":0}
    weeks = []
    select = df[df.season.between(3,27)]
    for season,group in select.groupby("season"):
        for week in range(1,12):
            scores = group.filter(regex=fr"^week{week}_judge\d+_score$").sum(axis=1)
            current = scores[scores>0]
            if not len(current):
                continue
            out = group[group.results==f"Eliminated Week {week}"].index
            if len(out)==0:
                counts["no_exit"]+=1
            elif len(out)>1:
                counts["multiple_exit"]+=1
            elif group.loc[current.index,"results"].eq("Withdrew").any():
                counts["withdrawal_overlap"]+=1
            else:
                assert out[0] in current.index and len(current)>=3
                prior = week==1 or group.results.eq(f"Eliminated Week {week-1}").any()
                weeks.append((season,week,current,current.index.get_loc(out[0]),prior))
                counts["accepted"]+=1
    return counts,weeks


def main():
    df = pd.read_csv(SOURCE)
    assert not df.duplicated(["season","celebrity_name"]).any()
    counts, weeks = eligible(df)
    records, people = [], []
    for season,week,current,e,prior in weeks:
        shares = (current/current.sum()).to_numpy()
        check = (season,week)==(5,9)
        low,high,example = bounds(shares,e,check_all=check)
        strict = bounds(shares,e,margin=.001)
        records.append({"season":season,"week":week,"n":len(shares),
                        "exit_upper":high[e],"strict_upper":strict[1][e] if strict else np.nan,
                        "fits_equal_votes":shares[e] <= shares.min()+1e-12,
                        "prior_exit_or_first_week":prior})
        for i,row in enumerate(current.index):
            people.append({"season":season,"week":week,"source_row_including_header":row+2,
                           "eliminated":i==e,"judge_share":shares[i],"lower":low[i],"upper":high[i],
                           "illustration_only":example[i]})
    w = pd.DataFrame(records)
    p = pd.DataFrame(people)
    assert (w.n.sum()==len(p) and p.eliminated.sum()==len(w))
    w.to_csv(HERE/"weeks.csv",index=False)
    p.to_csv(HERE/"bounds.csv",index=False)
    demo = p[(p.season==5)&(p.week==9)&p.eliminated]
    assert len(demo)==1
    lo,hi = demo.iloc[0][["lower","upper"]]
    fig,(a,b) = figure("2026 C    /    Fan vote reconstruction",
        "One elimination can fit many vote allocations",
        "Seasons 3–27, one recorded elimination, no active contestant marked as withdrawn. Percentages combine with equal weight.",
        "Source  COMAP 2026 C   •   Each line is a separate feasible range. Its endpoints generally cannot occur simultaneously.",
        widths=(1.18,1),gap=.40)
    a.set_title("Eliminated contestant  /  feasible ceiling",loc="left",pad=17)
    a.scatter(w.n,w.exit_upper*100,s=23,alpha=.48,color=BLUE,edgecolors="none")
    a.set_xlabel("Number of active contestants")
    a.set_ylabel("Maximum feasible fan share (%)")
    q = p[(p.season==5)&(p.week==9)].sort_values("eliminated",ascending=False)
    b.set_title("Season 5, week 9  /  feasible ranges",loc="left",pad=17)
    for i,row in enumerate(q.itertuples()):
        c = AMBER if row.eliminated else TEAL
        b.plot([row.lower*100,row.upper*100],[i,i],lw=3,color=c,solid_capstyle="round")
        b.scatter([row.illustration_only*100],[i],s=66,color=c,edgecolors="white",zorder=3)
    b.set_xlim(-2,102)
    b.set_yticks(range(len(q)),["Eliminated"]+[f"Safe {i}" for i in range(1,len(q))])
    b.set_ylim(len(q)-.5,-.5)
    b.set_xlabel("Fan share (%)    /    dots show one feasible example")
    save(HERE,[SOURCE],{"excluded_and_kept":counts,"contestant_weeks":len(p),
                        "equal_votes_compatible":w.fits_equal_votes.sum(),
                        "median_eliminated_upper":w.exit_upper.median(),
                        "strict_feasible_weeks":w.strict_upper.notna().sum(),
                        "median_strict_upper":w.strict_upper.median(),
                        "prior_exit_or_first_week_count":w.prior_exit_or_first_week.sum(),
                        "restricted_upper_median":w.loc[w.prior_exit_or_first_week,"exit_upper"].median(),
                        "season5_week9_eliminated_bounds":[lo,hi],
                        "median_survivor_width":(p.upper-p.lower)[~p.eliminated].median()},fig)


if __name__=="__main__":
    main()
