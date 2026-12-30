// The Dot: a time-driven film. Everything on screen is a pure function of the time in seconds.
const BEAT = 35 / 60, W = 1920, H = 1080, BLUE = '#006DFD', WHITE = '#FFFFFF', INK = '#0B0D12', TINT = '#E3EEFF', PALE = '#F1F4F8', MUTE = '#8A94A6';
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), mix = (a, b, x) => a + (b - a) * x, seg = (q, a, b) => clamp((q - a) / (b - a));
const E = {
  lin: x => x, out: x => 1 - Math.pow(1 - x, 3), out5: x => 1 - Math.pow(1 - x, 5), expo: x => x >= 1 ? 1 : 1 - Math.pow(2, -10 * x), in: x => x * x * x, in5: x => x ** 5, inexpo: x => x <= 0 ? 0 : Math.pow(2, 10 * x - 10),
  io: x => x < .5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2, io5: x => x < .5 ? 16 * x ** 5 : 1 - Math.pow(-2 * x + 2, 5) / 2, sine: x => .5 - .5 * Math.cos(Math.PI * x),
  back: x => 1 + 2.9 * Math.pow(x - 1, 3) + 1.9 * Math.pow(x - 1, 2), back2: x => 1 + 4.2 * Math.pow(x - 1, 3) + 3.2 * Math.pow(x - 1, 2),
  el: x => x <= 0 ? 0 : x >= 1 ? 1 : Math.pow(2, -9 * x) * Math.sin((x * 9 - .75) * (2 * Math.PI) / 3.2) + 1,
};
const tw = (q, a, b, e = E.out) => e(seg(q, a, b)), pulse = (q, at, k = 9) => q < at ? 0 : Math.exp(-(q - at) * k);
const rnd = s => { let x = Math.sin(s * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
const stage = document.getElementById('stage'), camEl = document.getElementById('cam'), dotEl = document.getElementById('dot'), hudL = document.getElementById('hudL'), hudR = document.getElementById('hudR');
const css = (el, o) => { for (const k in o) k.startsWith('--') ? el.style.setProperty(k, o[k]) : el.style[k] = typeof o[k] === 'number' && !['opacity', 'zIndex', 'fontWeight', 'lineHeight', 'flex'].includes(k) ? o[k] + 'px' : o[k]; return el; };
const add = (p, tag, cls, o = {}, html) => { const e = document.createElement(tag); if (cls) e.className = cls; css(e, o); if (html !== undefined) e.innerHTML = html; p.appendChild(e); return e; };
const NS = 'http://www.w3.org/2000/svg', svg = (p, o = {}) => { const s = document.createElementNS(NS, 'svg'); s.setAttribute('viewBox', `0 0 ${W} ${H}`); css(s, { position: 'absolute', left: 0, top: 0, width: W, height: H, overflow: 'visible', ...o }); p.appendChild(s); return s; };
const sv = (p, tag, a) => { const e = document.createElementNS(NS, tag); for (const k in a) e.setAttribute(k, a[k]); p.appendChild(e); return e; }, at = (e, a) => { for (const k in a) e.setAttribute(k, a[k]); return e; };
const tf = (e, x = 0, y = 0, s = 1, r = 0, extra = '') => { e.style.transform = `translate(${x}px,${y}px) rotate(${r}deg) scale(${Array.isArray(s) ? s.join(',') : s}) ${extra}`; };
// split a line of text into letters; a "." marked as "•" becomes a round slot for the dot
const letters = (p, str, cls, o = {}) => { const box = add(p, 'div', cls, { position: 'absolute', whiteSpace: 'pre', lineHeight: 1, ...o }); box.ls = [...str].map(c => c === '•' ? add(box, 'i', 'slot') : add(box, 'span', 'l', {}, c === ' ' ? '&nbsp;' : c)); box.ds = box.querySelector('.slot'); return box; };
const words = (p, str, cls, o = {}) => { const box = add(p, 'div', cls, { position: 'absolute', lineHeight: 1.12, ...o }); box.ws = str.split(' ').map((w, i, a) => { const m = add(box, 'span', 'wm'), s = add(m, 'span', 'w'); s.innerHTML = w.replace('•', '<i class="slot"></i>'); if (i < a.length - 1) box.append(' '); return s; }); box.ds = box.querySelector('.slot'); return box; };
const scaleNow = () => stage.getBoundingClientRect().width / W;
const mid = (el) => { const r = el.getBoundingClientRect(), s = stage.getBoundingClientRect(), k = scaleNow(); return { x: (r.left + r.width / 2 - s.left) / k, y: (r.top + r.height / 2 - s.top) / k, w: r.width / k, h: r.height / k }; };
const slotDot = (box) => { const m = mid(box.ds); return { x: m.x, y: m.y, w: m.w, h: m.w }; };
const D = (x, y, r, o = {}) => ({ x, y, w: r * 2, h: r * 2, ...o });
// move the dot along keys [q, state, ease, arcHeight]; it starts from p0 and stretches with its speed
const track = (p0, keys, q) => {
  const pos = u => { let a = p0, qa = 0; for (const [qb, s, e = E.io, arc = 0] of keys) { if (u >= qb) { a = s; qa = qb; continue; } const x = e(seg(u, qa, qb)); return { x: mix(a.x, s.x, x), y: mix(a.y, s.y, x) - arc * 4 * x * (1 - x), w: mix(a.w, s.w, x), h: mix(a.h, s.h, x) }; } return { x: a.x, y: a.y, w: a.w, h: a.h }; };
  const a = pos(q - .012), b = pos(q + .012), c = pos(q), vx = (b.x - a.x) / .024, vy = (b.y - a.y) / .024, v = Math.hypot(vx, vy); if (Math.abs(c.w - c.h) < 2 && c.w < 260) { const k = clamp(v / 9000, 0, .55); c.w *= 1 + k; c.h *= 1 - k * .55; c.rot = Math.atan2(vy, vx) * 180 / Math.PI; } return c;
};
const squash = (d, k) => ({ ...d, rot: 0, w: d.w * (1 + k), h: d.h * (1 - k), y: d.y + d.h * k / 2 });
const setDot = d => { if (!d || d.hide) { dotEl.style.display = 'none'; return; } css(dotEl, { display: 'block', left: d.x - d.w / 2, top: d.y - d.h / 2, width: Math.max(0, d.w), height: Math.max(0, d.h), borderRadius: d.rad !== undefined ? d.rad : 9999, background: d.c || BLUE, boxShadow: d.ring ? `0 0 0 ${d.ring}px #fff` : 'none', transform: d.rot ? `rotate(${d.rot}deg)` : 'none', zIndex: d.z || 50 }); };
const SHOTS = [];
const shot = (id, a, b, bg, hud, build, o = {}) => SHOTS.push({ id, a, b, bg, hud, build, ...o });
const FROM = 0;
let ready = false, cur = null;
function init() {
  let p = D(960, 540, 40);
  SHOTS.forEach((s, i) => { s.cam = s.cam || (i % 2 ? [1.03, 1] : [1, 1.03]); });
  for (const s of SHOTS) { s.root = add(camEl, 'section', 'shot'); s.root.id = s.id; s.p0 = p; s.root.style.display = 'block'; s.draw = s.build(s.root, s); const e = s.draw(s.b - s.a - 1e-4, s); p = { x: e.x, y: e.y, w: e.w, h: e.h }; s.pe = p; s.root.style.display = 'none'; }
  ready = true;
}
function seek(t) {
  const b = t / BEAT; let s = SHOTS.find(s => b >= s.a - 1e-7 && b < s.b - 1e-7) || SHOTS[SHOTS.length - 1];
  if (cur !== s) { if (cur) cur.root.style.display = 'none'; s.root.style.display = 'block'; cur = s; }
  camEl.style.transform = 'none'; const q0 = b - s.a, len = s.b - s.a, lead = s.lead === undefined ? .07 : s.lead, q = Math.max(0, q0 + lead * Math.pow(1 - q0 / len, 2)), d = s.draw(q, s), bg = s.bgAt ? s.bgAt(q) : s.bg, on = bg === BLUE; stage.style.background = bg;
  if (d && !d.c) d.c = on ? WHITE : BLUE; setDot(d); camEl.style.transform = `scale(${mix(s.cam[0], s.cam[1], clamp(q0 / len))})`;
  const hc = s.hudc || (on ? WHITE : INK); hudL.textContent = s.hud || ''; css(hudL, { color: hc, opacity: s.hud ? 1 : 0, transform: `translateY(${(1 - tw(q, 0, .22, E.out5)) * 30}px)` }); hudR.textContent = s.demo ? 'Demo data · fictional patient' : ''; hudR.style.color = hc;
  return { id: s.id, q, d };
}

// a canvas the size of the frame, sharp up to 4K
const cv = (p, o = {}) => { const c = add(p, 'canvas', '', { position: 'absolute', left: 0, top: 0, width: W, height: H, ...o }); c.width = W * 2; c.height = H * 2; const x = c.getContext('2d'); x.scale(2, 2); return x; };
// one shape that divides like a cell: two circles joined by a neck while they are close
const metaball = (x1, y1, r1, x2, y2, r2, maxD, v = .5) => {
  const circ = (x, y, r) => `M${x - r} ${y}a${r} ${r} 0 1 0 ${2 * r} 0a${r} ${r} 0 1 0 ${-2 * r} 0Z`, d = Math.hypot(x2 - x1, y2 - y1), base = circ(x1, y1, r1) + circ(x2, y2, r2); if (d > maxD || d <= Math.abs(r1 - r2)) return base;
  const u1 = d < r1 + r2 ? Math.acos((r1 * r1 + d * d - r2 * r2) / (2 * r1 * d)) : 0, u2 = d < r1 + r2 ? Math.acos((r2 * r2 + d * d - r1 * r1) / (2 * r2 * d)) : 0, an = Math.atan2(y2 - y1, x2 - x1), ms = Math.acos(clamp((r1 - r2) / d, -1, 1));
  const a = [an + u1 + (ms - u1) * v, an - u1 - (ms - u1) * v, an + Math.PI - u2 - (Math.PI - u2 - ms) * v, an - Math.PI + u2 + (Math.PI - u2 - ms) * v], P = (x, y, t, r) => [x + r * Math.cos(t), y + r * Math.sin(t)], p1 = P(x1, y1, a[0], r1), p2 = P(x1, y1, a[1], r1), p3 = P(x2, y2, a[2], r2), p4 = P(x2, y2, a[3], r2);
  const tot = r1 + r2, d2 = Math.min(v * 2.4, Math.hypot(p1[0] - p3[0], p1[1] - p3[1]) / tot) * Math.min(1, d * 2 / tot), h1 = r1 * d2, h2 = r2 * d2, c1 = P(p1[0], p1[1], a[0] - Math.PI / 2, h1), c2 = P(p2[0], p2[1], a[1] + Math.PI / 2, h1), c3 = P(p3[0], p3[1], a[2] + Math.PI / 2, h2), c4 = P(p4[0], p4[1], a[3] - Math.PI / 2, h2);
  return base + `M${p1}C${c1} ${c3} ${p3}L${p4}C${c4} ${c2} ${p2}Z`;
};
const person = (s, fill) => ({ b: sv(s, 'path', { fill }), h: sv(s, 'circle', { fill }), set(x, y, k, head = true) { at(this.b, { d: `M${x - 150 * k} ${y + 330 * k}V${y + 270 * k}A${150 * k} ${150 * k} 0 0 1 ${x + 150 * k} ${y + 270 * k}V${y + 330 * k}Z` }); at(this.h, { cx: x, cy: y, r: head ? 86 * k : 0 }); } });
