// Shared Remotion renderer for every production:
//   python shared/run.py Fen/<ad> render [final|preview|stills|frame] [shotIds | frame numbers]
// The production folder comes from REEL_PRODUCTION (set by shared/run.py) or the current folder.
import { bundle } from '@remotion/bundler';
import { openBrowser, ensureBrowser, selectComposition, renderStill, renderMedia } from '@remotion/renderer';
import fs from 'node:fs'; import path from 'node:path'; import os from 'node:os';
import { execFileSync } from 'node:child_process';
const root = path.resolve(process.env.REEL_PRODUCTION || process.cwd());
if (!fs.existsSync(path.join(root, 'production.json'))) {
  console.error(`${root} is not a production folder (no production.json). Run: python shared/run.py Fen/<ad> render`);
  process.exit(2);
}
const mode = process.argv[2] || 'final'; const only = process.argv[3]?.split(',');
const cfg = JSON.parse(fs.readFileSync(path.join(root, 'production.json'), 'utf8'));
const data = JSON.parse(fs.readFileSync(path.join(root, 'src/data.json'), 'utf8'));
// Browser: Remotion's own Chrome Headless Shell (node_modules/.remotion, downloaded once by ensureBrowser()). CHROME_PATH overrides.
const browserExecutable = process.env.CHROME_PATH || null;

// A render killed from outside (command timeout, low memory) never reaches its `finally`, so its hidden browser
// (the "Remotion Bundle" pages) keeps running and its temp folders stay. Clean those up first.
// Orphan = headless browser with a puppeteer temp profile whose starting process is gone (or is not node/the
// browser, or was created after it, i.e. a reused PID). A render running in parallel keeps its live node parent.
const ORPHANS_PS = `$all = @(Get-CimInstance Win32_Process); $byId = @{}; foreach ($p in $all) { $byId[[int]$p.ProcessId] = $p }
$browsers = @('msedge.exe', 'chrome-headless-shell.exe', 'chrome.exe'); $n = 0
foreach ($p in $all) {
  if ($browsers -notcontains $p.Name -or $p.CommandLine -notmatch 'puppeteer_dev_chrome_profile-') { continue }
  $par = $byId[[int]$p.ParentProcessId]
  if ($par -and $par.CreationDate -le $p.CreationDate -and ($par.Name -eq 'node.exe' -or $browsers -contains $par.Name)) { continue }
  taskkill.exe /PID $p.ProcessId /T /F 2>$null | Out-Null; $n++
}
$n`;
function cleanLeftovers() {
  if (process.platform === 'win32') {
    try {
      const n = Number(execFileSync('powershell.exe', ['-NoProfile', '-NonInteractive', '-Command', ORPHANS_PS],
        { encoding: 'utf8', timeout: 30000, windowsHide: true }).trim());
      if (n) console.log(`closed ${n} leftover headless browser process(es) from an earlier render`);
    } catch { /* cleanup must never block a render */ }
  }
  // Temp folders of earlier killed renders. Six hours is far longer than any render, so a parallel one is safe.
  const tmp = os.tmpdir(); const old = Date.now() - 6 * 3600e3;
  for (const name of fs.readdirSync(tmp)) {
    if (!/^(remotion-webpack-bundle-|remotion-v\d.*-assets|puppeteer_dev_chrome_profile-)/.test(name)) continue;
    const p = path.join(tmp, name);
    try { if (fs.statSync(p).mtimeMs < old) fs.rmSync(p, { recursive: true, force: true }); } catch { /* in use */ }
  }
}
cleanLeftovers();

fs.mkdirSync(path.join(root, 'work/qa'), { recursive: true }); fs.mkdirSync(path.join(root, 'output'), { recursive: true });
const serveUrl = await bundle({ entryPoint: path.join(root, 'src/index.tsx'), publicDir: path.join(root, 'public') });
let browser;
try {
  if (!browserExecutable) await ensureBrowser();   // no-op once the shell is in node_modules/.remotion
  browser = await openBrowser('chrome', { browserExecutable });
  const common = { serveUrl, browserExecutable, puppeteerInstance: browser, logLevel: 'error' };
  const composition = await selectComposition({ ...common, id: cfg.composition });
  if (mode === 'stills') {           // BEFORE / ACTION / AFTER frame of every (or the named) shot
    for (const s of data.shots.filter(s => !only || only.includes(s.id)))
      for (const [label, p] of [['before', .1], ['action', .5], ['after', .93]]) {
        const frame = Math.round(s.start_frame + (s.end_frame - s.start_frame - 1) * p);
        await renderStill({ ...common, composition, frame, scale: .5, output: path.join(root, `work/qa/${s.id}-${label}.png`), imageFormat: 'png' });
      }
    console.log('stills done');
  } else if (mode === 'frame') {     // arbitrary frames, e.g. the very last frame of a shot
    for (const fr of only.map(Number)) await renderStill({ ...common, composition, frame: fr, scale: .5, output: path.join(root, `work/qa/f${fr}.png`), imageFormat: 'png' });
  } else {
    let last = -1; const out = path.join(root, mode === 'preview' ? 'work/preview.mp4' : 'output/reel.mp4');
    await renderMedia({ ...common, composition, outputLocation: out, codec: 'h264', audioCodec: 'aac', audioBitrate: '192k',
      pixelFormat: 'yuv420p', crf: 18, x264Preset: 'medium', concurrency: Number(process.env.RENDER_CONCURRENCY || 8), scale: mode === 'preview' ? .5 : 1,
      onProgress: ({ progress }) => { const n = Math.floor(progress * 10); if (n > last) { last = n; console.log(`${mode}: ${n * 10}%`); } } });
    console.log('wrote', out);
  }
} finally {
  await browser?.close({ silent: true });
  // bundle() leaves its webpack output in the temp folder; nothing reads it after the browser is closed.
  if (path.basename(serveUrl).startsWith('remotion-webpack-bundle-')) fs.rmSync(serveUrl, { recursive: true, force: true });
}
