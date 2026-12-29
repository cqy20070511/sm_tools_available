"""Run in a dedicated process to keep the desktop Flask singleton untouched."""
import tempfile,time,json,sys,unittest,io
from pathlib import Path
from app import team
from app.server import app
from tools.build_team import build

origin='http://127.0.0.1:8788'
H={'Origin':origin,'X-MCM':'local'}
class Team(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp=tempfile.TemporaryDirectory()
        team.DATA=Path(cls.tmp.name)
        build()
        team.configure(app,origin,True)
        app.config['SERVER_NAME']='127.0.0.1:8788'
    @classmethod
    def tearDownClass(cls):cls.tmp.cleanup()
    def job(self,c):
        r=c.post('/api/run/edit',data={'options':json.dumps(dict(text='The model predicts a small change in energy use.'))},headers=H)
        self.assertEqual(r.status_code,202)
        for i in range(200):
            a=c.get('/api/team/tasks/'+r.json['ticket'])
            if a.status_code!=202:break
            time.sleep(.05)
        self.assertEqual(a.status_code,200,a.data[:160])
        return a.json
    def test_open_access(self):
        c=app.test_client()
        with c.get('/') as r:
            self.assertEqual(r.status_code,200)
            self.assertNotIn(b'teamForm',r.data)
        self.assertEqual(c.get('/api/history').json,[])
        self.assertEqual(c.get('/api/catalog').status_code,200)
        self.assertEqual(c.get('/api/expressions').status_code,200)
        self.assertEqual(c.get('/files/.team/visitor.key').status_code,404)
        self.assertEqual(c.post('/api/team/login',headers=H,json={}).status_code,404)
        self.assertEqual(c.post('/api/run/edit',json={}).status_code,403)
    def test_isolation(self):
        a=app.test_client();b=app.test_client()
        a.get('/api/history')
        job=self.job(a)
        self.assertEqual(a.get('/api/history').json[0]['id'],job['id'])
        for path in ['/api/history/'+job['id'],'/files/'+job['files'][0]['path']]:
            with a.get(path) as response:self.assertEqual(response.status_code,200)
            self.assertEqual(b.get(path).status_code,404)
        self.assertEqual(b.get('/api/history').json,[])
    def test_paper_and_search(self):
        c=app.test_client()
        for api in ['layout','review','search']:
            if api=='search':
                result=c.post('/api/expressions/search',json={'text':'怎么调参数排名都没变'},headers=H)
                self.assertEqual(result.status_code,200)
                # The public edition omits excerpts that require the local corpus.
                expected = 19552 if (team.ROOT / 'writing/phrasebook.json').is_file() else 19049
                order = result.json['parts'][0]['usage']['order']
                self.assertEqual(sorted(order), list(range(expected)))
                continue
            r=c.post('/api/run/'+api,headers=H,data={'options':'{"problem":"D"}','file':(io.BytesIO((team.ROOT/'writing/demo.pdf').read_bytes()),'sample.pdf')})
            self.assertEqual(r.status_code,202)
            for i in range(600):
                a=c.get('/api/team/tasks/'+r.json['ticket'])
                if a.status_code!=202:break
                time.sleep(.05)
            self.assertEqual(a.status_code,200,a.data[:100])
            key=a.json['id']
            with c.get('/read/output/'+key+'/analysis.md') as resp:self.assertEqual(resp.status_code,200)
if __name__=='__main__':unittest.main()
