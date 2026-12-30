"""The Dot: original music and sound design for the Anot Health reel. Everything is synthesised here from sine waves, saws and noise; no samples, no third-party audio."""
import numpy as np, sys, os
from scipy.signal import butter, sosfilt, sosfiltfilt, fftconvolve, resample_poly
from scipy.io import wavfile
SR = 48000; B = 35 / 60; BEATS = 68; N = int((BEATS * B + 4) * SR); rng = np.random.default_rng(11); H = os.path.dirname(os.path.abspath(__file__))
hz = lambda m: 440 * 2 ** ((m - 69) / 12); T = lambda n: np.arange(n) / SR; db = lambda d: 10 ** (d / 20)
def flt(x, f, kind='low', o=2): return sosfilt(butter(o, np.array(f) / (SR / 2), kind, output='sos'), x, axis=0)
lp = lambda x, f, o=2: flt(x, min(f, 23000), 'low', o); hp = lambda x, f, o=2: flt(x, f, 'high', o); bp = lambda x, a, b, o=2: flt(x, [a, min(b, 23000)], 'band', o)
def sweep(x, cut, kind='low', o=2, K=14):
    """time-varying filter: a bank of fixed filters, cross-faded along the cutoff curve"""
    c = np.clip(np.interp(np.arange(len(x)), np.linspace(0, len(x) - 1, len(cut)), np.log(cut)), np.log(40), np.log(21000)); g = np.linspace(c.min() - 1e-6, c.max() + 1e-6, K); p = (c - g[0]) / (g[1] - g[0]); i = np.clip(p.astype(int), 0, K - 2); f = p - i; out = np.zeros_like(x)
    for k in range(K):
        w = np.where(i == k, 1 - f, 0) + np.where(i + 1 == k, f, 0)
        if w.any(): out += flt(x, np.exp(g[k]), kind, o) * (w[:, None] if x.ndim > 1 else w)
    return out
def saw(f, n, ph=None):
    f = np.broadcast_to(np.asarray(f, float), n); dt = f / SR; p = (np.cumsum(dt) + (rng.random() if ph is None else ph)) % 1; y = 2 * p - 1; a = p < dt; b = p > 1 - dt; t = p[a] / dt[a]; y[a] -= t + t - t * t - 1; t = (p[b] - 1) / dt[b]; y[b] -= t * t + t + t + 1; return y
def env(n, a=.004, d=.2, s=0., r=.05, hold=0.):
    t = T(n); L = n / SR; e = np.minimum(1, t / a) * np.where(t < a + hold, 1, s + (1 - s) * np.exp(-(t - a - hold) / d)); return e * np.clip((L - t) / r, 0, 1)
class Bus:
    def __init__(s): s.b = np.zeros((N, 2))
    def add(s, t, x, g=1., pan=0.):
        i = int(round(t * SR)); x = x if x.ndim > 1 else np.stack([x, x], 1)
        if i < 0: x = x[-i:]; i = 0
        x = x[:max(0, N - i)]; s.b[i:i + len(x)] += x * g * np.array([np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)]) * 1.4142
def verb(x, rt=1.6, pre=.015, hi=7000, lo=220, seed=1):
    r = np.random.default_rng(seed); n = int(rt * 1.2 * SR); t = T(n); ir = r.normal(0, 1, (n, 2)) * (np.exp(-6.9 * t / rt) * np.minimum(1, t / .006))[:, None]; ir = hp(lp(ir, hi, 1), lo, 1); ir /= np.sqrt((ir ** 2).sum(0)); ir = np.vstack([np.zeros((int(pre * SR), 2)), ir]); return np.stack([fftconvolve(x[:, k], ir[:, k])[:N] for k in (0, 1)], 1)
def echo(x, d, fb=.42, n=5, hi=5000):
    o = np.zeros_like(x); y = x.copy(); k = int(d * SR)
    for i in range(n): y = np.vstack([np.zeros((k, 2)), y[:-k]])[:, ::-1] * fb; y = lp(y, hi, 1); o += y
    return o
dr, ba, mu, vo, fx, sR, sL = Bus(), Bus(), Bus(), Bus(), Bus(), Bus(), Bus()      # drums, bass, chords, voice, effects, reverb send, echo send

# ---- instruments ----
def kick(v=1.): n = int(.34 * SR); t = T(n); f = 46 + 150 * np.exp(-t / .018) + 40 * np.exp(-t / .09); return (np.tanh(1.7 * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / .13)) + .35 * hp(rng.normal(0, 1, n), 2500) * np.exp(-t / .004)) * np.clip((n / SR - t) / .03, 0, 1) * v
def heart(v=1.): n = int(.5 * SR); t = T(n); f = 40 + 62 * np.exp(-t / .03); return np.tanh(1.3 * np.sin(2 * np.pi * np.cumsum(f) / SR)) * np.exp(-t / .12) * np.minimum(1, t / .004) * np.clip((n / SR - t) / .05, 0, 1) * v
def clap():
    n = int(.3 * SR); t = T(n); x = np.zeros((n, 2)); w = rng.normal(0, 1, (n, 2))
    for d, g in ((0, .6), (.011, .7), (.023, 1.)): x += w * (g * np.where(t >= d, np.exp(-(t - d) / (.007 if d < .02 else .075)), 0))[:, None]
    return bp(x, 900, 7500) * 1.1 + bp(x, 1500, 2600) * .8
