import sys, json; sys.path.insert(0, '.'); import shotC as Cc, shotA as A, numpy as np
json.dump(dict(rain=[(float(s[0]), float(s[1]), float(d)) for s, d in zip(A.S_, A.DUR)], home=[float(q) for q in A.TC + A.TD], stacks=[(float(t), int(c), int(v)) for t, c, v in Cc.ST], ticks=[55.5 + i * .3125 for i in range(4)]), open('../audio/events.json', 'w')); print('ok')
