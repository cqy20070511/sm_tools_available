"""Transparent descriptive statistics. No fitting, automatic imputation or outlier removal."""
from functools import lru_cache
import math
import re

import numpy as np
import pandas as pd
from scipy.stats import t

from ._read import NA_TOKENS


@lru_cache(maxsize=8192)
def _t95(n):
    return float(t.ppf(.975, n-1))


def _num(value):
    if value is None or not math.isfinite(float(value)):
        return None
    return float(value)


def _summary(values):
    x = np.asarray(values,dtype=float)
    x = x[np.isfinite(x)]
    n = len(x)
    out = dict(n=n, zeros=int((x==0).sum()), mean=None, sd=None, minimum=None, q1=None,
               median=None, q3=None, maximum=None, ci95_low=None, ci95_high=None)
    if not n:
        return out
    q1, median, q3 = np.quantile(x,[.25,.50,.75])
    mean = float(x.mean())
    out.update(mean=mean,minimum=float(x.min()),q1=float(q1),median=float(median),q3=float(q3),maximum=float(x.max()))
    if n > 1:
        out["sd"] = float(np.std(x,ddof=1))
        half = _t95(n)*out["sd"]/math.sqrt(n)
        out.update(ci95_low=mean-half, ci95_high=mean+half)
    return out


def profile(frame, selected, notes):
    """Inspect all columns. Preserve data as strings and build a separate numeric view."""
    missing = frame.apply(lambda c:c.str.casefold().isin(NA_TOKENS))
    stats, numbers, flagged = [], {}, []
    invalid_by_col, outliers = {}, {}
    for key in frame:
        vals = frame[key].mask(missing[key])
        count = int(vals.count())
        part = {"column":key,"kind":"text" if count else "empty","nonmissing":count,
                "missing":int(missing[key].sum()), "unique":int(vals.nunique()),
                "invalid_numeric":None,"outliers":None,"lower_fence":None,"upper_fence":None}
        pct = vals.str.endswith(("%","％"), na=False)
        clean = vals.str.replace("−","-",regex=False).str.replace(r"[%％]$","",regex=True)
        grouped = clean.str.fullmatch(r"[+-]?\d{1,3}(,\d{3})+(\.\d+)?",na=False)
        if grouped.any():
            clean = clean.mask(grouped, clean.str.replace(",","",regex=False))
        x = pd.to_numeric(clean,errors="coerce").astype("float64")
        x = x.where(np.isfinite(x) & (x.abs()<=1e100))
        n = int(x.count())
        is_number = key in selected or (n>0 and n >= .8*count)
        if not is_number:
            stats.append(part)
            continue
        has_codes = vals.str.fullmatch(r"(?:0[0-9]+|[+-]?[0-9]{16,})",na=False).any()
        if has_codes and key not in selected:
            notes.append(f"{key} 含前导零或超长整数，按可能的编号保留为文本。")
            stats.append(part)
            continue
        if has_codes and key in selected:
            notes.append(f"{key} 含前导零或超长整数。请排除编号并核对浮点精度。")
        if pct.any() and (x.notna() & ~pct).any():
            if key in selected:
                raise ValueError(f"{key} 同时出现百分数标记和无标记数字。请先统一口径。")
            notes.append(f"{key} 中的百分数和裸数字混用，已保留为文本。")
            stats.append(part)
            continue
        if pct.any():
            x=x/100
            notes.append(f"{key} 的百分数已换算为比例，例如 15% 记为 0.15。")
        if not n and count and key in selected:
            raise ValueError(f"{key} 未能识别出有效数值，请核对所选列、单位和编码。")
        if grouped.any():
            notes.append(f"{key} 中规范的英文千分位逗号已按分隔符解析。")
        if key in selected and not n:
            notes.append(f"{key} 整列缺失，未给出数值估计。")
        invalid = ~missing[key] & x.isna()
        if invalid.any():
            invalid_by_col[key] = int(invalid.sum())
        summary = _summary(x)
        part.update(kind="proportion" if pct.any() else "numeric",invalid_numeric=count-n,**summary)
        lower, upper = None,None
        if n >= 4:
            spread = summary["q3"]-summary["q1"]
            lower,upper = summary["q1"]-1.5*spread,summary["q3"]+1.5*spread
            mask = (x < lower) | (x > upper)
            part.update(lower_fence=lower,upper_fence=upper,outliers=int(mask.sum()))
            if mask.any():
                outliers[key] = int(mask.sum())
        else:
            mask = pd.Series(False,index=frame.index)
        for labels, why in ((invalid,"invalid_number"), (mask,"outside_1.5_IQR")):
            for i in labels[labels].index[:5000]:
                flagged.append({"source_row":int(i),"column":key,"flag":why,
                                "input":frame.at[i,key],"numeric_value":_num(x.at[i])})
        numbers[key] = x
        stats.append(part)
    if invalid_by_col:
        notes.append(f"{sum(invalid_by_col.values())} 个非空值无法解析为有限数值或数量级过大，统计时单列排除。")
    if outliers:
        notes.append(f"{sum(outliers.values())} 个数值落在各列四分位边界之外。均保留，详查 flags.csv。")
    if any(k>5000 for k in [*invalid_by_col.values(),*outliers.values()]):
        notes.append("flags.csv 中每列每种异常至多列出前 5,000 个，统计计数仍覆盖全部。")
    return missing, stats, numbers, flagged


