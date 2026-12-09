"""Canlı izleyici: maçları dakikada bir ESPN'den izler, motorla değerlendirir, güçlü anlarda ntfy ile telefona bildirim yollar.
Kullanım: python3 tools/canli_bildirim.py [--test] [--dakika 350]"""
import json,urllib.request,time,sys,os,datetime as dt
sys.path.insert(0,os.path.dirname(__file__))
import canli_motor as M
KONU=os.environ.get('NTFY_KONU','oran-canli-e4c4ee0367')
LIG={'uefa.champions':'Şampiyonlar Ligi','uefa.europa':'Avrupa Ligi','uefa.europa.conf':'Konferans Ligi','tur.1':'Süper Lig','eng.1':'Premier Lig','eng.2':'Championship','eng.3':'League One','eng.4':'League Two','eng.5':'National League','ger.1':'Bundesliga','ger.2':'2. Bundesliga','ita.1':'Serie A','ita.2':'Serie B','esp.1':'La Liga','esp.2':'La Liga 2','fra.1':'Ligue 1','fra.2':'Ligue 2','ned.1':'Eredivisie','por.1':'Portekiz','sco.1':'İskoçya','bel.1':'Belçika','gre.1':'Yunanistan'}
API='https://site.api.espn.com/apis/site/v2/sports/soccer/'
LAM='https://raw.githubusercontent.com/Baransaltan/analizlab/main/af/canli_lam.json'
def get(u):
    try: return json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=20))
    except Exception: return None
def gonder(baslik,metin,oncelik=4,etiket='soccer'):
    try:
        q=urllib.request.Request('https://ntfy.sh/'+KONU,data=metin.encode('utf-8'),method='POST',
          headers={'Title':baslik,'Priority':str(oncelik),'Tags':etiket,'Markdown':'no'})
        urllib.request.urlopen(q,timeout=15);print('BİLDİRİM',baslik,'|',metin.replace('\n',' / '));return True
    except Exception as e: print('bildirim gönderilemedi',e);return False
def baslik_kodla(s):
    # ntfy başlığı HTTP başlığıdır: Türkçe karakter için RFC 2047 kodlaması
    import base64;return '=?UTF-8?B?'+base64.b64encode(s.encode()).decode()+'?='
def kisa(x):
    w=[y for y in str(x).split() if y not in('FC','SK','AC','US','SS','SSC','CD','RC','RCD','SC','AFC','TSG','KAA','FK','PFC','NK','KKS','SL','HNK','KF','AS','OGC','SD','UD','CF','VfB','VfL','SV','BC')]
    return w[0]+' '+w[1] if w and w[0]=='Real' and len(w)>1 else (w[0] if w else x)
def dakika(st):
    import re
    if (st.get('type') or {}).get('name')=='STATUS_HALFTIME': return 45
    m=re.match(r"(\d+)(?:'?\+(\d+))?",str(st.get('displayClock') or ''));return min(95,int(m.group(1))+int(m.group(2) or 0)) if m else 0
if '--test' in sys.argv:
    gonder(baslik_kodla('Canlı motor kuruldu'),'Bildirimler bu kanaldan gelecek. Örnek: "Liverpool baskın (isabetli şut 8, beklenen 4.0) · Sıradaki golü Liverpool atar %65"',3,'white_check_mark');sys.exit()
