# Oran kullanmayan maç simülasyonu: takım güçleri (gol, xG, korner, kart) -> Monte Carlo
import csv, glob, os, json, math, datetime as dt, numpy as np, sys
LIG={'E0':'İngiltere Premier Lig','E1':'İngiltere Championship','E2':'İng League One','E3':'İng League Two','EC':'İng National',
'SC0':'İskoçya Premiership','SP1':'İspanya La Liga','SP2':'İspanya La Liga 2','I1':'İtalya Serie A','I2':'İtalya Serie B',
'D1':'Almanya Bundesliga','D2':'Almanya 2. Bundesliga','F1':'Fransa Ligue 1','F2':'Fransa Ligue 2','N1':'Hollanda Eredivisie',
'B1':'Belçika Pro Lig','P1':'Portekiz Liga','T1':'Türkiye Süper Lig','G1':'Yunanistan Süper Lig'}
def num(v):
    try: return float(v)
    except: return None
def pdate(s):
    for f in ('%d/%m/%Y','%d/%m/%y'):
        try: return dt.datetime.strptime(s,f).date()
        except: pass
def oran(r):
    """maç öncesi ortalama oranlardan marjsız piyasa olasılıkları (MS ve 2.5 Üst); yoksa None"""
    g=lambda *k: next((v for v in (num(r.get(x)) for x in k) if v and v>1), None)
    h,d,a=g('AvgH','B365H'),g('AvgD','B365D'),g('AvgA','B365A'); o,u=g('Avg>2.5','B365>2.5'),g('Avg<2.5','B365<2.5')
    if not (h and d and a and o and u): return None
    s=1/h+1/d+1/a; t=1/o+1/u
    return dict(ms=[1/h/s,1/d/s,1/a/s],o25=(1/o)/t)
def zaman(d,saat):
    """football-data saati İngiltere yerel saatidir: UTC (ISO) ve Türkiye saati döndürür"""
    try:
        from zoneinfo import ZoneInfo
        hh,mm=map(int,saat.split(':')); ld=dt.datetime(d.year,d.month,d.day,hh,mm,tzinfo=ZoneInfo('Europe/London'))
        return ld.astimezone(dt.timezone.utc).strftime('%Y-%m-%dT%H:%MZ'), ld.astimezone(ZoneInfo('Europe/Istanbul')).strftime('%Y-%m-%dT%H:%M')
    except Exception: return None,None
def load(D='af/fd'):
    R={}
    for p in glob.glob(f'{D}/*_*.csv'):
        d,s=os.path.basename(p)[:-4].split('_')
        for r in csv.DictReader(open(p,encoding='utf-8-sig',errors='ignore')):
            if not r.get('HomeTeam') or num(r.get('FTHG')) is None: continue
            R.setdefault(d,[]).append(dict(d=pdate(r['Date']),h=r['HomeTeam'],a=r['AwayTeam'],
              g=(num(r['FTHG']),num(r['FTAG'])),hg=(num(r.get('HTHG')),num(r.get('HTAG'))),
              x=(num(r.get('HxG')),num(r.get('AxG'))),st=(num(r.get('HST')),num(r.get('AST'))),
              c=(num(r.get('HC')),num(r.get('AC'))),s=(num(r.get('HS')),num(r.get('AS'))),k=(num(r.get('HY')),num(r.get('AY'))),rk=(num(r.get('HR')),num(r.get('AR'))),od=oran(r)))
    for d in R: R[d].sort(key=lambda m:m['d'])
    return R
