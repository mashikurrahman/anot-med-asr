import re, numpy as np, os, json
src = open('score.py').read(); i = src.index("M, R, D = Bus()"); exec(compile(src[:i], 'score_head', 'exec'), {**globals(), '__file__': os.path.abspath('score.py')}, g := {**globals(), '__file__': os.path.abspath('score.py')}) if False else exec(src[:i], globals())
bad = {}
for nm in ('P','PS','VN','VNf','VA','VC','VCf','CB','SVN','SVA','SVC','PC','PV','PB','HP','GL','MB','HN'):
    I = globals()[nm]; o = []
    for n, fs in sorted(I.m.items()):
        for f in fs:
            a = I.get(n, fs.index(f)).mean(1); a = a[int(.03 * SR):int(1.6 * SR)]; F = np.abs(np.fft.rfft(a * np.hanning(len(a)), 1 << 18)); fr = np.fft.rfftfreq(1 << 18, 1 / SR); best = None
            for c in np.arange(-250, 251, 5):
                f0 = 440 * 2 ** ((n - 69 + c / 100) / 12); s = 0
                for h in (range(1, 6) if nm not in ('GL', 'MB') else (1,)):
                    k = int(f0 * h / fr[1]); w = max(1, int(k * .002)); s += np.sqrt(F[k - w:k + w + 1].max()) if k + w < len(F) else 0
                if best is None or s > best[0]: best = (s, c)
            o.append((n, int(best[1]), os.path.basename(f)))
    b = [q for q in o if abs(q[1]) > 30]; print(nm, len(o), 'samples, median', int(np.median([q[1] for q in o])), 'off:', b[:14], flush=True)
