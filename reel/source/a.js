// ---------- intro: beats 0-8, and the first product section: beats 8-20 ----------
const ecg = x => { const g = (m, s, h) => h * Math.exp(-(((x - m) / s) ** 2)); return g(.18, .035, .13) - g(.275, .012, .14) + g(.305, .014, 1) - g(.34, .014, .3) + g(.52, .055, .24); };

shot('open', 0, 2, WHITE, '', (root, S) => {
  const s = svg(root), rings = [0, 1, 2, 3, 4, 5].map(() => sv(s, 'circle', { cx: 960, cy: 540, fill: 'none', stroke: BLUE }));
  return q => {
    const hits = [0, .34, 1, 1.34]; rings.forEach((c, i) => { at(c, { stroke: q < 1 ? BLUE : WHITE }); const h = hits[i % 4], u = i < 4 ? seg(q, h, h + .95) : 0; at(c, { r: mix(60, 1250, E.out(u)), 'stroke-width': u > 0 && u < 1 ? mix(i % 2 ? 26 : 54, 0, E.out(u)) : 0 }); });
    const land = tw(q, 0, .3, E.expo), r = mix(1200, 54, land) * (1 + .55 * pulse(q, .34, 7) + .85 * pulse(q, 1, 7) + .5 * pulse(q, 1.34, 7)); return D(960, 540, r);
  };
}, { lead: 0, bgAt: q => q < 1 ? WHITE : BLUE });

shot('listen', 2, 3, WHITE, '', (root, S) => {
  const t = letters(root, 'L\u0131sten•', 'mont', { left: 0, top: 300, fontSize: 500, fontWeight: 900, width: W, textAlign: 'center', letterSpacing: '-.05em' });
  return q => {
    t.ls.forEach((l, i) => { const u = tw(q, .02 + i * .035, .34 + i * .035, E.back); if (l !== t.ds) tf(l, 0, (1 - u) * 640, [1, 1 + (1 - u) * .8]); }); tf(t, 0, 0, 1 + q * .035);
    const i = mid(t.ls[1]), e = slotDot(t), tit = { x: i.x, y: i.y - 178 - 6 * q, w: 104, h: 104 }; let d = track(S.p0, [[.26, tit, E.out], [.5, tit], [.86, e, E.in, 300], [1, e]], q);
    return q > .86 ? squash(d, .34 * pulse(q, .86, 14)) : d;
  };
});

shot('rows', 3, 4, BLUE, '', (root, S) => {
  const rows = [0, 1, 2, 3, 4].map(i => { const band = add(root, 'div', '', { position: 'absolute', left: 0, top: i * 216, width: W, height: 216, overflow: 'hidden', background: i === 2 ? WHITE : 'transparent' }); const t = add(band, 'div', 'any', { position: 'absolute', top: 24, whiteSpace: 'pre', fontSize: 178, lineHeight: '168px', color: i === 2 ? BLUE : WHITE }, i === 2 ? 'MEDICINE STARTS WITH LISTENING<i class="slot"></i>' : 'MEDICINE STARTS WITH LISTENING  '.repeat(3)); return { band, t }; }); const slot = rows[2].t.querySelector('.slot');
  return q => {
    const w = mix(150, 96, tw(q, 0, .8, E.out)); rows.forEach(({ t }, i) => { t.style.fontStretch = w + '%'; const dir = i % 2 ? 1 : -1, off = [-300, -1900, 0, -2700, -700][i]; if (i === 2) { tf(t, 1840 - t.offsetWidth + (1 - tw(q, 0, .75, E.out)) * 1500 - q * 40, 0); } else tf(t, off + dir * (tw(q, 0, 1, E.out) * 620 + q * 60), 0); });
    const m = mid(slot), e = { x: m.x, y: m.y, w: 46, h: 46 }; const u = tw(q, .1, .5, E.out5); return { x: mix(S.p0.x, e.x, u), y: mix(S.p0.y, e.y, u), w: mix(S.p0.w, e.w, u), h: mix(S.p0.h, e.h, u), c: BLUE, hide: q < .07 };
  };
});

