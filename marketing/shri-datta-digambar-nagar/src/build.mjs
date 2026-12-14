// Builds every format: writes HTML next to styles.css, then renders PNG/JPG previews and print PDFs.
// Usage: node build.mjs [format-name ...]     (no names = build all)
import { writeFileSync, mkdirSync, readdirSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { createRequire } from 'node:module';

const require = createRequire(import.meta.url);
const { chromium } = require('playwright');
const here = dirname(fileURLToPath(import.meta.url));
const root = join(here, '..');

const only = process.argv.slice(2);
const files = readdirSync(join(here, 'formats')).filter(f => f.endsWith('.mjs')).sort();
const jobs = [];
for (const f of files) {
  const mod = await import(pathToFileURL(join(here, 'formats', f)));
  const out = mod.default();
  for (const job of [].concat(out)) jobs.push(job);
}
const todo = only.length ? jobs.filter(j => only.some(o => j.name.startsWith(o))) : jobs;

const browser = await chromium.launch();
for (const j of todo) {
  const htmlPath = join(here, `${j.name}.html`);
  writeFileSync(htmlPath, j.html);
  const zoom = j.zoom || 1;
  const vw = j.w * zoom, vh = j.h * zoom;
  const scale = j.scale || 1;
  const page = await browser.newPage({ viewport: { width: vw, height: vh }, deviceScaleFactor: scale });
  await page.goto(pathToFileURL(htmlPath).href);
  await page.evaluate(() => document.fonts.ready);
  await page.waitForLoadState('networkidle');
  const dir = join(root, j.dir || 'social');
  mkdirSync(dir, { recursive: true });
  const ext = j.jpg ? 'jpg' : 'png';
  const img = join(dir, `${j.out || j.name}.${ext}`);
  let line = `${j.name}:`;
  if (!j.skipImage) {
    await page.screenshot({ path: img, type: j.jpg ? 'jpeg' : 'png', quality: j.jpg ? 90 : undefined, clip: { x: 0, y: 0, width: vw, height: vh } });
    line += ` ${img.replace(root + '/', '')} (${Math.round(vw * scale)}x${Math.round(vh * scale)})`;
  }
  if (j.pdf) {
    const pdfPath = join(dir, `${j.out || j.name}-print.pdf`);
    await page.emulateMedia({ media: 'print' });
    await page.pdf({ path: pdfPath, printBackground: true, width: j.pdf.width, height: j.pdf.height, pageRanges: '1' });
    line += ` + ${pdfPath.replace(root + '/', '')}`;
  }
  console.log(line);
  await page.close();
}
await browser.close();
