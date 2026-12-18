// Every scene of "quiet compounding". A scene draws its content (no background) for film time t;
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

  // ---------------- 1. hook: the bend you cannot see ----------------
  S.brain = (ctx, t, sc) => {
    const ts = kw('speed', sc.t0 + 0.8), tc = kw('cspeed', ts + 1.7), tn = kw('nope', tc + 1.2), k = since(t, sc.t0, 0.5);
    title(ctx, 'కంటికి కనిపించని మలుపు', t, sc.t0 + 0.1);
    const { gx, gy, gw, gh } = G();
    axes(ctx, gx, gy, gw, gh, k);
    const kl = inOut((t - ts) / 1.2), kc = inOut((t - tc) / 1.6);
    line(ctx, chartPts(gx, gy, gw, gh, kl, (f) => f * 0.85), { color: '#BFC6D6', width: 8, alpha: since(t, ts, 0.3) });
    if (kl > 0.3) pill(ctx, '🧠 మెదడు ఊహ: సరళ రేఖ', WIDE ? gx + gw * 0.36 : gx + gw * 0.42, gy - gh * 0.62, { size: WIDE ? 30 : 30, scale: appear(t, ts + 0.5) });
    line(ctx, chartPts(gx, gy, gw, gh, kc, (f) => ex(f)), { color: C.gold, width: 11, alpha: since(t, tc, 0.3), glowC: 'rgba(245,185,53,0.8)' });
    if (kc > 0) { const [x, y] = chartPts(gx, gy, gw, gh, kc, ex, 1)[1]; dot(ctx, x, y, 12, C.gold); }
    if (kc > 0.6) goldPill(ctx, 'చక్రవడ్డీ', gx + gw * 0.78, gy - gh * 0.95, { size: WIDE ? 34 : 34, scale: appear(t, tc + 1.0) });
    const kn = appear(t, tn, 0.5);
    if (kn > 0) {
      emoji(ctx, '🤯', WIDE ? gx + 150 : gx + 130, gy - gh * 0.85, (WIDE ? 120 : 110) * kn);
      redPill(ctx, 'వేగం అర్థం కాదు', WIDE ? gx + 150 : gx + 160, gy - gh * 0.85 + (WIDE ? 110 : 105), { size: WIDE ? 30 : 30, scale: kn });
    }
  };

  S.flat = (ctx, t, sc) => {
    const ty = kw('years', sc.t0 + 0.5), tw = kw('work', ty + 2.6), tsv = kw('save', tw + 1.0), tf = kw('flatline', tsv + 1.4), u = t - sc.t0, k = since(t, sc.t0, 0.5);
    title(ctx, 'మొదటి కొన్ని సంవత్సరాలు...', t, sc.t0 + 0.1);
    const { gx, gy, gw, gh } = G();
    axes(ctx, gx, gy, gw, gh, k, { ticks: 10, tickLabel: (i) => String(i), xl: 'ఏళ్లు' });
    const end = Math.max(ty + 1, sc.t1 - 0.8), f1 = 0.45 * clamp((t - ty) / (end - ty));
    line(ctx, chartPts(gx, gy, gw, gh, f1, ex), { color: C.gold, width: 10, alpha: since(t, ty, 0.3) });
    if (f1 > 0) { const [x, y] = chartPts(gx, gy, gw, gh, f1, ex, 1)[1]; dot(ctx, x, y, 11, C.gold); txt(ctx, `సంవత్సరం ${Math.max(1, Math.ceil(f1 / 0.45 * 10 - 0.01))}`, x, y - 46, { size: WIDE ? 28 : 30, weight: 700, color: C.gold2 }); }
    const items = [['💼', 'కష్టపడ్డా', tw], ['🐷', 'దాచినా', tsv]];
    items.forEach(([e, s, ti], i) => {
      const a = appear(t, ti, 0.5); if (a <= 0) return;
      const x = WIDE ? gx + 260 + i * 360 : gx + 200 + i * 400, y = gy - gh * (WIDE ? 0.72 : 0.7);
      emoji(ctx, e, x, y, (WIDE ? 90 : 90) * a);
      pill(ctx, s, x, y + 90, { size: WIDE ? 30 : 32, scale: a });
    });
    const kf = appear(t, tf, 0.5);
    if (kf > 0) {
      ctx.save(); ctx.globalAlpha *= 0.5 * clamp(kf); ctx.strokeStyle = '#FFFFFF'; ctx.lineWidth = 3; ctx.setLineDash([14, 12]);
      ctx.beginPath(); ctx.moveTo(gx, gy - gh * 0.04); ctx.lineTo(gx + gw * 0.5, gy - gh * 0.04); ctx.stroke(); ctx.restore();
      pill(ctx, 'ఫలితం: చదునుగానే', WIDE ? gx + gw * 0.75 : CX, WIDE ? gy - gh * 0.3 : gy - gh * 0.3, { size: WIDE ? 32 : 34, icon: '😐', scale: kf });
    }
  };

  S.flash = (ctx, t, sc) => {
    const tm = kw('magic', sc.t0 + 1.0), tq = kw('quiet', tm + 2.2), k = since(t, sc.t0, 0.4);
    title(ctx, 'అసలు మ్యాజిక్ ఎక్కడ?', t, sc.t0 + 0.1, { gold: true });
    const { gx, gy, gw, gh } = G();
    axes(ctx, gx, gy, gw, gh, k);
    // 1-second flash of the vertical take-off, then back to the flat start
    const fl = t > tm && t < tm + 1.1 ? Math.sin(Math.PI * (t - tm) / 1.1) : 0;
    const f1 = 0.45 + 0.55 * fl;
    line(ctx, chartPts(gx, gy, gw, gh, f1, (f) => ex(f, 6)), { color: C.gold, width: 10, glowC: fl > 0 ? 'rgba(255,220,120,1)' : null });
    if (fl > 0) {
      ctx.save(); ctx.globalAlpha *= 0.25 * fl; ctx.fillStyle = '#FFFFFF'; ctx.fillRect(0, 0, W, H); ctx.restore();
      emoji(ctx, '🚀', gx + gw * f1 - 20, gy - gh * ex(f1, 6) - 40, 90, fl);
    }
    if (t > tm + 1.1) emoji(ctx, '❓', gx + gw * 0.75, gy - gh * 0.55, 120 * appear(t, tm + 1.1, 0.4));
    // highlight the quiet stretch
    const kq = appear(t, tq, 0.6);
    if (kq > 0) {
      const bw = gw * 0.47 * clamp(kq), bh = gh * 0.3;
      ctx.save(); ctx.fillStyle = 'rgba(245,185,53,0.12)'; ctx.strokeStyle = C.gold; ctx.lineWidth = 4; ctx.setLineDash([16, 10]);
      rrect(ctx, gx + 6, gy - bh, bw, bh - 6, 16); ctx.fill(); ctx.stroke(); ctx.restore();
      for (let i = 0; i < 7; i++) sparkle(ctx, gx + 40 + hash(i, 3) * gw * 0.4, gy - 30 - hash(i, 7) * bh * 0.7, 14, clamp(kq) * Math.abs(Math.sin(t * 3 + i)));
      goldPill(ctx, 'నిశ్శబ్ద కాలం', gx + gw * 0.24, gy - bh - 50, { size: WIDE ? 34 : 36, icon: '🤫', scale: kq });
    }
  };

  S.episode = (ctx, t, sc) => {
    const tt = kw('truth', sc.t0 + 2.5), k = since(t, sc.t0, 0.5), u = t - sc.t0;
    rays(ctx, CX, CY, t, { alpha: 0.26 * k });
    pill(ctx, 'ఈ రోజు టాపిక్', CX, WIDE ? 220 : H * 0.26, { size: WIDE ? 32 : 40, alpha: since(t, sc.t0 + 0.2, 0.4) });
    const kt = appear(t, sc.t0 + 0.3, 0.6);
    ctx.save(); ctx.translate(CX, CY - (WIDE ? 70 : 90)); ctx.scale(kt, kt);
    txt(ctx, 'నిశ్శబ్దంగా పెరిగే', 0, WIDE ? -55 : -65, { size: WIDE ? 104 : 100, fam: FT.title, weight: 400, grad: ['#FFFFFF', '#E9DFC9'] });
    txt(ctx, 'చక్రవడ్డీ', 0, WIDE ? 75 : 75, { size: WIDE ? 124 : 124, fam: FT.title, weight: 400, grad: ['#FFE9A8', '#EFA21F'] });
    ctx.restore();
    const gw = WIDE ? 700 : 640, gh = WIDE ? 190 : 230, gx = CX - gw / 2, gy = CY + (WIDE ? 330 : 420), kd = inOut((t - tt) / 1.4);
    if (kd > 0) { line(ctx, chartPts(gx, gy, gw, gh, kd, ex), { color: C.gold, width: 9, glowC: 'rgba(245,185,53,0.9)' }); const [x, y] = chartPts(gx, gy, gw, gh, kd, ex, 1)[1]; dot(ctx, x, y, 10, C.gold); }
    for (let i = 0; i < 8; i++) sparkle(ctx, CX + Math.cos(i * 0.8) * (WIDE ? 760 : 430), CY + Math.sin(i * 1.9) * (WIDE ? 300 : 480), 14, k * (0.4 + 0.6 * Math.abs(Math.sin(u * 2 + i))));
  };

  // ---------------- 2. time is the real power ----------------
  S.exit = (ctx, t, sc) => {
    const tsl = kw('slow', sc.t0 + 1.2), tq = kw('quit', sc.t1 - 2.0), k = since(t, sc.t0, 0.4);
    title(ctx, 'గ్రాఫ్ లేచేలోపే ఆపేస్తారు', t, sc.t0 + 0.1);
    const { gx, gy, gw, gh } = G(), N = 14, bw = gw / N * 0.62, stopAt = 9;
    axes(ctx, gx, gy, gw, gh, k, { xl: 'సంవత్సరాలు' });
    const val = (i) => 0.03 + 0.97 * ex(i / (N - 1), 4.2);
    const shown = Math.min(stopAt, Math.floor(clamp((t - sc.t0 - 0.3) / Math.max(1, tq - sc.t0 - 0.6)) * stopAt + 0.999));
    for (let i = 0; i < N; i++) {
      const x = gx + gw * (i + 0.6) / N, h = gh * val(i);
      if (i < shown) {
        const a = appear(t, sc.t0 + 0.3 + i * (tq - sc.t0 - 0.6) / stopAt, 0.3);
        ctx.save(); ctx.fillStyle = C.gold; ctx.globalAlpha *= clamp(a); rrect(ctx, x - bw / 2, gy - h * clamp(a), bw, h * clamp(a), 6); ctx.fill(); ctx.restore();
      } else if (i >= stopAt && t > tq + 0.8) {
        const a = since(t, tq + 0.8 + (i - stopAt) * 0.12, 0.4);
        ctx.save(); ctx.globalAlpha *= 0.5 * a; ctx.strokeStyle = '#8E8A98'; ctx.lineWidth = 3; ctx.setLineDash([10, 8]); rrect(ctx, x - bw / 2, gy - h * a, bw, h * a, 6); ctx.stroke(); ctx.restore();
      }
    }
    if (t > tsl) pill(ctx, 'చాలా నెమ్మదిగా', gx + gw * 0.3, gy - gh * 0.42, { size: WIDE ? 32 : 32, icon: '🐢', scale: appear(t, tsl), alpha: 1 - 0.6 * since(t, tq, 0.4) });
    const kq = appear(t, tq, 0.5);
    if (kq > 0) {
      const xs = gx + gw * (stopAt + 0.1) / N;
      ctx.save(); ctx.strokeStyle = C.red; ctx.lineWidth = 7; ctx.globalAlpha *= clamp(kq); ctx.beginPath(); ctx.moveTo(xs, gy - gh * 0.75); ctx.lineTo(xs, gy + 10); ctx.stroke(); ctx.restore();
      ctx.save(); ctx.translate(xs, gy - gh * 0.8); ctx.scale(kq, kq); ctx.fillStyle = C.red; rrect(ctx, -90, -38, 180, 76, 12); ctx.fill();
      txt(ctx, 'EXIT 🚪', 0, 3, { size: 38, fam: 'Inter', weight: 800, color: '#FFFFFF', shadow: false }); ctx.restore();
      const wk = clamp((t - tq) / 3.5);
      runner(ctx, xs - 60 - wk * (WIDE ? 260 : 120), gy - 4, WIDE ? 1.1 : 1.1, t, { color: '#8E8A98', dir: -1, alpha: 1 - 0.7 * wk });
      if (t > tq + 0.9) pill(ctx, 'మిస్ అయిన పెరుగుదల', gx + gw * 0.8, gy - gh * 1.0, { size: WIDE ? 30 : 30, icon: '👻', scale: appear(t, tq + 0.9) });
    }
  };

  S.snowball = (ctx, t, sc) => {
    const tr = kw('roll', sc.t0 + 1.4), tb = kw('barely', tr + 2.6), tg = kw('grow', tb + 1.6), tw = kw('weight', tg + 1.2), tf = kw('fast', tw + 0.7), th = kw('huge', tf + 0.6), k = since(t, sc.t0, 0.5);
    title(ctx, 'మంచు బంతి సూత్రం', t, sc.t0 + 0.1);
    const A = WIDE ? [180, 300] : [40, H * 0.27], B = WIDE ? [1740, 960] : [880, H * 0.64];
    const dx = B[0] - A[0], dy = B[1] - A[1], L = Math.hypot(dx, dy), nx = dy / L, ny = -dx / L;
    // the hill
    ctx.save(); ctx.globalAlpha *= k; const g = ctx.createLinearGradient(0, A[1], 0, B[1]); g.addColorStop(0, '#E8EEF8'); g.addColorStop(1, '#9AA6BC');
    ctx.fillStyle = g; ctx.beginPath(); ctx.moveTo(A[0] - 200, A[1]); ctx.lineTo(A[0], A[1]); ctx.lineTo(B[0], B[1]); ctx.lineTo(B[0] + 200, B[1]); ctx.lineTo(B[0] + 200, H + 10); ctx.lineTo(A[0] - 200, H + 10); ctx.closePath();
    ctx.globalAlpha *= 0.22; ctx.fill(); ctx.restore();
    ctx.save(); ctx.globalAlpha *= k; ctx.strokeStyle = '#E8EEF8'; ctx.lineWidth = 6; ctx.beginPath(); ctx.moveTo(A[0] - 200, A[1]); ctx.lineTo(A[0], A[1]); ctx.lineTo(B[0], B[1]); ctx.lineTo(B[0] + 200, B[1]); ctx.stroke(); ctx.restore();
    // progress: crawls at first, then accelerates
    const end = Math.max(tr + 2, sc.t1 - 0.6), p = clamp((t - tr) / (end - tr)), s = Math.pow(p, 2.6) * 0.92;
    const r = lerp(WIDE ? 18 : 16, WIDE ? 150 : 115, Math.pow(s / 0.92, 1.3));
    const cx = A[0] + dx * s + nx * r, cy = A[1] + dy * s + ny * r;
    // trail
    if (s > 0.01) { ctx.save(); ctx.strokeStyle = 'rgba(232,238,248,0.35)'; ctx.lineCap = 'round'; ctx.lineWidth = r * 0.5; ctx.beginPath(); ctx.moveTo(A[0] + nx * 8, A[1] + ny * 8); ctx.lineTo(A[0] + dx * s + nx * 8, A[1] + dy * s + ny * 8); ctx.stroke(); ctx.restore(); }
    if (s > 0.35) for (let i = 0; i < 4; i++) { ctx.save(); ctx.globalAlpha *= 0.5; ctx.strokeStyle = '#FFFFFF'; ctx.lineWidth = 4; const o = (i - 1.5) * r * 0.4; ctx.beginPath(); ctx.moveTo(cx - dx / L * (r + 30) + nx * o, cy - dy / L * (r + 30) + ny * o); ctx.lineTo(cx - dx / L * (r + 90 + s * 120) + nx * o, cy - dy / L * (r + 90 + s * 120) + ny * o); ctx.stroke(); ctx.restore(); }
    ctx.save(); ctx.globalAlpha *= k; ctx.translate(cx, cy); ctx.rotate(s * L / Math.max(20, r) * 0.6);
    const bg2 = ctx.createRadialGradient(-r * 0.3, -r * 0.35, r * 0.1, 0, 0, r); bg2.addColorStop(0, '#FFFFFF'); bg2.addColorStop(1, '#B9C6DA');
    ctx.fillStyle = bg2; ctx.beginPath(); ctx.arc(0, 0, r, 0, 7); ctx.fill();
    ctx.strokeStyle = 'rgba(120,140,170,0.6)'; ctx.lineWidth = Math.max(2, r * 0.05); ctx.beginPath(); ctx.arc(0, 0, r * 0.6, 0.3, 2.2); ctx.stroke(); ctx.beginPath(); ctx.arc(0, 0, r * 0.35, 3.4, 5.2); ctx.stroke();
    ctx.restore();
    if (r > 50) txt(ctx, '₹', cx, cy + 4, { size: r * 0.8, fam: 'Inter', weight: 800, color: 'rgba(185,130,27,0.85)', shadow: false });
    const pv = WIDE ? [1200, 330] : [CX + 260, H * 0.29];
    if (t > tb && t < tg + 0.2) pill(ctx, 'పెద్దగా కదలదు...', WIDE ? 560 : CX - 120, WIDE ? 300 : H * 0.29, { size: WIDE ? 32 : 34, icon: '🐌', scale: appear(t, tb), alpha: 1 - since(t, tg, 0.3) });
    goldPill(ctx, 'బరువు ↑', pv[0], pv[1], { size: WIDE ? 36 : 38, scale: appear(t, tw) });
    goldPill(ctx, 'వేగం ↑', pv[0] + (WIDE ? 260 : 0), pv[1] + (WIDE ? 0 : 90), { size: WIDE ? 36 : 38, scale: appear(t, tf) });
    if (t > th) txt(ctx, 'ఊహించలేనంతగా!', WIDE ? 760 : CX + 190, WIDE ? 520 : H * 0.4, { size: WIDE ? 64 : 64, fam: FT.title, weight: 400, grad: ['#FFE9A8', '#EFA21F'], alpha: since(t, th, 0.4) });
  };

  S.hourglass = (ctx, t, sc) => {
    const tp = kw('timep', sc.t0 + 1.0), tr = kw('rush', tp + 3.0), to = kw('only', tr + 3.5), u = t - sc.t0, k = since(t, sc.t0, 0.5);
    title(ctx, 'సమయమే అసలు బలం', t, sc.t0 + 0.1, { gold: true });
    const hx = WIDE ? CX + 260 : CX + 200, hy = WIDE ? 580 : H * 0.44, s = (WIDE ? 1.55 : 1.45) * appear(t, sc.t0 + 0.2, 0.6);
    const fill = clamp(u / Math.max(4, sc.t1 - sc.t0));
    glow(ctx, hx, hy, 300, '245,185,53', 0.25 * since(t, tp, 0.6));
    hourglassShape(ctx, hx, hy, s, 1 - fill, fill, t);
    // coins pile up beside the glass as time passes
    const nC = Math.floor(ex(fill, 3) * 9);
    for (let i = 0; i < nC; i++) rollCoin(ctx, hx + (WIDE ? 290 : 0) + (WIDE ? 0 : (i % 2 ? 60 : -60)), (WIDE ? hy + 230 : hy + 320) - (WIDE ? i * 34 : Math.floor(i / 2) * 34), WIDE ? 40 : 34, Math.PI / 2 * 0.0 + 0.0, 1);
    if (t > tp) goldPill(ctx, 'సమయం = బలం', hx, WIDE ? hy - 340 : hy - 330, { size: WIDE ? 36 : 36, icon: '⏳', scale: appear(t, tp) });
    // the impatient investor
    const kr = appear(t, tr, 0.5);
    if (kr > 0) {
      const px = WIDE ? 520 : 240, py = WIDE ? 860 : H * 0.6, tap = Math.sin(t * 14) * 4;
      person(ctx, px, py + tap * 0.3, WIDE ? 3.0 : 2.7, '#8E8A98', clamp(kr));
      emoji(ctx, '⏱️', px + (WIDE ? 120 : 100), py - (WIDE ? 170 : 150), (WIDE ? 70 : 64) * kr);
      bubble(ctx, px - (WIDE ? 40 : 60), py - (WIDE ? 330 : 300), 'ఫలితం ఇప్పుడే!', { side: 1, avatar: '#8E8A98', scale: kr, alpha: clamp(kr) * (1 - 0.5 * since(t, to, 0.4)), size: WIDE ? 34 : 32 });
    }
    goldPill(ctx, 'కావాల్సింది సమయం మాత్రమే', WIDE ? CX : CX, WIDE ? 990 : H * 0.83, { size: WIDE ? 36 : 38, icon: '⌛', scale: appear(t, to) });
  };

  // ---------------- 3. steadiness over speed ----------------
  S.lure = (ctx, t, sc) => {
    const tb = kw('big', sc.t0 + 0.8), tl = kw('lure', tb + 1.8), t3 = kw('p30', tl + 2.4), t4 = kw('p40', t3 + 1.4), tw = kw('wow', t4 + 1.6), u = t - sc.t0, k = since(t, sc.t0, 0.4);
    title(ctx, 'భారీ రిటర్న్స్ ఆకర్షణ', t, sc.t0 + 0.1);
    const { gx, gy, gw, gh } = G();
    axes(ctx, gx, gy, gw * 0.62, gh, k, { xl: '1 ఏడాది', yl: 'లాభం' });
    const kd = inOut((t - tb) / 1.4), fn = (f) => 0.05 + 0.9 * Math.pow(f, 2.2);
    const pts = chartPts(gx, gy, gw * 0.62, gh, kd, fn);
    line(ctx, pts, { color: '#FF7A59', width: 11, alpha: since(t, tb, 0.3), glowC: 'rgba(255,140,90,1)' });
    if (kd > 0) { const [x, y] = pts[pts.length - 1]; emoji(ctx, '🚀', x + 20, y - 30, 90); for (let i = 0; i < 6; i++) sparkle(ctx, x - 40 + hash(i, 2) * 120, y - 80 + hash(i, 5) * 160, 16, Math.abs(Math.sin(u * 4 + i))); }
    const bx = WIDE ? gx + gw * 0.88 : gx + gw * 0.78;
    goldPill(ctx, '+30%', bx, gy - gh * 0.75, { size: WIDE ? 52 : 46, scale: appear(t, t3) });
    goldPill(ctx, '+40%', bx, gy - gh * 0.48, { size: WIDE ? 52 : 46, scale: appear(t, t4) });
    const kl = appear(t, tl, 0.5);
    if (kl > 0) { emoji(ctx, '😍', WIDE ? gx + 150 : gx + 130, gy - gh * 0.8, (WIDE ? 120 : 110) * kl); pill(ctx, 'మనసు ఆకర్షితం', WIDE ? gx + 150 : gx + 170, gy - gh * 0.8 + (WIDE ? 110 : 100), { size: WIDE ? 30 : 30, scale: kl }); }
    if (t > tw) pill(ctx, 'గొప్పగా అనిపిస్తుంది!', bx, gy - gh * 0.2, { size: WIDE ? 32 : 32, icon: '🤩', scale: appear(t, tw) });
  };

  S.race = (ctx, t, sc) => {
    const th = kw('hard', sc.t0 + 4.4), td = kw('decades', th + 2.0), ts = kw('steady', td + 2.4), tw = kw('wealth', ts + 2.6), k = since(t, sc.t0, 0.4);
    title(ctx, 'వేగం vs నిలకడ', t, sc.t0 + 0.1);
    const { gx, gy, gw, gh } = G();
    axes(ctx, gx, gy, gw, gh, k, { ticks: 4, tickLabel: (i) => `${i * 10} ఏళ్లు`, xl: null });
    // progress along 40 years: the spike and crash happen by 'hard', the long steady run after it
    const f = t < th ? 0.24 * clamp((t - sc.t0 - 0.2) / Math.max(0.8, th - sc.t0 - 0.2)) : 0.24 + 0.76 * clamp((t - th) / Math.max(2, tw - th + 0.4));
    const fA = (x) => (x < 0.16 ? 0.05 + 0.5 * Math.pow(x / 0.16, 1.6) : x < 0.24 ? lerp(0.55, 0.08, inOut((x - 0.16) / 0.08)) : 0.08 + 0.18 * ex((x - 0.24) / 0.76, 1.6));
    const fB = (x) => 0.04 + 0.92 * ex(x, 3.3);
    const pa = chartPts(gx, gy, gw, gh, f, fA, 120), pb = chartPts(gx, gy, gw, gh, f, fB, 120);
    line(ctx, pa, { color: '#FF7A59', width: 9, alpha: k, glowC: 'rgba(255,140,90,0.9)' });
    line(ctx, pb, { color: '#F4EFE6', width: 9, alpha: k });
    const [ax, ay] = pa[pa.length - 1], [bx2, by2] = pb[pb.length - 1];
    dot(ctx, ax, ay, 10, '#FF7A59', k); dot(ctx, bx2, by2, 12, t > tw ? C.gold : '#F4EFE6', k);
    if (f > 0.02) {
      pill(ctx, 'A: వేగం 🚀', Math.min(ax + (WIDE ? 110 : 90), W - 130), ay + 50, { size: WIDE ? 26 : 26, alpha: 0.95, bg: 'rgba(120,40,30,0.9)' });
      pill(ctx, 'B: నిలకడ 🐢', bx2 - (WIDE ? 120 : 110), by2 - 55, { size: WIDE ? 26 : 26, alpha: 0.95 });
    }
    const kc = appear(t, th - 0.3, 0.4);
    if (kc > 0 && t < tw) { emoji(ctx, '💥', gx + gw * 0.21, gy - gh * 0.42, 90 * kc, 1 - since(t, th + 2.5, 0.5)); redPill(ctx, 'నిలబెట్టుకోవడం కష్టం', gx + gw * (WIDE ? 0.24 : 0.3), gy - gh * 0.78, { size: WIDE ? 30 : 30, scale: kc, alpha: 1 - since(t, ts, 0.5) }); }
    if (t > td) pill(ctx, 'దశాబ్దాల పాటు ఆగకుండా', WIDE ? gx + gw * 0.55 : gx + gw * 0.6, gy - gh * (WIDE ? 0.9 : 0.97), { size: WIDE ? 30 : 30, icon: '📅', scale: appear(t, td), alpha: 1 - since(t, tw, 0.4) });
    if (t > ts) greenPill(ctx, 'సాధారణ రాబడి ✓', WIDE ? gx + gw * 0.6 : gx + gw * 0.4, gy - gh * 0.6, { size: WIDE ? 30 : 30, scale: appear(t, ts) });
    const kw2 = appear(t, tw, 0.5);
    if (kw2 > 0) { glow(ctx, bx2, by2, 220, '245,185,53', 0.6 * clamp(kw2)); trophy(ctx, bx2 - (WIDE ? 10 : 110), by2 + (WIDE ? 150 : 170), 1.1 * kw2); goldPill(ctx, 'ఎక్కువ సంపద', WIDE ? bx2 - 280 : bx2 - 330, by2 + 10, { size: WIDE ? 34 : 32, scale: kw2 }); }
  };

  S.stand = (ctx, t, sc) => {
    const tm = kw('math', sc.t0 + 0.9), ts = kw('stay', tm + 1.5), k = since(t, sc.t0, 0.4), ks = since(t, ts, 0.5);
    title(ctx, 'లెక్క వేరు, ఆట వేరు', t, sc.t0 + 0.1);
    const pw = WIDE ? 680 : 860, ph = WIDE ? 560 : 520;
    const P1 = WIDE ? [CX - 380, 600] : [CX, H * 0.36], P2 = WIDE ? [CX + 380, 600] : [CX, H * 0.36 + ph * 0.62];
    const ph2 = WIDE ? ph : ph * 0.58;
    // panel 1: winning on paper
    const k1 = appear(t, tm, 0.5);
    if (k1 > 0) {
      ctx.save(); ctx.globalAlpha *= clamp(k1) * (1 - 0.5 * ks); ctx.fillStyle = C.panel; rrect(ctx, P1[0] - pw / 2, P1[1] - ph2 / 2, pw, ph2, 26); ctx.fill(); ctx.strokeStyle = 'rgba(255,255,255,0.15)'; ctx.lineWidth = 3; ctx.stroke(); ctx.restore();
      emoji(ctx, '🧮', P1[0] - (WIDE ? 0 : 250), P1[1] - (WIDE ? 90 : 0), (WIDE ? 150 : 120) * k1, 1 - 0.5 * ks);
      txt(ctx, 'లెక్కలో గెలవడం', P1[0] + (WIDE ? 0 : 90), P1[1] + (WIDE ? 90 : -30), { size: WIDE ? 50 : 50, weight: 700, alpha: clamp(k1) * (1 - 0.5 * ks) });
      txt(ctx, '40% = 👍 (కాగితం మీద)', P1[0] + (WIDE ? 0 : 90), P1[1] + (WIDE ? 170 : 50), { size: WIDE ? 32 : 32, color: C.muted, alpha: clamp(k1) * (1 - 0.5 * ks) });
    }
    // panel 2: staying in the game
    const k2 = appear(t, ts, 0.5);
    if (k2 > 0) {
      glow(ctx, P2[0], P2[1], WIDE ? 420 : 380, '245,185,53', 0.35 * clamp(k2));
      ctx.save(); ctx.globalAlpha *= clamp(k2); ctx.fillStyle = C.panel2; rrect(ctx, P2[0] - pw / 2, P2[1] - ph2 / 2, pw, ph2, 26); ctx.fill(); ctx.strokeStyle = C.gold; ctx.lineWidth = 5; ctx.stroke(); ctx.restore();
      const fy = P2[1] + (WIDE ? 20 : 30);
      ctx.save(); ctx.globalAlpha *= clamp(k2); ctx.strokeStyle = C.gold; ctx.lineWidth = 6; ctx.beginPath(); ctx.moveTo(P2[0] - pw * 0.42, fy); ctx.lineTo(P2[0] + pw * 0.42, fy); ctx.stroke(); ctx.restore();
      person(ctx, P2[0] - (WIDE ? 0 : 250), fy, WIDE ? 2.4 : 1.9, C.gold, clamp(k2));
      txt(ctx, 'ఆటలో నిలబడటం', P2[0] + (WIDE ? 0 : 90), P2[1] + (WIDE ? 110 : -40), { size: WIDE ? 50 : 50, weight: 700, color: C.gold2, alpha: clamp(k2) });
      txt(ctx, '30–40 ఏళ్లు ఆగకుండా', P2[0] + (WIDE ? 0 : 90), P2[1] + (WIDE ? 190 : 80), { size: WIDE ? 32 : 32, color: C.ink, alpha: clamp(k2) });
    }
    if (!WIDE) return;
    txt(ctx, '≠', CX, 600, { size: 120, fam: 'Inter', weight: 800, color: C.gold, alpha: since(t, ts - 0.2, 0.4) });
  };

  S.reset = (ctx, t, sc) => {
    const tsm = kw('stopmid', sc.t0 + 0.6), tr = kw('reset', tsm + 1.5), k = since(t, sc.t0, 0.4);
    title(ctx, 'మధ్యలో ఆగితే... రీసెట్', t, sc.t0 + 0.1);
    const { gx, gy, gw, gh } = G();
    axes(ctx, gx, gy, gw, gh, k);
    const grow = clamp((t - sc.t0) / Math.max(0.8, tsm - sc.t0)) * 0.62;
    const back = inOut((t - tr) / 1.0), f1 = grow * (1 - back);
    const pts = chartPts(gx, gy, gw, gh, f1, ex);
    line(ctx, pts, { color: t > tsm ? '#8E8A98' : C.gold, width: 10 });
    const [x, y] = pts[pts.length - 1]; dot(ctx, x, y, 11, t > tsm ? '#FFFFFF' : C.gold);
    const val = Math.round(ex(f1) * 100) / 10;
    txt(ctx, `₹${val.toFixed(1)}L`, x + 20, y - 50, { size: WIDE ? 40 : 40, fam: 'Inter', weight: 800, color: C.gold2, align: 'left' });
    const kx = appear(t, tsm, 0.4);
    if (kx > 0 && t < tr + 0.3) { emoji(ctx, '✋', gx + gw * 0.62 + 60, gy - gh * ex(0.62) - 20, 90 * kx); redPill(ctx, 'మధ్యలో ఆగిపోతే', gx + gw * 0.5, gy - gh * 0.7, { size: WIDE ? 32 : 32, scale: kx }); }
    const kr = appear(t, tr, 0.5);
    if (kr > 0) {
      ctx.save(); ctx.translate(gx + gw * 0.5, gy - gh * 0.45); ctx.rotate(-(t - tr) * 4 * (1 - since(t, tr + 1, 0.3)));
      txt(ctx, '↺', 0, 0, { size: 170 * kr, fam: 'Inter', weight: 800, color: C.red });
      ctx.restore();
      redPill(ctx, 'చక్రవడ్డీ రీసెట్!', gx + gw * 0.5, gy - gh * 0.12, { size: WIDE ? 40 : 40, scale: kr });
    }
  };

  // ---------------- 4. why a safety buffer matters ----------------
  S.deal = (ctx, t, sc) => {
    const tsi = kw('simple', sc.t0 + 1.8), td = kw('deal', tsi + 1.7), tb = kw('buffer', td + 4.0), u = t - sc.t0, k = since(t, sc.t0, 0.4);
    title(ctx, 'ప్రాక్టికల్ పాయింట్', t, sc.t0 + 0.1, { gold: true });
    if (t > tsi) pill(ctx, 'చాలా సింపుల్', WIDE ? CX : CX, WIDE ? 230 : H * 0.235, { size: WIDE ? 32 : 34, icon: '✅', scale: appear(t, tsi) });
    const tags = [['🔥 బెస్ట్ డీల్', -1, 0], ['-50% ఆఫర్', 1, 1], ['హాట్ టిప్ 📈', -1, 2], ['డబుల్ రిటర్న్!', 1, 3]];
    const dim = since(t, tb, 0.6), lx = WIDE ? 560 : CX, ly = WIDE ? 600 : H * 0.42;
    tags.forEach(([s, side, i]) => {
      const a = appear(t, td - 0.6 + i * 0.25, 0.4); if (a <= 0) return;
      const x = WIDE ? lx + side * 210 + (i % 2) * 0 : CX + side * 230, y = WIDE ? ly - 170 + i * 115 : ly - 160 + i * 110;
      redPill(ctx, s, x + Math.sin(u * 2 + i) * 6, y, { size: WIDE ? 30 : 32, scale: a * (1 - 0.25 * dim), alpha: 1 - 0.65 * dim });
    });
    const gx2 = WIDE ? lx + Math.cos(u * 1.6) * 200 : CX + Math.cos(u * 1.6) * 220, gy2 = WIDE ? ly + Math.sin(u * 2.3) * 160 : ly + Math.sin(u * 2.3) * 150;
    emoji(ctx, '🔍', gx2, gy2, (WIDE ? 120 : 110) * appear(t, td - 0.4, 0.4), 1 - dim);
    if (t > td + 1.6) cross(ctx, lx, ly, (WIDE ? 120 : 110) * appear(t, td + 1.6, 0.4), { alpha: 1 - dim });
    const kb = appear(t, tb, 0.6);
    if (kb > 0) {
      const sx = WIDE ? 1380 : CX, sy = WIDE ? 600 : H * 0.47;
      glow(ctx, sx, sy, 330, '245,185,53', 0.55 * clamp(kb));
      emoji(ctx, '🛡️', sx, sy - 20, (WIDE ? 260 : 260) * kb);
      goldPill(ctx, 'సేఫ్టీ బఫర్', sx, sy + (WIDE ? 200 : 190), { size: WIDE ? 44 : 44, scale: kb });
      pill(ctx, 'మార్కెట్‌లో ఎక్కువ కాలం', sx, sy + (WIDE ? 290 : 280) - (WIDE ? 0 : 0), { size: WIDE ? 30 : 30, alpha: since(t, tb + 0.5, 0.4) });
    }
  };

  const BLOCKS = [['🏦', 'అత్యవసర నిధి', 'fund'], ['💳', 'అతిగా అప్పులు లేవు', 'debt'], ['⚖️', 'భరించగలిగే రిస్క్', 'bear']];
  S.tower = (ctx, t, sc) => {
    const tf = kw('fund', sc.t0 + 0.2), tdb = kw('debt', tf + 1.4), tbr = kw('bear', tdb + 1.8), tnp = kw('noprofit', tbr + 2.0), tst = kw('storm', tnp + 2.4), tsh = kw('shield', tst + 2.8), u = t - sc.t0, k = since(t, sc.t0, 0.4);
    title(ctx, 'సేఫ్టీ బఫర్ = బలమైన పునాది', t, sc.t0 + 0.1, { gold: true });
    const gy = WIDE ? 930 : H * 0.665, bw = WIDE ? 380 : 330, bh = WIDE ? 170 : 170, by = gy - bh / 2;
    ctx.save(); ctx.globalAlpha *= k; ctx.strokeStyle = 'rgba(232,227,216,0.5)'; ctx.lineWidth = 5; ctx.beginPath(); ctx.moveTo(WIDE ? 200 : 20, gy); ctx.lineTo(WIDE ? W - 200 : W - 20, gy); ctx.stroke(); ctx.restore();
    const times = { fund: tf, debt: tdb, bear: tbr };
    const lit = since(t, tsh, 0.5);
    BLOCKS.forEach(([e, s, key], i) => block(ctx, CX + (i - 1) * (bw + (WIDE ? 16 : 6)), by, bw, bh, e, s, { k: appear(t, times[key], 0.5), size: WIDE ? 30 : 26, lit }));
    // the tower on top
    const tk = clamp((t - tbr - 0.4) / 1.4), th = (WIDE ? 420 : 470) * inOut(tk), tw = WIDE ? 300 : 280, top = gy - bh - th;
    const sway = t > tst && t < tsh + 0.6 ? Math.sin((t - tst) * 7) * 3 : 0;
    if (th > 2) {
      ctx.save(); ctx.translate(CX + sway, gy - bh); ctx.fillStyle = '#3A3944'; rrect(ctx, -tw / 2, -th, tw, th, 10); ctx.fill();
      ctx.fillStyle = 'rgba(255,217,120,0.75)';
      for (let r = 0; r < 8; r++) for (let c = 0; c < 3; c++) { const wy = -th + 30 + r * 54; if (wy > -30) continue; ctx.fillRect(-tw / 2 + 40 + c * 85, wy, 50, 30); }
      ctx.restore();
    }
    if (t > tnp && t < tst + 0.3) pill(ctx, 'లాభంలా కనిపించకపోవచ్చు', CX, WIDE ? top - 70 : top - 70, { size: WIDE ? 30 : 30, icon: '🤷', scale: appear(t, tnp), alpha: 1 - since(t, tst, 0.3) });
    // the storm (volatility)
    const ks = since(t, tst, 0.6);
    if (ks > 0) {
      const cx2 = WIDE ? 470 : 260, cy2 = WIDE ? 330 : H * 0.27;
      cloud(ctx, cx2, cy2, (WIDE ? 1.3 : 1.1) * ks, { color: '#4A4857' });
      rain(ctx, cx2 + 30, cy2 + 50, 300, WIDE ? 500 : 600, t, { alpha: ks });
      if (((t - tst) % 1.6) < 0.18) bolt(ctx, cx2 + 60, cy2 + 40, 1.0, 1);
      for (let i = 0; i < 6; i++) { const f = ((t * 0.9 + i / 6) % 1); ctx.save(); ctx.globalAlpha *= 0.45 * ks * (1 - f); ctx.strokeStyle = '#C9D4E8'; ctx.lineWidth = 4; ctx.lineCap = 'round'; const yy = (WIDE ? 420 : H * 0.36) + i * (WIDE ? 70 : 70), xx = lerp(WIDE ? 250 : 20, CX - 180, f); ctx.beginPath(); ctx.moveTo(xx, yy); ctx.quadraticCurveTo(xx + 60, yy - 18, xx + 130, yy); ctx.stroke(); ctx.restore(); }
      redPill(ctx, 'కష్టకాలం', cx2, cy2 - (WIDE ? 120 : 110), { size: WIDE ? 32 : 32, icon: '🌪️', scale: appear(t, tst) });
    }
    if (lit > 0) {
      ctx.save(); ctx.globalAlpha *= 0.85 * lit; ctx.strokeStyle = C.gold; ctx.lineWidth = 6; ctx.shadowColor = 'rgba(245,185,53,0.9)'; ctx.shadowBlur = 30;
      ctx.beginPath(); ctx.ellipse(CX, gy, WIDE ? 380 : 330, (WIDE ? 620 : 700) * lit, 0, Math.PI, 0); ctx.stroke(); ctx.restore();
      ctx.save(); ctx.globalAlpha *= 0.1 * lit; ctx.fillStyle = C.gold; ctx.beginPath(); ctx.ellipse(CX, gy, WIDE ? 380 : 330, (WIDE ? 620 : 700) * lit, 0, Math.PI, 0); ctx.fill(); ctx.restore();
      goldPill(ctx, 'కాపాడే కవచం', WIDE ? CX + 560 : CX + 200, WIDE ? 420 : H * 0.3, { size: WIDE ? 36 : 34, icon: '🛡️', scale: appear(t, tsh) });
    }
  };

  S.onside = (ctx, t, sc) => {
    const ti = kw('inmarket', sc.t0 + 0.9), tsd = kw('side', ti + 2.0), k = since(t, sc.t0, 0.4);
    title(ctx, 'మార్కెట్‌లో ఉన్నంత కాలం', t, sc.t0 + 0.1);
    const { gx, gy, gw, gh } = G();
    axes(ctx, gx, gy, gw, gh, k);
    const f1 = 0.15 + 0.85 * clamp((t - sc.t0) / Math.max(2, sc.t1 - sc.t0 - 0.8));
    const pts = chartPts(gx, gy, gw, gh, f1, ex);
    line(ctx, pts, { color: C.gold, width: 11, glowC: 'rgba(245,185,53,0.8)' });
    const [x, y] = pts[pts.length - 1];
    person(ctx, x, y - 6, WIDE ? 1.6 : 1.5, '#F4EFE6', k);
    if (t > ti) pill(ctx, 'మార్కెట్‌లోనే ఉండండి', WIDE ? gx + gw * 0.3 : gx + gw * 0.38, gy - gh * 0.7, { size: WIDE ? 32 : 32, icon: '⏳', scale: appear(t, ti) });
    const ks = appear(t, tsd, 0.5);
    if (ks > 0) { glow(ctx, x, y - 60, 200, '60,203,127', 0.45 * clamp(ks)); greenPill(ctx, 'చక్రవడ్డీ మీ పక్షాన', WIDE ? gx + gw * 0.3 : gx + gw * 0.38, gy - gh * 0.48, { size: WIDE ? 34 : 34, icon: '🤝', scale: ks }); }
  };

  // ---------------- 5. close ----------------
  S.final = (ctx, t, sc) => {
    const tj = kw('journey', sc.t0 + 1.4), tp = kw('plan', tj + 2.0), u = t - sc.t0, k = since(t, sc.t0, 0.5);
    title(ctx, 'ఆగని ప్రయాణం', t, sc.t0 + 0.1, { gold: true });
    const pull = 1 - 0.25 * inOut(clamp(u / 6)); // the camera slowly pulls back
    ctx.save(); ctx.translate(CX, CY); ctx.scale(pull, pull); ctx.translate(-CX, -CY);
    const { gx, gy, gw, gh } = G();
    axes(ctx, gx, gy, gw, gh, k, { xl: null, yl: null });
    const pts = chartPts(gx, gy, gw, gh, 1, ex);
    line(ctx, pts, { color: '#F4EFE6', width: 9, alpha: k });
    const wf = 0.25 + 0.2 * clamp(u / 7), [wx, wy] = chartPts(gx, gy, gw, gh, wf, ex, 1)[1];
    runner(ctx, wx, wy - 4, WIDE ? 0.9 : 0.9, t, { alpha: k, color: C.gold });
    ctx.restore();
    // minimal frame
    ctx.save(); ctx.globalAlpha *= 0.35 * since(t, sc.t0 + 1.0, 1.0); ctx.strokeStyle = '#FFFFFF'; ctx.lineWidth = 3; ctx.strokeRect(WIDE ? 70 : 40, WIDE ? 60 : 50, W - (WIDE ? 140 : 80), H - (WIDE ? 120 : 100)); ctx.restore();
    redPill(ctx, '✗ భారీ స్పీడ్', WIDE ? 470 : CX - 230, WIDE ? 300 : H * 0.27, { size: WIDE ? 32 : 32, scale: appear(t, sc.t0 + 0.4) });
    greenPill(ctx, '✓ ఆగని ప్రయాణం', WIDE ? 470 : CX + 210, WIDE ? 390 : H * 0.27, { size: WIDE ? 32 : 32, scale: appear(t, tj) });
    goldPill(ctx, 'మీ ప్లాన్‌లో నిలబడే శక్తి ఉందా?', CX, WIDE ? 990 : H * 0.83, { size: WIDE ? 36 : 36, icon: '🤔', scale: appear(t, tp) });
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
      ['నా బఫర్: 6 నెలల ఖర్చులు 💪', -1, '#7E6BE0'],
      ['అప్పులు లేకపోవడమే నా కవచం', 1, '#E0566B'],
      ['ఓపికే అసలు పెట్టుబడి 👌', -1, '#2FAE7A'],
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
