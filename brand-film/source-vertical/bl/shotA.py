import sys; sys.path.insert(0, '.')
from steth import *
FPS = 24; T_BURST, T_SNAP, T_END = 25.0, 32.5, 33.75
rng = np.random.default_rng(11)
SW, SH, NU, NV = 1.9, 2.687, 19, 25
gu, gv = np.meshgrid(np.linspace(-.5, .5, NU), np.linspace(-.5, .5, NV), indexing='ij'); LU, LV = (gu * SW).ravel(), (gv * SH).ravel(); nv = NU * NV
_kp = lambda y0, y1, x1: np.array([[x, y, 0] for x in np.linspace(-1.5, x1, 9) for y in np.linspace(y0, y1, 3)])
KEEP, KEEP2 = _kp(.70, 1.18, .82), _kp(1.32, 2.46, 1.2)   # "listening." stays visible until the end, the two lines above it a little less long
def covers(p, a, pts, m=.03):
    q = (pts - np.array([p[0], p[1], 0])) @ rot2(a); return bool(np.any((np.abs(q[:, 0]) < SW / 2 + m) & (np.abs(q[:, 1]) < SH / 2 + m)))
S_ = []  # (T, x, y, rot, cell)
def add(T, x, y, r, cell): S_.append((T, x, y, r, cell))
add(7.5, .16, -1.22, -.13, 0); add(8.75, -.14, -1.02, .05, 12); add(9.375, 1.62, -2.75, .24, 4); add(10.0, .40, -1.0, .045, 8)
last = None; t = 10.3
heroes = [(11.25, -.42, -1.72, -.05, 9), (12.5, .36, -2.42, .04, 10), (14.15, -.04, -1.12, -.03, 13)]
heads = lambda x, y, r, lo=.55: np.array([[a, b, 0] for a in np.linspace(-.85, .85, 5) for b in np.linspace(lo, 1.2, 4 if lo > 0 else 6)]) @ rot2(r).T + (x, y, 0)
guard = [(8.8, 10.0, heads(-.14, -1.02, .05, -.1)), (10.0, 11.3, heads(.40, -1.0, .045)), (11.25, 12.6, heads(-.42, -1.72, -.05)), (12.5, 14.0, heads(.36, -2.42, .04)), (14.1, 16.3, heads(-.04, -1.12, -.03, -.1))]
while t < 17.0:
    for h in heroes:
        if not any(s[0] == h[0] for s in S_) and t >= h[0]: add(*h)
    for _ in range(400):
        x, y, r = rng.uniform(-2.5, 2.5), rng.uniform(-3.7, 3.7), rng.normal(0, .28)
        if t < 16.1 and covers((x, y), r, KEEP) or t < 13.2 and covers((x, y), r, KEEP2): continue
        if any(a - .05 < t < b and len(g) and covers((x, y), r, g) for a, b, g in guard): continue
        if last is not None and np.hypot(x - last[0], y - last[1]) < 1.6: continue
        c_ = int(rng.integers(0, 8)); c_ = next(q % 8 for q in (c_, c_ + 3, c_ + 5, c_ + 1, c_ + 6, c_ + 2, c_ + 4, c_ + 7) if q % 8 not in [z[4] for z in S_ if abs(z[0] - t) < 1.2 and math.hypot(z[1] - x, z[2] - y) < 3][-4:]); add(t, x, y, r, c_); last = (x, y); break
    t += np.interp(t, [10, 12.4, 14, 16, 17], [.3, .15, .085, .06, .06])
add(16.45, -.75, .75, .1, 3); add(16.7, .85, .95, -.12, 2); add(16.95, .62, -1.0, .06, 5); add(17.2, -.5, -.75, .035, 6)
S_.sort(key=lambda q: q[0]); S_.append((21.25, 0, .0, 0., 11)); N = len(S_); TL = np.array([s[0] for s in S_]); Q = N - 1
print('sheets', N, flush=True)
# ---------- resting poses ----------
class M: pass
def ears_xy():
    o = [layout()[0][::4]]
    for b, sg in zip(layout()[1:], (1, -1)):
        e = b[-1]; d = b[-1] - b[-6]; d /= np.linalg.norm(d); nrm = np.array([-d[1], d[0], 0]); o += [b[::4], catmull([e, e + d * .25, e + d * .6 + nrm * sg * -.02, e + d * .85 + nrm * sg * .05, e + d * 1.08 + nrm * sg * .2], 40)]
    return np.vstack(o)[:, :2]
