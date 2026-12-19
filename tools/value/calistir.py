"""Value sekmesi verisi (af/value.json): gelecek 40 saatteki maçlar için
- Korner: 9.5 modeli (tools/value/k95_model.py; 2024-26 ile eğitildi, 2026-27'de sınandı) + iddaa korner oranları
- 2.5 Üst ve KG Var (iddaa oranı 1.60+): v25 modeli (piyasa + son 10 maç), model ile piyasa farkı
Hepsi İZLEME amaçlı: araştırmada iddaa oranlarıyla kâr eden kural bulunmadı (rapor: af/value_calisma.json).
Girdi: af/fd/*.csv (football-data), af/uefa/maclar.json, af/sim.json (iddaa bülteni bağlı maçlar)."""
import os, sys, json, csv, glob, math, tempfile, datetime as dt, warnings
warnings.filterwarnings('ignore')
B = os.path.dirname(os.path.abspath(__file__)); K = os.path.dirname(os.path.dirname(B))
T = tempfile.mkdtemp(); os.environ['VALUE_KOK'] = T; sys.path.insert(0, B)
LG = {'E0':'İngiltere Premier Lig','E1':'İngiltere Championship','E2':'İngiltere League One','E3':'İngiltere League Two','EC':'İngiltere National','SC0':'İskoçya Premiership','D1':'Almanya Bundesliga','D2':'Almanya 2. Bundesliga','I1':'İtalya Serie A','I2':'İtalya Serie B','SP1':'İspanya La Liga','SP2':'İspanya La Liga 2','F1':'Fransa Ligue 1','F2':'Fransa Ligue 2','N1':'Hollanda Eredivisie','B1':'Belçika Pro Lig','P1':'Portekiz Liga','T1':'Türkiye Süper Lig','G1':'Yunanistan Süper Lig'}
SIMLG = {'İng League One':'İngiltere League One','İng League Two':'İngiltere League Two','İng National':'İngiltere National'}
def f(x):
    try: v = float(x); return v if v > 0 else None
    except Exception: return None
def i(x):
    try: return int(float(x))
    except Exception: return None
cols = ['kaynak','tur','sezon','lig_kod','lig','tarih','saat','ev','dep','ev_gol','dep_gol','iy_ev','iy_dep','hakem','ev_sut','dep_sut','ev_isut','dep_isut','ev_faul','dep_faul','ev_kor','dep_kor','ev_sari','dep_sari','ev_kirmizi','dep_kirmizi','ac_1','ac_x','ac_2','ka_1','ka_x','ka_2','ac_u25','ac_a25','ka_u25','ka_a25','ah_cizgi','ka_ah_cizgi','oran_kaynak']
out = []
for fn in sorted(glob.glob(os.path.join(K, 'af/fd/*_*.csv'))):
    kod, s = os.path.basename(fn)[:-4].split('_')
    if kod not in LG: continue
    for r in csv.DictReader(open(fn, encoding='utf-8-sig')):
        if not r.get('HomeTeam') or i(r.get('FTHG')) is None: continue
        dd, mm, yy = r['Date'].split('/'); yy = ('20' + yy) if len(yy) == 2 else yy
        g = lambda *ks: next((f(r.get(k)) for k in ks if f(r.get(k))), None)
        ah = lambda k: float(r[k]) if r.get(k) not in (None, '') else ''
        out.append(dict(kaynak='football-data', tur='lig', sezon='20' + s[:2] + '-' + s[2:], lig_kod=kod, lig=LG[kod], tarih=f'{yy}-{mm}-{dd}', saat=r.get('Time', ''), ev=r['HomeTeam'], dep=r['AwayTeam'],
            ev_gol=i(r['FTHG']), dep_gol=i(r['FTAG']), iy_ev=i(r.get('HTHG')), iy_dep=i(r.get('HTAG')), hakem=r.get('Referee') or '',
            ev_sut=i(r.get('HS')), dep_sut=i(r.get('AS')), ev_isut=i(r.get('HST')), dep_isut=i(r.get('AST')), ev_faul=i(r.get('HF')), dep_faul=i(r.get('AF')),
            ev_kor=i(r.get('HC')), dep_kor=i(r.get('AC')), ev_sari=i(r.get('HY')), dep_sari=i(r.get('AY')), ev_kirmizi=i(r.get('HR')), dep_kirmizi=i(r.get('AR')),
            ac_1=g('B365H','AvgH'), ac_x=g('B365D','AvgD'), ac_2=g('B365A','AvgA'), ka_1=g('B365CH','AvgCH'), ka_x=g('B365CD','AvgCD'), ka_2=g('B365CA','AvgCA'),
            ac_u25=g('B365>2.5','Avg>2.5'), ac_a25=g('B365<2.5','Avg<2.5'), ka_u25=g('B365C>2.5','AvgC>2.5'), ka_a25=g('B365C<2.5','AvgC<2.5'),
            ah_cizgi=ah('AHh'), ka_ah_cizgi=ah('AHCh'), oran_kaynak='B365' if f(r.get('B365H')) else 'Avg'))
