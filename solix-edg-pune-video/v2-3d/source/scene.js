// Solix EDG · Healthcare & Pharma — 3D motion graphics (Three.js + DOM glass overlays)
// Deterministic: window.renderAt(t) draws the frame for time t (seconds).
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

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
const einout = x => { x = clamp(x); return x < .5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2; };
const back = x => { x = clamp(x); const c = 1.5; return 1 + (c + 1) * Math.pow(x - 1, 3) + c * Math.pow(x - 1, 2); };
const prog = (t, t0, d = .5) => eout((t - t0) / d);
const lerp = (a, b, k) => a + (b - a) * k;
const V = (x, y, z) => new THREE.Vector3(x, y, z);

// ------------------------------------------------------------------ renderer
const canvas = document.getElementById('c');
const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true, preserveDrawingBuffer: true });
renderer.setPixelRatio(1); renderer.setSize(1920, 1080, false);
renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.05;
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.setClearColor(0x000000, 0);
const scene = new THREE.Scene();
const pmrem = new THREE.PMREMGenerator(renderer);
scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
const camera = new THREE.PerspectiveCamera(32, 1920 / 1080, 0.1, 200);
scene.add(new THREE.HemisphereLight(0x9cc0ff, 0x0a1430, 0.7));
const key = new THREE.DirectionalLight(0xffffff, 1.6); key.position.set(5, 9, 8); scene.add(key);
const rim = new THREE.PointLight(0x4f8dff, 60, 40); rim.position.set(-8, 4, -6); scene.add(rim);
const redL = new THREE.PointLight(0xff3040, 0, 18); redL.position.set(0, -3, 3); scene.add(redL);

// ------------------------------------------------------------------ materials & builders
const C = { red: 0xe62430, teal: 0x1abcb2, amber: 0xf7a826, green: 0x34ce78, blue: 0x3d7bff, ice: 0x8fd0ff, navy: 0x13284f };
function glass(color, opacity = .5, extra = {}) {
  return new THREE.MeshPhysicalMaterial({ color, metalness: .05, roughness: .12, transparent: true, opacity, clearcoat: 1,
    clearcoatRoughness: .08, envMapIntensity: 1.4, side: THREE.DoubleSide, depthWrite: false, ...extra });
}
function solid(color, extra = {}) {
  return new THREE.MeshPhysicalMaterial({ color, metalness: .55, roughness: .3, clearcoat: .6, envMapIntensity: 1.1, ...extra });
}
function emis(color, intensity = 1.5, extra = {}) {
  return new THREE.MeshStandardMaterial({ color, emissive: color, emissiveIntensity: intensity, roughness: .4, ...extra });
}
function rbox(w, h, d, r, material, seg = 4) {
  return new THREE.Mesh(new RoundedBoxGeometry(w, h, d, seg, Math.min(r, w / 2, h / 2, d / 2)), material);
}
function rimGlow(mesh, color = 0x7fb2ff, opacity = .22, s = 1.035) {
  const m = new THREE.Mesh(mesh.geometry, new THREE.MeshBasicMaterial({ color, transparent: true, opacity, side: THREE.BackSide,
    blending: THREE.AdditiveBlending, depthWrite: false }));
  m.scale.setScalar(s); mesh.add(m); return m;
}
const glowTex = (() => {
  const cv = document.createElement('canvas'); cv.width = cv.height = 256; const g = cv.getContext('2d');
  const gr = g.createRadialGradient(128, 128, 0, 128, 128, 128);
  gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(.25, 'rgba(255,255,255,.45)'); gr.addColorStop(.6, 'rgba(255,255,255,.08)'); gr.addColorStop(1, 'rgba(255,255,255,0)');
  g.fillStyle = gr; g.fillRect(0, 0, 256, 256); const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; return t;
})();
function glow(color, size, opacity = .8) {
  const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex, color, transparent: true, opacity, blending: THREE.AdditiveBlending, depthWrite: false }));
  s.scale.set(size, size, 1); return s;
}
function server(ledColor = 0x5f7290) {
  // three stacked rack units with LED strips
  const g = new THREE.Group(); const leds = [];
  for (let i = 0; i < 3; i++) {
    const u = rbox(1.9, .7, 1.6, .1, solid(0x1a2c52, { metalness: .7, roughness: .28 }));
    u.position.y = i * .78; g.add(u);
    rimGlow(u, 0x6f9fff, .13, 1.03);
    const led = rbox(1.2, .07, .04, .02, emis(ledColor, 1.6)); led.position.set(-.1, i * .78, .81); g.add(led); leds.push(led.material);
    for (let k = 0; k < 3; k++) {
      const d = new THREE.Mesh(new THREE.SphereGeometry(.045, 12, 8), emis(k === 0 ? 0x34ce78 : 0x3d7bff, 2));
      d.position.set(.62 + k * .13, i * .78, .81); g.add(d);
    }
  }
  return { g, leds };
}
function applyAlpha(obj, a) {
  const na = a * (obj.userData.alpha ?? 1);
  obj.visible = na > 0.003;
  if (obj.material) {
    const m = obj.material;
    if (m.userData.base === undefined) { m.userData.base = m.opacity; m.userData.dw = m.depthWrite; }
    m.opacity = m.userData.base * na; m.transparent = true;
    m.depthWrite = m.userData.dw && na > .95;
  }
  for (const c of obj.children) applyAlpha(c, na);
}
const setA = (o, a) => { o.userData.alpha = a; };

// ------------------------------------------------------------------ DOM helpers
const ui = document.getElementById('ui');
const q = id => document.getElementById(id);
function addSet(html) { const d = document.createElement('div'); d.className = 'set'; d.innerHTML = html; ui.appendChild(d); return d; }
function st(el, o, tf) { if (typeof el === 'string') el = q(el); if (!el) return; el.style.opacity = o; if (tf !== undefined) el.style.transform = tf; }
function proj(v) { const p = v.clone().project(camera); return [(p.x + 1) / 2 * 1920, (1 - p.y) / 2 * 1080]; }
function pin(el, v, o = 1, extra = '') {
  if (typeof el === 'string') el = q(el); const [x, y] = proj(v);
  el.style.left = x + 'px'; el.style.top = y + 'px'; el.style.opacity = o; el.style.transform = `translate(-50%,-50%) ${extra}`;
}
const IC = {
  hospital: '<path d="M12 6v4M10 8h4"/><path d="M4 21V5a2 2 0 0 1 2-2h12a2 2 0 0 1 2 2v16"/><path d="M2 21h20"/><path d="M9 21v-4h6v4"/>',
  flask: '<path d="M9 3h6M10 3v6L4.5 19a1.5 1.5 0 0 0 1.3 2h12.4a1.5 1.5 0 0 0 1.3-2L14 9V3"/><path d="M7 15h10"/>',
  clip: '<rect x="8" y="2" width="8" height="4" rx="1"/><path d="M16 4h2a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2h2"/><path d="m9 14 2 2 4-4"/>',
  lock: '<rect x="4" y="11" width="16" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/>',
  alert: '<path d="M10.3 3.9 1.8 18a2 2 0 0 0 1.7 3h17a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0z"/><path d="M12 9v4M12 17h.01"/>',
  check: '<path d="M20 6 9 17l-5-5"/>', x: '<path d="M18 6 6 18M6 6l12 12"/>',
  user: '<circle cx="12" cy="8" r="4"/><path d="M4 21a8 8 0 0 1 16 0"/>',
  archive: '<rect x="2" y="3" width="20" height="5" rx="1"/><path d="M4 8v11a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8M10 12h4"/>',
  snow: '<path d="M12 2v20M3.3 7l17.4 10M3.3 17 20.7 7"/><path d="m9 4 3 2 3-2M9 20l3-2 3 2"/>',
  trash: '<path d="M3 6h18M8 6V4h8v2M19 6l-1 14a2 2 0 0 1-2 2H8a2 2 0 0 1-2-2L5 6"/>',
  spark: '<path d="M12 3l1.9 5.6L19.5 10l-5.6 1.9L12 17.5l-1.9-5.6L4.5 10l5.6-1.4z"/>',
  eye: '<path d="M2 12s3.5-7 10-7 10 7 10 7-3.5 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3"/>',
  file: '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><path d="M14 2v6h6M8 13h8M8 17h6"/>',
  shield: '<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><path d="m9 12 2 2 4-4"/>',
  search: '<circle cx="11" cy="11" r="7"/><path d="m21 21-4.3-4.3"/>',
  db: '<ellipse cx="12" cy="5" rx="8" ry="3"/><path d="M4 5v14c0 1.7 3.6 3 8 3s8-1.3 8-3V5M4 12c0 1.7 3.6 3 8 3s8-1.3 8-3"/>',
};
const icon = (n, c = '#fff', s = 32, w = 2) => `<svg class="ic" width="${s}" height="${s}" viewBox="0 0 24 24" fill="none" stroke="${c}" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round">${IC[n]}</svg>`;
const wordmark = (size, id = '', abs = true) => `<div ${id ? `id="${id}"` : ''} class="${abs ? 'abs' : ''}" style="font-weight:800;font-size:${size}px;letter-spacing:${size * .08}px;white-space:nowrap">SOLIX<span style="color:var(--red)">.</span></div>`;

