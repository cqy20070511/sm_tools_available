"""Verify portable Skill exports from local and team servers. Uses isolated browser profiles."""
import json,sys,subprocess,tempfile
from pathlib import Path
from zipfile import ZipFile
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'library/tmp/kit-browser'))
from playwright.sync_api import sync_playwright

def exercise(browser,port):
    p=browser.new_page(accept_downloads=True,viewport={'width':1366,'height':850})
    p.set_default_timeout(9000)
    errs=[]
    p.on('pageerror',lambda err:errs.append(str(err)))
    p.on('dialog',lambda d:d.accept())
    p.on('response',lambda r:errs.append((r.status,r.url)) if r.status>=400 else None)
    def go(route):
        p.goto(f'http://127.0.0.1:{port}/#'+route)
        key=route.split('/')[0]
        p.wait_for_selector('main[data-page="'+key+'"]')
    def click(action):
        p.locator('[data-act="'+action+'"]').first.click()
    def archive(action):
        with p.expect_download() as x:click(action)
        return ZipFile(x.value.path())
    def width_ok():
        assert p.evaluate('document.documentElement.scrollWidth<=innerWidth'),p.url
    go('skills')
    p.wait_for_selector('.skCard')
    skills=p.evaluate('workSkills')
    assert len(skills)==14 and sum(s['count'] for s in skills)>100
    p.select_option('#skOrigin',label='工作台内置')
    assert p.locator('.skCard').count()==len(skills)
    p.fill('#skQuery','英文修改')
    p.locator('.skCard h3 a').first.click()
    p.wait_for_selector('.wfEditor')
    assert 'mcm-edit' in p.input_value('#skRaw')
    original=p.input_value('#skRaw')
    custom=original+'\n\nPreserve the wording of the user-specified equation labels.'
    p.fill('#skRaw',custom)
    p.reload()
    p.wait_for_selector('#skRaw')
    assert custom==p.input_value('#skRaw')
    click('wfFile')
    p.wait_for_selector('#modBody .wfPre')
    assert len(p.inner_text('#modBody .wfPre'))>10
    click('close')
    click('deskStar')
    go('home')
    p.click('[data-act=deskTab][data-value=star]')
    assert p.locator('#shelfList a[href="#skills/mcm-edit"]').count()
    go('resources')
    p.select_option('#rGroup',label='项目技能 Skill')
    assert p.locator('#resourceList [data-act=skZip]').count()==len(skills)
    go('review')
    for index,s in enumerate(skills[:4]):
        go(s['routes'][0])
        p.wait_for_selector('.wfMain')
        assert not p.locator('input[type=file]').evaluate_all('els=>els.some(e=>e.files.length)')
        p.locator('.wfFocus input').first.check()
        click('wfSample')
        p.wait_for_selector('#modBody .wfPre')
        click('close')
        with archive('skZip') as z:
            assert z.testzip() is None
            assert s['focus'][0] in z.read('AGENTS.md').decode()
            assert set(z.namelist())=={'AGENTS.md'}|{s['id']+'/'+item[0] for item in s['files']}
        click('wfAdd')
        click('wfAdd')
        assert p.evaluate('taskKit.summary().count')==index+1
    go('skills/mcm-layout')
    p.wait_for_selector('.wfDetail')
    with p.expect_download() as sample:
        p.click('[data-act=wfFile][data-value$="demo.pdf"]')
    assert Path(sample.value.path()).read_bytes()==(ROOT/'writing/demo.pdf').read_bytes()
    go('kit')
    assert '结构与论证' in p.inner_text('#kitList')
    p.fill('#kit-goal','审查全部交付材料')
    p.click('[data-value="archive"]')
    p.fill('#arc-name','整包回归')
    click('arcSave')
    click('kitClear')
    p.click('[data-value="archive"]')
    click('arcInfo')
    click('arcRestore')
    p.wait_for_selector('#kit-goal')
    assert p.input_value('#kit-goal')=='审查全部交付材料'
    assert '自定义版' in p.inner_text('#kitList')
    with archive('kitExport') as z:
        assert z.testzip() is None
        assert custom==z.read('skills/mcm-edit/SKILL.md').decode()
        a=z.read('AGENTS.md').decode()
        manifest=json.loads(z.read('manifest.json'))
        assert len(manifest['steps'])==4
        assert not manifest['inputs'] and not manifest['missing']
        for s in skills[:4]:
            assert s['focus'][0] in a and s['deliver'] in a
    go('skills/mcm-edit')
    p.wait_for_selector('#skRaw')
    click('wfReset')
    p.wait_for_function('document.querySelector("#skRaw").value.length==='+str(len(original)))
    go('skills')
    p.wait_for_selector('.skCard')
    click('skToggle')
    click('skBundle')
    assert p.evaluate('taskKit.summary().count')==4
    for skill in skills[4:]:
        p.locator('[data-act=kitAdd][data-value="doc:'+skill['folder']+'/SKILL.md"]').click()
    go('kit')
    with archive('kitExport') as z:
        manifest=json.loads(z.read('manifest.json'))
        assert len(manifest['steps'])==len(skills)
        assert not manifest['missing'] and not z.testzip()
        expected=set()
        for s in skills:
            for k,n in s['files']:
                path='skills/'+s['id']+'/'+k
                expected.add(path)
                file=ROOT/s['folder']/k
                original=file.read_bytes() if k.endswith('.pdf') else file.read_text('utf8').encode()
                assert len(original)==n and z.read(path)==original,path
        assert expected=={name for name in z.namelist() if name.startswith('skills/')}
        assert expected=={f for step in manifest['steps'] for f in step['files']}
        with tempfile.TemporaryDirectory() as tmp:
            z.extractall(tmp)
            subprocess.run([sys.executable,'-I','-B','-X','utf8','skills/mcm-handoff/scripts/inventory.py','manifest.json'],cwd=tmp,check=True)
    p.set_viewport_size({'width':390,'height':844})
    for s in skills:
        go('skills/'+s['id'])
        p.wait_for_selector('.wfDetail[data-work="'+s['id']+'"]')
        width_ok()
        assert p.locator('.wfFiles button').count()+1==s['count']
        if s['focus']:
            go(s['routes'][0])
            p.wait_for_selector('.wfMain')
            width_ok()
    assert not errs,errs
    print(port,len(expected),'files verified, custom instructions, focus, archives, mobile and portable ZIP passed',flush=True)
    p.close()
if __name__=='__main__':
    with sync_playwright() as w:
        b=w.chromium.launch(channel='msedge',headless=True)
        for port in sys.argv[1:] or ['8766','8788']:
            exercise(b,port)
        b.close()
