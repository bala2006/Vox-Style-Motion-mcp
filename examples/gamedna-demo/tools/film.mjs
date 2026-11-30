// Films a benchmark build with the lab harness: frame-exact footage on the virtual clock.
//   node film.mjs job.json
//   job = { dist, out, query?, width?, height?, fps? (30), hz? (60), seconds, setup?: js, events?: [{ t, js }],
//           shots?: [t...] (stills only, no video), keepFrames? }
// `setup` and event `js` run in the page as async functions with `lab` (window.__dnaLab) and `game` in scope.
import { createReadStream, existsSync, mkdirSync, readFileSync, rmSync, statSync, writeFileSync, readdirSync, renameSync } from 'node:fs';
import { createServer } from 'node:http';
import { spawnSync } from 'node:child_process';
import path from 'node:path';
import { createRequire } from 'node:module';

const require = createRequire('/projects/sandbox/game-dna/package.json');
const { chromium } = require('playwright');
const HARNESS = readFileSync('/projects/sandbox/game-dna/site/lab/harness.js', 'utf8');
const FFMPEG = JSON.parse(readFileSync('/projects/sandbox/youtube-voice-tts/.runtime/runtime.json', 'utf8')).ffmpeg;
const jobFile = path.resolve(process.argv[2]);
const job = JSON.parse(readFileSync(jobFile, 'utf8'));
const base = path.dirname(jobFile);
const out = path.resolve(base, job.out);
const fps = job.fps ?? 30, hz = job.hz ?? 60, W = job.width ?? 960, H = job.height ?? 540;
const perFrame = Math.round(hz / fps);

const root = path.resolve(base, job.dist);
const server = createServer((req, res) => {
  const rel = decodeURIComponent(new URL(req.url, 'http://x').pathname);
  const file = path.resolve(root, `.${rel.endsWith('/') ? rel + 'index.html' : rel}`);
  if (!file.startsWith(root) || !existsSync(file) || !statSync(file).isFile()) return res.writeHead(404).end();
  const t = { '.js': 'text/javascript', '.html': 'text/html', '.css': 'text/css', '.svg': 'image/svg+xml', '.png': 'image/png' }[path.extname(file)] ?? 'application/octet-stream';
  res.writeHead(200, { 'content-type': t }); createReadStream(file).pipe(res);
});
await new Promise((r) => server.listen(0, '127.0.0.1', r));
const browser = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const ctx = await browser.newContext({ viewport: { width: W, height: H }, deviceScaleFactor: 1, ...(job.context ?? {}) });
await ctx.addInitScript({ content: HARNESS });
const page = await ctx.newPage();
const errors = [];
page.on('pageerror', (e) => errors.push(String(e)));
await page.goto(`http://127.0.0.1:${server.address().port}/${job.query ?? '?dev&lab&seed=7'}`, { waitUntil: 'load', timeout: 180000 });
await page.evaluate(() => window.__dnaLab.ready(170000));
await page.evaluate(() => window.__dnaLab.idle(false));
const run = (js) => page.evaluate(async (src) => { const lab = window.__dnaLab, game = window.__game; return await (new Function('lab', 'game', `return (async () => { ${src} })();`))(lab, game); }, js);
if (job.setup) await run(job.setup);

const work = out.replace(/\.mp4$/, '') + '.frames';
rmSync(work, { recursive: true, force: true }); mkdirSync(work, { recursive: true });
const total = Math.round(job.seconds * fps);
const events = (job.events ?? []).map((e) => ({ ...e, f: Math.round(e.t * fps) })).sort((a, b) => a.f - b.f);
const shots = job.shots ? new Set(job.shots.map((t) => Math.round(t * fps))) : null;
const states = [];
let ei = 0;
const t0 = Date.now();
for (let f = 0; f < total; f++) {
  while (ei < events.length && events[ei].f <= f) await run(events[ei++].js);
  const wantShot = !shots || shots.has(f);
  await page.evaluate(({ n, hz, skip }) => { window.__dnaLab.skipDraw(skip); return window.__dnaLab.frames(n, hz); }, { n: perFrame, hz, skip: !wantShot });
  if (f % 15 === 0) states.push({ t: +(f / fps).toFixed(2), s: await page.evaluate(() => { const s = window.__dnaLab.state(); return JSON.parse(JSON.stringify(s)); }) });
  if (!wantShot) continue;
  if (shots) { await page.evaluate(() => window.__dnaLab.frames(0, 60)); }
  await page.screenshot({ path: path.join(work, `${String(f).padStart(5, '0')}.jpg`), type: 'jpeg', quality: 92, timeout: 600000 });
  if (f % 30 === 0) console.error(`[film] ${path.basename(out)} ${f}/${total} (${((Date.now() - t0) / 1000).toFixed(0)} s)`);
}
await browser.close(); server.close();
if (shots) {
  for (const f of readdirSync(work)) renameSync(path.join(work, f), out.replace(/\.mp4$/, `.t${(Number(f.slice(0, 5)) / fps).toFixed(2)}.jpg`));
  rmSync(work, { recursive: true, force: true });
} else {
  const r = spawnSync(FFMPEG, ['-y', '-v', 'error', '-framerate', String(fps), '-i', path.join(work, '%05d.jpg'), '-c:v', 'libx264', '-crf', '18', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out], { stdio: 'inherit' });
  if (r.status !== 0) throw new Error('ffmpeg failed');
  if (!job.keepFrames) rmSync(work, { recursive: true, force: true });
}
writeFileSync(out.replace(/\.mp4$/, '.film.json'), JSON.stringify({ errors, states }, null, 1));
console.log(JSON.stringify({ out, errors: errors.length, seconds: (Date.now() - t0) / 1000 }));
