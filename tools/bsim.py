# Basketbol simülasyonu (oran kullanmaz): takım hücum/savunma sayı güçleri -> ortak (korelasyonlu) skor simülasyonu
import json, math, datetime as dt, numpy as np, glob, sys
def T(s): return dt.datetime.fromisoformat(s.replace('Z','+00:00')).replace(tzinfo=None)
def load_nba():
    R=[]
    for f,start in (('af/nba_espn_2025-26.json','2025-10-21'),('af/nba_espn_2026-27.json','2026-10-20')):
        try: X=json.load(open(f))
        except Exception: continue
        for d,h,a,qh,qa,hs,as_ in X:
            if d[:10]<start or hs is None or not qh or len(qh)<4: continue
            R.append(dict(t=T(d),h=h,a=a,hs=hs,as_=as_,h1=qh[0]+qh[1],a1=qa[0]+qa[1],ot=hs-sum(qh[:4])))
    return sorted(R,key=lambda r:r['t'])
def load_el():
    R=[]
    for x in json.load(open('af/el_season.json'))['data']:
        if not x.get('played'): continue
        L,Rd=x['local'],x['road']; pl,pr=L['partials'],Rd['partials']
        try: R.append(dict(t=T(x['utcDate']),h=L['club']['name'],a=Rd['club']['name'],hs=L['score'],as_=Rd['score'],
              h1=pl['partials1']+pl['partials2'],a1=pr['partials1']+pr['partials2'],ot=L['score']-sum(pl[f'partials{i}'] for i in range(1,5))))
        except Exception: pass
    return sorted(R,key=lambda r:r['t'])
def fit(rows,now,hl=50,lam=6.0):
    rows=[r for r in rows if r['t']<now]
    if len(rows)<40: return None
    Tm=sorted({r['h'] for r in rows}|{r['a'] for r in rows}); ix={t:i for i,t in enumerate(Tm)}; n=len(Tm)
    p=2+2*n; A=np.zeros((p,p)); b=np.zeros(p); res=[]
    W=[0.5**((now-r['t']).days/hl) for r in rows]
    def vec(home,t,o):
        v=np.zeros(p); v[0]=1; v[1]=home; v[2+ix[t]]=1; v[2+n+ix[o]]=-1; return v
    for r,w in zip(rows,W):
        reg=lambda s,ot: s-ot*(1 if False else 0)
        for v,y in ((vec(1,r['h'],r['a']),r['hs']-max(r['ot'],0)),(vec(0,r['a'],r['h']),r['as_']-max(r['hs']-r['as_']+r['ot']-(r['hs']-r['as_']),0) if False else r['as_']-max(r['ot'],0)*(r['as_']/max(r['hs'],1)) )):
            A+=w*np.outer(v,v); b+=w*v*y
    R_=np.eye(p)*lam; R_[0,0]=R_[1,1]=0; P=np.linalg.solve(A+R_,b)
    E=[];H1=[];X=[]
    for r,w in zip(rows,W):
        if w<0.15: continue
        eh=vec(1,r['h'],r['a'])@P; ea=vec(0,r['a'],r['h'])@P
        E.append((r['hs']-max(r['ot'],0)-eh, r['as_']-max(r['ot'],0)*(r['as_']/max(r['hs'],1))-ea)); H1.append((r['h1'],r['a1'],r['hs']-max(r['ot'],0),r['as_']))
    E=np.array(E); cov=np.cov(E.T)*1.15
    H1=np.array(H1,float); sh=np.sum(H1[:,:2])/np.sum(H1[:,2:]); s1=np.std(np.r_[H1[:,0]-sh*H1[:,2],H1[:,1]-sh*H1[:,3]])
    ot=float(np.mean([r['ot']>0 for r in rows]))
    return dict(P=P,ix=ix,n=n,cov=cov,sh=sh,s1=s1,mu=float(P[0]))
