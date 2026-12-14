import { T, icon } from '../content.mjs';
import { logo, qr, badge, amenities, page } from '../components.mjs';

const dev = n => String(n).replace(/\d/g, d => '०१२३४५६७८९'[d]);

// Roll-up standee 3 x 6 ft (36 x 72 in) + 0.25 in bleed = 36.5 x 72.5 in.
// Designed at 1/4 size (876 x 1740 px) and zoomed 4x, so the PDF comes out at full size with vector text.
// The bottom ~6 in sits low or inside the stand, so only the approval line goes there.
function standee() {
  const W = 876, H = 1740;
  const css = `
    .canvas { display:flex; flex-direction:column; }
    .canvas > * { flex-shrink:0; }
    .s-hero { padding: 40px 50px 26px; --ray-y: 15%; }
    .s-sec { padding: 0 50px; }
    .grid2 { display:grid; grid-template-columns:1fr 1fr; gap:12px; }
    .s-stat { background:#fff; border-radius:14px; border-top:5px solid var(--gold); padding:14px 16px 12px; box-shadow:0 6px 18px rgba(14,59,57,.08); }
    .s-cta { margin-top:auto; background:linear-gradient(180deg, var(--green), var(--green-deep)); padding:28px 50px 26px; text-align:center; }
  `;
  const body = `
  <section class="hero rays s-hero"><div class="sparkle"></div>
    <div class="gold" style="font-size:22px;font-weight:700">${T.invocation}</div>
    <div style="display:flex;justify-content:center;margin:12px 0 8px">${logo(96)}</div>
    <div style="font-size:22px;font-weight:600">${T.presenter}</div>
    <div class="display gold" style="font-size:32px">${T.owner}</div>
    <h1 class="display white" style="font-size:106px;line-height:.95;margin-top:4px">श्री दत्त<br>दिगंबर नगर</h1>
    <div class="rule-gold" style="width:300px;margin:10px auto"></div>
    <div class="display gold" style="font-size:38px;line-height:1.1">आपल्या धाराशिवमध्ये,<br>आपल्या हक्काची जागा</div>
    <div style="font-size:19px;opacity:.9;margin:8px 0 12px">${T.kind} · ${T.address}</div>
    ${badge(15, false)}
  </section>
  <div class="stripe" style="height:10px"></div>

  <section class="s-sec" style="padding-top:24px">
    <div class="grid2" style="grid-template-columns:repeat(4,1fr);gap:10px;text-align:center">
      ${T.stats.map(s => `<div class="s-stat" style="padding:12px 6px 10px"><div class="display" style="font-size:40px;line-height:1">${s.n}${s.unit ? ` <span style="font-size:.5em">${s.unit}</span>` : ''}</div><div style="font-size:15.5px;color:var(--muted);font-weight:500;line-height:1.2;margin-top:4px">${s.l}</div></div>`).join('')}
    </div>
  </section>

  <section class="s-sec" style="padding-top:24px">
    <h2 class="h2" style="font-size:30px;margin-bottom:12px">प्रकल्पातील सुविधा</h2>
    ${amenities('', 17.5, 2)}
  </section>

  <section class="s-sec" style="padding-top:22px">
    <h2 class="h2" style="font-size:30px;margin-bottom:12px">प्लॉटचे आकार <span style="font-family:Mukta;font-weight:500;font-size:.6em;color:var(--muted)">(चौ. फूट)</span></h2>
    <div class="grid2" style="gap:10px">
      ${T.plots.map(p => `<div style="background:#fff;border-radius:12px;padding:10px 14px;display:flex;justify-content:space-between;align-items:baseline;box-shadow:0 4px 14px rgba(14,59,57,.07)">
        <span class="display" style="font-size:26px">${p.r}</span><b style="font-size:17px">${dev(p.c)} प्लॉट</b></div>`).join('')}
    </div>
  </section>

  <section class="s-cta" style="margin-top:26px">
    <div class="display gold" style="font-size:40px;line-height:1.08">गावाकडची हक्काची जागा<br>आजच निश्चित करा!</div>
    <div style="display:flex;justify-content:center;align-items:center;gap:30px;margin-top:20px">
      <div><div class="phones" style="font-size:58px">${T.phones.join('<br>')}</div><div class="cream" style="font-size:19px;font-weight:600">${T.callWa}</div></div>
      <div>${qr(118)}<div class="cream" style="font-size:15px;font-weight:700;margin-top:6px">${T.scan}</div></div>
    </div>
    <div class="cream" style="font-size:17px;margin-top:16px">${T.developer} · ${T.address}</div>
    <div class="approval" style="font-size:11.5px;margin-top:28px">${T.approval}</div>
  </section>`;
  return { name: 'standee-3x6ft', dir: 'print', w: W, h: H, zoom: 4, jpg: true,
    html: page('Standee 3x6 ft', W, H, css, body, { zoom: 4 }), pdf: { width: '36.5in', height: '72.5in' } };
}

