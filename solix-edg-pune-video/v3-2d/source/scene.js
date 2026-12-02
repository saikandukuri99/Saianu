// Solix EDG · Healthcare & Pharma — 2D motion graphics (HTML/CSS/SVG), deterministic per frame.
const TL = await (await fetch('timeline.json')).json();
const TOTAL = TL.total;
const L = Object.fromEntries(TL.lines.map(l => [l.id, l]));
const S = id => L[id].start, E = id => L[id].end;
function wt(id, word, occ = 0) {
  const l = L[id], txt = l.text.toLowerCase(); let idx = -1;
  for (let i = 0; i <= occ; i++) idx = txt.indexOf(word.toLowerCase(), idx + 1);
  if (idx < 0) idx = 0;
  return l.start + (l.end - l.start) * (idx / txt.length) * 0.97;
}
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const ease = x => { x = clamp(x); return x * x * (3 - 2 * x); };
const eout = x => { x = clamp(x); return 1 - Math.pow(1 - x, 3); };
const eout5 = x => { x = clamp(x); return 1 - Math.pow(1 - x, 5); };
const einout = x => { x = clamp(x); return x < .5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2; };
const back = x => { x = clamp(x); const c = 1.6; return 1 + (c + 1) * Math.pow(x - 1, 3) + c * Math.pow(x - 1, 2); };
const prog = (t, t0, d = .5) => eout((t - t0) / d);
const lerp = (a, b, k) => a + (b - a) * k;
const q = id => document.getElementById(id);
function st(el, o, tf) { if (typeof el === 'string') el = q(el); if (!el) return; if (o !== null) el.style.opacity = o; if (tf !== undefined) el.style.transform = tf; }
const rise = (k, d = 40) => `translateY(${(1 - k) * d}px)`;
const draw = (id, k) => { const p = q(id); if (p) { p.style.strokeDasharray = '1 1'; p.style.strokeDashoffset = 1 - clamp(k); } };

const IC = {
  hospital: '<path d="M12 6v4M10 8h4"/><path d="M4 21V5a2 2 0 0 1 2-2h12a2 2 0 0 1 2 2v16"/><path d="M2 21h20"/><path d="M9 21v-4h6v4"/>',
  flask: '<path d="M9 3h6M10 3v6L4.5 19a1.5 1.5 0 0 0 1.3 2h12.4a1.5 1.5 0 0 0 1.3-2L14 9V3"/><path d="M7 15h10"/>',
  clip: '<rect x="8" y="2" width="8" height="4" rx="1"/><path d="M16 4h2a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2h2"/><path d="m9 14 2 2 4-4"/>',
  lock: '<rect x="4" y="11" width="16" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/>',
  alert: '<path d="M10.3 3.9 1.8 18a2 2 0 0 0 1.7 3h17a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0z"/><path d="M12 9v4M12 17h.01"/>',
  check: '<path d="M20 6 9 17l-5-5"/>', x: '<path d="M18 6 6 18M6 6l12 12"/>',
  user: '<circle cx="12" cy="8" r="4"/><path d="M4 21a8 8 0 0 1 16 0"/>',
  users: '<circle cx="9" cy="8" r="3.5"/><path d="M2.5 20a6.5 6.5 0 0 1 13 0"/><circle cx="17" cy="9" r="2.8"/><path d="M16 14.2A5.5 5.5 0 0 1 22 19"/>',
  archive: '<rect x="2" y="3" width="20" height="5" rx="1"/><path d="M4 8v11a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8M10 12h4"/>',
  snow: '<path d="M12 2v20M3.3 7l17.4 10M3.3 17 20.7 7"/><path d="m9 4 3 2 3-2M9 20l3-2 3 2"/>',
  trash: '<path d="M3 6h18M8 6V4h8v2M19 6l-1 14a2 2 0 0 1-2 2H8a2 2 0 0 1-2-2L5 6"/>',
  spark: '<path d="M12 3l1.9 5.6L19.5 10l-5.6 1.9L12 17.5l-1.9-5.6L4.5 10l5.6-1.4z"/>',
  eye: '<path d="M2 12s3.5-7 10-7 10 7 10 7-3.5 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3"/>',
  file: '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><path d="M14 2v6h6M8 13h8M8 17h6"/>',
  search: '<circle cx="11" cy="11" r="7"/><path d="m21 21-4.3-4.3"/>',
  db: '<ellipse cx="12" cy="5" rx="8" ry="3"/><path d="M4 5v14c0 1.7 3.6 3 8 3s8-1.3 8-3V5M4 12c0 1.7 3.6 3 8 3s8-1.3 8-3"/>',
  server: '<rect x="3" y="3" width="18" height="7" rx="2"/><rect x="3" y="14" width="18" height="7" rx="2"/><path d="M7 6.5h.01M7 17.5h.01"/>',
  scan: '<path d="M3 7V5a2 2 0 0 1 2-2h2M17 3h2a2 2 0 0 1 2 2v2M21 17v2a2 2 0 0 1-2 2h-2M7 21H5a2 2 0 0 1-2-2v-2"/><circle cx="12" cy="12" r="3"/>',
  receipt: '<path d="M4 2v20l3-2 3 2 3-2 3 2 3-2 1 .7V2l-1 .7-3-2-3 2-3-2-3 2-3-2z"/><path d="M8 8h8M8 12h8M8 16h5"/>',
  flaskc: '<path d="M10 2v7.5L4 20a1.5 1.5 0 0 0 1.3 2h13.4A1.5 1.5 0 0 0 20 20l-6-10.5V2"/><path d="M8.5 2h7"/>',
  cloud: '<path d="M17.5 19H7a5 5 0 1 1 1-9.9A6 6 0 0 1 19.5 11 4 4 0 0 1 17.5 19z"/>',
  layers: '<path d="m12 2 10 5-10 5L2 7z"/><path d="m2 17 10 5 10-5M2 12l10 5 10-5"/>',
  folder: '<path d="M4 20h16a2 2 0 0 0 2-2V8a2 2 0 0 0-2-2h-7.9a2 2 0 0 1-1.7-.9l-.8-1.2A2 2 0 0 0 7.9 3H4a2 2 0 0 0-2 2v13a2 2 0 0 0 2 2z"/>',
  tag: '<path d="M12.6 2.6A2 2 0 0 0 11.2 2H4a2 2 0 0 0-2 2v7.2a2 2 0 0 0 .6 1.4l8.7 8.7a2.4 2.4 0 0 0 3.4 0l6.6-6.6a2.4 2.4 0 0 0 0-3.4z"/><circle cx="7.5" cy="7.5" r="1.5"/>',
  link: '<path d="M10 13a5 5 0 0 0 7.5.5l3-3a5 5 0 0 0-7-7l-1.7 1.7"/><path d="M14 11a5 5 0 0 0-7.5-.5l-3 3a5 5 0 0 0 7 7l1.7-1.7"/>',
  activity: '<path d="M22 12h-4l-3 9L9 3l-3 9H2"/>', userCheck: '<circle cx="9" cy="8" r="4"/><path d="M2 21a7 7 0 0 1 14 0M16 11l2 2 4-4"/>',
  shield: '<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/>',
};
const icon = (n, c = '#fff', s = 32, w = 2) => `<svg width="${s}" height="${s}" viewBox="0 0 24 24" fill="none" stroke="${c}" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round" style="display:block">${IC[n]}</svg>`;
const badge = (n, c, s = 96, is = .5, bgA = '26') => `<div class="badge" style="width:${s}px;height:${s}px;background:${c}${bgA};border:2px solid ${c}66">${icon(n, c, s * is, 2)}</div>`;
const superEl = (id, text, top, size = 46) => `<div id="${id}" class="super" style="top:${top}px;font-size:${size}px">${text}</div>`;
const wm = (id, size) => `<div id="${id}" class="wm" style="font-weight:800;font-size:${size}px;letter-spacing:${size * .08}px;white-space:nowrap;line-height:1">${'SOLIX'.split('').map((c, i) => `<span style="display:inline-block;overflow:hidden;vertical-align:bottom"><span class="l" id="${id}${i}">${c}</span></span>`).join('')}<span class="l" id="${id}d" style="color:var(--red)">.</span></div>`;
function runWm(id, t, t0) {
  for (let i = 0; i < 5; i++) { const k = eout5((t - t0 - i * .06) / .7); st(id + i, 1, `translateY(${(1 - k) * 105}%)`); }
  const kd = back((t - t0 - .45) / .45); st(id + 'd', clamp(kd * 3), `scale(${Math.max(0, kd)})`);
}

