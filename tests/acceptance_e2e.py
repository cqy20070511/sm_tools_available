"""Run against an already started workbench. Requires Playwright/Edge and the project's requirements."""
import json,sys,tempfile,zipfile
from pathlib import Path

import docx,openpyxl
from reportlab.pdfgen.canvas import Canvas
sys.path.insert(0,'library/tmp/kit-browser')
from playwright.sync_api import sync_playwright

def verify(browser,port,root):
    p=browser.new_page(accept_downloads=True,viewport={'width':1260,'height':880})
    p.set_default_timeout(6000)
    errs=[]
    posts=[]
    p.on('pageerror',lambda e:errs.append(str(e)))
    p.on('request',lambda r:posts.append(r.url) if r.method=='POST' else None)
    p.on('dialog',lambda d:d.accept())
    for key,title in [('topsis','TOPSIS 贴近度'),('markov','转移概率行和'),('pso','历史最优单调性')]:
        p.goto(f'http://127.0.0.1:{port}/#acceptance/{key}')
        p.wait_for_function("k=>document.querySelector('#acMethod')?.value===k",arg=key)
        p.click('.ac-schema summary')
        with p.expect_download() as dl:p.click('[data-act=acExample]')
        data=Path(dl.value.path()).read_bytes()
        p.set_input_files('#acFiles',dict(name=key+'.csv',mimeType='text/csv',buffer=data))
        p.click('[data-act=acScan]')
        p.wait_for_selector('.ac-calc')
        assert title+'已核对' in p.inner_text('#ac-results')
        with p.expect_download() as dl:p.click('[data-act=acZip]')
        with zipfile.ZipFile(dl.value.path()) as z:
            assert data.decode('utf-8-sig').splitlines()[0] in z.read('SKILL.md').decode()
        p.click('[data-act=acClear]')
    p.goto(f'http://127.0.0.1:{port}/#acceptance/entropy')
    p.wait_for_function("document.querySelector('#acMethod')?.value==='entropy'")
    assert p.locator('#acMethod').input_value()=='entropy'
    p.goto(f'http://127.0.0.1:{port}/#kit')
    p.fill('#kit-goal','验证预测性能')
    p.fill('#kit-checks','与朴素预测比较')
    p.goto(f'http://127.0.0.1:{port}/#acceptance/entropy')
    p.fill('#acNote','原有记录')
    p.click('[data-act=acBrief]')
    p.click('[data-act=acBriefAdd]')
    for s in ('原有记录','验证预测性能','与朴素预测比较'):
        assert s in p.input_value('#acNote')
    p.evaluate("acceptance.addFiles([new File(['x,y\\n1,2'],'job.csv')])")
    assert 'job.csv' in p.locator('#acList').text_content()
    assert p.evaluate("""D.methods.filter(m=>acceptanceCore.scan([],m).filter(x=>x.where.startsWith(m.title+' · 专项')).length===3).length""")==85
    p.click('[data-act=acDemo]')
    p.wait_for_selector('.ac-calc')
    assert '1.632993' in p.inner_text('.ac-calc')
    assert 'RMSE 未对上' in p.inner_text('.ac-items')
    p.locator('.ac-item summary').first.click()
    p.locator('.ac-item[open] textarea').fill('修正编号，重新训练')
    p.locator('.ac-item[open] select').select_option('fix')
    p.locator('[data-act=acMark]:visible').first.click()
    assert '有待整改项' in p.inner_text('.ac-head')
    p.check('#acInclude')
    with p.expect_download() as dl:p.click('[data-act=acZip]')
    with zipfile.ZipFile(dl.value.path()) as z:
        assert 'SKILL.md' in z.namelist() and 'materials/01-demo.py' in z.namelist()
        assert '修正编号' in z.read('验收报告.md').decode()
        receipt=json.loads(z.read('receipt.json'))
        saved=json.loads(z.read('acceptance.json'))
    p.click('[data-act=acAttach]')
    assert p.evaluate('taskKit.uploads().length')==3
    assert p.evaluate("taskKit.summary().names.some(n=>n.includes('独立审查'))")
    p.reload()
    p.wait_for_selector('#acLoad',state='attached')
    def upload(x):
        p.set_input_files('#acLoad',dict(name='input.json',mimeType='application/json',buffer=json.dumps(x).encode()))
    upload(saved)
    p.wait_for_selector('.ac-calc')
    assert '有待整改项' in p.inner_text('.ac-head')
    receipt['items']=receipt['items'][:1]
    receipt['items'][0].update(verdict='fix',evidence='证据见第 1 行',suggestion='修正再试')
    upload(receipt)
    p.wait_for_selector('.ac-response',state='attached')
    assert '证据见第 1 行' in p.locator('.ac-response').first.text_content()
    p.click('[data-act=acClear]')
    p.set_input_files('#acFiles',[root/'sample.xlsx',root/'paper.docx',root/'paper.pdf',root/'model.py'])
    p.click('[data-act=acScan]')
    p.wait_for_selector('.ac-calc',timeout=20000)
    checks=p.inner_text('#ac-results')
    assert 'RMSE 与复算值相容' in checks and 'RMSE 未对上复算值' in checks,checks
    assert 'paper.pdf · 第 1 页' in checks and 'paper.docx · 第 1 段' in checks,checks
    with p.expect_download() as dl:p.click('[data-act=acZip]')
    with zipfile.ZipFile(dl.value.path()) as z:
        assert not any(n.startswith('materials/') for n in z.namelist())
    for w in (1260,900,390):
        p.set_viewport_size({'width':w,'height':850})
        assert p.evaluate('document.body.scrollWidth<=innerWidth'),w
    assert not errs,errs
    assert not posts,posts
    p.close()
    print(port,'acceptance: 85 checklists, rerun, audit trail, agent response, task kit, opt-in attachments, XLSX/DOCX/PDF and responsive views passed')

if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp,sync_playwright() as driver:
        root=Path(tmp)
        book=openpyxl.Workbook()
        book.active.append(['actual','predicted'])
        book.active.append([1,3])
        book.active.append([2,4])
        book.save(root/'sample.xlsx')
        doc=docx.Document()
        doc.add_paragraph('RMSE = 0.002')
        doc.save(root/'paper.docx')
        pdf=Canvas(str(root/'paper.pdf'))
        pdf.drawString(80,650,'RMSE = 2.00')
        pdf.save()
        (root/'model.py').write_text('raise Exception("Never execute this file")')
        b=driver.chromium.launch(channel='msedge',headless=True)
        for port in sys.argv[1:] or ['8766']:
            verify(b,port,root)
        b.close()