def hat(d=.03, v=1.): n = int((d * 5 + .02) * SR); t = T(n); x = sum(np.sign(np.sin(2 * np.pi * f * t + p)) for f, p in ((4021, .3), (5347, 1.1), (6791, 2.), (8123, .7), (9377, 1.9))) * .25 + rng.normal(0, 1, n) * .8; return hp(x, 7800, 4) * np.exp(-t / d) * np.clip((n / SR - t) / .01, 0, 1) * v
def shaker(v=1.): n = int(.09 * SR); t = T(n); return bp(rng.normal(0, 1, n), 5200, 11000) * np.sin(np.pi * np.clip(t / .085, 0, 1)) ** 2 * v
def snare(v=1.): n = int(.22 * SR); t = T(n); return (np.sin(2 * np.pi * (185 * t + 6 * (1 - np.exp(-t / .02)))) * np.exp(-t / .06) * .6 + bp(rng.normal(0, 1, n), 1200, 9000) * np.exp(-t / .08)) * v
def sub(m, d, v=1., slide=None):
    n = int((d + .05) * SR); t = T(n); f = np.full(n, hz(m)) if slide is None else hz(m + (slide - m) * np.clip((t - d * .45) / .07, 0, 1)); p = 2 * np.pi * np.cumsum(f * (1 + .7 * np.exp(-t / .012))) / SR; x = np.sin(p) + .22 * np.sin(2 * p) * np.exp(-t / .2) + .07 * np.sin(3 * p); return np.tanh(1.5 * x) * .72 * np.minimum(1, t / .004) * np.clip((d + .045 - t) / .045, 0, 1) * v
def stab(ms, d, cut=2600, v=1., det=.11, n_=5, a=.004, r=.06, dec=.16, s=.25, tone=.8):
    n = int((d + r) * SR); out = np.zeros((n, 2)); e = env(n, a, dec, s, r)
    for m in ms:
        for k in range(n_): q = (k / (n_ - 1) - .5) * 2; out += saw(hz(m + q * det), n)[:, None] * np.array([np.cos((q * tone + 1) * np.pi / 4), np.sin((q * tone + 1) * np.pi / 4)])
    out /= np.sqrt(len(ms) * n_); c = cut * (.35 + .65 * np.exp(-np.linspace(0, d, 40) / dec)); return hp(sweep(out, c, 'low', 2, 6), 140) * e[:, None] * v
def pluck(m, d=.5, v=1., br=4.): n = int(d * SR); t = T(n); f = hz(m); x = sum(np.sin(2 * np.pi * f * k * t * (1 + .0002 * k * k)) * np.exp(-t * (3 + br * k)) / k ** 1.1 for k in range(1, 9) if f * k < 16000); return x * np.minimum(1, t / .002) * np.clip((d - t) / .04, 0, 1) * v * .5
def ep(m, d, v=1.): n = int((d + .5) * SR); t = T(n); f = hz(m); mod = 1.1 * v * np.exp(-t / .5) * np.sin(2 * np.pi * f * t) + .5 * np.exp(-t / .05) * np.sin(2 * np.pi * 14 * f * t) * (f < 900); x = np.sin(2 * np.pi * f * t + mod) * np.exp(-t / 1.5) + .25 * np.sin(4 * np.pi * f * t) * np.exp(-t / .6); return x * np.minimum(1, t / .003) * np.where(t < d, 1, np.exp(-(t - d) / .16)) * (1 + .0 * t) * v * .6
VOW = {'ah': ((760, 1), (1180, .7), (2700, .30), (3500, .14)), 'oh': ((440, 1), (820, .55), (2550, .13), (3300, .06)), 'ee': ((310, 1), (2150, .42), (2900, .32), (3600, .14)), 'eh': ((560, 1), (1750, .55), (2600, .28), (3500, .12))}
def voice(m, d, v=1., v0='oh', v1='ah', frm=-3, w=2):
    """a sung-sounding chop: saws through moving vowel formants"""
    n = int((d + .07) * SR); t = T(n); out = np.zeros((n, 2)); pit = m + frm * np.exp(-t / .022) + .16 * np.sin(2 * np.pi * 5.6 * t) * np.clip((t - .12) / .15, 0, 1)
    for k in range(w):
        q = (k - (w - 1) / 2) * .13; s = saw(hz(pit + q), n) + .05 * rng.normal(0, 1, n); s = s - .55 * np.concatenate([[0], s[:-1]]); y = [sum(bp(s, f * .92, f * 1.09, 1) * g * 1.6 for f, g in VOW[z]) for z in (v0, v1)]; x = np.clip(t / (d * .45), 0, 1); z = y[0] * (1 - x) + y[1] * x; p = (k - (w - 1) / 2) * 1.1 / max(1, w - 1); out += z[:, None] * np.array([np.cos((p + 1) * np.pi / 4), np.sin((p + 1) * np.pi / 4)])
    return out * (np.minimum(1, t / .009) * np.clip((d + .07 - t) / .07, 0, 1))[:, None] * v
def noise(d, c0, c1, v=1., shape='up', q=1.2, st=True):
    n = int(d * SR); x = rng.normal(0, 1, (n, 2)); u = np.linspace(0, 1, n); c = np.geomspace(c0, c1, 30); y = sweep(x, c * q, 'low', 2, 12); y = sweep(y, np.maximum(45, c / q), 'high', 2, 12); e = {'up': u ** 2.2 * np.clip((1 - u) / .02, 0, 1), 'down': (1 - u) ** 2 * np.minimum(1, u / .01), 'mid': np.sin(np.pi * u ** .8) ** 2}[shape]; return y * e[:, None] * v
def dot(m, v=1., d=.12): n = int((d * 3) * SR); t = T(n); f = hz(m) * (1 + 1.1 * np.exp(-t / .009)); p = 2 * np.pi * np.cumsum(f) / SR; return (np.sin(p) + .25 * np.sin(2 * p) * np.exp(-t / .03)) * np.exp(-t / d) * np.minimum(1, t / .0015) * np.clip((n / SR - t) / .02, 0, 1) * v
def click(v=1., f=2600): n = int(.03 * SR); t = T(n); return (bp(rng.normal(0, 1, n), f * .7, f * 2.4) * np.exp(-t / .003) + .5 * np.sin(2 * np.pi * f * .5 * t) * np.exp(-t / .004)) * v
def boom(v=1.): n = int(1.9 * SR); t = T(n); f = 34 + 70 * np.exp(-t / .06); return (np.tanh(1.8 * np.sin(2 * np.pi * np.cumsum(f) / SR)) * np.exp(-t / .5) + lp(rng.normal(0, 1, n), 700) * np.exp(-t / .12) * .7) * np.clip((n / SR - t) / .3, 0, 1) * v
def crash(v=1., d=1.6): n = int(d * 1.6 * SR); t = T(n); return hp(rng.normal(0, 1, (n, 2)), 4200) * (np.exp(-t / (d * .32)) * np.clip((n / SR - t) / .2, 0, 1))[:, None] * v
def rev(x): return x[::-1]

