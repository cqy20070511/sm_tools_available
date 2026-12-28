"""Offline, descriptive draft comparison. Uses no network or third-party model."""
from __future__ import annotations
import json
import math
import re
import statistics
from pathlib import Path

BASE=Path(__file__).resolve().parent
SECTIONS={
    "summary":"摘要", "introduction":"研究问题", "assumptions":"假设",
    "notation":"符号", "model":"模型", "validation":"模型验证", "sensitivity":"敏感性",
    "limitations":"局限与优缺点", "conclusion":"结论", "references":"参考文献",
    "appendix":"附录", "memo":"备忘录或信件", "ai_report":"AI 使用报告",
}
NUMBERS={"summary_words":"首页摘要英文词数（估）", "figures":"编号图（估）",
         "tables":"编号表（估）", "pages":"PDF 总页数（含附加页）"}
ACTIONS={
    "summary":"让队友只读第一页，试着复述各问的数值结论、主要假设与行动建议。复述失败的地方优先改写。",
    "model":"从任务动词倒推需要预测、选择或解释的量，逐问列明输入、模型输出和验收办法。",
    "assumptions":"为影响结论的每条假设写出依据、失效条件和放宽后需要重新计算的结果。",
    "notation":"核对同一符号是否跨小问改义，参数表应能追溯定义、单位、数据来源和允许范围。",
    "validation":"给主要模型配一个可复核的基线和一种反证测试。先写失败标准，再展示真实的比较结果。",
    "sensitivity":"挑出最可能改变建议的参数，说明扰动范围来源，并报告决策反转的阈值或始终未反转的区间。",
    "limitations":"指出最影响决策的一种误差，说明它会把结果往哪个方向推，以及哪些情景需要重新校准。",
    "references":"交叉检查每个外部数字、公式和图表的出处，删除正文没有使用的文献。",
    "introduction":"用几句话明确决策者、目标、数据边界和各小问的交付物。",
    "conclusion":"逐问核对最后的建议是否有正文中的数值和适用边界支撑，摘要中的数字是否与之吻合。",
}
PER_PROBLEM={
    "A":"检查方程的量纲与极限行为，挑一个可测量量验证参数，把机理解释和数值误差分开。",
    "B":"用小规模手算或穷举核对可行性，再把算法同简单启发式方案放到相同预算下比较。",
    "C":"说明训练和验证的划分单位，排查同人、同队或未来信息泄漏，给预测区间配覆盖率。",
    "D":"把网络或运筹变量映射回真实操作成本，比较一条边失效或一个资源收紧前后的方案。",
    "E":"画出系统边界，分开呈现短期和长期影响，核对外部性、参数来源及不同情景下的结论。",
    "F":"从备忘录里的建议反查模型证据，列出受益方、承受成本的一方、实施门槛与退出条件。",
}
AWARD_ORDER={"Outstanding Winner":3,"Finalist":2,"Meritorious Winner":1}
NOTE=("这是对自愿公开的历史英文稿做的描述性比较。标题识别会漏检，方法词命中不证明已使用。"
      "样本的页数含附录或 AI 报告，分布不能当作字数、图表数量、合规或获奖标准。")

def _all():
    return json.loads((BASE/"catalog.json").read_text(encoding="utf8"))

def _q(arr, alpha):
    n=(len(arr)-1)*alpha
    a,b=math.floor(n),math.ceil(n)
    return round(arr[a]+(arr[b]-arr[a])*(n-a),1)

def _valid(x):
    return isinstance(x,(int,float)) and not isinstance(x,bool) and math.isfinite(x) and x>=0

def search(query="", problem="", year=None, award="", local_only=False, limit=25):
    """Return verified catalog rows by keywords (AND), problem, year and award."""
    words=str(query).lower().split()
    p=problem.strip().upper()
    subset=[]
    for it in _all():
        if (p and p!=it["problem"]) or (year and str(year)!=str(it["year"])):
            continue
        if award and award.upper() not in {it["award"][0],it["award"].upper()}:
            continue
        if local_only and not it["local_path"]:
            continue
        target=" ".join(str(it.get(k,"")) for k in ("id","year","team","problem","title",
                 "problem_title","institution","honor","topic_zh","tags","focus","author_url"))
        target+=" "+" ".join((it["features"] or {}).get("methods",[]))
        if all(w in target.lower() for w in words):
            subset.append(it)
    subset.sort(key=lambda it:(bool(it["features"]),it["year"],AWARD_ORDER.get(it["award"],0)),reverse=True)
    return subset[:max(0,int(limit))] if limit is not None else subset

