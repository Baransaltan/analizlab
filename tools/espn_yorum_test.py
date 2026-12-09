import json,urllib.request,os
def get(u): return json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=30))
out={}
sb=get('https://site.api.espn.com/apis/site/v2/sports/soccer/uefa.champions/scoreboard?dates=20261208')
ev=[e for e in sb['events'] if 'Bayern' in e['name'] or 'Slavia' in e['name']][0];out['mac']=ev['name']
s=get(f"https://site.api.espn.com/apis/site/v2/sports/soccer/uefa.champions/summary?event={ev['id']}")
out['anahtarlar']=list(s.keys())
c=s.get('commentary') or []
out['yorum_sayisi']=len(c);out['yorum_ornek']=c[:60]
out['keyEvents_ornek']=(s.get('keyEvents') or [])[:8]
out['pickcenter']=[{k:v for k,v in (p or {}).items() if k in('overUnder','overOdds','underOdds','homeTeamOdds','awayTeamOdds','drawOdds')} for p in (s.get('pickcenter') or [])[:1]]
# eski bir lig maçı (Premier Lig, 30 gün önce) de yorum var mı
sb2=get('https://site.api.espn.com/apis/site/v2/sports/soccer/tur.1/scoreboard?dates=20261108');
if sb2.get('events'):
    s2=get(f"https://site.api.espn.com/apis/site/v2/sports/soccer/tur.1/summary?event={sb2['events'][0]['id']}");out['superlig_yorum']=len(s2.get('commentary') or []);out['superlig_mac']=sb2['events'][0]['name']
os.makedirs('af',exist_ok=True);json.dump(out,open('af/espn_yorum_test.json','w'),ensure_ascii=False,indent=1)
