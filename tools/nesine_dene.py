"""Sonuç servisi arama 2: React canlı skor betiklerindeki API yolları."""
import json, os, re, urllib.request, gzip
os.makedirs('af/nesine_dene', exist_ok=True)
H = {'User-Agent': 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1', 'Accept': '*/*', 'Accept-Encoding': 'gzip', 'Referer': 'https://www.nesine.com/'}
def get(u):
    r = urllib.request.urlopen(urllib.request.Request(u, headers=H), timeout=40); b = r.read()
    return gzip.decompress(b) if b[:2] == b'\x1f\x8b' else b
rapor = {}
for ad in ('LiveScore', 'LiveScoreboard', 'NsnGlobalSocket', 'SinglePageApp', 'StatisticTeam', 'StatsAndBets'):
    u = f'https://cdnsc.nesine.com/10984021214/www/nsn-react/public/js/{ad}.min.js'
    try: t = get(u).decode('utf-8', 'replace')
    except Exception as e: rapor[ad] = str(e)[:100]; continue
    yol = set(re.findall(r'["\'`]((?:https?:)?//[a-z0-9.-]+\.(?:nesine|iddaa)\.com[^"\'`\s]{0,140})', t))
    yol |= set(re.findall(r'["\'`](/?(?:api|v\d)/[A-Za-z0-9_/.-]{3,100})', t))
    yol |= set(re.findall(r'["\'`]([A-Za-z0-9_/.-]*(?:[Rr]esult|[Ss]core|[Mm]atch[Ss]tat|[Ff]ixture)[A-Za-z0-9_/.-]*)["\'`]', t))
    rapor[ad] = dict(boyut=len(t), yol=sorted(y for y in yol if len(y) > 4)[:150])
json.dump(rapor, open('af/nesine_dene/rapor.json', 'w'), ensure_ascii=False, indent=1)
