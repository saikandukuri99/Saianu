// World A: rainy dusk street with a tea stall (beats 1, 2, 4a). Road along -Z, stall on the right (x > 6).
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { rng, hash, clamp, smooth, prog, ease, lerp, backOut, flicker, TEX, pbrSet, textTexture, roundRect, skyEnv, wetGroundMaterial, PlanarMirror, makeRain, lightCone, particles } from './core.js';

const V = (x, y, z) => new THREE.Vector3(x, y, z);

function qrCanvas(qr, px = 1024, withFrame = true) {
  const c = document.createElement('canvas'); c.width = px; c.height = Math.round(px * 1.45);
  const g = c.getContext('2d');
  g.fillStyle = '#f4f1ea'; g.fillRect(0, 0, c.width, c.height);
  if (withFrame) {
    g.fillStyle = '#1d3b5c'; g.fillRect(0, 0, c.width, px * 0.2);
    g.fillStyle = '#fff'; g.font = `700 ${px * 0.085}px "Noto Sans Telugu", sans-serif`; g.textAlign = 'center'; g.textBaseline = 'middle';
    g.fillText('SCAN & PAY', c.width / 2, px * 0.1);
  }
  const n = qr.n, q = 4, cell = (px * 0.8) / (n + q * 2), ox = px * 0.1 + q * cell, oy = px * 0.25 + q * cell;
  g.fillStyle = '#fff'; g.fillRect(px * 0.1, px * 0.25, px * 0.8, px * 0.8);
  g.fillStyle = '#111';
  for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) if (qr.d[y * n + x]) g.fillRect(ox + x * cell, oy + y * cell, cell + 0.6, cell + 0.6);
  g.fillStyle = '#222'; g.font = `600 ${px * 0.06}px "Noto Sans Telugu", sans-serif`; g.textAlign = 'center';
  g.fillText('Ravi Tea Stall', c.width / 2, px * 1.15);
  g.fillStyle = '#555'; g.font = `500 ${px * 0.045}px "Noto Sans Telugu", sans-serif`;
  g.fillText('ravi.teastall@examplebank', c.width / 2, px * 1.24);
  g.fillStyle = '#1d3b5c'; g.font = `700 ${px * 0.05}px sans-serif`; g.fillText('UPI', c.width / 2, px * 1.36);
  return { c, cell: cell / px, ox: ox / px, oy: oy / px };
}

