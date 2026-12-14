import { T, icon } from '../content.mjs';
import { logo, qr, badge, amenities, plots, map, page } from '../components.mjs';

// Instagram / LinkedIn / Facebook carousel: 6 slides, 4:5 (1080 x 1350)
const W = 1080, H = 1350, N = 6;
const dev = n => String(n).replace(/\d/g, d => '०१२३४५६७८९'[d]);

const css = `
  .slide { height: 100%; display: flex; flex-direction: column; padding: 56px 64px 0; position: relative; }
  .slide.light { background: var(--paper); }
  .slide.dark { background: linear-gradient(180deg, var(--green), var(--green-deep)); color: var(--white); }
  .top { display: flex; align-items: center; justify-content: space-between; font-size: 24px; font-weight: 700; }
  .top .brand { display: flex; align-items: center; gap: 14px; }
  .pager { font-size: 22px; font-weight: 700; padding: 6px 16px 4px; border-radius: 999px; border: 2px solid currentColor; opacity: .7; }
  .kicker { font-size: 28px; font-weight: 700; color: var(--gold); margin-top: 52px; }
  .light .kicker { color: #9a6a06; } /* darker gold: 4.6:1 on paper */
  .bottom { margin-top: auto; margin-left: -64px; margin-right: -64px; }
  .next { position: absolute; right: 64px; bottom: 44px; display: flex; align-items: center; gap: 10px; font-size: 24px; font-weight: 700; }
  .next svg { width: 30px; height: 30px; }
`;

const top = (i, dark) => `
<div class="top"><div class="brand">${logo(58)}<span class="${dark ? 'white' : 'green'}">${T.title}</span></div>
<div class="pager ${dark ? 'cream' : 'green'}">${dev(i)}/${dev(N)}</div></div>`;
const next = (dark) => `<div class="next ${dark ? 'gold' : 'green'}">पुढे पाहा ${icon('swipe')}</div>`;

