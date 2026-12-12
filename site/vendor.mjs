// Execute com node vendor.mjs após atualizar o Three.js pelo npm.
import {copyFileSync, mkdirSync, readFileSync} from 'node:fs';
import {dirname, join} from 'node:path';

const copied = new Set();
function include(path) {
  if (copied.has(path)) return;
  copied.add(path);
  const src = join('node_modules/three', path);
  const dest = join('vendor/three', path);
  mkdirSync(dirname(dest), {recursive:true});
  copyFileSync(src, dest);
  if (!path.startsWith('examples/')) return;
  for (const [,rel] of readFileSync(src,'utf8').matchAll(/from\s+['"](\.[^'"]+\.js)['"]/g)) {
    include(join(dirname(path),rel));
  }
}
include('LICENSE');
include('build/three.module.min.js');
for (const [,module] of readFileSync('configurador.html','utf8').matchAll(/three\/addons\/([^'"]+\.js)/g)) {
  include('examples/jsm/'+module);
}
