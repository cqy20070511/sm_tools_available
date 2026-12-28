import unittest, json, re, csv
from collections import Counter
from app import server
from writing.expression_search import index, units, SLOT, HERE, normalize_zh
from tools.build_expressions import add_pairs, read, ROOT

class Expressions(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.idx=index()
        cls.client=server.app.test_client()
        cls.pack=cls.client.get('/api/expressions').json
        cls.items={p['id']:p for p in cls.pack['pairs']}

    def frame(self,text):
        result=self.idx.rank(text)
        hit=next(x for x in result['hits'] if self.items[x['id']]['kind']=='frame')
        return self.items[hit['id']],hit

    def english(self,text):
        p,h=self.frame(text)
        return SLOT.sub(lambda m:h['fields'].get(m[1],{}).get('en') or m[0],p['en'])

    def test_source_coverage(self):
        papers={p['id']:p for p in self.pack['papers'] if p['count']}
        self.assertEqual(set(papers),{x['id'] for x in read(ROOT/'library/catalog.json') if x['features']})
        self.assertEqual(self.pack['count'],sum(p['count'] for p in papers.values()))
        originals=[x for x in self.items.values() if x['kind']=='original']
        self.assertEqual(Counter(x['paper'] for x in originals),Counter({k:v['count'] for k,v in papers.items()}))
        self.assertEqual(len(originals),self.pack['count'])
        self.assertEqual(len({x['en'] for x in originals}),self.pack['unique'])
        self.assertEqual(sum(len(x['bits']) for x in originals),self.pack['bitCount'])
        self.assertEqual(sum(bool(x.get('frame') or x['bits']) for x in originals),self.pack['extracted'])
        self.assertEqual(sum(bool(x.get('frame')) for x in originals),self.pack['frameCount'])
        self.assertGreater(self.pack['extracted'],.8*len(originals))
        self.assertEqual(len(self.items),len(self.pack['pairs']))
        for x in originals:
            self.assertTrue(x['note'] and x['zh'] and x['en'] and x['related'])
            self.assertTrue(1<=x['page']<=papers[x['paper']]['pages'])
            self.assertTrue(all(self.items[j]['kind']=='frame' for j in x['related']))
            self.assertRegex(x['zh'],'[一-龥]')
            self.assertTrue(all(a in x['en'] and b for a,b in x['bits']))
            if 'frame' in x:
                f=x['frame']
                self.assertEqual(Counter(re.findall(r'\b[XYZMN]\b',f['en'])),Counter(re.findall('[XYZMN]',f['zh'])))
                self.assertEqual(set('XYZMN'[:len(f['names'])]),set(re.findall('[XYZMN]',f['zh'])))
        for style in self.pack['styles']:
            self.assertEqual(style['papers'],len(style['hits']))
            self.assertEqual(style['sentences'],sum(style['hits'].values()))
            self.assertTrue(set(style['hits'])<=set(papers))
        saved=ROOT/'tmp/source_rows.json'
        if saved.exists():
            corpus=read(saved)
            rebuilt=add_pairs(corpus)
            self.assertEqual({x['id']:(x['zh'],x['en']) for x in rebuilt},{k:(x['zh'],x['en']) for k,x in self.items.items()})

    def test_corpus_alignment_and_export(self):
        assert self.idx.model is not None
        self.assertGreaterEqual(len(self.items),500)
        with (HERE/'中英表达对照.csv').open(encoding='utf-8-sig',newline='') as f:
            rows=list(csv.reader(f))
            self.assertEqual(len(rows),len(self.items)+1)
            self.assertTrue(all(len(x)==len(rows[0]) for x in rows))
        originals=[p for p in self.items.values() if p['kind']=='original']
        for p in self.items.values():
            if p['kind']!='frame':continue
            self.assertEqual(set(SLOT.findall(p['zh'])),set(SLOT.findall(p['en'])))
            self.assertEqual(len({p['en'],*(v['en'] for v in p['variants'])}),3)
            self.assertEqual(len(set(p['queries'])),3)
            self.assertTrue(p['refs'])
            for v in p['variants']:self.assertEqual(Counter(SLOT.findall(p['en'])),Counter(SLOT.findall(v['en'])))
            for ref in p['refs']:
                self.assertTrue(any(t['text'] in originals[ref]['en'].lower() for t in p['signals']))
            for ref in p.get('examples',[]):
                self.assertTrue(all(k.lower() in ref['en'].lower() for k in ref['match']))

    def test_search(self):
        s='我们采用多元线性回归预测用电量。我们使用五折交叉验证评估模型性能。与基准模型相比，均方根误差降低了12%。'
        out=self.client.post('/api/expressions/search',json={'text':s},headers={'X-MCM':'local'})
        self.assertEqual(out.status_code,200)
        self.assertEqual(len(out.json['parts']),3)
        self.assertEqual(out.json['version'],self.pack['version'])
        self.assertEqual(sorted(out.json['parts'][0]['sources']),list(range(self.pack['count'])))
        self.assertEqual(self.english(units(s)[0]),'We used multiple linear regression to forecast electricity consumption.')
        self.assertIn('five-fold cross-validation',self.english(units(s)[1]))
        self.assertIn('decreased by 12%',self.english(units(s)[2]))
        self.assertIn('decreased to 12%',self.english('误差下降到12%'))
        self.assertIn('12.5%',self.english('误差降低了百分之十二点五'))
        for h in self.idx.rank('与基准模型相比，误差下降了12%')['hits']:
            self.assertNotIn('基期',h['fields'])
        self.assertIn('in 2025',self.english('与2025年相比，误差下降了12%'))
        self.assertIn('from 12% to 8%, a decrease of 4 percentage points',self.english('误差从12%降至8%，少了4个百分点'))
        self.assertIn('[对象]',self.english('我们采用线性回归预测未知新变量'))
        self.assertEqual(len(units('x=1.5。β=0.8；第二句！')),3)

    def test_paraphrase(self):
        for s,expected in [('别把没填当成零','missing'),('去掉模型的一部分看看准不准确','without'),('这几天数据断了，前后连条线估一下','interpolation'),('相关不等于因果','caus'),('这张图上蓝线先升后降','declined'),('用过去七天的数据算平均数，不包含今天','seven days')]:
            with self.subTest(s=s):self.assertIn(expected,self.english(s))

    def test_spoken_variations(self):
        for s,meaning in [
            ('我把参数调了调，最后排出来还是一样的','没有改变排序'),
            ('谁排第一随权重不同就换了','排名第一的方案发生了变化'),
            ('重算了好几遍第一名都没变','同一个方案'),
            ('手头能用的数据太少了没法把话说死','样本量较小'),
            ('两个东西看着一块儿涨但不能说是一个带着另一个','不足以证明因果'),
            ('别的都不动光改这一个看看结果变不变','每次只改变一个参数'),
            ('有几天空着就拿两边的数连一下','线性插值'),
            ('跑出来的结果跟实际差不了多少','预测值与实测值'),
            ('我们先随便搞个简单的当参照','简单模型'),
            ('接着上面那问的数往下算','上一问的结果'),
            ('模型只能管现在这批数据，换地方不能打包票','结果未必适用于'),
        ]:
            with self.subTest(s=s):
                p,hit=self.frame(s)
                self.assertIn(meaning,p['zh'])
                self.assertEqual(hit['level'],'match')
        self.assertIn('decreased by 5%',self.english('误差少了百分之五'))
        self.assertIn('decreased to 5%',self.english('误差降到了百分之五'))
        choices=[self.items[h['id']]['zh'] for h in self.idx.rank('我想说的是，参数来回调了好几次，排出来还是一样')['hits']]
        self.assertFalse(any('排序发生了变化' in s or '排序在[参数]取[临界值]附近发生反转' in s for s in choices))
        self.assertIn('模拟退火',self.frame('模拟退火里怎么降温')[0]['zh'])
        self.assertEqual(self.frame('为什么天是蓝的')[1]['level'],'weak')
        self.assertIn('误差',self.frame('与基准模型相比，误差降低了12%')[1]['fields']['指标']['zh'])

    def test_usage_search(self):
        bank=self.idx.usage
        self.assertEqual(self.pack['usageCount'],self.pack['bitCount']+self.pack['frameCount'])
        self.assertEqual(len(bank.models),2)
        self.assertEqual(len(bank.entries),self.pack['usageCount'])
        for text in ('两边差的可不是一点半点，都差了好几个数量级','by several orders of magnitude'):
            r=self.idx.rank(text)['usage']
            self.assertEqual(sorted(r['order']),list(range(self.pack['usageCount'])))
            self.assertIn('by several orders of magnitude',[bank.entries[k][1] for k in r['order'][:3]])
        for k in [0,bank.cut-1,bank.cut,len(bank.entries)-1]:
            en=bank.entries[k][1]
            hits=self.idx.rank(en)['usage']['order']
            self.assertEqual(bank.entries[hits[0]][1].lower(),en.lower())
        self.assertEqual(self.client.post('/api/expressions/interpret',json={'text':'测试'}).status_code,403)

    def test_api_boundaries(self):
        for text in [None,{'v':1},'a'*501,'x。'*21]:
            self.assertEqual(self.client.post('/api/expressions/search',json={'text':text},headers={'X-MCM':'local'}).status_code,400)
        self.assertEqual(self.client.post('/api/expressions/search',json={'text':'query'}).status_code,403)
        self.assertEqual(self.idx.query('  ')['parts'],[])
