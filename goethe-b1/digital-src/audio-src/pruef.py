"""Fertige MP3 prüfen: python3 pruef.py 11 12 …   Wortlaut aller Stellen (kostenloser Erkenner), Lautheit jeder Stelle, Stille, Reihenfolge -> pruef.json"""
import json, os, sys
import numpy as np
from mit import *
from bau import TEXT
import lautheit
F = 'pruef.json'; E = json.load(open(F)) if os.path.exists(F) else {}
for N in sys.argv[1:]:
    Z = json.load(open(f'fertig/zeiten{N}.json')); X = []; K = []; B = []
    for t in sorted(Z):
        f = f'fertig/Goethe B1 Modelltest {N}.{t}.mp3'; x = lies(f); L = Z[t]; e, _ = rahmen(x, 10); gesehen = set(); st = []; pause = []
        if abs(len(x) / SR - L[-1][2]) > 0.06: print(f'{N}.{t}: Länge {len(x) / SR:.2f} statt {L[-1][2]:.2f}')
        for nm, a, b, S in L:
            if nm == 'st':
                q = e[int(a * 100) + 6:int(b * 100) - 4]; pause.append((round(b - a, 1), round(float(q.max()), 0) if len(q) else None)); continue
            st += [(i, lautheit.lufs(x[int(u * SR):int(v * SR)])) for i, u, v in S]
            if nm in gesehen: continue
            gesehen.add(nm); u, v = S[0][1], S[-1][2]; X.append(x[int(max(0, u - 0.1) * SR):int((v + 0.1) * SR)]); K.append((t, nm, ' '.join(TEXT[i] for i, _, _ in S)))
        w = [q for _, q in st]; i, s, _ = lufs(x); laut = [p for p in pause if p[1] is not None and p[1] > -65]
        print(f"{N}.{t}  {int(len(x) / SR) // 60}:{int(len(x) / SR) % 60:02d}  {len(st)} Stellen {min(w):.1f} bis {max(w):.1f} LUFS, Datei {i}, Spitze {s} dBTP · Pausen {[p[0] for p in pause if p[0] >= 5]}{' · nicht still: ' + str(laut) if laut else ''}", flush=True)
        E[f'{N}.{t}'] = dict(dauer=len(x) / SR, lufs=i, spitze=s, stellen=[(k, round(v, 2)) for k, v in st])
    for (t, nm, text), w in zip(K, woerter_viele(X)):
        _, D = ausrichten(text, w)
        if D: print(f'   {N}.{t} {nm}: {D}', flush=True)
    json.dump(E, open(F, 'w'), ensure_ascii=False)
