"""2023 Y. Variant-held-out price prediction, separate market transfer and matched comparisons."""
from __future__ import annotations

from pathlib import Path
import sys
import numpy as np
import pandas as pd
from scipy.stats import binomtest
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import Ridge
from sklearn.model_selection import StratifiedKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from statsmodels.stats.multitest import multipletests

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from common import RAW, SEED, BLUE, TEAL, AMBER, MUTED, TEXT, figure, horizontal, save
from methods import run as method

SOURCE = RAW / "2023_2023_MCM_Problem_Y_Boats.xlsx"
HULLS = ("monohull","catamaran")
COLUMNS = ["make","variant","length","region","state","price","year"]
MODELS = ("median", "geometry", "ridge", "forest")


def read_data():
    raw = pd.read_excel(SOURCE, sheet_name=None, dtype=object)
    rows = []
    for name, frame in raw.items():
        assert list(frame.columns.str.strip().str.replace(r"\s+", " ", regex=True)) == [
            "Make","Variant","Length (ft)","Geographic Region","Country/Region/State",
            "Listing Price (USD)","Year"]
        frame.columns = COLUMNS
        frame["hull"] = {"Monohulled Sailboats":"monohull", "Catamarans":"catamaran"}[name.strip()]
        rows.append(frame)
    df = pd.concat(rows, ignore_index=True)
    audit = {"rows":len(df),"raw_duplicate_rows":df.duplicated().sum(),
             "missing_state":df.state.isna().sum()}
    for field in ["make","variant","state","region"]:
        df[field] = (df[field].astype("string").str.normalize("NFKC").str.strip()
                     .str.replace(r"\s+", " ", regex=True).str.casefold())
    for field in ["length","price","year"]:
        df[field] = pd.to_numeric(df[field].astype(str).str.strip(), errors="raise")
    assert not df.drop(columns="state").isna().any().any()
    assert df.year.between(2005,2019).all() and df.price.gt(0).all() and df.length.between(36,56).all()
    df["duplicate"] = df.duplicated()
    df["key"] = df.hull + " / " + df.make + " / " + df["variant"]
    df["cat"] = (df.hull == "catamaran").astype(float)
    df["age"] = 2020-df.year
    df["age2"] = df.age**2
    df["log_length"] = np.log(df.length)
    df["cat_age"] = df.cat*df.age
    df["cat_log_length"] = df.cat*df.log_length
    audit.update({"normalized_duplicates":df.duplicate.sum(),"rows_by_hull":df.hull.value_counts().to_dict(),
                  "variants_by_hull":df.groupby("hull").key.nunique().to_dict(),
                  "variants":df.key.nunique(),"singleton_variants":(df.key.value_counts()==1).sum()})
    keys = df[["key","hull"]].drop_duplicates().sort_values("key").reset_index(drop=True)
    # 先分唯一船型再回连挂牌行。剔除重复行的敏感性试验沿用同一批船型折。
    splitter = StratifiedKFold(n_splits=5, shuffle=True, random_state=SEED)
    mapping = {}
    for fold, (_, valid) in enumerate(splitter.split(keys, keys.hull)):
        mapping.update({key:fold for key in keys.loc[valid,"key"]})
    df["fold"] = df.key.map(mapping)
    assert df.groupby("key").fold.nunique().max() == 1
    return df, audit


def predict(train, test, spec, include_region=True):
    if spec == "median":
        return test.hull.map(train.groupby("hull").price.median()).to_numpy(float)
    numeric = ["log_length","age","age2","cat","cat_age","cat_log_length"]
    transformers = [("numeric",StandardScaler(),numeric)]
    if spec != "geometry":
        categories = ["make"] + (["region"] if include_region else [])
        transformers.append(("category",OneHotEncoder(handle_unknown="ignore"),categories))
    estimator = (RandomForestRegressor(n_estimators=120, min_samples_leaf=5, n_jobs=1,
                                        random_state=SEED)
                 if spec == "forest" else Ridge(alpha=2.,solver="lsqr",tol=1e-8))
    model = make_pipeline(ColumnTransformer(transformers),estimator)
    model.fit(train,np.log(train.price))
    return np.exp(model.predict(test))