def fit(M, key, now, hl=150, lam=4.0):
    """log λ = μ + ev + hücum(takım) - savunma(rakip); zaman ağırlıklı, ridge ile ortalamaya çekilmiş"""
    rows=[m for m in M if m[key][0] is not None and m[key][1] is not None and m['d']<now]
    if len(rows)<60: return None
    T=sorted({m['h'] for m in rows}|{m['a'] for m in rows}); ix={t:i for i,t in enumerate(T)}; n=len(T)
    y=[];X=[];w=[]
    for m in rows:
        wt=0.5**((now-m['d']).days/hl)
        for side,(t,o) in enumerate(((m['h'],m['a']),(m['a'],m['h']))):
            v=m[key][side]
            if key=='k': v=v+2*(m['rk'][side] or 0)
            X.append((1-side,ix[t],ix[o])); y.append(v); w.append(wt)
    y=np.array(y);w=np.array(w); P=np.zeros(2+2*n); P[0]=math.log(max(y.mean(),.05))
    hi=np.array([x[0] for x in X]); ti=np.array([x[1] for x in X]); oi=np.array([x[2] for x in X])
    for it in range(120):   # sönümlü Newton (poisson GLM, ridge)
        eta=P[0]+P[1]*hi+P[2+ti]-P[2+n+oi]; mu=np.exp(eta); r=w*(y-mu); h=w*mu
        g=np.zeros_like(P); H=np.zeros_like(P)
        g[0]=r.sum(); H[0]=h.sum(); g[1]=(r*hi).sum(); H[1]=(h*hi).sum()
        np.add.at(g,2+ti,r); np.add.at(H,2+ti,h); np.add.at(g,2+n+oi,-r); np.add.at(H,2+n+oi,h)
        g[2:]-=lam*P[2:]; H[2:]+=lam
        P+=0.5*np.clip(g/np.maximum(H,1e-9),-0.5,0.5)
    disp=float(np.sum(w*(y-mu)**2/np.maximum(mu,1e-9))/np.sum(w))   # aşırı yayılım (>1 => negatif binom)
    return dict(P=P,ix=ix,n=n,disp=max(1.0,disp))
def lam(F,h,a):
    if not F or h not in F['ix'] or a not in F['ix']: return None
    P,ix,n=F['P'],F['ix'],F['n']
    return (math.exp(P[0]+P[1]+P[2+ix[h]]-P[2+n+ix[a]]), math.exp(P[0]+P[2+ix[a]]-P[2+n+ix[h]]))
def draw(rng,l,disp,N):
    if disp<=1.05: return rng.poisson(l,N)
    k=l/(disp-1); return rng.poisson(rng.gamma(k,l/k,N))
def models(M,now):
    F={k:fit(M,k,now) for k in ('g','x','c','k','s')}
    past=[m for m in M if m['d']<now and m['c'][0] is not None and m['s'][0] is not None][-500:]
    F['cs']=sum(sum(m['c']) for m in past)/max(1,sum(sum(m['s']) for m in past))
    hs=[m['hg'][0]+m['hg'][1] for m in M if m['hg'][0] is not None and m['d']<now][-600:]; gs=[m['g'][0]+m['g'][1] for m in M if m['hg'][0] is not None and m['d']<now][-600:]
    F['ht']=sum(hs)/max(sum(gs),1)
    # lig ortalamaları (son 400 maç): toplam beklentiler buraya doğru çekilir
    P4=[m for m in M if m['d']<now][-400:]
    F['mg']=float(np.mean([m['g'][0]+m['g'][1] for m in P4])) if P4 else None
    Pc=[sum(m['c']) for m in P4 if m['c'][0] is not None]; F['mc']=float(np.mean(Pc)) if Pc else None
    Pk=[m['k'][0]+m['k'][1]+2*((m['rk'][0] or 0)+(m['rk'][1] or 0)) for m in P4 if m['k'][0] is not None]; F['mk']=float(np.mean(Pk)) if Pk else None
    return F
# Geriye dönük testle (2025-26'da ayarlanıp 2026-27'de doğrulandı) bulunan düzeltmeler:
# model maçların toplamını (gol/korner/kart) olduğundan ~2 kat farklı görüyordu (gerçek/tahmin eğimi 0.5-0.6),
# takımın gol atamama ihtimalini fazla veriyordu ve korner dağılımını fazla geniş tutuyordu.
AYAR=dict(gol_s=0.6,gol_z=0.94,kor_s=0.55,kor_sd=0.7,kor_d=1.25,kart_s=0.5,kart_d=1.3)
def cek(l,m,s,sd=1.0):
    """toplamı lig ortalamasına s oranında yaklaştır, taraf farkını sd ile ölçekle"""
    if not m: return l
    T=l[0]+l[1]; D=(l[0]-l[1])*sd; T2=m+s*(T-m); D2=D*T2/T if T>0 else 0
    return (max((T2+D2)/2,.05),max((T2-D2)/2,.05))