def compare(features:dict, problem:str="", *, ids=None, limit=3):
    """Compare with analyzed author papers, optionally restricting to chosen IDs or team numbers."""
    p=str(problem or features.get("problem","")).strip().upper()
    tokens={str(t) for t in ids} if ids is not None else None
    draft_id=str(features.get("team",""))
    scope=f"{p} 题" if p else "跨题型"
    cohort=[]
    for row in _all():
        if not row.get("verified") or not row.get("features") or (draft_id and row["team"]==draft_id):
            continue
        if tokens is not None and row["id"] not in tokens and row["team"] not in tokens:
            continue
        if p and p!=row["problem"]:
            continue
        if tokens is None and row["year"]<2016:
            continue
        cohort.append(row)
    n=len(cohort)
    if n:
        years=[r["year"] for r in cohort]
        scope+=f" · {min(years)}–{max(years)} 年 · {n} 份公开英文稿"
    else:
        scope+=" · 未匹配到已分析的英文稿"
    info={"n":n,"scope":scope,"metrics":{},"sections":{},"suggestions":[],"examples":[],
          "note":NOTE,"sample_ids":[r["id"] for r in cohort]}
    if not n:
        info["suggestions"].append("当前筛选没有可比样本。可从官方论文入口选同类问题，或按建模任务选择其他年份的具体论文。")
        return info
    for key in NUMBERS:
        arr=sorted(it["features"][key] for it in cohort if _valid(it["features"].get(key)))
        if arr:
            value=features.get(key)
            info["metrics"][key]={"n":len(arr),"q1":_q(arr,.25),"median":statistics.median(arr),
                  "q3":_q(arr,.75),"value":value if _valid(value) else None}
    provided=isinstance(features.get('sections'),(list,tuple,set,dict))
    section_names=features.get('sections') or []
    if isinstance(section_names,dict):
        section_names=[k for k,v in section_names.items() if v]
    present=set(section_names) if provided else set()
    for key in SECTIONS:
        count=sum(key in it["features"]["sections"] for it in cohort)
        info["sections"][key]={"count":count,"rate":round(count/n,4),"present":key in present}
    info["sections_checked"]=provided
    missing=[]
    if provided:
        for key in ACTIONS:
            seen=info["sections"][key]
            if not seen["present"] and (seen["rate"]>=.55 or key in ("validation","sensitivity")):
                missing.append(key)
    summary=info["metrics"].get("summary_words",{})
    if summary.get("value") and summary["n"]>=4:
        if summary["value"]<summary["q1"]*.65:
            info["suggestions"].append("摘要短于大多数样本，先核实是否提取完整。若提取无误，逐问检查有没有遗漏带单位的结果、验证方式及建议。")
        elif summary["value"]>summary["q3"]*1.25:
            info["suggestions"].append("摘要较长，检查是否把公式推导和算法背景挤进首页，给最重要的数值结论留出位置。")
    for key in missing[:4]:
        info["suggestions"].append(f"核对{SECTIONS[key]}。"+ACTIONS[key])
    if p in PER_PROBLEM:
        info["suggestions"].append(PER_PROBLEM[p])
    if not info["suggestions"]:
        info["suggestions"].append("选取一条关键结论，从原始数据和代码追溯到图表、摘要与最终建议，看各处的单位、情景及区间是否一致。")
    methods={str(k).casefold() for k in features.get("methods") or []}
    def rank(it):
        hit=[k for k in it["features"]["methods"] if k.casefold() in methods]
        pages=it["features"]["section_pages"]
        inspect=[k for k in missing if pages.get(k)]
        return (min(len(hit),3),min(len(inspect),3),AWARD_ORDER.get(it["award"],0),it["year"])
    ranked=sorted(cohort,key=rank,reverse=True)
    chosen=[]
    # Prefer different problems/years so one cohort does not crowd out all others.
    for keep_distinct in (True,False):
        for row in ranked:
            if len(chosen)>=limit:
                break
            if row in chosen:
                continue
            if keep_distinct and any((row['year'],row['problem'])==(v['year'],v['problem']) for v in chosen):
                continue
            chosen.append(row)
    for row in chosen:
        why=[]
        hit=[k for k in row["features"]["methods"] if k.casefold() in methods]
        if hit:
            why.append("同类方法词命中 "+"、".join(hit[:2]))
        pages=row["features"]["section_pages"]
        for key in missing:
            if pages.get(key):
                why.append(f"从 PDF 第 {pages[key]} 页核对{SECTIONS[key]}")
                break
        if row.get('focus'):
            why.append(row['focus'])
        sample={k:row.get(k,"") for k in ("id","year","problem","team","title","problem_title","award","local_path","source_url","pdf_url","author_url")}
        sample["why"]="。".join(w.rstrip("。") for w in why)+"。" if why else "核对任务表述、模型输出与建议之间的逻辑。"
        info["examples"].append(sample)
    return info

def compare_markdown(info:dict):
    lines=["### 历年论文对照","",info["scope"],"",info["note"],""]
    if info.get("metrics"):
        lines+=["| 指标 | 草稿 | 参考中位数 | 中间 50% | 有效样本 |","|---|---:|---:|---:|---:|"]
        for k,v in info["metrics"].items():
            draft="—" if v["value"] is None else str(v["value"])
            lines.append(f"| {NUMBERS[k]} | {draft} | {v['median']:g} | {v['q1']:g}–{v['q3']:g} | {v['n']} |")
        lines.append("")
    if info.get("sections_checked"):
        review=[f"{SECTIONS[k]}（{v['count']}/{info['n']}）" for k,v in info["sections"].items()
                if k in ACTIONS and not v["present"] and v["count"]]
        if review:
            lines+=["草稿未识别出以下标题，括号中为参考稿命中数。请先在正文中人工核对。","","、".join(review),""]
    lines+=["- "+s for s in info["suggestions"]]
    if info.get("examples"):
        lines+=["","#### 建议对读",""]
        for s in info["examples"]:
            label=f"{s['year']} {s['problem']} · {s['team']} · {s['award']}"
            link=s["pdf_url"] or s["author_url"] or s["source_url"]
            lines.append(f"- [{label}]({link})　{s['why']} [官方赛果]({s['source_url']})")
    return "\n".join(lines)+"\n"

