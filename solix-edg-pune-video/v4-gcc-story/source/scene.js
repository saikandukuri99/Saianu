// Solix EDG · Empower Pune (GCC story) — 2D motion graphics, deterministic per frame.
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


// ------------------------------------------------------------------ extra icons + helpers
Object.assign(IC, {
  building: '<rect x="4" y="2" width="16" height="20" rx="2"/><path d="M9 22v-4h6v4M8 6h.01M12 6h.01M16 6h.01M8 10h.01M12 10h.01M16 10h.01M8 14h.01M12 14h.01M16 14h.01"/>',
  cal: '<rect x="3" y="4" width="18" height="18" rx="2"/><path d="M16 2v4M8 2v4M3 10h18"/>',
  msg: '<path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/>',
  book: '<path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20V2H6.5A2.5 2.5 0 0 0 4 4.5z"/><path d="M4 19.5A2.5 2.5 0 0 0 6.5 22H20v-5"/>',
  branch: '<circle cx="6" cy="5" r="2.5"/><circle cx="6" cy="19" r="2.5"/><circle cx="18" cy="8" r="2.5"/><path d="M6 7.5v9M18 10.5c0 4-6 3.5-11 6.5"/>',
  gauge: '<path d="M12 14l4-4"/><path d="M3.3 19a10 10 0 1 1 17.4 0"/>',
  scale: '<path d="M12 3v18M7 21h10M5 7h14M5 7l-3 7a3.5 3.5 0 0 0 6 0zM19 7l-3 7a3.5 3.5 0 0 0 6 0z"/>',
  list: '<path d="M8 6h13M8 12h13M8 18h13M3 6h.01M3 12h.01M3 18h.01"/>',
  plug: '<path d="M12 22v-5M9 8V2M15 8V2M18 8v5a4 4 0 0 1-4 4h-4a4 4 0 0 1-4-4V8z"/>',
  clock: '<circle cx="12" cy="12" r="10"/><path d="M12 6v6l4 2"/>',
  q: '<circle cx="12" cy="12" r="10"/><path d="M9.1 9a3 3 0 0 1 5.8 1c0 2-3 3-3 3M12 17h.01"/>',
});
const docLines = (n, c = 'rgba(160,185,230,.35)', w0 = 80) => [...Array(n)].map((_, i) => `<div style="height:9px;border-radius:5px;background:${c};width:${w0 - (i % 3) * 18}%;margin-top:${i ? 12 : 0}px"></div>`).join('');
const fmt = n => Math.round(n).toLocaleString('en-US');
const sq = (n, c, s = 64, is = .55, bgA = '22') => `<div class="sq" style="width:${s}px;height:${s}px;background:${c}${bgA};border:1.5px solid ${c}55">${icon(n, c, s * is, 2)}</div>`;
const pop = (t, t0, d = .45) => back((t - t0) / d);
function shake(t, hits, amp = 10) { let x = 0, y = 0; for (const h of hits) { const d = t - h; if (d > 0 && d < .5) { const a = amp * Math.exp(-d * 9); x += a * Math.sin(d * 70); y += a * .6 * Math.cos(d * 55); } } return [x, y]; }
function cam(el, t, keys) {          // keys: [time, scale, cx, cy]; hold between keys, ease while moving to the next
  let k = keys[0];
  let s = k[1], cx = k[2], cy = k[3];
  for (let i = 1; i < keys.length; i++) {
    const a = keys[i - 1], b = keys[i], d = b[4] || .9;
    if (t >= b[0] - d) { const e = einout((t - (b[0] - d)) / d); s = lerp(a[1], b[1], e); cx = lerp(a[2], b[2], e); cy = lerp(a[3], b[3], e); }
  }
  return { s, cx, cy, tf: (dx = 0, dy = 0) => `translate(${960 - cx * s + dx}px,${540 - cy * s + dy}px) scale(${s})` };
}
const sheenAt = (el, t, t0) => { const e = q(el); if (e) e.style.setProperty('--sx', `${lerp(-60, 160, eout((t - t0) / .9))}%`); };
const CNT = (t, t0, v, d = .9) => fmt(v * eout5((t - t0) / d));

const stage = q('stage');
const SETS = [];
function defSet(o) { const d = document.createElement('div'); d.className = 'set'; d.innerHTML = o.html; stage.appendChild(d); o.dom = d; SETS.push(o); o.init && o.init(); return o; }

// =====================================================================================
// 1. TITLE
defSet({
  t0: 0, t1: S('monday') - .3,
  html: `<div id="ti" class="abs col" style="left:0;top:0;width:1920px;height:1080px;align-items:center;justify-content:center">
    ${wm('ti_wm', 170)}
    <div id="ti_sub" style="font-size:46px;font-weight:500;color:#c9d7ef;margin-top:30px;letter-spacing:.5px">Enterprise Data Governance</div>
    <div id="ti_line" style="width:140px;height:5px;border-radius:3px;background:var(--red);margin-top:38px;box-shadow:0 0 24px rgba(230,36,48,.7)"></div>
  </div>`,
  update(t) {
    runWm('ti_wm', t, .25);
    st('ti', null, `scale(${lerp(1, 1.05, t / 3.2)})`);
    st('ti_sub', prog(t, .85, .6), rise(prog(t, .85, .6), 24));
    st('ti_line', prog(t, 1.2, .5), `scaleX(${eout5((t - 1.2) / .6)})`);
  }
});

// =====================================================================================
// 2. THE STORY — Monday morning, three systems, three numbers, a fourth from AI
const SYS = [
  { n: 'Old ERP', ic: 'server', c: '#f5a524', v: 4212, line: 'erp' },
  { n: 'CRM', ic: 'users', c: '#4c86ff', v: 3980, line: 'crm' },
  { n: 'Data warehouse', ic: 'db', c: '#1fc6b8', v: 4507, line: 'dw' },
];
const SX = [410, 960, 1510];
const calHtml = (id, x, y, w = 360, h = 400) => `
  <div id="${id}" class="panel" style="left:${x}px;top:${y}px;width:${w}px;height:${h}px;overflow:hidden;opacity:0">
    <div style="height:${h * .26}px;background:linear-gradient(180deg,#f0313c,#c81d28);display:flex;align-items:center;justify-content:center;font-weight:800;font-size:${w * .1}px;letter-spacing:${w * .016}px">MONDAY</div>
    <div class="col" style="align-items:center;justify-content:center;height:${h * .74}px">
      <div class="mono" style="font-weight:800;font-size:${w * .36}px;letter-spacing:-3px;line-height:1">9:00</div>
      <div class="sub" style="font-size:${w * .075}px;margin-top:${h * .03}px;letter-spacing:4px;font-weight:700">MORNING</div>
    </div>
    <div class="sheen" id="${id}_sh"></div>
  </div>`;