# ---- harmony: F minor / A flat major, resolving home on the logo ----
CH = [(0, 37, (56, 60, 63, 65)), (4, 39, (55, 58, 63, 65)), (8, 41, (56, 60, 63, 67)), (12, 37, (56, 60, 63, 65)), (16, 44, (55, 60, 63, 67)), (20, 39, (55, 58, 62, 65)), (24, 41, (56, 60, 63, 67)), (28, 37, (56, 60, 63, 65)), (30, 46, (56, 61, 65, 72)), (32, 37, (56, 60, 65, 72)), (34, 36, (56, 63, 67, 72)), (36, 37, (56, 60, 65, 68)), (38, 39, (56, 58, 63, 68)), (40, 41, (56, 60, 63, 67)), (44, 37, (56, 60, 63, 65)), (48, 44, (55, 60, 63, 67)), (52, 39, (55, 58, 62, 65)), (56, 37, (56, 60, 63, 65)), (58, 39, (55, 58, 63, 67)), (60, 44, (56, 60, 63, 67))]
chord = lambda b: [c for c in CH if c[0] <= b + 1e-6][-1]
KT = []
def K(b, v=1.): dr.add(b * B, kick(v), .95); KT.append((b, v))
sw = lambda b: b + (.022 if round(b * 4) % 2 else 0)          # a little swing on the sixteenths

# intro, 0-8: a heartbeat, a filtered chord that opens, then the rush
for b in (0, 1): sR.add(b * B, heart(), .10); fx.add(b * B, heart(1.), 1.15); fx.add((b + .34) * B, heart(.8), 1.)
for b in (2, 3, 4, 5, 6, 7): fx.add(b * B, heart(.9), .8)
for (c0, c1) in ((0, 4), (4, 8)):
    c = chord(c0); L = (c1 - c0) * B; n = int(L * SR); x = np.zeros((n, 2))
    for m in (c[1] + 12, *c[2], c[2][1] + 12): x += stab([m], L, 20000, 1, .13, 7, .02, .02, 9, 1.)[:n]
    u0, u1 = c0 / 8, c1 / 8; cut = np.geomspace(260, 5200, 200)[int(u0 * 199):int(u1 * 199) + 1]; g = np.linspace(.35 + .65 * u0, .35 + .65 * u1, n) * np.minimum(1, T(n) / .12); x = sweep(x, cut, 'low', 4, 12) * g[:, None]; x[int((7.86 - c0) * B * SR):] = 0 if c1 == 8 else x[int((7.86 - c0) * B * SR):]
    mu.add(c0 * B, x, .20); sR.add(c0 * B, x, .06)
for b in np.arange(2, 7.8, .25): m = [68, 72, 75, 79, 75, 72][int(b * 4) % 6] + (12 if b >= 6 else 0); x = lp(pluck(m, .3, .3 + .08 * (b - 2)), 900 + 900 * (b - 2)); mu.add(sw(b) * B, x, .30, .5 * np.sin(b * 5)); sL.add(sw(b) * B, x, .14)
for b in (4, 4.5, 5, 5.5): dr.add(b * B, clap(), .10 + .03 * (b - 4))
for i, b in enumerate(np.concatenate([np.arange(6, 7, .25), np.arange(7, 7.8, .125)])): dr.add(b * B, snare(.25 + .05 * i), .36)
fx.add(3.6 * B, noise(4.26 * B, 300, 9000, .22, 'up')); x = noise(1.2 * B, 9000, 500, .3, 'down'); fx.add(8 * B, x, .5)

# the groove
HOOK = [[(0, 72, .4, 'ah'), (.75, 75, .3, 'oh'), (1.5, 72, .28, 'eh'), (2, 70, .28, 'oh'), (2.75, 68, .5, 'ah')], [(0, 72, .4, 'ah'), (.75, 75, .3, 'oh'), (1.5, 77, .5, 'ah'), (2.75, 75, .2, 'eh'), (3.25, 72, .35, 'oh')], [(0, 72, .4, 'ah'), (.75, 75, .3, 'oh'), (1.5, 72, .28, 'eh'), (2, 75, .28, 'oh'), (2.75, 79, .55, 'ah')], [(0, 77, .4, 'ah'), (.75, 75, .3, 'oh'), (1.5, 70, .5, 'ah'), (2.5, 70, .2, 'eh'), (3, 72, .2, 'oh'), (3.5, 75, .25, 'ee')]]
def groove(b0, b1, lvl):
    for b in np.arange(b0, b1, 1.): K(b, 1.)
    for b in np.arange(b0, b1, 4.):
        for o in (1.75, 3.5): b + o < b1 - .01 and K(b + o, .55)
    for b in np.arange(b0, b1, 1.):
        if int(b) % 2: x = clap(); dr.add(b * B, x, .55); sR.add(b * B, x, .10)
        elif lvl > 1: dr.add(b * B, clap(), .16)
    for b in np.arange(b0, b1, .25):
        f = round(b * 4) % 4; dr.add(sw(b) * B, hat(.016 if f != 2 else (.03 if lvl == 0 else .085), [.5, .22, 1., .34][f]), .16 if f != 2 else .20, .25 if f % 2 else -.1)
        if lvl > 0: dr.add(sw(b) * B, shaker([.6, .3, .9, .45][f]), .15, -.45)
    for b in np.arange(b0, b1, .25):
        c = chord(b); k = b - np.floor(b / 4) * 4
        for o, d, oc, sl in ((0, .62, 0, None), (.75, .22, 0, None), (1.5, .42, 0, None), (2.25, .22, 12, None), (2.5, .42, 0, None), (3.25, .22, 0, None), (3.5, .42, 0, 1)):
            if abs(k - o) < 1e-6: r = c[1] - (12 if c[1] > 43 else 0); nx = chord(min(b + .75, 67))[1]; nx -= 12 if nx > 43 else 0; ba.add(sw(b) * B, sub(r + oc, d * B, .95 if oc == 0 else .6, nx if sl and nx != r else None), .60)
        for o, d in ((0, .36), (.75, .2), (1.5, .3), (2.5, .2), (3.25, .34)):
            if abs(k - o) < 1e-6: x = stab(c[2], d * B, 1700 + 1100 * lvl, 1.); mu.add(sw(b) * B, x, .30); sR.add(sw(b) * B, x, .07); sL.add(sw(b) * B, x, .03)
        if lvl > 0: ar = [c[2][0] + 12, c[2][2] + 12, c[2][3] + 12, c[2][1] + 24]; x = pluck(ar[[0, 2, 1, 3, 2, 0, 3, 1][int(round(b * 4)) % 8]] + (0 if lvl < 2 else 0), .32, .5, 3.); mu.add(sw(b) * B, x, .15, .6 if round(b * 4) % 2 else -.6); sL.add(sw(b) * B, x, .06)
