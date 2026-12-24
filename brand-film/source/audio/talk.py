import sys, json, numpy as np, soundfile as sf
from scipy.signal import resample_poly
from kokoro_onnx import Kokoro
vo, out = sys.argv[1:3]; k = Kokoro(vo + '/kokoro-q8.onnx', vo + '/voices.npz'); print(sorted(k.get_voices()))
L = [('p1', "I get winded on the stairs. Two weeks now.", ['am_michael', 'am_fenrir'], 1.0), ('d1', "Your blood pressure is one fifty two over ninety four.", ['af_nova', 'af_sarah', 'bf_emma'], 1.1), ('d2', "Let's increase the lisinopril to twenty milligrams.", ['af_nova', 'af_sarah', 'bf_emma'], 1.08)]
for i, t, vs, sp in L:
    for v in vs:
        if v not in k.get_voices(): continue
        a, sr = k.create(t, voice=v, speed=sp, lang='en-us'); a = np.asarray(a, np.float32); env = np.convolve(np.abs(a), np.ones(240) / 240, 'same'); ix = np.where(env > .0056 * np.abs(a).max())[0]; a = resample_poly(a[max(0, ix[0] - 240):ix[-1] + 1000], 2, 1).astype(np.float32); sf.write(f'{out}/{i}_{v}.wav', a, 48000); print(i, v, round(len(a) / 48000, 2))
