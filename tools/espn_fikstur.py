"""Yedek fikstür: football-data fixtures.csv hafta sonu maçlarını geç (çoğu zaman Cuma) yayımlıyor.
ESPN'den simülasyon liglerinin önümüzdeki 6 günlük maçlarını ve maç öncesi oranlarını (varsa) çeker.
Çıktı af/fd/fixtures_espn.json: [{div, t (UTC), ev, dep, od:{ms:[..], o25}|None}] (ESPN takım adlarıyla; sim.py eşler)."""
import json, urllib.request, datetime as dt, math, time
import numpy as np
ESPN = {'E0': 'eng.1', 'E1': 'eng.2', 'E2': 'eng.3', 'E3': 'eng.4', 'EC': 'eng.5', 'SC0': 'sco.1', 'SP1': 'esp.1', 'SP2': 'esp.2',
        'I1': 'ita.1', 'I2': 'ita.2', 'D1': 'ger.1', 'D2': 'ger.2', 'F1': 'fra.1', 'F2': 'fra.2', 'N1': 'ned.1', 'B1': 'bel.1',
        'P1': 'por.1', 'T1': 'tur.1', 'G1': 'gre.1'}
def get(u):
    for i in range(3):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'}), timeout=30))
        except Exception: time.sleep(2)
    return None
def dec(ml):
    if isinstance(ml, str): ml = ml.replace('EVEN', '+100').replace('even', '+100')
    try: ml = float(ml)
    except Exception: return None
    return 1 + ml / 100 if ml > 0 else 1 + 100 / abs(ml) if ml < 0 else None
G = np.arange(13); FACT = np.array([math.factorial(int(k)) for k in G]); T = np.add.outer(G, G)
def pois(x): p = np.exp(-x) * x ** G / FACT; return p / p.sum()
def o25_from(line, po):
    """toplam çizgisi 2.5 değilse: o çizginin üst ihtimalini veren toplam gol beklentisinden 2.5 Üst ihtimali"""
    lo, hi = .3, 7.0
    for _ in range(50):
        m = (lo + hi) / 2; p = pois(m); P = np.convolve(p, [1])  # toplam gol ~ Poisson(m)
        up = p[np.arange(len(p)) > line].sum(); down = p[np.arange(len(p)) < line].sum()
        if up / (up + down) < po: lo = m
        else: hi = m
    p = pois((lo + hi) / 2); return float(p[3:].sum())
def oranlar(od):
    def ml(side):
        v = (od.get(side + 'TeamOdds') or {}).get('moneyLine') if side != 'draw' else (od.get('drawOdds') or {}).get('moneyLine')
        if v is None:
            x = ((od.get('moneyline') or {}).get(side) or {}); v = (x.get('close') or x.get('open') or {}).get('odds')
        return dec(v)
    def tot(side):
        v = od.get(side + 'Odds')
        if v is None:
            x = ((od.get('total') or {}).get(side) or {}); v = (x.get('close') or x.get('open') or {}).get('odds')
        return dec(v)
    h, a, d = ml('home'), ml('away'), ml('draw')
    if not (h and a and d): return None
    s = 1 / h + 1 / d + 1 / a; ms = [1 / h / s, 1 / d / s, 1 / a / s]
    line, ov, un = od.get('overUnder'), tot('over'), tot('under')
    if not (line and ov and un): return None
    po = (1 / ov) / (1 / ov + 1 / un); line = float(line)
    o25 = po if abs(line - 2.5) < 1e-6 else o25_from(line, po)
    return dict(ms=ms, o25=o25)
if __name__ == '__main__':
    now = dt.datetime.now(dt.timezone.utc); out = []
    bas, son = now.date(), now.date() + dt.timedelta(days=6)
    for dv, lg in ESPN.items():
      for k in range(7):                       # gün gün (tarih aralığı sorgusu boş dönüyor)
        gun = bas + dt.timedelta(days=k)
        j = get(f'https://site.api.espn.com/apis/site/v2/sports/soccer/{lg}/scoreboard?dates={gun:%Y%m%d}')
        for ev in (j or {}).get('events', []):
            c = ev['competitions'][0]
            if c['status']['type'].get('state') != 'pre': continue
            hm = next(x for x in c['competitors'] if x['homeAway'] == 'home'); aw = next(x for x in c['competitors'] if x['homeAway'] == 'away')
            od = None
            try: od = oranlar((c.get('odds') or [None])[0] or {})
            except Exception: od = None
            out.append(dict(div=dv, t=ev['date'], ev=hm['team']['displayName'], dep=aw['team']['displayName'], od=od))
    out = list({(x['div'], x['ev'], x['dep']): x for x in out}.values())
    json.dump(out, open('af/fd/fixtures_espn.json', 'w'), ensure_ascii=False)
    print('ESPN fikstür', len(out), 'oranlı', sum(1 for x in out if x['od']))