KT = cKDTree(ears_xy())
def heightfield(xy):
    d, _ = KT.query(xy); h = .15 * np.exp(-(d / .2) ** 2); r = np.hypot(xy[:, 0] - C[0], xy[:, 1] - C[1]); return np.maximum(h, .235 * (1 - smooth((r - .34) / .34)))
base = np.zeros((N, nv, 3)); up_i = np.zeros(N)
curl = rng.normal(0, 1, (N, 4))
from scipy.ndimage import maximum_filter, gaussian_filter, map_coordinates
GX, GY, GR = 5.2, 4.2, 40; _nx, _ny = int(2 * GX * GR), int(2 * GY * GR); _xx, _yy = np.meshgrid((np.arange(_nx) + .5) / GR - GX, (np.arange(_ny) + .5) / GR - GY, indexing='ij')
Hm = heightfield(np.stack([_xx.ravel(), _yy.ravel()], 1)).reshape(_nx, _ny)
for i, (T, x, y, r, c) in enumerate(S_):
    P = np.stack([LU, LV, np.zeros(nv)], 1) @ rot2(r).T + (x, y, 0); ij = np.stack([(P[:, 0] + GX) * GR - .5, (P[:, 1] + GY) * GR - .5])
    lx, ly = (_xx - x) * math.cos(r) + (_yy - y) * math.sin(r), -(_xx - x) * math.sin(r) + (_yy - y) * math.cos(r); ins = (np.abs(lx) < SW / 2 + .05) & (np.abs(ly) < SH / 2 + .05)
    sm = gaussian_filter(maximum_filter(Hm, 11), 5)                       # paper bridges over what lies beneath it
    z = map_coordinates(sm, ij, order=1, mode='nearest') + (.026 if i < 10 else .004)
    cu = .05 * abs(curl[i, 1]) * (np.maximum(0, LU / SW * np.sign(curl[i, 2]) * 1.0 + LV / SH * np.sign(curl[i, 3]) * 1.0 - .35) ** 2) * 2.2
    if i == Q: cu = cu * 0
    P[:, 2] = z + cu
    for _ in range(6 if i >= 16 else 0):                                  # nothing underneath may poke through: lift the paper gently where it would
        q_ = np.stack([np.clip((lx / SW + .5) * (NU - 1), 0, NU - 1), np.clip((ly / SH + .5) * (NV - 1), 0, NV - 1)]).reshape(2, -1)
        need = np.where(ins, Hm + .008 - map_coordinates(P[:, 2].reshape(NU, NV), q_, order=1).reshape(_nx, _ny), 0).clip(0)
        if need.max() < .001: break
        P[:, 2] += need.max() if i == Q else map_coordinates(gaussian_filter(maximum_filter(need, 13), 3), ij, order=1, mode='nearest')
    base[i] = P
    zi = np.clip(((lx / SW + .5) * (NU - 1)), 0, NU - 1), np.clip(((ly / SH + .5) * (NV - 1)), 0, NV - 1); top = map_coordinates(P[:, 2].reshape(NU, NV), np.stack([zi[0], zi[1]]).reshape(2, -1), order=1).reshape(_nx, _ny)
    Hm = np.where(ins, np.maximum(Hm, top), Hm)
