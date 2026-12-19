# Avrupa kupası (ESPN) takım adı -> football-data (lig.csv) takım adı. Elle kurulmuş + normalize edilmiş birebir eşleşme.
import re, unicodedata
ALIAS = {
 'AEK Athens':'AEK','Ajax Amsterdam':'Ajax','Athletic Club':'Ath Bilbao','Atlético Madrid':'Ath Madrid',
 'Bayer Leverkusen':'Leverkusen','Borussia Dortmund':'Dortmund','Braga':'Sp Braga','Brighton & Hove Albion':'Brighton',
 'Celta Vigo':'Celta','Feyenoord Rotterdam':'Feyenoord','Eintracht Frankfurt':'Ein Frankfurt','Internazionale':'Inter',
 'Manchester City':'Man City','Manchester United':'Man United','Newcastle United':'Newcastle','Nottingham Forest':"Nott'm Forest",
 'Olympiacos':'Olympiakos','Paris Saint-Germain':'Paris SG','RB Salzburg':None,'Racing Genk':'Genk','KAA Gent':'Gent',
 'Rayo Vallecano':'Vallecano','Real Betis':'Betis','Real Sociedad':'Sociedad','Royal Charleroi SC':'Charleroi',
 'Sint-Truidense':'St Truiden','Sporting CP':'Sp Lisbon','Stade Rennais':'Rennes','Tottenham Hotspur':'Tottenham',
 'Union St.-Gilloise':'St. Gilloise','West Ham United':'West Ham','Vitória de Guimaraes':'Guimaraes','Istanbul Basaksehir':'Buyuksehyr',
 'Heart of Midlothian':'Hearts','FC Utrecht':'Utrecht','FC Twente':'Twente','NEC Nijmegen':'Nijmegen','AFC Bournemouth':'Bournemouth',
 'AS Monaco':'Monaco','AS Roma':'Roma','AC Milan':'Milan','FC Porto':'Porto','Adana Demirspor':'Ad. Demirspor','Cercle Brugge KSV':'Cercle Brugge',
 'FC Midtjylland':None,'Galatasaray':'Galatasaray','Hibernian':'Hibernian','Hibernians':None,'Lausanne Sports':None,
 'SC Freiburg':'Freiburg','TSG Hoffenheim':'Hoffenheim','VfB Stuttgart':'Stuttgart','1. FC Heidenheim 1846':'Heidenheim',
 '1. FC Union Berlin':'Union Berlin','FC Basel':None,'Paok':'PAOK','PSV Eindhoven':'PSV Eindhoven','Club Brugge':'Club Brugge',
 'Anderlecht':'Anderlecht','Lille':'Lille','Rangers':'Rangers','Celtic':'Celtic','Aberdeen':'Aberdeen','Fenerbahce':'Fenerbahce',
 'Besiktas':'Besiktas','Trabzonspor':'Trabzonspor','Samsunspor':'Samsunspor','Antwerp':'Antwerp','Royal Antwerp':'Antwerp',
 'Fiorentina':'Fiorentina','Lazio':'Lazio','Bologna':'Bologna','Atalanta':'Atalanta','Napoli':'Napoli','Juventus':'Juventus',
 'Crystal Palace':'Crystal Palace','Aston Villa':'Aston Villa','Chelsea':'Chelsea','Arsenal':'Arsenal','Liverpool':'Liverpool',
 'Real Madrid':'Real Madrid','Barcelona':'Barcelona','Sevilla':'Sevilla','Valencia':'Valencia','Villarreal':'Villarreal','Girona':'Girona',
 'Real Mallorca':'Mallorca','RB Leipzig':'RB Leipzig','Bayern Munich':'Bayern Munich','Mainz':'Mainz','Mainz 05':'Mainz','Augsburg':'Augsburg',
 'Werder Bremen':'Werder Bremen','Lens':'Lens','Marseille':'Marseille','Lyon':'Lyon','Nice':'Nice','Brest':'Brest','Strasbourg':'Strasbourg','Nantes':'Nantes',
 'Toulouse':'Toulouse','Benfica':'Benfica','Panathinaikos':'Panathinaikos','Alkmaar':'AZ Alkmaar','AZ Alkmaar':'AZ Alkmaar','Go Ahead Eagles':'Go Ahead Eagles',
 'Fulham':'Fulham','Wolverhampton Wanderers':'Wolves','Leeds United':'Leeds','Sunderland':'Sunderland','Brentford':'Brentford','Everton':'Everton',
 'Lyon':'Lyon','Mechelen':'Mechelen','KRC Genk':'Genk','Gent':'Gent','Standard Liege':'Standard','Anderlecht':'Anderlecht','Union SG':'St. Gilloise',
 'Fortuna Sittard':'For Sittard','Heerenveen':'Heerenveen','Sparta Rotterdam':'Sparta Rotterdam','Groningen':'Groningen','Rapid Wien':None,
 'Rio Ave':'Rio Ave','Famalicao':'Famalicao','Gil Vicente':'Gil Vicente','Moreirense':'Moreirense','Estoril':'Estoril','Arouca':'Arouca',
 'Panathinaikos':'Panathinaikos','PAOK Salonika':'PAOK','Olympiakos':'Olympiakos','Aris':'Aris','Aris Thessaloniki':'Aris','Larisa':'Larisa',
 'Konyaspor':'Konyaspor','Kasimpasa':'Kasimpasa','Alanyaspor':'Alanyaspor','Antalyaspor':'Antalyaspor','Kayserispor':'Kayserispor','Rizespor':'Rizespor','Eyupspor':'Eyupspor',
}
ALIAS = {k:v for k,v in ALIAS.items() if v is not None}
def _n(s):
    s=unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode().lower()
    s=re.sub(r"[.'`-]",' ',s)
    return ' '.join(s.split())
def eslestir(avr_adi, lig_adlari):
    """ESPN adını lig.csv adına çevir; bulamazsa None."""
    if avr_adi in ALIAS and ALIAS[avr_adi] in lig_adlari: return ALIAS[avr_adi]
    if avr_adi in lig_adlari: return avr_adi
    ln={_n(t):t for t in lig_adlari}
    n=_n(avr_adi)
    if n in ln: return ln[n]
    # 'FC/AFC/SC...' ön eklerini at
    n2=re.sub(r'^(fc|fk|sc|ssc|ac|as|afc|rc|sk|ksv|krc|1 fc)\s+|\s+(fc|fk|sc|if|ik)$','',n)
    if n2 in ln: return ln[n2]
    return None
