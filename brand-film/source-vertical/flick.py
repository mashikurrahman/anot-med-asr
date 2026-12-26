import sys, numpy as np; from PIL import Image; from concurrent.futures import ProcessPoolExecutor
# second difference of a still patch = flicker; reports mean level and jump per frame, and any broken file
def f(p):
    try: im = Image.open(p); im.load(); a = np.asarray(im.convert('L').resize((108, 192), Image.BOX), float); return p, a
    except Exception as e: return p, None
if __name__ == '__main__':
    d, a, b = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    with ProcessPoolExecutor(2) as ex: r = list(ex.map(f, [f'{d}/{i:05d}.png' for i in range(a, b)], chunksize=8))
    bad = [p for p, x in r if x is None]; X = [x for _, x in r if x is not None]; print(len(r), 'frames, broken or missing:', bad)
    s = np.array([np.median(np.abs(X[i - 1] + X[i + 1] - 2 * X[i])) for i in range(1, len(X) - 1)]); j = np.array([np.abs(X[i + 1] - X[i]).mean() for i in range(len(X) - 1)])
    print('flicker (median 2nd difference, 0-255): median %.3f  max %.3f at frame %d' % (np.median(s), s.max(), a + 1 + s.argmax())); print('identical neighbours:', [a + i for i in np.where(j < .002)[0]][:20]); print('biggest jumps:', [(int(a + i + 1), round(float(j[i]), 1)) for i in j.argsort()[::-1][:5]])