def golpmf(x,z):
    G=np.arange(13); p=np.exp(-x)*x**G/np.array([math.factorial(int(i)) for i in G]); p/=p.sum()
    q=p.copy(); q[0]*=z; q[1:]*=(1-q[0])/p[1:].sum(); return q
# Piyasa beslemesi (2 sezon testi: piyasadan çıkarılan gol beklentisi istatistik modelinden belirgin iyi; en iyi karışım ~%90 piyasa)
PIYASA_W=0.9
def _pz(l,z):
    a=golpmf(l[0],z);b=golpmf(l[1],z);M=np.outer(a,b);T=np.add.outer(np.arange(13),np.arange(13))
    return np.array([np.tril(M,-1).sum(),np.triu(M,1).sum(),M[T>2.5].sum()])
def piyasa_l(od,l0):
    """piyasanın MS ve 2.5 Üst olasılıklarını en iyi açıklayan (ev, dep) gol beklentisi (Gauss-Newton)"""
    hedef=np.array([od['ms'][0],od['ms'][2],od['o25']]); x=np.log(np.maximum(np.array(l0,float),.15))
    for _ in range(30):
        f=_pz(np.exp(x),AYAR['gol_z'])-hedef; J=np.zeros((3,2))
        for j in range(2):
            dx=np.zeros(2); dx[j]=1e-4; J[:,j]=(_pz(np.exp(x+dx),AYAR['gol_z'])-hedef-f)/1e-4
        st=np.linalg.lstsq(J,-f,rcond=None)[0]; x+=np.clip(st,-.5,.5)
        if np.abs(st).max()<1e-5: break
    return [float(v) for v in np.exp(x)]
def harman(ls,lm,w=None):
    w=PIYASA_W if w is None else w; ls,lm=np.array(ls),np.array(lm)
    T=np.exp(w*np.log(lm.sum())+(1-w)*np.log(ls.sum())); R=np.exp(w*np.log(lm[0]/lm[1])+(1-w)*np.log(ls[0]/ls[1]))
    return [float(T*R/(1+R)),float(T/(1+R))]
