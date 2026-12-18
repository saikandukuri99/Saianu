// YouTube thumbnail: a runner chasing a glowing number down an endless road, one big Telugu question.
(async function () {
  await Studio.loadFont('Ramabhadra', 'fonts/Ramabhadra-Regular.ttf', '400');
  await Studio.loadFont('Noto Sans Telugu', 'fonts/NotoSansTelugu-ExtraBold.ttf', '700');
  const L = globalThis.LIB, { W, H, C } = L;
  const ctx = document.getElementById('c').getContext('2d');
  L.bg(ctx, 2.0);
  const cx = 560, hy = 170, by = H;
  // road
  const g = ctx.createLinearGradient(0, hy, 0, by); g.addColorStop(0, '#0E0E12'); g.addColorStop(1, '#2A2933');
  ctx.fillStyle = g; ctx.beginPath(); ctx.moveTo(cx - 30, hy); ctx.lineTo(cx + 30, hy); ctx.lineTo(cx + 760, by); ctx.lineTo(cx - 760, by); ctx.closePath(); ctx.fill();
  ctx.strokeStyle = 'rgba(232,227,216,0.4)'; ctx.lineWidth = 5; ctx.beginPath(); ctx.moveTo(cx - 30, hy); ctx.lineTo(cx - 760, by); ctx.moveTo(cx + 30, hy); ctx.lineTo(cx + 760, by); ctx.stroke();
  for (let i = 0; i < 8; i++) { const p0 = (i / 8) ** 2, p1 = ((i + 0.45) / 8) ** 2, y0 = hy + (by - hy) * p0, y1 = hy + (by - hy) * p1, w0 = 2 + 22 * p0, w1 = 2 + 22 * p1;
    ctx.fillStyle = `rgba(245,185,53,${0.3 + 0.6 * p0})`; ctx.beginPath(); ctx.moveTo(cx - w0 / 2, y0); ctx.lineTo(cx + w0 / 2, y0); ctx.lineTo(cx + w1 / 2, y1); ctx.lineTo(cx - w1 / 2, y1); ctx.fill(); }
  // the number that keeps running away
  L.glow(ctx, cx, 330, 330, '245,185,53', 0.7);
  L.txt(ctx, '₹25Cr', cx, 330, { size: 170, fam: 'Inter', weight: 800, grad: ['#FFF1C2', '#F0A722'], stroke: '#1A1206', strokeW: 10 });
  L.txt(ctx, '→ ₹100Cr?', cx + 40, 180, { size: 54, fam: 'Inter', weight: 800, color: 'rgba(245,185,53,0.55)' });
  // runner (back view, mid-stride)
  ctx.save(); ctx.translate(cx, 1020); ctx.scale(3.1, 3.1); ctx.strokeStyle = '#ECE8DE'; ctx.fillStyle = '#ECE8DE'; ctx.lineCap = 'round'; ctx.lineJoin = 'round';
  ctx.lineWidth = 15; ctx.beginPath(); ctx.moveTo(0, -42); ctx.lineTo(-16, -20); ctx.lineTo(-10, 0); ctx.moveTo(0, -42); ctx.lineTo(14, -24); ctx.lineTo(26, -14); ctx.stroke();
  ctx.lineWidth = 28; ctx.beginPath(); ctx.moveTo(0, -42); ctx.lineTo(4, -80); ctx.stroke();
  ctx.lineWidth = 12; ctx.beginPath(); ctx.moveTo(4, -76); ctx.lineTo(-18, -60); ctx.lineTo(-24, -72); ctx.moveTo(4, -76); ctx.lineTo(22, -62); ctx.lineTo(30, -74); ctx.stroke();
  ctx.beginPath(); ctx.arc(6, -106, 18, 0, 7); ctx.fill(); ctx.restore();
  for (const [x, y, r] of [[200, 220, 20], [960, 300, 18], [140, 640, 16]]) L.sparkle(ctx, x, y, r);
  // right side text
  const sh = ctx.createLinearGradient(1050, 0, W, 0); sh.addColorStop(0, 'rgba(8,8,14,0)'); sh.addColorStop(0.3, 'rgba(8,8,14,0.75)'); sh.addColorStop(1, 'rgba(8,8,14,0.88)');
  ctx.fillStyle = sh; ctx.fillRect(1000, 0, W - 1000, H);
  const tx = 1500;
  const line = (str, y, size, grad) => L.txt(ctx, str, tx, y, { size, fam: 'Ramabhadra', weight: 400, stroke: '#140E04', strokeW: size * 0.16, grad });
  line('ఎంత ఉంటే', 420, 170, ['#FFFFFF', '#E9DFC9']);
  line('చాలు?', 660, 230, ['#FFE9A6', '#F5B935']);
})();