def metrics(df, prediction):
    price = df.price.to_numpy(float)
    error = np.abs(prediction-price)
    assert len(prediction)==len(df) and np.all(np.isfinite(error))
    macro = pd.Series(error).groupby(df.key.to_numpy()).mean().mean()
    return {"listing_mae_usd":error.mean(),"variant_macro_mae_usd":macro,
            "median_ape_pct":100*np.median(error/price)}


def heldout(df, specs):
    output = df[["hull","key","region","price","fold"]].copy()
    for fold in range(5):
        tr = df[df.fold!=fold]
        te = df[df.fold==fold]
        assert set(tr.key).isdisjoint(te.key)
        for name in specs:
            output.loc[te.index, name] = predict(tr,te,name)
    assert not output.isna().any().any()
    return output, {name:metrics(output,output[name].to_numpy()) for name in specs}


def market_transfer(df):
    result = {}
    for region in sorted(df.region.unique()):
        train = df[df.region != region]
        test = df[df.region == region]
        known = test.key.isin(train.key)
        prediction = predict(train,test,"ridge",include_region=False)
        result[region] = {"n":len(test),"seen_variant_fraction":known.mean(),
                          **metrics(test,prediction), "median_baseline":metrics(test,predict(train,test,"median")),
                          "unseen_variant_n":(~known).sum()}
        if (~known).any():
            result[region]["unseen_variant"] = metrics(test.loc[~known],prediction[(~known).to_numpy()])
    return result


def intervals(df, coverage=.90):
    # 每组分数取整组最大绝对对数误差，校准和验证使用不同船型。
    output = df[["key","hull","price","fold"]].copy()
    details = []
    for fold in range(5):
        cal_fold = (fold+1)%5
        tr = df[~df.fold.isin([fold,cal_fold])]
        ca = df[df.fold==cal_fold]
        te = df[df.fold==fold]
        assert set(ca.key).isdisjoint(te.key) and set(tr.key).isdisjoint(set(ca.key)|set(te.key))
        residual = np.abs(np.log(ca.price.to_numpy()/predict(tr,ca,"ridge")))
        scores = ca[["key","hull"]].assign(value=residual)
        pred = pd.Series(predict(tr,te,"ridge"),index=te.index)
        for hull in HULLS:
            group_scores = scores[scores.hull==hull].groupby("key").value.max()
            rank = int(np.ceil((len(group_scores)+1)*coverage))
            assert rank <= len(group_scores)
            q = np.sort(group_scores)[rank-1]
            idx = te[te.hull==hull].index
            output.loc[idx,"lower"] = pred.loc[idx]*np.exp(-q)
            output.loc[idx,"upper"] = pred.loc[idx]*np.exp(q)
            details.append({"test_fold":fold,"hull":hull,"calibration_variants":len(group_scores),
                            "order_statistic":rank,"multiplicative_factor":np.exp(q)})
    assert not output.isna().any().any()
    output["covered"] = output.price.between(output.lower,output.upper)
    output["width"] = output.upper-output.lower
    summary = {}
    for hull, part in output.groupby("hull"):
        summary[hull] = {"all_listings_covered_variant_rate":part.groupby("key").covered.all().mean(),
                         "listing_coverage":part.covered.mean(),"median_width_usd":part.width.median()}
    return {"target":coverage,"hulls":summary,"folds":details},output