const slides = [
  // 1. Cover
  (i) => `<section class="slide dark hero rays" style="--ray-y:38%;text-align:center"><div class="sparkle"></div>
    ${top(i, true)}
    <div style="margin:auto 0;padding-bottom:40px">
      <div class="gold" style="font-size:28px;font-weight:700">${T.invocation}</div>
      <div style="display:flex;justify-content:center;margin:22px 0 16px">${logo(150)}</div>
      <div style="font-size:28px;font-weight:600">${T.presenter} · <span class="gold">${T.owner}</span></div>
      <h1 class="display white" style="font-size:132px;margin-top:8px">${T.title}</h1>
      <div class="rule-gold" style="width:360px;margin:8px auto 20px"></div>
      <div class="display gold" style="font-size:52px">${T.tagline}</div>
      <div style="font-size:27px;opacity:.9;margin-top:10px">${T.kind} · ${T.address}</div>
    </div>
    <div class="bottom"><div class="stripe"></div></div>${next(true)}</section>`,

  // 2. At a glance
  (i) => `<section class="slide light">${top(i)}
    <div class="kicker">प्रकल्प एका नजरेत</div>
    <h2 class="display" style="font-size:76px;margin-top:6px">नियोजनबद्ध, प्रशस्त, मंजूर</h2>
    <div style="display:grid;grid-template-columns:1fr 1fr;gap:24px;margin-top:46px">
      ${T.stats.map(s => `<div style="background:var(--white);border-radius:22px;padding:44px 30px 38px;border-top:8px solid var(--gold);box-shadow:0 12px 30px rgba(14,59,57,.08)">
        <div class="display" style="font-size:110px;line-height:1">${s.n}${s.unit ? ` <span style="font-size:.45em">${s.unit}</span>` : ''}</div>
        <div style="font-size:30px;color:var(--muted);font-weight:500;margin-top:6px">${s.l}</div></div>`).join('')}
    </div>
    <div style="margin-top:34px;display:flex;gap:18px;align-items:center;background:var(--green);color:var(--white);border-radius:18px;padding:22px 26px">
      <span class="ico-circle" style="width:64px;height:64px">${icon('shield')}</span>
      <div style="font-size:28px;font-weight:700;line-height:1.25">${T.sanction}<div class="latin cream" style="font-size:22px;font-weight:500">${T.sanctionEn}</div></div>
    </div>
    ${next()}</section>`,

  // 3. Location
  (i) => `<section class="slide light">${top(i)}
    <div class="kicker">उत्तम लोकेशन</div>
    <h2 class="display" style="font-size:76px;margin-top:6px">शहराच्या मध्यवर्ती ठिकाणी</h2>
    <div style="margin-top:38px">${map({ x: 150, y: 20, w: 1000, h: 600, lf: 3.0, labels: ['bus', 'shivaji', 'hospital', 'road', 'project'], radius: 20 })}</div>
    <ul class="list on-light" style="font-size:32px;gap:24px;margin-top:40px">
      ${T.location.map((l, k) => `<li style="align-items:center;gap:18px"><span class="ico-circle" style="width:60px;height:60px;background:var(--green);color:var(--gold)">${icon(['bus', 'highway', 'pin'][k])}</span>
        <div style="line-height:1.2"><b>${l.b}</b> <span style="color:var(--muted);font-size:.8em">— ${l.s}</span></div></li>`).join('')}
    </ul>
    ${next()}</section>`,

  // 4. Amenities
  (i) => `<section class="slide dark hero rays on-dark" style="text-align:left;--ray-y:0%"><div class="sparkle"></div>${top(i, true)}
    <div class="kicker">प्रकल्पातील सुविधा</div>
    <h2 class="display white" style="font-size:76px;margin-top:6px">आधुनिक जीवनशैलीसाठी परिपूर्ण सुविधा</h2>
    <div style="margin-top:36px">${amenities('tiles', 27, 2)}</div>
    ${next(true)}</section>`,

  // 5. Plot sizes + layout
  (i) => `<section class="slide light">${top(i)}
    <div class="kicker">प्लॉटचे आकार</div>
    <h2 class="display" style="font-size:76px;margin-top:6px">आपल्या गरजेनुसार निवडा</h2>
    <div style="font-size:28px;color:var(--muted);margin-top:4px">एकूण ५७ रहिवासी प्लॉट · प्रत्येक प्लॉटला रस्ता</div>
    <div style="margin-top:28px">${plots(30)}</div>
    <div style="margin-top:26px;background:var(--white);border-radius:18px;padding:14px;box-shadow:0 10px 28px rgba(14,59,57,.08)">
      <img src="assets/layout.png" style="width:100%;display:block;border-radius:10px" alt="Layout plan">
    </div>
    <div style="font-size:20px;color:var(--muted);margin-top:10px">लेआउट नकाशा · ${T.survey}</div>
    ${next()}</section>`,

  // 6. CTA
  (i) => `<section class="slide dark hero rays" style="--ray-y:30%;text-align:center"><div class="sparkle"></div>${top(i, true)}
    <div style="margin-top:84px">
      <div class="cream" style="font-size:30px;font-weight:500">${T.ctaPre}</div>
      <div class="display gold" style="font-size:88px;line-height:1.05;margin-top:8px">गावाकडची हक्काची जागा<br>आजच निश्चित करा!</div>
      <div class="cream" style="font-size:28px;margin-top:14px">${T.ctaSub}</div>
    </div>
    <div style="display:flex;justify-content:center;align-items:center;gap:50px;margin-top:60px">
      <div><div class="phones" style="font-size:78px">${T.phones.join('<br>')}</div><div class="cream" style="font-size:26px;font-weight:600">${T.callWa}</div></div>
      <div>${qr(200)}<div class="cream" style="font-size:22px;font-weight:700;margin-top:10px">${T.scan}</div></div>
    </div>
    <div style="margin-top:56px;border:2px solid rgba(227,162,26,.4);border-radius:18px;padding:18px 24px;background:rgba(8,40,38,.5)">
      <div class="display gold" style="font-size:30px">${T.nriTitle}</div>
      <div class="cream" style="font-size:23px;margin-top:2px">${T.nri.join(' · ')}</div>
    </div>
    <div class="approval" style="font-size:17px;margin-top:auto;padding-bottom:34px">${T.developer} · ${T.address}<br>${T.approval}</div>
  </section>`,
];

export default () => slides.map((fn, k) => ({
  name: `carousel-${String(k + 1).padStart(2, '0')}`, dir: 'social/carousel', w: W, h: H,
  html: page(`Carousel ${k + 1}`, W, H, css, fn(k + 1)),
}));