def simulate(F,h,a,N=20000,seed=1,od=None):
    lg=lam(F['g'],h,a); lx=lam(F['x'],h,a)
    if not lg: return None
    l=[(lg[i]+lx[i])/2 if lx else lg[i] for i in (0,1)]
    l=cek(l,F.get('mg'),AYAR['gol_s']); l_ist=[float(l[0]),float(l[1])]; l_piy=None
    if od:
        try: l_piy=piyasa_l(od,l); l=harman(l,l_piy)
        except Exception: l_piy=None
    rng=np.random.default_rng(seed); s=F['ht']; G=np.arange(13)
    H=rng.choice(G,N,p=golpmf(l[0],AYAR['gol_z']));A=rng.choice(G,N,p=golpmf(l[1],AYAR['gol_z']))
    H1=rng.binomial(H,s);A1=rng.binomial(A,s)
    T=H+A;p=lambda c:round(float(np.mean(c)),3)
    o=dict(l=[round(l[0],2),round(l[1],2)],ms=[p(H>A),p(H==A),p(H<A)],kg=p((H>0)&(A>0)),
      ust={str(b):p(T>b) for b in (0.5,1.5,2.5,3.5,4.5)},iy_ust={str(b):p(H1+A1>b) for b in (0.5,1.5,2.5)},
      iy=[p(H1>A1),p(H1==A1),p(H1<A1)],ev_ust={str(b):p(H>b) for b in (0.5,1.5,2.5)},dep_ust={str(b):p(A>b) for b in (0.5,1.5,2.5)},
      hnd={str(b):p(H-A>b) for b in (-1.5,-0.5,0.5,1.5)})
    o['l_ist']=[round(l_ist[0],2),round(l_ist[1],2)]
    if l_piy: o['l_piy']=[round(l_piy[0],2),round(l_piy[1],2)]; o['piy']=dict(ms=[round(x,3) for x in od['ms']],o25=round(od['o25'],3))
    o['aralik']={'0-1':p(T<=1),'2-3':p((T>=2)&(T<=3)),'4-5':p((T>=4)&(T<=5)),'6+':p(T>=6)}
    o['iy_e']=round(float(np.mean(H1+A1)),2)
    sk={};[sk.__setitem__(f'{i}-{j}',0) for i in range(6) for j in range(6)]
    for i in range(6):
        for j in range(6): sk[f'{i}-{j}']=float(np.mean((H==i)&(A==j)))
    o['skor']=[[k,round(v,3)] for k,v in sorted(sk.items(),key=lambda x:-x[1])[:5]]
    o['iyms']={f'{x}/{y}':p((np.sign(H1-A1)==sx)&(np.sign(H-A)==sy)) for x,sx in (('1',1),('X',0),('2',-1)) for y,sy in (('1',1),('X',0),('2',-1))}
    lc=lam(F['c'],h,a); ls_=lam(F['s'],h,a)
    if lc and ls_: lc=((lc[0]+F['cs']*ls_[0])/2,(lc[1]+F['cs']*ls_[1])/2)
    if lc: lc=cek(lc,F.get('mc'),AYAR['kor_s'],AYAR['kor_sd'])
    if lc:
        dc=AYAR['kor_d'];CH=draw(rng,lc[0],dc,N);CA=draw(rng,lc[1],dc,N);C=CH+CA
        o['korner']=dict(e=[round(lc[0],1),round(lc[1],1)],ust={str(b):p(C>b) for b in (7.5,8.5,9.5,10.5,11.5,12.5)},
          ev_ust={str(b):p(CH>b) for b in (3.5,4.5,5.5)},dep_ust={str(b):p(CA>b) for b in (3.5,4.5,5.5)},ev_fazla=p(CH>CA))
    lk=lam(F['k'],h,a)
    if lk: lk=cek(lk,F.get('mk'),AYAR['kart_s'])
    if lk:
        dk=AYAR['kart_d'];KH=draw(rng,lk[0],dk,N);KA=draw(rng,lk[1],dk,N);K=KH+KA
        o['kart']=dict(e=[round(lk[0],1),round(lk[1],1)],ust={str(b):p(K>b) for b in (2.5,3.5,4.5,5.5,6.5)})
    return o
