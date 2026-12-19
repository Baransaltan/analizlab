"""iddaa oran veritabanı: her maç için lig, açılış oranı (bültende ilk görülen), kapanış oranı (başlamadan önceki son bülten),
simülasyon ihtimali ve sonuç. Pazarlar: MS 1/X/2, 2.5 Alt/Üst, KG Var/Yok, korner 8.5/9.5/10.5 Alt/Üst. Oranlar iddaa.com.
Sonuçlar simülasyon liglerimiz ve Avrupa kupaları için (football-data, ESPN, Avrupa arşivi) karne dosyalarından gelir.
af/iddaa_db.json: kayıtlar (kalıcı); af/iddaa_db_ozet.json: oran hareketi x sonuç tabloları."""
import json, datetime as dt, collections
DB = 'af/iddaa_db.json'
try: V = json.load(open(DB))
except Exception: V = {}
HG = json.load(open('af/oran_gecmis.json'))
AD = ['MS 1', 'MS X', 'MS 2', '2.5 Üst', '2.5 Alt', 'KG Var', 'KG Yok', 'Korner 8.5 Üst', 'Korner 8.5 Alt', 'Korner 9.5 Üst', 'Korner 9.5 Alt', 'Korner 10.5 Üst', 'Korner 10.5 Alt']
now = dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%dT%H:%MZ')
# 1) oranlar: açılış = ilk kayıt, kapanış = maç saatinden önceki son kayıt
for k, h in HG.items():
    s = [x for x in h['s'] if x[0] < h['t']]
    if not s: continue
    r = V.setdefault(k, dict(ev=h['ev'], dep=h['dep'], t=h['t'], lig=h.get('lig')))
    r.update(t=h['t'], lig=h.get('lig') or r.get('lig'))
    if 'ac' not in r: r['ac'] = [s[0][0]] + s[0][1:]
    # pazar bazında açılış: korner gibi bültene sonradan eklenen pazarlarda ilk görüldüğü kayıt (eksik alanlar doldurulur, var olan değişmez)
    ac = list(r['ac'])
    for j in range(1, max(len(x) for x in s)):
        if j >= len(ac): ac.append(None)
        if ac[j] is None: ac[j] = next((x[j] for x in s if len(x) > j and x[j]), None)
    r['ac'] = ac
    r['ka'] = [s[-1][0]] + s[-1][1:]
# 2) simülasyon ihtimali (maç öncesi son simülasyon) ve sonuç: sim_arsiv'deki kaydın Nesine/iddaa kimliği üzerinden
try: SA = json.load(open('af/sim_arsiv.json'))
except Exception: SA = {}
try: KG = json.load(open('af/karne_gun.json'))['maclar']
except Exception: KG = []
SON = {(m['ev'], m['dep']): m for m in KG}
for m in SA.values():
    n = m.get('nes'); k = str(n['id']) if n else None
    if not k or k not in V: continue
    r = V[k]; u = m.get('ust') or {}; kor = (m.get('korner') or {}).get('ust') if isinstance(m.get('korner'), dict) else {}
    kor = kor or {}
    r['sim'] = [m['ms'][0], m['ms'][1], m['ms'][2], u.get('2.5'), None if u.get('2.5') is None else 1 - u['2.5'], m.get('kg'), None if m.get('kg') is None else 1 - m['kg']] + \
               [x for b in ('8.5', '9.5', '10.5') for x in ((kor.get(b), None if kor.get(b) is None else 1 - kor[b]))]
    r['sim_lig'] = m.get('lig'); r['sim_ad'] = [m['ev'], m['dep']]
    # modelin ilk (oran hareketinden önceki) beklentisi: maç başlamadan ilk görüldüğünde bir kez yazılır, sonra değişmez
    if 'sim_ac' not in r and r.get('t', '') > now and not r.get('sonuc'):
        r['sim_ac'] = list(r['sim']); r['sim_ac_ts'] = now
    s = SON.get((m['ev'], m['dep']))
    if s and s.get('skor'): r['sonuc'] = dict(skor=s['skor'], iy=s.get('iy'), kor=s.get('kor'))
