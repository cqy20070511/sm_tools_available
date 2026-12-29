"""Check completeness of a UTF-8 CSV without echoing private dialogue."""
import csv,sys
cols='id date tool version purpose query output adopted verification location reference'.split()
with open(sys.argv[1],encoding='utf-8-sig',newline='') as f:
    r=csv.DictReader(f)
    if set(cols)-set(r.fieldnames or []):sys.exit('请按 assets/log.csv 补齐表头')
    seen=set()
    gaps=0
    for n,row in enumerate(r,2):
        key=(row['id'] or '').strip()
        missing=[k for k in cols if (row[k] or '').strip().lower() in {'','?','unknown','待补','待核','tbd'}]
        if key in seen:missing.append('duplicate id')
        if missing:
            print(n,', '.join(missing))
            gaps+=1
        seen.add(key)
print('唯一记录号',len(seen),'待查行',gaps)
if gaps or not seen:sys.exit(1)
