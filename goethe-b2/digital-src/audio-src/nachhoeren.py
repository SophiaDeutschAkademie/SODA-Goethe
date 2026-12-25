"""Abweichungen aus pruef.log noch einmal mitlesen (beide Erkenner): python3 nachhoeren.py 12.3 12g 39.5 83.6 …  (Sekunden im Baustein)"""
import json, os, subprocess, sys, tempfile
from mit import *
from bau import TEXT
a, nm = sys.argv[1:3]; N, t = a.split('.'); f = f'fertig/Goethe B2 Modelltest {a}.mp3'; Z = json.load(open(f'fertig/zeiten{N}.json'))[t]; b = next(x for x in Z if x[0] == nm); off = b[3][0][1] - 0.1; x = lies(f)
for s in map(float, sys.argv[3:]):
    i = [i for i, u, v in b[3] if u - 0.4 <= off + s <= v + 0.4]; print(f'== {a} {nm} {s} · {i} · {" / ".join(TEXT[k] for k in i)[:420]}')
    X = [x[int((off + s + d - 4.5) * SR):int((off + s + d + 5) * SR)] for d in (0, -1.2, 1.3)]; X.append(ff(X[0], 'atempo=0.88'))
    for w in woerter_viele([np.concatenate([still(0.3), y, still(0.3)]) for y in X]): print('   ', ' '.join(q[0] for q in w))
    print('  W', subprocess.run([sys.executable, 'zweit.py', f, str(off + s - 5), str(off + s + 5.5)], capture_output=True, text=True).stdout.strip().split(': ', 1)[-1], flush=True)
