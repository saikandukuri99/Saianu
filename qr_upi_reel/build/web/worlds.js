// Beat-specific worlds: QR decode (in the street), UPI relay network + settlement, security shield, LPG cylinder outro,
// plus the Telugu overlay cue list. All animation is a pure function of absolute time t.
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { rng, hash, clamp, smooth, prog, ease, lerp, backOut, flicker, TEX, pbrSet, textTexture, roundRect, skyEnv, wetGroundMaterial, PlanarMirror, makeRain, lightCone, particles } from './core.js';

const V = (x, y, z) => new THREE.Vector3(x, y, z);

function sprite(text, { w = 1024, h = 200, fg = '#e8fbff', bg = 'rgba(6,16,26,0.75)', border = '#2fd3ff', font = '700 110px "Noto Sans Telugu", sans-serif', scale = 1, intensity = 1.6 } = {}) {
  const tex = textTexture(text, { w, h, fg, bg, border, font, radius: 40 });
  const m = new THREE.SpriteMaterial({ map: tex, transparent: true, depthWrite: false, color: new THREE.Color(intensity, intensity, intensity) });
  const s = new THREE.Sprite(m); s.scale.set(scale * w / h, scale, 1);
  return s;
}

// ==================================================================================== QR decode (beat 2, street)
function addDecoder(ctx, street) {
  const { T, qr } = ctx;
  const { card, qc, scene } = street;
  card.updateWorldMatrix(true, false);
  const n = qr.n, idx = [];
  for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) if (qr.d[y * n + x]) idx.push([x, y]);
  const cellW = qc.cell * 0.2;
  const geo = new RoundedBoxGeometry(cellW * 0.92, cellW * 0.92, cellW * 0.6, 1, cellW * 0.15);
  const mat = new THREE.MeshPhysicalMaterial({ color: 0x0c0f14, roughness: 0.25, metalness: 0.3, clearcoat: 1, emissive: 0x2fd3ff, emissiveIntensity: 0 });
  const im = new THREE.InstancedMesh(geo, mat, idx.length);
  im.frustumCulled = false; scene.add(im);
  const normal = V(0, 0, 1).transformDirection(card.matrixWorld).normalize();
  const up = V(0, 1, 0).transformDirection(card.matrixWorld).normalize();
  const right = V(1, 0, 0).transformDirection(card.matrixWorld).normalize();
  const center = V(0, 0, 0).applyMatrix4(card.matrixWorld);
  const home = idx.map(([x, y]) => {
    const cx = qc.ox + (x + 0.5) * qc.cell, cy = qc.oy + (y + 0.5) * qc.cell;
    return V((cx - 0.5) * 0.2, 0.145 - (cy / 1.45) * 0.29, 0.002).applyMatrix4(card.matrixWorld);
  });
  const q0 = new THREE.Quaternion().setFromRotationMatrix(new THREE.Matrix4().extractRotation(card.matrixWorld));
  // text panels that the modules stream into
  const panelDefs = [
    { t: 'upi://pay?', key: 'లింక్', c: '#ffffff' },
    { t: 'pa = ravi.teastall@examplebank', key: 'UPI', c: '#7ee0ff' },
    { t: 'pn = Ravi Tea Stall', key: 'పేరు', c: '#ffd479' },
    { t: 'cu = INR', key: 'కరెన్సీ', c: '#9dffb0' },
    { t: 'am = 20', key: 'అమౌంట్', c: '#ff9d7e' },
  ];
  const panels = panelDefs.map((d, i) => {
    const tex = textTexture([{ t: d.t, fg: d.c, font: '600 64px "DejaVu Sans Mono", monospace' }], { w: 1280, h: 150, bg: 'rgba(8,20,32,0.55)', border: 'rgba(120,220,255,0.7)', radius: 24, align: 'left', pad: 50 });
    const m = new THREE.MeshPhysicalMaterial({ map: tex, emissiveMap: tex, emissive: 0xffffff, emissiveIntensity: 0.9, transparent: true, opacity: 0, roughness: 0.08, clearcoat: 1, depthWrite: false, side: THREE.DoubleSide });
    const mesh = new THREE.Mesh(new THREE.PlaneGeometry(0.2, 0.0234), m);
    mesh.quaternion.copy(q0);
    const pos = center.clone().addScaledVector(normal, 0.13 + i * 0.004).addScaledVector(up, 0.07 - i * 0.032).addScaledVector(right, 0.0);
    mesh.position.copy(pos); scene.add(mesh);
    return { mesh, m, d, pos, t0: T.cue(1, d.key, 9 + i * 2) - 0.15 };
  });
  const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler(), s = V(1, 1, 1), p = V(0, 0, 0);
  const b1 = T.beat(1);
  const tLift = T.cue(1, 'టెక్స్ట్', 6), tLink = T.cue(1, 'లింక్', 10.5), tEnd = b1.e;
  const prevUpdate = street.update;
  street.update = (t) => {
    prevUpdate(t);
    const active = t > b1.s - 0.2 && t < b1.e + 0.5;
    im.visible = active;
    panels.forEach((P) => (P.mesh.visible = active));
    if (!active) return;
    for (let i = 0; i < idx.length; i++) {
      const h = home[i], [x, y] = idx[i];
      const dc = Math.hypot(x - n / 2, y - n / 2) / (n / 2);
      const st = tLift + dc * 1.0 + hash(i) * 0.4;
      const k = ease(t, st, st + 1.2);                // lift out of the card
      const kf = ease(t, tLink - 0.6 + hash(i + 7) * 1.2, tLink + 1.2 + hash(i + 3) * 1.0); // stream into the first panel
      p.copy(h).addScaledVector(normal, k * (0.03 + hash(i + 1) * 0.05)).addScaledVector(up, k * Math.sin(t * 2 + i) * 0.004);
      const target = panels[Math.floor(hash(i + 11) * panels.length)].pos;
      p.lerp(target, kf);
      e.set(k * (hash(i) - 0.5) * 3 + t * 0.6 * k, k * (hash(i + 2) - 0.5) * 3, 0); q.setFromEuler(e).premultiply(q0);
      const sc = (1 - kf) * (1 + k * 0.3); s.set(sc, sc, sc);
      m4.compose(p, q, s); im.setMatrixAt(i, m4);
    }
    im.instanceMatrix.needsUpdate = true;
    mat.emissiveIntensity = 1.4 * ease(t, tLift, tLift + 1) * (1 - ease(t, tLink + 1.5, tLink + 2.5));
    panels.forEach((P, i) => {
      const a = ease(t, P.t0, P.t0 + 0.5) * (1 - ease(t, tEnd - 0.4, tEnd));
      P.m.opacity = a; P.m.emissiveIntensity = 0.5 + 0.6 * a + (t > P.t0 && t < P.t0 + 0.6 ? 0.6 : 0);
      P.mesh.position.copy(P.pos).addScaledVector(normal, (1 - backOut(prog(t, P.t0, P.t0 + 0.6))) * 0.05);
    });
    // the printed card dims a little while its data floats out
    card.material.emissive?.setScalar(0);
  };
}

