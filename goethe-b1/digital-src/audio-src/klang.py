"""Klang der Szenen, Goethe B1 Modelltest 11–20. Was wo Hintergrund bekommt, richtet sich nach den offiziellen Beispielaufnahmen (README.md):

Mailbox/Anrufbeantworter: Telefonklang, Signalton oder Klick davor, KEIN Raum. Radio: Musik vor und nach dem Text, darunter fast unhörbar.
Durchsage/Ansage: Lautsprecher, Ort rund 25 dB unter der Stimme. Teil 2: Ort rund 31 dB darunter. Teil 3: Ort rund 22 dB darunter, vorn kurz lauter.
Teil 4: Erkennungsmusik vor der Begrüßung und am Schluss, unter dem Gespräch NICHTS.
BERICHT sammelt den gemessenen Abstand Stimme–Hintergrund.
"""
import numpy as np
from scipy.signal import fftconvolve
from hoer import SR, ff, lies, still
from lautheit import lufs

TELEFON = 'highpass=f=290:p=2,highpass=f=290:p=2,lowpass=f=3500:p=2,lowpass=f=3500:p=2,aresample=8000,aresample=44100,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120:makeup=1.5'
LAUTSPRECHER = 'highpass=f=170:p=2,lowpass=f=7000:p=2,equalizer=f=2200:t=q:w=1.1:g=2.5,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120:makeup=1.5'
RADIO = 'highpass=f=85:p=2,acompressor=threshold=-22dB:ratio=3:attack=5:release=90:makeup=2,equalizer=f=170:t=q:w=1:g=1.5,equalizer=f=3400:t=q:w=1.2:g=2,lowpass=f=12000'
BERICHT = []