SURE=float(sys.argv[sys.argv.index('--dakika')+1]) if '--dakika' in sys.argv else 350
bas=time.time();LAMD={};lam_t=0;son={};gonderilen=set();bos=0
while time.time()-bas<SURE*60:
    if time.time()-lam_t>1800: LAMD=get(LAM+'?t=%d'%time.time()) or LAMD;lam_t=time.time()
    canli=[];yakin=0;simdi=dt.datetime.now(dt.timezone.utc)
    for lg,ad in LIG.items():
        d=get(API+lg+'/scoreboard')
        for ev in (d or {}).get('events',[]):
            c=ev['competitions'][0];st=c['status']['type'].get('state')
            if st=='in': canli.append((lg,ad,ev))
            elif st=='pre':
                try:
                    if dt.datetime.fromisoformat(ev['date'].replace('Z','+00:00'))-simdi<dt.timedelta(hours=2): yakin+=1
                except Exception: pass
    if not canli and not yakin:
        bos+=1
        if bos>=3: print('canlı ya da 2 saat içinde başlayacak maç yok; çıkılıyor');break
        time.sleep(300);continue
    bos=0
    for lg,ad,ev in canli:
        s=get(API+lg+'/summary?event='+ev['id'])
        if not s: continue
        hc=s['header']['competitions'][0];st=hc['status'];t=dakika(st)
        h=next(x for x in hc['competitors'] if x['homeAway']=='home');a=next(x for x in hc['competitors'] if x['homeAway']=='away')
        sk=(int(h.get('score') or 0),int(a.get('score') or 0));I={0:{},1:{}}
        for tm in (s.get('boxscore') or {}).get('teams',[]):
            i=0 if str(tm['team']['id'])==str(h['team']['id']) else 1
            for x in tm.get('statistics',[]):
                try: I[i][x['name']]=float(x.get('displayValue') or 0)
                except Exception: pass
        g=lambda i,k:int(I[i].get(k,0));sot=(g(0,'shotsOnTarget'),g(1,'shotsOnTarget'));kor=(g(0,'wonCorners'),g(1,'wonCorners'));kr=(g(0,'redCards'),g(1,'redCards'))
        L=LAMD.get(ev['id'])
        if not L or t<15 or t>88: continue          # maç öncesi beklentisi olmayan maçta bildirim yok (yanlış alarm olmasın)
        o=M.motor(L['l'],t,sk,sot,kor,kr,korner_bek=L.get('kor'))
        ev_ad,dep_ad=kisa(h['team']['displayName']),kisa(a['team']['displayName']);mac=f"{ev_ad}–{dep_ad} {t}' {sk[0]}-{sk[1]}"
        if time.time()-son.get(ev['id'],0)<8*60: continue   # aynı maç için en fazla 8 dakikada bir
        mesaj=None
        # 1) baskı: isabetli şutta beklentinin çok üstünde, geride ya da eşit olan takım
        for i,adx in ((0,ev_ad),(1,dep_ad)):
            bek=(1.03+2.43*L['l'][i])*t/95.0;fark=sk[i]-sk[1-i]
            if 20<=t<=80 and fark<=0 and sot[i]>=bek*1.6 and sot[i]-bek>=2 and o['siradaki_gol'][i]>=.45 and ('baski',ev['id'],i) not in gonderilen:
                gonderilen.add(('baski',ev['id'],i))
                mesaj=(f"{adx} baskın",f"{mac} · isabetli şut {sot[0]}-{sot[1]} ({adx} için beklenen {bek:.1f}), korner {kor[0]}-{kor[1]}\nSıradaki golü {adx} atar %{100*o['siradaki_gol'][i]:.0f} · kalan sürede gol %{100*o['gol_var']:.0f}",5,'fire');break
        # 2) güçlü öneri: %78-92 arası, bu maç için daha önce gönderilmemiş
        if not mesaj:
            for lab,p in M.oneriler(o,ev_ad,dep_ad,sk,min_p=.78,max_p=.92):
                if ('oneri',ev['id'],lab) in gonderilen: continue
                gonderilen.add(('oneri',ev['id'],lab))
                mesaj=(lab+f" (%{100*p:.0f})",f"{mac} · isabetli şut {sot[0]}-{sot[1]}, korner {kor[0]}-{kor[1]}\nAdil oran {1/p:.2f}; iddaa'da daha düşük olabilir.",4,'chart_with_upwards_trend');break
        if mesaj and gonder(baslik_kodla(f"{mesaj[0]} · {ev_ad}–{dep_ad}"),mesaj[1],mesaj[2],mesaj[3]): son[ev['id']]=time.time()
    time.sleep(60)
print('izleyici bitti')
