// YouTube thumbnail: a compounding curve that stays flat for years, then shoots up, with one short Telugu line.
(async function () {
  await Studio.loadFont('Ramabhadra', 'fonts/Ramabhadra-Regular.ttf', '400');
  await Studio.loadFont('Noto Sans Telugu', 'fonts/NotoSansTelugu-ExtraBold.ttf', '700');
  const L = globalThis.LIB, { W, H, C } = L;
  const ctx = document.getElementById('c').getContext('2d');
  L.bg(ctx, 2.0);
  const gx = 110, gy = 930, gw = 900, gh = 800, K = 5.2, ex = (f) => (Math.exp(K * f) - 1) / (Math.exp(K) - 1);
  // axes
  ctx.strokeStyle = 'rgba(232,227,216,0.5)'; ctx.lineWidth = 6; ctx.lineCap = 'round';
  ctx.beginPath(); ctx.moveTo(gx, gy - gh); ctx.lineTo(gx, gy); ctx.lineTo(gx + gw + 40, gy); ctx.stroke();
  // the quiet years, boxed
  ctx.save(); ctx.fillStyle = 'rgba(160,160,175,0.12)'; ctx.strokeStyle = 'rgba(200,200,210,0.6)'; ctx.lineWidth = 4; ctx.setLineDash([18, 12]);
  L.rrect(ctx, gx + 10, gy - 170, gw * 0.55, 160, 18); ctx.fill(); ctx.stroke(); ctx.restore();
  L.txt(ctx, '10 ఏళ్లు... 😐', gx + gw * 0.28, gy - 215, { size: 54, weight: 700, color: '#D8D3C6' });
  // the curve
  L.glow(ctx, gx + gw, gy - gh, 380, '245,185,53', 0.75);
  ctx.save(); ctx.shadowColor = 'rgba(255,200,80,1)'; ctx.shadowBlur = 40; ctx.strokeStyle = C.gold; ctx.lineWidth = 22; ctx.lineJoin = 'round';
  ctx.beginPath(); for (let i = 0; i <= 120; i++) { const f = i / 120, x = gx + gw * f, y = gy - 20 - (gh - 40) * ex(f); i ? ctx.lineTo(x, y) : ctx.moveTo(x, y); } ctx.stroke(); ctx.restore();
  L.emoji(ctx, '🚀', gx + gw + 10, gy - gh - 10, 150);
  L.txt(ctx, '₹₹₹', gx + gw - 230, gy - gh + 120, { size: 90, fam: 'Inter', weight: 800, grad: ['#FFF1C2', '#F0A722'], stroke: '#1A1206', strokeW: 8 });
  for (const [x, y, r] of [[300, 220, 20], [760, 300, 18], [980, 520, 22], [1050, 120, 16]]) L.sparkle(ctx, x, y, r);
  // right side text
  const sh = ctx.createLinearGradient(1100, 0, W, 0); sh.addColorStop(0, 'rgba(8,8,14,0)'); sh.addColorStop(0.3, 'rgba(8,8,14,0.75)'); sh.addColorStop(1, 'rgba(8,8,14,0.88)');
  ctx.fillStyle = sh; ctx.fillRect(1050, 0, W - 1050, H);
  const tx = 1520;
  const line = (str, y, size, grad) => L.txt(ctx, str, tx, y, { size, fam: 'Ramabhadra', weight: 400, stroke: '#140E04', strokeW: size * 0.16, grad });
  line('ఓపికే', 410, 220, ['#FFFFFF', '#E9DFC9']);
  line('సంపద!', 680, 230, ['#FFE9A6', '#F5B935']);
})();
