"""Geräusche und Erkennungsmelodien laden: python3 klangladen.py <status.json …>  ->  klang/<Name>.mp3 und klang.json (Erzeugungsnummern, Dauer, Credits, Text)."""
import json, os, subprocess, sys
NAMEN = {'Small cozy caf': 'cafe', 'Tourist information': 'touristinfo', 'Home kitchen in the evening': 'kueche', 'Home kitchen on a Sunday': 'backofen', 'Food factory': 'fabrikhalle', 'Small office kitchenette': 'teekueche', 'Shoe repair': 'schuster',
 'Airport departure': 'flughafen', 'Quiet office corridor': 'flur', 'Street caf': 'strassencafe', 'Flower shop': 'blumenladen', 'Stairwell': 'treppenhaus', 'Office coffee corner': 'kaffeeecke', 'Copy shop': 'copyshop', 'Living room': 'wohnzimmer',
 'Large lecture hall': 'hoersaal', 'Old library hall': 'saal', 'Short signature tune of a radio programme about theatre': 'sig-8m', 'Short signature tune of a radio discussion, instrumental: warm electric': 'sig-8g',
 'Short signature tune of a science radio programme, instrumental: marimba': 'sig-9m', 'Short signature tune of a radio discussion, instrumental: acoustic': 'sig-9g', 'Short signature tune of a radio programme about crafts': 'sig-10m',
 'Short signature tune of a radio discussion, instrumental: clarinet': 'sig-10g', 'Short signature tune of a science radio programme, instrumental: plucked': 'sig-11m', 'Short signature tune of a radio discussion, instrumental: clean electric': 'sig-11g',
 'Short signature tune of a cultural': 'sig-12m', 'Short signature tune of a radio discussion, instrumental: string quartet': 'sig-12g'}
P = 'klang.json'; K = json.load(open(P, encoding='utf-8')) if os.path.exists(P) else {}; os.makedirs('klang', exist_ok=True)
for f in sys.argv[1:]:
    d = json.load(open(f, encoding='utf-8')); M = {m['generation_id']: m for m in d.get('media', [])}; L = {l['generation_id']: l['download_url'] for l in d.get('generation_links', [])}
    for g in d['generations']:
        if g.get('model_id') != 'eleven_text_to_sound_v3' or g['status'] != 'completed': continue
        n = [v for k, v in NAMEN.items() if g['prompt'].startswith(k)]; assert len(n) == 1, g['prompt']; n = n[0]; i = 2
        while n in K and K[n]['gen'] != g['id']: n = n.split('~')[0] + f'~{i}'; i += 1
        if n in K and os.path.exists(f'klang/{n}.mp3'): continue
        m = M.get(g['id'], {}); u = m.get('master_url') or g.get('content_url') or m.get('url') or L.get(g['id']); subprocess.run(['curl', '-sSf', '-m', '120', '-o', f'klang/{n}.mp3', u], check=True)
        K[n] = dict(gen=g['id'], sek=g.get('duration_secs'), cr=round(g['price']['credits'], 2), text=g['prompt'])
json.dump(K, open(P, 'w', encoding='utf-8'), ensure_ascii=False, indent=0); eigen = [v for v in K.values() if 'von' not in v]; print(len(K), 'Klänge, davon', len(eigen), 'neu mit', round(sum(v['cr'] for v in eigen), 1), 'Credits')