shot('just', 4, 5, WHITE, '', (root, S) => {
  const t = letters(root, '\u0237ust', 'any', { left: 0, top: 230, width: W, height: 640, display: 'flex', justifyContent: 'center', fontSize: 600, color: INK });
  return q => { t.ls.forEach((l, i) => { l.style.fontStretch = mix(50, 88 + 34 * Math.sin(q * 6 + i * 1.5) * (1 - q * .4), tw(q, i * .04, .3 + i * .04, E.back)) + '%'; }); const m = mid(t.ls[0]), J = { x: m.x + 40, y: 268, w: 128, h: 128 };
    let d = track(S.p0, [[.24, J, E.out5], [.6, J], [1, D(1500, 420, 62), E.in, 60]], q); if (q > .24 && q < .6) { d.x = J.x; d.y -= 70 * Math.abs(Math.sin((q - .24) * 8.7)); } return d; };
});

shot('talk', 5, 6, BLUE, '', (root, S) => {
  const t = letters(root, 'talk•', 'any', { left: 0, top: 230, width: W, display: 'flex', justifyContent: 'center', alignItems: 'baseline', fontSize: 590, color: WHITE });
  return q => {
    t.ls.forEach((l, i) => { if (l === t.ds) return; const a = Math.abs(Math.sin(q * 11 + i * 1.9)) * Math.abs(Math.sin(q * 5.3 + i)) * (1 - tw(q, .72, .95, E.io)); l.style.fontStretch = mix(50, 72 + a * 66, tw(q, i * .03, .22 + i * .03, E.out5)) + '%'; });
    const e = slotDot(t); return track(S.p0, [[.24, e, E.out5], [1, e]], q);
  };
});

shot('wave', 6, 8, WHITE, '', (root, S) => {
  const x = cv(root), hits = [0, .5, 1, 1.25, 1.5, 1.625, 1.75], G = 60; return q => {
    x.clearRect(0, 0, W, H); x.fillStyle = BLUE; const grow = 1 + q * .35;
    for (let i = 0; i <= 32; i++) for (let j = 0; j <= 18; j++) {
      const px = i * G, py = j * G, dx = px - 960, dy = py - 540, r = Math.hypot(dx, dy); let a = 0; for (const h of hits) { const u = q - h; if (u < 0) continue; const f = u * 1500, z = (r - f) / 105; a += Math.exp(-z * z) * Math.exp(-u * 1.1); }
      const suck = tw(q, 1.56 + r / 5200, 1.72 + r / 5200, E.in), rad = (5.5 + 25 * Math.min(1.15, a)) * grow * tw(q, r / 6000, .1 + r / 6000) * (1 - suck * .7); if (r < 40 || suck >= 1) continue; const sp = suck * 1.7, cs = Math.cos(sp) * (1 - suck), sn = Math.sin(sp) * (1 - suck); x.beginPath(); x.arc(960 + dx * cs - dy * sn, 540 + dx * sn + dy * cs, rad, 0, 7); x.fill();
    }
    const r = mix(58, 96, tw(q, 0, 1.5)) * (1 + hits.reduce((a, h) => a + .3 * pulse(q, h, 9), 0)) * (1 + .5 * tw(q, 1.72, 1.9)) * (1 - .85 * tw(q, 1.88, 2, E.in)); const g = track(S.p0, [[.22, D(960, 540, 58), E.out5]], q); return q < .22 ? g : D(960, 540, r);
  };
}, { lead: 0 });

