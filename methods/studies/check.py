"""Verify current input hashes and recompute key metrics from the saved CSV evidence."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from zipfile import ZipFile
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def case(name):
    path = HERE/name
    results = json.loads((path/"results.json").read_text("utf-8"))
    for item in results["sources"]:
        assert hashlib.sha256((ROOT/item["path"]).read_bytes()).hexdigest() == item["sha256"]
    for artifact in ("README.md","results.svg","results.png","run.py"):
        assert (path/artifact).stat().st_size>700
    return path, results, ROOT/results["sources"][0]["path"]


def check_2023():
    folder, result, file = case("2023Y")
    df = pd.read_csv(folder/"by_variant.csv")
    assert df.key.is_unique and len(df)==571 and set(df.fold)==set(range(5))
    assert df.n.sum()==sum(map(len,pd.read_excel(file,sheet_name=None).values()))==3491
    ridge = result["variant_holdout"]["ridge"]
    assert abs(df.ridge_mae_usd.mean()-ridge["variant_macro_mae_usd"])<1e-4
    assert abs(np.average(df.ridge_mae_usd,weights=df.n)-ridge["listing_mae_usd"])<1e-4
    for name,group in df.groupby("hull"):
        target = result["interval_calibration"]["hulls"][name]["all_listings_covered_variant_rate"]
        assert abs(group.interval_all_covered.mean()-target)<1e-9
    assert len(result["matched_comparisons"])==4


def check_2024():
    folder,result,file = case("2024C")
    raw = pd.read_csv(file)
    df = pd.read_csv(folder/"matches.csv")
    assert df.match.is_unique and len(df)==15 and df.n.sum()==3496
    for row in df.itertuples():
        train = raw[raw.match_id.str[-3]<row.match[-3]]
        match = raw[raw.match_id==row.match].sort_values("point_no")
        p = (train.server == train.point_victor).mean()
        assert abs(row.train_rate-p)<1e-12
        form = 0.
        losses = []
        for r in match.itertuples():
            base = p if r.server==1 else 1-p
            q = 1/(1+(1-base)/base*np.exp(-row.form_coefficient*form))
            y = float(r.point_victor==1)
            losses.append([(y-base)**2,(y-q)**2])
            form = (11*form+2*(y-base))/13
        np.testing.assert_allclose(np.mean(losses,axis=0),[row.baseline,row.augmented])
    estimate = result["span_12"]["paired_difference"]["estimate"]
    assert abs((df.augmented-df.baseline).mean()-estimate)<1e-12


def check_2025():
    folder,result,file = case("2025C")
    with ZipFile(file) as archive:
        counts = pd.read_csv(archive.open("2025_Problem_C_Data/summerOly_medal_counts.csv"))
    counts.NOC = counts.NOC.str.normalize("NFKC").str.strip()
    back = pd.read_csv(folder/"backtest.csv")
    assert len(back)==10
    for row in back.itertuples():
        total = counts.loc[counts.Year==row.year,row.target].sum()
        assert row.actual_in_scope+row.out_of_scope_medals==total
    data = pd.read_csv(folder/"baseline_2028.csv",index_col=0)
    assert len(data)==result["candidate_labels_2028"]
    for target in ["Total","Gold"]:
        assert data[target].between(data[target+"_low"],data[target+"_high"]).all()
        for name,r in data.iterrows():
            table = counts[(counts.NOC==name)&(counts.Year>=2016)].set_index("Year")[target]
            expected = sum(w*table.get(t,0) for t,w in [(2016,.2),(2020,.3),(2024,.5)])
            assert abs(r[target]-expected)<1e-8


def check_2026():
    folder,result,file = case("2026C")
    raw = pd.read_csv(file)
    b = pd.read_csv(folder/"bounds.csv")
    assert len(b)==result["contestant_weeks"]==1282
    upper = []
    equal = 0
    for (season,week),group in b.groupby(["season","week"]):
        rows = raw.loc[group.source_row_including_header-2]
        assert rows.season.eq(season).all()
        x = rows.filter(regex=fr"^week{week}_judge").sum(axis=1).to_numpy()
        j = x/x.sum()
        np.testing.assert_allclose(j,group.judge_share)
        e, = np.flatnonzero(group.eliminated)
        assert rows.iloc[e].results==f"Eliminated Week {week}"
        f = group.illustration_only.to_numpy()
        assert abs(f.sum()-1)<1e-9 and (f+j)[e] <= (f+j).min()+1e-9
        assert ((f>=group.lower-1e-9)&(f<=group.upper+1e-9)).all()
        u = group.upper.iloc[e]
        required = np.maximum(0.,u+j[e]-j)
        assert abs(required.sum()-1)<1e-8
        equal += int(j[e]<=j.min()+1e-12)
        upper.append(u)
    assert equal==result["equal_votes_compatible"] and len(upper)==161
    assert abs(np.median(upper)-result["median_eliminated_upper"])<1e-10


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("请在普通 Python 模式下运行，不能使用 -O。")
    for verify in [check_2023,check_2024,check_2025,check_2026]:
        verify()
        print(verify.__name__,"OK")