def hook(b0, bars, v=.5, up=False, st=0):
    for i in range(bars):
        for o, m, d, w in HOOK[(i + st) % 4]: b = b0 + i * 4 + o; x = voice(m, d * B * 1.15, 1., 'oh' if w == 'ah' else 'eh' if w == 'ee' else 'ah', w); vo.add(sw(b) * B, x, v); sR.add(sw(b) * B, x, .16 * v); sL.add(sw(b) * B, x, .20 * v); up and (vo.add(sw(b) * B, voice(m + 12, d * B, 1., 'ee', w), v * .30), vo.add(sw(b) * B, voice(m - 12, d * B, 1., 'oh', w, w=1), v * .35))
groove(8, 20, 0); groove(20, 30, 1); hook(12, 2, .42); hook(20, 2, .46, st=2); 
for o, m, d, w in HOOK[1][:3]: x = voice(m, d * B * 1.1, 1., 'oh', w); vo.add((28 + o) * B, x, .46); sL.add((28 + o) * B, x, .1)
dr.add(8 * B, crash(.9), .30); fx.add(8 * B, boom(), .55); dr.add(20 * B, crash(.7), .24)

# breakdown, 30-38: half the world stops
tape = noise(1.4 * B, 5200, 260, .4, 'down'); fx.add(30 * B, tape, .5); fx.add(30 * B, boom(.8), .55)
for b0, b1 in ((30, 32), (32, 34), (34, 36), (36, 38), (38, 39.6)):
    c = chord(b0); L = (b1 - b0) * B; x = stab([c[1] + 12, *c[2]], L + .25, 20000, 1, .10, 7, .18, .35, 9, 1.); cc = np.linspace(700 + (b0 - 30) * 60, 760 + (b1 - 30) * 60, 20) if b0 < 38 else np.geomspace(1200, 7500, 20); x = sweep(x, cc, 'low', 2, 8); mu.add(b0 * B, x, .21); sR.add(b0 * B, x, .10); ba.add(b0 * B, sub(c[1] - (12 if c[1] > 43 else 0), L * .96, .8), .36)
MEL = [(30.25, 72, 1, .7), (31, 75, .8, .6), (31.5, 77, 1.2, .75), (32.5, 75, .5, .55), (33, 72, 1, .65), (33.75, 70, .5, .5), (34.25, 72, .9, .7), (35, 79, 1, .8), (35.75, 77, .5, .6), (36.25, 75, .9, .7), (37, 80, 1.3, .85), (38, 82, 1, .8), (38.5, 84, 1, .85)]
for b, m, d, v in MEL: x = ep(m, d * B, v); mu.add(b * B, x, .36, .1); sR.add(b * B, x, .16); sL.add(b * B, x, .14); y = ep(m - 12, d * B, v * .6); mu.add(b * B, y, .22, -.2)
for b in (32, 34, 36): fx.add(b * B, heart(.8), .55); fx.add((b + .34) * B, heart(.6), .5)
fx.add(36.2 * B, noise(3.3 * B, 260, 9500, .24, 'up'))
for i, b in enumerate(np.concatenate([np.arange(38, 39, .25), np.arange(39.125, 39.7, .125)])): dr.add(b * B, snare(.3 + .05 * i), .34)
x = rev(crash(1., .8)); fx.add(39.94 * B - len(x) / SR, x, .16)

# second half, 40-56: everything
groove(40, 51, 2); hook(40, 2, .50, True); hook(48, 1, .50, True, 2); dr.add(40 * B, crash(1.), .34); fx.add(40 * B, boom(), .6); dr.add(48 * B, crash(.7), .22)
HB = [51, 51.5, 52, 52.5, 53, 53.5, 54, 54.5, 55, 55.25, 55.5, 55.75]; up = [72, 75, 74, 77, 79, 77, 82, 79, 87, 86, 82, 91]
for i, b in enumerate(HB):                                        # one hit for every change of meaning
    K(b, 1. if i < 8 else .85); c = chord(b); x = stab([*c[2], c[2][1] + 12], .30 * B if i < 8 else .16 * B, 5200, 1.); mu.add(b * B, x, .36); sR.add(b * B, x, .10); ba.add(b * B, sub(c[1] - (12 if c[1] > 43 else 0), (.36 if i < 8 else .2) * B), .58); x = voice(up[i] - 12 if up[i] > 84 else up[i], .26 * B if i < 8 else .15 * B, 1., 'oh', ['ah', 'eh', 'oh', 'ee'][i % 4]); vo.add(b * B, x, .44); sL.add(b * B, x, .08)
    if i % 2: dr.add(b * B, clap(), .5)
