import { T, icon } from '../content.mjs';
import { logo, stats, badge, amenities, map, phonesBlock, developerBlock, scanBlock, page } from '../components.mjs';

const dev = n => String(n).replace(/\d/g, d => '०१२३४५६७८९'[d]);

// A2 portrait poster: 420 x 594 mm + 3 mm bleed = 426 x 600 mm (1610 x 2268 px at 96 dpi).
// Text stays 70 px+ (≈18 mm) from the edges; the bleed is the outer 11 px.
export default function poster() {
  const W = 1610, H = 2268;
  const css = `
    .canvas { display: flex; flex-direction: column; }
    .canvas > * { flex-shrink: 0; }
    .p-hero { padding: 44px 100px 30px; --ray-y: 19%; }
    .p-sec { padding: 0 100px; }
    .p-loc { display: grid; grid-template-columns: 830px 1fr; gap: 44px; align-items: start; }
    .p-plots { display: grid; grid-template-columns: repeat(4, 1fr); gap: 20px; }
    .p-plot { background: var(--white); border-radius: 14px; padding: 18px 22px 18px; border-top: 6px solid var(--gold);
              box-shadow: 0 8px 24px rgba(14,59,57,.08); }
    .p-nri { margin-top: 16px; padding: 14px 20px; border-radius: 14px; background: var(--green); color: var(--white); }
    .p-amen .amen { row-gap: 12px; column-gap: 24px; }
    .p-cta { margin-top: auto; background: linear-gradient(180deg, var(--green), var(--green-deep)); padding: 28px 100px 22px; }
    .p-cta-row { display: flex; justify-content: space-between; gap: 40px; align-items: center; margin-top: 18px; }
  `;
  const max = Math.max(...T.plots.map(p => p.c));
  const body = `
  <section class="hero rays p-hero"><div class="sparkle"></div>
    <div class="gold" style="font-size:32px;font-weight:700;letter-spacing:.04em">${T.invocation}</div>
    <div style="display:flex;justify-content:center;margin:12px 0 8px">${logo(118)}</div>
    <div style="font-size:34px;font-weight:600">${T.presenter} · <span class="gold">${T.owner}</span></div>
    <h1 class="display white" style="font-size:178px;margin:0;text-shadow:0 6px 30px rgba(0,0,0,.35)">${T.title}</h1>
    <div class="rule-gold" style="width:520px;margin-bottom:12px"></div>
    <div class="gold display" style="font-size:60px">${T.tagline}</div>
    <div style="font-size:30px;margin:4px 0 16px;opacity:.92">${T.kind} · ${T.address}</div>
    ${badge(26)}
  </section>
  <div class="stripe"></div>
  ${stats('', 28)}
  <div class="stripe" style="height:6px"></div>

  <section class="p-sec" style="padding-top:28px">
    <h2 class="h2" style="font-size:46px;margin-bottom:14px">उत्तम लोकेशन</h2>
    <div class="p-loc">
      ${map({ lf: 2.05, radius: 16 })}
      <div>
        <ul class="list on-light" style="font-size:26px;gap:10px">
          ${T.location.map((l, i) => `<li style="align-items:center;gap:16px">
            <span class="ico-circle" style="width:52px;height:52px;background:var(--green);color:var(--gold);margin:0">${icon(['bus', 'highway', 'pin'][i])}</span>
            <div style="line-height:1.2"><b>${l.b}</b><div style="color:var(--muted);font-size:.8em">${l.s}</div></div></li>`).join('')}
        </ul>
        <div class="p-nri">
          <div class="display gold" style="font-size:30px;line-height:1.1">${T.nriTitle}</div>
          <div style="font-size:20px;line-height:1.3;margin:4px 0 8px;color:var(--cream)">${T.nriSub}</div>
          <div style="font-size:21px;line-height:1.35;font-weight:600">${T.nri.join(' · ')}</div>
        </div>
      </div>
    </div>
  </section>

  <section class="p-sec" style="padding-top:26px">
    <div style="display:flex;align-items:baseline;justify-content:space-between;margin-bottom:14px">
      <h2 class="h2" style="font-size:46px">प्लॉटचे आकार</h2>
      <div style="font-size:26px;color:var(--muted)">एकूण <b class="green">५७ रहिवासी प्लॉट</b> — आपल्या गरजेनुसार निवडा</div>
    </div>
    <div class="p-plots">
      ${T.plots.map(p => `<div class="p-plot">
        <div class="display" style="font-size:42px;line-height:1.05">${p.r}</div>
        <div style="font-size:23px;color:var(--muted);margin-top:4px">चौ. फूट · <b class="green">${dev(p.c)} प्लॉट</b></div>
        <div class="bar" style="font-size:24px"><i style="width:${(p.c / max) * 100}%"></i></div></div>`).join('')}
    </div>
  </section>

  <section class="p-sec p-amen" style="padding-top:26px;padding-bottom:26px">
    <h2 class="h2" style="font-size:46px;margin-bottom:16px">प्रकल्पातील सुविधा</h2>
    ${amenities('', 24, 5)}
  </section>

  <section class="p-cta">
    <div style="text-align:center">
      <div class="display gold" style="font-size:70px">${T.cta}</div>
      <div class="cream" style="font-size:28px">${T.ctaPre} — ${T.ctaSub}</div>
    </div>
    <div class="p-cta-row">
      ${developerBlock(112, 28)}
      <div class="callout" style="gap:22px">
        <span class="ico-circle" style="width:80px;height:80px">${icon('phone')}</span>
        ${phonesBlock(68)}
      </div>
      ${scanBlock(150, 26)}
    </div>
    <div class="approval" style="font-size:18px;text-align:center;margin-top:14px">${T.approval}</div>
  </section>`;
  return { name: 'poster-A2', dir: 'print', w: W, h: H, scale: 3, jpg: true, html: page('Poster A2', W, H, css, body), pdf: { width: '426mm', height: '600mm' } };
}
