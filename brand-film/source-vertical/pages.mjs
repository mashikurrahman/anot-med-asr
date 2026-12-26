import {createCanvas, loadImage, text, width, wrap, rr, line, save, INK, MUTE, RULE, BLUE, PALE, clamp, ramp, outC, inC, io, mix, D} from './kit.mjs';
export const FPS = 24, W = 1024, H = 1448, SC = 1.5;
const LOGO = await loadImage(`${D}/tex/logo_icon.png`), WORD = await loadImage(`${D}/tex/logo_word.png`);   // rasterised from the official SVG
const hex = c => [1, 3, 5].map(i => parseInt(c.slice(i, i + 2), 16)), mixc = (a, b, x) => { const A = hex(a), B = hex(b); return `rgb(${A.map((v, i) => Math.round(mix(v, B[i], x))).join(',')})`; };
// text that is written word by word: fresh ink is brand blue and dries to dark ink
export function write(x, lines, px, py, lh, size, font, t, t0, dur, col = INK) {
  const n = lines.join(' ').length; let k = 0;
  lines.forEach((l, i) => { let cx = px; for (const w of l.split(' ')) { const a = t0 + dur * k / n, q = ramp(t, a, a + .22); if (q > 0) text(x, w, cx, py + i * lh + (1 - outC(q)) * 10, size, font, mixc(BLUE, col, io(ramp(t, a + .3, a + 1.0), 2)), {alpha: outC(q)}); cx += width(x, w + ' ', size, font); k += w.length + 1; } });
}
export const FS = 68, LH = 78, NOTE = [ // heading y, text, start, duration
  ['SUBJECTIVE', 238, ['Shortness of breath on', 'exertion for 2 weeks.'], 37.35, 1.25], ['OBJECTIVE', 466, ['BP 152/94 mmHg.'], 40.75, .5],
  ['ASSESSMENT', 616, ['Essential hypertension,', 'above target.'], 41.6, 1.1], ['PLAN', 844, ['Increase lisinopril to', '20 mg daily.'], 43.1, .8]];
