# Basketbol simülasyonu güven skoru: pazar / maç tipi / tempo / yorgunluk / lig düzeltmesi
import sys, json, collections; sys.path.insert(0,'tools'); from bsim import *
def b2b(rows):
    last={}; out={}
    for r in rows:
        d=r['t'].date()
        out[id(r)]=tuple(int(t in last and (d-last[t]).days==1) for t in (r['h'],r['a']))
        last[r['h']]=d; last[r['a']]=d
    return out
def kayit(rows,start,lig,out,adim=3):
    B=b2b(rows); S=[r for r in rows if r['t']>=start]; days=sorted({r['t'].date() for r in S}); last=None
    for d in days:
        now=dt.datetime.combine(d,dt.time(0))
        if last is None or (d-last).days>=adim: F=fit(rows,now); last=d
        for r in [x for x in S if x['t'].date()==d]:
            s=sim(F,r['h'],r['a'],N=5000)
            if not s: continue
            fv=max(s['ms'],1-s['ms']); et=s['e'][0]+s['e'][1]; mu=2*F['mu']+F['P'][1]
            base=dict(sez='2526' if d<dt.date(2026,7,1) else '2627',lig=lig,tip='dengeli' if fv<.6 else 'orta favori' if fv<.75 else 'güçlü favori',
              tempo='düşük tempo' if et<mu-6 else 'yüksek tempo' if et>mu+6 else 'orta tempo',yor=['yok','ev yorgun','dep yorgun','ikisi yorgun'][B[id(r)][0]+2*B[id(r)][1]])
            T=r['hs']+r['as_']; M=r['hs']-r['as_']; I=r['h1']+r['a1']; favev=s['ms']>=.5
            for pz,d_,v in (('Toplam',s['top'],T),('İY toplam',s['iy'],I),('Takım',s['evs'],r['hs']),('Takım',s['deps'],r['as_'])):
                for k,p in d_.items():
                    q=max(p,1-p)
                    if q>=.6: out.append(dict(base,pz=pz+(' üst' if p>=.5 else ' alt'),p=q,w=int((v>float(k))==(p>=.5))))
            for k,p in s['fark'].items():
                q=max(p,1-p)
                if q<.6: continue
                ev_taraf=p>=.5; fav_taraf=(ev_taraf==favev)
                out.append(dict(base,pz='Handikap '+('favori' if fav_taraf else 'sürpriz'),p=q,w=int((M>float(k))==ev_taraf)))
            if fv>=.6: out.append(dict(base,pz='MS',p=fv,w=int((M>0)==favev)))
if __name__=='__main__':
    R=[]; kayit(load_nba(),dt.datetime(2025,11,15),'NBA',R); kayit(load_el(),dt.datetime(2026,10,20),'EuroLeague',R)
    if '-test' in sys.argv: json.dump(R,open('/home/claude/den/bg_rows.json','w'),ensure_ascii=False); print(len(R)); sys.exit()
    for r in R: r['yon']='üst' if r['pz'].endswith('üst') else 'alt' if r['pz'].endswith('alt') else 'diğer'
    def offs(key,k=1500):
        G=collections.defaultdict(list)
        for r in R: G[r[key]].append(r['w']-r['p'])
        return {g:round(float(np.sum(v)/(len(v)+k)),4) for g,v in G.items()}
    O={k:offs(k) for k in ('yon','lig')}
    g=lambda r:min(.88,max(.5,r['p']+sum(O[k].get(r[k],0) for k in O)))
    B={}
    for lo,hi in ((.7,.75),(.75,.8),(.8,.85),(.85,.89)):
        L=[r for r in R if lo<=g(r)<hi]; B[f'{int(lo*100)}-{min(int(hi*100),100)}']=dict(n=len(L),gercek=round(float(np.mean([r['w'] for r in L])),3) if L else None)
    json.dump(dict(t=dt.date.today().isoformat(),ofs=O,bant=B),open('af/bsim_guven.json','w'),ensure_ascii=False); print('basketbol güven',B)
