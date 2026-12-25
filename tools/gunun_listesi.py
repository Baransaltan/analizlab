"""Günün listesi: programın TEK karar listesi.
- Her gün TR saatiyle 10:30'dan sonraki ilk çalışmada kurulur ve DONDURULUR; gün içindeki güncellemeler listeyi değiştirmez,
  yalnız durum ekler (simülasyon düştü, oran düştü). Kapsam: donma anından ertesi gün 10:30'a kadar başlayan maçlar.
- Kurallar (karnede ölçülenler): MS favori ve 2.5 Üst simülasyon %67+, Korner 8.5 Üst simülasyon %72+ (iddaa korner bahsini açtıysa),
  iddaa oranı zorunlu; karnesi zayıf ligler hariç. Basketbol: iddaa'nın en olası çizgisi (272 NBA maçında %71).
- Korner eşiği 25 Aralık 2026'da %67'den %72'ye çıktı: iki sezonluk testte %67-72 arası kornerler %68, %72+ olanlar %78 tuttu;
  liste isabeti 2025-26'da %71,1 -> %74,3, 2026-27'de %71,5 -> %75,4 (iki sezon birlikte +3,5 puan, %95 aralık +0,5..+6,8).
- Sonuçlanan seçimlere nedeni yazılır (tools/neden.py); 19 Aralık öncesi günler 'gecmis' altında, o sabahki verilerle yeniden kurulmuştur.
- En fazla 10 seçim, maç başına 1 seçim. Sonuçlar karne dosyalarından işlenir; geçmiş günler arşivde kalır (silinmez).
Çıktı: af/gunun_listesi.json"""
import json, datetime as dt, os, collections
try: import neden as ND
except Exception as _e: ND = None; print('neden modülü yok', _e)
K = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = os.path.join(K, 'af/gunun_listesi.json')
TR = dt.timezone(dt.timedelta(hours=3))
now = dt.datetime.now(dt.timezone.utc); nt = now.astimezone(TR)
iso = lambda d: d.astimezone(dt.timezone.utc).strftime('%Y-%m-%dT%H:%MZ')
def J(p, d=None):
    try: return json.load(open(os.path.join(K, p)))
    except Exception: return d
G = J('af/gunun_listesi.json', {}) or {}
S = (J('af/sim.json', {}) or {}).get('maclar', [])
KG = (J('af/karne_gun.json', {}) or {}).get('maclar', [])
BQ = (J('oran/base.json', {}) or {}).get('bask') or {}
GIR, CIK, MAKS, OMIN = .67, .62, 10, 1.20
GIRK, CIKK = .72, .67   # korner: giriş ve uyarı eşiği
DEGISIM = [{'gun': '2026-12-26', 'ad': 'Korner eşiği %67 → %72'}]   # karnede gösterilen kural değişiklikleri

def t_of(m): return m.get('t') or ((m.get('tarih') or '') + 'T' + (m.get('saat') or '12:00') + 'Z')
def kural(l, g=''):
    if g == 'Maç sonucu' and l in ('MS 1', 'MS 2'): return 'ms'
    return {'2.5 Üst': 'u25', 'Korner 8.5 Üst': 'kor', 'MS 1': 'ms', 'MS 2': 'ms'}.get(l)

# karne: kural ve lig bazında son 21 gün (sim %65+)
sinir = (nt - dt.timedelta(days=21)).strftime('%Y-%m-%d')
KR = collections.defaultdict(list); KL = collections.defaultdict(list); KP = collections.defaultdict(list)
for m in KG:
    if (m.get('d') or '') < sinir: continue
    for b in m.get('b') or []:
        g, l, p, w = (list(b) + [None] * 4)[:4]
        k = kural(l, g)
        if not k or w is None or p is None or p < .65: continue
        KR[k].append(w); KP[k].append(p); KL[(k, m.get('lig'))].append(w)
