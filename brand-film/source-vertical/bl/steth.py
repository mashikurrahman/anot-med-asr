from lib import *
from scipy.spatial import cKDTree
C = np.array([-.35, -1.24, 0.]); OFF = C - (1.2, -.12, 0)     # vertical: the stethoscope lies in the lower half
def layout():
    """Resting layout: the tube coils around the chest piece like an ear, then runs to the ear tubes on the right edge."""
    pts = [C + (0, .47, .1), C + (.02, .6, .085)]
    for deg, r in ((62, .76), (22, .86), (-22, .92), (-67, .97), (-112, 1.02), (-157, 1.08), (-202, 1.15), (-247, 1.24), (-287, 1.36)):
        a = math.radians(deg); pts.append(C + (r * math.cos(a), r * math.sin(a), .064))
    pts += [C + (1.16, 1.10, .064), C + (1.43, .62, .064)]
    main = catmull(pts, 700); y = main[-1]
    b1 = catmull([y, y + (-.06, -.2, 0), y + (-.2, -.5, 0), y + (-.25, -.85, 0)], 80); b2 = catmull([y, y + (.08, -.2, 0), y + (.24, -.48, 0), y + (.32, -.83, 0)], 80)
    return main, b1, b2
R0 = .062
class Steth:
    K = 24; n = 460
    def __init__(s, rub, ears=True):
        s.rub = rub; s.chr = mat('chrome', (.80, .82, .85), rough=.16, metal=1.); s.wht = mat('diaphragm', (.93, .94, .96), rough=.35, coat=.3); s.tip = mat('tip', (.93, .94, .96), rough=.45)
        main, b1, b2 = layout(); s.main, s.L = resample(main, s.n); s.b = [resample(b, 70)[0] for b in (b1, b2)]; s.parts = []; s.eparts = []
        s.tube = Dyn('tube', sweep(s.main, R0, s.K), grid_faces(s.n, s.K, True), rub); s.rest = [s.main[::3]]
        def add(d): s.parts.append(d); s.eparts.append((d, np.array([v.co for v in d.me.vertices]))); return d
        if ears:
            for b, sg in zip(s.b, (1, -1)):
                add(Dyn('br', sweep(b, .047, s.K), grid_faces(70, s.K, True), rub)); e = b[-1]; d = b[-1] - b[-6]; d /= np.linalg.norm(d); nrm = np.array([-d[1], d[0], 0])
                m = catmull([e - d * .1, e + d * .25, e + d * .6 + nrm * sg * -.02, e + d * .85 + nrm * sg * .05, e + d * 1.0 + nrm * sg * .16], 70); m, _ = resample(m, 70)
                add(Dyn('metal', sweep(m, .026, s.K), grid_faces(70, s.K, True), s.chr)); t = m[-1]; dd = m[-1] - m[-5]; dd /= np.linalg.norm(dd); u = np.linspace(-1, 1, 24)
                V, F = lathe([(max(0., .078 * math.sqrt(max(0, 1 - q * q)) * (1 - .2 * q)), .095 * q) for q in u], 40)
                Rm = np.array(Vector(dd).to_track_quat('Z', 'Y').to_matrix()); add(Dyn('tip', V @ Rm.T + t + dd * .05, F, s.tip)); s.rest += [b[::3], m[::3]]
        s.rest = np.vstack(s.rest)
        st = np.stack([C + (0, q, .1) for q in np.linspace(.2, .56, 40)]); rr = np.interp(np.linspace(0, 1, 40), [0, .42, .44, .62, .66, .7, 1], [.04, .04, .066, .066, .055, .046, .046]); s.stem0 = sweep(st, rr, s.K) - C
        s.stem = Dyn('stem', s.stem0 + C, grid_faces(40, s.K, True), s.chr)
        # collar where rubber meets steel
        body = [(0, .004), (.35, .004), (.375, .01), (.389, .022), (.395, .038), (.395, .044), (.388, .047), (.388, .050), (.395, .053), (.395, .059), (.388, .062), (.388, .065), (.395, .068), (.395, .074), (.39, .087), (.378, .098), (.36, .104), (.347, .107), (.342, .112), (.338, .128), (.332, .146), (.32, .168), (.306, .184), (.294, .192), (.286, .194), (.281, .192), (.277, .186), (.275, .178)]
        V, F = lathe(body, 144); s.body0 = V; s.chest = Dyn('chest', V + C, F, s.chr)
        V, F = lathe([(.279, .180), (.27, .183)] + [(q, .185) for q in (.24, .2, .16, .12, .08, .04, .015)], 144); F = list(F) + [list(range(len(V) - 144, len(V)))]; s.dia0 = V; s.dia = Dyn('dia', V + C, F, s.wht, V[:, :2] / .56 + .5); nt = s.wht.node_tree; im = nt.nodes.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(os.path.abspath('../tex/dia.png')); im.interpolation = 'Cubic'; nt.links.new(im.outputs[0], next(q for q in nt.nodes if q.type == 'BSDF_PRINCIPLED').inputs['Base Color'])
        a = np.linspace(0, 2 * np.pi, 16, endpoint=False); V, F = lathe([(.352 + .014 * math.cos(q), .115 + .014 * math.sin(q)) for q in np.r_[a, a[:1]]], 144); s.ring0 = V; s.ring = Dyn('ring', V + C, F, rub)
    def th(s):
        if not hasattr(s, '_th'):
            d = np.diff(s.main, axis=0); s._ds = np.linalg.norm(d[:, :2], axis=1); s._th = np.unwrap(np.arctan2(d[:, 1], d[:, 0])); s._tgt = math.pi * round(np.mean(s._th) / math.pi)
        return s._th
    def uncoil(s, e, y0=0., x0=0.):
        """Interpolate the tangent angle to zero curvature: the coil unrolls into a straight line."""
        if e <= 0: return s.main
        th = s.th(); u = np.linspace(0, 1, len(th)); a = th + (s._tgt - th) * e; P = np.zeros_like(s.main); P[1:, 0] = np.cumsum(np.cos(a) * s._ds); P[1:, 1] = np.cumsum(np.sin(a) * s._ds)
        k = s.n // 2; w = e; P[:, :2] += s.main[k, :2] * (1 - w) + np.array([x0, y0]) * w - P[k, :2]; P[:, 2] = s.main[:, 2] * (1 - e) + R0 * 1.02 * e; return P
    def rigid(s, V, e, y0, end):
        if e <= 0: return V
        P = s.uncoil(e, y0); i = -1 if end else 0; a = (s._tgt - s._th[i]) * e; return (V - s.main[i]) @ rot2(a).T + P[i]
    def end0(s, V, e, y0): return s.rigid(V, e, y0, False)
    def pose(s, t, chest_at, unc, y0):
        dt = 1 / 120; o = lambda d, f: d.set(f(t), (f(t + dt) - f(t - dt)) / (2 * dt))
        o(s.chest, lambda q: s.end0(s.body0 + C, unc(q), y0)); o(s.dia, chest_at); o(s.ring, lambda q: s.end0(s.ring0 + C, unc(q), y0)); o(s.stem, lambda q: s.end0(s.stem0 + C, unc(q), y0))
        for d, V in s.eparts: o(d, lambda q, V=V: s.rigid(V, unc(q), y0, True))
    def radius(s, phases, amp=.5, w=.03):
        u = np.linspace(0, 1, s.n); R = np.full(s.n, R0)
        for p, k in phases: R = R + R0 * amp * k * np.exp(-((u - p) / w) ** 2)
        R[0] = .004; R[1] = R0 * .93; R[2] = R0 * .99
        return R
def rot2(a): c, s_ = math.cos(a), math.sin(a); return np.array([[c, -s_, 0], [s_, c, 0], [0, 0, 1.]])
# heartbeats: (start, strength). Each is a lub-dub that travels the tube
BEATS = [(.625, 1), (1.875, 1), (3.125, 1), (4.375, 1), (5.625, 1), (6.875, 1), (8.125, .95), (9.375, .9), (10.625, .85), (11.875, .8), (13.125, .7), (14.375, .6), (15.625, .5), (16.875, .4), (18.125, .28), (19.6, .16)]
def phases(t, beats=BEATS, dur=1.7):
    o = []
    for b, k in beats:
        for d, q in ((0, 1.), (.27, .6)):
            e = (t - b - d) / dur
            if -.05 < e < 1.1: o.append((-.06 + 1.12 * e, k * q))
    return o
def thump(t, beats=BEATS):
    v = 0
    for b, k in beats:
        for d, q in ((0, 1.), (.27, .55)):
            e = t - b - d
            if e > 0: v += k * q * math.exp(-9 * e) * math.sin(min(e * 26, math.pi * 4)) if e < .5 else 0
    return v
