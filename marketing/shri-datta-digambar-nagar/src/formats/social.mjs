import { T, icon } from '../content.mjs';
import { logo, qr, stats, badge, map, page } from '../components.mjs';

const phonesRow = (fs, gap = 28) => `
<div class="callout" style="gap:${gap}px">
  <span class="ico-circle" style="width:${fs * 1.25}px;height:${fs * 1.25}px">${icon('phone')}</span>
  <div><div class="phones" style="font-size:${fs}px">${T.phones.join('<br>')}</div>
  <div class="cream" style="font-size:${Math.round(fs * 0.36)}px;font-weight:600;margin-top:4px">${T.callWa}</div></div>
</div>`;

const highlights = (fs) => `
<div style="display:grid;grid-template-columns:repeat(3,1fr);gap:${fs}px;width:100%;text-align:left;font-size:${fs}px">
  ${T.location.map((l, i) => `<div class="callout" style="align-items:flex-start;gap:.55em">
    <span class="ico-circle" style="width:2.1em;height:2.1em;background:rgba(227,162,26,.16);color:var(--gold)">${icon(['bus', 'highway', 'pin'][i])}</span>
    <div style="line-height:1.2"><b class="white">${l.b}</b><div class="cream" style="font-size:.8em;opacity:.85;margin-top:2px">${l.s}</div></div></div>`).join('')}
</div>`;

// Instagram / Facebook / WhatsApp feed post, 4:5
function post() {
  const W = 1080, H = 1350;
  const css = `
    .hero { height: 100%; padding: 64px 60px 0; display: flex; flex-direction: column; align-items: center; --ray-y: 22%; }
    .box { margin-top: 34px; width: 100%; border: 2px solid rgba(227,162,26,.45); border-radius: 22px; background: rgba(8,40,38,.45); }
    .foot { margin-top: auto; width: calc(100% + 120px); display: flex; align-items: center; justify-content: space-between;
            padding: 30px 60px 40px; background: rgba(8,40,38,.75); border-top: 2px solid rgba(227,162,26,.4); }
  `;
  const body = `
  <section class="hero rays"><div class="sparkle"></div>
    <div class="gold" style="font-size:26px;font-weight:700">${T.invocation}</div>
    <div style="margin:20px 0 14px">${logo(116)}</div>
    <div style="font-size:28px;font-weight:600">${T.presenter} · <span class="gold">${T.owner}</span></div>
    <h1 class="display white" style="font-size:132px;margin-top:8px">${T.title}</h1>
    <div class="rule-gold" style="width:360px;margin:8px auto 18px"></div>
    <div class="display gold" style="font-size:50px">${T.tagline}</div>
    <div style="font-size:26px;opacity:.9;margin-top:8px">${T.kind} · ${T.address}</div>
    <div class="box">${stats('dark', 23)}</div>
    <div style="margin-top:34px">${highlights(23)}</div>
    <div style="margin-top:34px">${badge(22, false)}</div>
    <div class="foot">
      ${phonesRow(54)}
      <div class="callout" style="gap:16px">${qr(132)}<div class="cream" style="font-size:22px;font-weight:700;line-height:1.2;width:4.5em">${T.scan}</div></div>
    </div>
  </section>`;
  return { name: 'instagram-post-4x5', w: W, h: H, html: page('Post 4:5', W, H, css, body) };
}

// Square post 1:1 (Instagram, Facebook, WhatsApp, LinkedIn)
function square() {
  const W = 1080, H = 1080;
  const css = `
    .hero { height: 100%; padding: 40px 60px; display: flex; flex-direction: column; align-items: center; justify-content: center; --ray-y: 18%; }
    .stats-wrap { margin-top: 32px; width: 100%; border-radius: 22px; overflow: hidden; box-shadow: 0 14px 40px rgba(0,0,0,.3); }
    .foot { margin-top: 44px; display: flex; align-items: center; justify-content: center; gap: 60px; }
  `;
  const body = `
  <section class="hero rays"><div class="sparkle"></div>
    <div class="callout" style="gap:18px">${logo(82)}<div style="text-align:left;line-height:1.2">
      <div class="gold" style="font-size:22px;font-weight:700">${T.invocation}</div>
      <div style="font-size:24px;font-weight:600">${T.presenter} · <span class="gold">${T.owner}</span></div></div></div>
    <h1 class="display white" style="font-size:126px;margin-top:24px">${T.title}</h1>
    <div class="display gold" style="font-size:46px;margin-top:6px">${T.tagline}</div>
    <div style="font-size:24px;opacity:.9;margin-top:6px">${T.address}</div>
    <div class="stats-wrap">${stats('', 22)}</div>
    <div style="margin-top:34px">${highlights(22)}</div>
    <div class="foot">${phonesRow(52)}<div style="width:2px;height:120px;background:rgba(227,162,26,.4)"></div>
      <div class="cream" style="font-size:26px;font-weight:600;line-height:1.3;text-align:left">${T.sanction}<br><span class="latin" style="opacity:.75;font-size:.85em">${T.sanctionEn}</span></div></div>
  </section>`;
  return { name: 'square-1x1', w: W, h: H, html: page('Square 1:1', W, H, css, body) };
}

