# NBA sakatlık listesi (ESPN açık veri) -> af/nba_injuries.json  (akşam-gece saatte bir; anahtar gerekmez)
import json, urllib.request, datetime as dt, os
UA = {'User-Agent': 'Mozilla/5.0 (oran-analiz)'}
j = json.load(urllib.request.urlopen(urllib.request.Request('https://site.api.espn.com/apis/site/v2/sports/basketball/nba/injuries', headers=UA), timeout=60))
os.makedirs('af', exist_ok=True)
json.dump(j, open('af/nba_injuries_raw.json', 'w'))   # ham veri (biçim kontrolü için)
out = {}
for team in j.get('injuries', []):
    tn = team.get('displayName') or team.get('team', {}).get('displayName')
    L = []
    for i in team.get('injuries', []):
        a = i.get('athlete', {})
        L.append({'ad': a.get('displayName'), 'poz': (a.get('position') or {}).get('abbreviation'),
                  'durum': i.get('status'), 'tarih': i.get('date'),
                  'not': (i.get('shortComment') or i.get('longComment') or '')[:160],
                  'tip': (i.get('details') or {}).get('type'), 'donus': (i.get('details') or {}).get('returnDate')})
    if tn: out[tn] = L
json.dump({'t': dt.datetime.now(dt.timezone.utc).isoformat()[:16] + 'Z', 'takim': out}, open('af/nba_injuries.json', 'w'), ensure_ascii=False)
print('takım', len(out), 'oyuncu', sum(len(v) for v in out.values()))
