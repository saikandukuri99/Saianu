// Orchestrator: timeline → world per beat → post pipeline → 2D overlay (Telugu labels + subtitles) → JPEG.
import * as THREE from 'three';
import { buildTextures, Post, prog, ease, clamp, lerp, backOut, roundRect } from './core.js';
import { buildStreet } from './street.js';

const Q = new URLSearchParams(location.search);
const S = parseFloat(Q.get('s') || '1');
const W = Math.round(1080 * S), H = Math.round(1920 * S);

async function boot() {
  const fonts = [['Noto Sans Telugu', '/maredumilli_reel/fonts/NotoSansTelugu%255Bwdth,wght%255D.ttf'], ['Ramabhadra', '/maredumilli_reel/fonts/Ramabhadra-Regular.ttf']];
  for (const [n, u] of fonts) { const f = new FontFace(n, `url(${u})`); await f.load(); document.fonts.add(f); }
  await document.fonts.ready;
  const TL = await (await fetch('timeline.json?' + Date.now())).json();
  const qr = await (await fetch('qr.json')).json();
  const T = {
    total: TL.total, beats: TL.beats, subs: TL.subs,
    beat: (k) => TL.beats[k],
    /** absolute time of the first word containing key in beat k (nth match), else beat start + fallback */
    cue: (k, key, fb = 0, nth = 0) => { let c = 0; for (const [w, t] of TL.beats[k].words) if (w.includes(key)) { if (c === nth) return t; c++; } return TL.beats[k].s + fb; },
  };
  const renderer = new THREE.WebGLRenderer({ antialias: false, preserveDrawingBuffer: true, powerPreference: 'high-performance' });
  renderer.setPixelRatio(1); renderer.setSize(W, H);
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  renderer.toneMapping = THREE.NoToneMapping;
  const glc = renderer.domElement;
  buildTextures();
  const ctx = { renderer, T, qr, W, H };
  const worlds = { street: buildStreet(ctx) };
  const extra = await import('./worlds.js').catch((e) => { console.log('worlds.js', e.message); return null; });
  if (extra) Object.assign(worlds, extra.buildAll(ctx, worlds));
  const post = new Post(renderer, W, H);

  // which world + sub-frame motion blur for a given time
  function plan(t) {
    const b = T.beats;
    if (t < b[2].s) return { w: 'street' };
    if (t < b[3].s) return { w: worlds.network ? 'network' : 'street', blur: worlds.network ? worlds.network.blurAt(t) : 1 };
    if (t < b[4].s) return { w: worlds.network && t > T.cue(3, 'ట్విస్ట్', 3.5) - 0.2 ? 'network' : 'street' };
    if (t < b[5].s) return { w: worlds.security ? 'security' : 'street' };
    return { w: worlds.cylinder ? 'cylinder' : 'street' };
  }
  // dip-to-black around world switches
  function fadeAt(t) {
    const cuts = [T.beats[2].s, T.cue(3, 'ట్విస్ట్', 3.5) - 0.2, T.beats[3].s, T.beats[4].s, T.beats[5].s];
    let f = 0;
    for (const c of cuts) f = Math.max(f, 1 - clamp(Math.abs(t - c) / 0.28));
    f = Math.max(f, 1 - clamp(t / 0.5), prog(t, T.total - 0.8, T.total));
    return f;
  }

  const out = document.createElement('canvas'); out.width = W; out.height = H;
  const g2 = out.getContext('2d');
  document.body.appendChild(out);
  const overlays = extra && extra.overlays ? extra.overlays(T) : [];

  function label(o, t) {
    const p = prog(t, o.t0, o.t0 + 0.4), q = 1 - prog(t, o.t1, o.t1 + 0.3);
    const a = Math.min(p * 1.5, q); if (a <= 0) return;
    const sc = S * (0.85 + 0.15 * backOut(p));
    g2.save(); g2.globalAlpha = clamp(a); g2.translate(o.x * S, (o.y + 24 * (1 - p)) * S); g2.scale(sc, sc);
    g2.font = `700 ${o.size || 46}px "Noto Sans Telugu"`; const w1 = g2.measureText(o.text).width;
    let w2 = 0; if (o.sub) { g2.font = `500 ${(o.size || 46) * 0.6}px "Noto Sans Telugu"`; w2 = g2.measureText(o.sub).width; }
    const bw = Math.max(w1, w2) + 64, bh = (o.size || 46) * (o.sub ? 2.1 : 1.45);
    g2.fillStyle = 'rgba(8,14,22,0.78)'; roundRect(g2, -bw / 2, -bh / 2, bw, bh, 18); g2.fill();
    g2.strokeStyle = o.accent || '#2fd3ff'; g2.lineWidth = 3; roundRect(g2, -bw / 2, -bh / 2, bw, bh, 18); g2.stroke();
    g2.fillStyle = o.accent || '#2fd3ff'; g2.fillRect(-bw / 2 + 10, -bh / 2 + 12, 6, bh - 24);
    g2.textAlign = 'center'; g2.textBaseline = 'middle'; g2.fillStyle = '#fff';
    g2.font = `700 ${o.size || 46}px "Noto Sans Telugu"`; g2.fillText(o.text, 8, o.sub ? -bh * 0.17 : 2);
    if (o.sub) { g2.fillStyle = '#b8c7d6'; g2.font = `500 ${(o.size || 46) * 0.6}px "Noto Sans Telugu"`; g2.fillText(o.sub, 8, bh * 0.24); }
    g2.restore();
  }
  function title(o, t) {
    const p = prog(t, o.t0, o.t0 + 0.5), q = 1 - prog(t, o.t1, o.t1 + 0.35); const a = Math.min(p, q); if (a <= 0) return;
    g2.save(); g2.globalAlpha = clamp(a); g2.translate(o.x * S, o.y * S); const sc = S * (0.8 + 0.2 * backOut(p)); g2.scale(sc, sc);
    g2.font = `${o.size || 90}px "Ramabhadra"`; g2.textAlign = 'center'; g2.textBaseline = 'middle';
    g2.shadowColor = o.glow || 'rgba(255,140,40,0.8)'; g2.shadowBlur = 30; g2.lineWidth = 12; g2.strokeStyle = 'rgba(10,10,14,0.95)';
    g2.strokeText(o.text, 0, 0); g2.shadowBlur = 0; g2.fillStyle = o.fg || '#fff2d0'; g2.fillText(o.text, 0, 0); g2.restore();
  }
  function subtitle(t) {
    for (const [a, b, txt] of T.subs) {
      if (t >= a - 0.1 && t <= b + 0.1) {
        const op = Math.min(prog(t, a - 0.1, a + 0.12), 1 - prog(t, b - 0.05, b + 0.1));
        g2.save(); g2.globalAlpha = clamp(op); g2.font = `600 ${46 * S}px "Noto Sans Telugu", sans-serif`;
        const w = Math.min(g2.measureText(txt).width + 60 * S, W - 40 * S), h = 84 * S, y = 1730 * S;
        g2.fillStyle = 'rgba(6,10,16,0.74)'; roundRect(g2, W / 2 - w / 2, y - h / 2, w, h, 24 * S); g2.fill();
        g2.fillStyle = '#fff'; g2.textAlign = 'center'; g2.textBaseline = 'middle'; g2.fillText(txt, W / 2, y + 2 * S, W - 80 * S); g2.restore();
        break;
      }
    }
  }

  window.renderFrame = (t, quality = 0.9) => {
    const pl = plan(t);
    const wd = worlds[pl.w];
    const setup = (ts) => { wd.update(ts); wd.cameraFor(ts); if (wd.mirrorPass) wd.mirrorPass(); return [wd.scene, wd.camera]; };
    const nSub = pl.blur || 1;
    post.render(setup, t, nSub, 1 / 48, { uFade: fadeAt(t), uExp: wd.exposure ? wd.exposure(t) : 1.0, uWarm: 1 });
    g2.drawImage(glc, 0, 0);
    for (const o of overlays) { if (t < o.t0 - 0.1 || t > o.t1 + 0.5) continue; (o.kind === 'title' ? title : label)(o, t); }
    subtitle(t);
    return out.toDataURL('image/jpeg', quality);
  };
  window.TOTAL = T.total;
  window.ready = true;
}
boot().catch((e) => { console.log('BOOT ERROR', e.stack || e); window.bootError = String(e); });
