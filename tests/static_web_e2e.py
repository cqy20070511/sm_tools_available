"""Exercise the deployable site with a file server, the release CSP, no API and no internet."""
import json
import sys
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from urllib.parse import unquote, urlsplit
from zipfile import ZipFile

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'library/tmp/kit-browser'))
from playwright.sync_api import sync_playwright
from static_tasks_e2e import check as check_tasks

SITE=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else ROOT/'deploy/site'
CSP=next(line.split(': ',1)[1] for line in (SITE/'_headers').read_text('utf8').splitlines()
         if 'Content-Security-Policy:' in line)


class Handler(SimpleHTTPRequestHandler):
    def log_message(self,*args):
        pass

    def end_headers(self):
        self.send_header('Content-Security-Policy', CSP)
        self.send_header('X-Content-Type-Options','nosniff')
        super().end_headers()


def check(browser, base):
    errors=[]
    p=browser.new_page(accept_downloads=True, viewport={'width':1360,'height':930})
    p.set_default_timeout(10000)
    p.on('pageerror',lambda e:errors.append(str(e)))
    p.on('console',lambda entry: errors.append(entry.text[:200]) if entry.type=='error' else None)
    p.on('response',lambda r: errors.append((r.status,r.url)) if r.status>=400 else None)
    p.on('dialog',lambda d:d.dismiss())
    p.add_init_script("Object.defineProperty(navigator,'clipboard',{value:{writeText:async t=>window.__clipboard=t}})")
    def guard(route):
        req=route.request
        if req.method!='GET' or req.url.startswith(base+'api/') or not req.url.startswith(base):
            errors.append((req.method,req.url[:130]))
            route.abort()
        else:
            route.continue_()
    p.route('**/*',guard)

    def click(action):
        p.locator('[data-act="'+action+'"]').first.click()

    def go(route):
        p.goto(base+'#'+route)
        key=route.split('/')[0]
        p.wait_for_selector(f'main[data-page="{key}"]')
        p.wait_for_timeout(70)
        assert not p.locator('main > .error').count(),(route,p.inner_text('main')[:260])
        assert p.evaluate('document.documentElement.scrollWidth<=innerWidth'),route
        for path in p.locator('main a[href^="/"]').evaluate_all("els=>els.map(el=>el.pathname)"):
            if not (SITE/unquote(path.lstrip('/'))).is_file():
                errors.append((route,'broken link',path))
        assert not errors,errors[:4]

    go('home')
    print('Opened home',p.title(),flush=True)
    p.keyboard.press('Control+k')
    p.fill('#q','多元线性回归')
    assert p.locator('#hits a[href="#methods/regression"]').count()
    p.keyboard.press('Escape')
    go('skills')
    click('mcpHelp')
    p.wait_for_selector('#mcpHosted')
    click('mcpCopy')
    assert 'git clone' in p.evaluate('window.__clipboard')
    p.click('[data-act=mcpOS][data-value=unix]')
    assert '.venv/bin/python' in p.inner_text('#mcpHosted')
    p.keyboard.press('Escape')
    go('skills/mcm-review')
    p.wait_for_selector('#skRaw')
    p.fill('#skRaw',p.input_value('#skRaw')+'\n\nCheck my model assumptions.')
    click('wfAdd')
    go('methods/regression')
    p.click('[data-act=lessonJump][data-value=trial]')
    p.wait_for_selector('#st-json')
    click('studyKitMethod')
    go('figures/convergence~lagoon')
    p.click('[data-act=kitAdd][data-value="fig:convergence~lagoon"]')
    with p.expect_download() as sample:
        click('atPack')
    with ZipFile(sample.value.path()) as z:
        assert 'SKILL.md' in z.namelist() and 'reference.png' in z.namelist()
    go('expressions')
    p.fill('#pxText','我把参数调了调，最后排出来还是一样的')
    p.press('#pxText','Control+Enter')
    p.wait_for_timeout(340)
    assert '参数' in p.inner_text('main')
    go('resources')
    assert p.locator('a[href="/read/docs/mcp.md.html"]').count()
    p.evaluate("""taskKit.attach({ids:['git:statsmodels','case:2025C','paper:2025-C-2522127','doc:writing/starter.tex']})""")
    go('kit')
    p.fill('#kit-goal','测试工作台本地组装')
    p.set_input_files('#kitUpload',{'name':'example.txt','mimeType':'text/plain','buffer':b'do-not-send-automatic'})
    click('kitMcp')
    prompt=p.evaluate('window.__clipboard')
    for expected in ['mcm_prepare','skill:mcm-review','Check my model assumptions.', 'skill:statsmodels',
                     'method:regression','fig:convergence~lagoon','测试工作台本地组装','example.txt']:
        assert expected in prompt,(expected,prompt[:280])
    assert 'do-not-send-automatic' not in prompt
    with p.expect_download() as download:
        click('kitExport')
    with ZipFile(download.value.path()) as z:
        m=json.loads(z.read('manifest.json'))
        assert not m['missing']
        assert all(path in z.namelist() for path in m['files'])
        assert any('/templates/statistics.py' in x for x in m['files'])
        assert 'skills/mcm-review/scripts/review.py' in m['files']
        assert 'skills/statsmodels/SKILL.md' in m['files']
        assert all(not x.startswith('corpus/raw') for x in m['files'])
        print('Task ZIP:',len(m['files']),'files, no missing entries',flush=True)
    p.reload()
    p.wait_for_selector('#kit-goal')
    assert p.input_value('#kit-goal')=='测试工作台本地组装'
    for width in (1350,380):
        p.set_viewport_size({'width':width,'height':865})
        for route in ('home','skills','kit','archive/2025C','read/2025C','types','methods','knowledge/regression',
                      'figures','papers','anatomy/2025-C-2522127','expressions','resources','history'):
            go(route)
    for path in ['read/README.md.html','read/docs/mcp.md.html','files/library/index.html',
                 'files/figures/gallery/index.html','files/guide/美赛读题与算法讲义.html']:
        p.goto(base+path)
        p.wait_for_timeout(140)
        assert len(p.inner_text('body'))>90,path
        assert not errors,errors[:4]
    p.close()
    print('Workbench, search, mobile, local files and embedded readers passed.')


if __name__=='__main__':
    with ThreadingHTTPServer(('127.0.0.1',0),partial(Handler,directory=str(SITE))) as server:
        thread=Thread(target=server.serve_forever,daemon=True)
        thread.start()
        base=f'http://127.0.0.1:{server.server_port}/'
        try:
            with sync_playwright() as w:
                browser=w.chromium.launch(channel='msedge',headless=True)
                check(browser,base)
                check_tasks(browser.new_page(),base)
                browser.close()
        finally:
            server.shutdown()
            thread.join()
