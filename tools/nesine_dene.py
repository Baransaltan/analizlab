"""Sonuç servisi arama: Nesine canlı skor / sonuç betiklerindeki API adresleri."""
import json, os, re, urllib.request, gzip
os.makedirs('af/nesine_dene', exist_ok=True)
H = {'User-Agent': 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1',
     'Accept': '*/*', 'Accept-Encoding': 'gzip', 'Referer': 'https://www.nesine.com/', 'Origin': 'https://www.nesine.com'}
def get(u):
    r = urllib.request.urlopen(urllib.request.Request(u, headers=H), timeout=40); b = r.read()
    return gzip.decompress(b) if b[:2] == b'\x1f\x8b' else b
rapor = {}
sayfa = get('https://www.nesine.com/iddaa/canli-skor/futbol').decode('utf-8', 'replace')
js = sorted(set(re.findall(r'(?:src)="(//cdnsc\.nesine\.com[^"]+\.js[^"]*)"', sayfa)))
rapor['js'] = js
adres = set()
for u in js:
    if not re.search(r'Livescore|Result|TimeScore|React|CCAll|CSAll', u): continue
    try: t = get('https:' + u).decode('utf-8', 'replace')
    except Exception as e: rapor[u] = str(e)[:100]; continue
    for m in re.findall(r'["\'`]((?:https?:)?//[a-z0-9.-]+\.nesine\.com/[^"\'`\s]{0,120})', t): adres.add(m)
    for m in re.findall(r'["\'`](/api/[^"\'`\s]{0,120})', t): adres.add(m)
    for m in re.findall(r'["\'`]([A-Za-z]*(?:Result|Score|Livescore|result|score)[A-Za-z/]*\?[^"\'`]{0,80})', t): adres.add(m)
rapor['adres'] = sorted(adres)[:300]
for m in re.findall(r'(https?://[a-z0-9.-]+\.nesine\.com[^"\'\s<]{0,100})', sayfa): adres.add(m)
rapor['sayfa_adres'] = sorted({m for m in re.findall(r'(https?://[a-z0-9.-]+\.nesine\.com[^"\'\s<]{0,100})', sayfa)})[:100]
json.dump(rapor, open('af/nesine_dene/rapor.json', 'w'), ensure_ascii=False, indent=1); print(json.dumps(rapor, ensure_ascii=False)[:3000])
