import { T, icon } from './content.mjs';

export const logo = (size) => `<img class="logo" src="assets/logo.png" style="width:${size}px;height:${size}px" alt="Silkroute Developers">`;
export const qr = (size) => `<div class="qr" style="width:${size}px;height:${size}px"><img src="assets/qr.svg" alt="QR: Google Maps location"></div>`;

export const stats = (cls = '', fs = 28) => `
<div class="stats ${cls}" style="font-size:${fs}px">
  ${T.stats.map(s => `<div class="stat"><div class="n" style="font-size:2.3em">${s.n}${s.unit ? ` <small>${s.unit}</small>` : ''}</div><div class="l">${s.l}</div></div>`).join('')}
</div>`;

export const badge = (fs = 24, en = true) =>
  `<div class="badge" style="font-size:${fs}px">${icon('shield')}<span>${T.sanction}${en ? ` <span class="latin" style="opacity:.8">· ${T.sanctionEn}</span>` : ''}</span></div>`;

export const amenities = (cls = '', fs = 24, cols = 2, list = T.amenities) => `
<div class="amen ${cls}" style="font-size:${fs}px;grid-template-columns:repeat(${cols},1fr)">
  ${list.map(a => `<div class="amen-item"><span class="amen-ico">${icon(a.i)}</span><span>${a.t}</span></div>`).join('')}
</div>`;

export const plots = (fs = 24, showBars = true) => {
  const max = Math.max(...T.plots.map(p => p.c));
  const dev = n => String(n).replace(/\d/g, d => '०१२३४५६७८९'[d]);
  return `<div class="plots" style="font-size:${fs}px">
  ${T.plots.map(p => `<div class="plot"><div class="plot-top"><div class="size" style="font-size:1.45em">${p.r}<small>चौ. फूट</small></div><div class="count">${dev(p.c)} प्लॉट</div></div>${showBars ? `<div class="bar"><i style="width:${(p.c / max) * 100}%"></i></div>` : ''}</div>`).join('')}
</div>`;
};

export const locationList = (fs = 24, cls = 'on-light') => `
<ul class="list ${cls}" style="font-size:${fs}px">
  ${T.location.map(l => `<li>${icon('pin')}<div><b>${l.b}</b><div style="opacity:.8;font-size:.85em">${l.s}</div></div></li>`).join('')}
</ul>`;

/* Map labels, in pixel coordinates of assets/map.png (1386 x 620). */
const MAP_W = 1386, MAP_H = 620;
const PLOT = [[729, 487], [860, 484], [864, 528], [728, 530]];
const ROAD = [[832, 250], [878, 620]];
const LABELS = {
  bus: { x: 250, y: 232, t: 'धाराशिव बसस्टँड', cls: 'dot' },
  shivaji: { x: 214, y: 371, t: 'छत्रपती शिवाजी महाराज चौक', cls: '', style: 'transform:translate(0,-50%)' },
  hospital: { x: 800, y: 238, t: 'अक्षय हॉस्पिटल', cls: 'dot' },
  bhavani: { x: 1282, y: 42, t: 'भवानी चौक', cls: 'left' },
  road: { x: 885, y: 395, t: '१८ मी. डी.पी. रोड', cls: 'road' },
  project: { x: 796, y: 532, t: 'श्री दत्त दिगंबर नगर', cls: 'project' },
};
const DOTS = { shivaji: [195, 383], bhavani: [1282, 42] };

export const map = ({ x = 0, y = 0, w = MAP_W, h = MAP_H, lf = 2.4, labels = Object.keys(LABELS), radius = 14, credit = true } = {}) => `
<div class="map" style="aspect-ratio:${w}/${h};--lf:${lf};border-radius:${radius}px">
  <div class="map-inner" style="left:${(-x / w) * 100}%;top:${(-y / h) * 100}%;width:${(MAP_W / w) * 100}%;height:${(MAP_H / h) * 100}%">
    <img src="assets/map.png" alt="">
    <svg viewBox="0 0 ${MAP_W} ${MAP_H}" preserveAspectRatio="none">
      <polyline points="${ROAD.map(p => p.join(',')).join(' ')}" fill="none" stroke="#f5be14" stroke-width="10" stroke-linecap="round"/>
      <polygon points="${PLOT.map(p => p.join(',')).join(' ')}" fill="rgba(47,158,68,.45)" stroke="#fff" stroke-width="4" stroke-linejoin="round"/>
      ${labels.filter(k => DOTS[k]).map(k => `<circle cx="${DOTS[k][0]}" cy="${DOTS[k][1]}" r="9" fill="#e3a21a" stroke="#fff" stroke-width="4"/>`).join('')}
    </svg>
    ${labels.map(k => { const L = LABELS[k]; return `<div class="map-label ${L.cls}" style="left:${(L.x / MAP_W) * 100}%;top:${(L.y / MAP_H) * 100}%;${L.style || ''}">${L.t}</div>`; }).join('')}
  </div>
  ${credit ? '<div class="map-credit">नकाशा: Google Maps</div>' : ''}
</div>`;

export const phonesBlock = (fs = 60, align = 'left') => `
<div style="text-align:${align}">
  <div class="phones" style="font-size:${fs}px">${T.phones.join('<br>')}</div>
  <div class="cream" style="font-size:${Math.round(fs * 0.32)}px;font-weight:600;margin-top:.3em">${T.callWa}</div>
</div>`;

export const developerBlock = (logoSize = 90, fs = 26) => `
<div class="callout" style="gap:${Math.round(fs * 0.7)}px">
  ${logo(logoSize)}
  <div style="line-height:1.15">
    <div class="cream" style="font-size:${fs * 0.7}px;font-weight:500;opacity:.85">${T.developerLabel}</div>
    <div class="white display" style="font-size:${fs * 1.25}px;white-space:nowrap">${T.developer}</div>
    <div class="cream" style="font-size:${fs * 0.68}px;opacity:.85;white-space:nowrap">${T.address}</div>
  </div>
</div>`;

export const scanBlock = (size = 140, fs = 22) => `
<div class="callout" style="gap:${Math.round(fs * 0.7)}px">
  ${qr(size)}
  <div class="cream" style="font-size:${fs}px;font-weight:700;line-height:1.2;max-width:5.5em">${T.scan}</div>
</div>`;

export const page = (title, w, h, css, body, opts = {}) => `<!DOCTYPE html>
<html lang="mr"><head><meta charset="utf-8"><title>${title}</title>
<link rel="stylesheet" href="styles.css">
<style>
  @page { size: ${opts.pageW || w + 'px'} ${opts.pageH || h + 'px'}; margin: 0; }
  html, body { width: ${w * (opts.zoom || 1)}px; height: ${h * (opts.zoom || 1)}px; }
  .canvas { width: ${w}px; height: ${h}px; ${opts.zoom ? `zoom:${opts.zoom};` : ''} }
  ${css}
</style></head>
<body><div class="canvas">${body}</div></body></html>`;
