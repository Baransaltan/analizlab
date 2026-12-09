# Basketbol simülasyonu barem karnesi (futboldaki karne_gun ile aynı mantık): maç öncesi son simülasyonun
# her ailede (toplam, handikap, İY toplam, takım sayıları) farklı zorluktaki çizgileri ve maç sonucu, sonuçla karşılaştırılır.
import json, sys, subprocess, datetime as dt
sys.path.insert(0, 'tools')
from bsim import load_nba, load_el

AF = 'af/bsim_arsiv.json'; OUT = 'af/bkarne_gun.json'; GUN = 7
now = dt.datetime.now(dt.timezone.utc)
def kickoff(m): return dt.datetime.fromisoformat(m['t'].replace('Z', '+00:00'))
try: A = json.load(open(AF))
except Exception: A = {}
def ekle(S, z):
    for m in (S or {}).get('maclar', []):
        try: t = kickoff(m)
        except Exception: continue
        if z >= t: continue
        k = f"{m['t']}|{m['ev']}|{m['dep']}"; e = A.get(k)
        if e and e.get('_z', '') > z.isoformat(): continue
        A[k] = dict(m, _z=z.isoformat(), _t=t.isoformat())
try:
    out = subprocess.run(['git', 'log', '--since=10 days ago', '--format=%H %cI', '--', 'af/bsim.json'], capture_output=True, text=True).stdout.split('\n')
    for ln in out[::-1]:
        if not ln.strip(): continue
        h, z = ln.split(' ', 1)
        try: S = json.loads(subprocess.run(['git', 'show', f'{h}:af/bsim.json'], capture_output=True, text=True).stdout)
        except Exception: continue
        ekle(S, dt.datetime.fromisoformat(z).astimezone(dt.timezone.utc))
except Exception as e: print('git geçmişi okunamadı', e)
try:
    S = json.load(open('af/bsim.json')); ekle(S, dt.datetime.fromisoformat(S['t'].replace('Z', '+00:00')) if S.get('t') else now)
except Exception as e: print('bsim.json okunamadı', e)
sinir = (now - dt.timedelta(days=21)).isoformat()
A = {k: v for k, v in A.items() if v['_t'] >= sinir}
json.dump(A, open(AF, 'w'), ensure_ascii=False)

BR = {}
for r in load_nba() + load_el(): BR.setdefault((r['h'], r['a']), []).append(r)
def sonuc(m):
    t = dt.datetime.fromisoformat(m['_t']).replace(tzinfo=None)
    L = [r for r in BR.get((m['ev'], m['dep']), []) if abs((r['t'] - t).total_seconds()) < 36 * 3600]
    return L[0] if L else None

HEDEF = (.75, .65, .55)   # her ailede olası tarafın ihtimali bu değerlere en yakın çizgiler (kolay, orta, zor)
def aile(B, grp, ad, D, deger, fark=False):
    if not D: return
    secilen = set()
    for h in HEDEF:
        best = None
        for k, p in D.items():
            for yon, q in ((1, p), (0, 1 - p)):
                if q < .5: continue
                d = abs(q - h)
                if best is None or d < best[0]: best = (d, k, yon, q)
        if not best or (best[1], best[2]) in secilen or best[0] > .06: continue
        secilen.add((best[1], best[2])); k, yon, q = best[1], best[2], best[3]; b = float(k)
        if fark:   # fark çizgisi: ev sahibi (ev - dep) > çizgi; çizgi -5.5 ise ev -5.5 handikapla kazanır demek
            lab = f"{ad[0]} {'+' if b < 0 else '−'}{abs(b)}" if yon else f"{ad[1]} {'−' if b < 0 else '+'}{abs(b)}"
        else: lab = f"{ad} {k} {'Üst' if yon else 'Alt'}"
        B.append([grp, lab, round(q, 3), None if deger is None or deger == b else int((deger > b) == bool(yon))])
def baremler(m, r):
    B = []; hs, as_ = r['hs'], r['as_']
    p = m['ms']; ev = p >= .5
    B.append(['Maç sonucu', (m['ev'] if ev else m['dep']) + ' kazanır', round(p if ev else 1 - p, 3), int((hs > as_) == ev)])
    aile(B, 'Handikap', (m['ev'], m['dep']), m.get('fark'), hs - as_, fark=True)
    aile(B, 'Toplam', 'Toplam', m.get('top'), hs + as_)
    h1 = r.get('h1'); a1 = r.get('a1')
    aile(B, 'İY toplam', 'İY toplam', m.get('iy'), None if h1 is None else h1 + a1)
    aile(B, 'Takım sayı', m['ev'] + ' sayı', m.get('evs'), hs)
    aile(B, 'Takım sayı', m['dep'] + ' sayı', m.get('deps'), as_)
    if m.get('iy_ms') and h1 is not None:
        P = m['iy_ms']; j = max(range(3), key=lambda x: P[x])
        B.append(['İY sonucu', 'İY ' + ('1X2'[j]), round(P[j], 3), int(j == (0 if h1 > a1 else 1 if h1 == a1 else 2))])
    return B

bas = (now - dt.timedelta(days=GUN)).isoformat(); son = (now - dt.timedelta(hours=3)).isoformat()
L = []; bek = 0
for k, m in sorted(A.items(), key=lambda kv: kv[1]['_t']):
    if not (bas <= m['_t'] <= son): continue
    r = sonuc(m)
    if not r: bek += 1; continue
    tr = dt.datetime.fromisoformat(m['_t']).astimezone(dt.timezone(dt.timedelta(hours=3)))
    L.append(dict(d=tr.strftime('%Y-%m-%d'), s=tr.strftime('%H:%M'), lig=m['lig'], ev=m['ev'], dep=m['dep'],
                  skor=f"{r['hs']}-{r['as_']}", iy=None if r.get('h1') is None else f"{r['h1']}-{r['a1']}",
                  top=r['hs'] + r['as_'], beklenen=[round(x, 1) for x in m.get('e', [])], b=baremler(m, r)))
json.dump(dict(t=now.strftime('%Y-%m-%dT%H:%MZ'), gun=GUN, bekleyen=bek, maclar=L), open(OUT, 'w'), ensure_ascii=False, separators=(',', ':'))
n = sum(1 for x in L for b in x['b'] if b[3] is not None); w = sum(b[3] for x in L for b in x['b'] if b[3] is not None)
print('basketbol karne: maç', len(L), 'bekleyen', bek, 'barem', n, 'tutan', w)
