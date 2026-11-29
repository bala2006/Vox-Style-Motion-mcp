// Frame-exact gameplay capture for three.js games in headless Chromium (SwiftShader).
// The page runs on a virtual clock: performance.now, Date.now, requestAnimationFrame and timers
// advance only when we step a frame, so a slow software renderer still yields smooth 30 fps footage
// at real game speed. Input is scheduled per frame (key down/up, gamepad, dev-hook calls).
//
//   node capture3d.mjs job.json
//   job = { dist, query, out, seconds, fps?, width?, height?, warmup?, events: [{ t, do, ... }] }
//   events: { t, do: "down"|"up"|"press", key } | { t, do: "eval", js } | { t, do: "mark", name }
import { createReadStream, existsSync, mkdirSync, readFileSync, rmSync, statSync, writeFileSync } from 'node:fs';
import { createServer } from 'node:http';
import { spawnSync } from 'node:child_process';
import path from 'node:path';
import { createRequire } from 'node:module';

const require = createRequire(path.resolve(process.env.GAMEDNA_DIR ?? '../game-dna', 'package.json'));
const { chromium } = require('playwright');
// FFMPEG: any ffmpeg with libx264; defaults to the one bundled in the youtube-voice-tts runtime.
const FFMPEG = process.env.FFMPEG ?? JSON.parse(readFileSync(path.join(process.env.TTS_DIR ?? '../youtube-voice-tts', '.runtime/runtime.json'), 'utf8')).ffmpeg;

const TYPES = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.css': 'text/css', '.json': 'application/json', '.svg': 'image/svg+xml', '.png': 'image/png', '.wav': 'audio/wav', '.mp3': 'audio/mpeg', '.glb': 'model/gltf-binary' };
function serve(dist) {
  const root = path.resolve(dist);
  const server = createServer((req, res) => {
    const rel = decodeURIComponent(new URL(req.url ?? '/', 'http://x').pathname);
    const file = path.resolve(root, `.${rel.endsWith('/') ? `${rel}index.html` : rel}`);
    if (!file.startsWith(root) || !existsSync(file) || !statSync(file).isFile()) { res.writeHead(404).end(); return; }
    res.writeHead(200, { 'content-type': TYPES[path.extname(file)] ?? 'application/octet-stream' });
    createReadStream(file).pipe(res);
  });
  return new Promise((resolve) => server.listen(0, '127.0.0.1', () => resolve({ url: `http://127.0.0.1:${server.address().port}/`, close: () => server.close() })));
}

const VIRTUAL_CLOCK = () => {
  let now = 0, id = 0;
  const raf = new Map(), timers = new Map();
  const d0 = Date.now();
  const realSetTimeout = window.setTimeout.bind(window);
  performance.now = () => now;
  Date.now = () => d0 + now;
  window.requestAnimationFrame = (cb) => { raf.set(++id, cb); return id; };
  window.cancelAnimationFrame = (i) => { raf.delete(i); };
  const add = (cb, ms, args, every) => { timers.set(++id, { at: now + Math.max(0, +ms || 0), cb, args, every }); return id; };
  window.setTimeout = (cb, ms, ...args) => add(cb, ms, args, 0);
  window.setInterval = (cb, ms, ...args) => add(cb, ms, args, Math.max(1, +ms || 1));
  window.clearTimeout = window.clearInterval = (i) => { timers.delete(i); };
  const run = (fn, ...a) => { try { typeof fn === 'function' ? fn(...a) : (0, eval)(fn); } catch (e) { console.error(String(e?.stack || e)); } };
  window.__vt = {
    realSetTimeout,
    now: () => now,
    step(ms) {
      const target = now + ms;
      for (;;) {
        let next = null;
        for (const [k, t] of timers) if (t.at <= target && (!next || t.at < next[1].at)) next = [k, t];
        if (!next) break;
        const [k, t] = next;
        now = Math.max(now, t.at);
        if (t.every) t.at += t.every; else timers.delete(k);
        run(t.cb, ...t.args);
      }
      now = target;
      const list = [...raf.values()];
      raf.clear();
      for (const cb of list) run(cb, now);
    },
  };
};

const STUB_PAD = () => {
  const pad = { id: 'stub', index: 0, mapping: 'standard', axes: [0, 0, 0, 0], buttons: Array.from({ length: 17 }, () => ({ value: 0, pressed: false, touched: false })), connected: false, timestamp: 0 };
  window.__pad = pad;
  navigator.getGamepads = () => [pad.connected ? pad : null];
};

