import sys; sys.path.insert(0,'tools')
from sim import *
import collections
R=load(); out=collections.defaultdict(list)
for dv,M in R.items():
    S=[m for m in M if m['d']>=dt.date(2026,9,1)]
    days=sorted({m['d'] for m in S}); F=None; last=None
    for d in days:
        if last is None or (d-last).days>=7: F=models(M,d); last=d
        for m in [x for x in S if x['d']==d]:
            s=simulate(F,m['h'],m['a'],od=m.get('od'),N=6000)
            if not s: continue
            H,A=m['g']; T=H+A
            out['MS'].append((max(s['ms']), ['1','X','2'][s['ms'].index(max(s['ms']))]==('1' if H>A else 'X' if H==A else '2')))
            for b,p in s['ust'].items(): out['Alt/Üst '+b].append((max(p,1-p),(T>float(b))==(p>=.5)))
            out['KG'].append((max(s['kg'],1-s['kg']),((H>0 and A>0))==(s['kg']>=.5)))
            if m['c'][0] is not None and 'korner' in s:
                C=sum(m['c'])
                for b,p in s['korner']['ust'].items(): out['Korner '+b].append((max(p,1-p),(C>float(b))==(p>=.5)))
                if m['c'][0]!=m['c'][1]:
                    p=s['korner']['ev_fazla']; out['En çok korner'].append((max(p,1-p),(m['c'][0]>m['c'][1])==(p>=.5)))
                for side,lab in ((0,'ev'),(1,'dep')):
                    for b in ('3.5','4.5','5.5'):
                        p=s['korner'][lab+'_ust'][b]; out['Takım korner '+b].append((max(p,1-p),(m['c'][side]>float(b))==(p>=.5)))
            if m['k'][0] is not None and 'kart' in s:
                K=m['k'][0]+m['k'][1]+2*((m['rk'][0] or 0)+(m['rk'][1] or 0))
                for b,p in s['kart']['ust'].items(): out['Kart '+b].append((max(p,1-p),(K>float(b))==(p>=.5)))
            if m['hg'][0] is not None:
                for b,p in s['iy_ust'].items(): out['İY Alt/Üst '+b].append((max(p,1-p),(m['hg'][0]+m['hg'][1]>float(b))==(p>=.5)))
K={}
for k,v in out.items():
    L=[x for x in v if x[0]>=.7]
    if len(L)>=30: K[k]=dict(n=len(L),model=round(float(np.mean([x[0] for x in L])),3),gercek=round(float(np.mean([x[1] for x in L])),3))
json.dump(dict(t=dt.date.today().isoformat(),pazar=K),open('af/sim_karne.json','w'),ensure_ascii=False); print('karne',len(K))
