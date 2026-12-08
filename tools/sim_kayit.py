# Simülasyon önerilerinin canlı karnesi: maç öncesi güven 70+ seçimleri kaydet, maç bitince değerlendir
import json, os, csv, glob, datetime as dt, sys
sys.path.insert(0,'tools')
from sim import load as fload, LIG
from bsim import load_nba, load_el, T as bT
KF='af/sim_kayit.json'; ESIK=.70
now=dt.datetime.now(dt.timezone.utc).replace(tzinfo=None)
try: K=json.load(open(KF))
except Exception: K={}
def fb_picks(m,G,KA):
    O=(G or {}).get('ofs') or {}; fv=max(m['ms']); lt=m['l'][0]+m['l'][1]
    tip='dengeli' if fv<.45 else 'orta favori' if fv<.6 else 'güçlü favori'; gol='düşük gol' if lt<2.3 else 'orta gol' if lt<2.9 else 'yüksek gol'
    def gv(p,pz): return min(.97,max(.5,p+O.get('pz',{}).get(pz,0)+O.get('tip',{}).get(tip,0)+O.get('gol',{}).get(gol,0)+O.get('lig',{}).get(m['lig'],0)))
    P=[]
    def add(lab,p,pz,spec,kkey=None):
        if p<.5: return
        if kkey and KA.get(kkey) and KA[kkey]['gercek']<.68: return
        g=gv(p,pz)
        if g>=ESIK: P.append(dict(lab=lab,p=round(p,3),g=round(g,3),pz=pz,spec=spec))
    for i,l in enumerate(('1','X','2')): add('MS '+l,m['ms'][i],'MS',['ms',i],'MS')
    lt=m['l'][0]+m['l'][1]
    # Bilgi taşıyan çizgi kuralı: beklentinin çok altındaki "üst" / çok üstündeki "alt" seçilmez (ör. 3.5 gol beklenen maçta 1.5 Üst),
    # her aile ve yönde yalnızca eşiği geçen en zor çizgi (sınır) kaydedilir.
    def aile(U,lines,exp,dist,lab,pz,spec,kk):
        for yon in (1,0):
            ok=[]
            for b in lines:
                p=U[b] if yon else 1-U[b]; bb=float(b)
                if yon and b=='0.5': continue   # 0.5 Üst bilgi taşımaz (gol beklenen maçta 'gol olur' demek)
                if (yon and bb<exp-dist) or (not yon and bb>exp+dist): continue
                ok.append((bb,b,p))
            ok.sort(reverse=bool(yon))   # üstte en yüksek, altta en düşük çizgi önce
            for bb,b,p in ok:
                n0=len(P); add(lab(b,yon),p,pz(b),spec(bb,yon),kk(b) if kk else None)
                if len(P)>n0: break
    aile(m['ust'],('1.5','2.5','3.5'),lt,1.25,lambda b,y:f"{b} {'Üst' if y else 'Alt'}",lambda b:'Gol '+b,lambda bb,y:['top',bb,y],lambda b:'Alt/Üst '+b)
    add('KG Var',m['kg'],'KG',['kg',1],'KG'); add('KG Yok',1-m['kg'],'KG',['kg',0],'KG')
    aile(m['iy_ust'],('0.5','1.5'),m.get('iy_e',lt*.45),.75,lambda b,y:f"İY {b} {'Üst' if y else 'Alt'}",lambda b:'İY '+b,lambda bb,y:['iy',bb,y],lambda b:'İY Alt/Üst '+b)
    add('Çifte şans 1X',m['ms'][0]+m['ms'][1],'Çifte şans',['cs','1X']); add('Çifte şans X2',m['ms'][1]+m['ms'][2],'Çifte şans',['cs','X2'])
    k=m.get('korner')
    if k:
        aile(k['ust'],('8.5','9.5','10.5','11.5'),k['e'][0]+k['e'][1],2.0,lambda b,y:f"Korner {b} {'Üst' if y else 'Alt'}",lambda b:'Korner toplam' if b in ('8.5','9.5','10.5') else 'Korner uç',lambda bb,y:['kor',bb,y],lambda b:'Korner '+b)
        for sd,nm,U in ((0,m['ev'],k['ev_ust']),(1,m['dep'],k['dep_ust'])):
            aile(U,('3.5','4.5','5.5'),k['e'][sd],1.25,lambda b,y,nm=nm:f"{nm} korner {b} {'Üst' if y else 'Alt'}",lambda b:'Takım korner',lambda bb,y,sd=sd:['tkor',sd,bb,y],lambda b:'Takım korner '+b)
        e=k['ev_fazla']; add(f'En çok korner {m["ev"]}',e,'Takım korner',['ecok',0],'En çok korner'); add(f'En çok korner {m["dep"]}',1-e,'Takım korner',['ecok',1],'En çok korner')
    if m.get('kart'):
        aile(m['kart']['ust'],('3.5','4.5','5.5'),m['kart']['e'][0]+m['kart']['e'][1],1.25,lambda b,y:f"Kart {b} {'Üst' if y else 'Alt'}",lambda b:'Kart',lambda bb,y:['kart',bb,y],lambda b:'Kart '+b)
    return P
