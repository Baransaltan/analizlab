import sys,json,collections; sys.path.insert(0,'tools')
from sim import *
R=load(); rows=[]
for dv,M in R.items():
    S=[m for m in M if m['d']>=dt.date(2025,10,1)]; days=sorted({m['d'] for m in S}); last=None
    for d in days:
        if last is None or (d-last).days>=7: F=models(M,d); last=d
        for m in [x for x in S if x['d']==d]:
            s=simulate(F,m['h'],m['a'],od=m.get('od'),N=4000)
            if not s: continue
            H,A=m['g']; T=H+A; fav=max(s['ms']); lt=s['l'][0]+s['l'][1]
            tip=('dengeli' if fav<.45 else 'orta favori' if fav<.6 else 'güçlü favori')
            gol=('düşük gol' if lt<2.3 else 'orta gol' if lt<2.9 else 'yüksek gol')
            base=dict(sez='2526' if d<dt.date(2026,7,1) else '2627',lig=LIG[dv],tip=tip,gol=gol)
            def add(pz,p,ok): rows.append(dict(base,pz=pz,p=max(p,1-p),w=int(ok==(p>=.5))))
            for b in ('1.5','2.5','3.5'): add('Gol '+b,s['ust'][b],T>float(b))
            add('KG',s['kg'],H>0 and A>0)
            i=int(np.argmax(s['ms'])); rows.append(dict(base,pz='MS',p=s['ms'][i],w=int(i==(0 if H>A else 1 if H==A else 2))))
            ms12=s['ms'][0]+s['ms'][1]; ms2x=s['ms'][1]+s['ms'][2]
            if max(ms12,ms2x)>=.5: rows.append(dict(base,pz='Çifte şans',p=max(ms12,ms2x),w=int((H>=A) if ms12>=ms2x else (A>=H))))
            if m['hg'][0] is not None:
                for b in ('0.5','1.5'): add('İY '+b,s['iy_ust'][b],m['hg'][0]+m['hg'][1]>float(b))
            if 'korner' in s and m['c'][0] is not None:
                C=sum(m['c']); k=s['korner']
                for b in ('8.5','9.5','10.5'): add('Korner toplam',k['ust'][b],C>float(b))
                for b in ('7.5','11.5','12.5'): add('Korner uç',k['ust'][b],C>float(b))
                for sd,lab in ((0,'ev'),(1,'dep')):
                    for b in ('3.5','4.5','5.5'): add('Takım korner',k[lab+'_ust'][b],m['c'][sd]>float(b))
            if 'kart' in s and m['k'][0] is not None:
                K=m['k'][0]+m['k'][1]+2*((m['rk'][0] or 0)+(m['rk'][1] or 0))
                for b in ('3.5','4.5','5.5'): add('Kart',s['kart']['ust'][b],K>float(b))
S=[r for r in rows if r['p']>=.6]
def offs(key,k=1500):
    G=collections.defaultdict(list)
    for r in S: G[r[key]].append(r['w']-r['p'])
    return {g:round(float(np.sum(v)/(len(v)+k)),4) for g,v in G.items()}
O={key:offs(key) for key in ('pz','tip','gol','lig')}
# kontrol tablosu: güven bandına göre gerçekleşen (tüm veri)
g=lambda r:min(.97,max(.5,r['p']+sum(O[k].get(r[k],0) for k in O)))
B={}
for lo,hi in ((.7,.75),(.75,.8),(.8,.85),(.85,1.01)):
    L=[r for r in S if lo<=g(r)<hi]; B[f'{int(lo*100)}-{min(int(hi*100),100)}']=dict(n=len(L),gercek=round(float(np.mean([r['w'] for r in L])),3))
json.dump(dict(t=dt.date.today().isoformat(),ofs=O,bant=B),open('af/sim_guven.json','w'),ensure_ascii=False); print('güven',B)
