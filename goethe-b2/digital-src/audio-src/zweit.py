"""Zweiter Erkenner (Whisper turbo) für fragliche Stellen: python3 zweit.py Datei von bis [Datei von bis …]"""
import os, re, subprocess, sys, tempfile
import numpy as np
from hoer import *
W = os.environ['WHISPER']; P = os.environ['SHERPA']; A = sys.argv[1:]
for k in range(0, len(A), 3):
    f, a, b = A[k], float(A[k + 1]), float(A[k + 2]); x = lies(f)[int(max(0, a) * SR):int(b * SR)]; w = tempfile.mktemp('.wav')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-ar', '16000', '-c:a', 'pcm_s16le', w], input=np.concatenate([still(0.3), x, still(0.5)]).astype(np.float32).tobytes(), check=True)
    r = subprocess.run([P + '/bin/sherpa-onnx-offline', f'--whisper-encoder={W}/turbo-encoder.int8.onnx', f'--whisper-decoder={W}/turbo-decoder.int8.onnx', f'--tokens={W}/turbo-tokens.txt', '--whisper-language=de', '--num-threads=2', w], capture_output=True, text=True, env=dict(os.environ, LD_LIBRARY_PATH=P + '/lib')); os.remove(w)
    m = re.search(r'"text": "(.*?)", "', r.stdout + r.stderr); print(f'{os.path.basename(f)} {a}–{b}:', m[1] if m else (r.stdout + r.stderr)[-300:], flush=True)
