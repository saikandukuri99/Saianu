// Every scene of the story. A scene draws its content (no background) for film time t;
// sc = { id, t0, t1 } from SCORE.SCENES. Keyword hit times come from TL.kw (the narration's word timestamps).
// Each scene lays itself out for 16:9 (WIDE) and 9:16.
(function () {
  const L = globalThis.LIB, TL = globalThis.TL;
  const { W, H, WIDE, C, FT, clamp, lerp, outBack, outCubic, inOut, hash, since, appear, txt, measure, rrect, rays, glow, sparkle,
    pill, goldPill, redPill, greenPill, title, presenter, student, person, clover, warn, coin, check, cross, trophy, clockFace, pin, globe, emoji, cursor, bubble } = L;
  const kw = (name, fb) => (TL.kw[name] !== undefined ? TL.kw[name] : fb);
  const has = (name) => TL.kw[name] !== undefined;
  const CX = W / 2, CY = WIDE ? H * 0.53 : H * 0.45; // stage centre (between title and subtitles)
  const SC = WIDE ? 1 : 1.08;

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
  function pie(ctx, x, y, r, slices, p, { alpha = 1 } = {}) {
    // slices: [{v, color}] fractions summing to 1; p: 0..1 how far the split has happened
    ctx.save(); ctx.globalAlpha *= alpha; ctx.translate(x, y);
    let a = -Math.PI / 2;
    slices.forEach((s, i) => {
      const a1 = a + s.v * Math.PI * 2, mid = (a + a1) / 2, off = i ? 22 * p : 0;
      ctx.fillStyle = s.color; ctx.beginPath(); ctx.moveTo(Math.cos(mid) * off, Math.sin(mid) * off); ctx.arc(Math.cos(mid) * off, Math.sin(mid) * off, r, a, a1); ctx.closePath(); ctx.fill();
      a = a1;
    });
    ctx.fillStyle = 'rgba(255,255,255,0.12)'; ctx.beginPath(); ctx.arc(0, 0, r * 0.98, -Math.PI * 0.95, -Math.PI * 0.55); ctx.lineTo(0, 0); ctx.fill();
    ctx.restore();
  }
  function stairs(ctx, x0, base, stepW, n, t, t0) {
    for (let i = 0; i < n; i++) {
      const k = outCubic((t - t0 - i * 0.12) / 0.5); if (k <= 0) continue;
      const h = (70 + i * 75) * k, x = x0 + i * stepW;
      const g = ctx.createLinearGradient(0, base - h, 0, base);
      if (i === n - 1) { g.addColorStop(0, '#FFD86B'); g.addColorStop(1, '#C88A14'); } else { g.addColorStop(0, '#4A4853'); g.addColorStop(1, '#2C2B33'); }
      ctx.fillStyle = g; rrect(ctx, x, base - h, stepW - 8, h, 6); ctx.fill();
    }
  }

  const S = {};

  // ---------------- 1. hook ----------------
  S.success = (ctx, t, sc) => {
    const u = t - sc.t0;
    title(ctx, 'విజయం వెనుక ప్రతిభ మాత్రమే ఉందా?', t, sc.t0 + 0.15, { gold: false });
    const base = WIDE ? H - 170 : H * 0.64;
    const n = 5, stepW = WIDE ? 130 : 150, x0 = WIDE ? 1020 : CX - (n * stepW) / 2;
    stairs(ctx, x0, base, stepW, n, t, sc.t0 + 0.3);
    const topX = x0 + (n - 1) * stepW + stepW / 2 - 4, topY = base - (70 + (n - 1) * 75);
    const kk = appear(t, sc.t0 + 1.0, 0.5);
    glow(ctx, topX, topY - 70, 220, '245,185,53', 0.35 * kk);
    person(ctx, topX, topY, 1.6 * kk, C.gold);
    trophy(ctx, topX + 4, topY - 120, 0.38 * kk);
    for (let i = 0; i < 4; i++) sparkle(ctx, topX + Math.cos(i * 1.7 + u) * 110, topY - 110 + Math.sin(i * 2.3 + u) * 60, 12, kk * (0.5 + 0.5 * Math.sin(u * 3 + i)));
    if (WIDE) presenter(ctx, 470, H + 20, 1.35, t, { look: 0.8, mood: has('no') ? 'think' : 'smile' });
    // what we usually think
    const bx = WIDE ? 1180 : CX, by1 = WIDE ? 330 : H * 0.27;
    if (has('hard')) pill(ctx, 'కష్టం', bx - (WIDE ? 120 : 190), by1 + (WIDE ? 0 : 0), { icon: '💪', size: WIDE ? 36 : 44, scale: appear(t, kw('hard')), bg: 'rgba(42,41,51,0.95)' });
    if (has('talent')) pill(ctx, 'టాలెంట్', bx + (WIDE ? 120 : 190), by1, { icon: '⭐', size: WIDE ? 36 : 44, scale: appear(t, kw('talent')), bg: 'rgba(42,41,51,0.95)' });
    if (has('check')) { check(ctx, WIDE ? 880 : CX - 260, WIDE ? 420 : base - 120, 46, since(t, kw('check'), 0.35)); }
    if (has('no')) { // reel: "కాదు!"
      const k = since(t, kw('no'), 0.3);
      if (k > 0) { cross(ctx, CX, CY - 40, 120 * outBack(k), { alpha: 0.95 }); txt(ctx, 'కాదు!', CX, CY + 130, { size: 110, fam: FT.title, weight: 400, grad: ['#FF8A8A', '#E23B3B'], alpha: k }); }
    }
  };

  S.hidden = (ctx, t, sc) => {
    const u = t - sc.t0;
    title(ctx, WIDE ? 'విజయం వెనుక... అదృశ్య కారణాలు' : 'అదృశ్య కారణాలు', t, sc.t0 + 0.2);
    const wy = WIDE ? H * 0.47 : H * 0.36;
    const sk = outCubic(u / 0.8);
    // iceberg: hidden mass first (under water), then the water, then the tip
    ctx.save(); ctx.globalAlpha *= 0.9 * sk;
    const g = ctx.createLinearGradient(0, wy, 0, H); g.addColorStop(0, '#9FD4F2'); g.addColorStop(1, '#3B7FB0');
    ctx.fillStyle = g; ctx.beginPath();
    const bw = WIDE ? 430 : 400, bd = WIDE ? H * 0.42 : H * 0.33;
    ctx.moveTo(CX - 110, wy); ctx.lineTo(CX - bw, wy + bd * 0.45); ctx.lineTo(CX - bw * 0.6, wy + bd); ctx.lineTo(CX + bw * 0.55, wy + bd * 0.95); ctx.lineTo(CX + bw, wy + bd * 0.4); ctx.lineTo(CX + 120, wy); ctx.closePath(); ctx.fill();
    ctx.restore();
    // water
    ctx.save(); ctx.globalAlpha *= 0.72 * sk;
    const wg = ctx.createLinearGradient(0, wy, 0, H); wg.addColorStop(0, '#0F3A5E'); wg.addColorStop(1, '#061626');
    ctx.fillStyle = wg; ctx.beginPath(); ctx.moveTo(0, wy);
    for (let x = 0; x <= W; x += 20) ctx.lineTo(x, wy + Math.sin(x * 0.02 + u * 2) * 5);
    ctx.lineTo(W, H); ctx.lineTo(0, H); ctx.closePath(); ctx.fill();
    ctx.restore();
    ctx.save(); ctx.strokeStyle = 'rgba(160,210,255,0.5)'; ctx.lineWidth = 3; ctx.globalAlpha *= sk; ctx.beginPath();
    for (let x = 0; x <= W; x += 20) { const y = wy + Math.sin(x * 0.02 + u * 2) * 5; x ? ctx.lineTo(x, y) : ctx.moveTo(x, y); }
    ctx.stroke(); ctx.restore();
    // tip
    ctx.save(); ctx.globalAlpha *= sk; ctx.fillStyle = '#E9F6FF';
    ctx.beginPath(); ctx.moveTo(CX - 130, wy + 4); ctx.lineTo(CX - 30, wy - 150); ctx.lineTo(CX + 10, wy - 120); ctx.lineTo(CX + 40, wy - 175); ctx.lineTo(CX + 140, wy + 4); ctx.closePath(); ctx.fill(); ctx.restore();
    person(ctx, CX + 36, wy - 172, 0.9 * sk, C.gold);
    glow(ctx, CX + 36, wy - 220, 120, '245,185,53', 0.3 * sk);
    pill(ctx, 'మనం చూసేది: విజయం', WIDE ? CX + 400 : CX, WIDE ? wy - 110 : wy - 250, { size: WIDE ? 30 : 38, alpha: since(t, sc.t0 + 0.8, 0.4), scale: 1 });
    // hidden causes appear one by one under the water
    const icons = ['🍀', '⏰', '⚠️', '🎲', '🤝', '📍'];
    const pos = WIDE ? [[-260, 0.18], [-90, 0.28], [90, 0.2], [250, 0.3], [-160, 0.36], [170, 0.38]] : [[-230, 0.12], [-70, 0.2], [100, 0.13], [240, 0.22], [-150, 0.29], [160, 0.3]];
    icons.forEach((e, i) => {
      const k = appear(t, sc.t0 + 1.2 + i * 0.55, 0.5);
      if (k <= 0) return;
      const [dx, fy] = pos[i];
      emoji(ctx, e, CX + dx, wy + fy * H + Math.sin(u * 1.5 + i) * 6, (WIDE ? 62 : 70) * k, 0.95);
    });
    goldPill(ctx, 'కనిపించనివి: అదృశ్య కారణాలు', WIDE ? CX + 470 : CX, WIDE ? wy + 250 : wy + H * 0.37, { size: WIDE ? 32 : 40, scale: appear(t, sc.t0 + 3.4) });
    // magnifier sweeping under the water
    const mx = CX + Math.sin(u * 0.9) * (WIDE ? 300 : 260), my = wy + (WIDE ? 200 : H * 0.2);
    ctx.save(); ctx.globalAlpha *= since(t, sc.t0 + 1.2, 0.5) * 0.85; ctx.strokeStyle = '#E8E3D8'; ctx.lineWidth = 10;
    ctx.beginPath(); ctx.arc(mx, my, 54, 0, 7); ctx.stroke(); ctx.lineWidth = 16; ctx.strokeStyle = C.gold; ctx.beginPath(); ctx.moveTo(mx + 40, my + 40); ctx.lineTo(mx + 90, my + 90); ctx.stroke(); ctx.restore();
  };

  S.twowords = (ctx, t, sc) => {
    const a = kw('luck', sc.t0 + 0.8), b = kw('risk', sc.t0 + 2.2);
    pill(ctx, 'రెండు అదృశ్య శక్తులు', CX, WIDE ? 120 : H * 0.165, { size: WIDE ? 34 : 42, alpha: since(t, sc.t0, 0.4) });
    const P = WIDE ? [[W * 0.3, H * 0.5], [W * 0.7, H * 0.5]] : [[CX, H * 0.33], [CX, H * 0.58]];
    const ka = appear(t, a, 0.4), kb = appear(t, b, 0.4);
    // placeholders
    [[P[0], ka], [P[1], kb]].forEach(([p, k]) => { if (k < 1) txt(ctx, '?', p[0], p[1] - 30, { size: 160, fam: FT.title, weight: 400, color: 'rgba(255,255,255,0.12)', alpha: 1 - clamp(k) }); });
    const ir = WIDE ? 120 : 100, wy = WIDE ? 170 : 150;
    if (ka > 0) {
      glow(ctx, P[0][0], P[0][1] - 20, 330, '60,203,127', 0.32 * clamp(ka));
      clover(ctx, P[0][0], P[0][1] - 50, ir * ka, { rot: Math.sin(t * 1.3) * 0.08 });
      txt(ctx, 'అదృష్టం', P[0][0], P[0][1] + wy - 30, { size: 104 * ka, fam: FT.title, weight: 400, grad: ['#FFE7A0', '#F0A722'] });
      if (!WIDE) {}
    }
    if (kb > 0) {
      glow(ctx, P[1][0], P[1][1] - 20, 330, '239,79,79', 0.3 * clamp(kb));
      warn(ctx, P[1][0], P[1][1] - 50, ir * kb, { rot: Math.sin(t * 1.6) * 0.05 });
      txt(ctx, 'రిస్క్', P[1][0], P[1][1] + wy - 30, { size: 104 * kb, fam: FT.title, weight: 400, grad: ['#FF9C8C', '#E23B3B'] });
    }
    if (WIDE) txt(ctx, '&', CX, H * 0.5, { size: 90, fam: FT.title, weight: 400, color: C.muted, alpha: since(t, b - 0.1, 0.3) });
  };

  S.coin = (ctx, t, sc) => {
    const u = t - sc.t0, cy = WIDE ? H * 0.52 : H * 0.43, r = WIDE ? 190 : 210;
    rays(ctx, CX, cy, t, { alpha: 0.2 * since(t, sc.t0, 0.6) });
    title(ctx, 'ఒకే నాణెం... రెండు వైపులు!', t, sc.t0 + 0.1, { gold: true });
    const k = appear(t, sc.t0 + 0.1, 0.6);
    glow(ctx, CX, cy, r * 2, '245,185,53', 0.25 * k);
    coin(ctx, CX, cy, r * k, u * 2.6);
    const kl = appear(t, kw('coin', sc.t0 + 1.4), 0.5);
    if (WIDE) {
      goldPill(ctx, 'అదృష్టం', W * 0.2, cy, { size: 46, icon: '🍀', scale: kl });
      redPill(ctx, 'రిస్క్', W * 0.8, cy, { size: 46, icon: '⚠️', scale: appear(t, kw('coin', sc.t0 + 1.4) + 0.35, 0.5) });
    } else {
      goldPill(ctx, 'అదృష్టం', W * 0.28, cy + r + 110, { size: 44, icon: '🍀', scale: kl });
      redPill(ctx, 'రిస్క్', W * 0.72, cy + r + 110, { size: 44, icon: '⚠️', scale: appear(t, kw('coin', sc.t0 + 1.4) + 0.35, 0.5) });
    }
  };

  S.episode = (ctx, t, sc) => {
    const t0 = kw('ep', sc.t0), u = t - t0, k = appear(t, t0, 0.7);
    rays(ctx, CX, CY, t, { alpha: 0.3 * clamp(k) });
    glow(ctx, CX, CY, 520, '245,185,53', 0.25 * clamp(k));
    pill(ctx, 'ఈ రోజు టాపిక్', CX, CY - (WIDE ? 190 : 260), { size: WIDE ? 32 : 40, alpha: since(t, t0 + 0.2, 0.4) });
    ctx.save(); ctx.translate(CX, CY); ctx.scale(k, k);
    txt(ctx, WIDE ? 'అదృష్టం & రిస్క్' : 'అదృష్టం', 0, WIDE ? -10 : -80, { size: WIDE ? 150 : 150, fam: FT.title, weight: 400, grad: ['#FFE9A8', '#EFA21F'] });
    if (!WIDE) { txt(ctx, '&', 0, 40, { size: 90, fam: FT.title, weight: 400, color: C.ink }); txt(ctx, 'రిస్క్', 0, 160, { size: 150, fam: FT.title, weight: 400, grad: ['#FF9C8C', '#E23B3B'] }); }
    ctx.restore();
    const sy = WIDE ? CY + 130 : CY + 330;
    txt(ctx, 'విజయం వెనుక కనిపించని శక్తులు', CX, sy, { size: WIDE ? 44 : 46, color: C.ink, alpha: since(t, t0 + 0.6, 0.5) });
    if (WIDE) { clover(ctx, CX - 640, CY - 10, 80 * appear(t, t0 + 0.3), { rot: Math.sin(u) * 0.1 }); warn(ctx, CX + 640, CY - 10, 75 * appear(t, t0 + 0.45), { rot: Math.sin(u * 1.2) * 0.06 }); }
    for (let i = 0; i < 8; i++) sparkle(ctx, CX + Math.cos(i * 0.8) * (WIDE ? 560 : 420), CY + Math.sin(i * 1.9) * (WIDE ? 230 : 380), 14, clamp(k) * (0.4 + 0.6 * Math.abs(Math.sin(u * 2 + i))));
  };

  // ---------------- 2. core concept ----------------
  S.world = (ctx, t, sc) => {
    const u = t - sc.t0;
    title(ctx, 'ప్రతి సంఘటన వెనుక...', t, sc.t0 + 0.1);
    const r = WIDE ? 170 : 190, k = appear(t, sc.t0 + 0.1, 0.7);
    globe(ctx, CX, CY, r * k, t);
    const icons = ['🎓', '💼', '🏆', '💡', '❤️', '🏠'];
    const RX = WIDE ? 470 : 370, RY = WIDE ? 250 : 390;
    icons.forEach((e, i) => {
      const ki = appear(t, sc.t0 + 0.6 + i * 0.4, 0.5); if (ki <= 0) return;
      const ang = i / icons.length * Math.PI * 2 + u * 0.12 - Math.PI / 2;
      const x = CX + Math.cos(ang) * RX, y = CY + Math.sin(ang) * RY;
      ctx.save(); ctx.globalAlpha *= 0.5 * clamp(ki); ctx.strokeStyle = C.gold; ctx.lineWidth = 3; ctx.setLineDash([8, 10]); ctx.lineDashOffset = -u * 30;
      ctx.beginPath(); ctx.moveTo(CX + Math.cos(ang) * r * 1.05, CY + Math.sin(ang) * r * 1.05); ctx.lineTo(x, y); ctx.stroke(); ctx.restore();
      ctx.save(); ctx.globalAlpha *= clamp(ki); ctx.fillStyle = 'rgba(42,41,51,0.95)'; ctx.beginPath(); ctx.arc(x, y, 58 * ki, 0, 7); ctx.fill(); ctx.strokeStyle = 'rgba(245,185,53,0.6)'; ctx.lineWidth = 3; ctx.stroke(); ctx.restore();
      emoji(ctx, e, x, y + 2, 56 * ki);
      const mx = CX + Math.cos(ang) * (r + (RX - r) * 0.55) * (RY / RX + (1 - RY / RX) * Math.abs(Math.cos(ang))), my = CY + Math.sin(ang) * (r + (RY - r) * 0.55);
      txt(ctx, '?', mx, my, { size: 40, fam: FT.title, weight: 400, color: C.gold2, alpha: clamp(ki) * (0.5 + 0.5 * Math.sin(u * 3 + i)) });
    });
    goldPill(ctx, 'ఎన్నో అదృశ్య కారణాలు', CX, WIDE ? H - 190 : CY + RY + 120, { size: WIDE ? 32 : 40, scale: appear(t, sc.t0 + 3.2) });
  };

  S.timing = (ctx, t, sc) => {
    title(ctx, 'సరైన సమయం... సరైన చోటు...', t, sc.t0 + 0.1);
    const kc = appear(t, kw('clock', sc.t0 + 1)), kp = appear(t, kw('pin', sc.t0 + 2)), kt = outCubic((t - kw('timing', sc.t0 + 4)) / 0.6);
    const tw = appear(t, kw('timing', sc.t0 + 4), 0.55);
    const cx0 = WIDE ? W * 0.3 : W * 0.3, cx1 = WIDE ? W * 0.17 : W * 0.24, py = WIDE ? H * 0.52 : H * 0.36;
    const c = { x: lerp(cx0, cx1, kt), y: lerp(py, WIDE ? py : H * 0.3, kt), s: lerp(1, 0.75, kt) };
    const p = { x: lerp(W - cx0, W - cx1, kt), y: lerp(py, WIDE ? py : H * 0.3, kt), s: lerp(1, 0.75, kt) };
    clockFace(ctx, c.x, c.y, 130 * kc * c.s, t * 3);
    pill(ctx, 'సరైన సమయం', c.x, c.y + 190 * c.s, { size: (WIDE ? 34 : 40) * c.s, alpha: clamp(kc) });
    pin(ctx, p.x, p.y + 110 * p.s, 1.0 * kp * p.s);
    pill(ctx, 'సరైన చోటు', p.x, p.y + 190 * p.s, { size: (WIDE ? 34 : 40) * p.s, alpha: clamp(kp) });
    txt(ctx, '+', CX, py, { size: 100, fam: 'Inter', weight: 800, color: C.gold, alpha: clamp(kp) * (1 - kt) });
    if (tw > 0) {
      const ty = WIDE ? H * 0.52 : H * 0.53;
      rays(ctx, CX, ty, t, { alpha: 0.25 * clamp(tw) });
      txt(ctx, 'టైమింగ్', CX, ty, { size: (WIDE ? 150 : 140) * tw, fam: FT.title, weight: 400, grad: ['#FFE9A8', '#EFA21F'] });
      txt(ctx, '= చాలా పెద్ద పాత్ర!', CX, ty + (WIDE ? 120 : 130), { size: WIDE ? 44 : 48, color: C.ink, alpha: since(t, kw('timing', sc.t0 + 4) + 0.8, 0.5) });
    }
  };

  S.remember = (ctx, t, sc) => {
    goldPill(ctx, 'గుర్తుంచుకోండి', CX, WIDE ? 110 : H * 0.16, { size: WIDE ? 40 : 48, scale: appear(t, sc.t0 + 0.1) });
    const px = WIDE ? CX - 60 : CX - 40, py = WIDE ? H + 30 : H * 0.69;
    const lk = appear(t, sc.t0 + 0.7, 0.5);
    const lx = WIDE ? CX + 190 : CX + 210, ly = WIDE ? H * 0.32 : H * 0.29;
    glow(ctx, lx, ly, 260, '255,214,107', 0.45 * clamp(lk) * (0.85 + 0.15 * Math.sin(t * 6)));
    emoji(ctx, '💡', lx, ly, 150 * lk);
    presenter(ctx, px, py, WIDE ? 1.35 : 1.5, t, { look: 0.6, arm: since(t, sc.t0 + 0.4, 0.4) });
  };

  S.coin2 = (ctx, t, sc) => {
    const u = t - sc.t0;
    title(ctx, 'అదృష్టం ఉన్న చోటే... రిస్క్ కూడా', t, sc.t0 + 0.1);
    const cy = WIDE ? H * 0.53 : H * 0.45, r = WIDE ? 150 : 150;
    glow(ctx, CX, cy, 380, '245,185,53', 0.2);
    coin(ctx, CX, cy, r * appear(t, sc.t0, 0.5), u * 2.2);
    const a = kw('luck2', sc.t0 + 0.2), b = kw('risk2', sc.t0 + 2);
    const ka = appear(t, a, 0.5), kb = appear(t, b, 0.5);
    const A = WIDE ? [W * 0.2, cy] : [CX, cy - 330], B = WIDE ? [W * 0.8, cy] : [CX, cy + 330];
    if (ka > 0) { glow(ctx, A[0], A[1] - 40, 220, '60,203,127', 0.3 * clamp(ka)); clover(ctx, A[0], A[1] - 60, 70 * ka); greenPill(ctx, 'అదృష్టం పనిచేసే చోటే', A[0], A[1] + 60, { size: WIDE ? 32 : 38, scale: ka }); }
    if (kb > 0) { glow(ctx, B[0], B[1] - 40, 220, '239,79,79', 0.3 * clamp(kb)); warn(ctx, B[0], B[1] - 60, 64 * kb); redPill(ctx, 'రిస్క్ కూడా పనిచేస్తుంది', B[0], B[1] + 60, { size: WIDE ? 32 : 38, scale: kb }); }
    // arrows linking both to the same coin
    ctx.save(); ctx.strokeStyle = 'rgba(255,255,255,0.35)'; ctx.lineWidth = 4; ctx.setLineDash([10, 10]); ctx.lineDashOffset = -u * 40;
    if (WIDE) { ctx.globalAlpha = clamp(ka); ctx.beginPath(); ctx.moveTo(W * 0.2 + 190, cy); ctx.lineTo(CX - r - 30, cy); ctx.stroke(); ctx.globalAlpha = clamp(kb); ctx.beginPath(); ctx.moveTo(W * 0.8 - 190, cy); ctx.lineTo(CX + r + 30, cy); ctx.stroke(); }
    ctx.restore();
  };

  S.fork = (ctx, t, sc) => {
    title(ctx, 'ఒకే పరిస్థితి... రెండు ఫలితాలు', t, sc.t0 + 0.1);
    const sx = CX, sy = WIDE ? H * 0.77 : H * 0.64, my = WIDE ? H * 0.55 : H * 0.49;
    const ey = WIDE ? H * 0.3 : H * 0.29, exL = WIDE ? W * 0.27 : W * 0.2, exR = W - exL;
    const trunk = [[sx, sy], [sx, sy - 60], [sx, my + 60], [sx, my]];
    const left = [[sx, my], [sx, my - 120], [exL, ey + 220], [exL, ey]];
    const right = [[sx, my], [sx, my - 120], [exR, ey + 220], [exR, ey]];
    const kt = outCubic((t - sc.t0 - 0.2) / 0.8);
    strokeCubic(ctx, trunk, 0, kt, { color: '#55535E', width: 22 });
    const kb = outCubic((t - sc.t0 - 0.8) / 0.8);
    strokeCubic(ctx, left, 0, kb, { color: '#55535E', width: 18 });
    strokeCubic(ctx, right, 0, kb, { color: '#55535E', width: 18 });
    const fa = kw('forkA', sc.t0 + 1.2), fb = kw('forkB', sc.t0 + 3);
    const pa = inOut((t - fa) / 1.6), pb = inOut((t - fb) / 1.6);
    strokeCubic(ctx, left, 0, pa, { color: C.gold, width: 12 });
    strokeCubic(ctx, right, 0, pb, { color: C.red, width: 12 });
    ctx.save(); ctx.fillStyle = '#F4EFE6'; ctx.globalAlpha *= clamp(kt); ctx.beginPath(); ctx.arc(sx, sy, 22, 0, 7); ctx.fill(); ctx.restore();
    pill(ctx, 'ఒకే పరిస్థితి', sx, sy + (WIDE ? 62 : 70), { size: WIDE ? 30 : 38, alpha: clamp(kt) });
    if (pa > 0) { const [x, y] = cubicPt(left, pa); glow(ctx, x, y, 60, '245,185,53', 0.7); person(ctx, x, y + 26, 0.9, C.gold); }
    if (pb > 0) { const [x, y] = cubicPt(right, pb); glow(ctx, x, y, 60, '239,79,79', 0.7); person(ctx, x, y + 26, 0.9, C.red); }
    const ta = appear(t, fa + 1.5, 0.5), tb = appear(t, fb + 1.5, 0.5);
    trophy(ctx, exL, ey - 20, 0.5 * ta);
    warn(ctx, exR, ey - 70, 62 * tb);
    if (WIDE) { goldPill(ctx, 'ఒకరికి అదృష్టం', exL - 280, ey - 60, { size: 32, scale: ta }); redPill(ctx, 'మరొకరికి రిస్క్', exR + 280, ey - 60, { size: 32, scale: tb }); }
    else { goldPill(ctx, 'ఒకరికి అదృష్టం', exL + 60, ey + 120, { size: 34, scale: ta }); redPill(ctx, 'మరొకరికి రిస్క్', exR - 60, ey + 120, { size: 34, scale: tb }); }
  };

  S.balance = (ctx, t, sc) => {
    const u = t - sc.t0, lv = kw('level', sc.t0 + 1.5);
    title(ctx, 'రెండింటినీ సమానంగా గౌరవించండి', t, sc.t0 + 0.1, { gold: t > lv });
    const bx = CX, by = WIDE ? H * 0.42 : H * 0.35, s = WIDE ? 1 : 0.95;
    const settle = t < lv ? 1 : Math.exp(-(t - lv) * 3);
    const tilt = 0.22 * Math.sin(u * 2.4) * settle;
    const k = appear(t, sc.t0, 0.5);
    ctx.save(); ctx.globalAlpha *= clamp(k); ctx.translate(bx, by); ctx.scale(s, s);
    ctx.fillStyle = '#A9A6B6'; rrect(ctx, -10, 0, 20, 300, 6); ctx.fill(); rrect(ctx, -110, 290, 220, 26, 10); ctx.fill();
    ctx.fillStyle = C.gold; ctx.beginPath(); ctx.moveTo(0, -30); ctx.lineTo(24, 10); ctx.lineTo(-24, 10); ctx.closePath(); ctx.fill();
    ctx.rotate(tilt);
    ctx.fillStyle = C.gold; rrect(ctx, -320, -12, 640, 22, 10); ctx.fill();
    for (const side of [-1, 1]) {
      ctx.save(); ctx.translate(side * 300, 0); ctx.rotate(-tilt);
      ctx.strokeStyle = '#D8D3C6'; ctx.lineWidth = 3; ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(-90, 150); ctx.moveTo(0, 0); ctx.lineTo(90, 150); ctx.stroke();
      ctx.fillStyle = '#E8E3D8'; ctx.beginPath(); ctx.ellipse(0, 150, 105, 26, 0, 0, Math.PI); ctx.fill();
      if (side < 0) clover(ctx, 0, 95, 55); else warn(ctx, 0, 100, 52);
      ctx.restore();
    }
    ctx.restore();
    const dy = Math.sin(tilt) * 300 * s;
    greenPill(ctx, 'అదృష్టం', bx - 300 * s, by - dy + 230 * s, { size: WIDE ? 32 : 38, alpha: clamp(k) });
    redPill(ctx, 'రిస్క్', bx + 300 * s, by + dy + 230 * s, { size: WIDE ? 32 : 38, alpha: clamp(k) });
    if (t > lv) for (let i = 0; i < 6; i++) sparkle(ctx, bx + Math.cos(i * 1.1) * 380 * s, by - 60 + Math.sin(i * 2.1) * 120, 14, since(t, lv, 0.4) * (0.4 + 0.6 * Math.abs(Math.sin(u * 2 + i))));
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
  const KENT = { hair: '#5B3A22', shirt: '#4E8F5A', skin: '#E5B994', glasses: false, sway: 1.7 };
  const nameY = (base, s) => base - 400 * s;

  S.bill = (ctx, t, sc) => {
    title(ctx, 'బెస్ట్ ఎగ్జాంపుల్', t, sc.t0 + 0.1);
    const base = WIDE ? H * 0.86 : H * 0.64, s = WIDE ? 1.45 : 1.5;
    const k = outCubic((t - sc.t0) / 0.6);
    glow(ctx, CX, base - 220 * s, 380, '76,141,240', 0.22 * k);
    student(ctx, CX, base + (1 - k) * 40, s, t, Object.assign({ alpha: k }, BILL));
    const kn = appear(t, kw('name', sc.t0 + 1));
    goldPill(ctx, 'బిల్ గేట్స్', CX, nameY(base, s), { size: WIDE ? 50 : 56, scale: kn });
    pill(ctx, 'Microsoft సహ వ్యవస్థాపకుడు', CX, nameY(base, s) + (WIDE ? 84 : 96), { size: WIDE ? 28 : 34, alpha: since(t, kw('name', sc.t0 + 1) + 0.5, 0.4) });
  };

  function school(ctx, x, y, s, a) {
    if (a <= 0) return;
    ctx.save(); ctx.globalAlpha *= a; ctx.translate(x, y); ctx.scale(s, s);
    ctx.fillStyle = '#D9C7A3'; rrect(ctx, -240, -230, 480, 230, 6); ctx.fill();
    ctx.fillStyle = '#8A3B2B'; ctx.beginPath(); ctx.moveTo(-270, -225); ctx.lineTo(0, -360); ctx.lineTo(270, -225); ctx.closePath(); ctx.fill();
    ctx.fillStyle = '#F2E8D2'; ctx.beginPath(); ctx.arc(0, -270, 34, 0, 7); ctx.fill();
    ctx.strokeStyle = '#3A2A20'; ctx.lineWidth = 4; ctx.beginPath(); ctx.moveTo(0, -270); ctx.lineTo(0, -292); ctx.moveTo(0, -270); ctx.lineTo(14, -262); ctx.stroke();
    ctx.fillStyle = '#4A6E8C';
    for (const wx of [-190, -110, 70, 150]) { rrect(ctx, wx, -190, 50, 60, 4); ctx.fill(); rrect(ctx, wx, -110, 50, 60, 4); ctx.fill(); }
    ctx.fillStyle = '#5A3A26'; rrect(ctx, -38, -120, 76, 120, 6); ctx.fill();
    ctx.fillStyle = '#B9A784'; rrect(ctx, -260, -8, 520, 14, 4); ctx.fill();
    ctx.restore();
  }
  function terminal(ctx, x, y, s, t, t0, a) {
    if (a <= 0) return;
    ctx.save(); ctx.globalAlpha *= a; ctx.translate(x, y); ctx.scale(s, s);
    ctx.fillStyle = '#5A4A3A'; rrect(ctx, -260, -20, 520, 26, 6); ctx.fill(); // desk
    ctx.fillStyle = '#CDBF9E'; rrect(ctx, -200, -90, 400, 70, 12); ctx.fill(); // keyboard base
    ctx.fillStyle = '#9C8F72'; for (let i = 0; i < 4; i++) for (let j = 0; j < 12; j++) { rrect(ctx, -180 + j * 30, -82 + i * 15, 24, 11, 3); ctx.fill(); }
    ctx.fillStyle = '#D8CBAA'; rrect(ctx, -170, -380, 340, 280, 22); ctx.fill(); // monitor
    ctx.fillStyle = '#0B1A10'; rrect(ctx, -140, -352, 280, 205, 14); ctx.fill();
    glow(ctx, 0, -250, 180, '80,255,140', 0.18);
    const lines = ['> HELLO', '> 10 PRINT "HI"', '> RUN', 'HI', '> _'];
    const shown = Math.max(0, (t - t0) * 14);
    let left = shown;
    ctx.save(); ctx.font = '700 22px Inter, monospace'; ctx.fillStyle = '#5BFF8E'; ctx.textBaseline = 'top';
    lines.forEach((ln, i) => { if (left <= 0) return; const n = Math.min(ln.length, Math.floor(left)); ctx.fillText(ln.slice(0, n), -120, -335 + i * 36); left -= ln.length + 3; });
    ctx.restore();
    ctx.restore();
  }

  S.school = (ctx, t, sc) => {
    title(ctx, '1968: కంప్యూటర్ ఉన్న హైస్కూల్', t, sc.t0 + 0.1);
    const ks = outCubic((t - sc.t0) / 0.6), tc = kw('computer', sc.t0 + 1), kc = outCubic((t - tc) / 0.5);
    if (WIDE) {
      school(ctx, W * 0.3, H * 0.8, 1.05, ks);
      pill(ctx, 'హైస్కూల్', W * 0.3, H * 0.8 + 50, { size: 32, alpha: ks });
      terminal(ctx, W * 0.7, H * 0.8 + 6, 1.0, t, tc, kc);
      pill(ctx, 'కంప్యూటర్ టైమ్‌షేరింగ్', W * 0.7, H * 0.8 + 56, { size: 32, alpha: kc });
    } else {
      school(ctx, W * 0.32, H * 0.42, 0.78, ks);
      pill(ctx, 'హైస్కూల్', W * 0.32, H * 0.42 + 46, { size: 36, alpha: ks });
      terminal(ctx, W * 0.66, H * 0.665, 0.85, t, tc, kc);
      pill(ctx, 'కంప్యూటర్ యాక్సెస్', W * 0.66, H * 0.665 + 48, { size: 36, alpha: kc });
    }
    const tr = kw('rare', sc.t1 - 1.6), kr = appear(t, tr, 0.5);
    if (kr > 0) {
      const ry = WIDE ? H * 0.3 : H * 0.26;
      glow(ctx, CX, ry, 300, '245,185,53', 0.4 * clamp(kr));
      goldPill(ctx, 'అరుదైన అదృష్టం', CX, ry, { size: WIDE ? 52 : 50, icon: '🍀', scale: kr });
      for (let i = 0; i < 6; i++) sparkle(ctx, CX + Math.cos(i * 1.05) * 300, ry + Math.sin(i * 1.05) * 70, 14, clamp(kr) * (0.5 + 0.5 * Math.sin((t - tr) * 4 + i)));
    }
  };

  S.few = (ctx, t, sc) => {
    title(ctx, 'చాలా తక్కువ మందికి మాత్రమే!', t, sc.t0 + 0.1);
    const cols = WIDE ? 14 : 8, rows = WIDE ? 4 : 7, gx = WIDE ? 100 : 112, gy = WIDE ? 120 : 112;
    const ox = CX - (cols - 1) * gx / 2, oy = (WIDE ? H * 0.56 : H * 0.47) - (rows - 1) * gy / 2 + 30;
    const tf = kw('few', sc.t0 + 2), kf = since(t, tf, 0.6);
    const lucky = WIDE ? [19, 40] : [12, 37];
    for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) {
      const i = r * cols + c, ka = appear(t, sc.t0 + 0.1 + (c + r) * 0.05, 0.4);
      if (ka <= 0) continue;
      const isL = lucky.includes(i), x = ox + c * gx, y = oy + r * gy;
      if (isL && kf > 0) glow(ctx, x, y - 30, 90, '245,185,53', 0.6 * kf);
      person(ctx, x, y, 1.15 * ka * (isL ? 1 + 0.25 * outBack(kf) : 1), isL && kf > 0 ? C.gold : '#5E5C68', isL ? 1 : 1 - 0.6 * kf);
    }
  };

  S.rise = (ctx, t, sc) => {
    title(ctx, 'ఏ స్థాయికి తీసుకెళ్లిందో... మనందరికీ తెలుసు', t, sc.t0 + 0.1, { size: WIDE ? 68 : 74 });
    const x0 = WIDE ? W * 0.2 : W * 0.1, x1 = WIDE ? W * 0.8 : W * 0.9, y0 = WIDE ? H * 0.28 : H * 0.29, y1 = WIDE ? H * 0.8 : H * 0.64;
    const kp = outCubic((t - sc.t0) / 0.5);
    ctx.save(); ctx.globalAlpha *= kp; rrect(ctx, x0, y0, x1 - x0, y1 - y0, 24); ctx.fillStyle = 'rgba(30,29,37,0.85)'; ctx.fill(); ctx.strokeStyle = 'rgba(255,255,255,0.1)'; ctx.lineWidth = 2; ctx.stroke();
    ctx.strokeStyle = 'rgba(255,255,255,0.06)'; for (let i = 1; i < 5; i++) { const y = y0 + (y1 - y0) * i / 5; ctx.beginPath(); ctx.moveTo(x0 + 30, y); ctx.lineTo(x1 - 30, y); ctx.stroke(); }
    ctx.restore();
    const pts = []; const N = 40;
    for (let i = 0; i <= N; i++) { const k = i / N; pts.push([lerp(x0 + 60, x1 - 90, k), lerp(y1 - 50, y0 + 90, Math.pow(k, 1.8)) + Math.sin(k * 18) * 12 * (1 - k)]); }
    const kd = inOut((t - sc.t0 - 0.4) / 3.2), n = Math.floor(kd * N);
    if (n > 0) {
      ctx.save(); ctx.strokeStyle = C.gold; ctx.lineWidth = 9; ctx.lineCap = 'round'; ctx.lineJoin = 'round'; ctx.shadowColor = 'rgba(245,185,53,0.7)'; ctx.shadowBlur = 20;
      ctx.beginPath(); pts.slice(0, n + 1).forEach(([x, y], i) => (i ? ctx.lineTo(x, y) : ctx.moveTo(x, y))); ctx.stroke(); ctx.restore();
      const [hx, hy] = pts[n]; ctx.fillStyle = C.gold2; ctx.beginPath(); ctx.arc(hx, hy, 12, 0, 7); ctx.fill();
    }
    const ke = appear(t, sc.t0 + 3.6, 0.6);
    if (ke > 0) { const [ex, ey] = pts[N]; glow(ctx, ex, ey, 200, '245,185,53', 0.5 * clamp(ke)); emoji(ctx, '🚀', ex, ey - 10, 90 * ke); }
    emoji(ctx, '💻', x0 + 90, y1 - 120, 70 * appear(t, sc.t0 + 0.4));
  };

  S.friends = (ctx, t, sc) => {
    title(ctx, 'ఇద్దరు స్నేహితులు — సమాన ప్రతిభ', t, sc.t0 + 0.1, { size: WIDE ? 74 : 76 });
    const base = WIDE ? H * 0.88 : H * 0.66, s = WIDE ? 1.25 : 1.05;
    const xb = WIDE ? W * 0.36 : W * 0.29, xk = WIDE ? W * 0.64 : W * 0.71;
    const kb = outCubic((t - sc.t0) / 0.5), tk = kw('kent', sc.t0 + 2.6), kk = outCubic((t - tk + 0.3) / 0.6);
    student(ctx, xb, base, s, t, Object.assign({ alpha: kb }, BILL));
    goldPill(ctx, 'బిల్ గేట్స్', xb, nameY(base, s) + 40, { size: WIDE ? 36 : 40, alpha: kb });
    student(ctx, xk + (1 - kk) * 140, base, s, t, Object.assign({ alpha: kk }, KENT));
    greenPill(ctx, 'కెంట్ ఇవాన్స్', xk, nameY(base, s) + 40, { size: WIDE ? 36 : 40, scale: appear(t, tk, 0.45) });
    const te = kw('equal', sc.t0 + 5), ke = since(t, te, 1.0);
    if (ke > 0) {
      const my = nameY(base, s) - (WIDE ? 70 : 80);
      for (const x of [xb, xk]) {
        const bw = WIDE ? 300 : 260;
        ctx.save(); rrect(ctx, x - bw / 2, my - 16, bw, 32, 16); ctx.fillStyle = 'rgba(255,255,255,0.1)'; ctx.fill();
        rrect(ctx, x - bw / 2, my - 16, bw * 0.92 * inOut(ke), 32, 16); ctx.fillStyle = C.gold; ctx.fill(); ctx.restore();
        txt(ctx, 'ప్రతిభ ⭐', x, my - 46, { size: WIDE ? 30 : 34, alpha: clamp(ke * 2) });
      }
      txt(ctx, '=', CX, nameY(base, s) - (WIDE ? 70 : 80), { size: 90, fam: 'Inter', weight: 800, color: C.gold, alpha: since(t, te + 0.8, 0.4) });
    }
  };

  S.mountain = (ctx, t, sc) => {
    const u = t - sc.t0, k = since(t, sc.t0, 1.0);
    ctx.save(); ctx.globalAlpha *= 0.75 * k; ctx.fillStyle = '#060A14'; ctx.fillRect(0, 0, W, H); ctx.restore();
    const g = ctx.createLinearGradient(0, 0, 0, H); g.addColorStop(0, 'rgba(30,42,70,0.6)'); g.addColorStop(1, 'rgba(8,10,18,0)');
    ctx.save(); ctx.globalAlpha *= k; ctx.fillStyle = g; ctx.fillRect(0, 0, W, H); ctx.restore();
    const mx = WIDE ? W * 0.8 : W * 0.78, my = WIDE ? H * 0.2 : H * 0.24;
    glow(ctx, mx, my, 200, '220,230,255', 0.25 * k);
    ctx.save(); ctx.globalAlpha *= k; ctx.fillStyle = '#E8ECF5'; ctx.beginPath(); ctx.arc(mx, my, 48, 0, 7); ctx.fill(); ctx.fillStyle = '#0A0F1C'; ctx.beginPath(); ctx.arc(mx + 20, my - 10, 44, 0, 7); ctx.fill(); ctx.restore();
    const pan = u * 6;
    const layers = [
      { c: '#1C2538', y: WIDE ? H * 0.72 : H * 0.58, peaks: [[0.0, 0.2], [0.22, 0.42], [0.45, 0.25], [0.7, 0.48], [1.0, 0.22]], sp: 0.4 },
      { c: '#2A3550', y: WIDE ? H * 0.82 : H * 0.66, peaks: [[0.0, 0.15], [0.3, 0.55], [0.55, 0.3], [0.8, 0.42], [1.0, 0.18]], sp: 0.8, snow: 1 },
      { c: '#141A28', y: H, peaks: [[0.0, 0.18], [0.25, 0.3], [0.6, 0.2], [0.85, 0.32], [1.0, 0.2]], sp: 1.4 },
    ];
    layers.forEach((Ly, li) => {
      const hgt = WIDE ? H * 0.5 : H * 0.4;
      const pts = Ly.peaks.map(([px, ph]) => [px * (W + 200) - 100 - pan * Ly.sp, Ly.y - ph * hgt]);
      ctx.save(); ctx.globalAlpha *= k; ctx.fillStyle = Ly.c; ctx.beginPath(); ctx.moveTo(-200, H); pts.forEach(([x, y]) => ctx.lineTo(x, y)); ctx.lineTo(W + 200, H); ctx.closePath(); ctx.fill();
      if (Ly.snow) { // snow cap + a tiny flag on the highest peak
        const [x, y] = pts[1]; ctx.fillStyle = '#DCE3F0'; ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x - 70, y + 60); ctx.lineTo(x - 30, y + 48); ctx.lineTo(x, y + 70); ctx.lineTo(x + 34, y + 46); ctx.lineTo(x + 62, y + 58); ctx.closePath(); ctx.fill();
        ctx.strokeStyle = '#C9CED8'; ctx.lineWidth = 4; ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x, y - 60); ctx.stroke();
        ctx.fillStyle = C.red; ctx.beginPath(); ctx.moveTo(x, y - 60); ctx.lineTo(x + 40 + Math.sin(u * 4) * 4, y - 50); ctx.lineTo(x, y - 40); ctx.closePath(); ctx.fill();
      }
      ctx.restore();
    });
    for (let i = 0; i < 30; i++) { // falling snow
      const x = (hash(i, 7) * W + Math.sin(u + i) * 20), y = ((hash(i, 8) * H + u * (30 + hash(i, 9) * 40)) % H);
      ctx.fillStyle = `rgba(230,236,250,${0.5 * k})`; ctx.beginPath(); ctx.arc(x, y, 2 + hash(i, 6) * 2, 0, 7); ctx.fill();
    }
    title(ctx, 'ఒక ఊహించని ప్రమాదం', t, sc.t0 + 0.6, { grad: ['#E6ECF7', '#AEB8CC'] });
    pill(ctx, 'కెంట్ ఇవాన్స్', CX, WIDE ? 250 : H * 0.235, { size: WIDE ? 30 : 36, alpha: since(t, sc.t0 + 1.4, 0.8), bg: 'rgba(20,26,40,0.9)' });
    const tu = kw('unexpected', sc.t1 - 2.5), ku = since(t, tu, 0.6);
    if (ku > 0) {
      const wy = WIDE ? H * 0.48 : H * 0.42;
      glow(ctx, CX, wy, 260, '239,79,79', 0.3 * ku);
      warn(ctx, CX, wy - 20, 90, { alpha: ku, outline: true });
      redPill(ctx, 'ఊహించని రిస్క్', CX, wy + 120, { size: WIDE ? 40 : 46, alpha: ku });
    }
  };

  S.paths = (ctx, t, sc) => {
    title(ctx, 'రెండు జీవితాలు... రెండు దారులు', t, sc.t0 + 0.1);
    const sy = WIDE ? H * 0.86 : H * 0.66, sx = CX;
    const ey = WIDE ? H * 0.3 : H * 0.3, exL = WIDE ? W * 0.25 : W * 0.2, exR = W - exL;
    const left = [[sx, sy], [sx - 40, sy - 220], [exL + 80, ey + 160], [exL, ey]];
    const right = [[sx, sy], [sx + 40, sy - 220], [exR - 80, ey + 160], [exR, ey]];
    const ts = kw('split', sc.t0 + 3), kp = outCubic((t - sc.t0) / 0.8);
    strokeCubic(ctx, left, 0, kp, { color: '#3A3944', width: 26 });
    strokeCubic(ctx, right, 0, kp, { color: '#3A3944', width: 26, dash: [4, 30] });
    const pl = inOut((t - ts) / 2.6), pr = inOut((t - ts) / 4.0);
    strokeCubic(ctx, left, 0, pl, { color: C.gold, width: 12 });
    strokeCubic(ctx, right, 0, pr * 0.6, { color: '#6B6A75', width: 10, dash: [16, 18] });
    // destinations
    const kl = since(t, ts + 1.6, 0.8);
    glow(ctx, exL, ey, 220, '245,185,53', 0.5 * kl); sparkle(ctx, exL, ey, 60 * kl, kl);
    // the fog on the right
    for (let i = 0; i < 5; i++) glow(ctx, exR + Math.sin(i * 2 + t * 0.3) * 120, ey + 80 + i * 30, 180, '160,165,180', 0.12 * since(t, ts + 1, 1));
    const [lx, ly] = cubicPt(left, pl), [rx, ry] = cubicPt(right, pr * 0.6);
    const fadeR = 1 - 0.75 * clamp((pr * 0.6 - 0.3) / 0.3);
    if (t < ts) { person(ctx, sx - 34, sy - 10, 1.1, C.gold); person(ctx, sx + 34, sy - 10, 1.1, '#8F8D99'); }
    else { person(ctx, lx, ly + 20, 1.1, C.gold); person(ctx, rx, ry + 20, 1.1, '#8F8D99', fadeR); }
    pill(ctx, 'ఇద్దరూ సమాన ప్రతిభావంతులు', sx, sy + (WIDE ? 62 : 72), { size: WIDE ? 30 : 36, alpha: since(t, sc.t0 + 0.3, 0.4) });
    if (WIDE) { goldPill(ctx, 'అదృష్టం', exL - 220, ey + 40, { size: 34, icon: '🍀', scale: appear(t, ts + 0.3) }); redPill(ctx, 'రిస్క్', exR + 200, ey + 40, { size: 34, icon: '⚠️', scale: appear(t, ts + 0.7) }); }
    else { goldPill(ctx, 'అదృష్టం', exL + 40, ey - 80, { size: 38, icon: '🍀', scale: appear(t, ts + 0.3) }); redPill(ctx, 'రిస్క్', exR - 40, ey - 80, { size: 38, icon: '⚠️', scale: appear(t, ts + 0.7) }); }
  };

  // ---------------- 4. conclusion + CTA ----------------
  function pieScene(ctx, t, sc, { head, tp, slices, labels, icon }) {
    title(ctx, head, t, sc.t0 + 0.1, { size: WIDE ? 70 : 70 });
    const px = WIDE ? W * 0.62 : CX, py = WIDE ? H * 0.55 : H * 0.48, r = WIDE ? 200 : 210;
    const kp = since(t, tp + 0.5, 0.9);
    const k = appear(t, sc.t0, 0.5);
    if (WIDE) icon(ctx, W * 0.26, H * 0.75, k);
    else icon(ctx, W * 0.2, H * 0.3, k * 0.6);
    pie(ctx, px, py, r * clamp(k), kp > 0 ? slices.map((s) => ({ v: lerp(s.v0, s.v, inOut(kp)), color: s.color })) : [{ v: 1, color: slices[0].color }], kp, {});
    const k100 = 1 - since(t, tp + 1.4, 0.5);
    if (k100 > 0) {
      txt(ctx, '100%', px, py, { size: 120, fam: 'Inter', weight: 800, color: '#FFFFFF', alpha: k100 * clamp(k) });
      const ks = since(t, tp, 0.35);
      if (ks > 0) { ctx.save(); ctx.globalAlpha *= k100; ctx.strokeStyle = C.red; ctx.lineWidth = 16; ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(px - 170, py + 40); ctx.lineTo(px - 170 + 340 * ks, py - 40); ctx.stroke(); ctx.restore(); }
    }
    labels.forEach((lb, i) => {
      const ka = appear(t, tp + 1.2 + i * 0.4, 0.45);
      const lx = WIDE ? px + (i ? 360 : -360) : px + (i ? 220 : -220), ly = WIDE ? py + (i ? -60 : 60) : py + r + 100;
      lb.fn(ctx, lb.text, lx, ly, { size: WIDE ? 32 : 36, scale: ka });
    });
  }
  S.win = (ctx, t, sc) => pieScene(ctx, t, sc, {
    head: 'విజయం ≠ 100% గొప్పతనం', tp: kw('pct', sc.t0 + 2.6),
    slices: [{ v0: 1, v: 0.72, color: C.gold }, { v0: 0, v: 0.28, color: C.green }],
    labels: [{ text: 'ప్రతిభ + కష్టం', fn: goldPill }, { text: 'అదృష్టం', fn: greenPill }],
    icon: (ctx, x, y, k) => { glow(ctx, x, y - 120, 240, '245,185,53', 0.35 * clamp(k)); trophy(ctx, x, y, 1.1 * k); },
  });
  S.lose = (ctx, t, sc) => pieScene(ctx, t, sc, {
    head: 'ఓటమి ≠ 100% చేతకానితనం', tp: kw('pct2', sc.t0 + 2.2),
    slices: [{ v0: 1, v: 0.7, color: '#6E6C78' }, { v0: 0, v: 0.3, color: C.red }],
    labels: [{ text: 'ప్రయత్నం', fn: pill }, { text: 'రిస్క్', fn: redPill }],
    icon: (ctx, x, y, k) => { trophy(ctx, x, y, 1.1 * k, { grey: true }); },
  });

  S.unknown = (ctx, t, sc) => {
    const u = t - sc.t0;
    title(ctx, 'ఎప్పుడు? ఎవరిని? ఎలా?', t, sc.t0 + 0.1, { gold: true });
    const base = WIDE ? H * 0.8 : H * 0.62, period = 1.6;
    const ph = (u % period) / period, n = Math.floor(u / period);
    const cy = base - 80 - Math.sin(Math.PI * ph) * (WIDE ? 380 : 420);
    coin(ctx, CX, cy, WIDE ? 90 : 95, u * 9, { labels: false });
    const cols = WIDE ? 9 : 6, gx = WIDE ? 150 : 150;
    for (let i = 0; i < cols; i++) {
      const x = CX - (cols - 1) * gx / 2 + i * gx, hit = Math.floor(hash(n, i) * cols) === i || (hash(n + 3, i) > 0.82);
      const c = hit ? (hash(n, i + 9) > 0.5 ? C.gold : C.red) : '#5E5C68';
      person(ctx, x, base + 60, 1.3, c, appear(t, sc.t0 + i * 0.06));
    }
    for (let i = 0; i < 7; i++) {
      const x = CX + Math.cos(i * 0.9 + u * 0.3) * (WIDE ? 560 : 380), y = (WIDE ? H * 0.45 : H * 0.42) + Math.sin(i * 1.7 + u * 0.4) * (WIDE ? 170 : 260);
      txt(ctx, '?', x, y, { size: 64 + (i % 3) * 18, fam: FT.title, weight: 400, color: C.gold2, alpha: 0.35 + 0.35 * Math.sin(u * 2 + i) });
    }
    goldPill(ctx, 'ఎవరూ చెప్పలేరు!', CX, WIDE ? 250 : H * 0.25, { size: WIDE ? 34 : 42, scale: appear(t, sc.t1 - 2.6) });
  };

  S.comment = (ctx, t, sc) => {
    const ct = t;
    goldPill(ctx, 'కామెంట్ చేయండి', CX, WIDE ? 110 : H * 0.16, { size: WIDE ? 44 : 50, icon: '💬', scale: appear(t, sc.t0 + 0.1) });
    const items = [
      ['నాకూ ఇలాగే జరిగింది!', -1, '#7E6BE0'],
      ['సరైన టైమింగ్ వల్లే జాబ్ వచ్చింది!', 1, '#E0566B'],
      ['సూపర్ పాయింట్!', -1, '#2FAE7A'],
      ['అదృష్టం + కష్టం = విజయం', 1, '#E3A12B'],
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
    txt(ctx, 'థాంక్యూ సో మచ్!', 0, 0, { size: WIDE ? 130 : 120, fam: FT.title, weight: 400, grad: ['#FFE9A8', '#EFA21F'] });
    ctx.restore();
    txt(ctx, 'మళ్ళీ కలుద్దాం... 👋', CX, (WIDE ? H * 0.43 : H * 0.4) + (WIDE ? 120 : 130), { size: WIDE ? 50 : 52, color: C.ink, alpha: since(t, t0 + 1.4, 0.6) });
    for (let i = 0; i < 10; i++) sparkle(ctx, CX + Math.cos(i * 0.63) * (WIDE ? 620 : 430), (WIDE ? H * 0.43 : H * 0.4) + Math.sin(i * 1.3) * (WIDE ? 200 : 300), 14, clamp(k) * (0.3 + 0.7 * Math.abs(Math.sin(u * 1.8 + i))));
    if (WIDE) presenter(ctx, W * 0.86, H + 40, 1.05, t, { arm: since(t, t0 + 0.4, 0.4), look: -0.6 });
  };

  globalThis.SCENES_DRAW = S;
})();
