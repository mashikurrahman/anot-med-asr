// ---------- the door, and the day so far (beats 0-34) ----------
const FR = '#CFE2FF', FL = '#EEF4FF', DW = 760, DH = 1240, FAR = { z: L(.72, .93), x: L(1372, 556), y: L(1004, 1668) }, NEAR = { z: L(2.58, 1.52), x: W / 2, y: L(470, 960) }, FOC = -650;
const ROOM = { harold: '#E3EEFF', mia: '#E3EEFF', jo: '#E3EEFF', sam: '#E3EEFF', edith: '#D6E6FF', leo: '#BFD9FF', kai: '#BFD9FF', ana: '#E3EEFF', ben: '#D6E6FF', rosa: '#D6E6FF', tom: '#E3EEFF', ivy: '#BFD9FF' };
const DAY = [['harold', '9:00', 'Harold B.'], ['mia', '9:15', 'Mia T.'], ['jo', '9:30', 'Jo K.'], ['sam', '9:45', 'Sam W.'], ['edith', '10:00', 'Edith L.'], ['leo', '10:15', 'Leo M.'], ['kai', '10:30', 'Kai N.'], ['ana', '10:45', 'Ana R.'], ['ben', '11:00', 'Ben O.'], ['rosa', '11:15', 'Rosa G.'], ['tom', '11:30', 'Tom F.'], ['ivy', '11:45', 'Ivy S.']], who = k => DAY.find(d => d[0] === k);
// a door that swings towards you. Its origin is the floor, under its middle
const mkDoor = (p, cast, o = {}) => {
  const box = { left: -DW / 2, top: -DH, width: DW, height: DH }, r = add(p, 'div', 'a', { left: 0, top: 0, width: 0, height: 0 });
  const lp = svg(r, { left: 0, top: 0, width: 1, height: 1 }); at(lp, { viewBox: '0 0 1 1' }); const light = sv(lp, 'path', { fill: FR });
  if (!o.bare) add(r, 'div', 'a', { left: -DW / 2 - 34, top: -DH - 34, width: DW + 68, height: DH + 34, background: FR });
  const inn = add(r, 'div', 'a', { ...box, overflow: 'hidden' }), fl = add(inn, 'div', 'a', { left: 0, bottom: 0, width: DW, height: 64, background: 'rgba(255,255,255,.62)' }), fw = add(r, 'div', 'a', box), figs = {};
  for (const k of cast) { const s = svg(fw, { left: 0, top: 0, width: DW, height: DH }); at(s, { viewBox: `-380 -1208 ${DW} ${DH}` }); figs[k] = { s, go: CH[k](s) }; }
  const pv = add(r, 'div', 'a', { ...box, perspective: '2600px', perspectiveOrigin: '50% 46%' }), slab = add(pv, 'div', 'a', { inset: 0, transformOrigin: '0 50%', transformStyle: 'preserve-3d' }), fr = add(slab, 'div', 'a', { inset: 0, background: BLUE, backfaceVisibility: 'hidden' }), bk = add(slab, 'div', 'a', { inset: 0, background: MID, backfaceVisibility: 'hidden', transform: 'rotateY(180deg)' });
  add(bk, 'div', 'a', { left: 70, top: 660, width: 76, height: 76, borderRadius: '50%', background: WHITE });
  const time = add(fr, 'div', 't mont', { left: 52, top: 54, fontSize: 92, color: WHITE }, ''), name = add(fr, 'div', 't inter', { left: 56, top: 156, fontSize: 42, color: WHITE }, ''), knob = add(fr, 'div', 'a', { left: DW - 146, top: 660, width: 76, height: 76, borderRadius: '50%', background: WHITE });
  return { r, inn, fw, figs, pv, slab, fr, bk, time, name, knob, light,
    plate(k) { const d = who(k); if (time.textContent !== d[1]) { time.textContent = d[1]; name.textContent = d[2]; } },
    // ang: degrees open. step: how far the patient has come out past the frame
    set(ang, k, q, step = 1, arg) { slab.style.transform = `rotateY(${-ang}deg)`; vis(pv, true); vis(inn, ang > 0); vis(fw, ang > 0); for (const n in figs) figs[n].s.style.display = n === k && ang > 0 ? 'block' : 'none'; if (ang > 0) { inn.style.background = ROOM[k]; figs[k].go(q, arg); const e = 900 * step; fw.style.clipPath = step >= 1 ? 'none' : `inset(${-e}px ${-e}px ${-e * .2}px ${-e}px)`; fw.style.transform = `translate(0,${34 * step}px) scale(${mix(.94, 1.08, step)})`; fw.style.transformOrigin = '50% 97%'; }
      const a = clamp(ang / 95), w = DW / 2; light.setAttribute('d', a > .02 ? `M${-w + 0} 0L${w} 0L${w + 150 * a} ${L(150, 190) * a}L${-w - 40 * a} ${L(150, 190) * a}Z` : 'M0 0'); } };
};
// the handle is the full stop of "Next, please." and the dot of "Next!"
const callWords = p => { const wrd = (t, top, fs) => add(p, 'div', 't mont', { left: 52, top, fontSize: fs, color: WHITE, transformOrigin: '0% 84%' }, t), nx = wrd('Next,', 447, 164), pl = wrd('please', 613, 164), nn = wrd('Next', 571, 214), bs = svg(p, { left: DW - 158, top: 440, width: 100, height: 210 }); at(bs, { viewBox: '0 0 100 210' }); D(bs, 'M8 22Q8 4 26 4L74 4Q92 4 92 22L76 186Q74 200 60 200L40 200Q26 200 24 186Z', WHITE); return { nx, pl, nn, bs }; };
const popWord = (e, b, t) => { const s = E.back2(seg(b, t - .08, t + .22)); vis(e, s > .01); tf(e, 0, 0, [Math.max(.01, Math.min(s, 1.02)), Math.max(.01, s) * (1 + .5 * (1 - E.out(seg(b, t - .08, t + .3))))]); };
// camera: k = 0 the whole door, k = 1 right up against it
const camTo = (el, k, sh = 0, r = 0, far = FAR, near = NEAR, foc = [0, FOC]) => { const z = Math.exp(mix(Math.log(far.z), Math.log(near.z), k)), fx = mix(far.x + foc[0] * far.z, near.x, k), fy = mix(far.y + foc[1] * far.z, near.y, k); el._y = fy - foc[1] * z + sh * .4; el.style.transform = `translate(${fx - foc[0] * z + sh}px,${fy - foc[1] * z + sh * .4}px) rotate(${r}deg) scale(${z})`; return z; };
// [who, opens, slams, beats to open]
const CYC = [['harold', 4, 8, .5], ['mia', 10, 14, .5], ['jo', 16, 19, .45], ['sam', 20, 20.86, .3], ['edith', 21, 21.86, .3], ['leo', 22, 22.86, .3], ['kai', 23, 23.9, .3], ['ana', 24.4, 99, 2.9]];
const CALL = [[2, 2.95, 4], [8.5, 9.45, 10], [14.5, 15.45, 16], [19.4, 99, 20]];
const shakeAt = (b, t, a) => { const u = b - t; return u > 0 && u < 1.6 ? a * Math.exp(-u * 6) * Math.sin(u * 46) : 0; };
// the rhythm track: every patient who has been through leaves a row behind, and the row keeps playing. Same numbers as the sound.
// [label, first heard, hits inside the bar]
const ROWS = [['cane', 10, HITS.harold], ['hic!', 10.1, HITS.mia], ['squeak', 16, HITS.jo], ['ahem', 20, [.35]], ['click', 21, HITS.edith], ['shake', 22, HITS.leo], ['boom', 23, [3]]];
const mkTrack = p => {
  const X = L(96, 150), LW = L(252, 250), ST = L(30, 38), MAXR = L(7, 3), box = add(p, 'div', 'a', { inset: 0 }), ph = add(box, 'div', 'a', { left: 0, top: 0, width: ST, height: 100, background: TINT, borderRadius: 14, transformOrigin: '0 0' });
  const rows = ROWS.map(([t, t0, hits]) => { const lab = add(box, 'div', 't mont', { left: X, top: 0, fontSize: 66, lineHeight: 1, color: INK, transformOrigin: '0 50%', whiteSpace: 'nowrap' }, t), dots = Array.from({ length: 16 }, (_, i) => add(box, 'div', 'a', { left: X + LW + (i + .5) * ST - 4, top: -4, width: 8, height: 8, borderRadius: '50%', background: EDGE })), pills = hits.map(h => add(box, 'div', 'a', { left: X + LW + (Math.round(h * 4 - .1) + .5) * ST - ST * .37, top: 0, width: ST * .74, height: 10, borderRadius: 40, background: BLUE })); return { t0, hits, lab, dots, pills }; });
  return b => {
    const on = (b >= 10 && b < 14.7) || (b >= 16 && b < 19.7) || (b >= 20 && b < 24.5); vis(box, on); if (!on) return; const off = E.in(seg(b, 23.95, 24.3)), ins = rows.map(r => E.out(seg(b, r.t0, r.t0 + .3))), n = ins.reduce((a, v) => a + v, 0), sc = Math.max(0, n - MAXR), m = Math.min(n, MAXR), cy = L(500, b < 19.9 ? 292 : 234), pt = L(150 - 11.6 * (m - 2), b < 19.9 ? 96 - 12 * (m - 2) : 55), fs = Math.min(60, pt * L(.56, .74)), top = cy - (m - 1) / 2 * pt, step = Math.floor((b % 4) * 4 + 1e-6);
    css(ph, { width: ST, height: m * pt, opacity: 1 - off }); ph.style.transform = `translate(${X + LW + step * ST}px,${top - pt / 2}px)`;
    rows.forEach((r, i) => { const a = ins[i] * (1 - seg(sc, i, i + .35)) * (1 - off), y = top + (i - sc) * pt, show = a > .01; [r.lab, ...r.dots, ...r.pills].forEach(e => vis(e, show)); if (!show) return; r.lab.style.opacity = a; r.lab.style.transform = `translate(${-40 * (1 - ins[i])}px,${y - 33}px) scale(${fs / 66})`; r.dots.forEach(e => { e.style.opacity = a; e.style.transform = `translate(0,${y}px)`; });
      r.pills.forEach((e, j) => { const h = r.hits[j], d = ((b - h) % 4 + 4) % 4, live = b - d >= r.t0 - .15, pop = live ? Math.exp(-d * 5) : 0, h0 = Math.max(ST * .74, pt * .28), hh = (h0 + (pt * .86 - h0) * pop) * (1 - off); css(e, { height: hh, opacity: a }); e.style.background = live ? `color-mix(in srgb, ${BLUE} ${Math.round(100 * clamp(pop * 1.5))}%, ${MID})` : MID; e.style.transform = `translate(0,${y - hh / 2}px)`; }); });
  };
};
scene('day', 0, 33.9, WHITE, root => {
  add(root, 'div', 'a', { left: 0, top: FAR.y, width: W, height: H - FAR.y, background: FL, zIndex: 0 }).id = 'flr'; const flr = root.lastChild, flo = add(root, 'div', 'a', { left: 0, top: 0, width: W, height: 4, background: EDGE });
  const track = mkTrack(root);
  const cap = rise(root, L('Every\nclinic day\nhas a beat.', 'Every clinic day\nhas a beat.'), 'mont', { left: L(96, 0), width: L('auto', W), textAlign: L('left', 'center'), top: L(344, 178), fontSize: L(128, 100), lineHeight: 1.02, color: INK });
  const cap2 = rise(root, L('In here,\ntake your\ntime.', 'In here,\ntake your time.'), 'mont', { left: L(96, 0), width: L('auto', W), textAlign: L('left', 'center'), top: L(344, 178), fontSize: L(128, 100), lineHeight: 1.02, color: INK });
  [cap, cap2].forEach(e => e.style.zIndex = 5); const wd = add(root, 'div', 'a', { left: 0, top: 0, width: 0, height: 0, transformOrigin: '0 0' }), dr = mkDoor(wd, CYC.map(c => c[0])), ds = svg(wd, { left: 0, top: 0, width: 1, height: 1 }); at(ds, { viewBox: '0 0 1 1' }); const doc = CH.doc(ds); const ts = svg(wd, { left: 0, top: 0, width: 1, height: 1 }); at(ts, { viewBox: '0 0 1 1' });
  const { nx, pl, nn, bs } = callWords(dr.fr);
  const kt = ticks(ts, WHITE, 5, 200, 340, 15), kw = [word(ts, 'knock', -128, -860, 122, WHITE, -8), word(ts, 'knock', 96, -700, 122, WHITE, 6)], st = [0, 1, 2, 3, 4, 5, 6, 7].map(() => S_(ts, '', BLUE, 13));
  const q1 = add(root, 'div', 't mont', { left: 0, width: W, textAlign: 'center', top: L(128, 450), fontSize: L(120, 132), color: WHITE }, 'Is that…?'), q2 = rise(root, 'That’s the\nheartbeat.', 'mont', { left: 0, width: W, textAlign: 'center', top: L(760, 1270), fontSize: L(120, 132), lineHeight: 1.04, color: WHITE });
  const bh = svg(root, {}), bhp = sv(bh, 'path', { fill: WHITE }), HP = sample(HEART, 2), N = 96, hpts = Array.from({ length: N }, (_, i) => { const d = HP.L * i / N; let j = 0; while (HP.l[j] < d) j++; return HP[j]; });
  return b => {
    let c = CYC[0], ang = 0, step = 0; for (const x of CYC) if (b >= x[1] - (x === CYC[0] ? 99 : .6)) c = x; const prev = CYC[CYC.indexOf(c) - 1]; if (prev && b < prev[2]) c = prev;
    const u = seg(b, c[1], c[1] + c[3]), slow = c[0] === 'ana', full = slow ? 98 : L(95, 104); ang = full * (slow ? E.sine(u) : E.back(u) * .97 + .03 * u); step = slow ? E.io(seg(b, 26.2, 27.8)) : E.back(seg(b, c[1] + c[3] * .55, c[1] + c[3] * 1.3)); const cl = seg(b, c[2] - .2, c[2]); ang *= 1 - E.in(cl); step *= 1 - E.out(seg(b, c[2] - .34, c[2] - .1));
    const q = slow ? b - 24 : b - Math.ceil(c[1] / 4 - 1e-6) * 4 + (c[0] === 'mia' ? 2 : 0); dr.plate(c[0]); dr.set(Math.max(0, ang), c[0], ['sam', 'edith', 'leo', 'kai'].includes(c[0]) ? { sam: .65, edith: 0, leo: 0, kai: 0 }[c[0]] + b - c[1] : q, Math.max(0, step), slow ? { heart: 0, quiet: true, nohand: true } : undefined);
    // camera
    let k = 0; for (const [a, , z] of CALL) k = Math.max(k, E.out5(seg(b, a - .25, a + .25)) * (1 - E.io5(seg(b, z - .1, z + .55)))); const fast = b >= 20 && b < 24 ? 1 : 0;
    let sh = 0; for (const x of CYC) sh += shakeAt(b, x[2], 15); sh += shakeAt(b, 0, 11) + shakeAt(b, .5, 11); const rot = fast ? [-1.6, 1.6, -1.6, 1.6][Math.floor(b) - 20] * E.out(seg(b % 1, 0, .25)) * (1 - E.in(seg(b, 23.7, 24))) : 0, fz = fast ? .10 * E.out(seg(b, 20, 24)) : 0;
    const zoom = E.io(seg(b, 28.15, 30.6)), ZZ = { z: 9.5, x: W / 2, y: H / 2 }; let z;
    if (zoom > 0) z = camTo(wd, zoom, 0, 0, { ...FAR, x: FAR.x + L(60, 92), z: FAR.z * 1.035 }, ZZ, [0, -392 * 1.08]); else { const di0 = E.io(seg(b, 25.6, 28)), d = 1 + .035 * E.sine(seg(b, 24.4, 28.15)) + .02 * (slow ? 0 : Math.sin(Math.PI * seg(b, c[1], c[2]))); z = camTo(wd, k, sh, rot, { ...FAR, x: FAR.x + L(60, 92) * di0, z: FAR.z * d * (1 + fz) }); }
    track(b);
    // floor moves with the camera
    const fy = wd._y; css(flr, { top: fy, height: Math.max(0, H - fy) + 400 }); css(flo, { top: fy - 2 });
    // words on the door
    const call = CALL.find(x => b >= x[0] - .2 && b < x[2] + 1); [nx, pl, nn, bs].forEach(e => vis(e, false)); let kp = 0; if (call) { const one = call[1] === 99, A = one ? [[nn, call[0]], [bs, call[0] + .12]] : [[nx, call[0]], [pl, call[1]]]; kp = pulse(b, one ? call[0] + .2 : call[1] + .35, 6); A.forEach(([e, t]) => { popWord(e, b, t); if (ang >= 88) vis(e, false); }); }
    dr.knob.style.transform = `scale(${1 + .3 * kp})`;
    kw[0].go(b < 1.4 ? (b + .02) * .8 : -1); kw[1].go(b >= .48 && b < 1.9 ? (b - .48) * .8 : -1); kt(-10, -760, b < .5 ? b + .02 : b < 1.4 ? b - .5 : -1, 210, 300);
    // the slam
    let su = 9; for (const x of CYC) if (b >= x[2]) su = b - x[2]; st.forEach((e, i) => { const sd = i < 4 ? -1 : 1, y = [-1180, -860, -420, -120][i % 4], kx = seg(su, 0, .4), x0 = sd * (DW / 2 + 60 + 20 * E.out(kx)), x1 = sd * (DW / 2 + 60 + 90 * E.out(seg(kx, 0, .7))); vis(e, kx > 0 && kx < 1); e.setAttribute('d', `M${P(x0)} ${P(y - Math.sign(600 + y) * -10 * 0)}L${P(x1)} ${P(y + (y + 640) * .07)}`); });
    cap.go(b, [4.5, 5.1, 5.95, 6.35, 6.65, 6.95], 7.62, .1, .5); cap2.go(b, [25, 25.75, 26.5, 27, 27.5], 28.35, .1, .7);
    // the doctor leans in
    const di = E.out(seg(b, 26.7, 28.1)); vis(ds, di > 0 && b < 31); if (di > 0) { doc(b, { x: 262 + 6 * Math.sin(b * .8), y: -402, tilt: 9 }); ds.style.transform = `translate(${mix(-1200, -404, di)}px,40px) scale(1.06)`; }
    // the second, tiny heartbeat
    const hs = E.back2(seg(b, 29.4, 29.9)), since1 = b - Math.floor(b), mor = E.io(seg(b, 33, 33.7)), R = L(96, 104) * (1 + .15 * Math.exp(-since1 * 6) * (1 - mor)) * Math.max(0, hs); vis(bhp, hs > 0); if (hs > 0) bhp.setAttribute('d', 'M' + hpts.map((p, i) => { const a = Math.atan2(p[1] + 8, p[0]), hx = p[0] / 74 * R * 1.05, hy = (p[1] + 6) / 74 * R * 1.05; return `${P(W / 2 + mix(hx, Math.cos(a) * R, mor))} ${P(H / 2 + mix(hy, Math.sin(a) * R, mor))}`; }).join('L') + 'Z');
    const a1 = tw(b, 29.9, 30.4), a2 = tw(b, 33, 33.4, E.in); q1.style.opacity = a1 * (1 - a2); tf(q1, 0, 40 * (1 - a1) - 30 * a2); q2.go(b, [31.15, 31.95, 32.25], 33.05, .1, .6);
  };
}, { hud: b => (1 - E.io(seg(b, 28.4, 29.2))) * (1 - Math.max(...CALL.map(([a, , z]) => E.out5(seg(b, a - .25, a + .05)) * (1 - E.io(seg(b, z + .1, z + .4)))))) });
