import sys, json; sys.path.insert(0, '.')
import shotA as A, shotB as B
from shotB import *; from shotA import _nx, _ny, _xx, _yy
KP = .00442; lw = lambda p: np.stack([(np.asarray(p)[:, 0] - 688) * KP, 1.72 - np.asarray(p)[:, 1] * KP], 1)
T_W, Y0 = 65.0, 1.72 - 229.5 * KP
A.BEATS[:] = [(65.0, 1), (66.25, 1), (67.5, 1), (68.75, 1), (70.0, 1), (71.25, 1)]
# ---------- three stacks ----------
rg = np.random.default_rng(21); ST = []; CS = ((-.50, -.10), (.50, -1.24), (-.46, -2.38)); t = 60.0; k = 0
while t < 63.0:
    c = [0, 1, 2, 1, 0, 2][k % 6]
    if not (c == 0 and t > 61.55 or c == 1 and t > 62.2 or c == 2 and t > 62.8): ST.append((t + .16, c, 0))
    t += .625 / 8; k += 1
ST += [(61.875, 0, 1), (62.5, 1, 1), (63.125, 2, 1)]; ST.sort(); NS = len(ST); SPOS = []
for T, c, cov in ST: j = 0 if cov else 1; SPOS.append((CS[c][0] + j * rg.normal(0, .035), CS[c][1] + j * rg.normal(0, .03), 0 if cov else rg.normal(0, .03)))
SPOS = np.array(SPOS); STT = np.array([s[0] for s in ST]); SC_ = np.array([s[1] for s in ST]); COV = np.array([s[2] for s in ST]); SPH = rg.uniform(0, 6.28, NS); SDR = np.where(COV == 1, .62, .5)
# the three stacks overlap like a hand of cards: every sheet rests on what already lies beneath it
HF = np.zeros((_nx, _ny)); SBASE = np.zeros((NS, nv, 3))
for i, (x, y, r_) in enumerate(SPOS):
    P = np.stack([LU, LV, np.zeros(nv)], 1) @ rot2(r_).T + (x, y, 0); ij = np.stack([(P[:, 0] + GX) * GR - .5, (P[:, 1] + GY) * GR - .5]); lx, ly = (_xx - x) * math.cos(r_) + (_yy - y) * math.sin(r_), -(_xx - x) * math.sin(r_) + (_yy - y) * math.cos(r_); ins = (np.abs(lx) < SW / 2 + .03) & (np.abs(ly) < SH / 2 + .03)
    P[:, 2] = map_coordinates(gaussian_filter(maximum_filter(HF, 13), 6), ij, order=1, mode='nearest') + .013; SBASE[i] = P
    zi = np.clip((lx / SW + .5) * (NU - 1), 0, NU - 1), np.clip((ly / SH + .5) * (NV - 1), 0, NV - 1); top = map_coordinates(P[:, 2].reshape(NU, NV), np.stack([zi[0], zi[1]]).reshape(2, -1), order=1).reshape(_nx, _ny); HF = np.where(ins, np.maximum(HF, top), HF)