function sectionWipe(prefix, name, color) {
  return `<div id="${prefix}w" class="abs" style="left:0;top:450px;width:1920px;height:180px;background:linear-gradient(90deg,${color},${color}dd);"></div>
  <div id="${prefix}wt" class="abs" style="left:0;top:450px;width:1920px;height:180px;display:flex;align-items:center;justify-content:center;font-weight:800;font-size:110px;letter-spacing:-2px">${name}</div>
  <div id="${prefix}tag" class="tag" style="background:${color}">${name.toUpperCase()}</div>`;
}
function runWipe(prefix, t, t0) {
  const kin = clamp((t - t0) / .5), kout = clamp((t - t0 - 1.05) / .45);
  st(prefix + 'w', 1 - kout, `scaleX(${eout(kin)})`); q(prefix + 'w').style.transformOrigin = kout > 0 ? 'right' : 'left';
  if (kout > 0) st(prefix + 'w', 1, `scaleX(${1 - einout(kout)})`);
  st(prefix + 'wt', ease((kin - .35) / .4) * (1 - ease(kout * 1.6)), `translateY(${(1 - eout((kin - .3) / .5)) * 30}px) scale(${1 + kout * .06})`);
  st(prefix + 'tag', ease((t - t0 - 1.2) / .4));
}
function superEl(id, text, top, size = 46) { return `<div id="${id}" class="super" style="top:${top}px;font-size:${size}px;opacity:0">${text}</div>`; }
function clockEl(id) {
  return `<div id="${id}" class="abs glass" style="left:1556px;top:56px;width:300px;height:120px;border-radius:24px;display:flex;align-items:center;opacity:0">
   <svg width="84" height="84" viewBox="0 0 84 84" style="margin-left:22px"><circle cx="42" cy="42" r="34" stroke="rgba(255,255,255,.12)" stroke-width="7" fill="none"/>
   <circle id="${id}r" cx="42" cy="42" r="34" stroke="#f7a826" stroke-width="7" fill="none" stroke-linecap="round" stroke-dasharray="213.6" stroke-dashoffset="213.6" transform="rotate(-90 42 42)"/>
   <line id="${id}h" x1="42" y1="42" x2="42" y2="18" stroke="#f7a826" stroke-width="4" stroke-linecap="round"/></svg>
   <div style="margin-left:20px"><div id="${id}t" style="font-weight:800;font-size:38px;color:#f7a826">Day 1</div><div class="sub" style="font-size:18px">time to answer</div></div></div>`;
}
function runClock(id, t, tStart, tStop) {
  const run = Math.max(0, Math.min(t, tStop ?? 1e9) - tStart);
  const stopped = tStop !== undefined && t > tStop + .05;
  const days = run * 2.2, col = stopped ? '#34ce78' : '#f7a826';
  q(id + 'r').setAttribute('stroke-dashoffset', 213.6 * (1 - ((run * .55) % 1)));
  q(id + 'r').setAttribute('stroke', col);
  const ang = run * 2.2 * Math.PI; q(id + 'h').setAttribute('x2', 42 + 24 * Math.sin(ang)); q(id + 'h').setAttribute('y2', 42 - 24 * Math.cos(ang)); q(id + 'h').setAttribute('stroke', col);
  q(id + 't').textContent = stopped ? 'Answered' : (days < 7 ? `Day ${1 + Math.floor(days)}` : `Week ${1 + Math.floor(days / 7)}`);
  q(id + 't').style.color = col;
}

// ------------------------------------------------------------------ sets
const SETS = [];
function defSet(o) { o.group = new THREE.Group(); scene.add(o.group); o.dom = addSet(o.html || ''); o.build && o.build(o.group); SETS.push(o); return o; }

// ===== 1. HOOK: title → records → AI → asks → stamps
const COLS = [{ n: 'Hospitals', r: 'Patient file', ic: 'hospital', c: C.teal, css: '#1abcb2' },
  { n: 'Pharma', r: 'Batch record', ic: 'flask', c: 0x6f8cff, css: '#7a96ff' },
  { n: 'Clinical research', r: 'Trial master file', ic: 'clip', c: 0xff8a5a, css: '#ff8f62' }];
