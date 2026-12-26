import sys; sys.path.insert(0, '.')
import shotA as A
from shotA import *
T0B = 32.25
px = lambda x, y: np.array([(x / 1024 - .5) * SW, (.5 - y / 1448) * SH])
W_ = [35.98, 36.08, 36.22, 36.42, 36.6, 36.72, 36.9, 37.08, 37.5, 37.7, 37.88, 38.12, 38.28, 38.75, 38.85, 39.0, 39.2, 39.42, 39.64, 39.86, 40.1, 40.42, 40.72, 40.95, 41.45, 41.7, 41.88, 42.05, 42.28, 42.46, 42.64, 42.86, 43.08, 43.42, 43.6]
_r = np.random.default_rng(3); WA = _r.uniform(.09, .17, len(W_)); WK = _r.uniform(.30, .46, len(W_))
def wave(x, t):
    y = np.zeros_like(x)
    for w, a, k in zip(W_, WA, WK):
        e = t - w + .1
        if -.1 < e < 1.2: c = -1.9 + 4.4 * e; y += .62 * a * np.exp(-((x - c) / .30) ** 2) * np.sin(2 * np.pi * (x - c) / (k * .9))
    return y
def tubeB(t):
    P = M.st.uncoil(unc(t), LINE_Y).copy(); P[:, 1] += wave(P[:, 0], t)
    R = np.full(M.st.n, R0)
    for w, a in zip(W_, WA):
        e = t - w + .1
        if -.1 < e < 1.3: R = R + .022 * np.exp(-((P[:, 0] + 1.9 - 4.4 * e) / .16) ** 2)
    return sweep(P, R, M.st.K)
# ---------- sheets ----------
def place(q, x, y, z, rz=0., rx=0., ry=0., piv=0.):
    q = q.copy(); c, s = math.cos(ry), math.sin(ry); q = np.stack([q[:, 0] * c + q[:, 2] * s, q[:, 1], -q[:, 0] * s + q[:, 2] * c], 1)
    c, s = math.cos(rx), math.sin(rx); q = np.stack([q[:, 0], q[:, 1] * c - q[:, 2] * s, q[:, 1] * s + q[:, 2] * c], 1); return q @ rot2(rz).T + (x, y, z)
def pageB(t):
    q = flat.copy(); h = -.10 * math.exp(-7 * max(0, t - 32.2)) * math.sin(max(0, t - 32.2) * 22); q[:, 2] = -h * (1 - (LU / SW * 2) ** 2 * .6)
    for tt, k in ((46.875, .02), (48.75, .012)):
        e = t - tt
        if e > 0: q[:, 2] -= k * math.exp(-6 * e) * math.sin(e * 24) * np.exp(-((LU + .55) ** 2 + (LV + .8) ** 2) / .5)
    q[:, 2] += .012 * np.sin(LV * 1.3 + t * .9)                                     # breathing: it hovers
    e1, e2 = float(inn((t - 49.72) / .5, 2.6)), float(out((t - 54.72) / .8, 4)); y = -5.4 * e1 if t < 52 else -5.4 * (1 - e2); q[:, 2] += .25 * (e1 if t < 52 else 1 - e2) * (LV / SH * 2) ** 2
    return place(q, 0, y, PAGE[2], .05 * (e1 if t < 52 else 1 - e2))
def deal(t, ta, tb, x, y0, dz, sg, rz):
    e = float(out((t - ta) / .62, 3.4)); o = float(inn((t - tb) / .5, 2.4)); q = flat.copy(); b = (1 - e) + o; q[:, 2] = .34 * b * np.sin(LU / SW * 2.6 + sg) + .22 * b * (LV / SH * 2) ** 2 + .012 * np.sin(LV * 1.3 + t * .9 + sg)
    if t < ta - .02 or t > tb + .6: return q + (0, 0, -60)
    k = t - ta - .5; wob = .02 * math.exp(-6 * k) * math.sin(k * 20) if k > 0 else 0; q[:, 2] += wob * (LU / SW * 2) ** 2
    return place(q, x + sg * 3.4 * (1 - e) + sg * 3.4 * o, y0 + 1.4 * (1 - e) - .5 * o, PAGE[2] + dz + .9 * (1 - e) + .5 * o, rz + sg * -.9 * (1 - e) - sg * .5 * o)
