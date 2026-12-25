#!/usr/bin/env python3
"""음원이 준비된 Modelltest를 엽니다.

python3 digital-src/open-test.py 11 12     # 앱 폴더(goethe-b1/)에서. 음원 길이가 audio.json에 있거나 음원 저장소가 옆에 있어야 합니다

하는 일: PDF를 앱 폴더로, mtN.json을 data/로 옮기고(git mv), index.html에서 두 목록의 「작업 중」 줄을 링크로 바꾸고,
#mN · #dN 페이지를 10회와 같은 형식으로 넣고, 번호 범위와 표지를 고칩니다. 이미 연 회차는 페이지를 새로 씁니다(길이가 바뀌었을 때).
해설 페이지와 말하기 실전 연습이 없는 회차에는 그 줄을 넣지 않습니다. 그다음 순서는 in-arbeit/README.md에 있습니다.
"""
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
APP = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import audiolib  # noqa: E402

MUSTER = 10   # 페이지 형식의 본이 되는 회차
# 회차: Lesen 1 글 종류, Lesen 3 주제, Lesen 4 질문, Lesen 5 제목 · 종류, Hören 2 · 3 제목, Schreiben 1 · 3, Sprechen 1, Sprechen 2의 두 주제
# (Lesen 1 · 2의 제목, Hören 4의 질문, Schreiben 2의 주제는 mtN.json에서 읽습니다)
SEITEN = {
    11: dict(l1="E-Mail", l3="Kaufen, verkaufen, ausleihen", l4="Putzdienst an Schulen?", l5="Hallenregeln · Trampolinhalle Sprungkraft", l5a="Benutzungsordnung", h2="Führung durch einen Radiosender",
             h3="Fenja und Mirko im Park", s1="zum ersten Mal in der Oper", s3="an Herrn Steffen: verpasste Besprechung", m1="Einen Spieleabend organisieren", m2="In einer Wohngemeinschaft leben? / Jeden Tag frühstücken?"),
    12: dict(l1="Blog", l3="Gesundheit", l4="Energydrinks erst ab 18?", l5="Blumen zum Selbstpflücken · Gärtnerei Landwehr", l5a="Hinweise", h2="Besuch in einem alten Bergwerk",
             h3="Frau Lüttke und Herr Kellermann beim Friseur", s1="Praktikum im Ausland", s3="an Frau Eberhardt: fehlendes Dokument", m1="Ein Kochbuch für den Kurs machen", m2="Für den Beruf umziehen? / Ein Instrument lernen?"),
    13: dict(l1="Blog", l3="Haus, Wohnung und Garten", l4="Alkoholverbot in Zügen?", l5="Nutzungsordnung · Fahrradparkhaus am Hauptbahnhof", l5a="Benutzungsordnung", h2="Tagesausflug auf dem Segelschiff",
             h3="Shirin und Linus im Waschsalon", s1="Treffen mit einer früheren Mitschülerin", s3="an Frau Thoma: Absage", m1="Den Kursraum verschönern", m2="Urlaub: Zelt oder Hotel? / In der Wohnung die Schuhe ausziehen?"),
    14: dict(l1="Blog", l3="Kleidung und Aussehen", l4="Lebkuchen schon im September?", l5="Nutzungsregeln · „Unser Mühlenviertel“", l5a="Benutzungsordnung", h2="Besuch auf dem Straußenhof",
             h3="Inken und Farid im Fitnessstudio", s1="der verpasste letzte Zug", s3="an Frau Lindgren: geöffnetes Paket", m1="Einen Auftritt beim Straßenfest planen",
             m2="Im Restaurant getrennt bezahlen? / Mit Kollegen auch privat befreundet sein?"),
    15: dict(l1="Reisetagebuch", l3="Angebote für Firmen", l4="Handtücher am Hotelpool?", l5="Nutzungsordnung · Gemeinschaftsraum Westerweg 8", l5a="Benutzungsordnung", h2="In der größten Modelleisenbahn der Region",
             h3="Frau Albayrak und Herr Lohmann in der Bäckerei", s1="Kochwettbewerb im Stadtteil", s3="an Frau Pfister: falsche Empfängerin", m1="Ein Wochenende im Ferienhaus vorbereiten",
             m2="Einmal pro Woche oder jeden Tag einkaufen? / Immer in derselben Firma arbeiten?"),
    16: dict(l1="E-Mail", l3="Am späten Abend und in der Nacht", l4="Keine Luftballons mehr am Himmel?", l5="Hinweise für unsere Gäste · Autokino am Alten Flugplatz", l5a="Hinweise", h2="Besichtigung eines Windrads",
             h3="Karoline und Marcel in der Straßenbahn", s1="Auto verkauft", s3="an Frau Kirchner: Zimmerschlüssel", m1="Ein Video über die Stadt drehen",
             m2="Früh aufstehen oder lange schlafen? / Sollen Kinder mit zwei Sprachen aufwachsen?"),
    17: dict(l1="Blog", l3="Ein besonderes Geschenk", l4="Motorradverbot an Sonntagen?", l5="Nutzungsregeln · Skatepark Nordstadt", l5a="Benutzungsordnung", h2="In der Glockengießerei",
             h3="Amelie und Hanno im Biergarten", s1="jeden Morgen zu Fuß zur Arbeit", s3="an Frau Köhler: vergessene Miete", m1="Eine Fotoausstellung organisieren", m2="Am Wochenende nur ausruhen? / Noch Briefe mit der Hand schreiben?"),
    18: dict(l1="Hauszeitung", l3="Vergangenheit und Geschichte", l4="Legale Wände für Graffiti?", l5="Sicherheitsregeln · Kartbahn Linkskurve", l5a="Benutzungsordnung", h2="In der alten Papiermühle",
             h3="Frau Tessmer und Herr Pape am Gartenzaun", s1="Besuch der Eltern in Deutschland", s3="an Frau Dr. Preuß: falscher Parkplatz", m1="Einen Kindergeburtstag vorbereiten",
             m2="Ein gemeinsames Konto für Paare? / Haben Kinder zu viel Spielzeug?"),
    19: dict(l1="Forum", l3="Am und auf dem Wasser", l4="Kochunterricht an allen Schulen?", l5="Hinweise zum Ferienpass", l5a="Hinweise", h2="Besichtigung einer Skisprungschanze",
             h3="Margot und Elmar an der Haltestelle", s1="ein selbst gebautes Möbelstück", s3="an Frau Hoffmeister: gelöschte Bilder", m1="Eine Stadtrallye für neue Kursteilnehmer",
             m2="Mit dem Partner zusammen arbeiten? / Mittags oder abends warm essen?"),
    20: dict(l1="Kolumne", l3="Lesen und Schreiben", l4="Eintritt in berühmten Kirchen?", l5="Besucherordnung · Baumwipfelpfad Hohentann", l5a="Benutzungsordnung", h2="Bei der Rettungsfliegerin",
             h3="Frau Althaus und Herr Schmitz im Bus", s1="gewonnenes Wochenende in Hamburg", s3="an Frau Schilling: Wechsel in den Abendkurs", m1="Ein Frühstück für die Abteilung",
             m2="Eine Putzhilfe im eigenen Haushalt? / Ein eigenes Zimmer für jedes Kind?"),
}


