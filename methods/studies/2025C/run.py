"""2025 C. Medal-count baselines using only the provided archive, no target-year roster."""
from pathlib import Path
import sys
from zipfile import ZipFile
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from common import RAW, BLUE, TEAL, figure, save

SOURCE = RAW/"2025_2025_Problem_C_Data.zip"


def main():
    with ZipFile(SOURCE) as archive:
        df = pd.read_csv(archive.open("2025_Problem_C_Data/summerOly_medal_counts.csv"))
    df = df[df.Year>=1996].copy()
    df["NOC"] = df.NOC.str.normalize("NFKC").str.strip()
    assert not df.duplicated(["NOC","Year"]).any()
    assert (df.Gold+df.Silver+df.Bronze == df.Total).all()
    rows, projections = [], []
    for target in ["Gold","Total"]:
        counts = df.pivot(index="NOC",columns="Year",values=target).fillna(0.)
        historical_errors = []
        for year in range(2008,2029,4):
            past = [year-4,year-8,year-12]
            # 入选对象只依赖过去三届的总奖牌记录。新标签不回填到历史。
            candidates = sorted(df.loc[df.Year.isin(past),"NOC"].unique())
            train = counts.loc[candidates,past]
            last = train.iloc[:,0]
            blend = train @ np.array([.5,.3,.2])
            # 按预测规模分层，用此前所有回测误差的经验分位数作参照带。
            # 这是回测诊断，各届结果有共同冲击，不声明严格概率保证。
            scale = 3 if target == "Gold" else 10
            high = blend>=scale
            if historical_errors:
                hist = pd.concat(historical_errors,ignore_index=True)
                widths = hist.groupby("high").absolute_error.quantile(.9,interpolation="higher")
                radius = high.map(widths)
                assert radius.notna().all()
                low = np.floor((blend-radius).clip(lower=0)).astype(int)
                up = np.ceil(blend+radius).astype(int)
            if year == 2028:
                projections.extend([blend.rename(target),low.rename(target+"_low"),up.rename(target+"_high")])
                continue
            actual = counts.loc[candidates,year]
            omitted = counts.loc[~counts.index.isin(candidates),year]
            rows.append({"target":target,"year":year,"n":len(candidates),
                         "last_mae":(actual-last).abs().mean(),"blend_mae":(actual-blend).abs().mean(),
                         "blend_total":blend.sum(),"actual_in_scope":actual.sum(),
                         "out_of_scope_count":(omitted>0).sum(),"out_of_scope_medals":omitted.sum()})
            if historical_errors:
                covered = (actual>=low)&(actual<=up)
                rows[-1].update({"empirical_band_coverage":covered.mean(),
                                 "high_count_coverage":covered[high].mean(),
                                 "mean_band_width":(up-low).mean()})
            historical_errors.append(pd.DataFrame({"high":high,"absolute_error":(actual-blend).abs()}))
    outputs = pd.concat(projections,axis=1).sort_values(["Total","Gold"],ascending=False)
    assert (outputs.Gold<=outputs.Total).all() and (outputs.Gold>=0).all()
    outputs.to_csv(HERE/"baseline_2028.csv",encoding="utf-8-sig",float_format="%.1f")
    records = pd.DataFrame(rows)
    records.to_csv(HERE/"backtest.csv",index=False)
    averages = records.groupby("target")[["last_mae","blend_mae"]].mean().to_dict("index")
    fig,axes = figure("2025 C    /    Summer Olympic Games",
        "Do three editions beat the previous medal table?",
        "Only labels listed in at least one of the preceding three medal tables enter each evaluation.",
        "Source  COMAP 2025 C medal counts   •   The three-edition rule weights prior Games 50%, 30% and 20%, most recent first.")
    for ax,target in zip(axes,["Gold","Total"]):
        g=records[records.target==target]
        ax.set_title(target+" medals  /  lower is better",loc="left",pad=14)
        ax.plot(g.year,g.last_mae,"o-",lw=2,color=BLUE,label="Previous edition")
        ax.plot(g.year,g.blend_mae,"s--",lw=2,color=TEAL,label="Three editions")
        ax.set_xticks(g.year)
        ax.set_ylabel("MAE per listed delegation")
        ax.set_ylim(0,1.42*max(g.last_mae.max(),g.blend_mae.max()))
        ax.legend(loc="upper left",frameon=False)
    save(HERE,[SOURCE],{"backtest":rows,"mean_over_editions":averages,
                        "candidate_labels_2028":len(outputs),"projected_mass":outputs[["Gold","Total"]].sum().to_dict()},fig)


if __name__=="__main__":
    main()
