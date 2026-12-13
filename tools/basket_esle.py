"""Basketbol simülasyonunu (af/bsim.json, oran kullanmayan model) iddaa.com baremleriyle eşleştirir.
Her maça m['idd'] eklenir: iddaa'nın gerçek baremi, oranı, marjsız piyasa olasılığı ve modelin aynı baremdeki olasılığı.
Modelin olasılığı simülasyon merdiveninden (top/fark/evs/deps/iy) normal dağılım uydurularak tam bareme taşınır.
Ayrıca af/basket_db.json'daki maça başlama öncesi son model olasılıkları yazılır (sonradan karne için)."""
import json, re, unicodedata, datetime as dt
from statistics import NormalDist
N = NormalDist()
def tok(s):
    s = unicodedata.normalize('NFKD', s or '').encode('ascii', 'ignore').decode().lower()
    return {w for w in re.split(r'[^a-z0-9]+', s) if len(w) >= 4}
def T(s): return dt.datetime.fromisoformat(s.replace('Z', '+00:00'))
def uydur(d):
    """{barem: P(üst)} merdiveninden ortalama ve sapma (z = (μ - L)/σ)"""
    P = [(float(k), v) for k, v in d.items() if 0.02 < v < 0.98]
    if len(P) < 3: return None
    Z = [(L, N.inv_cdf(v)) for L, v in P]; n = len(Z)
    mx = sum(L for L, _ in Z) / n; mz = sum(z for _, z in Z) / n
    b = sum((L - mx) * (z - mz) for L, z in Z) / max(1e-9, sum((L - mx) ** 2 for L, _ in Z))
    if b >= 0: return None
    sd = -1 / b; mu = mx + mz * sd
    return mu, sd
def pust(d, L):
    f = uydur(d)
    return None if not f else round(1 - N.cdf((L - f[0]) / f[1]), 3)
def marjsiz(a, b):
    if not a or not b: return None
    x, y = 1 / a, 1 / b; return [round(x / (x + y), 3), round(y / (x + y), 3)]
S = json.load(open('af/bsim.json'))
try: I = json.load(open('af/basket_iddaa.json'))
except Exception: I = dict(maclar=[])
try: DB = json.load(open('af/basket_db.json'))
except Exception: DB = {}
now = dt.datetime.now(dt.timezone.utc); n = 0
for m in S.get('maclar', []):
    m.pop('idd', None); tm = T(m['t']); a1, a2 = tok(m['ev']), tok(m['dep']); best = None
    for r in I.get('maclar', []):
        if r['lig'] != m['lig'] or abs((T(r['t']) - tm).total_seconds()) > 3 * 3600: continue
        s = len(a1 & tok(r['ev'])) + len(a2 & tok(r['dep']))
        if s >= 1 and (best is None or s > best[0]): best = (s, r)
    if not best: continue
    r = best[1]; rows = []
    def ekle(k, lab, line, o, mod):
        if mod is None: return
        rows.append(dict(k=k, lab=lab, line=line, o=o, piy=marjsiz(*o), mod=[round(mod, 3), round(1 - mod, 3)]))
    if r.get('ms'): ekle('ms', 'Maç sonucu', None, r['ms'][:2], m['ms'])
    if r.get('h') and r['h'][0] is not None and m.get('fark'):
        s_ = r['h'][0]; p = pust(m['fark'], -s_)
        ekle('h', 'Handikap', s_, r['h'][1:3], p)
    for k, lab, grid in (('top', 'Toplam sayı', 'top'), ('evt', 'Ev takımı sayı', 'evs'), ('dept', 'Deplasman takımı sayı', 'deps'), ('iyt', 'İlk yarı toplam', 'iy')):
        if r.get(k) and r[k][0] is not None and m.get(grid):
            ekle(k, lab, r[k][0], [r[k][2], r[k][1]], pust(m[grid], r[k][0]))   # [üst, alt]
    m['idd'] = dict(id=r['id'], ts=I.get('t'), ev=r['ev'], dep=r['dep'], rows=rows); n += 1
    d = DB.get(str(r['id']))
    if d is not None and tm > now:
        sm = {x['k']: dict(line=x['line'], mod=x['mod'], piy=x['piy']) for x in rows}; ts_ = now.strftime('%Y-%m-%dT%H:%MZ')
        d['sim'] = sm; d['sim_ts'] = ts_                       # maç öncesi son (kapanışa en yakın) model görüşü
        if 'sim_ac' not in d: d['sim_ac'] = sm; d['sim_ac_ts'] = ts_   # ilk görüş (oran/barem hareketinden önce), bir kez yazılır
json.dump(S, open('af/bsim.json', 'w'), ensure_ascii=False)
json.dump(DB, open('af/basket_db.json', 'w'), ensure_ascii=False, separators=(',', ':'))
print('iddaa baremi eşleşen basketbol maçı:', n, '/', len(S.get('maclar', [])))
