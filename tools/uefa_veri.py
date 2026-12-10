"""Avrupa kupaları veri arşivi (ESPN): Şampiyonlar Ligi, Avrupa Ligi, Konferans Ligi (ön elemeler dahil).
Her maç için skor, ilk yarı skoru, korner, şut, isabetli şut, kart ve maç öncesi oran (varsa) af/uefa/maclar.json'da birikir.
Kullanım: python3 tools/uefa_veri.py            -> son 10 gün sonuçlar + önümüzdeki 8 gün fikstür/oran
          python3 tools/uefa_veri.py 2024-07-01 -> o tarihten bugüne geçmiş doldurma"""
import json, os, sys, time, urllib.request, datetime as dt
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(__file__))
from espn_fikstur import oranlar
KUPA = {'uefa.champions': 'Şampiyonlar Ligi', 'uefa.europa': 'Avrupa Ligi', 'uefa.europa.conf': 'Konferans Ligi',
        'uefa.champions_qual': 'Şampiyonlar Ligi', 'uefa.europa_qual': 'Avrupa Ligi', 'uefa.europa.conf_qual': 'Konferans Ligi'}
OUT = 'af/uefa/maclar.json'
def get(u):
    for i in range(3):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'}), timeout=30))
        except Exception: time.sleep(1.5)
    return None
def num(x):
    try: return float(x)
    except Exception: return None
def gun_cek(arg):
    lg, gun = arg
    j = get(f'https://site.api.espn.com/apis/site/v2/sports/soccer/{lg}/scoreboard?dates={gun:%Y%m%d}')
    return lg, (j or {}).get('events', [])
def detay(arg):
    lg, eid = arg
    s = get(f'https://site.api.espn.com/apis/site/v2/sports/soccer/{lg}/summary?event={eid}') or {}
    r = {}
    try:
        for t in s['boxscore']['teams']:
            st = {x['name']: x.get('displayValue') for x in t.get('statistics', [])}
            r[t.get('homeAway') or ''] = st
    except Exception: pass
    hg = {}
    try:
        for c in s['header']['competitions'][0]['competitors']:
            ls = c.get('linescores') or []
            if ls: hg[c['homeAway']] = num(ls[0].get('displayValue', ls[0].get('value')))
    except Exception: pass
    od = None
    try: od = oranlar((s.get('pickcenter') or s.get('odds') or [None])[0] or {})
    except Exception: od = None
    return eid, r, hg, od
if __name__ == '__main__':
    os.makedirs('af/uefa', exist_ok=True)
    A = json.load(open(OUT)) if os.path.exists(OUT) else {}
    bugun = dt.datetime.now(dt.timezone.utc).date()
    if len(sys.argv) > 1: bas, son = dt.date.fromisoformat(sys.argv[1]), bugun
    else: bas, son = bugun - dt.timedelta(days=10), bugun + dt.timedelta(days=8)
    isler = [(lg, bas + dt.timedelta(days=k)) for lg in KUPA for k in range((son - bas).days + 1)]
    with ThreadPoolExecutor(8) as ex: sonuc = list(ex.map(gun_cek, isler))
    simdi = dt.datetime.now(dt.timezone.utc).isoformat(); detaylar = []
    for lg, evs in sonuc:
        for ev in evs:
            c = ev['competitions'][0]; durum = c['status']['type'].get('state')
            hm = next(x for x in c['competitors'] if x['homeAway'] == 'home'); aw = next(x for x in c['competitors'] if x['homeAway'] == 'away')
            e = A.get(ev['id'], {})
            e.update(kupa=KUPA[lg], lg=lg, t=ev['date'], h=hm['team']['displayName'], a=aw['team']['displayName'], durum=durum)
            if durum == 'pre':            # maç öncesi oran: başlamadan önceki son görüntü saklanır
                try: od = oranlar((c.get('odds') or [None])[0] or {})
                except Exception: od = None
                if od: e['od'] = od; e['od_z'] = simdi
            elif durum == 'post' and c['status']['type'].get('completed'):
                e['g'] = [num(hm.get('score')), num(aw.get('score'))]
                if 'c' not in e: detaylar.append((lg, ev['id']))
            A[ev['id']] = e
    with ThreadPoolExecutor(8) as ex: D = list(ex.map(detay, detaylar))
    for eid, st, hg, od in D:
        e = A[eid]; h, a = st.get('home', {}), st.get('away', {})
        e['c'] = [num(h.get('wonCorners')), num(a.get('wonCorners'))]; e['s'] = [num(h.get('totalShots')), num(a.get('totalShots'))]
        e['st'] = [num(h.get('shotsOnTarget')), num(a.get('shotsOnTarget'))]
        e['k'] = [num(h.get('yellowCards')), num(a.get('yellowCards'))]; e['rk'] = [num(h.get('redCards')), num(a.get('redCards'))]
        e['hg'] = [hg.get('home'), hg.get('away')]
        if od and 'od' not in e: e['od'] = od; e['od_kaynak'] = 'kapanış'
    json.dump(A, open(OUT, 'w'), ensure_ascii=False, separators=(',', ':'))
    bit = [e for e in A.values() if e.get('g')]
    print('Avrupa arşivi:', len(A), 'maç;', len(bit), 'sonuçlu;', sum(1 for e in bit if e.get('c') and e['c'][0] is not None), 'kornerli;',
          sum(1 for e in A.values() if e.get('od')), 'oranlı; bu turda detay', len(D))
