"""Hören Goethe B2 bauen: python3 bau.py 8 9 …   (im Arbeitsordner mit roh/, klang/, segmente.json, messung.json)

roh/<Kennung>.mp3 (Eleven v4) -> fertig/Goethe B2 Modelltest N.1–4.mp3 (128 kbit/s, mono, 44,1 kHz, −16 LUFS) und fertig/zeitenN.json.
Teil 1 und 3 hört man einmal, Teil 2 und 4 zweimal; Ablauf und Pausen stehen in ablauf(). `--nur 1` baut nur Teil 1.
"""
import json, os, re, subprocess, sys
import numpy as np
import klang
import lautheit
from hoer import SR, ff, lies, lufs, silben, still

S = {s['id']: s for s in json.load(open('segmente.json', encoding='utf-8'))}; M = json.load(open('messung.json', encoding='utf-8')); ORT = {}; TEXT = {}; PLAN = {}; STIMME = {}
for k, s in S.items():
    P = [re.sub(r'\[.*?\]\s*', '', p).strip() for p in s['t'].split('\n\n')]; I = s['teile']; assert len(P) == len(I), k
    for j, (i, p) in enumerate(zip(I, P)): ORT[i] = (k, j); TEXT[i] = p
ZIEL = {'1': 275, '1m': 262, '2': 265, '3': 272, '4': 255}               # höchstens so viele Silben/min mit Pausen (1m = Durchsage, Radiotext mit einer Stimme)
SATZ = {'1': 0.50, '1m': 0.62, '2': 0.60, '3': 0.50, '4': 0.62}          # Mindestpause nach einem Satz (s)
MAXF = {'12b-Mitarbeiter': 1.2}                                          # sonst höchstens 1,13-mal langsamer
RUHIG = {'10m-Gerlach', '11p2-Sprecherin', '8p4-Schornsteinfegerin', '10p4-Martens', '10p4-Reporterin', '9p4-Reporterin', '9g-Franke'}   # rauschen hörbar und stehen ohne Hintergrund: Pausen sanft absenken
ROH = {}; FERTIG = {}; FAKTOR = {}


def art(k):
    if k == 'A': return 'A'
    b = re.match(r'\d+([a-z])', k)[1]
    return {'m': '2', 'g': '3', 'v': '4'}.get(b) or ('1m' if '-Sprecher' in k or k in ('9p2-Mitarbeiterin', '10p2-Mitarbeiterin') else '1')


def roh(k):
    if k not in ROH:
        x = ff(lies(f'roh/{k}.mp3'), 'highpass=f=65:p=2')
        if k in RUHIG: g = 10 ** ((-18.0 - lautheit.lufs(x)) / 20); x = ff(x * g, 'agate=threshold=0.0063:ratio=2:range=0.2:attack=4:release=160:knee=4') / g
        ROH[k] = x
    return ROH[k]


RAUSCH = {}


