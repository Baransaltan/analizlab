"""Günün listesi: programın TEK karar listesi.
- Her gün TR saatiyle 10:30'dan sonraki ilk çalışmada kurulur ve DONDURULUR; gün içindeki güncellemeler listeyi değiştirmez,
  yalnız durum ekler. Kapsam: donma anından ertesi gün 10:30'a kadar başlayan maçlar.
- SÜRÜM 2 (1 Ocak 2027): eski kural "simülasyon %67+" istediği için yalnız 1.20-1.40 oranlar listeye girebiliyordu. Artık dört oran bandı var:
  isabet 1.20-1.35 (tutma tahmini %65+), sağlam 1.35-1.50, orta 1.50-1.90, yüksek 1.90-2.75; her bantta en fazla 4 futbol seçimi, pazar başına 2 (Taraf, 2.5 Alt/Üst, KG, Korner).
- İhtimal = marjsız iddaa ihtimali + modelin farkının %30'u (kornerde %0). Neden: 10 Aralık - 1 Ocak arası 538 sonuçlu maçta model iddaa'dan
  6+ puan iyimser olduğunda %56 dedi, iddaa %48 dedi, gerçekte %38 tuttu. Bu yüzden model 3+ puan iyimserse seçim listeye GİRMEZ.
- Oranı açılıştan beri belirgin yükselen (marjsız ihtimali 5+ puan düşen) seçim de girmez.
- Sağlam/orta/yüksek bantlar aynı günlerde denendi (1.26'dan başlayan haliyle): 173 seçim, %51 tuttu, ortalama oran 1.82, getiri -%11 (±7). iddaa payını yenmez; kâr iddiası yoktur.
- Sonuçlanan seçimlere nedeni yazılır (tools/neden.py). Geçmiş günler arşivde kalır.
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
DB = J('af/iddaa_db.json', {}) or {}
BQ = (J('oran/base.json', {}) or {}).get('bask') or {}
SURUM = 2
BANT = [('isabet', 1.20, 1.35), ('saglam', 1.35, 1.50), ('orta', 1.50, 1.90), ('yuksek', 1.90, 2.76)]
BANT_MAKS, PAZAR_MAKS, BK_MAKS = 4, 2, 4
ISABET_MIN = .65   # isabet bandına yalnız tutma tahmini %65+ olanlar girer
W_MODEL, IYIMSER, KOTUMSER, DUSUS = .30, .03, -.05, -.05
DEGISIM = [{'gun': '2026-12-26', 'ad': 'Korner eşiği %67 → %72'}, {'gun': '2027-01-01', 'ad': 'Dört oran bandı; modelin iddaa’dan 3+ puan iyimser olduğu seçimler çıkarıldı'}]
# seçim -> (pazar, iddaa_db / nes_hr sırası). Gruplar marj temizliği için birlikte okunur
AD = ['MS 1', 'MS X', 'MS 2', '2.5 Üst', '2.5 Alt', 'KG Var', 'KG Yok', 'Korner 8.5 Üst', 'Korner 8.5 Alt', 'Korner 9.5 Üst', 'Korner 9.5 Alt', 'Korner 10.5 Üst', 'Korner 10.5 Alt']
GRUP = [('ms', (0, 1, 2)), ('u25', (3, 4)), ('kg', (5, 6)), ('kor', (7, 8)), ('kor', (9, 10)), ('kor', (11, 12))]

def t_of(m): return m.get('t') or ((m.get('tarih') or '') + 'T' + (m.get('saat') or '12:00') + 'Z')
def iddaa(n):
    """bültendeki oranlar AD sırasıyla"""
    ms = n.get('ms') or [None] * 3; ua = (n.get('ua') or {}).get('2.5') or [None, None]; kg = n.get('kg') or [None, None]; k = n.get('kor') or {}
    return list(ms[:3]) + [ua[1], ua[0], kg[0], kg[1]] + [x for b in ('8.5', '9.5', '10.5') for x in ((k.get(b) or [None, None])[1], (k.get(b) or [None, None])[0])]
def model(m):
    u = (m.get('ust') or {}).get('2.5'); kg = m.get('kg'); k = (m.get('korner') or {}).get('ust') or {}; z = lambda p: None if p is None else 1 - p
    return list(m.get('ms') or [None] * 3) + [u, z(u), kg, z(kg)] + [x for b in ('8.5', '9.5', '10.5') for x in (k.get(b), z(k.get(b)))]
def adil(O, i, G):
    """iddaa payı çıkarılmış ihtimal"""
    v = [O[j] if len(O) > j else None for j in G]
    return None if any(not x for x in v) else (1 / O[i]) / sum(1 / x for x in v)
def bant(o): return next((b for b, a, z in BANT if a <= o < z), None)

def adaylar(bas, bit):
    C = []
    for m in S:
        t = t_of(m); n = m.get('nes') or {}
        if not (bas <= t < bit) or not n or not m.get('piy'): continue
        O, P, H = iddaa(n), model(m), m.get('nes_hr') or []
        for k, G in GRUP:
            for i in G:
                if AD[i] == 'MS X' or P[i] is None: continue
                f = adil(O, i, G)
                if f is None or not bant(O[i]): continue
                d = P[i] - f
                if not KOTUMSER <= d <= IYIMSER or (k == 'kor' and d < -IYIMSER): continue
                f0 = adil(H[0][1:], i, G) if H else None
                if f0 is not None and f - f0 <= DUSUS: continue
                q = f + (0 if k == 'kor' else W_MODEL) * d
                C.append(dict(t=t, ev=m['ev'], dep=m['dep'], lig=m.get('lig'), spor='fb', s=AD[i], k=k, p=q, o=O[i], q=q, sim=P[i], adil=f, id=n.get('id')))
    for g in BQ.get('games') or []:
        x = g.get('secim'); t = (g.get('t') or '')[:16] + 'Z'
        if x and x.get('o') and x.get('pm') and bant(x['o']) and bas <= t < bit:
            C.append(dict(t=t, ev=g['ev'], dep=g['dep'], lig=g.get('lig'), spor='bk', s=x['s'], k='bk', p=x['pm'], o=x['o'], q=x['pm']))
    for c in C: c['b'] = bant(c['o']); c['v'] = c['q'] * c['o']
    return [c for c in C if c['b'] != 'isabet' or c['k'] == 'bk' or c['q'] >= ISABET_MIN]

def kur(bas=None, bit=None):
    bas = bas or now; bit = bit or (nt + dt.timedelta(days=1)).replace(hour=10, minute=30, second=0, microsecond=0)
    C = sorted(adaylar(iso(bas), iso(bit)), key=lambda c: (c['b'] != 'isabet', -(c['q'] if c['b'] == 'isabet' else c['v'])))   # isabet bandı ihtimale, diğerleri iddaa payından en az kaybettirene göre
    L, mac, say = [], set(), collections.Counter()
    for c in C:
        a = (c['ev'], c['dep']); bk = c['k'] == 'bk'
        if a in mac or (say['bk'] >= BK_MAKS if bk else say[c['b']] >= BANT_MAKS or say[(c['b'], c['k'])] >= PAZAR_MAKS): continue
        mac.add(a); say['bk' if bk else c['b']] += 1; say[(c['b'], c['k'])] += 1
        L.append({k: (round(v, 3) if isinstance(v, float) else v) for k, v in c.items()})
    for c in L: c.update(o0=c['o'], p0=c['p'])
    L.sort(key=lambda c: c['t'])
    return dict(gun=nt.strftime('%Y-%m-%d'), surum=SURUM, dondu=iso(now), bit=iso(bit), liste=L)

def tuttu(s, H, A, kor):
    T = H + A
    d = {'MS 1': H > A, 'MS X': H == A, 'MS 2': H < A, '2.5 Üst': T > 2.5, '2.5 Alt': T < 2.5, 'KG Var': H > 0 and A > 0, 'KG Yok': H == 0 or A == 0}
    if s in d: return int(d[s])
    if s.startswith('Korner ') and kor not in (None, '', 'None'):
        _, cz, y = s.split(); return int((float(kor) > float(cz)) == (y == 'Üst'))
    return None
def sonuc(c):
    if c['spor'] == 'bk':
        for x in (BQ.get('karne') or {}).get('secim_son') or []:
            if x.get('ev') == c['ev'] and x.get('dep') == c['dep'] and x.get('s') == c['s'] and x.get('ok') is not None:
                return x['ok'], '%d-%d' % tuple(x['fin']) if x.get('fin') else None
        return None, None
    K = [m for m in KG if m.get('ev') == c['ev'] and m.get('dep') == c['dep'] and m.get('d', '')[:10] >= c['t'][:10]]
    r = (DB.get(str(c.get('id'))) or {}).get('sonuc')
    for m in K + ([r] if r else []):
        if not m.get('skor'): continue
        H, A = map(int, m['skor'].split('-')); w = tuttu(c['s'], H, A, m.get('kor'))
        if w is not None: return w, m['skor']
    return None, None

def durum(c):
    """dondurulmuş seçimin şu anki hali: yalnız bilgi, seçim listeden çıkmaz"""
    if c['t'] <= iso(now) or c['spor'] == 'bk' or c['s'] not in AD: return
    i = AD.index(c['s']); G_ = next(g for _, g in GRUP if i in g)
    for m in S:
        if m['ev'] == c['ev'] and m['dep'] == c['dep']:
            O, p = iddaa(m.get('nes') or {}), model(m)[i]; o = O[i]; f = adil(O, i, G_)
            c['p_simdi'] = round(p, 3) if p is not None else None; c['o_simdi'] = o
            u = []
            if f is not None and p is not None and p - f > IYIMSER + .02: u.append('model iddaa’dan fazla iyimser kaldı')
            if o and c.get('o0') and abs(o / c['o0'] - 1) >= .08: u.append('oran %.2f → %.2f %s' % (c['o0'], o, 'düştü' if o < c['o0'] else 'yükseldi'))
            if o is None: u.append('iddaa bu bahsi kapattı')
            c['uyari'] = '; '.join(u) or None
            return

# kural sürümü değiştiyse ve bugünün listesi boşsa yeniden kurulur; dolu liste asla değiştirilmez
if G.get('gun') == nt.strftime('%Y-%m-%d') and not G.get('liste') and G.get('surum') != SURUM: G.pop('gun')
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
# basketbol seçimlerine iddaa maç kimliği (maçı iddaa.com'da açan düğme için): aynı saat ve iki takım adı da eşleşmeli
def bk_kimlik(L):
    tk = lambda s: {w for w in ''.join(x if x.isalnum() else ' ' for x in s.lower()).split() if len(w) > 2 and w not in ('basket', 'basketball', 'los', 'new', 'san')}
    for c in L or []:
        if c.get('spor') != 'bk' or c.get('id'): continue
        X = [m for m in (J('af/basket_iddaa.json', {}) or {}).get('maclar', []) if m['t'] == c['t'] and tk(m['ev']) & tk(c['ev']) and tk(m['dep']) & tk(c['dep'])]
        if len(X) == 1: c['id'] = X[0]['id']
bk_kimlik(G.get('liste'))
# neden tuttu / tutmadı (yalnız sonuçlananlar; hata olursa liste etkilenmez)
if ND:
    for L in [G.get('liste') or []] + list((G.get('arsiv') or {}).values()) + list((G.get('gecmis') or {}).values()):
        for c in L: ND.ekle(c, now)
G['degisim'] = DEGISIM
# yarının ön listesi: bugünkü listenin bittiği andan 24 saat; her güncellemede yeniden kurulur, yarın 10:30'da dondurulur
try:
    yb = dt.datetime.fromisoformat(G['bit'].replace('Z', '+00:00'))
    G['yarin'] = kur(yb, yb + dt.timedelta(days=1))['liste']; bk_kimlik(G['yarin'])
except Exception as e: print('yarın ön listesi kurulamadı', e)
G['guncel'] = iso(now)
json.dump(G, open(P, 'w'), ensure_ascii=False, indent=0)
print('günün listesi:', G['gun'], len(G.get('liste') or []), 'seçim')
