// 1920x1080 screenshots of the built site (_site) for the demo video.
import { createReadStream, existsSync, statSync, mkdirSync } from 'node:fs';
import { createServer } from 'node:http';
import path from 'node:path';
import { createRequire } from 'node:module';
const require = createRequire('/projects/sandbox/game-dna/package.json');
const { chromium } = require('playwright');
const root = '/projects/sandbox/game-dna/_site';
const out = '/projects/sandbox/work/shots/v';
mkdirSync(out, { recursive: true });
const T = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.json': 'application/json', '.svg': 'image/svg+xml', '.png': 'image/png', '.txt': 'text/plain' };
const server = createServer((req, res) => {
  const rel = decodeURIComponent(new URL(req.url, 'http://x').pathname).replace(/^\/game-dna/, '');
  const file = path.resolve(root, `.${rel.endsWith('/') ? rel + 'index.html' : rel}`);
  if (!existsSync(file) || !statSync(file).isFile()) return res.writeHead(404).end();
  res.writeHead(200, { 'content-type': T[path.extname(file)] ?? 'application/octet-stream' }); createReadStream(file).pipe(res);
});
await new Promise((r) => server.listen(0, '127.0.0.1', r));
const base = `http://127.0.0.1:${server.address().port}/game-dna/`;
const browser = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const page = await browser.newPage({ viewport: { width: 1920, height: 1080 } });
await page.goto(base, { waitUntil: 'networkidle' }); await page.waitForTimeout(4000);
await page.screenshot({ path: `${out}/home.png` });
await page.goto(base + 'lab.html#LL', { waitUntil: 'load' });
await page.waitForTimeout(5000);
await page.screenshot({ path: `${out}/lab-top.png` });
await page.screenshot({ path: `${out}/lab-full.png`, fullPage: true });
const pos = await page.evaluate(() => [...document.querySelectorAll('button[data-run]')].map((b) => {
  const r = b.getBoundingClientRect(); return { id: b.dataset.run, x: Math.round(r.x + r.width / 2), y: Math.round(r.y + window.scrollY + r.height / 2) };
}));
const all = await page.evaluate(() => { const b = [...document.querySelectorAll('button')].find((x) => /run all/i.test(x.textContent)); if (!b) return null; const r = b.getBoundingClientRect(); return { x: Math.round(r.x + r.width / 2), y: Math.round(r.y + window.scrollY + r.height / 2) }; });
console.log(JSON.stringify({ pos, all, height: await page.evaluate(() => document.documentElement.scrollHeight) }));
await browser.close(); server.close();
