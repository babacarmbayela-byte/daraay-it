// node render.js ASSETS SORTIE.mp4        -> vidéo muette 1080x1920 30 i/s
// node render.js ASSETS DOSSIER 3 9 20    -> images fixes aux instants donnés
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const fs = require('fs'), path = require('path');
(async () => {
  const [A, out, ...times] = process.argv.slice(2);
  fs.copyFileSync(path.join(process.env.PROJET || __dirname, 'scene.html'), path.join(A, 'scene.html'));
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
  page.on('pageerror', e => { console.error(e.message); process.exit(1); });
  await page.goto('file://' + path.resolve(A, 'scene.html'));
  await page.evaluate(() => window.ready);
  const frames = await page.evaluate(() => TL.cuts[TL.cuts.length - 1] * 30);
  if (times.length) {
    for (const t of times) { await page.evaluate(t => render(t), +t); await page.screenshot({ path: `${out}/t${t}.png` }); }
  } else {
    const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-r', '30', '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', out], { stdio: ['pipe', 'inherit', 'inherit'] });
    for (let f = 0; f < frames; f++) {
      await page.evaluate(t => render(t), f / 30);
      const img = await page.screenshot({ type: 'jpeg', quality: 93 });
      if (!ff.stdin.write(img)) await new Promise(r => ff.stdin.once('drain', r));
    }
    ff.stdin.end(); await new Promise(r => ff.on('close', r));
  }
  await browser.close();
})();
