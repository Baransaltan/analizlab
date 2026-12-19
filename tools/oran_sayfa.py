"""Oran Analiz sayfasının GitHub Pages kopyası (oran/index.html).
claude.ai sayfa görüntüleyicisi iOS 26.2 altını desteklemediği için aynı sayfa buradan da yayınlanır.
Girdi: oran/base.json (tam güncellemenin ürettiği temel veri: maçlar, öneriler, basketbol),
       oran/src/template.txt ve oran/src/build.txt (artifact'taki kopyalarla aynı).
build.txt GitHub'daki güncel sim/karne/iddaa verisini çekip sayfaya gömer."""
import json, os, subprocess, sys, tempfile
K = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
O = os.path.join(K, 'oran')
tmp = tempfile.mkdtemp() + '/'
try: print(subprocess.run([sys.executable, os.path.join(K, 'tools/gunun_listesi.py')], capture_output=True, text=True, timeout=120).stdout[-300:])
except Exception as e: print('günün listesi kurulamadı', e)
D = json.load(open(os.path.join(O, 'base.json')))
try: D['gl'] = json.load(open(os.path.join(K, 'af/gunun_listesi.json')))
except Exception: pass
try: print(subprocess.run([sys.executable, os.path.join(K, 'tools/value/calistir.py')], capture_output=True, text=True, timeout=300).stdout[-300:])
except Exception as e: print('value kurulamadı', e)
try: D['val'] = json.load(open(os.path.join(K, 'af/value.json'))); D['val']['calisma'] = json.load(open(os.path.join(K, 'af/value_calisma.json')))
except Exception: pass
json.dump(D, open(tmp + 'data.json', 'w'), ensure_ascii=False)
t = open(os.path.join(O, 'src/template.txt')).read()
open(tmp + 'template.html', 'w').write(t)
b = open(os.path.join(O, 'src/build.txt')).read().replace('/home/claude/app/', tmp)
open(tmp + 'build.py', 'w').write(b)
r = subprocess.run([sys.executable, tmp + 'build.py'], capture_output=True, text=True, cwd=tmp)
print(r.stdout[-1200:], r.stderr[-1200:])
h = tmp + 'index.html'
if r.returncode or not os.path.exists(h) or os.path.getsize(h) < 500000:
    print('SAYFA OLUSTURULAMADI'); sys.exit(1)
s = open(h).read()
ek = ('<meta name="apple-mobile-web-app-capable" content="yes">'
      '<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">'
      '<meta name="apple-mobile-web-app-title" content="Oran Analiz">'
      '<link rel="apple-touch-icon" href="../icon-192.png">'
      '<meta name="robots" content="noindex">')
s = s.replace('<head>', '<head>' + ek, 1) if '<head>' in s else ek + s
open(os.path.join(O, 'index.html'), 'w').write(s)
print('oran/index.html', len(s))