// stage + sets
const stage = q('stage');
const SETS = [];
function defSet(o) { const d = document.createElement('div'); d.className = 'set'; d.innerHTML = o.html; stage.appendChild(d); o.dom = d; SETS.push(o); o.init && o.init(); return o; }

// section wipe (2D)
function wipeHtml(p, name, color) {
  return `<div id="${p}w" class="abs" style="left:0;top:440px;width:1920px;height:200px;background:${color};transform-origin:left"></div>
  <div id="${p}wt" class="abs center" style="left:0;top:440px;width:1920px;height:200px;font-weight:800;font-size:120px;letter-spacing:-3px">${name}</div>
  <div id="${p}tag" class="tag" style="background:${color}">${name.toUpperCase()}</div>`;
}
function runWipe(p, t, t0) {
  const kin = eout5((t - t0) / .55), kout = einout((t - t0 - 1.05) / .5);
  const w = q(p + 'w'); w.style.transformOrigin = kout > 0 ? 'right' : 'left';
  st(w, kout >= 1 ? 0 : 1, `scaleX(${kout > 0 ? 1 - kout : kin})`);
  st(p + 'wt', clamp((kin - .3) / .3) * (1 - clamp(kout * 2)), `translateY(${(1 - eout((t - t0 - .15) / .5)) * 40}px)`);
  st(p + 'tag', prog(t, t0 + 1.25, .4), `translateX(${(1 - prog(t, t0 + 1.25, .4)) * -20}px)`);
}
// clock
function clockHtml(id) {
  return `<div id="${id}" class="abs card row" style="left:1540px;top:50px;width:320px;height:118px;border-radius:24px;padding:0 24px;gap:20px;opacity:0">
   <svg width="78" height="78" viewBox="0 0 78 78"><circle cx="39" cy="39" r="32" stroke="rgba(255,255,255,.1)" stroke-width="7" fill="none"/>
   <circle id="${id}r" cx="39" cy="39" r="32" stroke="#f7a826" stroke-width="7" fill="none" stroke-linecap="round" pathLength="1" stroke-dasharray="1 1" transform="rotate(-90 39 39)"/>
   <line id="${id}h" x1="39" y1="39" x2="39" y2="17" stroke="#f7a826" stroke-width="4" stroke-linecap="round"/><circle cx="39" cy="39" r="4" fill="#f7a826" id="${id}c"/></svg>
   <div><div id="${id}t" class="mono" style="font-weight:800;font-size:38px;color:#f7a826">Day 1</div><div class="sub" style="font-size:18px">time to answer</div></div></div>`;
}
function runClock(id, t, t0, tStop) {
  const run = Math.max(0, Math.min(t, tStop) - t0), stopped = t > tStop + .05;
  const col = stopped ? '#2fcf7a' : '#f7a826', days = run * 2.3;
  q(id + 'r').style.strokeDashoffset = 1 - ((run * .5) % 1); q(id + 'r').setAttribute('stroke', col);
  const a = run * 2.4 * Math.PI; q(id + 'h').setAttribute('x2', 39 + 22 * Math.sin(a)); q(id + 'h').setAttribute('y2', 39 - 22 * Math.cos(a));
  q(id + 'h').setAttribute('stroke', col); q(id + 'c').setAttribute('fill', col);
  q(id + 't').textContent = stopped ? 'Answered' : (days < 7 ? `Day ${1 + Math.floor(days)}` : `Week ${1 + Math.floor(days / 7)}`); q(id + 't').style.color = col;
}
// document illustration
const docLines = (n, c = 'rgba(160,185,230,.35)', w0 = 80) => [...Array(n)].map((_, i) => `<div style="height:9px;border-radius:5px;background:${c};width:${w0 - (i % 3) * 18}%;margin-top:${i ? 12 : 0}px"></div>`).join('');

// =====================================================================================
// 1. HOOK
const COLS = [{ n: 'Hospitals', r: 'Patient file', ic: 'hospital', c: '#19bcb1' }, { n: 'Pharma', r: 'Batch record', ic: 'flask', c: '#7a96ff' },
  { n: 'Clinical research', r: 'Trial master file', ic: 'clip', c: '#ff8f62' }];
