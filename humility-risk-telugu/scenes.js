// Every scene of "recognise luck, respect risk". A scene draws its content (no background) for film time t;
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
  // a person whose head can swell (ego) and who can wear a crown
  function bigHead(ctx, x, y, s, hk, color, { crown = 0, alpha = 1 } = {}) {
    if (alpha <= 0) return;
    ctx.save(); ctx.globalAlpha *= alpha; ctx.fillStyle = color;
    rrect(ctx, x - 20 * s, y - 34 * s, 40 * s, 34 * s, 14 * s); ctx.fill();
    const r = 15 * s * hk;
    ctx.beginPath(); ctx.arc(x, y - 36 * s - r, r, 0, 7); ctx.fill();
    ctx.restore();

    { // smug face: closed proud eyes, smirk, rosy cheeks
      const hx = x, hy = y - 36 * s - r, e = r * 0.36;
      ctx.save(); ctx.globalAlpha *= alpha; ctx.strokeStyle = '#3A2606'; ctx.lineCap = 'round'; ctx.lineWidth = Math.max(3, r * 0.07);
      for (const d of [-1, 1]) { ctx.beginPath(); ctx.arc(hx + d * e, hy - r * 0.08, r * 0.15, Math.PI * 1.1, Math.PI * 1.9); ctx.stroke(); }
      ctx.beginPath(); ctx.moveTo(hx - r * 0.3, hy + r * 0.32); ctx.quadraticCurveTo(hx + r * 0.05, hy + r * 0.52, hx + r * 0.36, hy + r * 0.22); ctx.stroke();
      ctx.fillStyle = 'rgba(239,110,90,0.35)'; for (const d of [-1, 1]) { ctx.beginPath(); ctx.arc(hx + d * r * 0.55, hy + r * 0.2, r * 0.13, 0, 7); ctx.fill(); }
      ctx.restore();
    }
    if (crown > 0) emoji(ctx, '👑', x, y - 36 * s - 2 * r - 10 * s * crown, 30 * s * crown * Math.min(1.6, hk * 0.8), alpha);
    return y - 36 * s - 2 * r;
  }
  function thought(ctx, x, y, s, { size = 36, alpha = 1, scale = 1, color = '#1B1A20' } = {}) {
    if (alpha <= 0 || scale <= 0) return;
    const w = measure(ctx, s, size, FT.body, 700) + size * 1.6, h = size * 2.1;
    ctx.save(); ctx.globalAlpha *= alpha; ctx.translate(x, y); ctx.scale(scale, scale);
    ctx.shadowColor = 'rgba(0,0,0,0.45)'; ctx.shadowBlur = 16; ctx.shadowOffsetY = 6; ctx.fillStyle = '#FFFFFF';
    rrect(ctx, -w / 2, -h / 2, w, h, h / 2); ctx.fill();
    ctx.beginPath(); ctx.arc(-w * 0.2, h / 2 + 16, 12, 0, 7); ctx.fill(); ctx.beginPath(); ctx.arc(-w * 0.26, h / 2 + 40, 7, 0, 7); ctx.fill();
    ctx.shadowColor = 'transparent';
    txt(ctx, s, 0, 2, { size, weight: 700, color, shadow: false });
    ctx.restore();
  }
  function arrowUD(ctx, x, y, s, up, color, alpha = 1) {
    if (alpha <= 0 || s <= 0) return;
    ctx.save(); ctx.globalAlpha *= alpha; ctx.translate(x, y); ctx.scale(s, up ? s : -s); ctx.fillStyle = color;
    ctx.beginPath(); ctx.moveTo(0, -60); ctx.lineTo(44, -10); ctx.lineTo(16, -10); ctx.lineTo(16, 50); ctx.lineTo(-16, 50); ctx.lineTo(-16, -10); ctx.lineTo(-44, -10); ctx.closePath(); ctx.fill();
    ctx.restore();
  }

  // ---------------- 1. introduction ----------------
  S.win = (ctx, t, sc) => {
    const u = t - sc.t0, k = appear(t, sc.t0 + 0.1, 0.6);
    title(ctx, 'పెద్ద విజయం... పెద్ద లాభం!', t, sc.t0 + 0.1, { gold: true });
    const tx = WIDE ? 1180 : CX, ty = WIDE ? 640 : H * 0.5;
    rays(ctx, tx, ty - 120, t, { alpha: 0.22 * clamp(k) });
    glow(ctx, tx, ty - 120, 320, '245,185,53', 0.4 * clamp(k));
    trophy(ctx, tx, ty, 1.25 * k);
    for (let i = 0; i < 16; i++) { // confetti
      const f = ((u * (0.35 + 0.2 * hash(i, 1))) + hash(i, 2)) % 1, x = tx + (hash(i, 3) - 0.5) * (WIDE ? 900 : 860), y = (WIDE ? 230 : H * 0.24) + f * (WIDE ? 600 : 700);
      ctx.save(); ctx.globalAlpha *= clamp(k) * Math.min(1, (1 - f) * 4); ctx.translate(x, y); ctx.rotate(u * 3 + i); ctx.fillStyle = [C.gold, C.green, C.red, C.blue][i % 4]; ctx.fillRect(-8, -4, 16, 8); ctx.restore();
    }
    goldPill(ctx, 'లాభం', tx + (WIDE ? 300 : 260), ty - (WIDE ? 260 : 300), { size: WIDE ? 34 : 40, icon: '💰', scale: appear(t, sc.t0 + 0.9) });
    if (WIDE) presenter(ctx, 470, H + 20, 1.35, t, { look: 0.8, mood: 'smile' });
  };

  S.ego = (ctx, t, sc) => {
    const tm = kw('me', sc.t0 + 0.8), tn = kw('natural', tm + 1.8), u = t - sc.t0;
    title(ctx, '"ఇదంతా నా ప్రతిభే!"', t, sc.t0 + 0.1);
    const px = WIDE ? CX - 120 : CX, base = WIDE ? 860 : H * 0.66, s = WIDE ? 4.2 : 4.6;
    const hk = 1 + 0.55 * outBack(clamp((t - tm) / 0.8)) + 0.03 * Math.sin(u * 3);
    glow(ctx, px, base - 200, 300, '245,185,53', 0.35 * since(t, tm, 0.5));
    const top = bigHead(ctx, px, base, s, hk, C.gold, { crown: appear(t, tm + 0.4, 0.5), alpha: since(t, sc.t0, 0.4) });
    thought(ctx, WIDE ? px + 470 : CX, WIDE ? top + 40 : top - 140, 'నా ప్రతిభ వల్లే!', { size: WIDE ? 44 : 50, scale: appear(t, tm) });
    for (let i = 0; i < 5; i++) sparkle(ctx, px + Math.cos(i * 1.4 + u) * 190, top + 70 + Math.sin(i * 2 + u) * 60, 14, since(t, tm, 0.5) * (0.4 + 0.6 * Math.abs(Math.sin(u * 2 + i))));
    pill(ctx, 'ఇలా అనుకోవడం సహజం', WIDE ? px + 470 : CX, WIDE ? base - 120 : base + 90, { size: WIDE ? 32 : 38, icon: '🙂', scale: appear(t, tn) });
  };

  S.fail = (ctx, t, sc) => {
    const tl = kw('loss', sc.t0 + 1.0);
    title(ctx, 'నష్టం... వైఫల్యం', t, sc.t0 + 0.1);
    const x0 = WIDE ? 420 : 150, x1 = WIDE ? 1500 : 930, yb = WIDE ? 830 : H * 0.62, yt = WIDE ? 300 : H * 0.3;
    const V = [0.9, 0.82, 0.86, 0.6, 0.66, 0.35, 0.12];
    const pts = V.map((v, i) => [lerp(x0, x1, i / (V.length - 1)), lerp(yb, yt, v)]);
    ctx.save(); ctx.globalAlpha *= 0.5 * since(t, sc.t0, 0.4); ctx.strokeStyle = '#4A4857'; ctx.lineWidth = 4;
    ctx.beginPath(); ctx.moveTo(x0 - 30, yt - 40); ctx.lineTo(x0 - 30, yb + 20); ctx.lineTo(x1 + 40, yb + 20); ctx.stroke(); ctx.restore();
    const tip = polyline(ctx, pts, inOut((t - sc.t0 - 0.2) / 2.2), { color: C.red, width: WIDE ? 12 : 14 });
    glow(ctx, tip[0], tip[1], 90, '239,79,79', 0.6 * since(t, sc.t0, 0.4));
    const kt = appear(t, tl, 0.5);
    trophy(ctx, WIDE ? x1 - 120 : x1 - 150, WIDE ? yt + 160 : yt + 150, 0.55 * kt, { grey: true });
    if (kt > 0) cross(ctx, WIDE ? x1 - 50 : x1 - 80, WIDE ? yt + 50 : yt + 40, 34 * kt);
    person(ctx, WIDE ? x0 + 120 : x0 + 90, yb, WIDE ? 1.8 : 1.9, '#8F8D99', since(t, sc.t0 + 0.4, 0.4));
  };

  S.blame = (ctx, t, sc) => {
    const ta = kw('them', sc.t0 + 0.4), tb = kw('bself', ta + 2.0), u = t - sc.t0;
    title(ctx, 'నిందలు...', t, sc.t0 + 0.1, { grad: ['#FF9C8C', '#E23B3B'] });
    const us = WIDE ? [700, 820] : [CX - 220, H * 0.56], them = WIDE ? [1300, 820] : [CX + 240, H * 0.56], s = WIDE ? 3 : 3.2;
    const k = since(t, sc.t0, 0.4), toSelf = since(t, tb, 0.35);
    person(ctx, us[0], us[1], s, '#9A98A6', k);
    person(ctx, them[0], them[1], s, '#6E6C78', k);
    pill(ctx, 'మనం', us[0], us[1] + (WIDE ? 50 : 60), { size: WIDE ? 28 : 34, alpha: k });
    pill(ctx, 'ఇతరులు', them[0], them[1] + (WIDE ? 50 : 60), { size: WIDE ? 28 : 34, alpha: k });
    const ka = appear(t, ta, 0.4);
    const hx = lerp(us[0] + (WIDE ? 170 : 130), us[0] + (WIDE ? 120 : 110), toSelf), hy = us[1] - (WIDE ? 200 : 210);
    if (toSelf < 0.5) emoji(ctx, '👉', hx + Math.sin(u * 10) * 6, hy, (WIDE ? 110 : 110) * ka, 1 - toSelf * 2);
    else emoji(ctx, '👈', hx, hy, 110, (toSelf - 0.5) * 2);
    if (t > ta) { glow(ctx, them[0], them[1] - 100, 160, '239,79,79', 0.4 * (1 - toSelf)); redPill(ctx, 'అంతా వాళ్ళ తప్పు!', them[0], them[1] - (WIDE ? 280 : 300), { size: WIDE ? 34 : 38, scale: ka, alpha: 1 - 0.6 * toSelf }); }
    if (t > tb) {
      const kc = appear(t, tb, 0.5);
      cloud(ctx, us[0], us[1] - (WIDE ? 330 : 360), 0.9 * kc);
      rain(ctx, us[0], us[1] - (WIDE ? 300 : 330), 180, 160, t, { alpha: clamp(kc) });
      redPill(ctx, 'నా చేతకానితనమే...', us[0], us[1] - (WIDE ? 460 : 500), { size: WIDE ? 34 : 38, scale: appear(t, tb + 0.3) });
    }
  };

  S.episode = (ctx, t, sc) => {
    const tl = kw('eluck', sc.t0 + 0.8), tr = kw('erisk', tl + 1.4), u = t - sc.t0;
    const k = since(t, sc.t0, 0.5);
    rays(ctx, CX, CY, t, { alpha: 0.26 * k });
    pill(ctx, 'ఈ రోజు టాపిక్', CX, WIDE ? 200 : H * 0.24, { size: WIDE ? 32 : 40, alpha: since(t, sc.t0 + 0.2, 0.4) });
    const rows = WIDE ? [[['విజయంలో అదృష్టాన్ని గుర్తించడం'], tl, ['#B8FFD5', '#3CCB7F'], 'clover'], [['వైఫల్యంలో రిస్క్‌ను గౌరవించడం'], tr, ['#FF9C8C', '#E23B3B'], 'warn']]
      : [[['విజయంలో', 'అదృష్టాన్ని గుర్తించడం'], tl, ['#B8FFD5', '#3CCB7F'], 'clover'], [['వైఫల్యంలో', 'రిస్క్‌ను గౌరవించడం'], tr, ['#FF9C8C', '#E23B3B'], 'warn']];
    rows.forEach(([lines, ti, grad, icon], i) => {
      const kk = appear(t, ti, 0.6); if (kk <= 0) return;
      const y = WIDE ? CY - 70 + i * 190 : H * (0.36 + i * 0.2);
      if (icon === 'clover') clover(ctx, WIDE ? 210 : CX, WIDE ? y : y - 140, (WIDE ? 60 : 56) * kk, { rot: Math.sin(u) * 0.1 }); else warn(ctx, WIDE ? 210 : CX, WIDE ? y : y - 140, (WIDE ? 58 : 54) * kk);
      ctx.save(); ctx.translate(WIDE ? CX + 60 : CX, y); ctx.scale(kk, kk);
      lines.forEach((s, j) => txt(ctx, s, 0, (j - (lines.length - 1) / 2) * 100, { size: WIDE ? 88 : 84, fam: FT.title, weight: 400, grad }));
      ctx.restore();
    });
    for (let i = 0; i < 8; i++) sparkle(ctx, CX + Math.cos(i * 0.8) * (WIDE ? 760 : 430), CY + Math.sin(i * 1.9) * (WIDE ? 300 : 480), 14, k * (0.4 + 0.6 * Math.abs(Math.sin(u * 2 + i))));
  };

  // ---------------- 2. luck in success ----------------
  S.accept = (ctx, t, sc) => {
    const te = kw('effort', sc.t0 + 0.6), tl = kw('luck', te + 1.6), ta = kw('accept', tl + 1.6);
    title(ctx, 'విజయంలో ఏమేం ఉన్నాయి?', t, sc.t0 + 0.1);
    const px = WIDE ? CX - 40 : CX, py = WIDE ? 560 : H * 0.44, r = WIDE ? 230 : 250;
    const k = appear(t, sc.t0, 0.5), ke = inOut((t - te) / 0.8), kl = inOut((t - tl) / 0.8);
    const luck = 0.25 * kl, skill = 1 - luck;
    pie(ctx, px, py, r * clamp(k), [{ v: skill * 0.6, color: C.gold }, { v: skill * 0.4, color: C.blue }, { v: luck, color: C.green, off: 26 * kl }]);
    if (ke > 0) {
      if (WIDE) { goldPill(ctx, 'మన కష్టం', px - 450, py - 80, { size: 34, icon: '💪', scale: ke }); pill(ctx, 'తెలివితేటలు', px - 450, py + 40, { size: 34, icon: '🧠', scale: ke, bg: C.blue, fg: '#FFFFFF' }); }
      else { goldPill(ctx, 'మన కష్టం', CX - 200, py + r + 80, { size: 38, icon: '💪', scale: ke }); pill(ctx, 'తెలివితేటలు', CX + 200, py + r + 80, { size: 38, icon: '🧠', scale: ke, bg: C.blue, fg: '#FFFFFF' }); }
    }
    greenPill(ctx, 'అదృష్టం / సరైన పరిస్థితులు', WIDE ? px + 520 : CX, WIDE ? py - 150 : py - r - 90, { size: WIDE ? 34 : 38, icon: '🍀', scale: appear(t, tl + 0.2) });
    const kc = since(t, ta, 0.35);
    if (kc > 0) { check(ctx, px + r * 0.55, py - r * 0.7, WIDE ? 48 : 52, kc); goldPill(ctx, 'అంగీకరిస్తే...', WIDE ? px + 520 : CX, WIDE ? py + 120 : py + r + 180, { size: WIDE ? 36 : 40, scale: appear(t, ta + 0.2) }); }
  };

  S.humble = (ctx, t, sc) => {
    const te = kw('ego', sc.t0 + 0.6), tg = kw('grow', te + 1.6), u = t - sc.t0;
    title(ctx, 'అహంకారం తగ్గుతుంది... వినయం పెరుగుతుంది', t, sc.t0 + 0.1, { size: WIDE ? 70 : 74 });
    const A = WIDE ? [620, 560] : [CX, H * 0.37], B = WIDE ? [1300, 600] : [CX, H * 0.6];
    // the balloon of ego deflates
    const kd = outCubic(clamp((t - te) / 1.0)), br = lerp(WIDE ? 150 : 140, WIDE ? 62 : 60, kd), wob = Math.sin(u * 14) * 6 * (kd > 0 && kd < 1 ? 1 : 0);
    const ka = appear(t, sc.t0, 0.5);
    ctx.save(); ctx.globalAlpha *= clamp(ka);
    ctx.strokeStyle = '#B8B3A6'; ctx.lineWidth = 3; ctx.beginPath(); ctx.moveTo(A[0], A[1] + br); ctx.quadraticCurveTo(A[0] + 20, A[1] + br + 80, A[0] - 6, A[1] + br + 160); ctx.stroke();
    const g = ctx.createRadialGradient(A[0] - br * 0.3, A[1] - br * 0.35, br * 0.1, A[0], A[1], br); g.addColorStop(0, '#FF9C8C'); g.addColorStop(1, '#B8302E');
    ctx.fillStyle = g; ctx.beginPath(); ctx.ellipse(A[0] + wob, A[1], br * 0.92, br, 0, 0, 7); ctx.fill();
    ctx.fillStyle = '#B8302E'; ctx.beginPath(); ctx.moveTo(A[0] - 10, A[1] + br + 12); ctx.lineTo(A[0] + 10, A[1] + br + 12); ctx.lineTo(A[0], A[1] + br - 2); ctx.fill();
    ctx.restore();
    txt(ctx, 'అహంకారం', A[0] + wob, A[1], { size: lerp(WIDE ? 44 : 44, 22, kd), weight: 700, color: '#FFF1E8', alpha: clamp(ka) });
    arrowUD(ctx, A[0] + (WIDE ? 230 : 230), A[1], 0.9 * appear(t, te + 0.3), false, C.red);
    // humility grows like a plant
    const kg = outCubic(clamp((t - tg) / 1.2)), kp = appear(t, sc.t0 + 0.3, 0.5);
    ctx.save(); ctx.globalAlpha *= clamp(kp);
    ctx.fillStyle = '#A0673A'; ctx.beginPath(); ctx.moveTo(B[0] - 80, B[1]); ctx.lineTo(B[0] + 80, B[1]); ctx.lineTo(B[0] + 60, B[1] + 110); ctx.lineTo(B[0] - 60, B[1] + 110); ctx.closePath(); ctx.fill();
    ctx.fillStyle = '#7E4F2A'; rrect(ctx, B[0] - 92, B[1] - 14, 184, 26, 10); ctx.fill();
    const sh = (WIDE ? 230 : 200) * kg;
    ctx.strokeStyle = '#2FAE6A'; ctx.lineWidth = 12; ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(B[0], B[1] - 10); ctx.quadraticCurveTo(B[0] + 16 * Math.sin(u), B[1] - sh * 0.5, B[0], B[1] - 10 - sh); ctx.stroke();
    ctx.fillStyle = '#3CCB7F';
    for (let i = 0; i < 4; i++) { const f = 0.3 + i * 0.2; if (kg < f) continue; const ly = B[1] - 10 - sh * f, sd = i % 2 ? 1 : -1, lk = clamp((kg - f) / 0.2); ctx.beginPath(); ctx.ellipse(B[0] + sd * 38 * lk, ly, 40 * lk, 18 * lk, sd * -0.5, 0, 7); ctx.fill(); }
    ctx.restore();
    if (kg > 0.95) sparkle(ctx, B[0], B[1] - 10 - sh, 24, 0.8 + 0.2 * Math.sin(u * 4));
    greenPill(ctx, 'వినయం', B[0], B[1] + (WIDE ? 165 : 160), { size: WIDE ? 38 : 42, icon: '🙏', scale: appear(t, tg + 0.2) });
    arrowUD(ctx, B[0] + (WIDE ? 230 : 230), B[1] - 60, 0.9 * appear(t, tg + 0.5), true, C.green);
  };

  S.empathy = (ctx, t, sc) => {
    const tu = kw('understand', sc.t0 + 1.4), u = t - sc.t0;
    title(ctx, 'ఇతరులను అర్థం చేసుకునే తత్వం', t, sc.t0 + 0.1);
    const y = WIDE ? 820 : H * 0.6, d = WIDE ? 300 : 250, s = WIDE ? 3.2 : 3.4, k = since(t, sc.t0, 0.4);
    person(ctx, CX - d, y, s, C.gold, k);
    person(ctx, CX + d, y, s, C.blue, k);
    const kh = appear(t, tu, 0.6), beat = 1 + 0.08 * Math.max(0, Math.sin(u * 7)) * clamp(kh);
    glow(ctx, CX, y - 130, 240, '255,120,150', 0.4 * clamp(kh));
    emoji(ctx, '❤️', CX, y - 130, 130 * kh * beat);
    bubble(ctx, CX - d - 20, y - (WIDE ? 430 : 470), 'నీ పరిస్థితి ఏంటి?', { side: 1, avatar: C.gold, scale: appear(t, sc.t0 + 0.5), size: WIDE ? 30 : 32 });
    bubble(ctx, CX + d + 20, y - (WIDE ? 310 : 340), 'అర్థం చేసుకున్నందుకు థాంక్స్!', { side: -1, avatar: C.blue, scale: appear(t, tu + 0.5), size: WIDE ? 30 : 32 });
    greenPill(ctx, 'అర్థం చేసుకునే తత్వం', CX, y + (WIDE ? 70 : 90), { size: WIDE ? 34 : 40, icon: '🤝', scale: appear(t, tu + 0.3) });
  };

  S.tailwind = (ctx, t, sc) => {
    const ta = kw('all', sc.t0 + 1.5), u = t - sc.t0;
    title(ctx, 'అందరికీ ఒకేలా కలిసి రాదు', t, sc.t0 + 0.1);
    const lanes = WIDE ? [370, 560, 750] : [H * 0.33, H * 0.45, H * 0.57], x0 = WIDE ? 380 : 130, x1 = WIDE ? 1560 : 950;
    const k = since(t, sc.t0, 0.4);
    lanes.forEach((y, i) => {
      ctx.save(); ctx.globalAlpha *= k; ctx.fillStyle = '#2E2D38'; rrect(ctx, x0 - 40, y + 4, x1 - x0 + 80, 16, 8); ctx.fill(); ctx.restore();
      const lucky = i === 0, sp = lucky ? 0.85 : 0.3 + 0.1 * i;
      const p = clamp((u - 0.3) * sp / 4.0), x = lerp(x0, x1, lucky ? inOut(Math.min(1, (u - 0.3) / 3.4)) : p);
      // wind: gold streaks behind the lucky one, grey streaks against the others
      for (let j = 0; j < 4; j++) {
        const f = (u * 1.4 + j * 0.25) % 1, wx = lucky ? x - 40 - f * 220 : x + 60 + (1 - f) * 260, ww = 70;
        ctx.save(); ctx.globalAlpha *= k * 0.7 * Math.sin(Math.PI * f); ctx.strokeStyle = lucky ? C.gold : '#7A7886'; ctx.lineWidth = 6; ctx.lineCap = 'round';
        ctx.beginPath(); ctx.moveTo(wx, y - 60 - j * 14); ctx.lineTo(wx + (lucky ? ww : -ww), y - 60 - j * 14); ctx.stroke(); ctx.restore();
      }
      person(ctx, x, y - Math.abs(Math.sin(u * 8 + i)) * 8, WIDE ? 1.9 : 2.0, lucky ? C.gold : '#9A98A6', k);
    });
    goldPill(ctx, 'నాకు కలిసొచ్చింది', WIDE ? x0 - 20 : CX, WIDE ? lanes[0] - 120 : lanes[0] - 150, { size: WIDE ? 32 : 36, icon: '🍀', scale: appear(t, sc.t0 + 0.6) });
    pill(ctx, 'అందరికీ కలిసి రాకపోవచ్చు', CX, WIDE ? 880 : lanes[2] + 110, { size: WIDE ? 34 : 38, icon: '🌬️', scale: appear(t, ta) });
  };

  // ---------------- 3. risk in failure ----------------
  S.storm = (ctx, t, sc) => {
    const tr = kw('risk', sc.t0 + 2.0), tc = kw('control', tr + 1.2), u = t - sc.t0;
    title(ctx, 'వైఫల్యం వెనుక... రిస్క్', t, sc.t0 + 0.1);
    const px = WIDE ? 760 : CX, base = WIDE ? 830 : H * 0.62, s = WIDE ? 3.2 : 3.4;
    const k = since(t, sc.t0, 0.5);
    const flash = t > tr ? Math.max(0, 1 - (t - tr) / 0.25) : 0;
    if (flash > 0) { ctx.save(); ctx.fillStyle = `rgba(255,255,230,${0.25 * flash})`; ctx.fillRect(0, 0, W, H); ctx.restore(); }
    cloud(ctx, px + 40, base - (WIDE ? 470 : 520), (WIDE ? 1.5 : 1.6) * outCubic(k), { color: '#3A3946' });
    rain(ctx, px + 40, base - (WIDE ? 430 : 470), 360, WIDE ? 360 : 400, t, { alpha: k });
    if (t > tr) bolt(ctx, px + 120, base - (WIDE ? 440 : 480), WIDE ? 1.3 : 1.4, 0.9 * (1 - since(t, tr + 0.8, 0.4)) + 0.1 * (Math.sin(u * 20) > 0.7 ? 1 : 0));
    person(ctx, px, base, s, '#9A98A6', k);
    // umbrella
    ctx.save(); ctx.globalAlpha *= k; ctx.translate(px + 20, base - 150); ctx.fillStyle = C.blue;
    ctx.beginPath(); ctx.arc(0, -20, 110, Math.PI, 0); ctx.closePath(); ctx.fill(); ctx.strokeStyle = '#D8D3C6'; ctx.lineWidth = 6; ctx.beginPath(); ctx.moveTo(0, -20); ctx.lineTo(0, 70); ctx.stroke(); ctx.restore();
    warn(ctx, WIDE ? 1320 : CX + 250, WIDE ? 470 : H * 0.36, (WIDE ? 90 : 80) * appear(t, tr, 0.5));
    redPill(ctx, 'మన నియంత్రణలో లేని పరిస్థితులు', WIDE ? 1320 : CX, WIDE ? 660 : base + 110, { size: WIDE ? 32 : 36, scale: appear(t, tc) });
  };

  S.control = (ctx, t, sc) => {
    const th = kw('hands', sc.t0 + 0.8), u = t - sc.t0;
    title(ctx, 'ప్రతిదీ మన చేతుల్లో ఉండదు', t, sc.t0 + 0.1, { gold: true });
    const cx = CX, cy = WIDE ? 570 : H * 0.45, R = WIDE ? 310 : 400, r = WIDE ? 145 : 175;
    const ko = appear(t, sc.t0 + 0.2, 0.6), ki = appear(t, sc.t0 + 0.6, 0.6);
    ctx.save(); ctx.globalAlpha *= clamp(ko); ctx.fillStyle = 'rgba(239,79,79,0.14)'; ctx.strokeStyle = 'rgba(239,79,79,0.6)'; ctx.lineWidth = 4; ctx.setLineDash([16, 12]);
    ctx.beginPath(); ctx.arc(cx, cy, R * ko, 0, 7); ctx.fill(); ctx.stroke(); ctx.restore();
    ctx.save(); ctx.globalAlpha *= clamp(ki); ctx.fillStyle = 'rgba(60,203,127,0.3)'; ctx.strokeStyle = C.green; ctx.lineWidth = 6;
    ctx.beginPath(); ctx.arc(cx, cy, r * ki, 0, 7); ctx.fill(); ctx.stroke(); ctx.restore();
    txt(ctx, 'మన చేతుల్లో', cx, cy - r * 0.45, { size: WIDE ? 32 : 36, weight: 700, color: '#D9FFE9', alpha: clamp(ki) });
    ['💪', '📚', '⏰'].forEach((e, i) => emoji(ctx, e, cx + (i - 1) * (WIDE ? 80 : 95), cy + 30, (WIDE ? 56 : 64) * appear(t, sc.t0 + 0.9 + i * 0.15)));
    const out = ['🌧️', '📉', '🎲', '🌍', '🏥', '⚡'];
    out.forEach((e, i) => { const a = -Math.PI / 2 + i / out.length * Math.PI * 2 + 0.3, rr = (r + R) / 2 + 10; emoji(ctx, e, cx + Math.cos(a) * rr, cy + Math.sin(a) * rr + Math.sin(u * 2 + i) * 5, (WIDE ? 60 : 68) * appear(t, th + i * 0.12)); });
    redPill(ctx, 'మన చేతుల్లో లేనివి', cx, cy + R + (WIDE ? 10 : 60), { size: WIDE ? 32 : 38, scale: appear(t, th + 0.3) });
  };

  S.detour = (ctx, t, sc) => {
    const tc = kw('change', sc.t0 + 1.2), tr = kw('result', tc + 1.4);
    title(ctx, 'ఊహించని మార్పులు', t, sc.t0 + 0.1);
    const y = WIDE ? 700 : H * 0.56, x0 = WIDE ? 300 : 110, x1 = WIDE ? 1600 : 970, bx = WIDE ? 1040 : 620;
    const k = since(t, sc.t0, 0.4);
    ctx.save(); ctx.globalAlpha *= k; ctx.fillStyle = '#34333F'; rrect(ctx, x0 - 40, y - 30, x1 - x0 + 80, 60, 30); ctx.fill();
    ctx.strokeStyle = 'rgba(255,255,255,0.35)'; ctx.lineWidth = 5; ctx.setLineDash([30, 26]); ctx.beginPath(); ctx.moveTo(x0, y); ctx.lineTo(x1, y); ctx.stroke(); ctx.restore();
    trophy(ctx, x1, y - 40, 0.45 * k * (1 - 0.6 * since(t, tc + 0.4, 0.5)), { grey: t > tc + 0.4 });
    // walker stops at the block
    const stopX = bx - (WIDE ? 180 : 160), wx = Math.min(lerp(x0, x1, clamp((t - sc.t0) / 4)), stopX);
    person(ctx, wx, y - 30 - Math.abs(Math.sin(t * 8)) * 6 * (wx < stopX ? 1 : 0), WIDE ? 1.8 : 1.9, C.gold, k);
    const kb = clamp((t - tc) / 0.35);
    if (kb > 0) { const dy = (1 - outBack(kb)) * -300; emoji(ctx, '🚧', bx, y - 50 + dy, WIDE ? 130 : 130, 1); }
    // a new route to a different place
    const route = [[stopX, y - 40], [stopX + 120, y - 260], [x1 - 300, y - 320], [x1 - 160, y - (WIDE ? 380 : 400)]];
    strokeCubic(ctx, route, 0, inOut((t - tc - 0.5) / 1.2), { color: C.gold2, width: 8, dash: [14, 14] });
    if (t > tc + 1.6) emoji(ctx, '❓', route[3][0], route[3][1] - 50, 80 * appear(t, tc + 1.6));
    goldPill(ctx, 'ఫలితం మారిపోవచ్చు', CX, WIDE ? 860 : y + 130, { size: WIDE ? 34 : 40, scale: appear(t, tr) });
  };

  S.calm = (ctx, t, sc) => {
    const ts = kw('self', sc.t0 + 0.6), tl = kw('less', ts + 2.0), u = t - sc.t0;
    title(ctx, 'అనవసరమైన ఆత్మవిమర్శ తగ్గుతుంది', t, sc.t0 + 0.1, { size: WIDE ? 72 : 74 });
    const px = WIDE ? 760 : CX - 150, base = WIDE ? 840 : H * 0.62, s = WIDE ? 3.2 : 3.4;
    const kl = since(t, tl, 0.9), k = since(t, sc.t0, 0.4);
    glow(ctx, px, base - 200, 280, '245,185,53', 0.4 * kl);
    cloud(ctx, px, base - (WIDE ? 380 : 400), 1.1 * k * (1 - kl), { color: '#3A3946' });
    rain(ctx, px, base - (WIDE ? 350 : 370), 200, 180, t, { alpha: k * (1 - kl) });
    if (kl > 0) emoji(ctx, '☀️', px, base - (WIDE ? 400 : 420), 130 * appear(t, tl + 0.2), kl);
    person(ctx, px, base, s, kl > 0.5 ? C.gold : '#9A98A6', k);
    const voices = ['నేను పనికిరాను', 'అంతా నా తప్పే'];
    voices.forEach((v, i) => thought(ctx, px + (WIDE ? 360 : 230) * (i ? 1 : -1) * (WIDE ? 1 : 0.15), base - (WIDE ? 470 : 560) + i * (WIDE ? 130 : -120) + (WIDE ? 0 : 0), v, { size: WIDE ? 34 : 36, scale: appear(t, ts + i * 0.5) * (1 - kl), color: C.redD }));
    // self-criticism meter falls
    const mx = WIDE ? 1380 : W - 160, mh = WIDE ? 380 : 420, v = lerp(0.9, 0.15, inOut(kl)) * since(t, ts, 0.6);
    meter(ctx, mx, base, WIDE ? 90 : 100, mh, v, kl > 0.5 ? C.green : C.red, k);
    pill(ctx, 'ఆత్మవిమర్శ', mx, base + (WIDE ? 50 : 60), { size: WIDE ? 28 : 32, alpha: k });
    arrowUD(ctx, mx - (WIDE ? 110 : 0), base - mh - (WIDE ? 0 : 90), 0.7 * appear(t, tl + 0.4), false, C.green);
  };

  S.noblame = (ctx, t, sc) => {
    const tb = kw('blame', sc.t0 + 0.8), tl = kw('less2', tb + 1.4);
    title(ctx, 'ఇతరుల మీద నిందలు తగ్గుతాయి', t, sc.t0 + 0.1);
    const y = WIDE ? 820 : H * 0.58, d = WIDE ? 280 : 240, s = WIDE ? 3.2 : 3.4, k = since(t, sc.t0, 0.4), kl = since(t, tl, 0.5);
    person(ctx, CX - d, y, s, kl > 0.5 ? C.gold : '#9A98A6', k);
    person(ctx, CX + d, y, s, kl > 0.5 ? C.blue : '#6E6C78', k);
    const kb = appear(t, sc.t0 + 0.2, 0.4);
    emoji(ctx, '👉', CX - d + 160, y - 200, 100 * kb, 1 - kl);
    if (kb > 0 && kl < 1) { redPill(ctx, 'నిందలు', CX, y - (WIDE ? 360 : 380), { size: WIDE ? 38 : 42, scale: appear(t, tb), alpha: 1 - kl }); }
    if (t > tl - 0.2) { const kx = since(t, tl - 0.2, 0.3); ctx.save(); ctx.globalAlpha *= kx * (1 - since(t, tl + 0.6, 0.4)); ctx.strokeStyle = C.red; ctx.lineWidth = 12; ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(CX - 130, y - (WIDE ? 340 : 360)); ctx.lineTo(CX + 130, y - (WIDE ? 380 : 400)); ctx.stroke(); ctx.restore(); }
    const kh = appear(t, tl + 0.3, 0.6);
    glow(ctx, CX, y - 150, 240, '60,203,127', 0.45 * clamp(kh));
    emoji(ctx, '🤝', CX, y - 150, 150 * kh);
    greenPill(ctx, 'అర్థం చేసుకోవడం', CX, y + (WIDE ? 70 : 90), { size: WIDE ? 34 : 40, scale: appear(t, tl + 0.7) });
  };

  // ---------------- 4. conclusion ----------------
  S.twoway = (ctx, t, sc) => {
    const th = kw('humble', sc.t0 + 1.0), tr = kw('real', th + 2.0);
    title(ctx, 'వినయం & వాస్తవికత', t, sc.t0 + 0.1, { gold: true });
    const P = WIDE ? [[560, 520], [1360, 520]] : [[CX, H * 0.34], [CX, H * 0.55]];
    const items = [[th, 'విజయం వచ్చినప్పుడు', 'వినయంగా ఉండండి', '🙏', greenPill, (x, y, k) => { glow(ctx, x, y - 60, 180, '245,185,53', 0.4 * clamp(k)); trophy(ctx, x, y, 0.75 * k); }],
      [tr, 'వైఫల్యం వచ్చినప్పుడు', 'వాస్తవికంగా ఆలోచించండి', '🧠', pill, (x, y, k) => { cross(ctx, x, y - 50, 70 * k); }]];
    items.forEach(([ti, head, msg, ic, fn, icon], i) => {
      const [x, y] = P[i], ka = appear(t, ti - 0.6, 0.5), km = appear(t, ti, 0.5);
      if (WIDE) { icon(x, y - 20, ka); txt(ctx, head, x, y + 130, { size: 40, weight: 700, color: C.ink, alpha: clamp(ka) }); fn(ctx, msg, x, y + 220, { size: 40, icon: ic, scale: km }); }
      else { icon(x - 230, y + 40, ka * 0.85); txt(ctx, head, x + 110, y - 20, { size: 42, weight: 700, color: C.ink, alpha: clamp(ka) }); fn(ctx, msg, x + 110, y + 70, { size: 40, icon: ic, scale: km }); }
    });
  };

  S.peace = (ctx, t, sc) => {
    const tp = kw('peace', sc.t0 + 0.5), u = t - sc.t0, k = appear(t, sc.t0 + 0.1, 0.7);
    title(ctx, 'మానసిక ప్రశాంతత', t, sc.t0 + 0.1, { gold: true });
    const cy = WIDE ? 560 : H * 0.45;
    for (let i = 0; i < 4; i++) { const f = ((u * 0.35) + i / 4) % 1; ctx.save(); ctx.globalAlpha *= (1 - f) * 0.5 * clamp(k); ctx.strokeStyle = C.gold2; ctx.lineWidth = 4; ctx.beginPath(); ctx.arc(CX, cy, 120 + f * (WIDE ? 320 : 380), 0, 7); ctx.stroke(); ctx.restore(); }
    glow(ctx, CX, cy, 320, '255,217,120', 0.45 * clamp(k));
    emoji(ctx, '🧘', CX, cy + Math.sin(u * 1.5) * 8, (WIDE ? 230 : 250) * k);
    for (let i = 0; i < 8; i++) sparkle(ctx, CX + Math.cos(i * 0.8 + u * 0.2) * (WIDE ? 420 : 380), cy + Math.sin(i * 1.9 + u * 0.2) * (WIDE ? 250 : 380), 14, clamp(k) * (0.3 + 0.7 * Math.abs(Math.sin(u * 1.5 + i))));
    goldPill(ctx, 'మనసు ప్రశాంతంగా', CX, cy + (WIDE ? 230 : 280), { size: WIDE ? 36 : 42, icon: '🕊️', scale: appear(t, tp + 0.3) });
  };

  S.motto = (ctx, t, sc) => {
    const u = t - sc.t0, tm = kw('money', sc.t0 + 2.2), tl = kw('life', tm + 0.8);
    title(ctx, WIDE ? 'అదృష్టాన్ని గుర్తించండి... రిస్క్‌ను గౌరవించండి' : 'అదృష్టాన్ని గుర్తించండి, రిస్క్‌ను గౌరవించండి', t, sc.t0 + 0.1, { gold: true, size: WIDE ? 64 : 74 });
    const bx = CX, by = WIDE ? 390 : H * 0.32, s = WIDE ? 0.95 : 0.95;
    const lv = sc.t0 + 1.4, settle = t < lv ? 1 : Math.exp(-(t - lv) * 3), tilt = 0.2 * Math.sin(u * 2.4) * settle;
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
    greenPill(ctx, 'అదృష్టం', bx - 300 * s, by - dy + 230 * s, { size: WIDE ? 30 : 36, alpha: clamp(k) });
    redPill(ctx, 'రిస్క్', bx + 300 * s, by + dy + 230 * s, { size: WIDE ? 30 : 36, alpha: clamp(k) });
    const py = WIDE ? 860 : H * 0.64;
    goldPill(ctx, 'ఆర్థిక జీవితం', WIDE ? CX - 260 : CX, WIDE ? py : py - 10, { size: WIDE ? 36 : 40, icon: '💰', scale: appear(t, tm) });
    pill(ctx, 'వ్యక్తిగత జీవితం', WIDE ? CX + 260 : CX, WIDE ? py : py + 90, { size: WIDE ? 36 : 40, icon: '❤️', scale: appear(t, tl), bg: '#E0566B', fg: '#FFFFFF' });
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
  S.comment = (ctx, t, sc) => {
    const ct = t;
    goldPill(ctx, 'కామెంట్ చేయండి', CX, WIDE ? 110 : H * 0.16, { size: WIDE ? 44 : 50, icon: '💬', scale: appear(t, sc.t0 + 0.1) });
    const items = [
      ['గెలిచినప్పుడు వినయం ముఖ్యం!', -1, '#7E6BE0'],
      ['ప్రతిదీ మన చేతుల్లో ఉండదు', 1, '#E0566B'],
      ['సూపర్ పాయింట్!', -1, '#2FAE7A'],
      ['నిందలు తగ్గించుకుంటా 🙏', 1, '#E3A12B'],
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
