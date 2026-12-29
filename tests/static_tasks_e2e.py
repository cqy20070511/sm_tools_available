"""Smoke checks for a fresh Playwright page against the generated static site."""
import csv
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]


def check(page, base):
    """Run in a new context. Keep prompts off the system clipboard."""
    errors = []
    page.on('pageerror', lambda error: errors.append(str(error)))
    page.on('console', lambda msg: errors.append(msg.text[:160]) if msg.type == 'error' else None)
    page.on('response', lambda r: errors.append((r.status, r.url)) if r.status >= 400 else None)
    page.on('request', lambda r: errors.append((r.method, r.url)) if
            r.method != 'GET' or urlsplit(r.url).path.startswith('/api/') else None)
    page.add_init_script("""
        Object.defineProperty(navigator, 'clipboard', {configurable: true,
            value: {writeText: async text => { window.taskCopy = text }}})
    """)
    page.set_default_timeout(12000)
    page.set_viewport_size({'width': 1280, 'height': 950})

    def go(key):
        page.goto(base.rstrip('/') + '/#' + key)
        page.locator(f'main[data-page="{key.split("/")[0]}"] h1').first.wait_for()
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), key

    def click(action):
        page.locator('[data-act="' + action + '"]').first.click()

    def verify_copy(*parts):
        page.evaluate("window.taskCopy = ''")
        click('staCopy')
        candidate = page.evaluate('window.taskCopy')
        assert all(part in candidate for part in parts), parts

    sample = '2025-C-2522127'
    go('review/' + sample)
    assert sample in page.inner_text('#stSelected')
    page.fill('#stPeerQuery', '2025C')
    click('staPeer')
    page.locator('.wfFocus input').first.check()
    verify_copy(sample, '结构与论证', 'mcm_review')
    click('staTask')
    assert page.evaluate("taskKit.has('paper:2025-C-2522127') && taskKit.has('doc:skills/mcm-review/SKILL.md')")

    go('layout')
    page.set_input_files('#staPdf', ROOT / 'skills/mcm-layout/assets/demo.pdf')
    page.locator('#staPdfStatus').filter(has_text='物理页').wait_for()
    assert '第 3 页' in page.inner_text('#staPdfStatus')
    page.fill('#stAI', '3')
    verify_copy('mcm_layout', 'ai_start=3')

    go('lab')
    click('staLabSample')
    page.locator('#staStats table').wait_for()
    assert '5 行 · 6 列' in page.inner_text('#staStats')
    assert page.locator('#staStats tr').last.locator('td').nth(1).inner_text() == '1'
    click('staLabAttach')
    assert page.evaluate("taskKit.uploads().some(f=>f.name==='demo-observations.csv')")

    go('disclosure')
    query = 'How are "x" and "y" different?\nPlease check the units.'
    page.fill('[data-ai-field=tool]', 'Agent X')
    page.fill('[data-ai-field=query]', query)
    click('staAIAdd')
    page.fill('[data-ai-field=tool]', 'Agent Y')
    click('staAIPreview')
    assert all(s in page.inner_text('#modBody') for s in ('Agent X', 'Agent Y', '[To verify]'))
    page.keyboard.press('Escape')
    with page.expect_download() as download:
        page.locator('[data-act=staAIDownload][data-value=csv]').click()
    with download.value.path().open(encoding='utf-8-sig') as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 2 and rows[0]['query'] == query
    verify_copy('mcm-disclosure')
    assert 'Agent X' not in page.evaluate('window.taskCopy')

    go('acceptance/random_forest')
    click('acDemo')
    page.locator('#ac-results').filter(has_text='1.63').wait_for()
    verify_copy('mcm_verify', 'method:random_forest')

    page.evaluate("editSeed='This is an English test.'")
    go('edit')
    assert page.input_value('#editText') == 'This is an English test.'
    verify_copy('English test', 'mcm_edit_check')
    click('staTask')
    go('history')
    assert page.locator('main a[href="#edit"]').count() > 0
    go('job/old')

    page.set_viewport_size({'width': 360, 'height': 780})
    for route in ['lab', 'disclosure', 'review/' + sample, 'edit', 'layout', 'acceptance', 'history', 'job/old']:
        go(route)
    assert not errors, errors
    print('8 static routes passed on desktop and mobile, including PDF, AI log, data and MCP prompts.')
