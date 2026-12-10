# Simülasyon barem karnesi: her maç için maç öncesi son simülasyonun verdiği ihtimaller (her baremde olası taraf)
# sonuçla karşılaştırılır. Maç öncesi kayıtlar af/sim_arsiv.json'da birikir (git geçmişinden de doldurulur).
# Çıktı af/karne_gun.json: son 7 günün maçları, her baremde [grup, etiket, ihtimal, tuttu(1/0/null)].
import json, os, re, sys, subprocess, unicodedata, difflib, datetime as dt
sys.path.insert(0, 'tools')
from sim import load as fload, models, simulate

AF = 'af/sim_arsiv.json'; OUT = 'af/karne_gun.json'; GUN = 7
now = dt.datetime.now(dt.timezone.utc)

def kickoff(m):
    if m.get('t'): return dt.datetime.fromisoformat(m['t'].replace('Z', '+00:00'))
    return dt.datetime.fromisoformat(m['tarih'] + 'T' + (m.get('saat') or '12:00')).replace(tzinfo=dt.timezone.utc)

def key(m): return f"{m['tarih']}|{m['ev']}|{m['dep']}"

try: A = json.load(open(AF))
except Exception: A = {}

def ekle(S, zaman):
    """zaman: bu simülasyonun yayınlandığı an; yalnızca başlamamış maçlar alınır, en geç kayıt kalır"""
    for m in (S or {}).get('maclar', []):
        try: t = kickoff(m)
        except Exception: continue
        if zaman >= t: continue
        k = key(m); eski = A.get(k)
        if eski and eski.get('_z', '') > zaman.isoformat(): continue
        A[k] = dict(m, _z=zaman.isoformat(), _t=t.isoformat())

# 1) git geçmişindeki simülasyonlar (son 10 gün) ve güncel dosya
try:
    out = subprocess.run(['git', 'log', '--since=10 days ago', '--format=%H %cI', '--', 'af/sim.json'], capture_output=True, text=True).stdout.split('\n')
    for ln in out[::-1]:
        if not ln.strip(): continue
        h, z = ln.split(' ', 1)
        try: S = json.loads(subprocess.run(['git', 'show', f'{h}:af/sim.json'], capture_output=True, text=True).stdout)
        except Exception: continue
        ekle(S, dt.datetime.fromisoformat(z).astimezone(dt.timezone.utc))
except Exception as e: print('git geçmişi okunamadı', e)
try:
    S = json.load(open('af/sim.json'))
    ekle(S, dt.datetime.fromisoformat(S['t'].replace('Z', '+00:00')) if S.get('t') else now)
except Exception as e: print('sim.json okunamadı', e)
sinir = (now - dt.timedelta(days=21)).isoformat()
A = {k: v for k, v in A.items() if v['_t'] >= sinir}
json.dump(A, open(AF, 'w'), ensure_ascii=False)

# 2) sonuçlar: football-data (gol, ilk yarı, korner, kart), yoksa ESPN (gol, korner)
FR = {}; FDV = fload()
for dv, M in FDV.items():
    for r in M: FR[(str(r['d']), r['h'], r['a'], )] = dict(r, dv=dv)
MC = {}
def oranli(m, r):
    """Oranlarla beslenme 8 Aralık'ta başladı; daha önceki maçlar aynı oranlı modelle geriye dönük yeniden hesaplanır
    (yalnızca maç öncesi veri ve maç öncesi ortalama oranlar kullanılır)"""
    if m.get('l_piy'): return m, 'canli'
    if not r or not r.get('od') or not r.get('dv'): return None, None
    k = (r['dv'], r['d'])
    if k not in MC: MC[k] = models(FDV[r['dv']], r['d'])
    try: s_ = simulate(MC[k], m['ev'], m['dep'], od=r['od'])
    except Exception: s_ = None
    return (dict(m, **s_), 'geri') if s_ else (None, None)
STOP = {'fc','afc','cf','sc','ac','as','ss','ssc','us','cd','ud','sd','rc','rcd','fk','sk','bk','sv','vfb','vfl','tsg','club','de','calcio','fsv','1','cfc','bc','ogc','stade','real','sporting','athletic','united','city','sp','ath'}
AL = {'nottm':'nottingham','mgladbach':'monchengladbach','man':'manchester','ein':'eintracht','wolves':'wolverhampton','qpr':'queens park rangers','sheffield weds':'sheffield wednesday','for sittard':'fortuna sittard','buyuksehyr':'basaksehir','la coruna':'deportivo','peterboro':'peterborough'}
def norm(n):
    n = unicodedata.normalize('NFKD', n or '').encode('ascii', 'ignore').decode().lower().replace("'", '')
    for a, b in AL.items(): n = re.sub(r'\b' + a + r'\b', b, n)
    t = [x for x in re.split(r'[^a-z0-9]+', n) if x and x not in STOP]
    return ' '.join(t) or n