SDX, SDY = (-1, 1, -.45), (.75, .15, -1)
def stacks(t):
    P = np.zeros((NS, nv, 3))
    for i in range(NS):
        tau = STT[i] - t; x, y, r = SPOS[i]
        if tau > SDR[i] or t > 66.2: P[i] = flat + (0, 0, -60); continue
        e = float(np.clip(tau / SDR[i], 0, 1)) if tau > 0 else 0; e2 = e ** 1.6; o = float(inn((t - 64.93 - .004 * (NS - i)) / .62, 2.2))
        if e == 0 and o == 0: q = SBASE[i].copy(); q[:, 2] += .03 * math.exp(9 * tau) * abs(math.sin(tau * 17)) * (LV / SH * 2) ** 2; P[i] = q; continue
        q = flat.copy(); m = max(e, o); q[:, 2] = SBASE[i][:, 2] * (1 - smooth(m * 3)) + SBASE[i][nv // 2, 2] * smooth(m * 3)
        q[:, 2] += .10 * np.sin(LU / SW * 4 + SPH[i] + 8 * e) * min(1, e * 3) * (0 if COV[i] else 1) + .12 * e * (LV / SH * 2) ** 2
        c = SC_[i]; dx, dy = SDX[c], SDY[c]     # exit: each stack is whisked away as one gust, top sheets first
        P[i] = place(q, x + .8 * e2 * math.sin(SPH[i]) + dx * 5.2 * o, y - 5.2 * e2 + dy * 6.4 * o, 2.2 * e2 + .9 * o * math.sin(math.pi * min(1, o)), r + .5 * e2 * math.sin(SPH[i]) - dx * .7 * o, .5 * e + .5 * o * dy, .5 * o * dx)
    return P.reshape(-1, 3)
# ---------- tube: coil → line → heartbeat of the logo ----------
ECG = np.array([(-400, 229.5), (437, 229.5), (590, 229.5), (606, 226), (616, 212), (631, 178), (640, 200), (656, 247), (665, 205), (684, 102), (699, 190), (713, 259), (724, 226), (735, 200), (746, 193), (762, 192.5), (940, 192.5), (1776, 192.5)], float); EW = lw(ECG)
_f = PchipInterpolator(EW[:, 0], EW[:, 1]); _xs = np.linspace(-4.7, 4.7, 6000); _L = np.r_[0, np.cumsum(np.hypot(np.diff(_xs), np.diff(_f(_xs))))]
XS = np.interp(np.linspace(_L[-1], 0, 460), _L, _xs)     # descending: the chest-piece end lies on the right
def uncC(t): return float(smooth((t - 72.35) / 1.25))
def lineC(t):
    if t < 73.62: P = M.st.uncoil(uncC(t), Y0).copy(); P[:, 0] += np.linspace(1, -1, len(P)) * 2.6 * float(inn((t - 73.0) / .6, 2)); return P
    xl = mix(-4.7, -1.105, float(inout((t - 73.95) / .5, 3))); xr = mix(4.7, 1.11, float(inout((t - 73.95) / .5, 3))); x = np.clip(XS, xl, xr); ii = np.arange(len(XS)); x = np.where(XS > xr, xr + 1e-4 * (np.searchsorted(-XS, -xr) - ii), np.where(XS < xl, xl - 1e-4 * (ii - np.searchsorted(-XS, -xl) + 1), XS)); M.vis = (XS >= xl) & (XS <= xr); fr = -3.4 + 10.5 * (t - 73.6); g = smooth((fr - x) / .9); y = Y0 + (_f(x) - Y0) * g; wob = .10 * np.exp(-((x - fr + .3) / .3) ** 2) * np.sin((x - fr) * 16) * (np.abs(x) > .9); return np.stack([x, y + wob, np.full_like(x, R0 * 1.02)], 1)
def tubeC(t):
    P = lineC(t); R = M.st.radius(phases(t, A.BEATS)) if t < 72.3 else np.full(M.st.n, R0)
    if t > 73.62: v = M.vis; R = np.where(v | np.roll(v, 1) | np.roll(v, -1), R, 0)
    if t > 74.44: P = P + (0, 0, -60)
    return sweep(P, R, M.st.K)
# ---------- logo solids ----------
def solid(ring, th=.075):
    c = bpy.data.curves.new('l', 'CURVE'); c.dimensions = '2D'; c.fill_mode = 'BOTH'; c.extrude = th / 2 - .010; c.bevel_depth = .010; c.bevel_resolution = 1; p = lw(ring); ar = .5 * np.sum(p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1]); p = p if ar > 0 else p[::-1]; p = p[np.linalg.norm(p - np.roll(p, 1, 0), axis=1) > .004]; c.offset = -.008; s = c.splines.new('POLY'); s.points.add(len(p) - 1); s.points.foreach_set('co', np.c_[p, np.zeros(len(p)), np.ones(len(p))].ravel()); s.use_cyclic_u = True
    o = bpy.data.objects.new('l', c); bpy.context.collection.objects.link(o); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o)
    V = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get('co', V); return V.reshape(-1, 3) + (0, 0, th / 2), [tuple(q.vertices) for q in me.polygons]
