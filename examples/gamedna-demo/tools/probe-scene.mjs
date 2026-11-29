// Inspect a running three.js game's scene graph through three's devtools hook.
//   node probe-scene.mjs <dist> <query> <seconds> <js returning JSON-able value, given (scenes, THREE-free)>
import { createRequire } from 'node:module';
import nodePath from 'node:path';
const require = createRequire(nodePath.resolve(process.env.GAMEDNA_DIR ?? '../game-dna', 'package.json'));
const { chromium } = require('playwright');
const [dist, query, seconds, js] = process.argv.slice(2);
const { createServer } = await import('node:http');
const { createReadStream, existsSync, statSync } = await import('node:fs');
const path = await import('node:path');
const root = path.resolve(dist);
const server = createServer((req, res) => {
  const rel = decodeURIComponent(new URL(req.url, 'http://x').pathname);
  const file = path.resolve(root, `.${rel.endsWith('/') ? rel + 'index.html' : rel}`);
  if (!existsSync(file) || !statSync(file).isFile()) return res.writeHead(404).end();
  res.writeHead(200, { 'content-type': file.endsWith('.js') ? 'text/javascript' : file.endsWith('.html') ? 'text/html' : 'application/octet-stream' });
  createReadStream(file).pipe(res);
});
await new Promise((r) => server.listen(0, '127.0.0.1', r));
const browser = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const page = await browser.newPage({ viewport: { width: 640, height: 360 } });
await page.addInitScript(() => {
  const t = new EventTarget(); window.__scenes = []; window.__renderers = [];
  t.addEventListener('observe', (e) => { const o = e.detail; if (o?.isScene) window.__scenes.push(o); if (o?.isWebGLRenderer) window.__renderers.push(o); });
  window.__THREE_DEVTOOLS__ = t;
});
await page.goto(`http://127.0.0.1:${server.address().port}/${query}`);
await page.waitForTimeout(Number(seconds) * 1000);
console.log(JSON.stringify(await page.evaluate(js), null, 1));
await browser.close(); server.close();