function check(x, px, py, s, q) { if (q <= 0) return; x.save(); x.translate(px, py); x.strokeStyle = BLUE; x.lineWidth = s * .2; x.lineCap = x.lineJoin = 'round'; const L1 = s * .42, L2 = s * .95, L = (L1 + L2) * q; x.beginPath(); x.moveTo(-s * .45, 0); const a = Math.min(1, L / L1); x.lineTo(mix(-s * .45, -s * .13, a), mix(0, s * .3, a)); if (L > L1) { const b = (L - L1) / L2; x.lineTo(mix(-s * .13, s * .5, b), mix(s * .3, -s * .38, b)); } x.stroke(); x.restore(); }
export function page(x, t) {
  x.fillStyle = '#fff'; x.fillRect(0, 0, W, H);
  // --- Meet Anot Health → letterhead
  const m = io(ramp(t, 34.75, 35.45), 4), iw = mix(640, 150, m), ih = iw * LOGO.height / LOGO.width, ix = mix((W - 640) / 2, 84, m), iy = mix(478, 62, m);
  const rv = io(ramp(t, 32.7, 33.6), 2.2);
  if (rv > 0) { x.save(); x.beginPath(); x.rect(ix - 4, iy - 10, iw * rv + 4, ih + 20); x.clip(); x.drawImage(LOGO, ix, iy, iw, ih); x.restore(); }
  const mt = ramp(t, 32.42, 32.85); if (mt > 0 && m < 1) { x.save(); x.beginPath(); x.rect(0, 330, W, 110); x.clip(); text(x, 'Meet', W / 2, 412 + (1 - outC(mt, 4)) * 110 - inC(ramp(t, 34.6, 34.95)) * 120, 92, 'DispSB', INK, {track: -.03, align: 'center'}); x.restore(); }
  const ww = mix(640, 236, m), wh = ww * WORD.height / WORD.width, wx = mix((W - 640) / 2, 256, m), wy = mix(478 + 640 * LOGO.height / LOGO.width + 62, 62 + 150 * LOGO.height / LOGO.width - 236 * WORD.height / WORD.width - 14, m), wr = ramp(t, 33.2, 33.8);
  if (wr > 0) { x.save(); x.beginPath(); x.rect(wx - 8, wy - 6, ww + 16, wh + 12); x.clip(); x.drawImage(WORD, wx, wy + (1 - outC(wr, 4)) * (wh + 12), ww, wh); x.restore(); }
  const hr = outC(ramp(t, 35.3, 35.9)); if (hr > 0) line(x, 84, 176, 84 + 856 * hr, 176, INK, 4);
  for (const [h, y, l, a, d] of NOTE) { const q = outC(ramp(t, a - .12, a + .2)); if (q > 0) text(x, h, 84, y + (1 - q) * 12, 34, 'TxtB', BLUE, {track: .09, alpha: q}); write(x, l, 84, y + 76, LH, FS, 'TxtM', t, a, d); }
  write(x, ['Follow up in 4 weeks.'], 84, 844 + 76 + LH * 2, LH, FS, 'TxtM', t, 46.95, .42);
  // --- shortcut
  const rs = ramp(t, 47.45, 47.6), txt = '.roscv'.slice(0, Math.floor(ramp(t, 47.7, 48.45) * 6.99));
  if (rs > 0) { const by = 1112; rr(x, 84, by, 430, 104, 20, `rgba(227,238,255,${outC(rs)})`); text(x, txt, 118, by + 71, 58, 'TxtSB', BLUE); const cw = width(x, txt, 58, 'TxtSB'); if (t < 48.7 || Math.floor(t * 2.4) % 2) rr(x, 122 + cw, by + 22, 6, 60, 2, BLUE); }
  // --- review ticks and signature block (after the page returns)
  if (t > 54.5) { x.fillStyle = '#fff'; x.fillRect(0, 1092, W, 356); line(x, 84, 1292, 800, 1292, INK, 4); text(x, 'Dr. Sarah Mitchell, MD', 84, 1356, 42, 'TxtM', MUTE); NOTE.forEach(([h, y], i) => check(x, 84 + width(x, h, 34, 'TxtB', .09) + 44, y - 11, 42, outC(ramp(t, 55.5 + i * .3125, 55.78 + i * .3125), 2))); }
}
export function team(x) { x.fillStyle = '#fff'; x.fillRect(0, 0, W, H); text(x, 'For your', 76, 222, 176, 'DispSB', INK, {track: -.045}); text(x, 'team.', 76, 392, 176, 'DispSB', BLUE, {track: -.045}); line(x, 84, 470, W - 84, 470, INK, 5);
  text(x, 'CLINICAL BRIEF', 84, 548, 30, 'TxtB', BLUE, {track: .09}); const r = [['Problem', ['Dyspnea on exertion, 2 weeks.']], ['Findings', ['BP 152/94 mmHg.']], ['Assessment', ['Essential hypertension,', 'above target.']], ['Plan', ['Lisinopril up to 20 mg daily.', 'Follow up in 4 weeks.']]]; let y = 640; for (const [h, l] of r) { text(x, h, 84, y, 32, 'TxtSB', MUTE); l.forEach((s, i) => text(x, s, 84, y + 58 + i * 62, 48, 'TxtM', INK)); y += 58 + l.length * 62 + 44; } }
export function patient(x) { x.fillStyle = '#fff'; x.fillRect(0, 0, W, H); text(x, 'For your', 76, 222, 176, 'DispSB', INK, {track: -.045}); text(x, 'patient.', 76, 392, 176, 'DispSB', BLUE, {track: -.045}); line(x, 84, 462, W - 84, 462, INK, 5);
  text(x, 'PATIENT SUMMARY', 84, 534, 34, 'TxtB', BLUE, {track: .09}); let y = 612; for (const [h, l] of [['What we found', ['Your blood pressure is higher', 'than we would like.']], ['What happens next', ['Your lisinopril dose goes up', 'to 20 mg, once a day.', 'Come back in 4 weeks.']]]) { text(x, h, 84, y, 42, 'TxtSB', MUTE); l.forEach((s, i) => text(x, s, 84, y + 70 + i * 70, 60, 'TxtM', INK)); y += 70 + (l.length - 1) * 70 + 86; } }
