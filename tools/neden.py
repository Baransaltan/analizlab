"""Günlük karne: sonuçlanan her seçim için "neden tuttu / neden tutmadı".
Yalnız ölçülen maç verisine bakar (tahmin yürütmez): futbolda xG, şut, isabetli şut, korner, kart; NBA'de üçlük isabeti;
EuroLeague'de ve ilk yarı handikaplarında çizgiye uzaklık ve çeyrekler. Etiketler:
  hak      hak ederek tuttu          sans     şansla tuttu (maçın verisi seçimi desteklemiyordu)
  sanssiz  şanssız kaçtı (veri seçimi destekliyordu)   okuma    yanlış okuma (maç beklenenden farklı oynandı)
  dis      dış etken (kırmızı kart, uzatma)            orta     iki tarafa da dönebilirdi
Eşikler football-data arşivinden (16.333 maç, 2024-26): şut <22 olan maçların %48'i, 26+ olanların %73'ü 8.5 korneri geçti;
xG 1,9 altı maçların %24'ü, 3,1 üstünün %77'si 2.5 gol üstü bitti.
Çıktı: seçimin içine c['neden'] = {e: etiket, m: metin, f: çizgiye fark, d: [[ad, beklenen, gerçek], ...], tam: istatistik geldi mi}"""
import csv, glob, json, os, re, datetime as dt
K = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_c = {}

def J(p, d=None):
    if p not in _c:
        try: _c[p] = json.load(open(os.path.join(K, p)))
        except Exception: _c[p] = d
    return _c[p]
def num(v):
    try: return float(v)
    except Exception: return None
def tr(v, k=1): return (f'{v:.{k}f}' if k else f'{round(v)}').replace('.', ',')
def gun(s): return dt.date.fromisoformat(s[:10])
def yakin(a, b, g=1): return abs((gun(a) - gun(b)).days) <= g

def fd():
    """bu sezonun football-data istatistikleri: (ev, dep) -> [maçlar]"""
    if 'fd' in _c: return _c['fd']
    R = {}; F = glob.glob(os.path.join(K, 'af/fd/*_[0-9][0-9][0-9][0-9].csv')); son = max((f[-8:-4] for f in F), default='')
    for p in F:
        if p[-8:-4] != son: continue
        for r in csv.DictReader(open(p, encoding='utf-8-sig', errors='ignore')):
            if not r.get('HomeTeam') or num(r.get('FTHG')) is None: continue
            x = r['Date'].split('/'); d = f"{x[2] if len(x[2]) == 4 else '20' + x[2]}-{x[1]}-{x[0]}"
            g = lambda a, b: [num(r.get(a)), num(r.get(b))]
            R.setdefault((r['HomeTeam'], r['AwayTeam']), []).append(dict(d=d, g=g('FTHG', 'FTAG'), hg=g('HTHG', 'HTAG'), x=g('HxG', 'AxG'), s=g('HS', 'AS'), st=g('HST', 'AST'), c=g('HC', 'AC'), rk=g('HR', 'AR')))
    _c['fd'] = R; return R
def uefa():
    if 'uefa' not in _c:
        R = {}
        for v in (J('af/uefa/maclar.json', {}) or {}).values():
            if v.get('durum') != 'post' or not v.get('g'): continue
            c = v.get('c') or [None, None]
            if not any(c): c = [None, None]
            R.setdefault((v['h'], v['a']), []).append(dict(d=v['t'][:10], g=v['g'], hg=v.get('hg') or [None] * 2, x=[None, None], s=v.get('s') or [None] * 2, st=v.get('st') or [None] * 2, c=c, rk=v.get('rk') or [None] * 2))
        _c['uefa'] = R
    return _c['uefa']
def istat(c):
    for R in (fd(), uefa()):
        for m in R.get((c['ev'], c['dep']), []):
            if yakin(m['d'], c['t']): return m
def hizli(c):
    """football-data gelene kadar: karne dosyasındaki skor / ilk yarı / korner"""
    for m in (J('af/karne_gun.json', {}) or {}).get('maclar', []):
        if m.get('ev') == c['ev'] and m.get('dep') == c['dep'] and yakin(m['d'], c['t']) and m.get('skor'):
            return dict(g=[float(x) for x in m['skor'].split('-')], kor=num(m.get('kor')))
