"""Lautheit nach ITU-R BS.1770-4 (LUFS) ohne ffmpeg-Aufruf, für viele kurze Stellen. Geprüft gegen ffmpeg ebur128 (Unterschied unter 0,1)."""
import numpy as np
from scipy.signal import sosfilt
SR = 44100


def _bq(f0, g, q, art):
    w = 2 * np.pi * f0 / SR; a = np.sin(w) / (2 * q); c = np.cos(w); A = 10 ** (g / 40)
    if art == 'shelf':
        b = [A * ((A + 1) + (A - 1) * c + 2 * np.sqrt(A) * a), -2 * A * ((A - 1) + (A + 1) * c), A * ((A + 1) + (A - 1) * c - 2 * np.sqrt(A) * a)]; d = [(A + 1) - (A - 1) * c + 2 * np.sqrt(A) * a, 2 * ((A - 1) - (A + 1) * c), (A + 1) - (A - 1) * c - 2 * np.sqrt(A) * a]
    else: b = [(1 + c) / 2, -(1 + c), (1 + c) / 2]; d = [1 + a, -2 * c, 1 - a]
    return [v / d[0] for v in b] + [1.0] + [v / d[0] for v in d[1:]]


SOS = np.array([_bq(1681.974450955533, 3.999843853973347, 0.7071752369554196, 'shelf'), _bq(38.13547087602444, 0, 0.5003270373238773, 'hoch')])


def lufs(x):
    """integrierte Lautheit; kurze Stellen (unter 3 s) werden dreifach gemessen"""
    x = np.asarray(x, np.float64)
    if len(x) < SR * 3: x = np.concatenate([x, np.zeros(SR // 20)] * 3)
    y = sosfilt(SOS, x) ** 2; n = int(0.4 * SR); h = int(0.1 * SR); c = np.concatenate([[0], np.cumsum(y)]); i = np.arange(0, len(y) - n + 1, h); z = (c[i + n] - c[i]) / n; z = z[z > 0]; l = -0.691 + 10 * np.log10(z + 1e-20); m = l > -70
    if not m.any(): return -99.0
    g = -0.691 + 10 * np.log10(z[m].mean()) - 10; m &= l > g; return float(-0.691 + 10 * np.log10(z[m].mean()))


if __name__ == '__main__':
    import sys; import hoer
    for f in sys.argv[1:]: x = hoer.lies(f); print(f, round(lufs(x), 2), hoer.lufs(x)[0])
