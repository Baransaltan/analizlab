# NBA oyuncu satırları (ESPN summary) -> af/nba_players_<sezon>.json
# satır: [tarih, ev, dep, {'h':[[oyuncu,dak,sayı,artı_eksi,ilk5]], 'a':[...]}]
import json, urllib.request, datetime as dt, time, os, sys
UA = {'User-Agent': 'Mozilla/5.0 (oran-analiz)'}
def get(u):
    for i in range(4):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60))
        except Exception: time.sleep(3)
    return {}
def num(s):
    try: return float(str(s).replace('+', ''))
    except: return 0.0
def lines(box, hid):
    out = {'h': [], 'a': []}
    for t in box.get('players', []):
        side = 'h' if t.get('team', {}).get('id') == hid else 'a'
        for g in t.get('statistics', []):
            keys = g.get('keys') or g.get('names') or []
            for a in g.get('athletes', []):
                st = dict(zip(keys, a.get('stats', [])))
                mn = st.get('minutes', st.get('MIN', '0'))
                if a.get('didNotPlay') or not a.get('stats'): mn = '0'
                ath=a.get('athlete') or {}; nm=ath.get('displayName') or ath.get('shortName') or ath.get('id')
                if not nm: continue
                out[side].append([nm, num(mn), num(st.get('points', st.get('PTS', 0))),
                                  num(st.get('plusMinus', st.get('+/-', 0))), 1 if a.get('starter') else 0])
    return out
os.makedirs('af', exist_ok=True)
seasons = (('2025-26', '2025-10-21', '2026-06-25'), ('2026-27', '2026-10-20', dt.date.today().isoformat()))
if len(sys.argv) > 1 and sys.argv[1] == 'gunluk': seasons = (('2026-27', (dt.date.today() - dt.timedelta(days=3)).isoformat(), dt.date.today().isoformat()),)
for name, a, b in seasons:
    p = f'af/nba_players_{name}.json'
    try: rows = json.load(open(p))
    except Exception: rows = []
    have = {(r[0], r[1]) for r in rows}
    d = dt.date.fromisoformat(a); end = dt.date.fromisoformat(b)
    while d <= end:
        sb = get(f'https://site.api.espn.com/apis/site/v2/sports/basketball/nba/scoreboard?dates={d:%Y%m%d}&limit=50')
        for ev in sb.get('events', []):
            c = ev['competitions'][0]
            if not c.get('status', {}).get('type', {}).get('completed'): continue
            tm = {x['homeAway']: x for x in c['competitors']}
            key = (ev['date'], tm['home']['team']['displayName'])
            if key in have: continue
            try:
              sm = get(f'https://site.api.espn.com/apis/site/v2/sports/basketball/nba/summary?event={ev["id"]}')
              L = lines(sm.get('boxscore', {}), tm['home']['team']['id'])
            except Exception: continue
            if not L['h']: continue
            rows.append([ev['date'], key[1], tm['away']['team']['displayName'], L]); have.add(key)
            time.sleep(0.25)
        d += dt.timedelta(days=1)
        if d.day == 1: json.dump(rows, open(p, 'w'))
    rows.sort(key=lambda r: r[0]); json.dump(rows, open(p, 'w')); print(name, len(rows))
