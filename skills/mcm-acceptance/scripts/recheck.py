"""Recompute named tests from UTF-8 long-form CSV or TSV. No submitted code is evaluated."""
import argparse
import csv
import json
from collections import defaultdict
from pathlib import Path
from math import fsum, isfinite, sqrt


def number(s):
    v = float(s.strip().removesuffix("%")) / (100 if s.strip().endswith("%") else 1)
    if not isfinite(v):
        raise ValueError("nonfinite input")
    return v


def read(path, required):
    with path.open("r", encoding="utf-8-sig",newline="") as f:
        reader = csv.reader(f, delimiter="\t" if path.suffix.lower()==".tsv" else ",", strict=True)
        head = [k.strip() for k in next(reader, [])]
        if not head or "" in head or len(head)!=len(set(head)) or set(required)-set(head):
            raise ValueError(f"Use unique columns, including {', '.join(required)}")
        rows = []
        prev = reader.line_num
        for cells in reader:
            line,prev = prev+1,reader.line_num
            if not cells:
                continue
            if len(cells)!=len(head):
                raise ValueError(f"line {line}: wrong number of columns")
            rows.append((line,dict(zip(head,(s.strip() for s in cells)))))
    if not rows:
        raise ValueError("No rows")
    return rows


def score(rows,task):
    def scores(actual, estimate):
        if task=="labels":
            return {"accuracy":sum(y==p for y,p in zip(actual,estimate))/len(actual)}
        y,p = list(map(number,actual)),list(map(number,estimate))
        err = [a-b for a,b in zip(y,p)]
        avg = fsum(y)/len(y)
        sst = fsum((v-avg)**2 for v in y)
        sse = fsum(v*v for v in err)
        return {"mae":fsum(map(abs,err))/len(y),"rmse":sqrt(sse/len(y)),
                "bias_actual_minus_predicted":fsum(err)/len(y),"r2":1-sse/sst if sst else None}
    if any(not r["y_true"] or not r["y_pred"] or "baseline" in r and not r["baseline"] for _,r in rows):
        raise ValueError("Unpaired data. Report excluded records before recomputing the common sample.")
    truth=[r["y_true"] for _,r in rows]
    out={"model":scores(truth,[r["y_pred"] for _,r in rows])}
    if "baseline" in rows[0][1]:
        out["baseline"]=scores(truth,[r["baseline"] for _,r in rows])
    return out


def partition_ids(rows):
    """Check the original partition labels independently of the scoring subset."""
    fields=rows[0][1]
    column=next((k for k in ("id","sample_id","record_id") if k in fields),None)
    if not column or "split" not in fields:
        return {"status":"unavailable","reason":"Provide id and split to compare sample identifiers."}
    labels={
        "train":{"train","training","训练","训练集"},
        "test":{"test","testing","holdout","测试","测试集","留出集"},
        "valid":{"val","valid","validation","dev","验证","验证集"},
    }
    groups={name:{} for name in labels}
    skipped=0
    for line,row in rows:
        kind=next((k for k,v in labels.items() if row["split"].casefold() in v),None)
        key=row[column]
        if not kind or not key or key.casefold() in ("na","nan","null","none","n/a"):
            skipped+=1
            continue
        groups[kind].setdefault(key,line)
    pairs=[]
    for a,b in (("train","test"),("train","valid"),("valid","test")):
        if not groups[a] or not groups[b]:
            continue
        shared=sorted(groups[a].keys() & groups[b].keys())
        pairs.append({"partitions":[a,b],"overlap_count":len(shared),
                      "examples":[{"id":k,"lines":[groups[a][k],groups[b][k]]} for k in shared[:10]]})
    return {"status":"checked" if pairs else "unavailable","column":column,
            "ignored_rows":skipped,"unique_ids":{k:len(v) for k,v in groups.items()},"pairs":pairs}