teamB = lambda t: deal(t, 49.95, 54.62, -.03, 0., 0., -1, .014)
patB = lambda t: deal(t, 52.2, 54.55, .03, -1.0, .07, 1, -.016)
# ---------- fold-out ----------
PW, PH_ = 2.0, .50; SY = float(px(0, 1104)[1])
def fold(t):
    k = float(spring(t - 48.72, 1.7, .52)) if t < 49.5 else 1 - float(inn((t - 49.55) / .25, 2)); return math.radians(89) * (1 - k)
def stripB(t):
    a = fold(t); P = []; y, z = SY, PAGE[2] + .055
    if t < 48.70 or t > 49.80: return np.full((12, 3), -60.)
    for i in range(3):
        sg = 1 if i % 2 == 0 else -1; y2, z2 = y + PH_ * math.cos(a), z + sg * PH_ * math.sin(abs(a)) * (1 if a >= 0 else .3)
        P += [(-PW / 2, y, z), (PW / 2, y, z), (PW / 2, y2, z2), (-PW / 2, y2, z2)]; y, z = y2, z2
    return np.array(P)
# ---------- chips ----------
CW = [232, 200, 246, 130]; CX = []; _x = 84
for w in CW: CX.append(_x + w / 2); _x += w + 18
def slab(w, h, r, th, n=10):
    o = []; 
    for cx, cy, a0 in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)):
        for a in np.linspace(a0, a0 + 90, n): o.append((cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a))))
    o = np.array(o); m = len(o); b = .012; V = []
    for ins, z in ((0, 0), (0, th - b), (b * .3, th - b * .3), (b, th)): V.append(np.c_[o * (1 - ins / np.array([w / 2, h / 2])), np.full(m, z)])
    V = np.vstack(V); F = [(i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j) for i in range(3) for j in range(m)] + [tuple(range(3 * m, 4 * m))]; return V, F
def chipB(i, V):
    c = px(CX[i], 1168)
    def f(t):
        a = 45.31 + i * .104; e = t - a
        if e < 0 or t > 48.1: return V + (0, 0, -60)
        z = 1.5 * (1 - float(out(e / .34, 2))) if e < .34 else .05 * math.exp(-9 * (e - .34)) * abs(math.sin((e - .34) * 17)); o = float(inn((t - 47.36 - i * .035) / .36, 2.2)); s = 1.
        if i == 0: p = math.exp(-((t - 46.875) / .075) ** 2); z -= .034 * p; s = 1 - .05 * p
        rx = .9 * (1 - float(out(e / .34, 2))) - 1.1 * o; return place(V * (s, s, 1), c[0], c[1] - 2.4 * o, PAGE[2] + .012 + z + .5 * o, 0, rx)
    return f
# ---------- signature ----------
SIG = np.array([(212, 1168), (176, 1132), (128, 1150), (134, 1194), (190, 1222), (196, 1272), (140, 1292), (96, 1262), (150, 1226), (232, 1236), (272, 1150), (270, 1276), (300, 1190), (330, 1152), (330, 1276), (352, 1240), (366, 1276), (392, 1210), (418, 1140), (404, 1270), (436, 1262), (462, 1236), (446, 1268), (482, 1270), (516, 1140), (498, 1274), (524, 1232), (540, 1272), (566, 1250), (552, 1234), (548, 1268), (586, 1262), (622, 1138), (600, 1262), (650, 1140), (630, 1266), (668, 1258), (704, 1258), (716, 1258), (730, 1206), (750, 1312), (766, 1240), (776, 1258), (840, 1258)], float)
SIG[:, 1] = (SIG[:, 1] - 1258) * 1.06 + 1256; SIG[:, 0] = 84 + (SIG[:, 0] - 84) * 1.03; SG = np.stack([(SIG[:, 0] / 1024 - .5) * SW, (.5 - SIG[:, 1] / 1448) * SH, np.zeros(len(SIG))], 1); SG, SLEN = resample(catmull(SG, 2400), 900)
_d = np.gradient(SG, axis=0); _d /= np.linalg.norm(_d, axis=1, keepdims=True); from scipy.ndimage import gaussian_filter1d; SR = gaussian_filter1d(.0062 + .0056 * np.clip(-_d[:, 1], 0, 1), 8)
# pen speed: quick loops, a pause before the heartbeat, then the long finish
SP = PchipInterpolator([57.35, 57.8, 58.35, 58.85, 58.98, 59.3, 59.62], [0, .2, .56, .83, .845, .93, 1.0])
def sig_p(t): return float(np.clip(SP(min(max(t, 57.35), 59.62)), 0, 1))
def sigB(t):
    p = sig_p(t); n = len(SG); u = np.arange(n) / (n - 1); i = np.minimum(np.arange(n), max(1, p * (n - 1))); f = np.floor(i).astype(int); g = np.minimum(f + 1, n - 1); w = (i - f)[:, None]; P = SG[f] * (1 - w) + SG[g] * w
    R = SR * np.clip((p - u) * 90, 0, 1); T_, _, _ = frames_along(SG); Nn = np.stack([-T_[:, 1], T_[:, 0], 0 * T_[:, 0]], 1); a = np.linspace(0, 2 * np.pi, 10, endpoint=False)
    V = (P[:, None] + R[:, None, None] * (np.cos(a)[None, :, None] * Nn[:, None] + .55 * np.sin(a)[None, :, None] * np.array([0, 0, 1.]))).reshape(-1, 3); return V + (0, 0, PAGE[2] + .004 + .012 * math.sin(-.945 * 1.3 + t * .9))