const CX = [480, 960, 1440], AIX = 820, AIY = 540, LY = [300, 540, 780];
defSet({
  t0: 0, t1: S('dpdp') - .2,
  html: `
  <div id="h_title" class="abs col" style="left:0;top:0;width:1920px;height:1080px;align-items:center;justify-content:center">
    ${wm('h_wm', 180)}
    <div id="h_sub" style="font-size:44px;font-weight:500;color:var(--muted);margin-top:26px;letter-spacing:.5px">Enterprise Data Governance</div>
    <div id="h_line" style="width:120px;height:5px;border-radius:3px;background:var(--red);margin-top:34px"></div>
  </div>
  ${COLS.map((c, i) => `
  <div id="h_c${i}" class="abs card col" style="left:${CX[i] - 200}px;top:200px;width:400px;height:470px;align-items:center;padding-top:44px;opacity:0;transform-origin:50% 50%">
    <div id="h_cb${i}">${badge(c.ic, c.c, 120, .5)}</div>
    <div style="font-size:38px;font-weight:700;margin-top:26px">${c.n}</div>
    <div style="position:relative;width:300px;height:170px;margin-top:30px">
      ${[2, 1, 0].map(j => `<div id="h_d${i}${j}" class="abs card" style="left:${j * 14}px;top:${j * 14}px;width:270px;height:120px;border-radius:14px;padding:22px 20px 0 30px;background:${j ? '#1a3770' : '#21428a'};border-color:rgba(255,255,255,.1)">
        <div class="abs" style="left:0;top:0;bottom:0;width:8px;border-radius:14px 0 0 14px;background:${c.c}"></div>
        ${j === 0 ? `<div style="font-size:21px;font-weight:700;margin-bottom:12px">${c.r}</div>${docLines(2, 'rgba(180,205,255,.28)', 85)}` : ''}</div>`).join('')}
    </div>
  </div>`).join('')}
  <div class="abs row" style="left:0;width:1920px;top:740px;justify-content:center;gap:24px">
    <div id="h_ans2" class="sub" style="font-size:30px;font-weight:600;opacity:0;margin-right:6px">Every record answers to</div>
    ${['Patients', 'Regulators', 'Auditors'].map((w, i) => `<div id="h_w${i}" class="pill" style="font-size:30px;padding:14px 34px;opacity:0;background:${['#e62430', '#1d3a78', '#1d3a78'][i]};border:1.5px solid ${['#ff6b73', 'rgba(140,180,255,.35)', 'rgba(140,180,255,.35)'][i]}">${w}</div>`).join('')}
  </div>
  <svg class="abs" style="left:0;top:0" width="1920" height="1080">
    <defs><linearGradient id="h_g" x1="0" x2="1"><stop offset="0" stop-color="#5aa0ff" stop-opacity=".15"/><stop offset="1" stop-color="#5aa0ff" stop-opacity=".9"/></linearGradient></defs>
    ${LY.map((y, i) => `<path id="h_p${i}" pathLength="1" d="M 385 ${y} C 560 ${y}, 600 ${AIY}, ${AIX - 90} ${AIY}" stroke="url(#h_g)" stroke-width="4" fill="none" stroke-linecap="round" opacity="0"/>`).join('')}
    ${[...Array(12)].map((_, k) => `<circle id="h_dot${k}" r="7" fill="${COLS[k % 3].c}" opacity="0"/>`).join('')}
  </svg>
  <div id="h_ai" class="abs center" style="left:${AIX - 90}px;top:${AIY - 90}px;width:180px;height:180px;opacity:0">
    ${[0, 1].map(k => `<div id="h_ring${k}" class="abs" style="inset:0;border-radius:50%;border:3px solid rgba(90,160,255,.6)"></div>`).join('')}
    <div class="badge" style="width:150px;height:150px;background:radial-gradient(circle at 35% 30%,#4f8fff,#1d4fd0 60%,#163a9e);box-shadow:0 0 60px rgba(61,123,255,.55)">${icon('spark', '#fff', 70, 1.8)}</div>
    <div class="abs" style="top:196px;left:-40px;right:-40px;text-align:center;font-weight:700;font-size:26px;letter-spacing:3px;color:#9cc4ff">AI</div>
  </div>
  <div id="h_card" class="abs card" style="left:1000px;top:300px;width:800px;height:440px;opacity:0">
    <div class="row" style="padding:30px 36px 0;gap:14px">${icon('spark', '#8cc8ff', 28)}<span style="font-size:24px;font-weight:700;letter-spacing:2px;color:var(--muted)">AI ANSWER</span></div>
    <div class="row" style="margin:22px 36px 0;padding:22px 26px;border-radius:16px;background:rgba(255,255,255,.06);gap:16px;min-height:86px;box-sizing:border-box">
      <div class="badge" style="width:44px;height:44px;background:#2a4a8a">${icon('user', '#cfe0ff', 24)}</div>
      <div id="h_q" style="font-size:29px;font-weight:500;line-height:1.35"></div></div>
    <div class="row" style="padding:30px 40px 0;gap:20px;align-items:baseline"><span id="h_num" class="mono" style="font-size:112px;font-weight:800;letter-spacing:-3px">0</span><span id="h_unit" style="font-size:40px;color:var(--muted)">patients</span></div>
  </div>
  ${[['Regulator', 'Please evidence this figure.', 'shield'], ['Board', 'Can we rely on this?', 'users']].map((r, i) => `
  <div id="h_req${i}" class="abs card row" style="left:1140px;top:${290 + i * 230}px;width:640px;height:190px;padding:0 34px;gap:28px;border-color:rgba(247,168,38,.6);opacity:0">
    ${badge(r[2], '#f7a826', 92, .5)}
    <div><div style="color:var(--amber);font-weight:700;font-size:24px;letter-spacing:2px">${r[0].toUpperCase()}</div><div style="font-size:36px;font-weight:600;margin-top:8px">${r[1]}</div></div></div>`).join('')}
  ${superEl('h_sup', 'A good answer isn’t enough.', 800, 50)}
  <div id="h_st0" class="stamp" style="left:520px;top:300px">WHERE DID IT COME FROM?</div>
  <div id="h_st1" class="stamp" style="left:1040px;top:470px">WHO COULD SEE IT?</div>
  <div id="h_st2" class="stamp" style="left:610px;top:640px">WHICH RULES APPLIED?</div>`,
  update(t) {
    const tr = S('records'), ta = S('ai'), tk = S('asks'), ts = S('stamps');
    // title
    runWm('h_wm', t, .2);
    st('h_sub', prog(t, .9, .7), rise(prog(t, .9, .7), 24));
    st('h_line', prog(t, 1.2, .3), `scaleX(${lerp(.2, 3.6, eout((t - 1.2) / 1.0))})`);
    const tOut = einout((t - tr + .35) / .55);
    st('h_title', 1 - tOut, `scale(${1 + t * .01 - tOut * .04})`);
    // record cards
    const toL = einout((t - ta + .35) / 1.0), fade = ease((t - tk - .1) / .6);
    COLS.forEach((c, i) => {
      const k = eout5((t - tr - .05 - i * .2) / .8);
      const s = lerp(1, .42, toL), dx = lerp(0, 190 - CX[i], toL), dy = lerp((1 - k) * 80, LY[i] - 435, toL);
      st('h_c' + i, k * (1 - fade), `translate(${dx}px,${dy}px) scale(${s})`);
      st('h_cb' + i, 1, `scale(${back((t - tr - .3 - i * .2) / .5)})`);
      [0, 1, 2].forEach(j => { const kk = eout((t - tr - .45 - i * .2 - j * .1) / .5); st(`h_d${i}${j}`, kk, `translate(${(1 - kk) * -30}px,${(1 - kk) * 20}px)`); });
    });
    st('h_ans2', prog(t, wt('records', 'answers') - .2, .4) * (1 - toL));
    ['patients', 'regulators', 'auditors'].forEach((w, i) => { const k = back((t - wt('records', w) + .05) / .45); st('h_w' + i, clamp(k * 2) * (1 - toL), `scale(${lerp(.7, 1, k)})`); });
    // flows into AI
    const kp = clamp((t - ta - .2) / .7);
    LY.forEach((y, i) => { const p = q('h_p' + i); p.setAttribute('opacity', 1 - fade); draw('h_p' + i, eout(kp - i * .1)); });
    for (let k = 0; k < 12; k++) {
      const p = q('h_p' + (k % 3)), u = ((t - ta) * .5 + Math.floor(k / 3) / 4) % 1, pt = p.getPointAtLength(u * p.getTotalLength());
      const d = q('h_dot' + k); d.setAttribute('cx', pt.x); d.setAttribute('cy', pt.y); d.setAttribute('opacity', (kp >= 1 ? 1 : 0) * Math.sin(u * Math.PI) * (1 - fade));
    }
    const kai = back((t - ta - .1) / .6);
    st('h_ai', clamp(kai * 2) * (1 - fade), `scale(${Math.max(0, kai)})`);
    [0, 1].forEach(k => { const u = ((t - ta) * .7 + k * .5) % 1; st('h_ring' + k, (1 - u) * .8, `scale(${1 + u * .7})`); });
    // answer card
    const kc = prog(t, ta + .35, .7);
    const qt = 'How many patients enrolled in Trial PX-204 across all sites?';
    q('h_q').textContent = qt.slice(0, Math.floor(qt.length * clamp((t - ta - .6) / 1.2)));
    const kn = clamp((t - ta - 1.7) / .8); q('h_num').textContent = Math.round(1842 * eout(kn)).toLocaleString('en-US');
    st('h_num', kn > 0 ? 1 : 0); st('h_unit', prog(t, ta + 2.2, .4));
    const mL = einout((t - tk + .15) / .8), mC = einout((t - ts + .25) / .8);
    const left = lerp(lerp(1000, 250, mL), 560, mC);
    st('h_card', kc, `translate(${left - 1000 + (1 - kc) * 60}px, 0px)`);
    q('h_card').style.filter = `brightness(${lerp(1, .5, ease((t - tk - .6) / .8))}) saturate(${lerp(1, .6, ease((t - tk - .6) / .8))})`;
    [['regulator', 0], ['board', 1]].forEach(([w, i]) => { const k = eout5((t - wt('asks', w) + .15) / .7), o = einout((t - ts + .3) / .5); st('h_req' + i, k * (1 - o), `translateX(${(1 - k) * 220 + o * 160}px)`); });
    st('h_sup', prog(t, wt('asks', "isn't") - .15, .5) * (1 - ease((t - ts + .1) / .35)), rise(prog(t, wt('asks', "isn't") - .15, .5), 20));
    let shake = 0;
    ['where', 'who could', 'which rules'].forEach((w, i) => {
      const t0 = wt('stamps', w), k = clamp((t - t0) / .2);
      st('h_st' + i, k > 0 ? 1 : 0, `rotate(${[-5, 4, -3][i]}deg) scale(${lerp(2.1, 1, eout(k))})`);
      if (t > t0 + .18 && t < t0 + .4) shake = Math.max(shake, 1 - (t - t0 - .18) / .22);
    });
    if (shake) q('h_card').style.transform += ` translate(${Math.sin(t * 90) * 7 * shake}px,${Math.cos(t * 70) * 5 * shake}px)`;
  },
});

// =====================================================================================
// 2. DPDP
defSet({
  t0: S('dpdp') - .3, t1: S('hc1') - .2,
  html: `<div id="d_tag" class="tag" style="background:#2c4c92">DPDP ACT</div>
  <div class="abs" style="left:150px;top:260px;width:1150px">
    <div class="kicker" id="d_k1" style="opacity:0">The law</div>
    <div id="d_l1" style="font-size:62px;font-weight:700;letter-spacing:-1.2px;margin-top:14px;white-space:nowrap;opacity:0">Digital Personal Data Protection Act</div>
    <div class="row" style="margin-top:20px;gap:16px"><div id="d_pill" class="pill" style="background:var(--teal);font-size:26px;opacity:0">In full force from 2027</div></div>
    <div id="d_k2" class="kicker" style="margin-top:70px;opacity:0">And for clinical trials</div>
    <div id="d_l2" style="font-size:62px;font-weight:700;letter-spacing:-1.2px;margin-top:14px;opacity:0">NDCT Rules, 2019</div>
    <div id="d_l3" class="sub" style="font-size:31px;margin-top:8px;opacity:0">New Drugs and Clinical Trials Rules</div>
  </div>
  <div id="d_q" class="abs center" style="left:1330px;top:250px;width:440px;height:440px;opacity:0">
    <div id="d_halo" class="abs" style="inset:-30px;border-radius:50%;background:radial-gradient(circle,rgba(230,36,48,.35),rgba(230,36,48,0) 68%)"></div>
    <div class="badge" style="width:360px;height:360px;background:linear-gradient(160deg,#f03a45,#b5121c);box-shadow:0 30px 70px rgba(150,10,20,.45)">
      <div style="font-size:250px;font-weight:800;line-height:1;margin-top:-10px">?</div></div>
  </div>
  ${superEl('d_sup', 'Are you ready?', 800, 64)}`,
  update(t) {
    const t0 = S('dpdp');
    st('d_tag', prog(t, t0, .4));
    const a = wt('dpdp', 'dpdp') - .3, b = wt('dpdp', 'ndct') - .3;
    st('d_k1', prog(t, a - .1, .4)); st('d_l1', prog(t, a, .6), `translateX(${(1 - prog(t, a, .6)) * 60}px)`);
    const kp = back((t - wt('dpdp', '2027') + .2) / .5); st('d_pill', clamp(kp * 2), `scale(${lerp(.7, 1, kp)})`);
    st('d_k2', prog(t, b - .1, .4)); st('d_l2', prog(t, b, .6), `translateX(${(1 - prog(t, b, .6)) * 60}px)`); st('d_l3', prog(t, b + .2, .5));
    const kq = back((t - t0 - .2) / .7);
    st('d_q', clamp(kq * 2), `scale(${Math.max(0, kq)}) rotate(${(1 - clamp(kq)) * -20 + Math.sin(t * 1.6) * 2}deg)`);
    st('d_halo', .6 + .4 * Math.sin(t * 3), `scale(${1 + .05 * Math.sin(t * 3)})`);
    const ks = back((t - E('dpdp') + .4) / .6); st('d_sup', clamp(ks * 2), `scale(${lerp(.85, 1, ks)})`);
  },
});