for b in np.arange(51, 56, .25): dr.add(sw(b) * B, hat(.018, .6), .17, .2); dr.add(sw(b) * B, shaker(.6), .15, -.45)
for i, b in enumerate(np.arange(55, 56, .125)): dr.add(b * B, snare(.35 + .06 * i), .36)

# the name, 56-60: space, a knock, a slam; then home
c = chord(56); K(56, 1.); x = stab(c[2], 1.0 * B, 1500, 1., dec=.4, s=.3); mu.add(56 * B, x, .26); sR.add(56 * B, x, .10); ba.add(56 * B, sub(37, .9 * B), .55)
for i, m in enumerate((68, 72, 75, 77)): x = pluck(m + 12, .5, .5); mu.add((56.05 + i * .06) * B, x, .24); sL.add((56.05 + i * .06) * B, x, .1)
fx.add(56.4 * B, noise(.58 * B, 500, 7000, .3, 'up')); K(57, 1.); dr.add(57 * B, clap(), .6); fx.add(57 * B, boom(.7), .45); sR.add(57 * B, clap(), .2); fx.add(57.35 * B, noise(.65 * B, 400, 9000, .34, 'up'))
K(58, 1.); dr.add(58 * B, crash(1.), .34); fx.add(58 * B, boom(), .6); c = chord(58)
for o, d in ((0, .5), (.75, .22), (1, .4), (1.5, .2), (1.75, .2)): x = stab([*c[2], c[2][2] + 12], d * B, 4800, 1.); mu.add((58 + o) * B, x, .36); sR.add((58 + o) * B, x, .1); ba.add((58 + o) * B, sub(39, d * B), .6)
K(59, 1.); K(59.5, .7); K(59.75, .8); dr.add(59 * B, clap(), .55); [dr.add(b * B, snare(.4 + .1 * i), .4) for i, b in enumerate((59.5, 59.625, 59.75, 59.875))]
for o, m, w in ((0, 79, 'ah'), (.75, 77, 'oh'), (1, 79, 'ah'), (1.5, 82, 'ee')): x = voice(m, .36 * B, 1., 'oh', w); vo.add((58 + o) * B, x, .5); sL.add((58 + o) * B, x, .1); sR.add((58 + o) * B, x, .1)
c = chord(60); K(60, 1.); fx.add(60 * B, boom(), .75); dr.add(60 * B, crash(1., 2.2), .36); x = stab([44, 56, 60, 63, 67, 72, 75], 1.86 * B, 5200, 1., .12, 7, .004, .10, .7, .45); mu.add(60 * B, x, .46); sR.add(60 * B, x, .22); ba.add(60 * B, sub(32, 1.8 * B), .62); x = voice(80, 1.5 * B, 1., 'oh', 'ah', w=3); vo.add(60 * B, x, .46); vo.add(60 * B, voice(72, 1.5 * B, 1., 'oh', 'ah', w=3), .34); sR.add(60 * B, x, .24)
K(61, .9); dr.add(61 * B, clap(), .55); K(61.5, .7); K(61.75, .7)
K(62, 1.); fx.add(62 * B, boom(), .7); x = stab([44, 56, 63, 67, 72], .3 * B, 3600, 1., .12, 7); mu.add(62 * B, x, .42); sR.add(62 * B, x, .5); fx.add(61.5 * B, noise(.55 * B, 300, 6000, .34, 'up'))
for b, ms in ((62.5, (68, 75, 79)), (62.75, (72, 80, 84))): [(mu.add((b + i * .05) * B, pluck(m, 1.2, .5, 2.), .26, (i - 1) * .4), sR.add((b + i * .05) * B, pluck(m, 1.2, .5, 2.), .22)) for i, m in enumerate(ms)]
for b in (64, 66): fx.add(b * B, heart(.95), .8); fx.add((b + .34) * B, heart(.75), .7); sR.add(b * B, heart(), .05)
n = int(5.4 * B * SR); x = stab([56, 63, 67, 72], 5.4 * B - .9, 1500, 1., .08, 7, .4, .9, 9, 1.)[:n]; mu.add(62.2 * B, x * np.linspace(1, .25, len(x))[:, None], .10); sR.add(62.2 * B, x, .06)

# ---- sounds locked to the picture; q is the time inside the shot, corrected for the lead the picture engine adds ----
def at(b0, ln, q, lead=.07):
    x = q
    for _ in range(12): x = q - lead * max(0, 1 - x / ln) ** 2
    return (b0 + x) * B
