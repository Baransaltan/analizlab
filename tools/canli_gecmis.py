"""ESPN maç anlatımından geçmiş maçların dakika dakika olay listesi (canlı motor testi için).
Olay: [dakika, takım(0 ev/1 dep), tür] tür: G gol, S isabetli şut (kurtarılan), O isabetsiz, B engellenen, C korner, R kırmızı."""
import json,urllib.request,datetime as dt,re,time,os,sys
from concurrent.futures import ThreadPoolExecutor
LIG=['eng.1','eng.2','eng.3','eng.4','eng.5','ger.1','ger.2','ita.1','ita.2','esp.1','esp.2','fra.1','fra.2','ned.1','por.1','tur.1','sco.1','bel.1','gre.1']
API='https://site.api.espn.com/apis/site/v2/sports/soccer/'
def get(u):
    for i in range(3):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=30))
        except Exception: time.sleep(1+i)
    return None
def dk(s):
    m=re.match(r"(\d+)'?(?:\+(\d+))?",str(s or ''));return (int(m.group(1)),int(m.group(2) or 0)) if m else None
def isle(lg,ev):
    s=get(f"{API}{lg}/summary?event={ev['id']}")
    if not s: return None
    c=s['header']['competitions'][0];h=next(x for x in c['competitors'] if x['homeAway']=='home');a=next(x for x in c['competitors'] if x['homeAway']=='away')
    H,A=h['team']['displayName'],a['team']['displayName'];olay=[];yari=1;son=(0,0)
    def takim(txt):
        for m in re.findall(r'\(([^)]+)\)',txt):
            if m==H: return 0
            if m==A: return 1
        return None
    for x in s.get('commentary') or []:
        txt=x.get('text') or '';tp=((x.get('play') or {}).get('type') or {}).get('text','');d=dk((x.get('time') or {}).get('displayValue'))
        if 'Second Half begins' in txt: yari=2
        if 'First Half ends' in txt: olay.append([45,-1,'HT',son[0],son[1]]);continue
        if not d: continue
        t=d[0]+d[1] if yari==1 else max(46,d[0]+d[1]) if d[0]>=45 else d[0]+d[1]
        if tp.startswith('Goal') or txt.startswith('Goal!') or txt.startswith('Own Goal'):
            m=re.search(r'Goal!? .*?(\d+), .*?(\d+)\.',txt)
            sc=re.search(re.escape(H)+r' (\d+), '+re.escape(A)+r' (\d+)',txt)
            if sc:
                yeni=(int(sc.group(1)),int(sc.group(2)));tm=0 if yeni[0]>son[0] else 1;son=yeni;olay.append([t,tm,'G'])
        elif tp=='Shot On Target' or txt.startswith('Attempt saved'):
            tm=takim(txt);olay.append([t,tm,'S']) if tm is not None else None
        elif tp=='Shot Off Target' or txt.startswith('Attempt missed'):
            tm=takim(txt);olay.append([t,tm,'O']) if tm is not None else None
        elif tp=='Shot Blocked' or txt.startswith('Attempt blocked'):
            tm=takim(txt);olay.append([t,tm,'B']) if tm is not None else None
        elif txt.startswith('Corner,'):
            m=re.match(r'Corner,\s*(.+?)\.',txt);nm=m.group(1).strip() if m else '';olay.append([t,0 if nm==H else 1 if nm==A else None,'C'])
        elif 'Red Card' in tp or 'red card' in txt.lower() or 'Second yellow' in txt:
            tm=takim(txt) if takim(txt) is not None else (0 if H in txt else 1 if A in txt else None);olay.append([t,tm,'R']) if tm is not None else None
    olay=[o for o in olay if o[1] is not None]
    sk=(int(h.get('score') or 0),int(a.get('score') or 0))
    return dict(id=ev['id'],lig=lg,t=ev['date'],ev=H,dep=A,skor=sk,olay=olay,n_yorum=len(s.get('commentary') or []),gol_uyum=son==sk)
bas=dt.date(2026,8,1);bit=dt.date(2026,12,7);gunler=[bas+dt.timedelta(days=i) for i in range((bit-bas).days+1)]
evs=[]
def tablo(arg):
    lg,g=arg;d=get(f'{API}{lg}/scoreboard?dates={g:%Y%m%d}');return [(lg,e) for e in (d or {}).get('events',[]) if e['competitions'][0]['status']['type'].get('state')=='post']
with ThreadPoolExecutor(8) as ex:
    for r in ex.map(tablo,[(lg,g) for lg in LIG for g in gunler]): evs+=r
print('biten maç',len(evs));sys.stdout.flush()
out=[]
with ThreadPoolExecutor(8) as ex:
    for r in ex.map(lambda x:isle(*x),evs):
        if r: out.append(r)
os.makedirs('af',exist_ok=True);json.dump(out,open('af/canli_gecmis.json','w'),ensure_ascii=False,separators=(',',':'))
import collections
print('kaydedilen',len(out),'skor uyumlu',sum(o['gol_uyum'] for o in out),'anlatımı zengin (40+)',sum(o['n_yorum']>=40 for o in out))
print(collections.Counter(o['lig'] for o in out if o['n_yorum']>=40))
