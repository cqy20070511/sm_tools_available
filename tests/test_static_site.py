"""Netlify should only need repository assets and the Markdown renderer."""
from pathlib import Path
import json
import os
import re
import tempfile
import unittest
from unittest.mock import patch
from urllib.parse import unquote, urlsplit

from tools import build_static


class StaticSite(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        folder=tempfile.TemporaryDirectory()
        cls.addClassCleanup(folder.cleanup)
        cls.site=Path(folder.name)
        with patch.dict(os.environ, {'NETLIFY':'true','TEAM_API_URL':''}):
            build_static.populate(cls.site)

    def data(self, name):
        return json.loads((self.site/'data'/(name+'.json')).read_text('utf8'))

    def test_no_server_or_private_records(self):
        d=self.data('catalog')
        self.assertEqual((len(d['cases']),len(d['methods']),len(d['papers'])),(148,85,713))
        self.assertEqual(len(self.data('trials')),45)
        self.assertTrue(self.data('expressions')['publicEdition'])
        self.assertFalse(any(d['installs'].values()))
        self.assertTrue(all(not p['local_path'] for p in d['papers']))
        self.assertTrue(all(q['url'].startswith(('https://','http://')) for q in d['cases']))
        for path in ['_redirects','mcp_server.py','files/corpus/raw','files/corpus/text',
                     'files/library/output','files/writing/official','.mcp-local','.codex','web/team.js']:
            self.assertFalse((self.site/path).exists(),path)
        for entry in d['docs']:
            self.assertTrue((self.site/'files'/entry['path']).is_file(),entry)
        for name in ['skillpayload.js','workpayload.js','static.js','static-tasks.js','pdf.worker.min.js']:
            self.assertTrue((self.site/'web'/name).is_file(),name)

    def test_style_and_template_files(self):
        styles = [s for t in build_static.load('figures/mcp-styles.json') for s in t['styles']]
        self.assertEqual(len(styles),414)
        for s in styles:
            self.assertTrue((self.site/'files'/s['image']).is_file(),s['image'])
        for method in self.data('catalog')['methods']:
            if method.get('template'):
                self.assertTrue((self.site/'files/methods'/method['template']).is_file())

    def test_reader_links(self):
        for page in [self.site/'index.html', *list((self.site/'read').rglob('*.html'))]:
            text=page.read_text('utf8')
            for link in re.findall(r'(?:href|src)="([^"]+)"',text):
                if link.startswith(build_static.REPO):
                    self.assertNotRegex(link, r'library/output/|corpus/(text|raw)/|writing/official/')
                if link.startswith('/'):
                    dest=self.site/unquote(urlsplit(link).path.lstrip('/'))
                    self.assertTrue(dest.exists(),(page.name,link))
        csp=(self.site/'_headers').read_text('utf8')
        self.assertIn("'sha256-",csp)
        self.assertNotIn('__INLINE_HASHES__',csp)


if __name__=='__main__':
    unittest.main()