# Teil 1 (0 = Beispiel): ('tel', Signal) · ('radio', Musik, Anfang vorn, Anfang hinten) · ('ort', Geräusch, Nachhall (s, dB) oder None, Gong)
T1 = {
    '11.0': ('tel', 'piep'), '11.1': ('ort', 'einkaufszentrum', (1.1, -17), 'drei'), '11.2': ('tel', 'ton'), '11.3': ('radio', 'm-nachricht'), '11.4': ('ort', 'grossraumbuero', (0.5, -20), 'zwei'), '11.5': ('tel', 'klick'),
    '12.0': ('tel', 'ton'), '12.1': ('radio', 'm-aufruf'), '12.2': ('tel', 'piep'), '12.3': ('ort', 'ubahn', None, None), '12.4': ('tel', 'klick'), '12.5': ('ort', 'schule', (0.7, -19), 'schule'),
    '13.0': ('radio', 'm-magazin'), '13.1': ('ort', 'lobby', (0.6, -20), 'zwei'), '13.2': ('tel', 'piep'), '13.3': ('ort', 'maisfeld', None, None), '13.4': ('tel', 'klick'), '13.5': ('radio', 'm-morgen'),
    '14.0': ('ort', 'eishalle', (1.3, -16), None), '14.1': ('tel', 'ton'), '14.2': ('radio', 'm-kultur'), '14.3': ('ort', 'grossraumbuero', (0.5, -20), 'zwei'), '14.4': ('tel', 'piep'), '14.5': ('ort', 'strand', None, None),
    '15.0': ('radio', 'm-nachricht'), '15.1': ('ort', 'flugzeug', None, 'flug'), '15.2': ('tel', 'klick'), '15.3': ('radio', 'm-aufruf'), '15.4': ('tel', 'piep'), '15.5': ('ort', 'fernsehturm', (0.6, -19), 'zwei'),
    '16.0': ('dienst',), '16.1': ('tel', 'ton'), '16.2': ('ort', 'planetarium', (0.9, -18), None), '16.3': ('radio', 'm-aufruf'), '16.4': ('ort', 'puzzle', (1.0, -17), None), '16.5': ('tel', 'klick'),
    '17.0': ('ort', 'rodelhang', None, None), '17.1': ('tel', 'piep'), '17.2': ('radio', 'm-magazin'), '17.3': ('ort', 'stadtbus', None, None), '17.4': ('radio', 'm-volk'), '17.5': ('tel', 'ton'),
    '18.0': ('tel', 'klick'), '18.1': ('radio', 'm-kultur'), '18.2': ('tel', 'piep'), '18.3': ('ort', 'kaufhaus', (0.6, -18), 'drei'), '18.4': ('radio', 'm-volk'), '18.5': ('tel', 'ton'),
    '19.0': ('radio', 'm-volk'), '19.1': ('ort', 'fernzug', None, 'zug'), '19.2': ('tel', 'klick'), '19.3': ('radio', 'm-morgen'), '19.4': ('ort', 'konzertsaal', (1.3, -17), None), '19.5': ('tel', 'piep'),
    '20.0': ('radio', 'm-aufruf'), '20.1': ('ort', 'technikmuseum', (1.1, -17), 'zwei'), '20.2': ('tel', 'ton'), '20.3': ('radio', 'm-nachricht'), '20.4': ('ort', 'doppeldecker', None, None), '20.5': ('tel', 'klick'),
}
T2 = {11: 'funkhaus', 12: 'waldrand', 13: 'segelschiff', 14: 'bauernhof', 15: 'modellbahn', 16: 'windrad', 17: 'giesserei', 18: 'wassermuehle', 19: 'schanze', 20: 'hangar'}
T3 = {11: 'park', 12: 'friseur', 13: 'waschsalon', 14: 'fitness', 15: 'baeckerei', 16: 'strassenbahn', 17: 'biergarten', 18: 'garten', 19: 'haltestelle', 20: 'regionalbus'}
FAHRT = {'strassenbahn', 'regionalbus', 'stadtbus', 'ubahn', 'fernzug', 'flugzeug'}   # laufen als Schleife weiter; alles andere wird aus Stücken neu gelegt, damit nichts im Takt wiederkehrt
MUSIK = {   # Musik -> (Einsatz vorn, Einsatz des Ausklangs, Länge des Ausklangs) in Sekunden: vorn auf einem Akzent, hinten dort, wo die Musik von selbst verklingt
    'm-aufruf': (8.46, 5.70, 2.65), 'm-morgen': (8.42, 5.70, 2.62), 'm-kultur': (0.45, 9.38, 2.32), 'm-magazin': (2.60, 27.70, 2.30), 'm-volk': (12.78, 18.21, 2.85), 'm-nachricht': (0.0, 13.0, 2.60)}
PEGEL = {'t1': (25, 4), 't2': (31, 4), 't3': (22, 6)}   # (Abstand unter der Stimme, so viel lauter in den Sprechpausen)


def text1(k, s):
    """Eine Stelle aus Teil 1: k = '11.3', s = Stimme (−16 LUFS)."""
    a = T1[k]
    if a[0] == 'tel':
        v = {'piep': [sinus(1380, 0.5, -24), still(0.35)], 'ton': [sinus(1000, 0.9, -25), still(0.40)], 'klick': [klick(-25), still(0.25), sinus(850, 0.3, -25), still(0.40)]}[a[1]]
        BERICHT.append((k, 'Telefon', None, None)); return np.concatenate(v + [s, still(0.25)])
    if a[0] == 'dienst':
        BERICHT.append((k, 'Telefonansage', None, None)); return np.concatenate([sinus(425, 1.0, -27), still(0.6), klick(-28), still(0.35), s, still(0.25)])
    if a[0] == 'radio': return musik(s, a[1], 2.2, 26.5, -21, k)
    _, ort, nach, g = a; s = hall(s, *nach) if nach else s; vor = 1.8
    if g:
        T = {'drei': ((783.99, 659.26, 523.25), 0.42, 0.75), 'zwei': ((659.26, 523.25), 0.55, 0.75), 'schule': ((523.25, 659.26, 783.99, 1046.5), 0.36, 0.8), 'flug': ((587.33,), 0, 0.8), 'zug': ((587.33, 783.99), 0.40, 0.7)}[g]
        y = gong(T[0], T[1], T[2], -24); vor = 0.8 + len(y) / SR - 0.35; return davor(unter(s, ort, *PEGEL['t1'], vor, 1.0, k), y, 0.8)
    return unter(s, ort, *PEGEL['t1'], vor, 1.0, k)


