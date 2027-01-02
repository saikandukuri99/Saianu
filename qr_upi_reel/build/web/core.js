// Core systems: seeded PRNG, procedural PBR textures, wet-ground planar reflection material, rain, volumetric cones,
// GPU particles, emissive flicker, HDR bloom + sub-frame motion blur + film grade. Everything is a pure function of t.
import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';

// ------------------------------------------------------------------ determinism helpers
export function rng(seed) {
  let a = seed >>> 0;
  return () => {
    a |= 0; a = (a + 0x6D2B79F5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
export const hash = (n) => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const smooth = (x) => { x = clamp(x); return x * x * (3 - 2 * x); };
export const prog = (t, a, b) => (b > a ? clamp((t - a) / (b - a)) : (t >= a ? 1 : 0));
export const ease = (t, a, b) => smooth(prog(t, a, b));
export const lerp = (a, b, k) => a + (b - a) * k;
export const backOut = (x) => { x = clamp(x); const c = 1.7; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2; };

/** realistic switch-on: dark until tOn, ~1 s of random stutter, then steady with a faint mains hum */
export function flicker(t, tOn, seed = 0, dur = 1.0) {
  if (t < tOn) return 0;
  const u = t - tOn;
  if (u < dur) {
    const h = hash(Math.floor(u * 22) + seed * 13.1);
    const k = u / dur;
    return h < 0.35 + 0.55 * k ? (0.5 + 0.5 * h) * (0.4 + 0.6 * k) : 0.03;
  }
  return 0.96 + 0.04 * Math.sin(t * 100 * Math.PI * 0.5 + seed) * hash(Math.floor(t * 7) + seed);
}

// ------------------------------------------------------------------ procedural textures
function canvas(w, h = w) { const c = document.createElement('canvas'); c.width = w; c.height = h; return c; }

function valueNoise(size, seed, octaves = 5, base = 4) {
  const r = rng(seed);
  const out = new Float32Array(size * size);
  let amp = 1, tot = 0;
  for (let o = 0; o < octaves; o++) {
    const g = base << o;
    const grid = new Float32Array((g + 1) * (g + 1));
    for (let i = 0; i < grid.length; i++) grid[i] = r();
    for (let x = 0; x <= g; x++) grid[g * (g + 1) + x] = grid[x];
    for (let y = 0; y <= g; y++) grid[y * (g + 1) + g] = grid[y * (g + 1)];
    for (let y = 0; y < size; y++) {
      const fy = (y / size) * g, iy = Math.floor(fy), ty = smooth(fy - iy);
      for (let x = 0; x < size; x++) {
        const fx = (x / size) * g, ix = Math.floor(fx), tx = smooth(fx - ix);
        const a = grid[iy * (g + 1) + ix], b = grid[iy * (g + 1) + ix + 1];
        const c = grid[(iy + 1) * (g + 1) + ix], d = grid[(iy + 1) * (g + 1) + ix + 1];
        out[y * size + x] += amp * lerp(lerp(a, b, tx), lerp(c, d, tx), ty);
      }
    }
    tot += amp; amp *= 0.5;
  }
  for (let i = 0; i < out.length; i++) out[i] /= tot;
  return out;
}

function heightToNormal(h, size, strength) {
  const c = canvas(size), g = c.getContext('2d'), im = g.createImageData(size, size);
  for (let y = 0; y < size; y++) for (let x = 0; x < size; x++) {
    const l = h[y * size + ((x - 1 + size) % size)], r = h[y * size + ((x + 1) % size)];
    const u = h[((y - 1 + size) % size) * size + x], d = h[((y + 1) % size) * size + x];
    let nx = (l - r) * strength, ny = (u - d) * strength, nz = 1;
    const k = 1 / Math.hypot(nx, ny, nz);
    const i = (y * size + x) * 4;
    im.data[i] = (nx * k * 0.5 + 0.5) * 255; im.data[i + 1] = (ny * k * 0.5 + 0.5) * 255;
    im.data[i + 2] = (nz * k * 0.5 + 0.5) * 255; im.data[i + 3] = 255;
  }
  g.putImageData(im, 0, 0);
  return c;
}

function toTex(c, srgb, rep = 1) {
  const t = new THREE.CanvasTexture(c);
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.repeat.set(rep, rep);
  t.anisotropy = 4;
  if (srgb) t.colorSpace = THREE.SRGBColorSpace;
  return t;
}

/** generic PBR set: albedo from palette+noise, roughness, normal; `detail(g, size, r)` can paint cracks, grain, scratches */
export function pbrSet({ size = 512, seed = 1, c1, c2, rough = [0.6, 0.9], normal = 3, octaves = 6, base = 4, detail, heightFrom, rep = 1 }) {
  const n = valueNoise(size, seed, octaves, base);
  const col = canvas(size), g = col.getContext('2d'), im = g.createImageData(size, size);
  const rc = canvas(size), gr = rc.getContext('2d'), imr = gr.createImageData(size, size);
  for (let i = 0; i < n.length; i++) {
    const v = n[i];
    im.data[i * 4] = lerp(c1[0], c2[0], v); im.data[i * 4 + 1] = lerp(c1[1], c2[1], v);
    im.data[i * 4 + 2] = lerp(c1[2], c2[2], v); im.data[i * 4 + 3] = 255;
    const rr = lerp(rough[0], rough[1], n[(i * 7) % n.length]) * 255;
    imr.data[i * 4] = imr.data[i * 4 + 1] = imr.data[i * 4 + 2] = rr; imr.data[i * 4 + 3] = 255;
  }
  g.putImageData(im, 0, 0); gr.putImageData(imr, 0, 0);
  const hc = canvas(size), gh = hc.getContext('2d');
  const imh = gh.createImageData(size, size);
  for (let i = 0; i < n.length; i++) { const v = n[i] * 255; imh.data[i * 4] = imh.data[i * 4 + 1] = imh.data[i * 4 + 2] = v; imh.data[i * 4 + 3] = 255; }
  gh.putImageData(imh, 0, 0);
  if (detail) detail({ g, gr, gh, size, r: rng(seed + 99) });
  // height from the (possibly painted) height canvas
  const hd = gh.getImageData(0, 0, size, size).data;
  const h = new Float32Array(size * size);
  for (let i = 0; i < h.length; i++) h[i] = hd[i * 4] / 255;
  return {
    map: toTex(col, true, rep), roughnessMap: toTex(rc, false, rep),
    normalMap: toTex(heightToNormal(h, size, normal), false, rep),
  };
}

export const TEX = {};
export function buildTextures() {
  TEX.asphalt = pbrSet({
    size: 1024, seed: 11, c1: [28, 28, 30], c2: [78, 76, 74], rough: [0.75, 0.98], normal: 6, octaves: 7, base: 8, rep: 8,
    detail: ({ g, gr, gh, size, r }) => {
      // aggregate speckles
      for (let i = 0; i < 9000; i++) {
        const x = r() * size, y = r() * size, s = r() * 1.8 + 0.4, v = 60 + r() * 90;
        g.fillStyle = `rgb(${v},${v},${v - 4})`; g.fillRect(x, y, s, s);
        gh.fillStyle = `rgba(255,255,255,0.5)`; gh.fillRect(x, y, s, s);
      }
      // cracks: random walks, dark in albedo & deep in height
      for (let c = 0; c < 14; c++) {
        let x = r() * size, y = r() * size, a = r() * 6.28;
        g.strokeStyle = 'rgba(8,8,8,0.85)'; gh.strokeStyle = 'rgba(0,0,0,0.9)'; gr.strokeStyle = 'rgba(255,255,255,0.6)';
        g.lineWidth = gh.lineWidth = gr.lineWidth = 1 + r() * 1.6;
        g.beginPath(); gh.beginPath(); gr.beginPath(); g.moveTo(x, y); gh.moveTo(x, y); gr.moveTo(x, y);
        for (let s = 0; s < 60; s++) { a += (r() - 0.5) * 0.9; x += Math.cos(a) * 5; y += Math.sin(a) * 5; g.lineTo(x, y); gh.lineTo(x, y); gr.lineTo(x, y); }
        g.stroke(); gh.stroke(); gr.stroke();
      }
      // oil stains
      for (let i = 0; i < 10; i++) {
        const x = r() * size, y = r() * size, rad = 20 + r() * 60;
        const gg = g.createRadialGradient(x, y, 0, x, y, rad);
        gg.addColorStop(0, 'rgba(10,10,14,0.55)'); gg.addColorStop(1, 'rgba(10,10,14,0)');
        g.fillStyle = gg; g.fillRect(x - rad, y - rad, rad * 2, rad * 2);
      }
    },
  });
  TEX.plaster = pbrSet({
    size: 512, seed: 21, c1: [150, 140, 128], c2: [225, 218, 200], rough: [0.8, 1.0], normal: 4, base: 4, rep: 2,
    detail: ({ g, gh, size, r }) => {
      for (let i = 0; i < 40; i++) { // rain stains running down
        const x = r() * size, w = 4 + r() * 18, h = 60 + r() * 240;
        const gg = g.createLinearGradient(0, 0, 0, h);
        gg.addColorStop(0, 'rgba(70,65,55,0.35)'); gg.addColorStop(1, 'rgba(70,65,55,0)');
        g.fillStyle = gg; g.fillRect(x, r() * size * 0.3, w, h);
      }
      for (let i = 0; i < 25; i++) { // chipped patches
        const x = r() * size, y = r() * size, s = 6 + r() * 22;
        g.fillStyle = 'rgba(120,100,85,0.6)'; g.beginPath(); g.ellipse(x, y, s, s * 0.6, r() * 3, 0, 6.28); g.fill();
        gh.fillStyle = 'rgba(0,0,0,0.5)'; gh.beginPath(); gh.ellipse(x, y, s, s * 0.6, 0, 0, 6.28); gh.fill();
      }
    },
  });
  TEX.wood = pbrSet({
    size: 512, seed: 31, c1: [70, 42, 24], c2: [140, 92, 54], rough: [0.45, 0.75], normal: 2.5, octaves: 4, base: 2,
    detail: ({ g, gh, size, r }) => {
      for (let i = 0; i < 160; i++) { // grain lines
        const y = r() * size; g.strokeStyle = `rgba(40,22,10,${0.15 + r() * 0.3})`; gh.strokeStyle = 'rgba(0,0,0,0.25)';
        g.lineWidth = gh.lineWidth = 0.6 + r() * 2;
        g.beginPath(); gh.beginPath(); g.moveTo(0, y); gh.moveTo(0, y);
        for (let x = 0; x <= size; x += 16) { const yy = y + Math.sin(x * 0.02 + i) * 3; g.lineTo(x, yy); gh.lineTo(x, yy); }
        g.stroke(); gh.stroke();
      }
      for (let i = 0; i < 30; i++) { g.fillStyle = 'rgba(30,20,12,0.25)'; g.fillRect(r() * size, r() * size, 20 + r() * 50, 2 + r() * 4); } // cup rings/smudges
    },
  });
  TEX.brushed = pbrSet({
    size: 512, seed: 41, c1: [150, 150, 152], c2: [205, 205, 210], rough: [0.18, 0.36], normal: 1.2, octaves: 3, base: 2,
    detail: ({ g, gr, gh, size, r }) => {
      for (let i = 0; i < 1500; i++) { // brushing streaks
        const y = r() * size, a = 0.05 + r() * 0.12, l = 40 + r() * 300, x = r() * size;
        g.fillStyle = `rgba(255,255,255,${a})`; g.fillRect(x, y, l, 0.7);
        gr.fillStyle = `rgba(${r() < 0.5 ? 0 : 255},0,0,${a})`; gr.fillRect(x, y, l, 0.7);
        gh.fillStyle = `rgba(255,255,255,${a})`; gh.fillRect(x, y, l, 0.7);
      }
      for (let i = 0; i < 18; i++) { // fingerprints / smudges raise roughness
        const x = r() * size, y = r() * size, rad = 10 + r() * 25;
        const gg = gr.createRadialGradient(x, y, 0, x, y, rad);
        gg.addColorStop(0, 'rgba(255,255,255,0.5)'); gg.addColorStop(1, 'rgba(255,255,255,0)');
        gr.fillStyle = gg; gr.fillRect(x - rad, y - rad, rad * 2, rad * 2);
      }
    },
  });
  TEX.paintRed = pbrSet({
    size: 512, seed: 51, c1: [120, 14, 12], c2: [175, 28, 20], rough: [0.35, 0.6], normal: 2, octaves: 5, base: 3,
    detail: ({ g, gr, gh, size, r }) => {
      for (let i = 0; i < 90; i++) { // scratches showing bare steel
        const x = r() * size, y = r() * size, a = r() * 6.28, l = 2 + r() * 14;
        g.strokeStyle = 'rgba(110,80,75,0.55)'; gr.strokeStyle = 'rgba(80,80,80,0.9)'; gh.strokeStyle = 'rgba(0,0,0,0.7)';
        g.lineWidth = gr.lineWidth = gh.lineWidth = 0.6 + r();
        for (const c of [g, gr, gh]) { c.beginPath(); c.moveTo(x, y); c.lineTo(x + Math.cos(a) * l, y + Math.sin(a) * l); c.stroke(); }
      }
      for (let i = 0; i < 20; i++) { // rust/grime near bottom
        const x = r() * size, y = size * (0.75 + r() * 0.25), rad = 10 + r() * 40;
        const gg = g.createRadialGradient(x, y, 0, x, y, rad);
        gg.addColorStop(0, 'rgba(70,35,15,0.6)'); gg.addColorStop(1, 'rgba(70,35,15,0)');
        g.fillStyle = gg; g.fillRect(x - rad, y - rad, rad * 2, rad * 2);
      }
    },
  });
  TEX.fabric = pbrSet({
    size: 256, seed: 61, c1: [40, 90, 120], c2: [70, 140, 170], rough: [0.85, 1], normal: 3, octaves: 3, base: 8, rep: 3,
    detail: ({ g, gh, size }) => {
      for (let i = 0; i < size; i += 3) { g.fillStyle = 'rgba(0,0,0,0.08)'; g.fillRect(i, 0, 1, size); g.fillRect(0, i, size, 1); gh.fillStyle = 'rgba(0,0,0,0.3)'; gh.fillRect(i, 0, 1, size); gh.fillRect(0, i, size, 1); }
    },
  });
}

// ------------------------------------------------------------------ text to texture (English/Telugu via Chromium shaping)
export function textTexture(lines, { w = 1024, h = 256, bg = null, fg = '#fff', font = '600 90px "Noto Sans Telugu", sans-serif', align = 'center', pad = 30, glow = null, border = null, radius = 30 } = {}) {
  const c = canvas(w, h), g = c.getContext('2d');
  if (bg) { g.fillStyle = bg; roundRect(g, 0, 0, w, h, radius); g.fill(); }
  if (border) { g.strokeStyle = border; g.lineWidth = 8; roundRect(g, 4, 4, w - 8, h - 8, radius); g.stroke(); }
  g.textAlign = align; g.textBaseline = 'middle';
  const arr = Array.isArray(lines) ? lines : [lines];
  arr.forEach((ln, i) => {
    const o = typeof ln === 'string' ? { t: ln } : ln;
    g.font = o.font || font; g.fillStyle = o.fg || fg;
    if (glow) { g.shadowColor = glow; g.shadowBlur = 30; }
    const x = align === 'center' ? w / 2 : align === 'left' ? pad : w - pad;
    g.fillText(o.t, x, (h / (arr.length + 0)) * (i + 0.5));
  });
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4;
  return t;
}
export function roundRect(g, x, y, w, h, r) { g.beginPath(); g.moveTo(x + r, y); g.arcTo(x + w, y, x + w, y + h, r); g.arcTo(x + w, y + h, x, y + h, r); g.arcTo(x, y + h, x, y, r); g.arcTo(x, y, x + w, y, r); g.closePath(); }

// ------------------------------------------------------------------ image-based lighting: procedural dusk/night sky into PMREM
export function skyEnv(renderer, { top = [0.05, 0.08, 0.14], horizon = [0.55, 0.35, 0.28], ground = [0.03, 0.03, 0.035], sun = [0.9, 0.5, 0.3], sunDir = [0.3, 0.08, -1], clouds = 0.7 } = {}) {
  const s = new THREE.Scene();
  const m = new THREE.ShaderMaterial({
    side: THREE.BackSide, depthWrite: false,
    uniforms: { top: { value: new THREE.Color(...top) }, hor: { value: new THREE.Color(...horizon) }, gnd: { value: new THREE.Color(...ground) }, sunC: { value: new THREE.Color(...sun) }, sunD: { value: new THREE.Vector3(...sunDir).normalize() }, cl: { value: clouds } },
    vertexShader: 'varying vec3 vD; void main(){ vD = normalize(position); gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.0);}',
    fragmentShader: `varying vec3 vD; uniform vec3 top,hor,gnd,sunC,sunD; uniform float cl;
      float h(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
      float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+1.),f.x),f.y);}
      float fbm(vec2 p){float a=.5,s=0.;for(int i=0;i<5;i++){s+=a*n(p);p*=2.1;a*=.5;}return s;}
      void main(){ vec3 d=normalize(vD); float y=d.y;
        vec3 c = y>0. ? mix(hor, top, pow(clamp(y,0.,1.),0.55)) : mix(hor*0.6, gnd, clamp(-y*4.,0.,1.));
        float sd = max(dot(d,sunD),0.); c += sunC*pow(sd,6.)*0.6 + sunC*pow(sd,200.)*3.;
        if(y>0.){ float f=fbm(d.xz/(y+.15)*2.); c = mix(c, c*0.55+hor*0.15, smoothstep(.45,.8,f)*cl); }
        gl_FragColor=vec4(c,1.); }`,
  });
  s.add(new THREE.Mesh(new THREE.SphereGeometry(50, 48, 24), m));
  const pm = new THREE.PMREMGenerator(renderer);
  const rt = pm.fromScene(s, 0.02);
  pm.dispose();
  return { env: rt.texture, skyScene: s, skyMat: m };
}

// ------------------------------------------------------------------ wet ground with planar reflection, puddles and rain ripples
export function wetGroundMaterial(set, opts = {}) {
  const mat = new THREE.MeshStandardMaterial({ map: set.map, roughnessMap: set.roughnessMap, normalMap: set.normalMap, roughness: 1, metalness: 0, normalScale: new THREE.Vector2(0.8, 0.8) });
  const U = {
    uTime: { value: 0 }, uRefl: { value: null }, uTexM: { value: new THREE.Matrix4() }, uWet: { value: opts.wet ?? 1 },
    uPuddle: { value: opts.puddle ?? 0.18 }, uRipple: { value: 0 }, uReflStr: { value: opts.reflStr ?? 1 },
  };
  mat.userData.U = U;
  mat.onBeforeCompile = (sh) => {
    Object.assign(sh.uniforms, U);
    sh.vertexShader = 'varying vec3 vWP;\n' + sh.vertexShader.replace('#include <project_vertex>', '#include <project_vertex>\n vWP = (modelMatrix*vec4(transformed,1.0)).xyz;');
    sh.fragmentShader = `varying vec3 vWP; uniform float uTime,uWet,uPuddle,uRipple,uReflStr; uniform sampler2D uRefl; uniform mat4 uTexM;
      float gh(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
      float gn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(gh(i),gh(i+vec2(1,0)),f.x),mix(gh(i+vec2(0,1)),gh(i+1.),f.x),f.y);}
      float puddleMask(vec2 p){ float n = gn(p*0.35)*0.6+gn(p*1.1)*0.3+gn(p*3.)*0.1; return smoothstep(0.62-uPuddle, 0.7-uPuddle, n); }
      // expanding ripple rings from raindrops: each 0.45 m cell gets a drop at a random phase
      vec2 ripples(vec2 p){ vec2 g = vec2(0.); float cs = 0.45;
        vec2 cell = floor(p/cs);
        for(int j=-1;j<=1;j++) for(int i=-1;i<=1;i++){ vec2 c = cell+vec2(i,j);
          for(int k=0;k<2;k++){ float hk = gh(c+float(k)*17.3);
            vec2 ctr = (c + vec2(gh(c+3.1+float(k)), gh(c+7.7+float(k))))*cs;
            float per = 0.9 + hk*0.6; float ph = fract(uTime/per + hk*5.);
            vec2 d = p - ctr; float r = length(d); float rad = ph*0.32;
            float ring = sin((r-rad)*60.) * exp(-abs(r-rad)*40.) * (1.-ph);
            g += normalize(d+1e-5)*ring; } }
        return g; }
      ` + sh.fragmentShader
      .replace('#include <roughnessmap_fragment>', `#include <roughnessmap_fragment>
        float pm = puddleMask(vWP.xz) * uWet;
        roughnessFactor = mix(roughnessFactor, roughnessFactor*0.45, uWet);
        roughnessFactor = mix(roughnessFactor, 0.03, pm);
        diffuseColor.rgb *= mix(1.0, 0.55, uWet);
        diffuseColor.rgb = mix(diffuseColor.rgb, diffuseColor.rgb*0.35, pm);`)
      .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
        vec2 rp = ripples(vWP.xz) * uRipple * uWet;
        normal = normalize(normal + (viewMatrix*vec4(rp.x, 0., rp.y, 0.)).xyz*0.35);`)
      .replace('#include <opaque_fragment>', `
        vec4 ruv = uTexM * vec4(vWP,1.0);
        ruv.xy += rp * 0.035 * ruv.w;
        vec3 rc = texture2DProj(uRefl, ruv).rgb;
        vec3 V = normalize(cameraPosition - vWP);
        float fr = 0.04 + 0.96*pow(1.0 - clamp(V.y,0.,1.), 5.0);
        float amt = mix(0.18*uWet, 1.0, pm) * mix(0.35, 1.0, fr) * uReflStr;
        outgoingLight = outgoingLight*(1.0-0.5*pm) + rc*amt;
        #include <opaque_fragment>`);
  };
  return mat;
}

/** mirrored-camera planar reflection for a y=0 plane. call update(camera) before rendering the main pass. */
export class PlanarMirror {
  constructor(renderer, w, h, mats) {
    this.rt = new THREE.WebGLRenderTarget(w, h, { type: THREE.HalfFloatType });
    this.cam = new THREE.PerspectiveCamera();
    this.mats = mats;
    this.renderer = renderer;
    this.bias = new THREE.Matrix4().set(0.5, 0, 0, 0.5, 0, 0.5, 0, 0.5, 0, 0, 0.5, 0.5, 0, 0, 0, 1);
    for (const m of mats) m.userData.U.uRefl.value = this.rt.texture;
  }
  render(scene, camera, hide = []) {
    const c = this.cam;
    c.copy(camera);
    const p = camera.position, d = new THREE.Vector3();
    camera.getWorldDirection(d);
    c.position.set(p.x, -p.y, p.z);
    c.up.set(0, -1, 0);
    c.lookAt(p.x + d.x, -(p.y + d.y), p.z + d.z);
    c.updateMatrixWorld(); c.projectionMatrix.copy(camera.projectionMatrix);
    const tm = new THREE.Matrix4().multiplyMatrices(this.bias, c.projectionMatrix).multiply(c.matrixWorldInverse);
    for (const m of this.mats) m.userData.U.uTexM.value.copy(tm);
    const vis = hide.map((o) => o.visible);
    hide.forEach((o) => (o.visible = false));
    const old = this.renderer.getRenderTarget();
    this.renderer.setRenderTarget(this.rt);
    this.renderer.clear();
    this.renderer.render(scene, c);
    this.renderer.setRenderTarget(old);
    hide.forEach((o, i) => (o.visible = vis[i]));
  }
}

// ------------------------------------------------------------------ rain: wind-tilted streaks, brighter inside lamp beams
export function makeRain(n = 9000, box = [30, 14, 40], center = [0, 0, -10], seed = 5) {
  const base = new THREE.PlaneGeometry(1, 1);
  const g = new THREE.InstancedBufferGeometry();
  g.index = base.index; g.attributes.position = base.attributes.position; g.attributes.uv = base.attributes.uv;
  const r = rng(seed), a = new Float32Array(n * 4);
  for (let i = 0; i < n; i++) { a[i * 4] = r(); a[i * 4 + 1] = r(); a[i * 4 + 2] = r(); a[i * 4 + 3] = r(); }
  g.setAttribute('aR', new THREE.InstancedBufferAttribute(a, 4));
  g.instanceCount = n;
  const m = new THREE.ShaderMaterial({
    transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
    uniforms: {
      uTime: { value: 0 }, uBox: { value: new THREE.Vector3(...box) }, uC: { value: new THREE.Vector3(...center) },
      uWind: { value: new THREE.Vector2(0.18, 0.05) }, uInt: { value: 1 }, uAmb: { value: new THREE.Color(0.35, 0.42, 0.5) },
      uLamps: { value: [new THREE.Vector4(0, -99, 0, 0), new THREE.Vector4(0, -99, 0, 0), new THREE.Vector4(0, -99, 0, 0), new THREE.Vector4(0, -99, 0, 0)] },
      uLampC: { value: new THREE.Color(1.0, 0.75, 0.45) },
    },
    vertexShader: `attribute vec4 aR; uniform float uTime,uInt; uniform vec3 uBox,uC; uniform vec2 uWind; uniform vec4 uLamps[4];
      varying float vA; varying vec2 vUv; varying float vLit;
      void main(){ float speed = 9.0 + aR.w*4.0; float H = uBox.y;
        float y = H - mod(aR.z*H + uTime*speed, H);
        vec3 p = uC + vec3((aR.x-.5)*uBox.x, y, (aR.y-.5)*uBox.z);
        p.xz += uWind * (H - y) * 0.5;
        // camera-facing streak along the fall direction
        vec3 dir = normalize(vec3(uWind.x, -1.0, uWind.y));
        vec4 mv = modelViewMatrix*vec4(p,1.0);
        vec3 vd = normalize((modelViewMatrix*vec4(dir,0.0)).xyz);
        vec3 side = normalize(cross(vd, vec3(0.,0.,1.)));
        float len = 0.35 + aR.w*0.25; float wid = 0.006 + 0.004*aR.x;
        mv.xyz += vd * position.y * len + side * position.x * wid;
        vUv = uv; vA = (aR.w*0.5+0.5) * uInt * step(aR.x*0.999, uInt);
        float lit = 0.;
        for(int i=0;i<4;i++){ vec3 L = uLamps[i].xyz; float ang = uLamps[i].w; if(ang<=0.) continue;
          vec3 d = p - L; float h = -d.y; if(h>0.){ float rr = length(d.xz); float lim = h*tan(ang); lit += smoothstep(lim, lim*0.6, rr) * exp(-h*0.12); } }
        vLit = lit;
        gl_Position = projectionMatrix*mv; }`,
    fragmentShader: `uniform vec3 uAmb,uLampC; varying float vA; varying vec2 vUv; varying float vLit;
      void main(){ float a = smoothstep(0.,.3,vUv.y)*smoothstep(1.,.6,vUv.y) * (1.-abs(vUv.x-.5)*2.);
        vec3 c = uAmb*0.35 + uLampC*vLit*1.6; gl_FragColor = vec4(c*a*vA, 1.0); }`,
  });
  const mesh = new THREE.Mesh(g, m);
  mesh.frustumCulled = false;
  mesh.visible = false; mesh.onBeforeRender = () => {}; mesh.userData.off = true; // rain disabled
  return mesh;
}

// ------------------------------------------------------------------ volumetric light cone (additive, mist-modulated)
export function lightCone(height = 5, radius = 2.2, color = [1.0, 0.75, 0.45], strength = 0.25) {
  const geo = new THREE.ConeGeometry(radius, height, 48, 16, true);
  geo.translate(0, -height / 2, 0);
  const m = new THREE.ShaderMaterial({
    transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending,
    uniforms: { uTime: { value: 0 }, uC: { value: new THREE.Color(...color) }, uS: { value: strength }, uH: { value: height } },
    vertexShader: `varying vec3 vN, vV, vW; varying float vY; uniform float uH;
      void main(){ vec4 w = modelMatrix*vec4(position,1.0); vW = w.xyz; vY = -position.y/uH;
        vN = normalize(mat3(modelMatrix)*normal); vV = normalize(cameraPosition - w.xyz);
        gl_Position = projectionMatrix*viewMatrix*w; }`,
    fragmentShader: `varying vec3 vN, vV, vW; varying float vY; uniform vec3 uC; uniform float uS, uTime;
      float h(vec3 p){return fract(sin(dot(p,vec3(127.1,311.7,74.7)))*43758.5453);}
      float n3(vec3 p){vec3 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);
        return mix(mix(mix(h(i),h(i+vec3(1,0,0)),f.x),mix(h(i+vec3(0,1,0)),h(i+vec3(1,1,0)),f.x),f.y),
                   mix(mix(h(i+vec3(0,0,1)),h(i+vec3(1,0,1)),f.x),mix(h(i+vec3(0,1,1)),h(i+vec3(1,1,1)),f.x),f.y),f.z);}
      void main(){ float edge = pow(abs(dot(normalize(vN), normalize(vV))), 2.0);
        float fall = pow(1.0 - vY, 1.6) * smoothstep(0.0, 0.08, vY);
        float mist = 0.55 + 0.45*n3(vW*1.3 + vec3(0., -uTime*0.6, uTime*0.2));
        float a = edge*fall*mist*uS; gl_FragColor = vec4(uC*a, 1.0); }`,
  });
  return new THREE.Mesh(geo, m);
}

// ------------------------------------------------------------------ deterministic GPU particles (splash, mist, data, sparks)
// each particle: emit time te, origin p0, velocity v, life L. pos(t) = p0 + v*u + 0.5*g*u^2 with drag; size/alpha fade.
export function particles({ n = 2000, seed = 3, emit, color = [0.8, 0.85, 0.9], size = 0.04, additive = true, gravity = -9.8, drag = 0.6 }) {
  const r = rng(seed);
  const p0 = new Float32Array(n * 3), v = new Float32Array(n * 3), tl = new Float32Array(n * 2), sz = new Float32Array(n);
  for (let i = 0; i < n; i++) {
    const e = emit(i, r);
    p0.set(e.p, i * 3); v.set(e.v, i * 3); tl[i * 2] = e.te; tl[i * 2 + 1] = e.life; sz[i] = e.s ?? 1;
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(p0, 3));
  g.setAttribute('aV', new THREE.BufferAttribute(v, 3));
  g.setAttribute('aT', new THREE.BufferAttribute(tl, 2));
  g.setAttribute('aS', new THREE.BufferAttribute(sz, 1));
  const m = new THREE.ShaderMaterial({
    transparent: true, depthWrite: false, blending: additive ? THREE.AdditiveBlending : THREE.NormalBlending,
    uniforms: { uTime: { value: 0 }, uC: { value: new THREE.Color(...color) }, uSize: { value: size }, uG: { value: gravity }, uDrag: { value: drag }, uPx: { value: 1920 }, uI: { value: 1 } },
    vertexShader: `attribute vec3 aV; attribute vec2 aT; attribute float aS; uniform float uTime,uSize,uG,uDrag,uPx;
      varying float vA;
      void main(){ float u = uTime - aT.x; float L = aT.y;
        float alive = step(0., u) * step(u, L); u = clamp(u, 0., L);
        float k = (1. - exp(-uDrag*u))/max(uDrag,1e-3);
        vec3 p = position + aV*k + vec3(0., 0.5*uG*u*u, 0.);
        vec4 mv = modelViewMatrix*vec4(p,1.0);
        float life = u/L; vA = alive * (1.-life) * smoothstep(0.,0.08,life);
        gl_PointSize = alive * uSize * aS * uPx / max(-mv.z, 0.05) * (0.6+0.8*life);
        gl_Position = projectionMatrix*mv; }`,
    fragmentShader: `uniform vec3 uC; uniform float uI; varying float vA;
      void main(){ vec2 d = gl_PointCoord-.5; float a = smoothstep(.5,.0,length(d)); gl_FragColor = vec4(uC*a*vA*uI, a*vA*uI); }`,
  });
  const pts = new THREE.Points(g, m);
  pts.frustumCulled = false;
  return pts;
}

// ------------------------------------------------------------------ post: HDR composer + bloom, sub-frame accumulation, grade
export class Post {
  constructor(renderer, W, H) {
    this.r = renderer; this.W = W; this.H = H;
    const rt = new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType, samples: 0 });
    this.comp = new EffectComposer(renderer, rt);
    this.rp = new RenderPass(new THREE.Scene(), new THREE.PerspectiveCamera());
    this.comp.addPass(this.rp);
    this.bloom = new UnrealBloomPass(new THREE.Vector2(W / 2, H / 2), 0.55, 0.5, 1.05);
    this.comp.addPass(this.bloom);
    this.comp.renderToScreen = false;
    this.acc = [0, 1].map(() => new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType }));
    this.quadCam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
    this.accMat = new THREE.ShaderMaterial({
      uniforms: { a: { value: null }, b: { value: null }, w: { value: 1 } },
      vertexShader: 'varying vec2 vUv; void main(){vUv=uv; gl_Position=vec4(position.xy,0.,1.);}',
      fragmentShader: 'uniform sampler2D a,b; uniform float w; varying vec2 vUv; void main(){ gl_FragColor = mix(texture2D(a,vUv), texture2D(b,vUv), w); }',
      depthTest: false, depthWrite: false,
    });
    this.gradeMat = new THREE.ShaderMaterial({
      uniforms: { tex: { value: null }, uTime: { value: 0 }, uExp: { value: 1 }, uFade: { value: 0 }, uFadeC: { value: new THREE.Color(0, 0, 0) }, uCA: { value: 1 }, uVig: { value: 1 }, uGrain: { value: 1 }, uWarm: { value: 1 }, uRes: { value: new THREE.Vector2(W, H) } },
      vertexShader: 'varying vec2 vUv; void main(){vUv=uv; gl_Position=vec4(position.xy,0.,1.);}',
      fragmentShader: `uniform sampler2D tex; uniform float uTime,uExp,uFade,uCA,uVig,uGrain,uWarm; uniform vec3 uFadeC; uniform vec2 uRes; varying vec2 vUv;
        const mat3 ACESIn = mat3(0.59719,0.07600,0.02840, 0.35458,0.90834,0.13383, 0.04823,0.01566,0.83777);
        const mat3 ACESOut = mat3(1.60475,-0.10208,-0.00327, -0.53108,1.10813,-0.07276, -0.07367,-0.00605,1.07602);
        vec3 rrt(vec3 v){ vec3 a=v*(v+0.0245786)-0.000090537; vec3 b=v*(0.983729*v+0.4329510)+0.238081; return a/b; }
        vec3 aces(vec3 c){ c = ACESIn*c; c = rrt(c); c = ACESOut*c; return clamp(c,0.,1.); }
        float hh(vec2 p){ return fract(sin(dot(p, vec2(12.9898,78.233)))*43758.5453); }
        vec3 toSRGB(vec3 c){ return mix(c*12.92, 1.055*pow(c, vec3(1./2.4))-0.055, step(0.0031308,c)); }
        void main(){ vec2 d = vUv-.5; float r2 = dot(d,d);
          vec2 off = d*r2*0.012*uCA;
          vec3 c = vec3(texture2D(tex, vUv-off).r, texture2D(tex, vUv).g, texture2D(tex, vUv+off).b) * uExp;
          c = aces(c);
          float l = dot(c, vec3(0.2126,0.7152,0.0722));
          vec3 teal = vec3(0.86,1.0,1.08), orange = vec3(1.1,0.98,0.84);
          c *= mix(teal, orange, smoothstep(0.15,0.75,l)*uWarm + (1.-uWarm)*0.5);
          c = c*0.96 + 0.025;                              // lifted, not crushed
          c = mix(vec3(l), c, 1.06);                       // slight saturation
          c *= 1. - uVig*0.55*smoothstep(0.08, 0.5, r2*1.6);
          c = toSRGB(clamp(c,0.,1.));
          c += (hh(vUv*uRes + fract(uTime*7.31)*91.7)-.5)*0.035*uGrain;
          c = mix(c, uFadeC, uFade);
          gl_FragColor = vec4(c,1.); }`,
      depthTest: false, depthWrite: false,
    });
    this.quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), this.accMat);
    this.qScene = new THREE.Scene(); this.qScene.add(this.quad);
  }
  _blit(mat, target) { this.quad.material = mat; this.r.setRenderTarget(target); this.r.render(this.qScene, this.quadCam); }
  /** render(fn(tSub) -> [scene, camera], t, nSub, shutter) */
  render(setup, t, nSub = 1, shutter = 1 / 60, grade = {}) {
    let src;
    if (nSub <= 1) {
      const [s, c] = setup(t); this.rp.scene = s; this.rp.camera = c; this.comp.render(); src = this.comp.readBuffer.texture;
    } else {
      let k = 0;
      for (let i = 0; i < nSub; i++) {
        const ts = t - shutter / 2 + (shutter * (i + 0.5)) / nSub;
        const [s, c] = setup(ts); this.rp.scene = s; this.rp.camera = c; this.comp.render();
        this.accMat.uniforms.a.value = this.acc[1 - k].texture; this.accMat.uniforms.b.value = this.comp.readBuffer.texture;
        this.accMat.uniforms.w.value = 1 / (i + 1);
        this._blit(this.accMat, this.acc[k]); k = 1 - k;
      }
      src = this.acc[1 - k].texture;
    }
    const U = this.gradeMat.uniforms;
    U.tex.value = src; U.uTime.value = t;
    for (const [key, v] of Object.entries(grade)) if (U[key]) { if (U[key].value?.set && Array.isArray(v)) U[key].value.set(...v); else U[key].value = v; }
    this._blit(this.gradeMat, null);
  }
}