defSet({
  t0: S('monday') - .35, t1: S('turn') - .1,
  html: `<div id="sc" class="cam">
    ${calHtml('s_cal', 380, 300)}
    <div id="s_hq" class="panel" style="left:840px;top:330px;width:700px;height:340px;opacity:0;padding:34px 40px;">
      <div class="row" style="gap:20px">
        ${sq('building', '#9fd4ff', 66)}
        <div><div style="font-size:32px;font-weight:700">Headquarters</div><div class="sub" style="font-size:21px;margin-top:4px">New message · 9:00 AM</div></div>
        <div style="margin-left:auto;width:14px;height:14px;border-radius:50%;background:var(--red);box-shadow:0 0 14px var(--red)"></div>
      </div>
      <div id="s_typing" class="row abs" style="left:40px;top:160px;gap:12px;padding:26px 30px;border-radius:22px;background:rgba(255,255,255,.08)">
        ${[0, 1, 2].map(i => `<div id="s_td${i}" style="width:16px;height:16px;border-radius:50%;background:#cfe0ff"></div>`).join('')}</div>
      <div id="s_bub" class="row abs" style="left:40px;top:150px;gap:26px;padding:26px 36px 26px 26px;border-radius:24px;background:linear-gradient(180deg,#3a6fe0,#2a56c0);box-shadow:0 18px 36px rgba(20,60,160,.45);opacity:0;transform-origin:0 50%">
        <div class="badge" style="width:84px;height:84px;background:rgba(255,255,255,.16);font-size:58px;font-weight:800">?</div>
        <div style="font-size:42px;font-weight:700">One simple question</div>
      </div>
    </div>

    <!-- compact question strip -->
    <div id="s_strip" class="panel row" style="left:510px;top:56px;width:900px;height:104px;border-radius:52px;padding:0 20px 0 18px;gap:18px;opacity:0">
      ${sq('building', '#9fd4ff', 66)}
      <div style="font-size:28px;font-weight:700">Headquarters</div>
      <div class="row" style="gap:14px;padding:10px 22px 10px 12px;border-radius:999px;background:linear-gradient(180deg,#3a6fe0,#2a56c0)">
        <div class="badge" style="width:44px;height:44px;background:rgba(255,255,255,.18);font-size:30px;font-weight:800">?</div>
        <div style="font-size:26px;font-weight:600">One simple question</div></div>
      <div style="margin-left:auto" class="row"><div style="padding:10px 18px;border-radius:12px;background:#d7242f;font-weight:800;font-size:20px;letter-spacing:2px">MON · 9:00</div></div>
    </div>

    ${SYS.map((s, i) => `
    <div id="s_c${i}" class="panel" style="left:${SX[i] - 230}px;top:240px;width:460px;height:440px;opacity:0;padding:30px 34px">
      <div class="row" style="gap:18px">${sq(s.ic, s.c, 64)}<div style="font-size:31px;font-weight:700">${s.n}</div></div>
      <div class="lbl" style="margin-top:34px">Answer</div>
      <div id="s_n${i}" class="mono" style="font-size:104px;font-weight:800;letter-spacing:-3px;line-height:1.05;margin-top:6px">0</div>
      <div id="s_r${i}" style="margin-top:22px">
        ${['Owner', 'Source'].map((r, j) => `<div id="s_r${i}${j}" class="row" style="gap:14px;margin-top:${j ? 12 : 0}px;padding:12px 16px;border-radius:12px;background:rgba(150,165,195,.12);opacity:0">
          ${icon(j ? 'link' : 'user', '#8fa0bf', 24)}<span style="font-size:23px;font-weight:600;color:#a9b6cf">${r}</span>
          <span style="margin-left:auto;width:34px;height:34px;border-radius:50%;background:rgba(245,165,36,.18);border:1.5px solid rgba(245,165,36,.6);color:#f5b84a;font-weight:800;font-size:22px;display:flex;align-items:center;justify-content:center">?</span></div>`).join('')}
      </div>
      <div class="sheen" id="s_c${i}_sh"></div>
    </div>`).join('')}
    ${[0, 1].map(i => `<div id="s_ne${i}" class="abs badge" style="left:${(SX[i] + SX[i + 1]) / 2 - 38}px;top:420px;width:76px;height:76px;background:#2b2210;border:3px solid #f5a524;color:#f5b84a;font-size:46px;font-weight:800;opacity:0;box-shadow:0 0 30px rgba(245,165,36,.35)">≠</div>`).join('')}

    <svg class="abs" style="left:0;top:0" width="1920" height="1080">
      ${[0, 1, 2].map(i => `<path id="s_p${i}" pathLength="1" d="M 395 ${310 + i * 236} C 640 ${310 + i * 236}, 680 520, 900 520" stroke="#7fb4ff" stroke-width="4" stroke-dasharray="1 1" fill="none" stroke-linecap="round" opacity="0"/>`).join('')}
      ${[...Array(15)].map((_, k) => `<circle id="s_dot${k}" r="7" fill="${SYS[k % 3].c}" opacity="0"/>`).join('')}
    </svg>

    <div id="s_ai" class="panel" style="left:900px;top:240px;width:880px;height:520px;opacity:0;padding:32px 40px">
      <div class="row" style="gap:18px">
        <div class="badge" style="width:66px;height:66px;background:radial-gradient(circle at 35% 30%,#6aa2ff,#2759d8 65%);box-shadow:0 0 30px rgba(76,134,255,.55)">${icon('spark', '#fff', 34, 1.8)}</div>
        <div><div style="font-size:31px;font-weight:700">AI assistant</div><div class="sub" style="font-size:20px;margin-top:3px">Reads: Old ERP · CRM · Data warehouse</div></div>
      </div>
      <div class="row" style="justify-content:flex-end;margin-top:30px"><div style="padding:18px 26px;border-radius:20px 20px 6px 20px;background:rgba(255,255,255,.09);font-size:26px;font-weight:600">One simple question?</div></div>
      <div id="s_aib" style="margin-top:22px;width:520px;padding:24px 30px;border-radius:20px 20px 20px 6px;background:linear-gradient(180deg,rgba(76,134,255,.28),rgba(76,134,255,.14));border:1.5px solid rgba(127,180,255,.4);position:relative;height:200px;box-sizing:border-box">
        <div id="s_aity" class="row abs" style="left:30px;top:30px;gap:12px">${[0, 1, 2].map(i => `<div id="s_ad${i}" style="width:14px;height:14px;border-radius:50%;background:#cfe0ff"></div>`).join('')}</div>
        <div id="s_ain" style="opacity:0"><div class="mono" id="s_ainv" style="font-size:108px;font-weight:800;letter-spacing:-3px;line-height:1;color:#bfe0ff">4,356</div>
          <div id="s_ail" style="font-size:24px;font-weight:600;color:#9fc6ff;margin-top:10px">A fourth number</div></div>
      </div>
      <div class="sheen" id="s_ai_sh"></div>
    </div>
    <div id="s_st0" class="stamp" style="left:1250px;top:440px">Where did it come from?</div>
    <div id="s_st1" class="stamp" style="left:1330px;top:560px">Which rules applied?</div>
    <div id="s_st2" class="stamp" style="left:1210px;top:676px">Who answers for it?</div>
    ${superEl('s_sup', 'One question. <span style="color:#f5b84a">Three answers.</span>', 742, 52)}
  </div>`,
  update(t) {
    // camera: slow push throughout, shake on stamp hits
    const hits = [wt('prove', 'where'), wt('prove', 'which'), wt('prove', 'who')].map(x => x - .05);
    const [dx, dy] = shake(t, hits, 9);
    const c = cam(null, t, [[0, 1, 960, 540], [S('erp') - .1, 1, 960, 560, .9], [S('ai') - .1, 1, 960, 540, 1], [S('prove') + 4, 1.04, 980, 540, 4.5]]);
    q('sc').style.transform = c.tf(dx, dy) + ` scale(${1 + .015 * ease((t - S('monday')) / 30)})`;

    // phase A: calendar + HQ message
    const tB = S('erp') - .55, kB = einout((t - tB) / .7);
    const kc = eout5((t - S('monday') + .1) / .7);
    st('s_cal', kc * (1 - kB), `translate(${-kB * 180}px,${(1 - kc) * 60 - kB * 260}px) scale(${lerp(.92, 1, kc) * lerp(1, .45, kB)})`);
    sheenAt('s_cal_sh', t, S('monday') + .2);
    const kh = eout5((t - S('asks') + .15) / .6);
    st('s_hq', kh * (1 - kB), `translate(${(1 - kh) * 120 - kB * 100}px,${-kB * 280}px) scale(${lerp(1, .55, kB)})`);
    const tb = wt('asks', 'simple') - .1, kbub = back((t - tb) / .45);
    st('s_typing', t < tb ? prog(t, S('asks') + .2, .3) : 0);
    for (let i = 0; i < 3; i++) st('s_td' + i, .35 + .65 * Math.max(0, Math.sin(t * 9 - i * .9)), `translateY(${-6 * Math.max(0, Math.sin(t * 9 - i * .9))}px)`);
    st('s_bub', clamp(kbub * 2), `scale(${Math.max(0, kbub)})`);
    const ks = eout5((t - tB - .35) / .6);
    st('s_strip', ks, `translateY(${(1 - ks) * -30}px)`);

    // phase B: three systems
    const tC = S('ai') - .35, kC = einout((t - tC) / .9);
    const grey = ease((t - S('good') + .1) / .8);
    SYS.forEach((s, i) => {
      const t0 = S(s.line) - .35, k = eout5((t - t0) / .7);
      const ny = 200 + i * 236, nx = 150;
      // move into a left column for the AI beat
      const x = lerp(0, nx - (SX[i] - 230), kC), y = lerp(0, ny - 240, kC), sc = lerp(1, .5, kC);
      const el = q('s_c' + i); el.style.transformOrigin = '0 0';
      st(el, k * lerp(1, .5, grey), `translate(${x}px,${y + (1 - k) * 70}px) scale(${sc * lerp(.94, 1, k)})`);
      el.style.filter = grey > 0 ? `grayscale(${grey})` : '';
      sheenAt(`s_c${i}_sh`, t, t0 + .3);
      const tn = wt(s.line, 'says') - .1;
      q('s_n' + i).textContent = t < tn ? '0' : CNT(t, tn, s.v, .8);
      const amb = ease((t - S('nobody') - .1) / .5);
      q('s_n' + i).style.color = amb > 0 ? `rgb(${lerp(243, 245, amb)},${lerp(247, 184, amb)},${lerp(253, 74, amb)})` : '';
      [wt('noone', 'no owner'), wt('noone', 'came from') - .2].forEach((tr, j) => { const kr = eout5((t - tr - i * .08) / .5); st(`s_r${i}${j}`, kr, rise(kr, 16)); });
    });
    // ≠ between numbers
    for (let i = 0; i < 2; i++) { const kn = pop(t, S('nobody') + i * .18); st('s_ne' + i, clamp(kn * 2) * (1 - kC), `scale(${Math.max(0, kn) * (1 + .05 * Math.sin(t * 6))})`); }
    // super
    const tsu = E('dw') - .25; st('s_sup', prog(t, tsu, .5) * (1 - prog(t, S('noone') - .2, .4)), rise(prog(t, tsu, .5), 20));

    // phase C: AI reads all three
    const ka = eout5((t - S('ai') + .05) / .7);
    st('s_ai', ka * lerp(1, .78, grey), `translateX(${(1 - ka) * 140}px)`);
    q('s_ai').style.filter = grey > 0 ? `grayscale(${grey * .85})` : '';
    sheenAt('s_ai_sh', t, S('ai') + .2);
    for (let i = 0; i < 3; i++) {
      const kp = eout((t - wt('ai', 'reads') - i * .12) / .8), p = q('s_p' + i);
      p.style.opacity = kp > 0 ? .8 * (1 - grey * .7) : 0; p.style.strokeDashoffset = 1 - kp;
    }
    const tf = wt('ai', 'fourth') - .15;
    for (let k = 0; k < 15; k++) {
      const i = k % 3, ph = ((t - wt('ai', 'reads') - .5) * .9 + Math.floor(k / 3) * .2) % 1, on = t > wt('ai', 'reads') + .5 && t < tf + .6;
      const d = q('s_dot' + k); if (!on || ph < 0) { d.style.opacity = 0; continue; }
      const pt = q('s_p' + i).getPointAtLength(ph * q('s_p' + i).getTotalLength());
      d.setAttribute('cx', pt.x); d.setAttribute('cy', pt.y); d.style.opacity = Math.sin(ph * Math.PI) * (1 - prog(t, tf + .2, .4));
    }
    st('s_aity', t < tf ? prog(t, wt('ai', 'reads') + .3, .3) : 0);
    for (let i = 0; i < 3; i++) st('s_ad' + i, .35 + .65 * Math.max(0, Math.sin(t * 9 - i * .9)));
    const kn = back((t - tf) / .5); st('s_ain', clamp(kn * 2), `scale(${.7 + .3 * Math.max(0, kn)})`); q('s_ain').style.transformOrigin = '0 50%';
    q('s_ainv').textContent = t < tf ? '0' : CNT(t, tf, 4356, .7);

    // phase D: stamps
    hits.forEach((h, i) => { const k = clamp((t - h) / .22); st('s_st' + i, k > 0 ? Math.min(1, k * 3) : 0, `rotate(${[-6, 4, -3][i]}deg) scale(${lerp(1.9, 1, eout(k))})`); });
  }
});