def text2(n, s): return unter(s, T2[n], *PEGEL['t2'], 2.0, 2.5, f'{n}-T2')
def text3(n, s): return unter(s, T3[n], *PEGEL['t3'], 2.0, 2.0, f'{n}-T3', ein=0.4, aus=0.9)


# --- Werkzeug -----------------------------------------------------------------
def db(q): return 10 ** (q / 20)
def auf(x, ziel): return x * db(ziel - lufs(x))


def pegel(x, s=0.05):
    n = int(s * SR); m = len(x) // n; return 10 * np.log10((x[:m * n].reshape(m, n) ** 2).mean(1) + 1e-12)


def rampe(x, ein, aus):
    x = x.copy(); a, b = int(ein * SR), int(aus * SR)
    if a: x[:a] *= np.sin(np.linspace(0, np.pi / 2, a)) ** 2
    if b: x[-b:] *= np.cos(np.linspace(0, np.pi / 2, b)) ** 2
    return x


def kurve(n, *p):
    """Lautstärkekurve aus (Sekunde, dB)-Punkten."""
    return db(np.interp(np.arange(n) / SR, [q[0] for q in p], [q[1] for q in p])).astype(np.float32)


# --- Signaltöne (gerechnet) ----------------------------------------------------
def sinus(f, s, ziel):
    t = np.arange(int(s * SR)) / SR; return rampe(np.sin(2 * np.pi * f * t).astype(np.float32) * db(ziel + 3), 0.008, 0.012)


def klick(ziel=-27):
    z = np.random.default_rng(7); x = np.zeros(int(0.16 * SR), np.float32)
    for t, g in ((0.005, 1.0), (0.062, 0.55)):
        i = int(t * SR); k = int(0.03 * SR); x[i:i + k] += g * z.standard_normal(k).astype(np.float32) * np.exp(-np.arange(k) / (0.005 * SR))
    x = ff(x, 'highpass=f=290:p=2,lowpass=f=1800:p=2'); return x * db(ziel) / np.abs(x).max() * 1.4


def glocke(f, s, d):
    t = np.arange(int(s * SR)) / SR
    y = sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t / (d * q)) for r, a, q in ((1, 1, 1), (2, 0.35, 0.6), (3.01, 0.12, 0.35), (4.2, 0.05, 0.2)))
    k = int(0.004 * SR); y[:k] *= np.linspace(0, 1, k); return y.astype(np.float32)


def gong(toene, abstand, d, ziel, ende=0.9):
    n = int((abstand * (len(toene) - 1) + ende + d) * SR); y = np.zeros(n, np.float32)
    for i, f in enumerate(toene): a = int(i * abstand * SR); g = glocke(f, (n - a) / SR, d); y[a:a + len(g)] += g[:n - a]
    return auf(rampe(y, 0, 0.35), ziel)


def davor(y, signal, bei):
    z = y.copy(); i = int(bei * SR); q = signal[:len(z) - i]; z[i:i + len(q)] += q; return z


# --- Hintergrund ----------------------------------------------------------------
FERTIG = {}; ORIGINAL = {}
SCHNITT = {'baeckerei': (14.2, 15.7)}                # lautes Einzelgeräusch herausnehmen (s)
MEHR = {'baeckerei': (3.1, 7.4), 'kaufhaus': (3.7, 8.9), 'planetarium': (3.3, 7.9)}   # Gemurmel mit sich selbst versetzt überlagern, damit kein Wort zu verstehen ist