def F(t, x, g, p=0., rv=.0): fx.add(t, x, g, p); rv and sR.add(t, x, g * rv)
sc = [68, 70, 72, 75, 77, 80, 82, 84, 87, 89]
F(at(2, 1, .3), dot(80), .30, -.3, .4); F(at(2, 1, .86), dot(68), .42, .5, .4); F(at(3, 1, .1), noise(.5 * B, 900, 5000, .2, 'mid'), .5); F(at(4, 1, .24), dot(75), .32, -.4, .4); F(at(4, 1, .42), dot(77), .2, -.4, .3); F(at(4, 1, .75), noise(.3 * B, 600, 4000, .2, 'mid'), .6); F(at(5, 1, .22), dot(72), .4, .5, .4)
for i, h in enumerate((6, 6.5, 7, 7.25, 7.5, 7.625, 7.75)): F(h * B, dot(sc[i + 2]), .30, 0, .6); F(h * B, noise(.4 * B, 5000, 1200, .16, 'down'), .5)
F(at(8, 2, .02), click(1., 1700), .7); F(at(8, 2, .5), click(1., 3200), .16); F(at(8, 2, .92), noise(.3 * B, 700, 5200, .26, 'mid'), .7)
for i, q in enumerate((.02, .12, .26, .38, .5)): F(at(10, 1, q), click(1., 3000 + 200 * i), .30, -.4 + .2 * i)
for i, q in enumerate((.2, .52, .84, 1.16)): x = pluck([68, 72, 75, 80][i], .45, 1.); F(at(11, 2, q, .15), x, .42, -.6 + .4 * i, .3); F(at(11, 2, q, .15), dot([68, 72, 75, 80][i] - 12), .34, -.6 + .4 * i)
F(at(11, 2, 1.84, .15), dot(84), .22, .6, .3); F(at(13, 1, .04), noise(.5 * B, 500, 3600, .3, 'up'), .5); [F(at(13, 1, .06 + .035 * i), click(.8, 1800 + 90 * i), .13, -.4) for i in range(15)]; F(at(13, 1, .6), dot(80), .22, -.3, .3)
for q in (.0, 1.0): n = int(.13 * SR); t = T(n); F((14 + q) * B, np.sin(2 * np.pi * hz(84) * t) * np.minimum(1, t / .003) * np.clip((.13 - t) / .01, 0, 1), .15, -.3 + .5 * q, .5)
for i in range(4): F(at(16, 2, .25 * i), dot([68, 72, 75, 79][i] - 12, 1., .09), .42, -.6 + .4 * i, .2); F(at(16, 2, .25 * i - .05), noise(.14, 1500, 5000, .2, 'mid'), .5, -.6 + .4 * i)
F(at(16, 2, 1.), noise(.3, 5200, 900, .2, 'mid'), .6); F(at(16, 2, 1.25), dot(63), .4, .6, .2); F(at(16, 2, 1.45), dot(87), .22, .6, .3)
F(at(18, 2, .12), noise(.2, 500, 2600, .3, 'mid'), .7); F(at(18, 2, .7), click(1., 1900), .8); F(at(18, 2, .7), dot(75), .3, 0, .3); F(at(18, 2, 1.02), noise(.2, 3000, 700, .24, 'mid'), .6); F(at(18, 2, 1.2), noise(.42 * B, 2600, 6500, .22, 'mid'), .5, .2); F(at(18, 2, 1.76), dot(80), .28, .4, .4)
F(at(20, 1, .5), dot(56, 1., .2), .7, .4, .3); F(at(20, 1, .5), boom(.5), .35); F(at(20, 1, .78), dot(63), .28, .4)
for i in range(5): F(at(21, 1, .06 + .085 * i), click(1., 2300 + 320 * rng.random()), .5, -.3 + .1 * i)
F(at(21, 1, .68), click(1., 1700), .7); F(at(21, 1, .68), dot(82), .24, 0, .3)
for i in range(6): F(at(22, 2, .1 + .13 * i), noise(.17 * B, 900, 4200 + 700 * i, .34, 'mid'), .6, .5 if i % 2 else -.5); F(at(22, 2, .1 + .13 * i), dot(sc[i + 2], 1., .06), .22, .5 if i % 2 else -.5, .2)
F(at(22, 2, 1.5), noise(.3 * B, 5200, 900, .26, 'mid'), .7); F(at(24, 2, .02), noise(.7 * B, 2400, 5600, .13, 'mid'), .6); [F(at(24, 2, .05 + .05 * i), click(.7, 3600), .13, .7) for i in range(13)]
F(at(24, 2, .72), noise(.28 * B, 2400, 260, .4, 'up'), .8); F(at(24, 2, 1.), boom(.9), .75, 0, .1); F(at(24, 2, 1.), lp(snare(1.), 1800), .7); [F(at(24, 2, 1.1 + .06 * i), dot(sc[i + 2], 1., .06), .28, -.6 + .4 * i, .2) for i in range(4)]
F(at(26, 2, .06, .1), dot(56, 1., .22), .55, 0, .2); n = int(.45 * B * SR); t = T(n); x = np.sin(2 * np.pi * np.cumsum(np.geomspace(90, 420, n) * (1 + .06 * np.sin(2 * np.pi * 19 * t))) / SR) * np.linspace(0, 1, n) ** 1.6; F(at(26, 2, .56, .1), x, .30); F(at(26, 2, 1., .1), dot(68, 1., .1), .55, -.6, .3); F(at(26, 2, 1.05, .1), dot(75, 1., .1), .55, .6, .3); F(at(26, 2, 1.74, .1), noise(.3 * B, 3000, 500, .24, 'mid'), .6)
F(at(28, 2, .34), dot(68, 1., .1), .5, -.4, .3); [F(at(28, 2, q), pluck(m, .35, 1.), .4, p, .3) or F(at(28, 2, q), click(1., 2600), .34, p) for q, m, p in ((.6, 72, -.15), (.85, 75, .15), (1.1, 80, .4))]
F(at(30, 4, .02, 0), dot(56, 1., .25), .5, 0, .5); F(at(30, 4, 3.3, 0), noise(.5 * B, 2400, 700, .16, 'mid'), .5); F(at(30, 4, 3.8, 0), dot(68), .42, .5, .6)
n = int(2.52 * B * SR); t = T(n); u = t / t[-1]; sp = .35 + .65 * np.abs(np.sin(2 * np.pi * (3.1 * t + 1.2 * np.sin(2.1 * t)))) ; sp *= np.where(u > .8, 1.5, 1.); x = bp(rng.normal(0, 1, (n, 2)), 2600, 7200) * (sp * np.minimum(1, t / .05) * np.clip((t[-1] - t) / .04, 0, 1))[:, None]; F((34.5) * B, x, .075, 0, .3); F((37.44) * B, dot(68), .55, -.1, .6); F(37.44 * B, heart(.6), .5)
F(at(38, 2, .1), noise(.3, 400, 2600, .24, 'mid'), .5); n = int(.35 * SR); t = T(n); mt = sum(np.sin(2 * np.pi * f * t) * np.exp(-t / d) for f, d in ((1240, .05), (2110, .035), (3370, .025), (640, .06))); F(39 * B, mt, .30, 0, .5); F(39 * B, kick(1.), .8); F(39 * B, click(1., 1500), .9)
for i in range(11): t0 = (40 - .08 + .1 * i) * B; F(t0, noise(.1 * B * .95, 1800, 4200, .42, 'mid') if i % 2 == 0 else noise(.1 * B * .95, 4200, 1800, .42, 'mid'), .55, .5 if i % 2 else -.5); F(t0, click(1., 2100), .22, .5 if i % 2 else -.5)
F(41.18 * B, noise(.24 * B, 700, 5200, .3, 'mid'), .7); F(41.48 * B, dot(75), .5, .5, .3); F(41.48 * B, click(1., 1800), .7)
F(at(42, 1, .1, .1), dot(56, 1., .2), .5); [F(at(42, 1, .24 + .035 * i, .1), dot(sc[i], 1., .05), .24, (-1) ** i * .15 * (i % 6 + 1), .2) for i in range(10)]
F(at(43, 1, .3), dot(75), .42, .2, .3); F(at(43, 1, .38), dot(72), .3, -.2, .3); F(at(44, 1, .4), dot(77), .42, .2, .3); F(at(45, 1, .4), dot(80), .42, .2, .3); F(at(45, 1, .36), dot(75), .3, -.2, .3); [F(b * B, noise(.2, 2400, 900, .28, 'mid'), .5) for b in (44, 45)]
x = np.zeros((int(1. * B * SR), 2)); [x.__setitem__((slice(i0, i0 + 700), slice(None)), x[i0:i0 + 700] + (np.sin(2 * np.pi * hz(rng.choice([80, 84, 87, 91, 92, 96])) * T(700)) * np.exp(-T(700) / .004))[:, None] * np.array([1 - p, p]) * .5) for i0, p in ((int(rng.random() * (len(x) - 800)), rng.random()) for _ in range(150))]; F(46 * B, x * np.linspace(.4, 1, len(x))[:, None], .22, 0, .5); F(47 * B, dot(56, 1., .2), .6, .1, .3); F(47 * B, noise(.7 * B, 6000, 900, .2, 'down'), .5)
F(at(48, 2, .1, .1), dot(63, 1., .1), .4, -.3); F(at(48, 2, .24, .1), dot(68, 1., .1), .4, .3); [F(at(48, 2, q, .1), heart(v), .7) for q, v in ((1.02, 1.), (1.34, .8))]; F(at(48, 2, 1.05, .1), pluck(84, .7, 1.), .36, 0, .5); F(at(48, 2, 1.05, .1), pluck(87, .7, 1.), .30, 0, .5)
F(at(50, 1, .54), click(1., 2700), .4); F(at(50, 1, .66), click(1., 3400), .3)
for i, b in enumerate(HB): F(b * B, dot(sc[i % 8] + 12, 1., .05), .24, 0, .2)
F(57 * B, click(1., 1200), 1.); F(57 * B, dot(63, 1., .16), .7, .3, .3); n = int(.9 * B * SR); t = T(n); x = np.sin(2 * np.pi * np.cumsum(620 * np.exp(-t * 2.2) * (1 + .25 * np.sin(2 * np.pi * 11 * t))) / SR) * np.exp(-t / .22); F(57.02 * B, x, .13, .7, .4); F(57.6 * B, noise(.25 * B, 900, 4200, .26, 'mid'), .6)
F(59 * B, dot(75), .34, 0, .3); F(59.34 * B, dot(75), .26, 0, .3); F(60 * B, dot(80, 1., .2), .4, -.05, .5); F(at(60, 8, 2.45, 0), dot(75), .34, 0, .5); F(at(60, 8, 2.45, 0), click(1., 2000), .4)

