import sys; sys.path.insert(0,'tools'); from bsim import *
import collections
def bt(rows,start,lab,out):
    S=[r for r in rows if r['t']>=start]; days=sorted({r['t'].date() for r in S}); F=None; last=None
    for d in days:
        now=dt.datetime.combine(d,dt.time(0))
        if last is None or (d-last).days>=2: F=fit(rows,now); last=d
        for r in [x for x in S if x['t'].date()==d]:
            s=sim(F,r['h'],r['a'],N=6000)
            if not s: continue
            Tt=r['hs']+r['as_']; M=r['hs']-r['as_']; I=r['h1']+r['a1']
            for key,dd,v in (('Toplam',s['top'],Tt),('Handikap',s['fark'],M),('Takım',s['evs'],r['hs']),('Takım',s['deps'],r['as_']),('İY toplam',s['iy'],I)):
                for k,p in dd.items(): out['_hepsi'].append((max(p,1-p),(v>float(k))==(p>=.5)))
                u,a=lim(dd)
                if u: out[f'{lab} {key} %70 üst'].append((dd[u],v>float(u)))
                if a: out[f'{lab} {key} %70 alt'].append((1-dd[a],v<float(a)))
            if max(s['ms'],1-s['ms'])>=.7: out[f'{lab} MS %70+'].append((max(s['ms'],1-s['ms']),(M>0)==(s['ms']>=.5)))
            out[f'{lab} _hata'].append((abs(sum(s['e'])-Tt),abs(s['e'][0]-s['e'][1]-M),(s['e'][0]>s['e'][1])==(M>0)))
out=collections.defaultdict(list)
bt(load_nba(),dt.datetime(2026,11,1),'NBA',out); bt(load_el(),dt.datetime(2026,10,20),'EL',out)
K={}
for k,v in out.items():
    if k.endswith('_hata'):
        print(k[:-6],'maç',len(v),'toplam hata %.1f'%np.mean([x[0] for x in v]),'fark hata %.1f'%np.mean([x[1] for x in v]),'kazanan %%%.0f'%(100*np.mean([x[2] for x in v]))); continue
    if k=='_hepsi':
        for lo,hi in ((.5,.6),(.6,.7),(.7,.8),(.8,.9),(.9,1.01)):
            L=[x for x in v if lo<=x[0]<hi]; print(f'  güven %{int(lo*100)}-{int(min(hi,1)*100)}: n={len(L)} model %{100*np.mean([x[0] for x in L]):.0f} gerçek %{100*np.mean([x[1] for x in L]):.0f}')
        continue
    K[k]=dict(n=len(v),model=round(float(np.mean([x[0] for x in v])),3),gercek=round(float(np.mean([x[1] for x in v])),3))
    print(f'  {k:28s} n={len(v):3d} model %{100*K[k]["model"]:.0f} gerçek %{100*K[k]["gercek"]:.0f}')
json.dump(dict(t=dt.date.today().isoformat(),pazar=K),open('af/bsim_karne.json','w'),ensure_ascii=False)
