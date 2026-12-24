import {createCanvas, save, BLUE} from './kit.mjs';
// printed membrane of the stethoscope: two fine rings and a dial of ticks, so the pulse can be seen
const N = 2048, c = createCanvas(N, N), x = c.getContext('2d'); x.fillStyle = '#F4F6FA'; x.fillRect(0, 0, N, N); x.translate(N / 2, N / 2); const R = N / 2;
const ring = (r, w, col) => { x.beginPath(); x.arc(0, 0, r * R, 0, 7); x.lineWidth = w; x.strokeStyle = col; x.stroke(); };
ring(.90, 26, BLUE); ring(.60, 7, '#9FB0C6'); ring(.30, 7, '#9FB0C6');
for (let i = 0; i < 72; i++) { const a = i * Math.PI / 36, big = i % 6 == 0; x.beginPath(); x.moveTo(Math.cos(a) * R * (big ? .70 : .755), Math.sin(a) * R * (big ? .70 : .755)); x.lineTo(Math.cos(a) * R * .82, Math.sin(a) * R * .82); x.lineWidth = big ? 15 : 7; x.strokeStyle = big ? BLUE : '#7E8FA8'; x.stroke(); }
save(c, 'tex/dia.png');