w = csv.DictWriter(open(os.path.join(T, 'lig.csv'), 'w', newline=''), fieldnames=cols); w.writeheader(); w.writerows(out)
A = []
try:
    U = json.load(open(os.path.join(K, 'af/uefa/maclar.json')))
    for v in U.values():
        if v.get('durum') != 'post' or not v.get('g'): continue
        gg = lambda key, j: (v.get(key) or [None, None])[j]
        c = v.get('c') or [None, None]
        if c[0] == 0 and c[1] == 0: c = [None, None]   # ESPN eksik korner 0-0 gelir
        A.append(dict(kaynak='espn', tur='avrupa', kupa=v['kupa'], t=v['t'], ev=v['h'], dep=v['a'], ev_gol=gg('g', 0), dep_gol=gg('g', 1), ev_kor=c[0], dep_kor=c[1],
                      ev_sut=gg('s', 0), dep_sut=gg('s', 1), ev_isut=gg('st', 0), dep_isut=gg('st', 1), ev_sari=gg('k', 0), dep_sari=gg('k', 1), ev_kirmizi=gg('rk', 0), dep_kirmizi=gg('rk', 1),
                      iy_ev=gg('hg', 0), iy_dep=gg('hg', 1), p_ms=(v.get('od') or {}).get('ms'), p_u25=(v.get('od') or {}).get('o25'), oran_tur=v.get('od_kaynak')))
except Exception as e: print('avrupa verisi yok', e)
json.dump(A, open(os.path.join(T, 'avrupa.json'), 'w'), ensure_ascii=False)

import k95_model as KM, v25_kural as VK
takimlar = {}
for r in sorted(out, key=lambda r: r['tarih']):
    takimlar.setdefault(r['ev'], []).append(dict(t=r['tarih'], gf=r['ev_gol'], ga=r['dep_gol']))
    takimlar.setdefault(r['dep'], []).append(dict(t=r['tarih'], gf=r['dep_gol'], ga=r['ev_gol']))
lig_ust = {}
for r in out:
    if r['sezon'] >= '2025-26': lig_ust.setdefault(r['lig'], []).append(1 if r['ev_gol'] + r['dep_gol'] > 2 else 0)
lig_ust = {k: sum(v) / len(v) for k, v in lig_ust.items() if len(v) >= 50}

now = dt.datetime.now(dt.timezone.utc); bas = now.strftime('%Y-%m-%dT%H:%MZ'); bit = (now + dt.timedelta(hours=40)).strftime('%Y-%m-%dT%H:%MZ')
S = json.load(open(os.path.join(K, 'af/sim.json'))).get('maclar', [])
def nv(*o):
    if not all(o): return None
    s = sum(1 / x for x in o); return [1 / x / s for x in o]
KOR, UST, KG, atla = [], [], [], 0
for m in S:
    t = m.get('t') or ''; N = m.get('nes')
    if not (bas < t < bit) or not N: continue
    lig = SIMLG.get(m['lig'], m['lig']); ev, dep = m['ev'], m['dep']
    if ev not in takimlar or dep not in takimlar: atla += 1; continue
    ms = N.get('ms') or [None] * 3; ua = (N.get('ua') or {}).get('2.5') or [None, None]; kgo = N.get('kg') or [None, None]
    base = dict(t=t, ev=ev, dep=dep, lig=m['lig'])
    try:
        oran = (ms[0], ms[1], ms[2], ua[1], ua[0]) if all(ms) and all(ua) else None
        r = KM.tahmin(ev, dep, lig, t[:10], oran=oran)
        if r.get('gecmis_yeterli'):
            kor = N.get('kor') or {}
            for b in ('8.5', '9.5', '10.5'):
                p = r[f'P_{b}_ust']; o = kor.get(b)
                if not o: continue
                pi = nv(o[0], o[1])
                KOR.append(dict(base, barem=b, p=round(p, 3), e=round(r['beklenen_korner'], 1), o_ust=o[1], o_alt=o[0], p_iddaa=round(pi[1], 3) if pi else None,
                                deger_ust=round(p * o[1], 3), deger_alt=round((1 - p) * o[0], 3)))
    except Exception as e: print('korner', ev, dep, e)
    fav = max(nv(*ms) or [None]) if all(ms) else None
    gec = lambda tk: [x for x in takimlar[tk] if x['t'] < t[:10]]
    if ua[1] and ua[1] >= 1.60:
        try:
            v = VK.v25_degerlendir(ua[1], gec(ev), gec(dep), iddaa_alt=ua[0], iddaa_kg_var=kgo[0], lig_ust_orani=lig_ust.get(lig), fav_olasilik=fav)
            UST.append(dict(base, o=ua[1], p_model=v.get('p_model'), p_piyasa=v.get('p_piyasa'), edge=v.get('edge'), ev_=v.get('model_ev'), etiket=v.get('deger_adayi'), gerekce=(v.get('gerekce') or [])[:3]))
        except Exception as e: print('ust', ev, dep, e)
    if kgo[0] and kgo[0] >= 1.60:
        pk = nv(kgo[0], kgo[1]); KG.append(dict(base, o=kgo[0], p_piyasa=round(pk[0], 3) if pk else None))
R = dict(t=bas, korner=sorted(KOR, key=lambda x: -x['p']), ust25=sorted(UST, key=lambda x: -(x['edge'] or -9)), kg=sorted(KG, key=lambda x: x['t']), atlanan=atla)
json.dump(R, open(os.path.join(K, 'af/value.json'), 'w'), ensure_ascii=False, indent=0)
print('value:', len(KOR), 'korner satırı,', len(UST), '2.5 Üst,', len(KG), 'KG; eşleşmeyen', atla)