// =====================================================================================
// 3. HEALTHCARE
const HC = [['EHR', 'file'], ['Lab', 'flaskc'], ['Imaging', 'scan'], ['Billing', 'receipt']];
const HX = [360, 760, 1160, 1560], LOCKC = ['#a3adc0', '#8fa3c7', '#c7a57a', '#a596c4'];
const AUD = [['Dr. R. Menon', 'Attending physician', 'EHR', '09:14'], ['S. Kulkarni', 'Lab technician', 'Lab', '10:02'],
  ['Dr. P. Shah', 'Radiologist', 'Imaging', '11:37'], ['A. Desai', 'Billing officer', 'Billing', '14:21'], ['J. Thomas', 'Contractor', 'EHR', '22:48']];
defSet({
  t0: S('hc1') - .2, t1: S('ph1') - .2,
  html: `${wipeHtml('hw', 'Healthcare', '#13a79e')}
  ${clockHtml('hk')}
  <div id="hc_al" class="abs card row" style="left:460px;top:230px;width:1000px;height:190px;padding:0 44px;gap:36px;border-color:rgba(247,168,38,.85);background:linear-gradient(180deg,#3a2c1c,#2a2016);opacity:0">
    <div class="center" style="position:relative;width:104px;height:104px"><div id="hc_alp" class="abs" style="inset:0;border-radius:50%;border:3px solid #f7a826"></div>${badge('alert', '#f7a826', 104, .52, '30')}</div>
    <div><div style="color:var(--amber);font-size:56px;font-weight:800;letter-spacing:-1px">Suspected breach</div><div style="font-size:34px;font-weight:500;margin-top:6px">Patient record 20417</div></div></div>
  <div id="hc_rec" class="abs card slate" style="left:760px;top:470px;width:400px;height:250px;padding:28px 34px;opacity:0">
    <div class="row" style="gap:16px;margin-bottom:22px">${badge('user', '#c9d6ee', 56, .5)}<div><div style="font-size:24px;font-weight:700">Patient record</div><div class="sub mono" style="font-size:20px">#20417</div></div></div>
    ${docLines(4, 'rgba(190,205,235,.25)', 90)}</div>
  ${superEl('hc_s1', 'Who accessed this record?', 800, 52)}
  ${HC.map((h, i) => `<div id="hc_c${i}" class="abs card slate col" style="left:${HX[i] - 160}px;top:300px;width:320px;height:260px;align-items:center;justify-content:center;gap:18px;opacity:0">
     <div class="row" style="gap:14px">${icon(h[1], '#c9d6ee', 34)}<div style="font-size:38px;font-weight:700">${h[0]}</div></div>
     <div id="hc_lk${i}" class="badge" style="width:84px;height:84px;background:${LOCKC[i]}22;border:2px solid ${LOCKC[i]}">${icon('lock', LOCKC[i], 42, 2.2)}</div>
     <div id="hc_tg${i}" class="abs pill row" style="top:-26px;font-size:21px;padding:8px 18px;gap:8px;background:var(--teal);opacity:0">${icon('tag', '#fff', 20, 2.4)}Personal data</div>
     <div id="hc_dot${i}" class="abs row" style="right:18px;top:18px;gap:8px;font-size:16px;font-weight:700;color:#ff6b73;opacity:0"><div style="width:12px;height:12px;border-radius:50%;background:#ff3b47"></div>REC</div>
   </div>
   <div class="abs" style="left:${HX[i] - 120}px;top:600px;width:240px;height:150px">${[...Array(6)].map((_, j) => `<div id="hc_lg${i}${j}" class="abs card slate" style="left:${(j % 2) * 10}px;top:${100 - j * 18}px;width:220px;height:46px;border-radius:10px;padding:14px 18px;opacity:0">${docLines(1, 'rgba(190,205,235,.3)', 70)}</div>`).join('')}</div>`).join('')}
  ${superEl('hc_s2', 'Four systems. Four rulebooks.', 160, 50)}
  <svg class="abs" style="left:0;top:0" width="1920" height="1080">${HX.map((x, i) => `<path id="hc_ln${i}" pathLength="1" d="M ${x} 690 L ${x} 562" stroke="#ff4b55" stroke-width="5" stroke-linecap="round" opacity="0"/>`).join('')}</svg>
  <div id="hc_band" class="abs row" style="left:160px;top:690px;width:1600px;height:78px;border-radius:39px;background:linear-gradient(90deg,#e62430,#c41822);box-shadow:0 18px 50px rgba(230,36,48,.35);transform-origin:left;padding:0 36px;box-sizing:border-box;gap:18px">
    <div id="hc_bl" class="row" style="gap:14px;font-weight:800;font-size:30px;letter-spacing:1px">${icon('layers', '#fff', 32)}Solix EDG</div></div>
  <div id="hc_r0" class="abs card row" style="left:420px;top:810px;width:520px;height:84px;border-radius:42px;padding:0 24px;gap:18px;border-color:rgba(47,207,122,.7);opacity:0">
    <div class="badge" style="width:48px;height:48px;background:var(--green)">${icon('check', '#fff', 28, 3)}</div><div style="font-size:31px;font-weight:600;flex:1">Care team</div><div style="color:var(--green);font-weight:700;font-size:29px">Access</div></div>
  <div id="hc_r1" class="abs card row" style="left:980px;top:810px;width:520px;height:84px;border-radius:42px;padding:0 24px;gap:18px;border-color:rgba(230,70,80,.7);opacity:0">
    <div class="badge" style="width:48px;height:48px;background:#c93a46">${icon('x', '#fff', 28, 3)}</div><div style="font-size:31px;font-weight:600;flex:1">Other user</div><div style="color:#ff7a84;font-weight:700;font-size:29px">No access</div></div>
  ${superEl('hc_s3', 'Tagged as personal data, in place&nbsp;&nbsp;·&nbsp;&nbsp;Access applied by role', 160, 38)}
  ${superEl('hc_s4', 'Every view, recorded', 160, 46)}
  <div id="hc_aud" class="abs card" style="left:330px;top:150px;width:1260px;height:620px;opacity:0">
    <div class="row" style="margin:30px 34px 0;height:78px;border-radius:39px;background:rgba(255,255,255,.07);border:1.5px solid rgba(120,170,255,.4);padding:0 30px;gap:18px">${icon('search', '#8cc8ff', 30)}<span id="hc_qt" style="font-size:33px;font-weight:500"></span></div>
    <div class="row sub" style="margin:30px 60px 12px;font-size:20px;font-weight:700;letter-spacing:2px"><div style="width:330px">NAME</div><div style="width:380px">ROLE</div><div style="width:240px">SYSTEM</div><div>TIME</div></div>
    ${AUD.map((r, i) => `<div id="hc_a${i}" class="row" style="margin:0 34px 10px;height:64px;border-radius:14px;background:rgba(255,255,255,.05);padding:0 26px;font-size:28px;opacity:0;white-space:nowrap">
      <div style="width:330px;font-weight:700">${r[0]}</div><div style="width:380px">${r[1]}</div><div style="width:240px"><span class="pill" style="font-size:20px;padding:6px 14px;background:rgba(61,123,255,.22)">${r[2]}</span></div><div class="mono">${r[3]}</div></div>`).join('')}
  </div>
  ${superEl('hc_s5', 'Every view on the audit trail', 812, 44)}
  <div id="hc_s6" class="super sub" style="top:870px;font-size:22px;font-weight:500">DPDP Rules: access logs kept for at least a year</div>`,
  update(t) {
    const t1 = S('hc1'), t2 = S('hc2'), t3 = S('hc3'), t4 = S('hc4');
    runWipe('hw', t, t1);
    st('hk', prog(t, t1 + 1.2, .5), rise(prog(t, t1 + 1.2, .5), -20)); runClock('hk', t, t1 + 1.2, t4 + .5);
    const ka = eout5((t - wt('hc1', 'breach') + .25) / .7), outA = einout((t - t2 + .3) / .5);
    st('hc_al', ka * (1 - outA), `translateY(${(1 - ka) * 50 - outA * 30}px)`);
    const u = (t * 1.2) % 1; st('hc_alp', (1 - u) * .8, `scale(${1 + u * .5})`);
    const kr = prog(t, wt('hc1', 'breach') + .2, .6), split = einout((t - t2 + .05) / .8);
    st('hc_rec', kr * (1 - clamp(split * 2)), `translateY(${(1 - kr) * 40 - split * 130}px) scale(${1 - split * .2})`);
    st('hc_s1', prog(t, wt('hc1', 'who accessed') - .15, .5) * (1 - ease((t - t2 + .2) / .35)), rise(prog(t, wt('hc1', 'who accessed') - .15, .5), 20));
    const warm = ease((t - t3 + .1) / .7), outB = einout((t - t4 + .35) / .45);
    HC.forEach((h, i) => {
      const k = eout5((t - t2 - .1 - i * .08) / .8);
      const dx = (960 - HX[i]) * (1 - k), dy = (480 - 430) * (1 - k);
      const c = q('hc_c' + i);
      st(c, clamp(k * 1.5) * (1 - outB), `translate(${dx}px,${dy}px) scale(${lerp(.55, 1, k)})`);
      c.style.background = warm > .5 ? 'linear-gradient(180deg,#17336a,#102552)' : ''; c.style.borderColor = warm > .5 ? 'rgba(110,160,255,.45)' : '';
      const lk = q('hc_lk' + i); const lc = warm > .5 ? '#7fc4ff' : LOCKC[i];
      lk.style.borderColor = lc; lk.style.background = lc + '22'; lk.innerHTML = icon('lock', lc, 42, 2.2);
      const tg = back((t - wt('hc3', 'tagged') - i * .12) / .45); st('hc_tg' + i, clamp(tg * 2), `translateY(${(1 - tg) * -30}px)`);
      st('hc_dot' + i, prog(t, wt('hc3', 'every view') - .1 + i * .08, .3) * (.45 + .55 * (Math.sin((t - i * .3) * 7) > 0)));
      for (let j = 0; j < 6; j++) { const kk = eout((t - t2 - .7 - i * .15 - j * .3) / .3); st(`hc_lg${i}${j}`, kk * (1 - ease((t - t3 + .1) / .4)), `translateY(${(1 - kk) * -40}px)`); }
      draw('hc_ln' + i, eout((t - t3 - .9 - i * .1) / .5)); q('hc_ln' + i).setAttribute('opacity', t > t3 + .8 ? 1 - outB : 0);
    });
    st('hc_s2', prog(t, wt('hc2', 'weeks') - .4, .5) * (1 - ease((t - t3 + .2) / .35)), rise(prog(t, wt('hc2', 'weeks') - .4, .5), 20));
    const kb = eout5((t - t3 - .1) / .9);
    st('hc_band', t > t3 ? 1 - outB : 0, `scaleX(${kb})`); st('hc_bl', prog(t, t3 + .6, .4));
    const tr = wt('hc3', 'role');
    st('hc_r0', prog(t, tr - .25, .5) * (1 - outB), rise(prog(t, tr - .25, .5), 30));
    st('hc_r1', prog(t, tr + .2, .5) * (1 - outB), rise(prog(t, tr + .2, .5), 30));
    st('hc_s3', prog(t, t3 + .4, .5) * (1 - ease((t - wt('hc3', 'every view') + .05) / .3)));
    st('hc_s4', prog(t, wt('hc3', 'every view') + .3, .4) * (1 - outB));
    const kq = eout5((t - t4 + .3) / .7);
    st('hc_aud', kq, `translateY(${(1 - kq) * 60}px) scale(${lerp(.96, 1, kq)})`);
    const qt = 'Who accessed record 20417?'; q('hc_qt').textContent = qt.slice(0, Math.floor(qt.length * clamp((t - t4 + .1) / .5)));
    AUD.forEach((r, i) => { const k = eout5((t - t4 - .15 - i * .12) / .45); st('hc_a' + i, k, `translateX(${(1 - k) * 50}px)`); });
    st('hc_s5', prog(t, t4 + .7, .4)); st('hc_s6', prog(t, t4 + .85, .4));
  },
});

