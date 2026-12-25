"""Stimmabdruck der fertigen Aufnahmen: python3 abdruck.py -> abdruck.json; nennt Paare, die einander zu ähnlich sind (gleiche Person ab rund 0,8)"""
import itertools, json, os, subprocess, tempfile
import numpy as np
S = {s['id']: s for s in json.load(open('segmente.json', encoding='utf-8'))}; F = 'abdruck.json'; Q = json.load(open(F)) if os.path.exists(F) else {}
K = [k for k, s in S.items() if s.get('gen') and Q.get(k, {}).get('gen') != s['gen']]
if K:
    D = tempfile.mkdtemp(); W = []
    for k in K: w = f'{D}/{len(W)}.wav'; subprocess.run(['ffmpeg', '-v', 'error', '-y', '-t', '30', '-i', f'roh/{k}.mp3', '-ac', '1', '-ar', '16000', '-c:a', 'pcm_s16le', w], check=True); W.append(w)
    r = subprocess.run([os.environ['STIMMAB'], os.environ['STIMMAB_MODELL']], input='\n'.join(W) + '\n', capture_output=True, text=True).stdout.strip().split('\n'); L = [z for z in r if len(z) > 200]; assert len(L) == len(K), (len(L), len(K))
    for k, z in zip(K, L): v = np.array([float(q) for q in z.split()]); Q[k] = dict(gen=S[k]['gen'], ab=[round(float(q), 4) for q in v / np.linalg.norm(v)])
    json.dump(Q, open(F, 'w'))
if __name__ == '__main__':
    E = {k: np.array(Q[k]['ab']) for k in Q if k in S and S[k].get('gen') == Q[k]['gen']}; satz = lambda k: ''.join(c for c in k[:2] if c.isdigit())
    P = sorted(((float(E[a] @ E[b]), a, b) for a, b in itertools.combinations(E, 2)), reverse=True)
    print('im selben Test:', ' · '.join(f'{a}/{b} {c:.2f}' for c, a, b in P if satz(a) == satz(b) and c > 0.5) or 'keine über 0,5')
    print('in verschiedenen Tests:', ' · '.join(f'{a}/{b} {c:.2f}' for c, a, b in P if satz(a) != satz(b) and c > 0.62) or 'keine über 0,62')