def pulseL(t): return .035 * sum(math.exp(-7 * (t - b)) * math.sin(min((t - b) * 20, math.pi)) for b in (77.5, 77.81, 78.75, 79.06) if t > b)
def grow(V, y0f, t0, f=2.0, z=.5):
    y0 = y0f(V[:, 0]) if callable(y0f) else y0f
    def fn(t):
        g = float(spring(t - t0, f, z)) if t > t0 else 0; P = V.copy(); P[:, 1] = y0 + (V[:, 1] - y0) * g; P[:, 2] = V[:, 2] * (1 + pulseL(t) * 6) + (0 if t > t0 - .02 else -60); s = 1 + pulseL(t); P[:, 0] *= s; P[:, 1] = Y0 + (P[:, 1] - Y0) * s; return P
    return fn
def main_fn(V):
    y = _f(V[:, 0]); ecg = (V[:, 0] > EW[2, 0]) & (V[:, 0] < lw([(936, 0)])[0, 0]); base = np.where(V[:, 0] < 0, Y0, _f(lw([(938, 0)])[0, 0]))
    def fn(t):
        ga = float(spring(t - 74.375, 1.9, .5)) if t > 74.375 else 0; gh = float(spring(t - 74.53, 1.9, .5)) if t > 74.53 else 0; g = np.where(ecg, 1, np.where(V[:, 0] < 0, ga, gh)); P = V.copy(); thin = np.clip(V[:, 1] - base, -.062, .062); P[:, 1] = base + np.where(ecg, V[:, 1] - base, thin + (V[:, 1] - base - thin) * g); P[:, 2] += 0 if t > 74.36 else -60; s = 1 + pulseL(t); P[:, 0] *= s; P[:, 1] = Y0 + (P[:, 1] - Y0) * s; P[:, 2] *= 1 + pulseL(t) * 6; return P
    return fn
def drop(V, t0):
    c = V.mean(0)
    def fn(t):
        e = float(out((t - t0 + .28) / .28, 1.6)); s = 1 + pulseL(t); P = (V - c) @ rot2(1.2 * (1 - e)).T * (1 + .25 * (1 - e)) + c + (0, 0, 2.2 * (1 - e) if t > t0 - .28 else -60); P[:, 0] *= s; P[:, 1] = Y0 + (P[:, 1] - Y0) * s; return P
    return fn
def ctaB(V):
    def fn(t):
        e = t - 75.95
        if e < 0: return V + (0, 0, -60)
        z = 1.8 * (1 - float(out(e / .36, 2))) if e < .36 else .05 * math.exp(-9 * (e - .36)) * abs(math.sin((e - .36) * 16)); p = math.exp(-((t - 78.125) / .09) ** 2); return place(V * (1 - .045 * p, 1 - .045 * p, 1), 0, -1.98, z - .03 * p, 0, .9 * (1 - float(out(e / .36, 2))))
    return fn
def floorC():
    m = mat('floorC', FLOOR, rough=1, spec=0.); nt = m.node_tree; n, L = nt.nodes, nt.links.new; b = next(q for q in n if q.type == 'BSDF_PRINCIPLED'); g = n.new('ShaderNodeNewGeometry'); mp = n.new('ShaderNodeMapping'); mp.inputs['Location'].default_value = (.5, 3.8 / 6.4, 0); mp.inputs['Scale'].default_value = (1 / 6.4, 1 / 6.4, 1); im = n.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(os.path.abspath('../tex/fc/01700.png')); im.image.colorspace_settings.name = 'Non-Color'; im.extension = 'CLIP'; L(g.outputs['Position'], mp.inputs[0]); L(mp.outputs[0], im.inputs[0]); sp = n.new('ShaderNodeSeparateColor'); L(im.outputs[0], sp.inputs[0])
    def mx(a, b_, f): q = n.new('ShaderNodeMix'); q.data_type = 'RGBA'; (L(a, q.inputs['A']) if hasattr(a, 'links') else setattr(q.inputs['A'], 'default_value', a)); (L(b_, q.inputs['B']) if hasattr(b_, 'links') else setattr(q.inputs['B'], 'default_value', b_)); L(f, q.inputs['Factor']); return q.outputs['Result']
    ink = mx(mx(lin(FLOOR), lin((1, 18, 56)), sp.outputs[0]), lin(BLUE), sp.outputs[1])
    ln = n.new('ShaderNodeVectorMath'); ln.operation = 'LENGTH'; sxy = n.new('ShaderNodeSeparateXYZ'); L(g.outputs['Position'], sxy.inputs[0]); L(g.outputs['Position'], ln.inputs[0]); R = n.new('ShaderNodeValue'); lt = n.new('ShaderNodeMath'); lt.operation = 'GREATER_THAN'; L(ln.outputs['Value'], lt.inputs[0]); L(R.outputs[0], lt.inputs[1])
    wt = lin((252, 253, 255)); L(mx(ink, mx(tuple(q * .62 for q in lin(BLUE)[:3]) + (1,), tuple(q * .62 for q in wt[:3]) + (1,), sp.outputs[2]), lt.outputs[0]), b.inputs['Base Color']); L(mx(lin(BLUE), wt, sp.outputs[2]), b.inputs['Emission Color']); es = n.new('ShaderNodeMath'); es.operation = 'MULTIPLY'; es.inputs[1].default_value = .42; L(lt.outputs[0], es.inputs[0]); L(es.outputs[0], b.inputs['Emission Strength']); return m, im.image, R
