// Every scene of "where to draw the enough line". A scene draws its content (no background) for film time t;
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

  // ---------------- 1. hook: a race with no finish line ----------------
  S.chase = (ctx, t, sc) => {
    const u = t - sc.t0, dur = Math.max(3, sc.t1 - sc.t0), k = since(t, sc.t0, 0.5);
    title(ctx, 'గమ్యం లేని పరుగు', t, sc.t0 + 0.1);
    const hy = WIDE ? 330 : H * 0.3, by = WIDE ? H - 150 : H * 0.66;
    road(ctx, CX, hy, by, WIDE ? 60 : 50, WIDE ? 1500 : 1000, t, { alpha: k, spd: 1.4 });
    const nums = ['₹1Cr', '₹5Cr', '₹25Cr'], per = dur / 3, i = Math.min(2, Math.floor(u / per)), f = (u - i * per) / per;
    // the number comes closer, then jumps away just as the runner is about to touch it
    const near = f < 0.6 ? inOut(f / 0.6) : 1 - outCubic((f - 0.6) / 0.4);
    const ny = lerp(hy + 30, lerp(hy, by, 0.42), near), ns = lerp(0.45, 1.0, near);
    bigNum(ctx, nums[i], CX, ny, WIDE ? 120 : 130, { scale: ns * clamp(k) });
    runner(ctx, CX, lerp(hy, by, 0.92), WIDE ? 1.9 : 2.2, t, { alpha: k });
    if (WIDE) presenter(ctx, 230, H + 20, 1.2, t, { look: 0.8, mood: 'smile' });
  };

  S.enough = (ctx, t, sc) => {
    const te = kw('enough', sc.t0 + 0.8), ts = kw('small', te + 2.4), u = t - sc.t0;
    title(ctx, "నిన్న 'ఇది చాలు'... ఈ రోజు?", t, sc.t0 + 0.1);
    const gy = WIDE ? 850 : H * 0.64, gx = WIDE ? 760 : CX - 80;
    ctx.save(); ctx.globalAlpha *= since(t, sc.t0, 0.4); ctx.strokeStyle = 'rgba(232,227,216,0.3)'; ctx.lineWidth = 4;
    ctx.beginPath(); ctx.moveTo(WIDE ? 300 : 80, gy); ctx.lineTo(WIDE ? W - 300 : W - 80, gy); ctx.stroke(); ctx.restore();
    const shrink = 1 - 0.5 * inOut((t - ts) / 0.8);
    flag(ctx, gx, gy, (WIDE ? 1.5 : 1.6) * appear(t, te, 0.6) * shrink, { color: C.gold, wave: u * 3 });
    if (t > te) goldPill(ctx, 'ఇది చాలు', gx, gy - (WIDE ? 380 : 400) * shrink, { size: (WIDE ? 40 : 44) * shrink, scale: appear(t, te + 0.2) });
    // a taller flag rises behind once the old goal looks small
    const kb = appear(t, ts + 0.2, 0.7);
    flag(ctx, gx + (WIDE ? 420 : 300), gy, (WIDE ? 2.4 : 2.3) * kb, { color: C.red, wave: u * 3 + 1, alpha: clamp(kb) });
    if (kb > 0) redPill(ctx, 'ఇంకా కావాలి...', gx + (WIDE ? 520 : 360), gy - (WIDE ? 560 : 540), { size: WIDE ? 38 : 40, scale: kb });
    runner(ctx, gx - (WIDE ? 260 : 200), gy, WIDE ? 1.8 : 2.0, t, { run: 0, alpha: since(t, sc.t0, 0.4) });
  };

  S.turn = (ctx, t, sc) => {
    const tt = kw('turn', sc.t0 + 2.0), u = t - sc.t0, k = since(t, sc.t0, 0.5);
    title(ctx, 'పరుగులో ప్రమాదకరమైన మలుపు', t, sc.t0 + 0.1);
    const x0 = WIDE ? 260 : 120, y0 = WIDE ? 900 : H * 0.7;
    const P = WIDE ? [[x0, y0], [900, y0], [1300, 760], [1500, 420]] : [[x0, y0], [700, y0], [900, H * 0.55], [760, H * 0.36]];
    strokeCubic(ctx, P, 0, 1, { color: '#2A2933', width: WIDE ? 120 : 130, alpha: k });
    strokeCubic(ctx, P, 0, 1, { color: 'rgba(245,185,53,0.6)', width: 6, dash: [26, 22], alpha: k });
    // a cliff edge right after the bend
    const [ex, ey] = P[3];
    ctx.save(); ctx.globalAlpha *= k; ctx.fillStyle = '#0B0B0E'; ctx.beginPath(); ctx.ellipse(ex + (WIDE ? 40 : 20), ey - 60, WIDE ? 160 : 150, 50, 0, 0, 7); ctx.fill(); ctx.restore();
    const rk = clamp((u - 0.3) / Math.max(1.5, tt - sc.t0)), [rx, ry] = cubicPt(P, 0.25 + 0.4 * inOut(rk));
    runner(ctx, rx, ry, WIDE ? 1.4 : 1.6, t, { alpha: k });
    warn(ctx, WIDE ? 1300 : 900, WIDE ? 560 : H * 0.47, (WIDE ? 80 : 74) * appear(t, tt, 0.5), { rot: Math.sin(u * 6) * 0.05 * since(t, tt, 0.2) });
    redPill(ctx, 'ప్రమాదకరమైన మలుపు', WIDE ? 1300 : CX, WIDE ? 680 : H * 0.82, { size: WIDE ? 34 : 38, scale: appear(t, tt + 0.2) });
  };

  S.noline = (ctx, t, sc) => {
    const tl = kw('line', sc.t0 + 0.8), tm = kw('missing', tl + 1.6), u = t - sc.t0, k = since(t, sc.t0, 0.4);
    title(ctx, "'సరిపోతుంది' అనే సరిహద్దు", t, sc.t0 + 0.1, { gold: true });
    const y = WIDE ? 640 : H * 0.48, x0 = WIDE ? 280 : 90, x1 = WIDE ? W - 280 : W - 90;
    const kl = appear(t, tl, 0.7), gone = since(t, tm, 0.6);
    ctx.save(); ctx.globalAlpha *= clamp(kl) * (1 - 0.8 * gone); ctx.strokeStyle = C.gold; ctx.lineWidth = 8; ctx.setLineDash([40, 26 + 60 * gone]); ctx.lineDashOffset = -u * 30;
    ctx.beginPath(); ctx.moveTo(x0, y); ctx.lineTo(lerp(x0, x1, clamp(kl)), y); ctx.stroke(); ctx.restore();
    if (kl > 0) goldPill(ctx, 'సరిపోతుంది', CX, y - 70, { size: WIDE ? 36 : 40, alpha: 1 - 0.7 * gone, scale: clamp(kl) });
    // the runner never notices it and keeps going
    const rx = WIDE ? lerp(-120, W + 120, ((u * 0.16) % 1)) : CX;
    runner(ctx, rx, y + (WIDE ? 200 : 260), WIDE ? 1.6 : 1.9, t, { alpha: k });
    const kc = appear(t, tm, 0.5);
    if (kc > 0) { cross(ctx, WIDE ? x1 - 90 : CX + 260, y - 70, (WIDE ? 46 : 44) * kc); redPill(ctx, 'ఆ గీత లేదు!', WIDE ? x1 - 90 : CX, WIDE ? y + 380 : H * 0.82, { size: WIDE ? 34 : 40, scale: kc }); }
  };

  S.episode = (ctx, t, sc) => {
    const td = kw('draw', sc.t0 + 0.8), k = since(t, sc.t0, 0.5), u = t - sc.t0;
    rays(ctx, CX, CY, t, { alpha: 0.26 * k });
    pill(ctx, 'ఈ రోజు టాపిక్', CX, WIDE ? 220 : H * 0.26, { size: WIDE ? 32 : 40, alpha: since(t, sc.t0 + 0.2, 0.4) });
    const kt = appear(t, sc.t0 + 0.3, 0.6);
    ctx.save(); ctx.translate(CX, CY - (WIDE ? 40 : 60)); ctx.scale(kt, kt);
    if (WIDE) txt(ctx, "'సరిపోతుంది' అనే గీత", 0, 0, { size: 120, fam: FT.title, weight: 400, grad: ['#FFE9A8', '#EFA21F'] });
    else { txt(ctx, "'సరిపోతుంది'", 0, -60, { size: 112, fam: FT.title, weight: 400, grad: ['#FFE9A8', '#EFA21F'] }); txt(ctx, 'అనే గీత', 0, 70, { size: 112, fam: FT.title, weight: 400, grad: ['#FFE9A8', '#EFA21F'] }); }
    ctx.restore();
    const ly = CY + (WIDE ? 110 : 180), lx0 = CX - (WIDE ? 420 : 340), lx1 = CX + (WIDE ? 420 : 340), kd = inOut((t - td) / 1.3);
    if (kd > 0) {
      ctx.save(); ctx.strokeStyle = '#FFFFFF'; ctx.lineWidth = 10; ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(lx0, ly); ctx.lineTo(lerp(lx0, lx1, kd), ly); ctx.stroke(); ctx.restore();
      emoji(ctx, '✏️', lerp(lx0, lx1, kd) + 30, ly - 40, 80, kd < 1 ? 1 : 1 - since(t, td + 1.5, 0.4));
    }
    for (let i = 0; i < 8; i++) sparkle(ctx, CX + Math.cos(i * 0.8) * (WIDE ? 760 : 430), CY + Math.sin(i * 1.9) * (WIDE ? 300 : 480), 14, k * (0.4 + 0.6 * Math.abs(Math.sin(u * 2 + i))));
  };

  // ---------------- 2. the goalpost keeps moving ----------------
  S.compare = (ctx, t, sc) => {
    const tc = kw('compare', sc.t0 + 0.5), tsl = kw('slip', tc + 3.0), u = t - sc.t0, k = since(t, sc.t0, 0.4);
    title(ctx, 'పోలిక మొదలైన క్షణమే...', t, sc.t0 + 0.1);
    const base = WIDE ? 880 : H * 0.66, mx = WIDE ? 640 : CX - 220, ox = WIDE ? 1280 : CX + 220;
    // side light from the left: long shadows to the right
    ctx.save(); ctx.globalAlpha *= 0.35 * k; ctx.fillStyle = '#000000';
    const sl = lerp(120, WIDE ? 520 : 380, inOut((t - tc) / 2));
    ctx.beginPath(); ctx.moveTo(mx - 30, base); ctx.lineTo(mx + 30, base); ctx.lineTo(mx + 30 + sl, base + 40); ctx.lineTo(mx - 30 + sl, base + 40); ctx.fill(); ctx.restore();
    const grow = inOut((t - tc) / 1.6);
    const ph = (WIDE ? 120 : 140) + (WIDE ? 160 : 200) * grow;
    ctx.save(); ctx.globalAlpha *= k; ctx.fillStyle = '#34333D'; rrect(ctx, ox - 90, base - ph, 180, ph, 12); ctx.fill();
    ctx.fillStyle = '#2A2933'; rrect(ctx, mx - 90, base - 120, 180, 120, 12); ctx.fill(); ctx.restore();
    person(ctx, mx, base - 120, WIDE ? 2.6 : 2.8, C.gold, k);
    person(ctx, ox, base - ph, WIDE ? 2.6 : 2.8, '#9A98A6', k);
    if (grow > 0) { pill(ctx, 'వాళ్ళు', ox, base + 40, { size: WIDE ? 30 : 34 }); pill(ctx, 'నేను', mx, base + 40, { size: WIDE ? 30 : 34 }); }
    // eyes flick between the two
    if (t > tc) emoji(ctx, '👀', (mx + ox) / 2, base - (WIDE ? 380 : 440), 80, clamp(since(t, tc, 0.4)));
    // hopes balloon slips away
    const ks = clamp((t - tsl) / 2.5), bx = mx + 150 + 120 * ks, by = base - 330 - 420 * ks * ks;
    ctx.save(); ctx.globalAlpha *= k * (1 - 0.6 * ks); ctx.strokeStyle = '#D8D3C6'; ctx.lineWidth = 3; ctx.beginPath(); ctx.moveTo(mx + 55, base - 190 - 60 * ks); ctx.lineTo(bx, by + 60); ctx.stroke();
    ctx.fillStyle = C.gold; ctx.beginPath(); ctx.ellipse(bx, by, 50, 60, 0, 0, 7); ctx.fill(); ctx.restore();
    txt(ctx, 'ఆశలు', bx, by, { size: 26, weight: 700, color: '#2A1C05', shadow: false, alpha: k * (1 - 0.6 * ks) });
    if (t > tsl) redPill(ctx, 'చేయి దాటిపోతాయి', WIDE ? mx - 60 : CX, WIDE ? 380 : H * 0.25, { size: WIDE ? 32 : 36, scale: appear(t, tsl + 0.3) });
  };

  S.endless = (ctx, t, sc) => {
    const te = kw('endless', sc.t0 + 1.2), u = t - sc.t0;
    title(ctx, 'పోలికకు అంతు లేదు', t, sc.t0 + 0.1, { gold: true });
    const n = 7, x0 = WIDE ? 330 : 110, y0 = WIDE ? 930 : H * 0.7, dx = WIDE ? 200 : 125, dy = WIDE ? 95 : 150, sw = WIDE ? 150 : 100;
    const scroll = Math.max(0, u - 0.8) * 0.35;
    for (let i = 0; i < n; i++) {
      const ki = appear(t, sc.t0 + 0.2 + i * 0.25, 0.4), x = x0 + i * dx, y = y0 - i * dy + scroll * dy;
      ctx.save(); ctx.globalAlpha *= clamp(ki) * (1 - i / (n + 2)); ctx.fillStyle = i === 0 ? '#4A4250' : '#2E2D37'; ctx.fillRect(x, y, sw, (WIDE ? 1080 : H) - y); ctx.restore();
      person(ctx, x + sw / 2, y, WIDE ? 1.6 : 1.4, i === 0 ? C.gold : '#8E8C99', clamp(ki) * (1 - i / (n + 2)));
    }
    const ki = appear(t, te, 0.6);
    if (ki > 0) { ctx.save(); ctx.translate(WIDE ? 1700 : CX + 260, WIDE ? 300 : H * 0.22); ctx.scale(ki, ki); txt(ctx, '∞', 0, 0, { size: WIDE ? 220 : 200, fam: 'Inter', weight: 800, grad: ['#FFE9A8', '#EFA21F'] }); ctx.restore(); }
  };

  S.outside = (ctx, t, sc) => {
    const ta = kw('salary', sc.t0 + 0.3), tb = kw('house', ta + 1.0), tc = kw('folio', tb + 1.0), ti = kw('inside', tc + 2.4), to = kw('outside', ti + 1.4), u = t - sc.t0;
    title(ctx, 'విలువ ఎవరు నిర్ణయిస్తున్నారు?', t, sc.t0 + 0.1);
    const items = [['💼', 'జీతం', ta], ['🏠', 'ఇల్లు', tb], ['📈', 'పోర్ట్‌ఫోలియో', tc]];
    const cy = WIDE ? 560 : H * 0.42, sp = WIDE ? 380 : 330;
    items.forEach(([e, s, ti0], i) => {
      const k = appear(t, ti0, 0.5), x = CX + (i - 1) * sp, y = cy + (WIDE ? 0 : (i === 1 ? -40 : 40));
      if (k <= 0) return;
      ctx.save(); ctx.globalAlpha *= clamp(k); ctx.fillStyle = C.panel2; rrect(ctx, x - (WIDE ? 140 : 140), y - 130, WIDE ? 280 : 280, 260, 28); ctx.fill(); ctx.restore();
      emoji(ctx, e, x, y - 25, 110 * k);
      txt(ctx, s, x, y + 80, { size: WIDE ? 36 : 34, weight: 700, alpha: clamp(k) });
    });
    // measured from outside: eyes and arrows pointing in
    const ko = appear(t, to, 0.6);
    if (ko > 0) {
      for (let i = 0; i < 6; i++) {
        const a = -Math.PI * 0.95 + i * Math.PI * 0.38, R = (WIDE ? 640 : 520) - 60 * ko, x = CX + Math.cos(a) * R, y = cy + Math.sin(a) * R * (WIDE ? 0.55 : 0.9);
        emoji(ctx, '👀', x, y, 56 * ko);
      }
    }
    const kin = appear(t, ti, 0.5);
    if (kin > 0) pill(ctx, 'లోపల నుంచి కాదు ✗', WIDE ? CX - 300 : CX, WIDE ? cy + 260 : cy + 330, { size: WIDE ? 34 : 38, scale: kin, alpha: 1 - 0.5 * ko });
    if (ko > 0) redPill(ctx, 'బయటి పోలికల నుంచి', WIDE ? CX + 300 : CX, WIDE ? cy + 260 : cy + 430, { size: WIDE ? 34 : 38, scale: ko });
  };

  S.goalpost = (ctx, t, sc) => {
    const tr = kw('reach', sc.t0 + 0.8), tn = kw('next', tr + 1.2), ts = kw('shrink', tn + 3.0), u = t - sc.t0, k = since(t, sc.t0, 0.4);
    title(ctx, 'గోల్‌పోస్ట్ కదులుతూనే ఉంటుంది', t, sc.t0 + 0.1);
    const gy = WIDE ? 860 : H * 0.62;
    ctx.save(); ctx.globalAlpha *= k; ctx.strokeStyle = 'rgba(232,227,216,0.3)'; ctx.lineWidth = 4; ctx.beginPath(); ctx.moveTo(0, gy); ctx.lineTo(W, gy); ctx.stroke(); ctx.restore();
    const g0 = WIDE ? 1000 : CX + 120, g1 = WIDE ? 1640 : W - 90, slide = inOut((t - tn) / 1.4);
    const gx = lerp(g0, g1, slide);
    // goalpost
    const gh = WIDE ? 300 : 280, gw = WIDE ? 70 : 60;
    ctx.save(); ctx.globalAlpha *= k; ctx.strokeStyle = '#EDE8DC'; ctx.lineWidth = 9; ctx.lineCap = 'round';
    ctx.beginPath(); ctx.moveTo(gx - gw, gy); ctx.lineTo(gx - gw, gy - gh); ctx.lineTo(gx + gw, gy - gh); ctx.lineTo(gx + gw, gy); ctx.stroke();
    ctx.strokeStyle = 'rgba(237,232,220,0.25)'; ctx.lineWidth = 2;
    for (let i = 1; i < 6; i++) { ctx.beginPath(); ctx.moveTo(gx - gw, gy - gh * i / 6); ctx.lineTo(gx + gw, gy - gh * i / 6); ctx.stroke(); }
    ctx.restore();
    if (slide > 0) goldPill(ctx, 'కొత్త స్థాయి', gx, gy - gh - 50, { size: WIDE ? 32 : 34, scale: appear(t, tn + 0.6) });
    // runner arrives just as the post moves on
    const rx = lerp(WIDE ? 200 : 100, g0 - (WIDE ? 120 : 230), inOut((t - sc.t0 - 0.2) / Math.max(0.8, tr - sc.t0 - 0.2)));
    runner(ctx, rx, gy, WIDE ? 1.6 : 1.7, t, { alpha: k, run: t < tr ? 1 : 0 });
    // what we achieved shrinks
    const ksh = 1 - 0.55 * inOut((t - ts) / 0.9), kt = appear(t, tr, 0.5);
    trophy(ctx, rx - (WIDE ? 10 : 0), gy - (WIDE ? 270 : 280), 0.5 * kt * ksh, { grey: t > ts });
    if (t > ts) redPill(ctx, 'మన సాధన తక్కువగా...', WIDE ? rx + 40 : CX, WIDE ? gy + 80 : H * 0.3, { size: WIDE ? 32 : 36, scale: appear(t, ts + 0.3) });
  };

  S.trap = (ctx, t, sc) => {
    const tt = kw('trap', sc.t0 + 1.4), u = t - sc.t0, k = appear(t, sc.t0 + 0.1, 0.6);
    title(ctx, 'ఇది లోపం కాదు... ఒక ట్రాప్', t, sc.t0 + 0.1);
    const cx = CX, cy = WIDE ? 580 : H * 0.45, R = WIDE ? 260 : 300;
    ctx.save(); ctx.globalAlpha *= clamp(k);
    ctx.strokeStyle = '#6E6B78'; ctx.lineWidth = 14; ctx.beginPath(); ctx.arc(cx, cy, R, 0, 7); ctx.stroke();
    ctx.lineWidth = 5; for (let i = 0; i < 16; i++) { const a = i / 16 * Math.PI * 2 + u * 1.6; ctx.beginPath(); ctx.moveTo(cx + Math.cos(a) * R * 0.15, cy + Math.sin(a) * R * 0.15); ctx.lineTo(cx + Math.cos(a) * R, cy + Math.sin(a) * R); ctx.stroke(); }
    ctx.fillStyle = '#6E6B78'; ctx.beginPath(); ctx.arc(cx, cy, 18, 0, 7); ctx.fill();
    ctx.strokeStyle = '#4A4857'; ctx.lineWidth = 16; ctx.beginPath(); ctx.moveTo(cx, cy); ctx.lineTo(cx - R * 0.7, cy + R + 60); ctx.moveTo(cx, cy); ctx.lineTo(cx + R * 0.7, cy + R + 60); ctx.stroke();
    ctx.restore();
    runner(ctx, cx, cy + R - 8, WIDE ? 1.5 : 1.7, t * 1.3, { alpha: clamp(k) });
    const kt = appear(t, tt, 0.5);
    if (kt > 0) { glow(ctx, cx, cy, R * 1.4, '239,79,79', 0.35 * clamp(kt)); redPill(ctx, 'ట్రాప్', WIDE ? cx + R + 200 : cx, WIDE ? cy - 40 : H * 0.82, { size: WIDE ? 48 : 52, scale: kt, icon: '🪤' }); }
    pill(ctx, 'లోపం కాదు', WIDE ? cx - R - 200 : cx, WIDE ? cy - 40 : cy - R - 80, { size: WIDE ? 34 : 38, scale: appear(t, sc.t0 + 0.5) });
  };

  S.never = (ctx, t, sc) => {
    const tn = kw('never', sc.t0 + 2.4), u = t - sc.t0, k = since(t, sc.t0, 0.4);
    title(ctx, 'సంతృప్తి ఎప్పటికీ దొరకదు', t, sc.t0 + 0.1);
    const hy = WIDE ? 330 : H * 0.3, by = WIDE ? H - 150 : H * 0.66;
    road(ctx, CX, hy, by, WIDE ? 60 : 50, WIDE ? 1300 : 900, t, { alpha: k, spd: 1.2 });
    // the destination flag keeps hopping further
    const hop = (u * 0.9) % 1, fdist = 0.18 + 0.24 * (1 - hop);
    flag(ctx, CX + 6, lerp(hy, by, fdist), (WIDE ? 0.55 : 0.6) * (0.4 + fdist * 2), { color: C.gold, wave: u * 3, alpha: k });
    runner(ctx, CX, lerp(hy, by, 0.92), WIDE ? 1.7 : 2.0, t, { alpha: k });
    const mx = WIDE ? 1620 : W - 120, mb = WIDE ? 860 : H * 0.6;
    meter(ctx, mx, mb, WIDE ? 70 : 64, WIDE ? 380 : 420, 0.08 + 0.05 * Math.sin(u * 3), C.green, k);
    pill(ctx, 'సంతృప్తి', mx, mb + 40, { size: WIDE ? 28 : 30, alpha: k });
    if (t > tn) cross(ctx, mx, mb - (WIDE ? 200 : 220), (WIDE ? 44 : 42) * appear(t, tn, 0.5));
  };

  // ---------------- 3. risking what we already have ----------------
  const ORBS = [['🤝', 'నమ్మకం', 'trust', 'తిరిగి కట్టడం కష్టం'], ['🕊️', 'స్వేచ్ఛ', 'freedom', 'డబ్బున్నా బరువే'], ['👨‍👩‍👧', 'సంబంధాలు', 'rel', 'పంచుకునే చోటు ఉండదు'], ['🧘', 'మనశ్శాంతి', 'peace', 'లోటు తీరదు']];
  const orbPos = (i) => WIDE ? [CX + (i - 1.5) * 300, 640] : [CX + (i % 2 ? 200 : -200), H * (i < 2 ? 0.36 : 0.53)];
  const ORB_R = WIDE ? 105 : 120;
  function table(ctx, alpha) {
    if (alpha <= 0) return;
    ctx.save(); ctx.globalAlpha *= alpha;
    const g = ctx.createLinearGradient(0, WIDE ? 760 : H * 0.6, 0, H); g.addColorStop(0, '#2A2630'); g.addColorStop(1, '#0E0D12');
    ctx.fillStyle = g;
    if (WIDE) { ctx.beginPath(); ctx.moveTo(140, 760); ctx.lineTo(W - 140, 760); ctx.lineTo(W, H); ctx.lineTo(0, H); ctx.fill(); }
    ctx.restore();
  }
  S.coin = (ctx, t, sc) => {
    const tm = kw('more', sc.t0 + 0.5), tt = kw('time', tm + 3.0), ts = kw('safety', tt + 2.0), u = t - sc.t0, k = since(t, sc.t0, 0.5);
    title(ctx, 'ఇంకాస్త ఎక్కువ కోసం...', t, sc.t0 + 0.1);
    table(ctx, k);
    ORBS.forEach(([e], i) => { const [x, y] = orbPos(i); orb(ctx, x, y, ORB_R * appear(t, sc.t0 + 0.3 + i * 0.15, 0.5), { icon: e, alpha: k }); });
    // the coin rolls in from the left, closer and closer
    const kr = inOut((t - tm) / Math.max(1.5, ts - tm + 1.0)), r = WIDE ? 120 : 110;
    const cx = lerp(-200, WIDE ? 260 : CX, kr), cy = WIDE ? 640 + 0 : H * 0.7;
    rollCoin(ctx, cx, cy, r, kr * 9, k);
    const it = [['⏳ సమయం', tt], ['🛡️ ఉన్నదాని భద్రత', ts]];
    it.forEach(([s, ti], i) => redPill(ctx, s, WIDE ? CX + (i ? 300 : -300) : CX, WIDE ? 900 : H * 0.81 + i * 80, { size: WIDE ? 34 : 38, scale: appear(t, ti) }));
    goldPill(ctx, 'హద్దు లేకుండా', WIDE ? 260 : CX, WIDE ? 420 : H * 0.22, { size: WIDE ? 32 : 36, scale: appear(t, tm + 0.6) });
  };

  S.orbs = (ctx, t, sc) => {
    const tg = kw('gone', sc.t0 + 0.6), u = t - sc.t0, k = since(t, sc.t0, 0.5);
    title(ctx, 'తిరిగి సంపాదించలేనివి', t, sc.t0 + 0.1, { gold: true });
    table(ctx, k);
    const times = ORBS.map(([, , key], i) => kw(key, tg + 2.5 + i * 3));
    let active = -1; times.forEach((ti, i) => { if (t >= ti) active = i; });
    ORBS.forEach(([e, s, , cons], i) => {
      const [x, y] = orbPos(i), ki = appear(t, sc.t0 + 0.2 + i * 0.12, 0.5);
      const on = i === active ? 1 : 0, lit = on * clamp((t - times[i]) / 0.4), seen = t >= times[i];
      orb(ctx, x, y, ORB_R * ki * (1 + 0.08 * lit), { icon: e, alpha: clamp(ki) * (active >= 0 && !on ? 0.55 : 1), lit, crack: seen ? clamp((t - times[i] - 0.6) / 0.8) : 0 });
      pill(ctx, s, x, y + ORB_R + (WIDE ? 44 : 48), { size: WIDE ? 30 : 32, alpha: clamp(ki) * (active >= 0 && !on ? 0.6 : 1) });
    });
    if (active >= 0) redPill(ctx, ORBS[active][3], CX, WIDE ? 940 : H * 0.655, { size: WIDE ? 38 : 42, scale: appear(t, times[active] + 0.25, 0.4) });
    else if (t > tg) pill(ctx, 'పోతే... మళ్లీ రావు', CX, WIDE ? 940 : H * 0.655, { size: WIDE ? 36 : 40, scale: appear(t, tg) });
  };

  S.stake = (ctx, t, sc) => {
    const tc = kw('cost', sc.t0 + 1.2), ts = kw('stake', tc + 1.8), u = t - sc.t0, k = since(t, sc.t0, 0.5);
    title(ctx, 'అసలు నష్టం ఇదే', t, sc.t0 + 0.1);
    table(ctx, k);
    const r = WIDE ? 120 : 110, cy0 = WIDE ? 640 : H * 0.45;
    // coin rolls through the row, knocking each orb, then slides away and is gone too
    const roll = clamp((t - tc + 0.6) / 2.6), endX = WIDE ? W + 220 : W + 200;
    const cx = roll < 1 ? lerp(-200, WIDE ? 1500 : W - 160, roll) : lerp(WIDE ? 1500 : W - 160, endX, inOut((t - ts) / 1.2));
    ORBS.forEach(([e, s], i) => {
      const [x, y] = orbPos(i), hit = WIDE ? cx > x - 40 : roll > (i + 0.5) / 4.5;
      const th = hit ? (t - (tc - 0.6 + 2.6 * (WIDE ? (x - 40 + 200) / 1700 : (i + 0.5) / 4.5))) : -1;
      const fall = clamp(th / 0.5);
      if (fall < 1) orb(ctx, x + 60 * fall, y + 30 * fall * fall, ORB_R * (1 - 0.3 * fall), { icon: e, alpha: k * (1 - fall), crack: 1 });
      shards(ctx, x + 60, y + 30, ORB_R, clamp((th - 0.4) / 1.2), i * 7);
    });
    rollCoin(ctx, cx, WIDE ? cy0 : H * 0.62, r, (t - sc.t0) * 4, k * (cx < endX - 5 ? 1 : 0));
    goldPill(ctx, 'లేని దాని కోసం', WIDE ? 520 : CX, WIDE ? 900 : H * 0.81, { size: WIDE ? 34 : 38, scale: appear(t, ts - 0.6) });
    redPill(ctx, 'ఉన్న విలువైనవి పణంగా', WIDE ? 1400 : CX, WIDE ? 900 : H * 0.81 + 85, { size: WIDE ? 34 : 38, scale: appear(t, ts + 0.6) });
  };

  // ---------------- 4. define your own floor ----------------
  S.target = (ctx, t, sc) => {
    const tv = kw('solve', sc.t0 + 0.4), tn = kw('num', tv + 3.4), tx = kw('stop', tn + 1.5), u = t - sc.t0, k = since(t, sc.t0, 0.4);
    title(ctx, 'మరి పరిష్కారం ఏంటి?', t, sc.t0 + 0.1, { gold: true });
    const cx = CX, cy = WIDE ? 600 : H * 0.44, R = WIDE ? 200 : 220, kt = appear(t, sc.t0 + 0.3, 0.6);
    ['#E8E3D8', '#3A3944', '#E8E3D8', '#3A3944', C.red].forEach((c, i) => { ctx.save(); ctx.globalAlpha *= clamp(kt); ctx.fillStyle = c; ctx.beginPath(); ctx.arc(cx, cy, R * kt * (1 - i * 0.19), 0, 7); ctx.fill(); ctx.restore(); });
    const crowd = ['₹10Cr', '₹50Cr', '₹2Cr', '₹100Cr', '₹20Cr', '₹5Cr'];
    crowd.forEach((s, i) => {
      const a = Math.PI * (0.15 + i * 0.14) * (i % 2 ? 1 : -1) + (i % 2 ? 0 : Math.PI), d = WIDE ? 470 : 380;
      const x = WIDE ? cx + (i < 3 ? -1 : 1) * (380 + (i % 3) * 170) : cx + (i % 2 ? 1 : -1) * (300 + (i % 3) * 10), y = WIDE ? cy + 120 - (i % 3) * 120 : cy + R + 140 + Math.floor(i / 2) * 140;
      const ki = appear(t, tn - 0.6 + i * 0.12, 0.4);
      person(ctx, x, y + 40, WIDE ? 1.5 : 1.5, '#7C7A88', clamp(ki));
      pill(ctx, s, x, y - 80, { size: WIDE ? 26 : 28, scale: ki });
    });
    if (t > tn) bigNum(ctx, '₹??', cx, cy, WIDE ? 90 : 90, { scale: appear(t, tn, 0.5) });
    const ks = appear(t, tx, 0.4);
    if (ks > 0) { cross(ctx, cx, cy, (WIDE ? 150 : 150) * ks); redPill(ctx, 'ఈ టార్గెట్ ఆపండి', cx, WIDE ? cy + R + 120 : TITLE_Y_V(), { size: WIDE ? 38 : 40, scale: ks }); }
  };
  const TITLE_Y_V = () => H * 0.25;

  S.floor = (ctx, t, sc) => {
    const tf = kw('floor', sc.t0 + 1.0), tl = kw('life', tf + 3.0), tfa = kw('family', tl + 1.8), tc = kw('calm', tfa + 2.0), u = t - sc.t0;
    title(ctx, 'మీ కనీస స్థాయి', t, sc.t0 + 0.1, { gold: true });
    const y = WIDE ? 470 : H * 0.36, x0 = WIDE ? 220 : 70, x1 = WIDE ? W - 220 : W - 70, kh = inOut((t - tf) / 1.2);
    NOISE(ctx, x0, x1, y - (WIDE ? 70 : 80), WIDE ? 60 : 70, t, 0.9 * since(t, sc.t0, 0.5));
    if (since(t, sc.t0, 0.5) > 0) pill(ctx, 'శబ్దం: పోలికలు, ట్రెండ్స్', WIDE ? W - 420 : CX, y - (WIDE ? 190 : 200), { size: WIDE ? 26 : 30, alpha: 0.85 * since(t, sc.t0 + 0.3, 0.4) });
    horizon(ctx, x0, x1, y, kh, { label: 'నా కనీస స్థాయి', size: WIDE ? 32 : 34 });
    // calm below the line: foundation blocks
    const blocks = [['🏠', 'జీవితం సాఫీగా', tl], ['👨‍👩‍👧', 'కుటుంబం నిలబడటానికి', tfa], ['🧘', 'ప్రశాంతత', tc]];
    blocks.forEach(([e, s, ti], i) => {
      const k = appear(t, ti, 0.5); if (k <= 0) return;
      const bw = WIDE ? 530 : 760, bh = WIDE ? 150 : 150, bx = WIDE ? CX + (i - 1) * 560 : CX, by = WIDE ? y + 150 + 100 : y + 150 + i * 180;
      ctx.save(); ctx.globalAlpha *= clamp(k); ctx.translate(bx, by + (1 - k) * 40); ctx.fillStyle = C.panel2; rrect(ctx, -bw / 2, -bh / 2, bw, bh, 22); ctx.fill();
      ctx.strokeStyle = 'rgba(245,185,53,0.5)'; ctx.lineWidth = 3; ctx.stroke(); ctx.restore();
      emoji(ctx, e, bx - bw / 2 + 80, by + (1 - k) * 40, 70, clamp(k));
      txt(ctx, s, bx + 40, by + (1 - k) * 40, { size: WIDE ? 32 : 38, weight: 700, alpha: clamp(k) });
    });
    if (t > tc + 1.0) goldPill(ctx, 'ఎంత అవసరం?', WIDE ? CX : CX, WIDE ? 960 : H * 0.84, { size: WIDE ? 34 : 38, icon: '🤔', scale: appear(t, tc + 1.0) });
  };

  S.bonus = (ctx, t, sc) => {
    const tc = kw('cross', sc.t0 + 0.6), tb = kw('bonus', tc + 2.0), to = kw('optional', tb + 1.4), u = t - sc.t0;
    title(ctx, 'గీత దాటాక = బోనస్', t, sc.t0 + 0.1, { gold: true });
    const y = WIDE ? 700 : H * 0.58, x0 = WIDE ? 220 : 70, x1 = WIDE ? W - 220 : W - 70;
    horizon(ctx, x0, x1, y, 1, { label: 'నా కనీస స్థాయి', size: WIDE ? 32 : 34, alpha: since(t, sc.t0, 0.4) });
    // below: covered needs (solid)
    ctx.save(); ctx.globalAlpha *= since(t, sc.t0, 0.5) * 0.9; ctx.fillStyle = 'rgba(60,203,127,0.16)'; ctx.fillRect(x0, y + 8, x1 - x0, WIDE ? 200 : 170); ctx.restore();
    greenPill(ctx, 'అవసరాలు ✓', CX, y + (WIDE ? 110 : 95), { size: WIDE ? 34 : 38, alpha: since(t, sc.t0 + 0.3, 0.4) });
    // coins float up across the line and become bonus
    for (let i = 0; i < 7; i++) {
      const ti = tc + i * 0.45, f = clamp((t - ti) / 2.2); if (f <= 0) continue;
      const x = lerp(x0 + 120, x1 - 120, (i + 0.5) / 7) + Math.sin(i * 2 + u) * 10, yy = lerp(y + 80, y - (WIDE ? 330 : 420) + (i % 3) * 50, outCubic(f));
      rollCoin(ctx, x, yy, WIDE ? 34 : 38, Math.sin(u * 3 + i) * 0.3, clamp(f * 3));
      if (yy < y && f < 0.3) glow(ctx, x, y, 60, '245,185,53', 0.6);
    }
    goldPill(ctx, '+ బోనస్', CX, y - (WIDE ? 420 : 520), { size: WIDE ? 46 : 50, icon: '🎁', scale: appear(t, tb) });
    pill(ctx, 'తప్పనిసరి కాదు', CX, y - (WIDE ? 320 : 410), { size: WIDE ? 34 : 38, scale: appear(t, to) });
  };

  S.anchor = (ctx, t, sc) => {
    const tc = kw('clear', sc.t0 + 1.0), tm = kw('market', tc + 1.4), th = kw('hold', tm + 1.4), u = t - sc.t0, k = since(t, sc.t0, 0.4);
    title(ctx, 'స్పష్టత ఉంటే... మార్కెట్ లాగలేదు', t, sc.t0 + 0.1);
    const y = WIDE ? 820 : H * 0.58, px = WIDE ? 700 : CX - 140;
    horizon(ctx, WIDE ? 300 : 70, WIDE ? 1100 : W - 70, y, 1, { alpha: k });
    // magnet on the right pulling
    const mx = WIDE ? 1480 : CX + 260, my = WIDE ? 560 : H * 0.36, km = appear(t, tm, 0.5);
    if (km > 0) {
      ctx.save(); ctx.globalAlpha *= clamp(km); ctx.translate(mx, my); ctx.rotate(Math.PI / 2 + Math.sin(u * 8) * 0.03); ctx.scale(km, km);
      ctx.lineWidth = 54; ctx.lineCap = 'butt'; ctx.strokeStyle = C.red; ctx.beginPath(); ctx.arc(0, 0, 90, Math.PI, 0, false); ctx.stroke();
      ctx.strokeStyle = '#D8D3C6'; ctx.beginPath(); ctx.moveTo(-90, 0); ctx.lineTo(-90, 40); ctx.moveTo(90, 0); ctx.lineTo(90, 40); ctx.stroke();
      ctx.restore();
      for (let i = 0; i < 4; i++) { const f = ((u * 0.8 + i / 4) % 1); ctx.save(); ctx.globalAlpha *= 0.5 * (1 - f) * clamp(km); ctx.strokeStyle = C.red; ctx.lineWidth = 4; ctx.beginPath(); ctx.arc(mx - 140, my + 60, 60 + f * (WIDE ? 420 : 300), Math.PI * 0.75, Math.PI * 1.25); ctx.stroke(); ctx.restore(); }
      redPill(ctx, 'మార్కెట్', mx, my + (WIDE ? 160 : 180), { size: WIDE ? 34 : 38, scale: km, icon: '📉' });
    }
    // the person leans a little but stays put
    const pull = t > tm && t < th ? Math.sin((t - tm) * 9) * 6 : 0;
    person(ctx, px + pull, y, WIDE ? 2.8 : 3.0, C.gold, k);
    const kc = appear(t, tc, 0.5);
    if (kc > 0) { glow(ctx, px, y - 90, 200, '60,203,127', 0.4 * clamp(kc)); greenPill(ctx, "స్పష్టత: 'ఇది చాలు'", px, y + (WIDE ? 80 : 100), { size: WIDE ? 32 : 36, scale: kc }); }
    check(ctx, px + (WIDE ? 120 : 130), y - (WIDE ? 220 : 240), WIDE ? 44 : 46, appear(t, th, 0.5));
  };

  // ---------------- 5. close ----------------
  S.final = (ctx, t, sc) => {
    const to = kw('ok', sc.t0 + 0.8), td = kw('danger', to + 3.4), u = t - sc.t0, k = since(t, sc.t0, 0.5);
    title(ctx, 'ఎంత వరకు చాలు?', t, sc.t0 + 0.1, { gold: true });
    const pull = 1 - 0.12 * clamp(u / 7); // camera slowly pulls back
    ctx.save(); ctx.translate(CX, CY); ctx.scale(pull, pull); ctx.translate(-CX, -CY);
    const hy = WIDE ? 330 : H * 0.3, by = WIDE ? H - 150 : H * 0.66;
    const slow = clamp(1 - (t - to) / 3);
    road(ctx, CX, hy, by, WIDE ? 60 : 50, WIDE ? 1400 : 950, sc.t0 + (t - sc.t0) * (0.3 + 0.7 * slow), { alpha: k, spd: 1.2 });
    const ly = lerp(hy, by, 0.72);
    ctx.save(); ctx.globalAlpha *= since(t, sc.t0 + 0.4, 0.5); ctx.strokeStyle = C.gold; ctx.lineWidth = 10; ctx.beginPath(); ctx.moveTo(CX - (WIDE ? 520 : 360), ly); ctx.lineTo(CX + (WIDE ? 520 : 360), ly); ctx.stroke(); ctx.restore();
    glow(ctx, CX, ly, 260, '245,185,53', 0.35 * k);
    runner(ctx, CX, lerp(ly + 8, lerp(hy, by, 0.92), slow), WIDE ? 1.8 : 2.1, t, { alpha: k, run: slow > 0.05 ? 1 : 0 });
    ctx.restore();
    greenPill(ctx, 'ఎక్కువ సంపాదించడం తప్పు కాదు', WIDE ? 470 : CX, WIDE ? 470 : H * 0.81, { size: WIDE ? 32 : 36, scale: appear(t, to) });
    redPill(ctx, 'హద్దు తెలియకపోవడమే ప్రమాదం', WIDE ? W - 470 : CX, WIDE ? 470 : H * 0.81 + 85, { size: WIDE ? 32 : 36, scale: appear(t, td) });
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
      ['నా గీత: కుటుంబం + ప్రశాంతత', -1, '#7E6BE0'],
      ["'సరిపోతుంది' అనే స్పష్టత ముఖ్యం!", 1, '#E0566B'],
      ['సూపర్ ఎపిసోడ్ 👌', -1, '#2FAE7A'],
      ['ఈ రోజే నా గీత గీస్తా ✍️', 1, '#E3A12B'],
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
