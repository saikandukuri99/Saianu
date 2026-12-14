// YouTube thumbnail: one big Telugu line beside the LUCK / RISK coin.
(async function () {
  await Studio.loadFont('Ramabhadra', 'fonts/Ramabhadra-Regular.ttf', '400');
  await Studio.loadFont('Noto Sans Telugu', 'fonts/NotoSansTelugu-ExtraBold.ttf', '700');
  const L = globalThis.LIB, { W, H, C } = L;
  const ctx = document.getElementById('c').getContext('2d');
  const t = 2.0;
  L.bg(ctx, t);
  // warm light behind the coin, cool red behind the risk coin
  const cx = 520, cy = 560;
  L.rays(ctx, cx, cy, 0, { alpha: 0.2, n: 24 });
  // darken the right side so the words pop
  const sh = ctx.createLinearGradient(820, 0, W, 0); sh.addColorStop(0, 'rgba(8,8,14,0)'); sh.addColorStop(0.35, 'rgba(8,8,14,0.72)'); sh.addColorStop(1, 'rgba(8,8,14,0.85)');
  ctx.fillStyle = sh; ctx.fillRect(0, 0, W, H);
  L.glow(ctx, cx, cy, 520, '245,185,53', 0.55);
  L.glow(ctx, 330, 300, 260, '239,79,79', 0.35);
  // small red RISK coin peeking behind, big gold LUCK coin in front
  { // red RISK coin: a plain disc with a big '!' (a triangle here reads like a play button)
    const rx = 290, ry = 300, r = 160;
    ctx.fillStyle = '#8E2B2B'; ctx.beginPath(); ctx.arc(rx - 10, ry + 8, r, 0, 7); ctx.fill();
    const g = ctx.createRadialGradient(rx - r * 0.3, ry - r * 0.35, r * 0.1, rx, ry, r);
    g.addColorStop(0, '#FFB3A3'); g.addColorStop(0.6, '#E25B4B'); g.addColorStop(1, '#A33228');
    ctx.fillStyle = g; ctx.beginPath(); ctx.arc(rx, ry, r, 0, 7); ctx.fill();
    ctx.strokeStyle = 'rgba(110,25,20,0.6)'; ctx.lineWidth = 8; ctx.beginPath(); ctx.arc(rx, ry, r * 0.84, 0, 7); ctx.stroke();
    L.txt(ctx, '!', rx - 40, ry - 10, { size: 170, fam: 'Inter', weight: 900, color: '#FFF1E8', shadow: false });
  }
  L.coin(ctx, cx, cy, 330, 0.28);
  for (const [x, y, r] of [[860, 260, 26], [190, 820, 20], [880, 860, 18], [700, 170, 14]]) L.sparkle(ctx, x, y, r);
  // the one line of text: two stacked words, heavy outline for small-size legibility
  const tx = 1440;
  const line = (s, y, size, grad) => {
    L.txt(ctx, s, tx, y, { size, fam: 'Ramabhadra', weight: 400, stroke: '#140E04', strokeW: size * 0.16, shadow: true, grad, color: C.ink });
  };
  line('విజయం', 420, 200, ['#FFFFFF', '#E9DFC9']);
  line('అదృష్టమా?', 670, 220, ['#FFE9A6', '#F5B935']);
})();
