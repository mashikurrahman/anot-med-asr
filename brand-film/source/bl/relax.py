# push the burst sheets apart until none of them cut through each other in the slow-motion hold; writes burst.json
import sys, json, math, time, numpy as np; sys.argv = ['relax.py', 'shotA_new']
import isect; from isect import A, cuts, N, Q
VB, OM, POS, Zc = A.VB, A.OM, A.POS, A.Zc; V0, O0 = VB.copy(), OM.copy(); TS = (25.8, 26.15, 26.6, 27.1, 27.7, 28.3, 28.9, 29.5); t0 = time.time(); best = None
def cover(t):   # sheets in front of the question, seen from the camera: how many of their points lie over its page
    C = A.CI(t)[:3]; P = A.sheets(t).reshape(N, -1, 3); zq = P[Q, :, 2].mean(); o = []
    for i in range(N - 1):
        p = P[i][(P[i][:, 2] > zq + .02) & (P[i][:, 2] < C[2] - .4)]
        if len(p) < 3: continue
        k = (zq - C[2]) / (p[:, 2] - C[2]); x = C[0] + (p[:, 0] - C[0]) * k; y = C[1] + (p[:, 1] - C[1]) * k; m = (np.abs(x) < .93) & (np.abs(y) < 1.22)
        if m.sum(): d = np.array([x.mean(), y.mean()]); o.append((i, int(m.sum()), d / (np.linalg.norm(d) + 1e-6)))
    return o
def keep():
    for i in range(N - 1):
        e = POS[i, :2] + VB[i, :2] * 1.2; r = np.hypot(*e) + 1e-6; th = math.atan2(e[1], e[0]); ell = 1 / math.hypot(math.cos(th) / 2.95, math.sin(th) / 3.1)
        if VB[i, 2] * 1.2 > 1.5 and r < ell: VB[i, :2] = (e / r * ell - POS[i, :2]) / 1.2
    VB[:, 2] = np.clip(VB[:, 2], .35, 3.9)
for it in range(400):
    c = []; push = np.zeros((N, 3))
    for t in TS:
        ct = A.sheets(t).reshape(N, -1, 3).mean(1)
        for i, j, k in cuts(t):
            d = ct[i] - ct[j]; d = d * (1, 1, 1.5) + (1e-3, 0, 1e-3 * (1 if i > j else -1)); d /= np.linalg.norm(d); w = min(.10, .03 + k * .003); push[i] += d * w; push[j] -= d * w; c.append((i, j, k))
            for q in (i, j): OM[q] = max(OM[q] * .997, O0[q] * .55)
    cv = 0
    for t in (25.55, 25.8, 26.4, 27.2, 28.2):
        for i, k, d in cover(t): push[i, :2] += d * min(.10, .02 + .002 * k); cv += 1
    sc = (len(c) + 3 * cv, cv)
    if best is None or sc < best[0]: best = (sc, VB.copy(), OM.copy(), it)
    if it % 40 == 0: print(it, sc, round(time.time() - t0), 's', flush=True)
    if not (c or cv) or time.time() - t0 > 85: break
    m = np.linalg.norm(push, axis=1, keepdims=True); push *= np.minimum(1, .14 / (m + 1e-9)); push[Q] = 0; VB += push / 1.2; keep()
VB[:], OM[:] = best[1], best[2]; print('best', best[0], 'at', best[3], '| moved mean', np.linalg.norm(VB - V0, axis=1).mean().round(2), 'max', np.linalg.norm(VB - V0, axis=1).max().round(2))
for t in TS: print(t, [(i, j, k) for i, j, k in cuts(t)], [q[:2] for q in cover(t)])
json.dump({'VB': VB.round(4).tolist(), 'OM': OM.round(4).tolist()}, open('burst.json', 'w'))
