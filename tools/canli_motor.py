"""Canlı maç motoru: maç öncesi beklenti (oran + simülasyon) + canlı istatistik -> kalan süre ihtimalleri ve öneriler.
Sabitler 3 sezonluk 19 lig verisinden: isabetli şut = 1.03 + 2.43*λ, korner = 1.86 + 2.25*λ (takım, maç başı)."""
import numpy as np,math,json
from scipy.stats import poisson
# 720 maçlık geçmiş test (Ağu-Ara 2026): isabetli şut tahmine katkı yapmadı (N0=sonsuz), korner temposu çok zayıf katkı (N0C=1200)
DK=95.0; N0=1e9; N0C=1200.0; GS=0.15; RED_OWN=0.67; RED_OPP=1.25; HT=0.444
N=np.arange(16)
def sot_beklenen(l): return 1.03+2.43*l
def kor_beklenen(l): return 1.86+2.25*l
def carpani(gozlem,beklenen_mac,t,n0):
    if t<=0: return 1.0
    rho=beklenen_mac/DK; post=(gozlem+rho*n0)/(t+n0); return min(2.2,max(0.5,post/rho))
def motor(l,t,skor,sot,kor,kirmizi=(0,0),korner_bek=None,sut=None):
    t=max(0,min(t,DK));kal=max(0.0,(DK-t)/DK);d=skor[0]-skor[1];s=int(np.sign(d))
    m=[carpani(sot[i],sot_beklenen(l[i]),t,N0) for i in (0,1)]
    lr=[l[i]*kal*(0.2+0.8*m[i]) for i in (0,1)]
    lr[0]*=(1-GS*s);lr[1]*=(1+GS*s)
    for i in (0,1):
        lr[i]*=RED_OWN**kirmizi[i]*RED_OPP**kirmizi[1-i]
    a=poisson.pmf(N,lr[0]);b=poisson.pmf(N,lr[1]);M=np.outer(a,b);D=np.subtract.outer(N,N)+d;T=np.add.outer(N,N)+skor[0]+skor[1]
    o={'kalan_gol_bek':lr,'carpan':m,'ms':[M[D>0].sum(),M[D==0].sum(),M[D<0].sum()],'gol_var':1-M[0,0]}
    o['siradaki_gol']=[o['gol_var']*lr[0]/max(1e-9,sum(lr)),o['gol_var']*lr[1]/max(1e-9,sum(lr))]
    o['ust']={b0:float(M[T>b0].sum()) for b0 in (0.5,1.5,2.5,3.5,4.5,5.5) if skor[0]+skor[1]<b0}
    if not (skor[0]>0 and skor[1]>0):
        pa=1 if skor[0]>0 else 1-a[0];pb=1 if skor[1]>0 else 1-b[0];o['kg']=pa*pb
    kb=korner_bek or [kor_beklenen(l[0]),kor_beklenen(l[1])]
    mc=[carpani(kor[i],kb[i],t,N0C) for i in (0,1)];cr=[kb[i]*kal*mc[i]*(1+0.1*(-s if i==0 else s)) for i in (0,1)]
    ct=poisson.pmf(np.arange(40),sum(cr));cur=kor[0]+kor[1]
    o['korner_kalan_bek']=cr;o['korner_ust']={b0:float(ct[np.arange(40)+cur>b0].sum()) for b0 in np.arange(6.5,15,1) if cur<b0}
    return o
def adaylar(o,ev,dep):
    c=[]
    c+= [(f'{ev} kazanır',o['ms'][0]),('Berabere',o['ms'][1]),(f'{dep} kazanır',o['ms'][2]),(f'{ev} kaybetmez (1X)',o['ms'][0]+o['ms'][1]),(f'{dep} kaybetmez (X2)',o['ms'][2]+o['ms'][1])]
    for b0,p in o['ust'].items(): c+=[(f'Toplam gol {b0} Üst',p),(f'Toplam gol {b0} Alt',1-p)]
    if 'kg' in o: c+=[('KG Var',o['kg']),('KG Yok',1-o['kg'])]
    for b0,p in o['korner_ust'].items(): c+=[(f'Korner {b0} Üst',p),(f'Korner {b0} Alt',1-p)]
    return c
def ihtimal(o,ev,dep,lab):
    """Daha önce önerilen bir seçimin şu anki ihtimali; çizgi aşıldıysa (ör. 2.5 Üst'te 3. gol) 1 ya da 0"""
    d=dict(adaylar(o,ev,dep))
    if lab in d: return float(d[lab])
    if lab.endswith('Üst') or lab=='KG Var': return 1.0
    if lab.endswith('Alt') or lab=='KG Yok': return 0.0
    return None
def oneriler(o,ev,dep,skor,min_p=0.72,max_p=0.97):
    c=[x for x in adaylar(o,ev,dep) if min_p<=x[1]<=max_p]
    # aynı aileden en zor çizgiyi tut
    best={}
    for lab,p in c:
        fam=lab.split(' ')[0]+(' Üst' if 'Üst' in lab else ' Alt' if 'Alt' in lab else lab)
        if fam not in best or p<best[fam][1]: best[fam]=(lab,p)
    return sorted(best.values(),key=lambda x:-x[1])
if __name__=='__main__':
    # Bayern-Slavia örneği, 45. dk: 1-3, isabetli 4-4, korner 7-1
    o=motor([2.6,0.75],45,(1,3),(4,4),(7,1));print({k:(np.round(v,3) if isinstance(v,(list,float)) else v) for k,v in o.items() if k in('carpan','kalan_gol_bek','ms','gol_var')})
    print(oneriler(o,'Bayern','Slavia',(1,3)))