shot('record', 8, 10, WHITE, 'The visit', (root, S) => {
  const s = svg(root), ring = sv(s, 'circle', { cx: 960, cy: 470, fill: 'none', stroke: BLUE }), ring2 = sv(s, 'circle', { cx: 960, cy: 470, fill: 'none', stroke: TINT }), sq = add(root, 'div', '', { position: 'absolute', background: WHITE, zIndex: 60, left: 960 - 46, top: 470 - 46, width: 92, height: 92, borderRadius: 16 });
  const time = add(root, 'div', 'mono', { position: 'absolute', left: 0, width: W, top: 790, textAlign: 'center', fontSize: 118, letterSpacing: '-.04em', color: INK }), n = 61, bars = Array.from({ length: n }, (_, i) => sv(s, 'rect', { fill: BLUE, rx: 9, width: 18 }));
  return q => {
    const press = tw(q, 0, .34, E.el) * 1.18, go = tw(q, .92, 1.12, E.in); at(ring, { r: mix(130, 256, press) * (1 - go), 'stroke-width': 16 * (1 - go) }); const u = seg(q, 0, .8); at(ring2, { r: mix(200, 900, E.out(u)), 'stroke-width': u < 1 ? 90 * (1 - u) : 0 });
    tf(sq, 0, 0, tw(q, .05, .3, E.back) * (1 - tw(q, .82, .98, E.in))); sq.style.transformOrigin = '50% 50%'; time.textContent = '00:0' + Math.min(3, Math.floor(q * 2)); tf(time, 0, 0, 1); time.style.opacity = q > .06 ? 1 : 0; time.style.transform = `translateY(${(1 - tw(q, .06, .3, E.out5)) * 90 + tw(q, .9, 1.1, E.in) * 420}px)`;
    bars.forEach((b, i) => { const k = i - 30, d = Math.abs(k), o = tw(q, 1 + d * .006, 1.16 + d * .008, E.out5), v = q * 9, e = (.18 + .82 * Math.abs(Math.sin(v * .62 + k * .21) * Math.sin(v * .37 - k * .11 + 1))) * Math.exp(-((d / 25) ** 2)) * (.7 + .5 * rnd(i + Math.floor(q * 14))), h = Math.max(18, 640 * e * o); at(b, { x: 960 + k * 29 * o - 9, y: 540 - h / 2, height: h, opacity: q > 1 && k !== 0 ? 1 : 0 }); });
    const r = mix(30, 184, press) * (1 - go) + 14 * go; const vv = q > 1.02 ? 36 + 300 * Math.abs(Math.sin(q * 5.4)) * tw(q, 1.02, 1.2) * (1 - tw(q, 1.8, 2, E.io)) : 0; return { x: 960, y: mix(470, 540, go), w: q > 1.02 ? mix(28, 22, tw(q, 1.02, 1.1)) + tw(q, 1.84, 2, E.io) * 40 : r * 2, h: q > 1.02 ? Math.max(28, vv) + tw(q, 1.84, 2, E.io) * 26 : r * 2 };
  };
}, { demo: 0 });

shot('ask', 10, 11, BLUE, 'Speech to text', (root, S) => {
  const t = words(root, 'What brings you in today?', 'mont', { left: 150, top: 250, width: 1640, fontSize: 236, fontWeight: 800, color: WHITE, lineHeight: 1.06 }), k = [0, .12, .26, .38, .5];
  return q => { t.ws.forEach((w, i) => tf(w, 0, (1 - tw(q, k[i], k[i] + .2, E.out5)) * 280)); tf(t, 0, -q * 14, 1); let n = 0; k.forEach((a, i) => { if (q >= a) n = i; }); const m = mid(t.ws[n].parentNode), a = n === 2 ? 1 : tw(q, k[n], k[n] + .1, E.out), pr = n ? mid(t.ws[n - 1].parentNode) : S.p0; const tgt = { x: m.x + m.w / 2 + 46, y: m.y - 4 }, from = n ? { x: pr.x + pr.w / 2 + 46, y: pr.y - 4 } : S.p0;
    const car = tw(q, 0, .15) * (1 - tw(q, .8, .96, E.io)); return { x: mix(from.x, tgt.x, a), y: mix(from.y, tgt.y, a), w: mix(72, 20, car), h: mix(72, 214, car) }; };
}, { demo: 1 });

