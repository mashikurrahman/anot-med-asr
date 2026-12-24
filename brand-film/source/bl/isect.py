# which sheets cut through each other during the slow-motion hold? usage: isect.py module
import sys, importlib, time, numpy as np; sys.argv = [sys.argv[0]] + sys.argv[1:]
A = importlib.import_module(sys.argv[1]); from scipy.spatial import cKDTree
NU, NV, N, Q = A.NU, A.NV, A.N, A.Q
def cuts(t):
    P = A.sheets(t).reshape(N, -1, 3); lo, hi = P.min(1), P.max(1); n = P.shape[1]; G = P.reshape(N, NV, NU, 3) if n == NV * NU else P.reshape(N, NU, NV, 3)
    du = np.gradient(G, axis=2); dv = np.gradient(G, axis=1); nr = np.cross(du, dv); nr /= np.linalg.norm(nr, axis=-1, keepdims=True) + 1e-9; nr = nr.reshape(N, -1, 3); T = [cKDTree(p) for p in P]; out = []
    for i in range(N):
        for j in range(i + 1, N):
            if (lo[i] > hi[j]).any() or (lo[j] > hi[i]).any(): continue
            d, k = T[j].query(P[i], distance_upper_bound=.13); m = np.isfinite(d)
            if m.sum() < 6: continue
            s = np.einsum('ij,ij->i', P[i][m] - P[j][k[m]], nr[j][k[m]]); a, b = (s > .025).sum(), (s < -.025).sum()
            if min(a, b) > 3: out.append((i, j, int(min(a, b))))
    return out
if __name__ == '__main__':
    t0 = time.time()
    for t in (25.6, 26.4, 27.5, 28.6, 29.5): c = cuts(t); print(t, 'cutting pairs', len(c), 'worst', sorted(c, key=lambda q: -q[2])[:6])
    print('N', N, round(time.time() - t0, 1), 's')