const job = JSON.parse(readFileSync(process.argv[2], 'utf8'));
const fps = job.fps ?? 30, W = job.width ?? 1920, H = job.height ?? 1080;
const out = path.resolve(path.dirname(process.argv[2]), job.out);
const work = out.replace(/\.mp4$/, '') + '.frames';
rmSync(work, { recursive: true, force: true });
mkdirSync(work, { recursive: true });

const srv = await serve(path.resolve(path.dirname(process.argv[2]), job.dist));
const browser = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--autoplay-policy=no-user-gesture-required'] });
const ctx = await browser.newContext({ viewport: { width: W, height: H }, deviceScaleFactor: 1, ...(job.context ?? {}) });
await ctx.addInitScript(VIRTUAL_CLOCK);
await ctx.addInitScript(STUB_PAD);
const page = await ctx.newPage();
const errors = [];
page.on('pageerror', (e) => errors.push(String(e)));
page.on('console', (m) => { if (m.type() === 'error') errors.push(m.text()); });
await page.goto(srv.url + (job.query ?? ''), { waitUntil: 'load' });
await page.waitForFunction(() => !!window.__vt, null, { timeout: 60000 });
await page.waitForTimeout(job.loadMs ?? 1500);

const dt = 1000 / fps;
const step = () => page.evaluate((ms) => window.__vt.step(ms), dt);
for (let i = 0; i < (job.warmup ?? 3) + Math.round((job.skip ?? 0) * fps); i++) await step();

const total = Math.round((job.seconds ?? 10) * fps);
const events = (job.events ?? []).map((e) => ({ ...e, f: Math.round(e.t * fps) })).sort((a, b) => a.f - b.f);
const marks = {}, states = [];
let ei = 0;
const started = Date.now();
for (let f = 0; f < total; f++) {
  while (ei < events.length && events[ei].f <= f) {
    const e = events[ei++];
    if (e.do === 'down') await page.keyboard.down(e.key);
    else if (e.do === 'up') await page.keyboard.up(e.key);
    else if (e.do === 'press') await page.keyboard.press(e.key);
    else if (e.do === 'eval') await page.evaluate(e.js);
    else if (e.do === 'mouse') await page.mouse.move(e.x, e.y);
    else if (e.do === 'click') await page.mouse.click(e.x, e.y);
    if (e.mark) marks[e.mark] = +(f / fps).toFixed(3);
  }
  await step();
  if (job.stateJs && f % (job.stateEvery ?? 15) === 0) states.push({ t: +(f / fps).toFixed(2), s: await page.evaluate(job.stateJs).catch((e) => String(e)) });
  if (job.shotsOnly && !job.shotsOnly.includes(f)) continue;
  await page.screenshot({ path: path.join(work, `${String(f).padStart(5, '0')}.jpg`), type: 'jpeg', quality: 92, timeout: 300000 });
  if (f % 60 === 0) console.error(`[capture] ${path.basename(out)} frame ${f}/${total} (${((Date.now() - started) / 1000).toFixed(0)} s)`);
}
if (job.shots) for (const s of job.shots) await page.screenshot({ path: out.replace(/\.mp4$/, `.${s}.png`), timeout: 300000 });
await browser.close();
srv.close();

if (job.shotsOnly) {
  const { readdirSync, renameSync } = await import('node:fs');
  for (const f of readdirSync(work)) renameSync(path.join(work, f), out.replace(/\.mp4$/, `.f${f}`));
  rmSync(work, { recursive: true, force: true });
  writeFileSync(out.replace(/\.mp4$/, '.capture.json'), JSON.stringify({ errors, states }, null, 2));
  console.log(JSON.stringify({ out, errors }));
  process.exit(0);
}
const r = spawnSync(FFMPEG, ['-y', '-v', 'error', '-framerate', String(fps), '-i', path.join(work, '%05d.jpg'), '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out], { stdio: 'inherit' });
if (r.status !== 0) throw new Error('ffmpeg failed');
if (!job.keepFrames) rmSync(work, { recursive: true, force: true });
writeFileSync(out.replace(/\.mp4$/, '.capture.json'), JSON.stringify({ video: path.basename(out), seconds: total / fps, marks, errors, states }, null, 2) + '\n');
console.log(JSON.stringify({ out, seconds: total / fps, errors: errors.length, renderSeconds: (Date.now() - started) / 1000 }));
