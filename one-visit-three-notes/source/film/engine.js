// One visit, three notes. Everything on screen is a pure function of time. ?v = vertical
const V = location.search.includes('v'), W = V ? 1080 : 1920, H = V ? 1920 : 1080, L = (w, v) => V ? v : w, BEAT = .6, END = 82;
const BLUE = '#006DFD', WHITE = '#FFFFFF', INK = '#0B0D12', TINT = '#E3EEFF', MUTE = '#7C8698', EDGE = '#D3DBE8';
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), mix = (a, b, x) => a + (b - a) * x, seg = (q, a, b) => clamp((q - a) / (b - a));
const E = { lin: x => x, out: x => 1 - (1 - x) ** 3, out5: x => 1 - (1 - x) ** 5, expo: x => x >= 1 ? 1 : 1 - 2 ** (-10 * x), in: x => x ** 3, in5: x => x ** 5, io: x => x < .5 ? 4 * x ** 3 : 1 - (-2 * x + 2) ** 3 / 2, io5: x => x < .5 ? 16 * x ** 5 : 1 - (-2 * x + 2) ** 5 / 2, sine: x => .5 - .5 * Math.cos(Math.PI * x),
  back: x => 1 + 2.7 * (x - 1) ** 3 + 1.7 * (x - 1) ** 2, back2: x => 1 + 4 * (x - 1) ** 3 + 3 * (x - 1) ** 2, el: x => x <= 0 ? 0 : x >= 1 ? 1 : 2 ** (-9 * x) * Math.sin((x * 9 - .75) * 2 * Math.PI / 3.2) + 1 };
