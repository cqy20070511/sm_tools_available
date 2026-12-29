"""Exercise the real Skill hub without a server or access to the system clipboard."""
import json
import sys
import tomllib
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
WEB = ROOT / 'app/web'
sys.path.insert(0, str(ROOT / 'library/tmp/kit-browser'))
from playwright.sync_api import sync_playwright

WORKSPACE = r'D:\MCM & ICM\客流预测'
SERVER = dict(command=WORKSPACE + r'\.venv\Scripts\python.exe',
              args=['-X', 'utf8', WORKSPACE + r'\mcp_server.py'])


def check(browser, width, team=False):
    page = browser.new_page(viewport={'width': width, 'height': 800})
    page.set_default_timeout(5000)
    errors, requests = [], []
    page.on('pageerror', lambda error: errors.append(str(error)))
    page.add_init_script("""
        Object.defineProperty(navigator, 'clipboard', {value: {
            writeText: async value => { window.copied = value }
        }});
    """)
    info = dict(local=True, root=WORKSPACE, installed=False, **SERVER)

    def respond(route):
        path = urlsplit(route.request.url).path
        if path == '/':
            html = (WEB / 'index.html').read_text('utf8')
            if team:
                start = '<script src="/web/start.js">'
                html = html.replace(start, '<script src="/web/team.js"></script>' + start)
            return route.fulfill(content_type='text/html; charset=utf-8', body=html)
        if path.startswith('/web/'):
            return route.fulfill(path=WEB / Path(path).name)
        if path == '/api/catalog':
            keys = 'docs methods types cases resources papers reading other phrases'
            catalog = {key: [] for key in keys.split()}
            for name in ('figures', 'artwork'):
                catalog[name] = json.loads((ROOT / name / 'catalog.json').read_text('utf-8-sig'))
            return route.fulfill(json=catalog)
        if path in ('/api/history', '/api/models'):
            return route.fulfill(json=[])
        if path == '/api/mcp/info':
            requests.append(route.request.method)
            return route.fulfill(json=info) if info else route.fulfill(status=404)
        return route.abort()

    def click(name):
        page.get_by_role('button', name=name, exact=True).click()

    def fits(selector):
        return page.locator(selector).evaluate('el => el.scrollWidth <= el.clientWidth')

    try:
        page.route('**/*', respond)
        page.goto('http://127.0.0.1/#skills')
        page.locator('.skCard').first.wait_for()
        assert not requests
        click('接入 MCP')
        dialog = page.get_by_role('dialog', name='接入 MCP')
        dialog.wait_for()
        assert dialog.locator('a[href="/read/docs/mcp.md"]').count() == 1
        assert dialog.locator('a[href^="https://github.com/"]').count() == 1
        if team:
            assert not requests and not dialog.locator('pre').count()
            assert WORKSPACE not in dialog.inner_text() and 'stdio' in dialog.inner_text()
            assert fits('#modal')
            return
        click('复制命令')
        assert requests == ['GET']
        assert page.evaluate('copied') == 'python -m pip install -r requirements-mcp.txt'
        click('复制 TOML')
        assert tomllib.loads(page.evaluate('copied')) == {'mcp_servers': {'mcm_workbench': SERVER}}
        click('Claude Code · JSON')
        click('复制 JSON')
        assert json.loads(page.evaluate('copied')) == {'mcpServers': {'mcm_workbench': SERVER}}
        assert fits('#modal') and fits('[data-mcp-format=json] pre')
        click('复制任务示例')
        assert '客流' in page.evaluate('copied')
        dialog.locator('summary').click()
        for tool in ('mcm_search', 'mcm_inspect', 'mcm_read', 'mcm_prepare'):
            assert tool in dialog.inner_text()
        page.evaluate("() => { navigator.clipboard.writeText = async () => {throw Error('denied')} }")
        click('复制任务示例')
        assert page.evaluate('getSelection().toString()') == page.evaluate('copied')
        page.keyboard.press('Escape')
        info = None
        click('接入 MCP')
        dialog.get_by_text('暂时无法生成本机配置').wait_for()
        assert WORKSPACE not in dialog.inner_text()
        info = dict(local=False, installed=True, root=WORKSPACE, **SERVER)
        click('重试')
        dialog.get_by_text('暂时无法生成本机配置').wait_for()
        assert WORKSPACE not in dialog.inner_text()
        info = dict(local=True, installed=True, root=WORKSPACE, **SERVER)
        click('重试')
        dialog.get_by_text('本机已安装 MCP 依赖').wait_for()
        assert not dialog.locator('.mcpInstall').count()
        assert fits('#modal') and fits('body')
    finally:
        page.close()
        assert not errors, errors


if __name__ == '__main__':
    with sync_playwright() as driver:
        browser = driver.chromium.launch(channel='msedge', headless=True)
        for size in (1280, 360):
            check(browser, size)
            check(browser, size, team=True)
        browser.close()
    print('MCP panel passed on desktop and mobile in local and team modes.')
