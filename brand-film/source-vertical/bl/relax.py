# vertical film: spreads the burst sheets so none cut through each other, none hide the question and none come too close to the lens; writes burst.json
import sys, json, math, time, os, numpy as np; sys.argv = ['relax.py', 'shotA']
if os.path.exists('burst.json') and not os.environ.get('GO'): os.remove('burst.json')
import isect; from isect import A, cuts, N, Q
VB, OM, POS, Zc = A.VB, A.OM, A.POS, A.Zc; TS = (25.8, 26.2, 26.8, 27.5, 28.3, 29.0, 29.5); t0 = time.time(); best = None; LIM = float(os.environ.get('LIM', 85))
VB[:, 2] = np.clip(VB[:, 2] * .62, .3, 2.2); O0 = OM.copy(); V0 = VB.copy()
def view(t):
    v = A.CI(t); C, T = v[:3], v[3:6]; d = T - C; d /= np.linalg.norm(d); r = np.cross(d, (0, 1, 0)); r /= np.linalg.norm(r); return C, d, r, np.cross(r, d), v[7]
def bad(t):   # screen-space test: sheets in front of the question, and sheets that fill the frame
    C, d, r, u, lens = view(t); P = A.sheets(t).reshape(N, -1, 3) - C; z = P @ d; x, y = P @ r / z * lens / 36, P @ u / z * lens / 36   # y in +-.5, x in +-.281
    q0, q1, h0, h1 = x[Q].min() - .012, x[Q].max() + .012, y[Q].min() - .012, y[Q].max() + .012; cx, cy = (q0 + q1) / 2, (h0 + h1) / 2; o = []
    if t > 28.3: q0, q1 = cx - .16, cx + .16
    for i in range(N - 1):
        m = (x[i] > q0) & (x[i] < q1) & (y[i] > h0) & (y[i] < h1) & (z[i] < z[Q].mean() - .02); k = int(m.sum()); near = z[i].mean() < 4.6 and (abs(x[i]) < .28).any() and (abs(y[i]) < .5).any(); wide = min(x[i].max(), .281) - max(x[i].min(), -.281) > .40 and (abs(y[i]) < .5).any() and z[i].mean() < z[Q].mean()
        if k or near or wide: v = np.array([x[i].mean() - cx, (y[i].mean() - cy) * .6]); v = v / (np.linalg.norm(v) + 1e-6); o.append((i, k, near, wide, r * v[0] + u * v[1]))
    return o
for it in range(900):
    c = []; push = np.zeros((N, 3))
    for t in TS:
        ct = A.sheets(t).reshape(N, -1, 3).mean(1)
        for i, j, k in cuts(t):
            d = ct[i] - ct[j]; d = d * (1, 1, 1.4) + (1e-3, 0, 1e-3 * (1 if i > j else -1)); d /= np.linalg.norm(d); w = min(.10, .03 + k * .003); push[i] += d * w; push[j] -= d * w; c.append((i, j, k))
            for q in (i, j): OM[q] = max(OM[q] * .997, O0[q] * .5)
    cv = 0
    for t in (25.5, 25.8, 26.4, 27.2, 28.2, 29.2, 29.9):
        for i, k, near, wide, d in bad(t):
            cv += 1; push[i] += d * (1, 1, 0) * min(.10, .02 + .002 * k) if k else 0; push[i, 2] -= .06 if near else (.03 if wide else 0)
    sc = (len(c) + 3 * cv, cv)
    if best is None or sc < best[0]: best = (sc, VB.copy(), OM.copy(), it)
    if it % 25 == 0: print(it, sc, round(time.time() - t0), 's', flush=True)
    if not (c or cv) or time.time() - t0 > LIM: break
    m = np.linalg.norm(push, axis=1, keepdims=True); push *= np.minimum(1, .14 / (m + 1e-9)); push[Q] = 0; VB += push / 1.2; VB[:, 2] = np.clip(VB[:, 2], .12, 2.4)
VB[:], OM[:] = best[1], best[2]; print('best', best[0], 'at', best[3])
for t in TS: print(t, [(i, j, k) for i, j, k in cuts(t)], [q[:4] for q in bad(t)])
json.dump({'VB': VB.round(4).tolist(), 'OM': OM.round(4).tolist()}, open('burst.json', 'w'))
