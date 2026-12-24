"""audit.py framedir a b : missing frames, salt speckle, boiling between frames."""
import sys, os, numpy as np; from PIL import Image; from concurrent.futures import ProcessPoolExecutor as PX
from scipy.ndimage import median_filter, uniform_filter
d, a, b = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); st = int(sys.argv[4]) if len(sys.argv) > 4 else 1
def L(f): return np.asarray(Image.open(f'{d}/{f:05d}.png').convert('L'), np.float32)
def one(f):
    if not os.path.exists(f'{d}/{f:05d}.png'): return f, None, None
    x = L(f); r = x - median_filter(x, 3); s = uniform_filter((np.abs(r) > 5).astype(np.float32), 17); flat = uniform_filter(np.abs(x - uniform_filter(x, 17)), 17) < 9; return f, float((s * flat).max()), float(x.mean())
if __name__ == '__main__':
    with PX(4) as p: R = list(p.map(one, range(a, b, st), chunksize=4))
    print('missing', [f for f, s, m in R if s is None][:20]); S = sorted([(round(s, 2), f) for f, s, m in R if s is not None])[::-1]; print('speckle worst', S[:16]); m = [q[2] for q in R if q[2]]; j = np.abs(np.diff(m)); print('largest brightness jumps', [(R[i][0], round(float(j[i]), 1)) for i in np.argsort(-j)[:8]])
