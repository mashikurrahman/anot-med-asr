import {createCanvas, GlobalFonts, loadImage, Path2D} from '@napi-rs/canvas'; import fs from 'fs'; import path from 'path'; import {fileURLToPath} from 'url';
const D = path.dirname(fileURLToPath(import.meta.url));
for (const [f, n] of [['InterDisplay-SemiBold.otf', 'DispSB'], ['InterDisplay-Bold.otf', 'DispB'], ['InterDisplay-Medium.otf', 'DispM'], ['Inter-Regular.otf', 'TxtR'], ['Inter-Medium.otf', 'TxtM'], ['Inter-SemiBold.otf', 'TxtSB'], ['Inter-Bold.otf', 'TxtB'], ['Montserrat-700.ttf', 'MontB'], ['Montserrat-600.ttf', 'MontSB']]) GlobalFonts.registerFromPath(`${D}/fonts/${f}`, n);
export {createCanvas, loadImage, Path2D, fs, D};
export const BLUE = '#006DFD', INK = '#0A1428', MUTE = '#6B7890', RULE = '#D5DDE8', PALE = '#E3EEFF';
export const clamp = (x, a = 0, b = 1) => Math.min(Math.max(x, a), b), ramp = (t, a, b) => clamp((t - a) / (b - a));
export const outC = (x, p = 3) => 1 - (1 - clamp(x)) ** p, inC = (x, p = 3) => clamp(x) ** p, io = (x, p = 3) => (x = clamp(x), x < .5 ? .5 * (2 * x) ** p : 1 - .5 * (2 - 2 * x) ** p), mix = (a, b, x) => a + (b - a) * x;
export function text(x, s, px, py, size, font = 'TxtR', color = INK, {track = 0, align = 'left', alpha = 1} = {}) { x.save(); x.globalAlpha *= alpha; x.font = `${size}px ${font}`; x.letterSpacing = `${track * size}px`; x.textAlign = align; x.fillStyle = color; x.fillText(s, px, py); x.restore(); }
export function width(x, s, size, font, track = 0) { x.save(); x.font = `${size}px ${font}`; x.letterSpacing = `${track * size}px`; const w = x.measureText(s).width; x.restore(); return w; }
export function wrap(x, s, size, font, W, track = 0) { const o = []; let l = ''; for (const w of s.split(' ')) { const q = l ? l + ' ' + w : w; if (width(x, q, size, font, track) > W && l) { o.push(l); l = w; } else l = q; } o.push(l); return o; }
export const rr = (x, a, b, w, h, r, c, s, lw) => { x.beginPath(); x.roundRect(a, b, w, h, r); if (c) { x.fillStyle = c; x.fill(); } if (s) { x.strokeStyle = s; x.lineWidth = lw || 2; x.stroke(); } };
export const line = (x, a, b, c, d, col = RULE, w = 2) => { x.beginPath(); x.moveTo(a, b); x.lineTo(c, d); x.strokeStyle = col; x.lineWidth = w; x.stroke(); };
export const save = (c, f, q) => fs.writeFileSync(f, f.endsWith('.jpg') ? c.toBuffer('image/jpeg', q || 93) : c.toBuffer('image/png'));