// ==================================================================================== UPI network (beat 3 + 4b)
function buildNetwork(ctx) {
  const { renderer, T } = ctx;
  const scene = new THREE.Scene();
  const sky = skyEnv(renderer, { top: [0.004, 0.008, 0.02], horizon: [0.05, 0.07, 0.11], sun: [0.2, 0.3, 0.5], sunDir: [0, 0.2, -1], clouds: 0.6 });
  scene.environment = sky.env; scene.environmentIntensity = 0.5;
  scene.background = new THREE.Color(0.012, 0.018, 0.03);
  scene.fog = new THREE.FogExp2(0x060b14, 0.022); const fogN = scene.fog;
  const camera = new THREE.PerspectiveCamera(45, 1080 / 1920, 0.1, 400);
  scene.add(camera);
  scene.add(new THREE.HemisphereLight(0x3a5a88, 0x080808, 0.4));
  const moon = new THREE.DirectionalLight(0x8fb0ff, 0.6); moon.position.set(20, 40, 10); moon.castShadow = true;
  moon.shadow.mapSize.set(2048, 2048); Object.assign(moon.shadow.camera, { left: -40, right: 40, top: 40, bottom: -40, far: 120 }); moon.shadow.bias = -0.0005; moon.target.position.set(0, 0, -30);
  scene.add(moon, moon.target);

  const floorMat = wetGroundMaterial(TEX.asphalt, { puddle: 0.35, reflStr: 1.2 });
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(260, 260), floorMat); floor.rotation.x = -Math.PI / 2; floor.position.z = -40; floor.receiveShadow = true; scene.add(floor);

  // instanced data-city: towers with LED window strips (two emissive palettes)
  const R = rng(321);
  const winCan = document.createElement('canvas'); winCan.width = 64; winCan.height = 256;
  const wg = winCan.getContext('2d'); wg.fillStyle = '#000'; wg.fillRect(0, 0, 64, 256);
  for (let y = 4; y < 256; y += 10) for (let x = 4; x < 64; x += 12) { if (hash(x * 3.1 + y) < 0.55) { wg.fillStyle = `rgba(255,255,255,${0.4 + hash(x + y * 7) * 0.6})`; wg.fillRect(x, y, 7, 4); } }
  const winTex = new THREE.CanvasTexture(winCan); winTex.wrapS = winTex.wrapT = THREE.RepeatWrapping; winTex.repeat.set(1, 2);
  const towerMats = [new THREE.MeshStandardMaterial({ color: 0x1a1f28, roughness: 0.35, metalness: 0.7, emissive: 0x3fc8ff, emissiveMap: winTex, emissiveIntensity: 1.6 }),
    new THREE.MeshStandardMaterial({ color: 0x1c1a1f, roughness: 0.4, metalness: 0.6, emissive: 0xffa54a, emissiveMap: winTex, emissiveIntensity: 1.3 })];
  const towerGeo = new THREE.BoxGeometry(1, 1, 1);
  towerMats.forEach((tm, k) => {
    const N = 260, ims = new THREE.InstancedMesh(towerGeo, tm, N);
    let c = 0;
    for (let i = 0; i < N * 3 && c < N; i++) {
      const x = (R() - 0.5) * 180, z = 20 - R() * 170;
      if (Math.abs(x) < 24 && z > -62 && z < 8) continue; // keep the relay corridor clear
      const h = 4 + R() ** 2 * 40, w = 2 + R() * 4;
      ims.setMatrixAt(c++, new THREE.Matrix4().compose(V(x, h / 2, z), new THREE.Quaternion(), V(w, h, w * (0.7 + R() * 0.6))));
    }
    ims.count = c; ims.castShadow = true; ims.receiveShadow = true; scene.add(ims);
  });

  // nodes
  const glassM = new THREE.MeshPhysicalMaterial({ color: 0x9fdcff, roughness: 0.05, metalness: 0, transparent: true, opacity: 0.35, clearcoat: 1, envMapIntensity: 2 });
  const steel = new THREE.MeshStandardMaterial({ ...TEX.brushed, metalness: 1, roughness: 1 });
  const stone = new THREE.MeshStandardMaterial({ ...TEX.plaster, roughness: 1, color: 0xd8d2c4 });
  const N = {};
  // phone tower (the customer's phone, giant)
  {
    const g = new THREE.Group(); g.position.set(0, 0, 0);
    const b = new THREE.Mesh(new RoundedBoxGeometry(1.6, 3.2, 0.22, 6, 0.18), new THREE.MeshPhysicalMaterial({ color: 0x15171c, metalness: 0.8, roughness: 0.3, clearcoat: 1 })); b.position.y = 1.7; b.castShadow = true; g.add(b);
    const st = textTexture([{ t: '₹20', font: '800 200px sans-serif' }, { t: 'UPI PIN ••••', font: '600 80px sans-serif', fg: '#9ad' }], { w: 512, h: 1024, bg: '#0d1522', radius: 40 });
    const sm = new THREE.Mesh(new THREE.PlaneGeometry(1.44, 2.95), new THREE.MeshStandardMaterial({ map: st, emissiveMap: st, emissive: 0xffffff, emissiveIntensity: 0.45 })); sm.position.set(0, 1.7, 0.115); g.add(sm);
    scene.add(g); N.phone = { g, p: V(0, 1.7, 0.5), top: 3.6 };
  }
  // UPI app node: glass cube with a glowing core
  {
    const g = new THREE.Group(); g.position.set(-7, 0, -14);
    const cube = new THREE.Mesh(new RoundedBoxGeometry(2.4, 2.4, 2.4, 4, 0.2), glassM); cube.position.y = 1.6; g.add(cube);
    const core = new THREE.Mesh(new THREE.IcosahedronGeometry(0.6, 2), new THREE.MeshStandardMaterial({ color: 0x000000, emissive: 0x4fb4ff, emissiveIntensity: 3 })); core.position.y = 1.6; g.add(core);
    const ped = new THREE.Mesh(new THREE.CylinderGeometry(1.8, 2.0, 0.3, 48), steel); ped.position.y = 0.15; ped.receiveShadow = ped.castShadow = true; g.add(ped);
    scene.add(g); N.app = { g, p: V(-7, 1.6, -14), core, top: 3.6 };
  }
  // NPCI switch: big hub with counter-rotating rings
  {
    const g = new THREE.Group(); g.position.set(0, 0, -32);
    const pillar = new THREE.Mesh(new THREE.CylinderGeometry(1.2, 1.5, 7, 48), new THREE.MeshStandardMaterial({ color: 0x20252e, metalness: 0.8, roughness: 0.3 })); pillar.position.y = 3.5; pillar.castShadow = true; g.add(pillar);
    const coreM = new THREE.MeshStandardMaterial({ color: 0x000000, emissive: 0x38ffd0, emissiveIntensity: 2.5 });
    const band = new THREE.Mesh(new THREE.CylinderGeometry(1.22, 1.22, 0.4, 48, 1, true), coreM); band.position.y = 4.5; g.add(band);
    const rings = [];
    for (let i = 0; i < 3; i++) { const r = new THREE.Mesh(new THREE.TorusGeometry(2.8 + i * 0.9, 0.06 + i * 0.02, 12, 96), new THREE.MeshStandardMaterial({ color: 0x111111, emissive: i % 2 ? 0x38ffd0 : 0x3fa8ff, emissiveIntensity: 2.2, metalness: 0.5 })); r.position.y = 4.5; g.add(r); rings.push(r); }
    const base = new THREE.Mesh(new THREE.CylinderGeometry(4.5, 5, 0.5, 64), steel); base.position.y = 0.25; base.receiveShadow = true; g.add(base);
    scene.add(g); N.npci = { g, p: V(0, 4.5, -32), rings, coreM, top: 8 };
  }
  // banks: classic facades (steps, columns, pediment) — generic, no logos
  function bank(x, z, tint) {
    const g = new THREE.Group(); g.position.set(x, 0, z); g.rotation.y = -Math.sign(x) * 0.35;
    const steps = new THREE.Mesh(new THREE.BoxGeometry(7, 0.6, 4), stone); steps.position.y = 0.3; g.add(steps);
    const body = new THREE.Mesh(new THREE.BoxGeometry(6, 4.2, 3), stone); body.position.set(0, 2.7, -0.4); g.add(body);
    const cols = new THREE.InstancedMesh(new THREE.CylinderGeometry(0.22, 0.26, 3.8, 20), stone, 6);
    for (let i = 0; i < 6; i++) cols.setMatrixAt(i, new THREE.Matrix4().makeTranslation(-2.5 + i, 2.5, 1.3)); g.add(cols);
    const ped = new THREE.Mesh(new THREE.CylinderGeometry(0.01, 3.8, 1.2, 3, 1), stone); ped.rotation.z = Math.PI / 2; ped.rotation.y = Math.PI / 2; ped.scale.set(1, 1, 0.35); ped.position.set(0, 5.2, 0.6);
    g.add(ped);
    const door = new THREE.Mesh(new THREE.PlaneGeometry(1.4, 2.4), new THREE.MeshStandardMaterial({ color: 0x000000, emissive: tint, emissiveIntensity: 1.5 })); door.position.set(0, 1.8, 1.11); g.add(door);
    g.traverse((o) => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; } });
    scene.add(g);
    return { g, p: V(x, 2.2, z + 2), door, top: 7 };
  }
  N.payer = bank(-15, -48, 0xff5a4a);
  N.payee = bank(15, -48, 0x44ff9a);
  // shop node (small stall icon) at the end
  {
    const g = new THREE.Group(); g.position.set(18, 0, -30);
    const box = new THREE.Mesh(new THREE.BoxGeometry(2.4, 2, 1.6), new THREE.MeshStandardMaterial({ ...TEX.wood, roughness: 1 })); box.position.y = 1; g.add(box);
    const roof = new THREE.Mesh(new THREE.BoxGeometry(3, 0.1, 2.2), new THREE.MeshStandardMaterial({ color: 0x8c1c13, roughness: 0.5 })); roof.position.y = 2.3; roof.rotation.x = 0.15; g.add(roof);
    scene.add(g); N.shop = { g, p: V(18, 1.6, -30), top: 3.5 };
  }
  // English node labels (Telugu ones come in the 2D overlay)
  const labelDefs = [['phone', 'YOUR PHONE'], ['app', 'UPI APP'], ['npci', 'NPCI SWITCH'], ['payer', 'YOUR BANK'], ['payee', "SHOP'S BANK"], ['shop', 'SHOP']];
  for (const [k, txt] of labelDefs) { const sp = sprite(txt, { scale: 0.9, font: '700 100px sans-serif' }); const nd = N[k]; sp.position.copy(nd.g.position).add(V(0, nd.top + 0.8, 0)); scene.add(sp); nd.label = sp; }
  // upward volumetric beams at each node (pulse on arrival)
  for (const k of Object.keys(N)) { const c = lightCone(14, 2.2, [0.35, 0.85, 1.0], 0); c.rotation.x = Math.PI; c.position.copy(N[k].g.position); scene.add(c); N[k].beam = c; }

  // fibre links with travelling light dashes
  function link(a, b, h = 0.35, sag = 0) {
    const A = V(a.g.position.x, h, a.g.position.z), B = V(b.g.position.x, h, b.g.position.z);
    const mid = A.clone().lerp(B, 0.5); mid.y += sag;
    const curve = new THREE.CatmullRomCurve3([A, A.clone().lerp(mid, 0.5).setY(h + sag * 0.7), mid, mid.clone().lerp(B, 0.5).setY(h + sag * 0.7), B]);
    const base = new THREE.Mesh(new THREE.TubeGeometry(curve, 96, 0.1, 10), new THREE.MeshStandardMaterial({ color: 0x0b0e12, roughness: 0.3, metalness: 0.6 })); base.castShadow = true; scene.add(base);
    const fm = new THREE.ShaderMaterial({
      transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
      uniforms: { uTime: { value: 0 }, uC: { value: new THREE.Color(0.2, 0.8, 1.0) }, uI: { value: 0.4 }, uHead: { value: -1 } },
      vertexShader: 'varying vec2 vUv; void main(){ vUv=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.0);}',
      fragmentShader: `varying vec2 vUv; uniform float uTime,uI,uHead; uniform vec3 uC;
        void main(){ float d = smoothstep(0.5,0.9, fract(vUv.x*24.0 - uTime*2.0)) * 0.6;
          float head = uHead>=0. ? exp(-abs(vUv.x-uHead)*40.)*4. + step(vUv.x,uHead)*0.6 : 0.;
          gl_FragColor = vec4(uC*(d*uI + head), 1.0); }`,
    });
    const glow = new THREE.Mesh(new THREE.TubeGeometry(curve, 96, 0.13, 10), fm); scene.add(glow);
    return { curve, fm };
  }
  const L = {
    pa: link(N.phone, N.app), ac: link(N.app, N.npci), cp: link(N.npci, N.payer, 0.35, 0.6), pe: link(N.npci, N.payee, 0.35, 0.6), es: link(N.payee, N.shop),
  };
  // packet: glowing core + padlock sprite + moving light
  const packet = new THREE.Group(); scene.add(packet);
  const pcore = new THREE.Mesh(new THREE.SphereGeometry(0.28, 32, 16), new THREE.MeshStandardMaterial({ color: 0x000000, emissive: 0xbff4ff, emissiveIntensity: 3.5 })); packet.add(pcore);
  const lockCan = document.createElement('canvas'); lockCan.width = lockCan.height = 256;
  { const g = lockCan.getContext('2d'); g.strokeStyle = '#fff'; g.lineWidth = 22; g.beginPath(); g.arc(128, 100, 52, Math.PI, 0); g.stroke(); g.fillStyle = '#fff'; roundRect(g, 50, 100, 156, 120, 20); g.fill(); g.fillStyle = '#0a2030'; g.beginPath(); g.arc(128, 150, 18, 0, 6.28); g.fill(); g.fillRect(120, 150, 16, 40); }
  const lockTex = new THREE.CanvasTexture(lockCan); lockTex.colorSpace = THREE.SRGBColorSpace;
  const lock = new THREE.Sprite(new THREE.SpriteMaterial({ map: lockTex, color: new THREE.Color(2.2, 2.2, 2.2), transparent: true, depthWrite: false })); lock.scale.set(0.7, 0.7, 1); lock.position.y = 0.75; packet.add(lock);
  const plight = new THREE.PointLight(0x9fe8ff, 8, 10, 2); packet.add(plight);
  const amountSprites = {
    debit: sprite('−₹20  DEBIT', { fg: '#ffd0c8', border: '#ff5a4a', scale: 1.1, font: '800 110px sans-serif', intensity: 2 }),
    credit: sprite('+₹20  CREDIT', { fg: '#d0ffe0', border: '#44ff9a', scale: 1.1, font: '800 110px sans-serif', intensity: 2 }),
  };
  amountSprites.debit.position.copy(N.payer.g.position).add(V(0, 8.8, 0)); amountSprites.credit.position.copy(N.payee.g.position).add(V(0, 8.8, 0));
  scene.add(amountSprites.debit, amountSprites.credit);
  // rain over the relay city
  const rain = makeRain(9000, [60, 30, 90], [0, 0, -30], 17); rain.material.uniforms.uAmb.value.set(0.3, 0.45, 0.6); scene.add(rain);

  // ---------------- relay schedule (beat 3) from word cues
  const b2 = T.beat(2);
  const c = (k, f, nth = 0) => T.cue(2, k, f, nth);
  const segs = [
    // [link, from t, arrive t, reverse]
    [L.pa, c('ఎన్‌క్రిప్ట్', 6) + 0.6, c('యాప్', 8.5), false],
    [L.ac, c('యాప్', 8.5) + 0.35, c('NPCI', 9.4), false],
    [L.cp, c('NPCI', 11.8, 1) + 0.2, c('బ్యాంకుకు', 13.1), false],
    [L.cp, c('వెంటనే', 18), c('NPCI', 18.6, 2) + 0.35, true],
    [L.pe, c('NPCI', 18.6, 2) + 0.5, c('బ్యాంకుకు', 20, 1), false],
    [L.es, c('క్రెడిట్', 22.7) + 0.4, b2.e, false],
  ];
  function packetAt(t) {
    if (t < segs[0][1]) return { p: N.phone.p.clone().add(V(0, 0.2, 0.6)), moving: 0, seg: -1, dir: V(0, 0, -1) };
    for (let i = 0; i < segs.length; i++) {
      const [l, a, bt, rev] = segs[i];
      const nextA = i + 1 < segs.length ? segs[i + 1][1] : 1e9;
      if (t <= bt) { const u = smooth(prog(t, a, bt)); const uu = rev ? 1 - u : u; const p = l.curve.getPointAt(clamp(uu, 0, 1)).add(V(0, 0.45, 0)); const tg = l.curve.getTangentAt(clamp(uu, 0.001, 0.999)); if (rev) tg.negate(); return { p, moving: t > a ? Math.sin(Math.PI * prog(t, a, bt)) : 0, seg: i, u: uu, dir: tg }; }
      if (t < nextA) { const uu = rev ? 0 : 1; const p = l.curve.getPointAt(uu).add(V(0, 0.45, 0)); const tg = l.curve.getTangentAt(rev ? 0.001 : 0.999); if (rev) tg.negate(); return { p, moving: 0, seg: i, u: uu, dir: tg, hold: true }; }
    }
    return { p: N.shop.p.clone(), moving: 0, seg: 5, dir: V(1, 0, 0) };
  }
  // ---------------- settlement (beat 4b): swarm of transactions into NPCI, ledgers, net arrows, RBI vault
  const b3 = T.beat(3);
  const tTw = T.cue(3, 'ట్విస్ట్', 6.5), tLed = T.cue(3, 'లెడ్జర్లలో', 12.6), tLakh = T.cue(3, 'లక్షల', 17), tNet = T.cue(3, 'నెట్', 21.2), tRBI = T.cue(3, 'RBI', 23.3);
  const far = [];
  for (let i = 0; i < 14; i++) { const a = (i / 14) * Math.PI * 2; far.push(V(Math.cos(a) * 55, 1.5, -32 + Math.sin(a) * 55)); }
  const swarm = particles({
    n: 5000, seed: 77, color: [0.35, 0.9, 1.0], size: 0.22, gravity: 0, drag: 0.0,
    emit: (i, r) => { const f = far[i % far.length]; const te = tLakh - 0.5 + r() * 5; const life = 1.6 + r() * 0.8; const tgt = N.npci.p; return { te, life, p: [f.x + (r() - 0.5) * 6, f.y + r() * 6, f.z + (r() - 0.5) * 6], v: [(tgt.x - f.x) / life, (tgt.y - f.y) / life, (tgt.z - f.z) / life], s: 0.6 + r() }; },
  });
  scene.add(swarm);
  // ledgers: tall holographic panels next to each bank, rows scroll in as entries are written
  function ledger(bankNode, side, sign) {
    const can = document.createElement('canvas'); can.width = 512; can.height = 1024;
    const tex = new THREE.CanvasTexture(can); tex.colorSpace = THREE.SRGBColorSpace;
    const m = new THREE.MeshBasicMaterial({ map: tex, transparent: true, opacity: 0, depthWrite: false, side: THREE.DoubleSide, color: new THREE.Color(1.4, 1.4, 1.4) });
    const mesh = new THREE.Mesh(new THREE.PlaneGeometry(4, 8), m);
    mesh.position.set(side * 4.6, 10.5, -40); mesh.scale.setScalar(0.7); mesh.rotation.set(-0.2, -side * 0.18, 0); scene.add(mesh);
    const draw = (t) => {
      const g = can.getContext('2d'); g.clearRect(0, 0, 512, 1024);
      g.fillStyle = 'rgba(6,18,30,0.72)'; roundRect(g, 4, 4, 504, 1016, 30); g.fill(); g.strokeStyle = sign < 0 ? '#ff6a5a' : '#4dff9f'; g.lineWidth = 6; roundRect(g, 4, 4, 504, 1016, 30); g.stroke();
      g.fillStyle = '#fff'; g.font = '700 46px sans-serif'; g.textAlign = 'center'; g.fillText('LEDGER', 256, 70);
      const rows = Math.floor(clamp((t - tLed) * 6, 0, 60));
      g.font = '500 30px "DejaVu Sans Mono", monospace'; g.textAlign = 'left';
      for (let i = 0; i < Math.min(rows, 24); i++) {
        const id = Math.floor(hash(i * 13.7 + sign) * 9e5 + 1e5), amt = [20, 150, 60, 499, 35, 1200, 80][(i + (sign > 0 ? 3 : 0)) % 7];
        const y = 130 + i * 37; g.fillStyle = i === 0 ? '#ffffff' : '#8fb6cc';
        g.fillText(`TXN ${id}`, 30, y); g.fillStyle = sign < 0 ? '#ff8a7a' : '#6dffa9'; g.textAlign = 'right'; g.fillText(`${sign < 0 ? '−' : '+'}₹${amt}`, 482, y); g.textAlign = 'left';
      }
      tex.needsUpdate = true;
    };
    return { mesh, m, draw };
  }
  const led1 = ledger(N.payer, -1, -1), led2 = ledger(N.payee, 1, 1);
  // RBI vault with settlement accounts (generic block, text only)
  const vault = new THREE.Group(); vault.position.set(0, 0, -54); scene.add(vault);
  const vb = new THREE.Mesh(new THREE.BoxGeometry(12, 6, 5), new THREE.MeshStandardMaterial({ color: 0x2a2e35, metalness: 0.9, roughness: 0.35, map: TEX.brushed.map, roughnessMap: TEX.brushed.roughnessMap })); vb.position.y = 3; vb.castShadow = true; vault.add(vb);
  const vdoor = new THREE.Mesh(new THREE.CylinderGeometry(2, 2, 0.4, 64), new THREE.MeshStandardMaterial({ ...TEX.brushed, metalness: 1, roughness: 1 })); vdoor.rotation.x = Math.PI / 2; vdoor.position.set(0, 3, 2.6); vault.add(vdoor);
  const vlabel = sprite('RBI  SETTLEMENT  ACCOUNTS', { scale: 1.1, font: '700 90px sans-serif', w: 1600, border: '#ffc94a', fg: '#fff3d0' }); vlabel.position.set(0, 7.6, -54); scene.add(vlabel);
  const netA = link(N.payer, { g: vault }, 0.6, 1.5), netB = link({ g: vault }, N.payee, 0.6, 1.5);
  [netA, netB].forEach((l) => { l.fm.uniforms.uC.value.set(1.0, 0.75, 0.25); });

  const mirror = new PlanarMirror(renderer, 540, 960, [floorMat]);
  const world = { scene, camera, mirror };
  world.mirrorPass = () => mirror.render(scene, camera, [floor]);
  world.blurAt = (t) => { const pk = packetAt(t); return pk.moving > 0.35 && t < b2.e ? 4 : 1; };
  world.exposure = () => 0.95;

  world.update = (t) => {
    floorMat.userData.U.uTime.value = t; rain.material.uniforms.uTime.value = t;
    Object.values(L).forEach((l) => { l.fm.uniforms.uTime.value = t; l.fm.uniforms.uHead.value = -1; l.fm.uniforms.uI.value = 0.35; });
    N.npci.rings.forEach((r, i) => { r.rotation.x = Math.PI / 2 + Math.sin(t * 0.3 + i) * 0.4; r.rotation.y = t * (0.25 + i * 0.12) * (i % 2 ? -1 : 1); });
    N.app.core.rotation.y = t * 0.8;
    const pk = packetAt(t);
    packet.position.copy(pk.p); packet.visible = t > c('PIN', 4.9, 1) - 0.3 && t < b2.e + 0.3;
    lock.material.opacity = ease(t, c('ఎన్‌క్రిప్ట్', 6), c('ఎన్‌క్రిప్ట్', 6) + 0.5);
    if (pk.seg >= 0 && !pk.hold && pk.seg < segs.length) { const l = segs[pk.seg][0]; l.fm.uniforms.uHead.value = segs[pk.seg][3] ? -1 : pk.u; l.fm.uniforms.uI.value = 0.9; }
    // arrival pulses: beams + node glows
    const arr = [['app', c('యాప్', 8.5)], ['npci', c('NPCI', 9.4)], ['payer', c('బ్యాంకుకు', 13.1)], ['npci', c('NPCI', 18.6, 2) + 0.35], ['payee', c('బ్యాంకుకు', 20, 1)], ['shop', b2.e - 0.3]];
    for (const k of Object.keys(N)) N[k].beam.material.uniforms.uS.value = 0.02;
    for (const [k, ta] of arr) { const pu = Math.exp(-Math.max(0, t - ta) * 1.2) * (t > ta ? 1 : 0); N[k].beam.material.uniforms.uS.value += 0.35 * pu; N[k].beam.material.uniforms.uTime.value = t; }
    N.npci.coreM.emissiveIntensity = 2.5 + 3 * (t > c('NPCI', 9.4) && t < c('NPCI', 9.4) + 1 ? 1 : 0);
    const tDeb = c('డెబిట్', 17), tCre = c('క్రెడిట్', 22.7);
    N.payer.door.material.emissiveIntensity = 1.5 + (t > tDeb && t < tDeb + 1.2 ? 4 * (0.5 + 0.5 * Math.sin((t - tDeb) * 25)) : 0);
    N.payee.door.material.emissiveIntensity = 1.5 + (t > tCre && t < tCre + 1.2 ? 4 * (0.5 + 0.5 * Math.sin((t - tCre) * 25)) : 0);
    const dk = ease(t, tDeb - 0.1, tDeb + 0.4) * (1 - ease(t, b2.e, b2.e + 0.1)), ck = ease(t, tCre - 0.1, tCre + 0.4);
    amountSprites.debit.material.opacity = dk; amountSprites.debit.scale.set(5.5 * (0.8 + 0.2 * backOut(dk)), 1.1, 1);
    amountSprites.credit.material.opacity = ck * (t < b3.s + 0.5 || t > tTw ? 1 : 1); amountSprites.credit.scale.set(5.9 * (0.8 + 0.2 * backOut(ck)), 1.1, 1);
    // settlement beat
    swarm.material.uniforms.uTime.value = t;
    const lk = ease(t, tLed - 0.3, tLed + 0.6);
    led1.m.opacity = led2.m.opacity = lk * 0.95; if (lk > 0) { led1.draw(t); led2.draw(t); }
    const nk = ease(t, tRBI - 0.2, tRBI + 0.8);
    vault.visible = vlabel.visible = t > tNet - 1.5;
    vlabel.material.opacity = ease(t, tRBI - 0.3, tRBI + 0.4);
    [netA, netB].forEach((l, i) => { l.fm.uniforms.uTime.value = t; l.fm.uniforms.uI.value = 1.2 * nk; l.fm.uniforms.uHead.value = nk > 0 ? clamp((t - tRBI - i * 1.2) / 1.2, 0, 1) : -1; });
    vdoor.rotation.z = t * 0.2;
    fogN.density = t > tTw - 0.3 ? 0.009 : 0.022;
    for (const k of ['payer', 'payee']) N[k].label.visible = lk < 0.5;
  };

  world.cameraFor = (t) => {
    let pos, look, fov = 45;
    if (t < b3.s) {
      const pk = packetAt(t);
      if (t < segs[0][1]) {
        // open on the phone tower as the PIN locks
        const u = prog(t, b2.s, segs[0][1]);
        pos = V(lerp(3.5, 1.8, smooth(u)), lerp(2.5, 2.6, u), lerp(5.5, 4.2, smooth(u))); look = V(0, 1.9, 0);
      } else {
        // follow-cam behind the packet, pulled wide on holds; speed-ramp FOV widen
        const d = pk.dir.clone().setY(0).normalize();
        const back = pk.hold ? 10 : 7, hgt = pk.hold ? 4.5 : 2.8;
        pos = pk.p.clone().addScaledVector(d, -back).add(V(0, hgt, 0)).add(V(d.z, 0, -d.x).multiplyScalar(pk.hold ? 2.5 : 0.8));
        look = pk.p.clone().addScaledVector(d, pk.hold ? 0 : 6).add(V(0, pk.hold ? 1.5 : 0.8, 0));
        fov = 45 + pk.moving * 14;
        pos.y += Math.sin(t * 13) * 0.04 * pk.moving; pos.x += Math.sin(t * 17) * 0.03 * pk.moving;
      }
      // smooth the camera with a short deterministic lag: average a few earlier samples
      if (!world._lag) {
        world._lag = true; let P = V(0, 0, 0), Lk = V(0, 0, 0); const K = 6;
        for (let i = 0; i < K; i++) { world.cameraFor(t - i * 0.06); P.add(camera.position); Lk.add(world._look); }
        world._lag = false; pos = P.divideScalar(K); look = Lk.divideScalar(K);
      }
    } else {
      // settlement: high crane shot over the city that drifts toward the vault
      const u = prog(t, tTw, b3.e);
      pos = V(lerp(-2.5, 2.5, smooth(u)), lerp(11, 13, smooth(u)), lerp(-10, -18, smooth(u)));
      look = V(0, lerp(7, 5.5, smooth(u)), lerp(-42, -56, smooth(u)));
      fov = 50;
    }
    world._look = look.clone();
    camera.position.copy(pos); camera.lookAt(look); camera.fov = fov; camera.updateProjectionMatrix();
    return camera;
  };
  return world;
}