if __name__=='__main__':
    R=load(); today=dt.date.today(); out=dict(t=dt.datetime.now(dt.timezone.utc).isoformat(timespec='minutes'),maclar=[])
    FX=[r for r in csv.DictReader(open('af/fd/fixtures.csv',encoding='utf-8-sig',errors='ignore')) if r.get('Div') in LIG]
    cache={}
    for r in FX:
        d=pdate(r['Date']); 
        if not d or d<today or d>today+dt.timedelta(days=6): continue
        dv=r['Div']
        if dv not in cache: cache[dv]=models(R.get(dv,[]),today)
        s=simulate(cache[dv],r['HomeTeam'],r['AwayTeam'],od=oran(r))
        if s:
            tu,ttr=zaman(d,r.get('Time',''))
            out['maclar'].append(dict(lig=LIG[dv],div=dv,tarih=d.isoformat(),saat=r.get('Time',''),t=tu,tr_tarih=ttr[:10] if ttr else d.isoformat(),tr_saat=ttr[11:16] if ttr else r.get('Time',''),ev=r['HomeTeam'],dep=r['AwayTeam'],**s))
    # yedek fikstür (ESPN): football-data'nın henüz yayımlamadığı maçlar; takım adları ligdeki football-data adlarıyla eşlenir
    try:
        import difflib, re, unicodedata
        from zoneinfo import ZoneInfo
        STOP={'fc','afc','cf','sc','ac','as','ss','ssc','us','cd','ud','sd','rc','rcd','fk','sk','sv','vfb','vfl','tsg','club','de','calcio','1','cfc','bc','ogc','stade','sp','sl','kaa','pfc','fsv','bsc','spvgg','sc'}
        AL={'nottm':'nottingham','man':'manchester','mgladbach':'monchengladbach','ein':'eintracht','wolves':'wolverhampton','sheffield weds':'sheffield wednesday','qpr':'queens park rangers','for sittard':'fortuna sittard','buyuksehyr':'basaksehir','la coruna':'deportivo','peterboro':'peterborough','west brom':'west bromwich','paris sg':'paris saint germain','ath madrid':'atletico madrid','ath bilbao':'athletic bilbao','sp lisbon':'sporting','sp braga':'braga','inter':'internazionale','heart of midlothian':'hearts','cologne':'koln','oh leuven':'oud heverlee leuven','amed sfk':'amedspor','erzurum bb':'erzurumspor','celta fortuna':'celta b','ii':'b'}
        def nrm(n):
            n=unicodedata.normalize('NFKD',n or '').encode('ascii','ignore').decode().lower().replace("'",'').replace('.',' ')
            for x,y in AL.items(): n=re.sub(r'\b'+x+r'\b',y,n)
            t=[x for x in re.split(r'[^a-z0-9]+',n) if x and x not in STOP];return ' '.join(t) or n
        def benz(a,b):
            a,b=nrm(a),nrm(b)
            if not a or not b: return 0
            if a==b: return 1
            if a in b or b in a: return .93
            return difflib.SequenceMatcher(None,a,b).ratio()
        var={(m['div'],m['ev'],m['dep']) for m in out['maclar']}
        ek=0
        for x in json.load(open('af/fd/fixtures_espn.json')):
            dv=x['div'];M=R.get(dv,[])
            if not M: continue
            takim=sorted({m['h'] for m in M[-400:]}|{m['a'] for m in M[-400:]})
            def esle(n):
                b=max(takim,key=lambda t:benz(n,t));return b if benz(n,b)>=.72 else None
            h,a=esle(x['ev']),esle(x['dep'])
            if not h or not a or h==a or (dv,h,a) in var: continue
            tu=dt.datetime.fromisoformat(x['t'].replace('Z','+00:00'))
            d=tu.astimezone(ZoneInfo('Europe/London')).date()
            if d<today or d>today+dt.timedelta(days=6): continue
            if dv not in cache: cache[dv]=models(R.get(dv,[]),today)
            s=simulate(cache[dv],h,a,od=x.get('od'))
            if not s: continue
            ttr=tu.astimezone(ZoneInfo('Europe/Istanbul'))
            out['maclar'].append(dict(lig=LIG[dv],div=dv,tarih=d.isoformat(),saat=tu.astimezone(ZoneInfo('Europe/London')).strftime('%H:%M'),t=tu.strftime('%Y-%m-%dT%H:%MZ'),tr_tarih=ttr.strftime('%Y-%m-%d'),tr_saat=ttr.strftime('%H:%M'),ev=h,dep=a,kaynak='ESPN',**s))
            var.add((dv,h,a));ek+=1
        print('ESPN yedek fikstürden',ek,'maç eklendi')
    except Exception as e: print('ESPN yedek fikstür kullanılamadı',e)
    # Avrupa kupaları (tools/uefa_sim.py çıktısı)
    try:
        U=json.load(open('af/uefa/usim.json'));out['maclar']+=U.get('maclar',[]);print('Avrupa kupası',len(U.get('maclar',[])),'maç eklendi')
    except Exception as e: print('Avrupa simülasyonu eklenemedi',e)
    try: out['karne']=json.load(open('af/sim_karne.json'))
    except Exception: pass
    try: out['guven']=json.load(open('af/sim_guven.json'))
    except Exception: pass
    json.dump(out,open('af/sim.json','w'),ensure_ascii=False); print(len(out['maclar']),'maç simüle edildi')