if os.environ.get('STEMS'): np.savez(H + '/stems.npz', dr=dr.b, ba=ba.b, mu=mu.b, vo=vo.b, fx=fx.b, sR=sR.b, sL=sL.b, KT=np.array(KT))
# ---- mix ----
def duck(depth, rel):
    g = np.ones(N); t = T(int(rel * 2.2 * SR)); c = 1 - np.exp(-t / rel * 2.6)
    for b, v in KT: i = int(b * B * SR); e = 1 - depth * v * (1 - c); g[i:i + len(e)] = np.minimum(g[i:i + len(e)], e[:max(0, N - i)])
    return lp(g, 120, 1)[:, None]
send = verb(hp(sR.b, 180), 1.9) * 1.5; ec = echo(hp(sL.b, 300), .75 * B)
music = mu.b * duck(.62, .24); vox = hp(vo.b, 220) * duck(.3, .16); bass = ba.b * duck(.72, .17); mono = bass.mean(1, keepdims=True); bass = np.repeat(mono, 2, 1)
drums = dr.b - .5 * hp(dr.b, 7000, 1); drums = np.tanh(drums * 1.05) / 1.05; space = (send + ec) * duck(.45, .24)
VB = float(os.environ.get('VOX', 1)); mixd = drums * .92 + bass * .98 + music * 1.75 + vox * 1.15 * VB + fx.b * .78 + space * .9
VO = os.environ.get('VOICE'); VS = float(os.environ.get('VS', 10)); VA = float(os.environ.get('VA', -1.5))
if VO:  # voice version: the tune, chops and effects step back while she speaks; drums and bass barely move, so the beat keeps bouncing
    vw = wavfile.read(VO)[1].astype(float); vw = np.vstack([vw, np.zeros((max(0, N - len(vw)), 2))])[:N]; vd = wavfile.read(VO.replace('.wav', '-dry.wav'))[1].astype(float).mean(1); vd = np.r_[vd, np.zeros(max(0, N - len(vd)))][:N]
    q = np.sqrt(np.convolve(vd ** 2, np.ones(960) / 960, 'same')); q = np.clip(q / db(-26), 0, 1)[::48]; k = np.array([q[max(0, i - 60):i + 71].max() for i in range(len(q))]); k = sosfiltfilt(butter(1, 5 / 500, output='sos'), k); k = np.clip(np.interp(np.arange(N), np.arange(len(k)) * 48, k), 0, 1)[:, None]; dk = lambda d: db(-d * k)
    mixd = drums * .92 * dk(2.2) + bass * .98 * dk(2) + music * 1.75 * dk(8) + vox * 1.15 * VB * dk(15) + fx.b * .78 * dk(7) + space * .9 * dk(10); mixd = mixd - .38 * k * bp(mixd, 900, 4300, 1)
