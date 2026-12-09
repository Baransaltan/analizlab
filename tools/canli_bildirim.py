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
TAKIP={};bitti=set()   # TAKIP[maç][seçim]=dict(p0, p_son, z_son, dk, sk, sot, kor, kr): gönderilen seçimlerin takibi
while time.time()-bas<SURE*60:
    if time.time()-lam_t>1800:
        # maç öncesi beklentiler burada da yenilenir (GitHub'ın saatlik zamanlayıcısı gecikebiliyor ya da hiç çalışmayabiliyor)
        try:
            import subprocess; subprocess.run([sys.executable,'tools/canli_lam.py'],timeout=300,capture_output=True)
            LAMD=json.load(open('af/canli_lam.json'))
        except Exception as e: print('beklentiler yerelde yenilenemedi',e); LAMD=get(LAM+'?t=%d'%time.time()) or LAMD
        lam_t=time.time()
    canli=[];yakin=0;simdi=dt.datetime.now(dt.timezone.utc)
    for lg,ad in LIG.items():
        d=get(API+lg+'/scoreboard')
        for ev in (d or {}).get('events',[]):
            c=ev['competitions'][0];st=c['status']['type'].get('state')
            if st=='in': canli.append((lg,ad,ev))
            elif st=='post' and ev['id'] in TAKIP and ev['id'] not in bitti: canli.append((lg,ad,ev))
            elif st=='pre':
                try:
                    if dt.datetime.fromisoformat(ev['date'].replace('Z','+00:00'))-simdi<dt.timedelta(hours=2): yakin+=1
                except Exception: pass
    if not canli and not yakin and not TAKIP:
        bos+=1
        if bos>=3: print('canlı ya da 2 saat içinde başlayacak maç yok; çıkılıyor');break
        time.sleep(300);continue
    bos=0
    for lg,ad,ev in canli:
        s=get(API+lg+'/summary?event='+ev['id'])
        if not s: continue
        hc=s['header']['competitions'][0];st=hc['status'];t=dakika(st);biten=(st.get('type') or {}).get('state')=='post'
        if biten: t=95
        h=next(x for x in hc['competitors'] if x['homeAway']=='home');a=next(x for x in hc['competitors'] if x['homeAway']=='away')
        sk=(int(h.get('score') or 0),int(a.get('score') or 0));I={0:{},1:{}}
        for tm in (s.get('boxscore') or {}).get('teams',[]):
            i=0 if str(tm['team']['id'])==str(h['team']['id']) else 1
            for x in tm.get('statistics',[]):
                try: I[i][x['name']]=float(x.get('displayValue') or 0)
                except Exception: pass
        g=lambda i,k:int(I[i].get(k,0));sot=(g(0,'shotsOnTarget'),g(1,'shotsOnTarget'));kor=(g(0,'wonCorners'),g(1,'wonCorners'));kr=(g(0,'redCards'),g(1,'redCards'))
        L=LAMD.get(ev['id'])
        if not L: continue                          # maç öncesi beklentisi olmayan maçta bildirim yok (yanlış alarm olmasın)
        o=M.motor(L['l'],t,sk,sot,kor,kr,korner_bek=L.get('kor'))
        ev_ad,dep_ad=kisa(h['team']['displayName']),kisa(a['team']['displayName']);mac=f"{ev_ad}–{dep_ad} {t}' {sk[0]}-{sk[1]}"
        # TAKİP: daha önce gönderilen seçimler sonuçlanana kadar izlenir; ihtimal belirgin değişince (8 puan) ya da
        # seçim tutunca / yatınca yeniden haber verilir. Neden değiştiği son bildirimden beri olan istatistikle anlatılır.
        for lab,S in list(TAKIP.get(ev['id'],{}).items()):
            p=M.ihtimal(o,ev_ad,dep_ad,lab)
            if p is None: continue
            if p>=.995 or p<=.005 or biten:
                ok=p>=.5;gonder(baslik_kodla(f"{'✓ Tuttu' if ok else '✗ Tutmadı'}: {lab} · {ev_ad}–{dep_ad}"),f"{mac}{' (maç bitti)' if biten else ''} · önerildiğinde %{100*S['p0']:.0f}, {S['dk']}. dk {S['sk'][0]}-{S['sk'][1]}",3,'white_check_mark' if ok else 'x')
                del TAKIP[ev['id']][lab];continue
            if abs(p-S['p_son'])<.08 or time.time()-S['z_son']<8*60: continue
            ds=(sot[0]-S['sot'][0],sot[1]-S['sot'][1]);dk_=(kor[0]-S['kor'][0],kor[1]-S['kor'][1]);neden=[]
            if sk!=tuple(S['sk']): neden.append(f"skor {S['sk'][0]}-{S['sk'][1]} → {sk[0]}-{sk[1]}")
            if kr!=tuple(S['kr']): neden.append(f"kırmızı kart {kr[0]}-{kr[1]}")
            if sk==tuple(S['sk']) and kr==tuple(S['kr']):
                baski=(ds[0]+.3*dk_[0])-(ds[1]+.3*dk_[1])
                if abs(baski)>=2: neden.append(f"{ev_ad if baski>0 else dep_ad} baskıyı ele aldı")
                neden.append(f"son {t-S['dk']} dk gol yok" if p<S['p_son'] and ('Üst' in lab or 'gol' in lab.lower() or 'kazanır' in lab) else f"{t-S['dk']} dk geçti")
            neden.append(f"bu arada isabetli şut {ds[0]}-{ds[1]}, korner {dk_[0]}-{dk_[1]}")
            yuk=p>S['p_son']
            bas_=(f"Güçlendi %{100*p:.0f}" if yuk else (f"Hâlâ geçerli %{100*p:.0f}" if p>=.70 else f"Zayıfladı %{100*p:.0f}"))
            if gonder(baslik_kodla(f"{bas_}: {lab} · {ev_ad}–{dep_ad}"),f"{mac} · önceki %{100*S['p_son']:.0f}. "+'; '.join(neden)+f".\nAdil oran şimdi {1/max(p,.01):.2f}.",3 if not yuk else 4,'arrow_up' if yuk else 'arrow_down'):
                S.update(p_son=p,z_son=time.time(),dk=t,sk=list(sk),sot=list(sot),kor=list(kor),kr=list(kr))
        if biten:
            bitti.add(ev['id']);TAKIP.pop(ev['id'],None);continue
        if t<15 or t>88: continue
        if time.time()-son.get(ev["id"],0)<3*60: continue   # aynı maç için en fazla 3 dakikada bir
        mesaj=None
        # 'Baskın takım' bildirimi kaldırıldı: geçmiş 720 maçta geride/eşit iken isabetli şutta öne çıkan takım sıradaki golü
        # modelin beklediğinden az attı (%24'e karşı %31). Yalnızca kalibre öneriler gönderilir (%78-92 bandı geçmişte %84 tuttu).
        # 2) güçlü öneri: %78-92 arası, bu maç için daha önce gönderilmemiş
        if True:
            for lab,p in M.oneriler(o,ev_ad,dep_ad,sk,min_p=.78,max_p=.92):
                if ('oneri',ev['id'],lab) in gonderilen: continue
                gonderilen.add(('oneri',ev['id'],lab))
                TAKIP.setdefault(ev['id'],{})[lab]=dict(p0=p,p_son=p,z_son=time.time(),dk=t,sk=list(sk),sot=list(sot),kor=list(kor),kr=list(kr))
                mesaj=(lab+f" (%{100*p:.0f})",f"{mac} · isabetli şut {sot[0]}-{sot[1]}, korner {kor[0]}-{kor[1]}\nAdil oran {1/p:.2f}; iddaa'da daha düşük olabilir. (Geçmiş 720 maçta bu banttaki öneriler %84 tuttu.)",4,'chart_with_upwards_trend');break
        if mesaj and gonder(baslik_kodla(f"{mesaj[0]} · {ev_ad}–{dep_ad}"),mesaj[1],mesaj[2],mesaj[3]): son[ev['id']]=time.time()
    time.sleep(60)
print('izleyici bitti')