const hook = defSet({
  t0: 0, t1: S('dpdp') - .25,
  html: `
   <div id="h_title" class="abs" style="left:0;top:0;width:1920px;height:1080px;display:flex;flex-direction:column;align-items:center;justify-content:center">
     ${wordmark(170, 'h_wm', false)}
     <div id="h_sub" style="font-size:46px;font-weight:500;color:var(--muted);margin-top:6px">Enterprise Data Governance</div>
     <div id="h_line" style="width:440px;height:5px;border-radius:3px;background:var(--red);margin-top:30px;box-shadow:0 0 24px rgba(230,36,48,.8)"></div>
   </div>
   ${COLS.map((c, i) => `
     <div id="h_ic${i}" class="abs" style="width:116px;height:116px;border-radius:30px;display:flex;align-items:center;justify-content:center;background:#0b1b3dcc;border:2px solid ${c.css};box-shadow:0 0 40px ${c.css}55">${icon(c.ic, c.css, 62, 1.8)}</div>
     <div id="h_n${i}" class="abs label" style="font-size:40px">${c.n}</div>
     <div id="h_r${i}" class="abs label sub" style="font-size:24px;font-weight:600">${c.r}</div>`).join('')}
   <div id="h_who" class="abs row" style="left:0;width:1920px;top:850px;justify-content:center;gap:26px">
     ${['Patients', 'Regulators', 'Auditors'].map((w, i) => `<div id="h_w${i}" class="pill glass" style="font-size:30px;padding:14px 34px;${i == 0 ? 'background:rgba(230,36,48,.85);border-color:#ff6b73' : ''}">${w}</div>`).join('')}
   </div>
   <div id="h_card" class="abs glass" style="left:1010px;top:300px;width:760px;height:420px;padding:0;opacity:0">
     <div class="row" style="padding:30px 34px 0;gap:14px">${icon('spark', '#8cc8ff', 30)}<span style="font-size:26px;font-weight:600;color:var(--muted)">AI answer</span></div>
     <div style="margin:22px 34px 0;padding:22px 26px;border-radius:16px;background:rgba(255,255,255,.07);font-size:30px;font-weight:500;line-height:1.35;min-height:84px" id="h_q"></div>
     <div class="row" style="padding:30px 38px 0;gap:20px;align-items:baseline" id="h_ans"><span style="font-size:104px;font-weight:800;letter-spacing:-2px">1,842</span><span style="font-size:40px;color:var(--muted)">patients</span></div>
   </div>
   ${[['Regulator', 'Please evidence this figure.'], ['Board', 'Can we rely on this?']].map((r, i) => `
     <div id="h_req${i}" class="abs glass" style="left:1180px;top:${300 + i * 220}px;width:600px;height:180px;border-color:rgba(247,168,38,.7);opacity:0">
       <div class="row" style="padding:30px 32px;gap:26px"><div style="width:84px;height:84px;border-radius:50%;background:rgba(247,168,38,.18);display:flex;align-items:center;justify-content:center">${icon('user', '#f7a826', 46)}</div>
       <div><div style="color:var(--amber);font-weight:700;font-size:26px;letter-spacing:1px">${r[0].toUpperCase()}</div><div style="font-size:36px;font-weight:600;margin-top:8px">${r[1]}</div></div></div></div>`).join('')}
   ${superEl('h_sup', 'A good answer isn’t enough.', 790, 48)}
   <div id="h_st0" class="stamp" style="left:560px;top:330px;opacity:0">WHERE DID IT COME FROM?</div>
   <div id="h_st1" class="stamp" style="left:1010px;top:480px;opacity:0">WHO COULD SEE IT?</div>
   <div id="h_st2" class="stamp" style="left:640px;top:630px;opacity:0">WHICH RULES APPLIED?</div>`,
  build(g) {
    // floating glass cubes for the title
    this.cubes = [];
    const rnd = (s => () => (s = (s * 16807) % 2147483647) / 2147483647)(7);
    for (let i = 0; i < 14; i++) {
      const sz = .5 + rnd() * .9;
      const m = rbox(sz, sz, sz, sz * .16, glass(i % 5 === 0 ? 0xff5a66 : 0x5c8dff, .38));
      rimGlow(m, i % 5 === 0 ? 0xff6b75 : 0x8fb8ff, .25);
      const ang = i / 14 * Math.PI * 2, rad = 5.2 + rnd() * 2.6;
      m.userData.home = V(Math.cos(ang) * rad * 1.25, Math.sin(ang) * rad * .62, -2 - rnd() * 5);
      m.userData.spin = V(rnd() - .5, rnd() - .5, rnd() - .5);
      g.add(m); this.cubes.push(m);
    }
    // three record columns
    this.cols = COLS.map((c, i) => {
      const cg = new THREE.Group();
      const block = rbox(2.0, 2.2, 2.0, .22, glass(c.c, .42)); rimGlow(block, c.c, .3); cg.add(block);
      const core = rbox(1.2, 1.4, 1.2, .2, emis(c.c, .55, { transparent: true, opacity: .55 })); cg.add(core);
      const slabs = [];
      for (let j = 0; j < 3; j++) {
        const s = new THREE.Group();
        const body = rbox(2.3, .16, 1.6, .06, solid(0x24407a, { metalness: .3, roughness: .35 })); s.add(body);
        const strip = rbox(.12, .17, 1.6, .05, emis(c.c, 1.4)); strip.position.x = -1.1; s.add(strip);
        for (let k = 0; k < 3; k++) { const ln = rbox(1.3 - k * .3, .02, .08, .01, emis(0xbfd4ff, .5)); ln.position.set(-.2 - k * .15, .09, -.4 + k * .35); s.add(ln); }
        s.position.y = 1.4 + j * .28; cg.add(s); slabs.push(s);
      }
      { const gg = glow(c.c, 4.5, .35); gg.position.set(0, 0, -.3); cg.add(gg); }
      cg.userData.slabs = slabs; g.add(cg); return cg;
    });
    // AI core
    const ai = new THREE.Group();
    const ico = new THREE.Mesh(new THREE.IcosahedronGeometry(.85, 1), emis(0x4f9dff, 1.2, { flatShading: true, roughness: .25, metalness: .3 }));
    ai.add(ico); this.ico = ico;
    const shell = new THREE.Mesh(new THREE.SphereGeometry(1.35, 48, 32), glass(0x7fb6ff, .22)); ai.add(shell); rimGlow(shell, 0x8fc4ff, .3, 1.02);
    this.rings = [0, 1].map(k => { const r = new THREE.Mesh(new THREE.TorusGeometry(1.9 + k * .35, .025, 12, 120), emis(k ? 0xe62430 : 0x7fb6ff, 2)); ai.add(r); return r; });
    ai.add(glow(0x4f9dff, 7, .55)); this.ai = ai; g.add(ai);
    this.parts = [];
    for (let i = 0; i < 3; i++) for (let k = 0; k < 7; k++) {
      const p = new THREE.Mesh(new THREE.SphereGeometry(.07, 12, 8), emis(COLS[i].c, 3)); p.add(glow(COLS[i].c, .7, .9));
      p.userData = { i, k }; g.add(p); this.parts.push(p);
    }
  },
  update(t) {
    const tr = S('records'), ta = S('ai'), tk = S('asks'), ts = S('stamps');
    // title
    const tk0 = prog(t, .15, .9), tout = ease((t - tr + .3) / .5);
    st('h_title', tk0 * (1 - tout), `scale(${1 + t * .012 + tout * .1})`);
    st('h_sub', prog(t, .8, .7), `translateY(${(1 - prog(t, .8, .7)) * 20}px)`);
    st('h_line', 1, `scaleX(${prog(t, 1.2, .9)})`);
    this.cubes.forEach((m, i) => {
      const k = prog(t, .1 + i * .05, 1.2), fly = ease((t - tr + .4) / 1.0);
      m.position.copy(m.userData.home).multiplyScalar(lerp(1.6, 1, k) + fly * 1.2);
      m.position.y += Math.sin(t * .8 + i) * .15;
      m.rotation.set(t * m.userData.spin.x, t * m.userData.spin.y + i, t * m.userData.spin.z);
      setA(m, k * (1 - fly));
    });
    // columns
    const toAI = einout((t - ta + .3) / 1.0), outC = ease((t - tk - .2) / .6);
    this.cols.forEach((cg, i) => {
      const k = eout((t - tr - .05 - i * .3) / .9);
      const x0 = (i - 1) * 4.7, y0 = -.25;
      const x1 = -6.3, y1 = 2.55 - i * 2.55;
      cg.position.set(lerp(x0, x1, toAI), lerp(y0 - 7 * (1 - k), y1, toAI), lerp(0, -1, toAI));
      cg.scale.setScalar(lerp(1, .55, toAI));
      cg.rotation.y = lerp(-.35 + Math.sin(t * .4 + i) * .12, .5, toAI);
      cg.userData.slabs.forEach((s, j) => { const kk = back((t - tr - .5 - i * .3 - j * .12) / .5); s.position.y = 1.32 + j * .28 + (1 - kk) * 2; setA(s, clamp(kk * 2)); });
      setA(cg, clamp(k * 1.5) * (1 - outC));
      // DOM labels
      const lab = 1 - toAI;
      pin('h_ic' + i, cg.localToWorld(V(0, 0, 1.15)), k * lab, `scale(${cg.scale.x})`);
      pin('h_n' + i, cg.localToWorld(V(0, -1.65, 0)), k * lab);
      pin('h_r' + i, cg.localToWorld(V(0, 2.65, 0)), prog(t, tr + .9 + i * .3, .4) * lab);
    });
    ['patients', 'regulators', 'auditors'].forEach((w, i) => { const k = prog(t, wt('records', w) - .1, .4); st('h_w' + i, k * (1 - toAI), `translateY(${(1 - k) * 24}px)`); });
    // AI core
    const kai = eout((t - ta + .1) / .8), dimAI = ease((t - tk - .3) / .8), outAI = ease((t - ts) / .6);
    this.ai.position.set(lerp(-.9, -4.6, dimAI), 0, 0);
    this.ai.scale.setScalar(lerp(.4, 1, kai) * lerp(1, .8, dimAI));
    this.ico.rotation.set(t * .5, t * .7, 0);
    this.rings[0].rotation.set(1.2 + Math.sin(t) * .1, t * .6, 0); this.rings[1].rotation.set(-1.0, -t * .4, .4);
    this.ico.material.emissiveIntensity = lerp(1.4, .5, dimAI) + .3 * Math.sin(t * 5) ** 2;
    setA(this.ai, kai * lerp(1, .55, dimAI) * (1 - outAI));
    // particles
    const kp = clamp((t - ta - .3) / .5) * (1 - outC);
    this.parts.forEach(p => {
      const { i, k } = p.userData; const cg = this.cols[i];
      const a = cg.localToWorld(V(1.2, 1.3, 0)), b = this.ai.position;
      const u = ((t - ta) * .55 + k / 7) % 1;
      const c1 = V((a.x + b.x) / 2, a.y + 1.2, 1.5);
      const pos = a.clone().multiplyScalar((1 - u) ** 2).add(c1.clone().multiplyScalar(2 * u * (1 - u))).add(b.clone().multiplyScalar(u * u));
      p.position.copy(pos); setA(p, kp * Math.sin(u * Math.PI));
    });
    // answer card
    const kc = prog(t, ta + .2, .7);
    const qtxt = 'How many patients enrolled in Trial PX-204 across all sites?';
    q('h_q').textContent = qtxt.slice(0, Math.floor(qtxt.length * clamp((t - ta - .5) / 1.3)));
    st('h_ans', prog(t, ta + 1.9, .5), `translateY(${(1 - prog(t, ta + 1.9, .5)) * 20}px)`);
    const moveL = einout((t - tk + .2) / .8), center = einout((t - ts + .3) / .8);
    const cx = lerp(lerp(1010, 360, moveL), 580, center), dim = lerp(1, .55, ease((t - tk - .5) / .8));
    st('h_card', kc, `translateX(${cx - 1010 + (1 - kc) * 60}px) rotateY(${lerp(-8, 0, kc)}deg) scale(${lerp(1, .96, center)})`);
    q('h_card').style.filter = `brightness(${dim})`;
    q('h_card').style.transformOrigin = 'center'; q('h_card').parentElement.style.perspective = '1600px';
    [['regulator', 0], ['board', 1]].forEach(([w, i]) => {
      const k = prog(t, wt('asks', w) - .15, .6), out = ease((t - ts + .2) / .5);
      st('h_req' + i, k * (1 - out), `translateX(${(1 - k) * 260 + out * 200}px) rotateY(${(1 - k) * -25}deg)`);
    });
    st('h_sup', prog(t, wt('asks', "isn't") - .1, .5) * (1 - ease((t - ts + .1) / .4)));
    // stamps (slam with overshoot) + card shake
    let shake = 0;
    ['where', 'who could', 'which rules'].forEach((w, i) => {
      const t0 = wt('stamps', w); const k = clamp((t - t0) / .22);
      const rot = [-5, 4, -3][i];
      st('h_st' + i, k > 0 ? clamp(k * 3) : 0, `rotate(${rot}deg) scale(${lerp(1.9, 1, eout(k))})`);
      if (t > t0 + .18 && t < t0 + .45) shake = Math.max(shake, (1 - (t - t0 - .18) / .27));
    });
    if (shake > 0) q('h_card').style.transform += ` translate(${Math.sin(t * 90) * 6 * shake}px, ${Math.cos(t * 70) * 4 * shake}px)`;
    this.shake = shake;
  },
  cam(t) {
    const tr = S('records'), ta = S('ai');
    const p = V(0, .3, lerp(19, 16.5, ease(t / 3.5)));
    const kr = einout((t - tr + .4) / 1.4);
    p.lerp(V(Math.sin(t * .25) * 1.2, 1.6, 15.5), kr);
    const ka = einout((t - ta + .3) / 1.2);
    p.lerp(V(.6, .4, 15.5), ka);
    const s = this.shake || 0;
    return [p.add(V(Math.sin(t * 80) * .04 * s, Math.cos(t * 60) * .04 * s, 0)), V(0, lerp(0, .3, kr) * (1 - ka), 0)];
  },
});

// ===== 2. DPDP question
const dpdp = defSet({
  t0: S('dpdp') - .25, t1: S('hc1') - .25,
  html: `<div id="d_tag" class="tag" style="background:#3a5590">DPDP ACT</div>
   <div class="abs" style="left:150px;top:250px;width:1300px">
     <div id="d_l1" style="font-size:60px;white-space:nowrap;font-weight:700;letter-spacing:-1px;opacity:0">Digital Personal Data Protection Act</div>
     <div id="d_pill" class="pill" style="display:inline-block;margin-top:22px;background:var(--teal);font-size:28px;opacity:0;box-shadow:0 10px 30px rgba(26,188,178,.35)">In full force from 2027</div>
     <div id="d_div" style="height:2px;width:760px;margin:52px 0 46px;background:linear-gradient(90deg,rgba(140,180,255,.5),rgba(140,180,255,0));transform-origin:left"></div>
     <div id="d_l2" style="font-size:66px;font-weight:700;letter-spacing:-1px;opacity:0">NDCT Rules, 2019</div>
     <div id="d_l3" class="sub" style="font-size:32px;margin-top:10px;opacity:0">New Drugs and Clinical Trials Rules</div>
   </div>
   ${superEl('d_sup', 'Are you ready?', 790, 60)}`,
  build(g) {
    const pts = [[-.95, 1.15], [-.8, 1.85], [-.1, 2.25], [.75, 2.0], [1.0, 1.3], [.62, .7], [.08, .3], [0, -.45]].map(([x, y]) => V(x, y, 0));
    const curve = new THREE.CatmullRomCurve3(pts);
    const qm = new THREE.Group();
    const m = solid(C.red, { metalness: .35, roughness: .18, clearcoat: 1, emissive: 0x5a0610, emissiveIntensity: .6 });
    qm.add(new THREE.Mesh(new THREE.TubeGeometry(curve, 120, .34, 32), m));
    [pts[0], pts[7]].forEach(p => { const cap = new THREE.Mesh(new THREE.SphereGeometry(.34, 32, 16), m.clone()); cap.position.copy(p); qm.add(cap); });
    const dot = new THREE.Mesh(new THREE.SphereGeometry(.42, 40, 24), m.clone()); dot.position.set(0, -1.45, 0); qm.add(dot);
    qm.position.set(4.4, -.1, 0); this.qm = qm; g.add(qm);
    const gl = glow(C.red, 8, .45); gl.position.set(4.4, .3, -1); g.add(gl);
    this.rings = [0].map(k => { const r = new THREE.Mesh(new THREE.TorusGeometry(2.9, .06, 16, 200), glass(0x8fb8ff, .4)); r.position.set(4.4, .3, -1.2); g.add(r); return r; });
  },
  update(t) {
    const t0 = S('dpdp');
    st('d_tag', prog(t, t0, .5));
    const k1 = prog(t, wt('dpdp', 'dpdp') - .2, .6); st('d_l1', k1, `translateX(${(1 - k1) * 50}px)`);
    const kp = prog(t, wt('dpdp', '2027') - .25, .5); st('d_pill', kp, `scale(${lerp(.85, 1, back(kp))})`);
    q('d_div').style.transform = `scaleX(${prog(t, wt('dpdp', 'ndct') - .5, .7)})`;
    const k2 = prog(t, wt('dpdp', 'ndct') - .2, .6); st('d_l2', k2, `translateX(${(1 - k2) * 50}px)`); st('d_l3', prog(t, wt('dpdp', 'ndct'), .6));
    st('d_sup', prog(t, E('dpdp') - .35, .6), `scale(${lerp(.92, 1, prog(t, E('dpdp') - .35, .6))})`);
    const kq = back((t - t0 - .1) / .9);
    this.qm.scale.setScalar(Math.max(.001, kq) * 1.15);
    this.qm.rotation.y = Math.sin((t - t0) * .9) * .55 + (1 - clamp(kq)) * 2;
    this.qm.position.y = -.1 + Math.sin(t * 1.4) * .08;
    this.rings.forEach((r, i) => { r.rotation.set(.35, .25, t * .3); setA(r, prog(t, t0 + .3, .8)); });
  },
  cam(t) { return [V(Math.sin(t * .3) * .4, .2, 16), V(0, 0, 0)]; },
});

