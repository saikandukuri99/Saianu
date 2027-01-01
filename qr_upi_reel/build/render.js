// usage: node render.js <scale> <fps> <startFrame> <endFrame> <out.mp4|dir-for-stills> [stills t1,t2,..]
const { chromium } = require('/opt/node-tools/node_modules/playwright');
const { spawn } = require('child_process');
const fs = require('fs');
(async () => {
  const [scale, fps, f0, f1, out, stills] = process.argv.slice(2);
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const W = Math.round(1080 * +scale), H = Math.round(1920 * +scale);
  const p = await b.newPage({ viewport: { width: W, height: H } });
  p.on('console', (m) => { const s = m.text(); if (!s.includes('GL Driver')) console.log('[page]', s); });
  p.on('pageerror', (e) => console.log('PAGEERR', e.message));
  await p.goto(`http://localhost:8765/qr_upi_reel/build/web/index.html?s=${scale}`);
  await p.waitForFunction('window.ready || window.bootError', null, { timeout: 600000 });
  const be = await p.evaluate(() => window.bootError); if (be) { console.log('boot failed', be); process.exit(1); }
  if (stills) {
    for (const t of stills.split(',')) {
      const d = await p.evaluate((t) => window.renderFrame(t, 0.92), +t);
      fs.writeFileSync(`${out}/st_${t}.jpg`, Buffer.from(d.split(',')[1], 'base64'));
      console.log('still', t);
    }
    await b.close(); return;
  }
  const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', fps, '-c:v', 'mjpeg', '-i', '-', '-vf', 'scale=1080:1920:flags=lanczos', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '-r', fps, out]);
  const t0 = Date.now();
  for (let f = +f0; f < +f1; f++) {
    const d = await p.evaluate((t) => window.renderFrame(t, 0.93), f / +fps);
    const buf = Buffer.from(d.split(',')[1], 'base64');
    if (!ff.stdin.write(buf)) await new Promise((r) => ff.stdin.once('drain', r));
    if ((f - f0) % 30 === 0) console.log(out, f, ((Date.now() - t0) / (f - f0 + 1)).toFixed(0), 'ms/f');
  }
  ff.stdin.end(); await new Promise((r) => ff.on('close', r)); await b.close(); console.log('done', out);
})();
