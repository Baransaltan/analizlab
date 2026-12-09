import json,sys,time,os
out={}
def tryget(name,url):
    r={}
    # 1) düz urllib
    import urllib.request
    try:
        q=urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36','Accept':'application/json','Referer':'https://www.sofascore.com/','Origin':'https://www.sofascore.com'})
        b=urllib.request.urlopen(q,timeout=20).read();r['urllib']=('ok',len(b),b[:150].decode('utf-8','ignore'))
    except Exception as e: r['urllib']=('hata',str(e)[:120])
    # 2) curl_cffi (Chrome taklidi)
    try:
        from curl_cffi import requests as cr
        x=cr.get(url,impersonate='chrome',timeout=20,headers={'Referer':'https://www.sofascore.com/'});r['curl_cffi']=(x.status_code,len(x.content),x.text[:150])
    except Exception as e: r['curl_cffi']=('hata',str(e)[:120])
    out[name]=r
tryget('canli','https://api.sofascore.com/api/v1/sport/football/events/live')
tryget('gunluk','https://api.sofascore.com/api/v1/sport/football/scheduled-events/'+time.strftime('%Y-%m-%d'))
# bir maçın eksik oyuncuları (günlük listeden ilk Süper Lig/PL maçı)
try:
    from curl_cffi import requests as cr
    ev=cr.get('https://api.sofascore.com/api/v1/sport/football/scheduled-events/'+time.strftime('%Y-%m-%d'),impersonate='chrome',timeout=20).json().get('events',[])
    out['gunluk_mac_sayisi']=len(ev)
    if ev:
        e=ev[0];out['ornek_mac']=[e['homeTeam']['name'],e['awayTeam']['name'],e['tournament']['name'],e['status']['type']]
        tryget('kadro','https://api.sofascore.com/api/v1/event/%d/lineups'%e['id'])
except Exception as e: out['gunluk_hata']=str(e)[:150]
os.makedirs('af',exist_ok=True);json.dump(out,open('af/sofa_test.json','w'),ensure_ascii=False,indent=1);print(json.dumps(out,ensure_ascii=False)[:2000])