// ===== 3. HEALTHCARE: breach → four systems → EDG → audit trail
const HC = ['EHR', 'Lab', 'Imaging', 'Billing'], HX = [-5.4, -1.8, 1.8, 5.4];
const LOCKC = ['#9aa6bb', '#8a9cbc', '#c0a47e', '#a294bd'];
const AUD = [['Dr. R. Menon', 'Attending physician', 'EHR', '09:14'], ['S. Kulkarni', 'Lab technician', 'Lab', '10:02'],
  ['Dr. P. Shah', 'Radiologist', 'Imaging', '11:37'], ['A. Desai', 'Billing officer', 'Billing', '14:21'], ['J. Thomas', 'Contractor', 'EHR', '22:48']];
function edgPlatform(w, d, h = .34) {
  const g = new THREE.Group();
  const slab = rbox(w, h, d, .14, solid(0xb81c28, { metalness: .35, roughness: .55, clearcoat: .15, emissive: 0x7a0812, emissiveIntensity: .6 }));
  g.add(slab); rimGlow(slab, 0xff4050, .35, 1.02);
  const top = rbox(w * .96, .02, d * .9, .01, emis(0xff6070, .8, { transparent: true, opacity: .3 })); top.position.y = h / 2 + .005; g.add(top);
  for (let i = 0; i < 5; i++) { const gl = glow(0xff2a3a, w * .4, .22); gl.position.set((i - 2) * w * .22, 0, d / 2); g.add(gl); }
  return g;
}
const health = defSet({
  t0: S('hc1') - .25, t1: S('ph1') - .25,
  html: `${sectionWipe('hw', 'Healthcare', '#13a79e')}
   ${clockEl('hclk')}
   <div id="hc_alert" class="abs glass" style="left:470px;top:250px;width:980px;height:200px;border-color:rgba(247,168,38,.85);opacity:0;box-shadow:0 0 60px rgba(247,168,38,.18),0 30px 60px rgba(0,4,20,.55)">
     <div class="row" style="height:100%;padding:0 46px;gap:38px"><div style="width:110px;height:110px;border-radius:28px;background:rgba(247,168,38,.16);display:flex;align-items:center;justify-content:center">${icon('alert', '#f7a826', 70, 2)}</div>
     <div><div style="color:var(--amber);font-size:56px;font-weight:800;letter-spacing:-1px">Suspected breach</div><div style="font-size:36px;font-weight:500;margin-top:6px">Patient record 20417</div></div></div></div>
   ${superEl('hc_s1', 'Who accessed this record?', 800, 52)}
   ${superEl('hc_s2', 'Four systems. Four rulebooks.', 150, 50)}
   ${superEl('hc_s3', 'Tagged as personal data, in place&nbsp;&nbsp;·&nbsp;&nbsp;Access applied by role', 140, 38)}
   ${superEl('hc_s4', 'Every view, recorded', 140, 44)}
   ${HC.map((n, i) => `<div id="hc_n${i}" class="abs label" style="font-size:34px">${n}</div>
     <div id="hc_l${i}" class="abs" style="opacity:0">${icon('lock', LOCKC[i], 46, 2.2)}</div>
     <div id="hc_t${i}" class="abs pill" style="background:var(--teal);font-size:22px;padding:9px 20px;opacity:0;box-shadow:0 8px 24px rgba(26,188,178,.4)">Personal data</div>`).join('')}
   <div id="hc_edg" class="abs label" style="font-size:30px;font-weight:800;letter-spacing:1px;opacity:0">Solix EDG</div>
   <div id="hc_r0" class="abs glass row" style="left:370px;top:810px;width:560px;height:84px;border-radius:42px;border-color:rgba(52,206,120,.8);gap:18px;padding:0 26px;opacity:0;box-sizing:border-box">
     <div style="width:48px;height:48px;border-radius:50%;background:var(--green);display:flex;align-items:center;justify-content:center">${icon('check', '#fff', 30, 3)}</div>
     <div style="font-size:32px;font-weight:600;flex:1">Care team</div><div style="color:var(--green);font-weight:700;font-size:30px">Access</div></div>
   <div id="hc_r1" class="abs glass row" style="left:990px;top:810px;width:560px;height:84px;border-radius:42px;border-color:rgba(230,70,80,.8);gap:18px;padding:0 26px;opacity:0;box-sizing:border-box">
     <div style="width:48px;height:48px;border-radius:50%;background:#c83c48;display:flex;align-items:center;justify-content:center">${icon('x', '#fff', 30, 3)}</div>
     <div style="font-size:32px;font-weight:600;flex:1">Other user</div><div style="color:#ff7a84;font-weight:700;font-size:30px">No access</div></div>
   <div id="hc_aud" class="abs glass" style="left:330px;top:150px;width:1260px;height:640px;opacity:0">
     <div class="row" style="margin:30px 34px 0;height:78px;border-radius:39px;background:rgba(255,255,255,.08);border:1.5px solid rgba(120,170,255,.45);padding:0 30px;gap:18px">${icon('search', '#8cc8ff', 32)}<span id="hc_qt" style="font-size:34px;font-weight:500"></span></div>
     <div style="height:4px;margin:14px 34px 0;border-radius:2px;background:var(--red);box-shadow:0 0 18px rgba(230,36,48,.8)"></div>
     <div class="row audit sub" style="margin:26px 60px 10px;font-size:22px;font-weight:600;letter-spacing:1px"><div style="width:330px">NAME</div><div style="width:380px">ROLE</div><div style="width:240px">SYSTEM</div><div>TIME</div></div>
     ${AUD.map((r, i) => `<div id="hc_a${i}" class="row audit" style="margin:0 34px 12px;height:66px;border-radius:14px;background:rgba(255,255,255,.05);padding:0 26px;font-size:28px;opacity:0">
       <div style="width:330px;font-weight:700">${r[0]}</div><div style="width:380px">${r[1]}</div><div style="width:240px">${r[2]}</div><div>${r[3]}</div></div>`).join('')}
   </div>
   ${superEl('hc_s5', 'Every view on the audit trail', 815, 44)}
   <div id="hc_s6" class="super sub" style="top:872px;font-size:22px;font-weight:500;opacity:0">DPDP Rules: access logs kept for at least a year</div>`,
  build(g) {
    // patient record slab
    const rec = new THREE.Group();
    const body = rbox(3.6, 2.3, .14, .14, glass(0x1d3360, .75)); rimGlow(body, 0xffb648, .55, 1.025); rec.add(body);
    for (let k = 0; k < 4; k++) { const ln = rbox(2.4 - k * .4, .07, .02, .02, emis(0xffc070, .7)); ln.position.set(-.3 - k * .2, .6 - k * .38, .08); rec.add(ln); }
    rec.add(glow(C.amber, 6, .22)); this.rec = rec; g.add(rec);
    this.frag = HX.map(() => { const f = rbox(1.5, .95, .1, .08, glass(0x1d3360, .8)); rimGlow(f, 0xffb648, .5); g.add(f); return f; });
    this.towers = HX.map((x, i) => { const s = server(); s.g.position.set(x, -.75, 0); g.add(s.g); return s; });
    this.logs = HX.map((x, i) => [...Array(6)].map((_, j) => {
      const l = rbox(1.5, .06, 1.0, .03, solid(0x55607a, { metalness: .2, roughness: .6 })); l.position.set(x + .2, -1.18 + j * .08, 1.75); l.rotation.y = (j % 3 - 1) * .12; g.add(l); return l;
    }));
    this.plat = edgPlatform(13.8, 3.6); this.plat.position.set(0, -1.55, 0); g.add(this.plat);
    this.beams = HX.map(x => { const b = new THREE.Mesh(new THREE.CylinderGeometry(.07, .07, 1, 16), emis(0xff3a4a, 3)); b.position.set(x, -1.2, 0); b.add(glow(0xff3a4a, 1.2, .6)); g.add(b); return b; });
    this.dots = HX.map(x => { const d = new THREE.Mesh(new THREE.SphereGeometry(.11, 16, 12), emis(C.red, 4)); d.add(glow(C.red, 1.1, .9)); d.position.set(x + .8, 1.25, .85); g.add(d); return d; });
  },
  update(t) {
    const t1 = S('hc1'), t2 = S('hc2'), t3 = S('hc3'), t4 = S('hc4');
    runWipe('hw', t, t1);
    // clock
    st('hclk', prog(t, t1 + 1.1, .5)); runClock('hclk', t, t1 + 1.1, t4 + .45);
    // alert + record
    const ka = prog(t, wt('hc1', 'breach') - .25, .6), split = einout((t - t2 + .1) / 1.1);
    const pulse = .5 + .5 * Math.sin(t * 6) ** 2;
    st('hc_alert', ka * (1 - ease((t - t2 + .3) / .4)), `translateY(${(1 - ka) * 40}px) perspective(1400px) rotateX(${(1 - ka) * 18}deg)`);
    q('hc_alert').style.borderColor = `rgba(247,168,38,${.4 + .55 * pulse})`;
    st('hc_s1', prog(t, wt('hc1', 'who accessed') - .1, .5) * (1 - ease((t - t2 + .2) / .4)));
    this.rec.position.set(0, lerp(-.4, .9, split), lerp(-2.5, 0, ka) + Math.sin(t) * .1);
    this.rec.rotation.set(-.15 + Math.sin(t * .7) * .05, Math.sin(t * .5) * .2, 0);
    setA(this.rec, ka * .9 * (1 - clamp(split * 1.6)));
    this.frag.forEach((f, i) => {
      const k = einout((t - t2 - i * .08) / 1.0);
      f.position.set(lerp((i - 1.5) * .9, HX[i], k), lerp(.9, 2.95, k), .3);
      f.rotation.set(-.1, lerp(0, (i - 1.5) * .15, k), lerp((i - 1.5) * .3, 0, k));
      setA(f, clamp((t - t2 + .1) / .2) * (1 - ease((t - t3 - .3) / .6)));
    });
    // towers rise
    const warm = ease((t - t3 + .2) / .9);
    this.towers.forEach((s, i) => {
      const k = eout((t - t2 - .2 - i * .1) / .9);
      s.g.position.y = -.75 - (1 - k) * 6;
      setA(s.g, clamp(k * 1.4) * lerp(1, .38, ease((t - t4 + .3) / .6)));
      s.leds.forEach(m => { m.color.set(warm > .5 ? 0x4aa8ff : 0x6b7894); m.emissive.copy(m.color); m.emissiveIntensity = lerp(.8, 2.2, warm); });
      // labels
      const lk = k * (1 - ease((t - t4 + .3) / .5));
      pin('hc_n' + i, V(HX[i], 1.85 + (1 - k) * -6, 0), lk);
      pin('hc_l' + i, s.g.localToWorld(V(0, .78, 1.0)), lk);
      q('hc_l' + i).innerHTML = icon('lock', warm > .5 ? '#7fc4ff' : LOCKC[i], 46, 2.2);
      const tg = back((t - wt('hc3', 'tagged') - i * .12) / .5);
      pin('hc_t' + i, V(HX[i], 2.55 + (1 - clamp(tg)) * .8, 0), clamp(tg * 2) * (1 - ease((t - t4 + .3) / .5)));
    });
    this.logs.forEach((ls, i) => ls.forEach((l, j) => { const k = eout((t - t2 - .9 - i * .15 - j * .32) / .3); setA(l, clamp(k) * (1 - ease((t - t3) / .6))); l.position.y = -1.18 + j * .08 + (1 - k) * .8; }));
    st('hc_s2', prog(t, wt('hc2', 'weeks') - .4, .5) * (1 - ease((t - t3 + .2) / .4)));
    // EDG platform + beams
    const kb = einout((t - t3 - .05) / 1.0);
    this.plat.scale.x = Math.max(.001, kb); this.plat.position.x = -6.9 * (1 - kb);
    setA(this.plat, clamp(kb * 3) * lerp(1, .5, ease((t - t4 + .3) / .6)));
    redL.intensity = kb * 16;
    pin('hc_edg', V(-5.6, -1.55, 1.85), ease((kb - .6) / .4) * (1 - ease((t - t4 + .3) / .5)));
    this.beams.forEach((b, i) => { const k = eout((t - t3 - .8 - i * .08) / .5); b.scale.y = Math.max(.001, k * .5); b.position.y = -1.38 + k * .25; setA(b, k * (1 - ease((t - t4 + .2) / .5))); });
    // role chips + recorded dots
    const tr = wt('hc3', 'role');
    st('hc_r0', prog(t, tr - .25, .5) * (1 - ease((t - t4 + .3) / .4)), `translateY(${(1 - prog(t, tr - .25, .5)) * 30}px)`);
    st('hc_r1', prog(t, tr + .25, .5) * (1 - ease((t - t4 + .3) / .4)), `translateY(${(1 - prog(t, tr + .25, .5)) * 30}px)`);
    const kv = prog(t, wt('hc3', 'every view') - .1, .4);
    this.dots.forEach((d, i) => { setA(d, kv * (.4 + .6 * Math.sin((t - i * .25) * 6) ** 2) * (1 - ease((t - t4 + .2) / .5))); d.position.y = this.towers[i].g.position.y + 2.0; });
    const ks3 = prog(t, t3 + .5, .5) * (1 - ease((t - wt('hc3', 'every view') + .1) / .35));
    st('hc_s3', ks3); st('hc_s4', prog(t, wt('hc3', 'every view') + .35, .45) * (1 - ease((t - t4 + .3) / .35)));
    // audit trail
    const kq = prog(t, t4 - .35, .5);
    st('hc_aud', kq, `perspective(1600px) rotateX(${(1 - kq) * 14}deg) translateY(${(1 - kq) * 40}px) scale(${lerp(.94, 1, kq)})`);
    const qt = 'Who accessed record 20417?'; q('hc_qt').textContent = qt.slice(0, Math.floor(qt.length * clamp((t - t4 + .2) / .55)));
    AUD.forEach((r, i) => { const k = prog(t, t4 + .1 + i * .13, .35); st('hc_a' + i, k, `translateX(${(1 - k) * 50}px)`); });
    st('hc_s5', prog(t, t4 + .75, .4)); st('hc_s6', prog(t, t4 + .9, .4));
  },
  cam(t) {
    const t2 = S('hc2'), t3 = S('hc3'), t4 = S('hc4');
    const p = V(0, .6, 16.5), l = V(0, .3, 0);
    const k2 = einout((t - t2) / 2.5); p.lerp(V(3.2, 2.6, 16.5), k2); l.lerp(V(0, .5, 0), k2);
    const k3 = einout((t - t3) / 2.2); p.lerp(V(-3.4, 5.2, 15.5), k3); l.lerp(V(0, -.2, 0), k3);
    p.x += Math.sin(t * .35) * .5 * k3;
    const k4 = einout((t - t4 + .4) / 1.2); p.lerp(V(0, 3.5, 12.5), k4); l.lerp(V(0, 0, 0), k4);
    return [p, l];
  },
});

