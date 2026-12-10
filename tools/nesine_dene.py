"""Nesine / iddaa bülten erişim denemesi: hangi kaynak GitHub'dan açılıyor, veri yapısı ne (örnekler af/nesine_dene/ altına)."""
import json, os, urllib.request, gzip
os.makedirs('af/nesine_dene', exist_ok=True)
H = {'User-Agent': 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1',
     'Accept': 'application/json, text/plain, */*', 'Accept-Encoding': 'gzip', 'Accept-Language': 'tr-TR,tr;q=0.9', 'Referer': 'https://www.nesine.com/', 'Origin': 'https://www.nesine.com'}
U = {'nesine_full': 'https://cdnbulten.nesine.com/api/bulten/getprebultenfull',
     'nesine_delta': 'https://cdnbulten.nesine.com/api/bulten/getprebultendelta?marketVersion=0&eventVersion=0',
     'iddaa_events': 'https://sportsbookv2.iddaa.com/sportsbook/events?st=1&type=0&version=0',
     'iddaa_markets': 'https://sportsbookv2.iddaa.com/sportsbook/get_markets?st=1&type=0&version=0'}
rapor = {}
for ad, u in U.items():
    try:
        r = urllib.request.urlopen(urllib.request.Request(u, headers=H), timeout=40); b = r.read()
        if r.headers.get('Content-Encoding') == 'gzip' or b[:2] == b'\x1f\x8b': b = gzip.decompress(b)
        rapor[ad] = dict(durum=r.status, boyut=len(b), bas=b[:300].decode('utf-8', 'replace'))
        open(f'af/nesine_dene/{ad}.json', 'wb').write(b[:3_000_000])
    except Exception as e: rapor[ad] = dict(hata=str(e)[:300])
json.dump(rapor, open('af/nesine_dene/rapor.json', 'w'), ensure_ascii=False, indent=1); print(json.dumps(rapor, ensure_ascii=False, indent=1)[:3000])