def grund(name):
    """Geräusch als nahtlose Schleife, leicht verdichtet, −30 LUFS"""
    if name not in FERTIG:
        x = ff(lies(f'klang/{name}.mp3'), 'highpass=f=90:p=2')
        if name in SCHNITT: a, b = (int(t * SR) for t in SCHNITT[name]); k = int(0.2 * SR); w = np.linspace(0, np.pi / 2, k); m = x[a - k:a] * np.cos(w) + x[b:b + k] * np.sin(w); x = np.concatenate([x[:a - k], m, x[b + k:]]).astype(np.float32)
        for t in MEHR.get(name, ()): x = x + 0.85 * np.roll(ORIGINAL.setdefault(name, x), int(t * SR))
        x = ff(auf(x, -30), 'acompressor=threshold=-37dB:ratio=3:attack=3:release=220:knee=6')
        k = int(0.15 * SR); y = x[:-k].copy(); w = np.linspace(0, np.pi / 2, k); y[:k] = y[:k] * np.sin(w) + x[-k:] * np.cos(w); FERTIG[name] = auf(y, -30)
    return FERTIG[name]


def raum(name, n, saat):
    """n Samples Hintergrund. Fahrten laufen als Schleife, Orte werden aus 6–11 s langen Stücken mit weicher Blende neu gelegt."""
    x = grund(name); L = len(x); z = np.random.default_rng(saat)
    if name in FAHRT: return np.resize(np.roll(x, -int(z.uniform(0, L))), n)
    p = pegel(x, 0.05); hart = p > np.median(p) + 13; k = int(1.0 * SR); y = np.zeros(n + 12 * SR, np.float32); q = 0; zuletzt = None; w = np.linspace(0, np.pi / 2, k)
    while q < n:
        best = None
        for _ in range(60):
            d = int(z.uniform(6, 11) * SR); a = int(z.uniform(0, L)); i = (np.arange(a, a + d, int(0.05 * SR)) % L) // int(0.05 * SR); h = hart[np.minimum(i, len(hart) - 1)]
            strafe = 3.0 * h.mean() * len(h) / 20 + 5.0 * (h[:20].any() or h[-20:].any()); fern = 0 if zuletzt is None else max(0, 1 - min((a - zuletzt) % L, (zuletzt - a) % L) / (4 * SR))
            if best is None or strafe + fern < best[0]: best = (strafe + fern, a, d)
        _, a, d = best; s = np.take(x, np.arange(a, a + d) % L).copy(); s[:k] *= np.sin(w) if q else 1; s[-k:] *= np.cos(w); y[q:q + d] += s[:len(y) - q]; q += d - k; zuletzt = a
    return y[:n]


def spricht(s, n, ab):
    """Kurve 0–1: Wird gerade gesprochen?"""
    e = pegel(s, 0.02); a = np.convolve((e > e.max() - 34).astype(float), np.ones(9), 'same') > 0; z = np.zeros(n); k = int(0.02 * SR); a = np.repeat(a.astype(float), k)
    z[ab:ab + len(a)] = a[:n - ab]; w = np.hanning(int(0.50 * SR)); return np.clip(fftconvolve(z, w / w.sum(), 'same'), 0, 1)


def deckel(b, grenze):
    """Laute Einzelgeräusche unter der Grenze halten."""
    k = int(0.02 * SR); p = pegel(b, 0.02); g = np.minimum(0, grenze[:len(p) * k:k] - p); g = np.minimum(g, np.minimum(np.roll(g, 1), np.roll(g, -1)))
    g = np.convolve(np.pad(g, 2, 'edge'), np.hanning(7)[1:-1] / np.hanning(7).sum(), 'valid'); return b * db(np.interp(np.arange(len(b)), np.arange(len(g)) * k + k / 2, g))


def melden(k, name, s, hintergrund):
    pv = pegel(s); laut = pv > np.percentile(pv, 95) - 20; pb = pegel(hintergrund)
    BERICHT.append((k, name, *(round(float(min(99, pv[laut].mean() - np.percentile(pb[laut], q))), 1) for q in (50, 97))))


