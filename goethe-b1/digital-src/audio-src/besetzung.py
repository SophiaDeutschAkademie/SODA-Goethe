"""Besetzung Goethe B1 Modelltest 11–20: Rolle -> Anfang der Stimmen-ID (b = Beispiel, t1–t5 = Teil 1, m = Teil 2, g = Teil 3, d = Teil 4). python3 besetzung.py druckt die Liste."""
import json, os
B = {
 11: dict(b='HKUbF', t1='VGceP', t2='ntwcx', t3='Utm9R', t4='vQqQs', t5='eXhTU', m='xlbJQ', g=dict(Fenja='b07hJ', Mirko='lDqWF'), d=dict(Moderatorin='iFSsE', Köster='1y5e5', Vetter='oNs4C')),
 12: dict(b='S87WJ', t1='MLFHn', t2='otF9r', t3='xyE08', t4='sgKau', t5='Lpl4m', m='durao', g=dict(Lüttke='lzvBS', Kellermann='GtvrB'), d=dict(Moderator='kkJxC', Schlüter='yMouM', Pohlmann='PMCdl')),
 13: dict(b='Vjajq', t1='3Ftjj', t2='Eg3QT', t3='WuYt6', t4='zKHQd', t5='iQ5dS', m='orCAa', g=dict(Shirin='KXxZd', Linus='raYPS'), d=dict(Moderatorin='pMrwp', Ferrari='xZlk9', Eichhorn='HvPMq')),
 14: dict(b='7bAxG', t1='JudZU', t2='NX39C', t3='v3V1d', t4='wBDOt', t5='Gt7Os', m='HzBCR', g=dict(Inken='nGISS', Farid='JuAR5'), d=dict(Moderator='muSxG', Oberndorfer='N8RXo', Hillebrand='YXKdP')),
 15: dict(b='kaGxV', t1='Seca2', t2='DsJ25', t3='5qxnh', t4='Zgahl', t5='A2eYG', m='8wPhf', g=dict(Albayrak='FOfJ2', Lohmann='ekJ0d'), d=dict(Moderatorin='4iNvK', Haverland='4Xg9A', Teichmann='eJIdI')),
 16: dict(b='XtxuR', t1='kUaDU', t2='MJ0Rn', t3='Kd0rB', t4='QT6va', t5='43H9T', m='MGG5I', g=dict(Karoline='Juhf0', Marcel='QisNs'), d=dict(Moderator='fzqS9', Hauser='iJoeY', Klose='YyYOp')),
 17: dict(b='Nbcmf', t1='ssAtx', t2='lXDrV', t3='17SwS', t4='vGWWh', t5='E9pkz', m='hBOVj', g=dict(Amelie='XFigb', Hanno='1J0wW'), d=dict(Moderatorin='YYDsZ', Schlegel='6BJSw', Trautmann='rE9Do')),
 18: dict(b='Z380O', t1='t4AkG', t2='p2Wol', t3='PmkWu', t4='AMJfL', t5='NSf24', m='8HePn', g={'Frau Tessmer': 'nztoa', 'Herr Pape': 'VjWOq'}, d=dict(Moderator='f64Oy', Scheffler='SiMvl', Kilic='nOHzO')),
 19: dict(b='x5q1B', t1='x9tGb', t2='fbsj1', t3='OO0WT', t4='Fghah', t5='Lx8FL', m='QDucp', g=dict(Margot='f46eM', Elmar='1KGG4'), d=dict(Moderatorin='NkMe1', Westphal='BswSp', Buschmann='rJIgI')),
 20: dict(b='uhAMu', t1='kMdYH', t2='60AkI', t3='X3Gmk', t4='PhufI', t5='fBs1t', m='E13qN', g={'Frau Althaus': 'CUIt6', 'Herr Schmitz': 'oBxDy'}, d=dict(Moderator='mkTT6', Göbel='M39iq', Harder='bId7l'))}
V = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "stimmen.json"), encoding="utf-8"))   # Nummer -> Name der benutzten Stimmen


def voll(p):
    c = [i for i in V if i.startswith(p)]; assert len(c) == 1, (p, c); return c[0]


def rollen(n):
    for k, v in B[n].items():
        if isinstance(v, dict): yield from ((k, w, voll(x)) for w, x in v.items())
        else: yield k, '', voll(v)


if __name__ == '__main__':
    alle = [i for n in B for _, _, i in rollen(n)]; print(len(alle), 'Rollen,', len(set(alle)), 'Stimmen')
    for n in B: print(n, ' · '.join(f"{k}{' ' + w if w else ''}: {V[i]}" for k, w, i in rollen(n)))
