"""Search packaged method cards with AND semantics. Python 3.9+."""
from pathlib import Path
import json,sys
rows=json.loads((Path(__file__).resolve().parents[1]/'references/methods.json').read_text('utf8'))
terms=[s.casefold() for s in sys.argv[1:]]
hits=[x for x in rows if all(t in str(x).casefold() for t in terms)]
if not hits:sys.exit('未命中，请减少关键词或按方法 ID 检索。')
for x in hits:
    print(x['id'],x['title'])
    if terms:
        for h,k in [('输入','inputs'),('前提','assumptions'),('基线','baseline'),('陷阱','pitfalls'),('验证','validation')]:
            print(' ',h,x[k])