shot('stairs', 11, 13, WHITE, 'Speech to text', (root, S) => {
  const parts = ['I get', 'winded', 'on the', 'stairs•'], st = parts.map((p, i) => { const y = 770 - i * 172, b = add(root, 'div', '', { position: 'absolute', left: i * 480, top: y, width: 481, height: 1400, background: i % 2 ? TINT : '#D3E4FF' }), t = letters(root, p, 'mont', { left: i * 480 + 34, top: y + 30, fontSize: 108, fontWeight: 800, color: BLUE }); return { b, t, y }; });
  return q => {
    st.forEach(({ b, t }, i) => { const u = tw(q, i * .05, .3 + i * .06, E.back); tf(b, 0, (1 - u) * 900); const v = tw(q, .12 + i * .32, .3 + i * .32, E.back); tf(t, 0, (1 - u) * 900 + (1 - v) * 60); t.style.opacity = v > .02 ? 1 : 0; });
    const r = 62, L = st.map((s, i) => D(i * 480 + 240, s.y - r, r)), e = slotDot(st[3].t); const hop = [.2, .52, .84, 1.16]; let d = track(S.p0, [[hop[0], L[0], E.in, 0], [hop[1], L[1], E.sine, 150], [hop[2], L[2], E.sine, 130], [hop[3], L[3], E.sine, 110], [1.62, L[3]], [1.86, D(1760, 640, 30), E.io, 0]], q);
    let k = 0; hop.forEach((h, i) => k += (.42 + i * .05) * pulse(q, h, 15)); if (q > 1.16 && q < 1.62) k += .13 * Math.sin((q - 1.16) * 26) * (1 - seg(q, 1.5, 1.62)); if (q > .2 && q < 1.62) d = squash(d, clamp(k, -.2, .5));
    if (q > 1.62) { const z = track(L[3], [[.24, e, E.out5], [.4, e]], q - 1.62); return z; } return d;
  };
}, { demo: 1, lead: .15 });

shot('bp', 13, 14, BLUE, 'Speech to text', (root, S) => {
  const s = svg(root), cx = 470, cy = 540, R = 330, arc = sv(s, 'path', { fill: 'none', stroke: WHITE, 'stroke-width': 26, 'stroke-linecap': 'round' }), A0 = -220, A1 = 40; for (let i = 0; i <= 26; i++) { const a = (A0 + (A1 - A0) * i / 26) * Math.PI / 180, l = i % 5 ? 26 : 54; sv(s, 'line', { x1: cx + Math.cos(a) * (R - 60), y1: cy + Math.sin(a) * (R - 60), x2: cx + Math.cos(a) * (R - 60 - l), y2: cy + Math.sin(a) * (R - 60 - l), stroke: WHITE, 'stroke-width': i % 5 ? 6 : 12, 'stroke-linecap': 'round' }); }
  const n1 = add(root, 'div', 'any', { position: 'absolute', left: 905, top: 250, fontSize: 330, lineHeight: 1, color: WHITE, fontStretch: '104%', letterSpacing: '-.02em' }), n2 = add(root, 'div', 'any', { position: 'absolute', left: 905, top: 560, fontSize: 250, lineHeight: 1, color: WHITE, fontStretch: '104%' }), un = add(root, 'div', 'mont', { position: 'absolute', left: 1440, top: 698, fontSize: 74, fontWeight: 700, color: WHITE }, 'mmHg'), needle = sv(s, 'line', { stroke: WHITE, 'stroke-width': 20, 'stroke-linecap': 'round' }); sv(s, 'circle', { cx, cy, r: 34, fill: WHITE });
  return q => {
    const u = tw(q, .04, .62, E.back), v = clamp(u, 0, 1.08), a = (A0 + (A1 - A0) * .72 * v) * Math.PI / 180, x = cx + Math.cos(a) * R, y = cy + Math.sin(a) * R, a0 = A0 * Math.PI / 180, big = (a - a0) > Math.PI ? 1 : 0; at(arc, { d: `M${cx + Math.cos(a0) * R} ${cy + Math.sin(a0) * R}A${R} ${R} 0 ${big} 1 ${x} ${y}` }); at(needle, { x1: cx, y1: cy, x2: cx + Math.cos(a) * (R - 40), y2: cy + Math.sin(a) * (R - 40) });
    n1.textContent = Math.round(152 * Math.min(1, tw(q, .04, .56))); n2.innerHTML = '/' + Math.round(94 * Math.min(1, tw(q, .12, .62))); tf(n1, (1 - tw(q, 0, .3, E.out5)) * 500, 0, 1); tf(n2, (1 - tw(q, .08, .38, E.out5)) * 600, 0, 1); tf(un, (1 - tw(q, .14, .44, E.out5)) * 700, 0, 1);
    const b = tw(q, 0, .12, E.out); return { x: mix(S.p0.x, x, b), y: mix(S.p0.y, y, b), w: 92, h: 92 };
  };
}, { demo: 1 });

