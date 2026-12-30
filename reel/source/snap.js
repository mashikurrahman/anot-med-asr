// contact sheet: node snap.js <out.jpg> <beat from> <beat to> <step> [cols] [cell width]
const { chromium } = require('playwright'), fs = require('fs'), path = require('path'), { execFileSync } = require('child_process');
(async () => {
  const [out, a, b, st, cols = 6, cw = 640] = process.argv.slice(2), dir = path.join(__dirname, 'snap', path.basename(out, '.jpg')); fs.mkdirSync(dir, { recursive: true });
  const br = await chromium.launch({ args: ['--allow-file-access-from-files'] }), pg = await br.newPage({ viewport: { width: 1920, height: 1080 } }); pg.on('pageerror', e => console.log('PAGE ERROR', e.message, (e.stack || '').split('\n')[1])); pg.on('console', m => m.type() === 'error' && console.log('console', m.text()));
  await pg.goto('file://' + path.join(__dirname, 'index.html')); await pg.evaluate(() => window.ok); let n = 0;
  for (let q = +a; q < +b - 1e-9; q += +st) { await pg.evaluate(q => seek(q * BEAT), q); await pg.screenshot({ path: path.join(dir, String(n++).padStart(4, '0') + '.jpg'), type: 'jpeg', quality: 88 }); }
  await br.close(); const rows = Math.ceil(n / cols);
  execFileSync('ffmpeg', ['-v', 'error', '-y', '-framerate', '1', '-i', path.join(dir, '%04d.jpg'), '-frames:v', '1', '-vf', `trim=end_frame=${n},scale=${cw}:-1:flags=area,tile=${cols}x${rows}:padding=8:color=0x999999`, '-q:v', '3', out]); console.log(n, 'frames', cols + 'x' + rows);
})();
