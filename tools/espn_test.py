import json,urllib.request,os
out={}
def get(url,origin=True):
    h={'User-Agent':'Mozilla/5.0'}
    if origin: h['Origin']='https://baransaltan.github.io'
    r=urllib.request.urlopen(urllib.request.Request(url,headers=h),timeout=30)
    return r.headers.get('Access-Control-Allow-Origin'),json.load(r)
try:
    cors,j=get('https://site.api.espn.com/apis/site/v2/sports/soccer/uefa.champions/scoreboard?dates=20261208')
    out['cors_scoreboard']=cors;ev=j['events'][0];out['ornek']=ev['name'];eid=ev['id']
    cors2,s=get(f'https://site.api.espn.com/apis/site/v2/sports/soccer/uefa.champions/summary?event={eid}')
    out['cors_summary']=cors2
    bs=s.get('boxscore',{}).get('teams',[])
    out['istatistik']=[{x['name']:x.get('displayValue') for x in t.get('statistics',[])} for t in bs][:2]
    c=s.get('header',{}).get('competitions',[{}])[0];out['durum']=c.get('status',{}).get('type',{}).get('name');out['dakika']=c.get('status',{}).get('displayClock')
    out['oranlar']=s.get('odds') or s.get('pickcenter')
    for lg in ('tur.1','eng.1','uefa.europa'):
        cors3,j3=get(f'https://site.api.espn.com/apis/site/v2/sports/soccer/{lg}/scoreboard');out['lig_'+lg]=(cors3,len(j3.get('events',[])))
except Exception as e: out['hata']=str(e)[:300]
os.makedirs('af',exist_ok=True);json.dump(out,open('af/espn_test.json','w'),ensure_ascii=False,indent=1);print(json.dumps(out,ensure_ascii=False)[:3000])
