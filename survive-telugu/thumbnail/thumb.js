// YouTube thumbnail: a rock balanced on a thin glass pillar in the wind, with one short Telugu line.
(async function () {
  await Studio.loadFont('Ramabhadra', 'fonts/Ramabhadra-Regular.ttf', '400');
  await Studio.loadFont('Noto Sans Telugu', 'fonts/NotoSansTelugu-ExtraBold.ttf', '700');
  const L = globalThis.LIB, { W, H, C } = L;
  const ctx = document.getElementById('c').getContext('2d');
  L.bg(ctx, 2.0);
  const x = 560, top = 470;
  // the glass pillar
  const g = ctx.createLinearGradient(x - 110, 0, x + 110, 0);
  g.addColorStop(0, 'rgba(200,220,255,0.15)'); g.addColorStop(0.35, 'rgba(235,243,255,0.6)'); g.addColorStop(1, 'rgba(200,220,255,0.15)');
  ctx.fillStyle = g; ctx.beginPath(); ctx.moveTo(x - 50, top); ctx.lineTo(x + 50, top); ctx.lineTo(x + 120, H + 10); ctx.lineTo(x - 120, H + 10); ctx.closePath(); ctx.fill();
  ctx.strokeStyle = 'rgba(230,240,255,0.7)'; ctx.lineWidth = 5; ctx.stroke();
  // wind
  ctx.strokeStyle = 'rgba(210,222,240,0.55)'; ctx.lineWidth = 8; ctx.lineCap = 'round';
  for (const [wx, wy, wl] of [[60, 260, 260], [120, 360, 200], [30, 470, 240], [150, 560, 160]]) { ctx.beginPath(); ctx.moveTo(wx, wy); ctx.quadraticCurveTo(wx + wl * 0.5, wy - 30, wx + wl, wy); ctx.stroke(); }
  // the tilted rock
  L.glow(ctx, x, top - 150, 420, '245,185,53', 0.55);
  ctx.save(); ctx.translate(x, top + 62); ctx.rotate(0.16);
  const rx = 230, ry = 150, R = [1, 0.86, 0.95, 0.8, 0.92, 1.05, 0.88, 0.97, 0.9, 1.02];
  const rg = ctx.createRadialGradient(-60, -ry - 50, 20, 0, -ry, rx); rg.addColorStop(0, '#E4DED2'); rg.addColorStop(1, '#5E5A64');
  ctx.fillStyle = rg; ctx.beginPath();
  for (let i = 0; i <= R.length; i++) { const a = (i % R.length) / R.length * Math.PI * 2, px = Math.cos(a) * rx * R[i % R.length], py = -ry + 4 + Math.sin(a) * ry * R[i % R.length] * (Math.sin(a) > 0 ? 0.75 : 1); i ? ctx.lineTo(px, py) : ctx.moveTo(px, py); }
  ctx.closePath(); ctx.fill(); ctx.restore();
  L.emoji(ctx, '💰', x - 10, top - 250, 150);
  L.emoji(ctx, '⚠️', x + 300, top - 60, 120);
  for (const [sx, sy, r] of [[300, 160, 20], [860, 200, 18], [980, 620, 22]]) L.sparkle(ctx, sx, sy, r);
  // right side text
  const sh = ctx.createLinearGradient(1050, 0, W, 0); sh.addColorStop(0, 'rgba(8,8,14,0)'); sh.addColorStop(0.3, 'rgba(8,8,14,0.75)'); sh.addColorStop(1, 'rgba(8,8,14,0.88)');
  ctx.fillStyle = sh; ctx.fillRect(1000, 0, W - 1000, H);
  const tx = 1470;
  const line = (str, y, size, grad) => L.txt(ctx, str, tx, y, { size, fam: 'Ramabhadra', weight: 400, stroke: '#140E04', strokeW: size * 0.16, grad });
  line('కాపాడుకోవడమే', 420, 140, ['#FFFFFF', '#E9DFC9']);
  line('కష్టం!', 680, 240, ['#FFE9A6', '#F5B935']);
})();
