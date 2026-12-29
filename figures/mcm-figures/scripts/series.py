"""Check keys and numeric plot values, without aggregating. UTF-8 CSV."""
import argparse,csv,math,sys
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('csv')
p.add_argument('--x',required=True)
p.add_argument('--y',required=True)
p.add_argument('--group')
a=p.parse_args()
seen=set()
bad=0
with open(a.csv,encoding='utf-8-sig',newline='') as f:
    reader=csv.DictReader(f)
    for k in filter(None,[a.x,a.y,a.group]):
        if k not in (reader.fieldnames or []):sys.exit('缺列 '+k)
    for i,row in enumerate(reader,2):
        key=tuple((row[k] or '').strip() for k in (a.group,a.x) if k)
        try: ok=math.isfinite(float(row[a.y]))
        except (ValueError,TypeError):ok=False
        if not ok or not all(key) or key in seen:
            print('记录',i,'数值有效',ok,'键完整',all(key),'重复键',key in seen)
            bad+=1
        seen.add(key)
print('唯一键',len(seen),'需核对记录',bad)
if not seen or bad:sys.exit(1)