def lim(d,thr=.7):
    ks=sorted(d,key=float); u=[k for k in ks if d[k]>=thr]; a=[k for k in ks if 1-d[k]>=thr]; return (u[-1] if u else None, a[0] if a else None)
def bk_picks(m,G):
    O=(G or {}).get('ofs') or {}
    def gv(p,y): return min(.88,max(.5,p+O.get('yon',{}).get(y,0)+O.get('lig',{}).get(m['lig'],0)))
    P=[]
    def add(lab,p,y,spec):
        g=gv(p,y)
        if g>=ESIK: P.append(dict(lab=lab,p=round(p,3),g=round(g,3),pz=spec[0]+' '+y,spec=spec))
    for key,nm in (('top','Toplam'),('iy','İY toplam'),('evs',m['ev']+' sayı'),('deps',m['dep']+' sayı')):
        u,a=lim(m[key])
        if u: add(f'{nm} {u} Üst',m[key][u],'üst',[key,float(u),1])
        if a: add(f'{nm} {a} Alt',1-m[key][a],'alt',[key,float(a),0])
    u,a=lim(m['fark'])
    if u: add(f'{m["ev"]} {"+" if float(u)<0 else "−"}{abs(float(u))}',m['fark'][u],'diğer',['fark',float(u),1])
    if a: add(f'{m["dep"]} {"+" if float(a)>0 else "−"}{abs(float(a))}',1-m['fark'][a],'diğer',['fark',float(a),0])
    if m['ms']>=.7: add(f'{m["ev"]} kazanır',m['ms'],'diğer',['ms',1])
    if 1-m['ms']>=.7: add(f'{m["dep"]} kazanır',1-m['ms'],'diğer',['ms',0])
    return P
# 1) maç öncesi kayıt (başlama saatine kadar güncellenir)
try:
    S=json.load(open('af/sim.json')); KA=(S.get('karne') or {}).get('pazar',{})
    for m in S['maclar']:
        t=dt.datetime.fromisoformat(m['t'].replace('Z','')) if m.get('t') else dt.datetime.fromisoformat(m['tarih']+'T'+(m.get('saat') or '12:00'))
        key=f"fb|{m['tarih']}|{m['ev']}|{m['dep']}"
        if key in K and K[key].get('kilit'): continue
        if t<=now: continue
        K[key]=dict(spor='Futbol',lig=m['lig'],div=m['div'],tarih=m['tarih'],t=t.isoformat(),ev=m['ev'],dep=m['dep'],picks=fb_picks(m,S.get('guven'),KA))
except Exception as e: print('futbol kayıt hatası',e)
try:
    B=json.load(open('af/bsim.json'))
    for m in B['maclar']:
        t=bT(m['t']); key=f"bk|{t.date()}|{m['ev']}|{m['dep']}"
        if key in K and K[key].get('kilit'): continue
        if t<=now: continue
        K[key]=dict(spor='Basketbol',lig=m['lig'],tarih=str(t.date()),t=t.isoformat(),ev=m['ev'],dep=m['dep'],picks=bk_picks(m,B.get('guven')))
except Exception as e: print('basketbol kayıt hatası',e)
for k,v in K.items():
    if dt.datetime.fromisoformat(v['t'])<=now: v['kilit']=1
# 2) sonuçlar
FR={}
for dv,M in fload().items():
    for r in M: FR[(str(r['d']),r['h'],r['a'])]=r
BR={}
for r in load_nba()+load_el(): BR[(r['h'],r['a'])]=BR.get((r['h'],r['a']),[])+[r]
def fb_ok(sp,r):
    H,A=r['g']; t=sp[0]
    if t=='ms': return int((0 if H>A else 1 if H==A else 2)==sp[1])
    if t=='top': return int((H+A>sp[1])==bool(sp[2]))
    if t=='kg': return int((H>0 and A>0)==bool(sp[1]))
    if t=='iy': return None if r['hg'][0] is None else int((r['hg'][0]+r['hg'][1]>sp[1])==bool(sp[2]))
    if t=='cs': return int(H>=A) if sp[1]=='1X' else int(A>=H)
    if r['c'][0] is None and t in ('kor','tkor','ecok'): return None
    if t=='kor': return int((sum(r['c'])>sp[1])==bool(sp[2]))
    if t=='tkor': return int((r['c'][sp[1]]>sp[2])==bool(sp[3]))
    if t=='ecok': return None if r['c'][0]==r['c'][1] else int((r['c'][0]>r['c'][1])==(sp[1]==0))
    if t=='kart':
        if r['k'][0] is None: return None
        k=r['k'][0]+r['k'][1]+2*((r['rk'][0] or 0)+(r['rk'][1] or 0)); return int((k>sp[1])==bool(sp[2]))
