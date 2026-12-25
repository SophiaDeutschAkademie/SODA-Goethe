"""Aufnahmen mitlesen und messen: python3 messen.py [Kennungsanfang …] -> messung.json (Wortzeiten, Teile, Abweichungen) und eine Übersicht"""
import itertools, json, os, re, sys
from mit import *
S = {s['id']: s for s in json.load(open('segmente.json', encoding='utf-8'))}; F = 'messung.json'; Q = json.load(open(F)) if os.path.exists(F) else {}


def teile(s):
    """Textteile (Absätze oder Zeilen) ohne Klammerangaben"""
    return [re.sub(r'\[.*?\]\s*', '', p).strip() for p in s['t'].split('\n\n')]


def grundton(x):
    """mittlere Stimmhöhe (Hz) und 10-/90-%-Grenzen, einfache Autokorrelation auf 8 kHz"""
    y = ff(x, 'lowpass=f=900,aresample=8000,aresample=44100')[::11].astype(np.float64); n = 256; h = 160; R = []; e = np.array([np.sqrt((y[i:i + n] ** 2).mean()) for i in range(0, len(y) - 2 * n, h)]); g = np.percentile(e, 60); sr = SR / 11
    for k, i in enumerate(range(0, len(y) - 2 * n, h)):
        if e[k] < g: continue
        a = y[i:i + n] - y[i:i + n].mean(); c = np.array([np.dot(a, y[i + l:i + l + n]) / (np.sqrt((y[i + l:i + l + n] ** 2).sum() * (a ** 2).sum()) + 1e-9) for l in range(int(sr / 380), int(sr / 65))]); m = int(np.argmax(c))
        if c[m] > 0.6:
            for q in (2, 3):   # Oktavfehler: kürzere Periode vorziehen, wenn fast gleich gut
                w = (m + int(sr / 380)) // q - int(sr / 380)
                if w >= 0 and c[max(0, w - 1):w + 2].max() > 0.93 * c[m]: m = max(0, w - 1) + int(np.argmax(c[max(0, w - 1):w + 2]))
            R.append(sr / (m + int(sr / 380)))
    return [round(float(v)) for v in np.percentile(R, [50, 10, 90])] if R else [0, 0, 0]


if __name__ == '__main__':
    K = [k for k, s in S.items() if os.path.exists(f'roh/{k}.mp3') and (not sys.argv[1:] or any(k.startswith(a) for a in sys.argv[1:])) and (sys.argv[1:] or Q.get(k, {}).get('gen') != s.get('gen'))]
    X = [lies(f'roh/{k}.mp3') for k in K]; W = woerter_viele(X)
    for k, x, w in zip(K, X, W):
        s = S[k]; Z, D = ausrichten(s['t'], w); e, _ = rahmen(x, 10); P = teile(s); n = [len([q for q in p.split() if norm(q)]) for p in P]; g = [0] + list(itertools.accumulate(n)); assert g[-1] == len(Z), (k, g[-1], len(Z))
        T = [Z[a:b] for a, b in zip(g, g[1:])]; luecke = []
        for i in range(len(T) - 1):   # Pause zwischen zwei Teilen
            a = next((z[1] for z in reversed(T[i]) if z[1] is not None), 0); b = next((z[2] for z in T[i + 1] if z[2] is not None), a + 1); luecke.append(pausen(x, [(a + 0.1, b + 0.05)])[0])
        G = [(0.0, 0.0)] + luecke + [(len(x) / SR, len(x) / SR)]; von = [G[i][1] for i in range(len(T))]; bis = [G[i + 1][0] for i in range(len(T))]
        for i in range(1, len(T) - 1):   # ein einzelnes Wort zwischen zwei Teilen („Beispiel.“): der Erkenner hängt es an den nächsten Teil, deshalb nach dem Pegel schneiden
            if bis[i] - von[i] > 0.1: continue
            L_ = e > np.percentile(e, 95) - 34; p = next(q for q in range(int(bis[i - 1] * 100) + 20, len(e)) if L_[q:q + 3].all()); r = next(q for q in range(p + 20, len(e)) if not L_[q:q + 30].any()); u = next(q for q in range(r + 30, len(e)) if L_[q:q + 3].all()); von[i], bis[i], von[i + 1] = p / 100, r / 100, u / 100
        satz = [(z[0], z[1], z[2], Z[i + 1][1], Z[i + 1][2]) for i, z in enumerate(Z[:-1]) if re.search(r'[.!?]["“]?$', z[0]) and z[1] is not None and Z[i + 1][1] is not None and i + 1 not in g]
        sp = pausen(x, [(a + 0.1, d + 0.05) for _, a, _, _, d in satz]); st = sum(b - a for a, b in sp); dauer = sum(b - a for a, b in zip(von, bis)); f0 = grundton(x[:int(40 * SR)])
        Q[k] = dict(gen=s.get('gen'), dauer=len(x) / SR, von=von, bis=bis, satz=[(q[0], *p) for q, p in zip(satz, sp)], abw=D, f0=f0, woerter=[(z[0], z[1], z[2]) for z in Z])
        t = ' '.join(P); lt = [lufs(x[int(a * SR):int(b * SR)])[0] for a, b in zip(von, bis) if b - a > 0.6]; tp = [round(silben(p) / max(0.3, b - a) * 60) for p, a, b in zip(P, von, bis)]
        print(f"{k:16s}{s['stimme'][:18]:19s}{len(x) / SR:6.1f}s Tempo {silben(t) / dauer * 60:.0f} (ohne Satzpausen {silben(t) / (dauer - st) * 60:.0f}) Satzpause {np.median([b - a for a, b in sp]) if sp else 0:.2f} F0 {f0} Grund {np.percentile(e, 2) - np.percentile(e, 95):.0f} LUFS {min(lt):.1f}…{max(lt):.1f}"
              + (f" Teile {len(P)} Lücken {min(b - a for a, b in luecke):.2f}–{max(b - a for a, b in luecke):.2f} Tempo {tp}" if luecke else ''), D or 'ok', flush=True)
    json.dump(Q, open(F, 'w'), ensure_ascii=False)
