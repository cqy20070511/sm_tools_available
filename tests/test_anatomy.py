"""Audit every structural locator without requiring private PDFs for a normal checkout."""
from pathlib import Path
import unittest

from tools.build_anatomy import (LIB, ROOT, CACHE, FIG, INDEX, HEADINGS, CLUES, METHODS,
                                 RX_METHODS, RX_CLUES, file_for, read, analyze, role_of)


class PaperAnatomyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.db=read(INDEX)
        cls.papers=cls.db['papers']
        cls.catalog={p['id']:p for p in read(LIB/'catalog.json')}
        cls.allowed={k['id']for f in ('catalog','extended') for k in read(ROOT/f'methods/{f}.json')}

    def test_scope(self):
        self.assertEqual(self.db['schema'],1)
        expected={k for k,x in self.catalog.items() if x['access'] in {'author_local','filename_index'}}
        self.assertEqual(set(self.papers),expected)
        self.assertEqual(self.allowed,set(METHODS))
        for k in self.db['external']:
            self.assertEqual(self.catalog[k]['access'],'author_link')
            self.assertNotIn(k,self.papers)
        for r in read(LIB/'close_reading.json'):
            self.assertTrue(set(r['pages'])<=set(range(1,self.papers[r['id']]['pages']+1)))

    def test_all_page_locations(self):
        # Limit fields to categorical labels, counters and numeric pointers, never text or PDF excerpts.
        for k,r in self.papers.items():
            self.assertLessEqual(set(r),{'pages','read','ocr','heads','methods','clues','tables','figures'})
            valid=set(range(1,r['pages']+1))
            self.assertTrue(r['heads'],k)
            self.assertGreaterEqual(r['read'],0)
            self.assertLessEqual(r['read']+len(r['ocr']),r['pages'])
            self.assertLessEqual(set(r['ocr']+r['tables']),valid)
            for n,labels in r['heads'].items():
                self.assertIn(int(n),valid)
                self.assertLessEqual(set(labels),set(HEADINGS))
            for source,tags in [('methods',METHODS),('clues',CLUES)]:
                for key,pages in r[source].items():
                    self.assertIn(key,tags)
                    self.assertTrue(set(pages)<=valid)
                    self.assertEqual(pages,sorted(set(pages)))
            for n,kind,suffix,review in r.get('figures',[]):
                self.assertIn(n,valid)
                self.assertIn(kind,self.db['kinds'])
                self.assertRegex(suffix,r'^\d{3}-[sr]?\d+$')
                self.assertIn(review,{0,1,2})

    def test_search_rules(self):
        self.assertTrue(RX_METHODS['ga'].search('genetic algorithm'))
        self.assertFalse(RX_METHODS['ga'].search('galaxy GA galaxy'))
        self.assertTrue(RX_CLUES['bridge'].search('using the results of the first model'))
        self.assertIsNone(role_of((132,144,12,0,'In this section, we discuss limitations of our model'),12,False))
        self.assertEqual(role_of((132,144,13,1,'3.4 Validation of our model'),12,False),'validation')
        self.assertEqual(role_of((132,144,13,1,'3.4 模型验证'),12,False),'validation')
        self.assertEqual(role_of((98,114,12,0,'1. Introduction'),12,False),'intro')

    @unittest.skipUnless((FIG/'index.json').is_file(),'Local image corpus only')
    def test_every_local_figure(self):
        expected={(x['file'],x['id'],x['page'],x['kind'])for x in read(FIG/'index.json')['items']}
        actual={(k+'-'+suffix,k,n,kind)for k,o in self.papers.items()for n,kind,suffix,_ in o.get('figures',[])}
        actual.update((k+'-'+suffix,k,n,kind)for k,o in self.db['external'].items()for n,kind,suffix,_ in o)
        self.assertEqual(expected,actual)

    @unittest.skipUnless((CACHE/'2026-B-2600039.gz').is_file(),'Private text cache only')
    def test_reextraction(self):
        for pid in ('2026-B-2600039','2025-A-2524491','2025-C-2514137','2025-A-2500836'):
            if not (CACHE/(pid+'.gz')).is_file():continue
            if self.papers[pid]['ocr'] and not (CACHE/'ocr'/(pid+'.gz')).is_file():continue
            _,obj=analyze(self.catalog[pid])
            obj['heads']={str(k):v for k,v in obj['heads'].items()}
            self.assertEqual(obj,{k:v for k,v in self.papers[pid].items() if k!='figures'})


if __name__=='__main__':
    unittest.main()
