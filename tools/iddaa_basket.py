"""iddaa.com basketbol baremleri (yalnız NBA ve EuroLeague): her çalıştırmada (2 saatte bir) bülten kaydı,
açılış/kapanış geçmişi ve sonuçlar. Takım, lig ve saat Nesine ön bülteninden (aynı iddaa kodu), oranlar iddaa.com'dan.
Pazar kodları (iddaa.com st, denemeyle doğrulandı 13 Ara 2026): 2 maç sonucu [1,2] (uzatma dahil), 113 handikaplı MS
(sov = ev sahibine verilen handikap) [1,2], 114 toplam [alt,üst], 619 ev takımı toplam, 620 deplasman takımı toplam,
115 İY handikap, 116 İY toplam. Sonuç: Nesine canlı skor (sportType=2), ES T=1 maç sonu (uzatma dahil).
Çıktı: af/basket_iddaa.json (gelecek maçlar), af/basket_db.json (kalıcı: açılış, kapanış, sonuç)."""
import json, gzip, re, urllib.request, datetime as dt
H = {'User-Agent': 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1',
     'Accept': 'application/json', 'Accept-Encoding': 'gzip', 'Referer': 'https://www.nesine.com/', 'Origin': 'https://www.nesine.com'}
def get(u):
    b = urllib.request.urlopen(urllib.request.Request(u, headers=H), timeout=90).read()
    return json.loads(gzip.decompress(b) if b[:2] == b'\x1f\x8b' else b)
LIGRE = re.compile(r'^NBA$|euro ?league|avrupa ligi', re.I)
PZ = {2: 'ms', 113: 'h', 114: 'top', 619: 'evt', 620: 'dept', 115: 'iyh', 116: 'iyt'}
now = dt.datetime.now(dt.timezone.utc); ts = now.strftime('%Y-%m-%dT%H:%MZ')
sg = get('https://cdnbulten.nesine.com/api/bulten/getprebultenfull')['sg']
LIG = {l['LID']: l['N'] for l in sg.get('LA', [])}
NE = {}
for e in sg.get('EA', []):
    if e.get('TYPE') != 2: continue
    lg = LIG.get(e.get('LC')) or ''
    if LIGRE.search(lg): NE[e['C']] = dict(ev=e.get('HN'), dep=e.get('AN'), lig='NBA' if lg.upper() == 'NBA' else 'EuroLeague',
                                           t=dt.datetime.fromtimestamp(e['ESD'] / 1000, dt.timezone.utc).strftime('%Y-%m-%dT%H:%MZ'))
print('basketbol ligleri (Nesine):', sorted({LIG.get(e.get('LC')) for e in sg.get('EA', []) if e.get('TYPE') == 2})[:60])
out = []
for e in get('https://sportsbookv2.iddaa.com/sportsbook/events?st=2&type=0&version=0')['data']['events']:
    b = NE.get(e['i'])
    if not b: continue
    r = dict(id=e['i'], **b)
    for m in e.get('m', []):
        k = PZ.get(m.get('st'))
        if not k: continue
        o = [x.get('odd') if (x.get('odd') or 1) > 1.001 else None for x in sorted(m.get('o', []), key=lambda x: x['no'])]
        if not any(o): continue
        sv = m.get('sov'); sv = float(sv) if sv not in (None, '') else None
        r[k] = o if k == 'ms' else [sv] + o
    if 'ms' in r or 'top' in r: out.append(r)
json.dump(dict(t=ts, maclar=sorted(out, key=lambda r: r['t'])), open('af/basket_iddaa.json', 'w'), ensure_ascii=False, separators=(',', ':'))
print('iddaa.com NBA/EuroLeague maçı:', len(out))
# kalıcı veritabanı: açılış (ilk görülen) ve kapanış (başlamadan önceki son) bülten
try: DB = json.load(open('af/basket_db.json'))
except Exception: DB = {}
for r in out:
    k = str(r['id']); d = DB.setdefault(k, dict(ev=r['ev'], dep=r['dep'], lig=r['lig'], t=r['t']))
    d['t'] = r['t']; snap = {x: r[x] for x in PZ.values() if x in r}; snap['ts'] = ts
    if r['t'] > ts:
        d.setdefault('ac', snap); d['ka'] = snap
# sonuçlar: son 3 gün
for g in range(3):
    gun = (now - dt.timedelta(days=g)).strftime('%Y-%m-%d')
    try: L = get(f'https://ls.nesine.com/api/v2/LiveScore/GetUnliveMatches?sportType=2&date={gun}').get('d') or []
    except Exception as ex: print('sonuç alınamadı', gun, ex); continue
    for x in L:
        d = DB.get(str(x.get('C')))
        if not d or d.get('sonuc'): continue
        es = {s.get('T'): (s.get('H'), s.get('A')) for s in x.get('ES') or []}
        if x.get('ST') in ('MS', 'UZ', 'Bitti') or (1 in es and x.get('S') in (5,)):
            if 1 in es and es[1][0] is not None: d['sonuc'] = dict(skor=list(es[1]), es={str(k): v for k, v in es.items()})
json.dump(DB, open('af/basket_db.json', 'w'), ensure_ascii=False, separators=(',', ':'))
print('basketbol veritabanı:', len(DB), 'maç;', sum(1 for d in DB.values() if d.get('sonuc')), 'sonuçlu')
