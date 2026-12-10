"""Nesine bülteni: market türlerini çözmek için bilinen maçların tüm marketlerini döker."""
import json, os, urllib.request, gzip, collections
os.makedirs('af/nesine_dene', exist_ok=True)
H = {'User-Agent': 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1',
     'Accept': 'application/json', 'Accept-Encoding': 'gzip', 'Referer': 'https://www.nesine.com/', 'Origin': 'https://www.nesine.com'}
r = urllib.request.urlopen(urllib.request.Request('https://cdnbulten.nesine.com/api/bulten/getprebultenfull', headers=H), timeout=60); b = r.read()
if b[:2] == b'\x1f\x8b': b = gzip.decompress(b)
J = json.loads(b); sg = J['sg']; print(list(sg.keys())[:20])
EA = sg.get('EA', [])
ornek = [e for e in EA if any(k in (e.get('HN', '') + e.get('AN', '')) for k in ('Juventus', 'AZ Alkmaar', 'Leverkusen', 'Getafe', 'Kızılyıldız', 'Crvena', 'Red Star'))]
json.dump(ornek, open('af/nesine_dene/ornek.json', 'w'), ensure_ascii=False, indent=0)
mt = collections.defaultdict(lambda: dict(n=0, sov=collections.Counter(), oc=collections.Counter(), mst=collections.Counter(), mn=set()))
for e in EA:
    if e.get('TYPE') != 1: continue
    for m in e.get('MA', []):
        x = mt[m['MTID']]; x['n'] += 1; x['sov'][m.get('SOV')] += 1; x['oc'][len(m.get('OCA', []))] += 1; x['mst'][m.get('MST')] += 1
        if m.get('MN'): x['mn'].add(m['MN'])
out = {k: dict(n=v['n'], sov=dict(v['sov'].most_common(5)), oc=dict(v['oc']), mst=dict(v['mst'].most_common(3)), mn=sorted(v['mn'])[:3]) for k, v in sorted(mt.items(), key=lambda kv: -kv[1]['n'])}
json.dump(out, open('af/nesine_dene/marketler.json', 'w'), ensure_ascii=False, indent=0)
print('futbol etkinlik', sum(1 for e in EA if e.get('TYPE') == 1), 'örnek', len(ornek), 'market türü', len(out))
for k in ('MA', 'CA', 'MTD', 'MT'):
    if k in sg: print(k, str(sg[k])[:500])
json.dump({k: (v if not isinstance(v, list) else v[:3]) for k, v in sg.items() if k != 'EA'}, open('af/nesine_dene/sg_diger.json', 'w'), ensure_ascii=False, indent=0)