def ben(a, b):
    a, b = norm(a), norm(b)
    if not a or not b: return 0
    if a in b or b in a: return .95
    return difflib.SequenceMatcher(None, a, b).ratio()
try: ES = json.load(open('af/fb_sonuc.json'))
except Exception: ES = []
def num(x):
    try: return float(x)
    except Exception: return None
def espn(m):
    t = dt.datetime.fromisoformat(m['_t'])
    best = None
    for r in ES:
        if 'FULL' not in (r.get('durum') or '') and 'FINAL' not in (r.get('durum') or ''): continue
        try: tr = dt.datetime.fromisoformat(r['tarih'].replace('Z', '+00:00'))
        except Exception: continue
        if abs((tr - t).total_seconds()) > 30 * 3600: continue
        s1, s2 = ben(m['ev'], r['ev']), ben(m['dep'], r['dep'])
        if ((s1 >= .6 and s2 >= .6) or (max(s1, s2) >= .9 and min(s1, s2) >= .4)) and (best is None or s1 + s2 > best[0]): best = (s1 + s2, r)
    if not best: return None
    r = best[1]; g = (num(r['ev_gol']), num(r['dep_gol']))
    if None in g: return None
    c = (num((r.get('ev_stat') or {}).get('wonCorners')), num((r.get('dep_stat') or {}).get('wonCorners')))
    return dict(g=g, hg=(None, None), c=c if None not in c else (None, None), k=(None, None), rk=(None, None))
try: UA = json.load(open('af/uefa/maclar.json'))
except Exception: UA = {}
def uefa_sonuc(m):
    e = UA.get(m.get('espn_id') or '')
    if not e:
        e = next((x for x in UA.values() if x.get('h') == m['ev'] and x.get('a') == m['dep'] and x.get('t', '')[:10] == m.get('t', '')[:10]), None)
    if not e or not e.get('g') or e['g'][0] is None: return None
    t = lambda k: tuple(e.get(k) or (None, None))
    c = t('c') if e.get('c') and (e['c'][0] or 0) + (e['c'][1] or 0) > 0 else (None, None)
    k = t('k') if e.get('s') and (e['s'][0] or 0) + (e['s'][1] or 0) > 0 else (None, None)
    return dict(g=tuple(e['g']), hg=t('hg'), c=c, k=k, rk=t('rk'))
def sonuc(m):
    if m.get('div') == 'UEFA': return uefa_sonuc(m)
    r = FR.get((m['tarih'], m['ev'], m['dep']))
    if not r:
        d0 = dt.date.fromisoformat(m['tarih'])
        for dd in (-1, 1):
            r = FR.get((str(d0 + dt.timedelta(days=dd)), m['ev'], m['dep']))
            if r: break
    return r or espn(m)

