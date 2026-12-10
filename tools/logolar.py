"""Takım logoları (ESPN): futbol liglerimiz + Avrupa kupaları + NBA. 64 px PNG olarak logos/ klasörüne iner;
af/logolar.json takım adlarını (uzun, kısa, kısaltma) logo dosyasına bağlar. Uygulama bu dosyaları kendi dosyası olarak sunar."""
import json, os, time, urllib.request
FUTBOL = ['eng.1', 'eng.2', 'eng.3', 'eng.4', 'eng.5', 'sco.1', 'esp.1', 'esp.2', 'ita.1', 'ita.2', 'ger.1', 'ger.2', 'fra.1', 'fra.2',
          'ned.1', 'bel.1', 'por.1', 'tur.1', 'gre.1', 'uefa.champions', 'uefa.europa', 'uefa.europa.conf']
def get(u, raw=False):
    for i in range(3):
        try:
            r = urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'}), timeout=30).read()
            return r if raw else json.loads(r)
        except Exception: time.sleep(1.5)
    return None
os.makedirs('logos/f', exist_ok=True); os.makedirs('logos/b', exist_ok=True)
L = {}
def ekle(sp, lg, t):
    tid = str(t.get('id')); k = f'{sp}{tid}'
    ad = [t.get(x) for x in ('displayName', 'shortDisplayName', 'name', 'nickname', 'location', 'abbreviation') if t.get(x)]
    e = L.setdefault(k, dict(id=tid, sp=sp, ad=[], lig=[]))
    e['ad'] = sorted(set(e['ad']) | set(ad)); e['lig'] = sorted(set(e['lig']) | {lg})
    yol = f"logos/{'f' if sp == 'f' else 'b'}/{tid}.png"
    if not os.path.exists(yol):
        spor = 'soccer' if sp == 'f' else 'nba'
        b = get(f'https://a.espncdn.com/combiner/i?img=/i/teamlogos/{spor}/500/{tid}.png&w=64&h=64', raw=True)
        if b and b[:4] == b'\x89PNG': open(yol, 'wb').write(b)
    e['var'] = os.path.exists(yol)
for lg in FUTBOL:
    j = get(f'https://site.api.espn.com/apis/site/v2/sports/soccer/{lg}/teams?limit=400') or {}
    for sp_ in j.get('sports', []):
        for lgx in sp_.get('leagues', []):
            for tt in lgx.get('teams', []): ekle('f', lg, tt['team'])
# Avrupa arşivindeki (ön eleme dahil) takımlar da: ESPN takım kimliği maç kaydında yok, adla aranır
j = get('https://site.api.espn.com/apis/site/v2/sports/basketball/nba/teams') or {}
for sp_ in j.get('sports', []):
    for lgx in sp_.get('leagues', []):
        for tt in lgx.get('teams', []): ekle('b', 'nba', tt['team'])
out = [v for v in L.values() if v.get('var')]
json.dump(out, open('af/logolar.json', 'w'), ensure_ascii=False)
print('logo', len(out), '/', len(L))
