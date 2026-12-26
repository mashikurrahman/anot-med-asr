# which sheets dip under the resting pile while they land? lists sheet, frames, share of the sheet that is buried and visible in the picture
import sys; F0, F1 = int(sys.argv[1]), int(sys.argv[2]); sys.argv = ['x']
from shotA import *; import shotA as A
from scipy.spatial import cKDTree
from scipy.ndimage import map_coordinates
gx = np.linspace(-6, 6, 481); gy = np.linspace(-6, 6, 481); GX, GY = np.meshgrid(gx, gy, indexing='ij'); st = gx[1] - gx[0]
def tops():
    H = [np.full(GX.shape, -1.)]
    for i in range(N):
        c, s = math.cos(ROT[i]), math.sin(ROT[i]); dx, dy = GX - POS[i, 0], GY - POS[i, 1]; lx, ly = c * dx + s * dy, -s * dx + c * dy; ins = (abs(lx) < SW / 2) & (abs(ly) < SH / 2)
        q = np.stack([np.clip((lx / SW + .5) * (NU - 1), 0, NU - 1), np.clip((ly / SH + .5) * (NV - 1), 0, NV - 1)]).reshape(2, -1); z = map_coordinates(base[i][:, 2].reshape(NU, NV), q, order=1).reshape(GX.shape); H.append(np.where(ins, np.maximum(H[-1], z), H[-1]))
    return H
if __name__ == '__main__':
    H = tops(); R = {}
    for f in range(F0, F1):
        t = f / 24; P = A.sheets(t).reshape(N, -1, 3); k = int((TL <= t).sum()); v = A.CI(t); C_, T_ = v[:3], v[3:6]; d = T_ - C_; d /= np.linalg.norm(d); r = np.cross(d, (0, 1, 0)); r /= np.linalg.norm(r); u = np.cross(r, d)
        for i in np.where((TL > t) & (TL - t < DUR))[0]:
            p = P[i]; h = map_coordinates(H[k], np.stack([(p[:, 0] + 6) / st, (p[:, 1] + 6) / st]), order=1, mode='constant', cval=-9); w = p - C_; z = w @ d; on = (z > .3) & (abs(w @ r / z * v[7] / 18) < 1) & (abs(w @ u / z * v[7] / 18) < .5625)
            b = (h - p[:, 2] > .01) & on
            if b.mean() > .004: R.setdefault(i, []).append((f, round(100 * b.mean(), 1), round(float((h - p[:, 2])[b].max()), 2)))
    for i, x in sorted(R.items()): print('sheet', i, 'cell', S_[i][4], 'lands f%.0f' % (TL[i] * 24), '(frame, % buried and in view, depth)', x[-7:])
