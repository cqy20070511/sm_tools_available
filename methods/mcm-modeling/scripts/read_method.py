"""Print the selected method only. Python 3.9+."""
from pathlib import Path
import json,sys
def read(path):
    data=json.loads(Path(path).read_text('utf-8-sig'))
    if not isinstance(data,dict) or any(not data.get(k) for k in ('id','title','inputs','validation')):
        raise ValueError('请选择算法材料的 record.json。')
    return {k:data[k] for k in 'id title inputs outputs assumptions principle theory steps baseline validation pitfalls sensitivity template function'.split() if k in data}
if __name__=='__main__':
    try: print(json.dumps(read(sys.argv[1]),ensure_ascii=False,indent=2))
    except (IndexError,OSError,ValueError) as err: sys.exit(str(err))