// =====================================================================================
// 3. THE TURN — Monday again, with Solix EDG
defSet({
  t0: S('turn') - .1, t1: S('gov') - .15,
  html: `<div id="tu" class="cam">
    ${calHtml('t_cal', 470, 330, 340, 380)}
    <div id="t_ban" class="abs" style="left:870px;top:395px;width:600px;height:250px;border-radius:24px;overflow:hidden;opacity:0;
      background:linear-gradient(135deg,#f0313c 0%,#c81d28 60%,#a5141e 100%);box-shadow:0 40px 80px rgba(120,0,10,.45),0 0 80px rgba(230,36,48,.35)">
      <div class="col" style="height:100%;justify-content:center;padding-left:50px">
        <div class="row" style="gap:22px;align-items:baseline"><div style="font-weight:800;font-size:92px;letter-spacing:6px;line-height:1">SOLIX</div><div style="font-weight:800;font-size:92px;line-height:1;opacity:.92">EDG</div></div>
        <div style="font-size:27px;font-weight:600;margin-top:16px;color:#ffe2e4">Governed context for enterprise AI</div>
      </div>
      <div class="sheen" id="t_ban_sh"></div>
    </div>
  </div>`,
  update(t) {
    const t0 = S('turn');
    st('tu', 1, `scale(${lerp(1, 1.045, (t - t0) / 3.6)})`);
    const kc = eout5((t - t0 - .15) / .7); st('t_cal', kc, `translateX(${(1 - kc) * 200}px) scale(${lerp(.9, 1, kc)})`);
    sheenAt('t_cal_sh', t, t0 + .3);
    const tb = wt('turn', 'solix') - .35, kb = back((t - tb) / .55);
    st('t_ban', clamp(kb * 2), `translateY(${(1 - Math.max(0, kb)) * -220}px) rotate(${(1 - clamp(kb)) * -4}deg)`);
    sheenAt('t_ban_sh', t, tb + .4);
  }
});

// =====================================================================================
// 4. THE DIAGRAM — built row by row, then the camera explores it
const CHK = [
  { n: 'Consistent', ic: 'book', w: 'consistent', ex: 'One agreed definition' },
  { n: 'Traceable', ic: 'branch', w: 'traceable' },
  { n: 'Reliable', ic: 'gauge', w: 'reliable' },
  { n: 'Compliant', ic: 'scale', w: 'compliant' },
  { n: 'Accountable', ic: 'userCheck', w: 'accountable', ex: 'Named owner · steward approval' },
];
const MOD = [{ n: 'Business glossary', ic: 'book' }, { n: 'Catalog & lineage', ic: 'branch' }, { n: 'Quality checks', ic: 'activity' },
  { n: 'Policy enforcement', ic: 'shield', hot: 1 }, { n: 'Audit trail', ic: 'list' }];