// Hoarding / flex banner 20 x 10 ft (2:1). Also fits 40x20, 30x15, 12x6 ft.
// Designed at 1920 x 960. PDF is 1:4 scale (60 x 30 in, vector text): print at 400%.
function hoarding(fullJpg) {
  const W = 1920, H = 960;
  const css = `
    .canvas { display:grid; grid-template-columns: 1fr 700px; }
    .h-left { padding: 0 40px 56px 90px; text-align:left; --ray-y: 30%; display:flex; flex-direction:column; justify-content:center; }
    .h-right { background: var(--green-deep); border-left: 6px solid var(--gold); padding: 0 50px 56px; justify-content:center; text-align:center; color:#fff;
               display:flex; flex-direction:column; align-items:center; }
    .h-foot { position:absolute; left:0; right:0; bottom:0; height:56px; background: rgba(4,24,22,.92); display:flex; align-items:center; justify-content:center; }
  `;
  const body = `
  <section class="hero rays h-left"><div class="sparkle"></div>
    <div style="font-size:30px;font-weight:600"><span class="gold">${T.invocation}</span> &nbsp; ${T.presenter} · <span class="gold">${T.owner}</span></div>
    <h1 class="display white" style="font-size:164px;margin-top:14px;white-space:nowrap;text-shadow:0 8px 30px rgba(0,0,0,.4)">${T.title}</h1>
    <div class="display gold" style="font-size:62px">${T.tagline}</div>
    <div style="font-size:32px;opacity:.92;margin-top:10px">${T.kind} · ${T.address}</div>
    <div style="margin-top:44px;border:2px solid rgba(227,162,26,.45);border-radius:22px;background:rgba(8,40,38,.5)">
      <div class="stats dark" style="font-size:30px">${T.stats.map(s => `<div class="stat"><div class="n" style="font-size:2.3em">${s.n}${s.unit ? ` <small>${s.unit}</small>` : ''}</div><div class="l">${s.l}</div></div>`).join('')}</div>
    </div>
    <div style="margin-top:34px">${badge(26, true)}</div>
  </section>
  <section class="h-right">
    ${logo(140)}
    <div class="cream" style="font-size:30px;font-weight:600;margin-top:26px">साइट व्हिजिट, दर व उपलब्ध प्लॉटसाठी</div>
    <div class="phones" style="font-size:84px;margin-top:10px;white-space:nowrap">${T.phones.join('<br>')}</div>
    <div class="cream" style="font-size:32px;font-weight:600;margin-top:8px">${T.callWa}</div>
    <div class="callout" style="gap:20px;margin-top:28px">${qr(140)}<div class="cream" style="font-size:28px;font-weight:700;text-align:left;line-height:1.2">स्कॅन करा,<br>थेट लोकेशन</div></div>
  </section>
  <div class="h-foot"><div class="approval" style="font-size:19px;color:rgba(255,255,255,.8)">${T.approval}</div></div>`;
  const html = page('Hoarding 20x10 ft', W, H, css, body, { zoom: fullJpg ? 1 : 3 });
  return fullJpg
    ? { name: 'hoarding-20x10ft-fullsize', out: 'hoarding-20x10ft', dir: 'print', w: W, h: H, scale: 6.25, jpg: true, html }
    : { name: 'hoarding-20x10ft-pdf', out: 'hoarding-20x10ft-scale-1-4', dir: 'print', w: W, h: H, zoom: 3, html, pdf: { width: '60in', height: '30in' }, skipImage: true };
}

export default () => [standee(), hoarding(false), hoarding(true)];
