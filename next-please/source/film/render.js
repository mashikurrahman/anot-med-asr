// node render.js <out dir> <scale> <sub-frames> <workers> <w|v> [from] [to]   60 fps, 30 frames per beat. Sub-frames are averaged into real motion blur.
const { chromium } = require('playwright'), { spawn } = require('child_process'), fs = require('fs'), path = require('path');
// the browser can silently ignore a size, so read the real size from every JPEG
const size = b => { let i = 2; while (i < b.length) { const m = b[i + 1], l = b.readUInt16BE(i + 2); if (m >= 0xC0 && m <= 0xC3) return b.readUInt16BE(i + 7) + 'x' + b.readUInt16BE(i + 5); i += 2 + l; } };
(async () => {
  const [out, sc, sub, nw, fmt, f0 = 0, f1 = 1920] = process.argv.slice(2).map((v, i) => i && i !== 4 ? +v : v), v = fmt === 'v', W = (v ? 1080 : 1920) * sc, H = (v ? 1920 : 1080) * sc, CH = 60, SH = .48; fs.mkdirSync(out, { recursive: true });
  const jobs = []; for (let f = f0; f < f1; f += CH) jobs.push([f, Math.min(f1, f + CH)]); const t0 = Date.now(); let done = 0;
  await Promise.all(Array.from({ length: nw }, async () => {
    const br = await chromium.launch({ args: ['--allow-file-access-from-files'] }), pg = await br.newPage({ viewport: { width: W, height: H } }); pg.on('pageerror', e => { console.log('PAGE ERROR', e.message); }); await pg.goto('file://' + path.join(__dirname, 'index.html') + (v ? '?v' : '')); await pg.evaluate(() => window.ok);
    await pg.evaluate(([k, w, h]) => { for (const e of [document.documentElement, document.body]) { e.style.width = w + 'px'; e.style.height = h + 'px'; e.style.overflow = 'hidden'; } stage.style.transformOrigin = '0 0'; stage.style.transform = k === 1 ? 'none' : `scale(${k})`; }, [sc, W, H]); const cd = await pg.context().newCDPSession(pg); let j;
    while ((j = jobs.shift())) {
      const [a, b] = j, name = path.join(out, String(a).padStart(5, '0') + '.mkv'); if (fs.existsSync(name + '.ok')) { done++; continue; }
      const bl = sub > 1 ? `tmix=frames=${sub},select=eq(mod(n\\,${sub})\\,${sub - 1}),` : '', ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-c:v', 'mjpeg', '-framerate', String(60 * sub), '-i', '-', '-vf', `${bl}setpts=N/60/TB,scale=in_color_matrix=bt601:in_range=pc:out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int+bicubic,format=yuv420p`, '-r', '60', '-c:v', 'libx264', '-preset', 'ultrafast', '-qp', sc < 1 ? '16' : '0', '-threads', '2', name], { stdio: ['pipe', 'inherit', 'inherit'] }), end = new Promise(r => ff.on('close', r));
      for (let f = a; f < b; f++) for (let k = 0; k < sub; k++) { await pg.evaluate(t => { seek(t); }, (f + SH * k / sub) / 60); const { data } = await cd.send('Page.captureScreenshot', { format: 'jpeg', quality: 96, optimizeForSpeed: true }), buf = Buffer.from(data, 'base64'); if (size(buf) !== `${W}x${H}`) throw new Error('capture is ' + size(buf)); if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r)); }
      ff.stdin.end(); await end; fs.writeFileSync(name + '.ok', ''); done++; if (done % 8 === 0) console.log(done, 'parts', ((Date.now() - t0) / 1000).toFixed(0) + ' s');
    } await br.close();
  }));
  fs.writeFileSync(path.join(out, 'list.txt'), fs.readdirSync(out).filter(f => f.endsWith('.mkv')).sort().map(f => `file '${f}'`).join('\n')); console.log('rendered in', ((Date.now() - t0) / 1000).toFixed(0), 's');
})();