def buildC(w, h, spp):
    sc = reset(w, h, spp, FPS, .5); M.sc = sc; M.bg = world(FLOOR, .57, .14); sun((.70, -.58, 0), 2.25, .12); fm, M.fi, M.R1 = floorC(); plane(80, fm); M.soft = softboxes()
    rb = mat('rubber', BLUE, rough=.3, coat=.35, spec=.35); M.st = Steth(rb); link_only(M.soft, [o for o in bpy.data.objects if o.type == 'MESH' and any(m and m.name.startswith('chrome') for m in o.data.materials)]); M.pm = paper_mat(); f0 = np.array(grid_faces(NU, NV))[:, ::-1]; F = np.concatenate([f0 + i * nv for i in range(NS)]); uv = np.zeros((NS, nv, 2)); mats = [M.pm]; mi = np.zeros(len(F), np.int32); M.cv = []
    for i in range(NS):
        if COV[i]: uv[i] = np.stack([gu.ravel() + .5, gv.ravel() + .5], 1); mats.append(img_mat(f'../tex/cov/{SC_[i]}_00.jpg', f'cov{SC_[i]}')); M.cv.append((STT[i], SC_[i], mats[-1][1])); mats[-1] = mats[-1][0]; mi[i * len(f0):(i + 1) * len(f0)] = len(mats) - 1
        else: c = i % 8; uv[i, :, 0] = ((c % 4) + .004 + .992 * (gu.ravel() + .5)) / 4; uv[i, :, 1] = 1 - ((c // 4) + .004 + .992 * (.5 - gv.ravel())) / 4
    M.o = [(Dyn('stacks', np.zeros((NS * nv, 3)), F, uv=uv.reshape(-1, 2), mats=mats, mat_idx=mi), stacks)]
    lm = mat('logo', tuple(np.array(lin(BLUE)[:3]) * .60 + 1e-9), rough=.45, spec=.25); bb = next(q for q in lm.node_tree.nodes if q.type == 'BSDF_PRINCIPLED'); bb.inputs['Base Color'].default_value = (*(np.array(lin(BLUE)[:3]) * .15), 1); bb.inputs['Specular IOR Level'].default_value = 0; bb.inputs['Emission Color'].default_value = lin(BLUE); bb.inputs['Emission Strength'].default_value = .86   # exact brand blue
    for r in json.load(open('../tex/logo.json')):
        b0, b1, b2, b3 = r['b']
        if b1 > 340: continue
        V, Fc = solid(r['p']); d = Dyn('logo', V, Fc, lm, smooth=False)
        if b0 == 346: fn = main_fn(V)
        elif b0 == 564: fn = grow(V, V[:, 1].max(), 74.45)
        elif b0 == 762: fn = grow(V, V[:, 1].max() if b1 > 100 else V[:, 1].min(), 74.61)
        else: fn = drop(V, 75.0)
        M.o.append((d, fn))
    V, Fc = slab(4.1, 1.0777, .5388, .18, 20); cm = mat('cta', BLUE, rough=.35, spec=.3); b = next(q for q in cm.node_tree.nodes if q.type == 'BSDF_PRINCIPLED'); im = cm.node_tree.nodes.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(os.path.abspath('../tex/cta.png')); cm.node_tree.links.new(im.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = .86; dk = cm.node_tree.nodes.new('ShaderNodeHueSaturation'); dk.inputs['Value'].default_value = .15; cm.node_tree.links.new(im.outputs[0], dk.inputs['Color']); cm.node_tree.links.new(dk.outputs[0], b.inputs['Base Color']); b.inputs['Specular IOR Level'].default_value = 0; M.o.append((Dyn('cta', V, Fc, cm, np.stack([V[:, 0] / 4.1 * .98 + .5, V[:, 1] / 1.0777 * .98 + .5], 1), smooth=False), ctaB(V)))
    for ob in bpy.data.objects:   # no coloured glow on the floor around logo and button
        if ob.type == 'MESH' and any(m and m.name.split('.')[0] in ('logo', 'cta') for m in ob.data.materials): ob.visible_diffuse = False; ob.visible_glossy = False
    M.cam = camera(50, 8.); M.cam.rotation_mode = 'QUATERNION'; return sc
CAMC = [(59.9, (.35, -2.3, 8.15), (0, -.12, .2), 1, 50, 11, (0, -1, .2)), (61.9, (-.15, -2.1, 8.2), (0, -.13, .2), 1, 50, 11, (0, -1, .2)), (64.6, (-.4, -1.9, 8.3), (0, -.12, .2), 1, 50, 11, (0, -1, .2)), (65.9, (0, -.2, 8.8), (0, -.02, 0), 1, 50, 14, (0, 0, 0)), (68.5, (0, 0, 8.68), (0, 0, 0), 1, 50, 14, (0, 0, 0)), (71.9, (0, 0, 8.5), (0, 0, 0), 1, 50, 14, (0, 0, 0)), (73.6, (0, .35, 8.0), (0, .55, 0), 1, 50, 14, (0, 0, 0)), (74.36, (0, .3, 8.6), (0, .5, 0), 1, 50, 14, (0, 0, 0)), (75.5, (0, -1.25, 16.2), (0, -1.05, 0), 1, 50, 14, (0, 0, 0)), (77, (0, -1.15, 16.7), (0, -1.15, 0), 1, 50, 14, (0, 0, 0)), (80.2, (0, -1.15, 16.3), (0, -1.15, 0), 1, 50, 14, (0, 0, 0))]
A.CI = PchipInterpolator([c[0] for c in CAMC], np.array([[*c[1], *c[2], c[3], c[4], math.log(c[5]), *c[6]] for c in CAMC]))
A.SHAKE = ((61.875, .8), (62.5, .8), (63.125, .9), (65.0, 1.2), (74.375, .8), (75.0, .6), (75.95, .3))
A.LINE_Y = Y0
def chestC(t): V = M.st.dia0.copy(); r = np.hypot(V[:, 0], V[:, 1]); V[:, 2] += .030 * thump(t, A.BEATS) * np.maximum(0, 1 - (r / .275) ** 2); return M.st.end0(V + C, uncC(t), Y0)
def setC(t):
    f = int(round(t * 24))
    if 1: M.fi.filepath = os.path.abspath(f'../tex/fc/{min(f, 1920):05d}.png'); M.fi.reload()
    M.R1.outputs[0].default_value = -1 if t < T_W else 9.5 * float(out((t - T_W) / 1.1, 2.0)) + (30 if t > 66.05 else 0); M.bg.inputs[0].default_value = lin(BLUE if t < 65.6 else FLOOR)
    for T, c, im in M.cv: im.filepath = os.path.abspath(f'../tex/cov/{c}_{int(np.clip((t - T - .08) * 17, 0, 21)):02d}.jpg'); im.reload()
    for d, fn in M.o: d.anim(fn, t, FPS)
    M.st.tube.anim(tubeC, t); M.st.pose(t, chestC, uncC, Y0); sh = 2.6 * float(inn((t - 73.0) / .6, 2)); hide = t < 64.95 or t > 73.6
    up = -.62 * (1 - float(out((t - 65.0) / .30, 2.2)))
    M.st.tube.ob.location.z = up
    for d in M.st.parts + [M.st.chest, M.st.dia, M.st.ring, M.st.stem]: d.ob.hide_render = hide; d.ob.location.x = 0; d.ob.location.z = up
    for d in M.st.parts: d.ob.location.x = -sh
    for d in (M.st.chest, M.st.dia, M.st.ring, M.st.stem): d.ob.location.x = sh
    M.st.tube.ob.hide_render = t < 64.95
if __name__ == '__main__': run(buildC, setC)