def beklenti(c):
    """maçtan önceki son simülasyon"""
    for k, m in (J('af/sim_arsiv.json', {}) or {}).items():
        if m.get('ev') == c['ev'] and m.get('dep') == c['dep'] and yakin(m['tarih'], c['t']): return m
def hareket(c):
    """seçim listeye girdikten sonra iddaa oranı nereye gitti (kapanış)"""
    i = {'MS 1': 1, 'MS 2': 3, '2.5 Üst': 4, '2.5 Alt': 5, 'KG Var': 6, 'KG Yok': 7, 'Korner 8.5 Üst': 8, 'Korner 8.5 Alt': 9, 'Korner 9.5 Üst': 10, 'Korner 9.5 Alt': 11, 'Korner 10.5 Üst': 12, 'Korner 10.5 Alt': 13}.get(c['s'])
    if not i: return None
    for v in (J('af/iddaa_db.json', {}) or {}).values():
        ad = v.get('sim_ad')
        if ad and ad[0] == c['ev'] and ad[1] == c['dep'] and yakin(v['t'], c['t']):
            ka = v.get('ka') or []; return ka[i] if len(ka) > i else None

def genel(c, m, h, b, g, ss, so, xg, tam):
    """KG, 2.5 Alt ve diğer korner çizgileri: destek = maç verisi seçimin yönünü destekledi mi (True / False / None = ortada)"""
    w, s = c['w'], c['s']; D = []; top = int(g[0] + g[1]); l = (b or {}).get('l')
    if c['k'] == 'kor':
        kor = sum(m['c']) if m and None not in m['c'] else (h or {}).get('kor')
        if kor is None: return None
        _, cz, y = s.split(); ust = y == 'Üst'; f = (kor - float(cz)) * (1 if ust else -1); e = sum(((b or {}).get('korner') or {}).get('e') or [0])
        D.append(['Korner', round(e, 1) if e else None, int(kor)]); t = f'{int(kor)} korner çıktı, çizgi {cz}.'.replace('.5', ',5'); ne = None; iyi = None
        if ss is not None: D.append(['Şut', None, int(ss)]); ne = f'{int(ss)} şut'; iyi = ust if ss >= 26 else (not ust) if ss < 22 else None
    elif c['k'] == 'kg':
        var = s == 'KG Var'; f = (min(g) - .5) * (1 if var else -1); D.append(['Skor', None, f'{int(g[0])}–{int(g[1])}'])
        sus = [a for a, x in zip((c['ev'], c['dep']), g) if x == 0]; t = 'İki takım da gol attı.' if not sus else ' ve '.join(sus) + ' gol atamadı.'; ne = None; iyi = None
        z = min(xg) if xg else None
        if z is not None: D.append(['Zayıf taraf xG', None, round(z, 1)]); ne = f'zayıf tarafın xG değeri {tr(z)}'; iyi = var if z >= 1.1 else (not var) if z <= .6 else None
        elif m and None not in m['st']: z = min(m['st']); D.append(['Zayıf taraf isabetli şut', None, int(z)]); ne = f'zayıf taraf {int(z)} isabetli şut'; iyi = var if z >= 4 else (not var) if z <= 2 else None
    else:
        f = 2.5 - top; D.append(['Gol', round(sum(l), 1) if l else None, top]); t = f'{top} gol oldu' + (f', beklenti {tr(sum(l))} idi.' if l else '.'); ne = None; iyi = None
        if xg: T = sum(xg); D.append(['xG', None, round(T, 1)]); ne = f'toplam xG {tr(T)}'; iyi = True if T <= 1.9 else False if T >= 3.1 else None
        elif so is not None: D.append(['İsabetli şut', None, int(so)]); ne = f'{int(so)} isabetli şut'; iyi = True if so <= 6 else False if so >= 10 else None
    if ne is None: return dict(e=('hak' if w else 'orta'), m=t + ' Şut verisi gelince neden kesinleşecek.', f=f, d=D, tam=0)
    et = ('sans' if iyi is False else 'hak') if w else ('sanssiz' if iyi else 'okuma' if iyi is False else 'orta')
    t += {'hak': f' Maçın verisi de seçime aykırı değildi ({ne}).', 'sans': f' Maçın verisi seçimi desteklemiyordu ({ne}).', 'sanssiz': f' Maçın verisi seçimi destekliyordu ({ne}), sonuç gelmedi.',
          'okuma': f' Maç beklenenden farklı oynandı ({ne}).', 'orta': f' İki tarafa da dönebilirdi ({ne}).'}[et]
    return dict(e=et, m=t, f=f, d=D, tam=tam)

