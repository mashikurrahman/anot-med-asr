# which sheets lie under a screen point (1080 x 1920 px) at a frame, nearest first
import sys; pts = [(609, 709, 1564), (609, 880, 1600), (612, 726, 1613), (615, 680, 1610), (615, 760, 1640)]; sys.argv = ['x', 'shotA']
from shotA import *; import shotA as A
from scipy.interpolate import griddata
for f, px, py in pts:
    t = f / 24; v = A.CI(t); C_, T_ = v[:3], v[3:6]; d = T_ - C_; d /= np.linalg.norm(d); r = np.cross(d, (0, 1, 0)); r /= np.linalg.norm(r); u = np.cross(r, d); P = A.sheets(t).reshape(N, -1, 3) - C_; z = P @ d; X, Y = 540 + P @ r / z * v[7] / 36 * 1920, 960 - P @ u / z * v[7] / 36 * 1920; o = []
    for i in range(N):
        if z[i].min() < .3 or not (X[i].min() < px < X[i].max() and Y[i].min() < py < Y[i].max()): continue
        g = griddata((X[i], Y[i]), z[i], (px, py)); 
        if np.isfinite(g): o.append((round(float(g), 3), i, S_[i][4]))
    print(f, px, py, sorted(o)[:5])