// =====================================================================================
// 4. PHARMA
const PH = [['EDC', 'db'], ['Trial management', 'clip'], ['Safety database', 'shield'], ['Archive', 'archive']];
const KFD = [['Keep', 'archive', '#6fa8ff', 'Retain for the required period'], ['Freeze', 'snow', '#9ee0ff', 'Hold during an investigation'], ['Dispose', 'trash', '#ff9a78', 'Remove when no longer required']];
const LANES = ['Trial master file', 'Safety reports', 'Site records'];
const ROWS = ['Retention applied · TMF-0081', 'Hold placed · Investigation', 'Disposed on schedule · SR-2207', 'Disposed on schedule · SITE-114', 'Access reviewed · EDC export'];
const CH = [560, 690, 820, 950, 1080, 1210];
defSet({
  t0: S('ph1') - .2, t1: S('checks') - .2,
  html: `${wipeHtml('pw', 'Pharma', '#2e4fa6')}
  <div id="p_f" class="abs" style="left:300px;top:260px;width:520px;height:440px;opacity:0">
    <div id="p_fb" class="abs" style="left:0;top:40px;width:520px;height:360px;border-radius:26px;background:#2f4fa8"></div>
    <div id="p_ft" class="abs" style="left:0;top:0;width:210px;height:70px;border-radius:22px 22px 0 0;background:#2f4fa8"></div>
    ${[0, 1, 2].map(k => `<div id="p_pp${k}" class="abs card" style="left:${40 + k * 12}px;top:${70 + k * 14}px;width:420px;height:280px;background:#e6edf9;border:none;padding:34px 36px;box-shadow:0 8px 20px rgba(0,0,0,.25)">${k === 2 ? `<div style="color:#1d2f55;font-weight:800;font-size:24px;margin-bottom:18px">Trial PX-204 · TMF</div>${docLines(4, 'rgba(40,70,130,.25)', 90)}` : ''}</div>`).join('')}
    <div id="p_ff" class="abs" style="left:0;top:170px;width:520px;height:270px;border-radius:26px;background:linear-gradient(180deg,#4a6fd6,#3657b8);box-shadow:0 -10px 30px rgba(0,0,0,.25);transform-origin:bottom"></div>
    <div id="p_fbad" class="abs" style="left:390px;top:300px">${badge('archive', '#ffffff', 110, .45, '22')}</div>
    <div class="abs" style="left:0;top:470px;width:520px;text-align:center;font-size:34px;font-weight:700">Trial master file</div>
  </div>
  ${KFD.map((k, i) => `<div id="p_k${i}" class="abs card row" style="left:1000px;top:${250 + i * 170}px;width:640px;height:136px;padding:0 34px;gap:30px;border-color:${k[2]}88;opacity:0">
     ${badge(k[1], k[2], 88, .5)}<div><div style="font-size:52px;font-weight:800;letter-spacing:-1px">${k[0]}</div><div class="sub" style="font-size:24px;margin-top:2px">${k[3]}</div></div></div>`).join('')}
  ${PH.map((p, i) => `<div id="p_s${i}" class="abs card slate" style="left:${HX[i] - 175}px;top:300px;width:350px;height:420px;padding:28px;opacity:0">
     <div class="row" style="gap:14px">${icon(p[1], '#c9d6ee', 32)}<div style="font-size:${p[0].length > 10 ? 27 : 32}px;font-weight:700;white-space:nowrap">${p[0]}</div></div>
     <div class="row" style="gap:10px;margin:18px 0 18px">${badge(KFD[i % 3][1], KFD[i % 3][2], 40, .5)}<div style="font-size:22px;font-weight:600;color:${KFD[i % 3][2]}">${KFD[i % 3][0]} rules</div></div>
     <div style="display:grid;grid-template-columns:repeat(4,1fr);gap:8px">${[...Array(28)].map((_, c) => `<div id="p_cell${i}_${c}" style="height:26px;border-radius:6px;background:rgba(190,205,235,.16)"></div>`).join('')}</div>
     <div class="sub" style="font-size:18px;margin-top:14px">dates.xlsx</div></div>`).join('')}
  <div id="p_insp" class="abs card row" style="left:1440px;top:60px;width:400px;height:110px;padding:0 28px;gap:20px;border-color:rgba(247,168,38,.85);background:linear-gradient(180deg,#3a2c1c,#2a2016);opacity:0">
    ${icon('alert', '#f7a826', 48, 2)}<div style="font-size:40px;font-weight:800;color:var(--amber)">Inspection</div><div id="p_ready" class="row" style="margin-left:auto;gap:8px;font-size:26px;font-weight:800;color:var(--green);opacity:0">${icon('check', '#2fcf7a', 26, 3)}Ready</div></div>
  <div id="p_tl" class="abs card" style="left:110px;top:230px;width:1140px;height:470px;opacity:0">
    <div class="row" style="padding:26px 34px 0;justify-content:space-between"><div class="kicker">Retention timeline</div><div class="row sub" style="gap:22px;font-size:19px">
      <div class="row" style="gap:8px"><div style="width:14px;height:14px;border-radius:4px;background:#3d7bff"></div>Retained</div>
      <div class="row" style="gap:8px"><div style="width:14px;height:14px;border-radius:4px;background:#e62430"></div>Legal hold</div>
      <div class="row" style="gap:8px"><div style="width:14px;height:14px;border-radius:4px;background:#5d7398"></div>Disposed</div></div></div>
    ${LANES.map((n, li) => `<div class="abs" style="left:34px;top:${110 + li * 110}px;width:380px;font-size:27px;font-weight:600">${n}</div>
      <div class="abs" style="left:400px;top:${126 + li * 110}px;width:700px;height:6px;border-radius:3px;background:rgba(140,180,255,.14)"></div>
      ${CH.map((x, j) => `<div id="p_ch${li}${j}" class="abs center" style="left:${x - 160}px;top:${104 + li * 110}px;width:96px;height:50px;border-radius:12px;background:#2d5fd0;box-shadow:0 6px 16px rgba(0,0,0,.3)">${icon('file', '#dfe9ff', 24, 2)}</div>`).join('')}`).join('')}
    <div id="p_hold" class="abs pill row" style="left:${CH[3] - 230}px;top:58px;font-size:20px;padding:7px 16px;gap:8px;background:var(--red);opacity:0">${icon('lock', '#fff', 18, 2.6)}Legal hold · Investigation</div>
  </div>
  <div id="p_band" class="abs row" style="left:110px;top:730px;width:1140px;height:72px;border-radius:36px;background:linear-gradient(90deg,#e62430,#c41822);box-shadow:0 18px 50px rgba(230,36,48,.35);transform-origin:left;padding:0 32px;box-sizing:border-box;gap:14px;font-weight:800;font-size:28px;letter-spacing:1px">${icon('layers', '#fff', 30)}<span id="p_bl">Solix EDG · retention &amp; legal hold, enforced in place</span></div>
  <div id="p_rep" class="abs card" style="left:1300px;top:230px;width:520px;height:390px;border-color:rgba(47,207,122,.75);opacity:0">
    <div class="row" style="padding:26px 30px 0;justify-content:space-between"><div style="font-size:31px;font-weight:800">Inspection evidence</div><div id="p_chk" class="badge" style="width:44px;height:44px;background:var(--green);opacity:0">${icon('check', '#fff', 26, 3)}</div></div></div>
  ${ROWS.map((r, i) => `<div id="p_row${i}" class="abs row" style="left:1326px;width:468px;height:50px;border-radius:12px;font-size:20px;font-weight:500;padding:0 16px;gap:12px;background:rgba(255,255,255,.06);border:1px solid rgba(140,180,255,.16);opacity:0;box-sizing:border-box;white-space:nowrap">${icon('activity', '#8cc8ff', 20)}${r}</div>`).join('')}
  ${superEl('p_s1', 'Keep.&nbsp;&nbsp;Freeze.&nbsp;&nbsp;Dispose.', 820, 50)}
  ${superEl('p_s2', 'Managed system by system', 160, 44)}
  ${superEl('p_s3', 'The audit that prepares itself', 120, 48)}`,
  update(t) {
    const t1 = S('ph1'), t2 = S('ph2'), t3 = S('ph3');
    const th = wt('ph3', 'legal hold'), td = wt('ph3', 'disposes'), tr = wt('ph3', 'records every'), te = wt('ph3', 'inspection evidence');
    runWipe('pw', t, t1);
    // folder
    const kf = eout5((t - t1 - 1.0) / .8), outF = einout((t - t2 + .35) / .5);
    st('p_f', kf * (1 - outF), `translateY(${(1 - kf) * 60}px) translateX(${-outF * 80}px)`);
    const kK = prog(t, wt('ph1', 'kept') - .15, .5), kF = prog(t, wt('ph1', 'frozen') - .15, .6), kD = prog(t, wt('ph1', 'disposed') - .15, .7);
    const fc = kF > .5 && kD < .5 ? ['#5d8fc4', '#7fb2e0'] : ['#2f4fa8', '#4a6fd6'];
    ['p_fb', 'p_ft'].forEach(id => q(id).style.background = fc[0]);
    q('p_ff').style.background = `linear-gradient(180deg,${fc[1]},${fc[0]})`;
    st('p_ff', 1, `perspective(900px) rotateX(${-28 * Math.sin(clamp(kK) * Math.PI) * (1 - kF)}deg)`);
    [0, 1, 2].forEach(k => { const d = clamp((kD - (2 - k) * .2) * 1.6); st('p_pp' + k, 1 - d, `translate(${d * 140}px,${-d * 40}px) rotate(${d * 12}deg)`); });
    const bi = kD > .1 ? 2 : kF > .1 ? 1 : 0;
    q('p_fbad').innerHTML = badge(KFD[bi][1], KFD[bi][2], 110, .45, 'cc');
    st('p_fbad', kK > 0 ? 1 : 0, `scale(${back(((t - wt('ph1', ['kept', 'frozen', 'disposed'][bi])) + .15) / .4)})`);
    ['kept', 'frozen', 'disposed'].forEach((w, i) => { const k = eout5((t - wt('ph1', w) + .2) / .6); st('p_k' + i, k * (1 - outF), `translateX(${(1 - k) * 80}px)`); });
    st('p_s1', prog(t, wt('ph1', 'disposed') + .5, .5) * (1 - outF), rise(prog(t, wt('ph1', 'disposed') + .5, .5), 20));
    // systems
    const outS = einout((t - t3 + .3) / .5), flash = t > wt('ph2', 'risk') - .4;
    PH.forEach((p, i) => {
      const k = eout5((t - t2 + .25 - i * .12) / .7); st('p_s' + i, k * (1 - outS), `translateY(${(1 - k) * 70}px)`);
      for (let c = 0; c < 28; c++) {
        const gap = ((c * 7 + i * 11) % 9) < 2, on = flash && gap && Math.sin(t * 10 + i) > -.2;
        const filled = k > 0 && c / 28 < clamp((t - t2 - i * .12) / 1.4);
        q(`p_cell${i}_${c}`).style.background = on ? '#f7a826' : (filled ? 'rgba(190,205,235,.34)' : 'rgba(190,205,235,.12)');
      }
    });
    st('p_s2', prog(t, t2 + .2, .5) * (1 - ease((t - wt('ph2', 'inspection') + .6) / .3)));
    // inspection card: arrives in ph2 (top right), returns in ph3 next to the report
    const ki = eout5((t - wt('ph2', 'inspection') + .6) / .8);
    if (t < t3 - .3) { q('p_insp').style.top = '60px'; st('p_insp', ki, `translateX(${(1 - ki) * 480}px)`); }
    else if (t < t3) { st('p_insp', 1 - ease((t - t3 + .3) / .3)); }
    else { const kk = einout((t - te + .6) / 1.4); q('p_insp').style.top = '650px'; st('p_insp', kk > 0 ? 1 : 0, `translateX(${lerp(520, -100, kk)}px)`); }
    st('p_ready', prog(t, te + .8, .4), `scale(${back((t - te - .8) / .4)})`);
    // retention timeline
    const kt = eout5((t - t3 + .1) / .7); st('p_tl', kt, rise(kt, 50));
    const kb = eout5((t - t3 - .2) / .9); st('p_band', t > t3 ? 1 : 0, `scaleX(${kb})`); st('p_bl', prog(t, t3 + .8, .4));
    LANES.forEach((n, li) => CH.forEach((x, j) => {
      const el = q(`p_ch${li}${j}`); const k = back((t - t3 - .2 - li * .1 - j * .06) / .45);
      let o = clamp(k * 2), tf = `scale(${Math.max(0, k)})`, bg = '#2d5fd0';
      if (li === 0 && j === 3) { const h = prog(t, th - .1, .3); if (h > .5) bg = '#e62430'; el.innerHTML = icon(h > .5 ? 'lock' : 'file', '#fff', 24, 2.2); tf += ` scale(${1 + .12 * Math.sin(clamp(h) * Math.PI)})`; }
      if (li > 0 && j < 2) { const d = clamp((t - td - j * .12 - (li - 1) * .1) / .6); if (d > 0) { bg = '#5d7398'; o *= 1 - d; tf += ` translateY(${d * 26}px) scale(${1 - d * .3})`; } }
      el.style.background = bg; st(el, o, tf);
    }));
    st('p_hold', prog(t, th, .4), `translateY(${(1 - prog(t, th, .4)) * 12}px)`);
    // audit rows -> evidence
    const rk = einout((t - te + .1) / .8);
    st('p_rep', ease(rk * 1.5), `scale(${lerp(.94, 1, rk)})`);
    ROWS.forEach((r, i) => { const k = eout5((t - tr - i * .2) / .45); q('p_row' + i).style.top = lerp(250 + i * 66, 316 + i * 58, rk) + 'px'; st('p_row' + i, k, `translateX(${(1 - k) * 60}px)`); });
    st('p_chk', prog(t, te + .5, .3), `scale(${back((t - te - .5) / .4)})`);
    st('p_s3', prog(t, te - .1, .5), rise(prog(t, te - .1, .5), 16));
  },
});

