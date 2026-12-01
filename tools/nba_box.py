# Tek seferlik + günlük: NBA takım kutu istatistikleri (ESPN) -> af/nba_box_<sezon>.json
# satır: [tarih, ev, dep, {ev istatistik}, {dep istatistik}]  istatistik: pts, fga, fta, orb, tov, fgm, fg3a, min(uzatma dahil dakika)
import json, urllib.request, datetime as dt, time, os, sys
UA = {'User-Agent': 'Mozilla/5.0 (oran-analiz)'}
def get(u):
    for i in range(4):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60))
        except Exception: time.sleep(3)
    return {}
def num(s):
    try: return float(s)
    except: return None
def team_stats(box):
    out = {}
    for t in box.get('teams', []):
        st = {x.get('name'): x.get('displayValue') for x in t.get('statistics', [])}
        d = {}
        fg = st.get('fieldGoalsMade-fieldGoalsAttempted'); ft = st.get('freeThrowsMade-freeThrowsAttempted'); f3 = st.get('threePointFieldGoalsMade-threePointFieldGoalsAttempted')
        if fg: d['fgm'], d['fga'] = map(float, fg.split('-'))
        if ft: d['ftm'], d['fta'] = map(float, ft.split('-'))
        if f3: d['fg3m'], d['fg3a'] = map(float, f3.split('-'))
        d['orb'] = num(st.get('offensiveRebounds')); d['tov'] = num(st.get('turnovers') or st.get('totalTurnovers'))
        out[t['homeAway'] if 'homeAway' in t else t['team']['displayName']] = (t['team']['displayName'], d)
    return out
os.makedirs('af', exist_ok=True)
seasons = (('2025-26', '2025-10-21', '2026-06-25'), ('2026-27', '2026-10-20', dt.date.today().isoformat()))
if len(sys.argv) > 1 and sys.argv[1] == 'gunluk': seasons = (('2026-27', (dt.date.today() - dt.timedelta(days=3)).isoformat(), dt.date.today().isoformat()),)
for name, a, b in seasons:
    p = f'af/nba_box_{name}.json'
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
            sm = get(f'https://site.api.espn.com/apis/site/v2/sports/basketball/nba/summary?event={ev["id"]}')
            ts = team_stats(sm.get('boxscore', {}))
            H = ts.get('home', [None, {}])[1]; A = ts.get('away', [None, {}])[1]
            H['pts'] = int(tm['home']['score']); A['pts'] = int(tm['away']['score'])
            per = len(tm['home'].get('linescores', [])); H['min'] = A['min'] = 48 + 5 * max(0, per - 4)
            rows.append([ev['date'], key[1], tm['away']['team']['displayName'], H, A]); have.add(key)
            time.sleep(0.25)
        d += dt.timedelta(days=1)
    rows.sort(key=lambda r: r[0]); json.dump(rows, open(p, 'w')); print(name, len(rows))