// ===== 4. PHARMA: keep/freeze/dispose → system by system → retention timeline
const PH = ['EDC', 'Trial management', 'Safety database', 'Archive'];
const KFD = [['Keep', 'archive', '#6fa8ff'], ['Freeze', 'snow', '#9ee0ff'], ['Dispose', 'trash', '#ff9a78']];
const LANES = ['Trial master file', 'Safety reports', 'Site records'];
const ROWS = ['Retention applied · TMF-0081', 'Hold placed · Investigation', 'Disposed on schedule · SR-2207', 'Disposed on schedule · SITE-114', 'Access reviewed · EDC export'];
const pharma = defSet({
  t0: S('ph1') - .25, t1: S('checks') - .25,
  html: `${sectionWipe('pw', 'Pharma', '#2e4fa6')}
   <div id="p_tmf" class="abs label" style="font-size:34px;font-weight:600">Trial master file</div>
   ${KFD.map((k, i) => `<div id="p_k${i}" class="abs glass row" style="left:1010px;top:${270 + i * 165}px;width:560px;height:126px;gap:30px;padding:0 34px;box-sizing:border-box;border-color:${k[2]}aa;opacity:0">
      <div style="width:80px;height:80px;border-radius:22px;background:${k[2]}22;display:flex;align-items:center;justify-content:center">${icon(k[1], k[2], 48, 2)}</div>
      <div style="font-size:54px;font-weight:800;letter-spacing:-1px">${k[0]}</div></div>`).join('')}
   ${superEl('p_s1', 'Keep.&nbsp;&nbsp;Freeze.&nbsp;&nbsp;Dispose.', 820, 50)}
   ${PH.map((n, i) => `<div id="p_n${i}" class="abs label" style="font-size:30px">${n}</div>
     <div id="p_m${i}" class="abs pill" style="font-size:22px;padding:8px 18px;background:${KFD[i % 3][2]}33;border:1.5px solid ${KFD[i % 3][2]};color:${KFD[i % 3][2]};opacity:0">${KFD[i % 3][0]}</div>`).join('')}
   <div id="p_insp" class="abs glass row" style="left:1440px;top:60px;width:400px;height:110px;gap:22px;padding:0 30px;box-sizing:border-box;border-color:rgba(247,168,38,.85);background:linear-gradient(160deg,rgba(90,60,20,.7),rgba(50,30,10,.7));opacity:0">
     ${icon('alert', '#f7a826', 52, 2)}<div style="font-size:42px;font-weight:800;color:var(--amber)">Inspection</div><div id="p_ready" style="margin-left:auto;font-size:28px;font-weight:800;color:var(--green);opacity:0">Ready</div></div>
   ${LANES.map((n, i) => `<div id="p_lane${i}" class="abs label" style="font-size:26px;font-weight:600">${n}</div>`).join('')}
   <div id="p_hold" class="abs pill" style="background:var(--red);font-size:22px;padding:9px 20px;opacity:0;box-shadow:0 8px 24px rgba(230,36,48,.5)">Legal hold · Investigation</div>
   <div id="p_edg" class="abs label" style="font-size:28px;font-weight:800;letter-spacing:1px;opacity:0">Solix EDG</div>
   <div id="p_rep" class="abs glass" style="left:1300px;top:250px;width:520px;height:330px;border-color:rgba(52,206,120,.85);opacity:0">
     <div class="row" style="padding:26px 30px 0;justify-content:space-between"><div style="font-size:32px;font-weight:800">Inspection evidence</div>
     <div id="p_chk" style="width:44px;height:44px;border-radius:50%;background:var(--green);display:flex;align-items:center;justify-content:center;opacity:0">${icon('check', '#fff', 28, 3)}</div></div></div>
   ${ROWS.map((r, i) => `<div id="p_row${i}" class="abs glass" style="left:1320px;width:480px;height:44px;border-radius:12px;font-size:21px;font-weight:500;display:flex;align-items:center;padding:0 18px;box-sizing:border-box;opacity:0">${r}</div>`).join('')}
   ${superEl('p_s2', 'Retention &amp; legal hold, enforced in place', 140, 40)}
   ${superEl('p_s3', 'The audit that prepares itself', 140, 46)}`,
  build(g) {
    // trial master file folder
    const f = new THREE.Group();
    this.fBack = rbox(3.2, 2.4, .12, .12, glass(0x4f6fd8, .55)); rimGlow(this.fBack, 0x8fb0ff, .35); f.add(this.fBack);
    const tab = rbox(1.2, .4, .12, .1, glass(0x4f6fd8, .55)); tab.position.set(-.95, 1.3, 0); f.add(tab);
    this.papers = [0, 1, 2].map(k => { const p = rbox(2.8, 2.0, .03, .03, solid(0xb4c4e2, { metalness: .1, roughness: .55 })); p.position.set(.06 * k, .12 - .06 * k, .12 + k * .06); f.add(p); return p; });
    this.fFront = rbox(3.2, 2.0, .1, .12, glass(0x6f8fff, .45)); this.fFront.position.set(0, -.2, .4); this.fFront.rotation.x = -.18; rimGlow(this.fFront, 0x9fbfff, .3); f.add(this.fFront);
    this.fGlow = glow(0x6fa8ff, 7, .4); this.fGlow.position.z = -.5; f.add(this.fGlow);
    f.position.set(-3.6, .2, 0); this.folder = f; g.add(f);
    // four systems with floating sheets
    this.towers = HX.map((x, i) => {
      const s = server(0x6b7894); s.g.position.set(x, -1.6, 0); g.add(s.g);
      const sheet = new THREE.Group();
      const panel = rbox(2.0, 1.35, .05, .06, glass(0x8fa6cc, .25)); sheet.add(panel); rimGlow(panel, 0xaabbdd, .2);
      const cells = [];
      for (let r = 0; r < 5; r++) for (let c = 0; c < 4; c++) {
        const cell = rbox(.38, .18, .04, .03, emis(0x7b8aa8, .35)); cell.position.set(-.66 + c * .44, .44 - r * .22, .05); sheet.add(cell);
        cells.push({ m: cell.material, gap: ((r * 7 + c * 3 + i * 5) % 9) < 2 });
      }
      sheet.position.set(x, 1.55, .3); sheet.rotation.x = -.12; g.add(sheet);
      return { s, sheet, cells };
    });
    // retention timeline
    const tl = new THREE.Group();
    this.tPlat = edgPlatform(12.4, 5.6, .3); this.tPlat.position.y = -1.5; tl.add(this.tPlat);
    this.lanes = LANES.map((n, li) => {
      const z = -1.7 + li * 1.7;
      const rail = rbox(11, .06, .06, .03, emis(0x5f9dff, 1.6)); rail.position.set(0, -1.1, z); tl.add(rail);
      const blocks = [...Array(6)].map((_, j) => {
        const b = rbox(.78, .62, .62, .12, glass(0x3d6fd8, .7, { roughness: .2 })); rimGlow(b, 0x7fb0ff, .3);
        b.position.set(-3.9 + j * 1.6, -.72, z); tl.add(b); return b;
      });
      return blocks;
    });
    this.holdRing = new THREE.Mesh(new THREE.TorusGeometry(.62, .045, 12, 80), emis(C.red, 3)); this.holdRing.add(glow(C.red, 2.2, .6)); tl.add(this.holdRing);
    tl.position.x = -1.2; this.tl = tl; g.add(tl);
  },
  update(t) {
    const t1 = S('ph1'), t2 = S('ph2'), t3 = S('ph3');
    runWipe('pw', t, t1);
    // folder
    const kf = eout((t - t1 - 1.0) / .9), outF = ease((t - t2 + .3) / .6);
    this.folder.position.set(-3.6 - outF * 3, .3 + (1 - kf) * -4, 0);
    this.folder.rotation.set(.15, .62 + Math.sin(t * .6) * .12, 0);
    setA(this.folder, kf * (1 - outF));
    const kKeep = prog(t, wt('ph1', 'kept') - .1, .4), kFr = prog(t, wt('ph1', 'frozen') - .1, .6), kDi = prog(t, wt('ph1', 'disposed') - .1, .8);
    this.fFront.rotation.x = -.18 - .25 * Math.sin(Math.min(1, kKeep) * Math.PI) * (1 - kFr);
    this.fBack.material.color.lerpColors(new THREE.Color(0x4f6fd8), new THREE.Color(0x7fb4e6), kFr * (1 - kDi * .6));
    this.fFront.material.color.lerpColors(new THREE.Color(0x6f8fff), new THREE.Color(0x8fc4ee), kFr * (1 - kDi * .6));
    this.fGlow.material.color.set(kDi > .1 ? 0xff9a78 : (kFr > .1 ? 0x9ee0ff : 0x6fa8ff));
    this.papers.forEach((p, k) => { setA(p, 1 - clamp((kDi - k * .2) * 1.5)); p.position.y = .12 - .06 * k - clamp((kDi - k * .2) * 1.5) * .8; });
    pin('p_tmf', this.folder.localToWorld(V(0, -1.75, 0)), kf * (1 - outF));
    ['kept', 'frozen', 'disposed'].forEach((w, i) => { const k = prog(t, wt('ph1', w) - .2, .5); st('p_k' + i, k * (1 - outF), `translateX(${(1 - k) * 60}px) perspective(1200px) rotateY(${(1 - k) * -20}deg)`); });
    st('p_s1', prog(t, wt('ph1', 'disposed') + .5, .5) * (1 - outF));
    // systems
    const outS = ease((t - t3 + .2) / .6), flash = t > wt('ph2', 'risk') - .4;
    this.towers.forEach(({ s, sheet, cells }, i) => {
      const k = eout((t - t2 + .35 - i * .14) / .8);
      s.g.position.y = -1.6 - (1 - k) * 5; sheet.position.y = 1.35 - (1 - k) * 5 + Math.sin(t * 1.2 + i) * .06;
      sheet.rotation.y = Math.sin(t * .5 + i) * .12;
      setA(s.g, k * (1 - outS)); setA(sheet, k * (1 - outS));
      cells.forEach(c => { const on = flash && c.gap && Math.sin(t * 9 + i) > 0; c.m.color.set(on ? 0xf7a826 : 0x7b8aa8); c.m.emissive.copy(c.m.color); c.m.emissiveIntensity = on ? 2.2 : .35; });
      pin('p_n' + i, s.g.localToWorld(V(0, -.85, 1.1)), k * (1 - outS), 'translateY(26px)');
      pin('p_m' + i, sheet.localToWorld(V(0, .95, 0)), k * (1 - outS));
    });
    const ki = prog(t, wt('ph2', 'inspection') - .7, .8);
    if (t < t3 - .3) st('p_insp', ki, `translateX(${(1 - ki) * 480}px)`);
    // timeline
    const kt = eout((t - t3 + .3) / 1.0);
    setA(this.tl, kt);
    const kb = einout((t - t3) / 1.0); this.tPlat.scale.x = Math.max(.001, kb); this.tPlat.position.x = -6.2 * (1 - kb);
    redL.intensity = Math.max(redL.intensity, kb * 12 * kt);
    pin('p_edg', this.tl.localToWorld(V(-4.6, -1.5, 2.85)), ease((kb - .6) / .4) * kt);
    const th = wt('ph3', 'legal hold'), td = wt('ph3', 'disposes'), tr = wt('ph3', 'records every'), te = wt('ph3', 'inspection evidence');
    this.lanes.forEach((blocks, li) => {
      pin('p_lane' + li, this.tl.localToWorld(V(-5.6, -.75, -1.7 + li * 1.7)), prog(t, t3 + .3 + li * .15, .5) * kt);
      blocks.forEach((b, j) => {
        const k = back((t - t3 - .2 - li * .1 - j * .07) / .5);
        b.position.y = -.72 + (1 - clamp(k)) * 1.2 + Math.sin(t * 1.5 + j + li) * .03;
        let a = clamp(k * 2);
        const held = li === 0 && j === 3, expired = li > 0 && j < 2;
        if (held) { const hk = prog(t, th - .1, .4); b.material.color.lerpColors(new THREE.Color(0x3d6fd8), new THREE.Color(0xff3040), hk); b.children[0].material.color.set(hk > .5 ? 0xff5060 : 0x9fc2ff); }
        if (expired) { const dk = clamp((t - td - j * .15 - (li - 1) * .1) / .7); a *= 1 - dk; b.scale.setScalar(Math.max(.001, 1 - dk * .7)); b.position.y += dk * 1.2; }
        setA(b, a);
      });
    });
    const hb = this.lanes[0][3], hk = prog(t, th - .1, .5);
    this.holdRing.position.copy(hb.position); this.holdRing.rotation.set(Math.PI / 2 + Math.sin(t * 2) * .3, t * 2, 0);
    this.holdRing.scale.setScalar(lerp(2, 1, hk)); setA(this.holdRing, hk);
    pin('p_hold', this.tl.localToWorld(hb.position.clone().add(V(0, 1.05, 0))), hk);
    st('p_s2', prog(t, t3 + .3, .5) * (1 - ease((t - te + .35) / .35)));
    st('p_s3', prog(t, te - .05, .5));
    // audit rows → report
    const rk = einout((t - te + .1) / .9);
    st('p_rep', ease(rk * 1.4), `scale(${lerp(.92, 1, rk)})`);
    ROWS.forEach((r, i) => {
      const k = prog(t, tr + i * .22, .4);
      const y = lerp(300 + i * 70, 336 + i * 46, rk);
      q('p_row' + i).style.top = y + 'px'; st('p_row' + i, k, `translateX(${(1 - k) * 60}px)`);
    });
    st('p_chk', prog(t, te + .5, .4), `scale(${back((t - te - .5) / .4)})`);
    if (t < t3 - .3) { q('p_insp').style.top = '60px'; }
    else if (t < t3) { q('p_insp').style.top = '60px'; st('p_insp', 1 - ease((t - t3 + .3) / .3), 'translateX(0px)'); }
    else { const kk = einout((t - te + .7) / 1.5); q('p_insp').style.top = '630px'; st('p_insp', clamp(kk * 3), `translateX(${lerp(560, -20, kk)}px)`); }
    st('p_ready', prog(t, te + .8, .4));
  },
  cam(t) {
    const t2 = S('ph2'), t3 = S('ph3');
    const p = V(0, .8, 16.5), l = V(0, .3, 0);
    const k2 = einout((t - t2 + .3) / 1.5); p.lerp(V(-2.8, 2.4, 16.5), k2); l.lerp(V(0, .3, 0), k2); p.x += Math.sin(t * .4) * 1.2 * k2;
    const k3 = einout((t - t3 + .3) / 1.6); p.lerp(V(-.8, 9.5, 13.0), k3); l.lerp(V(-.8, -1.4, -.4), k3); p.x += Math.sin(t * .3) * .5 * k3;
    return [p, l];
  },
});