ROT = np.array([s[3] for s in S_]); POS = np.array([(s[1], s[2], 0) for s in S_]); Zc = base[:, nv // 2, 2]
ang = np.where(rng.random(N) < .5, 1, -1) * rng.uniform(.25, 1.25, N) + rng.choice([math.pi / 2, math.pi * 1.5, 0, math.pi], N, p=[.42, .28, .15, .15]); DIR = np.stack([np.cos(ang), np.sin(ang), 0 * ang], 1); DIST = rng.uniform(4.8, 6.2, N)
for i, q in enumerate(S_):   # sheets that land while a headline sheet is being read come in from the far side of it
    for a, b, hx, hy in ((8.76, 9.99, -.14, -.6), (9.99, 11.3, .40, -.1), (11.24, 12.7, -.42, -.85), (12.49, 14.1, .36, -1.55), (14.14, 16.6, -.04, -.6)):
        if a < q[0] < b and (hx, hy) != (q[1], q[2]) and q[4] < 8: v = np.array([q[1] - hx, q[2] - hy]); v = v / (np.linalg.norm(v) + 1e-6); DIR[i] = (v[0], v[1], 0)
DIST = DIST; DUR = np.where(TL < 9.5, 1.5, rng.uniform(.75, 1.05, N)); DUR[Q] = 3.2; DIR[Q] = (.25, 1, 0); DIST[Q] = 3.4
LIFT = rng.uniform(1.6, 3.4, N); PH = rng.uniform(0, 6.28, N); LIFT[Q] = 2.4
# ---------- burst ----------
rad = POS.copy(); rn = np.linalg.norm(rad, axis=1, keepdims=True) + .25; VB = rad / rn * rng.uniform(.6, 3.4, (N, 1)); VB[:, :2] += rng.normal(0, .45, (N, 2)); VB[:, 2] = rng.uniform(.5, 4.3, N)
AX = rng.normal(0, 1, (N, 3)); AX[:, 2] *= .5; AX /= np.linalg.norm(AX, axis=1, keepdims=True); OM = rng.uniform(.30, 1.05, N) * np.where(rng.random(N) < .14, 2.6, 1)
# a clear space is kept around the question: sheets above it are thrown outwards, the others stay below it
for i in range(N - 1):
    e = POS[i, :2] + VB[i, :2] * 1.2; r0 = np.hypot(*e) + 1e-6; th = math.atan2(e[1] * 1.0, e[0]); ell = 1 / math.hypot(math.cos(th) / 1.95, math.sin(th) / 2.75)
    if VB[i, 2] * 1.2 > 1.5: want = max(r0, ell + rng.uniform(0, 1.5))
    else: want = max(r0, rng.uniform(.8, 3.6))
    VB[i, :2] = (e / r0 * want - POS[i, :2]) / 1.2
if os.path.exists('burst.json'): import json; _b = json.load(open('burst.json')); VB, OM = np.array(_b['VB']), np.array(_b['OM'])   # made by relax.py: no sheet cuts through another
TC = rng.uniform(29.6, 30.6, N); TD = rng.uniform(1.3, 1.65, N)
def slow(t):   # burst clock: explosive start, long slow motion
    q = max(0., t - T_BURST); return 1.05 * (1 - math.exp(-q * 2.6)) + .085 * q
def rodr(P, ax, a):
    c, s = np.cos(a)[:, None, None], np.sin(a)[:, None, None]; k = ax[:, None, :]; return P * c + np.cross(np.broadcast_to(k, P.shape), P) * s + k * (P @ ax[:, :, None]) * (1 - c)
PAGE = np.array([0, 0, 1.6])
flat = np.stack([LU, LV, np.zeros(nv)], 1)
def sheets(t):
    P = base.copy()
    # thumps under the pile while it is buried
    if 17 < t < T_BURST + .01:
        for tb, k in ((23.125, .55), (23.75, .8), (24.06, .5), (24.375, 1.05), (24.69, .7)):
            e = t - tb
            if 0 < e < .6: r = np.hypot(P[..., 0], P[..., 1]); P[..., 2] += .15 * k * np.exp(-((r - 3.6 * e) / .42) ** 2) * math.exp(-3.2 * e)
    tau = TL - t; fly = tau > 0; act = tau < DUR
    P[~act, :, 2] = -60.
    idx = np.where(fly & act)[0]
    if len(idx):
        x = np.clip(tau[idx] / DUR[idx], 0, 1); e = x ** 1.7; ctr = POS[idx] + np.stack([0 * x, 0 * x, Zc[idx]], 1)
        L = base[idx] - ctr[:, None]; wave = .075 * np.sin(LU[None] / SW * 4.2 + PH[idx, None] + 9 * x[:, None]) * np.minimum(1, x * 3)[:, None]; L = L.copy(); L[..., 2] += wave
        axr = np.stack([-DIR[idx, 1], DIR[idx, 0], 0 * x], 1); L = rodr(L, axr, -(.62 * np.sin(np.minimum(x * 2.6, math.pi)) + .15 * np.sin(PH[idx] + x * 7) * x))
        side = np.stack([-DIR[idx, 1], DIR[idx, 0], 0 * x], 1) * (.45 * np.sin(PH[idx] + 5 * x) * x)[:, None]
        P[idx] = L + (ctr + DIR[idx] * (DIST[idx] * e)[:, None] + side + np.stack([0 * x, 0 * x, LIFT[idx] * x ** 1.25], 1))[:, None]
    if t < T_BURST: P[Q, :, 2] += .16 * float(smooth((21.25 + .3 - t) / .3 + 1)) if TL[Q] - t < DUR[Q] else 0
    # little slide on landing
    ld = ~fly & (tau > -.7)
    if ld.any(): k = np.exp(tau[ld] * 9) * .07; P[ld] -= (DIR[ld] * (.07 - k)[:, None] * 0)[:, None]; P[ld, :, 2] += .05 * (np.exp(tau[ld] * 8) * np.abs(np.sin(tau[ld] * 16)))[:, None] * np.abs(LU / SW + LV / SH)
    if t >= T_BURST:
        s = slow(t); ctr = POS + np.stack([0 * Zc, 0 * Zc, Zc], 1); L = base - ctr[:, None]; bend = min(1, s * 2.2)
        L[..., 2] += bend * (.10 * np.sin(LU[None] / SW * 3.6 + PH[:, None] + s * 3.2) + .06 * np.sin(LV[None] / SH * 4 + 2 * PH[:, None] - s * 2))
        a = OM * s; cc = ctr + VB * s; cc[:, 2] += .15 * math.sin(s)
        cc[32, 2] -= .34 * float(smooth((t - T_BURST) / .16) * (1 - smooth((t - 25.8) / .65)))   # this sheet drops faster at first, or it would cut through the one lying on it
        # question sheet: rises calmly and turns over to its blank side
        cc[Q] = (0, 0, mix(Zc[Q], 2.6, smooth((t - T_BURST) / 4))); qa = math.pi * smooth((t - 26.2) / 4.6)
        a = a.copy(); a[Q] = 0
        # everything homes in on the page
        e = np.clip((t - TC) / TD, 0, 1); ee = np.where(e < 1, e ** 3.2, 1); a = a * (1 - smooth(e)); sw = (1 - ee) * smooth(e) * .9
        L = rodr(L, AX, a)
        if t > 29:
            fl = np.einsum('ij,kj->ki', flat, np.eye(3)); LF = np.broadcast_to(flat * .97, L.shape); m = smooth(e)[:, None, None]; L = L * (1 - m) + LF * m
        tgt = PAGE + np.stack([0 * Zc, 0 * Zc, -.02 - .0006 * (N - np.arange(N))], 1); cs, sn = np.cos(sw * 2.2), np.sin(sw * 2.2); d = cc - tgt; d2 = np.stack([d[:, 0] * cs - d[:, 1] * sn, d[:, 0] * sn + d[:, 1] * cs, d[:, 2]], 1); ctr2 = tgt + d2 * (1 - ee)[:, None]
        P = L + ctr2[:, None]
        # hero page
        z = mix(cc[Q][2], PAGE[2], smooth((t - 30) / 2.2)); bow = .1 * math.sin(math.pi * smooth((t - 26.2) / 4.6)); hit = -.10 * math.exp(-7 * max(0, t - 32.2)) * math.sin(max(0, t - 32.2) * 22) if t > 32.2 else 0
        q = flat.copy(); q[:, 2] = bow * (1 - (LU / SW * 2) ** 2) + hit * (1 - (LU / SW * 2) ** 2 * .6); c, s2 = math.cos(qa), math.sin(qa)
        P[Q] = np.stack([q[:, 0] * c + q[:, 2] * s2, q[:, 1], -q[:, 0] * s2 + q[:, 2] * c], 1) + (0, 0, z)
        gone = e >= 1; gone[Q] = False; P[gone, :, 2] -= 60
    return P.reshape(-1, 3)
# ---------- materials ----------
def paper_mat():
    m = mat('paper', (250, 251, 253), rough=.85, spec=.15); nt = m.node_tree; n, L = nt.nodes, nt.links.new; b = next(q for q in n if q.type == 'BSDF_PRINCIPLED')
    im = n.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(os.path.abspath('../tex/forms.png')); im.interpolation = 'Cubic'
    g = n.new('ShaderNodeNewGeometry'); mx = n.new('ShaderNodeMix'); mx.data_type = 'RGBA'; L(g.outputs['Backfacing'], mx.inputs['Factor']); L(im.outputs[0], mx.inputs['A']); mx.inputs['B'].default_value = lin((250, 251, 253))
    mu = n.new('ShaderNodeMix'); mu.data_type = 'RGBA'; mu.blend_type = 'MULTIPLY'; mu.inputs['Factor'].default_value = 1; mu.inputs['B'].default_value = (.80, .805, .815, 1); L(mx.outputs['Result'], mu.inputs['A']); L(mu.outputs['Result'], b.inputs['Base Color']); L(mu.outputs['Result'], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = .13; return m
def wave_color(m, white_c, blue_c, tex=None):
    """Base colour flips from one colour to the other inside a growing circle (radius stored in a value node)."""
    nt = m.node_tree; n, L = nt.nodes, nt.links.new; b = next(q for q in n if q.type == 'BSDF_PRINCIPLED'); g = n.new('ShaderNodeNewGeometry'); sx = n.new('ShaderNodeSeparateXYZ'); L(g.outputs['Position'], sx.inputs[0])
    cb = n.new('ShaderNodeCombineXYZ'); L(sx.outputs[0], cb.inputs[0]); L(sx.outputs[1], cb.inputs[1]); ln = n.new('ShaderNodeVectorMath'); ln.operation = 'LENGTH'; L(cb.outputs[0], ln.inputs[0])
    R = n.new('ShaderNodeValue'); R.label = R.name = 'R'; R.outputs[0].default_value = -1; lt = n.new('ShaderNodeMath'); lt.operation = 'LESS_THAN'; L(ln.outputs['Value'], lt.inputs[0]); L(R.outputs[0], lt.inputs[1])
    mx = n.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs['A'].default_value = lin(white_c); mx.inputs['B'].default_value = lin(blue_c); L(lt.outputs[0], mx.inputs['Factor'])
    if tex:
        im = n.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(os.path.abspath(tex)); M.fa = im.image; im.image.colorspace_settings.name = 'Non-Color'; im.extension = 'CLIP'; im.interpolation = 'Cubic'
        mp = n.new('ShaderNodeMapping'); mp.inputs['Location'].default_value = (.5, -.35 / 2.4, 0); mp.inputs['Scale'].default_value = (1 / 3.5, 1 / 2.4, 1); L(cb.outputs[0], mp.inputs[0]); L(mp.outputs[0], im.inputs[0])
        t2 = n.new('ShaderNodeMix'); t2.data_type = 'RGBA'; t2.inputs['A'].default_value = lin(white_c); t2.inputs['B'].default_value = lin(INK); L(im.outputs[0], t2.inputs['Factor']); L(t2.outputs['Result'], mx.inputs['A'])
    L(mx.outputs['Result'], b.inputs['Base Color'])
    if tex:
        nt.links.new(mx.outputs['Result'], b.inputs['Emission Color']); es = n.new('ShaderNodeMath'); es.operation = 'MULTIPLY'; es.inputs[1].default_value = .42; L(lt.outputs[0], es.inputs[0]); L(es.outputs[0], b.inputs['Emission Strength']); mx.inputs['B'].default_value = tuple(q * .62 for q in lin(blue_c)[:3]) + (1,)
        me = n.new('ShaderNodeRGB'); me.outputs[0].default_value = lin(blue_c); L(me.outputs[0], b.inputs['Emission Color'])
    return R
FLOOR = (238, 243, 250)
def softboxes(): o = lambda *p: tuple(np.array(p) + OFF); return [area(o(1.2, 3.0, 2.6), o(1.2, 0, 0), (9, 2.6), 78), area(o(-2.6, -.5, 2.3), o(1.2, -.1, .1), (3.2, 6), 46), area(o(1.6, -4.2, 1.7), o(1.2, 0, 0), (7, 1.0), 20), area(o(1.2, 0, 7.5), o(1.2, 0, 0), (3.5, 3.5), 30)]
def build(w, h, spp):
    sc = reset(w, h, spp, FPS, .5); M.sc = sc; M.bg = world(FLOOR, .57, .14); sun((.70, -.58, 0), 2.25, .12); area((-1.5, 3.2, 3.4), (.6, 0, 0), (5, .7), 9); area((4.6, .6, 2.8), (1.2, 0, 0), (.6, 3), 5); M.soft = softboxes()
    fm = mat('floor', FLOOR, rough=1, spec=0.); M.R1 = wave_color(fm, FLOOR, BLUE, '../tex/floor.png'); plane(80, fm)
    rb = mat('rubber', BLUE, rough=.3, coat=.35, spec=.35); M.R2 = wave_color(rb, BLUE, (250, 251, 253)); M.st = Steth(rb); link_only(M.soft, [o for o in bpy.data.objects if o.type == 'MESH' and any(m and m.name.startswith('chrome') for m in o.data.materials)])
    pm = paper_mat(); F = []; f0 = np.array(grid_faces(NU, NV))[:, ::-1]; F = np.concatenate([f0 + i * nv for i in range(N)]); uv = np.zeros((N, nv, 2)); 
    for i, s in enumerate(S_): c = s[4]; uv[i, :, 0] = ((c % 4) + .004 + .992 * (gu.ravel() + .5)) / 4; uv[i, :, 1] = 1 - ((c // 4) + .004 + .992 * (.5 - gv.ravel())) / 4
    M.sh = Dyn('sheets', np.zeros((N * nv, 3)), F, pm, uv.reshape(-1, 2)); M.cam = camera(50, 2.); M.cam.rotation_mode = 'QUATERNION'
    M.lift = 0
    # the question sheet uses its own texture
    qm = pm.copy(); qm.name = 'q'; next(n for n in qm.node_tree.nodes if n.type == 'TEX_IMAGE').image = bpy.data.images.load(os.path.abspath('../tex/question.png')); M.sh.me.materials.append(qm)
    mi = np.zeros(len(F), np.int32); mi[Q * len(f0):] = 1; M.sh.me.polygons.foreach_set('material_index', mi)
    uvl = M.sh.me.uv_layers[0]; li = np.zeros(len(M.sh.me.loops), np.int32); M.sh.me.loops.foreach_get('vertex_index', li); uu = uv.reshape(-1, 2).copy(); uu[Q * nv:, 0] = gu.ravel() + .5; uu[Q * nv:, 1] = gv.ravel() + .5; uvl.data.foreach_set('uv', uu[li].astype(np.float32).ravel())
    pb = [next(q for q in mm.node_tree.nodes if q.type == 'BSDF_PRINCIPLED').inputs['Emission Strength'] for mm in (pm, qm)]
    def em(v, extra=0.):
        for q, k in zip(pb, (0, 1)): q.default_value = v + k * extra
    M.em = em; return sc
# ---------- camera: (t, loc, target, upY blend, lens, fstop, focus point) ----------
_c = lambda x, y, z: (C[0] + x, C[1] + y, z)
CAM = [(2.4, _c(-.42, -1.40, .86), _c(-.03, .16, .04), 0, 50, 5.0, _c(-.05, -.24, .17)), (3.1, _c(.16, -1.56, 1.02), _c(.02, .14, .04), 0, 50, 5.0, _c(.02, -.22, .17)), (3.66, _c(.14, -1.8, 3.5), _c(.06, .12, .05), .35, 48, 5.6, _c(-.1, .02, .1)), (4.42, (0, -.10, 8.62), (0, .0, 0), 1, 50, 16, (0, 0, 0)), (17.6, (0, 0, 8.75), (0, 0, 0), 1, 50, 16, (0, 0, 0)), (20.6, (0, 0, 8.7), (0, 0, 0), 1, 50, 16, (0, 0, .4)), (23.6, (0, 0, 6.05), (0, 0, 0), 1, 50, 11, (0, 0, .4)),
       (25.0, (0, 0, 5.9), (0, 0, 0), 1, 50, 11, (0, 0, .4)), (26.0, (.15, -1.6, 7.7), (0, .02, .5), 1, 40, 5.6, (0, 0, 1.2)), (29.6, (.75, -3.1, 8.3), (0, .08, 1.7), 1, 40, 5.6, (0, 0, 2.5)), (31.2, (.35, -2.2, 8.7), (0, 0, 1.4), 1, 41, 5.6, (0, 0, 1.6)), (32.3, (0, -.5, 7.6), (0, 0, 1.5), 1, 48, 8, (0, 0, 1.6)), (33.4, (0, 0, 7.2), (0, 0, 1.6), 1, 50, 8, (0, 0, 1.6)), (35, (0, 0, 7.1), (0, 0, 1.6), 1, 50, 8, (0, 0, 1.6))]
from scipy.interpolate import PchipInterpolator
_t = [c[0] for c in CAM]; _v = np.array([[*c[1], *c[2], c[3], c[4], math.log(c[5]), *c[6]] for c in CAM]); CI = PchipInterpolator(_t, _v)
SHAKE = ((10., 1), (11.25, 1), (12.5, 1.1), (14.15, .8), (8.75, .7), (7.5, .5), (17.2, 1.2), (25., 2.5), (32.2, 1.))
def tune(sc):
    sc.cycles.denoising_input_passes = 'RGB_ALBEDO'; sc.cycles.denoising_prefilter = 'ACCURATE'; sc.cycles.sampling_pattern = 'TABULATED_SOBOL'
    c = sc.cycles; c.diffuse_bounces = 1; c.max_bounces = 3; c.glossy_bounces = 2; c.use_light_tree = False
def set_cam(t):
    v = globals()['CI'](t); loc, tgt = v[:3].copy(), v[3:6]; sh = 0
    for T, k in SHAKE:
        e = t - T
        if 0 < e < .8: sh += k * .035 * math.exp(-8 * e) * math.sin(e * 42)
    loc[2] += sh; d = tgt - loc; f = np.linalg.norm(d); d /= f; up = np.array([0, 0, 1.]) * (1 - v[6]) + np.array([0, 1., 0]) * v[6]; r = np.cross(d, up); r /= np.linalg.norm(r); u = np.cross(r, d)
    M.cam.matrix_world = Matrix([[r[0], u[0], -d[0], loc[0]], [r[1], u[1], -d[1], loc[1]], [r[2], u[2], -d[2], loc[2]], [0, 0, 0, 1]])
    M.cam.data.lens = v[7]; M.cam.data.dof.aperture_fstop = math.exp(v[8]); M.cam.data.dof.focus_distance = abs((v[9:12] - loc) @ d)
LINE_Y = 1.75
def unc(t): return float(smooth((t - 28.7) / 3.1))
def tube_at(t):
    return sweep(M.st.uncoil(unc(t), LINE_Y), M.st.radius(phases(t)), M.st.K)
def chest_at(t):
    V = M.st.dia0.copy(); r = np.hypot(V[:, 0], V[:, 1]); V[:, 2] += .030 * thump(t) * np.maximum(0, 1 - (r / .275) ** 2); return M.st.end0(V + C, unc(t), LINE_Y)
def set_frame(t):
    fa = min(max(int(round(t * 24)), 96), 140); M.fa.filepath = os.path.abspath(f'../tex/fa/{fa:03d}.jpg'); M.fa.reload(); M.em(.14 + .16 * float(smooth((t - 24.98) / .22)) - .17 * float(smooth((t - 30.6) / 1.4)), .20 * float(smooth((t - 25.0) / .5) * (1 - smooth((t - 30.4) / 1.6))))
    M.sh.anim(sheets, t, FPS); M.st.tube.anim(tube_at, t); M.st.pose(t, chest_at, lambda q: unc(q), LINE_Y)
    r = -1 if t < T_BURST else 9.5 * out((t - T_BURST) / 1.5, 2.2) + (30 if t > 27 else 0); M.R1.outputs[0].default_value = r; M.R2.outputs[0].default_value = r
    b = r > 9; M.bg.inputs[0].default_value = lin(BLUE if b else FLOOR)
def run(build, setf):
    w, h, spp = map(int, sys.argv[1:4]); outd = sys.argv[4]; os.makedirs(outd, exist_ok=True); frames = [f for f in eval(sys.argv[5]) if not os.path.exists(f'{outd}/{f:05d}.png')]; sc = build(w, h, spp); tune(sc)
    if os.environ.get('THR'): sc.render.threads_mode = 'FIXED'; sc.render.threads = int(os.environ['THR'])
    sc.render.image_settings.compression = 5
    if not frames: print('DONE nothing to do'); return
    for f in range(min(frames) - 1, max(frames) + 2): set_cam(f / FPS); [M.cam.keyframe_insert(p, frame=f) for p in ('location', 'rotation_quaternion')]; M.cam.data.keyframe_insert('lens', frame=f); M.cam.data.dof.keyframe_insert('focus_distance', frame=f); M.cam.data.dof.keyframe_insert('aperture_fstop', frame=f)
    t0 = time.time()
    for k, f in enumerate(frames):
        fn = f'{outd}/{f:05d}.png'; sc.frame_set(f); setf(f / FPS); sc.render.filepath = os.path.abspath(fn); bpy.ops.render.render(write_still=True)
        if k % 50 == 49: print('PROGRESS', k + 1, '/', len(frames), round((time.time() - t0) / (k + 1), 2), 's/frame', flush=True)
    print('DONE', len(frames), 'frames', round((time.time() - t0) / max(1, len(frames)), 2), 's/frame', flush=True)
if __name__ == '__main__': run(build, set_frame)