const PAN = [['Constitutional', 'No fever or weight loss.'], ['Cardiovascular', 'No chest pain or palpitations.'], ['Respiratory', 'Short of breath on exertion.']];
export function strip(x) { // three rows, 1080 x 270 each; the lowest one is nearest the shortcut
  x.fillStyle = '#fff'; x.fillRect(0, 0, 1080, 810); PAN.forEach(([h, l], i) => { const y = i * 270; text(x, h, 64, y + 100, 46, 'TxtB', BLUE); text(x, l, 64, y + 190, 64, 'TxtM', INK); if (i) line(x, 64, y, 1016, y, RULE, 3); }); }
export const CHIPS = [['Follow-up', 232], ['Referral', 200], ['Lab results', 246], ['Plan', 130]];
export function chip(x, i) { const [s, w] = CHIPS[i]; x.fillStyle = BLUE; x.fillRect(0, 0, w * 3, 90 * 3); text(x, s, w * 1.5, 90 * 1.5 + 41, 114, 'TxtSB', '#fff', {align: 'center'}); }
// ---------- floor lettering mask, vertical (white = lettering), above the page ----------
export const FM = {x0: -1.6, y1: 3.2, w: 3.2, h: 1.8, u: 600}, LX = -1.2;
const words = (x, l, wx, wy, size, font, t, t0, step, out) => { const u = FM.u; let k = 0; l.forEach((s, i) => { let cx = (wx - FM.x0) * u; const by = (FM.y1 - wy + i * size * 1.16) * u, sz = size * u; for (const w of s.split(' ')) { const a = Array.isArray(step) ? step[k] : t0 + k * step, q = outC(ramp(t, a, a + .42), 4), o = inC(ramp(t, out + k * .02, out + .22 + k * .02), 2.4); if (q > 0 && o < 1) { x.save(); x.beginPath(); x.rect(cx - 6, by - sz * .86, width(x, w, sz, font, -.03) + 14, sz * 1.13); x.clip(); text(x, w, cx, by + (1 - q) * sz * 1.15 - o * sz * 1.15, sz, font, '#fff', {track: -.03}); x.restore(); } cx += width(x, w + ' ', sz, font, -.03); k++; } }); };
const T = (a, d, n) => Array.from({length: n}, (_, i) => a + d * i / n);
export const TALK = [ // speaker, lines, word times (taken from the recorded voices), out
  ['Patient', ['\u201CI get winded', 'on the stairs.', 'Two weeks now.\u201D'], [35.98, 36.08, 36.22, 36.6, 36.72, 36.86, 37.5, 37.85, 38.1], 38.5],
  ['Doctor', ['\u201CYour blood', 'pressure is', '152 over 94.\u201D'], [38.75, 38.82, 39.0, 39.42, 39.64, 40.42, 40.72], 41.2],
  ['Doctor', ['\u201CLet\u2019s increase', 'the lisinopril', 'to 20 milligrams.\u201D'], [41.45, 41.7, 42.02, 42.28, 42.84, 43.08, 43.42], 43.75]];
export function floor(x, t) { x.fillStyle = '#000'; x.fillRect(0, 0, FM.w * FM.u, FM.h * FM.u); const u = FM.u;
  for (const [who, l, w, o] of TALK) { if (t < w[0] - .3 || t > o + .7) continue; const a = outC(ramp(t, w[0] - .3, w[0]), 3) * (1 - ramp(t, o, o + .2)), px = (LX - FM.x0) * u, py = (FM.y1 - 3.115) * u, tw = width(x, who, 72, 'TxtSB') + 68; if (a > 0) { x.save(); x.globalAlpha = a; rr(x, px, py, tw * mix(.6, 1, a), 108, 54, '#fff'); text(x, who, px + 34, py + 79, 72, 'TxtSB', '#000', {alpha: a}); x.restore(); } words(x, l, LX, 2.665, .265, 'DispM', t, 0, w, o); }
  const H = (l, a, o, s, y = 2.5) => words(x, l, LX, y, s, 'DispSB', t, a, .09, o);
  H(['Just talk.', 'It listens.'], 34.72, 35.72, .40, 2.52); H(['It drafts a', 'structured note.'], 43.98, 45.2, .335, 2.56); H(['Missed', 'something?', 'Add it.'], 45.45, 47.3, .31, 2.62); H(['Type a dot.', 'Expand it', 'instantly.'], 47.55, 49.75, .31, 2.62);
  words(x, ['You review.', 'You sign.'], LX, 2.54, .42, 'DispSB', t, 0, [55.15, 55.3, 56.1, 56.25], 99); }
