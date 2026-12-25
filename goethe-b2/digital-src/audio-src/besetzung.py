"""Besetzung Goethe B2 Modelltest 8–12: Rolle -> Anfang der Stimmen-ID (b = Beispiel, p1–p5 = Teil 1, m = Teil 2, g = Teil 3, v = Teil 4). python3 besetzung.py druckt die Liste."""
import json, os
ANSAGE = 'Upw4r'
B = {
 8: dict(b=dict(Mitarbeiterin='yVKAT', Mieter='YODng'), p1=dict(Frau='uvysW', Mann='YblQp'), p2=dict(Sprecher='x4B5E'), p3=dict(Kollege='n6JEK', Kollegin='fICbq'), p4=dict(Reporter='PgDR8', Schornsteinfegerin='vWgap'), p5=dict(Freundin='Ah5Uj', Frau='mekn7'),
         m=dict(Moderatorin='mlDV1', Engel='ouunb'), g=dict(Moderator='20pE1', Dietrich='v3sSe', Sommer='tSIlV'), v={'': 'f6ogv'}),
 9: dict(b=dict(Mitarbeiterin='VFopA', Besucher='9aLXb'), p1=dict(Tochter='HRISh', Vater='3LE5x'), p2=dict(Mitarbeiterin='5xS9a'), p3=dict(Kollegin='Igbv4', Kollege='JYzsF'), p4=dict(Reporterin='K7vKT', Bachmann='Cx9eG'), p5=dict(Freundin='fMyxh', Mann='29P4o'),
         m=dict(Moderator='IWm8D', Siebert='9fvtG'), g=dict(Moderatorin='mjTSj', Franke='3BJlz', Seidler='YhTSs'), v={'': '40ZpH'}),
 10: dict(b=dict(Kundin='PqkRN', Schuhmacher='RnVAN'), p1=dict(Mann='TpRMT', Frau='0Xi1h'), p2=dict(Mitarbeiterin='ZoxS7'), p3=dict(Kollegin='9VojQ', Kollege='tXWpK'), p4=dict(Reporterin='R24r0', Martens='kHfXY'), p5=dict(Freundin='KbSC2', Frau='Z0sfi'),
         m=dict(Moderatorin='rPIkB', Gerlach='BzlFz'), g=dict(Moderator='Q56cb', Behnke='5bVYv', Böhm='b1vU7'), v={'': 'UO10c'}),
 11: dict(b=dict(Kunde='gGjaV', Verkäuferin='1iF3v'), p1=dict(Frau='NXPjm', Mann='sTlMS'), p2=dict(Sprecherin='5Aahq'), p3=dict(Kollegin='ghgFy', Kollege='5T74v'), p4=dict(Reporter='H1RPi', Vogel='1kRkk'), p5=dict(Freund='9Hyzf', Frau='9iYBW'),
         m=dict(Moderatorin='Wh9Xz', Krause='yamcv'), g=dict(Moderator='l1Mmk', Wenzel='loz8r', Scholz='VJlm6'), v={'': 'AqNmr'}),
 12: dict(b=dict(Kundin='eHUtR', Mitarbeiter='7ts9j'), p1=dict(Frau='jcAyf', Mann='FTNCa'), p2=dict(Sprecherin='zZ83y'), p3=dict(Kollege='4VtCf', Kollegin='TBZbb'), p4=dict(Reporterin='8TNOR', Wiegand='mn2ZD'), p5=dict(Freundin='lMjHg', Mann='Fu1ia'),
         m=dict(Moderator='SuLaV', Bergmann='AaU60'), g=dict(Moderatorin='nIIiK', Stadler='07icR', Hauser='AOQIL'), v={'': 'jhIIB'})}
HIER = os.path.dirname(os.path.abspath(__file__))
V = json.load(open(os.path.join(HIER, 'stimmen.json'), encoding='utf-8')) if os.path.exists(os.path.join(HIER, 'stimmen.json')) else {}   # Nummer -> Name der benutzten Stimmen


def voll(p):
    c = [i for i in V if i.startswith(p)]; assert len(c) == 1, (p, c); return c[0]


def rollen(n):
    """(Abschnitt, Rolle, Stimme)"""
    for k, d in B[n].items():
        for wer, x in d.items(): yield k, wer, voll(x)


if __name__ == '__main__':
    alle = [i for n in B for _, _, i in rollen(n)] + [voll(ANSAGE)]; print(len(alle), 'Rollen,', len(set(alle)), 'Stimmen')
    for n in B: print(n, ' · '.join(f"{k}{' ' + w if w else ''}: {V[i]}" for k, w, i in rollen(n)))
