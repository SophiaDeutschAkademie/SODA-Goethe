"""Fertige MP3 prüfen: python3 pruef.py 8 9 …   Wortlaut aller Stellen (kostenloser Erkenner), wie oft jeder Text läuft, Lautheit jeder Stelle, Stille in den Lesezeiten -> pruef.json"""
import json, os, sys
from collections import Counter
import numpy as np
from mit import *
from bau import TEXT
import lautheit
F = 'pruef.json'; E = json.load(open(F)) if os.path.exists(F) else {}
OFT = {'1': 1, '2': 2, '3': 1, '4': 2}; LESEN = {'1': 6 * [15.0], '2': [90.0], '3': [60.0], '4': [90.0]}
for N in sys.argv[1:]:
    Z = json.load(open(f'fertig/zeiten{N}.json')); X = []; K = []
    for t in sorted(Z):
        f = f'fertig/Goethe B2 Modelltest {N}.{t}.mp3'; x = lies(f); L = Z[t]; e, _ = rahmen(x, 10); st = []; pause = []; C = Counter(nm for nm, *_ in L if nm.startswith(N)); erste = {}; gleich = []
        if abs(len(x) / SR - L[-1][2]) > 0.06: print(f'{N}.{t}: Länge {len(x) / SR:.2f} statt {L[-1][2]:.2f}')
        for nm, a, b, S in L:
            if nm == 'st':
                q = e[int(a * 100) + 6:int(b * 100) - 4]; pause.append((round(b - a, 1), round(float(q.max()), 0) if len(q) else None)); continue
            st += [(i, lautheit.lufs(x[int(u * SR):int(v * SR)])) for i, u, v in S]
            u, v = S[0][1], S[-1][2]; y = x[int(max(0, u - 0.1) * SR):int((v + 0.1) * SR)]
            if nm in erste:   # zweite Wiedergabe: muss dieselbe Aufnahme sein
                p = erste[nm][8:-8]; n = min(len(p), len(y) - 16); r = max(float(np.dot(p[:n], y[v_:v_ + n]) / np.sqrt((p[:n] ** 2).sum() * (y[v_:v_ + n] ** 2).sum())) for v_ in range(4, 13)); gleich.append(round(r, 4)); continue
            erste[nm] = y; X.append(y); K.append((t, nm, ' '.join(TEXT[i] for i, _, _ in S)))
        w = [q for _, q in st]; i, s, _ = lufs(x); laut = [p for p in pause if p[1] is not None and p[1] > -65]; lesen = [p[0] for p in pause if p[0] >= 15]
        print(f"{N}.{t}  {int(len(x) / SR) // 60}:{int(len(x) / SR) % 60:02d}  {len(st)} Stellen {min(w):.1f} bis {max(w):.1f} LUFS, Datei {i}, Spitze {s} dBTP · Texte {dict(C)} {'ok' if set(C.values()) == {OFT[t]} else 'ZAHL DER WIEDERGABEN FALSCH'} · Lesezeit {'ok' if lesen == LESEN[t] else lesen}{f' · zweite Wiedergabe gleich {min(gleich)}' if gleich else ''}{' · nicht still: ' + str(laut) if laut else ''}", flush=True)
        E[f'{N}.{t}'] = dict(dauer=len(x) / SR, lufs=i, spitze=s, stellen=[(k, round(v, 2)) for k, v in st])
    for (t, nm, text), w in zip(K, woerter_viele(X)):
        _, D = ausrichten(text, w)
        if D: print(f'   {N}.{t} {nm}: {D}', flush=True)
    json.dump(E, open(F, 'w'), ensure_ascii=False)
