"""Portable smoke/behavior tests, made from synthetic files and local-only optional PDF."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from zipfile import ZipFile

ROOT=Path(__file__).resolve().parents[1]
DRAFT="""# Summary
MAE was 8 units. Our model clearly outperforms the alternative.
# Model
For Task 1, we estimate the daily passenger count from demand.
This model is robust and performs very well.
# Validation
MAE = 9 units.
# References
This baseline was evaluated on a test set with RMSE.
"""
PEER="""# Introduction
For Task 1, our goal is to forecast demand.
# Model
We assume a fixed capacity because seats are preassigned.
We fit a model to daily demand.
For Task 2, we use its prediction as an input to the staffing rule.
# Validation
On the test set we compared with the seasonal baseline.
The MAE was 10 units.
# Limitations
This result is limited to school weeks.
"""


class ReviewSkills(unittest.TestCase):
    def setUp(self):
        folder=tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root=Path(folder.name)
        self.review=self.root/'mcm-review'
        self.anatomy=self.root/'mcm-anatomy'
        for dest in (self.review,self.anatomy):
            shutil.copytree(ROOT/'skills'/dest.name,dest)
        self.src=self.root/'初稿.md'
        self.src.write_text(DRAFT,encoding='utf8')
        self.peer=self.root/'peer.md'
        self.peer.write_text(PEER,encoding='utf8')

    def cli(self,script,*args,fail=False):
        p=subprocess.run([sys.executable,'-B','-X','utf8',script,*args],
                         cwd=self.root,encoding='utf8',capture_output=True)
        self.assertEqual(p.returncode!=0,fail,p.stdout+p.stderr)
        return p

    def result(self,folder,file):
        return json.loads((self.root/folder/(file+'.json')).read_text('utf8'))

    def test_standalone_profile_compare_and_recheck(self):
        self.cli(self.anatomy/'scripts/scan_paper.py',self.peer,self.peer,'--out','first')
        x=self.result('first','anatomy')
        self.assertEqual(len(x['papers']),1)
        self.assertEqual(len(x['warnings']),1)
        self.assertIn(['L5','L6'],[p['at']for p in x['papers'][0]['pairs']])
        tasks=self.root/'tasks.txt'
        tasks.write_text('Forecast daily passenger demand.\nPrepare a strategic memo for shareholders.',encoding='utf8')
        revised=self.root/'revision.md'
        revised.write_text(DRAFT.replace('MAE = 9','MAE = 8').replace('This model is robust','Within the tested range, capacity is sufficient'),encoding='utf8')
        self.cli(self.review/'scripts/review.py',self.src,'--anatomy','first/anatomy.json','--peer',self.peer,
                 '--requirements',tasks,'--revised',revised,'--out','second')
        r=self.result('second','review')
        self.assertEqual(len(r['samples']),1)
        self.assertEqual(r['flags'][0]['key'],'number')
        self.assertFalse({'number','robust'}&set(x['key']for x in r['new_flags']))
        self.assertIn('robust',{x['key'] for x in r['flags']})
        self.assertEqual(r['requirements'][0]['anchors'][0]['at'],'L4')
        self.assertEqual(r['requirements'][1]['anchors'],[])
        self.assertEqual(r['samples'][0]['spots']['test'],'L8')
        self.assertNotIn('test',r['draft']['signals'])
        self.assertEqual(self.src.read_text('utf8'),DRAFT)
        original=(self.root/'second/review.md').read_bytes()
        self.cli(self.review/'scripts/review.py',self.src,'--out','second',fail=True)
        self.assertEqual(original,(self.root/'second/review.md').read_bytes())

    def test_no_substitute_for_missing_or_duplicate_peers(self):
        self.cli(self.review/'scripts/review.py',self.src,'--peer','absent.pdf','--peer',self.src,'--out','x')
        report=self.result('x','review')
        self.assertEqual(report['samples'],[])
        self.assertTrue(report['warnings'])
        self.assertFalse('0/0' in (self.root/'x/review.md').read_text('utf8'))
        self.cli(self.review/'scripts/review.py',self.src,'--anatomy','x/review.json','--out','y',fail=True)
        blank=self.root/'blank.md'
        blank.write_text('',encoding='utf8')
        self.cli(self.anatomy/'scripts/scan_paper.py',blank,'--out','blank',fail=True)
        self.assertFalse((self.root/'blank').exists())

    def test_reference_scope_and_duplicates(self):
        self.src.write_text('Team #2510006\n'+DRAFT,encoding='utf8')
        self.cli(self.review/'scripts/review.py',self.src,'--topic','c','--out','x')
        r=self.result('x','review')
        self.assertEqual(r['draft']['team'],'2510006')
        self.assertEqual(len(r['samples']),11)
        self.assertTrue(all('-C-' in p['id'] and not p['id'].endswith('2510006') for p in r['samples']))
        self.assertTrue(all(p['source'].startswith('https://')for p in r['samples']))

    def test_docx_tex(self):
        self.assertEqual((self.review/'scripts/scan_paper.py').read_bytes(),(self.anatomy/'scripts/scan_paper.py').read_bytes())
        word=self.root/'test.docx'
        with ZipFile(word,'w') as f:
            f.writestr('word/document.xml','<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:body><w:p><w:r><w:t>We fit a curve.</w:t></w:r></w:p></w:body></w:document>')
        tex=self.root/'demo.tex'
        tex.write_text('\\section{Validation}\nWe calculate MAE on a test set. % benchmark\n',encoding='utf8')
        self.cli(self.anatomy/'scripts/scan_paper.py',word,tex,'--out','z')
        a,b=self.result('z','anatomy')['papers']
        self.assertEqual(a['signals']['mechanism'],['¶1'])
        self.assertEqual(b['signals']['test'],['L2'])
        self.assertNotIn('compare',b['signals'])

    def test_pdf_physical_pages(self):
        try:import pymupdf
        except ImportError:self.skipTest('optional PDF engine')
        f=self.root/'sample.pdf'
        with pymupdf.open() as doc:
            doc.new_page()
            doc.new_page().insert_text((40,80),'Data from local stations informed our regression. We fit a seasonal model.')
            doc.save(f)
        self.cli(self.anatomy/'scripts/scan_paper.py',f,'--out','z')
        a=self.result('z','anatomy')['papers'][0]
        self.assertEqual(a['sparse'],[1])
        self.assertTrue(a['signals']['source'][0].startswith('p.2/'))

    def test_qualified_claims_and_intervals(self):
        self.src.write_text(
            '# Validation\nBrier score was 0.12 with a 95% bootstrap interval.\n'
            'The 95% interval for the difference in Brier scores includes zero.\n'
            'A bootstrap interval was obtained by resampling entire matches.\n'
            '# Limitations\nThe comparison does not establish that momentum causes a player to win a point. '
            'The size and direction of the observed change may not generalize to other tournaments.\n'
            'We cannot infer a causal effect. The difference was not statistically significant.\n'
            '现有证据不足以证明该因素导致胜利。结论不能直接外推。\n'
            'The model may not generalize to Spain, but it generalizes to Brazil.\n'
            'This proves that momentum causes a win.\n',encoding='utf8')
        self.cli(self.review/'scripts/review.py',self.src,'--out','context')
        r=self.result('context','review')
        self.assertEqual(r['draft']['signals']['metric'],['L2','L3'])
        self.assertEqual(r['draft']['signals']['uncertainty'],['L2','L3','L4'])
        self.assertEqual([x['at']for x in r['flags']if x['key']=='causal'],['L10'])
        self.assertEqual([x['at']for x in r['flags']if x['key']=='test'],['L9'])
        self.assertFalse(any(x['key']=='significance' for x in r['flags']))


if __name__=='__main__':unittest.main()
