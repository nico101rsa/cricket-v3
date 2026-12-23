// Renders index.html to video frames with headless Chrome.
//   node render.mjs stills 0,3.2,6     -> stills/*.jpg, for checking
//   node render.mjs video [fps]        -> pull-six.mp4 (needs ffmpeg and audio.mp3)
// Match details can be changed:  MATCH='batter=K. SMITH&batRuns=12' node render.mjs video
import { chromium } from 'playwright-core';
import { createServer } from 'node:http';
import { readFile, mkdir, rm } from 'node:fs/promises';
import { spawn } from 'node:child_process';
import path from 'node:path';

const here = import.meta.dirname, [mode = 'video', arg] = process.argv.slice(2);
const OUT = process.env.OUT || here, WORKERS = +(process.env.WORKERS || 3);
const server = createServer(async (q, r) => {
  try { const f = path.join(here, path.normalize(new URL(q.url, 'http://x').pathname)); if (!f.startsWith(here)) throw 0; const b = await readFile(f); r.setHeader('content-type', f.endsWith('.html') ? 'text/html' : 'application/octet-stream'); r.end(b); }
  catch { r.statusCode = 404; r.end(); }
}).listen(0, '127.0.0.1');
await new Promise(r => server.once('listening', r));
const url = `http://127.0.0.1:${server.address().port}/index.html?capture=1&${process.env.MATCH || ''}`;
const browser = await chromium.launch({ channel: 'chrome', headless: true, args: ['--use-angle=metal', '--enable-gpu', '--ignore-gpu-blocklist'] });
async function open() {
  const page = await browser.newPage({ viewport: { width: 1920, height: 1080 } });
  page.on('console', m => ['error', 'warning'].includes(m.type()) && console.log('page:', m.text().slice(0, 600)));
  page.on('pageerror', e => console.log('page error:', e.stack?.slice(0, 600)));
  await page.goto(url); await page.waitForFunction('window.READY', null, { timeout: 60000 }); return page;
}
const snap = (page, p, n) => page.evaluate(([p, n]) => { renderAt(p, n, 1 / 75); }, [p, n]);

if (mode === 'stills') {
  const page = await open(); await mkdir(path.join(OUT, 'stills'), { recursive: true });
  console.log(JSON.stringify(await page.evaluate('({...CLIP, rel:CLIP.toPlay(0), hit:CLIP.toPlay(CLIP.HIT), land:CLIP.toPlay(CLIP.LAND), cut:CLIP.toPlay(CLIP.CUT)})')));
  for (const s of arg.split(',')) { await snap(page, +s, 4); await page.screenshot({ path: path.join(OUT, 'stills', `${(+s).toFixed(2).padStart(5, '0')}.jpg`), type: 'jpeg', quality: 88 }); }
} else {
  const fps = +(arg || 60), tmp = path.join(OUT, 'frames'); await rm(tmp, { recursive: true, force: true }); await mkdir(tmp, { recursive: true });
  const pages = await Promise.all(Array.from({ length: WORKERS }, open)), N = Math.floor(await pages[0].evaluate('CLIP.DURATION') * fps); let next = 0;
  await Promise.all(pages.map(async page => { for (let i; (i = next++) < N;) { await snap(page, i / fps, 12); await page.screenshot({ path: path.join(tmp, `${String(i).padStart(5, '0')}.jpg`), type: 'jpeg', quality: 95 }); if (i % 200 === 0) console.log(i, '/', N); } }));
  const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-framerate', fps, '-i', path.join(tmp, '%05d.jpg'), '-i', path.join(here, 'audio.mp3'), '-c:v', 'libx264', '-preset', 'slow', '-crf', '27', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k', '-shortest', '-movflags', '+faststart', path.join(OUT, 'pull-six.mp4')], { stdio: 'inherit' });
  await new Promise(r => ff.on('close', r)); await rm(tmp, { recursive: true, force: true }); console.log('done');
}
await browser.close(); server.close();