const CX5 = i => 275 + 125 + i * 280;        // centres of the five columns (tiles 250 wide, gap 30)
const MX = i => 560 + i * 214;               // module x (inside EDG bar)
const PLAT = ['15+ data platforms', 'Databricks', 'Snowflake', 'Microsoft', 'and more'];
defSet({
  t0: S('gov') - .2, t1: S('policy') + .6,
  html: `<div id="dg" class="cam">
    <svg class="abs" style="left:0;top:0" width="1920" height="1080">
      <defs>
        <linearGradient id="bm" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#7fb4ff" stop-opacity="0"/><stop offset=".5" stop-color="#7fb4ff" stop-opacity=".55"/><stop offset="1" stop-color="#7fb4ff" stop-opacity="0"/></linearGradient>
        <linearGradient id="bmg" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#2fd07c" stop-opacity="0"/><stop offset=".5" stop-color="#2fd07c" stop-opacity=".6"/><stop offset="1" stop-color="#2fd07c" stop-opacity="0"/></linearGradient>
      </defs>
      ${[0, 1, 2].map(i => `<rect id="d_b4${i}" x="${600 + i * 360 - 3}" y="684" width="6" height="74" rx="3" fill="url(#bm)" opacity="0"/>`).join('')}
      ${[0, 1, 2, 3, 4].map(i => `<rect id="d_b3${i}" x="${CX5(i) - 3}" y="448" width="6" height="90" rx="3" fill="url(#bmg)" opacity="0"/>`).join('')}
      ${[0, 1].map(i => `<rect id="d_b2${i}" x="${[770, 1150][i] - 3}" y="218" width="6" height="66" rx="3" fill="url(#bmg)" opacity="0"/>`).join('')}
      ${[...Array(18)].map((_, k) => `<circle id="d_m${k}" r="5" fill="#bfe0ff" opacity="0"/>`).join('')}
    </svg>

    <!-- row 1: who relies on it -->
    ${[{ n: 'Your people', ic: 'users', x: 610 }, { n: 'Your AI', ic: 'spark', x: 990 }].map((r, i) => `
    <div id="d_r1${i}" class="panel row" style="left:${r.x - 20}px;top:96px;width:340px;height:120px;padding:0 28px;gap:20px;opacity:0">
      ${sq(r.ic, '#9fd4ff', 70)}<div style="font-size:31px;font-weight:700;white-space:nowrap">${r.n}</div></div>`).join('')}

    <!-- row 2: five checks -->
    ${CHK.map((c, i) => `
    <div id="d_k${i}" class="panel col" style="left:${CX5(i) - 125}px;top:286px;width:250px;height:160px;align-items:center;justify-content:center;opacity:0">
      <div id="d_ki${i}" class="sq" style="width:62px;height:62px;background:rgba(159,212,255,.12);border:1.5px solid rgba(159,212,255,.35)">${icon(c.ic, '#9fd4ff', 32)}</div>
      <div style="font-size:27px;font-weight:700;margin-top:16px">${c.n}</div>
      <div id="d_kg${i}" class="abs badge" style="right:-14px;top:-14px;width:46px;height:46px;background:#2fd07c;box-shadow:0 0 22px rgba(47,208,124,.7);opacity:0">${icon('check', '#04220f', 26, 3.2)}</div>
    </div>
    ${c.ex ? `<div id="d_ex${i}" class="abs" style="left:${CX5(i) - 170}px;width:340px;top:462px;text-align:center;opacity:0">
      <span style="display:inline-block;padding:9px 18px;border-radius:999px;background:rgba(47,208,124,.14);border:1.5px solid rgba(47,208,124,.5);font-size:19px;font-weight:600;color:#9ff0c4;white-space:nowrap">${c.ex}</span></div>` : ''}`).join('')}

    <!-- row 3: the EDG layer -->
    <div id="d_edg" class="panel row" style="left:275px;top:540px;width:1370px;height:142px;padding:0 20px;gap:14px;opacity:0;overflow:visible">
      <div class="abs" style="left:0;top:0;bottom:0;width:8px;border-radius:22px 0 0 22px;background:var(--red)"></div>
      <div class="col" style="width:250px;padding-left:22px"><div style="font-weight:800;font-size:40px;letter-spacing:3px">SOLIX <span style="color:#ff5a63">EDG</span></div>
        <div class="sub" style="font-size:18px;margin-top:4px">Governs data in place</div></div>
      <div class="sheen" id="d_edg_sh"></div>
    </div>
    ${MOD.map((m, i) => `<div id="d_md${i}" class="abs col" style="left:${MX(i)}px;top:558px;width:200px;height:106px;border-radius:14px;box-sizing:border-box;padding:14px 16px;opacity:0;
       background:${m.hot ? 'rgba(230,36,48,.16)' : 'rgba(255,255,255,.06)'};border:1.5px solid ${m.hot ? 'rgba(255,90,99,.55)' : 'rgba(150,190,255,.16)'}">
       ${icon(m.ic, m.hot ? '#ff7a82' : '#9fd4ff', 28)}<div style="font-size:19px;font-weight:600;margin-top:10px;line-height:1.2">${m.n}</div></div>`).join('')}

    <!-- row 4: the systems you already run -->
    ${SYS.map((s, i) => `
    <div id="d_s${i}" class="panel row" style="left:${600 + i * 360 - 160}px;top:760px;width:320px;height:120px;padding:0 24px;gap:18px;opacity:0">
      ${sq(s.ic, s.c, 62)}<div><div style="font-size:27px;font-weight:700">${s.n}</div>
      <div id="d_sl${i}" class="row" style="gap:8px;margin-top:6px;opacity:0">${icon('lock', '#9ff0c4', 18)}<span style="font-size:18px;color:#9ff0c4;font-weight:600">Stays in place</span></div></div></div>`).join('')}
    <div id="d_meta" class="abs row" style="left:1480px;top:700px;gap:10px;opacity:0"><div style="width:10px;height:10px;border-radius:50%;background:#bfe0ff;box-shadow:0 0 10px #bfe0ff"></div><span style="font-size:20px;font-weight:600;color:#bfe0ff">Metadata</span></div>
    <div id="d_copy" class="abs row" style="left:0;width:1920px;top:902px;justify-content:center;opacity:0">
      <div class="chip row" style="gap:14px;font-size:30px;padding:14px 30px;background:rgba(47,208,124,.16);border-color:rgba(47,208,124,.55)">${icon('x', '#9ff0c4', 26, 2.6)}<span style="color:#c8f7dd">Nothing is copied</span></div></div>
    <div class="abs row" style="left:0;width:1920px;top:906px;justify-content:center;gap:18px">
      ${PLAT.map((p, i) => `<div id="d_pl${i}" class="chip" style="opacity:0;${i === 0 ? 'background:linear-gradient(180deg,#f0313c,#c81d28);border-color:#ff6b73;font-weight:800' : ''}">${p}</div>`).join('')}</div>

    <div id="d_zoom" class="abs" style="left:${MX(3)}px;top:558px;width:200px;height:106px;border-radius:14px;background:#5a1520;opacity:0"></div>
  </div>
  <div id="d_lt" class="abs row" style="left:70px;top:58px;gap:16px;opacity:0">
    <div style="padding:10px 18px;border-radius:10px;background:var(--red);font-weight:800;font-size:22px;letter-spacing:2px">SOLIX EDG</div>
    <div style="font-size:26px;font-weight:600;color:#dbe6f7">Governed context for enterprise AI</div></div>`,
  update(t) {
    const g0 = S('gov');
    const T = {
      r1: g0 + .25, r2: wt('gov', 'context your') - .1, r3: wt('gov', 'people') + .1, r4: wt('gov', 'rely') - .2, flow: E('gov') - .4,
    };
    const mPol = [MX(3) + 100, 611];
    const c = cam(null, t, [[0, 1, 960, 500], [S('checks') + .25, 1.3, 960, 330, 1.0], [S('place') + .2, 1.3, 960, 740, 1.0], [S('connect') + .3, 1.12, 960, 735, .9],
      [S('policy') + .55, 4.2, mPol[0], mPol[1], .85]]);
    const drift = 1 + .02 * ease((t - g0) / 8) * (t < S('checks') ? 1 : 0);
    q('dg').style.transform = c.tf() + ` scale(${drift})`;
    q('dg').style.transformOrigin = '0 0';
    st('d_lt', prog(t, g0 + .1, .5) * (1 - prog(t, S('checks') - .3, .4)), `translateX(${(1 - prog(t, g0 + .1, .5)) * -30}px)`);

    for (let i = 0; i < 2; i++) { const k = eout5((t - T.r1 - i * .15) / .6); st('d_r1' + i, k, rise(k, 40)); }
    CHK.forEach((ch, i) => {
      const k = eout5((t - T.r2 - i * .09) / .6); st('d_k' + i, k, rise(k, 40));
      const tw = wt('checks', ch.w) - .08, kg = back((t - tw) / .4), on = t > tw;
      st('d_kg' + i, clamp(kg * 2), `scale(${Math.max(0, kg)})`);
      const el = q('d_k' + i); el.style.borderColor = on ? 'rgba(47,208,124,.75)' : ''; el.style.boxShadow = on ? '0 0 0 1px rgba(47,208,124,.4), 0 0 40px rgba(47,208,124,.25), 0 30px 60px rgba(0,4,20,.5)' : '';
      const ki = q('d_ki' + i); ki.style.background = on ? 'rgba(47,208,124,.22)' : ''; ki.style.borderColor = on ? 'rgba(47,208,124,.7)' : '';
      ki.querySelector('svg').setAttribute('stroke', on ? '#7ff0b0' : '#9fd4ff');
      if (ch.ex) { const ke = eout5((t - tw - .35) / .5); st('d_ex' + i, ke * (1 - prog(t, S('place') - .2, .5)), rise(ke, 14)); }
    });
    const ke = eout5((t - T.r3) / .7); st('d_edg', ke, rise(ke, 40)); sheenAt('d_edg_sh', t, T.r3 + .4);
    MOD.forEach((m, i) => { const k = eout5((t - T.r3 - .25 - i * .08) / .5); st('d_md' + i, k, `translateY(${(1 - k) * 20}px)`); });
    SYS.forEach((s, i) => {
      const k = eout5((t - T.r4 - i * .12) / .6); st('d_s' + i, k, rise(k, 40));
      const kl = eout5((t - wt('place', 'lives') - i * .1) / .5); st('d_sl' + i, kl);
    });
    // beams + metadata particles
    const kf = prog(t, T.flow, .8);
    for (let i = 0; i < 3; i++) st('d_b4' + i, kf * (1 + .6 * prog(t, S('place'), .5)) * .7);
    const allGreen = t > wt('checks', 'accountable');
    for (let i = 0; i < 5; i++) st('d_b3' + i, kf * .8);
    for (let i = 0; i < 2; i++) st('d_b2' + i, kf * .8);
    const tp = Math.max(T.flow, 0);
    for (let k = 0; k < 18; k++) {
      const lane = k % 3, ph = ((t - tp) * .55 + Math.floor(k / 3) / 6) % 1, d = q('d_m' + k);
      if (t < tp || ph < 0) { d.style.opacity = 0; continue; }
      d.setAttribute('cx', 600 + lane * 360); d.setAttribute('cy', 756 - ph * 72);
      d.style.opacity = Math.sin(ph * Math.PI) * kf * (t > S('place') && t < S('policy') ? 1 : .55);
    }
    st('d_meta', prog(t, wt('place', 'governs'), .5) * (1 - prog(t, S('connect'), .4)), `translateX(${(1 - prog(t, wt('place', 'governs'), .5)) * 20}px)`);
    const kcp = back((t - wt('place', 'nothing') + .1) / .45);
    st('d_copy', clamp(kcp * 2) * (1 - prog(t, S('connect') - .1, .35)), `scale(${Math.max(0, kcp)})`);
    const pt = [wt('connect', 'fifteen') - .25, wt('connect', 'databricks') - .1, wt('connect', 'snowflake') - .1, wt('connect', 'microsoft') - .1, wt('connect', 'more', 1) - .1];
    PLAT.forEach((p, i) => { const k = back((t - pt[i]) / .45); st('d_pl' + i, clamp(k * 2), `translateY(${(1 - Math.max(0, k)) * 30}px) scale(${lerp(.8, 1, clamp(k))})`); });
    // policy enforcement module lights up, then the camera dives into it
    const kp = prog(t, S('policy') - .1, .3);
    const pm = q('d_md3'); pm.style.boxShadow = kp > 0 ? `0 0 ${50 * kp}px rgba(230,36,48,${.6 * kp})` : '';
    pm.style.background = kp > 0 ? `rgba(230,36,48,${.16 + .5 * kp})` : '';
    st('d_zoom', prog(t, S('policy') + .25, .3));
  }
});