def bk_ok(sp,r):
    t=sp[0]; v={'top':r['hs']+r['as_'],'iy':r['h1']+r['a1'],'evs':r['hs'],'deps':r['as_'],'fark':r['hs']-r['as_']}.get(t)
    if t=='ms': return int((r['hs']>r['as_'])==bool(sp[1]))
    return None if v==sp[1] else int((v>sp[1])==bool(sp[2]))
for k,v in K.items():
    if v.get('sonuc') or not v.get('kilit'): continue
    if v['spor']=='Futbol':
        r=FR.get((v['tarih'],v['ev'],v['dep']))
        if not r: continue
        v['skor']=f"{int(r['g'][0])}-{int(r['g'][1])}"
        for p in v['picks']: p['w']=fb_ok(p['spec'],r)
        v['sonuc']=1
    else:
        L=[r for r in BR.get((v['ev'],v['dep']),[]) if abs((r['t']-dt.datetime.fromisoformat(v['t'])).total_seconds())<36*3600]
        if not L: continue
        r=L[0]; v['skor']=f"{r['hs']}-{r['as_']}"
        for p in v['picks']: p['w']=bk_ok(p['spec'],r)
        v['sonuc']=1
# eski kayıtlarda 0.5 Üst seçimleri gürültü olarak işaretlenir (karneye katılmaz, kayıt silinmez)
for v in K.values():
    for p in v['picks']:
        sp=p.get('spec') or []
        if v['spor']=='Futbol' and sp and sp[0] in ('iy','top','tg') and str(sp[-2] if sp[0]=='tg' else sp[1]) in ('0.5',) and sp[-1]==1: p['gurultu']=True
json.dump(K,open(KF,'w'),ensure_ascii=False)
# 3) karne
import collections
def oz(L):
    L=[x for x in L if x.get('w') is not None and not x.get('gurultu')]
    return dict(n=len(L),t=sum(x['w'] for x in L)) if L else dict(n=0,t=0)
Z=dict(t=now.strftime('%Y-%m-%dT%H:%MZ'),spor={},bant={},pazar={},gun=[],son=[])
done=[v for v in K.values() if v.get('sonuc')]
for sp in ('Futbol','Basketbol'):
    Z['spor'][sp]=oz([p for v in done if v['spor']==sp for p in v['picks']])
    for lo,hi in ((.70,.75),(.75,.80),(.80,.85),(.85,1.01)):
        Z['bant'][f'{sp}|{int(lo*100)}+']=oz([p for v in done if v['spor']==sp for p in v['picks'] if lo<=p['g']<hi])
    G=collections.defaultdict(list)
    for v in done:
        if v['spor']==sp:
            for p in v['picks']: G[p['pz']].append(p)
    for pz,L in G.items(): Z['pazar'][f'{sp}|{pz}']=oz(L)
D=collections.defaultdict(lambda:collections.defaultdict(list))
for v in done:
    for p in v['picks']: D[v['tarih']][v['spor']].append(p)
for d in sorted(D)[-14:][::-1]: Z['gun'].append(dict(d=d,**{sp:oz(L) for sp,L in D[d].items()}))
for v in sorted(done,key=lambda v:v['t'],reverse=True)[:40]:
    Z['son'].append(dict(spor=v['spor'],lig=v['lig'],t=v['t'],ev=v['ev'],dep=v['dep'],skor=v.get('skor'),picks=[dict(lab=p['lab'],g=p['g'],w=p.get('w')) for p in v['picks'] if not p.get('gurultu')]))
Z['bekleyen']=sum(1 for v in K.values() if not v.get('sonuc') and v['picks'])
Z['not']='0.5 Üst seçimleri ve beklentinin çok altındaki üst / çok üstündeki alt seçimler (ör. 3.5 gol beklenen maçta 1.5 Üst) karneye katılmaz.'
json.dump(Z,open('af/sim_karne_canli.json','w'),ensure_ascii=False)
print('kayıtlı maç',len(K),'değerlendirilen',len(done),Z['spor'],'bekleyen',Z['bekleyen'])