// Story / Reel cover / WhatsApp status, 9:16. Keeps clear of the top 250 px and bottom 340 px.
function story() {
  const W = 1080, H = 1920;
  const css = `
    .hero { height: 100%; padding: 285px 70px 0; display: flex; flex-direction: column; align-items: center; --ray-y: 20%; }
    .cards { display: grid; grid-template-columns: 1fr 1fr; gap: 14px; width: 100%; margin-top: 26px; }
    .card { border: 2px solid rgba(227,162,26,.45); border-radius: 18px; padding: 12px 10px 10px; background: rgba(8,40,38,.5); }
  `;
  const body = `
  <section class="hero rays"><div class="sparkle"></div>
    <div class="gold" style="font-size:28px;font-weight:700">${T.invocation}</div>
    <div style="margin:14px 0 10px">${logo(104)}</div>
    <div style="font-size:28px;font-weight:600">${T.presenter}</div>
    <div class="display gold" style="font-size:40px">${T.owner}</div>
    <h1 class="display white" style="font-size:146px;line-height:.96;margin-top:8px">श्री दत्त<br>दिगंबर नगर</h1>
    <div class="rule-gold" style="width:360px;margin:16px auto"></div>
    <div class="display gold" style="font-size:46px">${T.tagline}</div>
    <div style="font-size:26px;opacity:.9;margin-top:6px">${T.address}</div>
    <div class="cards">
      ${T.stats.map(s => `<div class="card"><div class="display gold" style="font-size:66px;line-height:1">${s.n}${s.unit ? ` <span style="font-size:.5em">${s.unit}</span>` : ''}</div><div class="cream" style="font-size:25px;font-weight:500">${s.l}</div></div>`).join('')}
    </div>
    <div style="margin-top:24px">${badge(22, false)}</div>
    <div style="margin-top:26px">${phonesRow(58)}</div>
  </section>`;
  return { name: 'story-9x16', w: W, h: H, html: page('Story 9:16', W, H, css, body) };
}

// Link preview / Open Graph / LinkedIn / X image, 1.91:1
function link() {
  const W = 1200, H = 630;
  const css = `
    .hero { height: 100%; padding: 40px 56px; display: grid; grid-template-columns: 1fr auto; gap: 40px; align-items: center; text-align: left; --ray-y: 50%; }
  `;
  const body = `
  <section class="hero rays"><div class="sparkle"></div>
    <div>
      <div class="gold" style="font-size:24px;font-weight:700">${T.invocation}</div>
      <h1 class="display white" style="font-size:104px;margin-top:6px">${T.title}</h1>
      <div class="display gold" style="font-size:44px;margin-top:4px">${T.tagline}</div>
      <div style="font-size:24px;opacity:.9;margin-top:6px">${T.kind} · ${T.address}</div>
      <div style="display:flex;gap:10px;margin-top:22px">
        ${T.stats.map(s => `<span class="badge" style="font-size:19px;padding:.3em .75em .25em;white-space:nowrap"><b class="gold">${s.n}${s.unit ? ' ' + s.unit : ''}</b> ${s.l}</span>`).join('')}
      </div>
      <div class="phones" style="font-size:50px;margin-top:26px">${T.phones.join(' · ')}</div>
    </div>
    <div style="text-align:center">${logo(150)}</div>
  </section>`;
  return { name: 'link-preview-1200x630', w: W, h: H, html: page('Link preview', W, H, css, body) };
}

// Facebook page cover. Content stays in the centre (mobile crops the sides) and clear of the profile photo at bottom left.
function fbCover() {
  const W = 1640, H = 624;
  const css = `
    .hero { height: 100%; padding: 0 220px; display: grid; grid-template-columns: 1fr auto; gap: 50px; align-items: center; text-align: left; --ray-y: 50%; }
  `;
  const body = `
  <section class="hero rays"><div class="sparkle"></div>
    <div>
      <div style="font-size:26px;font-weight:600"><span class="gold">${T.invocation}</span> · ${T.presenter}</div>
      <h1 class="display white" style="font-size:100px;margin-top:4px;white-space:nowrap">${T.title}</h1>
      <div class="display gold" style="font-size:42px">${T.tagline}</div>
      <div style="font-size:25px;opacity:.9;margin-top:8px">${T.kind} · ${T.address}</div>
      <div style="margin-top:20px">${badge(20, true)}</div>
    </div>
    <div style="text-align:center">
      <div class="display cream" style="font-size:28px">४+ एकर · ५७ प्लॉट · ६० फूट रस्ता</div>
      <div class="phones" style="font-size:56px;margin-top:10px">${T.phones.join('<br>')}</div>
      <div class="cream" style="font-size:22px;font-weight:600;margin-top:6px">${T.callWa}</div>
    </div>
  </section>`;
  return { name: 'facebook-cover-1640x624', w: W, h: H, html: page('Facebook cover', W, H, css, body) };
}

export default () => [post(), square(), story(), link(), fbCover()];
