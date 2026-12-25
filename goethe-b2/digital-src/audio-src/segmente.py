"""Sprechtext und Besetzung Goethe B2: python3 segmente.py  ->  segmente.json (eine Zeile je Aufnahme), offen/<Kennung>.txt. Schon vorhandene Nummern (gen, node) bleiben."""
import hashlib, json, os, re
import hoer
from besetzung import ANSAGE, B, V, rollen, voll
APP = os.environ.get('SODA_GOETHE_B2', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))   # Ordner digital-src mit data/ und in-arbeit/
w = hoer.wort
# Spielanweisungen für Eleven v4 (vor der Zeile): (Test, Abschnitt, Zeile) -> Text. Sparsam, nur wo die Situation es verlangt.
TON = {
 (8, 'p3', 2): '[annoyed]', (8, 'p3', 4): '[calmly]',
 (9, 'p2', 1): '[cheerfully]', (9, 'p3', 1): '[annoyed]', (9, 'p3', 3): '[calmly]', (9, 'p3', 6): '[amused]',
 (10, 'p1', 1): '[worried]', (10, 'p1', 2): '[startled]', (10, 'p1', 4): '[calmly]', (10, 'p1', 6): '[amused]', (10, 'p2', 1): '[slowly]',
 (10, 'p3', 1): '[raspy]', (10, 'p3', 3): '[raspy]', (10, 'p3', 5): '[raspy]',
 (11, 'p1', 1): '[annoyed]', (11, 'p1', 2): '[apologetic]', (11, 'p1', 5): '[calmly]',
 (11, 'p3', 1): '[curious]', (11, 'p3', 2): '[amused]', (11, 'p3', 3): '[shocked]', (11, 'p3', 5): '[embarrassed]',
 (12, 'b', 1): '[stressed]', (12, 'b', 3): '[desperate]', (12, 'b', 5): '[relieved]',
 (12, 'p1', 2): '[surprised]', (12, 'p1', 4): '[calmly]', (12, 'p1', 6): '[shocked]', (12, 'p2', 1): '[warmly]', (12, 'p3', 1): '[cheerfully]', (12, 'p3', 5): '[calmly]', (12, 'p5', 2): '[amused]'}
ALS_WORT = {'2004': 'zweitausendvier'}


def quelle(n):
    p = [os.path.join(APP, o, f'mt{n}.json') for o in ('data', 'in-arbeit')]; return json.load(open(next(q for q in p if os.path.exists(q)), encoding='utf-8'))['hoertexte']


def sprech(t):
    """Zahlen ausschreiben (so liest jede Stimme sie gleich)"""
    for a, b in ALS_WORT.items(): t = t.replace(a, b)
    t = re.sub(r'\b\d{1,3}\b', lambda m: w(int(m[0])), t); t = t.replace('\u00a0', ' ').replace('\u202f', ' ').replace('’', "'").strip()
    assert not re.search(r'\d', t), t; return re.sub(r'\s+', ' ', t)


def abschnitte(h):
    """(Abschnitt, [(Rolle, Text)])"""
    yield 'b', [(z['who'], z['text']) for z in h['t1']['example']['turns']]
    for j, x in enumerate(h['t1']['texts'], 1): yield f'p{j}', [(z['who'], z['text']) for z in x['turns']]
    yield 'm', [(z['who'], z['text']) for z in h['t2']['turns']]
    yield 'g', [(z['who'], z['text']) for z in h['t3']['turns']]
    yield 'v', [('', p) for p in h['t4']['paragraphs']]


