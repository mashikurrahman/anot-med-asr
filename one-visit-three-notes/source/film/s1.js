// ---------- the visit: one line records the conversation (beats 0-20) ----------
scene('visit', 0, 20, WHITE, root => {
  const PX = L(1960, 1080), PY = L(1060, 1270), COL = L(4, 2), FS = L(190, 158), LX = L(-812, -470), LH = 1.02, X = i => (i % COL) * PX, Y = i => Math.floor(i / COL) * PY;
  // who 0 = patient (above the line), 1 = doctor (below). times: when the pen crosses this part of the page, in seconds
  const F = [{ who: 0, l: ['Achoo!'], t: [0, 2.0], w: [[2.0]] }, { who: 1, l: ['Bless you.'], id: 'd0_am_michael', t: [2.0, 2.92] }, { who: 0, l: L(['Two weeks of this.', 'And itchy eyes.'], ['Two weeks', 'of this. And', 'itchy eyes.']), id: 'p1_af_bella', t: [2.92, 4.88] }, { who: 1, l: ['Any fever?'], id: 'd1_am_michael', t: [4.88, 5.82] },
    { who: 0, l: ['No.'], id: 'p2_af_bella', t: [5.82, 6.52], fs: 1.5 }, { who: 1, l: L(['Seasonal allergies.'], ['Seasonal', 'allergies.']), id: 'd3', t: [6.52, 7.86] }, { who: 1, l: ['Cetirizine,', '10 mg,'], id: 'd4', t: [7.86, 9.72] }, { who: 1, l: ['once a day.'], id: 'd4', from: 3, t: [9.72, 10.6] }];
  F.forEach((f, i) => { f.c = [X(i), Y(i) + (f.who ? L(150, 180) : -L(120, 160))]; });
  const world = add(root, 'div', '', { position: 'absolute', left: 0, top: 0, width: 1, height: 1, transformOrigin: '0 0' }), s = svg(root, { transformOrigin: '0 0' }), line = ln(s, BLUE, 14); root.insertBefore(s, world);
  F.forEach((f, i) => {
    const fs = FS * (f.fs || 1), n = f.l.length; let k = f.from || 0; f.tx = f.l.map((l, j) => { const y = f.who ? Y(i) + L(166, 164) + j * fs * LH : Y(i) - L(105, 110) - (n - j) * fs * LH, b = text(world, l, 'mont', { fontSize: fs, top: y, color: f.who ? BLUE : INK, left: 0 }); b.t = b.ws.map((w, m) => i ? LN[f.id].t + LN[f.id].w[Math.min(LN[f.id].w.length - 1, l === '10 mg,' ? m + 1 : k++)] : 2); return b; });
    f.lab = add(world, 'div', 't inter', { fontSize: L(46, 44), color: MUTE, top: f.who ? Y(i) + L(112, 108) : Y(i) - L(105, 110) - n * fs * LH - L(62, 60) }, f.who ? 'Doctor' : 'Patient');
  });
  // the trace: the voice, drawn with one stroke, row by row
  const pts = [], times = []; let ph = 0; F.forEach((f, i) => {
    const n = 1100; for (let j = 0; j <= n; j++) { const u = j / n, x = X(i) - PX / 2 + u * PX, t = mix(f.t[0], f.t[1], u), a = i ? env(t) : 0; ph += PX / n * (2 * Math.PI / 58); pts.push([x, Y(i) + Math.sin(ph) * a * L(92, 84) * (.75 + .25 * Math.sin(ph * .37))]); times.push(t); }
    if (i % COL === COL - 1 && i < F.length - 1) { const xe = X(i) + PX / 2, xs = X(i + 1) - PX / 2, y0 = Y(i), y1 = Y(i + 1), m = y0 + L(530, 575), q = sample(`M${xe} ${y0}C${xe + 380} ${y0} ${xe + 380} ${m} ${xe} ${m}L${xs} ${m}C${xs - 380} ${m} ${xs - 380} ${y1} ${xs} ${y1}`, 60); q.forEach((p, j) => { pts.push(p); times.push(f.t[1] - .1 + .14 * j / q.length); }); }
  }); for (let i = 1; i < times.length; i++) times[i] = Math.max(times[i], times[i - 1]);
  // sneeze
  const ah = text(world, 'Ah…', 'mont', { fontSize: L(300, 250), color: INK }), ah2 = text(world, 'ah…', 'mont', { fontSize: L(430, 380), color: INK });
  const boom = add(root, 'div', '', { position: 'absolute', left: -200, top: -200, width: W + 400, height: H + 400, background: BLUE, overflow: 'hidden', transformOrigin: '50% 50%' }), bs = svg(boom, { left: 200, top: 200 }), drops = Array.from({ length: 64 }, (_, i) => ({ e: sv(bs, 'circle', { fill: WHITE }), a: rnd(i) * 6.283, v: .35 + .9 * rnd(i + 90), r: 5 + 34 * rnd(i + 200) ** 3 }));
  const choo = add(boom, 'div', 't mont', { textAlign: 'center', lineHeight: .84, fontWeight: 900, color: WHITE, left: 200, top: 200, letterSpacing: '-.05em' }); choo.ls = []; L(['CHOO!'], ['CH', 'OO!']).forEach((l, i) => { if (i) add(choo, 'br'); [...l].forEach(c => choo.ls.push(add(choo, 'span', 'w', {}, c))); }); let cw, cs; const Q = V ? 90 : 0;
  // camera: [seconds, x, y, scale, rotation]
  const all = { x: (COL - 1) * PX / 2, y: (F.length / COL - 1) * PY / 2, s: L(.23, .3) }, cam = t => {
    let x = F[0].c[0], y = L(-60, -120), z = 1, r = 0; if (t < 2) { const u = E.sine(seg(t, 0, 1.16)); z = mix(1.12, .92, u); r = -5 * u; y = mix(L(-90, -140), L(-130, -170), u); x = L(-60, -30) * u; } else { z = 1; r = 0; y = mix(0, F[0].c[1], 0); }
    F.forEach((f, i) => { if (!i) return; const u = tw(t, f.t[0] - .2, f.t[0] + .2, E.io5), d = 26 * E.sine(seg(t, f.t[0], f.t[1])); x = mix(x, f.c[0] - 13 + d, u); y = mix(y, f.c[1], u); });
    const o = tw(t, 10.42, 10.98, E.io5); x = mix(x, all.x, o); y = mix(y, all.y - L(560, 480), o); z = mix(z, all.s, o) * (1 + .03 * seg(t, 10.8, 12)); return { x, y, z, r };
  };
  const title = rise(root, 'One visit.', 'mont', { left: 0, width: W, textAlign: 'center', top: L(112, 200), fontSize: L(190, 176), color: INK });
  return b => {
    const t = b * BEAT, c = cam(t), flat = 1 - tw(b, 19.25, 19.95, E.in), yl = L(790, 1230);
    if (!cw) { fit(choo, W * L(.86, .92)); cw = choo.offsetWidth; F.forEach((f, i) => { f.tx.forEach(e => e.style.left = X(i) + LX + 'px'); f.lab.style.left = X(i) + LX + 6 + 'px'; }); css(ah, { left: L(-760, -470), top: L(-400, -440) }); css(ah2, { left: L(-60, -260), top: L(-560, -760) }); css(choo, { left: 200 + (W - cw) / 2, top: 200 + H / 2 - choo.offsetHeight * L(.5, .5) }); }
    const wy = mix(yl, H / 2 - c.y * c.z + L(0, 70) * (1 - seg(t, 10.42, 10.98)) * seg(t, 1.2, 2.1), flat); world.style.transform = `translate(${W / 2 - c.x * c.z}px,${wy}px) scale(${c.z},${c.z * Math.max(flat, .0001)}) rotate(${c.r}deg)`;
    s.style.transform = `translate(${W / 2 - c.x * c.z}px,${wy}px) scale(${c.z}) rotate(${c.r}deg)`; let n = 0; while (n < times.length && times[n] <= t) n++; const bend = t < 1.3 ? E.in(seg(t, 0, 1.16)) : 0, pre = t < 2;
    let d = ''; if (pre) { const xe = mix(-PX * .52, PX * .34, E.sine(seg(t, -.25, 1.2))); for (let i = 0; i <= 700; i++) { const u = i / 700, x = mix(-PX * .7, xe, u), k = clamp((x + PX * .5) / (PX * .84)); d += (i ? 'L' : 'M') + P(x) + ' ' + P(-L(210, 260) * k ** 2.2 * bend + Math.sin(x * .11 + t * 9) * env(t - (1 - u) * .45) * 60 * Math.min(1, (1 - u) * 9)); } }
    else { d = 'M-6000 0'; for (let i = 0; i < n; i++) d += 'L' + P(pts[i][0]) + ' ' + P(pts[i][1] * flat); if (flat < 1) d += `L${P(mix(pts[n - 1][0], 9000, E.io(1 - flat)))} ${P(pts[n - 1][1] * flat)}`; }
    at(line, { d, 'stroke-width': mix(14, 14 * c.z ** -.55, flat < 1 ? flat : 1) / (flat < 1 ? mix(c.z, 1, flat) : 1) });
    const h1 = tw(t, .05, .3, E.back), h2 = tw(t, .58, .86, E.back); vis(ah, pre && h1 > 0 && t < 1.2); vis(ah2, pre && h2 > 0 && t < 1.2); css(ah, { transformOrigin: '0 100%' }); css(ah2, { transformOrigin: '0 100%' }); tf(ah, 0, -26 * seg(t, .3, 1.2), [.8 + .2 * h1, h1 * (1 + .16 * E.in(seg(t, .3, 1.2)))], -2 * seg(t, .2, 1.2)); tf(ah2, 0, -40 * E.in(seg(t, .7, 1.2)), [.8 + .2 * h2, h2 * (1 + .3 * E.in(seg(t, .75, 1.2)))], -3 * seg(t, .6, 1.2));
    F.forEach((f, i) => { f.tx.forEach(e => e.ws.forEach((w, m) => { const u = tw(t, e.t[m] - .1, e.t[m] + .2, E.back); vis(w, i ? u > 0 : t > 2); if (i) tf(w, 0, (f.who ? -1 : 1) * (1 - u) * 90, [1, .4 + .6 * u]); })); vis(f.lab, i ? t > f.t[0] + .02 : t > 2.1); f.lab.style.opacity = (i ? tw(t, f.t[0], f.t[0] + .25) : 1) * (1 - seg(t, 10.42, 10.7)); });
    // the sneeze itself: full blue, letters thrown out, then time slows and everything collapses back into the line
    const on = t >= 1.2 && t < 2.12; boom.style.display = on ? 'block' : 'none'; if (on) {
      const q = t - 1.2, fly = 1 - Math.exp(-q * 13), slow = q * .22, k = 1 - tw(q, .66, .9, E.in), sh = Math.exp(-q * 9); boom.style.transform = `translate(${sh * 34 * Math.sin(q * 95)}px,${sh * 26 * Math.cos(q * 80)}px) scaleY(${Math.max(k, 7 / H)})`;
      choo.ls.forEach((l, i) => { const o = V ? [-.6, .6, -1, 0, 1][i] : i - 2; tf(l, o * (16 * fly + slow * 70), (rnd(i + 3) - .5) * (90 * fly + 260 * slow), mix(.25, 1, E.back(clamp(q / .16))) + slow * .22, (rnd(i + 7) - .5) * (14 * fly + 26 * slow)); });
      drops.forEach((p, i) => { const R = (L(1150, 1180)) * p.v * (fly + slow * .35); at(p.e, { cx: W / 2 + Math.cos(p.a) * R, cy: H / 2 + Math.sin(p.a) * R * L(.72, 1.15) + 160 * q * q, r: Math.max(0, p.r * (.4 + fly)) }); });
    }
    title.go(b, [wb('n1', 0) - .25, wb('n1', 1) - .2], 19.45);
  };
}, { hud: b => seg(b, 18, 18.6) });
