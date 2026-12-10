"""Sonuç kaynağı denemesi: iddaa/Nesine sonuç servisleri ve ESPN tüm futbol skor tablosu."""
import json, os, urllib.request, gzip
os.makedirs('af/nesine_dene', exist_ok=True)
H = {'User-Agent': 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1',
     'Accept': 'application/json, text/plain, */*', 'Accept-Encoding': 'gzip', 'Referer': 'https://www.iddaa.com/', 'Origin': 'https://www.iddaa.com'}
U = {'iddaa_results1': 'https://sportsbookv2.iddaa.com/sportsbook/results?st=1&date=2026-12-09',
     'iddaa_results2': 'https://sportsbookv2.iddaa.com/sportsbook/event-results?sportId=1&date=2026-12-09',
     'iddaa_stat': 'https://statisticsv2.iddaa.com/statistics/results?sportId=1&date=2026-12-09',
     'iddaa_sonuc': 'https://sportsbookv2.iddaa.com/sportsbook/result?sportId=1&date=20261209',
     'nesine_sonuc1': 'https://cdnbulten.nesine.com/api/bulten/getresults?date=2026-12-09',
     'nesine_sonuc2': 'https://www.nesine.com/iddaa/iddaa-sonuclari?date=2026-12-09',
     'nesine_ls': 'https://ls.nesine.com/api/v2/result/football?date=2026-12-09',
     'espn_all': 'https://site.api.espn.com/apis/site/v2/sports/soccer/all/scoreboard?dates=20261209'}
rapor = {}
for ad, u in U.items():
    try:
        r = urllib.request.urlopen(urllib.request.Request(u, headers=H), timeout=40); b = r.read()
        if b[:2] == b'\x1f\x8b': b = gzip.decompress(b)
        rapor[ad] = dict(durum=r.status, boyut=len(b), tur=r.headers.get('Content-Type'), bas=b[:400].decode('utf-8', 'replace'))
        open(f'af/nesine_dene/{ad}.txt', 'wb').write(b[:1_500_000])
    except Exception as e: rapor[ad] = dict(hata=str(e)[:200])
try:
    j = json.load(open('af/nesine_dene/espn_all.txt')); ev = j.get('events', [])
    rapor['espn_all_ozet'] = dict(mac=len(ev), lig=len({e['competitions'][0].get('league', {}).get('id') or e.get('league', {}) for e in ev} if ev else 0))
except Exception as e: rapor['espn_all_ozet'] = str(e)[:200]
json.dump(rapor, open('af/nesine_dene/rapor.json', 'w'), ensure_ascii=False, indent=1); print(json.dumps(rapor, ensure_ascii=False, indent=1)[:4000])