export function buildStreet(ctx) {
  const { renderer, T, qr } = ctx;
  const scene = new THREE.Scene();
  const sky = skyEnv(renderer, { top: [0.025, 0.045, 0.09], horizon: [0.42, 0.3, 0.3], sun: [0.8, 0.42, 0.25], sunDir: [-0.2, 0.05, -1], clouds: 0.85 });
  scene.environment = sky.env;
  scene.environmentIntensity = 0.55;
  scene.background = new THREE.Color(0.05, 0.065, 0.09);
  scene.fog = new THREE.FogExp2(0x1a222c, 0.028);
  const camera = new THREE.PerspectiveCamera(40, 1080 / 1920, 0.05, 300);
  const R = rng(777);

  // --- lights: low cool key (moonlit overcast) with soft shadows + warm fills
  const key = new THREE.DirectionalLight(0x9fb6d8, 0.9);
  key.position.set(-12, 22, 10); key.castShadow = true;
  key.shadow.mapSize.set(2048, 2048); key.shadow.camera.left = -14; key.shadow.camera.right = 14;
  key.shadow.camera.top = 14; key.shadow.camera.bottom = -14; key.shadow.camera.far = 60; key.shadow.bias = -0.0004; key.shadow.radius = 4;
  key.target.position.set(4, 0, -2); scene.add(key, key.target);
  scene.add(new THREE.HemisphereLight(0x6d83a3, 0x1a1512, 0.35));

  // --- ground: wet asphalt road + sidewalks
  const road = wetGroundMaterial(TEX.asphalt, { puddle: 0.2 });
  const ground = new THREE.Mesh(new THREE.PlaneGeometry(60, 200), road);
  ground.rotation.x = -Math.PI / 2; ground.position.z = -60; ground.receiveShadow = true; scene.add(ground);
  const walkSet = pbrSet({ size: 512, seed: 71, c1: [70, 68, 64], c2: [120, 116, 108], rough: [0.7, 0.95], normal: 4, base: 8, rep: 10,
    detail: ({ g, gh, size }) => { for (let i = 0; i < size; i += 64) { g.fillStyle = 'rgba(20,20,20,0.6)'; g.fillRect(i, 0, 2, size); g.fillRect(0, i, size, 2); gh.fillStyle = 'rgba(0,0,0,0.9)'; gh.fillRect(i, 0, 2, size); gh.fillRect(0, i, size, 2); } } });
  const walkMat = wetGroundMaterial(walkSet, { puddle: 0.08, reflStr: 0.7 });
  const walks = [];
  for (const sx of [-1, 1]) {
    const w = new THREE.Mesh(new THREE.BoxGeometry(3.2, 0.16, 200), walkMat);
    w.position.set(sx * 5.6, 0.08, -60); w.receiveShadow = true; scene.add(w); walks.push(w);
    const curb = new THREE.Mesh(new THREE.BoxGeometry(0.18, 0.2, 200), new THREE.MeshStandardMaterial({ color: 0x8c8880, roughness: 0.6 }));
    curb.position.set(sx * 4.05, 0.1, -60); curb.receiveShadow = true; scene.add(curb);
  }
  // lane markings (worn paint)
  const dash = new THREE.InstancedMesh(new THREE.PlaneGeometry(0.15, 2.4), new THREE.MeshStandardMaterial({ color: 0xbdb8a6, roughness: 0.5, transparent: true, opacity: 0.75 }), 40);
  for (let i = 0; i < 40; i++) { const m = new THREE.Matrix4().makeRotationX(-Math.PI / 2); m.setPosition(0, 0.005, 15 - i * 5); dash.setMatrixAt(i, m); }
  scene.add(dash);

  // --- procedural instanced buildings (layer 1): seeded widths, heights, tints
  const plasterMat = new THREE.MeshStandardMaterial({ ...TEX.plaster, roughness: 1, metalness: 0 });
  const NB = 56, bGeo = new THREE.BoxGeometry(1, 1, 1);
  const bld = new THREE.InstancedMesh(bGeo, plasterMat, NB);
  const winMat = new THREE.MeshStandardMaterial({ color: 0x111111, emissive: 0xffc98a, emissiveIntensity: 1, roughness: 0.2 });
  const wins = new THREE.InstancedMesh(new THREE.PlaneGeometry(0.9, 1.1), winMat, 420);
  const awnMat = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.5, metalness: 0.3 });
  const awn = new THREE.InstancedMesh(new THREE.BoxGeometry(1, 0.05, 1.6), awnMat, NB);
  const tints = [[0.95, 0.9, 0.78], [0.78, 0.86, 0.9], [0.92, 0.8, 0.72], [0.85, 0.9, 0.75], [0.96, 0.95, 0.9], [0.9, 0.75, 0.7]];
  const awnCols = [[0.15, 0.35, 0.6], [0.6, 0.15, 0.12], [0.2, 0.45, 0.25], [0.75, 0.55, 0.12], [0.35, 0.35, 0.4]];
  const shopFronts = [];
  let wi = 0, bi = 0;
  for (const sx of [-1, 1]) {
    let z = 22;
    while (z > -130 && bi < NB) {
      const w = 4 + R() * 5, h = 5 + R() * 9, d = 8;
      const m = new THREE.Matrix4().compose(V(sx * (7.2 + d / 2), h / 2, z - w / 2), new THREE.Quaternion(), V(d, h, w - 0.15));
      bld.setMatrixAt(bi, m);
      const tc = tints[Math.floor(R() * tints.length)]; bld.setColorAt(bi, new THREE.Color(...tc));
      const ac = awnCols[Math.floor(R() * awnCols.length)];
      const am = new THREE.Matrix4().compose(V(sx * 6.5, 2.75, z - w / 2), new THREE.Quaternion().setFromEuler(new THREE.Euler(0, 0, sx * 0.18)), V(1, 1, w * 0.9));
      awn.setMatrixAt(bi, am); awn.setColorAt(bi, new THREE.Color(...ac));
      shopFronts.push({ sx, z: z - w / 2, w, h, seed: bi });
      for (let fl = 1; fl < Math.floor(h / 3); fl++) for (let k = 0; k < Math.floor(w / 1.8); k++) {
        if (wi >= 420) break;
        const wm = new THREE.Matrix4().compose(V(sx * 7.18, fl * 3 + 1.2, z - 0.9 - k * 1.8), new THREE.Quaternion().setFromEuler(new THREE.Euler(0, -sx * Math.PI / 2, 0)), V(1, 1, 1));
        wins.setMatrixAt(wi, wm);
        const lit = R() < 0.45 ? (R() < 0.7 ? [1.0, 0.72, 0.4] : [0.6, 0.8, 1.0]) : [0.02, 0.02, 0.025];
        wins.setColorAt(wi, new THREE.Color(...lit).multiplyScalar(0.6 + R() * 0.8)); wi++;
      }
      z -= w; bi++;
    }
  }
  bld.count = bi; awn.count = bi; wins.count = wi;
  bld.castShadow = bld.receiveShadow = true; awn.castShadow = true;
  winMat.emissive.set(0xffffff);
  scene.add(bld, wins, awn);

  // --- shop boards (emissive, flicker on at dusk) — generic names, no real brands
  const boardNames = ['మొబైల్స్', 'KIRANA STORE', 'టిఫిన్ సెంటర్', 'MEDICALS', 'ఫ్యాన్సీ స్టోర్', 'XEROX', 'స్వీట్స్', 'HARDWARE', 'FRUITS', 'బేకరీ', 'TAILORS', 'ELECTRICALS'];
  const boardCols = ['#1e5fa8', '#b5261e', '#1f7a45', '#d9a21b', '#6b2d8f', '#0f7f8a'];
  const boards = [];
  shopFronts.forEach((s, i) => {
    if (s.sx > 0 && Math.abs(s.z) < 2.5) return; // tea stall slot
    if (i % 1 !== 0) return;
    const name = boardNames[i % boardNames.length];
    const tex = textTexture(name, { w: 1024, h: 220, bg: boardCols[i % boardCols.length], fg: '#fff8e0', font: '700 120px "Noto Sans Telugu", sans-serif', radius: 10 });
    const mat = new THREE.MeshStandardMaterial({ map: tex, emissiveMap: tex, emissive: 0xffffff, emissiveIntensity: 0, roughness: 0.4 });
    const b = new THREE.Mesh(new THREE.PlaneGeometry(Math.min(s.w * 0.85, 4.2), 0.9), mat);
    b.position.set(s.sx * 7.12, 3.5, s.z); b.rotation.y = -s.sx * Math.PI / 2; scene.add(b);
    boards.push({ mat, seed: i, on: 0.8 + hash(i) * 2.2 });
  });

  // --- tea stall (hero) -------------------------------------------------------
  const stall = new THREE.Group(); scene.add(stall);
  const woodMat = new THREE.MeshStandardMaterial({ ...TEX.wood, roughness: 1 });
  const counter = new THREE.Mesh(new THREE.BoxGeometry(0.75, 1.0, 3.4), woodMat);
  counter.position.set(6.45, 0.66, 0); counter.castShadow = counter.receiveShadow = true; stall.add(counter);
  const top = new THREE.Mesh(new THREE.BoxGeometry(0.85, 0.05, 3.5), new THREE.MeshStandardMaterial({ color: 0x3a3a3c, roughness: 0.25, metalness: 0.1, normalMap: TEX.asphalt.normalMap, normalScale: new THREE.Vector2(0.2, 0.2) }));
  top.position.set(6.45, 1.185, 0); top.receiveShadow = top.castShadow = true; stall.add(top);
  const interior = new THREE.Mesh(new THREE.BoxGeometry(3.5, 3.2, 4), new THREE.MeshStandardMaterial({ color: 0x8a6e52, roughness: 0.9, side: THREE.BackSide, map: TEX.plaster.map }));
  interior.position.set(8.9, 1.6, 0); stall.add(interior);
  // shelves with packets
  const pk = new THREE.InstancedMesh(new THREE.BoxGeometry(0.16, 0.24, 0.1), new THREE.MeshStandardMaterial({ roughness: 0.5 }), 90);
  const pcol = [0xd6372b, 0xf2c230, 0x2a7fd4, 0x3da35d, 0xee7a1f, 0xffffff];
  for (let i = 0; i < 90; i++) { const row = Math.floor(i / 30), k = i % 30; const m = new THREE.Matrix4().makeTranslation(10.5, 1.2 + row * 0.55, -1.7 + k * 0.118); pk.setMatrixAt(i, m); pk.setColorAt(i, new THREE.Color(pcol[Math.floor(hash(i * 3.3) * pcol.length)])); }
  stall.add(pk);
  for (let row = 0; row < 3; row++) { const sh = new THREE.Mesh(new THREE.BoxGeometry(0.3, 0.03, 3.8), woodMat); sh.position.set(10.5, 1.06 + row * 0.55, 0); stall.add(sh); }
  // tube light (emissive with flicker) + its real light
  const tubeMat = new THREE.MeshStandardMaterial({ color: 0xffffff, emissive: 0xdfefff, emissiveIntensity: 0 });
  const tube = new THREE.Mesh(new THREE.CylinderGeometry(0.025, 0.025, 1.2, 12), tubeMat); tube.rotation.x = Math.PI / 2; tube.position.set(10.6, 2.9, 0); stall.add(tube);
  const tubeLight = new THREE.PointLight(0xe6f0ff, 0, 9, 1.6); tubeLight.position.set(9.6, 2.6, 0); stall.add(tubeLight);
  const warm = new THREE.PointLight(0xffa860, 0, 6, 1.8); warm.position.set(6.9, 2.2, 0.2); stall.add(warm);
  // tin awning (corrugated normal) over the counter
  const tinSet = pbrSet({ size: 256, seed: 81, c1: [110, 112, 115], c2: [150, 150, 150], rough: [0.35, 0.6], normal: 8, octaves: 3, base: 2,
    detail: ({ g, gh, size }) => { for (let x = 0; x < size; x += 16) { const gg = gh.createLinearGradient(x, 0, x + 16, 0); gg.addColorStop(0, '#000'); gg.addColorStop(0.5, '#fff'); gg.addColorStop(1, '#000'); gh.fillStyle = gg; gh.fillRect(x, 0, 16, size); g.fillStyle = `rgba(90,60,40,${0.1 + hash(x) * 0.2})`; g.fillRect(x, hash(x + 1) * size, 16, 40); } } });
  const tin = new THREE.Mesh(new THREE.BoxGeometry(2.2, 0.03, 4.4), new THREE.MeshStandardMaterial({ ...tinSet, metalness: 0.8, roughness: 1 }));
  tin.position.set(6.2, 2.75, 0); tin.rotation.z = 0.2; tin.castShadow = true; stall.add(tin);
  // stall signboard (Telugu)
  const signTex = textTexture([{ t: 'శ్రీ లక్ష్మి టీ స్టాల్', font: '800 150px "Noto Sans Telugu", sans-serif', fg: '#fff3c4' }], { w: 1400, h: 300, bg: '#8c1c13', radius: 14 });
  const signMat = new THREE.MeshStandardMaterial({ map: signTex, emissiveMap: signTex, emissive: 0xffffff, emissiveIntensity: 0, roughness: 0.4 });
  const sign = new THREE.Mesh(new THREE.PlaneGeometry(3.8, 0.8), signMat); sign.position.set(7.05, 3.45, 0); sign.rotation.y = -Math.PI / 2; stall.add(sign);
  // steel kettle (lathe) on a stove, brushed metal
  const kProf = [[0, 0], [0.13, 0], [0.15, 0.04], [0.16, 0.16], [0.13, 0.27], [0.06, 0.31], [0.04, 0.36], [0, 0.37]].map(([x, y]) => new THREE.Vector2(x, y));
  const steel = new THREE.MeshStandardMaterial({ ...TEX.brushed, metalness: 1, roughness: 1, envMapIntensity: 1.3 });
  const kettle = new THREE.Mesh(new THREE.LatheGeometry(kProf, 48), steel); kettle.position.set(6.55, 1.3, -1.05); kettle.castShadow = true; stall.add(kettle);
  const spout = new THREE.Mesh(new THREE.CylinderGeometry(0.015, 0.03, 0.22, 12), steel); spout.position.set(6.4, 1.45, -1.05); spout.rotation.z = 0.9; stall.add(spout);
  const stove = new THREE.Mesh(new THREE.CylinderGeometry(0.18, 0.2, 0.1, 24), new THREE.MeshStandardMaterial({ color: 0x222222, metalness: 0.7, roughness: 0.4 })); stove.position.set(6.55, 1.25, -1.05); stall.add(stove);
  // glass jars with biscuits + tea glasses (clear glass with env reflections)
  const glass = new THREE.MeshPhysicalMaterial({ color: 0xffffff, metalness: 0, roughness: 0.05, transparent: true, opacity: 0.22, envMapIntensity: 2, clearcoat: 1, side: THREE.DoubleSide });
  for (let j = 0; j < 3; j++) {
    const jar = new THREE.Mesh(new THREE.CylinderGeometry(0.12, 0.12, 0.34, 32), glass); jar.position.set(6.6, 1.38, 0.95 + j * 0.27); stall.add(jar);
    const bis = new THREE.Mesh(new THREE.CylinderGeometry(0.1, 0.1, 0.22, 20), new THREE.MeshStandardMaterial({ color: [0xc98a3a, 0xe3c070, 0x8a4a22][j], roughness: 0.8 })); bis.position.set(6.6, 1.33, 0.95 + j * 0.27); stall.add(bis);
  }
  const teaGeo = new THREE.CylinderGeometry(0.035, 0.028, 0.1, 20);
  for (let j = 0; j < 3; j++) {
    const g1 = new THREE.Mesh(teaGeo, glass); g1.position.set(6.3, 1.26, -0.5 + j * 0.1); stall.add(g1);
    const tea = new THREE.Mesh(new THREE.CylinderGeometry(0.031, 0.027, 0.07, 20), new THREE.MeshStandardMaterial({ color: 0x9a5a2a, roughness: 0.15 })); tea.position.set(6.3, 1.245, -0.5 + j * 0.1); stall.add(tea);
  }
  // QR standee: acrylic stand with printed card (clearcoat plastic, smudged)
  const qc = qrCanvas(qr);
  const qrTex = new THREE.CanvasTexture(qc.c); qrTex.colorSpace = THREE.SRGBColorSpace; qrTex.anisotropy = 8;
  const standee = new THREE.Group(); standee.position.set(6.2, 1.21, 0.25); standee.rotation.y = -Math.PI / 2 + 0.12; stall.add(standee);
  const card = new THREE.Mesh(new THREE.PlaneGeometry(0.2, 0.29), new THREE.MeshPhysicalMaterial({ map: qrTex, roughness: 0.35, clearcoat: 1, clearcoatRoughness: 0.08, clearcoatRoughnessMap: TEX.brushed.roughnessMap }));
  card.position.set(0, 0.16, 0); card.rotation.x = -0.12; standee.add(card);
  const frame = new THREE.Mesh(new RoundedBoxGeometry(0.22, 0.31, 0.012, 3, 0.006), new THREE.MeshPhysicalMaterial({ color: 0xffffff, transparent: true, opacity: 0.25, roughness: 0.05, clearcoat: 1 }));
  frame.position.copy(card.position); frame.position.z -= 0.004; frame.rotation.x = -0.12; standee.add(frame);
  const foot = new THREE.Mesh(new RoundedBoxGeometry(0.2, 0.02, 0.08, 2, 0.008), new THREE.MeshStandardMaterial({ color: 0x1d3b5c, roughness: 0.4 })); foot.position.set(0, 0.01, 0.02); standee.add(foot);
  standee.traverse((o) => { o.castShadow = true; });
  // soundbox speaker with LED ring
  const sbox = new THREE.Group(); sbox.position.set(6.25, 1.21, 0.62); stall.add(sbox);
  const sb = new THREE.Mesh(new RoundedBoxGeometry(0.12, 0.16, 0.12, 4, 0.025), new THREE.MeshStandardMaterial({ color: 0x1a1a1c, roughness: 0.35 })); sb.position.y = 0.08; sb.castShadow = true; sbox.add(sb);
  const ledMat = new THREE.MeshStandardMaterial({ color: 0x000000, emissive: 0x33ff88, emissiveIntensity: 0 });
  const led = new THREE.Mesh(new THREE.TorusGeometry(0.035, 0.005, 8, 32), ledMat); led.position.set(-0.061, 0.1, 0); led.rotation.y = Math.PI / 2; sbox.add(led);
  const grille = new THREE.Mesh(new THREE.CircleGeometry(0.03, 24), new THREE.MeshStandardMaterial({ color: 0x0c0c0c, roughness: 0.9, normalMap: TEX.fabric.normalMap })); grille.position.set(-0.0605, 0.1, 0); grille.rotation.y = -Math.PI / 2; sbox.add(grille);

  // --- streetlamps (left side) with spot lights, emissive heads and volumetric cones
  const lampXs = [[-6.6, 6], [-6.6, -14], [-6.6, -34], [6.6, -24], [-6.6, -54]];
  const poleMat = new THREE.MeshStandardMaterial({ color: 0x3b3f44, metalness: 0.6, roughness: 0.55 });
  const poles = new THREE.InstancedMesh(new THREE.CylinderGeometry(0.07, 0.1, 7.5, 12), poleMat, lampXs.length);
  const arms = new THREE.InstancedMesh(new THREE.BoxGeometry(2.2, 0.08, 0.08), poleMat, lampXs.length);
  const headMat = new THREE.MeshStandardMaterial({ color: 0x222222, emissive: 0xffb866, emissiveIntensity: 0 });
  const heads = new THREE.InstancedMesh(new THREE.BoxGeometry(0.55, 0.08, 0.25), headMat, lampXs.length);
  const lamps = [];
  lampXs.forEach(([x, z], i) => {
    const s = Math.sign(x);
    poles.setMatrixAt(i, new THREE.Matrix4().makeTranslation(x, 3.75, z));
    arms.setMatrixAt(i, new THREE.Matrix4().makeTranslation(x - s * 1.0, 7.4, z));
    const hp = V(x - s * 1.9, 7.35, z);
    heads.setMatrixAt(i, new THREE.Matrix4().makeTranslation(hp.x, hp.y, hp.z));
    const cone = lightCone(7.3, 3.2, [1.0, 0.72, 0.42], 0.0); cone.position.copy(hp); scene.add(cone);
    let spot = null;
    if (i < 3) { spot = new THREE.SpotLight(0xffb870, 0, 22, 0.55, 0.6, 1.5); spot.position.copy(hp); spot.target.position.set(hp.x, 0, hp.z); scene.add(spot, spot.target); }
    lamps.push({ hp, cone, spot, seed: i, on: 0.4 + i * 0.35 });
  });
  poles.castShadow = true; scene.add(poles, arms, heads);
  // sagging overhead wires (catenaries) merged into one mesh
  const wireGeos = [];
  for (let k = 0; k < 4; k++) for (let i = 0; i < lampXs.length - 1; i++) {
    const a = V(-6.6 + k * 0.15, 7.0 - k * 0.25, lampXs[i][1]), b = V(-6.6 + k * 0.15, 7.0 - k * 0.25, a.z - 20);
    const pts = []; for (let s = 0; s <= 16; s++) { const u = s / 16; pts.push(V(a.x, a.y - Math.sin(u * Math.PI) * 0.6, lerp(a.z, b.z, u))); }
    wireGeos.push(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 24, 0.012, 4));
  }
  for (let i = 0; i < 5; i++) { const z = 2 - i * 17; const pts = []; for (let s = 0; s <= 16; s++) { const u = s / 16; pts.push(V(lerp(-6.6, 7.2, u), 7.6 - Math.sin(u * Math.PI) * 0.9, z)); } wireGeos.push(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 24, 0.012, 4)); }
  const wireMat = new THREE.MeshStandardMaterial({ color: 0x111111, roughness: 0.6 });
  for (const wg of wireGeos) scene.add(new THREE.Mesh(wg, wireMat));

  // --- parked two-wheelers (instanced wheels + bodies), left sidewalk edge
  const NPB = 9;
  const wheelGeo = new THREE.TorusGeometry(0.28, 0.07, 10, 24);
  const wheels = new THREE.InstancedMesh(wheelGeo, new THREE.MeshStandardMaterial({ color: 0x151515, roughness: 0.85 }), NPB * 2);
  const bodies = new THREE.InstancedMesh(new RoundedBoxGeometry(1.2, 0.45, 0.32, 3, 0.1), new THREE.MeshPhysicalMaterial({ roughness: 0.3, metalness: 0.4, clearcoat: 1 }), NPB);
  const bcol = [0x8a1212, 0x101010, 0x1f3e7a, 0xd8d8d8, 0x3a3a3a];
  for (let i = 0; i < NPB; i++) {
    const z = 3 - i * 2.2 - (i > 3 ? 8 : 0), x = -4.6, yaw = 0.5 + (hash(i) - 0.5) * 0.3;
    const q = new THREE.Quaternion().setFromEuler(new THREE.Euler(0, yaw + Math.PI / 2, 0));
    for (let k = 0; k < 2; k++) {
      const off = V(k ? 0.55 : -0.55, 0, 0).applyQuaternion(q);
      wheels.setMatrixAt(i * 2 + k, new THREE.Matrix4().compose(V(x + off.x, 0.43, z + off.z), q, V(1, 1, 1)));
    }
    bodies.setMatrixAt(i, new THREE.Matrix4().compose(V(x, 0.82, z), q, V(1, 1, 1)));
    bodies.setColorAt(i, new THREE.Color(bcol[i % bcol.length]));
  }
  wheels.castShadow = bodies.castShadow = true; scene.add(wheels, bodies);

  // --- moving vehicles: a car with headlights and a bike that splashes toward camera
  const car = new THREE.Group(); scene.add(car);
  const paint = new THREE.MeshPhysicalMaterial({ color: 0xcfd3d6, metalness: 0.6, roughness: 0.32, clearcoat: 1, clearcoatRoughness: 0.05 });
  const cb = new THREE.Mesh(new RoundedBoxGeometry(1.8, 0.7, 4.2, 4, 0.2), paint); cb.position.y = 0.65; car.add(cb);
  const cab = new THREE.Mesh(new RoundedBoxGeometry(1.6, 0.55, 2.2, 4, 0.2), new THREE.MeshPhysicalMaterial({ color: 0x0a0d12, metalness: 0.2, roughness: 0.05, clearcoat: 1 })); cab.position.set(0, 1.2, -0.2); car.add(cab);
  const hlMat = new THREE.MeshStandardMaterial({ color: 0x000000, emissive: 0xfff2d6, emissiveIntensity: 30 });
  const tlMat = new THREE.MeshStandardMaterial({ color: 0x000000, emissive: 0xff1a0a, emissiveIntensity: 12 });
  for (const sx of [-0.6, 0.6]) {
    const h = new THREE.Mesh(new THREE.BoxGeometry(0.35, 0.12, 0.05), hlMat); h.position.set(sx, 0.75, 2.11); car.add(h);
    const tl = new THREE.Mesh(new THREE.BoxGeometry(0.35, 0.12, 0.05), tlMat); tl.position.set(sx, 0.8, -2.11); car.add(tl);
  }
  for (const [x, z] of [[-0.8, 1.3], [0.8, 1.3], [-0.8, -1.3], [0.8, -1.3]]) { const w = new THREE.Mesh(new THREE.CylinderGeometry(0.33, 0.33, 0.22, 20), new THREE.MeshStandardMaterial({ color: 0x111111, roughness: 0.8 })); w.rotation.z = Math.PI / 2; w.position.set(x, 0.33, z); car.add(w); }
  const carBeam = lightCone(9, 2.6, [1.0, 0.95, 0.85], 0.0); carBeam.rotation.x = -Math.PI / 2 + 0.08; carBeam.position.set(0, 0.75, 2.2); car.add(carBeam);
  const carSpot = new THREE.SpotLight(0xfff0d0, 0, 30, 0.45, 0.5, 1.2); carSpot.position.set(0, 0.8, 2.2); carSpot.target.position.set(0, 0, 14); car.add(carSpot, carSpot.target);
  car.traverse((o) => { if (o.isMesh) o.castShadow = true; });

  const bike = new THREE.Group(); scene.add(bike);
  const bb = new THREE.Mesh(new RoundedBoxGeometry(0.34, 0.5, 1.3, 3, 0.12), new THREE.MeshPhysicalMaterial({ color: 0x141414, metalness: 0.5, roughness: 0.3, clearcoat: 1 })); bb.position.y = 0.75; bike.add(bb);
  for (const z of [-0.6, 0.6]) { const w = new THREE.Mesh(new THREE.TorusGeometry(0.3, 0.08, 10, 24), new THREE.MeshStandardMaterial({ color: 0x111111, roughness: 0.8 })); w.rotation.y = Math.PI / 2; w.position.set(0, 0.38, z); bike.add(w); }
  const rider = new THREE.Mesh(new THREE.CapsuleGeometry(0.22, 0.55, 6, 12), new THREE.MeshStandardMaterial({ color: 0x1c3550, roughness: 0.35, metalness: 0.0, normalMap: TEX.fabric.normalMap })); rider.position.set(0, 1.35, -0.1); rider.rotation.x = 0.35; bike.add(rider);
  const helmet = new THREE.Mesh(new THREE.SphereGeometry(0.17, 24, 16), new THREE.MeshPhysicalMaterial({ color: 0xb01010, roughness: 0.15, clearcoat: 1 })); helmet.position.set(0, 1.85, 0.05); bike.add(helmet);
  const bhl = new THREE.Mesh(new THREE.CircleGeometry(0.07, 20), hlMat); bhl.position.set(0, 0.95, 0.67); bike.add(bhl);
  const bikeBeam = lightCone(7, 1.7, [1.0, 0.95, 0.85], 0.0); bikeBeam.rotation.x = -Math.PI / 2 + 0.12; bikeBeam.position.set(0, 0.95, 0.7); bike.add(bikeBeam);
  bike.traverse((o) => { if (o.isMesh) o.castShadow = true; });

  // bike pass timing (beat 1, early) — bike rides toward camera along x=2.2 and through a puddle at z≈8
  const tB0 = T.beat(0).s + 1.2, tB1 = tB0 + 2.6, bikeZ = (t) => lerp(-40, 22, prog(t, tB0, tB1));
  const splashZ = 8, tSplash = lerp(tB0, tB1, (splashZ + 40) / 62);
  const splash = particles({
    n: 1400, seed: 9, color: [0.55, 0.62, 0.72], size: 0.02, additive: true, drag: 1.2,
    emit: (i, r) => { const te = tSplash - 0.35 + r() * 0.7; const zz = splashZ + (te - tSplash) * (62 / 2.6); return { te, life: 0.5 + r() * 0.6, p: [2.2 + (r() - 0.5) * 0.3, 0.05, zz], v: [1.2 + r() * 3.5, 1.2 + r() * 2.8, 2 + r() * 3], s: 0.5 + r() * 1.5 }; },
  });
  const mist = particles({
    n: 700, seed: 10, color: [0.35, 0.4, 0.48], size: 0.12, additive: true, gravity: -0.4, drag: 2.0,
    emit: (i, r) => { const te = tB0 + r() * 2.6; return { te, life: 0.8 + r() * 0.8, p: [2.2 + (r() - 0.5) * 0.4, 0.2, bikeZ(te) - 0.6], v: [(r() - 0.5) * 0.8, 0.4 + r() * 0.5, (r() - 0.5) * 0.8], s: 0.6 + r() }; },
  });
  scene.add(splash, mist);

  // --- rain & drips off the awning edge
  const rain = makeRain(12000, [26, 14, 46], [2, 0, -6], 5);
  scene.add(rain);
  const drips = particles({
    n: 500, seed: 12, color: [0.7, 0.75, 0.85], size: 0.012, additive: true, drag: 0.1,
    emit: (i, r) => ({ te: r() * 200, life: 0.6, p: [5.15 + r() * 0.08, 2.55, -2 + r() * 4], v: [0, -0.5, 0], s: 1 + r() }),
  });
  drips.visible = false;

  // --- POV phone (child of camera)
  const phone = new THREE.Group(); camera.add(phone); scene.add(camera);
  const body = new THREE.Mesh(new RoundedBoxGeometry(0.075, 0.16, 0.009, 6, 0.008), new THREE.MeshPhysicalMaterial({ color: 0x1b1d22, metalness: 0.8, roughness: 0.3, clearcoat: 1 }));
  phone.add(body);
  const scr = document.createElement('canvas'); scr.width = 540; scr.height = 1160;
  const scrTex = new THREE.CanvasTexture(scr); scrTex.colorSpace = THREE.SRGBColorSpace;
  const screenMat = new THREE.MeshPhysicalMaterial({ color: 0x000000, emissive: 0xffffff, emissiveMap: scrTex, emissiveIntensity: 0.32, roughness: 0.05, clearcoat: 1, clearcoatRoughness: 0.02 });
  const screen = new THREE.Mesh(new THREE.PlaneGeometry(0.069, 0.152), screenMat); screen.position.z = 0.0047; phone.add(screen);
  // rain droplets on the phone screen: small bright dots drawn into the screen canvas (they slide down)
  const screenLight = new THREE.PointLight(0xbfd8ff, 0, 0.8, 2); screenLight.position.set(0, 0, 0.1); phone.add(screenLight);

  const qrImg = qrCanvas(qr, 512, false).c;
  function drawScreen(mode, k, t) {
    const g = scr.getContext('2d'), w = scr.width, h = scr.height;
    g.fillStyle = '#0d1117'; g.fillRect(0, 0, w, h);
    g.textAlign = 'center'; g.textBaseline = 'middle';
    if (mode === 'scan') {
      // camera viewfinder: the card slightly out of focus + reticle locking in
      g.fillStyle = '#2b2620'; g.fillRect(0, 0, w, h);
      const s = lerp(1.25, 1.0, k);
      g.save(); g.translate(w / 2, h * 0.45); g.scale(s, s); g.rotate(0.03 * (1 - k));
      g.drawImage(qrImg, -200, -270, 400, 580); g.restore();
      const rs = lerp(360, 300, smooth(k)), col = k > 0.85 ? '#27e07a' : '#ffffff';
      g.strokeStyle = col; g.lineWidth = 8;
      const x0 = w / 2 - rs / 2, y0 = h * 0.45 - rs / 2 + 10, L = 60;
      for (const [x, y, dx, dy] of [[x0, y0, 1, 1], [x0 + rs, y0, -1, 1], [x0, y0 + rs, 1, -1], [x0 + rs, y0 + rs, -1, -1]]) { g.beginPath(); g.moveTo(x + dx * L, y); g.lineTo(x, y); g.lineTo(x, y + dy * L); g.stroke(); }
      const ly = y0 + ((t * 1.3) % 1) * rs; g.fillStyle = 'rgba(39,224,122,0.6)'; g.fillRect(x0 + 10, ly, rs - 20, 4);
      g.fillStyle = '#fff'; g.font = '600 34px sans-serif'; g.fillText('Scan any QR code', w / 2, h * 0.85);
    } else if (mode === 'pay') {
      g.fillStyle = '#fff'; g.font = '700 40px sans-serif'; g.fillText('Paying', w / 2, 150);
      g.fillStyle = '#e8eef6'; g.beginPath(); g.arc(w / 2, 290, 70, 0, 6.28); g.fill();
      g.fillStyle = '#1d3b5c'; g.font = '800 64px sans-serif'; g.fillText('R', w / 2, 292);
      g.fillStyle = '#fff'; g.font = '700 42px sans-serif'; g.fillText('Ravi Tea Stall', w / 2, 420);
      g.fillStyle = '#9aa4b2'; g.font = '500 28px sans-serif'; g.fillText('ravi.teastall@examplebank', w / 2, 470);
      g.fillStyle = '#fff'; g.font = '800 120px sans-serif'; g.fillText('₹20', w / 2, 630);
      g.fillStyle = '#9aa4b2'; g.font = '600 32px sans-serif'; g.fillText('ENTER UPI PIN', w / 2, 800);
      const nd = Math.floor(k * 4.99);
      for (let i = 0; i < 4; i++) { g.fillStyle = i < nd ? '#ffffff' : '#3a4250'; g.beginPath(); g.arc(w / 2 - 105 + i * 70, 880, 18, 0, 6.28); g.fill(); }
      g.fillStyle = '#1f6feb'; roundRect(g, 60, 1010, w - 120, 96, 48); g.fill(); g.fillStyle = '#fff'; g.font = '700 38px sans-serif'; g.fillText('PAY', w / 2, 1060);
    } else if (mode === 'done') {
      const p = backOut(k);
      g.fillStyle = '#0f8a4b'; g.fillRect(0, 0, w, h);
      g.fillStyle = '#ffffff'; g.beginPath(); g.arc(w / 2, 420, 130 * p, 0, 6.28); g.fill();
      g.strokeStyle = '#0f8a4b'; g.lineWidth = 26; g.lineCap = 'round'; g.beginPath();
      const d = smooth(prog(k, 0.3, 0.8));
      g.moveTo(w / 2 - 60, 425); if (d > 0) g.lineTo(w / 2 - 60 + 45 * Math.min(1, d * 2), 425 + 45 * Math.min(1, d * 2)); if (d > 0.5) g.lineTo(w / 2 - 15 + 85 * (d - 0.5) * 2, 470 - 110 * (d - 0.5) * 2); g.stroke();
      g.fillStyle = '#fff'; g.font = '800 96px sans-serif'; g.fillText('₹20', w / 2, 700);
      g.font = '600 40px sans-serif'; g.fillText('Payment Successful', w / 2, 800);
      g.fillStyle = 'rgba(255,255,255,0.75)'; g.font = '500 28px sans-serif'; g.fillText('to Ravi Tea Stall', w / 2, 860);
      g.fillText('UPI Ref: 4071 2218 9930', w / 2, 920);
    }
    // water droplets on glass
    const dr = rng(42);
    for (let i = 0; i < 0; i++) {
      const x = dr() * w, sp = dr() * 0.15, y = ((dr() * h + t * sp * 200) % h), r = 4 + dr() * 10;
      const gg = g.createRadialGradient(x - r * 0.3, y - r * 0.3, 0, x, y, r);
      gg.addColorStop(0, 'rgba(255,255,255,0.55)'); gg.addColorStop(0.6, 'rgba(255,255,255,0.08)'); gg.addColorStop(1, 'rgba(0,0,0,0.15)');
      g.fillStyle = gg; g.beginPath(); g.ellipse(x, y, r * 0.8, r, 0, 0, 6.28); g.fill();
    }
    scrTex.needsUpdate = true;
  }

  const mirror = new PlanarMirror(renderer, 540, 960, [road, walkMat]);
  const world = { scene, camera, standee, card, qc, phone, sbox, ledMat, stall, rain, mirror, ground, walks, sky };

  // ---------------------------------------------------------------- per-frame update
  world.update = (t) => {
    const b0 = T.beat(0), b1 = T.beat(1), b3 = T.beat(3);
    const night = ease(t, b0.s, b0.s + 3.0);
    // emissive switch-on with flicker (layer 8)
    boards.forEach((b) => { b.mat.emissiveIntensity = 2.4 * flicker(t, b0.s + b.on, b.seed); });
    signMat.emissiveIntensity = 2.8 * flicker(t, b0.s + 0.5, 3);
    const tf = flicker(t, b0.s + 0.2, 7);
    tubeMat.emissiveIntensity = 6 * tf; tubeLight.intensity = 14 * tf; warm.intensity = 5 * flicker(t, b0.s + 0.9, 11);
    winMat.emissiveIntensity = 0.5 + 1.1 * night;
    lamps.forEach((l) => { const f = flicker(t, b0.s + l.on, l.seed + 20); headMat.emissiveIntensity = 12 * f; l.cone.material.uniforms.uS.value = 0.16 * f; l.cone.material.uniforms.uTime.value = t; if (l.spot) l.spot.intensity = 240 * f; });
    rain.material.uniforms.uLamps.value.forEach((v, i) => { const l = lamps[i]; if (l) v.set(l.hp.x, l.hp.y, l.hp.z, flicker(t, b0.s + l.on, l.seed + 20) > 0.5 ? 0.42 : 0); });
    rain.material.uniforms.uTime.value = t;
    road.userData.U.uTime.value = t; walkMat.userData.U.uTime.value = t;
    scene.environmentIntensity = lerp(0.7, 0.4, night);
    // vehicles
    const zB = bikeZ(t); bike.position.set(2.2, 0, zB); bike.visible = t > tB0 - 0.1 && t < tB1 + 0.1;
    bike.rotation.z = Math.sin(t * 3) * 0.02; bikeBeam.material.uniforms.uS.value = 0.2; bikeBeam.material.uniforms.uTime.value = t;
    const carT = (t - b0.s + 30) % 14; car.position.set(-1.9, 0, lerp(-90, 30, carT / 14)); car.rotation.y = 0; carBeam.material.uniforms.uS.value = 0.22; carBeam.material.uniforms.uTime.value = t;
    carSpot.intensity = 400;
    splash.material.uniforms.uTime.value = t; mist.material.uniforms.uTime.value = t; drips.material.uniforms.uTime.value = t;
    // drips: loop emission every 0.6 s using time offset
    drips.material.uniforms.uTime.value = t % 200;
    // soundbox LED + phone
    const tDoneA = T.cue(0, 'ఆకుపచ్చ', 5.7), tRecv = T.cue(3, 'స్పీకర్', 2.0);
    ledMat.emissiveIntensity = t > tDoneA && t < tDoneA + 1.5 ? 8 * (0.6 + 0.4 * Math.sin((t - tDoneA) * 20)) : (t > tRecv && t < tRecv + 3 ? 8 : 0.4);
  };

  // camera + phone choreography per beat
  world.cameraFor = (t) => {
    const b0 = T.beat(0), b1 = T.beat(1), b3 = T.beat(3);
    const shake = (a) => V(Math.sin(t * 1.7) * a + Math.sin(t * 4.3) * a * 0.3, Math.sin(t * 2.3) * a * 0.7, 0);
    let pos, look, fov = 40, phoneK = 0, mode = 'scan', mk = 0;
    const tScan = T.cue(0, 'QR', 3.4), tPin = T.cue(0, 'PIN', 4.9), tTick = T.cue(0, 'ఆకుపచ్చ', 5.7), tBut = T.cue(0, 'కానీ', 7.6);
    if (t < b1.s) {
      // establishing street wide → dolly to counter (POV) → phone up → pull back to QR close when "కానీ"
      const k1 = ease(t, b0.s + 1.0, tScan - 0.3);
      const wide = { p: V(1.6, 1.7, 16), l: V(4.5, 2.0, -6) };
      const pov = { p: V(5.25, 1.62, 0.32), l: V(6.2, 1.25, 0.28) };
      pos = wide.p.clone().lerp(pov.p, k1); look = wide.l.clone().lerp(pov.l, k1);
      fov = lerp(42, 36, k1);
      // bike pass: speed-ramp FOV widen + shake
      const bp = prog(t, tB0 + 1.6, tB0 + 2.4); fov += Math.sin(bp * Math.PI) * 5;
      pos.add(shake(0.01 + Math.sin(bp * Math.PI) * 0.03));
      phoneK = ease(t, tScan - 0.6, tScan + 0.2) * (1 - ease(t, tBut, tBut + 0.8));
      if (t < tPin) { mode = 'scan'; mk = prog(t, tScan - 0.2, tPin - 0.3); }
      else if (t < tTick) { mode = 'pay'; mk = prog(t, tPin, tTick - 0.1); }
      else { mode = 'done'; mk = prog(t, tTick, tTick + 0.9); }
      const kc = ease(t, tBut, tBut + 2.5);
      const close = { p: V(5.75, 1.42, 0.28), l: V(6.2, 1.37, 0.25) };
      pos.lerp(close.p, kc); look.lerp(close.l, kc); fov = lerp(fov, 30, kc);
      // slow push into the grid near the end of the hook
      const kz = ease(t, b0.e - 2.5, b0.e + 0.3);
      pos.lerp(V(5.98, 1.375, 0.27), kz * 0.6);
    } else if (t < b1.e) {
      // beat 2: QR decoding close-up; gentle orbit as the modules lift
      const u = prog(t, b1.s, b1.e);
      const ang = lerp(-0.15, 0.2, smooth(u));
      const d = lerp(0.52, 0.85, ease(t, b1.s + 1, b1.s + 6));
      pos = V(6.2 - Math.cos(ang) * d, 1.38 + 0.05 * Math.sin(u * 3), 0.25 + Math.sin(ang) * d);
      look = V(6.2, 1.37, 0.25); fov = 34;
      pos.add(shake(0.002));
    } else {
      // beat 4a: success moment at the counter: soundbox + phone
      const u = prog(t, b3.s, b3.s + 4);
      pos = V(lerp(5.5, 5.7, u), 1.45, lerp(0.9, 0.7, u)); look = V(6.25, 1.3, 0.55); fov = 32;
      phoneK = 1; mode = 'done'; mk = 1;
      pos.add(shake(0.003));
    }
    camera.position.copy(pos); camera.lookAt(look); camera.fov = fov; camera.updateProjectionMatrix();
    // phone: rises from below frame, slight hand sway
    phone.visible = phoneK > 0.01;
    phone.position.set(0.03 + Math.sin(t * 1.3) * 0.002, lerp(-0.34, -0.1, backOut(phoneK)), -0.42);
    phone.rotation.set(-0.08 + Math.sin(t * 1.1) * 0.01, 0.05, Math.sin(t * 0.9) * 0.012);
    screenLight.intensity = 0;
    if (phone.visible) drawScreen(mode, mk, t);
    return camera;
  };
  world.render = (post, t) => {
    world.update(t);
    world.cameraFor(t);
  };
  world.mirrorPass = () => mirror.render(scene, camera, [ground, ...walks]);
  return world;
}