# 3) baremler: her baremde simülasyonun olası gördüğü taraf ve ihtimali
def baremler(m, r):
    H, Aw = r['g']; T = H + Aw; B = []
    def add(g, lab, p, w): B.append([g, lab, round(p, 3), None if w is None else int(bool(w))])
    ms = m['ms']; i = max(range(3), key=lambda j: ms[j]); res = 0 if H > Aw else 1 if H == Aw else 2
    add('Maç sonucu', 'MS ' + '1X2'[i], ms[i], i == res)
    cs = {'1X': ms[0] + ms[1], 'X2': ms[1] + ms[2], '12': ms[0] + ms[2]}; c = max(cs, key=cs.get)
    add('Çifte şans', 'ÇŞ ' + c, cs[c], {'1X': H >= Aw, 'X2': Aw >= H, '12': H != Aw}[c])
    for b in ('1.5', '2.5', '3.5'):
        p = m['ust'].get(b)
        if p is None: continue
        u = p >= .5; add('Gol ' + b, f"{b} {'Üst' if u else 'Alt'}", p if u else 1 - p, (T > float(b)) == u)
    kg = m['kg']; v = kg >= .5; add('KG', 'KG ' + ('Var' if v else 'Yok'), kg if v else 1 - kg, (H > 0 and Aw > 0) == v)
    hg = r.get('hg') or (None, None)
    for b in ('0.5', '1.5'):
        p = (m.get('iy_ust') or {}).get(b)
        if p is None: continue
        u = p >= .5; add('İY ' + b, f"İY {b} {'Üst' if u else 'Alt'}", p if u else 1 - p, None if hg[0] is None else (hg[0] + hg[1] > float(b)) == u)
    if m.get('iy'):
        iy = m['iy']; j = max(range(3), key=lambda x: iy[x])
        add('İY sonucu', 'İY ' + '1X2'[j], iy[j], None if hg[0] is None else j == (0 if hg[0] > hg[1] else 1 if hg[0] == hg[1] else 2))
    for sd, U, nm in ((0, m.get('ev_ust'), m['ev']), (1, m.get('dep_ust'), m['dep'])):
        for b in ('0.5', '1.5'):
            p = (U or {}).get(b)
            if p is None: continue
            u = p >= .5; add('Takım gol ' + b, f"{nm} {b} {'Üst' if u else 'Alt'}", p if u else 1 - p, (r['g'][sd] > float(b)) == u)
    k = m.get('korner')
    if isinstance(k, dict):
        cc = r.get('c') or (None, None)
        for b in ('8.5', '9.5', '10.5'):
            p = k['ust'].get(b)
            if p is None: continue
            u = p >= .5; add('Korner ' + b, f"Korner {b} {'Üst' if u else 'Alt'}", p if u else 1 - p, None if cc[0] is None else (cc[0] + cc[1] > float(b)) == u)
    kt = m.get('kart')
    if isinstance(kt, dict):
        kk = r.get('k') or (None, None); rk = r.get('rk') or (None, None)
        top = None if kk[0] is None else kk[0] + kk[1] + 2 * ((rk[0] or 0) + (rk[1] or 0))
        for b in ('3.5', '4.5'):
            p = kt['ust'].get(b)
            if p is None: continue
            u = p >= .5; add('Kart ' + b, f"Kart {b} {'Üst' if u else 'Alt'}", p if u else 1 - p, None if top is None else (top > float(b)) == u)
    sk = m.get('skor') or []
    gs = f'{int(H)}-{int(Aw)}'
    if sk:
        add('Skor (en olası)', 'Skor ' + sk[0][0], sk[0][1], sk[0][0] == gs)
        add('Skor (ilk 3)', 'Skor ' + ' / '.join(s for s, _ in sk[:3]), sum(p for _, p in sk[:3]), gs in [s for s, _ in sk[:3]])
    return B

bas = (now - dt.timedelta(days=GUN)).isoformat()
L = []
for k, m in sorted(A.items(), key=lambda kv: kv[1]['_t']):
    if m['_t'] < bas or m['_t'] > (now - dt.timedelta(hours=2.2)).isoformat(): continue
    r = sonuc(m)
    if not r: continue
    mo, tur = oranli(m, r)
    tr = dt.datetime.fromisoformat(m['_t']).astimezone(dt.timezone(dt.timedelta(hours=3)))
    hg = r.get('hg') or (None, None); cc = r.get('c') or (None, None); kk = r.get('k') or (None, None)
    L.append(dict(d=tr.strftime('%Y-%m-%d'), s=tr.strftime('%H:%M'), lig=m['lig'], ev=m['ev'], dep=m['dep'],
                  skor=f"{int(r['g'][0])}-{int(r['g'][1])}", iy=None if hg[0] is None else f'{int(hg[0])}-{int(hg[1])}',
                  kor=None if cc[0] is None else int(cc[0] + cc[1]), kart=None if kk[0] is None else int(kk[0] + kk[1]),
                  b=baremler(mo, r) if mo else baremler(m, r), b0=None if tur == 'canli' else baremler(m, r), oran=1 if mo else 0, tur=tur or 'oransiz'))
bek = sum(1 for m in A.values() if bas <= m['_t'] <= (now - dt.timedelta(hours=2.2)).isoformat()) - len(L)
json.dump(dict(t=now.strftime('%Y-%m-%dT%H:%MZ'), gun=GUN, bekleyen=bek, maclar=L), open(OUT, 'w'), ensure_ascii=False, separators=(',', ':'))
n = sum(1 for x in L for b in x['b'] if b[3] is not None); w = sum(b[3] for x in L for b in x['b'] if b[3] is not None)
print('oranlı', sum(x['oran'] for x in L), 'geri', sum(x['tur']=='geri' for x in L));print('karne: maç', len(L), 'sonucu bekleyen', bek, 'barem', n, 'tutan', w)
