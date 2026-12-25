"""Mitlesen mit Zeiten: wörter(x) -> [(Wort, von, bis)], ausrichten(Text, Wörter) -> Zeit je Wort des Textes und Abweichungen."""
import difflib, json, os, re, subprocess, sys, tempfile
import numpy as np
from scipy.ndimage import median_filter
from hoer import SR, ff, lies, lufs, norm, rahmen, silben, still
MODELL = os.environ.get('SHERPA_MODELL', ''); PROG = os.environ.get('MITLESEN', './mitlesen')   # Modellordner und das aus mitlesen.c gebaute Programm


def stuecke(x, ziel=22.0, hoechstens=29.0):
    """an Pausen in Stücke bis 29 s teilen -> [(von, bis)] in Sekunden"""
    e, _ = rahmen(x, 10); p = np.percentile(e, 95) - 32; G = [0.0]; n = len(e); leise = e < p
    while n / 100 - G[-1] > hoechstens:
        a = int((G[-1] + 8) * 100); b = int((G[-1] + hoechstens) * 100); best = None; i = a
        while i < b:
            if leise[i]:
                j = i
                while j < b and leise[j]: j += 1
                w = (j - i) - 0.6 * abs((i + j) / 200 - G[-1] - ziel)
                if best is None or w > best[0]: best = (w, (i + j) / 200)
                i = j
            i += 1
        G.append(best[1] if best else G[-1] + ziel)
    return list(zip(G, G[1:] + [len(x) / SR]))


def woerter_viele(X):
    """X: Liste von Samples (44,1 kHz) -> je Eintrag [(Wort, von, bis)]"""
    with tempfile.TemporaryDirectory() as d:
        P = []; Q = []
        for k, x in enumerate(X):
            y = ff(x, 'highpass=f=60') if len(x) else x
            for a, b in stuecke(y):
                f = f'{d}/{len(P)}.wav'; s = np.concatenate([still(0.15), y[int(a * SR):int(b * SR)], still(0.45)])
                subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-ar', '16000', '-c:a', 'pcm_s16le', f], input=s.astype(np.float32).tobytes(), check=True)
                P.append(f); Q.append((k, a - 0.15))
        r = subprocess.run([PROG, MODELL], input='\n'.join(P) + '\n', capture_output=True, text=True, env=dict(os.environ, LD_LIBRARY_PATH=os.path.join(os.environ.get('SHERPA', ''), 'lib'))).stdout
        Z = [json.loads(z) for z in r.split('\n') if z.startswith('{')]; assert len(Z) == len(P), (len(Z), len(P)); R = [[] for _ in X]
        for (k, o), z in zip(Q, Z):
            for t, s in zip(z.get('tokens') or [], z.get('timestamps') or []):
                if t.startswith((' ', '▁')) or not R[k] or R[k][-1][3] != o: R[k].append([t.strip(' ▁'), o + s, o + s + 0.08, o])
                else: R[k][-1][0] += t; R[k][-1][2] = o + s + 0.08
    return [[(w, a, b) for w, a, b, _ in L if w] for L in R]


def ausrichten(text, W):
    """-> [(Textwort, von, bis)] (None, wenn nicht gefunden), Abweichungen [(soll, ist, von)]"""
    A = [(w, norm(w)) for w in re.sub(r'\[.*?\]', ' ', text).split() if norm(w)]; a = [(i, q) for i, (w, n) in enumerate(A) for q in n]; b = [(j, q) for j, (w, _, _) in enumerate(W) for q in norm(w)]
    Z = [None] * len(A); D = []
    for op, i, j, k, l in difflib.SequenceMatcher(None, [q for _, q in a], [q for _, q in b], autojunk=False).get_opcodes():
        if op == 'equal' or (op == 'replace' and j - i == l - k):
            for (p, _), (r, _) in zip(a[i:j], b[k:l]): Z[p] = (W[r][1], W[r][2]) if Z[p] is None else (Z[p][0], W[r][2])
        elif op == 'replace':
            for (p, _) in a[i:j]: Z[p] = (W[b[k][0]][1], W[b[l - 1][0]][2])
        if op != 'equal' and ''.join(q for _, q in a[i:j]) != ''.join(q for _, q in b[k:l]): D.append((' '.join(q for _, q in a[i:j]), ' '.join(q for _, q in b[k:l]), round(W[b[min(k, len(b) - 1)][0]][1], 1) if b else 0))
    return [(w, *(z or (None, None))) for (w, _), z in zip(A, Z)], D


def pausen(x, wo, schwelle=36):
    """Stille um die Zeitpunkte `wo` [(frühestens, spätestens)] -> [(von, bis)] in Sekunden, längste leise Strecke im Fenster (oder leiseste Stelle)"""
    e, n = rahmen(x, 5); F = SR / n; leise = e < np.percentile(e, 95) - schwelle; glatt = median_filter(e, 9) < np.percentile(e, 95) - 30; R = []   # F Rahmen je Sekunde (nicht genau 200)
    for lo, hi in wo:
        a = max(0, int(lo * F)); b = min(len(e), int(hi * F)); best = None; i = a
        while i < b:
            if leise[i]:
                p = q = i
                while q < len(e) and leise[q]: q += 1
                while p > 0 and leise[p - 1]: p -= 1
                if best is None or q - p > best[1] - best[0]: best = (p, q)
                i = q
            i += 1
        if best is None: m = a + int(np.argmin(e[a:max(b, a + 1)])); best = (m, m)
        p, q = best   # Rauschen und Atmen in der Pause gehören noch zur Pause
        while q < len(e) and glatt[q] and q / F < hi + 0.6: q += 1
        while p > 0 and glatt[p - 1] and p / F > lo - 0.4: p -= 1
        best = (p, q)
        R.append((best[0] / F, best[1] / F))
    return R
