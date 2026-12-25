"""Was hört ein Klassifizierer in den Geräuschen? python3 hoerbild.py datei.mp3 … (kostenlos, sherpa-onnx CED, AudioSet-Klassen); dazu Gleichmäßigkeit und Spitzen."""
import os, re, subprocess, sys, tempfile
import numpy as np
from hoer import SR, lies, lufs, rahmen
D = os.environ['CED_MODELL']; P = os.environ['SHERPA']; E = dict(os.environ, LD_LIBRARY_PATH=P + '/lib')
for f in sys.argv[1:]:
    x = lies(f); e, _ = rahmen(x, 50); L = {}
    for a in range(0, max(1, int(len(x) / SR) - 4), 5):
        w = tempfile.mktemp('.wav'); y = x[a * SR:(a + 10) * SR]; y = y * 10 ** ((-23 - lufs(y)[0]) / 20)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-ar', '16000', '-c:a', 'pcm_s16le', w], input=y.astype(np.float32).tobytes(), check=True)
        r = subprocess.run([P + '/bin/sherpa-onnx-offline-audio-tagging', '--ced-model=' + D + '/model.int8.onnx', '--labels=' + D + '/class_labels_indices.csv', '--top-k=12', w], capture_output=True, text=True, env=E); os.remove(w)
        for n, p in re.findall(r'AudioEvent\(name="(.*?)", index=\d+, prob=([\d.e-]+)\)', r.stdout + r.stderr): L.setdefault(n, []).append(float(p))
    t = sorted(((max(v), n) for n, v in L.items()), reverse=True)[:9]; i, s, lra = lufs(x)
    print(f"{os.path.basename(f)[:-4]:17s} {len(x) / SR:4.1f}s {i:6.1f} LUFS Spitze {s:5.1f} LRA {lra:4.1f} P5/50/99 {np.percentile(e, 5):.0f}/{np.percentile(e, 50):.0f}/{np.percentile(e, 99):.0f} | " + ', '.join(f'{n} {p:.2f}' for p, n in t), flush=True)