oran_k = lambda L: sum(L) / len(L) if L else None
zayif = lambda k, lig: len(KL[(k, lig)]) >= 12 and oran_k(KL[(k, lig)]) < .60

_bs = (BQ.get('karne') or {}).get('secim') or {}
BK_Q = _bs['w'] / _bs['n'] if _bs.get('n', 0) >= 50 else .65   # basketbol kuralının CANLI tutma oranı (test değil)
def adaylar(bas, bit):
    C = []
    for m in S:
        t = t_of(m); n = m.get('nes') or {}
        if not (bas <= t < bit) or not n or not m.get('piy'): continue
        base = dict(t=t, ev=m['ev'], dep=m['dep'], lig=m.get('lig'), spor='fb')
        ms = m.get('ms') or [0, 0, 0]; i = 0 if ms[0] >= ms[2] else 2; li = m.get('l_ist')
        uy = not li or (li[0] > li[1] if i == 0 else li[1] > li[0])
        if ms[i] >= GIR and uy and n.get('ms') and n['ms'][i]: C.append(dict(base, s='MS 1' if i == 0 else 'MS 2', k='ms', p=ms[i], o=n['ms'][i]))
        u = (m.get('ust') or {}).get('2.5'); ua = (n.get('ua') or {}).get('2.5')
        if u is not None and u >= GIR and ua and ua[1]: C.append(dict(base, s='2.5 Üst', k='u25', p=u, o=ua[1]))
        ko = ((m.get('korner') or {}).get('ust') or {}).get('8.5'); nk = (n.get('kor') or {}).get('8.5')
        if ko is not None and ko >= GIRK and nk and nk[1]: C.append(dict(base, s='Korner 8.5 Üst', k='kor', p=ko, o=nk[1]))
    C = [c for c in C if c['o'] >= OMIN and not zayif(c['k'], c['lig'])]
    for g in BQ.get('games') or []:
        x = g.get('secim'); t = (g.get('t') or '')[:16] + 'Z'
        if x and x.get('o') and x['o'] >= OMIN and bas <= t < bit:
            C.append(dict(t=t, ev=g['ev'], dep=g['dep'], lig=g.get('lig'), spor='bk', s=x['s'], k='bk', p=x.get('pm'), o=x['o']))
    for c in C:  # karneyle düzeltilmiş ihtimal: kuralın gerçek tutma oranı / ortalama tahmini
        if c['k'] == 'bk': c['q'] = BK_Q
        else:
            r = (oran_k(KR[c['k']]) / oran_k(KP[c['k']])) if len(KR[c['k']]) >= 30 else 1
            c['q'] = min(.95, c['p'] * min(1.05, max(.85, r)))
        c['v'] = c['q'] * c['o']   # 1'in altında: iddaa payı; en az kaybettiren en üstte
    return C

def kur(bas=None, bit=None):
    bas = bas or now; bit = bit or (nt + dt.timedelta(days=1)).replace(hour=10, minute=30, second=0, microsecond=0)
    C = adaylar(iso(bas), iso(bit))
    C.sort(key=lambda c: -c['v'])  # karne-düzeltilmiş ihtimal x oran: en az kaybettiren en üstte
    L, mac = [], set(); nf = nb = 0
    for c in C:   # futbol en fazla 10, basketbol ayrıca en fazla 4
        a = (c['ev'], c['dep']); bk = c['k'] == 'bk'
        if a in mac or (bk and nb >= 4) or (not bk and nf >= MAKS): continue
        mac.add(a); L.append({k: (round(v, 3) if isinstance(v, float) else v) for k, v in c.items()})
        nb += bk; nf += not bk
    for c in L: c.update(o0=c['o'], p0=c['p'])
    L.sort(key=lambda c: c['t'])
    return dict(gun=nt.strftime('%Y-%m-%d'), dondu=iso(now), bit=iso(bit), liste=L)

