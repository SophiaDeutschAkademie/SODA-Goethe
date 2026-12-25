"""Sprechtext und Besetzung: python3 segmente.py  ->  segmente.json (eine Zeile je Aufnahme). Schon vorhandene Nummern (gen, satz) bleiben."""
import json, os, re
import hoer
from besetzung import B, V, rollen
APP = os.environ.get('SODA_GOETHE_B1', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))   # Ordner digital-src mit data/ und in-arbeit/
CLARK = 'TUKJhQmz3RPYBNAgC5A1'; w = hoer.wort; ZU = {}


def quelle(n):
    p = [os.path.join(APP, o, f'mt{n}.json') for o in ('data', 'in-arbeit')]; return json.load(open(next(q for q in p if os.path.exists(q)), encoding='utf-8'))['hoertexte']


def jahr(j):
    return w(j // 100) + 'hundert' + (w(j % 100) if j % 100 else '') if j < 2000 else 'zweitausend' + (w(j - 2000) if j > 2000 else '')


def ordinal(n):
    return {1: 'ersten', 3: 'dritten', 7: 'siebten', 8: 'achten'}.get(n) or w(n) + ('ten' if n < 20 else 'sten')


def sprech(t):
    """Zahlen ausschreiben (so liest jede Stimme sie gleich)"""
    t = re.sub(r'(\d{1,2})\. (Januar|Februar|März|April|Mai|Juni|Juli|August|September|Oktober|November|Dezember)', lambda m: ordinal(int(m[1])) + ' ' + m[2], t)
    t = re.sub(r'(\d{1,2})\.(\d\d) Uhr', lambda m: f'{w(int(m[1]))} Uhr {w(int(m[2]))}', t)
    t = re.sub(r'(\d{3})[  ]000', lambda m: w(int(m[1])) + 'tausend', t)
    t = re.sub(r'\b(1[5-9]\d\d|20\d\d)\b', lambda m: jahr(int(m[1])), t)
    t = re.sub(r'\b\d{1,3}\b', lambda m: w(int(m[0])), t)
    t = t.replace(' ', ' ').replace('’', "'").strip(); assert not re.search(r'\d', t), t; return re.sub(r'\s+', ' ', t)


def bau():
    A = hoer.segmente(); S = {}; szenen = {}
    def neu(i, v, t, wer=''):
        S[i] = dict(id=i, stimme=V[v], v=v, t=t, **({'wer': wer} if wer else {})); a = A.get(i)
        if a and a['t'] == t and a['v'] == v: S[i].update({k: a[k] for k in ('gen', 'cr') if k in a})
    for n in range(11, 21):
        h = quelle(n); R = {}
        for k, wer, v in rollen(n): R[k, wer] = v
        T = [h['t1']['example']] + h['t1']['texts']; assert len(T) == 6
        for k, x in zip(('b', 't1', 't2', 't3', 't4', 't5'), T): neu(f'{n}{k}', R[k, ''], '[slowly] ' + sprech(x['text'])); szenen.setdefault(sprech(x['scene']), []).append(f'{n}{k}')
        P = [sprech(p) for p in re.split(r'\n+', h['t2']['text']) if p.strip()]; neu(f'{n}m', R['m', ''], '\n\n'.join('[slowly] ' + p for p in P)); S[f'{n}m']['teile'] = [f'{n}m{j}' for j in range(1, len(P) + 1)]
        szenen[sprech(h['t2']['scene'])] = [f'{n}m']
        for k, q in (('g', 't3'), ('d', 't4')):
            szenen[sprech(h[q]['scene'])] = [f'{n}{k}']; Z = {}
            for j, u in enumerate(h[q]['turns'], 1): Z.setdefault(u['who'], []).append((f'{n}{k}{j:02d}', sprech(u['text'])))
            assert set(Z) == {wer for (kk, wer) in R if kk == k}, (n, k, Z.keys())
            for wer, L in Z.items():   # alle Zeilen eines Sprechers in einer Aufnahme, dazwischen eine Pause
                i = f'{n}{k}_' + wer.split()[-1]; neu(i, R[k, wer], '\n\n[pause] '.join(t for _, t in L), wer); S[i]['teile'] = [x for x, _ in L]
    I = quelle(11)
    def gruppe(i, L): neu(i, CLARK, '\n\n[pause] '.join(t for _, t in L), 'Ansage'); S[i]['teile'] = [k for k, _ in L]
    F = ([(f'a{i}', f'Hören, Teil {w(i)}. ' + sprech(I[k]['instruction'])) for i, k in enumerate(('t1', 't2', 't3', 't4'), 1)]
         + [(f'n{i}', f'Text {w(i)}. Lesen Sie jetzt die Aufgaben {w(2 * i - 1)} und {w(2 * i)}. Dazu haben Sie zehn Sekunden Zeit.') for i in range(1, 6)]
         + [('wT', 'Sie hören jetzt den Text noch einmal.'), ('wD', 'Sie hören die Diskussion jetzt noch einmal.')] + [(f'e{i}', f'Ende von Teil {w(i)}.') for i in range(1, 5)] + [('eH', 'Ende des Moduls Hören.')])
    Z = [(f's{j:02d}', t) for j, t in enumerate(szenen, 1)]; ZU.update({f's{j:02d}': wo for j, wo in enumerate(szenen.values(), 1)})
    kurz = [z for z in Z if len(z[1]) < 60]; lang = [z for z in Z if len(z[1]) >= 60]; m = len(lang) // 2 + 1
    gruppe('A1', F + kurz); gruppe('A2', lang[:m]); gruppe('A3', lang[m:])
    hoer.sichern(S); json.dump(ZU, open('szenen.json', 'w')); return S


if __name__ == '__main__':
    S = bau(); z = lambda f: sum(len(s['t']) for s in S.values() if f(s)); print(len(S), 'Aufnahmen,', z(lambda s: 1), 'Zeichen; offen', z(lambda s: 'gen' not in s), '; Clark', sum(s['v'] == CLARK for s in S.values()), 'Zeilen', z(lambda s: s['v'] == CLARK), 'Zeichen')