def sim(F,h,a,N=20000,seed=3):
    if not F or h not in F['ix'] or a not in F['ix']: return None
    P,ix,n=F['P'],F['ix'],F['n']
    eh=P[0]+P[1]+P[2+ix[h]]-P[2+n+ix[a]]; ea=P[0]+P[2+ix[a]]-P[2+n+ix[h]]
    rng=np.random.default_rng(seed); S=rng.multivariate_normal([eh,ea],F['cov'],N)
    H=np.round(S[:,0]);A=np.round(S[:,1])
    H1=np.round(F['sh']*H+rng.normal(0,F['s1'],N)); A1=np.round(F['sh']*A+rng.normal(0,F['s1'],N))
    tie=H==A; k=tie.sum()
    otp=0.104*(eh+ea)/2
    while k:   # uzatma(lar)
        oh=np.round(rng.normal(otp,3.2,k)); oa=np.round(rng.normal(otp,3.2,k)); idx=np.where(tie)[0]
        H[idx]+=oh; A[idx]+=oa; tie=H==A; k=tie.sum()
    Tt=H+A; M=H-A; p=lambda c:round(float(np.mean(c)),3)
    c=math.floor(float(np.median(Tt)))+0.5; cm=math.floor(float(np.median(M)))+0.5
    out=dict(e=[round(eh,1),round(ea,1)],ms=p(M>0),top={str(c+k):p(Tt>c+k) for k in range(-16,17,2)},
      fark={str(cm+k):p(M>cm+k) for k in range(-14,15,1)},
      evs={str(math.floor(eh)+0.5+k):p(H>math.floor(eh)+0.5+k) for k in range(-12,13,2)},deps={str(math.floor(ea)+0.5+k):p(A>math.floor(ea)+0.5+k) for k in range(-12,13,2)},
      iy={str(math.floor(float(np.median(H1+A1)))+0.5+k):p(H1+A1>math.floor(float(np.median(H1+A1)))+0.5+k) for k in range(-10,11,2)},iy_ms=[p(H1>A1),p(H1==A1),p(H1<A1)])
    out['e1']=[round(float(np.mean(H1)),1),round(float(np.mean(A1)),1)]
    return out
def lim(d,thr=.7):
    """%70 sınır çizgileri: üst için en yüksek çizgi (P(üst)>=thr), alt için en düşük çizgi (P(alt)>=thr)"""
    ks=sorted(d,key=float); ust=[k for k in ks if d[k]>=thr]; alt=[k for k in ks if 1-d[k]>=thr]
    return (ust[-1] if ust else None, alt[0] if alt else None)
AD={'Los Angeles Clippers':'LA Clippers'}
if __name__=='__main__':
    now=dt.datetime.now(dt.timezone.utc).replace(tzinfo=None); out=dict(t=now.strftime('%Y-%m-%dT%H:%M')+'Z',maclar=[])
    try: out['karne']=json.load(open('af/bsim_karne.json'))
    except Exception: pass
    try: out['guven']=json.load(open('af/bsim_guven.json'))
    except Exception: pass
    NB=load_nba(); FN=fit(NB,now); names={r['h'] for r in NB}
    seen=set()
    # NBA fikstürü doğrudan ESPN'den (bilgisayar verisine bağlı kalmasın)
    import urllib.request
    for k in range(0,3):
        dd=(now-dt.timedelta(hours=10)+dt.timedelta(days=k)).strftime('%Y%m%d')
        try: sb=json.load(urllib.request.urlopen(urllib.request.Request(f'https://site.api.espn.com/apis/site/v2/sports/basketball/nba/scoreboard?dates={dd}',headers={'User-Agent':'Mozilla/5.0'}),timeout=30))
        except Exception as e: print('ESPN alınamadı',dd,e); continue
        for ev in sb.get('events',[]):
            c=ev['competitions'][0]
            if c.get('status',{}).get('type',{}).get('state')!='pre': continue
            tm={x['homeAway']:x['team']['displayName'] for x in c['competitors']}; h,a=tm['home'],tm['away']; t=T(ev['date'])
            if t<now or t>now+dt.timedelta(days=2) or (h,a) in seen or h not in names or a not in names: continue
            seen.add((h,a)); s=sim(FN,h,a)
            if s: out['maclar'].append(dict(lig='NBA',t=ev['date'],ev=h,dep=a,**s))
    for f in sorted(glob.glob('af/bk__games_*.json'))[-3:]:
        for g in json.load(open(f)).get('response',[]):
            if g['league']['id']!=12 or g['status']['short']!='NS': continue
            t=T(g['date']); 
            if t<now or t>now+dt.timedelta(days=2): continue
            h=AD.get(g['teams']['home']['name'],g['teams']['home']['name']); a=AD.get(g['teams']['away']['name'],g['teams']['away']['name'])
            if h not in names or a not in names or (h,a) in seen: print('atlandı',h,a) if (h,a) not in seen else None; continue
            seen.add((h,a)); s=sim(FN,h,a)
            if s: out['maclar'].append(dict(lig='NBA',t=g['date'],ev=h,dep=a,**s))
    EL=load_el(); FE=fit(EL,now)
    for x in json.load(open('af/el_season.json'))['data']:
        if x.get('played'): continue
        t=T(x['utcDate'])
        if t<now or t>now+dt.timedelta(days=3): continue
        s=sim(FE,x['local']['club']['name'],x['road']['club']['name'])
        if s: out['maclar'].append(dict(lig='EuroLeague',t=x['utcDate'],ev=x['local']['club']['name'],dep=x['road']['club']['name'],**s))
    out['maclar'].sort(key=lambda m:m['t'])
    json.dump(out,open('af/bsim.json','w'),ensure_ascii=False); print(len(out['maclar']),'basketbol maçı simüle edildi')
