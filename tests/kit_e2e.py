"""Run against the local workbench and team preview, using an isolated browser."""
import sys,tempfile,zipfile
from pathlib import Path
sys.path.insert(0,'library/tmp/kit-browser')
from playwright.sync_api import sync_playwright
with sync_playwright() as driver,tempfile.TemporaryDirectory() as td:
 browser=driver.chromium.launch(channel='msedge',headless=True)
 for port in [8766,8788]:
  page=browser.new_page(accept_downloads=True)
  errors=[]
  page.on('pageerror',lambda e:errors.append(str(e)))
  page.on('dialog',lambda d:(print(d.message[:180]),d.dismiss()))
  page.set_default_timeout(7500)
  def go(h):
   page.goto(f'http://127.0.0.1:{port}/#{h}')
  def click(sel):page.locator(sel).first.click()
  def add(id):click('[data-act=kitAdd][data-value="'+id+'"]')
  try:
   go('skills')
   page.wait_for_selector('.skCard')
   print(port,page.locator('.skCard').count())
   assert page.locator('.skCard').count()==page.evaluate('gitSkills.length+workSkills.length')
   page.fill('#skQuery','NSGA')
   click('.skCard h3 a')
   page.wait_for_selector('#skRaw')
   assert 'pymoo' in page.input_value('#skRaw')
   add('git:pymoo')
   go('methods/ode');add('method:ode')
   go('figures/convergence~lagoon');add('fig:convergence~lagoon')
   go('archive/2026C');add('case:2026C')
   go('figures/winners~2026-D-2608869-022-1');add('winner:2026-D-2608869-022-1')
   go('kit')
   page.wait_for_selector('#kit-goal')
   for k in ['doc:writing/starter.tex','paper:2004-B-22','git:math-modeling-solver','git:paper-figures-tables']:
    page.evaluate('k=>act.kitAdd(k)',k)
   page.fill('#kit-goal','我的任务')
   page.reload();page.wait_for_selector('#kit-goal')
   assert page.input_value('#kit-goal')=='我的任务'
   page.set_input_files('#kitUpload',dict(name='题目.txt',mimeType='text/plain',buffer=b'input'))
   with page.expect_download(timeout=15000) as down:click('[data-act=kitExport]')
   path=Path(td)/'kit.zip';down.value.save_as(path)
   with zipfile.ZipFile(path) as z:
    assert not z.testzip()
    names=z.namelist()
    for suffix in ['pymoo/SKILL.md','templates/_common.py','templates/dynamics.py','1-题目.txt','paper-policy/references/authority-model.md','题面.txt','starter.tex','2004-B-22.pdf','math-modeling-paper/references/literature-review.md']:
     assert any(n.endswith(suffix) for n in names),suffix
    assert sum(x.endswith('reference.png') for x in names)==2
    assert any(n.endswith('_Data.csv') for n in names)==(port==8766)
    assert '我的任务' in z.read('AGENTS.md').decode()
    print(len(names),'entries',page.inner_text('#kitFeedback'))
   if port==8766:
    go('skills')
    click('[data-act=skToggle]')
    click('[data-act=skBundle]')
    page.evaluate("()=>gitSkills.forEach(s=>act.kitAdd('git:'+s.id))")
    go('kit')
    page.wait_for_selector('#kit-goal')
    with page.expect_download(timeout=30000) as down:click('[data-act=kitExport]')
    down.value.save_as(path)
    with zipfile.ZipFile(path) as z:
     assert not z.testzip()
     for k in page.evaluate('gitSkills.map(s=>s.id)'):
      assert len(z.read('skills/'+k+'/SKILL.md'))>500
      assert b'github.com' in z.read('skills/'+k+'/SOURCE.txt')
     print('Verified all GitHub skills',len(z.namelist()),'files total')
   assert not errors,errors
  except Exception:
   print(errors,page.locator('main').inner_text()[:350]);raise
  finally:page.close()
 browser.close()
