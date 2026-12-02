// usage: node cap.js <port> stills t1,t2,...   |   node cap.js <port> video <worker> <workers> <outfile>
const { chromium } = require('playwright');
const { spawn } = require('child_process');
(async () => {
  const [port, mode, a, b, out] = process.argv.slice(2);
  const browser = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const page = await browser.newPage({ viewport: { width: 1920, height: 1080 } });
  page.on('console', m => { if (m.type() === 'error') console.error('PAGE', m.text()); });
  page.on('pageerror', e => console.error('PAGEERR', e.message));
  await page.goto(`http://127.0.0.1:${port}/index.html`);
  await page.waitForFunction('window.READY === true', null, { timeout: 120000 });
  if (mode === 'stills') {
    for (const t of a.split(',').map(Number)) {
      await page.evaluate(t => window.renderAt(t), t);
      await page.screenshot({ path: `stills/s${t.toFixed(2).padStart(6, '0')}.jpg`, type: 'jpeg', quality: 85 });
    }
  } else {
    const FPS = 30, total = await page.evaluate(() => 0) ;
    const nf = parseInt(process.env.NF), wi = +a, wn = +b;
    const f0 = Math.floor(nf * wi / wn), f1 = Math.floor(nf * (wi + 1) / wn);
    const ff = spawn('ffmpeg', ['-y', '-v', 'error', '-f', 'image2pipe', '-c:v', 'mjpeg', '-r', String(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', '-r', String(FPS), out]);
    for (let f = f0; f < f1; f++) {
      await page.evaluate(t => window.renderAt(t), f / FPS);
      const buf = await page.screenshot({ type: 'jpeg', quality: 93 });
      if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
      if ((f - f0) % 100 === 0) console.log(`w${wi} ${f - f0}/${f1 - f0}`);
    }
    ff.stdin.end(); await new Promise(r => ff.on('close', r));
  }
  await browser.close();
})();
