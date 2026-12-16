// YouTube thumbnail: one big Telugu line beside a proud, crowned figure and the luck clover behind him.
(async function () {
  await Studio.loadFont('Ramabhadra', 'fonts/Ramabhadra-Regular.ttf', '400');
  await Studio.loadFont('Noto Sans Telugu', 'fonts/NotoSansTelugu-ExtraBold.ttf', '700');
  const L = globalThis.LIB, { W, H, C } = L;
  const ctx = document.getElementById('c').getContext('2d');
  L.bg(ctx, 2.0);
  const cx = 480, base = 1010;
  L.rays(ctx, cx, 520, 0, { alpha: 0.18, n: 24 });
  const sh = ctx.createLinearGradient(820, 0, W, 0); sh.addColorStop(0, 'rgba(8,8,14,0)'); sh.addColorStop(0.35, 'rgba(8,8,14,0.72)'); sh.addColorStop(1, 'rgba(8,8,14,0.85)');
  ctx.fillStyle = sh; ctx.fillRect(0, 0, W, H);
  L.glow(ctx, cx, 520, 480, '245,185,53', 0.5);
  // the hidden helper: a big lucky clover behind
  L.glow(ctx, 760, 300, 260, '60,203,127', 0.5);
  L.clover(ctx, 760, 300, 150, { rot: 0.25 });
  // the proud figure with a swollen head and a crown
  const s = 8.2;
  ctx.fillStyle = C.gold; L.rrect(ctx, cx - 20 * s, base - 34 * s, 40 * s, 34 * s, 14 * s); ctx.fill();
  const r = 15 * s * 1.45; ctx.beginPath(); ctx.arc(cx, base - 36 * s - r, r, 0, 7); ctx.fill();

    { // smug face: closed proud eyes, smirk, rosy cheeks
      const hx = cx, hy = base - 36 * s - r, e = r * 0.36;
      ctx.save(); ctx.strokeStyle = '#3A2606'; ctx.lineCap = 'round'; ctx.lineWidth = Math.max(3, r * 0.07);
      for (const d of [-1, 1]) { ctx.beginPath(); ctx.arc(hx + d * e, hy - r * 0.08, r * 0.15, Math.PI * 1.1, Math.PI * 1.9); ctx.stroke(); }
      ctx.beginPath(); ctx.moveTo(hx - r * 0.3, hy + r * 0.32); ctx.quadraticCurveTo(hx + r * 0.05, hy + r * 0.52, hx + r * 0.36, hy + r * 0.22); ctx.stroke();
      ctx.fillStyle = 'rgba(239,110,90,0.35)'; for (const d of [-1, 1]) { ctx.beginPath(); ctx.arc(hx + d * r * 0.55, hy + r * 0.2, r * 0.13, 0, 7); ctx.fill(); }
      ctx.restore();
    }
  L.emoji(ctx, '👑', cx, base - 36 * s - 2 * r - 30, 190);
  for (const [x, y, rr] of [[200, 200, 22], [880, 820, 20], [170, 760, 16], [700, 560, 14]]) L.sparkle(ctx, x, y, rr);
  const tx = 1440;
  const line = (str, y, size, grad) => L.txt(ctx, str, tx, y, { size, fam: 'Ramabhadra', weight: 400, stroke: '#140E04', strokeW: size * 0.16, grad });
  line('అంతా', 390, 210, ['#FFFFFF', '#E9DFC9']);
  line('నా ప్రతిభేనా?', 650, 170, ['#FFE9A6', '#F5B935']);
})();