// =====================================================================================
// 5. FIVE CHECKS
const CHECKS = [['Consistent', 'one definition across every system', 'consistent', 'link'], ['Traceable', 'who changed what, and when', 'traceable', 'activity'],
  ['Reliable', 'alert when a lab feed stops', 'reliable', 'alert'], ['Governed', 'patient data tagged, rules applied', 'governed', 'tag'], ['Accountable', 'an owner and approver for every dataset', 'accountable', 'userCheck']];
defSet({
  t0: S('checks') - .2, t1: S('arch') - .2,
  html: `<div class="abs center" style="left:180px;top:240px;width:520px;height:520px">
    <svg width="520" height="520" viewBox="0 0 520 520" class="abs" style="left:0;top:0">
      <circle cx="260" cy="260" r="210" stroke="rgba(140,180,255,.12)" stroke-width="30" fill="none"/>
      ${[0, 1, 2, 3, 4].map(i => `<circle id="c_seg${i}" cx="260" cy="260" r="210" stroke="#2fcf7a" stroke-width="30" fill="none" pathLength="5" stroke-dasharray="0 5" transform="rotate(${-90 + i * 72 + 2} 260 260)"/>`).join('')}
    </svg>
    <div class="col" style="align-items:center"><div id="c_n" class="mono" style="font-size:150px;font-weight:800;letter-spacing:-4px;line-height:1">0</div><div class="sub" style="font-size:30px;font-weight:600">of 5 checks</div></div>
  </div>
  <div id="c_h" class="abs" style="left:800px;top:150px;font-size:50px;font-weight:700;letter-spacing:-1px;opacity:0">Every answer passes five checks</div>
  ${CHECKS.map((c, i) => `<div id="c_r${i}" class="abs card row" style="left:800px;top:${250 + i * 120}px;width:960px;height:100px;border-radius:24px;padding:0 26px;gap:22px;opacity:0">
    <div id="c_b${i}" class="badge" style="width:56px;height:56px;background:rgba(255,255,255,.08)">${icon(c[3], '#9fb3d6', 28, 2)}</div>
    <div style="font-size:38px;font-weight:800;width:250px">${c[0]}</div><div class="sub" style="font-size:27px">${c[1]}</div></div>`).join('')}`,
  update(t) {
    const t0 = S('checks');
    st('c_h', prog(t, t0 - .2, .5), rise(prog(t, t0 - .2, .5), 20));
    let n = 0;
    CHECKS.forEach((c, i) => {
      const ts = wt('checks', c[2]) - .15, k = eout5((t - ts) / .5), on = clamp((t - ts - .1) / .35);
      st('c_r' + i, k, `translateX(${(1 - k) * 70}px)`);
      const b = q('c_b' + i); b.style.background = on > .5 ? 'var(--green)' : 'rgba(255,255,255,.08)'; b.innerHTML = icon(on > .5 ? 'check' : c[3], on > .5 ? '#fff' : '#9fb3d6', 28, on > .5 ? 3 : 2);
      st(b, 1, `scale(${on > 0 ? back(on) : 1})`); q('c_r' + i).style.borderColor = on > .5 ? 'rgba(47,207,122,.55)' : '';
      q('c_seg' + i).setAttribute('stroke-dasharray', `${.96 * eout(on)} 5`); if (on > .5) n++;
    });
    q('c_n').textContent = n;
  },
});

