import {createCanvas, text, width, save, fs, ramp, outC, INK} from './kit.mjs';
// floor lettering mask, vertical: 1 = ink. Covers x -1.75..1.75, y .35..2.75 world units at 600 px/unit
const u = 600, X0 = -1.75, Y1 = 2.75, c = createCanvas(3.5 * u, 2.4 * u), x = c.getContext('2d'), SZ = .60, LX = -1.46;
const L = [['Medicine', 0, 1.98, 4.2], ['starts', 0, 1.36, 4.62], ['with', 1, 1.36, 4.92], ['listening.', 0, .74, 5.08]];
// question sheet
const q = createCanvas(1024, 1448), y = q.getContext('2d'); y.fillStyle = '#fff'; y.fillRect(0, 0, 1024, 1448);
['What if the', 'paperwork', 'could listen?'].forEach((s, i) => text(y, s, 512, 640 + i * 150, 142, 'DispSB', INK, {track: -.035, align: 'center'})); save(q, 'tex/question.png');

fs.mkdirSync('tex/fa', {recursive: true});
for (let i = 96; i <= 141; i++) { x.fillStyle = '#000'; x.fillRect(0, 0, c.width, c.height); const sz = SZ * u; for (const [w, k, wy, t0] of L) { const e = i > 140 ? 1 : outC(ramp(i / 24, t0, t0 + .42), 4), cx = (LX - X0) * u + (k ? width(x, 'starts ', sz, 'DispSB', -.035) : 0), by = (Y1 - wy) * u; if (e <= 0) continue; x.save(); x.beginPath(); x.rect(cx - 10, by - sz * .86, width(x, w, sz, 'DispSB', -.035) + 20, sz * 1.13); x.clip(); text(x, w, cx, by + (1 - e) * sz * 1.15, sz, 'DispSB', '#fff', {track: -.035}); x.restore(); } if (i > 140) save(c, 'tex/floor.png'); else save(c, `tex/fa/${String(i).padStart(3, '0')}.jpg`, 94); }
console.log('widest', L.map(q => [q[0], (width(x, q[0], SZ, 'DispSB', -.035)).toFixed(2)]), width(x, 'starts with', SZ, 'DispSB', -.035));
