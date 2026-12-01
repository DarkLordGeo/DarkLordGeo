// Renders the scene headlessly (SwiftShader WebGL) into a seamless looping GIF.
// env: CHROME_PATH (default /usr/bin/google-chrome), FRAMES, WIDTH, HEIGHT, FPS
import { chromium } from 'playwright-core';
import { readFileSync, writeFileSync, mkdirSync, rmSync } from 'node:fs';
import { execFileSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import path from 'node:path';

const here = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(here, '..');
const FRAMES = +(process.env.FRAMES ?? 120);
const WIDTH = +(process.env.WIDTH ?? 900);
const HEIGHT = +(process.env.HEIGHT ?? 360);
const FPS = +(process.env.FPS ?? 20);
const out = path.resolve(root, process.env.OUT ?? '../assets/contrib-3d.webp');
const tmp = path.join(root, '.frames');

const data = readFileSync(path.join(root, 'data/contributions.json'), 'utf8');
const bundle = readFileSync(path.join(root, 'dist/scene.js'), 'utf8');

const browser = await chromium.launch({
  executablePath: process.env.CHROME_PATH ?? '/usr/bin/google-chrome',
  args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--enable-webgl'],
});
const page = await browser.newPage({ viewport: { width: WIDTH, height: HEIGHT }, deviceScaleFactor: 1 });
page.on('console', m => m.type() === 'error' && console.error('[page]', m.text()));
page.on('pageerror', e => { console.error('[pageerror]', e); process.exitCode = 1; });

await page.setContent(`<!doctype html><html><body style="margin:0;background:#0d1117">
<canvas id="c" width="${WIDTH}" height="${HEIGHT}"></canvas>
<script>${bundle}</script>
<script>
  window.__s = ContribScene.create(document.getElementById('c'), ${data}, { width: ${WIDTH}, height: ${HEIGHT} });
  window.renderAt = t => { window.__s.frame(t); return document.getElementById('c').toDataURL('image/png'); };
</script></body></html>`);
await page.waitForFunction(() => !!window.renderAt);

rmSync(tmp, { recursive: true, force: true });
mkdirSync(tmp, { recursive: true });
const t0 = Date.now();
for (let i = 0; i < FRAMES; i++) {
  const url = await page.evaluate(t => window.renderAt(t), i / FRAMES);
  writeFileSync(path.join(tmp, `f${String(i).padStart(4, '0')}.png`), Buffer.from(url.split(',')[1], 'base64'));
}
await browser.close();
console.log(`rendered ${FRAMES} frames in ${((Date.now() - t0) / 1000).toFixed(1)}s`);

mkdirSync(path.dirname(out), { recursive: true });
const input = ['-y', '-loglevel', 'error', '-framerate', String(FPS), '-i', path.join(tmp, 'f%04d.png')];
const enc = out.endsWith('.webp')
  ? ['-c:v', 'libwebp_anim', '-lossless', '0', '-q:v', '72', '-compression_level', '6', '-loop', '0']
  : ['-vf', 'split[a][b];[a]palettegen=max_colors=128:stats_mode=diff[p];[b][p]paletteuse=dither=bayer:bayer_scale=4', '-loop', '0'];
execFileSync('ffmpeg', [...input, ...enc, out], { stdio: 'inherit' });
rmSync(tmp, { recursive: true, force: true });
console.log('wrote', out);