// ==================================================================================== security (beat 5)
function buildSecurity(ctx) {
  const { renderer, T } = ctx;
  const scene = new THREE.Scene();
  const sky = skyEnv(renderer, { top: [0.01, 0.015, 0.03], horizon: [0.08, 0.1, 0.15], sun: [0.5, 0.6, 0.8], sunDir: [0.5, 0.4, -1], clouds: 0.3 });
  scene.environment = sky.env; scene.environmentIntensity = 0.7;
  scene.background = new THREE.Color(0.01, 0.014, 0.024);
  scene.fog = new THREE.FogExp2(0x05080e, 0.05);
  const camera = new THREE.PerspectiveCamera(38, 1080 / 1920, 0.05, 200); scene.add(camera);
  const floorMat = wetGroundMaterial(TEX.asphalt, { puddle: 0.5, reflStr: 1.2, ripple: 0.6 });
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(80, 80), floorMat); floor.rotation.x = -Math.PI / 2; floor.receiveShadow = true; scene.add(floor);
  const spot = new THREE.SpotLight(0xdfeaff, 260, 30, 0.42, 0.6, 1.4); spot.position.set(0, 9, 1.5); spot.target.position.set(0, 0, 0); spot.castShadow = true; spot.shadow.mapSize.set(2048, 2048); scene.add(spot, spot.target);
  const cone = lightCone(9, 4.2, [0.75, 0.85, 1.0], 0.12); cone.position.set(0, 9, 1.5); scene.add(cone);
  scene.add(new THREE.HemisphereLight(0x2a4060, 0x050505, 0.3));
  const rim = new THREE.PointLight(0x2fd3ff, 20, 10, 2); rim.position.set(-3, 2, -2); scene.add(rim);
  // hero phone standing on a stand
  const phone = new THREE.Group(); phone.position.set(0, 0, 0); scene.add(phone);
  const body = new THREE.Mesh(new RoundedBoxGeometry(0.75, 1.55, 0.08, 8, 0.08), new THREE.MeshPhysicalMaterial({ color: 0x17191e, metalness: 0.85, roughness: 0.25, clearcoat: 1 }));
  body.position.y = 1.05; body.rotation.x = -0.12; body.castShadow = true; phone.add(body);
  const can = document.createElement('canvas'); can.width = 512; can.height = 1060; const stex = new THREE.CanvasTexture(can); stex.colorSpace = THREE.SRGBColorSpace;
  const screen = new THREE.Mesh(new THREE.PlaneGeometry(0.69, 1.47), new THREE.MeshPhysicalMaterial({ color: 0, emissive: 0xffffff, emissiveMap: stex, emissiveIntensity: 0.8, roughness: 0.05, clearcoat: 1 }));
  screen.position.set(0, 1.05, 0.042); screen.rotation.x = -0.12; screen.position.z += 0; phone.add(screen);
  const stand = new THREE.Mesh(new THREE.CylinderGeometry(0.35, 0.42, 0.25, 48), new THREE.MeshStandardMaterial({ ...TEX.brushed, metalness: 1, roughness: 1 })); stand.position.y = 0.125; stand.castShadow = stand.receiveShadow = true; phone.add(stand);
  // shield: hex-patterned fresnel dome
  const shieldM = new THREE.ShaderMaterial({
    transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide,
    uniforms: { uTime: { value: 0 }, uK: { value: 0 }, uHit: { value: 0 } },
    vertexShader: 'varying vec3 vN,vV; varying vec3 vP; void main(){ vec4 w=modelMatrix*vec4(position,1.); vP=position; vN=normalize(mat3(modelMatrix)*normal); vV=normalize(cameraPosition-w.xyz); gl_Position=projectionMatrix*viewMatrix*w; }',
    fragmentShader: `varying vec3 vN,vV,vP; uniform float uTime,uK,uHit;
      float hex(vec2 p){ p.x*=1.1547; p.y+=mod(floor(p.x),2.)*0.5; p=abs(fract(p)-.5); return abs(max(p.x*1.5+p.y,p.y*2.)-1.); }
      void main(){ float f = pow(1.-abs(dot(normalize(vN),normalize(vV))), 2.5);
        vec2 uv = vec2(atan(vP.z,vP.x)*3.0, vP.y*4.0);
        float h = smoothstep(0.08,0.0,hex(uv*2.0));
        float sweep = smoothstep(0.0,0.06, uK*3.2 - (vP.y+1.6)) ;
        float a = (f*1.1 + h*0.12*(0.3+0.7*f) + uHit*h*0.35) * uK * sweep;
        gl_FragColor = vec4(vec3(0.25,0.8,1.0)*a, 1.0); }`,
  });
  const shield = new THREE.Mesh(new THREE.SphereGeometry(1.6, 64, 32), shieldM); shield.position.set(0, 1.0, 0); scene.add(shield);
  // SIM card (gold contacts) with a light chain to the phone — device binding
  const simCan = document.createElement('canvas'); simCan.width = 512; simCan.height = 360;
  { const g = simCan.getContext('2d'); g.fillStyle = '#e9e6df'; roundRect(g, 0, 0, 512, 360, 30); g.fill(); const gg = g.createLinearGradient(120, 90, 300, 270); gg.addColorStop(0, '#f3d27a'); gg.addColorStop(1, '#b8892f'); g.fillStyle = gg; roundRect(g, 120, 90, 180, 170, 20); g.fill(); g.strokeStyle = '#7a5a1a'; g.lineWidth = 5; for (const x of [180, 240]) { g.beginPath(); g.moveTo(x, 90); g.lineTo(x, 260); g.stroke(); } for (const y of [145, 205]) { g.beginPath(); g.moveTo(120, y); g.lineTo(300, y); g.stroke(); } g.fillStyle = '#333'; g.font = '700 44px sans-serif'; g.fillText('SIM', 340, 190); }
  const simTex = new THREE.CanvasTexture(simCan); simTex.colorSpace = THREE.SRGBColorSpace;
  const sim = new THREE.Mesh(new RoundedBoxGeometry(0.5, 0.35, 0.01, 2, 0.004), new THREE.MeshPhysicalMaterial({ map: simTex, roughness: 0.3, metalness: 0.2, clearcoat: 1 }));
  sim.position.set(-1.0, 1.6, 0.6); scene.add(sim);
  const chain = new THREE.InstancedMesh(new THREE.SphereGeometry(0.025, 12, 8), new THREE.MeshStandardMaterial({ color: 0, emissive: 0x6fe0ff, emissiveIntensity: 4 }), 30); scene.add(chain);
  // padlock (brushed steel)
  const lock = new THREE.Group(); lock.position.set(0, 1.05, 0.5); scene.add(lock);
  const lb = new THREE.Mesh(new RoundedBoxGeometry(0.42, 0.34, 0.14, 4, 0.04), new THREE.MeshStandardMaterial({ ...TEX.brushed, metalness: 1, roughness: 1, color: 0xd4af5a })); lock.add(lb);
  const sh = new THREE.Mesh(new THREE.TorusGeometry(0.14, 0.03, 12, 32, Math.PI), new THREE.MeshStandardMaterial({ ...TEX.brushed, metalness: 1, roughness: 1 })); sh.position.y = 0.17; lock.add(sh);
  const kh = new THREE.Mesh(new THREE.CircleGeometry(0.035, 24), new THREE.MeshStandardMaterial({ color: 0x111111 })); kh.position.z = 0.071; lock.add(kh);
  lock.traverse((o) => { o.castShadow = true; });
  // transaction ID panel
  const idTex = textTexture([{ t: 'TXN ID', font: '600 60px sans-serif', fg: '#8fd8ff' }, { t: '4071 2218 9930', font: '700 96px "DejaVu Sans Mono", monospace' }], { w: 1024, h: 300, bg: 'rgba(6,18,30,0.7)', border: '#2fd3ff', radius: 30 });
  const idM = new THREE.MeshBasicMaterial({ map: idTex, transparent: true, opacity: 0, depthWrite: false, color: new THREE.Color(1.3, 1.3, 1.3) });
  const idP = new THREE.Mesh(new THREE.PlaneGeometry(1.2, 0.35), idM); idP.position.set(0.45, 1.95, 0.9); idP.rotation.y = -0.15; idP.scale.setScalar(0.75); scene.add(idP);
  // threats: red sparks fired at the shield, they die at its surface
  const b4 = T.beat(4);
  const tSafe = T.cue(4, 'సేఫేనా', 2), tDev = T.cue(4, 'డివైస్', 5), tPin = T.cue(4, 'PIN', 11), tId = T.cue(4, 'ID', 17), tWarn = T.cue(4, 'గుర్తుంచుకోండి', 19);
  const threats = particles({
    n: 900, seed: 55, color: [1.0, 0.18, 0.1], size: 0.05, gravity: 0, drag: 0,
    emit: (i, r) => { const a = r() * Math.PI * 2, el = (r() - 0.3) * 1.2; const d = V(Math.cos(a) * Math.cos(el), Math.sin(el) * 0.6 + 0.3, Math.sin(a) * Math.cos(el)).normalize(); const start = d.clone().multiplyScalar(6).add(V(0, 1, 0)); const life = (6 - 1.6) / 4; return { te: tDev - 1 + r() * (b4.e - tDev), life, p: [start.x, start.y, start.z], v: [-d.x * 4, -d.y * 4, -d.z * 4], s: 0.7 + r() }; },
  });
  scene.add(threats);
  const hits = particles({
    n: 1800, seed: 56, color: [1.0, 0.45, 0.2], size: 0.025, gravity: -2, drag: 2,
    emit: (i, r) => { const j = Math.floor(i / 2); const rr = rng(55 + j); return { te: 0, life: 0.0001, p: [0, -99, 0], v: [0, 0, 0] }; },
  });
  // deterministic: compute impact points from the threat attributes instead (same PRNG sequence)
  {
    const pa = threats.geometry.attributes.position.array, va = threats.geometry.attributes.aV.array, ta = threats.geometry.attributes.aT.array;
    const hp = hits.geometry.attributes.position.array, hv = hits.geometry.attributes.aV.array, ht = hits.geometry.attributes.aT.array;
    const r = rng(99);
    for (let i = 0; i < 1800; i++) {
      const j = i % 900; const te = ta[j * 2] + ta[j * 2 + 1];
      const ip = V(pa[j * 3] + va[j * 3] * ta[j * 2 + 1], pa[j * 3 + 1] + va[j * 3 + 1] * ta[j * 2 + 1], pa[j * 3 + 2] + va[j * 3 + 2] * ta[j * 2 + 1]);
      const nrm = ip.clone().sub(V(0, 1, 0)).normalize();
      hp.set([ip.x, ip.y, ip.z], i * 3); hv.set([nrm.x * (1 + r() * 2) + (r() - 0.5) * 2, nrm.y * (1 + r() * 2) + r(), nrm.z * (1 + r() * 2) + (r() - 0.5) * 2], i * 3);
      ht[i * 2] = te; ht[i * 2 + 1] = 0.25 + r() * 0.35;
    }
  }
  scene.add(hits);
  const rain = makeRain(5000, [16, 12, 16], [0, 0, -2], 23); rain.material.uniforms.uLamps.value[0].set(0, 9, 1.5, 0.42); scene.add(rain);

  function drawScreen(t) {
    const g = can.getContext('2d'), w = 512, h = 1060;
    g.fillStyle = '#0b1220'; g.fillRect(0, 0, w, h); g.textAlign = 'center'; g.textBaseline = 'middle';
    g.fillStyle = '#fff'; g.font = '700 44px sans-serif'; g.fillText('UPI', w / 2, 120);
    const pk = prog(t, tPin, tPin + 2.5);
    g.fillStyle = '#9aa4b2'; g.font = '600 30px sans-serif'; g.fillText(pk > 0 ? 'ENCRYPTING PIN' : 'DEVICE VERIFIED', w / 2, 760);
    const hexs = '7F3A9C0E51B2D84F'; let s = '';
    for (let i = 0; i < 12; i++) s += pk > i / 12 ? hexs[(i * 7 + Math.floor(t * 12)) % 16] : '•';
    g.fillStyle = pk > 0 ? '#6fe0ff' : '#fff'; g.font = '700 46px "DejaVu Sans Mono", monospace'; g.fillText(s, w / 2, 830);
    g.strokeStyle = t > tDev ? '#27e07a' : '#445'; g.lineWidth = 10; g.beginPath(); g.arc(w / 2, 420, 120, 0, 6.28 * clamp((t - tDev) / 1.2)); g.stroke();
    g.fillStyle = '#fff'; g.font = '800 70px sans-serif'; g.fillText(t > tDev + 1.2 ? '✓' : '', w / 2, 425);
    stex.needsUpdate = true;
  }
  const mirror = new PlanarMirror(renderer, 540, 960, [floorMat]);
  const world = { scene, camera };
  world.mirrorPass = () => mirror.render(scene, camera, [floor]);
  world.update = (t) => {
    floorMat.userData.U.uTime.value = t; rain.material.uniforms.uTime.value = t; cone.material.uniforms.uTime.value = t;
    const sk = ease(t, tSafe - 0.3, tSafe + 1.5);
    shieldM.uniforms.uK.value = sk; shieldM.uniforms.uTime.value = t;
    threats.material.uniforms.uTime.value = t; hits.material.uniforms.uTime.value = t;
    threats.visible = hits.visible = t > tDev - 0.5;
    shieldM.uniforms.uHit.value = 0.25 + 0.2 * Math.sin(t * 9) * (t > tDev ? 1 : 0);
    const dk = ease(t, tDev - 0.2, tDev + 0.8);
    sim.position.set(-1.0, 1.6 + Math.sin(t * 1.2) * 0.04, 0.7); sim.rotation.set(0.2, 0.6 + Math.sin(t * 0.7) * 0.1, 0.1); sim.visible = dk > 0.01; sim.scale.setScalar(dk);
    const m4 = new THREE.Matrix4();
    for (let i = 0; i < 30; i++) { const u = i / 29; const a = sim.position, b = V(-0.2, 1.3, 0.15); const p = a.clone().lerp(b, u); p.y += Math.sin(u * Math.PI) * 0.12; const vis = u < dk * 1.05 ? 1 : 0; const pulse = 1 + 0.5 * Math.sin(t * 8 - u * 12); m4.compose(p, new THREE.Quaternion(), V(vis * pulse, vis * pulse, vis * pulse)); chain.setMatrixAt(i, m4); }
    chain.instanceMatrix.needsUpdate = true;
    const lk = ease(t, tPin - 0.2, tPin + 0.6);
    lock.visible = lk > 0.01; lock.scale.setScalar(0.6 * backOut(lk)); lock.rotation.y = Math.sin(t * 0.8) * 0.3; lock.position.set(0.0, 1.0 + 0.5 * lk, 0.55);
    sh.position.y = 0.17 + 0.06 * (1 - ease(t, tPin + 0.9, tPin + 1.2));
    idM.opacity = ease(t, tId - 0.2, tId + 0.5);
    drawScreen(t);
  };
  world.cameraFor = (t) => {
    const u = prog(t, b4.s, b4.e);
    const a = lerp(-0.35, 0.35, smooth(u));
    const d = lerp(4.6, 3.6, smooth(u)) + (t > tWarn ? -0.6 * ease(t, tWarn, tWarn + 3) : 0);
    camera.position.set(Math.sin(a) * d, 1.35 + 0.2 * Math.sin(u * 3), Math.cos(a) * d);
    camera.lookAt(0, 1.2, 0); camera.fov = 38; camera.updateProjectionMatrix();
    return camera;
  };
  world.exposure = () => 1.1;
  return world;
}