// =====================================================================================
// 6. ARCHITECTURE (flat, single clean row)
const TILES = [['EHR', 'file', 0], ['Lab', 'flaskc', 0], ['Imaging', 'scan', 0], ['Billing', 'receipt', 0], ['Clinical trial systems', 'clip', 0], ['Cloud data platforms', 'cloud', 0],
  ['Enterprise Archiving', 'archive', 1], ['Enterprise Content Services', 'folder', 1], ['Solix EAI', 'spark', 1]];
const TW = 184, TG = 14, TX0 = (1920 - (9 * TW + 8 * TG + 40)) / 2;
const tx = i => TX0 + i * (TW + TG) + (i >= 6 ? 40 : 0);
const CAPS = ['Catalog', 'Metadata & quality', 'Knowledge graph (Preview)', 'Privacy & security'];
defSet({
  t0: S('arch') - .2, t1: S('decades') - .2,
  html: `${superEl('a_sup', 'Your systems and ours, one governance layer', 150, 46)}
  <div id="a_g0" class="abs" style="left:${tx(0)}px;top:290px;width:${tx(5) + TW - tx(0)}px;opacity:0"><div class="kicker">Your systems</div><div style="height:3px;border-radius:2px;background:rgba(140,180,255,.35);margin-top:12px"></div></div>
  <div id="a_g1" class="abs" style="left:${tx(6)}px;top:290px;width:${tx(8) + TW - tx(6)}px;opacity:0"><div class="kicker" style="color:#ff9aa1">Solix</div><div style="height:3px;border-radius:2px;background:rgba(255,110,120,.45);margin-top:12px"></div></div>
  ${TILES.map((tl, i) => `<div id="a_t${i}" class="abs card col" style="left:${tx(i)}px;top:350px;width:${TW}px;height:190px;align-items:center;justify-content:center;gap:16px;padding:0 12px;text-align:center;opacity:0;${tl[2] ? 'background:linear-gradient(180deg,#4a1a2c,#34121f);border-color:rgba(255,110,120,.35)' : ''}">
    ${badge(tl[1], tl[2] ? '#ff8a93' : '#8cc0ff', 64, .5)}<div style="font-size:${tl[0].length > 12 ? 21 : 27}px;font-weight:700;line-height:1.2">${tl[0]}</div></div>`).join('')}
  <svg class="abs" style="left:0;top:0" width="1920" height="1080">${TILES.map((tl, i) => `<path id="a_l${i}" pathLength="1" d="M ${tx(i) + TW / 2} 650 L ${tx(i) + TW / 2} 542" stroke="#ff4b55" stroke-width="5" stroke-linecap="round" opacity="0"/>
    <circle id="a_c${i}" cx="${tx(i) + TW / 2}" cy="542" r="9" fill="#ff4b55" opacity="0"/>`).join('')}</svg>
  <div id="a_band" class="abs" style="left:${tx(0) - 20}px;top:650px;width:${tx(8) + TW - tx(0) + 40}px;height:150px;border-radius:30px;background:linear-gradient(90deg,#e62430,#c41822);box-shadow:0 24px 60px rgba(230,36,48,.35);transform-origin:left">
    <div id="a_bt" class="row" style="padding:24px 34px 0;gap:14px;font-weight:800;font-size:34px;letter-spacing:1px">${icon('layers', '#fff', 34)}Solix EDG<span style="font-weight:500;font-size:24px;opacity:.85;margin-left:10px">Enterprise Data Governance · across every layer</span></div>
    <div class="row" style="padding:18px 34px 0;gap:14px">${CAPS.map((c, i) => `<div id="a_k${i}" class="pill" style="background:rgba(255,255,255,.16);font-size:23px;padding:10px 22px;opacity:0">${c}</div>`).join('')}</div>
  </div>`,
  update(t) {
    const t0 = S('arch');
    st('a_sup', prog(t, t0 - .1, .5), rise(prog(t, t0 - .1, .5), 20));
    TILES.forEach((tl, i) => { const k = eout5((t - t0 - .1 - i * .07) / .6); st('a_t' + i, k, `translateY(${(1 - k) * 50}px)`); });
    st('a_g0', prog(t, t0 + .2, .5)); st('a_g1', prog(t, t0 + .65, .5));
    const kb = eout5((t - t0 - .4) / .9); st('a_band', t > t0 + .4 ? 1 : 0, `scaleX(${kb})`); st('a_bt', prog(t, t0 + .9, .4));
    CAPS.forEach((c, i) => st('a_k' + i, prog(t, t0 + 1.1 + i * .12, .4), `translateY(${(1 - prog(t, t0 + 1.1 + i * .12, .4)) * 14}px)`));
    TILES.forEach((tl, i) => { const k = eout((t - t0 - 1.3 - i * .06) / .5); draw('a_l' + i, k); q('a_l' + i).setAttribute('opacity', k > 0 ? 1 : 0); q('a_c' + i).setAttribute('opacity', k >= 1 ? 1 : 0); });
  },
});