def bau():
    A = hoer.segmente(); S = {}
    def neu(i, v, t, wer, teile):
        S[i] = dict(id=i, stimme=V[v], v=v, wer=wer, teile=teile, t=t); a = A.get(i)
        if a and a['t'] == t and a['v'] == v: S[i].update({k: a[k] for k in ('node', 'gen', 'cr') if k in a})
    for n in B:
        R = {(k, wer): v for k, wer, v in rollen(n)}; h = quelle(n)
        for k, Z in abschnitte(h):
            P = {}
            for j, (wer, t) in enumerate(Z, 1): P.setdefault(wer, []).append((f'{n}{k}_{j:02d}', (TON.get((n, k, j), '') + ' ' + sprech(t)).strip()))
            assert set(P) == {wer for (kk, wer) in R if kk == k}, (n, k, set(P))
            for wer, L in P.items(): neu(f'{n}{k}' + (f'-{wer}' if wer else ''), R[k, wer], '\n\n[pause] '.join(t for _, t in L), wer, [i for i, _ in L])
    # Ansagen: eine Stimme, feste Sätze nur einmal; die wechselnden Themen stehen einzeln
    H = {n: quelle(n) for n in B}; I = H[8]; sp = lambda s: sprech(s)
    def zerlege(s, mitte): i = s.index(mitte); return s[:i].strip(), s[i:].strip()
    F = [('a0', 'Goethe-Zertifikat B zwei. Modul Hören. Das Modul Hören hat vier Teile. Lesen Sie jeweils zuerst die Aufgaben und hören Sie dann den Text dazu.'), ('a1', 'Hören, Teil eins. ' + sp(I['t1']['instruction'])), ('b', 'Beispiel.')]
    F += [(f'n{i}', f'Text {w(i)}. Lesen Sie jetzt die Aufgaben {w(2 * i - 1)} und {w(2 * i)}. Dazu haben Sie fünfzehn Sekunden Zeit.') for i in range(1, 6)]
    rest = set(); bereich = {}
    for n in B: k, r = zerlege(H[n]['t2']['instruction'], 'Sie hören den Text'); rest.add(r); bereich.setdefault(k, []).append(n)
    assert len(rest) == 1; F += [('a2-' + ('kultur' if 'Kultur' in k else 'wissenschaft'), 'Hören, Teil zwei. ' + sp(k)) for k in bereich] + [('a2', sp(rest.pop()))]
    for t, i, nr in (('t3', 'a3', 'drei'), ('t4', 'a4', 'vier')):
        anf = set(); rest = set(); mit = {}
        for n in B: k, r = zerlege(H[n][t]['instruction'], 'Sie hören den Text'); a, m = k.split('. ', 1); a += '.'; anf.add(a); rest.add(r); mit[n] = m
        assert len(anf) == len(rest) == 1; F += [(i + 'x', f'Hören, Teil {nr}. ' + sp(anf.pop()))] + [(f'{i}-{n}', sp(m)) for n, m in mit.items()] + [(i, sp(rest.pop()))]
    F += [('w', 'Sie hören den Text noch einmal.')] + [(f'e{i}', f'Ende von Teil {w(i)}.') for i in (1, 2, 3)] + [('e4', 'Ende des Moduls Hören. Sie haben jetzt fünf Minuten Zeit, Ihre Lösungen auf den Antwortbogen zu übertragen.')]
    neu('A', voll(ANSAGE), '\n\n[pause] '.join(t for _, t in F), 'Ansage', [k for k, _ in F]); hoer.sichern(S); return S


if __name__ == '__main__':
    S = bau(); z = lambda f: sum(len(s['t']) for s in S.values() if f(s)); print(len(S), 'Aufnahmen,', z(lambda s: 1), 'Zeichen; offen', z(lambda s: 'gen' not in s))
    os.makedirs('offen', exist_ok=True)
    for s in S.values():
        f = os.path.abspath(f"offen/{s['id']}.txt"); open(f, 'w', encoding='utf-8').write(s['t'])
    for n in B: print(n, z(lambda s: re.match(rf'{n}[bpmgv]', s['id'])), 'Zeichen;', ' '.join(f"{s['id'][len(str(n)):]}:{len(s['t'])}" for s in S.values() if re.match(rf'{n}[bpmgv]', s['id'])))
    print('A', len(S['A']['t']))
