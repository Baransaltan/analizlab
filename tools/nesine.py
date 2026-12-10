"""iddaa.com oranları (Nesine/Bilyoner/Misli/Oley oranlarından ~%2.6 yüksek). Market yapısı Nesine ön bülteninden gelir,
oranlar iddaa.com bülteninde varsa oradan birebir, yoksa Nesine oranı × 1.026 (ölçülen sabit fark, %10-90 aralığı 1.024-1.029).
Nesine ön bülteni (iddaa oranları; Bilyoner, Misli, Oley ile aynı): futbol maçlarının işimize yarayan marketleri.
Çıktı af/nesine.json (önümüzdeki 4 gün) ve af/nesine_arsiv.json (her maçın başlamadan önceki son oranı; gerçek getiri karnesi için).
Market türleri bilinen maçlarla doğrulandı: 1 MS, 3 ÇŞ, 11/12/13/155 Alt-Üst 1.5/2.5/3.5/4.5 [alt, üst], 38 KG [var, yok],
216 korner alt-üst [alt, üst], 218 kart alt-üst, 268 handikaplı MS (SOV ev sahibine verilen handikap) [1, X, 2],
342/343/272 (SOV 4.5 de 272) MS ve Alt/Üst [1&alt, X&alt, 2&alt, 1&üst, X&üst, 2&üst]. Oran 1 = market kapalı."""
import json, os, gzip, urllib.request, datetime as dt
H = {'User-Agent': 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1',
     'Accept': 'application/json', 'Accept-Encoding': 'gzip', 'Referer': 'https://www.nesine.com/', 'Origin': 'https://www.nesine.com'}
def oku():
    r = urllib.request.urlopen(urllib.request.Request('https://cdnbulten.nesine.com/api/bulten/getprebultenfull', headers=H), timeout=90); b = r.read()
    if b[:2] == b'\x1f\x8b': b = gzip.decompress(b)
    return json.loads(b)['sg']
KAT = 1.026
ID = {}   # iddaa.com: etkinlik -> (st, sov) -> oranlar (no sırasıyla)
def iddaa_oku():
    try:
        r = urllib.request.urlopen(urllib.request.Request('https://sportsbookv2.iddaa.com/sportsbook/events?st=1&type=0&version=0', headers=H), timeout=60); b = r.read()
        if b[:2] == b'\x1f\x8b': b = gzip.decompress(b)
        for e in json.loads(b)['data']['events']:
            d = ID.setdefault(e['i'], {})
            for m in e.get('m', []):
                try: sv = round(float(m.get('sov')), 2) if m.get('sov') not in (None, '') else None
                except Exception: sv = None
                d[(m['st'], sv)] = [o['odd'] if o.get('odd', 1) > 1.001 else None for o in sorted(m['o'], key=lambda o: o['no'])]
        print('iddaa.com etkinlik', len(ID))
    except Exception as ex: print('iddaa.com okunamadı, Nesine × 1.026 kullanılacak:', ex)
def oc(m, eid=None):
    v = [o['O'] if o.get('O', 1) > 1.001 else None for o in m.get('OCA', [])]
    sv = m.get('SOV'); sv = round(float(sv), 2) if sv not in (None, 0, 0.0) or m.get('MST') in (100,) else None
    ex = ID.get(eid, {}).get((m.get('MST'), sv))
    if ex and len(ex) == len(v): return ex
    return [round(x * KAT, 2) if x else None for x in v]
def ozet(e):
    o = {}
    for m in e.get('MA', []):
        t, s, v = m['MTID'], m.get('SOV'), oc(m, e.get('C'))
        if not any(v): continue
        if t == 1: o['ms'] = v
        elif t == 3: o['cs'] = v
        elif t in (11, 12, 13, 155) and s: o.setdefault('ua', {})[f'{s:g}'] = v
        elif t == 38: o['kg'] = v
        elif t == 216 and s: o.setdefault('kor', {})[f'{s:g}'] = v
        elif t == 218 and s: o.setdefault('kart', {})[f'{s:g}'] = v
        elif t == 268 and s is not None: o.setdefault('h', {})[f'{s:g}'] = v
        elif t in (272, 342, 343) and s and len(v) == 6: o.setdefault('msu', {})[f'{s:g}'] = v
    return o
if __name__ == '__main__':
    iddaa_oku(); sg = oku(); now = dt.datetime.now(dt.timezone.utc); sinir = now + dt.timedelta(days=6)
    LIG = {l['LID']: l['N'] for l in sg.get('LA', [])}
    out = []
    for e in sg.get('EA', []):
        if e.get('TYPE') != 1 or not e.get('HN') or not e.get('AN'): continue
        t = dt.datetime.fromtimestamp(e['ESD'] / 1000, dt.timezone.utc)
        if t < now - dt.timedelta(hours=3) or t > sinir: continue
        o = ozet(e)
        if 'ms' not in o: continue
        out.append(dict(id=e['C'], t=t.strftime('%Y-%m-%dT%H:%MZ'), ev=e['HN'], dep=e['AN'], lc=e.get('LC'), lig=LIG.get(e.get('LC')), **o))
    json.dump(dict(t=now.strftime('%Y-%m-%dT%H:%MZ'), kaynak='iddaa.com' if ID else 'Nesine×1.026', maclar=out), open('af/nesine.json', 'w'), ensure_ascii=False, separators=(',', ':'))
    # arşiv: başlamamış maçların son oranı saklanır (21 gün)
    try: A = json.load(open('af/nesine_arsiv.json'))
    except Exception: A = {}
    for m in out:
        if m['t'] > now.strftime('%Y-%m-%dT%H:%MZ'): A[str(m['id'])] = dict(m, z=now.strftime('%Y-%m-%dT%H:%MZ'))
    eski = (now - dt.timedelta(days=21)).strftime('%Y-%m-%dT%H:%MZ')
    A = {k: v for k, v in A.items() if v['t'] >= eski}
    json.dump(A, open('af/nesine_arsiv.json', 'w'), ensure_ascii=False, separators=(',', ':'))
    # oran hareketleri: her bültende ana oranlar (MS 1/X/2, 2.5 Alt/Üst, KG Var/Yok) değiştiyse zaman damgasıyla eklenir
    try: HG = json.load(open('af/oran_gecmis.json'))
    except Exception: HG = {}
    z = now.strftime('%Y-%m-%dT%H:%MZ')
    for m in out:
        ms = m.get('ms') or [None] * 3; ua = (m.get('ua') or {}).get('2.5') or [None, None]; kg = m.get('kg') or [None, None]
        kr = m.get('kor') or {}
        v = [ms[0], ms[1], ms[2], ua[1], ua[0], kg[0], kg[1]] + [(kr.get(b) or [None, None])[i] for b in ('8.5', '9.5', '10.5') for i in (1, 0)]
        e = HG.setdefault(str(m['id']), dict(ev=m['ev'], dep=m['dep'], t=m['t'], lig=m.get('lig'), s=[]))
        e['t'] = m['t']
        if m['t'] > z and (not e['s'] or e['s'][-1][1:] != v): e['s'].append([z] + v)
    HG = {k: v for k, v in HG.items() if v['t'] >= (now - dt.timedelta(days=4)).strftime('%Y-%m-%dT%H:%MZ')}
    json.dump(HG, open('af/oran_gecmis.json', 'w'), ensure_ascii=False, separators=(',', ':'))
    print('Nesine futbol', len(out), 'maç; arşiv', len(A), '; hareket kaydı', len(HG))
