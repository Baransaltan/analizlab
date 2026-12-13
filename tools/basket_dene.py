"""Tek seferlik deneme: iddaa.com ve Nesine bültenlerinde basketbolun hangi pazarlarla yer aldığını çıkarır.
Canlı sisteme dokunmaz; çıktı af/basket_dene/ozet.json."""
import json, os, gzip, urllib.request, collections, datetime as dt
H = {'User-Agent': 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1',
     'Accept': 'application/json', 'Accept-Encoding': 'gzip', 'Referer': 'https://www.nesine.com/', 'Origin': 'https://www.nesine.com'}
def get(u):
    b = urllib.request.urlopen(urllib.request.Request(u, headers=H), timeout=90).read()
    return json.loads(gzip.decompress(b) if b[:2] == b'\x1f\x8b' else b)
os.makedirs('af/basket_dene', exist_ok=True); O = {}
# Nesine ön bülteni: TYPE alanına göre spor dağılımı ve basketbol pazarları
try:
    sg = get('https://cdnbulten.nesine.com/api/bulten/getprebultenfull')['sg']
    LIG = {l['LID']: l['N'] for l in sg.get('LA', [])}
    O['nesine_tipler'] = dict(collections.Counter(e.get('TYPE') for e in sg.get('EA', [])))
    B = [e for e in sg.get('EA', []) if e.get('TYPE') == 2]
    O['nesine_basket_mac'] = len(B)
    O['nesine_basket_lig'] = dict(collections.Counter(LIG.get(e.get('LC'), e.get('LC')) for e in B).most_common(25))
    mt = collections.Counter(); ornek = {}
    for e in B:
        for m in e.get('MA', []):
            k = f"{m.get('MTID')}/{m.get('MST')}"; mt[k] += 1
            if k not in ornek: ornek[k] = dict(mac=f"{e.get('HN')} - {e.get('AN')}", sov=m.get('SOV'), alanlar=sorted(m.keys()), oca=[{x: o.get(x) for x in o if x in ('N', 'O', 'ON', 'NO')} for o in m.get('OCA', [])][:6])
    O['nesine_basket_pazar'] = {k: dict(n=n, **ornek[k]) for k, n in mt.most_common(60)}
    if B:
        e = B[0]; O['nesine_ornek_mac'] = dict(C=e.get('C'), HN=e.get('HN'), AN=e.get('AN'), lig=LIG.get(e.get('LC')), ESD=e.get('ESD'), alanlar=sorted(e.keys()),
                                               pazarlar=[dict(MTID=m.get('MTID'), MST=m.get('MST'), SOV=m.get('SOV'), O=[o.get('O') for o in m.get('OCA', [])]) for m in e.get('MA', [])])
except Exception as ex: O['nesine_hata'] = str(ex)
# iddaa.com: spor türü (st) 1-6 denenir
for st in range(1, 7):
    try:
        d = get(f'https://sportsbookv2.iddaa.com/sportsbook/events?st={st}&type=0&version=0')['data']['events']
        mt = collections.Counter(f"{m.get('t')}/{m.get('st')}" for e in d for m in e.get('m', []))
        O[f'iddaa_st{st}'] = dict(mac=len(d), ornek=[f"{e.get('hn')} - {e.get('an')}" for e in d[:4]], pazar=dict(mt.most_common(40)),
                                  ilk=dict(i=d[0].get('i'), m=[dict(t=m.get('t'), st=m.get('st'), sov=m.get('sov'), o=[(o.get('no'), o.get('n'), o.get('odd')) for o in m.get('o', [])][:6]) for m in d[0].get('m', [])][:40]) if d else None)
    except Exception as ex: O[f'iddaa_st{st}'] = 'hata: ' + str(ex)[:120]
# Sonuçlar: Nesine canlı skor, basketbol
try:
    g = (dt.datetime.utcnow() - dt.timedelta(days=1)).strftime('%Y-%m-%d')
    r = get(f'https://ls.nesine.com/api/v2/LiveScore/GetUnliveMatches?sportType=2&date={g}')
    L = r.get('d') or []
    O['sonuc_basket'] = dict(gun=g, mac=len(L), ornek=L[:2])
except Exception as ex: O['sonuc_hata'] = str(ex)
json.dump(O, open('af/basket_dene/ozet.json', 'w'), ensure_ascii=False, indent=1)
print(json.dumps({k: (v if not isinstance(v, dict) else list(v)[:8]) for k, v in O.items()}, ensure_ascii=False)[:3000])
