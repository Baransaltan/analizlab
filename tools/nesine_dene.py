"""Nesine canlı skor: biten maçlar (sonuç kaynağı) örneği."""
import json, os, urllib.request, gzip
os.makedirs('af/nesine_dene', exist_ok=True)
H = {'User-Agent': 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1', 'Accept': 'application/json', 'Accept-Encoding': 'gzip', 'Referer': 'https://www.nesine.com/iddaa/canli-skor/futbol', 'Origin': 'https://www.nesine.com'}
r = urllib.request.urlopen(urllib.request.Request('https://ls.nesine.com/api/v2/LiveScore/GetUnliveMatches?sportType=1&date=2026-12-09', headers=H), timeout=60); b = r.read()
b = gzip.decompress(b) if b[:2] == b'\x1f\x8b' else b
open('af/nesine_dene/unlive.json', 'wb').write(b)
