// YouTube thumbnail: one big Telugu line beside a stamped COPY strategy card and a red warning.
(async function () {
  await Studio.loadFont('Ramabhadra', 'fonts/Ramabhadra-Regular.ttf', '400');
  await Studio.loadFont('Noto Sans Telugu', 'fonts/NotoSansTelugu-ExtraBold.ttf', '700');
  const L = globalThis.LIB, { W, H, C } = L;
  const ctx = document.getElementById('c').getContext('2d');
  L.bg(ctx, 2.0);
  const cx = 500, cy = 560;
  L.rays(ctx, cx, cy, 0, { alpha: 0.18, n: 24 });
  const sh = ctx.createLinearGradient(820, 0, W, 0); sh.addColorStop(0, 'rgba(8,8,14,0)'); sh.addColorStop(0.35, 'rgba(8,8,14,0.72)'); sh.addColorStop(1, 'rgba(8,8,14,0.85)');
  ctx.fillStyle = sh; ctx.fillRect(0, 0, W, H);
  L.glow(ctx, cx, cy, 480, '245,185,53', 0.45);
  L.glow(ctx, 700, 330, 300, '239,79,79', 0.45);
  // strategy card
  const w = 400, h = 500;
  ctx.save(); ctx.translate(cx, cy + 20); ctx.rotate(-0.1);
  ctx.shadowColor = 'rgba(0,0,0,0.6)'; ctx.shadowBlur = 40; ctx.shadowOffsetY = 16;
  ctx.fillStyle = '#F7F2E7'; L.rrect(ctx, -w / 2, -h / 2, w, h, 26); ctx.fill(); ctx.shadowColor = 'transparent';
  ctx.fillStyle = C.gold; L.rrect(ctx, -w / 2, -h / 2, w, h * 0.2, 26); ctx.fill(); ctx.fillRect(-w / 2, -h / 2 + h * 0.1, w, h * 0.1);
  L.txt(ctx, 'స్ట్రాటజీ', 0, -h / 2 + h * 0.105, { size: 46, weight: 700, color: '#2A1C05', shadow: false });
  ctx.fillStyle = '#C9C2B2';
  for (let i = 0; i < 4; i++) { const ry = -h / 2 + h * (0.33 + i * 0.16); ctx.beginPath(); ctx.arc(-w * 0.33, ry, 11, 0, 7); ctx.fill(); L.rrect(ctx, -w * 0.27, ry - 9, w * (i % 2 ? 0.55 : 0.68), 18, 6); ctx.fill(); }
  ctx.rotate(-0.22); ctx.strokeStyle = C.red; ctx.lineWidth = 12; L.rrect(ctx, -w * 0.4, 40, w * 0.8, 120, 16); ctx.stroke();
  L.txt(ctx, 'COPY', 0, 102, { size: 92, fam: 'Inter', weight: 900, color: C.red, shadow: false });
  ctx.restore();
  L.warn(ctx, 730, 300, 150, { rot: 0.12 });
  for (const [x, y, r] of [[200, 200, 22], [880, 820, 20], [180, 900, 16], [860, 130, 14]]) L.sparkle(ctx, x, y, r);
  const tx = 1440;
  const line = (s, y, size, grad) => L.txt(ctx, s, tx, y, { size, fam: 'Ramabhadra', weight: 400, stroke: '#140E04', strokeW: size * 0.16, grad });
  line('కాపీ', 400, 230, ['#FFFFFF', '#E9DFC9']);
  line('కొట్టొచ్చా?', 660, 200, ['#FF9C8C', '#E23B3B']);
})();