def futbol(c):
    m = istat(c); h = hizli(c) if not m else None; b = beklenti(c); w = c['w']; tam = 1 if m else 0
    g = (m or h or {}).get('g')
    if not g or g[0] is None: return None
    D = []; top = g[0] + g[1]
    ss = sum(m['s']) if m and None not in m['s'] else None; so = sum(m['st']) if m and None not in m['st'] else None
    xg = m['x'] if m and None not in m['x'] else None
    if c['k'] == 'kg' or c['s'] == '2.5 Alt' or (c['k'] == 'kor' and c['s'] != 'Korner 8.5 Üst'): return genel(c, m, h, b, g, ss, so, xg, tam)
    if c['k'] == 'kor':
        kor = sum(m['c']) if m and None not in m['c'] else (h or {}).get('kor')
        if kor is None: return None
        kor = int(kor); f = kor - 8.5; e = sum((b.get('korner') or {}).get('e') or [0]) if b else 0
        D.append(['Korner', round(e, 1) if e else None, kor])
        t = f'{kor} korner çıktı' + (f' (9 yeterdi)' if f > 0 else f', {9 - kor} eksik kaldı') + (f'; beklenti {tr(e)} idi.' if e else '.')
        if ss is None: return dict(e=('hak' if w else 'orta'), m=t + (' Şut verisi gelince neden kesinleşecek.' if not tam else ''), f=f, d=D, tam=tam)
        D.append(['Şut', None, int(ss)])
        if w: et = 'sans' if ss < 22 else 'hak'
        else: et = 'sanssiz' if ss >= 26 else 'okuma' if ss < 22 else 'orta'
        t += {'hak': f' Maçta {int(ss)} şut vardı; tempo seçimi destekledi.', 'sans': f' Yalnız {int(ss)} şutla geldi; bu kadar az şutlu maçların yarıdan azı bu sınırı geçer.',
              'sanssiz': f' {int(ss)} şut atıldı; bu kadar şutlu maçların ~%73\'ü sınırı geçer, bu kez geçmedi.', 'okuma': f' Maçta yalnız {int(ss)} şut vardı: tempo beklenenden düşük kaldı.',
              'orta': f' {int(ss)} şutla ortalama bir maçtı' + ('; iki tarafa da dönebilirdi.' if kor >= 7 else ', şutlar kornere dönmedi.')}[et]
        return dict(e=et, m=t, f=f, d=D, tam=tam)
    l = (b or {}).get('l')
    if c['k'] == 'u25':
        f = top - 2.5; e = sum(l) if l else None; D.append(['Gol', round(e, 1) if e else None, int(top)])
        t = f'{int(top)} gol oldu' + (f', beklenti {tr(e)} idi.' if e else '.')
        if xg:
            T = sum(xg); D.append(['xG', None, round(T, 1)]); iyi, kotu, ne = T >= 3.1, T <= 1.9, f'toplam xG {tr(T)}'
        elif so is not None: D.append(['İsabetli şut', None, int(so)]); iyi, kotu, ne = so >= 10, so <= 6, f'{int(so)} isabetli şut'
        else: return dict(e=('hak' if w else 'orta'), m=t + ' Şut verisi gelince neden kesinleşecek.', f=f, d=D, tam=0)
        if w: et = 'sans' if kotu else 'hak'
        else: et = 'sanssiz' if iyi else 'okuma' if kotu else 'orta'
        t += {'hak': f' Pozisyonlar da golü destekledi ({ne}).', 'sans': f' Pozisyon azdı ({ne}); goller fırsattan çok bitiricilikle geldi.', 'sanssiz': f' Pozisyon vardı ({ne}), gol olmadı.',
              'okuma': f' Pozisyon az üretildi ({ne}): maç beklenenden kapalı geçti.', 'orta': f' {ne[0].upper() + ne[1:]}: iki tarafa da dönebilirdi.'}[et]
        return dict(e=et, m=t, f=f, d=D, tam=tam)
    i = 0 if c['s'] == 'MS 1' else 1; f = g[i] - g[1 - i]; ad = (c['ev'], c['dep'])[i]
    t = f'{ad} {int(f)} farkla kazandı.' if w else (f'{ad} berabere kaldı.' if f == 0 else f'{ad} {int(-f)} farkla kaybetti.')
    D.append(['Fark', round(l[i] - l[1 - i], 1) if l else None, int(f)])
    rk = m['rk'] if m and None not in m['rk'] else None
    if xg: a, r = xg[i], xg[1 - i]; D.append(['xG', None, f'{tr(a)}–{tr(r)}']); iyi, kotu, ne = a - r >= .5, a - r <= -.3, f'xG {tr(a)}–{tr(r)}'
    elif m and None not in m['st']: a, r = m['st'][i], m['st'][1 - i]; D.append(['İsabetli şut', None, f'{int(a)}–{int(r)}']); iyi, kotu, ne = a - r >= 3, a - r <= -2, f'isabetli şut {int(a)}–{int(r)}'
    else: return dict(e=('hak' if w else 'orta'), m=t + ' Şut verisi gelince neden kesinleşecek.', f=f, d=D, tam=0)
    if not w and rk and rk[i] > 0 and not rk[1 - i]: et = 'dis'
    elif w: et = 'sans' if kotu else 'hak'
    else: et = 'sanssiz' if iyi else 'okuma' if kotu else 'orta'
    t += {'hak': f' Oyunda da geride değildi ({ne}).', 'sans': f' Ama pozisyonlarda gerideydi ({ne}).', 'sanssiz': f' Pozisyonlarda açık üstündü ({ne}), sonucu alamadı.', 'okuma': f' Oyunda da geride kaldı ({ne}).',
          'orta': f' Maç dengeli geçti ({ne}).', 'dis': f' Seçilen takım kırmızı kart gördü ({ne}).'}[et]
    return dict(e=et, m=t, f=f, d=D, tam=tam)

