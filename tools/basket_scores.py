# Basketbol skorlarını GitHub sunucusunda çeker (bilgisayar gerekmez). API anahtarı kullanmaz.
# NBA: ESPN açık skor tablosu (çeyrekler dahil) -> af/bk__espn_YYYY-MM-DD.json (API-Basketball biçiminde)
# EuroLeague: resmi EuroLeague API -> af/el_season.json
import json, urllib.request, datetime as dt, os
UA = {'User-Agent': 'Mozilla/5.0 (oran-analiz)'}
def get(u): return json.load(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60))
os.makedirs('af', exist_ok=True)
now = dt.datetime.now(dt.timezone.utc)
for i in (2, 1, 0):  # ABD tarihine göre son 3 gün
    d = (now - dt.timedelta(days=i)).date()
    try: j = get(f'https://site.api.espn.com/apis/site/v2/sports/basketball/nba/scoreboard?dates={d:%Y%m%d}&limit=50')
    except Exception as e: print('espn hata', d, e); continue
    out = []
    for ev in j.get('events', []):
        c = ev['competitions'][0]
        if not c.get('status', {}).get('type', {}).get('completed'): continue
        tm = {x['homeAway']: x for x in c['competitors']}
        def sc(x):
            ls = [int(float(l.get('value', 0))) for l in x.get('linescores', [])]
            return {'quarter_1': ls[0] if len(ls) > 0 else None, 'quarter_2': ls[1] if len(ls) > 1 else None,
                    'quarter_3': ls[2] if len(ls) > 2 else None, 'quarter_4': ls[3] if len(ls) > 3 else None,
                    'over_time': sum(ls[4:]) if len(ls) > 4 else None, 'total': int(x['score'])}
        out.append({'date': ev['date'], 'status': {'short': 'AOT' if len(tm['home'].get('linescores', [])) > 4 else 'FT'},
                    'league': {'id': 12, 'name': 'NBA'},
                    'teams': {'home': {'name': tm['home']['team']['displayName']}, 'away': {'name': tm['away']['team']['displayName']}},
                    'scores': {'home': sc(tm['home']), 'away': sc(tm['away'])}})
    json.dump({'kaynak': 'espn', 'response': out}, open(f'af/bk__espn_{d}.json', 'w'))
    # sezon arşivini güncelle (NBA takım modeli bunu kullanır)
    ap = 'af/nba_espn_2026-27.json'
    try: arc = json.load(open(ap))
    except Exception: arc = []
    have = {(r[0], r[1]) for r in arc}
    for x in out:
        sh, sa = x['scores']['home'], x['scores']['away']
        qh = [sh[f'quarter_{k}'] or 0 for k in range(1, 5)] + ([sh['over_time']] if sh['over_time'] else [])
        qa = [sa[f'quarter_{k}'] or 0 for k in range(1, 5)] + ([sa['over_time']] if sa['over_time'] else [])
        row = [x['date'][:16] + 'Z', x['teams']['home']['name'], x['teams']['away']['name'], qh, qa, sh['total'], sa['total']]
        if (row[0], row[1]) not in have: arc.append(row); have.add((row[0], row[1]))
    arc.sort(key=lambda r: r[0]); json.dump(arc, open(ap, 'w'))
    print('NBA', d, len(out), 'maç')
y = now.year if now.month >= 8 else now.year - 1
try:
    j = get(f'https://api-live.euroleague.net/v2/competitions/E/seasons/E{y}/games')
    json.dump(j, open('af/el_season.json', 'w')); print('EuroLeague', sum(1 for g in j.get('data', []) if g.get('played')), 'oynanmış maç')
except Exception as e: print('euroleague hata', e)