def ruhe(k, sek):
    """Pause mit dem leisen Grundrauschen derselben Aufnahme (damit verlängerte Pausen nicht wie abgeschnitten klingen)"""
    if k not in RAUSCH:
        x = roh(k); q = M[k]; P = [(c, d) for _, c, d in q['satz']] + [(q['bis'][j], q['von'][j + 1]) for j in range(len(q['von']) - 1)]; P = [(c + 0.04, d - 0.04) for c, d in P if d - c > 0.17]; F = []
        for c, d in P: y = x[int(c * SR):int(d * SR)]; F += [y[a:a + 2048] for a in range(0, len(y) - 2048, 1024)]
        if F:
            F = sorted(F, key=lambda y: (y ** 2).sum())[:max(1, len(F) // 2)]; m = np.sqrt(np.mean([np.abs(np.fft.rfft(y * np.hanning(2048))) ** 2 for y in F], 0)); h = np.roll(np.fft.irfft(m), 1024) * np.hanning(2048); w = np.convolve(np.random.default_rng(5).standard_normal(3 * SR), h, 'valid')
            RAUSCH[k] = (w * np.sqrt(np.mean([(y ** 2).mean() for y in F]) / ((w ** 2).mean() + 1e-20))).astype(np.float32)
        else: RAUSCH[k] = still(2.9)
    n = int(round(sek * SR)); y = np.resize(RAUSCH[k], n).copy(); r = min(n // 2, SR * 6 // 1000); y[:r] *= np.linspace(0, 1, r); y[n - r:] *= np.linspace(1, 0, r); return y


def leiseste(x, c, d):
    """leiseste Stelle einer Pause (dort wird verlängert oder gekürzt)"""
    n = SR // 100; q = 0.15 * (d - c) if d - c > 0.12 else 0.0; y = x[int((c + q) * SR):int((d - q) * SR) + 3 * n]; e = np.convolve((y[:len(y) // n * n].reshape(-1, n) ** 2).mean(1), np.ones(3) / 3, 'valid'); return c + q + (int(np.argmin(e)) + 1.5) * 0.01 if len(e) else (c + d) / 2


def rohteil(i, satz=0.0):
    """Ausschnitt der Aufnahme mit Satzpausen von mindestens `satz` Sekunden (höchstens 1,1 s)"""
    k, j = ORT[i]; q = M[k]; x = roh(k); v, b = q['von'][j], q['bis'][j]; lo = 0.0 if j == 0 else (q['bis'][j - 1] + v) / 2; hi = len(x) / SR if j == len(q['von']) - 1 else (b + q['von'][j + 1]) / 2
    a, e = max(lo, v - 0.07), min(hi, b + 0.22); y = x[int(a * SR):int(e * SR)].copy(); r = SR * 6 // 1000; out = []; p = 0
    for _, c, d in q['satz']:
        if not (v < c and d < b): continue
        l = d - c; m = int((leiseste(x, c, d) - a) * SR)
        if l < satz - 0.03: s = y[p:m].copy(); s[-r:] *= np.linspace(1, 0, r); out += [s, ruhe(k, satz - l)]; p = m; y[p:p + r] *= np.linspace(0, 1, r)
        elif l > 1.1: m = int(((c + d) / 2 - a) * SR); h = int((l - 1.1) / 2 * SR); s = y[p:m - h].copy(); s[-r:] *= np.linspace(1, 0, r); out.append(s); p = m + h; y[p:p + r] *= np.linspace(0, 1, r)
    y = np.concatenate(out + [y[p:]]); n = SR * 8 // 1000; y[:n] *= np.linspace(0, 1, n); n = SR * 90 // 1000; y[-n:] *= np.linspace(1, 0, n); return y


def faktor(k):
    """ein Tempo je Aufnahme: so weit verlangsamen, dass das Ziel nicht überschritten wird"""
    if k not in FAKTOR:
        t = art(k); I = S[k]['teile']
        if t == 'A': FAKTOR[k] = (1.0, 0)
        else:
            L = [i for i in I if silben(TEXT[i]) >= 12] or I; d = sum(len(rohteil(i, SATZ[t])) / SR - 0.29 for i in L); v = sum(silben(TEXT[i]) for i in L) / d * 60; f = min(MAXF.get(k, 1.13), max(1.0, v / ZIEL[t])); FAKTOR[k] = (f if f > 1.012 else 1.0, v)
    return FAKTOR[k]


laut = lautheit.lufs


def gleichlaut(x, vor=''):
    x = ff(x, vor) if vor else x; x = ff(x * 10 ** ((-18.0 - laut(x)) / 20), 'acompressor=threshold=-18dB:ratio=2:attack=8:release=130:knee=6'); return x * 10 ** ((-16.0 - laut(x)) / 20)


def klangweg(k):
    """Filter der Stimme je nach Szene (nur Teil 1)"""
    m = re.match(r'(\d+)(b|p\d)-(.+)$', k)
    if not m: return ''
    a = klang.T1[f"{m[1]}.{0 if m[2] == 'b' else m[2][1]}"]
    return klang.TELEFON if a == ('telefonat', m[3]) else klang.RADIO if a[0] == 'radio' else klang.LAUTSPRECHER if a[1] == 'flughafen' else ''


def sprich(i):
    """eine Stelle: Satzpausen, Tempo, Klangweg, −16 LUFS"""
    if i not in FERTIG:
        k, j = ORT[i]; t = art(k); f, v = faktor(k); x = rohteil(i, SATZ.get(t, 0.0)); x = ff(x, f'atempo={1 / f:.5f}') if f > 1 else x; FERTIG[i] = gleichlaut(x, klangweg(k))
        PLAN.setdefault(k, []).append((i, len(FERTIG[i]) / SR, silben(TEXT[i]), len(TEXT[i].split())))
    return FERTIG[i]


def lege(name, x, stellen):
    """Stimmstellen im fertigen Baustein merken: [(Kennung, von, bis)] in Sekunden"""
    STIMME[name] = [(i, a / SR, b / SR) for i, a, b in stellen]; return (name, x)


def finde(y, s):
    """wo liegt die Stimme im Baustein? (Kreuzkorrelation genügt, weil sie unverändert darin liegt)"""
    from scipy.signal import fftconvolve
    c = fftconvolve(y, s[::-1].astype(np.float32), 'valid'); return int(np.argmax(c))


def ansage(*I):
    """eine oder mehrere Ansagen hintereinander"""
    L = []
    for i in I: L += [('st', 0.35), (i, sprich(i))] if L else [(i, sprich(i))]
    return L


def gespraech(n, b, pause):
    """Zeilen eines Abschnitts in der Reihenfolge des Textes, dazwischen kurze, wechselnde Pausen"""
    z = np.random.default_rng(n * 7 + sum(map(ord, b))); I = sorted(i for i in ORT if i.startswith(f'{n}{b}_')); assert I, (n, b); X = []; W = []; p = 0
    for q, i in enumerate(I):
        s = sprich(i); W.append((i, p, p + len(s))); X.append(s); p += len(s)
        if q < len(I) - 1: g = still(pause[0] + (pause[1] - pause[0]) * z.random()); X.append(g); p += len(g)
    return np.concatenate(X), W


def ablauf(N, nur=None):
    """Reihenfolge der vier Teile. ('st', Sekunden) = Stille."""
    st = lambda s: ('st', s); T = {}
    if nur in (None, 1):   # einmal hören: Beispiel und fünf Texte, vorher je 15 Sekunden zum Lesen
        L = [st(1.0), *ansage('a0'), st(1.2), *ansage('a1'), st(15.0)]
        for j, w in enumerate(('b', 'p1', 'p2', 'p3', 'p4', 'p5')):
            s, W = gespraech(N, w, (0.10, 0.32)); y = klang.text1(f'{N}.{j}', s); o = finde(y, s); d = lege(f'{N}{w}', y, [(i, a + o, b + o) for i, a, b in W])
            L += [*ansage(f'n{j}'), st(15.0), d, st(6.0)] if j else [*ansage('b'), st(0.8), d, st(5.0)]
        T[1] = L + [*ansage('e1'), st(1.0)]
    if nur in (None, 2):   # zweimal hören: Interview
        s, W = gespraech(N, 'm', (0.25, 0.50)); y = klang.text23(N, 'm', s); o = finde(y, s); d = lege(f'{N}m', y, [(i, a + o, b + o) for i, a, b in W]); a = 'a2-kultur' if N in (8, 10, 12) else 'a2-wissenschaft'
        T[2] = [st(1.0), *ansage(a, 'a2'), st(90.0), d, st(5.0), *ansage('w'), st(2.0), d, st(6.0), *ansage('e2'), st(1.0)]
    if nur in (None, 3):   # einmal hören: Radiogespräch mit drei Personen
        s, W = gespraech(N, 'g', (0.18, 0.42)); y = klang.text23(N, 'g', s); o = finde(y, s); T[3] = [st(1.0), *ansage('a3x', f'a3-{N}', 'a3'), st(60.0), lege(f'{N}g', y, [(i, a + o, b + o) for i, a, b in W]), st(6.0), *ansage('e3'), st(1.0)]
    if nur in (None, 4):   # zweimal hören: Vortrag
        s, W = gespraech(N, 'v', (0.86, 0.86)); y = klang.text4(N, s); o = int(2.0 * SR); d = lege(f'{N}v', y, [(i, a + o, b + o) for i, a, b in W])
        T[4] = [st(1.0), *ansage('a4x', f'a4-{N}', 'a4'), st(90.0), d, st(5.0), *ansage('w'), st(2.0), d, st(6.0), *ansage('e4'), st(1.0)]
    return T


def bau(N, nur=None):
    os.makedirs('fertig', exist_ok=True); F = f'fertig/zeiten{N}.json'; Z = json.load(open(F)) if os.path.exists(F) else {}
    for t, T in ablauf(N, nur).items():
        X = []; p = 0; L = []; o = f'fertig/Goethe B2 Modelltest {N}.{t}.mp3'
        for nm, a in T: y = still(a) if nm == 'st' else a; st = STIMME.get(nm, [] if nm == 'st' else [(nm, 0.0, len(y) / SR)]); L.append((nm, p / SR, (p + len(y)) / SR, [(i, p / SR + u, p / SR + v) for i, u, v in st])); X.append(y); p += len(y)
        G = {i: 0.6 for _, _, _, st in L for i, _, _ in st}; Z[str(t)] = L; grenze = 0.77

        def pegeln(nm, y):
            """Verstärkung je Stelle, dazwischen (in den Pausen) gleitend"""
            st = STIMME.get(nm)
            if not st: return y * 10 ** (G[nm] / 20)
            return y * 10 ** (np.interp(np.arange(len(y)), [t_ * SR for _, u, v in st for t_ in (u, v)], [G[i] for i, _, _ in st for _ in (0, 1)]) / 20)
        for runde in range(6):   # jede Ansage und jede Gesprächszeile in der fertigen MP3 = −16 LUFS (Maßstab ist die Stimme, nicht Musik oder Raum), Spitzen unter −2 dBTP
            x = np.concatenate([y if nm == 'st' else pegeln(nm, y) for (nm, _), y in zip(T, X)]).astype(np.float32)
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', f'aresample=176400,alimiter=limit={grenze:.4f}:level=false:attack=3:release=60,aresample=44100', '-c:a', 'libmp3lame', '-b:a', '128k', '-ac', '1',
                            '-metadata', f'title=Goethe B2 Modelltest {N} – Hören Teil {t}', '-metadata', 'artist=Sophia Deutsch Akademie', '-metadata', 'album=Goethe B2 Modelltest', '-metadata', f'track={t}/4', '-id3v2_version', '3', o], input=x.tobytes(), check=True)
            z = lies(o); W = {}
            for _, _, _, st in L:
                for i, u, v in st: W.setdefault(i, []).append((i, laut(z[int(u * SR):int(v * SR)])))
            D = {i: -16.0 - float(np.mean([w for _, w in v])) for i, v in W.items()}
            if max(map(abs, D.values())) >= 0.15 and runde < 4:
                for i, d in D.items(): G[i] += d
                continue
            zu = lufs(z)[1] + 2.0
            if zu < 0.05: break
            grenze *= 10 ** (-(zu + 0.15) / 20)
        i, spitze, _ = lufs(z); d = round(len(z) / SR); V = [w for v in W.values() for w in v]; lo, hi = min(V, key=lambda w: w[1]), max(V, key=lambda w: w[1])
        print(o, f'{d // 60}:{d % 60:02d}', f'Stellen {lo[1]:.1f} ({lo[0]}) bis {hi[1]:.1f} ({hi[0]}) LUFS; ganze Datei {i}, Spitze {spitze} dBTP', flush=True)
    json.dump(Z, open(F, 'w'), ensure_ascii=False)


if __name__ == '__main__':
    A = sys.argv[1:]; nur = int(A[A.index('--nur') + 1]) if '--nur' in A else None; A = [int(a) for a in A if a.isdigit() and int(a) >= 8]
    for a in A: bau(a, nur)
    print('Abstand Stimme–Hintergrund in dB (Mitte, lauteste 3 %):'); print('  ' + ' · '.join(f'{k} {n} {a}/{b}' for k, n, a, b in klang.BERICHT if a is not None))
    for k, L in PLAN.items():
        if art(k) == 'A': continue
        d = sum(l - 0.29 for _, l, _, _ in L); f, v = FAKTOR[k]; print(f'{k:22s}{S[k]["stimme"][:22]:23s} vorher {v:3.0f}, Faktor {f:.3f}, jetzt {sum(s for _, _, s, _ in L) / d * 60:3.0f} Silben/min = {sum(w for _, _, _, w in L) / d * 60:3.0f} Wörter/min, {d:5.1f} s')
