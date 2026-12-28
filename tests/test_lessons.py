"""Content and navigation contracts, including every citation in the Chinese reader."""
import re,json,unittest
from unittest.mock import patch
from app import server
from app.narrative import collections,markdown
from app.principles import principles
from app.ranking import cases
from tools.build_reader import web
class Reader(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client=server.app.test_client()
        cls.index=cls.client.get('/api/catalog').json
        cls.lessons={m['id']:m['lecture'] for m in cls.index['methods']}
        cls.guides=cls.index['guides']

    def test_coverage(self):
        self.assertEqual({c['id'] for c in cases()},set(self.guides))
        self.assertEqual(set(self.lessons),set(collections('methods/lectures')))
        self.assertEqual(len(self.lessons),85)
        self.assertEqual(len(self.guides),148)
        for k,v in self.lessons.items():
            with self.subTest(lesson=k):
                self.assertGreaterEqual(len(v['steps']),4)
                self.assertGreaterEqual(len(v['ask']),3)
                self.assertTrue(all(v[x] for x in ('title','story','setup','example','check','cn','en','avoid')))
                self.assertGreater(len(v['en'].split()),54)
                self.assertGreaterEqual(len(re.findall(r'[\u4e00-\u9fff]',str(v))),1200)
                for s in v['steps']:
                    self.assertTrue(all(s[x] for x in ('title','why','math','read')))
    def test_all_source_ranges(self):
        for key,v in self.guides.items():
            with self.subTest(problem=key):
                rows=self.client.get('/api/question/'+key+'?rows=1').json['rows']
                ids={r['id'] for r in rows}
                self.assertGreaterEqual(len(v['parts']),3)
                self.assertTrue(all(v[x].strip() for x in ('lead','title','route','finish')))
                self.assertIn('→',v['route'])
                for p in v['parts']:
                    self.assertIn(p['method'],self.lessons)
                    self.assertTrue(p['body'].strip())
                    self.assertRegex(p['refs'],r'^R\d+(?:–R\d+)?(?:、R\d+(?:–R\d+)?)*$')
                    for a,b in re.findall(r'R(\d+)(?:–R(\d+))?',p['refs']):
                        self.assertLessEqual(int(a),int(b or a))
                        for i in range(int(a), int(b or a)+1):
                            self.assertIn('R'+str(i),ids)
    def test_reading_copy(self):
        for c in self.index['cases']:
            k=c['id'];g=self.guides[k]
            text=markdown(dict(key=k,title=c['title'],guide=g,ranking=dict(case=c)))
            self.assertTrue(text.startswith('# '+g['title']))
            self.assertIn(g['lead'],text)
            self.assertIn('[查证附册](evidence.md)',text)
            order=[text.index('## '+p['title']) for p in g['parts']]
            self.assertEqual(order,sorted(order))
    def test_general_principles(self):
        notes=principles()
        self.assertEqual(set(notes),set(self.lessons))
        self.assertEqual(notes,{m['id']:m['theory'] for m in self.index['methods']})
        for key,note in notes.items():
            with self.subTest(method=key):
                self.assertNotEqual(note['title'],self.lessons[key]['title'])
                for field in ('cn','en','ask','check'):
                    self.assertNotEqual(note[field],self.lessons[key][field])
                self.assertEqual(len(note['ask']),3)
                self.assertGreaterEqual(len(note['steps']),4)
                self.assertGreaterEqual(sum('math' in b for s in note['steps'] for b in s['blocks']),4)
                self.assertTrue(all(s['title'] and any('text' in b for b in s['blocks']) for s in note['steps']))
                self.assertGreater(len(re.findall(r'[\u4e00-\u9fff]',str(note))),700)
        for term in ('mathrm{VIF}',r'\hat\beta=(X^\top X)^{-1}',r'\mathrm{RMSE}',r'\bar R^2'):
            self.assertIn(term,str(notes['regression']).replace('\\\\','\\'))
    def test_offline_book(self):
        with self.client.get('/files/guide/美赛读题与算法讲义.html') as r:
            self.assertEqual(r.status_code,200)
            body=r.data.decode()
        self.assertNotIn('<script src=',body)
        self.assertNotIn('http://127.0.0.1',body)
        self.assertEqual(body.count('data:font/woff2;base64,'),20)
        data=json.loads(re.search(r'id="contents">(.*?)</script>',body).group(1))
        self.assertEqual({m['id']:m['lecture'] for m in data['methods']},self.lessons)
        self.assertEqual({m['id']:m['theory'] for m in data['methods']},principles())
        self.assertEqual({c['id']:c['guide'] for c in data['cases']},self.guides)
        self.assertNotIn('papers',data)
        self.assertTrue(all('file' not in c for c in data['cases']))
        self.assertTrue(all(x in body for x in ('互动演算','导出讲义','读算法','如何把这段推理写进论文')))
    def test_widgets(self):
        code=(web/'live.js').read_text('utf8')
        self.assertEqual(set(re.findall(r'ranges\.(\w+)=\{',code)),{'ahp','entropy','topsis','regression','ga','simulated_annealing'})
        self.assertEqual((web/'katex.min.css').read_text('utf8').count('@font-face'),20)
        for s in re.findall(r'url\(([^)]+)\)',(web/'katex.min.css').read_text('utf8')):
            self.assertTrue((web/s).is_file(),s)
    def test_check_local_model_numbers_and_missing_evidence(self):
        from app import ai
        rows=[dict(id='R1',kind='task',page=1,text='预测下周每站客流。'),
              dict(id='R2',kind='context',page=1,text='决定怎样调车，限制额外里程。')]
        mock={'result':dict(goal='让乘客赶上班。',tasks=[dict(evidence='R1',task='几点派车？',approach='在 7:30 派车。',output='客流增加 15%。')],blind_spot='天气',check='实测')}
        with patch.object(ai,'ask',return_value=mock) as ask:
            result=ai.plan(''.join(r['text'] for r in rows),'local',rows)
        self.assertIn('限制额外里程',ask.call_args.args[1])
        self.assertIn('R2',ask.call_args.args[2]['properties']['tasks']['items']['properties']['evidence']['enum'])
        self.assertEqual(result['unlinked'],['R2'])
        self.assertEqual(set(result['new_numbers']),{'7:30','15%'})

    def test_problem_analysis_endpoint_removed(self):
        response=self.client.post('/api/run/problem',data={'text':'预测下周每站客流。'},headers={'X-MCM':'local'})
        self.assertEqual(response.status_code,404)
if __name__=='__main__':unittest.main()