// =====================================================================================
// 7. DECADES -> CONTEXT
const STEPS = [['Records', 'file'], ['Archives', 'archive'], ['Data platforms', 'db'], ['AI', 'spark']];
const SX = [420, 780, 1140, 1500];
defSet({
  t0: S('decades') - .2, t1: S('tag1') - .2,
  html: `<div id="y_h" class="super" style="top:170px;font-size:58px;font-weight:700">From records to AI</div>
  <svg class="abs" style="left:0;top:0" width="1920" height="1080"><path d="M ${SX[0]} 500 L ${SX[3]} 500" stroke="rgba(140,180,255,.14)" stroke-width="6" stroke-linecap="round" id="y_tr"/>
    <path id="y_pl" pathLength="1" d="M ${SX[0]} 500 L ${SX[3]} 500" stroke="#5aa0ff" stroke-width="6" stroke-linecap="round"/></svg>
  ${STEPS.map((s, i) => `<div id="y_n${i}" class="abs col" style="left:${SX[i] - 110}px;top:390px;width:220px;align-items:center;opacity:0">
    <div class="badge" style="width:220px;height:220px;background:${i === 3 ? 'linear-gradient(160deg,#f03a45,#b5121c)' : 'linear-gradient(160deg,#1f4596,#142f6c)'};border:3px solid ${i === 3 ? '#ff6b73' : 'rgba(140,180,255,.35)'};box-shadow:0 20px 50px rgba(0,0,0,.35)">${icon(s[1], '#fff', 90, 1.6)}</div>
    <div style="font-size:34px;font-weight:700;margin-top:26px;white-space:nowrap">${s[0]}</div></div>`).join('')}
  <div id="y_band" class="abs row" style="left:300px;top:720px;width:1320px;height:60px;border-radius:30px;background:linear-gradient(90deg,#e62430,#c41822);transform-origin:left;padding:0 28px;box-sizing:border-box;gap:12px;font-weight:800;font-size:24px;letter-spacing:1px">${icon('layers', '#fff', 26)}Solix governance, beneath every era</div>
  ${superEl('y_sup', 'Two decades governing enterprise records', 820, 44)}
  <div id="y_wm" class="abs col" style="left:0;top:0;width:1920px;height:1080px;align-items:center;justify-content:center">${wm('y_m', 180)}</div>`,
  update(t) {
    const t0 = S('decades'), tc = S('context');
    const col = einout((t - tc + .15) / .9);
    st('y_h', prog(t, t0 - .1, .5) * (1 - col), rise(prog(t, t0 - .1, .5), 20));
    STEPS.forEach((s, i) => {
      const k = back((t - t0 - .1 - i * .5) / .55);
      st('y_n' + i, clamp(k * 2) * (1 - ease((col - .5) / .5)), `translateX(${(960 - SX[i]) * col}px) scale(${Math.max(0, k) * lerp(1, .3, col)})`);
    });
    draw('y_pl', eout((t - t0 - .2) / 1.8)); q('y_pl').style.opacity = 1 - col; q('y_tr').style.opacity = 1 - col;
    const kb = eout5((t - t0 - .3) / .9); st('y_band', (t > t0 + .3 ? 1 : 0) * (1 - col), `scaleX(${kb})`);
    st('y_sup', prog(t, t0 + 1.6, .5) * (1 - col), rise(prog(t, t0 + 1.6, .5), 20));
    runWm('y_m', t, tc + .45); st('y_wm', t > tc + .4 ? 1 : 0);
  },
});

// =====================================================================================
// 8. END CARD
defSet({
  t0: S('tag1') - .25, t1: TOTAL + 2,
  html: `<div class="abs row" style="left:0;top:300px;width:1920px;justify-content:center;align-items:flex-end;gap:34px">${wm('e_m', 150)}<div style="overflow:hidden;line-height:1"><div id="e_edg" style="font-weight:800;font-size:150px;color:var(--red);letter-spacing:6px;line-height:1">EDG</div></div></div>
  <div id="e_tag" class="super" style="top:500px;font-size:54px;font-weight:600">Governed context for every answer</div>
  <div id="e_ln" class="abs" style="left:860px;top:600px;width:200px;height:4px;border-radius:2px;background:var(--red)"></div>
  <div id="e_ev" class="abs card" style="left:460px;top:680px;width:580px;height:150px;padding:30px 36px;opacity:0">
    <div style="font-size:40px;font-weight:800;letter-spacing:1px">EMPOWER ’26</div><div class="sub" style="font-size:24px;margin-top:8px">Pune · Healthcare &amp; Life Sciences</div></div>
  <div id="e_qr" class="abs row" style="left:1090px;top:660px;gap:30px;opacity:0">
    <div class="col center" style="width:190px;height:190px;border-radius:18px;background:#fff;color:#0a1428"><div style="font-size:50px;font-weight:800">QR</div><div style="font-size:17px;color:#556">placeholder</div></div>
    <div style="font-size:40px;font-weight:700">Book a demo</div></div>`,
  update(t) {
    const t1 = S('tag1'), t2 = S('tag2');
    runWm('e_m', t, t1 - .35);
    const ke = eout5((t - t1 - .15) / .6); st('e_edg', 1, `translateY(${(1 - ke) * 105}%)`);
    const kt = prog(t, t2 - .1, .6); st('e_tag', kt, rise(kt, 20));
    st('e_ln', 1, `scaleX(${eout((t - t2) / .8)})`);
    const kv = eout5((t - t2 - .7) / .7); st('e_ev', kv, rise(kv, 40)); st('e_qr', kv, rise(kv, 40));
  },
});

// =====================================================================================
const XF = .4;
function cool(t) { const segs = [[S('hc1') - .3, S('hc3') - .1], [S('ph1') - .3, S('ph3') - .1]]; let m = 0; for (const [a, b] of segs) m = Math.max(m, ease((t - a) / .8) * (1 - ease((t - b) / .8))); return m; }
window.renderAt = (t) => {
  for (const s of SETS) {
    const fin = s.t0 <= 0 ? 1 : ease((t - s.t0) / XF), fout = s.t1 > TOTAL ? 1 : 1 - ease((t - (s.t1 - XF)) / XF);
    const a = clamp(Math.min(fin, fout)), on = t >= s.t0 - .01 && t <= s.t1 + .01 && a > .001;
    s.dom.style.opacity = on ? a : 0; s.dom.style.visibility = on ? 'visible' : 'hidden';
    s.dom.style.transform = `scale(${lerp(1.025, 1, eout((t - s.t0) / .8)) * lerp(1, .985, ease((t - (s.t1 - XF)) / XF))})`;
    if (on) s.update(t);
  }
  q('cool').style.opacity = cool(t);
  q('b1').style.transform = `translate(${Math.sin(t * .11) * 80}px,${Math.cos(t * .09) * 60}px)`;
  q('b2').style.transform = `translate(${Math.cos(t * .1) * 90}px,${Math.sin(t * .12) * 60}px)`;
  q('fade').style.opacity = 1 - Math.min(ease(t / .5), 1 - ease((t - (TOTAL - .6)) / .6));
};
await document.fonts.ready;
window.renderAt(0.01);
window.READY = true;
