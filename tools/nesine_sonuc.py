"""iddaa maç sonuçları (Nesine canlı skor servisi, biten maçlar): iddaa kodu -> skor, ilk yarı, korner.
Son 3 günün (Türkiye tarihi) maçları af/iddaa_sonuc.json'a eklenir (kalıcı). Doğrulama: 9 Aralık ŞL maçlarında skor, ilk yarı ve korner ESPN ile aynı."""
import json, gzip, urllib.request, datetime as dt
H = {'User-Agent': 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1', 'Accept': 'application/json', 'Accept-Encoding': 'gzip', 'Referer': 'https://www.nesine.com/iddaa/canli-skor/futbol', 'Origin': 'https://www.nesine.com'}
def num(x):
    try: return int(float(x))
    except Exception: return None
try: S = json.load(open('af/iddaa_sonuc.json'))
except Exception: S = {}
bugun = (dt.datetime.now(dt.timezone.utc) + dt.timedelta(hours=3)).date(); yeni = 0
for k in range(0, 4):
    g = bugun - dt.timedelta(days=k)
    try:
        r = urllib.request.urlopen(urllib.request.Request(f'https://ls.nesine.com/api/v2/LiveScore/GetUnliveMatches?sportType=1&date={g}', headers=H), timeout=60); b = r.read()
        D = json.loads(gzip.decompress(b) if b[:2] == b'\x1f\x8b' else b).get('d') or []
    except Exception as e: print(g, 'okunamadı', e); continue
    for x in D:
        es = {e['T']: (e.get('H'), e.get('A')) for e in x.get('ES', [])}
        if 1 not in es or x.get('ST') not in ('MS', 'UZ', 'PEN'): continue   # yalnızca biten maçlar (MS = maç sonu)
        ft = es.get(19) or es[1]; iy = es.get(2); kor = next(((num(e['H']), num(e['A'])) for e in x.get('SE', []) if e.get('ET') == 1), None)
        k2 = str(x.get('C') or x.get('NID'))
        if k2 in S and S[k2].get('kor') is not None: continue
        S[k2] = dict(ev=x.get('HT'), dep=x.get('AT'), lig=x.get('L'), t=x.get('matchDate'), skor=f'{ft[0]}-{ft[1]}', iy=f'{iy[0]}-{iy[1]}' if iy else None,
                     kor=None if not kor or None in kor else kor[0] + kor[1], st=x.get('ST')); yeni += 1
json.dump(S, open('af/iddaa_sonuc.json', 'w'), ensure_ascii=False, separators=(',', ':'))
print('iddaa sonuç:', len(S), 'maç; bu tur', yeni)
