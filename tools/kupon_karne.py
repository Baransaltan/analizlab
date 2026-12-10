"""Kupon yapıcı karnesi: uygulamadaki kupon yapıcının aynısı son 7 günün her günü için maç öncesi simülasyonlarla
(af/sim_arsiv.json) kurulur ve sonuçla karşılaştırılır. Hedef oran 2-5, en fazla 2-5 maç, tüm pazarlar.
Oranlar uygulamadaki gibi tahmini (adil oranın %85-90'ı); geçmişte Nesine oranı tutulmadı."""
import json, math, sys, datetime as dt
from zoneinfo import ZoneInfo
PAY = {'Taraf': .833, 'Üst/Alt': .83, 'KG': .83, 'Handikap': .80, 'Korner': .81}
GZAY = {'ms': {'Hollanda Eredivisie', 'İngiltere Championship'}, 'kor': {'İngiltere Premier Lig', 'Fransa Ligue 1', 'İng League Two', 'Şampiyonlar Ligi', 'Avrupa Ligi', 'Konferans Ligi'}}
KAL = {'ms': [(.70, .82), (.65, .79)], 'u25': [(.65, .72)], 'kor': [(.70, .72), (.65, .70)]}
def kal(k, p):
    for e, r in KAL[k]:
        if p >= e: return r
    return p
TR = ZoneInfo('Europe/Istanbul')
def gun(m): return dt.datetime.fromisoformat(m['_t']).astimezone(TR).strftime('%Y-%m-%d')
def adaylar(maclar):
    C = []
    for mi, m in enumerate(maclar):
        ms, u, hn, li = m['ms'], m.get('ust') or {}, m.get('hnd') or {}, m.get('l_ist')
        kor = (m.get('korner') or {}).get('ust') if isinstance(m.get('korner'), dict) else None
        def add(pz, s, p, q, f):
            if p is None or p < .5: return
            o = PAY[pz] / p
            if o < 1.15 or o > 3.2: return
            z = (pz == 'Taraf' and m['lig'] in GZAY['ms']) or (pz == 'Korner' and 'Üst' in s and m['lig'] in GZAY['kor'])
            if z: q *= .92
            C.append(dict(ix=len(C), mi=mi, s=s, pz=pz, p=p, q=min(q, .95), o=o, f=f, ev=m['ev'], dep=m['dep']))
        for i, s in ((0, 'MS 1'), (2, 'MS 2')):
            p = ms[i]; uy = not li or (li[0] > li[1] if i == 0 else li[1] > li[0])
            add('Taraf', s, p, kal('ms', p) if p >= .65 and uy and m.get('piy') else p * (1 if uy else .85), (lambda H, A, c, i=i: H > A if i == 0 else A > H))
        if hn.get('1.5') is not None: add('Handikap', m['ev'] + ' −1.5', hn['1.5'], hn['1.5'], lambda H, A, c: H - A > 1.5)
        if hn.get('-1.5') is not None: add('Handikap', m['dep'] + ' −1.5', 1 - hn['-1.5'], 1 - hn['-1.5'], lambda H, A, c: A - H > 1.5)
        for b in ('2.5', '3.5'):
            if u.get(b) is None: continue
            bb = float(b)
            add('Üst/Alt', b + ' Üst', u[b], kal('u25', u[b]) if b == '2.5' and u[b] >= .65 else u[b], lambda H, A, c, bb=bb: H + A > bb)
            add('Üst/Alt', b + ' Alt', 1 - u[b], 1 - u[b], lambda H, A, c, bb=bb: H + A < bb)
        if m.get('kg') is not None:
            add('KG', 'KG Var', m['kg'], m['kg'], lambda H, A, c: H > 0 and A > 0)
            add('KG', 'KG Yok', 1 - m['kg'], 1 - m['kg'], lambda H, A, c: not (H > 0 and A > 0))
        if kor:
            for b in ('8.5', '9.5', '10.5'):
                if kor.get(b) is None: continue
                bb = float(b)
                add('Korner', f'Korner {b} Üst', kor[b], kal('kor', kor[b]) if b == '8.5' and kor[b] >= .65 else kor[b], lambda H, A, c, bb=bb: None if c is None else c > bb)
                add('Korner', f'Korner {b} Alt', 1 - kor[b], (1 - kor[b]) * .9, lambda H, A, c, bb=bb: None if c is None else c < bb)
    return C
