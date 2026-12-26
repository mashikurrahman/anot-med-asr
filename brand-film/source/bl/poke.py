import sys; sys.argv = ['x']
import shotA as A, numpy as np
from scipy.ndimage import map_coordinates
H = A.heightfield(np.stack([A._xx.ravel(), A._yy.ravel()], 1)).reshape(A._nx, A._ny); own = -np.ones(H.shape, int)
for i, (T, x, y, r, c) in enumerate(A.S_):
    lx, ly = (A._xx - x) * np.cos(r) + (A._yy - y) * np.sin(r), -(A._xx - x) * np.sin(r) + (A._yy - y) * np.cos(r); ins = (np.abs(lx) < A.SW / 2 - .01) & (np.abs(ly) < A.SH / 2 - .01)
    top = map_coordinates(A.base[i][:, 2].reshape(A.NU, A.NV), np.stack([np.clip((lx / A.SW + .5) * (A.NU - 1), 0, A.NU - 1), np.clip((ly / A.SH + .5) * (A.NV - 1), 0, A.NV - 1)]).reshape(2, -1), order=1).reshape(H.shape)
    d = np.where(ins, H - top, -9)
    if d.max() > -.001: k = np.unravel_index(d.argmax(), d.shape); print(f'sheet {i} t={T:.2f} cell {c}: {(d > 0).sum()} pts, worst {d.max():.4f} at ({A._xx[k]:.2f},{A._yy[k]:.2f}) by sheet {own[k]} cell {A.S_[own[k]][4] if own[k] >= 0 else "steth"}')
    m = ins & (top > H); own[m] = i; H[m] = top[m]
