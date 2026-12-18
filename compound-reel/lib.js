// Shared flat-vector drawing kit in the style of the reference episodes:
// dark starry stage, gold accents, rounded pills, bold Telugu titles and a subtitle pill.
(function () {
  const W = globalThis.G.W, H = globalThis.G.H, WIDE = W / H > 1.2;
  const TL = globalThis.TL;
  const K = WIDE ? 1 : W / 1080; // art scale (1080-wide vertical frames use the same sizes)

  const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
  const lerp = (a, b, k) => a + (b - a) * k;
  const outBack = (x, s = 1.7) => { x = clamp(x); if (x <= 0) return 0; const c = s + 1; return 1 + c * Math.pow(x - 1, 3) + s * Math.pow(x - 1, 2); };
  const outCubic = (x) => 1 - Math.pow(1 - clamp(x), 3);
  const inOut = (x) => { x = clamp(x); return x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2; };
  const hash = (a, b = 0) => { const s = Math.sin(a * 127.1 + b * 311.7) * 43758.5453; return s - Math.floor(s); };
  const since = (t, t0, d = 0.4) => clamp((t - t0) / d); // 0..1 progress after t0
  const appear = (t, t0, d = 0.45) => outBack((t - t0) / d);

  const C = {
    gold: '#F5B935', gold2: '#FFD978', goldD: '#B9821B', red: '#EF4F4F', redD: '#A82E2E', green: '#3CCB7F', greenD: '#1E8C52',
    blue: '#4C8DF0', ink: '#F4EFE6', muted: '#A39D92', panel: '#1E1D25', panel2: '#2A2933', skin: '#C98B5E', skinD: '#A86D45',
    hair: '#21160F', hoodie: '#262A3E', hoodieD: '#1A1D2C',
  };
  const FT = { title: 'Ramabhadra', body: 'Noto Sans Telugu', round: 'Mandali' };

  function font(ctx, size, fam = FT.body, weight = 600) { ctx.font = `${weight} ${Math.round(size)}px "${fam}", "Noto Sans Telugu", "Noto Color Emoji", sans-serif`; }
  function txt(ctx, s, x, y, { size = 40, fam = FT.body, weight = 600, color = C.ink, align = 'center', base = 'middle', alpha = 1, shadow = true, stroke = null, strokeW = 6, grad = null } = {}) {
    if (alpha <= 0) return;
    ctx.save();
    ctx.globalAlpha *= alpha;
    font(ctx, size, fam, weight);
    ctx.textAlign = align; ctx.textBaseline = base;
    if (shadow) { ctx.shadowColor = 'rgba(0,0,0,0.55)'; ctx.shadowBlur = size * 0.25; ctx.shadowOffsetY = size * 0.06; }
    if (stroke) { ctx.lineJoin = 'round'; ctx.strokeStyle = stroke; ctx.lineWidth = strokeW; ctx.strokeText(s, x, y); }
    if (grad) {
      const g = ctx.createLinearGradient(0, y - size * 0.6, 0, y + size * 0.6);
      g.addColorStop(0, grad[0]); g.addColorStop(1, grad[1]);
      ctx.fillStyle = g;
    } else ctx.fillStyle = color;
    ctx.fillText(s, x, y);
    ctx.restore();
  }
  function measure(ctx, s, size, fam = FT.body, weight = 600) { ctx.save(); font(ctx, size, fam, weight); const w = ctx.measureText(s).width; ctx.restore(); return w; }
  function wrap(ctx, s, size, maxW, fam = FT.body, weight = 600) {
    const words = s.split(' '); const lines = []; let cur = '';
    for (const w of words) { const nx = cur ? cur + ' ' + w : w; if (cur && measure(ctx, nx, size, fam, weight) > maxW) { lines.push(cur); cur = w; } else cur = nx; }
    if (cur) lines.push(cur);
    return lines;
  }
  function rrect(ctx, x, y, w, h, r) { ctx.beginPath(); ctx.roundRect(x, y, w, h, Math.min(r, h / 2, w / 2)); }

  // ---------- stage ----------
  const STARS = Array.from({ length: 160 }, (_, i) => ({ x: hash(i, 1), y: hash(i, 2), r: 0.6 + hash(i, 3) * 1.8, ph: hash(i, 4) * 6.28, sp: 0.4 + hash(i, 5) }));
  function bg(ctx, t, { tint = null, dim = 0 } = {}) {
    const g = ctx.createRadialGradient(W / 2, H * 0.42, 0, W / 2, H * 0.42, Math.max(W, H) * 0.8);
    g.addColorStop(0, '#1F1B17'); g.addColorStop(0.55, '#0E0D10'); g.addColorStop(1, '#050507');
    ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
    if (tint) { ctx.save(); ctx.globalAlpha = tint.a; const g2 = ctx.createRadialGradient(W / 2, H * 0.45, 0, W / 2, H * 0.45, Math.max(W, H) * 0.7); g2.addColorStop(0, tint.c); g2.addColorStop(1, 'rgba(0,0,0,0)'); ctx.fillStyle = g2; ctx.fillRect(0, 0, W, H); ctx.restore(); }
    ctx.save();
    for (const s of STARS) {
      const a = (0.25 + 0.5 * (0.5 + 0.5 * Math.sin(t * s.sp + s.ph))) * (1 - dim);
      ctx.fillStyle = `rgba(255,240,215,${a})`;
      const x = ((s.x * W + t * 4 * s.sp) % W), y = s.y * H;
      ctx.beginPath(); ctx.arc(x, y, s.r * K, 0, 7); ctx.fill();
    }
    ctx.restore();
  }
  function rays(ctx, x, y, t, { color = '245,185,53', alpha = 0.22, n = 22, R = Math.max(W, H) * 1.1, spin = 0.08 } = {}) {
    if (alpha <= 0) return;
    ctx.save(); ctx.translate(x, y); ctx.rotate(t * spin);
    const g = ctx.createRadialGradient(0, 0, 0, 0, 0, R);
    g.addColorStop(0, `rgba(${color},${alpha * 1.6})`); g.addColorStop(0.45, `rgba(${color},${alpha * 0.6})`); g.addColorStop(1, `rgba(${color},0)`);
    ctx.fillStyle = g;
    for (let i = 0; i < n; i++) {
      const a0 = (i / n) * Math.PI * 2, a1 = a0 + (Math.PI * 2 / n) * 0.5;
      ctx.beginPath(); ctx.moveTo(0, 0); ctx.arc(0, 0, R, a0, a1); ctx.closePath(); ctx.fill();
    }
    ctx.restore();
  }
  function glow(ctx, x, y, r, color = '245,185,53', a = 0.5) {
    if (a <= 0) return;
    const g = ctx.createRadialGradient(x, y, 0, x, y, r);
    g.addColorStop(0, `rgba(${color},${a})`); g.addColorStop(1, `rgba(${color},0)`);
    ctx.save(); ctx.fillStyle = g; ctx.fillRect(x - r, y - r, 2 * r, 2 * r); ctx.restore();
  }
  function sparkle(ctx, x, y, r, a = 1, color = '#FFF3C4') {
    if (a <= 0) return;
    ctx.save(); ctx.globalAlpha *= a; ctx.fillStyle = color; ctx.beginPath();
    for (let i = 0; i < 8; i++) { const ang = i * Math.PI / 4, rr = i % 2 ? r * 0.28 : r; ctx.lineTo(x + Math.cos(ang) * rr, y + Math.sin(ang) * rr); }
    ctx.closePath(); ctx.fill(); ctx.restore();
  }

  // ---------- labels ----------
  function pill(ctx, s, x, y, { size = 34, bg = 'rgba(30,29,37,0.92)', fg = C.ink, border = 'rgba(255,255,255,0.14)', alpha = 1, scale = 1, padX = 0.8, icon = null, fam = FT.body, weight = 700 } = {}) {
    if (alpha <= 0 || scale <= 0) return;
    const tw = measure(ctx, s, size, fam, weight) + (icon ? size * 1.25 : 0);
    const w = tw + size * padX * 2, h = size * 1.75;
    ctx.save(); ctx.globalAlpha *= alpha; ctx.translate(x, y); ctx.scale(scale, scale);
    ctx.shadowColor = 'rgba(0,0,0,0.45)'; ctx.shadowBlur = 18; ctx.shadowOffsetY = 6;
    rrect(ctx, -w / 2, -h / 2, w, h, h / 2); ctx.fillStyle = bg; ctx.fill();
    ctx.shadowColor = 'transparent';
    if (border) { ctx.lineWidth = 2.5; ctx.strokeStyle = border; ctx.stroke(); }
    let tx = 0;
    if (icon) { txt(ctx, icon, -tw / 2 + size * 0.5, size * 0.02, { size: size * 0.95, shadow: false }); tx = size * 0.62; }
    txt(ctx, s, tx, size * 0.04, { size, color: fg, fam, weight, shadow: false });
    ctx.restore();
    return w;
  }
  const goldPill = (ctx, s, x, y, o = {}) => pill(ctx, s, x, y, Object.assign({ bg: C.gold, fg: '#2A1C05', border: 'rgba(255,240,190,0.7)' }, o));
  const redPill = (ctx, s, x, y, o = {}) => pill(ctx, s, x, y, Object.assign({ bg: C.red, fg: '#FFF5F0', border: 'rgba(255,200,200,0.5)' }, o));
  const greenPill = (ctx, s, x, y, o = {}) => pill(ctx, s, x, y, Object.assign({ bg: C.green, fg: '#06281A', border: 'rgba(200,255,220,0.5)' }, o));

  // A scene title: rises and fades in at t0. Wraps on narrow frames.
  const TITLE_Y = WIDE ? 128 : H * 0.165;
  function title(ctx, s, t, t0, { y = TITLE_Y, size = WIDE ? 78 : 86, grad = ['#FFFFFF', '#E9DFC9'], gold = false, alpha = 1, maxW = W - (WIDE ? 200 : 140) } = {}) {
    const k = outCubic((t - t0) / 0.5);
    if (k <= 0) return;
    const lines = wrap(ctx, s, size, maxW, FT.title, 400);
    const lh = size * 1.25;
    lines.forEach((ln, i) => txt(ctx, ln, W / 2, y + (1 - k) * 24 + (i - (lines.length - 1) / 2) * lh, { size, fam: FT.title, weight: 400, alpha: k * alpha, grad: gold ? ['#FFE7A0', '#F0A722'] : grad }));
  }

  // ---------- subtitles (from TL.subs) ----------
  function subtitles(ctx, t) {
    const sub = TL.subs.find((s) => t >= s.t && t < s.end);
    if (!sub) return;
    const a = Math.min(clamp((t - sub.t) / 0.12), clamp((sub.end - t) / 0.12));
    const size = WIDE ? 34 : 44, maxW = WIDE ? 1500 : W - 150;
    const lines = wrap(ctx, sub.text, size, maxW, FT.body, 600);
    const lh = size * 1.45;
    const bw = Math.max(...lines.map((l) => measure(ctx, l, size, FT.body, 600))) + size * 1.4;
    const bh = lines.length * lh + size * 0.55;
    const cy = WIDE ? H - 70 - (bh - lh) / 2 : H * 0.735;
    ctx.save(); ctx.globalAlpha = a;
    rrect(ctx, W / 2 - bw / 2, cy - bh / 2, bw, bh, 16);
    ctx.fillStyle = 'rgba(14,13,18,0.86)'; ctx.fill(); ctx.lineWidth = 2; ctx.strokeStyle = 'rgba(255,255,255,0.10)'; ctx.stroke();
    lines.forEach((l, i) => txt(ctx, l, W / 2, cy + (i - (lines.length - 1) / 2) * lh + 2, { size, color: '#F3ECDD', shadow: false }));
    ctx.restore();
  }

  // ---------- mouth / speaking ----------
  const mouthAt = (t) => { const i = Math.floor(t * 30); const c = TL.mouth.charCodeAt(i); return c ? (c - 48) / 9 : 0; };

  // ---------- characters ----------
  // The presenter: friendly flat-vector narrator in a dark hoodie (like the reference episodes).
  function presenter(ctx, x, y, s, t, { look = 0, talk = true, arm = 0, mood = 'smile', alpha = 1 } = {}) {
    if (alpha <= 0) return;
    const m = talk ? mouthAt(t) : 0;
    const bob = Math.sin(t * 2.1) * 3 + m * 4;
    ctx.save(); ctx.globalAlpha *= alpha; ctx.translate(x, y); ctx.scale(s, s);
    // body
    ctx.fillStyle = C.hoodie;
    ctx.beginPath(); ctx.moveTo(-150, 0); ctx.bezierCurveTo(-150, -150, -110, -190, -40, -200); ctx.lineTo(40, -200); ctx.bezierCurveTo(110, -190, 150, -150, 150, 0); ctx.closePath(); ctx.fill();
    ctx.fillStyle = C.hoodieD; ctx.beginPath(); ctx.moveTo(-45, -200); ctx.quadraticCurveTo(0, -150, 45, -200); ctx.closePath(); ctx.fill();
    ctx.strokeStyle = '#3A3F5A'; ctx.lineWidth = 5; ctx.beginPath(); ctx.moveTo(-18, -165); ctx.lineTo(-22, -110); ctx.moveTo(18, -165); ctx.lineTo(22, -110); ctx.stroke();
    if (arm > 0) { // raised hand (point up / wave)
      ctx.save(); ctx.translate(115, -150); ctx.rotate(-0.4 - arm * 0.6 + Math.sin(t * 8) * 0.12 * arm);
      ctx.fillStyle = C.hoodie; rrect(ctx, -26, -150, 52, 160, 26); ctx.fill();
      ctx.fillStyle = C.skin; ctx.beginPath(); ctx.arc(0, -160, 28, 0, 7); ctx.fill();
      ctx.restore();
    }
    ctx.translate(0, bob * 0.3 - 200);
    // neck + head
    ctx.fillStyle = C.skinD; rrect(ctx, -26, -40, 52, 50, 10); ctx.fill();
    ctx.translate(0, -105 + bob * 0.5);
    ctx.fillStyle = C.skin;
    ctx.beginPath(); ctx.ellipse(-82, 8, 16, 24, 0, 0, 7); ctx.ellipse(82, 8, 16, 24, 0, 0, 7); ctx.fill();
    ctx.beginPath(); ctx.ellipse(0, 0, 82, 92, 0, 0, 7); ctx.fill();
    // hair (short, with a soft quiff)
    ctx.fillStyle = C.hair;
    ctx.beginPath(); ctx.moveTo(-84, 0); ctx.bezierCurveTo(-96, -90, -30, -118, 10, -110); ctx.bezierCurveTo(70, -112, 98, -60, 84, 0);
    ctx.bezierCurveTo(78, -40, 60, -58, 30, -60); ctx.bezierCurveTo(0, -48, -40, -62, -62, -50); ctx.bezierCurveTo(-76, -40, -80, -20, -84, 0); ctx.fill();
    // eyes
    const blink = (t % 3.9) > 3.75 ? 0.15 : 1;
    const ex = look * 6;
    for (const sx of [-32, 32]) {
      ctx.fillStyle = '#FFFFFF'; ctx.beginPath(); ctx.ellipse(sx, 2, 15, 17 * blink, 0, 0, 7); ctx.fill();
      ctx.fillStyle = '#2A1A10'; ctx.beginPath(); ctx.ellipse(sx + ex, 4, 8.5, 9.5 * blink, 0, 0, 7); ctx.fill();
      ctx.fillStyle = '#FFFFFF'; ctx.beginPath(); ctx.arc(sx + ex + 3, 0, 2.6, 0, 7); ctx.fill();
    }
    ctx.strokeStyle = C.hair; ctx.lineWidth = 7; ctx.lineCap = 'round';
    const brow = mood === 'sad' ? 6 : mood === 'think' ? -4 : 0;
    ctx.beginPath(); ctx.moveTo(-48, -26 - (mood === 'think' ? 6 : 0)); ctx.lineTo(-18, -28 + brow); ctx.moveTo(18, -28 + brow); ctx.lineTo(48, -26); ctx.stroke();
    // nose
    ctx.strokeStyle = C.skinD; ctx.lineWidth = 5; ctx.beginPath(); ctx.moveTo(0, 12); ctx.quadraticCurveTo(-8, 30, 4, 34); ctx.stroke();
    // mouth
    if (m > 0.08) {
      ctx.fillStyle = '#5A1E1E'; ctx.beginPath(); ctx.ellipse(0, 56, 20 + m * 4, 5 + m * 15, 0, 0, 7); ctx.fill();
      ctx.fillStyle = '#E36A6A'; ctx.beginPath(); ctx.ellipse(0, 60 + m * 6, 11, 4 + m * 5, 0, 0, Math.PI); ctx.fill();
    } else {
      ctx.strokeStyle = '#5A1E1E'; ctx.lineWidth = 6;
      ctx.beginPath(); if (mood === 'sad') { ctx.moveTo(-18, 62); ctx.quadraticCurveTo(0, 50, 18, 62); } else { ctx.moveTo(-22, 52); ctx.quadraticCurveTo(0, 68, 22, 52); } ctx.stroke();
    }
    ctx.restore();
  }

  // A student (for the 1968 school story): a generic teenager, not a likeness.
  function student(ctx, x, y, s, t, { hair = '#7A5A30', shirt = '#3E6FB8', skin = '#E7B992', glasses = false, alpha = 1, mood = 'smile', sway = 0 } = {}) {
    if (alpha <= 0) return;
    ctx.save(); ctx.globalAlpha *= alpha; ctx.translate(x, y); ctx.scale(s, s); ctx.rotate(Math.sin(t * 1.7 + sway) * 0.015);
    ctx.fillStyle = shirt;
    ctx.beginPath(); ctx.moveTo(-110, 0); ctx.bezierCurveTo(-110, -110, -80, -140, -30, -148); ctx.lineTo(30, -148); ctx.bezierCurveTo(80, -140, 110, -110, 110, 0); ctx.closePath(); ctx.fill();
    ctx.fillStyle = 'rgba(255,255,255,0.9)'; ctx.beginPath(); ctx.moveTo(-30, -148); ctx.lineTo(0, -112); ctx.lineTo(30, -148); ctx.closePath(); ctx.fill();
    ctx.translate(0, -148);
    ctx.fillStyle = skin; rrect(ctx, -20, -34, 40, 40, 8); ctx.fill();
    ctx.translate(0, -88);
    ctx.beginPath(); ctx.ellipse(0, 0, 66, 74, 0, 0, 7); ctx.fill();
    ctx.beginPath(); ctx.ellipse(-66, 8, 12, 18, 0, 0, 7); ctx.ellipse(66, 8, 12, 18, 0, 0, 7); ctx.fill();
    ctx.fillStyle = hair;
    ctx.beginPath(); ctx.moveTo(-68, 4); ctx.bezierCurveTo(-78, -76, -20, -96, 10, -90); ctx.bezierCurveTo(60, -92, 80, -50, 68, 4);
    ctx.bezierCurveTo(60, -30, 40, -44, 10, -46); ctx.bezierCurveTo(-10, -36, -40, -50, -56, -36); ctx.closePath(); ctx.fill();
    const blink = ((t + sway) % 4.3) > 4.15 ? 0.15 : 1;
    for (const sx of [-25, 25]) {
      ctx.fillStyle = '#FFFFFF'; ctx.beginPath(); ctx.ellipse(sx, 4, 11, 12 * blink, 0, 0, 7); ctx.fill();
      ctx.fillStyle = '#2A1A10'; ctx.beginPath(); ctx.ellipse(sx, 6, 6, 7 * blink, 0, 0, 7); ctx.fill();
    }
    if (glasses) {
      ctx.strokeStyle = '#2B2B2B'; ctx.lineWidth = 4.5;
      ctx.beginPath(); ctx.roundRect(-44, -12, 38, 30, 9); ctx.roundRect(6, -12, 38, 30, 9); ctx.moveTo(-6, 0); ctx.lineTo(6, 0); ctx.stroke();
    }
    ctx.strokeStyle = '#6B3A22'; ctx.lineWidth = 5; ctx.lineCap = 'round';
    ctx.beginPath(); if (mood === 'sad') { ctx.moveTo(-14, 46); ctx.quadraticCurveTo(0, 38, 14, 46); } else { ctx.moveTo(-16, 38); ctx.quadraticCurveTo(0, 52, 16, 38); } ctx.stroke();
    ctx.restore();
  }

  // a simple person icon (crowds, journeys)
  function person(ctx, x, y, s, color = '#5A5866', alpha = 1) {
    if (alpha <= 0) return;
    ctx.save(); ctx.globalAlpha *= alpha; ctx.fillStyle = color;
    ctx.beginPath(); ctx.arc(x, y - 52 * s, 15 * s, 0, 7); ctx.fill();
    rrect(ctx, x - 20 * s, y - 34 * s, 40 * s, 34 * s, 14 * s); ctx.fill();
    ctx.restore();
  }

  // ---------- symbols ----------
  function clover(ctx, x, y, r, { rot = 0, alpha = 1 } = {}) {
    if (alpha <= 0) return;
    ctx.save(); ctx.globalAlpha *= alpha; ctx.translate(x, y); ctx.rotate(rot);
    ctx.strokeStyle = C.greenD; ctx.lineWidth = r * 0.12; ctx.lineCap = 'round';
    ctx.beginPath(); ctx.moveTo(0, 0); ctx.quadraticCurveTo(r * 0.2, r * 0.7, r * 0.55, r * 1.05); ctx.stroke();
    for (let i = 0; i < 4; i++) {
      ctx.save(); ctx.rotate(i * Math.PI / 2 + Math.PI / 4);
      const g = ctx.createLinearGradient(0, 0, 0, -r); g.addColorStop(0, '#2AA866'); g.addColorStop(1, '#5BE39A');
      ctx.fillStyle = g;
      ctx.beginPath(); ctx.moveTo(0, 0);
      ctx.bezierCurveTo(-r * 0.55, -r * 0.25, -r * 0.62, -r * 0.95, -r * 0.24, -r * 0.92);
      ctx.bezierCurveTo(-r * 0.08, -r * 0.9, 0, -r * 0.75, 0, -r * 0.66);
      ctx.bezierCurveTo(0, -r * 0.75, r * 0.08, -r * 0.9, r * 0.24, -r * 0.92);
      ctx.bezierCurveTo(r * 0.62, -r * 0.95, r * 0.55, -r * 0.25, 0, 0); ctx.fill();
      ctx.restore();
    }
    ctx.fillStyle = '#B8F5D2'; ctx.beginPath(); ctx.arc(0, 0, r * 0.08, 0, 7); ctx.fill();
    ctx.restore();
  }
  function warn(ctx, x, y, r, { alpha = 1, color = C.red, rot = 0, outline = false } = {}) {
    if (alpha <= 0) return;
    ctx.save(); ctx.globalAlpha *= alpha; ctx.translate(x, y); ctx.rotate(rot);
    ctx.beginPath(); ctx.moveTo(0, -r); ctx.lineTo(r * 0.95, r * 0.7); ctx.lineTo(-r * 0.95, r * 0.7); ctx.closePath();
    ctx.lineJoin = 'round'; ctx.lineWidth = r * 0.16;
    if (outline) { ctx.strokeStyle = color; ctx.stroke(); }
    else { ctx.fillStyle = color; ctx.strokeStyle = color; ctx.fill(); ctx.stroke(); }
    ctx.fillStyle = outline ? color : '#FFF4EE';
    rrect(ctx, -r * 0.08, -r * 0.45, r * 0.16, r * 0.68, r * 0.08); ctx.fill();
    ctx.beginPath(); ctx.arc(0, r * 0.42, r * 0.1, 0, 7); ctx.fill();
    ctx.restore();
  }
  // the coin: angle spins around the vertical axis; face shows clover (luck) or warning (risk)
  function coin(ctx, x, y, r, angle, { alpha = 1, labels = true } = {}) {
    if (alpha <= 0) return;
    const c = Math.cos(angle), sx = Math.max(0.04, Math.abs(c)), front = c >= 0;
    ctx.save(); ctx.globalAlpha *= alpha; ctx.translate(x, y);
    // edge thickness
    ctx.fillStyle = front ? C.goldD : '#8E2B2B';
    ctx.beginPath(); ctx.ellipse(Math.sign(c || 1) * -r * 0.07 * (1 - sx), 0, r * sx + r * 0.06 * (1 - sx), r, 0, 0, 7); ctx.fill();
    ctx.scale(sx, 1);
    const g = ctx.createRadialGradient(-r * 0.3, -r * 0.35, r * 0.1, 0, 0, r);
    if (front) { g.addColorStop(0, '#FFE9A6'); g.addColorStop(0.6, C.gold); g.addColorStop(1, '#C98A16'); }
    else { g.addColorStop(0, '#FFB3A3'); g.addColorStop(0.6, '#E25B4B'); g.addColorStop(1, '#A33228'); }
    ctx.fillStyle = g; ctx.beginPath(); ctx.arc(0, 0, r, 0, 7); ctx.fill();
    ctx.strokeStyle = front ? 'rgba(130,85,10,0.55)' : 'rgba(110,25,20,0.6)'; ctx.lineWidth = r * 0.05;
    ctx.beginPath(); ctx.arc(0, 0, r * 0.84, 0, 7); ctx.stroke();
    if (front) clover(ctx, 0, -r * 0.08, r * 0.42); else warn(ctx, 0, -r * 0.08, r * 0.38, { color: '#FFF1E8' });
    if (labels) txt(ctx, front ? 'LUCK' : 'RISK', 0, r * 0.58, { size: r * 0.17, fam: 'Inter', weight: 800, color: front ? '#6B4708' : '#FFF1E8', shadow: false });
    // shine
    ctx.globalAlpha *= 0.35; ctx.fillStyle = '#FFFFFF';
    ctx.beginPath(); ctx.ellipse(-r * 0.38, -r * 0.42, r * 0.22, r * 0.1, -0.7, 0, 7); ctx.fill();
    ctx.restore();
  }
  function check(ctx, x, y, r, p = 1, { alpha = 1 } = {}) {
    if (p <= 0 || alpha <= 0) return;
    ctx.save(); ctx.globalAlpha *= alpha; ctx.translate(x, y); ctx.scale(outBack(p), outBack(p));
    ctx.fillStyle = C.green; ctx.beginPath(); ctx.arc(0, 0, r, 0, 7); ctx.fill();
    ctx.strokeStyle = '#FFFFFF'; ctx.lineWidth = r * 0.2; ctx.lineCap = 'round'; ctx.lineJoin = 'round';
    ctx.beginPath(); ctx.moveTo(-r * 0.45, 0); ctx.lineTo(-r * 0.1, r * 0.35); ctx.lineTo(r * 0.5, -r * 0.35); ctx.stroke();
    ctx.restore();
  }
  function cross(ctx, x, y, r, { alpha = 1 } = {}) {
    if (alpha <= 0) return;
    ctx.save(); ctx.globalAlpha *= alpha; ctx.translate(x, y);
    ctx.fillStyle = C.red; ctx.beginPath(); ctx.arc(0, 0, r, 0, 7); ctx.fill();
    ctx.strokeStyle = '#FFFFFF'; ctx.lineWidth = r * 0.2; ctx.lineCap = 'round';
    ctx.beginPath(); ctx.moveTo(-r * 0.4, -r * 0.4); ctx.lineTo(r * 0.4, r * 0.4); ctx.moveTo(r * 0.4, -r * 0.4); ctx.lineTo(-r * 0.4, r * 0.4); ctx.stroke();
    ctx.restore();
  }
  function trophy(ctx, x, y, s, { alpha = 1, grey = false } = {}) {
    if (alpha <= 0) return;
    ctx.save(); ctx.globalAlpha *= alpha; ctx.translate(x, y); ctx.scale(s, s);
    const g = ctx.createLinearGradient(-80, 0, 80, 0);
    if (grey) { g.addColorStop(0, '#6E6C74'); g.addColorStop(0.5, '#A9A6AE'); g.addColorStop(1, '#5E5C64'); }
    else { g.addColorStop(0, '#E09A1E'); g.addColorStop(0.45, '#FFE08A'); g.addColorStop(1, '#D18A12'); }
    ctx.fillStyle = g; ctx.strokeStyle = g; ctx.lineWidth = 18;
    ctx.beginPath(); ctx.arc(-80, -110, 38, Math.PI * 0.5, Math.PI * 1.5); ctx.stroke();
    ctx.beginPath(); ctx.arc(80, -110, 38, -Math.PI * 0.5, Math.PI * 0.5); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(-85, -160); ctx.lineTo(85, -160); ctx.bezierCurveTo(85, -60, 40, -30, 14, -22); ctx.lineTo(14, 20); ctx.lineTo(-14, 20); ctx.lineTo(-14, -22); ctx.bezierCurveTo(-40, -30, -85, -60, -85, -160); ctx.fill();
    rrect(ctx, -55, 20, 110, 22, 6); ctx.fill();
    ctx.fillStyle = grey ? '#4A4850' : '#8A5A0A'; rrect(ctx, -70, 42, 140, 36, 8); ctx.fill();
    if (!grey) sparkle(ctx, -40, -120, 16, 0.9);
    ctx.restore();
  }
  function clockFace(ctx, x, y, r, t, { alpha = 1 } = {}) {
    if (alpha <= 0) return;
    ctx.save(); ctx.globalAlpha *= alpha; ctx.translate(x, y);
    ctx.fillStyle = '#F7F1E4'; ctx.strokeStyle = C.gold; ctx.lineWidth = r * 0.12;
    ctx.beginPath(); ctx.arc(0, 0, r, 0, 7); ctx.fill(); ctx.stroke();
    ctx.strokeStyle = '#2B2A30'; ctx.lineCap = 'round';
    for (let i = 0; i < 12; i++) { const a = i * Math.PI / 6; ctx.lineWidth = i % 3 ? r * 0.03 : r * 0.06; ctx.beginPath(); ctx.moveTo(Math.cos(a) * r * 0.75, Math.sin(a) * r * 0.75); ctx.lineTo(Math.cos(a) * r * 0.86, Math.sin(a) * r * 0.86); ctx.stroke(); }
    const ah = t * 0.5, am = t * 3;
    ctx.lineWidth = r * 0.08; ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(Math.sin(ah) * r * 0.45, -Math.cos(ah) * r * 0.45); ctx.stroke();
    ctx.lineWidth = r * 0.05; ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(Math.sin(am) * r * 0.7, -Math.cos(am) * r * 0.7); ctx.stroke();
    ctx.fillStyle = C.red; ctx.beginPath(); ctx.arc(0, 0, r * 0.07, 0, 7); ctx.fill();
    ctx.restore();
  }
  function pin(ctx, x, y, s, { alpha = 1, color = C.red } = {}) {
    if (alpha <= 0) return;
    ctx.save(); ctx.globalAlpha *= alpha; ctx.translate(x, y); ctx.scale(s, s);
    ctx.fillStyle = 'rgba(0,0,0,0.3)'; ctx.beginPath(); ctx.ellipse(0, 6, 40, 12, 0, 0, 7); ctx.fill();
    ctx.fillStyle = color; ctx.beginPath(); ctx.moveTo(0, 0); ctx.bezierCurveTo(-30, -50, -70, -80, -70, -130); ctx.arc(0, -130, 70, Math.PI, 0); ctx.bezierCurveTo(70, -80, 30, -50, 0, 0); ctx.fill();
    ctx.fillStyle = '#FFF4EE'; ctx.beginPath(); ctx.arc(0, -130, 28, 0, 7); ctx.fill();
    ctx.restore();
  }
  function globe(ctx, x, y, r, t, { alpha = 1 } = {}) {
    if (alpha <= 0) return;
    ctx.save(); ctx.globalAlpha *= alpha; ctx.translate(x, y);
    glow(ctx, 0, 0, r * 1.6, '76,141,240', 0.25);
    const g = ctx.createRadialGradient(-r * 0.3, -r * 0.3, r * 0.1, 0, 0, r); g.addColorStop(0, '#6FB2FF'); g.addColorStop(1, '#1E4E9A');
    ctx.fillStyle = g; ctx.beginPath(); ctx.arc(0, 0, r, 0, 7); ctx.fill();
    ctx.save(); ctx.beginPath(); ctx.arc(0, 0, r, 0, 7); ctx.clip();
    ctx.fillStyle = '#4FC38A';
    const lands = [[0.0, -0.3, 0.35, 0.22], [0.35, 0.15, 0.25, 0.35], [0.7, -0.45, 0.3, 0.18], [0.95, 0.3, 0.2, 0.15], [1.3, -0.1, 0.3, 0.28], [1.65, 0.45, 0.22, 0.14]];
    for (const [lx, ly, w, h] of lands) {
      const px = (((lx - t * 0.05) % 2 + 2) % 2 - 1) * 2 * r;
      ctx.beginPath(); ctx.ellipse(px, ly * r, w * r, h * r, 0.3, 0, 7); ctx.fill();
    }
    ctx.strokeStyle = 'rgba(255,255,255,0.18)'; ctx.lineWidth = 2;
    for (let i = -2; i <= 2; i++) { ctx.beginPath(); ctx.ellipse(0, i * r * 0.35, r, r * 0.08, 0, 0, 7); ctx.stroke(); }
    ctx.restore();
    ctx.fillStyle = 'rgba(255,255,255,0.2)'; ctx.beginPath(); ctx.ellipse(-r * 0.4, -r * 0.45, r * 0.3, r * 0.14, -0.6, 0, 7); ctx.fill();
    ctx.restore();
  }
  function emoji(ctx, e, x, y, size, alpha = 1) { txt(ctx, e, x, y, { size, alpha, shadow: true }); }
  function cursor(ctx, x, y, s, press = 0) {
    ctx.save(); ctx.translate(x, y); ctx.scale(s * (1 - press * 0.15), s * (1 - press * 0.15));
    ctx.fillStyle = '#FFFFFF'; ctx.strokeStyle = '#111'; ctx.lineWidth = 3;
    ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(0, 62); ctx.lineTo(15, 48); ctx.lineTo(26, 72); ctx.lineTo(36, 67); ctx.lineTo(25, 44); ctx.lineTo(44, 44); ctx.closePath(); ctx.fill(); ctx.stroke();
    ctx.restore();
  }
  function bubble(ctx, x, y, s, { side = 1, alpha = 1, scale = 1, avatar = '#7E6BE0', size = 34 } = {}) {
    if (alpha <= 0 || scale <= 0) return;
    const w = measure(ctx, s, size) + size * 1.4, h = size * 2;
    ctx.save(); ctx.globalAlpha *= alpha; ctx.translate(x, y); ctx.scale(scale, scale);
    const bx = side > 0 ? 40 : -40 - w;
    ctx.fillStyle = avatar; ctx.beginPath(); ctx.arc(0, h * 0.2, 26, 0, 7); ctx.fill();
    ctx.fillStyle = 'rgba(255,255,255,0.9)'; ctx.beginPath(); ctx.arc(0, h * 0.2 - 6, 9, 0, 7); ctx.fill(); ctx.beginPath(); ctx.ellipse(0, h * 0.2 + 14, 14, 9, 0, Math.PI, 0); ctx.fill();
    ctx.shadowColor = 'rgba(0,0,0,0.45)'; ctx.shadowBlur = 16; ctx.shadowOffsetY = 6;
    ctx.fillStyle = '#FFFFFF'; rrect(ctx, bx, -h / 2, w, h, 16); ctx.fill();
    ctx.beginPath(); ctx.moveTo(bx + (side > 0 ? 18 : w - 18), h / 2 - 2); ctx.lineTo(bx + (side > 0 ? 6 : w - 6), h / 2 + 22); ctx.lineTo(bx + (side > 0 ? 44 : w - 44), h / 2 - 2); ctx.fill();
    ctx.shadowColor = 'transparent';
    txt(ctx, s, bx + w / 2, 2, { size, color: '#1B1A20', shadow: false });
    ctx.restore();
  }

  globalThis.LIB = { W, H, WIDE, K, C, FT, clamp, lerp, outBack, outCubic, inOut, hash, since, appear, font, txt, measure, wrap, rrect, bg, rays, glow, sparkle, pill, goldPill, redPill, greenPill, title, subtitles, mouthAt, presenter, student, person, clover, warn, coin, check, cross, trophy, clockFace, pin, globe, emoji, cursor, bubble, TITLE_Y };
})();