// =====================================================================================
// 5. POLICY ENFORCEMENT — retention timeline, legal hold, disposal; then the audit trail
const REC = [...Array(7)].map((_, i) => ({ i, hold: i === 3 }));
const TX0 = 300, TX1 = 1460, TY = 560;   // timeline track
defSet({
  t0: S('policy') + .3, t1: S('resolve') - .15, xf: .3,
  html: `<div id="po" class="cam">
    <div id="p_pan" class="panel dark" style="left:120px;top:84px;width:1680px;height:790px;overflow:hidden">
      <div class="abs" style="left:0;right:0;top:0;height:6px;background:linear-gradient(90deg,#e62430,#ff6b73)"></div>
      <div class="row" style="position:absolute;left:56px;top:46px;gap:22px">
        <div class="sq" style="width:76px;height:76px;background:rgba(230,36,48,.2);border:1.5px solid rgba(255,90,99,.6)">${icon('shield', '#ff7a82', 40)}</div>
        <div><div style="font-size:46px;font-weight:800;letter-spacing:-.5px">Policy enforcement</div><div class="sub" style="font-size:22px;margin-top:4px">Retention and legal hold, built in</div></div>
      </div>
      <!-- track -->
      <div class="abs" style="left:${TX0 - 120}px;top:${TY + 96}px;width:${TX1 - TX0 + 260}px;height:10px;border-radius:5px;background:rgba(150,190,255,.14)"></div>
      <div id="p_trk" class="abs" style="left:${TX0 - 120}px;top:${TY + 96}px;width:${TX1 - TX0 + 260}px;height:10px;border-radius:5px;background:linear-gradient(90deg,#4c86ff,#9fd4ff);transform-origin:0 50%"></div>
      <div class="abs" style="left:${TX1 + 60}px;top:${TY - 120}px;width:200px;height:330px;border-radius:18px;background:rgba(255,255,255,.035);border:1.5px dashed rgba(150,190,255,.22)"></div>
      <div class="abs row" style="left:${TX1 + 60}px;width:200px;top:${TY + 230}px;justify-content:center;gap:10px">${icon('trash', '#8ea4cc', 24)}<span class="lbl" style="font-size:16px">Disposal</span></div>
      <div class="abs lbl" style="left:${TX0 - 120}px;top:${TY + 130}px;font-size:16px">Created</div>
      <div class="abs lbl" style="left:${(TX0 + TX1) / 2 - 140}px;top:${TY + 130}px;font-size:16px;width:280px;text-align:center">Retention period</div>
      ${REC.map(r => `<div id="p_r${r.i}" class="abs" style="left:0;top:${TY - 110}px;width:150px;height:190px;border-radius:16px;box-sizing:border-box;padding:22px 20px;
         background:linear-gradient(180deg,#2c58b0,#1d3f86);border:1.5px solid rgba(150,190,255,.35);box-shadow:0 16px 30px rgba(0,4,20,.45)">
         ${icon('file', '#cfe0ff', 40)}<div style="margin-top:20px">${docLines(4, 'rgba(200,220,255,.35)', 90)}</div>
         <div id="p_rl${r.i}" class="abs badge" style="right:-16px;top:-16px;width:44px;height:44px;background:#e62430;opacity:0;box-shadow:0 0 20px rgba(230,36,48,.8)">${icon('lock', '#fff', 22, 2.4)}</div></div>`).join('')}
      <div id="p_hold" class="abs" style="top:${TY - 166}px;opacity:0;padding:8px 16px;border-radius:999px;background:#e62430;font-weight:800;font-size:18px;letter-spacing:2px;white-space:nowrap">LEGAL HOLD</div>
      ${[...Array(24)].map((_, k) => `<div id="p_dust${k}" class="abs" style="width:8px;height:8px;border-radius:2px;background:#9fd4ff;opacity:0"></div>`).join('')}
      <div class="abs row" style="left:0;right:0;top:${TY - 300}px;justify-content:center;gap:28px">
        ${[['Kept', '#9fd4ff'], ['Frozen', '#ff6b73'], ['Disposed', '#c3cee2']].map(([w, c], i) => `<div id="p_w${i}" class="row" style="gap:14px;padding:14px 30px;border-radius:999px;background:rgba(255,255,255,.06);border:1.5px solid ${c}66;opacity:0">
          ${icon(['clock', 'lock', 'trash'][i] || 'clock', c, 38)}<span style="font-size:42px;font-weight:800;color:${c}">${w}</span></div>`).join('<div class="sub" style="font-size:30px">·</div>')}
      </div>
    </div>
    <!-- audit trail -->
    <div id="p_aud" class="panel" style="left:1000px;top:150px;width:800px;height:640px;padding:40px 44px;opacity:0">
      <div class="row" style="gap:20px">${sq('list', '#9fd4ff', 68)}<div><div style="font-size:38px;font-weight:800">Audit trail</div><div class="sub" style="font-size:21px;margin-top:3px">Who did what, and when</div></div></div>
      ${[['Definition approved', 'Shared term', 'book'], ['Owner assigned', 'Master data', 'userCheck'], ['Legal hold applied', '12 contracts', 'lock']].map(([a, b, ic], i) => `
      <div id="p_a${i}" class="row" style="margin-top:${i ? 18 : 40}px;gap:20px;padding:22px 24px;border-radius:16px;background:rgba(255,255,255,.06);border:1.5px solid rgba(150,190,255,.14);opacity:0">
        <div class="badge" style="width:48px;height:48px;background:rgba(47,208,124,.18);border:1.5px solid rgba(47,208,124,.6)">${icon('check', '#7ff0b0', 24, 3)}</div>
        <div><div style="font-size:27px;font-weight:700">${a}</div><div class="sub" style="font-size:21px;margin-top:3px">${b}</div></div>
        <div class="mono sub" style="margin-left:auto;font-size:20px">09:0${i + 1}</div></div>`).join('')}
    </div>
  </div>`,
  update(t) {
    const t0 = S('policy') + .3;
    const kin = eout5((t - t0) / .7);
    st('po', 1, `scale(${lerp(.62, 1, kin)})`); q('po').style.transformOrigin = '50% 52%';
    const r0 = S('retain'), tK = wt('retain', 'kept'), tF = wt('retain', 'frozen'), tD = wt('retain', 'disposed');
    // audit beat: timeline panel slides left and shrinks; audit panel enters
    const tA = S('audit') - .35, kA = einout((t - tA) / .7);
    st('p_pan', 1, `translateX(${-kA * 120}px) scale(${lerp(1, .52, kA)})`); q('p_pan').style.transformOrigin = '0 50%';
    q('p_pan').style.filter = kA > 0 ? `brightness(${1 - .25 * kA})` : '';
    const ka = eout5((t - tA - .1) / .6); st('p_aud', ka, `translateX(${(1 - ka) * 160}px)`);
    for (let i = 0; i < 3; i++) { const k = eout5((t - S('audit') - .05 - i * .42) / .45); st('p_a' + i, k, `translateX(${(1 - k) * 40}px)`); }

    st('p_trk', 1, `scaleX(${eout((t - t0 - .2) / 1.2)})`);
    // records ride the track: positions advance with time
    const v = 150;  // px per second
    const holdX = 760;
    REC.forEach(r => {
      const el = q('p_r' + r.i);
      const tt = r.hold ? Math.min(t, tF - .05) : t;
      let x = TX0 - 120 + (tt - r0 + 3.0) * v - r.i * 215;
      const kin = clamp((x - (TX0 - 300)) / 120);
      const endX = TX1 + 100;
      const gone = !r.hold ? clamp((x - endX) / 60) : 0;
      const disposing = t > tD - .2;
      const vis = kin * (disposing ? 1 - gone : (x > endX ? 1 : 1));
      const xc = disposing ? x : Math.min(x, endX + 10);
      const lift = r.hold ? eout5((t - tF + .05) / .4) : 0; el.style.zIndex = r.hold ? 5 : 1;
      st(el, gone >= 1 ? 0 : vis, `translateX(${xc}px) translateY(${-34 * lift}px) scale(${(1 - .3 * gone) * (1 + .08 * lift)})`);
      el.style.filter = gone > 0 ? `blur(${gone * 6}px)` : '';
      if (r.hold) {
        const kl = back((t - tF + .05) / .4); st('p_rl' + r.i, clamp(kl * 2), `scale(${Math.max(0, kl)})`);
        const on = t > tF - .05; el.style.background = on ? 'linear-gradient(180deg,#a3222c,#6e1219)' : ''; el.style.borderColor = on ? '#ff6b73' : '';
        el.style.boxShadow = on ? '0 0 40px rgba(230,36,48,.55), 0 16px 30px rgba(0,4,20,.45)' : '';
        const kh = eout5((t - tF - .1) / .4); const hb = q('p_hold'); st(hb, kh, `translateX(${x + 14}px) translateY(${(1 - kh) * 14 - 40}px)`); hb.style.zIndex = 6;
      }
    });
    // dust when records dissolve
    for (let k = 0; k < 24; k++) {
      const d = q('p_dust' + k), age = t - tD - (k % 6) * .18;
      if (age < 0 || age > 1.4) { d.style.opacity = 0; continue; }
      const a = (k * 137.5) % 360 * Math.PI / 180, r = 30 + age * 90;
      d.style.opacity = (1 - age / 1.4) * .8;
      d.style.transform = `translate(${TX1 + 160 + Math.cos(a) * r}px,${TY + 10 + Math.sin(a) * r - age * 40}px) rotate(${age * 200}deg)`;
    }
    [tK, tF, tD].forEach((tw, i) => { const k = back((t - tw + .1) / .45); st('p_w' + i, clamp(k * 2), `scale(${lerp(.7, 1, clamp(k))})`); });
  }
});

// =====================================================================================
// 6. RESOLUTION — one answer, a named owner, the proof behind it
defSet({
  t0: S('resolve') - .15, t1: S('decades') - .25,
  html: `<div id="re" class="cam">
    <div id="r_th" class="panel dark" style="left:380px;top:70px;width:1160px;height:760px;padding:30px 40px">
      <div class="row" style="gap:20px;padding-bottom:24px;border-bottom:1.5px solid rgba(150,190,255,.12)">
        ${sq('building', '#9fd4ff', 62)}<div><div style="font-size:30px;font-weight:700">Headquarters</div><div class="sub" style="font-size:20px;margin-top:3px">Monday · 9:00 AM</div></div>
        <div style="margin-left:auto;padding:8px 16px;border-radius:10px;background:rgba(47,208,124,.16);border:1.5px solid rgba(47,208,124,.5);color:#9ff0c4;font-weight:700;font-size:18px;letter-spacing:2px" id="r_res">RESOLVED</div>
      </div>
      <div id="r_q" class="row" style="margin-top:30px;gap:20px;width:fit-content;padding:20px 30px 20px 20px;border-radius:22px 22px 22px 6px;background:linear-gradient(180deg,#3a6fe0,#2a56c0)">
        <div class="badge" style="width:62px;height:62px;background:rgba(255,255,255,.16);font-size:42px;font-weight:800">?</div>
        <div style="font-size:32px;font-weight:700">One simple question</div></div>
      ${SYS.map((s, i) => `<div id="r_n${i}" class="abs row" style="left:${130 + i * 330}px;top:330px;gap:14px;padding:18px 28px;border-radius:14px;background:rgba(255,255,255,.06);border:1.5px solid ${s.c}55;opacity:0">
        ${icon(s.ic, s.c, 32)}<span class="mono" style="font-size:52px;font-weight:800">${fmt(s.v)}</span></div>`).join('')}
      <div id="r_a" class="abs" style="right:40px;top:300px;width:640px;padding:30px 36px;border-radius:24px 24px 6px 24px;box-sizing:border-box;opacity:0;transform-origin:100% 100%;
        background:linear-gradient(180deg,rgba(47,208,124,.20),rgba(47,208,124,.08));border:2px solid rgba(47,208,124,.6);box-shadow:0 0 60px rgba(47,208,124,.18),0 30px 60px rgba(0,4,20,.45)">
        <div class="row" style="gap:12px"><div style="padding:6px 12px;border-radius:8px;background:var(--red);font-weight:800;font-size:16px;letter-spacing:2px">SOLIX EDG</div><span class="sub" style="font-size:19px">Governed answer</span></div>
        <div class="row" style="align-items:flex-end;gap:20px;margin-top:10px"><div class="mono" style="font-size:120px;font-weight:800;letter-spacing:-4px;line-height:1">4,212</div>
          <div style="font-size:24px;font-weight:600;color:#9ff0c4;padding-bottom:16px">The one agreed answer</div></div>
        <div class="row" style="gap:14px;margin-top:22px">
          ${[['One definition', 'book'], ['Named owner', 'userCheck'], ['Audit trail', 'list']].map(([w, ic], i) => `<div id="r_t${i}" class="row" style="gap:10px;padding:10px 18px;border-radius:999px;background:rgba(4,30,18,.55);border:1.5px solid rgba(47,208,124,.6);opacity:0">${icon(ic, '#7ff0b0', 22)}<span style="font-size:21px;font-weight:700;color:#c8f7dd;white-space:nowrap">${w}</span></div>`).join('')}
        </div>
      </div>
      <div id="r_del" class="abs row sub" style="right:44px;top:668px;gap:8px;font-size:18px;opacity:0">${icon('check', '#7ff0b0', 20, 3)}<span>Sent to Headquarters</span></div>
    </div>
    ${superEl('r_sup', 'One answer. One owner. <span style="color:#7ff0b0">Proof behind it.</span>', 858, 50)}
  </div>`,
  update(t) {
    const t0 = S('resolve');
    st('re', 1, `scale(${lerp(1, 1.035, (t - t0) / 6)})`);
    const kq = eout5((t - t0 + .05) / .6); st('r_q', kq, rise(kq, 20));
    const tm = t0 + .55, tc = wt('resolve', 'one answer') - .55;
    SYS.forEach((s, i) => {
      const k = eout5((t - tm - i * .1) / .45), kc = einout((t - tc) / .6);
      const tx = i === 0 ? 0 : -(i * 330) * kc;
      st('r_n' + i, k * (i === 0 ? 1 - prog(t, tc + .55, .3) : 1 - kc), `translate(${tx + kc * 40}px,${(1 - k) * 20}px)`);
    });
    const ta = tc + .45, ka = back((t - ta) / .6); st('r_a', clamp(ka * 2), `scale(${lerp(.6, 1, Math.max(0, ka))})`);
    const tt = [wt('resolve', 'one answer'), wt('resolve', 'named owner'), wt('resolve', 'proof')];
    tt.forEach((x, i) => { const k = back((t - x + .05) / .4); st('r_t' + i, clamp(k * 2), `scale(${Math.max(0, k)})`); });
    st('r_del', prog(t, tt[2] + .4, .4)); st('r_res', prog(t, tt[2] + .5, .4), `scale(${lerp(.8, 1, back((t - tt[2] - .5) / .4))})`);
    const ks = prog(t, E('resolve') - .5, .5); st('r_sup', ks, rise(ks, 20));
  }
});

// =====================================================================================
// 7. FROM RECORDS TO AI
const ERA = [{ n: 'Records', ic: 'archive', c: '#9fd4ff' }, { n: 'Data', ic: 'db', c: '#7fb4ff' }, { n: 'Governance', ic: 'shield', c: '#ff7a82' }, { n: 'AI', ic: 'spark', c: '#7ff0b0' }];
const EX = i => 420 + i * 360;
defSet({
  t0: S('decades') - .25, t1: S('now') - .15,
  html: `<div id="de" class="cam">
    <div id="e_k" class="abs" style="left:0;right:0;top:200px;text-align:center;font-size:58px;font-weight:800;letter-spacing:-1px">From records <span style="color:#7ff0b0">to AI</span></div>
    <svg class="abs" style="left:0;top:0" width="1920" height="1080">
      ${ERA.map((e, i) => `<circle id="e_c${i}" cx="${EX(i)}" cy="500" r="92" fill="none" stroke="${e.c}" stroke-width="4" pathLength="1" stroke-dasharray="1 1" transform="rotate(-90 ${EX(i)} 500)"/>`).join('')}
      ${[0, 1, 2].map(i => `<path id="e_a${i}" pathLength="1" d="M ${EX(i) + 112} 500 L ${EX(i + 1) - 118} 500" stroke="#5f7aa8" stroke-width="4" stroke-linecap="round" fill="none" stroke-dasharray="1 1"/>
        <path id="e_h${i}" d="M ${EX(i + 1) - 132} 488 L ${EX(i + 1) - 118} 500 L ${EX(i + 1) - 132} 512" stroke="#5f7aa8" stroke-width="4" stroke-linecap="round" stroke-linejoin="round" fill="none" opacity="0"/>`).join('')}
    </svg>
    ${ERA.map((e, i) => `<div id="e_i${i}" class="abs badge" style="left:${EX(i) - 84}px;top:416px;width:168px;height:168px;background:${e.c}1c;opacity:0">${icon(e.ic, e.c, 76, 1.8)}</div>
      <div id="e_l${i}" class="abs" style="left:${EX(i) - 150}px;width:300px;top:622px;text-align:center;font-size:34px;font-weight:700;opacity:0">${e.n}</div>`).join('')}
    <div class="abs row" style="left:0;width:1920px;top:740px;justify-content:center;gap:20px">
      <div id="e_p0" class="chip" style="opacity:0;font-size:28px">Two decades</div>
      <div id="e_p1" class="chip" style="opacity:0;font-size:28px">Fortune 2000 companies</div></div>
  </div>`,
  update(t) {
    const t0 = S('decades');
    st('de', 1, `scale(${lerp(1, 1.04, (t - t0) / 5.5)})`);
    const kk = eout5((t - t0 + .1) / .6); st('e_k', kk, rise(kk, 24));
    ERA.forEach((e, i) => {
      const ti = t0 + .35 + i * .85;
      draw('e_c' + i, eout((t - ti) / .7));
      const k = back((t - ti - .2) / .5); st('e_i' + i, clamp(k * 2), `scale(${Math.max(0, k)})`);
      const kl = eout5((t - ti - .35) / .5); st('e_l' + i, kl, rise(kl, 16));
      if (i < 3) { draw('e_a' + i, eout((t - ti - .45) / .5)); st('e_h' + i, prog(t, ti + .85, .2)); }
    });
    q('e_i3').style.boxShadow = `0 0 ${60 * prog(t, t0 + 3.2, .6)}px rgba(127,240,176,.45)`;
    const k0 = eout5((t - wt('decades', 'two decades') + .05) / .5), k1 = eout5((t - wt('decades', 'fortune') + .05) / .5);
    st('e_p0', k0, rise(k0, 20)); st('e_p1', k1, rise(k1, 20));
  }
});

// =====================================================================================
// 8. THE CONTEXT BEHIND YOUR AI -> logo -> end card
defSet({
  t0: S('now') - .15, t1: TOTAL + 1,
  html: `<div id="en" class="cam">
    <div id="n_mini" class="abs" style="left:560px;top:250px;width:800px;height:520px">
      ${[0, 1].map(i => `<div id="n_a${i}" class="abs panel" style="left:${210 + i * 200}px;top:0;width:180px;height:70px;border-radius:14px;display:flex;align-items:center;justify-content:center;gap:12px;font-size:22px;font-weight:700">${icon(['users', 'spark'][i], '#9fd4ff', 26)}${['People', 'AI'][i]}</div>`).join('')}
      ${[0, 1, 2, 3, 4].map(i => `<div id="n_b${i}" class="abs" style="left:${40 + i * 148}px;top:130px;width:128px;height:90px;border-radius:14px;background:rgba(47,208,124,.16);border:1.5px solid rgba(47,208,124,.65);display:flex;align-items:center;justify-content:center">${icon('check', '#7ff0b0', 36, 3)}</div>`).join('')}
      <div id="n_c" class="abs panel" style="left:40px;top:280px;width:720px;height:96px;border-radius:16px;display:flex;align-items:center;justify-content:center;font-weight:800;font-size:34px;letter-spacing:3px;border-left:8px solid var(--red)">SOLIX <span style="color:#ff5a63;margin-left:14px">EDG</span></div>
      ${[0, 1, 2].map(i => `<div id="n_d${i}" class="abs panel" style="left:${70 + i * 230}px;top:436px;width:200px;height:80px;border-radius:14px;display:flex;align-items:center;justify-content:center">${icon(SYS[i].ic, SYS[i].c, 34)}</div>`).join('')}
    </div>
    <div id="n_end" class="abs col" style="left:0;top:0;width:1920px;height:1080px;align-items:center;justify-content:center">
      <div class="row" style="gap:34px;align-items:center">${wm('n_wm', 150)}<div id="n_edg" style="padding:18px 30px;border-radius:18px;background:linear-gradient(135deg,#f0313c,#b81a24);font-weight:800;font-size:96px;letter-spacing:4px;line-height:1;box-shadow:0 0 70px rgba(230,36,48,.45);opacity:0">EDG</div></div>
      <div id="n_tag" style="font-size:50px;font-weight:600;margin-top:46px;letter-spacing:-.3px;opacity:0">Governed context for enterprise AI.</div>
      <div id="n_line" style="width:140px;height:5px;border-radius:3px;background:var(--red);margin-top:40px;box-shadow:0 0 24px rgba(230,36,48,.7);opacity:0"></div>
    </div>
  </div>`,
  update(t) {
    const t0 = S('now'), tl = S('tag') - .1;
    const parts = ['n_a0', 'n_a1', ...[0, 1, 2, 3, 4].map(i => 'n_b' + i), 'n_c', 'n_d0', 'n_d1', 'n_d2'];
    parts.forEach((p, i) => { const k = eout5((t - t0 + .1 - i * .05) / .5); st(p, k, `translateY(${(1 - k) * 24}px)`); });
    const ks = einout((t - tl + .2) / .7);
    st('n_mini', 1 - ks, `scale(${lerp(lerp(1, 1.05, clamp((t - t0) / 3)), .08, ks)})`); q('n_mini').style.transformOrigin = '50% 55%';
    q('n_mini').style.filter = `drop-shadow(0 0 ${30 * prog(t, wt('now', 'context'), .6)}px rgba(127,180,255,.45))`;
    const te = tl + .3;
    st('n_end', t > te - .05 ? 1 : 0, `scale(${lerp(1.06, 1, eout((t - te) / 2.5))})`);
    runWm('n_wm', t, te);
    const ke = back((t - te - .55) / .5); st('n_edg', clamp(ke * 2), `scale(${Math.max(0, ke)})`);
    const kt = eout5((t - wt('tag', 'governed') + .05) / .7); st('n_tag', kt, rise(kt, 20));
    st('n_line', prog(t, wt('tag', 'governed') + .5, .5), `scaleX(${eout5((t - wt('tag', 'governed') - .5) / .6)})`);
  }
});

// =====================================================================================
const cool = t => Math.max(ease((t - S('nobody') + .3) / 1.2) * .6, ease((t - S('good') + .2) / .9)) * (1 - ease((t - S('turn') + .15) / .6));
window.renderAt = (t) => {
  for (const s of SETS) {
    const XF = s.xf || .45;
    const fin = s.t0 <= 0 ? 1 : ease((t - s.t0) / XF), fout = s.t1 > TOTAL ? 1 : 1 - ease((t - (s.t1 - XF)) / XF);
    const a = clamp(Math.min(fin, fout)), on = t >= s.t0 - .01 && t <= s.t1 + .01 && a > .001;
    s.dom.style.opacity = on ? a : 0; s.dom.style.visibility = on ? 'visible' : 'hidden';
    s.dom.style.transform = `scale(${lerp(1.03, 1, eout((t - s.t0) / .9)) * lerp(1, .985, ease((t - (s.t1 - XF)) / XF))})`;
    if (on) s.update(t);
  }
  q('cool').style.opacity = cool(t);
  const ts = S('turn') - .2, ks = clamp((t - ts) / 1.1);
  q('sweep').style.opacity = ks > 0 && ks < 1 ? Math.sin(ks * Math.PI) : 0;
  q('sweep').style.transform = `translateX(${lerp(-1000, 2000, einout(ks))}px) skewX(-12deg)`;
  q('o1').style.transform = `translate(${Math.sin(t * .11) * 90}px,${Math.cos(t * .09) * 70}px)`;
  q('o2').style.transform = `translate(${Math.cos(t * .1) * 100}px,${Math.sin(t * .12) * 70}px)`;
  q('o3').style.transform = `translate(${Math.sin(t * .07 + 1) * 160}px,${Math.cos(t * .08) * 90}px)`;
  q('fade').style.opacity = 1 - Math.min(ease(t / .5), 1 - ease((t - (TOTAL - .7)) / .7));
};
await document.fonts.ready;
window.renderAt(0.01);
window.READY = true;
