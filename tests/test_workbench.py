"""Contract tests for the integrated local API. Never write into the user's job history."""
import json,io,unittest,tempfile
from pathlib import Path
from unittest.mock import patch
from app import server

class Workbench(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        root=server.ROOT/'output'
        root.mkdir(exist_ok=True)
        cls.temp=tempfile.TemporaryDirectory(dir=root)
        cls.dest=patch.object(server,'OUTPUT',Path(cls.temp.name))
        cls.dest.start()
        cls.c=server.app.test_client()
        cls.d=cls.c.get('/api/catalog').json
    @classmethod
    def tearDownClass(cls):
        cls.dest.stop()
        cls.temp.cleanup()
    def run_job(self,op,options,path=None):
        fields={'options':json.dumps(options)}
        if path:fields['file']=(io.BytesIO((server.ROOT/path).read_bytes()),Path(path).name)
        r=self.c.post('/api/run/'+op,data=fields,headers={'X-MCM':'local'})
        self.assertEqual(r.status_code,200,r.json.get('error') if r.is_json else str(r.status_code))
        if op not in ('render','columns'):
            self.assertEqual(r.json['type'],op)
            self.assertIn(r.json['id'],[x['id'] for x in self.c.get('/api/history').json])
            for item in r.json['files']:
                with self.c.get('/files/'+item['path']+'?download=1') as f:
                    self.assertEqual(f.status_code,200,item)
                    self.assertEqual(len(f.data),item['bytes'])
            self.last_job=r.json
            return self.last_job['data']
        return r.json
    def test_catalog(self):
        for key,n in {'cases':148,'methods':85,'papers':713,'resources':65,'phrases':30,'types':6}.items():
            self.assertGreaterEqual(len(self.d[key]),n)
        for item in self.d['docs']:self.assertTrue(item['exists'],item)
        self.assertTrue(all(self.d['installs'].values()))
        for c in self.d['cases']:self.assertTrue(self.c.get('/api/question/'+c['id']).json['text'])
    def test_boundaries(self):
        self.assertEqual(self.c.post('/api/run/edit').status_code,403)
        self.assertEqual(self.c.post('/api/run/edit',json={},headers={'Origin':'https://other.invalid','X-MCM':'local'}).status_code,403)
        for f in ['.git/config','app/server.py','../../README.md','library/tmp/README.md','workbench.py']:
            self.assertEqual(self.c.get('/files/'+f).status_code,404)
        self.assertNotIn('<script',self.run_job('render',{'text':'<script>alert(1)</script>'})['html'])
    def test_retired_problem_analysis(self):
        self.assertEqual(self.c.post('/api/run/problem',json={'key':'2025C'},headers={'X-MCM':'local'}).status_code,404)
        self.assertEqual(self.c.get('/api/question/2025C').status_code,200)
    def test_method(self):
        x=self.c.get('/api/example/ode').json
        self.assertTrue(self.run_job('method',{'method':'ode','params':x})['output'])
    def test_task_context(self):
        from app.problem import analyze
        a=analyze(key='2025C')
        cards={k['row']:k['intent'] for k in a['cards']}
        self.assertNotIn('R14',cards)
        self.assertEqual(cards['R17'],'predict')
        self.assertEqual(cards['R21'],'predict')
        b=analyze(key='2026C')
        self.assertEqual(next(x['kind'] for x in b['rows'] if x['id']=='R25'),'constraint')
        self.assertNotIn('R25',[x['row'] for x in b['cards']])
    def test_layout_review(self):
        a=self.run_job('layout',{'team':'2734567','problem':'D','used_ai':'yes'},'writing/demo.pdf')
        self.assertEqual(len(a['thumbnails']),3);self.assertNotIn('comparison',a);self.assertTrue(a['small_fonts'])
        d=self.run_job('review',{'problem':'D'},'writing/demo.pdf')
        self.assertGreater(d['summary']['urgent'],0);self.assertNotIn('issues',d)
        self.assertTrue(any(n['reference'] for n in d['notes']))
        peers=[next(p['id'] for p in self.d['papers'] if p.get('features') and p['problem']==k) for k in 'BC']
        b=self.run_job('review',{'question':'2024C','ids':peers,'text':'Summary\nWe utilized a very accurate model. This proves that momentum causes a win.'})
        self.assertEqual(set(b['comparison']['sample_ids']),set(peers))
        self.assertTrue(b['coverage'])
        self.assertTrue(any(n['kind']=='原句改写候选' for n in b['notes']))
    def test_lab_chart(self):
        f='lab/example/lake_ontario.csv'
        self.assertIn('actual',self.run_job('columns',{},f)['columns'])
        a=self.run_job('lab',{'group':'season','actual':'actual','predicted':'predicted','baseline':'baseline','unit':'m','time_col':'date','target':'actual'},f)
        self.assertTrue(a['html'])
        c=self.d['figures']['charts'][0]
        d=self.run_job('chart',dict(chart=c['id'],style='journal',sample=c['sample'],mapping=c['mapping']))
        self.assertTrue(d['image'].endswith('.png'))
        k=self.d['artwork']['kinds'][0]
        y=self.run_job('illustrate',dict(text=k['example'],kind=k['id'],style='ocean'))
        self.assertTrue(y['image'].endswith('.png'))
    def test_edit_log(self):
        r=self.run_job('edit',dict(text='It is important to note that we utilized 10 observations [2].'))
        self.assertTrue(r['findings']);self.assertIn('10',r['anchors'])
        r=self.run_job('disclosure',{'manual':{'model':'Example','purpose':'Testing','verification':'Recalculated.'}})
        self.assertIn('Recalculated.',r['text'])
    def test_versions(self):
        from writing.review import review
        before,after=[review(path=server.ROOT/f'writing/tennis-v{i}.txt',problem='C') for i in (1,2)]
        self.assertGreater(before['summary']['urgent'],after['summary']['urgent'])
        self.assertFalse(any(n['title']=='证据能否支持断言' for n in after['notes']))
        self.assertTrue(next(x['count'] for x in after['signals'] if x['id']=='aim'))

if __name__=='__main__':
    unittest.main()