# ---------- materials ----------
def img_mat(path, name, bg=None):
    m = M.pm.copy(); m.name = name; n = next(q for q in m.node_tree.nodes if q.type == 'TEX_IMAGE'); n.image = bpy.data.images.load(os.path.abspath(path)); n.extension = 'EXTEND'; return m, n.image
def floor_mat():
    m = mat('floorB', BLUE, rough=1, spec=0.); nt = m.node_tree; n, L = nt.nodes, nt.links.new; b = next(q for q in n if q.type == 'BSDF_PRINCIPLED'); g = n.new('ShaderNodeNewGeometry'); mp = n.new('ShaderNodeMapping'); mp.inputs['Location'].default_value = (.5, -1.4 / 1.8, 0); mp.inputs['Scale'].default_value = (1 / 3.2, 1 / 1.8, 1)
    im = n.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(os.path.abspath('../tex/floor/00900.jpg')); im.image.colorspace_settings.name = 'Non-Color'; im.extension = 'CLIP'; L(g.outputs['Position'], mp.inputs[0]); L(mp.outputs[0], im.inputs[0])
    for k, sock in ((.62, 'Base Color'), (1., 'Emission Color')):
        x = n.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.inputs['A'].default_value = tuple(q * k for q in lin(BLUE)[:3]) + (1,); x.inputs['B'].default_value = tuple(q * k for q in lin((252, 253, 255))[:3]) + (1,); L(im.outputs[0], x.inputs['Factor']); L(x.outputs['Result'], b.inputs[sock])
    b.inputs['Emission Strength'].default_value = .42; return m, im.image
def buildB(w, h, spp):
    sc = reset(w, h, spp, FPS, .5); M.sc = sc; tune(sc); M.bg = world(BLUE, .57, .14); M.sun = sun((.70, -.58, 0), 2.25, .12); fm, M.fi = floor_mat(); plane(80, fm)
    rb = mat('rubberW', (250, 251, 253), rough=.3, coat=.35, spec=.35); M.st = Steth(rb); M.pm = paper_mat(); f0 = np.array(grid_faces(NU, NV))[:, ::-1]; uv = np.stack([gu.ravel() + .5, gv.ravel() + .5], 1); M.o = []
    pm, M.pi = img_mat('../tex/page/00900.jpg', 'page'); M.o += [(Dyn('page', flat, f0, pm, uv), pageB), (Dyn('team', flat, f0, img_mat('../tex/team.png', 'team')[0], uv), teamB), (Dyn('pat', flat, f0, img_mat('../tex/patient.png', 'pat')[0], uv), patB)]
    suv = []; [suv.extend([(0, i / 3), (1, i / 3), (1, (i + 1) / 3), (0, (i + 1) / 3)]) for i in range(3)]; M.o.append((Dyn('strip', np.zeros((12, 3)), [(4 * i, 4 * i + 1, 4 * i + 2, 4 * i + 3) for i in range(3)], img_mat('../tex/strip.png', 'strip')[0], np.array(suv), smooth=False), stripB))
    for i, cw in enumerate(CW):
        V, F = slab(cw / 1024 * SW, .165, .0825, .045); cm = mat(f'chip{i}', BLUE, rough=.35, spec=.3); b = next(q for q in cm.node_tree.nodes if q.type == 'BSDF_PRINCIPLED'); im = cm.node_tree.nodes.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(os.path.abspath(f'../tex/chip{i}.png')); cm.node_tree.links.new(im.outputs[0], b.inputs['Base Color'])
        M.o.append((Dyn(f'chip{i}', V, F, cm, np.stack([V[:, 0] / (cw / 1024 * SW) * .98 + .5, V[:, 1] / .165 * .98 + .5], 1), smooth=False), chipB(i, V)))
    ink = mat('ink', BLUE, rough=.18, coat=.6, spec=.5); M.o.append((Dyn('sig', sigB(58), grid_faces(900, 10, True), ink), sigB)); M.cam = camera(50, 8.); M.cam.rotation_mode = 'QUATERNION'; return sc