def summarize_groups(groups, targets, numbers):
    if groups is None or not targets:
        return []
    if groups.nunique()>1000 or groups.nunique()*len(targets)>5000:
        raise ValueError("分组组合过多。请指定目标列并把组数控制在 1,000 以内。")
    result = []
    for name, rows in groups.groupby(groups,sort=False):
        for k in targets:
            summary = _summary(numbers[k].loc[rows.index])
            result.append(dict(group=str(name),column=k,rows=len(rows),
                               unavailable=len(rows)-summary["n"],**summary))
    return result


def _metric(yhat, y):
    estimate = np.asarray(yhat,dtype=float)
    truth = np.asarray(y,dtype=float)
    n = len(truth)
    result = dict(n=n,mae=None,rmse=None,bias_actual_minus_predicted=None,median_ae=None,
                  r2=None,mape_pct=None,mape_n=0,zero_actuals=int((truth==0).sum()))
    if not n:
        return result
    err = truth-estimate
    absolute = np.abs(err)
    ss = float(((truth-truth.mean())**2).sum())
    m = truth!=0
    with np.errstate(over="ignore", invalid="ignore"):
        result.update(mae=float(absolute.mean()),rmse=float(np.sqrt(np.mean(err**2))),
                      bias_actual_minus_predicted=float(err.mean()),median_ae=float(np.median(absolute)),
                      r2=_num(1-np.sum(err**2)/ss) if ss and n>1 and np.ptp(truth)>0 else None,
                      mape_pct=_num(100*np.mean(absolute[m]/np.abs(truth[m]))) if m.any() else None,
                      mape_n=int(m.sum()))
    return result


def _compare(frame):
    valid = frame["paired"]
    data = frame[valid]
    score = dict(rows=len(frame),excluded=len(frame)-len(data),model=_metric(data.predicted,data.actual))
    if "baseline" in data:
        base = _metric(data.baseline,data.actual)
        diff = data.baseline_abs_error-data.abs_error
        gain = _summary(diff)
        pct = _num(100*gain["mean"]/base["mae"]) if base["mae"] else None
        # Treat rounding differences on the scale of the inputs as ties.
        tolerance = np.finfo(float).eps * 4 * data[["actual","predicted","baseline"]].abs().max(axis=1)
        score.update(baseline=base,improvement=dict(delta_mae=gain["mean"],pct=pct,ci95_low=gain["ci95_low"],
                      ci95_high=gain["ci95_high"],wins=int((diff>tolerance).sum()),
                      ties=int((diff.abs()<=tolerance).sum()),losses=int((diff < -tolerance).sum())))
    return score