// ===== 5. FIVE CHECKS
const CHECKS = [['Consistent', 'one definition across every system', 'consistent'], ['Traceable', 'who changed what, and when', 'traceable'],
  ['Reliable', 'alert when a lab feed stops', 'reliable'], ['Governed', 'patient data tagged, rules applied', 'governed'], ['Accountable', 'an owner and approver for every dataset', 'accountable']];
const checks = defSet({
  t0: S('checks') - .25, t1: S('arch') - .25,
  html: `<div id="c_h" class="abs" style="left:760px;top:130px;font-size:52px;font-weight:700;letter-spacing:-1px;opacity:0">Every answer passes five checks</div>
   ${CHECKS.map((c, i) => `<div id="c_r${i}" class="abs glass row" style="left:760px;top:${240 + i * 118}px;width:1010px;height:96px;border-radius:48px;gap:24px;padding:0 26px;box-sizing:border-box;opacity:0">
     <div id="c_b${i}" style="width:56px;height:56px;border-radius:50%;background:rgba(255,255,255,.1);display:flex;align-items:center;justify-content:center;flex:none">${icon('check', '#fff', 32, 3)}</div>
     <div style="font-size:38px;font-weight:800">${c[0]}</div><div class="sub" style="font-size:27px">${c[1]}</div></div>`).join('')}`,
  build(g) {
    const s = new THREE.Group();
    this.ring = new THREE.Mesh(new THREE.TorusGeometry(2.4, .07, 16, 160), glass(0x8fb8ff, .55)); s.add(this.ring); rimGlow(this.ring, 0x9fc4ff, .3, 1.15);
    this.core = new THREE.Mesh(new THREE.IcosahedronGeometry(1.0, 2), solid(0x2a5bd8, { metalness: .6, roughness: .2, emissive: 0x16306f, emissiveIntensity: .8, flatShading: true }));
    s.add(this.core); s.add(glow(0x3d7bff, 6, .45));
    this.orbs = CHECKS.map((c, i) => {
      const a = Math.PI / 2 - i * Math.PI * 2 / 5;
      const o = new THREE.Mesh(new THREE.SphereGeometry(.36, 32, 20), solid(0x55627e, { metalness: .4, roughness: .25, emissive: 0x34ce78, emissiveIntensity: 0 }));
      o.position.set(Math.cos(a) * 2.4, Math.sin(a) * 2.4, 0); const gl = glow(C.green, 2.2, 0); o.add(gl); o.userData.gl = gl; s.add(o); return o;
    });
    s.position.set(-4.9, -.1, 0); this.seal = s; g.add(s);
  },
  update(t) {
    const t0 = S('checks');
    st('c_h', prog(t, t0 - .2, .5), `translateY(${(1 - prog(t, t0 - .2, .5)) * 20}px)`);
    const k0 = eout((t - t0 + .3) / .9);
    this.seal.scale.setScalar(Math.max(.001, k0)); this.seal.rotation.set(Math.sin(t * .5) * .25, Math.sin(t * .4) * .35, t * .15);
    this.core.rotation.set(t * .4, t * .6, 0);
    let lit = 0;
    CHECKS.forEach((c, i) => {
      const ts = wt('checks', c[2]) - .15, k = prog(t, ts, .45);
      st('c_r' + i, Math.max(.0, k), `translateX(${(1 - k) * 60}px)`);
      const on = clamp((t - ts) / .3);
      q('c_b' + i).style.background = on > .5 ? 'var(--green)' : 'rgba(255,255,255,.1)';
      q('c_b' + i).style.transform = `scale(${on > 0 ? back(on) : 1})`;
      q('c_r' + i).style.borderColor = on > .5 ? 'rgba(52,206,120,.6)' : '';
      const o = this.orbs[i]; o.material.emissiveIntensity = on * 1.6; o.material.color.set(on > .5 ? 0x34ce78 : 0x55627e);
      o.userData.gl.material.opacity = on * .7; o.scale.setScalar(1 + .25 * Math.sin(clamp(on) * Math.PI)); lit += on;
    });
    this.core.material.emissive.lerpColors(new THREE.Color(0x16306f), new THREE.Color(0x1f8a52), lit / 5);
  },
  cam(t) { return [V(Math.sin(t * .3) * .5, .2, 16), V(0, 0, 0)]; },
});

