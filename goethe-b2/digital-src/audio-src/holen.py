"""Fertige Aufnahmen laden: python3 holen.py status.json … (gespeicherte Antworten von creative_get_flow_run_status). Zuordnung über den genauen Text."""
import json, os, re, subprocess, sys
import hoer
S = hoer.segmente(); os.makedirs('roh', exist_ok=True); nm = lambda t: re.sub(r'\s+', ' ', t).strip()
F = sys.argv[1:]
kosten = 0
for f in F:
    d = json.load(open(f, encoding='utf-8')); M = {m['generation_id']: m for m in d.get('media', [])}
    G = d['generations'] if 'generations' in d else [g for s in d.get('sessions', []) for g in s['generations']]
    for g in G:
        if g.get('model_id') != 'eleven_v4' or g['status'] != 'completed': continue
        m = M.get(g['id'], {}); v = (m.get('voice') or {}).get('voice_id'); q = nm(g['prompt']); q = re.sub(r'(…|\.\.\.)$', '', q); c = [k for k, s in S.items() if nm(s['t']).startswith(q) and (not v or v == s['v'])]
        if len(c) != 1: print('nicht zugeordnet:', q[:90]); continue
        k = c[0]; s = S[k]
        if v and v != s['v']: print('falsche Stimme:', k, v); continue
        if s.get('gen') == g['id'] and os.path.exists(f'roh/{k}.mp3'): continue
        if s.get('gen') and s['gen'] != g['id']: print('schon vorhanden:', k, s['gen'], g['id']); continue
        u = m.get('master_url') or g.get('content_url') or m.get('url')
        subprocess.run(['curl', '-sSf', '-m', '120', '-o', f'roh/{k}.mp3', u], check=True); s['gen'] = g['id']; s['cr'] = g['price']['credits']; kosten += s['cr']
        print(k, s['stimme'][:24], round(g.get('duration_secs') or 0, 1), 's', s['cr'], 'Credits')
hoer.sichern(S); print('neu', kosten, 'Credits; bisher', sum(s.get('cr', 0) for s in S.values()), '; fehlt noch', sum('gen' not in s for s in S.values()))
