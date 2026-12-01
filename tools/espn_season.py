# Tek seferlik: NBA skor arşivi (ESPN, çeyrekli) -> af/nba_espn_<sezon>.json  [tarih, ev, dep, [ev çeyrekleri], [dep çeyrekleri], ev skor, dep skor]
import json, urllib.request, datetime as dt, time, os
UA = {'User-Agent': 'Mozilla/5.0 (oran-analiz)'}
def get(u):
    for i in range(4):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60))
        except Exception as e: time.sleep(3)
    return {}
os.makedirs('af', exist_ok=True)
for name, a, b in (('2025-26', '2025-10-20', '2026-06-25'), ('2026-27', '2026-10-15', dt.date.today().isoformat())):
    d = dt.date.fromisoformat(a); end = dt.date.fromisoformat(b); rows = []
    while d <= end:
        j = get(f'https://site.api.espn.com/apis/site/v2/sports/basketball/nba/scoreboard?dates={d:%Y%m%d}&limit=50')
        for ev in j.get('events', []):
            c = ev['competitions'][0]
            if not c.get('status', {}).get('type', {}).get('completed'): continue
            tm = {x['homeAway']: x for x in c['competitors']}
            q = lambda x: [int(float(l.get('value', 0))) for l in x.get('linescores', [])]
            rows.append([ev['date'], tm['home']['team']['displayName'], tm['away']['team']['displayName'], q(tm['home']), q(tm['away']), int(tm['home']['score']), int(tm['away']['score'])])
        d += dt.timedelta(days=1); time.sleep(0.3)
    json.dump(rows, open(f'af/nba_espn_{name}.json', 'w')); print(name, len(rows))
