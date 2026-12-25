"""Pegelbild einer fertigen MP3: python3 bild.py N.T aus.png — blau: Pegel je 50 ms, graue Flächen: Stimme, senkrecht: Bausteine"""
import json, sys
import numpy as np
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from hoer import *
a, aus = sys.argv[1:3]; N, t = a.split('.'); x = lies(f'fertig/Goethe B2 Modelltest {a}.mp3'); Z = json.load(open(f'fertig/zeiten{N}.json'))[t]; e, _ = rahmen(x, 50); T = np.arange(len(e)) * 0.05
R = max(1, int(np.ceil(T[-1] / 110))); fig, A = plt.subplots(R, 1, figsize=(17, 2.1 * R), squeeze=False)
for r in range(R):
    ax = A[r][0]; m = (T >= r * 110) & (T < (r + 1) * 110); ax.plot(T[m], np.maximum(e[m], -90), lw=0.7, color='#1b3f73'); ax.set_xlim(r * 110, (r + 1) * 110); ax.set_ylim(-90, 0); ax.grid(alpha=0.25)
    for nm, u, v, S in Z:
        for i, p, q in S:
            if q > r * 110 and p < (r + 1) * 110: ax.axvspan(p, q, color='#999999', alpha=0.16, lw=0)
        if nm != 'st' and r * 110 <= u < (r + 1) * 110: ax.axvline(u, color='#c0392b', lw=0.6); ax.text(u + 0.2, -8, nm, fontsize=7, color='#c0392b')
fig.tight_layout(); fig.savefig(aus, dpi=70)
