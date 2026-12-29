"""Offline protocol tests. Runs the real stdio entry point from outside the project."""
import json
from pathlib import Path
import shutil
import sys
import tempfile
import unittest

from app import mcp_catalog as catalog

try:
    from mcp.client.session import ClientSession
    from mcp.client.stdio import StdioServerParameters, stdio_client
except ImportError:
    ClientSession = None


def clean_pack(directory):
    folder = Path(directory).resolve()
    if folder.parent != catalog.LOCAL/'packs' or not folder.name.startswith('mcm-'):
        raise ValueError('Unexpected test directory')
    shutil.rmtree(folder)


@unittest.skipUnless(ClientSession, 'Install requirements-mcp.txt for the optional MCP integration')
class ProtocolTests(unittest.IsolatedAsyncioTestCase):
    async def test_workbench(self):
        with tempfile.TemporaryDirectory() as tmp:
            params = StdioServerParameters(command=sys.executable, cwd=tmp,
                        args=['-B', '-X', 'utf8', str(catalog.ROOT/'mcp_server.py')])
            async with stdio_client(params) as (reader, writer):
                async with ClientSession(reader, writer) as client:
                    self.client = client
                    self.assertEqual((await client.initialize()).server_info.name, 'mcm_workbench')
                    self.assertEqual(len((await client.list_tools()).tools), 13)
                    self.assertIn('核对原稿', (await client.get_prompt(
                        'mcm_task', arguments={'task': '核对原稿'})).messages[0].content.text)
                    await self.all_skills()
                    await self.materials()
                    await self.checks()

    async def call(self, name, **kwargs):
        response = await self.client.call_tool(name, kwargs)
        self.assertFalse(response.is_error, str(response.content)[:300])
        return response.structured_content

    async def denied(self, name, **kwargs):
        response = await self.client.call_tool(name, kwargs)
        self.assertTrue(response.is_error, name)

    async def all_skills(self):
        info = await self.call('mcm_overview')
        self.assertEqual(info['skills'], {'workbench': 14, 'github': 49})
        first = await self.call('mcm_search', kind='skill', limit=50)
        last = await self.call('mcm_search', kind='skill', offset=first['next_offset'], limit=50)
        ids = [item['id'] for item in first['items'] + last['items']]
        self.assertEqual(set(ids), set(catalog.skills.records()))
        resource = await self.client.read_resource('mcm://workbench/catalog')
        self.assertEqual(set(ids), {item['id'] for item in json.loads(resource.contents[0].text)['items']})
        for key in ids:
            actual = ''
            offset = 0
            while offset is not None:
                part = await self.call('mcm_use_skill', item_id=key, offset=offset)
                actual += part['content']
                offset = part['next_offset']
            entry = catalog.skills.records()[key]['entry']
            self.assertTrue(actual.strip(), key)
            self.assertEqual(actual, catalog.skills.files(key)[entry].decode('utf-8-sig'))
            if key == 'skill:mcm-review':
                self.assertEqual(part['direct_tool'], 'mcm_review')
                skill = await self.client.read_resource('mcm://workbench/skills/mcm-review')
                self.assertEqual(actual, skill.contents[0].text)
        pack = await self.call('mcm_prepare', ids=ids, goal='测试所有资源，无需执行')
        self.addCleanup(clean_pack, pack['directory'])
        folder = Path(pack['directory'])
        manifest = json.loads(Path(pack['manifest']).read_text('utf8'))
        self.assertEqual([step['id'] for step in manifest['steps']], ids)
        self.assertEqual(manifest['excluded'], [])
        self.assertEqual(pack['files'], len({path for key in ids for path in catalog.skills.files(key)})+2)
        self.assertEqual(pack['files'], sum(f.is_file() for f in folder.rglob('*')))
        for step in manifest['steps']:
            expected = catalog.skills.files(step['id'])
            self.assertIn(step['path'], step['files'])
            self.assertEqual(set(step['files']), {'skills/'+path for path in expected})
            for path, data in expected.items():
                self.assertEqual((folder/'skills'/path).read_bytes(), data, path)

    async def materials(self):
        result = await self.call('mcm_search', query='时间序列预测和回测', kind='skill')
        self.assertIn('skill:statsmodels', [row['id'] for row in result['items'][:5]])
        self.assertEqual((await self.call('mcm_search', kind='paper', query='获奖论文'))['total'], 713)
        self.assertEqual((await self.call('mcm_search', kind='reading', query='优秀论文'))['total'], 12)
        paper_search = await self.call('mcm_search', kind='paper', query='2025 年 C 题优秀论文', limit=50)
        self.assertTrue(paper_search['items'])
        self.assertTrue(all(row['id'].startswith('paper:2025-C-') for row in paper_search['items']))
        self.assertIn('回归', (await self.call('mcm_read', item_id='method:regression',
                                               filename='讲义.md'))['content'])
        fig = 'fig:convergence~lagoon'
        style = await self.call('mcm_use_skill', item_id='mcm-convergence-lagoon-style')
        self.assertEqual(style['id'], fig)
        image = await self.client.call_tool('mcm_image', {'item_id': fig})
        self.assertEqual(image.content[0].type, 'image')
        page = await self.call('mcm_pdf_page', item_id='doc:writing/demo.pdf')
        self.assertTrue(page['text'].strip())
        await self.denied('mcm_pdf_page', item_id='doc:writing/demo.pdf', page=0)
        await self.denied('mcm_read', item_id='mcm-layout', filename='../../README.md')
        await self.denied('mcm_layout', file='../writing/demo.pdf')
        await self.denied('mcm_prepare', ids=['mcm-layout', '../.git/config'])
        await self.denied('mcm_search', kind='figure', origin='github')
        case = 'case:2025C'
        details = await self.call('mcm_inspect', item_id=case)
        originals = [f['path'] for f in details['files'] if f['original']]
        for filename in originals:
            await self.denied('mcm_read', item_id=case, filename=filename, binary=True)
        pack = await self.call('mcm_prepare', ids=['mcm-review', fig, case, 'method:regression'])
        self.addCleanup(clean_pack, pack['directory'])
        self.assertEqual(len(originals), pack['originals_excluded'])
        self.assertTrue(all(Path(e['path']).is_file() for e in pack['entries']))
        for filename in originals:
            self.assertFalse((Path(pack['directory'])/'materials/003'/filename).exists())

    async def checks(self):
        report = (await self.call('mcm_review', demo=True))['result']
        self.assertIn('因果', report['comparison'])
        self.assertTrue(report['flags'])
        self.assertGreater((await self.call('mcm_review', demo=True, full=True, limit=1200))['next_offset'], 0)
        edit = await self.call('mcm_edit_check', original='RMSE was 0.42.', candidate='RMSE was 0.24.')
        self.assertEqual(edit['result']['status'], 'needs-review')
        layout = (await self.call('mcm_layout', demo=True))['result']
        self.assertEqual(layout['pages'], 3)
        self.assertTrue(layout['findings'])
        data = 'id,split,y_true,y_pred\na,train,1,1\na,test,2,3\nb,test,4,6'
        verify = await self.call('mcm_verify', task='prediction', csv_text=data,
                                 split='test', claims=['rmse=0.30'])
        self.assertAlmostEqual(verify['result']['issues'][0]['recomputed'], 2.5**0.5)
        self.assertEqual(verify['result']['partition_ids']['pairs'][0]['overlap_count'], 1)
        self.assertTrue((await self.call('mcm_expressions', query='模型的误差', count=1))['result']['items'])
        with tempfile.NamedTemporaryFile(dir=catalog.local_folder('inputs'), suffix='.pdf', delete=False) as f:
            f.write(catalog.skills.files('skill:mcm-layout')['mcm-layout/assets/demo.pdf'])
        pdf = Path(f.name)
        self.addCleanup(pdf.unlink)
        self.assertFalse((await self.call('mcm_layout', file=pdf.name))['result']['practice'])


if __name__ == '__main__':
    unittest.main()
