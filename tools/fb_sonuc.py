import json,sys,urllib.request,os
L=['eng.1','eng.2','eng.3','eng.4','eng.5','ger.1','ger.2','fra.1','fra.2','ita.1','ita.2','esp.1','esp.2','ned.1','por.1','sco.1','tur.1','bel.1','gre.1']
out=[]
for d in sys.argv[1:]:
  for l in L:
    try:
      j=json.load(urllib.request.urlopen(urllib.request.Request(f'https://site.api.espn.com/apis/site/v2/sports/soccer/{l}/scoreboard?dates={d}',headers={'User-Agent':'Mozilla/5.0'}),timeout=30))
    except Exception as e: print(l,d,e); continue
    for ev in j.get('events',[]):
      c=ev['competitions'][0];r={'lig':l,'tarih':ev.get('date'),'durum':c['status']['type'].get('name')}
      for t in c['competitors']:
        k='ev' if t['homeAway']=='home' else 'dep'
        r[k]=t['team'].get('displayName');r[k+'_kisa']=t['team'].get('shortDisplayName');r[k+'_gol']=t.get('score')
        r[k+'_ls']=[x.get('value') for x in t.get('linescores',[])]
        r[k+'_stat']={s['name']:s.get('displayValue') for s in t.get('statistics',[])}
      out.append(r)
os.makedirs('af',exist_ok=True)
json.dump(out,open('af/fb_sonuc.json','w'),ensure_ascii=False,indent=0);print(len(out))
