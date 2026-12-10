"""Sonuç servisi arama 3: canlı skor API'sinin adresi ve parametreleri."""
import json, os, re, urllib.request, gzip
os.makedirs('af/nesine_dene', exist_ok=True)
H = {'User-Agent': 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1', 'Accept': 'application/json, text/plain, */*', 'Accept-Encoding': 'gzip', 'Referer': 'https://www.nesine.com/iddaa/canli-skor/futbol', 'Origin': 'https://www.nesine.com'}
def get(u):
    r = urllib.request.urlopen(urllib.request.Request(u, headers=H), timeout=40); b = r.read()
    return r.status, (gzip.decompress(b) if b[:2] == b'\x1f\x8b' else b)
rapor = {}
t = get('https://cdnsc.nesine.com/10984021214/www/nsn-react/public/js/LiveScore.min.js')[1].decode('utf-8', 'replace')
rapor['baglam'] = [t[max(0, m.start() - 500):m.end() + 300] for m in re.finditer(r'GetUnliveMatches|GetLiveMatchListWithVersion', t)][:4]
for ad in ('StatsAndBets',):
    t2 = get(f'https://cdnsc.nesine.com/10984021214/www/nsn-react/public/js/{ad}.min.js')[1].decode('utf-8', 'replace')
    rapor['baglam2'] = [t2[max(0, m.start() - 400):m.end() + 200] for m in re.finditer(r'GetMatchDetailByCodeList', t2)][:2]
deneme = {}
for host in ('https://www.nesine.com', 'https://gw.nesine.com', 'https://ls.nesine.com', 'https://bulten.nesine.com', 'https://kapi.nesine.com'):
    for yol in ('/api/v2/LiveScore/GetUnliveMatches?sportType=1&date=2026-12-09', '/api/v2/LiveScore/GetLiveMatchListWithVersion?sportType=1', '/api/v2/LiveScore/GetLiveScoreMenu'):
        try: s, b = get(host + yol); deneme[host + yol] = dict(durum=s, boyut=len(b), bas=b[:300].decode('utf-8', 'replace'))
        except Exception as e: deneme[host + yol] = str(e)[:80]
rapor['deneme'] = deneme
json.dump(rapor, open('af/nesine_dene/rapor.json', 'w'), ensure_ascii=False, indent=1)
