// Every scene of "copying someone's success". A scene draws its content (no background) for film time t;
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

  // ---------------- 1. hook ----------------
  S.rich = (ctx, t, sc) => {
    const u = t - sc.t0, tm = kw('money', sc.t0 + 1.5);
    title(ctx, 'కళ్ళ ముందే భారీ విజయం!', t, sc.t0 + 0.1);
    const x0 = WIDE ? 860 : 170, x1 = WIDE ? 1700 : 910, yb = WIDE ? 830 : H * 0.62, yt = WIDE ? 300 : H * 0.3;
    const V = [0.04, 0.14, 0.1, 0.3, 0.26, 0.5, 0.66, 1.0];
    const pts = V.map((v, i) => [lerp(x0, x1, i / (V.length - 1)), lerp(yb, yt, v)]);
    const ka = since(t, sc.t0, 0.4);
    ctx.save(); ctx.globalAlpha *= ka * 0.5; ctx.strokeStyle = '#4A4857'; ctx.lineWidth = 4;
    ctx.beginPath(); ctx.moveTo(x0 - 30, yt - 40); ctx.lineTo(x0 - 30, yb + 20); ctx.lineTo(x1 + 40, yb + 20); ctx.stroke(); ctx.restore();
    const k = inOut((t - sc.t0 - 0.2) / 2.0);
    const tip = polyline(ctx, pts, k, { color: C.green, width: WIDE ? 12 : 14 });
    if (k > 0) { glow(ctx, tip[0], tip[1], 90, '60,203,127', 0.6); }
    const kp = appear(t, sc.t0 + 2.0, 0.5);
    if (kp > 0) { glow(ctx, tip[0], tip[1] - 60, 200, '245,185,53', 0.4 * clamp(kp)); person(ctx, tip[0], tip[1] - 8, 1.6 * kp, C.gold); trophy(ctx, tip[0], tip[1] - 120, 0.32 * kp); }
    // money rain
    const kr = since(t, tm, 0.4);
    if (kr > 0) { const top = yt - 60, span = yb - top; for (let i = 0; i < 14; i++) {
      const x = lerp(x0, x1, hash(i, 3)), sp = 260 + 160 * hash(i, 7);
      const f = (((t - tm) * sp / span) + hash(i, 5)) % 1, y = top + f * span;
      emoji(ctx, i % 3 ? '💵' : '💰', x, y, (WIDE ? 50 : 60) * (0.8 + 0.4 * hash(i, 9)), kr * 0.9 * Math.min(1, f * 6, (1 - f) * 6));
    } }
    goldPill(ctx, 'పెద్ద మొత్తంలో డబ్బు!', WIDE ? 1280 : CX, WIDE ? 920 : yb + 110, { size: WIDE ? 34 : 42, icon: '💰', scale: appear(t, tm + 0.2) });
    if (WIDE) presenter(ctx, 430, H + 20, 1.35, t, { look: 0.8, mood: 'smile' });
    for (let i = 0; i < 4; i++) sparkle(ctx, tip[0] + Math.cos(i * 1.7 + u) * 120, tip[1] - 90 + Math.sin(i * 2.3 + u) * 60, 12, kp * (0.5 + 0.5 * Math.sin(u * 3 + i)));
  };

  S.copy = (ctx, t, sc) => {
    const tf = kw('follow', sc.t0 + 0.3), tc = kw('copy', sc.t0 + 1.4);
    title(ctx, 'అచ్చుగుద్దినట్లు కాపీ!', t, sc.t0 + 0.1, { gold: true });
    const ox = WIDE ? 360 : CX, oy = WIDE ? 470 : H * 0.31, ps = WIDE ? 2.2 : 2.3;
    const k = appear(t, sc.t0, 0.5);
    glow(ctx, ox, oy + 120, 260, '245,185,53', 0.3 * clamp(k));
    card(ctx, ox, oy, 220, 270, { scale: k * (WIDE ? 1 : 1.05) });
    person(ctx, ox + (WIDE ? 0 : -230), WIDE ? oy + 330 : oy + 90, ps * clamp(k), C.gold);
    if (WIDE) goldPill(ctx, 'వాళ్ళ స్ట్రాటజీ', ox, oy + 390, { size: 30, scale: k });
    const n = 4, cols = WIDE ? [880, 1110, 1340, 1570] : [180, 420, 660, 900], py = WIDE ? 800 : H * 0.66;
    for (let i = 0; i < n; i++) {
      const ke = outCubic((t - tf - i * 0.15) / 0.6); if (ke <= 0) continue;
      const x = cols[i] + (1 - ke) * 420, bob = Math.abs(Math.sin((t - tf) * 7 + i)) * 10 * (1 - since(t, tf + 0.8 + i * 0.15, 0.3));
      person(ctx, x, py - bob, ps * 0.85, '#7B7986', ke);
      // copies fly from the original to each follower
      const p = inOut((t - tc - i * 0.18) / 0.6);
      if (p > 0) {
        const tx = cols[i], ty = py - (WIDE ? 250 : 260);
        const cx = lerp(ox, tx, p), cy = lerp(oy, ty, p) - Math.sin(Math.PI * p) * 120;
        card(ctx, cx, cy, 220, 270, { scale: lerp(1, WIDE ? 0.6 : 0.62, p), rot: (1 - p) * 0.3, stamp: 'COPY', stampK: since(t, tc + i * 0.18 + 0.6, 0.3) });
      }
    }
  };

  S.danger = (ctx, t, sc) => {
    const td = kw('danger', sc.t0 + 1.2), u = t - sc.t0;
    title(ctx, 'అది ఎంత ప్రమాదకరం?', t, sc.t0 + 0.1);
    const k = appear(t, sc.t0, 0.5), kd = appear(t, td, 0.5), pulse = 1 + 0.06 * Math.sin(u * 6) * clamp(kd);
    if (WIDE) {
      presenter(ctx, 470, H + 30, 1.6, t, { look: 0.7, mood: 'think' });
      card(ctx, 1150, 560, 260, 320, { scale: k, rot: -0.12, stamp: 'COPY', stampK: 1 });
      glow(ctx, 1470, 450, 300, '239,79,79', 0.4 * clamp(kd));
      warn(ctx, 1470, 450, 140 * kd * pulse, { rot: Math.sin(u * 2) * 0.05 });
      redPill(ctx, 'ప్రమాదం!', 1320, 800, { size: 44, icon: '⚠️', scale: appear(t, td + 0.3) });
    } else {
      card(ctx, CX - 190, H * 0.42, 260, 320, { scale: k, rot: -0.12, stamp: 'COPY', stampK: 1 });
      glow(ctx, CX + 200, H * 0.4, 300, '239,79,79', 0.4 * clamp(kd));
      warn(ctx, CX + 200, H * 0.4, 130 * kd * pulse, { rot: Math.sin(u * 2) * 0.05 });
      redPill(ctx, 'ప్రమాదం!', CX, H * 0.59, { size: 50, icon: '⚠️', scale: appear(t, td + 0.3) });
    }
    for (let i = 0; i < 6; i++) txt(ctx, '?', (WIDE ? 1300 : CX) + Math.cos(i * 1.1 + u * 0.4) * (WIDE ? 380 : 400), (WIDE ? 500 : H * 0.42) + Math.sin(i * 1.9 + u * 0.5) * (WIDE ? 250 : 300), { size: 60 + (i % 3) * 16, fam: FT.title, weight: 400, color: C.gold2, alpha: clamp(kd) * (0.3 + 0.3 * Math.sin(u * 2 + i)) });
  };

  S.trip = (ctx, t, sc) => {
    const tf = kw('fall', sc.t0 + 3.2);
    title(ctx, 'అతిగా అనుకరిస్తే...', t, sc.t0 + 0.1);
    const g = WIDE ? 700 : H * 0.58;
    const xa = WIDE ? 380 : 150, xb = WIDE ? 1540 : 930;
    const stones = WIDE ? [520, 720, 920, 1120, 1320] : [290, 540, 790], LS = WIDE ? 2 : 1, sw = WIDE ? 120 : 130;
    const k = since(t, sc.t0, 0.4);
    ctx.save(); ctx.globalAlpha *= k;
    // cliffs
    for (const [x0, x1] of [[-20, xa], [xb, W + 20]]) {
      const cg = ctx.createLinearGradient(0, g, 0, H); cg.addColorStop(0, '#3A3946'); cg.addColorStop(1, '#17161D');
      ctx.fillStyle = cg; rrect(ctx, x0, g, x1 - x0, H - g + 40, 18); ctx.fill();
      ctx.fillStyle = '#5A5868'; rrect(ctx, x0, g, x1 - x0, 14, 7); ctx.fill();
    }
    ctx.restore();
    // stones (the leader's lucky stone glows; it breaks under us)
    stones.forEach((x, j) => {
      let dy = 0, rot = 0;
      if (j === LS && t > tf) { const d = t - tf; dy = 0.5 * 2200 * d * d; rot = d * 1.5; }
      if (dy > H) return;
      ctx.save(); ctx.globalAlpha *= k; ctx.translate(x, g + 10 + dy); ctx.rotate(rot);
      if (j === LS) glow(ctx, 0, 0, 90, '245,185,53', 0.35 * (1 - since(t, tf, 0.3)));
      ctx.fillStyle = j === LS ? '#8C7A4E' : '#6A6878'; rrect(ctx, -sw / 2, -14, sw, 30, 12); ctx.fill();
      if (j === LS && t > tf - 0.15) { ctx.strokeStyle = '#2A2830'; ctx.lineWidth = 4; ctx.beginPath(); ctx.moveTo(-10, -14); ctx.lineTo(4, 0); ctx.lineTo(-6, 16); ctx.stroke(); }
      ctx.restore();
    });
    // the leader made it across
    const lx = WIDE ? 1690 : 1010;
    glow(ctx, lx, g - 60, 150, '245,185,53', 0.35 * k);
    person(ctx, lx, g, WIDE ? 1.7 : 1.6, C.gold, k);
    trophy(ctx, lx, g - 120, 0.3 * k);
    for (let j = 0; j < stones.length; j++) { ctx.save(); ctx.globalAlpha *= 0.35 * k; ctx.fillStyle = C.gold2; ctx.beginPath(); ctx.ellipse(stones[j] - 12, g - 4, 7, 4, 0, 0, 7); ctx.ellipse(stones[j] + 12, g - 6, 7, 4, 0, 0, 7); ctx.fill(); ctx.restore(); }
    // we follow stone by stone
    const P = [xa - 80, ...stones.slice(0, LS + 1)];
    const arr = P.map((_, i) => tf - 0.25 - (P.length - 1 - i) * 0.6);
    let x = P[0], y = g;
    if (t >= arr[P.length - 1]) x = P[P.length - 1];
    else for (let i = 1; i < P.length; i++) if (t < arr[i]) { const f = clamp((t - (arr[i] - 0.45)) / 0.45); x = lerp(P[i - 1], P[i], f); y = g - Math.sin(Math.PI * f) * 60; break; }
    let rot = 0;
    if (t > tf) { const d = t - tf - 0.05; if (d > 0) { y = g + 0.5 * 2200 * d * d; rot = d * 4; } }
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); person(ctx, 0, 0, WIDE ? 1.7 : 1.6, '#9A98A6', k); ctx.restore();
    if (t < tf) pill(ctx, 'మనం', x, g + (WIDE ? 70 : 80), { size: WIDE ? 28 : 36, alpha: k });
    const kb = appear(t, tf + 0.15, 0.4);
    if (kb > 0) txt(ctx, 'బోల్తా!', stones[LS], g - (WIDE ? 230 : 260), { size: (WIDE ? 120 : 130) * kb, fam: FT.title, weight: 400, grad: ['#FF9C8C', '#E23B3B'] });
  };

  S.episode = (ctx, t, sc) => {
    const t0 = kw('ep', sc.t0), u = t - t0, k = appear(t, t0, 0.7);
    rays(ctx, CX, CY, t, { alpha: 0.3 * clamp(k) });
    glow(ctx, CX, CY, 520, '245,185,53', 0.25 * clamp(k));
    pill(ctx, 'ఈ రోజు టాపిక్', CX, CY - (WIDE ? 200 : 300), { size: WIDE ? 32 : 40, alpha: since(t, t0 + 0.2, 0.4) });
    const lines = WIDE ? ['విజయాన్ని కాపీ కొట్టడం', 'సురక్షితమేనా?'] : ['విజయాన్ని', 'కాపీ కొట్టడం', 'సురక్షితమేనా?'];
    const size = WIDE ? 112 : 118, lh = size * 1.22;
    ctx.save(); ctx.translate(CX, CY); ctx.scale(k, k);
    lines.forEach((s, i) => txt(ctx, s, 0, (i - (lines.length - 1) / 2) * lh, { size, fam: FT.title, weight: 400, grad: i === lines.length - 1 ? ['#FF9C8C', '#E23B3B'] : ['#FFE9A8', '#EFA21F'] }));
    ctx.restore();
    if (WIDE) { card(ctx, CX - 700, CY, 160, 200, { scale: appear(t, t0 + 0.3), rot: -0.15, stamp: 'COPY', stampK: 1 }); warn(ctx, CX + 700, CY - 10, 75 * appear(t, t0 + 0.45), { rot: Math.sin(u * 1.2) * 0.06 }); }
    for (let i = 0; i < 8; i++) sparkle(ctx, CX + Math.cos(i * 0.8) * (WIDE ? 560 : 420), CY + Math.sin(i * 1.9) * (WIDE ? 250 : 400), 14, clamp(k) * (0.4 + 0.6 * Math.abs(Math.sin(u * 2 + i))));
  };

  // ---------------- 2. where the truth hides ----------------
  S.mix = (ctx, t, sc) => {
    const ks = kw('skill', sc.t0 + 0.8), kl = kw('luck', ks + 1.5), tu = kw('unknown', kl + 1.5), u = t - sc.t0;
    title(ctx, 'విజయంలో ఏది ఎంత?', t, sc.t0 + 0.1);
    const jw = WIDE ? 270 : 290, jh = WIDE ? 450 : 520, jx = CX, jtop = WIDE ? 300 : H * 0.29, jbot = jtop + jh;
    const k = appear(t, sc.t0, 0.5);
    const fs = 0.55 * outCubic((t - ks) / 0.9), fl = 0.35 * outCubic((t - kl) / 0.9);
    const wob = 0.17 * Math.sin((t - tu) * 2.4) * since(t, tu, 0.6);
    const b = clamp(fs + wob, 0, 0.9);
    trophy(ctx, jx, jtop - 30, 0.42 * k);
    ctx.save(); ctx.globalAlpha *= clamp(k);
    rrect(ctx, jx - jw / 2, jtop, jw, jh, 40); ctx.save(); ctx.clip();
    ctx.fillStyle = 'rgba(255,255,255,0.06)'; ctx.fillRect(jx - jw / 2, jtop, jw, jh);
    const ySkill = jbot - b * jh, yLuck = jbot - (fs + fl) * jh;
    const lg = ctx.createLinearGradient(0, yLuck, 0, ySkill); lg.addColorStop(0, '#5FE0A0'); lg.addColorStop(1, '#1E9C5E');
    if (fl > 0) { ctx.fillStyle = lg; ctx.fillRect(jx - jw / 2, yLuck, jw, ySkill - yLuck + 2); }
    const sg = ctx.createLinearGradient(0, ySkill, 0, jbot); sg.addColorStop(0, '#FFD978'); sg.addColorStop(1, '#C98A16');
    if (fs > 0) { ctx.fillStyle = sg; ctx.beginPath(); ctx.moveTo(jx - jw / 2, jbot); for (let x = -jw / 2; x <= jw / 2; x += 10) ctx.lineTo(jx + x, ySkill + Math.sin(x * 0.05 + u * 4) * 8 * clamp(fs * 3)); ctx.lineTo(jx + jw / 2, jbot); ctx.closePath(); ctx.fill(); }
    if (fs > 0.1) emoji(ctx, '💪', jx, (ySkill + jbot) / 2, 70, 0.9);
    if (fl > 0.1) emoji(ctx, '🍀', jx, (yLuck + ySkill) / 2, 66, 0.9);
    ctx.restore();
    ctx.strokeStyle = 'rgba(232,227,216,0.8)'; ctx.lineWidth = 6; rrect(ctx, jx - jw / 2, jtop, jw, jh, 40); ctx.stroke();
    ctx.fillStyle = 'rgba(255,255,255,0.18)'; rrect(ctx, jx - jw / 2 + 22, jtop + 30, 18, jh - 60, 9); ctx.fill();
    ctx.restore();
    const kq = appear(t, tu, 0.5);
    if (kq > 0) { glow(ctx, jx, (jtop + jbot) / 2, 240, '255,255,255', 0.12 * clamp(kq)); txt(ctx, '?', jx, (jtop + jbot) / 2, { size: 260 * kq, fam: FT.title, weight: 400, color: '#FFFFFF', stroke: '#1B1A20', strokeW: 14, alpha: 0.95 }); }
    if (WIDE) {
      goldPill(ctx, 'నైపుణ్యం / కష్టం', jx - 420, jbot - jh * 0.25, { size: 34, icon: '💪', scale: appear(t, ks) });
      greenPill(ctx, 'అదృష్టం / టైమింగ్', jx + 430, jbot - jh * 0.7, { size: 34, icon: '🍀', scale: appear(t, kl) });
      pill(ctx, 'బయటి వాళ్ళకు తెలియదు', jx + 430, jbot - jh * 0.25, { size: 30, icon: '🤷', scale: appear(t, tu + 0.3) });
    } else {
      const off = 1 - since(t, tu, 0.3);
      goldPill(ctx, 'నైపుణ్యం / కష్టం', jx, jbot + 80, { size: 40, icon: '💪', scale: appear(t, ks) * off });
      greenPill(ctx, 'అదృష్టం / టైమింగ్', jx, jbot + 175, { size: 40, icon: '🍀', scale: appear(t, kl) * off });
      pill(ctx, 'బయటి వాళ్ళకు తెలియదు', jx, jbot + 85, { size: 40, icon: '🤷', scale: appear(t, tu + 0.3) });
    }
  };

  S.jackpot = (ctx, t, sc) => {
    const T3 = [kw('luck2', sc.t0 + 0.4), kw('timing', sc.t0 + 0.9), kw('profit', sc.t0 + 1.5)];
    title(ctx, WIDE ? 'అదృష్టం + టైమింగ్ = పెద్ద లాభం' : 'సరైన టైమింగ్!', t, sc.t0 + 0.1, { gold: true });
    const px = CX, py = WIDE ? 500 : H * 0.42, pw = WIDE ? 820 : 920, ph = WIDE ? 280 : 290, gap = WIDE ? 255 : 290, sw = WIDE ? 215 : 250, sh = 210;
    const k = appear(t, sc.t0, 0.5), done = t > T3[2] + 0.2;
    if (done) rays(ctx, px, py, t, { alpha: 0.25 * since(t, T3[2], 0.5) });
    ctx.save(); ctx.globalAlpha *= clamp(k); ctx.translate(px, py); ctx.scale(k, k);
    ctx.fillStyle = '#2A2933'; rrect(ctx, -pw / 2, -ph / 2, pw, ph, 30); ctx.fill();
    ctx.strokeStyle = C.gold; ctx.lineWidth = 8; ctx.stroke();
    const SYM = ['🍀', '⏰', '📈'], POOL = ['🍀', '⏰', '📈', '🎲', '💎', '⭐', '🍒'];
    for (let i = 0; i < 3; i++) {
      const sx = (i - 1) * gap;
      ctx.save(); rrect(ctx, sx - sw / 2, -sh / 2, sw, sh, 18); ctx.fillStyle = '#F7F2E7'; ctx.fill(); ctx.clip();
      if (t < T3[i]) {
        const f = (t * 9 + i * 0.37) % 1, idx = Math.floor(t * 9 + i * 3);
        emoji(ctx, POOL[idx % POOL.length], sx, -sh * 0.55 + f * sh * 1.1, 110, 0.9);
        emoji(ctx, POOL[(idx + 1) % POOL.length], sx, -sh * 0.55 + (f - 1) * sh * 1.1, 110, 0.9);
      } else {
        const kk = outBack(clamp((t - T3[i]) / 0.35));
        emoji(ctx, SYM[i], sx, -sh * 0.3 * (1 - kk) + 6, 120, 1);
      }
      ctx.restore();
      if (t >= T3[i]) { ctx.save(); ctx.globalAlpha *= 0.6 * (1 - since(t, T3[i], 0.5)); ctx.strokeStyle = '#FFFFFF'; ctx.lineWidth = 8; rrect(ctx, sx - sw / 2, -sh / 2, sw, sh, 18); ctx.stroke(); ctx.restore(); }
    }
    ctx.restore();
    const LB = ['అదృష్టం', 'టైమింగ్', 'లాభం'];
    for (let i = 0; i < 3; i++) pill(ctx, LB[i], px + (i - 1) * gap, py + ph / 2 + 50, { size: WIDE ? 28 : 34, scale: appear(t, T3[i] + 0.15) });
    if (done) {
      const kd = since(t, T3[2] + 0.2, 0.5);
      for (let i = 0; i < 14; i++) { const a = i / 14 * Math.PI * 2, r = (WIDE ? 380 : 420) * outCubic(clamp((t - T3[2] - 0.2) / 0.8)); emoji(ctx, i % 2 ? '💰' : '🪙', px + Math.cos(a) * r * 1.3, py + Math.sin(a) * r * 0.75, 48, kd * (1 - since(t, T3[2] + 1.6, 0.6)) + 0.001); }
      goldPill(ctx, 'పెద్ద లాభం!', px, py - ph / 2 - 60, { size: WIDE ? 40 : 46, icon: '💰', scale: appear(t, T3[2] + 0.3) });
    }
  };

  S.output = (ctx, t, sc) => {
    const u = t - sc.t0, tb = kw('behind', sc.t0 + 2.5), to = kw('out', sc.t0 + 0.6);
    title(ctx, 'మనం చూసేది... అవుట్‌పుట్ మాత్రమే', t, sc.t0 + 0.1);
    const wy = WIDE ? H * 0.52 : H * 0.42;
    const sk = outCubic(u / 0.8);
    // podium + trophy above the water
    ctx.save(); ctx.globalAlpha *= sk; ctx.fillStyle = '#E9F6FF';
    ctx.beginPath(); ctx.moveTo(CX - 170, wy + 4); ctx.lineTo(CX - 90, wy - 70); ctx.lineTo(CX + 90, wy - 70); ctx.lineTo(CX + 170, wy + 4); ctx.closePath(); ctx.fill(); ctx.restore();
    glow(ctx, CX, wy - 170, 200, '245,185,53', 0.4 * sk);
    trophy(ctx, CX, wy - 150, 0.75 * appear(t, to - 0.2, 0.5));
    // water
    ctx.save(); ctx.globalAlpha *= 0.8 * sk;
    const wg = ctx.createLinearGradient(0, wy, 0, H); wg.addColorStop(0, '#0F3A5E'); wg.addColorStop(1, '#061626');
    ctx.fillStyle = wg; ctx.beginPath(); ctx.moveTo(0, wy);
    for (let x = 0; x <= W; x += 20) ctx.lineTo(x, wy + Math.sin(x * 0.02 + u * 2) * 5);
    ctx.lineTo(W, H); ctx.lineTo(0, H); ctx.closePath(); ctx.fill(); ctx.restore();
    ctx.save(); ctx.strokeStyle = 'rgba(160,210,255,0.5)'; ctx.lineWidth = 3; ctx.globalAlpha *= sk; ctx.beginPath();
    for (let x = 0; x <= W; x += 20) { const y = wy + Math.sin(x * 0.02 + u * 2) * 5; x ? ctx.lineTo(x, y) : ctx.moveTo(x, y); }
    ctx.stroke(); ctx.restore();
    goldPill(ctx, 'అవుట్‌పుట్ (విజయం)', WIDE ? CX + 420 : CX, WIDE ? wy - 120 : wy - 330, { size: WIDE ? 34 : 42, icon: '🏆', scale: appear(t, to) });
    // what hides under the output
    const kb = since(t, tb, 0.6), dy = WIDE ? 190 : 230;
    const sx = CX + Math.sin(u * 1.1) * (WIDE ? 260 : 220) * (1 - kb), sy = wy + dy;
    ctx.save(); ctx.globalAlpha *= sk * (0.25 + 0.45 * kb);
    const lg = ctx.createRadialGradient(sx, sy, 10, sx, sy, WIDE ? 300 : 320); lg.addColorStop(0, 'rgba(255,240,190,0.55)'); lg.addColorStop(1, 'rgba(255,240,190,0)');
    ctx.fillStyle = lg; ctx.beginPath(); ctx.arc(sx, sy, WIDE ? 300 : 320, 0, 7); ctx.fill(); ctx.restore();
    if (kb <= 0) txt(ctx, '?', CX, wy + dy, { size: 140, fam: FT.title, weight: 400, color: 'rgba(255,255,255,0.18)' });
    const kc = appear(t, tb, 0.5), kt = appear(t, tb + 0.35, 0.5);
    clover(ctx, CX - 150, wy + dy, 90 * kc, { rot: Math.sin(u) * 0.1 });
    clockFace(ctx, CX + 150, wy + dy, 80 * kt, t);
    greenPill(ctx, 'దాగి ఉన్న అదృష్టం', WIDE ? CX + 500 : CX, WIDE ? wy + dy : wy + dy + 190, { size: WIDE ? 34 : 42, icon: '🍀', scale: appear(t, tb + 0.6) });
  };

  S.blind = (ctx, t, sc) => {
    const kb = kw('blind', sc.t0 + 0.2), kr = kw('result', kb + 2.4);
    title(ctx, 'గుడ్డిగా ఫాలో అయితే...', t, sc.t0 + 0.1);
    const x0 = WIDE ? 420 : 150, x1 = WIDE ? 1480 : 860, ya = WIDE ? 420 : H * 0.33, yb = WIDE ? 720 : H * 0.53, s = WIDE ? 1.8 : 1.9;
    const k = since(t, sc.t0, 0.4);
    for (const y of [ya, yb]) { ctx.save(); ctx.globalAlpha *= k; ctx.fillStyle = '#2E2D38'; rrect(ctx, x0 - 60, y + 4, x1 - x0 + 160, 16, 8); ctx.fill(); ctx.restore(); }
    const pa = inOut((t - sc.t0) / 1.6), pb = inOut((t - kb) / Math.max(1.2, kr - kb - 0.2));
    const step = (y, p, col) => { for (let i = 0; i < 12; i++) { const f = i / 11; if (f > p) break; ctx.save(); ctx.globalAlpha *= 0.45 * k; ctx.fillStyle = col; ctx.beginPath(); ctx.ellipse(lerp(x0, x1, f), y - 8 + (i % 2) * 8, 9, 5, 0, 0, 7); ctx.fill(); ctx.restore(); } };
    step(ya, pa, C.gold2); step(yb, pb, '#B9B6C4');
    person(ctx, lerp(x0, x1, pa), ya, s, C.gold, k);
    const bob = Math.abs(Math.sin(t * 7)) * 6 * (pb > 0 && pb < 1 ? 1 : 0);
    blindPerson(ctx, lerp(x0, x1, pb), yb - bob, s, '#9A98A6', k);
    const lx = WIDE ? x0 - 170 : x0 + 10, ly = WIDE ? 0 : -150;
    goldPill(ctx, 'వాళ్ళు', lx, ya + ly + (WIDE ? -40 : 0), { size: WIDE ? 30 : 36, alpha: k });
    pill(ctx, 'మనం', lx, yb + ly + (WIDE ? -40 : 0), { size: WIDE ? 30 : 36, alpha: k });
    const ex = x1 + (WIDE ? 110 : 90);
    const ka = appear(t, sc.t0 + 1.5, 0.5);
    glow(ctx, ex, ya - 70, 120, '245,185,53', 0.4 * clamp(ka));
    trophy(ctx, ex, ya - 30, 0.42 * ka);
    const kx = appear(t, kr, 0.5);
    txt(ctx, '?', ex, yb - 80, { size: 120, fam: FT.title, weight: 400, color: 'rgba(255,255,255,0.15)', alpha: 1 - clamp(kx) });
    cross(ctx, ex, yb - 70, 60 * kx);
    redPill(ctx, 'అదే ఫలితం రాకపోవచ్చు', CX, WIDE ? 870 : yb + 140, { size: WIDE ? 36 : 42, scale: appear(t, kr + 0.3) });
  };

  // ---------------- 3. the hidden risk ----------------
  S.mistake = (ctx, t, sc) => {
    const tr = kw('risk', sc.t0 + 1.8);
    title(ctx, 'పెద్ద తప్పు!', t, sc.t0 + 0.1, { grad: ['#FF9C8C', '#E23B3B'] });
    if (WIDE) presenter(ctx, 400, H + 70, 2.0, t, { look: 0.7, mood: 'think' });
    const cx = WIDE ? 1230 : CX, cy = WIDE ? 560 : H * 0.44, cw = WIDE ? 760 : 900, ch = WIDE ? 440 : 500;
    const k = appear(t, sc.t0, 0.5), sh = shake(t, tr, 14);
    ctx.save(); ctx.globalAlpha *= clamp(k); ctx.translate(cx + sh, cy); ctx.scale(k, k);
    ctx.fillStyle = '#F7F2E7'; ctx.shadowColor = 'rgba(0,0,0,0.5)'; ctx.shadowBlur = 24; rrect(ctx, -cw / 2, -ch / 2, cw, ch, 26); ctx.fill(); ctx.shadowColor = 'transparent';
    ctx.fillStyle = '#2A2933'; rrect(ctx, -cw / 2, -ch / 2, cw, ch * 0.2, 26); ctx.fill(); ctx.fillRect(-cw / 2, -ch / 2 + ch * 0.1, cw, ch * 0.1);
    txt(ctx, 'చెక్‌లిస్ట్ 📋', 0, -ch / 2 + ch * 0.1, { size: WIDE ? 38 : 44, weight: 700, color: '#F4EFE6', shadow: false });
    ctx.restore();
    const rows = [['విజయం చూశాం', sc.t0 + 0.4, true], ['స్ట్రాటజీ కాపీ చేశాం', sc.t0 + 0.9, true], ['రిస్క్ లెక్కించామా?', tr, false]];
    rows.forEach(([s, ti, ok], i) => {
      const ry = cy - ch / 2 + ch * (0.36 + i * 0.22), kk = since(t, ti, 0.35);
      if (kk <= 0) return;
      const rx = cx + sh - cw / 2 + (WIDE ? 70 : 80);
      if (ok) check(ctx, rx, ry, WIDE ? 30 : 34, kk); else cross(ctx, rx, ry, (WIDE ? 34 : 38) * outBack(kk));
      txt(ctx, s, rx + (WIDE ? 60 : 66), ry, { size: WIDE ? 44 : 50, weight: 700, align: 'left', color: ok ? '#2B2A30' : C.red, shadow: false, alpha: kk });
    });
    if (t > tr) glow(ctx, cx, cy + ch * 0.25, 360, '239,79,79', 0.3 * (1 - since(t, tr + 0.6, 1.2)) + 0.1);
  };

  S.cushion = (ctx, t, sc) => {
    const ts = kw('strong', sc.t0 + 0.6), tw = kw('weak', ts + 1.6), tc = kw('cash', ts + 1.4);
    title(ctx, 'రిస్క్ తట్టుకునే శక్తి', t, sc.t0 + 0.1);
    const xs = WIDE ? [W * 0.3, W * 0.7] : [W * 0.27, W * 0.73], base = WIDE ? 760 : H * 0.6, mh = WIDE ? 380 : 430, s = WIDE ? 2.3 : 2.4;
    const k = since(t, sc.t0, 0.4);
    const V = [0.9 * outCubic((t - ts) / 0.9), 0.22 * outCubic((t - tw) / 0.9)];
    const cols = [C.green, C.red], who = ['వాళ్ళు', 'మనం'];
    xs.forEach((x, i) => {
      person(ctx, x - (WIDE ? 90 : 95), base, s, i ? '#9A98A6' : C.gold, k);
      meter(ctx, x + (WIDE ? 70 : 85), base, WIDE ? 90 : 100, mh, V[i], cols[i], k);
      if (V[i] > 0.05) txt(ctx, i ? '🛡️' : '🛡️', x + (WIDE ? 70 : 85), base - mh - 50, { size: (WIDE ? 60 : 66) * (i ? 0.6 : 1), alpha: k });
      (i ? pill : goldPill)(ctx, who[i], x, base + (WIDE ? 60 : 70), { size: WIDE ? 32 : 40, alpha: k });
    });
    const km = appear(t, tc, 0.5);
    for (let j = 0; j < 4; j++) emoji(ctx, '💰', xs[0] - (WIDE ? 200 : 170) + (j % 2) * 50, base - 30 - Math.floor(j / 2) * 52, 56 * km);
    emoji(ctx, '👛', xs[1] - (WIDE ? 190 : 170), base - 26, 44 * km);
    if (t > tw) { const kk = appear(t, tw + 0.6, 0.4); redPill(ctx, 'మనకు ఉండకపోవచ్చు', xs[1], base - mh - (WIDE ? 120 : 130), { size: WIDE ? 30 : 34, scale: kk }); }
    if (t > ts) greenPill(ctx, 'ఎక్కువ శక్తి', xs[0], base - mh - (WIDE ? 120 : 130), { size: WIDE ? 30 : 34, scale: appear(t, ts + 0.6, 0.4) });
  };

  S.crash = (ctx, t, sc) => {
    const td = kw('decide', sc.t0 + 2.2), tl = kw('loss', td + 1.2);
    title(ctx, 'రిస్క్ అంచనా లేకపోతే...', t, sc.t0 + 0.1);
    const x0 = WIDE ? 380 : 130, x1 = WIDE ? 1540 : 950, yb = WIDE ? 830 : H * 0.64, yt = WIDE ? 290 : H * 0.29;
    const P = (a) => a.map(([x, y]) => [lerp(x0, x1, x), lerp(yb, yt, y)]);
    const rise = P([[0, 0.22], [0.1, 0.3], [0.2, 0.27], [0.32, 0.45], [0.44, 0.4], [0.56, 0.62], [0.62, 0.8]]);
    const fall = P([[0.62, 0.8], [0.7, 0.5], [0.77, 0.56], [0.88, 0.14], [1.0, 0.04]]);
    const sh = shake(t, tl + 0.4, 12);
    ctx.save(); ctx.translate(sh, 0);
    const k = since(t, sc.t0, 0.4);
    ctx.save(); ctx.globalAlpha *= 0.5 * k; ctx.strokeStyle = '#4A4857'; ctx.lineWidth = 4;
    ctx.beginPath(); ctx.moveTo(x0 - 30, yt - 40); ctx.lineTo(x0 - 30, yb + 20); ctx.lineTo(x1 + 40, yb + 20); ctx.stroke(); ctx.restore();
    const kr = inOut((t - sc.t0 - 0.2) / Math.max(1, td - sc.t0 - 0.2));
    let tip = polyline(ctx, rise, kr, { color: C.green, width: WIDE ? 12 : 14 });
    const kf = inOut((t - tl) / 0.9);
    if (kf > 0) tip = polyline(ctx, fall, kf, { color: C.red, width: WIDE ? 14 : 16 });
    glow(ctx, tip[0], tip[1], 90, kf > 0 ? '239,79,79' : '60,203,127', 0.6 * k);
    const kd = appear(t, td, 0.4), peak = rise[rise.length - 1];
    if (kd > 0) { ctx.save(); ctx.fillStyle = C.gold; ctx.beginPath(); ctx.arc(peak[0], peak[1], 16 * kd, 0, 7); ctx.fill(); ctx.restore(); goldPill(ctx, 'పెద్ద నిర్ణయం', peak[0] - (WIDE ? 260 : 120), peak[1] - (WIDE ? 50 : 90), { size: WIDE ? 32 : 38, scale: kd }); }
    const pr = kf > 0 ? 0 : 1;
    if (kf <= 0) person(ctx, tip[0], tip[1] - 6, WIDE ? 1.4 : 1.5, '#9A98A6', k);
    else { const d = t - tl; person(ctx, tip[0], tip[1] - 6, WIDE ? 1.4 : 1.5, '#9A98A6', 1 - since(t, tl + 0.7, 0.3)); }
    ctx.restore();
    const kl = appear(t, tl + 0.5, 0.5);
    if (kl > 0) { emoji(ctx, '📉', WIDE ? x1 - 80 : x1 - 90, WIDE ? yt + 60 : yt + 60, 110 * kl); redPill(ctx, 'భారీ నష్టం!', WIDE ? x1 - 330 : CX, WIDE ? yb - 60 : yb + 110, { size: WIDE ? 42 : 46, icon: '⚠️', scale: kl }); }
  };

  S.formula = (ctx, t, sc) => {
    const tf = kw('formula', sc.t0 + 1.4);
    title(ctx, 'అందరికీ ఒకే ఫార్ములా ఉండదు', t, sc.t0 + 0.1);
    const bx = CX, by = WIDE ? 400 : H * 0.33, bw = WIDE ? 860 : 920, bh = WIDE ? 220 : 240;
    const k = appear(t, sc.t0, 0.5);
    ctx.save(); ctx.globalAlpha *= clamp(k); ctx.translate(bx, by); ctx.scale(k, k);
    ctx.fillStyle = '#8A5A2B'; rrect(ctx, -bw / 2 - 16, -bh / 2 - 16, bw + 32, bh + 32, 22); ctx.fill();
    ctx.fillStyle = '#1F3B2E'; rrect(ctx, -bw / 2, -bh / 2, bw, bh, 14); ctx.fill();
    txt(ctx, 'విజయం = ఒకే ఫార్ములా', 0, 4, { size: WIDE ? 68 : 66, fam: FT.round, weight: 400, color: '#F1F5EE', shadow: false });
    ctx.restore();
    const kx = since(t, tf, 0.3);
    if (kx > 0) { ctx.save(); ctx.strokeStyle = C.red; ctx.lineWidth = 14; ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(bx - bw * 0.42, by + 10); ctx.lineTo(bx - bw * 0.42 + bw * 0.84 * kx, by - 10); ctx.stroke(); ctx.restore(); cross(ctx, bx + bw / 2, by - bh / 2, 50 * outBack(kx)); }
    // one key, three different locks
    const ly = WIDE ? 760 : H * 0.6, lx = WIDE ? [CX - 380, CX, CX + 380] : [W * 0.2, CX, W * 0.8], who = ['వాళ్ళు', 'మీరు', 'నేను'];
    lx.forEach((x, i) => { emoji(ctx, '🔒', x, ly, (WIDE ? 110 : 120) * appear(t, sc.t0 + 0.3 + i * 0.12)); pill(ctx, who[i], x, ly + (WIDE ? 95 : 105), { size: WIDE ? 28 : 34, alpha: since(t, sc.t0 + 0.5, 0.4) }); });
    const hop = 0.42, ks = tf - 0.7, kt = (t - ks) / hop;
    if (kt > -0.6) {
      const i = clamp(Math.floor(Math.max(0, kt)), 0, 2), f = clamp(kt - i);
      const from = i === 0 ? [lx[0] - 200, ly - 180] : [lx[i - 1], ly - 120], to = [lx[i], ly - 120];
      const kx2 = kt < 0 ? from[0] : lerp(from[0], to[0], inOut(f)), ky2 = kt < 0 ? from[1] : lerp(from[1], to[1], inOut(f)) - Math.sin(Math.PI * f) * 40;
      emoji(ctx, '🔑', kx2, ky2, WIDE ? 80 : 90, clamp(kt + 0.6));
      for (let j = 0; j < 3; j++) { const kk = since(t, ks + (j + 1) * hop - 0.05, 0.3); if (kk <= 0) continue; if (j === 0) check(ctx, lx[j] + 60, ly - 60, 30, kk); else cross(ctx, lx[j] + 60, ly - 60, 30 * outBack(kk)); }
    }
  };

  S.different = (ctx, t, sc) => {
    const td = kw('diff', sc.t0 + 1.4);
    title(ctx, 'మన పరిస్థితులు వేరు', t, sc.t0 + 0.1);
    const xs = WIDE ? [560, 820, 1100, 1360] : [W * 0.17, W * 0.39, W * 0.61, W * 0.83], base = WIDE ? 820 : H * 0.64, mh = WIDE ? 380 : 470, bw = WIDE ? 150 : 170;
    const V = [0.85, 0.35, 0.6, 0.2], COL = [C.gold, C.blue, C.green, C.red];
    pill(ctx, 'రిస్క్ తీసుకునే సామర్థ్యం', CX, WIDE ? 250 : H * 0.25, { size: WIDE ? 32 : 38, icon: '📊', alpha: since(t, sc.t0 + 0.3, 0.4) });
    xs.forEach((x, i) => {
      const v = lerp(0.45, V[i], outBack(clamp((t - td - i * 0.12) / 0.7)) * (t > td ? 1 : 0)) * outCubic((t - sc.t0) / 0.6);
      const h = mh * v;
      ctx.save(); ctx.fillStyle = COL[i]; ctx.globalAlpha *= 0.9; rrect(ctx, x - bw / 2, base - h, bw, h, 14); ctx.fill(); ctx.restore();
      person(ctx, x, base - h - 4, WIDE ? 1.5 : 1.6, '#E8E3D8', since(t, sc.t0, 0.4));
    });
    if (t > td) goldPill(ctx, 'మీరు ఎక్కడ?', xs[1], base + (WIDE ? 55 : 65), { size: WIDE ? 30 : 36, icon: '👆', scale: appear(t, td + 0.8) });
  };

  // ---------------- 4. conclusion + CTA ----------------
  S.inspire = (ctx, t, sc) => {
    const ti = kw('inspire', sc.t0 + 0.8), tn = kw('nocopy', ti + 1.8), u = t - sc.t0;
    title(ctx, 'స్ఫూర్తి పొందండి... కాపీ కాదు!', t, sc.t0 + 0.1, { gold: true });
    const A = WIDE ? [560, 500] : [CX, H * 0.33], B = WIDE ? [1360, 500] : [CX, H * 0.55];
    const ka = appear(t, sc.t0 + 0.2, 0.5), ki = appear(t, ti, 0.5);
    glow(ctx, A[0], A[1], 280, '255,217,120', (0.25 + 0.3 * clamp(ki)) * clamp(ka) * (1 + 0.1 * Math.sin(u * 4)));
    emoji(ctx, '💡', A[0], A[1], (WIDE ? 200 : 190) * ka);
    check(ctx, A[0] + (WIDE ? 130 : 140), A[1] - (WIDE ? 90 : 90), WIDE ? 46 : 48, since(t, ti, 0.35));
    greenPill(ctx, 'స్ఫూర్తి పొందండి', A[0], A[1] + (WIDE ? 200 : 170), { size: WIDE ? 38 : 42, scale: ki });
    const kb = appear(t, tn - 0.6, 0.5), kn = since(t, tn, 0.35);
    card(ctx, B[0], B[1], WIDE ? 240 : 210, WIDE ? 300 : 250, { scale: kb, rot: 0.08, stamp: 'COPY', stampK: 1 });
    if (kn > 0) cross(ctx, B[0] + (WIDE ? 110 : 110), B[1] - (WIDE ? 120 : 100), (WIDE ? 70 : 64) * outBack(kn));
    redPill(ctx, 'గుడ్డిగా కాపీ చేయకండి', B[0], B[1] + (WIDE ? 200 : 170), { size: WIDE ? 38 : 42, scale: appear(t, tn + 0.1) });
  };

  S.think = (ctx, t, sc) => {
    const tl = kw('logic', sc.t0 + 0.8), tr = kw('risk2', tl + 1.8), u = t - sc.t0;
    title(ctx, 'లాజిక్ ఏంటి? రిస్క్ ఏంటి?', t, sc.t0 + 0.1);
    const cx = CX, cy = WIDE ? 560 : H * 0.44, cw = WIDE ? 360 : 400, ch = WIDE ? 440 : 500;
    const k = appear(t, sc.t0, 0.5);
    const hl = t > tr ? 2 : t > tl ? 0 : -1;
    card(ctx, cx, cy, cw, ch, { scale: k, hl, hlColor: hl === 2 ? C.red : C.green });
    // magnifier
    const rowY = (i) => cy - ch / 2 + ch * (0.33 + i * 0.16);
    const target = t > tr ? [cx + 30, rowY(2)] : t > tl ? [cx - 30, rowY(0)] : [cx + Math.sin(u * 2) * 80, cy];
    const mx = target[0] + Math.sin(u * 1.3) * 10, my = target[1] + Math.cos(u * 1.1) * 8;
    ctx.save(); ctx.globalAlpha *= since(t, sc.t0 + 0.3, 0.4); ctx.strokeStyle = '#E8E3D8'; ctx.lineWidth = 12;
    ctx.beginPath(); ctx.arc(mx, my, 70, 0, 7); ctx.stroke(); ctx.fillStyle = 'rgba(200,230,255,0.15)'; ctx.fill();
    ctx.lineWidth = 20; ctx.strokeStyle = C.gold; ctx.beginPath(); ctx.moveTo(mx + 52, my + 52); ctx.lineTo(mx + 120, my + 120); ctx.stroke(); ctx.restore();
    if (WIDE) {
      greenPill(ctx, 'లాజిక్ ఏంటి?', cx - 470, rowY(0), { size: 38, icon: '🧠', scale: appear(t, tl) });
      redPill(ctx, 'దాగున్న రిస్క్ ఏంటి?', cx + 500, rowY(2), { size: 38, icon: '⚠️', scale: appear(t, tr) });
    } else {
      greenPill(ctx, 'లాజిక్ ఏంటి?', cx, cy - ch / 2 - 70, { size: 42, icon: '🧠', scale: appear(t, tl) });
      redPill(ctx, 'దాగున్న రిస్క్ ఏంటి?', cx, cy + ch / 2 + 70, { size: 42, icon: '⚠️', scale: appear(t, tr) });
    }
  };

  S.ownpath = (ctx, t, sc) => {
    const to = kw('own', sc.t0 + 1.0), u = t - sc.t0;
    title(ctx, 'మీ సొంత దారిని ఎంచుకోండి', t, sc.t0 + 0.1, { gold: true });
    const mx0 = WIDE ? 300 : 70, mx1 = WIDE ? 1620 : W - 70, my0 = WIDE ? 225 : H * 0.25, my1 = WIDE ? 900 : H * 0.68;
    const k = since(t, sc.t0, 0.5);
    ctx.save(); ctx.globalAlpha *= 0.95 * k;
    ctx.fillStyle = '#E9DFC6'; rrect(ctx, mx0, my0, mx1 - mx0, my1 - my0, 26); ctx.fill();
    ctx.save(); rrect(ctx, mx0, my0, mx1 - mx0, my1 - my0, 26); ctx.clip();
    ctx.strokeStyle = 'rgba(120,100,70,0.15)'; ctx.lineWidth = 2;
    for (let x = mx0; x < mx1; x += 60) { ctx.beginPath(); ctx.moveTo(x, my0); ctx.lineTo(x, my1); ctx.stroke(); }
    for (let y = my0; y < my1; y += 60) { ctx.beginPath(); ctx.moveTo(mx0, y); ctx.lineTo(mx1, y); ctx.stroke(); }
    ctx.fillStyle = 'rgba(110,170,210,0.45)'; ctx.beginPath(); ctx.ellipse(lerp(mx0, mx1, 0.78), lerp(my0, my1, 0.62), 120, 60, 0.3, 0, 7); ctx.fill();
    ctx.fillStyle = 'rgba(90,160,100,0.45)'; ctx.beginPath(); ctx.ellipse(lerp(mx0, mx1, 0.2), lerp(my0, my1, 0.55), 100, 70, -0.2, 0, 7); ctx.fill();
    ctx.restore(); ctx.restore();
    const sx = (mx0 + mx1) / 2, sy = my1 - 70;
    const D = [0.12, 0.37, 0.63, 0.88].map((f) => [lerp(mx0, mx1, f), my0 + 110]);
    const OWN = 2;
    D.forEach(([dx, dy], i) => {
      const p = [[sx, sy], [sx + (i - 1.5) * 60, sy - 160], [dx, dy + 220], [dx, dy]];
      strokeCubic(ctx, p, 0, outCubic((t - sc.t0 - 0.2 - i * 0.1) / 0.8), { color: 'rgba(90,80,70,0.55)', width: 8, dash: [14, 14] });
      if (i === OWN) {
        const po = inOut((t - to) / 1.6);
        strokeCubic(ctx, p, 0, po, { color: C.gold, width: 14 });
        if (po > 0) { const [px, py] = cubicPt(p, po); person(ctx, px, py + 10, 1.3, '#C77A0A'); }
      }
      pin(ctx, dx, dy, 0.32 * appear(t, sc.t0 + 0.5 + i * 0.1), { color: i === OWN && t > to + 1.4 ? C.gold : '#8D8577' });
    });
    ctx.save(); ctx.globalAlpha *= k; ctx.fillStyle = '#2B2A30'; ctx.beginPath(); ctx.arc(sx, sy, 16, 0, 7); ctx.fill(); ctx.restore();
    if (t < to) person(ctx, sx, sy - 10, 1.3, '#C77A0A', k);
    goldPill(ctx, 'మీ దారి', D[OWN][0] + (WIDE ? 150 : 0), D[OWN][1] + (WIDE ? 30 : 330), { size: WIDE ? 34 : 38, icon: '⭐', scale: appear(t, to + 1.4) });
    if (t > to + 1.4) for (let i = 0; i < 5; i++) sparkle(ctx, D[OWN][0] + Math.cos(i * 1.3 + u) * 80, D[OWN][1] - 60 + Math.sin(i * 2.1 + u) * 40, 12, 0.4 + 0.6 * Math.abs(Math.sin(u * 2 + i)));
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
      ['నేనూ కాపీ చేసి నష్టపోయా!', -1, '#7E6BE0'],
      ['రిస్క్ ముందే చూడాలి!', 1, '#E0566B'],
      ['సూపర్ పాయింట్!', -1, '#2FAE7A'],
      ['స్ఫూర్తి ✓  గుడ్డి కాపీ ✗', 1, '#E3A12B'],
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
