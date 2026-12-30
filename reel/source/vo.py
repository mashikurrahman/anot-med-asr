"""The Dot: puts the ElevenLabs voice (Beth) on the beat. Reads voice/*.mp3, writes voice.wav (dry + echoes, 48 kHz stereo) and voice.json.
Every phrase is cut out, its stressed syllables are pinned to beats, and the time between them is stretched by a few per cent (WSOLA, pitch unchanged)."""
import json, os, subprocess as sp, numpy as np
from scipy.signal import butter, sosfilt, sosfiltfilt, fftconvolve
from scipy.io import wavfile
H = os.path.dirname(os.path.abspath(__file__)); SR = 48000; B = 35 / 60; N = int((68 * B + 1) * SR); db = lambda d: 10 ** (d / 20)
load = lambda f: np.frombuffer(sp.run(['ffmpeg', '-v', 'error', '-i', f'{H}/voice/{f}.mp3', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout, np.float32).astype(float)
from name import build
A, C, D = load('beth-1'), load('beth-2'), build('A')
# name, take, cut from, cut to, {stressed vowel in the take: beat in the film}, gain dB, echo, double
P = [('Listen!', A, .045, .78, {.14: 2}, 0, .5, 0),
     ('Just', A, .86, 1.10, {.985: 4}, 0, 0, 0),
     ('talk!', A, 1.10, 1.80, {1.24: 5}, 0, .5, 0),
     ('Medicine starts with listening!', A, 2.02, 3.90, {2.12: 6.05, 2.68: 7.05, 3.16: 8}, .5, .35, 0),
     ('The note, drafted!', A, 4.06, 5.45, {4.25: 16, 4.86: 17}, 0, .35, 0),
     ('Type a dot!', A, 5.72, 6.55, {5.83: 20, 6.07: 20.47}, 0, .5, 0),
     ('You review', A, 6.80, 7.60, {7.17: 31}, 0, .4, 0),
     ('you sign!', A, 7.83, 8.66, {8.19: 35}, 0, .4, 0),
     ('One click!', A, 8.88, 9.74, {9.03: 41.08, 9.27: 41.5}, 1, .6, .5),
     ('Scribing!', C, .035, .80, {.255: 43}, 0, 0, 0),
     ('Coding!', C, .93, 1.53, {1.035: 44}, 0, 0, 0),
     ('Billing!', C, 1.655, 2.30, {1.79: 45}, 0, 0, 0),
     ('We handle the data!', C, 2.57, 3.64, {2.85: 46.35, 3.24: 47}, 0, 0, 0),
     ('You handle the care!', C, 3.79, 4.96, {3.80: 47.62, 4.17: 48.13, 4.66: 49}, 0, .4, 0),
     ('Look at your patient!', C, 5.335, 6.26, {5.37: 50, 5.76: 50.73}, 0, .4, 0),
     ('A note?', C, 6.55, 7.05, {6.72: 56.38}, 1, 0, 0),
     ('Anot Health!', D, 0, len(D) / SR, {.035: 57, .588: 58}, 1, .55, .22),
     ('Book a demo!', C, 8.53, 9.23, {8.575: 62, 8.83: 62.45}, .5, .5, .3)]
def wsola(x, src, dst, W=1536, R=420):
    """time-map x so that src seconds land on dst seconds (both relative), pitch untouched"""
    h = W // 2; w = np.hanning(W + 1)[:W]; n = int(round((dst[-1] - dst[0]) * SR)); o = np.zeros(n + 2 * W); k = np.zeros(n + 2 * W); X = np.pad(x, (W + R, 2 * W + R)); prev = None
    for i in range(0, n + h, h):
        c = int(round(np.interp(i / SR + dst[0], dst, src) * SR)) + W + R - h; j = c
        if prev is not None:
            t = X[prev + h:prev + h + W]; z = X[c - R:c + R + W]
            if len(t) == W and len(z) == 2 * R + W: cc = np.correlate(z, t, 'valid'); e = np.sqrt(np.convolve(z ** 2, np.ones(W), 'valid') + 1e-9); j = c - R + int((cc / e).argmax())
        s = X[j:j + W]
        if len(s) < W: break
        o[i:i + W] += s * w; k[i:i + W] += w; prev = j
    return (o / np.maximum(k, 1e-3))[h:h + n]
f = lambda x, c, kind, o=2: sosfilt(butter(o, np.array(c) / (SR / 2), kind, output='sos'), x, axis=0)
env = lambda x, c=14: np.sqrt(np.maximum(1e-12, sosfiltfilt(butter(1, c / (SR / 2), output='sos'), x ** 2)))
def tone(x):
    x = f(x, 120, 'high', 3); x = x - .28 * f(x, [240, 480], 'band', 1) + .30 * f(x, 3200, 'high', 1) + .22 * f(x, 9000, 'high', 1)
    s = f(x, [5200, 10500], 'band'); g = np.minimum(1, (db(-27) / env(s, 40)) ** .6); return x + s * (g - 1)  # soften the s sounds
def comp(x, thr=-24, ratio=3.2):
    l = 20 * np.log10(env(x, 18)); y = x * db(-np.maximum(0, l - thr) * (1 - 1 / ratio)); return np.tanh(y * 2.2 / np.abs(y).max()) / np.tanh(2.2)
def loud(x): y = f(x, 1500, 'high', 1) * .6 + x; e = np.lib.stride_tricks.sliding_window_view(y ** 2, 2400)[::480].mean(1); return 10 * np.log10(e[e > e.max() * .05].mean())
dry = np.zeros((N, 2)); snd = np.zeros((N, 2)); info = []
def put(bus, t, x, l, r):
    i = int(round(t * SR)); x = x[:N - i]; bus[i:i + len(x)] += np.stack([x * l, x * r], 1)
for name, take, a, b, m, gain, ec, dbl in P:
    s = sorted(m); d = [m[k] * B for k in s]; src = [a] + [k for k in s if k > a + .012] + [b]; q = dict(zip(s, d)); dst = [q[s[0]] - (s[0] - a) if s[0] > a + .012 else d[0] - (s[0] - a)] + [q[k] for k in s if k > a + .012] + [d[-1] + (b - s[-1])]
    x = tone(take); y = wsola(x[int(a * SR):int(b * SR)], np.array(src) - a, np.array(dst)); y = comp(y); i, o = int(.006 * SR), int(.045 * SR); y[:i] *= np.linspace(0, 1, i); y[-o:] *= np.linspace(1, 0, o) ** 1.5; y *= db(-17 + gain - loud(y))
    put(dry, dst[0], y, 1, 1); put(snd, dst[0], y * (.25 + ec), 1, 1)
    if dbl:  # two soft copies, a hair sharp and flat, left and right
        for cents, dl, l, r in ((9, .017, 1, .15), (-9, .026, .15, 1)): z = np.interp(np.arange(0, len(y) - 1, 2 ** (cents / 1200)), np.arange(len(y)), y); put(dry, dst[0] + dl, z * .34 * dbl, l, r)
    rat = [(dst[k + 1] - dst[k]) / (src[k + 1] - src[k]) for k in range(len(src) - 1)]; info.append(dict(text=name, start=round(dst[0], 3), end=round(dst[-1], 3), beats={str(k): v for k, v in m.items()}, hits=[round(v, 4) for v in d], stretch=[round(r, 2) for r in rat]))
    print('%-32s %6.2f to %6.2f s  beats %-18s stretch %s' % (name, dst[0], dst[-1], ' '.join('%g' % v for v in m.values()), ' '.join('%.2f' % r for r in rat)))
def echo(x, d=.75 * B, fb=.40, n=4):
    o = np.zeros_like(x); y = f(f(x, 350, 'high'), 3800, 'low'); k = int(d * SR); y = y * np.array([1.25, .35])
    for i in range(n): y = np.vstack([np.zeros((k, 2)), y[:-k]])[:, ::-1] * (fb if i else .30); y = f(y, 3600, 'low', 1); o += y
    return o
r = np.random.default_rng(5); n = int(.5 * SR); t = np.arange(n) / SR; ir = r.normal(0, 1, (n, 2)) * (np.exp(-6.9 * t / .42) * np.minimum(1, t / .004))[:, None]; ir = f(f(ir, 6500, 'low', 1), 400, 'high', 1); ir /= np.sqrt((ir ** 2).sum(0)); room = np.stack([fftconvolve(dry[:, c], ir[:, c])[:N] for c in (0, 1)], 1)
out = dry + echo(snd) + room * .11; wavfile.write(H + '/voice.wav', SR, out.astype(np.float32)); wavfile.write(H + '/voice-dry.wav', SR, dry.astype(np.float32)); json.dump(info, open(H + '/voice.json', 'w'), indent=1, ensure_ascii=False); print('peak %.1f dB' % (20 * np.log10(np.abs(out).max())))
for u, v in zip(info, info[1:]):
    if v['start'] < u['end'] - .001: print('  overlap %.0f ms: %s / %s' % ((u['end'] - v['start']) * 1000, u['text'], v['text']))
