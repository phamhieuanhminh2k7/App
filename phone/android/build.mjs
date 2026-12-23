// Copies the phone page (phone/h) and its data door (phone/api.js) into www/, the folder the app is made of.
// index.html asks for ../api.js; inside the app there is nothing above www/, so the path is changed in the copy.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));
const phone = path.join(here, '..');
const www = path.join(here, 'www');

fs.rmSync(www, { recursive: true, force: true });
fs.mkdirSync(www);
for (const f of ['app.css', 'app.js', 'scenes.js', 'away.js', 'manifest.json', 'icon.png']) fs.copyFileSync(path.join(phone, 'h', f), path.join(www, f));
fs.copyFileSync(path.join(phone, 'api.js'), path.join(www, 'api.js'));

const page = fs.readFileSync(path.join(phone, 'h', 'index.html'), 'utf8');
if (!page.includes('src="../api.js"')) throw new Error('index.html no longer asks for ../api.js: look at build.mjs');
const fixed = page.replace('src="../api.js"', 'src="api.js"');
// every file the page asks for must be in www/
for (const [, f] of fixed.matchAll(/(?:src|href)="([^"#:]+)"/g))
  if (!fs.existsSync(path.join(www, f))) throw new Error(`index.html asks for ${f}, which build.mjs does not copy`);
fs.writeFileSync(path.join(www, 'index.html'), fixed);
console.log('www/ is ready:', fs.readdirSync(www).join(', '));
