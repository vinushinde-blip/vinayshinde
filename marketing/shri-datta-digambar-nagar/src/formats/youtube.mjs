import { T, icon } from '../content.mjs';
import { logo, map, page } from '../components.mjs';

// YouTube thumbnails, 1280 x 720. The bottom-right corner (~200 x 70) is left clear for the video length badge.
const W = 1280, H = 720;
const chips = (fs, list = ['५७ प्लॉट', '६० फूट रस्ता', 'मंजूर लेआउट']) =>
  `<div style="display:flex;gap:12px;flex-wrap:wrap">${list.map(t => `<span class="badge" style="font-size:${fs}px;padding:.25em .8em .2em;color:var(--white)">${t}</span>`).join('')}</div>`;

// Cop hero ad
function heroAd() {
  const css = `.wrap { height:100%; display:grid; grid-template-columns: 500px 1fr; }
    .pic { background: url(assets/hero-cop.jpg) center 12%/cover; }
    .txt { padding: 54px 56px 0 50px; text-align:left; display:flex; flex-direction:column; --ray-y: 60%; }`;
  const body = `<div class="wrap"><div class="pic"></div>
  <div class="txt hero rays"><div class="sparkle"></div>
    <div class="display white" style="font-size:66px;line-height:1.05">बस! अब किराया नहीं…</div>
    <div class="display gold" style="font-size:118px;line-height:1;margin-top:10px;text-shadow:0 6px 24px rgba(0,0,0,.4)">अब अपनी<br>ज़मीन!</div>
    <div class="callout" style="gap:16px;margin-top:26px">${logo(74)}<div>
      <div class="display white" style="font-size:42px">${T.title}</div>
      <div class="cream" style="font-size:24px">सांजा रोड, धाराशिव</div></div></div>
    <div style="margin-top:22px">${chips(22)}</div>
  </div></div>`;
  return { name: 'youtube-thumb-hero-ad', dir: 'social/youtube', w: W, h: H, html: page('YT hero ad', W, H, css, body) };
}

// Corporate film
function corporate() {
  const css = `.bg { position:absolute; inset:0; }
    .bg .map { border-radius:0; height:100%; aspect-ratio:auto !important; }
    .shade { position:absolute; inset:0; background: linear-gradient(90deg, rgba(8,40,38,.97) 0%, rgba(8,40,38,.9) 48%, rgba(8,40,38,.1) 66%, transparent); }
    .txt { position:absolute; left:60px; top:56px; width:720px; color:#fff; }`;
  const body = `<div class="bg">${map({ x: 250, y: 215, w: 720, h: 405, lf: 2.9, labels: ['project'], radius: 0, credit: false })}</div>
  <div class="shade"></div>
  <div class="txt">
    <div class="callout" style="gap:16px">${logo(84)}<div><div class="cream" style="font-size:24px;font-weight:600">${T.presenter}</div><div class="gold display" style="font-size:32px">${T.owner}</div></div></div>
    <h1 class="display white" style="font-size:124px;line-height:.98;margin-top:22px">श्री दत्त<br>दिगंबर नगर</h1>
    <div class="display gold" style="font-size:40px;margin-top:14px">आपल्या धाराशिवमध्ये, हक्काची जागा</div>
    <div style="margin-top:22px">${chips(22, ['४+ एकर', '५७ प्लॉट', '६० फूट रस्ता', '१६,००० चौ. फूट ओपन स्पेस'])}</div>
  </div>
  <div style="position:absolute;right:28px;top:24px;font-size:16px;color:#fff;opacity:.8;text-shadow:0 1px 2px #000">नकाशा: Google Maps</div>`;
  return { name: 'youtube-thumb-corporate', dir: 'social/youtube', w: W, h: H, html: page('YT corporate', W, H, css, body) };
}

// Explainer
function explainer() {
  const css = `.top { height: 330px; padding: 36px 60px 0; text-align:left; --ray-y: 10%; }
    .card { position:absolute; left:60px; right:60px; top:252px; background:#fff; border-radius:22px; padding:16px 16px 12px; box-shadow:0 20px 50px rgba(0,0,0,.25); }
    .pill { position:absolute; top:-26px; right:28px; background:var(--gold); color:var(--green); font-weight:800; font-family:Baloo; font-size:34px; padding:4px 22px 0; border-radius:999px; }`;
  const body = `<div class="hero rays top"><div class="sparkle"></div>
    <div style="display:flex;justify-content:space-between;align-items:flex-start">
      <div><div class="gold" style="font-size:30px;font-weight:700">प्रकल्प एका नजरेत · लेआउट नकाशा</div>
      <h1 class="display white" style="font-size:112px;margin-top:4px">${T.title}</h1></div>
      ${logo(112)}
    </div></div>
  <div class="card"><div class="pill">५७ रहिवासी प्लॉट</div>
    <img src="assets/layout.png" style="width:100%;display:block;border-radius:12px">
    <div style="display:flex;gap:26px;font-size:24px;font-weight:700;margin-top:10px;color:var(--green)">
      <span>${icon('road', 'style="width:1em;vertical-align:-.12em;color:var(--gold)"')} ६० फूट डी.पी. रस्ता</span>
      <span>${icon('park', 'style="width:1em;vertical-align:-.12em;color:var(--gold)"')} १६,००० चौ. फूट ओपन स्पेस</span>
      <span>${icon('shield', 'style="width:1em;vertical-align:-.12em;color:var(--gold)"')} मंजूर लेआउट</span>
    </div></div>`;
  return { name: 'youtube-thumb-explainer', dir: 'social/youtube', w: W, h: H, html: page('YT explainer', W, H, css, body) };
}

export default () => [heroAd(), corporate(), explainer()];
