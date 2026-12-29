"""Exercise the two writing skills from isolated folders, without repository imports."""
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest


class PortableWritingTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        td = tempfile.TemporaryDirectory()
        cls.addClassCleanup(td.cleanup)
        cls.root = Path(td.name)/"独立 skill"
        src = Path(__file__).resolve().parents[1]/'skills'
        for key in ('edit','expressions'):
            shutil.copytree(src/f'mcm-{key}', cls.root/key, ignore=shutil.ignore_patterns('__pycache__'))

    def run_command(self,kind,*args,code=0):
        entry = 'check_edit.py' if kind=='edit' else 'find.py'
        result = subprocess.run([sys.executable,'-I','-X','utf8','scripts/'+entry,*args],
                                cwd=self.root/kind, capture_output=True,timeout=10)
        self.assertEqual(result.returncode, code, result.stderr.decode('utf8','replace'))
        return json.loads(result.stdout) if code!=2 else None

    def find(self,*args,**kwargs):
        return self.run_command('expressions',*args,**kwargs)

    def audit(self,old,new,code=1):
        paths=[self.root/'before.txt',self.root/'after.txt']
        for p,t in zip(paths,[old,new]):
            p.write_text(t,encoding='utf8')
        return self.run_command('edit',*paths,'--strict','--term','ridge regression',code=code)

    def test_edit_sample(self):
        record=self.run_command('edit','references/before.txt','references/after.txt','--strict')
        self.assertEqual(record['issues'],[])
        self.assertIn('utilized',record['diff'])

    def test_fact_markers(self):
        a=r'Model A may not outperform Model B for $2x$ (−2.5 km, 45%, 45%) \cite{Alpha}.'
        b=r'Model B significantly outperformed Model A for $2y$ (+2.5 m, 45%) \cite{Beta}.'
        changes=self.audit(a,b)['issues'][0]['signals']
        self.assertTrue({'scope','certainty','quantity','citation','formula','subject'}<=set(changes))
        self.assertIn('−2.5 km',changes['quantity']['missing'])
        self.assertIn('45%',changes['quantity']['missing'])
        self.assertTrue(changes['subject']['reordered'])

    def test_order_and_term(self):
        signals=self.audit('For ridge regression, MAE fell from 8 to 7 [4].',
                           'For linear regression, MAE fell from 7 to 8 [4].')['issues'][0]['signals']
        self.assertTrue(signals['quantity']['reordered'])
        self.assertIn('term',signals)
        self.assertIn('direction',self.audit('MAE rose.','MAE fell.')['issues'][0]['signals'])
        self.assertFalse(self.audit('We utilized 3 km [8].','We used 3 km [8].',0)['issues'])

    def test_refuse_overwrite(self):
        p=self.root/'edit/references/after.txt'
        orig=p.read_bytes()
        self.run_command('edit','references/before.txt',p,'--out',p,code=2)
        self.assertEqual(p.read_bytes(),orig)

    def test_similar_meanings(self):
        for q,expected in [('权重调来调去，跑第一名的始终是一个方案','f7d78d3af81e8b'),
                          ('参数调了半天，排位还是一样','f16bcb96f6fbc4'),
                          ('参数调了好几遍，数值差不多','f26d97d2dc881b'),
                          ('平均等候时间降到了五分钟','fec35f1fa117a1'),
                          ('平均等候时间少了四分钟','fa3b2becdbf9b2')]:
            item=self.find(q,'--limit','1')['items'][0]
            self.assertEqual(item['id'],expected)
            self.assertEqual(len(item['variants']),3)
        self.assertFalse(self.find('我想吃冰淇淋')['items'])

    def test_slots_methods_terms(self):
        opts=['--id','fa3b2becdbf9b2','--set','指标=Mean waiting time']
        self.assertEqual(self.find(*opts)['items'][0]['unfilled'],['幅度'])
        row=self.find(*opts,'--set','幅度=4 minutes')['items'][0]
        self.assertFalse(row['unfilled'])
        self.assertTrue(all('4 minutes' in item['en'] for item in row['variants']))
        self.find(*opts,'--set','终值=4 minutes',code=2)
        self.assertEqual(self.find('粒子群','--mode','method')['items'][0]['id'],'mpso')
        self.assertIn('forest',self.find('随机森林','--mode','term')['items'][0]['en'])
        self.assertTrue(self.find('compared with','--mode','usage')['items'][0]['example'])

    def test_data_scope(self):
        root=self.root/'expressions/references'
        frames=[json.loads(x) for x in (root/'frames.jsonl').read_text('utf8').splitlines()]
        self.assertEqual(len({x['id'] for x in frames}),498)
        self.assertEqual(sum('method' in x for x in frames),85)
        self.assertFalse(any(('paper' in x or 'examples' in x) for x in frames))
        index=json.loads((root/'usage.json').read_text('utf8'))
        self.assertTrue(all(len(row[0].split())<=6 for row in index['items']))
        self.assertEqual(sum(row[1] for row in index['items']),17096)
        for k in ['edit','expressions']:
            skill=self.root/k/'SKILL.md'
            for link in re.findall(r'\]\(([^)]+)\)',skill.read_text('utf8')):
                self.assertTrue((skill.parent/link).is_file(),link)


if __name__=='__main__':
    unittest.main()
