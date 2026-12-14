// Prints each top-level section's span and whether content overflows the canvas.
import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.url)('playwright');
const [file, w, h] = process.argv.slice(2);
const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: +w, height: +h } });
await p.goto('file://' + process.cwd() + '/' + file); await p.evaluate(() => document.fonts.ready);
console.log(await p.evaluate(() => {
  const c = document.querySelector('.canvas');
  const rows = [...c.children].map(e => { const r = e.getBoundingClientRect(); return `${(e.className || e.tagName).slice(0, 28).padEnd(28)} ${Math.round(r.top)}-${Math.round(r.bottom)}`; });
  const over = [...c.querySelectorAll('*')].filter(e => { const r = e.getBoundingClientRect(); return r.right > c.clientWidth + 1 && !e.closest('.map'); }).map(e => e.className || e.tagName).slice(0, 5);
  const els = [...c.querySelectorAll('*')].filter(e => !e.closest('.sparkle, .map-inner, svg') && e.getBoundingClientRect().height > 0);
  const bottom = Math.max(...els.map(e => e.getBoundingClientRect().bottom));
  const deepest = els.reduce((a, e) => e.getBoundingClientRect().bottom > a.getBoundingClientRect().bottom ? e : a);
  return rows.join('\n') + `\ncontent bottom ${Math.round(bottom)} / ${c.clientHeight} (${(deepest.className || deepest.tagName).toString().slice(0, 30)}); wide: ${over.join(', ') || 'none'}`;
}));
await b.close();
