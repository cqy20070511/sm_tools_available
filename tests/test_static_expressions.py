"""Public-only export, local retrieval and slot filling with no running backend."""
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from tools.static_expressions import build


ROOT = Path(__file__).resolve().parents[1]


class StaticExpressionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(temp.cleanup)
        root = Path(temp.name)
        folder = root / "writing"
        folder.mkdir()
        for name in ("phrase_terms.txt", "phrasebook.public.json"):
            shutil.copyfile(ROOT / "writing" / name, folder / name)
        (folder / "phrasebook.json").write_text("must never read the private file", "utf8")
        build(root, root / "out")
        cls.export = root / "out/data/expressions.json"

    def test_release(self):
        pack = json.loads(self.export.read_text("utf8"))
        self.assertTrue(pack["publicEdition"])
        self.assertEqual(pack["usageCount"], 19_049)
        self.assertNotIn("library/output", self.export.read_text("utf8"))
        self.assertEqual(sum(p["kind"] == "frame" for p in pack["pairs"]), 413)
        self.assertEqual(sum(p["kind"] == "method" for p in pack["pairs"]), 85)
        for p in pack["pairs"] + pack["styles"]:
            for src in p.get("examples", []):
                self.assertNotIn("en", src)

    @unittest.skipUnless(shutil.which("node"), "Node needed for the browser matcher regression test")
    def test_client(self):
        program = """
        const assert = require('node:assert/strict');
        global.window = {};
        require('./app/web/expr-static.js');
        const pack = JSON.parse(require('node:fs').readFileSync(process.argv[1], 'utf8'));
        const originals = pack.pairs.filter(p => p.kind === 'original');
        const uses = originals.flatMap(p => p.bits.map(([en,zh]) => ({p,en,zh})));
        for (const p of originals) if (p.frame) uses.push({p,en:p.frame.en});
        const run = window.staticExpressions.create(pack, uses, originals);
        const first = q => run(q).parts[0].hits[0];
        assert.equal(first('怎么调参数排名都没变').id,'f16bcb96f6fbc4');
        assert.equal(first('一改权重就换了个冠军').id,'f18ef8bfff224e');
        assert.equal(first('第一名还是一样的').id,'f7d78d3af81e8b');
        assert.equal(first('算出来跟实际差不多').id,'ffa7221f7cffe2');
        assert.equal(first('数据太少不敢说死').id,'f67a5669cbe1f0');
        assert.equal(first('接着上一问往下算').id,'f6dabaf783ae8d');
        assert.equal(first('成本下降了20%').fields.幅度.en,'20%');
        assert.equal(first('成本降到50元').fields.终值.en,'CNY 50');
        assert.equal(first('准确率升到百分之九十').fields.终值.en,'90%');
        const rows = run('我们采用多元线性回归预测用电量。我们使用五折交叉验证评估模型性能。与基准模型相比，均方根误差降低了12%。').parts;
        assert.equal(rows.length, 3);
        assert.equal(rows[0].hits[0].fields.方法.en,'multiple linear regression');
        assert.equal(rows[1].hits[0].fields.折数.en,'five');
        assert.equal(rows[2].hits[0].fields.幅度.en,'12%');
        const probe = uses[0].en;
        assert.equal(uses[run(probe).parts[0].usage.order[0]].en, probe);
        assert.throws(() => run('问。'.repeat(21)));
        """
        subprocess.run(["node", "-e", program, str(self.export)], cwd=ROOT, check=True)


if __name__ == "__main__":
    unittest.main()
