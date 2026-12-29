"""Run the detached skills against independent examples, with no checkout on PYTHONPATH."""
import csv
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

from app.principles import principles


class TestOfflineSkills(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.work=Path(tmp.name)
        source=Path(__file__).resolve().parents[1]/'skills'
        for n in ('mcm-results','mcm-acceptance'):
            shutil.copytree(source/n,self.work/n,ignore=shutil.ignore_patterns('__pycache__'))
        self.results=self.work/'mcm-results'
        self.accept=self.work/'mcm-acceptance'

    def call(self,root,script,*args,code=0):
        cmd=[sys.executable,'-B','-X','utf8','scripts/'+script+'.py',*map(str,args)]
        run=subprocess.run(cmd,cwd=root,env={**os.environ,'PYTHONPATH':''},
                           text=True,encoding='utf8',capture_output=True,timeout=45)
        self.assertEqual(run.returncode,code,(cmd,run.stdout,run.stderr))
        return run.stdout

    def test_locally_linked_evidence(self):
        for root in (self.results,self.accept):
            for doc in root.rglob('*.md'):
                for link in re.findall(r'\]\(([^)]+)\)',doc.read_text('utf8')):
                    self.assertTrue((doc.parent/link).is_file(),(doc.name,link))
        cards=json.loads((self.accept/'references/methods.json').read_text('utf8'))
        methods=principles()
        self.assertEqual(set(cards),set(methods))
        self.assertEqual(len(methods),85)
        for key,card in cards.items():
            self.assertEqual(card['evidence'],methods[key]['ask'])
            self.assertEqual(card['checks'],methods[key]['check'])
        query=json.loads(self.call(self.accept,'review','method','random_forest'))
        self.assertEqual(query['checks'],methods['random_forest']['check'])
        inventory=json.loads(self.call(self.accept,'review','inventory','assets'))
        self.assertTrue(any(x['file']=='predictions.csv' and len(x['sha256'])==64 for x in inventory))

    def test_receipts(self):
        fixture=self.accept/'assets/receipt.json'
        response=json.loads(fixture.read_text('utf8'))
        batch={'schema':'mcm.acceptance/1','id':response['id'],'rows':[{'id':a['id']} for a in response['items']]}
        self.assertEqual(len(batch['rows']),2)
        src=self.work/'source.json'
        src.write_text(json.dumps(batch),'utf8')
        data=json.loads(self.call(self.accept,'review','validate',src,fixture))
        self.assertEqual(data['verdicts'],{'fix':1,'unknown':1})
        src.write_text(json.dumps({**response,'items':[{'id':v['id']} for v in response['items']]}),'utf8')
        self.call(self.accept,'review','validate',src,fixture)
        first,second=response['items']
        for changes in ({'id':'unrelated'}, {'items':[first]}, {'items':[first,first]},
                        {'items':[dict(first,evidence=' '),second]}, {'items':[dict(first,verdict='x'),second]}):
            reply=self.work/'reply.json'
            reply.write_text(json.dumps({**response,**changes}),'utf8')
            self.call(self.accept,'review','validate',src,reply,code=2)

    def test_independent_recomputation(self):
        def calc(*args,code=0):
            output=self.call(self.accept,'recheck',*args,code=code)
            if code!=2:
                return json.loads(output)
        pred=('prediction','assets/predictions.csv')
        calc(*pred,code=2)
        valid=calc(*pred,'--split','test','--claim','rmse=0.8165','--atol','0.00005')
        self.assertEqual(valid['used'],3)
        self.assertAlmostEqual(valid['model']['mae'],2/3)
        self.assertAlmostEqual(valid['baseline']['mae'],1/3)
        wrong=calc(*pred,'--split','test','--claim','mae=0.125',code=1)
        self.assertAlmostEqual(wrong['issues'][0]['recomputed'],2/3)
        rows=calc('constraints','assets/constraints.csv',code=1)
        self.assertEqual(rows['issues'],[{'line':3,'case':'peak','constraint':'total-cost','violation':8}])
        data=self.work/'measure.csv'
        for task,header,yes,no in [
                ('history','seed,iteration,direction,best_so_far','1,1,min,2\n1,2,min,1','2,1,max,4\n2,2,max,3'),
                ('markov','from_state,to_state,probability','a,a,0.2\na,b,80%','a,a,0.2\na,b,0.81'),
                ('topsis','d_plus,d_minus,closeness','2,3,0.6','0,0,0'),
                ('constraints','case,constraint,lhs,op,rhs','s,min,3,>=,2','s,min,1,>=,2')]:
            for code,s in enumerate([yes,no]):
                data.write_text(header+'\n'+s,'utf8')
                out=calc(task,data,code=code)
                self.assertEqual(bool(out['issues']),bool(code))
        data.write_text('y_true,y_pred\npositive,negative\nnegative,negative','utf8')
        calc('labels',data,'--claim','accuracy=50%')
        data.write_text('y_true,y_pred\n1,nan','utf8')
        calc('prediction',data,code=2)

    def test_overlap_diagnostic_keeps_test_rows(self):
        path=self.work/'split.csv'
        path.write_text('id,split,y_true,y_pred\na,train,1,1\na,test,2,3\nb,test,4,6\n','utf8')
        args=('recheck','prediction',path,'--split','test')
        out=json.loads(self.call(self.accept,*args,'--claim','rmse=0.30',code=1))
        self.assertEqual(out['used'],2)
        self.assertAlmostEqual(out['model']['rmse'],(5/2)**0.5)
        self.assertEqual([i['metric'] for i in out['issues']],['rmse'])
        pair=out['partition_ids']['pairs'][0]
        self.assertEqual(pair,{'partitions':['train','test'],'overlap_count':1,
                               'examples':[{'id':'a','lines':[2,3]}]})
        self.assertTrue(out['warnings'])
        self.assertEqual(json.loads(self.call(self.accept,*args))['issues'],[])
        path.write_text('id,split,y_true,y_pred\na,train,1,1\nb,test,0,1\nb,test,0,0\n','utf8')
        control=json.loads(self.call(self.accept,'recheck','labels',path,'--split','test'))
        self.assertEqual(control['partition_ids']['pairs'][0]['overlap_count'],0)
        self.assertFalse(control['warnings'])
        self.assertEqual(control['model']['accuracy'],0.5)

    def test_results_detached_and_paired(self):
        src=self.results/'assets/observations.csv'
        out=self.work/'analysis'
        self.call(self.results,'results',src,'--actual','actual','--predicted','predicted','--baseline','baseline',
                  '--time-col','date','--group','site','--out',out)
        with (out/'metrics.csv').open(encoding='utf-8-sig') as stream:
            record=next(r for r in csv.DictReader(stream) if (r['scope'],r['slice'])==('split','test'))
        self.assertEqual(int(record['excluded']),1)
        self.assertAlmostEqual(float(record['model_mae']),1)
        self.assertAlmostEqual(float(record['model_rmse']),(5/3)**0.5)
        self.assertAlmostEqual(float(record['improvement_pct']),25)
        self.assertEqual(int(record['model_mape_n']),2)
        input_file=out/'residuals.csv'
        def paired(*args,code=0):
            val=self.call(self.results,'paired',input_file,*args,code=code)
            if code==0:
                return json.loads(val)
        grouped=paired('--cluster','group','--split','test')
        self.assertEqual(grouped['excluded_source_rows'],['6'])
        self.assertEqual(grouped['n_units'],2)
        self.assertEqual(grouped['delta_mae_baseline_minus_model'],0.75)
        self.assertEqual(grouped['drop_one_range'],[-0.5,2])
        byrow=paired('--independent-rows','--split','test')
        self.assertAlmostEqual(byrow['delta_mae_baseline_minus_model'],1/3)
        paired('--independent-rows',code=2)
        paired('--cluster','group','--split','bad',code=2)
        self.call(self.results,'results',src,'--actual','actual','--predicted','actual','--out',out,code=2)
        self.assertTrue((out/'results_en.md').is_file())

    def test_xlsx_inspection(self):
        from openpyxl import Workbook
        book=Workbook()
        sheet=book.active
        sheet.title='validation'
        sheet.append(['actual','predicted'])
        sheet.append([2,3])
        path=self.work/'table.xlsx'
        book.save(path)
        data=json.loads(self.call(self.results,'results',path,'--sheet','validation','--inspect'))
        self.assertEqual(data['columns'],['actual','predicted'])


if __name__=='__main__':
    unittest.main()