end = int((62.12) * B * SR); mixd = hp(mixd, 26)
def glue(x, thr=-17, ratio=2.2):
    e = np.sqrt(np.maximum(1e-9, sosfiltfilt(butter(1, 9 / (SR / 2), output='sos'), (x ** 2).mean(1)))); l = 20 * np.log10(np.maximum(e, 1e-5)); return x * (10 ** (-np.maximum(0, l - thr) * (1 - 1 / ratio) / 20))[:, None]
x = glue(mixd); SG = [(0, -3), (4, -4), (7.8, -1.5), (7.95, 0), (29.95, 0), (30.1, -4.5), (36, -4.5), (39.6, -2), (39.95, 0), (40, .8), (55.9, .8), (56, 0), (68, 0)]; x = x * db(np.interp(np.arange(len(x)) / SR / B, *zip(*SG)))[:, None]; D = int(round(BEATS * B * SR)); x = x[:D]; bed = x.copy()
if VO:
    import json; lev = lambda z: 20 * np.log10(np.sqrt((sosfiltfilt(butter(3, [400 / (SR / 2), 4500 / (SR / 2)], 'band', output='sos'), z, axis=0) ** 2).mean()) + 1e-9); I = json.load(open(VO.replace('.wav', '.json'))); gt, gv = [], []
    for p in I:
        i, j = int(p['start'] * SR), int(p['end'] * SR); w = np.clip(VS + (4 if 'Anot' in p['text'] else 0) - (lev(vd[i:j]) - lev(bed[i:j])), -4, 7); w = max(w, VA + (2.5 if 'Anot' in p['text'] else 0) - (20 * np.log10(np.sqrt((vd[i:j] ** 2).mean()) / np.sqrt((bed[i:j].mean(1) ** 2).mean())))); w = min(w, 8); gt += [p['start'], p['end']]; gv += [w, w]; print('%-32s voice %+.1f dB' % (p['text'], w))
    vw = vw[:D] * db(np.interp(np.arange(D) / SR, gt, gv))[:, None]; x = x + vw
f = int(.35 * SR); x[-f:] *= np.linspace(1, 0, f)[:, None] ** 1.5
def limit(x, ceil=db(-1.4), look=.004, rel=.07, M=16):
    n = len(x) // M * M; p = np.abs(resample_poly(x, 4, 1, axis=0)).max(1)[:n * 4].reshape(-1, 4 * M).max(1); g = np.minimum(1, ceil / np.maximum(p, 1e-9)); k = max(2, int(look * SR / M)); g = np.lib.stride_tricks.sliding_window_view(np.pad(g, (k, k), constant_values=1), 2 * k + 1).min(1); a = np.exp(-M / (rel * SR)); y = np.empty_like(g); s = 1.
    for q, v in enumerate(g): s = v if v < s else v + (s - v) * a; y[q] = s
    w = np.hanning(2 * k + 1)[1:-1]; y = np.convolve(np.pad(y, (k - 1, k - 1), mode='edge'), w / w.sum(), 'valid'); return x * np.minimum(1, np.interp(np.arange(len(x)), np.arange(len(y)) * M + M / 2, y))[:, None]
def lufs(x):
    y = sosfilt([[1.53512485958697, -2.69169618940638, 1.19839281085285, 1, -1.69065929318241, .73248077421585]], x, axis=0); y = sosfilt([[1, -2, 1, 1, -1.99004745483398, .99007225036621]], y, axis=0); w = int(.4 * SR); h = w // 4; p = np.array([(y[i:i + w] ** 2).mean(0).sum() for i in range(0, len(y) - w, h)]); l = -.691 + 10 * np.log10(p + 1e-12); a = p[l > -70]; g = -.691 + 10 * np.log10(a.mean()) - 10; return -.691 + 10 * np.log10(p[(l > -70) & (l > g)].mean())
g = db(-14 - lufs(x))
for _ in range(4): y = limit(np.tanh(x * g * .9) / .9 if False else x * g); g *= db(-14 - lufs(y))
print('LUFS %.2f peak %.2f dB length %.3f s' % (lufs(y), 20 * np.log10(np.abs(resample_poly(y, 4, 1, axis=0)).max()), len(y) / SR))
wavfile.write(H + ('/dot-voice.wav' if VO else '/dot.wav'), SR, (np.clip(y, -1, 1) * (2 ** 31 - 1)).astype(np.int32))
if VO: np.savez(H + '/bed.npz', bed=bed.astype(np.float32), voice=vw.astype(np.float32))
if len(sys.argv) > 1:
    for k, v in dict(drums=drums, bass=bass, music=music, vox=vox, fx=fx.b, space=space).items(): print(k, 'rms %.1f dB' % (20 * np.log10(np.sqrt((v[int(8 * B * SR):int(30 * B * SR)] ** 2).mean()) + 1e-9)), 'drop2 %.1f' % (20 * np.log10(np.sqrt((v[int(40 * B * SR):int(51 * B * SR)] ** 2).mean()) + 1e-9)))
