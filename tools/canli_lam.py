"""Canlı motor için maç öncesi gol beklentileri (ESPN etkinlik kimliğine göre).
Kaynak önceliği: kendi simülasyonumuz (af/sim.json, piyasa beslemeli) > ESPN maç öncesi oranı (DraftKings).
Maç başladıktan sonra kayıt değiştirilmez (canlı oran maç öncesi beklentiye karışmasın)."""
import json,urllib.request,datetime as dt,math,re,unicodedata,difflib,os,time
import numpy as np
LIGLER={'eng.1':'Premier Lig','eng.2':'Championship','eng.3':'League One','eng.4':'League Two','eng.5':'National League','ger.1':'Bundesliga','ger.2':'2. Bundesliga',
 'ita.1':'Serie A','ita.2':'Serie B','esp.1':'La Liga','esp.2':'La Liga 2','fra.1':'Ligue 1','fra.2':'Ligue 2','ned.1':'Eredivisie','por.1':'Portekiz','tur.1':'Süper Lig',
 'sco.1':'İskoçya','bel.1':'Belçika','gre.1':'Yunanistan','uefa.champions':'Şampiyonlar Ligi','uefa.europa':'Avrupa Ligi','uefa.europa.conf':'Konferans Ligi'}
def get(u):
    for i in range(3):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=30))
        except Exception: time.sleep(2)
    return None
G=np.arange(13);FACT=np.array([math.factorial(int(k)) for k in G]);T=np.add.outer(G,G);Dm=np.subtract.outer(G,G)
def gp(x,z=.94):
    p=np.exp(-x)*x**G/FACT;p/=p.sum();q=p.copy();q[0]*=z;q[1:]*=(1-q[0])/p[1:].sum();return q
def dec(ml):
    if isinstance(ml,str): ml=ml.replace('EVEN','+100').replace('even','+100')
    try: ml=float(ml)
    except: return None
    return 1+ml/100 if ml>0 else 1+100/abs(ml) if ml<0 else None
def lam_from(h,d,a,line,ov,un):
    s=1/h+1/d+1/a;tg=[1/h/s,1/a/s];use_ou=bool(line and ov and un)
    if use_ou: t=1/ov+1/un;tg.append((1/ov)/t)
    x=np.log([1.4,1.1])
    for _ in range(40):
        def f(x):
            M=np.outer(gp(math.exp(x[0])),gp(math.exp(x[1])));r=[M[Dm>0].sum(),M[Dm<0].sum()]
            if use_ou:
                po=M[T>line].sum();pu=M[T<line].sum();r.append(po/(po+pu))
            return np.array(r)-np.array(tg)
        f0=f(x);J=np.zeros((len(f0),2))
        for j in range(2):
            y=x.copy();y[j]+=1e-4;J[:,j]=(f(y)-f0)/1e-4
        st=np.clip(np.linalg.lstsq(J,-f0,rcond=None)[0],-.5,.5);x=x+st
        if np.abs(st).max()<1e-6: break
    return [round(float(v),3) for v in np.exp(x)]
STOP={'fc','afc','cf','sc','ac','as','ss','ssc','us','cd','ud','sd','rc','rcd','fk','sk','sv','vfb','vfl','tsg','club','de','calcio','1','cfc','bc','ogc','stade','real','sporting','athletic','united','city','sp','ath','sl','kaa','pfc','nk','hnk','kf','kks','ac'}
def norm(n):
    n=unicodedata.normalize('NFKD',n or '').encode('ascii','ignore').decode().lower().replace("'",'')
    t=[x for x in re.split(r'[^a-z0-9]+',n) if x and x not in STOP];return ' '.join(t) or n
def ben(a,b):
    a,b=norm(a),norm(b)
    if not a or not b: return 0
    if a in b or b in a: return .95
    return difflib.SequenceMatcher(None,a,b).ratio()
SIM=json.load(open('af/sim.json')).get('maclar',[]) if os.path.exists('af/sim.json') else []
OUT='af/canli_lam.json';old=json.load(open(OUT)) if os.path.exists(OUT) else {}
now=dt.datetime.now(dt.timezone.utc);out={k:v for k,v in old.items() if v.get('t','')>(now-dt.timedelta(days=2)).isoformat()}
yeni=0;TANI={}
for lg,ad in LIGLER.items():
    for gun in (now.date(),now.date()+dt.timedelta(days=1)):
        j=get(f'https://site.api.espn.com/apis/site/v2/sports/soccer/{lg}/scoreboard?dates={gun:%Y%m%d}')
        for ev in (j or {}).get('events',[]):
            c=ev['competitions'][0];st=c['status']['type'].get('state')
            if st!='pre': continue        # yalnızca başlamamış maçlar (canlı oran karışmasın)
            hm=next(x for x in c['competitors'] if x['homeAway']=='home');aw=next(x for x in c['competitors'] if x['homeAway']=='away')
            e=dict(lig=ad,ligkod=lg,t=ev['date'],ev=hm['team']['displayName'],dep=aw['team']['displayName'],l=None,kor=None,kaynak=None)
            best=None
            for s in SIM:
                if abs((dt.date.fromisoformat((s.get('tr_tarih') or s['tarih'])[:10])-dt.date.fromisoformat(ev['date'][:10])).days)>1: continue
                a,b=ben(e['ev'],s['ev']),ben(e['dep'],s['dep'])
                if ((a>=.6 and b>=.6) or (max(a,b)>=.9 and min(a,b)>=.4)) and (best is None or a+b>best[0]): best=(a+b,s)
            if best:
                s=best[1];e['l']=s['l'];e['kor']=(s.get('korner') or {}).get('e');e['kaynak']='simülasyon'
            else:
                od=(c.get('odds') or [None])[0]
                if not od:
                    sm=get(f'https://site.api.espn.com/apis/site/v2/sports/soccer/{lg}/summary?event={ev["id"]}') or {};od=(sm.get('pickcenter') or sm.get('odds') or [None])[0]
                if od:
                    def ml(side):
                        v=(od.get(side+'TeamOdds') or {}).get('moneyLine') if side!='draw' else (od.get('drawOdds') or {}).get('moneyLine')
                        if v is None:
                            x=((od.get('moneyline') or {}).get(side) or {});v=(x.get('close') or x.get('open') or {}).get('odds')
                        return dec(v)
                    def tot(side):
                        v=od.get(side+'Odds')
                        if v is None:
                            x=((od.get('total') or {}).get(side) or {});v=(x.get('close') or x.get('open') or {}).get('odds')
                        return dec(v)
                    h,a_,d=ml('home'),ml('away'),ml('draw')
                    if h and a_ and d:
                        try: e['l']=lam_from(h,d,a_,od.get('overUnder'),tot('over'),tot('under'));e['kaynak']='ESPN oranı'
                        except Exception as ex: e['hata']=str(ex)[:100]
            if e['l']: out[ev['id']]=e;yeni+=1
            else: TANI.setdefault(lg,[]).append({'mac':e['ev']+' - '+e['dep'],'scoreboard_odds':bool(c.get('odds')),'odds_ornek':json.dumps((c.get('odds') or [None])[0],ensure_ascii=False)[:2500]})
json.dump(out,open(OUT,'w'),ensure_ascii=False);json.dump(TANI,open('af/canli_tani.json','w'),ensure_ascii=False,indent=1);print('kayıt',len(out),'güncellenen',yeni)