// ==================================================================================== LPG cylinder teaser (beat 6)
function buildCylinder(ctx) {
  const { renderer, T } = ctx;
  const scene = new THREE.Scene();
  const sky = skyEnv(renderer, { top: [0.02, 0.03, 0.06], horizon: [0.25, 0.18, 0.15], sun: [1, 0.6, 0.3], sunDir: [0.5, 0.2, 1], clouds: 0.5 });
  scene.environment = sky.env; scene.environmentIntensity = 0.5;
  scene.background = new THREE.Color(0.02, 0.028, 0.04);
  scene.fog = new THREE.FogExp2(0x0a0f16, 0.06);
  const camera = new THREE.PerspectiveCamera(36, 1080 / 1920, 0.05, 100); scene.add(camera);
  const tile = pbrSet({ size: 512, seed: 91, c1: [90, 70, 55], c2: [140, 110, 85], rough: [0.4, 0.8], normal: 4, base: 4, rep: 6,
    detail: ({ g, gh, size }) => { for (let i = 0; i <= size; i += 128) { g.fillStyle = 'rgba(30,20,15,0.8)'; g.fillRect(i - 2, 0, 4, size); g.fillRect(0, i - 2, size, 4); gh.fillStyle = '#000'; gh.fillRect(i - 2, 0, 4, size); gh.fillRect(0, i - 2, size, 4); } } });
  const floorMat = wetGroundMaterial(tile, { puddle: 0.2, reflStr: 0.9, ripple: 0.3 });
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(30, 30), floorMat); floor.rotation.x = -Math.PI / 2; floor.receiveShadow = true; scene.add(floor);
  const wall = new THREE.Mesh(new THREE.PlaneGeometry(30, 10), new THREE.MeshStandardMaterial({ ...TEX.plaster, roughness: 1, color: 0xb9a990 })); wall.position.set(0, 5, -1.4); wall.receiveShadow = true; scene.add(wall);
  // cylinder: lathe profile, worn red paint
  const prof = [[0, 0.02], [0.14, 0.0], [0.15, 0.02], [0.15, 0.12], [0.145, 0.13], [0.16, 0.14], [0.16, 0.62], [0.15, 0.7], [0.12, 0.76], [0.07, 0.79], [0.04, 0.8], [0.0, 0.8]].map(([x, y]) => new THREE.Vector2(x * 2, y * 2));
  const paint = new THREE.MeshStandardMaterial({ ...TEX.paintRed, metalness: 0.35, roughness: 1 });
  const cyl = new THREE.Mesh(new THREE.LatheGeometry(prof, 96), paint); cyl.castShadow = cyl.receiveShadow = true; scene.add(cyl);
  const steel = new THREE.MeshStandardMaterial({ ...TEX.brushed, metalness: 1, roughness: 1 });
  const brass = new THREE.MeshStandardMaterial({ ...TEX.brushed, color: 0xd8a848, metalness: 1, roughness: 1 });
  const collar = new THREE.Mesh(new THREE.TorusGeometry(0.2, 0.025, 12, 48, Math.PI * 1.4), paint); collar.rotation.x = Math.PI / 2; collar.rotation.z = -0.5; collar.position.y = 1.74; scene.add(collar);
  for (const s of [-1, 1]) { const post = new THREE.Mesh(new THREE.CylinderGeometry(0.02, 0.02, 0.18, 12), paint); post.position.set(s * 0.18, 1.66, 0); scene.add(post); }
  const valve = new THREE.Mesh(new THREE.CylinderGeometry(0.045, 0.055, 0.12, 24), brass); valve.position.y = 1.66; valve.castShadow = true; scene.add(valve);
  const reg = new THREE.Group(); reg.position.set(0, 1.76, 0); scene.add(reg);
  const rb = new THREE.Mesh(new THREE.CylinderGeometry(0.08, 0.08, 0.07, 32), new THREE.MeshPhysicalMaterial({ color: 0x1a1a1a, roughness: 0.3, clearcoat: 1 })); reg.add(rb);
  const knob = new THREE.Mesh(new THREE.CylinderGeometry(0.035, 0.035, 0.04, 20), new THREE.MeshStandardMaterial({ color: 0x222222, roughness: 0.6 })); knob.position.set(0, 0.05, 0); reg.add(knob);
  const hose = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3([V(0.08, 1.76, 0), V(0.35, 1.7, 0.1), V(0.55, 1.2, 0.0), V(0.8, 0.9, -0.5), V(1.0, 1.1, -1.2)]), 64, 0.018, 10), new THREE.MeshStandardMaterial({ color: 0xff6a1a, roughness: 0.45 }));
  hose.castShadow = true; scene.add(hose);
  // pressure gauge on the regulator
  const gCan = document.createElement('canvas'); gCan.width = gCan.height = 256; const gTex = new THREE.CanvasTexture(gCan); gTex.colorSpace = THREE.SRGBColorSpace;
  const gauge = new THREE.Mesh(new THREE.CircleGeometry(0.05, 48), new THREE.MeshPhysicalMaterial({ map: gTex, roughness: 0.1, clearcoat: 1 })); gauge.position.set(0, 0.0, 0.082); reg.add(gauge);
  const gRim = new THREE.Mesh(new THREE.TorusGeometry(0.05, 0.007, 10, 48), steel); gRim.position.z = 0.082; reg.add(gRim);
  function drawGauge(v) { const g = gCan.getContext('2d'); g.fillStyle = '#f2efe6'; g.beginPath(); g.arc(128, 128, 126, 0, 6.28); g.fill(); g.strokeStyle = '#222'; g.lineWidth = 4; for (let i = 0; i <= 10; i++) { const a = Math.PI * 0.75 + (i / 10) * Math.PI * 1.5; g.beginPath(); g.moveTo(128 + Math.cos(a) * 95, 128 + Math.sin(a) * 95); g.lineTo(128 + Math.cos(a) * 115, 128 + Math.sin(a) * 115); g.stroke(); } g.fillStyle = '#c0281c'; g.fillRect(150, 160, 60, 14); g.fillStyle = '#222'; g.font = '700 24px sans-serif'; g.textAlign = 'center'; g.fillText('kg/cm²', 128, 200); const a = Math.PI * 0.75 + v * Math.PI * 1.5; g.strokeStyle = '#c0281c'; g.lineWidth = 6; g.beginPath(); g.moveTo(128, 128); g.lineTo(128 + Math.cos(a) * 100, 128 + Math.sin(a) * 100); g.stroke(); g.fillStyle = '#111'; g.beginPath(); g.arc(128, 128, 10, 0, 6.28); g.fill(); gTex.needsUpdate = true; }
  // lights: warm bulb with volumetric cone, cool rim from the rainy outside
  const bulbM = new THREE.MeshStandardMaterial({ color: 0, emissive: 0xffc27a, emissiveIntensity: 0 });
  const bulb = new THREE.Mesh(new THREE.SphereGeometry(0.07, 24, 16), bulbM); bulb.position.set(0.3, 3.6, 0.2); scene.add(bulb);
  const bl = new THREE.SpotLight(0xffb870, 0, 12, 0.6, 0.5, 1.5); bl.position.copy(bulb.position); bl.target.position.set(0, 0.8, 0); bl.castShadow = true; bl.shadow.mapSize.set(2048, 2048); scene.add(bl, bl.target);
  const bcone = lightCone(3.6, 2.2, [1.0, 0.72, 0.42], 0); bcone.position.copy(bulb.position); scene.add(bcone);
  const rimL = new THREE.DirectionalLight(0x6fa6ff, 1.2); rimL.position.set(-3, 3, 4); scene.add(rimL);
  scene.add(new THREE.HemisphereLight(0x304860, 0x100a06, 0.35));
  const rain = makeRain(6000, [14, 8, 6], [0, 0, 3.5], 31); rain.material.uniforms.uInt.value = 0.25; rain.material.uniforms.uLamps.value[0].set(0.3, 3.6, 0.2, 0.6); scene.add(rain);
  // cold mist hissing from the valve (teaser: liquid under pressure)
  const mist = particles({
    n: 1200, seed: 63, color: [0.75, 0.82, 0.9], size: 0.07, gravity: 0.15, drag: 2.5, additive: true,
    emit: (i, r) => ({ te: T.beat(5).s + 3 + r() * 20, life: 1.2 + r() * 1.2, p: [0.05, 1.72, 0.05], v: [0.6 + r() * 0.6, (r() - 0.3) * 0.5, (r() - 0.5) * 0.6], s: 0.5 + r() * 1.5 }),
  });
  scene.add(mist);
  const mirror = new PlanarMirror(renderer, 540, 960, [floorMat]);
  const b5 = T.beat(5);
  const world = { scene, camera };
  world.mirrorPass = () => mirror.render(scene, camera, [floor]);
  world.update = (t) => {
    floorMat.userData.U.uTime.value = t; rain.material.uniforms.uTime.value = t; mist.material.uniforms.uTime.value = t;
    const f = flicker(t, b5.s + 0.2, 5);
    bulbM.emissiveIntensity = 14 * f; bl.intensity = 60 * f; bcone.material.uniforms.uS.value = 0.22 * f; bcone.material.uniforms.uTime.value = t;
    drawGauge(0.55 + 0.03 * Math.sin(t * 2) + 0.15 * ease(t, b5.s + 4, b5.s + 8));
  };
  world.cameraFor = (t) => {
    const u = prog(t, b5.s, b5.e);
    const a = lerp(0.7, -0.35, smooth(u));
    const d = lerp(3.2, 2.2, smooth(u));
    const ty = lerp(1.0, 1.55, smooth(u));
    camera.position.set(Math.sin(a) * d, lerp(1.2, 1.9, smooth(u)), Math.cos(a) * d);
    camera.lookAt(0, ty, 0); camera.fov = 36; camera.updateProjectionMatrix();
    return camera;
  };
  world.exposure = (t) => 1.0;
  return world;
}

