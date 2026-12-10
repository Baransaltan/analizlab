"""Avrupa kupaları simülasyonu: af/uefa/maclar.json arşivinden takım güçleri (gol, korner, şut, kart; üç kupa birlikte,
son ~3 sezon, yavaş unutma) + ESPN maç öncesi oranlarıyla beslenme (%90 piyasa, yurt içi simülasyonla aynı yöntem).
Arşivde hiç maçı olmayan takım ortalama Avrupa takımı sayılır; o maçta beklenti neredeyse tamamen piyasadan gelir.
Çıktı af/uefa/usim.json (sim.json maç biçiminde); sim.py bunları simülasyon listesine ekler."""
import json, os, sys, datetime as dt
sys.path.insert(0, os.path.dirname(__file__))
import sim as S
from zoneinfo import ZoneInfo

def lam_ort(F, h, a):
    """takım arşivde yoksa etkisi 0 (ortalama takım) kabul edilir"""
    if not F: return None
    P, ix, n = F['P'], F['ix'], F['n']
    ah = P[2 + ix[h]] if h in ix else 0.0; dh = P[2 + n + ix[h]] if h in ix else 0.0
    aa = P[2 + ix[a]] if a in ix else 0.0; da = P[2 + n + ix[a]] if a in ix else 0.0
    import math
    return (math.exp(P[0] + P[1] + ah - da), math.exp(P[0] + aa - dh))
S.lam = lam_ort

def satirlar(A):
    M = []
    for e in A.values():
        if not e.get('g') or e['g'][0] is None: continue
        d = dt.datetime.fromisoformat(e['t'].replace('Z', '+00:00')).date()
        tup = lambda k: tuple(e.get(k) or (None, None))
        # ESPN eksik istatistiği 0 olarak yazıyor (özellikle ön elemeler): hepsi 0 ise veri yok say
        bos = lambda k: not e.get(k) or e[k][0] is None or (e[k][0] or 0) + (e[k][1] or 0) == 0
        if bos('c'): e = dict(e, c=None)
        if bos('s'): e = dict(e, s=None, st=None, k=None)
        M.append(dict(d=d, h=e['h'], a=e['a'], g=tuple(e['g']), hg=tup('hg'), x=(None, None), st=tup('st'), c=tup('c'), s=tup('s'),
                      k=tup('k'), rk=tuple(x or 0 for x in (e.get('rk') or (0, 0))), od=e.get('od')))
    M.sort(key=lambda m: m['d']); return M

if __name__ == '__main__':
    A = json.load(open('af/uefa/maclar.json'))
    M = satirlar(A); bugun = dt.date.today(); now = dt.datetime.now(dt.timezone.utc)
    # üç kupa tek havuz; Avrupa maçı seyrek olduğu için unutma yarı ömrü 365 gün
    F = {k: S.fit(M, k, bugun, hl=365) for k in ('g', 'x', 'c', 'k', 's')}
    base = S.models(M, bugun)
    for k in ('cs', 'ht', 'mg', 'mc', 'mk'): F[k] = base.get(k)
    out = []
    for eid, e in A.items():
        if e.get('durum') != 'pre': continue
        t = dt.datetime.fromisoformat(e['t'].replace('Z', '+00:00'))
        if t <= now or t > now + dt.timedelta(days=7): continue
        s = S.simulate(F, e['h'], e['a'], od=e.get('od'))
        if not s: continue
        ix = (F['g'] or {}).get('ix', {})
        ttr = t.astimezone(ZoneInfo('Europe/Istanbul')); tl = t.astimezone(ZoneInfo('Europe/London'))
        out.append(dict(lig=e['kupa'], div='UEFA', espn_id=eid, tarih=tl.date().isoformat(), saat=tl.strftime('%H:%M'), t=t.strftime('%Y-%m-%dT%H:%MZ'),
                        tr_tarih=ttr.strftime('%Y-%m-%d'), tr_saat=ttr.strftime('%H:%M'), ev=e['h'], dep=e['a'], kaynak='ESPN',
                        arsiv=[sum(1 for m in M if e['h'] in (m['h'], m['a'])), sum(1 for m in M if e['a'] in (m['h'], m['a']))], **s))
    out.sort(key=lambda m: m['t'])
    json.dump(dict(t=now.isoformat(timespec='minutes'), arsiv=len(M), maclar=out), open('af/uefa/usim.json', 'w'), ensure_ascii=False)
    print('Avrupa simülasyonu:', len(out), 'maç; arşiv', len(M), 'maç;', sum(1 for m in out if m.get('piy')), 'oranlı')
