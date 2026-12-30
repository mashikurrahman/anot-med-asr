// node render.js <out dir> <scale 1|2> <sub-frames> <workers> [from frame] [to frame]   60 fps, 35 frames per beat
const { chromium } = require('playwright'), { spawn } = require('child_process'), fs = require('fs'), path = require('path');
// the browser can silently ignore a scale factor, so read the real size from every JPEG
const size = b => { let i = 2; while (i < b.length) { const m = b[i + 1], l = b.readUInt16BE(i + 2); if (m >= 0xC0 && m <= 0xC3) return b.readUInt16BE(i + 7) + 'x' + b.readUInt16BE(i + 5); i += 2 + l; } };
(async () => {
  const [out, sc, sub, nw, f0 = 0, f1 = 2380] = process.argv.slice(2).map((v, i) => i ? +v : v), CH = 70, SH = .48; fs.mkdirSync(out, { recursive: true }); const jobs = []; for (let f = f0; f < f1; f += CH) jobs.push([f, Math.min(f1, f + CH)]); const t0 = Date.now(); let done = 0;
  await Promise.all(Array.from({ length: nw }, async () => {
    const br = await chromium.launch(), pg = await br.newPage({ viewport: { width: 1920 * sc, height: 1080 * sc } }); pg.on('pageerror', e => console.log('PAGE ERROR', e.message)); await pg.goto('file://' + path.join(__dirname, 'index.html')); await pg.evaluate(() => window.ok); await pg.evaluate(k => { for (const e of [document.documentElement, document.body]) { e.style.width = 1920 * k + 'px'; e.style.height = 1080 * k + 'px'; } stage.style.transformOrigin = '0 0'; stage.style.transform = k === 1 ? 'none' : `scale(${k})`; }, sc); const cd = await pg.context().newCDPSession(pg); let j;
    while ((j = jobs.shift())) {
      const [a, b] = j, name = path.join(out, String(a).padStart(5, '0') + '.mkv'), ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-c:v', 'mjpeg', '-framerate', String(60 * sub), '-i', '-', '-vf', `tmix=frames=${sub},select=eq(mod(n\\,${sub})\\,${sub - 1}),setpts=N/60/TB,scale=in_color_matrix=bt601:in_range=pc:out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int+bicubic,format=yuv420p`, '-r', '60', '-c:v', 'libx264', '-preset', 'ultrafast', '-qp', '0', '-threads', '2', name], { stdio: ['pipe', 'inherit', 'inherit'] }), end = new Promise(r => ff.on('close', r));
      for (let f = a; f < b; f++) for (let k = 0; k < sub; k++) { await pg.evaluate(t => { seek(t); }, (f + SH * k / sub) / 60); const { data } = await cd.send('Page.captureScreenshot', { format: 'jpeg', quality: 96, optimizeForSpeed: true }); const buf = Buffer.from(data, 'base64'); if (size(buf) !== `${1920 * sc}x${1080 * sc}`) throw new Error('capture is ' + size(buf)); if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r)); }
      ff.stdin.end(); await end; done++; if (done % 6 === 0) console.log(done, 'parts', ((Date.now() - t0) / 1000).toFixed(0) + ' s');
    } await br.close();
  }));
  fs.writeFileSync(path.join(out, 'list.txt'), fs.readdirSync(out).filter(f => f.endsWith('.mkv')).sort().map(f => `file '${f}'`).join('\n')); console.log('rendered in', ((Date.now() - t0) / 1000).toFixed(0), 's');
})();