def unter(s, name, abstand, senken, vor, nach, k, ein=0.35, aus=0.5):
    """Stimme mit Ort: `abstand` dB leiser, in Sprechpausen `senken` dB mehr, `vor`/`nach` Sekunden nur Ort."""
    a, n = int(vor * SR), int(vor * SR) + len(s) + int(nach * SR); sp = spricht(s, n, a); saat = sum(ord(c) * 31 ** i for i, c in enumerate(k)) % 99991; pv = pegel(s); stimme = pv[pv > np.percentile(pv, 95) - 20].mean()
    x = raum(name, n, saat); m = np.median(pegel(x)); b = x * db(stimme - abstand - m) * db(senken - senken * sp)
    b = rampe(deckel(b, stimme - (11 + 8 * sp)).astype(np.float32), ein, aus); melden(k, name, s, b[a:a + len(s)]); y = b.copy(); y[a:a + len(s)] += s; return y


def hall(s, rt, nass):
    z = np.random.default_rng(3); t = np.arange(int(rt * 1.1 * SR)) / SR; h = z.standard_normal(len(t)) * 10 ** (-3 * t / rt); h[:int(0.02 * SR)] = 0
    h = ff(h.astype(np.float32), 'highpass=f=250,lowpass=f=4200'); n = len(s) + int(0.5 * SR); w = fftconvolve(np.concatenate([s, np.zeros(int(0.5 * SR), np.float32)]), h)[:n]
    w *= db(nass) * np.sqrt((s ** 2).mean() / (w ** 2).mean()); w[:len(s)] += s; return rampe(w.astype(np.float32), 0, 0.12)


def musik(s, name, vorn, abstand, ziel, k):
    """Radio: `vorn` Sekunden Musik allein, unter dem Text `abstand` dB leiser, danach klingt sie aus."""
    o1, o2, hinten = MUSIK[name]; m = lies(f'klang/{name}.mp3'); i = lambda t: int(t * SR); a = i(vorn); n = a + len(s) + i(hinten); t = (a + len(s)) / SR
    x = np.resize(np.roll(m, -i(o1)), n).copy(); j = a + len(s) - i(0.12); h = np.resize(np.roll(m, -i(o2)), n - j); x[j:] = h   # der Wechsel liegt unter der Stimme und ist nicht zu hören
    g1 = ziel - lufs(x[:a]); g2 = ziel - lufs(h); pv = pegel(s); laut = pv > np.percentile(pv, 95) - 20; unten = pv[laut].mean() - abstand - np.percentile(pegel(x[a:a + len(s)])[laut], 85); e = n / SR   # Maßstab: die lauteren Stellen der Musik
    y = rampe(x * kurve(n, (0, g1), (vorn - 0.45, g1), (vorn + 0.10, unten), (t - 0.12, unten), (t + 0.10, g2), (e - (1.3 if name == 'm-nachricht' else 0.5), g2), (e, g2 - 40)), 0.25 if name == 'm-nachricht' else 0.02, 0.1)
    melden(k, name, s, y[a:a + len(s)]); y = y.astype(np.float32); y[a:a + len(s)] += s; return y


def text4(s):
    """Radiodiskussion: Erkennungsmusik (3,1 s allein, der Schlussakkord klingt unter der Begrüßung aus), am Ende 2,8 s Musik. Unter dem Gespräch nichts."""
    m = lies('klang/m-talk.mp3'); i = lambda t: int(t * SR); v = auf(m[i(1.02):i(6.45)], -20); v = rampe(v * kurve(len(v), (0, 0), (2.95, 0), (3.25, -5), (5.4, -14)), 0.02, 1.6)
    h = auf(np.roll(m, -i(28.12))[:i(2.82)], -20); h = rampe(h, 0.02, 0.5); a = i(3.1); e = a + len(s) + i(0.35); y = np.zeros(e + len(h), np.float32); y[:len(v)] += v; y[a:a + len(s)] += s; y[e:] += h; return y