def bewegen(n):
    for a, b in ((f"digital-src/in-arbeit/Goethe B1 Modelltest {n}.pdf", f"Goethe B1 Modelltest {n}.pdf"), (f"digital-src/in-arbeit/mt{n}.json", f"digital-src/data/mt{n}.json")):
        if os.path.exists(os.path.join(APP, a)):
            subprocess.run(["git", "mv", a, b], check=True, cwd=APP)
        elif not os.path.exists(os.path.join(APP, b)):
            sys.exit(f"fehlt: {a}")


def ersetze(s, alt, neu):
    if s.count(alt) != 1:
        sys.exit(f"{s.count(alt)}x statt 1x: {alt[:90]}")
    return s.replace(alt, neu)


def abschnitt(h, art, n):
    a = h.index(f'<section class="page mdt" id="{art}{n}"')
    return a, h.index("</section>", a) + 10


def zeilen(m, modul, neu):
    """in einem Modul der Reihe nach Titel und Angabe darunter austauschen; neu: [(Titel, alt -> neue Angabe oder None)]"""
    a = m.index(f'<div class="mod"><h3 lang="de">{modul}<small>')
    b = m.index("\n</div>", a)
    s = m[a:b]
    treffer = list(re.finditer(r'(<span class="d" lang="de">)(.*?)<span>(.*?)</span></span>', s))
    if len(treffer) != len(neu):
        sys.exit(f"{modul}: {len(treffer)} statt {len(neu)} Zeilen")
    for t, (titel, unten) in reversed(list(zip(treffer, neu))):
        s = s[:t.start()] + t.group(1) + titel + "<span>" + (unten(t.group(3)) if unten else t.group(3)) + "</span></span>" + s[t.end():]
    return m[:a] + s + m[b:]