def sonuc(c):
    if c['spor'] == 'bk':
        for x in (BQ.get('karne') or {}).get('secim_son') or []:
            if x.get('ev') == c['ev'] and x.get('dep') == c['dep'] and x.get('s') == c['s'] and x.get('ok') is not None:
                return x['ok'], '%d-%d' % tuple(x['fin']) if x.get('fin') else None
        return None, None
    for m in KG:
        if m.get('ev') == c['ev'] and m.get('dep') == c['dep']:
            for b in m.get('b') or []:
                if len(b) >= 4 and b[1] == c['s'] and b[3] is not None: return b[3], m.get('skor')
            if c['s'] == 'Korner 8.5 Üst' and m.get('kor') not in (None, '', 'None'):
                return int(int(m['kor']) > 8.5), m.get('skor')
    return None, None

def durum(c):
    """dondurulmuş seçimin şu anki hali: yalnız bilgi, seçim listeden çıkmaz"""
    if c['t'] <= iso(now) or c['spor'] == 'bk': return
    for m in S:
        if m['ev'] == c['ev'] and m['dep'] == c['dep']:
            n = m.get('nes') or {}
            if c['k'] == 'ms': i = 0 if c['s'] == 'MS 1' else 2; p = m['ms'][i]; o = (n.get('ms') or [None] * 3)[i]
            elif c['k'] == 'u25': p = (m.get('ust') or {}).get('2.5'); o = ((n.get('ua') or {}).get('2.5') or [None, None])[1]
            else: p = ((m.get('korner') or {}).get('ust') or {}).get('8.5'); o = ((n.get('kor') or {}).get('8.5') or [None, None])[1]
            c['p_simdi'] = round(p, 3) if p is not None else None; c['o_simdi'] = o
            u = []
            if p is not None and p < (CIKK if c['k'] == 'kor' else CIK): u.append('simülasyon %' + str(round(p * 100)) + "'e düştü")
            if o and c.get('o0') and o <= c['o0'] * .92: u.append('oran %.2f → %.2f düştü' % (c['o0'], o))
            if o is None and c['k'] == 'kor': u.append("iddaa korner bahsini kapattı")
            c['uyari'] = '; '.join(u) or None
            return

if not G.get('gun') or (G['gun'] != nt.strftime('%Y-%m-%d') and nt.strftime('%H:%M') >= '10:30'):
    A = G.get('arsiv') or {}
    if G.get('gun'): A[G['gun']] = G.get('liste') or []
    yeni = kur(); yeni['arsiv'] = dict(sorted(A.items())[-60:]); yeni['gecmis'] = G.get('gecmis') or {}; G = yeni
    print('günün listesi donduruldu:', len(G['liste']), 'seçim')
for c in G.get('liste') or []:
    durum(c); w, sk = sonuc(c)
    if w is not None: c['w'] = w; c['skor'] = sk
for gun, L in (G.get('arsiv') or {}).items():
    for c in L:
        if c.get('w') is None:
            w, sk = sonuc(c)
            if w is not None: c['w'] = w; c['skor'] = sk
# neden tuttu / tutmadı (yalnız sonuçlananlar; hata olursa liste etkilenmez)
if ND:
    for L in [G.get('liste') or []] + list((G.get('arsiv') or {}).values()) + list((G.get('gecmis') or {}).values()):
        for c in L: ND.ekle(c, now)
G['degisim'] = DEGISIM
# yarının ön listesi: bugünkü listenin bittiği andan 24 saat; her güncellemede yeniden kurulur, yarın 10:30'da dondurulur
try:
    yb = dt.datetime.fromisoformat(G['bit'].replace('Z', '+00:00'))
    G['yarin'] = kur(yb, yb + dt.timedelta(days=1))['liste']
except Exception as e: print('yarın ön listesi kurulamadı', e)
G['guncel'] = iso(now)
json.dump(G, open(P, 'w'), ensure_ascii=False, indent=0)
print('günün listesi:', G['gun'], len(G.get('liste') or []), 'seçim')