L1, L2 = PAGE[2], 1.5; _f = (0, 0, L1)
CAMB = [c for c in CAM if 31 < c[0] < 34] + [(34.35, (0, 0, 7.1), (0, 0, 1.6), 1, 50, 9, _f), (35.35, (0, .12, 7.22), (0, .77, L2), 1, 50, 10, _f), (38.6, (.10, .07, 7.16), (0, .77, L2), 1, 50, 10, _f), (41.4, (-.10, .03, 7.2), (0, .76, L2), 1, 50, 10, _f), (43.7, (-.14, .0, 7.24), (0, .74, L2), 1, 50, 10, _f), (44.8, (.0, -.02, 7.3), (0, .56, L2), 1, 50, 11, _f), (45.5, (.05, -.14, 7.42), (0, .47, L2), 1, 50, 11, _f), (46.45, (.0, -.16, 7.38), (0, .46, L2), 1, 50, 11, _f), (46.88, (-.22, -1.75, 5.3), (-.14, -.60, L1), 1, 50, 7, (-.4, -.7, L1)), (47.32, (-.17, -1.75, 5.2), (-.13, -.61, L1), 1, 50, 7, (-.4, -.7, L1)), (47.85, (.0, -.10, 7.3), (0, .52, L2), 1, 50, 11, _f), (48.4, (.05, -.12, 7.3), (0, .52, L2), 1, 50, 11, _f), (49.6, (-.10, -.20, 7.2), (0, .50, L2), 1, 50, 11, _f),
        (50.35, (-.14, -.62, 7.25), (0, -.10, L1), 1, 50, 11, _f), (51.8, (.06, -.62, 7.1), (0, -.14, L1), 1, 50, 11, _f), (52.7, (.10, -.80, 7.3), (0, -.30, L1), 1, 50, 11, _f), (54.5, (-.06, -.84, 7.2), (0, -.34, L1), 1, 50, 11, _f), (55.4, (-.05, -.16, 7.42), (0, .47, L2), 1, 50, 11, _f), (57.0, (.05, -.20, 7.34), (0, .44, L2), 1, 50, 11, (0, -.6, L1)),
        (57.75, (-.42, -2.1, 4.35), (-.27, -.74, L1), 1, 46, 4.5, (-.45, -.92, L1)), (58.7, (-.20, -2.1, 4.6), (-.15, -.72, L1), 1, 46, 4.5, (.0, -.92, L1)), (59.5, (.0, -2.1, 4.9), (-.07, -.70, L1), 1, 46, 4.5, (.34, -.92, L1)), (60.2, (.03, -2.1, 4.95), (-.06, -.70, L1), 1, 46, 4.5, (.38, -.92, L1))]
A.CI = PchipInterpolator([c[0] for c in CAMB], np.array([[*c[1], *c[2], c[3], c[4], math.log(c[5]), *c[6]] for c in CAMB]))
A.SHAKE = ((32.2, 1.), (46.875, .35), (48.75, .5), (50.35, .5), (52.6, .5))
def setB(t):
    k = float(smooth((t - 33.6) / 1.7)); M.sun.rotation_euler = (mix(.70, -.62, k), mix(-.58, -.30, k), 0)   # the light swings round, so the page's shadow leaves the captions
    f = int(round(t * 24)); M.pi.filepath = os.path.abspath(f'../tex/page/{f:05d}.jpg'); M.pi.reload(); M.fi.filepath = os.path.abspath(f'../tex/floor/{f:05d}.jpg'); M.fi.reload()
    for d, fn in M.o: d.anim(fn, t, FPS)
    M.st.tube.anim(tubeB, t); M.st.pose(t, chest_at, unc, LINE_Y)
if __name__ == '__main__': run(buildB, setB)
