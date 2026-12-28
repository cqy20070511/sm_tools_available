"""Upgrade only unchanged generated reports. Original reports are retained as evidence.md."""
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from app.server import OUTPUT,file_item,ai_markdown,save
from app.problem import markdown
from app.narrative import guide_for,markdown as render
def update():
    for path in OUTPUT.glob('*-problem-*/entry.json'):
        folder=path.parent
        entry=json.loads(path.read_text(encoding='utf8'))
        data=json.loads((folder/'work.json').read_text(encoding='utf8'))['data']
        guide=guide_for(data.get('key'))
        if not guide:continue
        report=folder/'analysis.md'
        back=folder/'evidence.md'
        old=markdown(data)
        if data.get('ai'):old+='\n## 本地模型分析建议 · 需核对\n\n'+ai_markdown(data['ai'])
        if back.exists() or report.read_text('utf8').strip()!=old.strip():continue
        new=render({**data,'guide':guide})
        back.write_bytes(report.read_bytes())
        report.write_text(new,encoding='utf8')
        entry['files']=[file_item(p) for p in sorted(folder.glob('*')) if p.is_file() and p.name!='entry.json']
        save(path,entry)
        print(folder.name)
if __name__=='__main__':update()