export function buildAll(ctx, worlds) {
  addDecoder(ctx, worlds.street);
  return { network: buildNetwork(ctx), security: buildSecurity(ctx), cylinder: buildCylinder(ctx) };
}

// ==================================================================================== Telugu overlays
export function overlays(T) {
  const c = (k, key, fb, nth = 0) => T.cue(k, key, fb, nth);
  const B = T.beats;
  const O = [];
  const L = (t0, t1, text, x, y, opt = {}) => O.push({ t0, t1, text, x, y, ...opt });
  // beat 1
  O.push({ kind: 'title', t0: 0.3, t1: c(0, 'ఫోన్', 2.6), text: 'స్కాన్ చేస్తే', x: 540, y: 250, size: 110 });
  O.push({ kind: 'title', t0: 0.6, t1: c(0, 'ఫోన్', 2.6), text: 'డబ్బులు ఎలా వెళ్తాయి?', x: 540, y: 390, size: 88 });
  O.push({ kind: 'title', t0: c(0, 'అసలు', 14), t1: B[0].e - 0.1, text: 'అసలు మెకానిజం ఇదే!', x: 540, y: 300, size: 92 });
  // beat 2
  L(c(1, 'డబ్బు', 2.6), c(1, 'కెమెరా', 7.4), 'QR లో డబ్బు ఉండదు', 540, 260, { accent: '#ff6a5a', size: 54 });
  L(c(1, 'టెక్స్ట్', 6), c(1, 'కెమెరా', 7.4) + 1.5, 'కేవలం టెక్స్ట్ మాత్రమే', 540, 390, { size: 44 });
  L(c(1, 'UPI', 13.3), B[1].e - 0.3, 'UPI ID', 250, 1380, { sub: 'ఎవరికి వెళ్లాలి', accent: '#7ee0ff', size: 42 });
  L(c(1, 'పేరు', 14.7), B[1].e - 0.3, 'పేరు', 560, 1500, { sub: 'Ravi Tea Stall', accent: '#ffd479', size: 42 });
  L(c(1, 'కరెన్సీ', 15.2), B[1].e - 0.3, 'కరెన్సీ', 830, 1380, { sub: 'INR', accent: '#9dffb0', size: 42 });
  L(c(1, 'అడ్రస్', 19.7), B[1].e - 0.3, 'QR = డిజిటల్ అడ్రస్ కార్డు', 540, 260, { accent: '#ffc94a', size: 50 });
  // beat 3
  L(c(2, 'రిలే', 3.2), c(2, 'ఎన్‌క్రిప్ట్', 6) + 1.2, 'రిలే రేస్ మొదలు!', 540, 250, { accent: '#2fd3ff', size: 54 });
  L(c(2, 'ఎన్‌క్రిప్ట్', 6) - 0.2, c(2, 'యాప్', 8.5), 'PIN 🔒 ఎన్‌క్రిప్ట్', 540, 380, { size: 44 });
  L(c(2, 'యాప్', 8.5), c(2, 'NPCI', 9.4), '① మీ UPI యాప్', 540, 250, { accent: '#4fb4ff' });
  L(c(2, 'NPCI', 9.4), c(2, 'బ్యాంకుకు', 13), '② NPCI – సెంట్రల్ స్విచ్', 540, 250, { accent: '#38ffd0' });
  L(c(2, 'బ్యాంకుకు', 13.1), c(2, 'వెంటనే', 18), '③ మీ బ్యాంకు', 540, 250, { sub: 'PIN చెక్ ✓  →  డెబిట్', accent: '#ff6a5a' });
  L(c(2, 'వెంటనే', 18), c(2, 'క్రెడిట్', 22.7), '④ షాపు వాళ్ల బ్యాంకు', 540, 250, { accent: '#44ff9a' });
  L(c(2, 'క్రెడిట్', 22.7), B[2].e, '+₹20 క్రెడిట్ ✓', 540, 250, { accent: '#44ff9a', size: 54 });
  // beat 4
  L(c(3, 'స్పీకర్', 2.4), c(3, 'ట్విస్ట్', 6.5) - 0.3, '"₹20 అందాయి"', 540, 300, { accent: '#44ff9a', size: 54 });
  L(c(3, 'కదలలేదు', 10.4), c(3, 'లెడ్జర్లలో', 12.6) + 2, 'నిజమైన డబ్బు ఇంకా కదలలేదు!', 540, 260, { accent: '#ffc94a', size: 48 });
  L(c(3, 'లెడ్జర్లలో', 12.6), c(3, 'లక్షల', 17), 'లెడ్జర్‌లో ఎంట్రీలు మాత్రమే', 540, 390, { size: 42 });
  L(c(3, 'లక్షల', 17), c(3, 'RBI', 23.3), 'లక్షల లావాదేవీలు → నెట్టింగ్', 540, 260, { accent: '#38ffd0', size: 46 });
  L(c(3, 'RBI', 23.3), B[3].e, 'RBI సెటిల్‌మెంట్ అకౌంట్లు', 540, 260, { accent: '#ffc94a', size: 48 });
  // beat 5
  L(c(4, 'మూడు', 3), c(4, 'డివైస్', 5), 'UPI కి 3 కవచాలు', 540, 250, { accent: '#2fd3ff', size: 54 });
  L(c(4, 'డివైస్', 5), c(4, 'రెండు', 10), '① డివైస్ బైండింగ్', 540, 250, { sub: 'ఫోన్ + SIM నంబర్', accent: '#6fe0ff' });
  L(c(4, 'రెండు', 10), c(4, 'మూడు', 16, 1), '② UPI PIN', 540, 250, { sub: 'ఎన్‌క్రిప్ట్ – బ్యాంకుకు మాత్రమే', accent: '#ffd479' });
  L(c(4, 'మూడు', 16, 1), c(4, 'గుర్తుంచుకోండి', 19), '③ ప్రత్యేక ట్రాన్సాక్షన్ ID', 540, 250, { accent: '#9dffb0' });
  L(c(4, 'తీసుకోవడానికి', 20.5), B[4].e, 'డబ్బు తీసుకోవడానికి PIN అవసరం లేదు', 540, 250, { accent: '#ff6a5a', size: 42 });
  L(c(4, 'అడిగితే', 23.5), B[4].e, 'PIN అడిగితే = మీ డబ్బు పంపడానికే!', 540, 380, { accent: '#ff3a2a', size: 44 });
  // beat 6
  L(c(5, 'వ్యవస్థ', 3), c(5, 'వీడియోలో', 5), 'ఒక స్కాన్ వెనుక పెద్ద వ్యవస్థ', 540, 260, { accent: '#2fd3ff', size: 46 });
  O.push({ kind: 'title', t0: c(5, 'వీడియోలో', 5), t1: c(5, 'సబ్‌స్క్రైబ్', 12) - 0.2, text: 'నెక్స్ట్ వీడియో', x: 540, y: 250, size: 76, fg: '#ffd9a0' });
  O.push({ kind: 'title', t0: c(5, 'LPG', 5.8), t1: c(5, 'సబ్‌స్క్రైబ్', 12) - 0.2, text: 'LPG సిలిండర్ సైన్స్', x: 540, y: 370, size: 84 });
  O.push({ kind: 'title', t0: c(5, 'Vishleshana', 11), t1: B[5].e, text: 'The Vishleshana', x: 540, y: 290, size: 100, fg: '#ffffff', glow: 'rgba(47,211,255,0.9)' });
  L(c(5, 'సబ్‌స్క్రైబ్', 12), B[5].e, '🔔 సబ్‌స్క్రైబ్ చేయండి', 540, 430, { accent: '#ff3a2a', size: 50 });
  return O;
}
