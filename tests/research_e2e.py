"""Cross-tool browser checks, with an isolated profile and the local or team API already running."""
import json
from pathlib import Path
import sys
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'library/tmp/kit-browser'))
from playwright.sync_api import sync_playwright


def exercise(browser, port):
    base=f'http://127.0.0.1:{port}/#'
    page=browser.new_page(accept_downloads=True)
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.on('dialog',lambda dialog:dialog.accept())
    page.on('response',lambda r:errors.append(f'{r.status} {r.url}') if r.status>=400 else None)
    page.set_default_timeout(15000)

    def goto(route,selector):
        page.goto(base+route)
        page.wait_for_selector(selector)

    def press(action):
        page.locator('[data-act="'+action+'"]').first.click()

    goto('knowledge/regression~compare~ridge','.knMatrix')
    page.click('[data-kn=sendCompare]')
    page.click('[data-kn=sendCompare]')
    assert page.evaluate('taskKit.summary().count')==3, 'selection should be idempotent'
    goto('knowledge/regression~resources','.knPapers a')
    page.locator('.knPapers a').first.click()
    page.wait_for_selector('#an-focus')
    assert '多元线性回归' in page.inner_text('#an-focus')
    page.click('[data-an=note]')
    if page.locator('#an-focus [data-act=peekPaper]').count():
        goto('anatomy/2017-B-70545~p1','#an-focus')
        page.click('#an-focus [data-act=peekPaper]')
        page.wait_for_selector('#peekQuery')
        page.fill('#peekQuery','New Jersey')
        page.wait_for_selector('#peekBody mark')
        page.fill('#peekNote','核查报告第一页')
        page.click('#peekAttach')
    goto('kit','#kit-goal')
    page.fill('#kit-goal','复查第二问')
    page.fill('#kit-checks','保留测试集')
    page.set_input_files('#kitUpload',{'name':'model.csv','mimeType':'text/csv',
        'buffer':b'id,y_true,y_pred,split\nprivate-identifier,2,3,test\nz,10,11,test\n'})
    # After a reload the file bytes should be gone, but the name must survive
    # saving another version so that teammates know to re-attach the input.
    page.reload()
    page.wait_for_selector('#kit-goal')
    assert not page.evaluate('taskKit.uploads().length')
    assert 'model.csv' in page.inner_text('#kitFiles .notice')
    page.click('[data-value=archive]')
    page.fill('#arc-name','Project A')
    page.fill('#arc-next','核对误差')
    press('arcSave')
    with page.expect_download() as export:
        press('arcExport')
    data=Path(export.value.path()).read_bytes()
    assert b'private-identifier' not in data
    assert json.loads(data)['filenames']==['model.csv']
    press('kitClear')
    page.wait_for_selector('#kit-goal')
    page.click('[data-value=archive]')
    page.set_input_files('#arcFile',{'name':'a.json','mimeType':'application/json','buffer':data})
    page.wait_for_selector('#arcList .kitRow:nth-child(2)')
    press('arcInfo')
    press('arcRestore')
    page.wait_for_selector('#kit-goal')
    assert 'model.csv' in page.inner_text('#kitFiles')
    assert '复查第二问' == page.input_value('#kit-goal')
    page.reload()
    page.wait_for_selector('#kit-goal')
    assert '核对误差' in page.evaluate('taskKit.brief()')
    assert 'model.csv' in page.inner_text('#kitFiles .notice')
    page.set_input_files('#kitUpload',{'name':'model.csv','mimeType':'text/csv',
        'buffer':b'id,y_true,y_pred,split\nx,2,3,test\nz,10,11,test\n'})
    assert not page.locator('#kitFiles .notice').count()
    page.click('#kitReview [href="#acceptance/regression"]')
    press('acKitIn')
    press('acBrief')
    assert '保留测试集' in page.input_value('#acBriefText')
    press('acBriefAdd')
    press('acScan')
    page.wait_for_selector('#acInclude')
    assert 'RMSE 1' in page.inner_text('#ac-results')
    press('acAttach')
    goto('kit','#kit-goal')
    with page.expect_download() as z:
        press('kitExport')
    with ZipFile(z.value.path()) as pack:
        names=pack.namelist()
        assert not pack.testzip()
        for name in ['项目上下文.md','算法选型.md','论文结构.md','成果验收.md','model.csv','SKILL.md']:
            assert any(f.endswith(name) for f in names),name
        assert not any(f.lower().endswith('.pdf') for f in names)
        note=next(f for f in names if f.endswith('成果验收.md'))
        batch=note.rsplit('/',1)[0]+'/'
        original=json.loads(pack.read(batch+'acceptance.json'))
        template=json.loads(pack.read(batch+'receipt.json'))
        assert original['id']==template['id']
        assert set(x['id'] for x in original['rows'])==set(x['id'] for x in template['items'])
        assert not json.loads(pack.read('manifest.json'))['missing']
        assert '核对误差' in pack.read('项目上下文.md').decode()
        assert '项目上下文.md' in pack.read('AGENTS.md').decode()
    assert not errors,errors
    page.close()
    print(port,'graph -> paper -> research archive -> review -> ZIP passed')


def no_papers(browser, port):
    """The shared page-level index must work without the local reading corpus."""
    page=browser.new_page(accept_downloads=True)
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.on('response',lambda r:errors.append(r.url) if r.status>=400 else None)
    page.set_default_timeout(12000)

    def public_catalog(route):
        response=route.fetch()
        d=response.json()
        for paper in d['papers']:
            paper['local_path']=''
        for key in d['installs']:
            if key.startswith(('library/','corpus/')):
                d['installs'][key]=False
        route.fulfill(response=response,json=d)

    page.route('**/api/catalog',public_catalog)
    base=f'http://127.0.0.1:{port}/#'
    page.goto(base+'knowledge/regression~resources')
    page.locator('.knPapers a').first.click()
    page.wait_for_selector('#an-focus')
    assert '原稿出处' in page.inner_text('#an-focus')
    assert not page.locator('#an-focus [data-act=peekPaper],#an-focus a[href*="/files/library/"]').count()
    page.click('[data-an=note]')
    page.goto(base+'kit')
    page.wait_for_selector('#kit-goal')
    with page.expect_download() as z:
        page.click('[data-act=kitExport]')
    with ZipFile(z.value.path()) as pack:
        assert any(name.endswith('论文结构.md') for name in pack.namelist())
        assert not any(name.lower().endswith('.pdf') for name in pack.namelist())
        assert not json.loads(pack.read('manifest.json'))['missing']
    assert not errors,errors
    page.close()
    print(port,'no local papers -> public index -> note-only ZIP passed')


if __name__=='__main__':
    with sync_playwright() as w:
        b=w.chromium.launch(channel='msedge',headless=True)
        for port in sys.argv[1:] or ['8766','8788']:
            exercise(b,port)
            no_papers(b,port)
        b.close()