def run(args):
    fields={
        "prediction":["y_true","y_pred"],"labels":["y_true","y_pred"],
        "constraints":["case","constraint","lhs","op","rhs"],
        "topsis":["d_plus","d_minus","closeness"],
        "markov":["from_state","to_state","probability"],
        "history":["seed","iteration","direction","best_so_far"]
    }
    task=args.task
    full=read(args.input,fields[task])
    has_split="split" in full[0][1]
    if args.split and not has_split:
        raise ValueError("Requested split column is absent")
    if has_split and len({r["split"] for _,r in full})>1 and not args.split:
        raise ValueError("Multiple partitions; select one using --split")
    data=[(n,r) for n,r in full if not args.split or r["split"]==args.split]
    if not data:
        raise ValueError("No rows in requested partition")
    out={"input":args.input.name,"task":task,"total":len(full),"used":len(data),
         "partition":data[0][1].get("split") or "undeclared","abs_tol":args.atol,"issues":[]}
    issues=out["issues"]
    if task in ("prediction","labels"):
        check=out["partition_ids"]=partition_ids(full)
        warnings=out["warnings"]=[]
        if any(pair["overlap_count"] for pair in check.get("pairs",[])):
            warnings.append("分区间存在重复 ID。请核对对象、时间、预测窗口和分组规则。"
                            "同一对象的历史与未来记录可能合理共用编号，仅凭 ID 重合无法确认泄漏。"
                            "本次按指定分区复算，未自动删行。")
        if check["status"]=="unavailable" or check.get("ignored_rows"):
            warnings.append("编号或可识别的分区信息不完整，无法据此确认训练与测试独立。")
        scores=score(data,task)
        out.update(scores)
        for claim in args.claim:
            name,sep,raw=claim.partition("=")
            key=name.lower()
            if not sep or key not in scores["model"]:
                raise ValueError("Use a model metric such as --claim rmse=0.2")
            actual=scores["model"][key]
            reported=number(raw)
            if actual is None or abs(actual-reported)>args.atol:
                issues.append({"metric":key,"reported":reported,"recomputed":actual})
        return out
    if args.claim:
        raise ValueError("--claim applies only to prediction or labels")
    groups=defaultdict(list)
    for n,r in data:
        if any(not r[k] for k in fields[task]):
            raise ValueError(f"line {n}: missing required field")
        if task=="constraints":
            d=number(r["lhs"])-number(r["rhs"])
            if r["op"] not in ("<=",">=","="):
                raise ValueError(f"line {n}: use <=, >= or =")
            violation={"<=":max(0,d),">=":max(0,-d),"=":abs(d)}[r["op"]]
            if violation>args.atol:
                issues.append({"line":n,"case":r["case"],"constraint":r["constraint"],"violation":violation})
        elif task=="topsis":
            p,m,c=map(number,[r["d_plus"],r["d_minus"],r["closeness"]])
            scale=max(p,m)
            val=(m/scale)/(p/scale+m/scale) if min(p,m)>=0 and scale>0 else None
            if val is None or not 0<=c<=1 or abs(c-val)>args.atol:
                issues.append({"line":n,"reported":c,"recomputed":val})
        elif task=="markov":
            groups[(r.get("matrix_id",""),r["from_state"])].append((n,r["to_state"],number(r["probability"])))
        elif task=="history":
            it=int(r["iteration"])
            direction=r["direction"].lower()
            if direction not in ("min","max") or it<0:
                raise ValueError(f"line {n}: expected min/max and nonnegative integer iteration")
            groups[(r.get("run_id",""),r["seed"])].append((it,n,direction,number(r["best_so_far"])))
    for group,items in groups.items():
        if task=="markov":
            total=fsum(x[2] for x in items)
            if (abs(total-1)>args.atol or any(not 0<=x[2]<=1 for x in items)
                    or len({x[1] for x in items})!=len(items)):
                issues.append({"matrix_origin":group,"lines":[x[0] for x in items],"sum":total,
                               "check":"range, duplicate destinations and row sum"})
        else:
            items.sort()
            if len(items)<2 or len({x[2] for x in items})!=1 or len({x[0] for x in items})!=len(items):
                issues.append({"run_seed":group,"lines":[x[1] for x in items],
                               "check":"need two or more unique iterations and a consistent direction"})
                continue
            for a,b in zip(items,items[1:]):
                if (b[3]-a[3])*(1 if a[2]=="min" else -1)>args.atol:
                    issues.append({"run_seed":group,"lines":[a[1],b[1]],"direction":a[2],"before":a[3],"after":b[3]})
    if groups:
        out["groups"]=len(groups)
    return out


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("task",choices="prediction labels constraints topsis markov history".split())
    p.add_argument("input",type=Path)
    p.add_argument("--split")
    p.add_argument("--atol",type=float,default=1e-6)
    p.add_argument("--claim",action="append",default=[])
    p.add_argument("--out",type=Path)
    a=p.parse_args()
    if not isfinite(a.atol) or a.atol<0:
        p.error("Supply a nonnegative finite absolute tolerance")
    try:
        result=run(a)
        content=json.dumps(result,indent=2,ensure_ascii=False,allow_nan=False)
        if a.out:
            with a.out.open("x",encoding="utf-8") as f:
                f.write(content+"\n")
        else:
            print(content)
        return int(bool(result["issues"]))
    except (OSError,ValueError,OverflowError,csv.Error) as exc:
        p.error(str(exc))


if __name__=="__main__":
    raise SystemExit(main())