def _flat_metric(score, field, value):
    out={"scope":field,"slice":str(value),"rows":score["rows"],"excluded":score["excluded"]}
    for k in ("model","baseline","improvement"):
        out.update({k+"_"+name:val for name,val in score.get(k,{}).items()})
    return out


def evaluate(a,p,b,groups,times,split,notes):
    rows = pd.DataFrame({"actual":a,"predicted":p})
    rows["residual"]=a-p
    rows["abs_error"]=rows["residual"].abs()
    rows["squared_error"]=rows["residual"]**2
    if b is not None:
        rows["baseline"]=b
        rows["baseline_residual"]=a-b
        rows["baseline_abs_error"]=(a-b).abs()
        rows["absolute_error_reduction"]=rows.baseline_abs_error-rows.abs_error
    roles=["actual","predicted"] + (["baseline"] if b is not None else [])
    rows["paired"]=rows[roles].notna().all(axis=1)
    rows["unavailable"] = ""
    for name in roles:
        mask = rows[name].isna()
        rows.loc[mask, "unavailable"] = rows.loc[mask, "unavailable"] + name + " "
    rows["unavailable"] = rows["unavailable"].str.strip()
    score = _compare(rows)
    exports = [_flat_metric(score,"overall","all")]
    for k, seq in (("group",groups),("time",times),("split",split)):
        if seq is None:
            continue
        rows[k]=seq
        if k=="split" and seq.nunique()>40:
            notes.append("拆分标签超过 40 个，请核对是否确为训练与测试分区。")
            continue
        for name, part in rows.groupby(k,sort=(k=="time"),dropna=True):
            exports.append(_flat_metric(_compare(part),k,name))
    m=score["model"]
    if not m["n"]:
        notes.append("所选指标没有完整配对行，不能据此比较误差。")
    else:
        if m["zero_actuals"]:
            notes.append("真实值为零的行保留在 MAE、RMSE 里。计算 MAPE 时跳过并单列分母。")
        if m["r2"] is None:
            notes.append("样本不足、真实值恒定或精度不足，R² 无法定义。")
        if m["mae"] == 0:
            notes.append("模型在全部有效行上与真实值完全一致。请核查列映射、信息泄漏及回测生成过程。")
        if b is not None and score["baseline"]["mae"]==0:
            notes.append("基线 MAE 为零，不能报告百分比改善。")
        if b is not None and (p[rows.paired]==b[rows.paired]).all():
            notes.append("所选模型与基线在配对行上完全相同，请核对输入。")
        if m["n"]<10:
            notes.append("有效配对不足 10 行，误差估计对个别观测敏感。")
    if score["excluded"]:
        notes.append(f"比较指标统一排除 {score['excluded']} 行不完整记录，详见 residuals.csv。")
    return score, rows, exports