shot('ecg', 14, 16, WHITE, 'ECG: normal sinus rhythm.', (root, S) => {
  const s = svg(root); for (let x = 0; x <= W; x += 60) sv(s, 'line', { x1: x, x2: x, y1: 0, y2: H, stroke: TINT, 'stroke-width': x % 300 ? 2 : 5 }); for (let y = 0; y <= H; y += 60) sv(s, 'line', { y1: y, y2: y, x1: 0, x2: W, stroke: TINT, 'stroke-width': y % 300 ? 2 : 5 });
  const p = sv(s, 'path', { fill: 'none', stroke: BLUE, 'stroke-width': 20, 'stroke-linejoin': 'round', 'stroke-linecap': 'round' }), X0 = 130, X1 = 1700, base = 640, amp = () => 450, tail = u => mix(-.3, 2, tw(u, 1.42, 1.98, E.in));
  // the two heartbeats of the trace fall on the beats
  const phase = q => q + .305 + .02; return q => {
    const hx = u => X0 + (X1 - X0) * u / 2, A = amp(q); let d = ''; const y = u => { const c = phase(u) % 1; return base - A * ecg(c); }; d = `M${hx(tail(q)).toFixed(1)} ${y(tail(q)).toFixed(1)}`; for (let u = tail(q); u <= q; u += .006) d += 'L' + (hx(u)).toFixed(1) + ' ' + y(u).toFixed(1); d += `L${hx(q)} ${y(q)}`; at(p, { d }); const b = tw(q, 0, .07, E.out); return { x: mix(S.p0.x, hx(q), b), y: mix(S.p0.y, y(q), b), w: 76, h: 76 };
  };
}, { demo: 1 });

shot('soap', 16, 18, WHITE, 'The note, drafted', (root, S) => {
  const col = [[BLUE, WHITE], [WHITE, BLUE], [TINT, BLUE], [BLUE, WHITE]], T = [['Subjective', 'Shortness of breath on exertion for 2 weeks. No chest pain.'], ['Objective', 'BP 152/94 mmHg. HR 88. SpO<sub>2</sub> 97%. ECG: normal sinus rhythm.'], ['Assessment', 'Dyspnea on exertion. Essential hypertension, above target.'], ['Plan', 'Increase lisinopril to 20 mg daily. Echocardiogram.']];
  const C = col.map(([bg, fg], i) => { const c = add(root, 'div', '', { position: 'absolute', left: i * 480, top: 0, width: 481, height: H, background: bg, overflow: 'hidden' }), l = add(c, 'div', 'any', { position: 'absolute', left: 0, top: 290, width: 480, textAlign: 'center', fontSize: 560, lineHeight: 1, color: fg, fontStretch: '88%', transformOrigin: '0 0' }, 'SOAP'[i]), h = add(c, 'div', 'mont', { position: 'absolute', left: 46, top: 330, fontSize: 62, color: fg }, T[i][0]), b = words(c, T[i][1], 'inter', { left: 46, top: 440, width: 400, fontSize: 50, fontWeight: 600, lineHeight: 1.24, color: fg === WHITE ? WHITE : INK }); return { c, l, h, b }; }), plus = add(root, 'div', '', { position: 'absolute', zIndex: 60, left: 1680 - 60, top: 905 - 60, width: 120, height: 120 }, '<svg viewBox="-60 -60 120 120"><path d="M0-34V34M-34 0H34" stroke="#006DFD" stroke-width="17" stroke-linecap="round"/></svg>');
  return q => {
    C.forEach(({ c, l, h, b }, i) => { const u = tw(q, i * .25 - .06, i * .25 + .1, E.out5), dn = i % 2 ? -1 : 1; tf(c, 0, (1 - u) * H * dn); const v = tw(q, .98 + i * .03, 1.22 + i * .03, E.io5); tf(l, mix(0, 34, v), mix(0, -235, v), mix(1, .36, v)); l.style.textAlign = 'center'; const k = tw(q, 1.1 + i * .03, 1.3 + i * .03, E.out5); tf(h, 0, (1 - k) * 60); h.style.opacity = k; b.ws.forEach((w, j) => tf(w, 0, (1 - tw(q, 1.12 + i * .04 + j * .022, 1.3 + i * .04 + j * .022, E.out5)) * 70)); });
    const pl = tw(q, 1.34, 1.56, E.back2); plus.style.transform = `scale(${pl}) rotate(${(1 - pl) * -90}deg)`; const Y = 210, P = i => D(i * 480 + 240, Y, 56); let d = track(S.p0, [[.12, P(0), E.out], [.25, P(1), E.sine, 90], [.5, P(2), E.sine, 90], [.75, P(3), E.sine, 90], [1.0, P(3)], [1.25, D(1680, 905, 74), E.in], [2, D(1680, 905, 74)]], q); const ci = clamp(Math.floor(d.x / 480), 0, 3); if (q > .75 && q < 1) d = squash(d, .3 * pulse(q, .75, 12)); if (q > 1.25) d = squash(d, .4 * pulse(q, 1.25, 10)); d.c = (ci === 0 || (ci === 3 && q > .8)) ? WHITE : BLUE; return d;
  };
}, { demo: 1, hudc: WHITE });