def seiten(h, n):
    """#mN und #dN nach dem Muster von Modelltest 10 (ohne Erklärungsseite, ohne Sprechen-Übung)"""
    x = SEITEN[n]; q = MUSTER; d = json.load(open(os.path.join(HERE, "data", f"mt{n}.json"), encoding="utf-8")); L = d["lesen"]
    frage = re.search(r"Frage: „(.*?)“", d["hoeren"]["t4"]["context"]).group(1); thema = re.search(r"Thema „(.*?)“", d["schreiben"]["tasks"][1]["situation"][0]).group(1)
    thema += "" if thema[-1] in "?!" else "?"
    zeit = [f"{int(round(t)) // 60}:{int(round(t)) % 60:02d}" for t in audiolib.durations(n, APP)]; dauer = [lambda u, z=z: re.sub(r"\d+:\d\d$", z, u) for z in zeit]
    a, b = abschnitt(h, "m", q); m = h[a:b]; a, b = abschnitt(h, "d", q); g = h[a:b]
    m = re.sub(r'<a class="btn ghost" href="[^"]*%ED%95%B4%EC%84%A4\.html">해설</a>', "", m)
    m = re.sub(r'<a class="go" href="[^"]*schreib[^"]*"[^>]*>.*?</a>', "", m)
    m, g = (re.sub(r'<div class="it sp-live">.*?</div>\n', "", s) for s in (m, g))
    m = re.sub(r'<p class="psp">.*?</p>\n<p>말하기는 .*?</p>\n', "", m, flags=re.S); m = ersetze(m, f'data-sp="goethe-b1-{q}"', 'data-sp=""')
    for k in audiolib.TEILE:
        m = m.replace(f'"{audiolib.src(q, k)}"', f'"{audiolib.src(n, k)}"')
    m, g = (s.replace(f"Modelltest%20{q}.pdf", f"Modelltest%20{n}.pdf").replace(f"Modelltest {q}", f"Modelltest {n}").replace(f'"#{q}"', f'"#{n}"').replace(f'"#d{q}"', f'"#d{n}"') for s in (m, g))
    m = m.replace(f'"m{q}', f'"m{n}').replace(f'data-mt="{q}"', f'data-mt="{n}"'); g = g.replace(f'"d{q}', f'"d{n}').replace(f"digital.html#{q}-", f"digital.html#{n}-")
    m = zeilen(m, "Lesen", [(L["t1"]["blog"]["title"], lambda u: ersetze(u, "Blog", x["l1"])), (L["t2"]["texts"][0]["title"], None), (L["t2"]["texts"][1]["title"], None), (x["l3"], None), (x["l4"], None),
                            (x["l5"], lambda u: ersetze(u, "Teilnahmebedingungen", x["l5a"]))])
    m = zeilen(m, "Hören", [("Fünf kurze Texte", dauer[0]), (x["h2"], dauer[1]), (x["h3"], dauer[2]), (frage, dauer[3])])
    m = zeilen(m, "Schreiben", [("E-Mail: " + x["s1"], None), ("Diskussionsbeitrag: " + thema, None), ("E-Mail " + x["s3"], None)])
    m = zeilen(m, "Sprechen", [(x["m1"], None), (x["m2"], None), ("Über ein Thema sprechen", None)])
    for s in (m, g):
        rest = [w for w in (f"%20{q}", f"#{q}", f"#d{q}", f"m{q}", f'd{q}-', f"Modelltest {q}", f"goethe-b1-{q}", "해설.html") if w in re.sub(r"base64,[A-Za-z0-9+/=]+", "", s)]
        if rest and n != q:
            sys.exit(f"Reste von Modelltest {q}: {rest}")
    return m, g