def comparisons(df):
    records = []
    for hull in HULLS:
        markets = df[df.hull==hull].groupby(["key","year","region"]).price.median().unstack("region")
        for region in ["usa","caribbean"]:
            pairs = markets[[region,"europe"]].dropna()
            # 先在船型内汇总跨制造年的价格比，再让每个船型拥有相同权重。
            ratios = np.log(pairs[region]/pairs["europe"]).groupby(level="key").median().to_numpy()
            boot = method("bootstrap", {"values":ratios,"statistic":"median","seed":SEED,"repetitions":5000})
            n_pos, n_neg = int(np.sum(ratios>0)), int(np.sum(ratios<0))
            p = binomtest(n_pos,n_pos+n_neg,.5).pvalue if n_pos+n_neg else 1.
            records.append({"hull":hull,"relative_to_europe":region,"matched_cells":len(pairs),
                            "matched_variants":len(ratios),"positive":n_pos,"negative":n_neg,
                            "median_log_ratio_as_pct":100*np.expm1(boot["estimate"]),
                            "percentile_ci95_pct":100*np.expm1(boot["percentile_interval"]),
                            "sign_test_p":p})
    adjusted = multipletests([x["sign_test_p"] for x in records],method="holm")[1]
    for item,p in zip(records,adjusted):
        item["sign_test_holm_p"] = p
    return records


def chart(scores, contrasts):
    fig,(a,b) = figure("2023 Y    /    Used sailboats",
        "Pricing a boat model absent from the training set",
        "Each variant carries equal weight in the error comparison. Regional contrasts use only matched variants and build years.",
        "Source  COMAP 2023 Y workbook   •   December 2020 asking prices   •   Bars on the right are unadjusted 95% bootstrap intervals.",
        widths=(1,.96), gap=.56)
    a.set_title("Mean absolute error by variant",loc="left",pad=17)
    horizontal(a,["Hull median","Size + age","Ridge + make","Random forest"],
               [scores[m]["variant_macro_mae_usd"]/1000 for m in MODELS],
               [MUTED,BLUE,TEAL,BLUE],lambda x:f"{x:.1f}")
    a.set_xlabel("Thousands of USD    /    lower is better", labelpad=9)
    b.set_title("Matched differences vs. Europe",loc="left",pad=17)
    labels = []
    b.axvline(0,color=MUTED,ls="--",lw=1.2)
    for i,item in enumerate(contrasts):
        value = item["median_log_ratio_as_pct"]
        l,h = item["percentile_ci95_pct"]
        color = TEAL if i<2 else AMBER
        b.plot([l,h],[i,i],lw=2.5,color=color)
        b.scatter([value],[i],s=62,c=color,edgecolor="white",zorder=3)
        hull = "Mono" if i<2 else "Cat"
        place = "US" if i%2==0 else "Caribbean"
        labels.append(f"{hull}  /  {place}\nn = {item['matched_variants']}")
    b.set_yticks(range(4),labels)
    b.set_ylim(3.55,-.55)
    b.set_xlabel("Median relative price difference (%)",labelpad=9)
    return fig


def main():
    df,audit = read_data()
    oof,scores = heldout(df,MODELS)
    dedup = df[~df.duplicate]
    _,sensitivity = heldout(dedup,["ridge"])
    contrasts = comparisons(df)
    interval_report,bands = intervals(df)
    variants = oof[["key","hull","fold","price","ridge"]].copy()
    variants["abs_error"] = (variants.price-variants.ridge).abs()
    variants["abs_pct"] = 100*variants.abs_error/variants.price
    variants["covered"] = bands.covered
    variants["width"] = bands.width
    by_variant = variants.groupby(["key","hull","fold"]).agg(
        n=("price","size"), ridge_mae_usd=("abs_error","mean"), median_ape_pct=("abs_pct","median"),
        interval_all_covered=("covered","all"), median_interval_width_usd=("width","median"))
    assert len(by_variant) == audit["variants"] and by_variant.n.sum() == len(df)
    by_variant.to_csv(HERE/"by_variant.csv",encoding="utf-8-sig",float_format="%.4f")
    save(HERE,[SOURCE],{"seed":SEED, "audit":audit,"variant_holdout":scores,
                        "deduplicated_ridge":sensitivity["ridge"],"market_holdout":market_transfer(df),
                        "interval_calibration":interval_report,"matched_comparisons":contrasts},
         chart(scores,contrasts))


if __name__ == "__main__":
    main()
