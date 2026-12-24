import {createCanvas, text, width, save, fs, ramp, outC, INK} from './kit.mjs';
// floor lettering mask: 1 = ink. Covers x -3.2..0.2, y -0.9..0.8 world units at 640 px/unit
const u = 640, c = createCanvas(3.4 * u, 1.7 * u), x = c.getContext('2d'); x.fillStyle = '#000'; x.fillRect(0, 0, c.width, c.height);
const T = (s, wx, wy, size) => text(x, s, (wx + 3.2) * u, (.8 - wy) * u, size * u, 'DispSB', '#fff', {track: -.03});
T('Medicine starts', -2.92, .16, .39); T('with listening.', -2.92, -.30, .39); save(c, 'tex/floor.png');
// question sheet
const q = createCanvas(1024, 1448), y = q.getContext('2d'); y.fillStyle = '#fff'; y.fillRect(0, 0, 1024, 1448);
['What if the', 'paperwork', 'could listen?'].forEach((s, i) => text(y, s, 512, 640 + i * 150, 142, 'DispSB', INK, {track: -.035, align: 'center'})); save(q, 'tex/question.png');

fs.mkdirSync('tex/fa', {recursive: true});
for (let i = 96; i <= 140; i++) { x.fillStyle = '#000'; x.fillRect(0, 0, c.width, c.height); const sz = .39 * u; for (const [w, wx, wy, t0] of [['Medicine', 0, .16, 4.2], ['starts', 1, .16, 4.62], ['with', 0, -.30, 4.92], ['listening.', 1, -.30, 5.08]]) { const e = outC(ramp(i / 24, t0, t0 + .42), 4), cx = (-2.92 + 3.2) * u + (wx ? width(x, (wy > 0 ? 'Medicine ' : 'with '), sz, 'DispSB', -.03) : 0), by = (.8 - wy) * u; if (e <= 0) continue; x.save(); x.beginPath(); x.rect(cx - 10, by - sz * .86, width(x, w, sz, 'DispSB', -.03) + 20, sz * 1.13); x.clip(); text(x, w, cx, by + (1 - e) * sz * 1.15, sz, 'DispSB', '#fff', {track: -.03}); x.restore(); } save(c, `tex/fa/${String(i).padStart(3, '0')}.jpg`, 94); }
