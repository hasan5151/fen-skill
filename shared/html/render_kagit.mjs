// Kâğıt kolaj sahnesini kare kare MP4'e çevirir (puppeteer-core + Edge; Remotion yok). Tüm kâğıt kolaj üretimleri için tek kopya:
//   python shared/run.py Fen/<ad> render_kagit stills 0,1.5,3.2   -> work/qa/t{sn}.png
//   python shared/run.py Fen/<ad> render_kagit final              -> output/reel.mp4 (kareler ffmpeg'e borulanır, public/voice.wav ile birleşir)
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { spawn, execFileSync } from 'node:child_process';
import puppeteer from 'puppeteer-core';
import ffmpeg from 'ffmpeg-static';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../..');   // repository root (served over http)
const here = path.resolve(process.env.REEL_PRODUCTION || process.cwd());            // the production folder
if (!fs.existsSync(path.join(here, 'index.html')) || !here.startsWith(root)) {
  console.error(`${here}: no index.html inside the repository. Run: python shared/run.py Fen/<ad> ${path.basename(fileURLToPath(import.meta.url), '.mjs')} ...`);
  process.exit(2);
}
const rel = path.relative(root, here).split(path.sep).join('/');
const mode = process.argv[2] || 'final';
const arg = process.argv[3];
const data = JSON.parse(fs.readFileSync(path.join(here, 'src/data.json'), 'utf8'));
const FPS = data.fps, TOTAL = data.durationInFrames, DUR = data.duration_s;
const exe = [process.env.CHROME_PATH, 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe', 'C:/Program Files/Google/Chrome/Application/chrome.exe',
  '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', '/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge', '/usr/bin/google-chrome', '/usr/bin/chromium'].find(p => p && fs.existsSync(p));
if (!exe) { console.error('Edge ya da Chrome bulunamadı; yolunu CHROME_PATH ortam değişkenine yaz.'); process.exit(2); }
// lanczos ile 2x -> 1x, BT.709 matrisi ve TV aralığı açıkça belirtilir (renk kayması/bloklaşma azalır)
const SCALE = 'scale=1080:1920:flags=lanczos+accurate_rnd+full_chroma_int:out_color_matrix=bt709:out_range=tv,format=yuv420p';
const MIME = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.json': 'application/json', '.ttf': 'font/ttf', '.wav': 'audio/wav' };

const server = http.createServer((req, res) => {
  const p = path.normalize(path.join(root, decodeURIComponent(req.url.split('?')[0])));
  if (!p.startsWith(root) || !fs.existsSync(p) || fs.statSync(p).isDirectory()) { res.writeHead(404); return res.end(); }
  res.writeHead(200, { 'Content-Type': MIME[path.extname(p)] || 'application/octet-stream', 'Cache-Control': 'no-store' });
  fs.createReadStream(p).pipe(res);
});
await new Promise(r => server.listen(0, '127.0.0.1', r));
const port = server.address().port;

const browser = await puppeteer.launch({ executablePath: exe, headless: true, args: ['--hide-scrollbars', '--force-color-profile=srgb', '--disable-lcd-text'] });
try {
  const page = await browser.newPage();
  page.on('pageerror', e => console.log('PAGEERROR', e.message));
  page.on('console', m => { if (m.type() === 'error' || m.type() === 'warning') console.log('CONSOLE', m.type(), m.text()); });
  page.on('response', x => { if (x.status() >= 400) console.log('HTTP', x.status(), x.url()); });
  // 2x süper-örnekleme: SVG filtreleri (feDisplacementMap) kenar yumuşatmaz; 2160x3840 çizip lanczos ile 1080x1920'ye indirmek basamaklanmayı giderir.
  const SS = Number(process.env.SS || 2);
  await page.setViewport({ width: 1080, height: 1920, deviceScaleFactor: SS });
  await page.goto(`http://127.0.0.1:${port}/${rel}/index.html`, { waitUntil: 'networkidle0' });
  await page.waitForFunction('window.REEL && window.REEL.ready', { timeout: 60000 });
  const seek = t => page.evaluate(x => window.REEL.seek(x), t);

  if (mode === 'stills') {
    const out = path.join(here, 'work/qa'); fs.mkdirSync(out, { recursive: true });
    for (const s of arg.split(',')) {
      const t = Number(s); await seek(t);
      const big = path.join(out, `big_${t.toFixed(2).replace('.', '_')}.png`);
      await page.screenshot({ path: big, type: 'png' });
      // gerçek videodaki gibi aynı ölçekleme filtresiyle 1080x1920'ye indir
      execFileSync(ffmpeg, ['-y', '-v', 'error', '-i', big, '-vf', SCALE, path.join(out, `t${t.toFixed(2).replace('.', '_')}.png`)]);
      fs.unlinkSync(big);
      process.stdout.write(`${t} `);
    }
    console.log('\nstills done');
  } else {
    fs.mkdirSync(path.join(here, 'output'), { recursive: true });
    const outMp4 = path.join(here, 'output/reel.mp4');
    const ff = spawn(ffmpeg, ['-y', '-v', 'error', '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'png', '-i', '-',
      '-i', path.join(here, 'public/voice.wav'), '-map', '0:v:0', '-map', '1:a:0',
      '-vf', SCALE, '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv',
      '-c:v', 'libx264', '-preset', 'slow', '-crf', '14', '-profile:v', 'high', '-pix_fmt', 'yuv420p', '-r', String(FPS),
      '-af', 'apad', '-c:a', 'aac', '-b:a', '192k', '-t', String(DUR), '-movflags', '+faststart', outMp4], { stdio: ['pipe', 'inherit', 'inherit'] });
    const done = new Promise((res, rej) => { ff.on('close', c => c === 0 ? res() : rej(new Error('ffmpeg exit ' + c))); ff.stdin.on('error', rej); });
    const t0 = Date.now();
    for (let i = 0; i < TOTAL; i++) {
      await seek(i / FPS);
      const buf = await page.screenshot({ type: 'png', optimizeForSpeed: true });
      if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
      if (i % 60 === 0) console.log(`frame ${i}/${TOTAL}  ${(i / FPS).toFixed(1)}s  elapsed ${((Date.now() - t0) / 1000).toFixed(0)}s`);
    }
    ff.stdin.end(); await done;
    console.log('wrote', outMp4);
  }
} finally { await browser.close(); server.close(); }
