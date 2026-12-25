"""Geräusche laden: python3 klangladen.py <status.json …>  ->  klang/<Name>.mp3 und klang.json (Erzeugungsnummern, Dauer, Credits)."""
import json, os, subprocess, sys
NAMEN = {'Large shopping mall': 'einkaufszentrum', 'Department store': 'kaufhaus', 'Open-plan office': 'grossraumbuero', 'Subway train': 'ubahn', 'School corridor': 'schule', 'Quiet hotel lobby': 'lobby', 'Inside a corn': 'maisfeld',
 'Indoor public ice': 'eishalle', 'Beach at the': 'strand', 'Passenger jet': 'flugzeug', 'Indoor observation': 'fernsehturm', 'Planetarium': 'planetarium', 'Large hall during': 'puzzle', 'Snowy sledding': 'rodelhang', 'City bus interior': 'stadtbus',
 'Modern long-distance': 'fernzug', 'Concert hall': 'konzertsaal', 'Museum of': 'technikmuseum', 'Open-top': 'doppeldecker', 'Entrance area': 'funkhaus', 'Edge of a forest': 'waldrand', 'Old wooden sailing': 'segelschiff',
 'Farm in the': 'bauernhof', 'Exhibition hall with': 'modellbahn', 'Standing in an': 'windrad', 'Old bell foundry': 'giesserei', 'In front of an old water': 'wassermuehle', 'On top of a hill': 'schanze', 'Helicopter hangar': 'hangar',
 'City park': 'park', 'Hair salon': 'friseur', 'Laundromat': 'waschsalon', 'Gym,': 'fitness', 'Small bakery': 'baeckerei', 'Modern tram': 'strassenbahn', 'Beer garden': 'biergarten', 'Garden of a': 'hausgarten', 'Quiet garden on a': 'garten', 'Tram and bus stop': 'haltestelle',
 'Regional bus': 'regionalbus', 'Instrumental radio talk show': 'm-talk', 'Instrumental background music for a local radio news': 'm-nachricht', 'Instrumental background music for a local radio campaign': 'm-aufruf',
 'Instrumental background music for a local radio magazine': 'm-magazin', 'Instrumental background music for a radio culture': 'm-kultur', 'Instrumental background music for a serious': 'm-warnung', "Instrumental background music for a children's": 'm-kinder',
 'Instrumental folk': 'm-volk', 'Instrumental upbeat pop': 'm-morgen'}
P = 'klang.json'; K = json.load(open(P, encoding='utf-8')) if os.path.exists(P) else {}
URL = {}
for f in sys.argv[1:]:
    for g in json.load(open(f, encoding='utf-8')).get('generations', []):
        if g.get('full_res_url'): URL[g['generation_id']] = g['full_res_url']
for f in sys.argv[1:]:
    d = json.load(open(f, encoding='utf-8'));
    if not any('prompt' in g for g in d['generations']): continue
    M = {m['generation_id']: m for m in d.get('media', [])}; L = {**URL, **{l['generation_id']: l['download_url'] for l in d.get('generation_links', [])}}
    for g in d['generations']:
        if g.get('model_id') != 'eleven_text_to_sound_v3' or g['status'] != 'completed': continue
        n = [v for k, v in NAMEN.items() if g['prompt'].startswith(k)]; assert len(n) == 1, g['prompt']; n = n[0]; i = 2
        while n in K and K[n]['gen'] != g['id']: n = n.split('~')[0] + f'~{i}'; i += 1
        m = M.get(g['id'], {}); u = m.get('master_url') or g.get('content_url') or m.get('url') or L.get(g['id']); subprocess.run(['curl', '-sSf', '-m', '120', '-o', f'klang/{n}.mp3', u], check=True)
        K[n] = dict(gen=g['id'], sek=g.get('duration_secs'), cr=round(g['price']['credits'], 2), text=g['prompt'])
json.dump(K, open(P, 'w', encoding='utf-8'), ensure_ascii=False, indent=0); print(len(K), 'Geräusche', round(sum(v['cr'] for v in K.values()), 1), 'Credits')