def time_checks(raw_time, missing, groups, split, notes):
    """Inspect monotonicity within the chosen group and partition distinct times without splitting ties."""
    vals=raw_time.mask(missing)
    numeric=pd.to_numeric(vals,errors="coerce")
    if numeric.notna().any() and numeric.notna().sum() >= .5*vals.notna().sum():
        parsed=numeric.where(np.isfinite(numeric))
        if (parsed.abs() > 2**53 - 1).any():
            raise ValueError("时间戳数值超出可精确识别的范围，请换算为 ISO 日期或相对时间。")
        kind="number"
        stamp=lambda z: str(int(z)) if float(z).is_integer() else str(float(z))
    else:
        patterns=vals.str.fullmatch(r"\d{1,2}:\d{2}(:\d{2}(\.\d+)?)?",na=False)
        if bool(patterns.sum()) and patterns.sum()==vals.notna().sum():
            vals="1970-01-01 "+vals
            kind="time_of_day"
        else:
            kind="datetime"
        parsed=pd.to_datetime(vals,format="mixed",errors="coerce",dayfirst=False,utc=True)
        stamp=lambda z: z.isoformat()
    if not parsed.notna().any():
        raise ValueError("时间列无法识别。请使用 ISO 日期、时刻或统一的数字时间轴。")
    if kind=="datetime" and vals.str.match(r"^\d{1,2}[-/]\d{1,2}[-/]\d{2,4}",na=False).any():
        notes.append("非 ISO 日期存在月日顺序歧义，解析默认月在日前。请先统一为 YYYY-MM-DD。")
    valid=parsed.dropna()
    unique=valid.drop_duplicates().sort_values()
    blocks=pd.Series(index=raw_time.index,dtype="object")
    slices=[]
    for n, indices in enumerate(np.array_split(np.arange(len(unique)),min(4,len(unique))),1):
        lo,hi=unique.iloc[indices[0]],unique.iloc[indices[-1]]
        mask=parsed.between(lo,hi)
        label=f"T{n}"
        blocks.loc[mask]=label
        slices.append(dict(slice=label,start=stamp(lo),end=stamp(hi),rows=int(mask.sum())))
    cohorts=groups if groups is not None else pd.Series("ALL",index=raw_time.index)
    records=[]
    for name, sub in valid.groupby(cohorts,sort=False):
        flips=int((sub < sub.shift()).sum())
        dup=int(sub.duplicated().sum())
        records.append(dict(group=str(name),n=len(sub),unique=int(sub.nunique()),reversals=flips,
                            repeats=dup,start=stamp(sub.min()),end=stamp(sub.max())))
    checks=dict(kind=kind,distinct=len(unique),missing=int(missing.sum()),invalid=int((parsed.isna()&~missing).sum()),
                start=stamp(unique.iloc[0]),end=stamp(unique.iloc[-1]),
                reversals=sum(r["reversals"] for r in records),repeats=sum(r["repeats"] for r in records),
                slices=slices,split_order_overlap=None)
    if checks["reversals"] or checks["repeats"]:
        notes.append("输入在组内存在逆序或重复时点。请核实组键与粒度，时间窗口按排序后的唯一时点划分。")
    if checks["missing"] or checks["invalid"]:
        notes.append("时间缺失或无效的行仅从时间窗口分析排除，其他统计仍按各自可用行计算。")
    if split is not None:
        low=split.str.lower()
        train=parsed[low.isin(["train","training","训练","训练集"])].dropna()
        test=parsed[low.isin(["test","testing","holdout","validation","val","测试","验证","测试集","验证集"])].dropna()
        if len(train) and len(test):
            checks["last_train"]=stamp(train.max())
            checks["first_eval"]=stamp(test.min())
            checks["split_order_overlap"]=bool(train.max()>=test.min())
            if checks["split_order_overlap"]:
                notes.append("全局训练最晚时间不早于验证或测试最早时间。若声称时间外推，请排查未来信息泄漏。")
        else:
            notes.append("未同时识别到有时间的训练和验证或测试记录，无法核对训练与评估的时间顺序。")
    return checks, blocks, records


def leakage(frame, roles, numbers, notes):
    selected=set(v for k,v in roles.items() if v and k!="unit")
    observed=roles["actual"] or roles["target"]
    suspect=[]
    for k in frame:
        if k in selected:
            continue
        if re.search(r"(future|next_|_lead|ground.?truth|residual|after_|post_|未来|事后|真值|残差)",k,re.I):
            suspect.append(k)
        elif observed and k in numbers:
            a=numbers[observed]
            b=numbers[k]
            mask=a.notna() & b.notna()
            if mask.sum()>=4 and (a[mask]==b[mask]).all() and a[mask].nunique()>1:
                suspect.append(k)
    if suspect:
        notes.append("若下列列名属于模型输入，请检查是否提前使用了结果信息或目标副本："+"、".join(suspect[:8])+"。")
    return suspect