def kutu(c):
    """NBA kutu istatistiği + takımların o güne kadarki üçlük yüzdesi"""
    F = sorted(glob.glob(os.path.join(K, 'af/nba_box_*.json')))
    if not F: return None
    B = J(os.path.relpath(F[-1], K), []) or []
    x = next((r for r in B if r[1] == c['ev'] and r[2] == c['dep'] and yakin(r[0], c['t'])), None)
    if not x: return None
    def yuzde(t):
        a = b = 0
        for r in B:
            if r[0] >= x[0]: continue
            for i in (1, 2):
                if r[i] == t: a += r[i + 2]['fg3m']; b += r[i + 2]['fg3a']
        return a / b if b >= 150 else .36
    return x[3], x[4], yuzde(c['ev']), yuzde(c['dep'])
def bas_kayit(c):
    for v in (J('hat/src/bask_rec.txt', {}) or {}).values():
        if v.get('ev') == c['ev'] and v.get('dep') == c['dep'] and yakin(v['t'], c['t']) and v.get('res'): return v
def basket(c):
    v = bas_kayit(c)
    if not v: return None
    fin, q, w = v['res']['fin'], v['res'].get('q'), c['w']; uz = sum(v['res'].get('ot') or []) > 0
    iy = c['s'].startswith('İlk yarı'); m = re.search(r'handikap: (.+) ([+-][\d.]+)$', c['s'], re.I)
    if m: ad, cz = m[1], float(m[2])
    elif c['s'].endswith(' kazanır'): ad, cz = c['s'][:-8], 0.0
    else: return None
    i = 0 if ad == c['ev'] else 1; ks = lambda t: ' '.join(t.split()[-2:]) if t.endswith('Blazers') else t.split()[-1] if v['lig'] == 'NBA' else t
    p = [q[0][0] + q[1][0], q[0][1] + q[1][1]] if iy and q else fin
    fark = p[i] - p[1 - i]; f = fark + cz; bek = v.get('fark'); D = []
    if bek is not None: bek = (bek if i == 0 else -bek) * (.5 if iy else 1)
    D.append(['İY farkı' if iy else 'Fark', round(bek, 1) if bek is not None else None, int(fark)])
    don = 'ilk yarıyı' if iy else 'maçı'
    t = f'{ks(ad)} {don} ' + (f'{fark} önde bitirdi' if fark > 0 else f'{-fark} geride bitirdi' if fark < 0 else 'eşit bitirdi')
    t += f', çizgiyi {tr(abs(f))} sayıyla ' + ('geçti.' if w else 'kaçırdı.') if cz else '.'
    kb = kutu(c) if v['lig'] == 'NBA' and not iy else None
    if kb:
        S = [kb[0], kb[1]]; Y = [kb[2], kb[3]]; L = [3 * (S[j]['fg3m'] - Y[j] * S[j]['fg3a']) for j in (0, 1)]
        duz = f - (L[i] - L[1 - i]); j = max((0, 1), key=lambda j: abs(L[j])); T = (c['ev'], c['dep'])[j]
        D.append([f'{ks(T)} üçlük %', round(100 * Y[j]), round(100 * S[j]['fg3m'] / max(1, S[j]['fg3a']))])
        uc = lambda j: f"{ks((c['ev'], c['dep'])[j])} {int(S[j]['fg3m'])}/{int(S[j]['fg3a'])} (ortalaması %{round(100 * Y[j])})"
        u = f' Üçlükler: {uc(j)}, {uc(1 - j)}.'
        if w: et = 'sans' if duz < 0 else 'hak'
        else: et = 'dis' if uz and abs(f) <= 6 else 'sanssiz' if duz > 0 else 'orta' if abs(f) <= 3 else 'okuma'
        t += {'hak': ' Üçlük şansı çıkarılınca da çizgi geçiliyor.', 'sans': u + ' Ortalamalarında atsalar çizgi geçilmiyordu.', 'sanssiz': u + ' Ortalamalarında atsalar seçim tutuyordu.',
              'orta': ' Kıl payı; iki tarafa da dönebilirdi.', 'okuma': ' Üçlük şansı çıkarılınca da çizgi geçilmiyor: maç beklenenden farklı oynandı.', 'dis': ' Maç uzatmaya gitti.'}[et]
        return dict(e=et, m=t, f=f, d=D, tam=1)
    if w: et = 'sans' if abs(f) <= 1.5 else 'hak'
    else: et = 'dis' if uz and not iy and abs(f) <= 6 else 'orta' if abs(f) <= 3 else 'okuma'
    if q and not iy:
        z = [a[i] - a[1 - i] for a in q]; n = (max if w else min)(range(4), key=lambda j: z[j])
        if (z[n] > 0) == bool(w) and z[n]: t += f" Farkı {n + 1}. çeyrek belirledi ({q[n][i]}–{q[n][1 - i]})."
    elif q: t += f' Çeyrekler: {q[0][i]}–{q[0][1 - i]} ve {q[1][i]}–{q[1][1 - i]}.'
    t += {'hak': '', 'sans': ' Kıl payı geldi.', 'orta': ' Kıl payı; iki tarafa da dönebilirdi.', 'okuma': ' Maç beklenenden farklı oynandı.', 'dis': ' Maç uzatmaya gitti.'}[et]
    return dict(e=et, m=t, f=f, d=D, tam=1 if v['lig'] != 'NBA' or iy else 0)

def ekle(c, simdi):
    """sonuçlanan seçime nedenini yazar; istatistik sonradan gelirse 12 gün boyunca yeniler"""
    if c.get('w') is None: return
    n = c.get('neden')
    if n and (n.get('tam') or (simdi - dt.datetime.fromisoformat(c['t'].replace('Z', '+00:00'))).days > 12): return
    try: y = basket(c) if c['spor'] == 'bk' else futbol(c)
    except Exception as e: print('neden yazılamadı', c['ev'], c['dep'], e); y = None
    if not y: return
    if c['spor'] == 'fb' and c.get('ka') is None:
        o = hareket(c)
        if o: c['ka'] = o
    c['neden'] = y
