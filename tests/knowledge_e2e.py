"""Check all algorithm routes and assets, then exercise a research handoff in Edge.

Run with the local server running: python tests/knowledge_e2e.py [8766 8788]
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'library/tmp/kit-browser'))
from playwright.sync_api import sync_playwright


def check(browser, port):
    page = browser.new_page(viewport={'width': 1340, 'height': 850})
    errors = []
    page.on('pageerror', lambda err: errors.append(str(err)))
    page.set_default_timeout(9000)
    page.goto(f'http://127.0.0.1:{port}/#knowledge/regression')
    page.wait_for_selector('.knMap')
    stats = page.evaluate(r"""async () => {
      const ids = D.methods.map(m=>m.id);
      const has = new Set(taskKit.items().map(x=>x.id));
      const targets = new Map(), files = new Set(), counts = {};
      let links=0, plots=0, formulas=0;
      for(const m of D.methods){
        const id=m.id, el=document.createElement('div');
        el.innerHTML=knowledge.page(id);
        const outgoing=Array.from(el.querySelectorAll('.knNode>a:first-child'));
        const dest=outgoing.map(a=>a.hash.split('/')[1]);
        if(new Set(dest).size!==3 || dest.some(x=>x===id||!ids.includes(x)))throw Error(id+' invalid destination');
        if(outgoing.some(a=>!a.querySelector('strong') || a.querySelector('p').textContent.length<15))throw Error(id+' explanation');
        links+=dest.length;
        targets.set(id,dest);
        el.innerHTML=knowledge.page(id+'~compare');
        if(el.querySelectorAll('.knMatrix tbody tr').length<10||el.querySelectorAll('th[scope=col]').length!==3)throw Error(id+' compare');
        el.innerHTML=knowledge.page(id+'~resources');
        const n=m.theory.steps.flatMap(s=>s.blocks).filter(x=>x.math).length;
        if(n!==el.querySelectorAll('.knEq .katex').length||el.querySelector('.katex-error'))throw Error(id+' TeX');
        formulas+=n;
        const buttons=Array.from(el.querySelectorAll('[data-act="kitAdd"]')).map(b=>b.dataset.value);
        if(buttons.some(x=>!has.has(x))||buttons.filter(x=>x.startsWith('git:')).length<2)throw Error(id+' resources');
        if(el.querySelectorAll('img').length!==2)throw Error(id+' plot match');
        for(const img of el.querySelectorAll('img')){files.add(img.src);plots++}
        for(const a of el.querySelectorAll('a[href^="/read/"]'))files.add(a.href);
        const hits=await anatomy.byMethod(id);
        counts[id]=hits.length;
        if(hits.some(x=>!x.pages?.length||!has.has('paper:'+x.id)))throw Error(id+' papers');
      }
      for (const id of ids){
        const seen=new Set([id]);
        for (const x of seen) for(const y of targets.get(x))seen.add(y);
        if(seen.size!==ids.length)throw Error(id+' disconnected');
      }
      const urls=[...files];
      for(let i=0;i<urls.length;i+=8)await Promise.all(urls.slice(i,i+8).map(async url=>{
        const r=await fetch(url,{method:'HEAD'});
        if(!r.ok||url.includes('/files/')&&!r.headers.get('Content-Type')?.startsWith('image/'))throw Error(url+' unavailable');
      }));
      return {methods:ids.length,links,plots,formulas,files:files.size,withPapers:Object.values(counts).filter(Boolean).length};
    }""")
    print(port, stats)
    assert stats['methods'] == 85 and stats['links'] == 255
    assert stats['withPapers'] > 0
    page.fill('#knFind', '共线')
    page.locator('#knHits a[href^="#knowledge/ridge~"]').first.click()
    page.wait_for_selector('.knRoot a[href="#methods/ridge"]')
    page.locator('.knPair').first.click()
    page.wait_for_selector('.knMatrix')
    page.select_option('#knPick', 'xgboost')
    page.wait_for_selector('th a[href="#knowledge/xgboost"]')
    page.select_option('#knPick', 'random_forest')
    page.wait_for_selector('th a[href="#knowledge/random_forest"]')
    assert page.locator('#knPick').is_disabled()
    page.click('[data-kn=sendCompare]')
    assert page.evaluate("taskKit.summary().count") == 5
    page.click('[data-kn=drop][data-arg=xgboost]')
    page.wait_for_selector('#knPick:enabled')
    page.click('[data-kn=clear]')
    page.wait_for_selector('.knHint')
    assert page.locator('th[scope=col]').count() == 1
    page.select_option('#knChoice','regression')
    page.locator('a[href="#knowledge/regression~resources"]').first.click()
    page.wait_for_selector('[data-kn=cite]')
    page.click('[data-kn=sendTools]')
    page.click('[data-kn=addPair]')
    page.locator('[data-kn=cite]').first.click()
    page.locator('.knFigs [data-act=kitAdd]').first.click()
    assert page.evaluate('taskKit.summary().count') >= 13
    link = page.locator('.knPapers a[href^="#anatomy/"]').first
    target = link.get_attribute("href")
    assert target.endswith('~regression')
    link.click()
    page.wait_for_url('**/'+target)
    page.wait_for_function("document.querySelector('#main').dataset.page==='anatomy'")
    assert not page.locator('#main .error').count()
    page.set_viewport_size({'width': 390, 'height': 830})
    for tail,selector in [('', '.knMap'),('~resources', '.knFigs'),('~compare~wls~ridge~lasso', '.knMatrix')]:
        page.goto(f'http://127.0.0.1:{port}/#knowledge/regression'+tail)
        page.wait_for_selector(selector)
        assert page.evaluate('document.body.scrollWidth<=innerWidth'),tail
    assert not errors, errors
    page.close()


if __name__ == '__main__':
    with sync_playwright() as driver:
        browser = driver.chromium.launch(channel='msedge', headless=True)
        for port in sys.argv[1:] or ['8766']:
            check(browser, port)
        browser.close()
