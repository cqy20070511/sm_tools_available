"""Run against a current server. Uses a fresh browser profile per viewport."""
from pathlib import Path
import os
import sys
sys.path.insert(0,'library/tmp/kit-browser')
from playwright.sync_api import sync_playwright

def exercise(browser,port,width):
    page=browser.new_page(viewport={'width':width,'height':880},accept_downloads=True)
    page.set_default_timeout(7000)
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    def route(h):
        page.goto(f'http://127.0.0.1:{port}/#anatomy'+h)
        page.wait_for_timeout(150)
    def click(sel):page.locator(sel).first.click()
    def width_ok():
        assert page.evaluate('document.body.scrollWidth<=innerWidth')
    route('')
    page.wait_for_selector('.an-row')
    assert '516 篇匹配' in page.inner_text('#an-list')
    width_ok()
    page.fill('#an-q','使用遗传算法的获奖论文如何写收敛性分析？')
    assert page.locator('.an-row').count()>0
    print(port,width,page.inner_text('#an-list').splitlines()[0],flush=True)
    click('[data-an=reset]')
    for j in range(3):page.locator('.an-id input').nth(j).check()
    click('[data-an=compare]')
    assert '可借鉴的差异' in page.inner_text('#modBody') and page.locator('.an-compare tr').count()>20
    click('[data-an=bundle]')
    assert page.evaluate("taskKit.items().some(x=>x.id.startsWith('clip:')&&x.data.text.includes('结构对照与建议'))")
    route('/2026C')
    page.wait_for_selector('.an-row')
    assert page.input_value('#an-year')=='2026' and page.input_value('#an-problem')=='C'
    assert page.locator('.an-id a').evaluate_all("els=>els.every(a=>a.textContent.includes('2026-C-'))")
    route('/2026-B-2600039~monte_carlo')
    page.wait_for_selector('#an-focus')
    assert '蒙特卡洛' in page.inner_text('#an-focus')
    width_ok()
    assert page.locator('#an-focus').bounding_box()['y']<160
    assert page.locator('.an-full a').count()==26
    click('.an-full a[href$="~p21"]')
    page.wait_for_function("document.querySelector('#an-focus b')?.textContent.includes('21')")
    assert '敏感性' in page.inner_text('#an-focus')
    with page.expect_download() as f:click('[data-an=save]')
    assert 'p.21' in Path(f.value.path()).read_text('utf8')
    click('[data-an=note]')
    assert page.evaluate("taskKit.items().some(x=>x.id.startsWith('clip:')&&x.data.text.includes('优先核对 PDF p.21'))")
    route('/2025-A-2500836')
    page.wait_for_selector('#an-focus')
    assert 'OCR' in page.inner_text('#an-root')
    width_ok()
    route('/2025-A-2524491')
    page.wait_for_selector('#an-focus')
    assert '人工精读' in page.inner_text('#an-root')
    route('/2026-A-2604991')
    assert '仅有来源线索' in page.inner_text('#an-root')
    assert not errors,errors
    page.close()

if __name__=='__main__':
    with sync_playwright() as w:
        b=w.chromium.launch(channel='msedge',headless=True)
        for port in sys.argv[1:] or ['8766','8788']:
            for width in [1340,390]:
                exercise(b,int(port),width)
        b.close()
