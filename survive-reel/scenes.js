// Every scene of "survival first". A scene draws its content (no background) for film time t;
// sc = { id, t0, t1 } from SCORE.SCENES. Keyword hit times come from TL.kw (the narration's word timestamps).
// Each scene lays itself out for 16:9 (WIDE) and 9:16, and falls back to fixed offsets when a keyword is absent.
(function () {
  const L = globalThis.LIB, TL = globalThis.TL;
  const { W, H, WIDE, C, FT, clamp, lerp, outBack, outCubic, inOut, hash, since, appear, txt, measure, wrap, rrect, rays, glow, sparkle,
    pill, goldPill, redPill, greenPill, title, presenter, person, clover, warn, coin, check, cross, trophy, clockFace, pin, emoji, cursor, bubble } = L;
  const kw = (name, fb) => (TL.kw[name] !== undefined ? TL.kw[name] : fb);
  const CX = W / 2, CY = WIDE ? H * 0.53 : H * 0.45; // stage centre (between title and subtitles)
  const S = {};

  // ---------- helpers ----------
  function cubicPt(p, k) {
    const [a, b, c, d] = p, u = 1 - k;
    return [u * u * u * a[0] + 3 * u * u * k * b[0] + 3 * u * k * k * c[0] + k * k * k * d[0], u * u * u * a[1] + 3 * u * u * k * b[1] + 3 * u * k * k * c[1] + k * k * k * d[1]];
  }
  function strokeCubic(ctx, p, k0, k1, { color, width, dash = null, alpha = 1 }) {
    if (k1 <= k0 || alpha <= 0) return;
    ctx.save(); ctx.globalAlpha *= alpha; ctx.strokeStyle = color; ctx.lineWidth = width; ctx.lineCap = 'round'; if (dash) ctx.setLineDash(dash);
    ctx.beginPath();
    for (let i = 0; i <= 60; i++) { const k = lerp(k0, k1, i / 60); const [x, y] = cubicPt(p, k); i ? ctx.lineTo(x, y) : ctx.moveTo(x, y); }
    ctx.stroke(); ctx.restore();
  }
  // polyline drawn up to fraction k of its length; returns the tip
  function polyline(ctx, pts, k, { color, width, alpha = 1 }) {
    const seg = []; let tot = 0;
    for (let i = 1; i < pts.length; i++) { const d = Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]); seg.push(d); tot += d; }
    let left = clamp(k) * tot, tip = pts[0];
    ctx.save(); ctx.globalAlpha *= alpha; ctx.strokeStyle = color; ctx.lineWidth = width; ctx.lineCap = 'round'; ctx.lineJoin = 'round';
    ctx.beginPath(); ctx.moveTo(pts[0][0], pts[0][1]);
    for (let i = 1; i < pts.length && left > 0; i++) {
      const f = Math.min(1, left / seg[i - 1]);
      tip = [lerp(pts[i - 1][0], pts[i][0], f), lerp(pts[i - 1][1], pts[i][1], f)];
      ctx.lineTo(tip[0], tip[1]); left -= seg[i - 1];
    }
    if (k > 0) ctx.stroke();
    ctx.restore();
    return tip;
  }
  // a strategy document
  function card(ctx, x, y, w, h, { head = 'స్ట్రాటజీ', alpha = 1, scale = 1, rot = 0, tint = C.gold, stamp = null, stampK = 0, stampColor = C.red, hl = -1, hlColor = C.green } = {}) {
    if (alpha <= 0 || scale <= 0) return;
    ctx.save(); ctx.globalAlpha *= alpha; ctx.translate(x, y); ctx.rotate(rot); ctx.scale(scale, scale);
    ctx.shadowColor = 'rgba(0,0,0,0.5)'; ctx.shadowBlur = 24; ctx.shadowOffsetY = 10;
    ctx.fillStyle = '#F7F2E7'; rrect(ctx, -w / 2, -h / 2, w, h, 18); ctx.fill();
    ctx.shadowColor = 'transparent';
    ctx.fillStyle = tint; rrect(ctx, -w / 2, -h / 2, w, h * 0.2, 18); ctx.fill(); ctx.fillRect(-w / 2, -h / 2 + h * 0.1, w, h * 0.1);
    txt(ctx, head, 0, -h / 2 + h * 0.105, { size: h * 0.09, weight: 700, color: '#2A1C05', shadow: false });
    const rows = 4;
    for (let i = 0; i < rows; i++) {
      const ry = -h / 2 + h * (0.33 + i * 0.16), rw = w * (i % 2 ? 0.55 : 0.68);
      if (i === hl) { ctx.fillStyle = hlColor; ctx.globalAlpha *= 0.35; rrect(ctx, -w * 0.42, ry - h * 0.06, w * 0.84, h * 0.12, 8); ctx.fill(); ctx.globalAlpha /= 0.35; }
      ctx.fillStyle = '#C9C2B2'; ctx.beginPath(); ctx.arc(-w * 0.33, ry, h * 0.022, 0, 7); ctx.fill();
      rrect(ctx, -w * 0.27, ry - h * 0.018, rw, h * 0.036, 6); ctx.fill();
    }
    ctx.restore();
    if (stamp && stampK > 0) {
      const s = scale * (1 + 0.6 * (1 - outCubic(stampK)));
      ctx.save(); ctx.globalAlpha *= alpha * clamp(stampK * 1.5); ctx.translate(x, y + h * scale * 0.1); ctx.rotate(-0.25); ctx.scale(s, s);
      ctx.strokeStyle = stampColor; ctx.lineWidth = 7; rrect(ctx, -w * 0.38, -h * 0.1, w * 0.76, h * 0.2, 10); ctx.stroke();
      txt(ctx, stamp, 0, 2, { size: h * 0.12, fam: 'Inter', weight: 800, color: stampColor, shadow: false });
      ctx.restore();
    }
  }
  function blindPerson(ctx, x, y, s, color, alpha = 1) {
    person(ctx, x, y, s, color, alpha);
    ctx.save(); ctx.globalAlpha *= alpha; ctx.fillStyle = '#16151B';
    rrect(ctx, x - 19 * s, y - 57 * s, 38 * s, 9 * s, 4 * s); ctx.fill();
    ctx.fillRect(x + 14 * s, y - 55 * s, 10 * s, 4 * s);
    ctx.restore();
  }
  function meter(ctx, x, base, w, hmax, v, color, alpha = 1) {
    if (alpha <= 0) return;
    ctx.save(); ctx.globalAlpha *= alpha;
    ctx.fillStyle = 'rgba(255,255,255,0.08)'; rrect(ctx, x - w / 2, base - hmax, w, hmax, 14); ctx.fill();
    ctx.strokeStyle = 'rgba(255,255,255,0.25)'; ctx.lineWidth = 3; ctx.stroke();
    const h = hmax * clamp(v);
    if (h > 2) { ctx.fillStyle = color; rrect(ctx, x - w / 2 + 6, base - h + 6, w - 12, Math.max(0, h - 12), 10); ctx.fill(); }
    ctx.restore();
  }
  const shake = (t, t0, amp = 10) => (t > t0 && t < t0 + 0.45 ? Math.sin((t - t0) * 60) * amp * (1 - (t - t0) / 0.45) : 0);


  function pie(ctx, x, y, r, slices, { alpha = 1 } = {}) {
    // slices: [{v, color, off}] fractions summing to <= 1
    ctx.save(); ctx.globalAlpha *= alpha; ctx.translate(x, y);
    let a = -Math.PI / 2;
    slices.forEach((s) => {
      if (s.v <= 0.001) return;
      const a1 = a + s.v * Math.PI * 2, mid = (a + a1) / 2, off = s.off || 0;
      ctx.fillStyle = s.color; ctx.beginPath(); ctx.moveTo(Math.cos(mid) * off, Math.sin(mid) * off); ctx.arc(Math.cos(mid) * off, Math.sin(mid) * off, r, a, a1); ctx.closePath(); ctx.fill();
      a = a1;
    });
    ctx.fillStyle = 'rgba(255,255,255,0.12)'; ctx.beginPath(); ctx.arc(0, 0, r * 0.98, -Math.PI * 0.95, -Math.PI * 0.55); ctx.lineTo(0, 0); ctx.fill();
    ctx.restore();
  }
  function cloud(ctx, x, y, s, { color = '#4A4857', alpha = 1 } = {}) {
    if (alpha <= 0 || s <= 0) return;
    ctx.save(); ctx.globalAlpha *= alpha; ctx.translate(x, y); ctx.scale(s, s); ctx.fillStyle = color;
    for (const [cx, cy, r] of [[-70, 10, 50], [-20, -25, 65], [45, -5, 55], [85, 20, 38], [0, 25, 50]]) { ctx.beginPath(); ctx.arc(cx, cy, r, 0, 7); ctx.fill(); }
    ctx.restore();
  }
  function rain(ctx, x, y, w, h, t, { alpha = 1, color = 'rgba(160,200,255,0.7)' } = {}) {
    if (alpha <= 0) return;
    ctx.save(); ctx.globalAlpha *= alpha; ctx.strokeStyle = color; ctx.lineWidth = 4; ctx.lineCap = 'round';
    for (let i = 0; i < 14; i++) { const rx = x - w / 2 + hash(i, 2) * w, f = (t * 1.6 + hash(i, 4)) % 1, ry = y + f * h; ctx.beginPath(); ctx.moveTo(rx, ry); ctx.lineTo(rx - 6, ry + 26); ctx.stroke(); }
    ctx.restore();
  }
  function bolt(ctx, x, y, s, alpha = 1) {
    if (alpha <= 0) return;
    ctx.save(); ctx.globalAlpha *= alpha; ctx.translate(x, y); ctx.scale(s, s); ctx.fillStyle = '#FFD24A';
    ctx.beginPath(); ctx.moveTo(10, 0); ctx.lineTo(-30, 70); ctx.lineTo(-2, 70); ctx.lineTo(-18, 140); ctx.lineTo(34, 52); ctx.lineTo(6, 52); ctx.lineTo(26, 0); ctx.closePath(); ctx.fill();
    ctx.restore();
  }
  // ---------- episode helpers ----------
  // a running figure; run = 0 stands still
  function runner(ctx, x, y, s, t, { color = '#DCD8CF', alpha = 1, run = 1, dir = 1 } = {}) {
    if (alpha <= 0 || s <= 0) return;
    const ph = t * 9 * run;
    ctx.save(); ctx.globalAlpha *= alpha; ctx.translate(x, y); ctx.scale(s * dir, s);
    ctx.strokeStyle = color; ctx.fillStyle = color; ctx.lineCap = 'round'; ctx.lineJoin = 'round';
    const hip = [0, -42], sh = [run ? 8 : 0, -80];
    const leg = (a) => {
      const sw = run ? Math.sin(a) : (a > 1 ? 0.25 : -0.25);
      const k = [hip[0] + sw * 18, hip[1] + 21], f = [k[0] + (run ? Math.sin(a - 1.2) * 14 : sw * 6), -(run ? Math.max(0, Math.cos(a)) * 9 : 0)];
      ctx.lineWidth = 15; ctx.beginPath(); ctx.moveTo(hip[0], hip[1]); ctx.lineTo(k[0], k[1]); ctx.lineTo(f[0], f[1]); ctx.stroke();
    };
    leg(ph); leg(ph + Math.PI);
    ctx.lineWidth = 28; ctx.beginPath(); ctx.moveTo(hip[0], hip[1]); ctx.lineTo(sh[0], sh[1]); ctx.stroke();
    const arm = (a) => {
      const sw = run ? Math.sin(a) : 0.15 * (a > 1 ? 1 : -1);
      const e = [sh[0] - sw * 17, sh[1] + 20], h = [e[0] + (run ? 12 : 0), e[1] + (run ? -8 + sw * 6 : 16)];
      ctx.lineWidth = 12; ctx.beginPath(); ctx.moveTo(sh[0], sh[1] + 4); ctx.lineTo(e[0], e[1]); ctx.lineTo(h[0], h[1]); ctx.stroke();
    };
    arm(ph); arm(ph + Math.PI);
    ctx.beginPath(); ctx.arc(sh[0] + (run ? 6 : 0), -106, 18, 0, 7); ctx.fill();
    ctx.restore();
  }
  // a perspective road towards a horizon; dashes stream toward the viewer at speed spd
  function road(ctx, cx, hy, by, wTop, wBot, t, { alpha = 1, spd = 1, color = '#1F1E26', curve = 0 } = {}) {
    if (alpha <= 0) return;
    ctx.save(); ctx.globalAlpha *= alpha;
    const xt = cx + curve;
    const g = ctx.createLinearGradient(0, hy, 0, by); g.addColorStop(0, '#0E0E12'); g.addColorStop(1, color);
    ctx.fillStyle = g; ctx.beginPath(); ctx.moveTo(xt - wTop / 2, hy); ctx.lineTo(xt + wTop / 2, hy); ctx.lineTo(cx + wBot / 2, by); ctx.lineTo(cx - wBot / 2, by); ctx.closePath(); ctx.fill();
    ctx.strokeStyle = 'rgba(232,227,216,0.35)'; ctx.lineWidth = 4;
    ctx.beginPath(); ctx.moveTo(xt - wTop / 2, hy); ctx.lineTo(cx - wBot / 2, by); ctx.moveTo(xt + wTop / 2, hy); ctx.lineTo(cx + wBot / 2, by); ctx.stroke();
    for (let i = 0; i < 9; i++) {
      const f0 = ((i / 9 + t * 0.35 * spd) % 1), f1 = Math.min(1, f0 + 0.045);
      const p0 = f0 * f0, p1 = f1 * f1; // perspective spacing
      const y0 = lerp(hy, by, p0), y1 = lerp(hy, by, p1), x0 = lerp(xt, cx, p0), x1 = lerp(xt, cx, p1);
      const w0 = lerp(2, 16, p0), w1 = lerp(2, 16, p1);
      ctx.fillStyle = `rgba(245,185,53,${0.25 + 0.55 * p0})`;
      ctx.beginPath(); ctx.moveTo(x0 - w0 / 2, y0); ctx.lineTo(x0 + w0 / 2, y0); ctx.lineTo(x1 + w1 / 2, y1); ctx.lineTo(x1 - w1 / 2, y1); ctx.closePath(); ctx.fill();
    }
    ctx.restore();
  }
  // a glowing number
  function bigNum(ctx, s, x, y, size, { alpha = 1, scale = 1 } = {}) {
    if (alpha <= 0 || scale <= 0) return;
    glow(ctx, x, y, size * 1.6 * scale, '245,185,53', 0.45 * alpha);
    ctx.save(); ctx.translate(x, y); ctx.scale(scale, scale);
    txt(ctx, s, 0, 0, { size, fam: 'Inter', weight: 800, alpha, grad: ['#FFF1C2', '#F0A722'], stroke: '#1A1206', strokeW: size * 0.06 });
    ctx.restore();
  }
  function flag(ctx, x, y, s, { color = C.gold, label = null, alpha = 1, wave = 0, size = 30 } = {}) {
    if (alpha <= 0 || s <= 0) return;
    ctx.save(); ctx.globalAlpha *= alpha; ctx.translate(x, y); ctx.scale(s, s);
    ctx.strokeStyle = '#D8D3C6'; ctx.lineWidth = 7; ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(0, -200); ctx.stroke();
    ctx.fillStyle = color; ctx.beginPath(); ctx.moveTo(0, -200);
    for (let i = 0; i <= 10; i++) ctx.lineTo(i * 13, -200 + Math.sin(i * 0.7 + wave) * 6);
    for (let i = 10; i >= 0; i--) ctx.lineTo(i * 13, -130 + Math.sin(i * 0.7 + wave) * 6);
    ctx.closePath(); ctx.fill();
    ctx.restore();
    if (label) pill(ctx, label, x + 70 * s, y - 165 * s - 70 * s, { size, alpha });
  }
  // a glass orb on a table
  function orb(ctx, x, y, r, { icon = '', alpha = 1, lit = 0, crack = 0, tint = '200,220,255' } = {}) {
    if (alpha <= 0 || r <= 0) return;
    ctx.save(); ctx.globalAlpha *= alpha;
    if (lit > 0) glow(ctx, x, y, r * 2.2, '245,185,53', 0.55 * lit);
    const g = ctx.createRadialGradient(x - r * 0.35, y - r * 0.4, r * 0.1, x, y, r);
    g.addColorStop(0, `rgba(${tint},0.55)`); g.addColorStop(0.7, `rgba(${tint},0.16)`); g.addColorStop(1, `rgba(${tint},0.32)`);
    ctx.fillStyle = g; ctx.beginPath(); ctx.arc(x, y, r, 0, 7); ctx.fill();
    ctx.strokeStyle = `rgba(255,255,255,${0.35 + 0.4 * lit})`; ctx.lineWidth = 3; ctx.stroke();
    ctx.fillStyle = 'rgba(255,255,255,0.75)'; ctx.beginPath(); ctx.ellipse(x - r * 0.38, y - r * 0.45, r * 0.18, r * 0.1, -0.6, 0, 7); ctx.fill();
    ctx.restore();
    if (icon) emoji(ctx, icon, x, y + 4, r * 0.95, alpha);
    if (crack > 0) {
      ctx.save(); ctx.globalAlpha *= alpha; ctx.strokeStyle = 'rgba(255,255,255,0.9)'; ctx.lineWidth = 3; ctx.lineJoin = 'round';
      const pts = [[0.1, -0.95], [-0.05, -0.5], [0.22, -0.2], [0.02, 0.15], [0.3, 0.55]];
      ctx.beginPath(); pts.forEach(([a, b], i) => { if (i / (pts.length - 1) > crack) return; i ? ctx.lineTo(x + a * r, y + b * r) : ctx.moveTo(x + a * r, y + b * r); }); ctx.stroke();
      ctx.restore();
    }
  }
  function shards(ctx, x, y, r, k, seed = 0) {
    if (k <= 0 || k >= 1) return;
    ctx.save(); ctx.globalAlpha *= 1 - k;
    for (let i = 0; i < 9; i++) {
      const a = hash(i, seed) * Math.PI * 2, d = r * (0.3 + 1.6 * k * (0.5 + hash(i, seed + 3))), px = x + Math.cos(a) * d, py = y + Math.sin(a) * d * 0.4 + 120 * k * k;
      ctx.fillStyle = 'rgba(210,225,255,0.7)'; ctx.beginPath(); ctx.moveTo(px, py - 10); ctx.lineTo(px + 9, py + 6); ctx.lineTo(px - 8, py + 5); ctx.closePath(); ctx.fill();
    }
    ctx.restore();
  }
  // a gold coin seen edge-on-ish while rolling
  function rollCoin(ctx, x, y, r, ang, alpha = 1) {
    if (alpha <= 0) return;
    ctx.save(); ctx.globalAlpha *= alpha; ctx.translate(x, y); ctx.rotate(ang);
    const g = ctx.createRadialGradient(-r * 0.3, -r * 0.3, r * 0.1, 0, 0, r); g.addColorStop(0, '#FFE9A0'); g.addColorStop(0.7, '#F0B032'); g.addColorStop(1, '#B9821B');
    ctx.fillStyle = g; ctx.beginPath(); ctx.arc(0, 0, r, 0, 7); ctx.fill();
    ctx.strokeStyle = '#8E6312'; ctx.lineWidth = r * 0.08; ctx.beginPath(); ctx.arc(0, 0, r * 0.78, 0, 7); ctx.stroke();
    txt(ctx, '₹', 0, 4, { size: r * 1.0, fam: 'Inter', weight: 800, color: '#8E6312', shadow: false });
    ctx.restore();
  }
  const NOISE = (ctx, x0, x1, y, amp, t, alpha) => { // jittery grey lines ("noise" above the line)
    if (alpha <= 0) return;
    ctx.save(); ctx.globalAlpha *= alpha; ctx.lineWidth = 3;
    for (let j = 0; j < 4; j++) {
      ctx.strokeStyle = `rgba(200,196,188,${0.18 + j * 0.06})`; ctx.beginPath();
      for (let x = x0; x <= x1; x += 14) { const yy = y - j * amp * 0.55 + Math.sin(x * 0.05 + t * (6 + j) + j) * amp * 0.25 + (hash(Math.floor(x / 14) + j * 99, Math.floor(t * 12)) - 0.5) * amp * 0.5; x === x0 ? ctx.moveTo(x, yy) : ctx.lineTo(x, yy); }
      ctx.stroke();
    }
    ctx.restore();
  };
  function horizon(ctx, x0, x1, y, k, { label = null, alpha = 1, size = 34 } = {}) {
    if (k <= 0 || alpha <= 0) return;
    ctx.save(); ctx.globalAlpha *= alpha;
    const xe = lerp(x0, x1, k);
    glow(ctx, xe, y, 120, '245,185,53', 0.5 * (k < 1 ? 1 : 0.4));
    ctx.strokeStyle = C.gold; ctx.lineWidth = 8; ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(x0, y); ctx.lineTo(xe, y); ctx.stroke();
    ctx.restore();
    if (label && k >= 1) goldPill(ctx, label, x0 + 10 + measure(ctx, label, size, FT.body, 700) / 2 + size, y - size * 1.25, { size, alpha });
  }

  // ---------- compounding helpers ----------
  const EXPK = 4.6;
  const ex = (f, k = EXPK) => (Math.exp(k * f) - 1) / (Math.exp(k) - 1); // 0..1 compounding curve
  // a chart frame: (gx, gy) is the origin (bottom-left), gw/gh the size
  function axes(ctx, gx, gy, gw, gh, alpha = 1, { xl = 'సంవత్సరాలు', yl = 'సంపద', ticks = 0, tickLabel = null, size = 26 } = {}) {
    if (alpha <= 0) return;
    ctx.save(); ctx.globalAlpha *= alpha; ctx.strokeStyle = 'rgba(232,227,216,0.55)'; ctx.lineWidth = 4; ctx.lineCap = 'round';
    ctx.beginPath(); ctx.moveTo(gx, gy - gh); ctx.lineTo(gx, gy); ctx.lineTo(gx + gw, gy); ctx.stroke();
    ctx.fillStyle = 'rgba(232,227,216,0.55)';
    ctx.beginPath(); ctx.moveTo(gx + gw + 16, gy); ctx.lineTo(gx + gw - 6, gy - 11); ctx.lineTo(gx + gw - 6, gy + 11); ctx.closePath(); ctx.fill();
    ctx.beginPath(); ctx.moveTo(gx, gy - gh - 16); ctx.lineTo(gx - 11, gy - gh + 6); ctx.lineTo(gx + 11, gy - gh + 6); ctx.closePath(); ctx.fill();
    ctx.strokeStyle = 'rgba(232,227,216,0.08)'; ctx.lineWidth = 2;
    for (let i = 1; i <= 4; i++) { ctx.beginPath(); ctx.moveTo(gx, gy - gh * i / 4.4); ctx.lineTo(gx + gw, gy - gh * i / 4.4); ctx.stroke(); }
    ctx.restore();
    if (xl) txt(ctx, xl, gx + gw - 10, gy + size * 1.4, { size, color: C.muted, align: 'right', alpha });
    if (yl) txt(ctx, yl, gx + 14, gy - gh - 10, { size, color: C.muted, align: 'left', alpha });
    for (let i = 1; i <= ticks; i++) {
      const x = gx + gw * i / (ticks + 0.4);
      ctx.save(); ctx.globalAlpha *= alpha; ctx.strokeStyle = 'rgba(232,227,216,0.5)'; ctx.lineWidth = 3; ctx.beginPath(); ctx.moveTo(x, gy); ctx.lineTo(x, gy + 12); ctx.stroke(); ctx.restore();
      if (tickLabel) txt(ctx, tickLabel(i), x, gy + size * 1.4, { size: size * 0.85, color: C.muted, alpha });
    }
  }
  // points of y = fn(f) on the chart, for f in [0, f1]
  function chartPts(gx, gy, gw, gh, f1, fn, n = 90) {
    const pts = [];
    for (let i = 0; i <= n; i++) { const f = f1 * i / n; pts.push([gx + gw * f, gy - gh * fn(f)]); }
    return pts;
  }
  function line(ctx, pts, { color = C.gold, width = 10, alpha = 1, glowC = null } = {}) {
    if (alpha <= 0 || pts.length < 2) return;
    ctx.save(); ctx.globalAlpha *= alpha; ctx.lineCap = 'round'; ctx.lineJoin = 'round';
    if (glowC) { ctx.shadowColor = glowC; ctx.shadowBlur = 26; }
    ctx.strokeStyle = color; ctx.lineWidth = width; ctx.beginPath();
    pts.forEach(([x, y], i) => (i ? ctx.lineTo(x, y) : ctx.moveTo(x, y))); ctx.stroke();
    ctx.restore();
  }
  function dot(ctx, x, y, r, color, alpha = 1) {
    if (alpha <= 0) return;
    glow(ctx, x, y, r * 4, color === C.gold ? '245,185,53' : '255,255,255', 0.5 * alpha);
    ctx.save(); ctx.globalAlpha *= alpha; ctx.fillStyle = color; ctx.beginPath(); ctx.arc(x, y, r, 0, 7); ctx.fill(); ctx.restore();
  }
  // the standard chart area per format
  const G = () => (WIDE ? { gx: 360, gy: 900, gw: 1200, gh: 600 } : { gx: 110, gy: H * 0.64, gw: 860, gh: H * 0.34 });
  // a block with an icon and a label (foundation blocks, panels)
  function block(ctx, x, y, w, h, icon, label, { alpha = 1, k = 1, size = 30, lit = 0, tint = C.panel2 } = {}) {
    if (alpha <= 0 || k <= 0) return;
    ctx.save(); ctx.globalAlpha *= alpha * clamp(k); ctx.translate(x, y + (1 - clamp(k)) * 40);
    if (lit > 0) { ctx.shadowColor = 'rgba(245,185,53,0.8)'; ctx.shadowBlur = 30 * lit; }
    ctx.fillStyle = tint; rrect(ctx, -w / 2, -h / 2, w, h, 20); ctx.fill(); ctx.shadowColor = 'transparent';
    ctx.strokeStyle = `rgba(245,185,53,${0.4 + 0.5 * lit})`; ctx.lineWidth = 4; ctx.stroke();
    ctx.restore();
    const yy = y + (1 - clamp(k)) * 40;
    emoji(ctx, icon, x, yy - h * 0.18, h * 0.36, alpha * clamp(k));
    txt(ctx, label, x, yy + h * 0.24, { size, weight: 700, alpha: alpha * clamp(k) });
  }
  function hourglassShape(ctx, x, y, s, fillTop, fillBot, t, alpha = 1) {
    if (alpha <= 0 || s <= 0) return;
    ctx.save(); ctx.globalAlpha *= alpha; ctx.translate(x, y); ctx.scale(s, s);
    const w = 120, h = 170;
    // sand
    ctx.save(); ctx.beginPath(); ctx.moveTo(-w + 12, -h + 14); ctx.lineTo(w - 12, -h + 14); ctx.lineTo(8, -6); ctx.lineTo(-8, -6); ctx.closePath(); ctx.clip();
    ctx.fillStyle = C.gold; const top = lerp(-6, -h + 14, fillTop); ctx.fillRect(-w, top, w * 2, -6 - top); ctx.restore();
    ctx.save(); ctx.beginPath(); ctx.moveTo(-8, 6); ctx.lineTo(8, 6); ctx.lineTo(w - 12, h - 14); ctx.lineTo(-w + 12, h - 14); ctx.closePath(); ctx.clip();
    ctx.fillStyle = C.gold; const bh = (h - 20) * fillBot; ctx.beginPath(); ctx.moveTo(-w, h - 14); ctx.lineTo(w, h - 14); ctx.lineTo(w, h - 14 - bh * 0.6); ctx.lineTo(0, h - 14 - bh); ctx.lineTo(-w, h - 14 - bh * 0.6); ctx.closePath(); ctx.fill(); ctx.restore();
    if (fillTop > 0.02) { ctx.strokeStyle = C.gold; ctx.lineWidth = 4; ctx.setLineDash([8, 8]); ctx.lineDashOffset = -t * 60; ctx.beginPath(); ctx.moveTo(0, -6); ctx.lineTo(0, h - 20 - (h - 20) * fillBot); ctx.stroke(); ctx.setLineDash([]); }
    // glass
    ctx.strokeStyle = 'rgba(220,235,255,0.75)'; ctx.lineWidth = 6; ctx.lineJoin = 'round';
    ctx.beginPath(); ctx.moveTo(-w + 10, -h + 10); ctx.lineTo(w - 10, -h + 10); ctx.lineTo(10, 0); ctx.lineTo(w - 10, h - 10); ctx.lineTo(-w + 10, h - 10); ctx.lineTo(-10, 0); ctx.closePath(); ctx.stroke();
    // frame
    ctx.fillStyle = '#8A5A2B'; rrect(ctx, -w - 16, -h - 14, w * 2 + 32, 24, 8); ctx.fill(); rrect(ctx, -w - 16, h - 10, w * 2 + 32, 24, 8); ctx.fill();
    ctx.restore();
  }

  // ---------- survival helpers ----------
  // a thin glass pillar with a balanced rock on top; returns the rock centre
  function pillar(ctx, x, top, base, t, { wob = 0, alpha = 1, w = 170, glowK = 0 } = {}) {
    if (alpha <= 0) return [x, top];
    ctx.save(); ctx.globalAlpha *= alpha;
    const g = ctx.createLinearGradient(x - w / 2, 0, x + w / 2, 0);
    g.addColorStop(0, 'rgba(200,220,255,0.10)'); g.addColorStop(0.35, 'rgba(230,240,255,0.42)'); g.addColorStop(1, 'rgba(200,220,255,0.12)');
    ctx.fillStyle = g; ctx.beginPath(); ctx.moveTo(x - w * 0.32, top); ctx.lineTo(x + w * 0.32, top); ctx.lineTo(x + w / 2, base); ctx.lineTo(x - w / 2, base); ctx.closePath(); ctx.fill();
    ctx.strokeStyle = 'rgba(230,240,255,0.55)'; ctx.lineWidth = 3; ctx.stroke();
    ctx.restore();
    const ang = Math.sin(t * 3.1) * wob, rx = 120, ry = 85;
    if (glowK > 0) glow(ctx, x, top - ry, 260, '245,185,53', 0.5 * glowK);
    ctx.save(); ctx.globalAlpha *= alpha; ctx.translate(x, top + ry * 0.2); ctx.rotate(ang);
    const rg = ctx.createRadialGradient(-30, -ry - 25, 10, 0, -ry, rx); rg.addColorStop(0, '#D7D2C8'); rg.addColorStop(1, '#6E6A73');
    ctx.fillStyle = rg; ctx.beginPath(); { const R = [1, 0.86, 0.95, 0.8, 0.92, 1.05, 0.88, 0.97, 0.9, 1.02]; for (let i = 0; i <= R.length; i++) { const a = (i % R.length) / R.length * Math.PI * 2, px = Math.cos(a) * rx * R[i % R.length], py = -ry + 4 + Math.sin(a) * ry * R[i % R.length] * (Math.sin(a) > 0 ? 0.75 : 1); i ? ctx.lineTo(px, py) : ctx.moveTo(px, py); } } ctx.closePath(); ctx.fill();
    ctx.strokeStyle = 'rgba(40,38,46,0.5)'; ctx.lineWidth = 4; ctx.beginPath(); ctx.arc(-20, -ry, 30, 3.6, 4.6); ctx.stroke(); ctx.beginPath(); ctx.arc(40, -ry + 18, 20, 4.4, 5.6); ctx.stroke();
    ctx.restore();
    return [x, top - ry];
  }
  function wind(ctx, x0, x1, y0, y1, t, k, n = 6) {
    if (k <= 0) return;
    for (let i = 0; i < n; i++) {
      const f = ((t * 0.9 + i / n) % 1), yy = lerp(y0, y1, (i + 0.5) / n), xx = lerp(x0, x1, f);
      ctx.save(); ctx.globalAlpha *= 0.5 * k * (1 - f); ctx.strokeStyle = '#C9D4E8'; ctx.lineWidth = 4; ctx.lineCap = 'round';
      ctx.beginPath(); ctx.moveTo(xx, yy); ctx.quadraticCurveTo(xx + 60, yy - 18, xx + 140, yy); ctx.stroke(); ctx.restore();
    }
  }
  function bricks(ctx, x, y, w, h, alpha = 1) {
    if (alpha <= 0) return;
    ctx.save(); ctx.globalAlpha *= alpha; ctx.fillStyle = '#5A4A44'; ctx.fillRect(x, y, w, h);
    ctx.strokeStyle = 'rgba(20,16,14,0.7)'; ctx.lineWidth = 4; const bh = 44, bw = 96;
    for (let r = 0; r * bh < h; r++) { const yy = y + r * bh; ctx.beginPath(); ctx.moveTo(x, yy); ctx.lineTo(x + w, yy); ctx.stroke(); for (let c = (r % 2 ? bw / 2 : 0); c < w; c += bw) { ctx.beginPath(); ctx.moveTo(x + c, yy); ctx.lineTo(x + c, Math.min(y + h, yy + bh)); ctx.stroke(); } }
    ctx.strokeStyle = 'rgba(245,185,53,0.4)'; ctx.lineWidth = 4; ctx.strokeRect(x, y, w, h);
    ctx.restore();
  }
  function building(ctx, x, gy, w, h, { found = true, alpha = 1, rot = 0, sway = 0 } = {}) {
    if (alpha <= 0 || h <= 2) return;
    ctx.save(); ctx.globalAlpha *= alpha; ctx.translate(x + sway, gy); ctx.rotate(rot);
    if (found) { ctx.fillStyle = '#6B6470'; rrect(ctx, -w / 2 - 40, -10, w + 80, 70, 10); ctx.fill(); ctx.strokeStyle = 'rgba(245,185,53,0.7)'; ctx.lineWidth = 4; ctx.stroke(); }
    ctx.fillStyle = found ? '#3A3944' : '#5B4B3E'; rrect(ctx, -w / 2, -h - 10, w, h, 8); ctx.fill();
    ctx.fillStyle = found ? 'rgba(255,217,120,0.75)' : 'rgba(180,170,150,0.5)';
    const cols = Math.max(1, Math.floor((w - 40) / 80));
    for (let r = 0; r < 8; r++) for (let c = 0; c < cols; c++) { const wy = -h + 20 + r * 54; if (wy > -60) continue; ctx.fillRect(-w / 2 + 26 + c * ((w - 52) / cols) + 8, wy, (w - 52) / cols - 22, 30); }
    if (!found) { ctx.fillStyle = '#8A5A2B'; ctx.beginPath(); ctx.moveTo(-w / 2 - 20, -h - 10); ctx.lineTo(0, -h - 80); ctx.lineTo(w / 2 + 20, -h - 10); ctx.closePath(); ctx.fill(); }
    ctx.restore();
  }
  function jar(ctx, x, y, w, h, fill, { color = C.gold, alpha = 1, k = 1, label = null, icon = null, size = 30 } = {}) {
    if (alpha <= 0 || k <= 0) return;
    const kk = clamp(k);
    ctx.save(); ctx.globalAlpha *= alpha * kk; ctx.translate(x, y + (1 - kk) * 40);
    ctx.save(); rrect(ctx, -w / 2, -h / 2, w, h, 30); ctx.clip();
    ctx.fillStyle = color; ctx.globalAlpha *= 0.85; ctx.fillRect(-w / 2, h / 2 - h * fill, w, h * fill); ctx.restore();
    ctx.strokeStyle = 'rgba(220,235,255,0.8)'; ctx.lineWidth = 6; rrect(ctx, -w / 2, -h / 2, w, h, 30); ctx.stroke();
    ctx.fillStyle = '#8A5A2B'; rrect(ctx, -w / 2 + 14, -h / 2 - 26, w - 28, 26, 8); ctx.fill();
    ctx.restore();
    if (icon) emoji(ctx, icon, x, y + (1 - kk) * 40 - h * 0.12, Math.min(w, h) * 0.38, alpha * kk);
    if (label) pill(ctx, label, x, y + h / 2 + size * 1.5, { size, alpha: alpha * kk });
  }
  function domino(ctx, x, base, w, h, ang, alpha = 1) {
    ctx.save(); ctx.globalAlpha *= alpha; ctx.translate(x + w / 2, base); ctx.rotate(ang);
    ctx.fillStyle = '#E8E3D8'; rrect(ctx, -w, -h, w, h, 8); ctx.fill();
    ctx.fillStyle = '#2A2933'; ctx.fillRect(-w + 6, -h / 2 - 2, w - 12, 4);
    for (const [px, py] of [[-w / 2, -h * 0.75], [-w / 2, -h * 0.25]]) { ctx.beginPath(); ctx.arc(px, py, w * 0.12, 0, 7); ctx.fill(); }
    ctx.restore();
  }
  function waves(ctx, x0, x1, y, t, { alpha = 1, color = 'rgba(76,141,240,0.55)', amp = 18, fill = true } = {}) {
    if (alpha <= 0) return;
    ctx.save(); ctx.globalAlpha *= alpha; ctx.fillStyle = color; ctx.beginPath(); ctx.moveTo(x0, H + 10);
    for (let x = x0; x <= x1; x += 12) ctx.lineTo(x, y + Math.sin(x * 0.012 + t * 2.4) * amp + Math.sin(x * 0.031 - t * 1.7) * amp * 0.4);
    ctx.lineTo(x1, H + 10); ctx.closePath(); if (fill) ctx.fill();
    ctx.strokeStyle = 'rgba(200,225,255,0.8)'; ctx.lineWidth = 4; ctx.beginPath();
    for (let x = x0; x <= x1; x += 12) { const yy = y + Math.sin(x * 0.012 + t * 2.4) * amp + Math.sin(x * 0.031 - t * 1.7) * amp * 0.4; x === x0 ? ctx.moveTo(x, yy) : ctx.lineTo(x, yy); }
    ctx.stroke(); ctx.restore();
  }

  // ---------------- 1. hook: climbing vs staying up ----------------
  S.summit = (ctx, t, sc) => {
    const tw = kw('win', sc.t0 + 1.8), tk = kw('keep', tw + 4.5), tt = kw('test', tk + 2.0), u = t - sc.t0, k = since(t, sc.t0, 0.4);
    title(ctx, WIDE ? 'పైకి ఎక్కడం vs అక్కడ నిలబడటం' : 'ఎక్కడం vs నిలబడటం', t, sc.t0 + 0.1);
    const rise = (1 - inOut(clamp(u / 1.4))) * (WIDE ? 500 : 700); // camera flies up the pillar
    const top = (WIDE ? 470 : H * 0.38) + rise, base = H + 40 + rise;
    const kwnd = since(t, tk, 0.6);
    pillar(ctx, CX, top, base, t, { wob: 0.02 + 0.08 * kwnd, alpha: k });
    wind(ctx, WIDE ? 200 : 20, CX - 140, top - 200, top + 60, t, kwnd);
    const ka = appear(t, tw, 0.5);
    if (ka > 0) goldPill(ctx, 'సంపాదించడం = విజయం', WIDE ? CX - 470 : CX, WIDE ? top - 90 : H * 0.25, { size: WIDE ? 36 : 36, icon: '🏆', scale: ka });
    if (t > tk) pill(ctx, 'ఏళ్ల తరబడి నిలబెట్టుకోవడం?', WIDE ? CX + 480 : CX, WIDE ? top + 40 : H * 0.48, { size: WIDE ? 34 : 34, icon: '⚖️', scale: appear(t, tk) });
    if (t > tt) redPill(ctx, 'అంతకంటే పెద్ద పరీక్ష!', WIDE ? CX + 480 : CX, WIDE ? top + 150 : H * 0.55, { size: WIDE ? 38 : 38, scale: appear(t, tt) });
  };

  S.fall = (ctx, t, sc) => {
    const tp = kw('peak', sc.t0 + 1.3), tl = kw('lost', tp + 3.0), tq = kw('why', tl + 0.8), k = since(t, sc.t0, 0.4);
    title(ctx, 'పైకి వెళ్లి... అన్నీ కోల్పోయారు', t, sc.t0 + 0.1);
    const { gx, gy, gw, gh } = G();
    axes(ctx, gx, gy, gw, gh, k, { yl: 'సంపద', xl: 'సంవత్సరాలు' });
    const fn = (f) => (f < 0.45 ? 0.08 + 0.82 * Math.pow(f / 0.45, 1.8) : f < 0.62 ? lerp(0.9, 0.06, inOut((f - 0.45) / 0.17)) : 0.06);
    const f = t < tp ? 0.45 * clamp((t - sc.t0 - 0.2) / Math.max(0.6, tp - sc.t0 - 0.2)) : t < tl ? 0.45 + 0.17 * clamp((t - tl + 0.6) / 0.6) : 0.62 + 0.3 * clamp((t - tl) / 2.5);
    const pts = chartPts(gx, gy, gw, gh, f, fn, 120);
    line(ctx, pts, { color: t > tl - 0.6 ? '#FF7A59' : C.gold, width: 10, glowC: 'rgba(245,185,53,0.6)' });
    const [x, y] = pts[pts.length - 1]; dot(ctx, x, y, 11, t > tl - 0.6 ? '#FFFFFF' : C.gold);
    const kp = appear(t, tp, 0.4);
    if (kp > 0) { emoji(ctx, '👑', gx + gw * 0.45, gy - gh * 0.9 - 70, 90 * kp); goldPill(ctx, 'గొప్ప స్థాయి', gx + gw * 0.45 - (WIDE ? 260 : 200), gy - gh * 0.9, { size: WIDE ? 32 : 30, scale: kp }); }
    const kl = appear(t, tl, 0.4);
    if (kl > 0) { emoji(ctx, '💸', gx + gw * 0.66, gy - gh * 0.3, 100 * kl); redPill(ctx, 'కొన్నేళ్లలోనే అన్నీ కోల్పోయారు', gx + gw * (WIDE ? 0.72 : 0.6), gy - gh * 0.55, { size: WIDE ? 32 : 30, scale: kl }); }
    if (t > tq) txt(ctx, '?', gx + gw * 0.88, gy - gh * 0.8, { size: 170 * appear(t, tq, 0.4), fam: 'Inter', weight: 800, color: C.gold });
  };

  S.minds = (ctx, t, sc) => {
    const te = kw('earnmind', sc.t0 + 1.2), tk = kw('keepmind', te + 3.2), k = since(t, sc.t0, 0.4);
    title(ctx, 'ఆలోచన వేరు... ఆలోచన వేరు!', t, sc.t0 + 0.1, { gold: true });
    const pw = WIDE ? 640 : 820, ph = WIDE ? 480 : 330;
    const P1 = WIDE ? [CX - 400, 600] : [CX, H * 0.35], P2 = WIDE ? [CX + 400, 600] : [CX, H * 0.56];
    const k1 = appear(t, te, 0.5), k2 = appear(t, tk, 0.5);
    block(ctx, P1[0], P1[1], pw, ph, '🚀', 'సంపాదించే ఆలోచన', { k: k1, size: WIDE ? 44 : 42, lit: 0 });
    if (k1 > 0) txt(ctx, 'రిస్క్ • ఆశ • వేగం', P1[0], P1[1] + ph * 0.38, { size: WIDE ? 30 : 28, color: C.muted, alpha: clamp(k1) });
    block(ctx, P2[0], P2[1], pw, ph, '🛡️', 'కాపాడే ఆలోచన', { k: k2, size: WIDE ? 44 : 42, lit: 1, tint: '#232B3A' });
    if (k2 > 0) txt(ctx, 'వినయం • జాగ్రత్త • ఓపిక', P2[0], P2[1] + ph * 0.38, { size: WIDE ? 30 : 28, color: C.gold2, alpha: clamp(k2) });
    if (t > tk) txt(ctx, '≠', WIDE ? CX : CX + 420, WIDE ? 600 : H * 0.455, { size: WIDE ? 140 : 110, fam: 'Inter', weight: 800, color: C.gold, alpha: since(t, tk + 0.3, 0.4) });
  };

  // ---------------- 2. courage vs caution ----------------
  function splitBg(ctx, t, leftLit, rightLit) {
    if (!WIDE) return;
    ctx.save(); ctx.globalAlpha *= 0.5; ctx.strokeStyle = 'rgba(232,227,216,0.35)'; ctx.lineWidth = 3; ctx.setLineDash([14, 12]);
    ctx.beginPath(); ctx.moveTo(CX, 220); ctx.lineTo(CX, 940); ctx.stroke(); ctx.restore();
    txt(ctx, 'సంపాదించడం', W * 0.25, 225, { size: 34, weight: 700, color: C.gold2, alpha: 0.4 + 0.6 * leftLit });
    txt(ctx, 'కాపాడుకోవడం', W * 0.75, 225, { size: 34, weight: 700, color: '#BFD3F2', alpha: 0.4 + 0.6 * rightLit });
  }
  function runnerSide(ctx, t, alpha) {
    const cx = WIDE ? W * 0.25 : CX, hy = WIDE ? 300 : H * 0.27, by = WIDE ? 950 : H * 0.66;
    road(ctx, cx, hy, by, WIDE ? 40 : 40, WIDE ? 760 : 900, t, { alpha, spd: 2.2 });
    runner(ctx, cx, lerp(hy, by, 0.9), WIDE ? 1.7 : 2.0, t * 1.4, { alpha, color: C.gold });
    if (alpha > 0.5) for (let i = 0; i < 4; i++) { const f = (t * 2 + i / 4) % 1; ctx.save(); ctx.globalAlpha *= alpha * 0.5 * (1 - f); ctx.strokeStyle = '#FFFFFF'; ctx.lineWidth = 4; ctx.beginPath(); const yy = lerp(hy, by, 0.8) + i * 18; ctx.moveTo(cx - 70 - f * 120, yy); ctx.lineTo(cx - 140 - f * 120, yy); ctx.stroke(); ctx.restore(); }
  }
  function wallSide(ctx, t, alpha, tScan) {
    const x0 = WIDE ? W * 0.56 : 300, x1 = WIDE ? W - 140 : W - 60, y0 = WIDE ? 380 : H * 0.42, y1 = WIDE ? 880 : H * 0.64;
    bricks(ctx, x0 + 150, y0, x1 - x0 - 150, y1 - y0, alpha);
    const dx = (x0 + 150 + x1) / 2;
    ctx.save(); ctx.globalAlpha *= alpha; ctx.fillStyle = '#2A2933'; rrect(ctx, dx - 70, y1 - 230, 140, 230, 12); ctx.fill(); ctx.strokeStyle = C.gold; ctx.lineWidth = 4; ctx.stroke(); ctx.restore();
    emoji(ctx, '🔒', dx, y1 - 115, 70, alpha);
    person(ctx, x0 + 50, y1, WIDE ? 2.4 : 2.2, '#BFD3F2', alpha);
    emoji(ctx, '👷', x0 + 50, y1 - 52 * (WIDE ? 2.4 : 2.2), 40 * (WIDE ? 2.4 : 2.2) * 0.9, alpha);
    const sx = lerp(x0 + 200, x1 - 60, 0.5 + 0.45 * Math.sin((t - tScan) * 1.2)), sy = lerp(y0 + 40, y1 - 260, 0.5 + 0.5 * Math.sin((t - tScan) * 1.9));
    emoji(ctx, '🔍', sx, sy, 90, alpha * since(t, tScan, 0.4));
  }
  S.bold = (ctx, t, sc) => {
    const tr = kw('risk', sc.t0 + 0.3), th = kw('hope', tr + 2.0), ta = kw('art', th + 3.6), tc = kw('courage', ta + 1.2), tg = kw('guess', tc + 0.8), tp = kw('push', tg + 1.4), k = since(t, sc.t0, 0.4);
    title(ctx, 'సంపాదించడం = ధైర్యం', t, sc.t0 + 0.1);
    splitBg(ctx, t, 1, 0.2);
    runnerSide(ctx, t, k);
    if (WIDE) { ctx.save(); ctx.globalAlpha *= 0.3 * k; ctx.fillStyle = C.panel; rrect(ctx, CX + 80, 300, W / 2 - 220, 600, 26); ctx.fill(); ctx.restore(); txt(ctx, '🛡️ ?', W * 0.75, 600, { size: 120, alpha: 0.25 * k }); }
    const lx = WIDE ? W * 0.25 : CX, tags = [['రిస్క్', '🎲', tr, -1, 0], ['ఆశావాదం', '☀️', th, 1, 0], ['ధైర్యం', '💪', tc, -1, 1], ['అంచనా', '🎯', tg, 1, 1], ['దూకుడు', '⚡', tp, 0, 2]];
    tags.forEach(([s, ic, ti, side, row]) => {
      const a = appear(t, ti, 0.45); if (a <= 0) return;
      const x = lx + side * (WIDE ? 250 : 270), y = (WIDE ? 380 : H * 0.3) + row * (WIDE ? 150 : H * 0.07);
      pill(ctx, s, x, y, { size: WIDE ? 34 : 36, icon: ic, scale: a });
    });
    if (t > ta) goldPill(ctx, 'ఇది ఒక కళ', lx, WIDE ? 830 : H * 0.84, { size: WIDE ? 38 : 40, icon: '🎨', scale: appear(t, ta), alpha: 1 - since(t, tc, 0.4) });
  };

  S.careful = (ctx, t, sc) => {
    const to = kw('opposite', sc.t0 + 4.6), thu = kw('humble', to + 1.8), tc = kw('caution', thu + 0.9), tf = kw('fear', tc + 2.3), k = since(t, sc.t0, 0.4);
    title(ctx, 'కాపాడుకోవడం = జాగ్రత్త', t, sc.t0 + 0.1);
    splitBg(ctx, t, 0.2, 1);
    if (WIDE) runnerSide(ctx, t, 0.25 * k);
    if (WIDE) { const ko = appear(t, to, 0.5); if (ko > 0) pill(ctx, 'వ్యతిరేక గుణాలు', CX, 300, { size: 32, icon: '⇄', scale: ko }); }
    wallSide(ctx, t, k, sc.t0 + 0.5);
    const tags = [['వినయం', '🙏', thu], ['జాగ్రత్త', '🔍', tc], ['కొద్దిపాటి భయం', '😟', tf]];
    tags.forEach(([s, ic, ti], i) => {
      const a = appear(t, ti, 0.45); if (a <= 0) return;
      const x = WIDE ? W * 0.25 : (i < 2 ? CX + (i ? 230 : -230) : CX), y = WIDE ? 440 + i * 150 : H * (i < 2 ? 0.27 : 0.335);
      (i === 2 ? redPill : goldPill)(ctx, s, x, y, { size: WIDE ? 40 : 36, icon: ic, scale: a });
    });
  };

  S.ego = (ctx, t, sc) => {
    const te = kw('ego', sc.t0 + 2.8), tsl = kw('slip', te + 2.4), u = t - sc.t0, k = since(t, sc.t0, 0.4);
    title(ctx, 'అహంకారం వచ్చిన రోజే...', t, sc.t0 + 0.1);
    const px = WIDE ? 640 : 300, py = WIDE ? 880 : H * 0.62, s = WIDE ? 3.6 : 3.2, puff = 1 + 0.25 * since(t, te, 0.6);
    person(ctx, px, py, s, '#8E8A98', k);
    emoji(ctx, '😎', px, py - 52 * s, 34 * s * puff, k);
    emoji(ctx, '👑', px, py - 52 * s - 26 * s * puff, 22 * s, k * since(t, sc.t0 + 0.6, 0.4));
    bubble(ctx, px - (WIDE ? 120 : 220), WIDE ? 330 : H * 0.27, "నాకు అన్నీ తెలుసు! 😏", { side: 1, avatar: '#8E8A98', scale: appear(t, sc.t0 + 0.3, 0.5), size: WIDE ? 36 : 32 });
    if (t > te) redPill(ctx, 'అహంకారం', px, py + (WIDE ? 50 : 60), { size: WIDE ? 36 : 34, icon: '🎈', scale: appear(t, te) });
    // the money bag leaks
    const bx = WIDE ? 1320 : CX + 230, by = WIDE ? 560 : H * 0.42, kb = appear(t, sc.t0 + 0.5, 0.5);
    emoji(ctx, '💰', bx, by, (WIDE ? 240 : 210) * kb);
    const ks = since(t, tsl - 0.3, 0.4);
    if (ks > 0) {
      ctx.save(); ctx.strokeStyle = '#1A1206'; ctx.lineWidth = 6; ctx.globalAlpha *= ks; ctx.beginPath(); ctx.moveTo(bx - 20, by + 40); ctx.lineTo(bx + 5, by + 70); ctx.lineTo(bx - 10, by + 95); ctx.stroke(); ctx.restore();
      for (let i = 0; i < 8; i++) { const f = ((t - tsl) * 0.9 + i / 8) % 1; if (t - tsl < i * 0.12) continue; rollCoin(ctx, bx - 5 + Math.sin(i * 3) * 30, lerp(by + 100, (WIDE ? 920 : H * 0.66), f * f), WIDE ? 26 : 24, f * 6, (1 - f) * ks); }
      redPill(ctx, 'సంపద జారిపోతోంది', bx, WIDE ? by - 170 : by - 150, { size: WIDE ? 34 : 32, icon: '📉', scale: appear(t, tsl) });
    }
  };

  S.humble = (ctx, t, sc) => {
    const ts = kw('strength', sc.t0 + 2.6), u = t - sc.t0, k = since(t, sc.t0, 0.4);
    title(ctx, 'వినయమే అసలైన బలం', t, sc.t0 + 0.1, { gold: true });
    const px = WIDE ? 760 : CX - 200, py = WIDE ? 860 : H * 0.6, s = WIDE ? 3.4 : 3.0;
    const kg = since(t, ts, 0.6);
    glow(ctx, px, py - 50 * s, 260, '245,185,53', 0.5 * kg);
    person(ctx, px, py, s, C.gold, k);
    emoji(ctx, '🙏', px + 40 * s * 0.0, py - 18 * s, 22 * s, k * since(t, sc.t0 + 0.4, 0.4));
    const cx = WIDE ? 1200 : CX + 220;
    for (let i = 0; i < 9; i++) { const a = since(t, sc.t0 + 0.4 + i * 0.12, 0.3); if (a <= 0) continue; ctx.save(); ctx.globalAlpha *= a; ctx.fillStyle = i % 2 ? '#F0B032' : '#E2A228'; rrect(ctx, cx - 110, py - 26 - i * 30 - (1 - a) * 30, 220, 28, 14); ctx.fill(); ctx.strokeStyle = '#8E6312'; ctx.lineWidth = 3; ctx.stroke(); ctx.restore(); }
    if (kg > 0) { glow(ctx, cx, py - 140, 240, '245,185,53', 0.45 * kg); check(ctx, cx + 150, py - 300, 44, kg); }
    pill(ctx, 'వచ్చిన దానికంటే...', WIDE ? CX : CX, WIDE ? 290 : H * 0.26, { size: WIDE ? 32 : 34, alpha: since(t, sc.t0 + 0.3, 0.4) * (1 - 0.6 * kg) });
    if (kg > 0) goldPill(ctx, 'నిలబెట్టుకునే వినయమే బలం', WIDE ? CX : CX, WIDE ? 380 : H * 0.32, { size: WIDE ? 40 : 38, icon: '💪', scale: appear(t, ts) });
  };

  // ---------------- 3. survival first ----------------
  S.perfect = (ctx, t, sc) => {
    const tp = kw('p100', sc.t0 + 4.2), tn = kw('never', tp + 5.2), u = t - sc.t0, k = since(t, sc.t0, 0.4);
    title(ctx, "'100% పర్ఫెక్ట్' ప్లాన్?", t, sc.t0 + 0.1);
    const x = CX + (t > tn ? shake(t, tn, 16) : 0), y = WIDE ? 580 : H * 0.44, w = WIDE ? 520 : 600, h = WIDE ? 600 : 700;
    card(ctx, x, y, w, h, { head: 'ఆర్థిక ప్లాన్', alpha: k, scale: appear(t, sc.t0 + 0.2, 0.6), stamp: '100% ✓', stampK: since(t, tp, 0.4), stampColor: C.greenD, rot: t > tn ? -0.04 * since(t, tn, 0.4) : 0 });
    const kn = appear(t, tn, 0.5);
    if (kn > 0) {
      cross(ctx, x, y + h * 0.1, (WIDE ? 130 : 130) * kn);
      redPill(ctx, 'నిజ జీవితంలో అలా జరగదు', WIDE ? x + 560 : CX, WIDE ? y : H * 0.84, { size: WIDE ? 34 : 36, scale: kn });
    }
    if (WIDE && t > tp) txt(ctx, '🤞', x - 480, y - 40, { size: 130, alpha: since(t, tp, 0.4) * (1 - since(t, tn, 0.4)) });
  };

  const SHOCKS = [['🏥', 'ఆరోగ్య సమస్య', 'health'], ['💼', 'ఉద్యోగ మార్పు', 'job'], ['📉', 'మార్కెట్ పతనం', 'crash']];
  S.shocks = (ctx, t, sc) => {
    const ta = kw('anytime', sc.t0 + 4.8), k = since(t, sc.t0, 0.4);
    title(ctx, 'అనుకోని దెబ్బలు', t, sc.t0 + 0.1);
    const gyL = WIDE ? 800 : H * 0.66;
    ctx.save(); ctx.globalAlpha *= k; ctx.strokeStyle = 'rgba(232,227,216,0.45)'; ctx.lineWidth = 5; ctx.beginPath(); ctx.moveTo(WIDE ? 160 : 40, gyL); ctx.lineTo(WIDE ? W - 160 : W - 40, gyL); ctx.stroke(); ctx.restore();
    let sh = 0;
    SHOCKS.forEach(([e, s, key], i) => {
      const ti = kw(key, sc.t0 + 0.5 + i * 1.3), f = clamp((t - (ti - 0.45)) / 0.45); if (f <= 0) return;
      sh += shake(t, ti, 10);
      const w = WIDE ? 480 : 820, h = WIDE ? 300 : 210, tx = WIDE ? CX + (i - 1) * 540 : CX, ty = WIDE ? gyL - h / 2 - 10 : H * (0.33 + i * 0.12);
      const y = lerp(-300, ty, f * f), rot = (1 - f) * (i - 1) * 0.3;
      ctx.save(); ctx.translate(tx, y); ctx.rotate(rot); ctx.translate(-tx, -y);
      block(ctx, tx, y, w, h, e, s, { size: WIDE ? 38 : 36, tint: '#3A2A2E' });
      ctx.restore();
      if (f >= 1 && t - ti < 0.5) { ctx.save(); ctx.globalAlpha *= 1 - (t - ti) / 0.5; ctx.strokeStyle = C.red; ctx.lineWidth = 5; ctx.beginPath(); ctx.arc(tx, ty, 120 + (t - ti) * 300, 0, 7); ctx.stroke(); ctx.restore(); }
    });
    if (t > ta) { warn(ctx, WIDE ? CX : CX - 330, WIDE ? 330 : H * 0.235, 60 * appear(t, ta, 0.4)); redPill(ctx, 'ఎప్పుడైనా రావచ్చు', WIDE ? CX + 260 : CX + 60, WIDE ? 330 : H * 0.235, { size: WIDE ? 36 : 34, scale: appear(t, ta) }); }
  };

  S.survival = (ctx, t, sc) => {
    const ts = kw('survival', sc.t0 + 0.8), k = since(t, sc.t0, 0.4), u = t - sc.t0;
    rays(ctx, CX, CY, t, { alpha: 0.28 * k });
    pill(ctx, 'అందుకే', CX, WIDE ? 230 : H * 0.25, { size: WIDE ? 34 : 40, alpha: since(t, sc.t0 + 0.1, 0.3) });
    const ks = appear(t, ts - 0.3, 0.6);
    glow(ctx, CX, CY - (WIDE ? 120 : 160), 260, '245,185,53', 0.5 * clamp(ks));
    emoji(ctx, '🛡️', CX, CY - (WIDE ? 120 : 160), (WIDE ? 170 : 190) * ks);
    ctx.save(); ctx.translate(CX, CY + (WIDE ? 90 : 90)); ctx.scale(ks, ks);
    txt(ctx, 'సర్వైవల్ ఫస్ట్!', 0, 0, { size: WIDE ? 140 : 120, fam: FT.title, weight: 400, grad: ['#FFE9A8', '#EFA21F'] });
    ctx.restore();
    for (let i = 0; i < 8; i++) sparkle(ctx, CX + Math.cos(i * 0.8) * (WIDE ? 760 : 430), CY + Math.sin(i * 1.9) * (WIDE ? 300 : 480), 14, k * (0.4 + 0.6 * Math.abs(Math.sin(u * 2 + i))));
  };

  S.storm = (ctx, t, sc) => {
    const th = kw('hit', sc.t0 + 3.6), tw = kw('withstand', th + 0.9), te = kw('enough', tw + 2.5), u = t - sc.t0, k = since(t, sc.t0, 0.4);
    title(ctx, 'దెబ్బ తగిలినా... నిలబడాలి', t, sc.t0 + 0.1);
    const gy = WIDE ? 860 : H * 0.62, bx = WIDE ? CX - 300 : CX - 220, sx = WIDE ? CX + 380 : CX + 270;
    const kst = since(t, th - 1.6, 1.0);
    if (kst > 0) { cloud(ctx, WIDE ? 380 : 220, WIDE ? 300 : H * 0.25, (WIDE ? 1.3 : 1.0) * kst); rain(ctx, WIDE ? 400 : 240, WIDE ? 350 : H * 0.28, 320, 500, t, { alpha: kst }); if (((t - th) % 1.7 + 1.7) % 1.7 < 0.15 && t > th - 0.5) bolt(ctx, WIDE ? 450 : 260, WIDE ? 340 : H * 0.27, 1.0, 1); wind(ctx, WIDE ? 120 : 10, WIDE ? 1500 : W - 100, WIDE ? 420 : H * 0.33, gy - 120, t, kst, 7); }
    ctx.save(); ctx.globalAlpha *= k; ctx.strokeStyle = 'rgba(232,227,216,0.45)'; ctx.lineWidth = 5; ctx.beginPath(); ctx.moveTo(WIDE ? 160 : 20, gy); ctx.lineTo(WIDE ? W - 160 : W - 20, gy); ctx.stroke(); ctx.restore();
    const sway = t > th ? Math.sin((t - th) * 7) * 3 * Math.exp(-(t - th) * 0.4) : 0;
    building(ctx, bx, gy, WIDE ? 280 : 250, (WIDE ? 460 : 520) * inOut(clamp(u / 1.0)), { found: true, sway, alpha: k });
    const col = inOut(clamp((t - th) / 1.2));
    building(ctx, sx, gy, WIDE ? 200 : 180, (WIDE ? 230 : 240) * inOut(clamp(u / 1.0)), { found: false, rot: col * 1.25, alpha: k * (1 - 0.6 * since(t, th + 1.4, 0.8)) });
    if (col > 0.3) for (let i = 0; i < 6; i++) { const f = clamp((t - th - 0.4 - i * 0.05) / 1.0); ctx.save(); ctx.globalAlpha *= (1 - f) * 0.9; ctx.fillStyle = '#8A6A52'; ctx.fillRect(sx + 60 + i * 26 + f * 80, gy - 60 - i * 10 + f * f * 70, 22, 14); ctx.restore(); }
    if (kst > 0) waves(ctx, 0, W, gy - 30 * kst, t, { alpha: kst * 0.6, amp: 12 });
    if (t > tw) greenPill(ctx, 'బలమైన పునాది ✓', bx, gy + (WIDE ? 70 : 60), { size: WIDE ? 32 : 30, scale: appear(t, tw) });
    if (t > th + 0.6) redPill(ctx, 'పునాది లేదు ✗', sx, gy + (WIDE ? 70 : 60), { size: WIDE ? 32 : 30, scale: appear(t, th + 0.6) });
    pill(ctx, 'పర్ఫెక్ట్ అవసరం లేదు', WIDE ? W - 420 : CX, WIDE ? 300 : H * 0.235, { size: WIDE ? 32 : 32, icon: '👌', alpha: since(t, sc.t0 + 0.4, 0.4) * (1 - since(t, te - 0.2, 0.3)) });
    if (t > te) goldPill(ctx, 'తట్టుకునే శక్తి ఉంటే చాలు', WIDE ? W - 450 : CX, WIDE ? 300 : H * 0.235, { size: WIDE ? 34 : 34, icon: '🛡️', scale: appear(t, te) });
  };

  S.stayin = (ctx, t, sc) => {
    const ts = kw('stay', sc.t0 + 0.9), tr = kw('rise', ts + 1.5), k = since(t, sc.t0, 0.4);
    title(ctx, 'ఆటలో మిగిలి ఉంటేనే...', t, sc.t0 + 0.1);
    const { gx, gy, gw, gh } = G();
    axes(ctx, gx, gy, gw, gh, k);
    const fn = (f) => (f < 0.32 ? 0.3 + 0.25 * f : f < 0.5 ? lerp(0.38, 0.12, inOut((f - 0.32) / 0.18)) : 0.12 + 0.85 * ex((f - 0.5) / 0.5, 3.2));
    const f = t < ts ? 0.52 * clamp((t - sc.t0) / Math.max(0.6, ts - sc.t0)) : 0.52 + 0.48 * clamp((t - ts) / Math.max(1.5, tr - ts + 1.6));
    const pts = chartPts(gx, gy, gw, gh, f, fn, 120);
    line(ctx, pts, { color: C.gold, width: 10, glowC: 'rgba(245,185,53,0.7)' });
    const [x, y] = pts[pts.length - 1];
    person(ctx, x, y - 4, WIDE ? 1.4 : 1.3, '#F4EFE6', k);
    if (t > ts) greenPill(ctx, 'ఆటలో ఉన్నారు ✓', gx + gw * 0.42, gy - gh * 0.62, { size: WIDE ? 32 : 30, scale: appear(t, ts) });
    if (t > tr) goldPill(ctx, 'మళ్లీ పైకి!', gx + gw * (WIDE ? 0.72 : 0.6), gy - gh * 0.95, { size: WIDE ? 36 : 34, icon: '📈', scale: appear(t, tr) });
    if (f > 0.4) emoji(ctx, '🌧️', gx + gw * 0.42, gy - gh * 0.32, 70, since(t, sc.t0 + 0.6, 0.4) * (1 - since(t, tr, 0.6)));
  };

  // ---------------- 4. practical point: the safety margin ----------------
  S.trap = (ctx, t, sc) => {
    const td = kw('debt', sc.t0 + 2.6), to = kw('onemistake', td + 1.9), ta = kw('all', to + 1.0), tn = kw('dont', ta + 2.3), u = t - sc.t0, k = since(t, sc.t0, 0.4);
    title(ctx, 'ప్రాక్టికల్ పాయింట్: చాలా స్పష్టం', t, sc.t0 + 0.1, { gold: true });
    // quicksand of debt
    const qx = WIDE ? 540 : CX, qy = WIDE ? 800 : H * 0.42, kq = appear(t, td, 0.6);
    if (kq > 0) {
      ctx.save(); ctx.globalAlpha *= clamp(kq); const g = ctx.createRadialGradient(qx, qy, 10, qx, qy, 300); g.addColorStop(0, '#3A2A1E'); g.addColorStop(1, '#6E5236');
      ctx.fillStyle = g; ctx.beginPath(); ctx.ellipse(qx, qy, 300 * kq, 90 * kq, 0, 0, 7); ctx.fill();
      ctx.strokeStyle = 'rgba(30,20,12,0.7)'; ctx.lineWidth = 4; for (let i = 1; i < 4; i++) { ctx.beginPath(); ctx.ellipse(qx, qy, 70 * i, 22 * i, 0, u * 1.5 + i, u * 1.5 + i + 4); ctx.stroke(); }
      ctx.restore();
      const sink = clamp((t - td) / 4) * 50, s = WIDE ? 2.2 : 2.0;
      ctx.save(); ctx.beginPath(); ctx.rect(qx - 200, qy - 400, 400, 400 - 10); ctx.clip(); person(ctx, qx, qy + sink, s, '#8E8A98', clamp(kq)); ctx.restore();
      emoji(ctx, '😰', qx, qy + sink - 52 * s, 32 * s, clamp(kq));
      redPill(ctx, 'అప్పుల ఊబి', qx, qy + (WIDE ? 130 : 120), { size: WIDE ? 34 : 32, icon: '💳', scale: kq });
    }
    // one mistake topples everything
    const n = 7, dx0 = WIDE ? 1080 : 170, dx1 = WIDE ? 1720 : 900, base = WIDE ? 860 : H * 0.64, dh = WIDE ? 170 : 150, dw = WIDE ? 42 : 40;
    const ko = appear(t, to, 0.5);
    if (ko > 0) {
      for (let i = 0; i < n; i++) { const x = lerp(dx0, dx1, i / (n - 1)), fall = inOut(clamp((t - ta - i * 0.14) / 0.3)); domino(ctx, x, base, dw, dh, fall * 1.25, clamp(ko)); }
      emoji(ctx, '👉', dx0 - 70, base - dh * 0.7, 70, clamp(ko) * (1 - since(t, ta + 0.3, 0.3)));
      pill(ctx, 'ఒక్క తప్పు', dx0 + 40, base - dh - 60, { size: WIDE ? 32 : 30, icon: '❗', scale: ko });
      if (t > ta + 0.6) redPill(ctx, 'సర్వస్వం పోయింది', (dx0 + dx1) / 2 + 80, base + (WIDE ? 60 : 55), { size: WIDE ? 32 : 30, scale: appear(t, ta + 0.6) });
    }
    const kn = appear(t, tn, 0.5);
    if (kn > 0) { emoji(ctx, '✋', CX, WIDE ? 330 : H * 0.25, (WIDE ? 140 : 130) * kn); redPill(ctx, 'ఇలాంటి నిర్ణయాలు వద్దు', CX, WIDE ? 450 : H * 0.315, { size: WIDE ? 40 : 38, scale: kn }); }
  };

  S.bridge = (ctx, t, sc) => {
    const tm = kw('margin', sc.t0 + 1.6), u = t - sc.t0, k = since(t, sc.t0, 0.4);
    title(ctx, WIDE ? 'సేఫ్టీ మార్జిన్ (Room for Error)' : 'సేఫ్టీ మార్జిన్', t, sc.t0 + 0.1, { gold: true });
    // blueprint grid
    ctx.save(); ctx.globalAlpha *= 0.35 * k; ctx.strokeStyle = 'rgba(120,170,255,0.25)'; ctx.lineWidth = 1.5;
    for (let x = 0; x < W; x += 60) { ctx.beginPath(); ctx.moveTo(x, WIDE ? 200 : H * 0.21); ctx.lineTo(x, WIDE ? 940 : H * 0.67); ctx.stroke(); }
    for (let y = WIDE ? 200 : H * 0.21; y < (WIDE ? 940 : H * 0.67); y += 60) { ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(W, y); ctx.stroke(); }
    ctx.restore();
    const x0 = WIDE ? 200 : 70, x1 = WIDE ? 1240 : 1010, dy = WIDE ? 560 : H * 0.34, py = WIDE ? 860 : H * 0.43, kd = inOut(clamp(u / 1.2));
    ctx.save(); ctx.globalAlpha *= k; ctx.strokeStyle = '#DCE6F7'; ctx.lineWidth = 6; ctx.lineCap = 'round';
    ctx.beginPath(); ctx.moveTo(x0, dy); ctx.lineTo(lerp(x0, x1, kd), dy); ctx.stroke();
    const seg = 6; ctx.lineWidth = 3;
    for (let i = 0; i < seg; i++) { const a = lerp(x0, x1, i / seg), b = lerp(x0, x1, (i + 1) / seg); if (b > lerp(x0, x1, kd)) break; ctx.beginPath(); ctx.moveTo(a, dy); ctx.lineTo((a + b) / 2, dy - (WIDE ? 90 : 70)); ctx.lineTo(b, dy); ctx.moveTo((a + b) / 2, dy - (WIDE ? 90 : 70)); ctx.lineTo((a + b) / 2 + (b - a), dy - (WIDE ? 90 : 70)); ctx.stroke(); }
    ctx.lineWidth = 8; for (const f of [0.02, 0.5, 0.98]) { const x = lerp(x0, x1, f); ctx.beginPath(); ctx.moveTo(x, dy); ctx.lineTo(x, py); ctx.stroke(); }
    ctx.restore();
    // load on the deck
    const kl = appear(t, sc.t0 + 0.8, 0.5);
    if (kl > 0) { const lx = (x0 + x1) / 2; ctx.save(); ctx.globalAlpha *= clamp(kl); ctx.fillStyle = '#4C5A72'; rrect(ctx, lx - 90, dy - 100 - (1 - clamp(kl)) * 60, 180, 96, 10); ctx.fill(); ctx.restore(); txt(ctx, '10 టన్నులు', lx, dy - 52 - (1 - clamp(kl)) * 60, { size: WIDE ? 28 : 26, weight: 700, alpha: clamp(kl) }); }
    // load vs capacity bars
    const bx1 = WIDE ? 1480 : CX - 160, bx2 = WIDE ? 1700 : CX + 160, bb = WIDE ? 880 : H * 0.66, bmax = WIDE ? 480 : H * 0.17, bw = WIDE ? 120 : 130;
    const kb = since(t, sc.t0 + 0.6, 0.8);
    meter(ctx, bx1, bb, bw, bmax, kb / 3, '#8FA3C2', k);
    meter(ctx, bx2, bb, bw, bmax, kb, C.green, k);
    txt(ctx, 'బరువు 10ట', bx1, bb + 32, { size: WIDE ? 26 : 24, color: C.muted, alpha: k });
    txt(ctx, 'సామర్థ్యం 30ట', bx2, bb + 32, { size: WIDE ? 26 : 24, color: C.green, alpha: k });
    const km = appear(t, tm, 0.5);
    if (km > 0) {
      ctx.save(); ctx.globalAlpha *= clamp(km); ctx.strokeStyle = C.gold; ctx.lineWidth = 5; ctx.setLineDash([12, 8]); ctx.fillStyle = 'rgba(245,185,53,0.18)';
      rrect(ctx, bx2 - bw / 2 - 12, bb - bmax - 8, bw + 24, bmax * 2 / 3 + 8, 10); ctx.fill(); ctx.stroke(); ctx.restore();
      goldPill(ctx, 'సేఫ్టీ మార్జిన్', WIDE ? bx2 - 130 : bx2 + 50, WIDE ? bb - bmax - 60 : bb - bmax - 50, { size: WIDE ? 34 : 34, icon: '🛡️', scale: km });
    }
  };

  S.reserve = (ctx, t, sc) => {
    const tf = kw('full', sc.t0 + 0.5), tl = kw('liquid', tf + 4.2), tp = kw('patience', tl + 1.3), u = t - sc.t0, k = since(t, sc.t0, 0.4);
    title(ctx, 'అంతా ఒక్కచోటే వద్దు', t, sc.t0 + 0.1);
    const split = since(t, tf + 1.8, 0.6), y = WIDE ? 600 : H * 0.42, sz = WIDE ? 30 : 30;
    if (split < 1) {
      jar(ctx, CX, y, WIDE ? 380 : 420, WIDE ? 460 : 520, 0.96, { alpha: k * (1 - split), icon: '💰', label: 'అంతా ఒక్కచోటే', size: sz });
      if (t > tf + 0.7) cross(ctx, CX + (WIDE ? 230 : 250), y - (WIDE ? 220 : 250), 70 * appear(t, tf + 0.7, 0.4), { alpha: 1 - split });
    }
    if (split > 0) {
      const xs = WIDE ? [CX - 480, CX, CX + 480] : [CX - 330, CX, CX + 330], jw = WIDE ? 260 : 270, jh = WIDE ? 340 : 360;
      jar(ctx, xs[0], y, jw, jh, 0.62, { k: split, icon: '📈', label: 'పెట్టుబడి', size: sz });
      jar(ctx, xs[1], y, jw, jh, 0.4, { k: appear(t, tl, 0.5), color: '#4C8DF0', icon: '💧', label: 'లిక్విడిటీ', size: sz });
      jar(ctx, xs[2], y, jw, jh, 0.3, { k: appear(t, tp, 0.5), color: C.green, icon: '⏳', label: 'ఓపిక', size: sz });
      if (t > tl) goldPill(ctx, 'అత్యవసరాల కోసం పక్కన', WIDE ? CX : CX, WIDE ? 300 : H * 0.235, { size: WIDE ? 34 : 34, icon: '🧯', scale: appear(t, tl) });
    }
  };

  S.float = (ctx, t, sc) => {
    const tl = kw('less', sc.t0 + 0.8), tf = kw('flood', tl + 2.4), tsv = kw('save', tf + 2.8), u = t - sc.t0, k = since(t, sc.t0, 0.4);
    title(ctx, 'కష్టకాలంలో... మునిగిపోకుండా', t, sc.t0 + 0.1);
    const gy = WIDE ? 860 : H * 0.62, lvl = lerp(gy + 40, WIDE ? 620 : H * 0.48, inOut(clamp((t - tf + 0.4) / 2.2)));
    ctx.save(); ctx.globalAlpha *= k; ctx.strokeStyle = 'rgba(232,227,216,0.4)'; ctx.lineWidth = 5; ctx.beginPath(); ctx.moveTo(0, gy); ctx.lineTo(W, gy); ctx.stroke(); ctx.restore();
    if (t > tf - 0.4) { cloud(ctx, WIDE ? 1500 : CX + 240, WIDE ? 300 : H * 0.25, WIDE ? 1.2 : 0.9, { alpha: since(t, tf - 0.4, 0.6) }); rain(ctx, WIDE ? 1520 : CX + 260, WIDE ? 340 : H * 0.27, 320, 600, t, { alpha: since(t, tf - 0.4, 0.6) }); }
    // a grey house without margin goes under; the person on the margin raft floats
    const hx = WIDE ? 1320 : CX + 260;
    building(ctx, hx, gy, WIDE ? 200 : 170, WIDE ? 200 : 200, { found: false, alpha: k });
    const bob = Math.sin(t * 2.2) * 6, rx = WIDE ? 620 : CX - 180, ry = Math.min(gy, lvl) + bob;
    ctx.save(); ctx.globalAlpha *= k; ctx.fillStyle = '#8A5A2B'; rrect(ctx, rx - 150, ry - 16, 300, 34, 10); ctx.fill(); ctx.fillStyle = C.gold; rrect(ctx, rx - 150, ry - 16, 300, 10, 6); ctx.fill(); ctx.restore();
    person(ctx, rx, ry - 16, WIDE ? 2.3 : 2.1, C.gold, k);
    waves(ctx, 0, W, lvl, t, { alpha: since(t, tf - 0.4, 0.5), amp: 14 });
    pill(ctx, 'సేఫ్టీ మార్జిన్', rx, ry + 60, { size: WIDE ? 28 : 28, icon: '🛟', alpha: k });
    if (t > tl) pill(ctx, 'లాభం కొంచెం తక్కువ?', WIDE ? 1320 : CX, WIDE ? 380 : H * 0.235, { size: WIDE ? 32 : 32, icon: '🤏', scale: appear(t, tl), alpha: 1 - since(t, tsv - 0.2, 0.4) });
    if (t > tsv) { greenPill(ctx, 'మునిగిపోకుండా కాపాడుతుంది ✓', CX, WIDE ? 300 : H * 0.235, { size: WIDE ? 36 : 34, scale: appear(t, tsv) }); glow(ctx, rx, ry - 60, 220, '60,203,127', 0.4 * since(t, tsv, 0.5)); }
  };

  // ---------------- 5. close ----------------
  S.final = (ctx, t, sc) => {
    const to = kw('once', sc.t0 + 1.4), td = kw('daily', to + 4.2), u = t - sc.t0, k = since(t, sc.t0, 0.5);
    title(ctx, 'ప్రతిరోజూ తీసుకునే జాగ్రత్త', t, sc.t0 + 0.1, { gold: true });
    const pull = 1 - 0.3 * inOut(clamp(u / 7));
    ctx.save(); ctx.translate(CX, CY); ctx.scale(pull, pull); ctx.translate(-CX, -CY);
    pillar(ctx, CX, WIDE ? 470 : H * 0.38, H + 200, t, { wob: 0.004, alpha: k, glowK: since(t, td, 0.8) });
    ctx.restore();
    ctx.save(); ctx.globalAlpha *= 0.35 * since(t, sc.t0 + 1.0, 1.0); ctx.strokeStyle = '#FFFFFF'; ctx.lineWidth = 3; ctx.strokeRect(WIDE ? 70 : 40, WIDE ? 60 : 50, W - (WIDE ? 140 : 80), H - (WIDE ? 120 : 100)); ctx.restore();
    if (t > to) pill(ctx, 'సంపాదన: ఒకసారి విజయం', WIDE ? 470 : CX, WIDE ? 420 : H * 0.25, { size: WIDE ? 32 : 32, icon: '🏆', scale: appear(t, to) });
    const kd = appear(t, td, 0.5);
    if (kd > 0) {
      goldPill(ctx, 'నిలబెట్టుకోవడం: ప్రతిరోజూ', WIDE ? W - 480 : CX, WIDE ? 420 : H * 0.6, { size: WIDE ? 32 : 32, icon: '🛡️', scale: kd });
      const n = 7, cw = WIDE ? 70 : 80, x0 = (WIDE ? W - 480 : CX) - (n - 1) * cw / 2, cy = WIDE ? 530 : H * 0.65;
      for (let i = 0; i < n; i++) { const a = since(t, td + 0.3 + i * 0.18, 0.3); ctx.save(); ctx.globalAlpha *= clamp(kd); ctx.strokeStyle = 'rgba(232,227,216,0.5)'; ctx.lineWidth = 3; rrect(ctx, x0 + i * cw - 26, cy - 26, 52, 52, 10); ctx.stroke(); ctx.restore(); if (a > 0) check(ctx, x0 + i * cw, cy, 22, a); }
    }
  };

  // chapter cards in the long pauses
  S.chapter = (ctx, t, sc) => {
    const k = appear(t, sc.t0 + 0.15, 0.6);
    rays(ctx, CX, CY, t, { alpha: 0.26 * clamp(k) });
    pill(ctx, sc.tag, CX, CY - (WIDE ? 150 : 190), { size: WIDE ? 32 : 40, alpha: since(t, sc.t0 + 0.3, 0.4) });
    ctx.save(); ctx.translate(CX, CY + 10); ctx.scale(k, k);
    txt(ctx, sc.text, 0, 0, { size: WIDE ? 120 : 110, fam: FT.title, weight: 400, grad: ['#FFE9A8', '#EFA21F'] });
    ctx.restore();
    emoji(ctx, sc.icon, CX, CY + (WIDE ? 150 : 170), 90 * appear(t, sc.t0 + 0.5, 0.5));
  };

  // ---------------- 3. the real story ----------------
  const BILL = { hair: '#B08A52', shirt: '#3E6FB8', skin: '#EBC3A0', glasses: true, sway: 0 };
  S.comment = (ctx, t, sc) => {
    const ct = t;
    goldPill(ctx, 'కామెంట్ చేయండి', CX, WIDE ? 110 : H * 0.16, { size: WIDE ? 44 : 50, icon: '💬', scale: appear(t, sc.t0 + 0.1) });
    const items = [
      ['నా మార్జిన్: 6 నెలల ఖర్చులు 💪', -1, '#7E6BE0'],
      ['అప్పులు లేకపోవడమే నా కవచం', 1, '#E0566B'],
      ['సర్వైవల్ ఫస్ట్ 👌', -1, '#2FAE7A'],
      ['సూపర్ ఎపిసోడ్ 🔥', 1, '#E3A12B'],
    ];
    const dur = sc.t1 - sc.t0;
    items.forEach(([s, side, av], i) => {
      const ti = sc.t0 + 0.6 + i * Math.min(2.2, (dur - 1.5) / items.length), k = appear(ct, ti, 0.45);
      const y = (WIDE ? 250 : H * 0.25) + i * (WIDE ? 140 : 150);
      const x = WIDE ? (side < 0 ? W * 0.28 : W * 0.72) : (side < 0 ? 120 : W - 190);
      bubble(ctx, x, y, s, { side: side < 0 ? 1 : -1, avatar: av, scale: k, alpha: clamp(k), size: WIDE ? 32 : 34 });
    });
    // typing indicator
    const ky = appear(t, sc.t1 - 1.6, 0.4);
    if (ky > 0) {
      const x = CX, y = WIDE ? H * 0.82 - 40 : H * 0.66;
      ctx.save(); ctx.globalAlpha *= clamp(ky); ctx.fillStyle = '#E8E3D8'; rrect(ctx, x - 70, y - 30, 140, 60, 30); ctx.fill();
      for (let i = 0; i < 3; i++) { ctx.fillStyle = '#6B6874'; ctx.beginPath(); ctx.arc(x - 34 + i * 34, y - 4 * Math.max(0, Math.sin(t * 8 - i)), 9, 0, 7); ctx.fill(); }
      ctx.restore();
    }
  };

  S.subscribe = (ctx, t, sc) => {
    const ts = kw('sub', sc.t0 + 1.6), follow = !!sc.follow;
    rays(ctx, CX, CY, t, { alpha: 0.2 * since(t, sc.t0, 0.5) });
    pill(ctx, follow ? 'ఫాలో అవ్వండి' : 'సబ్స్క్రైబ్ చేయండి', CX, WIDE ? 120 : H * 0.17, { size: WIDE ? 44 : 50, alpha: since(t, sc.t0, 0.4) });
    const done = t >= ts, k = appear(t, sc.t0 + 0.1, 0.5), press = Math.max(0, 1 - Math.abs(t - ts) / 0.12);
    const label = follow ? (done ? 'FOLLOWING ✓' : '+ FOLLOW') : (done ? 'SUBSCRIBED ✓' : 'SUBSCRIBE');
    const bw = WIDE ? 470 : 500, bh = WIDE ? 110 : 120, bx = CX - (WIDE ? 70 : 60), by = CY;
    ctx.save(); ctx.translate(bx, by); const s = k * (1 - press * 0.06); ctx.scale(s, s);
    ctx.shadowColor = 'rgba(0,0,0,0.5)'; ctx.shadowBlur = 24; ctx.shadowOffsetY = 8;
    rrect(ctx, -bw / 2, -bh / 2, bw, bh, bh / 2); ctx.fillStyle = done ? '#3A3944' : '#E62E2E'; ctx.fill();
    ctx.shadowColor = 'transparent';
    txt(ctx, label, 0, 4, { size: WIDE ? 50 : 52, fam: 'Inter', weight: 800, color: '#FFFFFF', shadow: false });
    ctx.restore();
    // bell
    const kb = appear(t, sc.t0 + 0.4, 0.5), ring = done ? Math.sin((t - ts) * 22) * Math.exp(-(t - ts) * 2.2) * 0.45 : 0;
    ctx.save(); ctx.translate(bx + bw / 2 + 110, by); ctx.rotate(ring); ctx.scale(kb, kb);
    if (done) glow(ctx, 0, 0, 160, '245,185,53', 0.5 * Math.exp(-(t - ts) * 1.2));
    emoji(ctx, '🔔', 0, 0, 110);
    ctx.restore();
    // cursor glides in and clicks on the keyword
    const kc = inOut((t - (ts - 1.0)) / 0.9);
    const cx = lerp(W * 0.85, bx + 60, kc), cy = lerp(H * 0.85, by + 10, kc);
    if (t > ts - 1.2) cursor(ctx, cx, cy, WIDE ? 1.2 : 1.4, press);
    if (done) { const kr = since(t, ts, 0.5); ctx.save(); ctx.globalAlpha *= 1 - kr; ctx.strokeStyle = '#FFFFFF'; ctx.lineWidth = 4; ctx.beginPath(); ctx.arc(bx + 60, by + 10, 20 + kr * 60, 0, 7); ctx.stroke(); ctx.restore(); }
  };

  S.thanks = (ctx, t, sc) => {
    const t0 = kw('thanks', sc.t0), u = t - t0, k = appear(t, t0, 0.7);
    rays(ctx, CX, WIDE ? H * 0.42 : H * 0.4, t, { alpha: 0.3 * clamp(k) });
    coin(ctx, CX, WIDE ? H * 0.2 : H * 0.22, 70 * appear(t, t0 + 0.3), u * 2.5, { labels: false });
    ctx.save(); ctx.translate(CX, WIDE ? H * 0.43 : H * 0.4); ctx.scale(k, k);
    txt(ctx, 'థాంక్యూ!', 0, 0, { size: WIDE ? 130 : 120, fam: FT.title, weight: 400, grad: ['#FFE9A8', '#EFA21F'] });
    ctx.restore();
    txt(ctx, 'మళ్ళీ కలుద్దాం... 👋', CX, (WIDE ? H * 0.43 : H * 0.4) + (WIDE ? 120 : 130), { size: WIDE ? 50 : 52, color: C.ink, alpha: since(t, t0 + 1.4, 0.6) });
    for (let i = 0; i < 10; i++) sparkle(ctx, CX + Math.cos(i * 0.63) * (WIDE ? 620 : 430), (WIDE ? H * 0.43 : H * 0.4) + Math.sin(i * 1.3) * (WIDE ? 200 : 300), 14, clamp(k) * (0.3 + 0.7 * Math.abs(Math.sin(u * 1.8 + i))));
    if (WIDE) presenter(ctx, W * 0.86, H + 40, 1.05, t, { arm: since(t, t0 + 0.4, 0.4), look: -0.6 });
  };

  globalThis.SCENES_DRAW = S;
})();
