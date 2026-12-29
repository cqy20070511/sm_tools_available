'use strict';
// Rebuild with node tools/build_mcp_figures.cjs after changing the browser atlas.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

const root = path.resolve(__dirname, '..');
const read = name => fs.readFileSync(path.join(root, name), 'utf8').replace(/\r\n/g, '\n');
const D = {
  figures: JSON.parse(read('figures/catalog.json')),
  artwork: JSON.parse(read('artwork/catalog.json')),
};
// Expose the existing "what data fits" text only in this build. No server-side JS.
const code = read('app/web/atlas.js').replace('return {page,bind,items,', 'return {guides,page,bind,items,');
const atlas = vm.runInNewContext(code + '\natlas', {D, act: {}, url: value => value}, {
  filename: 'app/web/atlas.js', timeout: 5000, codeGeneration: {strings: false, wasm: false},
});
const ids = new Set();
const charts = atlas.items().map(c => ({
  id: c.id, name: c.name, category: c.cat, data: atlas.guides[c.id].data,
  keywords: [c.use, c.fields].join(' '),
  styles: c.styles.map(s => {
    const id = c.id + '~' + s.id;
    assert(!ids.has(id), id);
    ids.add(id);
    const image = atlas.src(c, s);
    assert.match(image, /^(?:figures\/(?:atlas|gallery)|artwork\/previews)\/(?:[\w-]+\/)?[\w-]+\.(?:png|jpg)$/);
    assert(fs.statSync(path.join(root, image)).isFile(), image);
    const skill = atlas.skill(c, s);
    assert.equal(atlas.filename(s), 'reference' + path.extname(image));
    assert(skill.includes(atlas.filename(s)) && !skill.includes('undefined'), id);
    return {
      id: s.id, name: s.name, image, skill,
      keywords: [s.type || '基础版式', s.look || atlas.guides[c.id].look, s.label, s.credit,
        ...(s.palette || s.colors)].filter(Boolean).join(' '),
      source: s.source, note: atlas.sourceNote(s) || undefined,
    };
  }),
}));
assert(charts.length && ids.size);
const filename = 'figures/mcp-styles.json';
const contents = JSON.stringify(charts, null, 2) + '\n';
if (process.argv.includes('--check')) {
  if (read(filename) !== contents) throw Error('Outdated atlas. Run node tools/build_mcp_figures.cjs');
} else {
  fs.writeFileSync(path.join(root, filename), contents);
}
console.log(filename, charts.length, 'charts,', ids.size, 'styles');
