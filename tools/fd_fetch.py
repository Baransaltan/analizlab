# football-data.co.uk maç istatistikleri + gelecek fikstür -> af/fd/
import urllib.request, os, time
UA={'User-Agent':'Mozilla/5.0 (oran-analiz)'}
L='E0 E1 E2 E3 EC SC0 SP1 SP2 I1 I2 D1 D2 F1 F2 N1 B1 P1 T1 G1'.split()
os.makedirs('af/fd',exist_ok=True)
def get(u):
    for i in range(3):
        try: return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=60).read()
        except Exception as e: err=e; time.sleep(3)
    print('HATA',u,err); return None
for s in ('2425','2526','2627'):
    for d in L:
        p=f'af/fd/{d}_{s}.csv'
        if s!='2627' and os.path.exists(p): continue
        b=get(f'https://www.football-data.co.uk/mmz4281/{s}/{d}.csv')
        if b and b[:3] in (b'Div',b'\xef\xbb\xbfD'): open(p,'wb').write(b)
b=get('https://www.football-data.co.uk/fixtures.csv')
if b: open('af/fd/fixtures.csv','wb').write(b)
print(len(os.listdir('af/fd')),'dosya')