def tuttu(r, i):
    s = r.get('sonuc')
    if not s: return None
    H, A = map(int, s['skor'].split('-')); T = H + A; c = s.get('kor')
    f = [H > A, H == A, H < A, T > 2.5, T < 2.5, H > 0 and A > 0, not (H > 0 and A > 0)]
    if i < 7: return int(f[i])
    if c is None: return None
    b = (8.5, 9.5, 10.5)[(i - 7) // 2]; return int(c > b if (i - 7) % 2 == 0 else c < b)
# 3) tüm iddaa maçları için sonuç: Nesine canlı skor servisi (iddaa kodu ile birebir)
try: IS = json.load(open('af/iddaa_sonuc.json'))
except Exception: IS = {}
for k, r in V.items():
    s = IS.get(k)
    if s and s.get('skor'):
        r['sonuc'] = dict(skor=s['skor'], iy=s.get('iy'), kor=s.get('kor') if s.get('kor') is not None else (r.get('sonuc') or {}).get('kor'))
        r['lig'] = r.get('lig') or s.get('lig')
for r in V.values():
    if r.get('sonuc'): r['w'] = [tuttu(r, i) for i in range(len(AD))]
json.dump(V, open(DB, 'w'), ensure_ascii=False, separators=(',', ':'))
# 3) özet: her seçimde oran hareketi grubu (kapanış/açılış - 1) x tutma, kapanış oranıyla ve açılış oranıyla getiri
BANT = [('≤ −8%', -9, -.08), ('−8 / −3%', -.08, -.03), ('±3%', -.03, .03), ('+3 / +8%', .03, .08), ('≥ +8%', .08, 9)]
def o(x, j): return x[j] if x and len(x) > j else None
oz = {}
for i, ad in enumerate(AD):
    satir = {}
    for b, a, z in BANT:
        L = [r for r in V.values() if r.get('w') and r['w'][i] is not None and o(r.get('ac'), i + 1) and o(r.get('ka'), i + 1) and a <= r['ka'][i + 1] / r['ac'][i + 1] - 1 < z]
        if not L: continue
        n = len(L); w = sum(r['w'][i] for r in L)
        satir[b] = dict(n=n, t=w, ka=round(sum(r['ka'][i + 1] for r in L) / n, 2), roi_ka=round(sum(r['ka'][i + 1] * r['w'][i] for r in L) / n - 1, 3),
                        roi_ac=round(sum(r['ac'][i + 1] * r['w'][i] for r in L) / n - 1, 3), ima=round(sum(1 / r['ka'][i + 1] for r in L) / n, 3))
    if satir: oz[ad] = satir
lig = collections.defaultdict(lambda: [0, 0])
for r in V.values():
    if r.get('w'): lig[r.get('sim_lig') or r.get('lig') or '?'][0] += 1
# model × oran hareketi: modelin açılıştaki görüşü (piyasadan olası mı buldu?) ile oranın gittiği yön ve sonuç
GRUP = [(0, 1, 2), (3, 4), (5, 6), (7, 8), (9, 10), (11, 12)]
def adil(od, i):
    g = next(G for G in GRUP if i in G); v = [o(od, j + 1) for j in g]
    if any(not x for x in v): return None
    return (1 / od[i + 1]) / sum(1 / x for x in v)
YON = [('oran düştü (≤ −3%)', -9, -.03), ('sabit (±3%)', -.03, .03), ('oran yükseldi (≥ +3%)', .03, 9)]
yon = {}
for i, ad in enumerate(AD):
    satir = {}
    for lehe in (1, 0):
        for b_, a_, z_ in YON:
            L = []
            for r in V.values():
                sa, ac, ka, w = r.get('sim_ac'), r.get('ac'), r.get('ka'), r.get('w')
                if not (sa and w and w[i] is not None and o(ac, i + 1) and o(ka, i + 1) and o(sa, i) is not None): continue
                f = adil(ac, i)
                if f is None or (sa[i] > f) != bool(lehe) or not (a_ <= ka[i + 1] / ac[i + 1] - 1 < z_): continue
                L.append(r)
            if not L: continue
            n = len(L); t = sum(r['w'][i] for r in L)
            satir[('model lehte · ' if lehe else 'model aleyhte · ') + b_] = dict(n=n, t=t, model=round(sum(r['sim_ac'][i] for r in L) / n, 3),
                ka=round(sum(r['ka'][i + 1] for r in L) / n, 2), roi_ka=round(sum(r['ka'][i + 1] * r['w'][i] for r in L) / n - 1, 3), roi_ac=round(sum(r['ac'][i + 1] * r['w'][i] for r in L) / n - 1, 3))
    if satir: yon[ad] = satir
ozet = dict(t=now, kayit=len(V), sonuclu=sum(1 for r in V.values() if r.get('sonuc')), bant=oz, yon=yon, model_ac=sum(1 for r in V.values() if r.get('sim_ac')), lig={k: v[0] for k, v in lig.items()})
json.dump(ozet, open('af/iddaa_db_ozet.json', 'w'), ensure_ascii=False, separators=(',', ':'))
print('iddaa veritabanı:', len(V), 'maç;', ozet['sonuclu'], 'sonuçlu')
