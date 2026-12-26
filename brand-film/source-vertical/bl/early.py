import sys; sys.argv = ['x', 'shotA']
import isect; from isect import A, cuts, N, Q; import numpy as np
for f in (602, 604, 606, 608, 611, 614, 617, 620, 624, 630):
    print(f, [(i, j, k, A.S_[i][4], A.S_[j][4]) for i, j, k in cuts(f / 24)])