def kur(C, T, maks):
    lo, hi, B = math.log(T * .92), math.log(T * 1.12), .02
    L = [{0: [dict(lo=0, lq=0, leg=[], ms=set(), last=-1)]}]; out = []
    for k in range(1, maks + 1):
        Mp = {}
        for arr in L[-1].values():
            for st in arr:
                for c in C:
                    if c['mi'] in st['ms'] or c['ix'] <= st['last']: continue
                    lo2 = st['lo'] + math.log(c['o'])
                    if lo2 > hi: continue
                    b = int(lo2 / B); n = dict(lo=lo2, lq=st['lq'] + math.log(c['q']), leg=st['leg'] + [c], ms=st['ms'] | {c['mi']}, last=c['ix'])
                    a = Mp.setdefault(b, []); a.append(n); a.sort(key=lambda x: -x['lq']); del a[4:]
        L.append(Mp)
        best = max((st for arr in Mp.values() for st in arr if st['lo'] >= lo), key=lambda x: x['lq'], default=None)
        if best and k >= 2: out.append(best)
    return max(out, key=lambda x: x['lq'], default=None)
def calis(gunluk):
    """gunluk: {gün: [(simülasyon kaydı, sonuç{skor,kor})]}"""
    sonuc = {}
    for g, liste in sorted(gunluk.items()):
        maclar = [m for m, r in liste]; R = [r for m, r in liste]
        C0 = adaylar(maclar)
        CT = [dict(c, ix=i) for i, c in enumerate(x for x in C0 if x['pz'] == 'Taraf')]
        for C, ek in ((C0, ''), (CT, '|taraf')):
          for T in (1.7, 2, 3, 4, 5):
            for maks in (2, 3, 4, 5):
                st = kur(C, T, maks)
                if not st: continue
                legs = []
                for c in st['leg']:
                    r = R[c['mi']]; H, Aw = map(int, r['skor'].split('-')); w = c['f'](H, Aw, r.get('kor'))
                    legs.append(dict(s=c['s'], ev=c['ev'], dep=c['dep'], o=round(c['o'], 2), q=round(c['q'], 3), skor=r['skor'], kor=r.get('kor'), w=None if w is None else int(bool(w))))
                tut = None if any(l['w'] is None for l in legs) else int(all(l['w'] for l in legs))
                sonuc.setdefault(f'{T:g}|{maks}{ek}', []).append(dict(d=g, o=round(math.exp(st['lo']), 2), q=round(math.exp(st['lq']), 3), tuttu=tut, legs=legs))
    return sonuc
def ozet(sonuc):
    o = {}
    for k, L in sonuc.items():
        D = [x for x in L if x['tuttu'] is not None]
        if D: o[k] = dict(n=len(D), t=sum(x['tuttu'] for x in D), q=round(sum(x['q'] for x in D) / len(D), 3), o=round(sum(x['o'] for x in D) / len(D), 2),
                          getiri=round(sum(x['o'] * x['tuttu'] for x in D) / len(D) - 1, 3), ln=sum(len(x['legs']) for x in D), lw=sum(l['w'] or 0 for x in D for l in x['legs']))
    return o
if __name__ == '__main__' and len(sys.argv) > 1:      # sezon testi: python3 tools/kupon_karne.py full.json
    rows = json.load(open(sys.argv[1])); G = {}
    for r in rows: G.setdefault(r['d'], []).append((r, dict(skor=r['skor'], kor=r['kor'])))
    oz = ozet(calis(G)); json.dump(oz, open('af/kupon_karne_sezon.json', 'w'), ensure_ascii=False, indent=0)
    for k, v in sorted(oz.items()): print(k, v)
    sys.exit()
A = json.load(open('af/sim_arsiv.json')); K = json.load(open('af/karne_gun.json'))
SON = {(m['ev'], m['dep'], m['d']): m for m in K['maclar']}
G = {}
for m in A.values():
    g = gun(m); r = SON.get((m['ev'], m['dep'], g))
    if r: G.setdefault(g, []).append((m, r))
sonuc = calis(G)
try: sezon = json.load(open('af/kupon_karne_sezon.json'))
except Exception: sezon = {}
json.dump(dict(t=dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%dT%H:%MZ'), kup=sonuc, ozet=ozet(sonuc), sezon=sezon), open('af/kupon_karne.json', 'w'), ensure_ascii=False, separators=(',', ':'))
for k, L in sorted(sonuc.items()):
    D = [x for x in L if x['tuttu'] is not None]
    print(k, f"{sum(x['tuttu'] for x in D)}/{len(D)} kupon tuttu · beklenen %{100 * sum(x['q'] for x in D) / max(1, len(D)):.0f} · maç bazında {sum(l['w'] for x in D for l in x['legs'])}/{sum(len(x['legs']) for x in D)}")
