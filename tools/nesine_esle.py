"""Simülasyon maçlarına Nesine oranlarını bağlar (af/sim.json içine 'nes' alanı). Takım adı + başlama saati (±3 saat) ile eşler."""
import json, re, unicodedata, difflib, datetime as dt
STOP = {'fc', 'afc', 'cf', 'sc', 'ac', 'as', 'ss', 'ssc', 'us', 'cd', 'ud', 'sd', 'rc', 'rcd', 'fk', 'sk', 'sv', 'club', 'de', 'calcio', 'cfc', 'bc', 'ogc', 'sfc', 'kv', 'krc', 'jk', 'the', '1', 'bk', 'if', 'ik', 'aif', 'nk', 'hnk', 'pfc', 'kaa', 'tsg', 'vfb', 'vfl', 'fsv', 'spvgg', 'bsc'}
AL = {'b leverkusen': 'leverkusen', 'bayer leverkusen': 'leverkusen', 'hb sheva': 'hapoel beer sheva', 'hapoel beer': 'hapoel beer sheva', 'r sociedad': 'real sociedad',
      'atl madrid': 'atletico madrid', 'ath madrid': 'atletico madrid', 'ath bilbao': 'athletic bilbao', 'athletic club': 'athletic bilbao', 'b dortmund': 'dortmund',
      'borussia dortmund': 'dortmund', 'b monchengladbach': 'monchengladbach', 'mgladbach': 'monchengladbach', 'man united': 'manchester united', 'man city': 'manchester city',
      'nottm forest': 'nottingham forest', 'sheffield weds': 'sheffield wednesday', 'qpr': 'queens park rangers', 'paris sg': 'paris saint germain', 'psg': 'paris saint germain',
      'inter': 'internazionale', 'sp lisbon': 'sporting', 'sporting cp': 'sporting', 'sp braga': 'braga', 'red star': 'crvena zvezda', 'kizilyildiz': 'crvena zvezda',
      'red star belgrade': 'crvena zvezda', 'e frankfurt': 'eintracht frankfurt', 'ein frankfurt': 'eintracht frankfurt', 'wolves': 'wolverhampton', 'spurs': 'tottenham',
      'west brom': 'west bromwich', 'fc koln': 'koln', '1 fc koln': 'koln', 'cologne': 'koln', 'besiktas': 'besiktas', 'fenerbahce': 'fenerbahce', 'man utd': 'manchester united', 'man united': 'manchester united', 'kizil yildiz': 'crvena zvezda', 'd zagreb': 'dinamo zagreb', 'kopenhag': 'kobenhavn', 'copenhagen': 'kobenhavn', 'stade rennais': 'rennes', 'heart of midlothian': 'hearts', 'j bialystok': 'jagiellonia', 'jagiellonia bialystok': 'jagiellonia', 'sp braga': 'braga', 'g saray': 'galatasaray', 'f bahce': 'fenerbahce', 'r madrid': 'real madrid', 'man city': 'manchester city', 'b munih': 'bayern munich', 'bayern munih': 'bayern munich', 'psv eindhoven': 'psv', 'ajax amsterdam': 'ajax'}
def nrm(n):
    n = unicodedata.normalize('NFKD', (n or '').replace('ı', 'i').replace('İ', 'I')).encode('ascii', 'ignore').decode().lower().replace("'", '').replace('.', ' ').replace('-', ' ')
    n = re.sub(r'\s+', ' ', n).strip()
    for a, b in sorted(AL.items(), key=lambda x: -len(x[0])): n = re.sub(r'\b' + re.escape(a) + r'\b', b, n)
    return ' '.join(x for x in re.split(r'[^a-z0-9]+', n) if x and x not in STOP)
def benz(a, b):
    a, b = nrm(a), nrm(b)
    if not a or not b: return 0
    if a == b: return 1
    if a in b or b in a: return .92
    ta, tb = set(a.split()), set(b.split())
    ort = max((len(x) for x in ta & tb), default=0)
    return max(difflib.SequenceMatcher(None, a, b).ratio(), .85 if ort >= 5 else 0)
if __name__ == '__main__':
    S = json.load(open('af/sim.json')); N = json.load(open('af/nesine.json'))['maclar']
    for x in N: x['_t'] = dt.datetime.fromisoformat(x['t'].replace('Z', '+00:00'))
    es = 0
    for m in S['maclar']:
        m.pop('nes', None)
        if not m.get('t'): continue
        t = dt.datetime.fromisoformat(m['t'].replace('Z', '+00:00')); best = None
        for x in N:
            if abs((x['_t'] - t).total_seconds()) > 3 * 3600 or '(K)' in x['ev'] or re.search(r'\b(U\d\d|II|B)$', x['ev']): continue
            a, b = benz(m['ev'], x['ev']), benz(m['dep'], x['dep'])
            if min(a, b) >= .6 and a + b >= 1.5 and (best is None or a + b > best[0]): best = (a + b, x)
        if best:
            x = best[1]; m['nes'] = {k: v for k, v in x.items() if k not in ('_t', 'lc')}; es += 1
    S['nes_t'] = json.load(open('af/nesine.json')).get('t')
    try:
        HG = json.load(open('af/oran_gecmis.json'))
        for m in S['maclar']:
            if m.get('nes'):
                h = HG.get(str(m['nes']['id']))
                if h and h['s']: m['nes_hr'] = [h['s'][0], h['s'][-1]] if len(h['s']) > 1 else [h['s'][0]]
    except Exception as e: print('hareket eklenemedi', e)
    json.dump(S, open('af/sim.json', 'w'), ensure_ascii=False)
    print('Nesine eşleşen', es, '/', len(S['maclar']))