// ===== 6. ARCHITECTURE: your systems and ours, one governance layer
const CUST = ['EHR', 'Lab', 'Imaging', 'Billing', 'Clinical trial systems', 'Cloud data platforms'];
const SOLIX = ['Enterprise Archiving', 'Enterprise Content Services', 'Solix EAI'];
const CAPS = ['Catalog', 'Metadata & quality', 'Knowledge graph (Preview)', 'Privacy & security'];
const arch = defSet({
  t0: S('arch') - .25, t1: S('decades') - .25,
  html: `${CUST.map((n, i) => `<div id="a_c${i}" class="abs label" style="font-size:${n.length > 10 ? 22 : 28}px;font-weight:700;width:${n.length > 10 ? 180 : 160}px;white-space:normal;line-height:1.15">${n}</div>`).join('')}
   ${SOLIX.map((n, i) => `<div id="a_s${i}" class="abs label" style="font-size:24px;font-weight:700;color:#ffd6d9">${n}</div>`).join('')}
   ${CAPS.map((n, i) => `<div id="a_k${i}" class="abs label" style="font-size:22px;font-weight:600;color:#ffe1e3">${n}</div>`).join('')}
   <div id="a_edg" class="abs label" style="font-size:34px;font-weight:800;letter-spacing:1px">Solix EDG</div>
   <div id="a_g0" class="abs kicker" style="opacity:0">Your systems</div><div id="a_g1" class="abs kicker" style="opacity:0;color:#ff9aa1">Solix</div>
   ${superEl('a_sup', 'Your systems and ours, one governance layer', 120, 44)}`,
  build(g) {
    this.base = edgPlatform(15, 7.4, .5); this.base.position.y = -1.7; g.add(this.base);
    this.cust = CUST.map((n, i) => { const b = rbox(2.05, 1.05, 1.5, .16, glass(0x1f4bb0, .82)); rimGlow(b, 0x8fb8ff, .4); b.position.set(-6.0 + i * 2.4, .45, 2.0); g.add(b); return b; });
    this.sol = SOLIX.map((n, i) => { const b = rbox(3.6, .9, 1.4, .16, glass(0xc8283a, .6)); rimGlow(b, 0xff6b78, .4); b.position.set(-4.4 + i * 4.4, .65, -2.3); g.add(b); return b; });
    this.beams = [...this.cust, ...this.sol].map(b => { const m = new THREE.Mesh(new THREE.CylinderGeometry(.06, .06, 1, 16), emis(0xff3a4a, 3)); m.add(glow(0xff3a4a, 1, .6)); g.add(m); m.userData.to = b; return m; });
  },
  update(t) {
    const t0 = S('arch');
    const kb = einout((t - t0 - .2) / 1.0);
    this.base.scale.x = Math.max(.001, kb); this.base.position.x = -7.5 * (1 - kb); setA(this.base, clamp(kb * 3));
    redL.intensity = kb * 18;
    pin('a_edg', V(-6.0, -1.7, 3.75), ease((kb - .5) / .5));
    CAPS.forEach((c, i) => pin('a_k' + i, V(-2.9 + i * 3.35, -1.7, 3.75), ease((kb - .7 - i * .05) / .3)));
    this.cust.forEach((b, i) => { const k = back((t - t0 + .3 - i * .1) / .6); b.position.y = .45 + (1 - clamp(k)) * 3 + Math.sin(t * 1.2 + i) * .04; setA(b, clamp(k * 2)); pin('a_c' + i, b.position.clone().add(V(0, 0, .76)), clamp(k * 2)); });
    this.sol.forEach((b, i) => { const k = back((t - t0 + .0 - i * .12) / .6); b.position.y = .65 + (1 - clamp(k)) * 3 + Math.sin(t * 1.1 + i) * .04; setA(b, clamp(k * 2)); pin('a_s' + i, b.position.clone().add(V(0, .1, .72)), clamp(k * 2)); });
    const lk = einout((t - t0 - 1.0) / .8);
    this.beams.forEach((m, i) => {
      const to = m.userData.to.position, y0 = -1.45, y1 = to.y - .45, h = (y1 - y0) * lk;
      m.scale.y = Math.max(.001, h); m.position.set(to.x + (i >= 6 ? 0 : 0), y0 + h / 2, to.z); setA(m, lk > 0 ? 1 : 0);
    });
    pin('a_g0', V(-6.0, 1.45, 2.0), prog(t, t0, .5), 'translateY(-18px)');
    pin('a_g1', V(-4.4, 1.6, -2.3), prog(t, t0 + .3, .5), 'translateY(-14px)');
    st('a_sup', prog(t, t0 + 1.6, .5));
  },
  cam(t) { const t0 = S('arch'); const a = lerp(-.22, .1, einout((t - t0 + .3) / 4.6)); const r = 19.5;
    return [V(Math.sin(a) * r, 9.6, Math.cos(a) * r), V(0, -.9, 0)]; },
});