const tw = (q, a, b, e = E.out) => e(seg(q, a, b)), pulse = (q, at, k = 6) => q < at ? 0 : Math.exp(-(q - at) * k), rnd = s => { const x = Math.sin(s * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
const stage = document.getElementById('stage'); stage.style.width = W + 'px'; stage.style.height = H + 'px';
const css = (el, o) => { for (const k in o) el.style[k] = typeof o[k] === 'number' && !['opacity', 'zIndex', 'fontWeight', 'lineHeight', 'flex'].includes(k) ? o[k] + 'px' : o[k]; return el; };
const add = (p, tag, cls, o = {}, html) => { const e = document.createElement(tag); if (cls) e.className = cls; css(e, o); if (html !== undefined) e.innerHTML = html; p.appendChild(e); return e; };
const NS = 'http://www.w3.org/2000/svg', svg = (p, o = {}) => { const s = document.createElementNS(NS, 'svg'); s.setAttribute('viewBox', `0 0 ${W} ${H}`); css(s, { position: 'absolute', left: 0, top: 0, width: W, height: H, overflow: 'visible', ...o }); p.appendChild(s); return s; };
const at = (e, a) => { for (const k in a) e.setAttribute(k, a[k]); return e; }, sv = (p, tag, a) => at(p.appendChild(document.createElementNS(NS, tag)), a);
const ln = (p, c = BLUE, w = 14) => sv(p, 'path', { fill: 'none', stroke: c, 'stroke-width': w, 'stroke-linecap': 'round', 'stroke-linejoin': 'round' });
const tf = (e, x = 0, y = 0, s = 1, r = 0) => { e.style.transform = `translate(${x}px,${y}px) rotate(${r}deg) scale(${Array.isArray(s) ? s.join(',') : s})`; };
const vis = (e, on) => { e.style.visibility = on ? 'visible' : 'hidden'; };
// a line of text split into words (.ws) or letters (.ls)
const text = (p, str, cls, o = {}, letters) => { const b = add(p, 'div', 't ' + cls, o); b.ws = []; b.ls = []; str.split(' ').forEach((w, i, a) => { const s = add(b, 'span', 'w'); if (letters) [...w].forEach(c => b.ls.push(add(s, 'span', 'w', {}, c))); else s.textContent = w; b.ws.push(s); if (i < a.length - 1) b.append(' '); }); return b; };
// masked words that rise into place
const rise = (p, str, cls, o = {}) => { const b = add(p, 'div', 't ' + cls, { whiteSpace: 'pre-line', ...o }); b.ws = []; str.split('\n').forEach((l, j, A) => { l.split(' ').forEach((w, i, a) => { const m = add(b, 'span', 'm'), s = add(m, 'span', 'w'); s.textContent = w; b.ws.push(s); if (i < a.length - 1) b.append(' '); }); if (j < A.length - 1) b.appendChild(document.createElement('br')); }); b.go = (q, a, out = 1e9, st = .09, d = .55) => { b.ws.forEach((s, i) => { const A = Array.isArray(a) ? a[Math.min(i, a.length - 1)] : a + i * st, u = tw(q, A, A + d, E.out5), v = tw(q, out + i * .03, out + i * .03 + .35, E.in); tf(s, 0, (1 - u) * s.offsetHeight * 1.25 - v * s.offsetHeight * 1.3); vis(s, u > 0 && v < 1); }); }; return b; };
const fit = (el, w) => { el.style.fontSize = '100px'; const s = 100 * w / el.offsetWidth; el.style.fontSize = s + 'px'; return s; };
const LN = Object.fromEntries(LINES.map(l => [l.id, l])), wb = (id, i) => (LN[id].t + LN[id].w[i]) / BEAT;   // beat at which word i of a line is spoken
for (let k = 0; k < 6; k++) { const e = ENV.slice(); for (let i = 1; i < e.length - 1; i++) ENV[i] = (e[i - 1] + 2 * e[i] + e[i + 1]) / 4; }   // soften the voice curve so the trace has no kinks
const env = t => { const x = clamp(t * 120, 0, ENV.length - 2), i = Math.floor(x); return mix(ENV[i], ENV[i + 1], x - i); };
// polyline helpers: points [x,y], cumulative length
const P = v => v.toFixed(1), len = pts => { let s = 0; pts.l = pts.map((p, i) => i ? s += Math.hypot(p[0] - pts[i - 1][0], p[1] - pts[i - 1][1]) : 0); pts.L = s; return pts; };
const part = (pts, a, b) => { a = clamp(a, 0, pts.L); b = clamp(b, 0, pts.L); if (b - a < .01) return ''; const g = d => { let lo = 0, hi = pts.length - 1; while (hi - lo > 1) { const m = lo + hi >> 1; pts.l[m] <= d ? lo = m : hi = m; } const k = (d - pts.l[lo]) / ((pts.l[hi] - pts.l[lo]) || 1); return [mix(pts[lo][0], pts[hi][0], k), mix(pts[lo][1], pts[hi][1], k), lo, hi]; }; const p = g(a), q = g(b); let s = `M${P(p[0])} ${P(p[1])}`; for (let i = p[2] + 1; i <= q[2]; i++) s += `L${P(pts[i][0])} ${P(pts[i][1])}`; part.end = q; return s + `L${P(q[0])} ${P(q[1])}`; };
const probe = svg(document.body, { left: -9999, visibility: 'hidden' }), sample = (d, st = 1.5) => { const p = sv(probe, 'path', { d }), n = Math.max(2, Math.ceil(p.getTotalLength() / st)), T = p.getTotalLength(), o = []; for (let i = 0; i <= n; i++) { const q = p.getPointAtLength(T * i / n); o.push([q.x, q.y]); } p.remove(); return len(o); };
const SC = [], scene = (id, a, b, bg, build, o = {}) => SC.push({ id, a, b, bg, build, ...o });
let hudL, hudR; const logoSvg = (p, c1, c2, o = {}) => { const s = document.createElementNS(NS, 'svg'); s.setAttribute('viewBox', '0 170 2752 1200'); css(s, { position: 'absolute', overflow: 'visible', ...o }); p.appendChild(s); s.p = LOGO.map((d, i) => sv(s, 'path', { d, fill: i === 4 ? c2 : c1, 'fill-rule': 'evenodd' })); return s; };
function init() {
  for (const s of SC) { s.root = add(stage, 'section', 'sc'); s.root.id = s.id; s.draw = s.build(s.root); s.draw(s.b - 1e-3); s.root.style.display = 'none'; if (s.z) s.root.style.zIndex = s.z; }
  hudL = add(stage, 'div', '', { position: 'absolute', zIndex: 80, left: L(64, 56), top: L(52, 96), width: 210, height: 30 }); const m = document.createElementNS(NS, 'svg'); at(m, { viewBox: '409 958 1937 246' }); css(m, { position: 'absolute', left: 0, bottom: 0, width: 210, height: 27, overflow: 'hidden' }); hudL.appendChild(m); hudL.p = [2, 4].map(i => sv(m, 'path', { d: LOGO[i], 'fill-rule': 'evenodd' }));
  hudR = add(stage, 'div', '', { position: 'absolute', zIndex: 80, font: `500 ${L(25, 25)}px/1 Inter`, right: L(64, 56), top: L(55, 98) }, 'Demo data · fictional patient');
}
function seek(t) {
  const b = t / BEAT; for (const s of SC) { const on = b >= s.a - 1e-7 && b < s.b - 1e-7; s.root.style.display = on ? 'block' : 'none'; if (on) { if (s.bg) s.root.style.background = s.bg; s.draw(b); } }
  const top = [...SC].reverse().find(s => b >= s.a - 1e-7 && b < s.b - 1e-7), h = top && top.hud ? top.hud(b) : 0, c = top && top.hudc ? top.hudc(b) : INK; hudL.style.opacity = h * (top && top.hudl ? top.hudl(b) : 1); hudR.style.opacity = h * .7; hudR.style.color = c; hudL.p[1].setAttribute('fill', c); hudL.p[0].setAttribute('fill', c === WHITE ? WHITE : BLUE); return b;
}