def bereich(k):
    return "([1-9]|1[0-9]|20)" if k == 20 else "(" + "|".join(map(str, range(1, k + 1))) + ")"


def main():
    p = os.path.join(APP, "index.html"); h = open(p, encoding="utf-8").read(); neu = sorted(map(int, sys.argv[1:]))
    pfeil = re.search(rf'<a class="tocl" href="#{MUSTER}">.*?(<span class="lk">.*?</span>)</a>', h, re.S).group(1)
    for n in neu:   # erst prüfen, dann verschieben
        if n not in SEITEN:
            sys.exit(f"SEITEN[{n}] fehlt")
        audiolib.durations(n, APP)
    for n in neu:
        bewegen(n)
        for liste, ziel in (("list", f"#{n}"), ("digital", f"#d{n}")):
            a = h.index(f'id="{liste}"'); b = h.index("</section>", a); s = h[a:b]
            z = re.search(r'<div class="tocl soon" aria-disabled="true">(<span class="no">%02d</span>.*?)<span class="wip">작업 중</span></div>' % n, s)
            if z:
                s = s.replace(z.group(0), f'<a class="tocl" href="{ziel}">{z.group(1)}{pfeil}</a>')
            elif f'<a class="tocl" href="{ziel}">' not in s:
                sys.exit(f"Listenzeile {n} fehlt ({liste})")
            h = h[:a] + s + h[b:]
        for art, s in zip("md", seiten(h, n)):
            if f'<section class="page mdt" id="{art}{n}"' in h:
                a, b = abschnitt(h, art, n); h = h[:a] + s + h[b:]
            else:
                _, b = abschnitt(h, art, n - 1); h = h[:b] + "\n" + s + h[b:]
    offen = max(int(k) for k in re.findall(r'<section class="page mdt" id="m(\d+)"', h)); alle = [f"{a}{k}" for a in "md" for k in range(1, offen + 1)]
    h, c = re.subn(r"/\^(d?)\((?:\[1-9\]|\d+)(?:\|(?:1\[0-9\]|\d+))*\)\$/", lambda k: f"/^{k.group(1)}{bereich(offen)}$/", h)
    if c != 4:
        sys.exit(f"Nummernbereich: {c} statt 4 Stellen")
    kopf = ["cover", "mode", "list", "digital"] + alle
    h, c = re.subn(r'html:not\(\[data-page="cover"\]\) #cover(?:,html:not\(\[data-page="\w+"\]\) #\w+)+', lambda _: ",".join(f'html:not([data-page="{k}"]) #{k}' for k in kopf), h)
    h, e = re.subn(r"#cover,#mode,#list,#digital(?:,#[md]\d+)+", lambda _: ",".join("#" + k for k in kopf), h)
    h, f = re.subn(r'(<p class="lead">Modelltest 1–)\d+( · Papier und digital</p>)', rf"\g<1>{offen}\2", h)
    if (c, e, f) != (1, 2, 1):
        sys.exit(f"Stellen im Kopf: {(c, e, f)}")
    open(p, "w", encoding="utf-8").write(h); print("geöffnet:", *neu, "· offen sind jetzt 1 –", offen)


if __name__ == "__main__":
    main()
