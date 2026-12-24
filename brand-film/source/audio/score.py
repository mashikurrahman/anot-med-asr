"""Original score, sound design and mix for the Anot Health brand film. Real CC0 instrument samples (VSCO 2 CE) + synthesised effects."""
import numpy as np, soundfile as sf, glob, re, json, os, sys
from scipy.signal import butter, sosfilt, sosfiltfilt, fftconvolve, resample_poly
H = os.path.dirname(os.path.abspath(__file__)); V = '/home/user/sgossner/vsco-2-ce/'; SR = 48000; TT = 80.0; N = int(TT * SR); rng = np.random.default_rng(5); B = .625
NAME = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}
def load(f):
    a, sr = sf.read(f, dtype='float32'); a = a if a.ndim > 1 else np.stack([a, a], 1); a = resample_poly(a, 160, 147, axis=0).astype(np.float32) if sr == 44100 else a
    e = np.abs(a).max(1); i = np.argmax(e > .06 * e.max()); return a[max(0, i - 96):]
SHORT = []
class Inst:
    def __init__(s, pat, octave=12, soft=None, loud=None):
        s.m = {}
        for f in sorted(glob.glob(V + pat)):
            b = os.path.basename(f); g = re.search(r'_([A-G])(#?)(-?\d)(?:_|\.)', b)
            if g: n = 12 + 12 * int(g[3]) + NAME[g[1]] + (g[2] == '#') + octave
            else: n = 21 + 2 * int(b[-7:-4])
            if b[-7:-4].isdigit() and 'Player' in b: n = 21 + 2 * int(b[-7:-4])
            s.m.setdefault(n, []).append(f)
        s.c = {}; ks = sorted(s.m); s.g = 1; a = s.get(ks[len(ks) // 2], 0); s.g = .5 / np.abs(a).max()
    def get(s, k, rr):
        f = s.m[k][rr % len(s.m[k])]
        if f not in s.c: s.c[f] = load(f)
        return s.c[f]
    def play(s, n, dur, vel=.6, att=.003, rel=.25, rr=0, bright=1.):
        k = min(s.m, key=lambda q: abs(q - n) + (.1 if q > n else 0)); a = s.get(k, rr); r = 2 ** ((n - k) / 12); L = int((dur + rel) * SR); q = np.arange(L) * r; L = min(L, int((len(a) - 2) / r)); q = q[:L]; o = np.stack([np.interp(q, np.arange(len(a)), a[:, c]) for c in (0, 1)], 1); t = np.arange(L) / SR; end = min(dur, L / SR - .02)
        if end < dur - .15: SHORT.append((round(dur - end, 2), n, round(dur, 1)))
        env = np.minimum(1, t / max(att, 1e-4)) ** 1.3 * np.where(t < end, 1, np.exp(-(t - end) * 4.6 / rel)); env *= np.minimum(1, (L - np.arange(L)) / 960); return o * env[:, None] * s.g * vel
class Bus:
    def __init__(s): s.b = np.zeros((N + SR * 6, 2), np.float64)
    def add(s, t, x, g=1., pan=0.):
        i = int(round(t * SR)); x = x if x.ndim > 1 else np.stack([x, x], 1)
        if i < 0: x = x[-i:]; i = 0
        x = x[:len(s.b) - i]; s.b[i:i + len(x)] += x * g * np.array([math_pan(-pan), math_pan(pan)])
def math_pan(p): return float(np.sin((p + 1) * np.pi / 4) * 1.4142)
def bp(x, lo, hi, o=2): return sosfilt(butter(o, [lo / (SR / 2), min(.99, hi / (SR / 2))], 'band', output='sos'), x, axis=0)
def lp(x, f, o=2): return sosfilt(butter(o, f / (SR / 2), output='sos'), x, axis=0)
def hp(x, f, o=2): return sosfilt(butter(o, f / (SR / 2), 'high', output='sos'), x, axis=0)
def reverb(x, rt=2.4, pre=.02, bright=6500, seed=1):
    r = np.random.default_rng(seed); L = int(rt * 1.3 * SR); t = np.arange(L) / SR; ir = r.normal(0, 1, (L, 2)) * (np.exp(-6.9 * t / rt) * np.minimum(1, t / .012))[:, None]; ir = hp(lp(ir, bright, 1), 160, 1); ir /= np.sqrt((ir ** 2).sum(0)); ir = np.r_[np.zeros((int(pre * SR), 2)), ir]; return np.stack([fftconvolve(x[:, c], ir[:, c])[:len(x)] for c in (0, 1)], 1)
P = Inst('Keys/Upright Piano/Player_dyn2_rr1_*.wav'); PS = Inst('Keys/Upright Piano/Player_dyn1_rr1_*.wav'); VN = Inst('Strings/Violin Section/susVib/*_v1.wav'); VNf = Inst('Strings/Violin Section/susVib/*_v2.wav'); VA = Inst('Strings/Viola Section/susvib/*_v1_1.wav'); VC = Inst('Strings/Cello Section/susvib/*_v1_1.wav'); VCf = Inst('Strings/Cello Section/susvib/*_v3_1.wav'); CB = Inst('Strings/Solo Contrabass/SusVib/*_v1_rr1.wav')
SVN = Inst('Strings/Violin Section/Spic/*_v2_*.wav'); SVA = Inst('Strings/Viola Section/spic/*_v2_*.wav'); SVC = Inst('Strings/Cello Section/spic/*_v2_*.wav'); PC = Inst('Strings/Cello Section/pizzT/*_v2_*.wav'); PV = Inst('Strings/Violin Section/Pizz/*_v2_*.wav'); PB = Inst('Strings/Solo Contrabass/Pizz/*_v1_*.wav'); HP = Inst('Strings/Harp/*.wav', 0); GL = Inst('Percussion/Glock/*.wav'); MB = Inst('Percussion/Marimba/*.wav'); HN = Inst('Brass/F Horn/sus/*_v2_1.wav')
M, R, D = Bus(), Bus(), Bus()          # strings/keys, rhythm, effects
def note(i, t, n, d, v, pan=0., bus=None, **k): (bus or M).add(t, i.play(n, d, v, **k), 1, pan)
def pad(t, d, ns, v, att=.5, rel=.9, hi=VN):
    for n in ns: i = CB if n < 38 else VC if n < 55 else VA if n < 67 else hi; note(i, t, n, d, v * (1.25 if n < 45 else 1), {id(CB): .25, id(VC): .3, id(VA): .1}.get(id(i), -.3), att=att, rel=rel)
hum = lambda s=.008: rng.normal(0, s)
# ---------- act 1: listening ----------
for t, n, d, v in [(1.25, 50, 4, .30), (1.25, 69, 3, .26), (2.5, 66, 3, .24), (3.125, 69, 3, .24), (3.75, 76, 4, .34), (5.0, 47, 4, .30), (5.0, 74, 3, .30), (5.625, 69, 3, .24), (6.25, 66, 3, .24), (6.875, 64, 3, .22), (7.5, 43, 3, .28), (7.5, 71, 3, .26)]: note(PS, t + hum(), n, d, v, .1 * np.sign(n - 60))
pad(2.4, 5.2, [81], .10, 2.4, 1.2); pad(4.9, 2.7, [62, 66], .10, 1.5, 1.0); pad(7.4, 2.6, [43, 62, 71], .11, .8, .8)
# ---------- act 2: the paperwork ----------
for t, n in [(8.75, 47), (9.375, 47), (10, 47)]: note(PC, t, n, 1, .55); note(PB, t, n - 12, 1, .5)
CH = [(8.75, 47, (59, 62, 66)), (10, 47, (59, 62, 66)), (12.5, 43, (59, 62, 67)), (15.0, 40, (59, 64, 67)), (16.25, 42, (58, 61, 66))]
def chord(t): return [c for c in CH if c[0] <= t + 1e-6][-1]
t = 10.0; k = 0
while t < 17.45:
    c = chord(t); x = (t - 10) / 7.5; a = [1, .5, .7, .5, .95, .5, .65, .55][k % 8]
    note(SVC, t + hum(.004), c[1] + (12 if k % 8 in (3, 6) else 0), .12, (.32 + .34 * x) * a, .3, rr=k)
    if t >= 11.25: note(SVA, t + hum(.004), c[2][k % 3], .12, (.22 + .30 * x) * a, .05, rr=k + 1)
    if t >= 12.5: note(SVN, t + hum(.004), c[2][(k * 2) % 3] + 12, .12, (.16 + .32 * x) * a, -.35, rr=k)
    if t >= 15 and k % 2 == 0: note(SVN, t, c[2][(k // 2) % 3] + 24, .12, .24 * x, -.45, rr=k + 1)
    t += B / 4; k += 1
for t, n in zip(np.arange(12.5, 17.5, B), [66, 66, 67, 67, 71, 71, 70, 73]): note(VNf, t, n + 12, B * .96, .10 + .02 * (t - 12.5), -.2, att=.06, rel=.12)
for n in (35, 47, 54): note(HN if n > 40 else CB, 15.0, n, 2.5, .26, .2, att=1.8, rel=.12)
for t, n in [(10, 35), (11.25, 35), (12.5, 31), (15, 28), (16.25, 30)]: note(P, t, n + 12, 1.6, .55); note(P, t, n, 1.6, .55)
# ---------- act 3: the question ----------
pad(17.9, 5.0, [83], .055, 1.5, 1.2); pad(18.2, 6.2, [35], .10, 2, .5)
for t, n, v in [(20.0, 66, .16), (21.25, 47, .26), (21.25, 66, .26), (21.875, 69, .24), (22.5, 76, .30), (23.75, 73, .22)]: note(PS, t, n, 3, v)
for n, v in ((57, .10), (64, .10), (69, .10), (76, .09), (81, .08)): note(VC if n < 60 else VA if n < 70 else VNf, 22.9, n, 2.08, v * 1.7, rng.uniform(-.4, .4), att=2.0, rel=.05)
# ---------- act 4: release, floating ----------
pad(25, 2.7, [26, 38, 45, 50, 57], .20, .02, 1.2); pad(25, 2.7, [62, 66, 69], .17, .03, 1.2); pad(25, 2.7, [74, 76, 78, 81], .13, .03, 1.4, VNf)
for n in (50, 57, 62, 66): note(HN, 25, n, 2.6, .15, .25, att=.03, rel=1.2)
pad(27.5, 2.6, [35, 47, 54, 62, 66, 73, 78], .16, .5, 1.0); pad(30, 2.15, [31, 43, 50, 59, 66, 69, 74, 81], .15, .4, .25, VNf); note(HN, 30.2, 57, 1.95, .24, .2, att=1.7, rel=.1); note(HN, 30.2, 62, 1.95, .22, .2, att=1.7, rel=.1)
for i, n in enumerate([50, 54, 57, 62, 64, 66, 69, 74, 76, 78, 81, 86, 88]): note(HP, 25.02 + i * .052, n, 3, .30, -.4 + i * .06)
A4 = {25: [50, 57, 62, 66, 69, 76, 69, 66], 27.5: [47, 54, 62, 66, 69, 73, 69, 66], 30: [43, 50, 59, 66, 69, 74, 78]}
for t0, ns in A4.items():
    for i, n in enumerate(ns):
        if t0 == 25 and i < 3: continue
        note(HP, t0 + i * B / 2, n, 2.5, .22, .25 * (-1) ** i); note(PS, t0 + i * B / 2, n + 12, 2.2, .13, -.2 * (-1) ** i)
# ---------- mnemonic ----------
def mnem(t0, v, off=(0, .16, .32, .625)):
    for o, n in zip(off, (74, 78, 81, 86)): note(GL, t0 + o, n + 12, 2.5, v * .32, .1); note(P, t0 + o, n, 2.4, v * .55); note(P, t0 + o, n - 12, 2.4, v * .35); note(HP, t0 + o, n - 12, 2.4, v * .35, -.2)
mnem(32.8125, .75, (0, .156, .3125, .625)); pad(32.2, 2.7, [38, 45, 50, 57, 62, 66, 69], .15, .08, .6)
# ---------- act 5: the groove ----------
G = [(35, 38, (62, 66, 69), 76), (37.5, 35, (62, 66, 69), 73), (40, 31, (62, 67, 71), 74), (42.5, 33, (61, 64, 69), 76), (45, 38, (62, 66, 69), 78), (47.5, 42, (61, 66, 69), 76), (50, 43, (62, 67, 71), 74), (52.5, 45, (64, 69, 73), 76), (55, 40, (62, 67, 71), 79), (57.5, 33, (62, 64, 69), 76)]
MP = [0, 2, 1, 3, 0, 2, 3, 1]
for bi, (t0, bass, ch, top) in enumerate(G):
    full = 45 <= t0 < 55; thin = t0 >= 57.5; q = list(ch) + [top]
    for i in range(8):
        t = t0 + i * B / 2
        if not thin: note(MB, t + hum(.003), q[MP[i]] + (12 if q[MP[i]] < 67 else 0), .9, (.24 if not full else .30) * (1 if i % 2 == 0 else .7), .35 * (-1) ** i, rr=0)
        elif i % 2 == 0: note(PS, t, q[i // 2], 2.2, .22)
        if full: note(SVA, t, ch[i % 3], .12, .20, .15, rr=i); note(SVA, t + B / 4, ch[(i + 1) % 3], .12, .13, .15, rr=i + 1)
    for b, d in ((0, .8), (1.5, .4), (2, .8), (3.5, .3)) if not thin else ((0, 2.),): note(PB, t0 + b * B, bass if bass > 33 else bass + 12, d, .55 if full else .45, 0); note(P, t0 + b * B, bass, d, .16)
    pad(t0, 2.55, [bass + 12, *ch], .075 if not full else .10, .35, .6)
    if not thin and t0 != 35:
        for b in (1, 3): 
            for n in ch: note(P, t0 + b * B, n, .5, .10 + .05 * full, -.15)
for t, n, d in [(45, 81, 1.2), (46.25, 78, 1.2), (47.5, 80 - 3, 1.2), (48.75, 76, 1.2), (50, 74, 1.2), (51.25, 79, 1.2), (52.5, 81, 1.2), (53.75, 85, 1.2), (55, 83, 2.4), (57.5, 81, 2.4)]: note(VNf, t, n, d, .13, -.3, att=.12, rel=.4); note(VN, t, n - 12, d, .10, -.1, att=.12, rel=.4)
for i in range(4): note(GL, 55.5 + i * .3125, [83, 86, 88, 91][i] + 12, 1.2, .10, .3)
# ---------- act 6: the team ----------
for t0, d, bass, ch in [(60, 1.875, 43, (59, 62, 67)), (61.875, .625, 45, (61, 64, 69)), (62.5, .625, 47, (62, 66, 71)), (63.125, 1.0, 43, (62, 67, 71)), (64.125, .8, 45, (62, 64, 69))]:
    pad(t0, d, [bass - 12, bass, *ch, ch[0] + 12, ch[1] + 12], .20, .02, .25, VNf); n0 = int(round(d / (B / 4)))
    for i in range(n0): t = t0 + i * B / 4; a = 1 if i % 4 == 0 else .6; note(SVC, t, bass, .12, .5 * a, .3, rr=i); note(SVA, t, ch[i % 3], .12, .36 * a, .05, rr=i); note(SVN, t, ch[(i * 2) % 3] + 12, .12, .32 * a, -.35, rr=i)
for t, n in [(61.875, 33), (62.5, 35), (63.125, 31)]: note(P, t, n, 1.2, .6); note(P, t, n + 12, 1.2, .6); [note(HN, t, n + 24 + o, .6, .22, .2, att=.02, rel=.2) for o in (0, 7, 12)]
note(HN, 64.1, 57, .88, .28, .2, att=.8, rel=.05); note(VNf, 64.1, 76, .88, .16, -.2, att=.8, rel=.05); note(VNf, 64.1, 81, .88, .14, -.3, att=.8, rel=.05)
# ---------- act 7: listening again ----------
for t0, d, ns, v in [(65, 2.6, [26, 38, 45, 50, 57, 62, 66, 69], .22), (67.5, 2.6, [31, 43, 50, 55, 62, 67, 71], .15), (70, 2.6, [30, 42, 50, 57, 62, 66, 69], .14), (72.5, 1.2, [31, 43, 50, 59, 62, 67], .14), (73.7, .7, [33, 45, 52, 57, 61, 64, 69], .20)]: pad(t0, d, ns, v, .06 if t0 == 65 else .4, .8)
for t, n, d in [(65.0, 81, 1.2), (66.25, 78, 1.2), (67.5, 74, .6), (68.125, 76, .6), (68.75, 79, 1.2), (70.0, 78, 1.8), (71.875, 76, .62), (72.5, 74, 1.2), (73.7, 73, .65)]: note(VNf, t, n, d, .15, -.25, att=.1, rel=.5); note(VN, t, n + 12, d, .06, -.35, att=.2, rel=.5)
for t0, ns in {65: [50, 57, 62, 66], 66.25: [69, 66, 62, 57], 67.5: [43, 50, 59, 62], 68.75: [67, 62, 59, 55], 70: [42, 50, 57, 62], 71.25: [66, 62, 57, 50]}.items():
    for i, n in enumerate(ns): note(PS, t0 + i * B / 2, n, 2.4, .26); note(HP, t0 + i * B / 2, n, 2.4, .10, .2)
# ---------- act 8: the name ----------
mnem(74.375, 1.15, (0, .156, .3125, .625)); pad(74.375, 3.6, [26, 38, 45, 50, 57], .26, .03, 1.8); pad(74.375, 3.6, [62, 66, 69, 74, 78, 81], .15, .05, 2.0)
for n in (50, 57, 62): note(HN, 74.375, n, 2.8, .16, .2, att=.04, rel=1.5)
for i, n in enumerate([62, 66, 69, 74]): note(HP, 75.95 + i * .11, n + 12, 2.5, .22)
for t, n, v in [(77.5, 50, .22), (77.5, 69, .2), (78.75, 66, .16)]: note(PS, t, n, 2.2, v)
# ================= percussion and effects =================
def env(n, d, a=.002): t = np.arange(int(n * SR)) / SR; return np.minimum(1, t / a) * np.exp(-t / d)
def boom(f0, f1, d, L=1.2, click=.0): t = np.arange(int(L * SR)) / SR; f = f1 + (f0 - f1) * np.exp(-t / (d * .25)); return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(L, d) + click * lp(rng.normal(0, 1, len(t)), 900) * env(L, .012)
def heart(v, muff=1.): # lub-dub as heard through a stethoscope
    L = int(.75 * SR); o = np.zeros(L); a = boom(88, 46, .085, .45, .5); b = boom(104, 58, .06, .35, .45) * .62; o[:len(a)] += a; i = int(.27 * SR); o[i:i + len(b)] += b[:L - i]; body = bp(rng.normal(0, 1, L), 90, 420) * (np.r_[env(.27, .05), env(.48, .04) * .6][:L]) * .7; return lp(o + body, 240 + 1500 * muff) * v * .72
def slap(v=1., w=1.): # sheet of paper landing
    L = int(.32 * SR); x = rng.normal(0, 1, L); t = np.arange(L) / SR; o = bp(x, 500, 5200) * env(.32, .022 * w, .001) * 1.1 + bp(rng.normal(0, 1, L), 1800, 9000) * env(.32, .07 * w, .003) * .30 + boom(170, 95, .03, .32) * .55; g = np.zeros(L); [g.__setitem__(slice(i, i + 240), g[i:i + 240] + rng.uniform(.2, 1) * np.exp(-np.arange(len(g[i:i + 240])) / 40)) for i in (rng.random(9) ** 1.6 * L * .7).astype(int)]; return (o + bp(rng.normal(0, 1, L), 1200, 7000) * g * .35) * v
def flutter(L, v=1., lo=700, hi=6500, up=True): # sheet moving through air
    n = int(L * SR); g = np.interp(np.arange(n), np.arange(n // 900 + 2) * 900, rng.random(n // 900 + 2) ** 2.2); c = np.interp(np.arange(n), np.arange(n // 5200 + 2) * 5200, rng.random(n // 5200 + 2)); t = np.linspace(0, 1, n); e = t ** 1.8 if up else np.sin(np.pi * t) ** 1.2; return bp(rng.normal(0, 1, n), lo, hi) * (.45 * g + .55 * c) * e * np.minimum(1, (1 - t) * 14) * v
def whoosh(L, v=1., f0=300, f1=3800, peak=.75):
    n = int(L * SR); t = np.linspace(0, 1, n); x = rng.normal(0, 1, n); o = np.zeros(n); K = 14; w = n // K
    for i in range(K + 1):
        c = i * w; f = f0 * (f1 / f0) ** (min(i / K / peak, 1)); seg = slice(max(0, c - w), min(n, c + w)); y = bp(x[seg], f * .55, f * 1.7); o[seg] += y * np.clip(1 - np.abs(np.arange(seg.start, seg.stop) - c) / w, 0, 1)
    e = np.where(t < peak, (t / peak) ** 2.2, np.maximum(0, 1 - (t - peak) / (1 - peak)) ** 1.6); return o * e * v
def smp(pat, i=0): f = sorted(glob.glob(V + 'Percussion/' + pat)); a = load(f[i % len(f)]); return a / np.abs(a).max()
E = json.load(open(H + '/events.json'))
for b, k in [(.625, 1), (1.875, 1), (3.125, 1), (4.375, 1), (5.625, 1), (6.875, 1), (8.125, .95), (9.375, .85), (10.625, .72), (11.875, .6)]: D.add(b, heart(.95 * k, k ** 2))
for b, k in [(13.125, .4), (14.375, .35), (18.125, .5), (19.6, .4), (20.9, .34)]: D.add(b, heart(k, .0))
for b, k in ((23.125, .55), (23.75, .75), (24.0625, .7), (24.375, .95), (24.6875, 1.)): D.add(b, boom(82, 44, .10, .5, .4) * k * .9)
R1 = E['rain']
for i, (T, x, d) in enumerate(R1[:-1]): v = (.52 if T < 10.1 else .40 if T < 13 else .27) * rng.uniform(.8, 1.1); D.add(T, slap(v), 1, np.clip(x / 3.6, -.8, .8)); D.add(T - .55, flutter(.56, v * (.55 if T < 13 else .26), 600, 6500 if T < 13 else 4200), 1, np.clip(x / 3.2, -.8, .8))
for T in (10, 11.25, 12.5): D.add(T, slap(.75, 1.5)); D.add(T, boom(120, 48, .13, .8, .4) * .8); D.add(T, smp('Timpani/Timpani1_Hit_v3*'), .14)
D.add(17.2, slap(.6, 1.6)); D.add(20.2, flutter(1.08, .28, up=False)); D.add(21.25, slap(.34, 1.2))
for i in range(12): t = 15.0 + i * B / 3 if i < 6 else 16.25 + (i - 6) * B / 3; D.add(t, boom(110, 50, .09, .5, .4) * (.25 + .045 * i))
D.add(22.65, smp('susCymb1-cresc-Median*'), .20) if glob.glob(V + 'Percussion/susCymb1-cresc-Median*') else None; D.add(23.4, whoosh(1.6, .32, 200, 5200, .97))
# the burst
D.add(25, boom(95, 30, .50, 2.8, .9) * .85); D.add(25, smp('BDrumNewhit_v6*'), .5); D.add(25, smp('cymbal-crash1_ff*'), .16); D.add(25, whoosh(1.7, .55, 2800, 260, .06)); [D.add(25 + rng.random() * .5, flutter(rng.uniform(.5, 1.1), .30, up=False), 1, rng.uniform(-.9, .9)) for _ in range(16)]
for i in range(18): D.add(25.8 + i * .24 + rng.random() * .1, flutter(rng.uniform(.7, 1.3), .10, 400, 3200, up=False), 1, rng.uniform(-.9, .9))
for i, b in enumerate((26.25, 27.5, 28.75, 30.0)): D.add(b, heart(.62, .9))
for q in sorted(E['home'])[::2]: D.add(q, slap(.20, .7), 1, rng.uniform(-.6, .6)); D.add(q - .5, flutter(.5, .13), 1, rng.uniform(-.8, .8))
D.add(30.35, whoosh(1.88, .62, 220, 5200, .985)); D.add(32.2, slap(.62, 1.9)); D.add(32.2, boom(110, 38, .22, 1.2, .6) * .62)
D.add(32.72, whoosh(1.0, .10, 900, 5000, .8)); D.add(34.72, whoosh(.75, .22, 400, 2600, .55))
# talk: ink ticks for every written word
def tick(v): L = int(.03 * SR); return bp(rng.normal(0, 1, L), 2500, 9000) * env(.03, .004, .0005) * v
for a, d, n in ((37.45, 1.25, 8), (40.75, .5, 3), (41.55, 1.2, 7), (43.2, .8, 6), (46.95, .42, 6)): [D.add(a + d * i / n + rng.normal(0, .012), tick(.30), 1, .3) for i in range(n)]
for i in range(4): D.add(45.31 + i * .104 + .30, slap(.22, .5), 1, .1 + .15 * i); note(PV, 45.61 + i * .104, [74, 78, 81, 86][i], .3, .26, .3, D)
D.add(46.42, whoosh(.52, .30, 350, 3600, .8)); D.add(47.32, whoosh(.55, .22, 3000, 500, .3)); D.add(46.875, slap(.42, .5)); note(GL, 46.875, 98, 1.2, .16, .2, D); note(MB, 46.875, 86, 1, .3, .2, D); D.add(47.3, whoosh(.45, .16, 900, 3000, .5))
for i in range(6): D.add(47.72 + i * .125, slap(.13, .25), 1, .25)
D.add(48.62, whoosh(.36, .34, 500, 5000, .5), 1, -.3); [D.add(48.74 + i * .075, slap(.30, .5), 1, -.15 - .2 * i) for i in range(3)]; D.add(49.5, flutter(.3, .3), 1, -.3); D.add(49.75, whoosh(.55, .30, 400, 3400, .45))
for T, p in ((50.42, -.4), (52.68, .4)): D.add(T - .42, flutter(.46, .55), 1, p); D.add(T, slap(.5, 1.1), 1, p); D.add(T, boom(100, 52, .07, .4, .3) * .35)
D.add(54.55, whoosh(.8, .30, 500, 3600, .4)); D.add(55.2, slap(.28, 1)); [D.add(t, slap(.16, .4), 1, .1) for t in E['ticks']]; D.add(56.95, whoosh(.95, .24, 300, 2600, .7))
def scrib(a, b, v): # pen on paper
    n = int((b - a) * SR); t = np.arange(n) / SR; s = np.abs(np.sin(2 * np.pi * np.cumsum(3.2 + 1.4 * np.sin(t * 5)) / SR)); return bp(rng.normal(0, 1, n), 1500, 6500) * (.25 + .75 * s ** 1.4) * np.minimum(1, np.minimum(t / .03, (b - a - t) / .05)) * v
D.add(57.36, scrib(57.36, 58.82, .16), 1, .05); D.add(58.98, scrib(58.98, 59.6, .13), 1, .2); D.add(59.02, heart(.85, .9))
for T, c, cov in E['stacks']:
    if cov: [D.add(T + .14 + i * .176, tick(.34) , 1, (c - 1) * .5) for i in range(7)]; [D.add(T + .14 + i * .176, slap(.10, .3), 1, (c - 1) * .5) for i in range(7)]
    D.add(T, slap(.62 if cov else .20, 1.4 if cov else .7), 1, (c - 1) * .55); cov and D.add(T, boom(120, 46, .13, .8, .5) * .9); cov and D.add(T, smp('Timpani/Timpani1_Hit_v3*'), .16)
D.add(64.1, whoosh(.92, .42, 260, 5200, .97)); D.add(65, boom(90, 32, .42, 2.4, .8) * 1.0); D.add(65, smp('cymbal-crash1_mf*'), .15); D.add(64.98, whoosh(1.0, .48, 2600, 300, .12)); [D.add(65 + rng.random() * .3, flutter(.6, .28, up=False), 1, rng.uniform(-.9, .9)) for _ in range(10)]
for b in (66.25, 67.5, 68.75, 70.0, 71.25): D.add(b, heart(.72, .9))
D.add(72.3, whoosh(1.4, .28, 200, 1800, .6)); D.add(73.6, whoosh(.85, .30, 700, 6500, .9)); D.add(74.375, boom(100, 36, .35, 2.2, .7) * .95); D.add(74.375, slap(.4, .8)); D.add(74.53, slap(.3, .6), 1, .2); D.add(75.0, slap(.4, .6), 1, .4); D.add(75.0, smp('Triangle3-Hit_v1*'), .10) if glob.glob(V + 'Percussion/Triangle3-Hit_v1*') else None; D.add(74.3, smp('cymbal-crash1_pp*'), .12)
D.add(76.3, slap(.32, .7), 1, -.2); D.add(78.125, slap(.18, .4), 1, -.2); D.add(77.5, heart(.60, .8)); D.add(78.75, heart(.42, .6))
# groove kit: soft kick, paper as shaker and snare
kick = boom(105, 44, .11, .5, .35)
for t0 in np.arange(35, 57.5, B):
    full = 45 <= t0 < 55; bt = int(round((t0 - 35) / B)) % 4
    if full or bt in (0, 2): R.add(t0, kick * (.55 if full else .42))
    if full and bt in (1, 3): R.add(t0, slap(.40, .9))
    for i in range(4): R.add(t0 + i * B / 4 + hum(.002), bp(rng.normal(0, 1, 2400), 4500, 12000) * env(.05, .011) * (.10 if i % 2 == 0 else .06) * (1 if full else .6), 1, .25)
for i in range(16 + 8): t = 60 + i * B / 4; R.add(t, bp(rng.normal(0, 1, 4800), 1200, 9000) * env(.1, .03) * (.10 + .006 * i)); i % 4 == 0 and R.add(t, kick * .75)
# ================= voices =================
VO = [('a1', 4.2), ('a2', 8.45), ('a3', 10.02), ('a4', 11.27), ('a5', 12.52), ('a6', 14.2), ('a7', 21.35), ('b1', 32.75), ('b2', 34.6), ('b3', 43.95), ('b4', 45.55), ('b5', 47.58), ('b6', 50.45), ('b7', 52.7), ('b8', 55.3), ('c1', 60.35), ('c2a', 66.25), ('c2b', 68.13), ('c3', 75.05)]
TK = [('p1_am_michael', 36.0, -.35), ('d1_af_nova', 38.75, .3), ('d2_af_nova', 41.45, .3)]
import pyloudnorm as pyln; mt = pyln.Meter(SR); VB, TB = Bus(), Bus()
def voice(f, lufs):
    a, _ = sf.read(f'{H}/vo/{f}.wav'); a = hp(a, 75); a = a + .22 * bp(a, 2600, 7000); e = np.sqrt(lp(a * a, 12, 1).clip(1e-9)); a = a * (np.maximum(e, .02) / .1).clip(.25, 4) ** -.28; q = np.tile(a, int(np.ceil(2 * SR / len(a)))) if len(a) < 2 * SR else a; return a * 10 ** ((lufs - mt.integrated_loudness(q)) / 20)
spans = []
for f, t in VO: a = voice(f, -17.5); VB.add(t, a); spans.append((t, t + len(a) / SR, f))
for f, t, p in TK: a = hp(voice(f, -19.0), 140); TB.add(t, a, 1, p); spans.append((t, t + len(a) / SR, f))
json.dump(sorted(spans), open(H + '/spans.json', 'w'), indent=0)
duck = np.zeros(len(M.b)); 
for a, b, f in spans: duck[int((a - .06) * SR):int((b + .02) * SR)] = 1
at, rl = np.exp(-1 / (.07 * SR)), np.exp(-1 / (.35 * SR)); g = np.zeros(len(duck)); y = 0.
DS = 48; dd = duck[::DS]; at, rl = np.exp(-DS / (.07 * SR)), np.exp(-DS / (.35 * SR)); gg = np.zeros(len(dd))
for i, d in enumerate(dd): c = at if d > y else rl; y = d + (y - d) * c; gg[i] = y
g = np.interp(np.arange(len(duck)), np.arange(len(dd)) * DS, gg)[:, None]
cut = np.ones(len(M.b)); i = int(17.62 * SR); cut[i:i + int(.05 * SR)] = np.linspace(1, 0, int(.05 * SR)); cut[i + int(.05 * SR):int(17.75 * SR)] = 0
ga = np.interp(np.arange(len(M.b)) / SR, [0, 17, 18, 24.9, 25, 32, 34, 36, 44, 46, 55, 57, 60, 64.9, 65.2, 74, 74.4, 80], [1.25, .95, 1.5, 1.1, .95, 1.15, 1.35, 1.5, 1.6, 1.35, 1.35, 1.6, 1.0, 1.0, 1.2, 1.2, 1.05, 1.2]); mus = M.b * cut[:, None] * ga[:, None]; mus = mus + .34 * reverb(mus, 2.6, .025, 6000, 1); fx = D.b + .20 * reverb(D.b, 1.9, .015, 5200, 2); kit = R.b + .08 * reverb(R.b, .8, .01, 7000, 3); talk = TB.b + .16 * reverb(TB.b, .5, .008, 5000, 4); vo = VB.b + .05 * reverb(VB.b, .9, .02, 6000, 5)
stem = dict(mus=mus * 1.0 * (1 - .46 * g), kit=kit * (1 - .25 * g), fx=fx * .85 * (1 - .22 * g), talk=talk, vo=vo)
f_ = lambda x: 20 * np.log10(np.sqrt((bp(x, 300, 5000) ** 2).mean()) + 1e-9); ex = np.zeros(len(M.b))   # per-line ducking: every line sits at least 8 dB above the bed
for a_, b_, n_ in spans:
    i0, i1 = int(a_ * SR), int(b_ * SR); m_ = f_((stem['vo'] + stem['talk'])[i0:i1]) - f_((stem['mus'] + stem['kit'] + stem['fx'])[i0:i1]); d_ = min(10, max(0, 8.5 - m_)) * 1.12; at_, rl_ = int(.09 * SR), int(.40 * SR); e_ = np.zeros(len(ex)); e_[i0:i1] = d_; e_[i0:i0 + at_] = np.linspace(0, d_, at_); e_[i1:i1 + rl_] = d_ * (.5 + .5 * np.cos(np.linspace(0, np.pi, rl_))); ex = np.maximum(ex, e_)
for k_ in ('mus', 'kit', 'fx'): stem[k_] = stem[k_] * (10 ** (-ex / 20))[:, None]
np.save(H + '/mus.npy', stem['mus'][:N:4].mean(1).astype(np.float32)); print('SHORT', len(SHORT), sorted(SHORT)[-12:])
mix = sum(stem.values())[:N]; mix = hp(mix, 26); fade = np.ones(N); k = int(1.1 * SR); fade[-k:] = np.cos(np.linspace(0, np.pi / 2, k)) ** 1.2; mix *= fade[:, None]; mix[:240] *= np.linspace(0, 1, 240)[:, None]
def limit(x, ceil):
    from scipy.ndimage import minimum_filter1d, uniform_filter1d
    pk = np.abs(resample_poly(x, 4, 1, axis=0)).reshape(-1, 4, 2).max((1, 2)) if True else np.abs(x).max(1); gr = np.minimum(1, ceil / np.maximum(pk, 1e-9)); w = int(.006 * SR); gr = uniform_filter1d(minimum_filter1d(gr, 2 * w + 1), w); return x * gr[:, None], gr
G0 = 1.
for _ in range(5): y, gr = limit(mix * G0, 10 ** (-1.3 / 20)); L = mt.integrated_loudness(y); G0 *= 10 ** ((-14.0 - L) / 20)
y, gr = limit(mix * G0, 10 ** (-1.3 / 20)); print('LUFS', round(mt.integrated_loudness(y), 2), 'peak', round(20 * np.log10(np.abs(resample_poly(y, 4, 1, axis=0)).max()), 2), 'max limiting dB', round(-20 * np.log10(gr.min()), 1), 'gain', round(20 * np.log10(G0), 1))
np.save(H + '/gr.npy', gr[::480]); sf.write(H + '/mix.wav', y, SR, subtype='PCM_24')
for k, s in stem.items(): q = s[:N] * G0; print(k, 'LUFS', round(mt.integrated_loudness(q), 1))
for a in range(0, 80, 5): print(a, *[f"{k}:{20*np.log10(np.sqrt((s[a*SR:(a+5)*SR]**2).mean())*G0+1e-9):.0f}" for k, s in stem.items()], end=' | ')
print()
bg = stem['mus'] + stem['kit'] + stem['fx']; sp_ = stem['vo'] + stem['talk']; f_ = lambda x: 20 * np.log10(np.sqrt((bp(x, 300, 5000) ** 2).mean()) + 1e-9)
print('voice over background dB (300-5000 Hz):', ' '.join(f"{n[:3]}:{f_(sp_[int(a*SR):int(b*SR)]) - f_(bg[int(a*SR):int(b*SR)]):+.0f}" for a, b, n in sorted(spans)))
