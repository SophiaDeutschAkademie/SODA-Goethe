"""Klang der Szenen, Goethe B2 Modelltest 8–12. Grundsatz: Hintergrund nur dort, wo ihn auch die Prüfung hat (README.md).

Alltagsgespräch: Ort rund 22 dB unter der Stimme, 1,8 s vorher. Telefon: Freizeichen, eine Seite mit Telefonklang, KEIN Raum. Durchsage und Führung: Ort rund 25 dB darunter.
Radio in Teil 1, 2 und 3: Erkennungsmusik vor und nach dem Text, unter dem Gesprochenen NICHTS. Vortrag (Teil 4): stiller Saal rund 31 dB darunter, kein Applaus.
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

# Teil 1 (0 = Beispiel): ('telefonat', Rolle am anderen Ende) · ('radio', Musik) · ('ort', Geräusch, Nachhall (s, dB) oder None, Gong oder None, (Abstand dB, in Sprechpausen lauter dB))
ALLTAG = (22, 6); ANSAGE = (25, 4)
T1 = {
    '8.0': ('telefonat', 'Mitarbeiterin'), '8.1': ('ort', 'cafe', None, None, ALLTAG), '8.2': ('radio', 'm-nachricht'), '8.3': ('ort', 'grossraumbuero', None, None, ALLTAG), '8.4': ('radio', 'm-morgen'), '8.5': ('ort', 'park', None, None, ALLTAG),
    '9.0': ('ort', 'touristinfo', None, None, ALLTAG), '9.1': ('ort', 'kueche', None, None, ALLTAG), '9.2': ('ort', 'fabrikhalle', (0.7, -21), None, ANSAGE), '9.3': ('ort', 'teekueche', None, None, ALLTAG), '9.4': ('radio', 'm-aufruf'), '9.5': ('ort', 'garten', None, None, ALLTAG),
    '10.0': ('ort', 'schuster', None, None, ALLTAG), '10.1': ('ort', 'backofen', None, None, ALLTAG), '10.2': ('ort', 'flughafen', (1.3, -17), 'flug', ANSAGE), '10.3': ('ort', 'flur', None, None, ALLTAG), '10.4': ('radio', 'm-magazin'), '10.5': ('ort', 'strassencafe', None, None, ALLTAG),
    '11.0': ('ort', 'blumenladen', None, None, ALLTAG), '11.1': ('ort', 'treppenhaus', (1.1, -18), None, ALLTAG), '11.2': ('radio', 'm-nachricht'), '11.3': ('ort', 'kaffeeecke', None, None, ALLTAG), '11.4': ('radio', 'm-volk'), '11.5': ('ort', 'haltestelle', None, None, ALLTAG),
    '12.0': ('ort', 'copyshop', None, None, ALLTAG), '12.1': ('ort', 'fernzug', None, None, ALLTAG), '12.2': ('radio', 'm-kultur'), '12.3': ('ort', 'lobby', None, None, ALLTAG), '12.4': ('radio', 'm-morgen'), '12.5': ('ort', 'wohnzimmer', None, None, ALLTAG),
}
SAAL = {8: 'hoersaal', 9: 'saal', 10: 'hoersaal', 11: 'saal', 12: 'hoersaal'}   # Teil 4
FAHRT = {'fernzug', 'copyshop', 'fabrikhalle', 'schuster'}   # laufen als Schleife weiter; alles andere wird aus Stücken neu gelegt, damit nichts im Takt wiederkehrt
MUSIK = {   # Radiotexte in Teil 1: Musik -> (Einsatz vorn, Einsatz des Ausklangs, Länge des Ausklangs) in Sekunden
    'm-aufruf': (8.46, 5.70, 2.65), 'm-morgen': (8.42, 5.70, 2.62), 'm-kultur': (0.45, 9.38, 2.32), 'm-magazin': (2.60, 27.70, 2.30), 'm-volk': (12.78, 18.21, 2.85), 'm-nachricht': (0.0, 13.0, 2.60)}
SIGNATUR = {   # Teil 2 (m) und Teil 3 (g): Sendung -> (Anfang, so lange allein, Blende unter die Begrüßung), (Anfang des Ausklangs, Länge): vorn der Beginn der Melodie, hinten ihr Schluss mit dem letzten Akkord
    'sig-8m': ((0.62, 3.4, 0.9), (4.74, 3.9)), 'sig-8g': ((0.02, 3.3, 1.3), (2.10, 4.2)), 'sig-9m': ((0.10, 3.3, 1.2), (2.10, 4.3)), 'sig-9g': ((0.02, 3.3, 1.2), (2.10, 4.2)),
    'sig-10m': ((0.42, 3.3, 1.4), (3.74, 3.9)), 'sig-10g': ((0.22, 3.2, 1.2), (5.96, 3.2)), 'sig-11m': ((0.37, 3.1, 1.0), (1.28, 3.9)), 'sig-11g': ((0.78, 3.3, 1.2), (2.13, 4.2)),
    'sig-12m': ((0.72, 3.2, 1.2), (3.74, 4.0)), 'sig-12g': ((0.55, 3.2, 1.3), (3.85, 4.0))}


def text1(k, s):
    """Eine Stelle aus Teil 1: k = '11.3', s = Stimmen (−16 LUFS)."""
    a = T1[k]
    if a[0] == 'telefonat':
        BERICHT.append((k, 'Telefon', None, None)); return np.concatenate([sinus(425, 1.0, -27), still(0.6), klick(-28), still(0.35), s, still(0.15)])
    if a[0] == 'radio': return radio(s, a[1], k)
    _, ort, nach, g, p = a; s = hall(s, *nach) if nach else s; vor = 1.8
    if g:
        T = {'flug': ((587.33,), 0, 0.8)}[g]; y = gong(T[0], T[1], T[2], -24); vor = 0.8 + len(y) / SR - 0.35; return davor(unter(s, ort, *p, vor, 1.0, k), y, 0.8)
    return unter(s, ort, *p, vor, 1.0, k, ein=0.4, aus=0.8)


def text23(n, b, s): return signatur(s, f'sig-{n}{b}', f'{n}-T{2 if b == "m" else 3}')
def text4(n, s): return unter(s, SAAL[n], 31, 4, 2.0, 2.0, f'{n}-T4', ein=0.6, aus=1.0)


def blende(x, *p): return x * kurve(len(x), *p)


def radio(s, name, k, vorn=2.3, ziel=-20):
    """Radiotext in Teil 1: kurze Musik, die mit dem ersten Satz verschwindet; danach klingt sie aus. Unter dem Text nichts."""
    o1, o2, hinten = MUSIK[name]; m = lies(f'klang/{name}.mp3'); i = lambda t: int(t * SR); a = i(vorn)
    v = np.resize(np.roll(m, -i(o1)), a + i(0.9)); v = v * db(ziel - lufs(v[:a])); v = rampe(blende(v, (0, 0), (vorn - 0.3, 0), (vorn + 0.8, -45)), 0.25 if name == 'm-nachricht' else 0.02, 0.05)
    h = np.resize(np.roll(m, -i(o2)), i(hinten)); h = h * db(ziel - lufs(h)); h = rampe(blende(h, (0, 0), (hinten - (1.3 if name == 'm-nachricht' else 0.5), 0), (hinten, -40)), 0.06, 0.05)
    e = a + len(s) + i(0.12); y = np.zeros(e + len(h), np.float32); y[:len(v)] += v.astype(np.float32); y[a:a + len(s)] += s; y[e:] += h.astype(np.float32); BERICHT.append((k, name, None, None)); return y


def signatur(s, name, k, ziel=-20):
    """Radiosendung (Teil 2 und 3): Erkennungsmelodie, Gespräch ohne Hintergrund, Schluss der Melodie."""
    (v0, allein, weg), (h0, hl) = SIGNATUR[name]; m = lies(f'klang/{name}.mp3'); i = lambda t: int(t * SR); a = i(allein)
    v = m[i(v0):i(v0 + allein + weg)].copy(); v = v * db(ziel - lufs(v[:a])); v = rampe(blende(v, (0, 0), (allein - 0.15, 0), (allein + weg, -42)), 0.015, 0.05)
    h = m[i(h0):i(h0 + hl)].copy(); h = h * db(ziel - lufs(h[:i(2.2)])); h = rampe(blende(h, (0, 0), (hl - 1.2, 0), (hl, -30)), 0.015, 0.25)
    e = a + len(s) + i(0.35); y = np.zeros(e + len(h), np.float32); y[:len(v)] += v.astype(np.float32); y[a:a + len(s)] += s; y[e:] += h.astype(np.float32); BERICHT.append((k, name, None, None)); return y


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
SCHNITT = {}                                          # lautes Einzelgeräusch herausnehmen: Name -> (von, bis) in Sekunden
MEHR = {'cafe': (3.1, 7.4), 'strassencafe': (3.7, 8.9), 'flughafen': (4.3, 9.1), 'touristinfo': (6.7,)}   # Gemurmel mit sich selbst versetzt überlagern, damit kein Wort zu verstehen ist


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