shot('quick', 18, 20, PALE, 'Update the Note + Quick Add', (root, S) => {
  const lab = add(root, 'div', 'mont', { position: 'absolute', left: 0, top: 540 - 78, width: W, textAlign: 'center', fontSize: 148, lineHeight: 1, color: WHITE, zIndex: 60 }, '+ Follow-up'), hi = add(root, 'div', '', { position: 'absolute', background: '#BFD9FF' }), hi2 = add(root, 'div', '', { position: 'absolute', background: '#BFD9FF' }), hi3 = add(root, 'div', '', { position: 'absolute', background: '#BFD9FF' }), t = words(root, 'Follow up in 4 weeks with home BP log•', 'mont', { left: 170, top: 190, width: 1500, fontSize: 208, fontWeight: 800, color: INK, lineHeight: 1.12 }), cur_ = add(root, 'div', '', { position: 'absolute', zIndex: 70, left: 1180, top: 610 }, '<svg width="110" height="130" viewBox="0 0 22 26"><path d="M2 2v18l5-4.4 3.2 7.6 3.6-1.5-3.2-7.4H17z" fill="#0B0D12" stroke="#fff" stroke-width="1.6" stroke-linejoin="round"/></svg>');
  return q => {
    const open = tw(q, .04, .34, E.back), press = q > .7 ? .09 * pulse(q, .7, 9) + 0 : 0, close = tw(q, .92, 1.06, E.in), cy = 540; lab.style.opacity = open > .6 && q < 1.06 ? 1 : 0; lab.style.transform = `scale(${(.6 + .4 * open) * (1 - press) * (1 - close)})`; tf(cur_, (1 - tw(q, .3, .66, E.out)) * 620, (1 - tw(q, .3, .66, E.out)) * 420 + tw(q, .9, 1.1, E.in) * 900, 1 - .16 * pulse(q, .68, 10));
    t.style.visibility = q > 1 ? 'visible' : 'hidden'; const sl = slotDot(t); t.ws.forEach((w, i) => tf(w, 0, (1 - tw(q, 1 + i * .035, 1.2 + i * .035, E.out5)) * 230)); const g = tw(q, 1.2, 1.62, E.io), HL = [[hi, 0, 4], [hi2, 4, 6], [hi3, 6, 9]]; HL.forEach(([e, a, b], k) => { const A = mid(t.ws[a].parentNode), Z = mid(t.ws[b - 1].parentNode), L = 152, top = A.y - 122; e.full = Z.x + Z.w / 2 + 14 - L; e.t = top; css(e, { left: L, top, height: 214, width: Math.max(0, e.full * clamp(g * 3 - k)) }); });
    if (q < 1.06) { const w = mix(S.p0.w, 1120, open) * (1 - press) , h = mix(S.p0.h, 300, open) * (1 - press), m = tw(q, 0, .3, E.out); return { x: mix(S.p0.x, 960, m), y: mix(S.p0.y, cy, m), w: mix(w, 70, close), h: mix(h, 70, close) }; }
    const k = Math.min(2, Math.floor(g * 3)), e = HL[k][0], x = 152 + e.full * clamp(g * 3 - k), y = e.t + 107, from = tw(q, 1.06, 1.22, E.io); if (q < 1.22) return track(D(960, cy, 35), [[.16, D(152, hi.t + 107, 35), E.io]], q - 1.06); const f = tw(q, 1.62, 1.76, E.io); return { x: mix(x, sl.x, f), y: mix(y, sl.y, f), w: mix(26, sl.w, f), h: mix(230, sl.w, f) };
  };
}, { demo: 1 });