// ===== 7. DECADES → CONTEXT (collapses into the Solix wordmark)
const STEPS = ['Records', 'Archives', 'Data platforms', 'AI'];
const decades = defSet({
  t0: S('decades') - .25, t1: S('tag1') - .25,
  html: `<div id="y_h" class="super" style="top:120px;font-size:56px;font-weight:700;opacity:0">From records to AI</div>
   ${STEPS.map((n, i) => `<div id="y_n${i}" class="abs label" style="font-size:32px">${n}</div>`).join('')}
   ${superEl('y_sup', 'Two decades governing enterprise records', 835, 44)}
   <div id="y_wm" class="abs" style="left:0;top:430px;width:1920px;text-align:center;opacity:0;font-weight:800;font-size:170px;letter-spacing:13px">SOLIX<span style="color:var(--red)">.</span></div>`,
  build(g) {
    this.peds = STEPS.map((n, i) => {
      const p = new THREE.Group();
      const ped = new THREE.Mesh(new THREE.CylinderGeometry(1.05, 1.15, .32, 64), solid(0x1d3566, { metalness: .6, roughness: .25 })); rimGlow(ped, 0x7fb0ff, .3, 1.03); p.add(ped);
      const ob = new THREE.Group(); ob.position.y = 1.0; ob.scale.setScalar(1.35);
      if (i === 0) [0, 1, 2].forEach(k => { const s = rbox(1.3, .12, .95, .04, solid(k === 2 ? 0x3d7bff : 0x24407a)); s.position.y = -.3 + k * .2; s.rotation.y = k * .15; ob.add(s); });
      if (i === 1) { const bx = rbox(1.3, .85, 1.0, .1, glass(0x6f9dff, .6)); bx.position.y = -.1; ob.add(bx); const lid = rbox(1.45, .2, 1.12, .06, solid(0x3d7bff)); lid.position.y = .42; ob.add(lid); }
      if (i === 2) [0, 1, 2].forEach(k => { const c = new THREE.Mesh(new THREE.CylinderGeometry(.6, .6, .3, 48), solid(k === 1 ? 0x3d7bff : 0x2a4f9a, { emissive: 0x0f2a66, emissiveIntensity: .6 })); c.position.y = -.35 + k * .36; ob.add(c); });
      if (i === 3) { const ic = new THREE.Mesh(new THREE.IcosahedronGeometry(.62, 1), emis(C.red, 1.4, { flatShading: true })); ob.add(ic); ob.add(glow(C.red, 3.5, .6)); this.aiIco = ic; }
      p.add(ob); p.userData.ob = ob;
      p.position.set(-5.7 + i * 3.8, -1.1, 0); g.add(p); return p;
    });
    this.links = [0, 1, 2].map(i => { const m = new THREE.Mesh(new THREE.CylinderGeometry(.05, .05, 1, 12), emis(0x5f9dff, 2.4)); m.rotation.z = Math.PI / 2; m.position.y = -1.1; g.add(m); return m; });
    this.strip = edgPlatform(15, 2.6, .24); this.strip.position.y = -1.55; g.add(this.strip);
    this.flash = glow(0xffffff, 1, 0); g.add(this.flash);
  },
  update(t) {
    const t0 = S('decades'), tc = S('context');
    const col = einout((t - tc + .1) / 1.2);
    st('y_h', prog(t, t0 - .2, .5) * (1 - ease((t - tc + .2) / .4)));
    const ks = einout((t - t0 - .1) / .9); this.strip.scale.x = Math.max(.001, ks); this.strip.position.x = -7.5 * (1 - ks);
    setA(this.strip, clamp(ks * 3) * (1 - col)); redL.intensity = ks * 14 * (1 - col);
    this.peds.forEach((p, i) => {
      const k = back((t - t0 + .1 - i * .5) / .6);
      const home = V(-5.7 + i * 3.8, -1.1 + (1 - clamp(k)) * -3, 0);
      p.position.copy(home.lerp(V(0, 0, 0), col)); p.scale.setScalar(Math.max(.001, lerp(1, .05, col)));
      p.userData.ob.rotation.y = t * .6 + i; p.userData.ob.position.y = 1.0 + Math.sin(t * 1.5 + i) * .08;
      setA(p, clamp(k * 2) * (1 - ease((col - .6) / .4)));
      pin('y_n' + i, V(-5.7 + i * 3.8, -1.95, 1.6), clamp(k * 2) * (1 - ease((t - tc + .3) / .4)));
    });
    this.links.forEach((m, i) => { const k = einout((t - t0 + .1 - i * .5 - .35) / .5); const x0 = -5.7 + i * 3.8 + 1.15; m.scale.y = Math.max(.001, 1.5 * k); m.position.x = x0 + 1.5 * k / 2; setA(m, k * (1 - col)); });
    st('y_sup', prog(t, t0 + 1.7, .5) * (1 - ease((t - tc + .2) / .4)));
    const fl = Math.sin(clamp((t - tc - .55) / .9) * Math.PI);
    this.flash.scale.set(2 + fl * 14, 2 + fl * 14, 1); this.flash.material.opacity = fl * .9;
    const kw = eout((t - tc - .75) / .8); st('y_wm', kw, `scale(${lerp(.6, 1, kw)})`);
  },
  cam(t) { const t0 = S('decades'), tc = S('context'); const p = V(-3.5, 2.6, 15.5).lerp(V(2.5, 1.8, 15), einout((t - t0) / 5)); p.lerp(V(0, 0, 14), einout((t - tc) / 1)); return [p, V(0, -.3, 0).lerp(V(0, 0, 0), einout((t - tc) / 1))]; },
});

// ===== 8. END CARD
const endc = defSet({
  t0: S('tag1') - .25, t1: TOTAL + 2,
  html: `<div class="abs" style="left:0;top:300px;width:1920px;display:flex;justify-content:center;align-items:baseline;gap:28px">
     <div id="e_wm" style="font-weight:800;font-size:150px;letter-spacing:12px">SOLIX</div><div id="e_edg" style="font-weight:800;font-size:150px;color:var(--red);opacity:0;letter-spacing:4px">EDG</div></div>
   <div id="e_tag" class="super" style="top:520px;font-size:54px;font-weight:600;opacity:0">Governed context for every answer</div>
   <div id="e_ev" class="abs glass" style="left:450px;top:680px;width:600px;height:130px;opacity:0;box-sizing:border-box;padding:24px 36px">
     <div style="font-size:38px;font-weight:800;letter-spacing:1px">EMPOWER ’26</div><div class="sub" style="font-size:24px;margin-top:6px">Pune · Healthcare &amp; Life Sciences</div></div>
   <div id="e_qr" class="abs row" style="left:1110px;top:650px;gap:30px;opacity:0">
     <div style="width:190px;height:190px;border-radius:18px;background:#fff;display:flex;flex-direction:column;align-items:center;justify-content:center;color:#0a1428">
       <div style="font-size:52px;font-weight:800">QR</div><div style="font-size:17px;color:#556">placeholder</div></div>
     <div style="font-size:40px;font-weight:700">Book a demo</div></div>`,
  build(g) {
    this.rings = [0, 1, 2].map(k => { const r = new THREE.Mesh(new THREE.TorusGeometry(6.4 + k * .45, .03 + k * .01, 16, 240), k === 1 ? emis(C.red, 1.6, { transparent: true, opacity: .8 }) : glass(0x8fb8ff, .45)); g.add(r); return r; });
    const gl = glow(C.red, 12, .35); gl.position.z = -2; g.add(gl);
  },
  update(t) {
    const t1 = S('tag1'), t2 = S('tag2');
    const k = prog(t, t1 - .3, .7); st('e_wm', k, `translateY(${(1 - k) * 30}px)`);
    const ke = prog(t, t1 + .2, .5); st('e_edg', ke, `scale(${lerp(1.3, 1, eout(ke))})`);
    const kt = prog(t, t2 - .1, .6); st('e_tag', kt, `translateY(${(1 - kt) * 20}px)`);
    const kv = prog(t, t2 + .7, .6); st('e_ev', kv, `translateY(${(1 - kv) * 30}px)`); st('e_qr', kv, `translateY(${(1 - kv) * 30}px)`);
    this.rings.forEach((r, i) => { r.rotation.set(Math.sin(t * .4 + i) * .14, Math.sin(t * .3 + i * 2) * .14, t * (.1 + i * .05)); setA(r, prog(t, t1 - .2 + i * .15, .8)); r.position.set(0, .2, -3); });
  },
  cam(t) { return [V(0, .2, 16), V(0, 0, 0)]; },
});

// ------------------------------------------------------------------ frame
const XF = .32;
function moodCool(t) {
  const segs = [[S('hc1') - .3, S('hc3') - .2], [S('ph1') - .3, S('ph3') - .2]];
  let m = 0; for (const [a, b] of segs) m = Math.max(m, ease((t - a) / .8) * (1 - ease((t - b) / .8))); return m;
}
window.renderAt = (t) => {
  redL.intensity = 0;
  let best = null, bestA = -1;
  for (const s of SETS) {
    const a = clamp(Math.min(s.t0 <= 0 ? 1 : ease((t - s.t0) / XF), s.t1 > TOTAL ? 1 : 1 - ease((t - (s.t1 - XF)) / XF)));
    const on = t >= s.t0 - .01 && t <= s.t1 + .01 && a > 0.001;
    s.dom.style.opacity = on ? a : 0; s.group.visible = on;
    s._on = on; s._a = a;
    if (on && a > bestA) { bestA = a; best = s; }
  }
  if (best) { const [p, l] = best.cam(t); camera.position.copy(p); camera.lookAt(l); camera.updateMatrixWorld(true); }
  for (const s of SETS) if (s._on) { s.update(t); scene.updateMatrixWorld(true); s.update(t); applyAlpha(s.group, s._a); }
  q('bgcool').style.opacity = moodCool(t);
  q('glow').style.opacity = clamp(redL.intensity / 16);
  q('fade').style.opacity = 1 - Math.min(ease(t / .5), 1 - ease((t - (TOTAL - .6)) / .6));
  renderer.render(scene, camera);
};
await document.fonts.ready;
window.renderAt(0.01);
window.READY = true;
