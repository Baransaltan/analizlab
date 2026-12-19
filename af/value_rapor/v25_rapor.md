# Value bet incelemesi: 2.5 Üst (öncelik) ve KG Var — geçmiş veri raporu

*Veri: football-data 19 lig (17.272 maç; 2024-25, 2025-26 = eğitim; 2026-27 = test, 16 Aralık'a kadar), ESPN Avrupa kupaları, iddaa_db (10-19 Aralık 2026). Bet365 oranı ≠ iddaa; iddaa karşılığı için oran ×0.88 kullanıldı (iddaa_db'den ölçülen oran çarpanı ≈0.87). Getiri = 1 birim sabit bahis, ortalama kâr/zarar. "%95 hata" = getirinin ±1.96 standart hatası. n<150 "⚠küçük".*

## En başta: ne bulduk (10 madde)

1. **iddaa oranlarıyla (Bet365 ×0.88) test sezonunda (2026-27) kâr eden hiçbir kural bulunamadı.** 2.5 Üst'te 1.60+ seçimlerin tümü: eğitimde -15.3%, testte -14.6% (n=2126). Hiçbir filtre/model iddaa'da pozitif getiri vermedi (720 filtrenin 0'ı).
2. **Piyasa verimli, marj ise aşılamaz büyüklükte.** Bet365 açılış oranıyla 1.60+ Üst: eğitim -3.8% (n=11978), test -3.0% (n=2126); tutma %52.3 vs oranın ima ettiği %53.7. Gerçek iddaa verisinde 1/Üst+1/Alt = 1.206 (≈%17 marj; n=1382) → x0.88 varsayımı doğrulandı (≈0.87). Kâr için tutma oranının piyasanın ~%14 üstünde olması gerekir.
3. **En sık tekrar eden grup: Bet365 1.60-1.75** (tutma eğitim %58.0, test %60.8); **en az kaybettiren de aynı grup** (eğitim -2.0%, test +2.6% ±%5.8; iddaa ×0.88: -13.8% / -9.7%). Ama bu grup iddaa'da ~1.41-1.54'e denk gelir (1.60 altı) ve iddaa'da yine eksidir.
4. **2.40+ (uzun oranlı Üst) ilginç ama kanıtsız:** eğitimde +7.1% (n=701, ±%9.6; iki sezonda da +%7), testte n=28 ⚠ (anlamsız). iddaa ×0.88'de eğitimde bile -5.8%.
5. **Oran hareketi:** açılıştan kapanışa oranı düşen Üst seçimler açılış oranından +%2.1 (eğitim) / +%2.7 (test) kazandırır, ama bu hareket maç öncesi *sonradan* bilinir; kapanış oranıyla alırsanız -3.9% / -3.7%. "Açılışta al"ın genel CLV'si ≈ %0 (-0.1%): açılış çizgisinde sistematik fark yok; hareket yönünü önceden bilmeden avantaj yok.
6. **Filtre taraması: 720 filtre denendi** (714 tanesinde eğitim n≥300). Eğitimde iki sezonda da ROI>0 olan 13 filtre çıktı; bunların testte 5'i pozitif, ortalama test ROI'si -2.5% (test baz ROI'si −%3.4'ten ayırt edilemez). Eğitim/test ROI korelasyonu ≈ 0.03 → bulunan "desenler" kalıcı değil. En yüksek eğitim t-değeri 1.79; çoklu deneme düzeltmesiyle (Bonferroni) p≈1 (anlamsız).
7. **Lojistik model piyasayı geçemiyor:** testte log-kayıp piyasa 0.6680, piyasa+gol özellikleri 0.6679, +şut/korner 0.6677; yalnız özellikler (piyasasız) 0.6732, AUC 0.585 vs piyasa 0.604. Modelin piyasadan ≥%3 yüksek bulduğu 1.60+ seçimler testte Bet365 oranıyla +%5.6 (n=56) / +%8.8 (n=188) göründü ama hata payı ±%23 (A) / ±%12 (B) ve sıfırı içeriyor; eğitimde (iyimser) +%3.0 / +%0.6 ve 2024-25→2025-26 yürüyen testte +%0.7 (n=462) — kalıcı değil; iddaa ×0.88'de hepsi eksi, "model p×oran×0.88>1" koşulu hiç oluşmadı (n=0).
8. **Korner üreten takım gol de üretiyor mu?** Çok az: son10 korner ortalaması ile toplam gol korelasyonu 0.08 (şut 0.13, piyasa 0.23). Korner çeyrekleri Üst'ü piyasadan en fazla +%2.2 puan aşıyor; piyasa bunu zaten fiyatlıyor, ek value yok.
9. **KG Var:** football-data'da oran yok; sıklık eğitimde %53.7, testte %56.7 (başabaş oranı ≈1.86 / 1.76). Üst oranı yükseldikçe ve büyük favori arttıkça KG Var düşer (fav >%70: %49.7). Gerçek iddaa oranıyla 1.60+ KG Var: n=583, tutma %46.7, getiri -14.9% (±%7.5); 1.60+ iddaa 2.5 Üst: n=550, tutma %43.1, getiri -22.0% (±%7.6). Örnek yalnızca 9 gün ve çoğu alt lig/amatör.
10. **Avrupa kupaları ligden farklı değil:** p_u25<0.57 (1.60+ karşılığı) n=621, tutma %50.6 vs piyasa %49.6 (lig testinde %50.5 vs %49.7). Marjlı fiyatla getiri ≈ −%3 (Bet365), ≈ −%15 (iddaa). Kupalarda fark yok; kupa verisinde gerçek oran olmadığı için ROI bir tahmindir.

**Sonuç:** iddaa'da 1.60+ 2.5 Üst ve KG Var oynamak, geçmiş veri ve test sezonuna göre ortalama −%10…−%22 kaybettirir. "Value bet" sekmesi *kâr vaat eden* bir liste olarak sunulmamalı; en fazla "en az kaybettiren / izlemeye değer" etiketiyle ve bu uyarıyla gösterilmeli.


---
## 1) Bet365 2.5 Üst, açılış oranı > 1.60: oran gruplarına göre

Getiri sütunları: **açılış** = açılış oranıyla bahis, **kapanış** = aynı maçlarda kapanış oranıyla, **iddaa ×0.88** = açılış oranı ×0.88.

**Eğitim (2024-25 + 2025-26)**

| Grup | n | Tutma | Oranın ima ettiği | Getiri (açılış) | Getiri (kapanış) | Getiri (iddaa ×0.88) | %95 hata payı |
|---|---|---|---|---|---|---|---|
| 1.60-1.75 | 2776 | %58.0 | %59.2 | -2.0% | -1.8% | -13.8% | ±%3.1 |
| 1.75-1.90 | 2133 | %51.1 | %54.2 | -5.6% | -5.6% | -16.9% | ±%3.9 |
| 1.90-2.10 | 4078 | %47.1 | %49.6 | -5.1% | -5.3% | -16.5% | ±%3.1 |
| 2.10-2.40 | 2290 | %42.1 | %44.4 | -5.2% | -4.6% | -16.6% | ±%4.6 |
| 2.40+ | 701 | %40.7 | %37.9 | +7.1% | +8.1% | -5.8% | ±%9.6 |
| TÜMÜ >1.60 | 11978 | %49.0 | %50.9 | -3.8% | -3.6% | -15.3% | ±%1.8 |

**Test (2026-27)**

| Grup | n | Tutma | Oranın ima ettiği | Getiri (açılış) | Getiri (kapanış) | Getiri (iddaa ×0.88) | %95 hata payı |
|---|---|---|---|---|---|---|---|
| 1.60-1.75 | 775 | %60.8 | %59.3 | +2.6% | +2.8% | -9.7% | ±%5.8 |
| 1.75-1.90 | 480 | %50.4 | %54.4 | -7.4% | -7.9% | -18.5% | ±%8.2 |
| 1.90-2.10 | 650 | %47.5 | %49.8 | -4.7% | -4.7% | -16.1% | ±%7.7 |
| 2.10-2.40 | 193 | %40.9 | %44.6 | -8.4% | -8.4% | -19.4% | ±%15.6 |
| 2.40+ | 28 ⚠küçük | %35.7 | %37.6 | -4.5% | -8.2% | -15.9% | ±%48.6 |
| TÜMÜ >1.60 | 2126 | %52.3 | %53.7 | -3.0% | -3.1% | -14.6% | ±%4.0 |

Sezonlara ayrılmış (kararlılık):

2024-25

| Grup | n | Tutma | Oranın ima ettiği | Getiri (açılış) | Getiri (kapanış) | Getiri (iddaa ×0.88) | %95 hata payı |
|---|---|---|---|---|---|---|---|
| 1.60-1.75 | 1344 | %56.3 | %59.2 | -4.8% | -4.4% | -16.2% | ±%4.5 |
| 1.75-1.90 | 954 | %51.5 | %54.1 | -4.8% | -4.8% | -16.2% | ±%5.9 |
| 1.90-2.10 | 2086 | %46.5 | %49.5 | -6.2% | -6.2% | -17.4% | ±%4.3 |
| 2.10-2.40 | 1178 | %40.7 | %44.4 | -8.2% | -7.4% | -19.2% | ±%6.3 |
| 2.40+ | 428 | %40.4 | %37.7 | +7.3% | +7.6% | -5.6% | ±%12.4 |
| TÜMÜ >1.60 | 5990 | %47.9 | %50.6 | -5.1% | -4.8% | -16.5% | ±%2.5 |

2025-26

| Grup | n | Tutma | Oranın ima ettiği | Getiri (açılış) | Getiri (kapanış) | Getiri (iddaa ×0.88) | %95 hata payı |
|---|---|---|---|---|---|---|---|
| 1.60-1.75 | 1432 | %59.5 | %59.2 | +0.6% | +0.6% | -11.5% | ±%4.3 |
| 1.75-1.90 | 1179 | %50.8 | %54.2 | -6.3% | -6.3% | -17.5% | ±%5.3 |
| 1.90-2.10 | 1992 | %47.6 | %49.6 | -3.9% | -4.3% | -15.5% | ±%4.4 |
| 2.10-2.40 | 1112 | %43.6 | %44.5 | -2.1% | -1.6% | -13.8% | ±%6.6 |
| 2.40+ | 273 | %41.0 | %38.1 | +6.8% | +8.9% | -6.0% | ±%15.3 |
| TÜMÜ >1.60 | 5988 | %50.1 | %51.3 | -2.5% | -2.4% | -14.2% | ±%2.5 |

Okuma:
- En sık tutan grup 1.60-1.75 (düşük oran, doğal olarak); en az kaybettiren de odur. 1.75-2.40 arası gruplar eğitimde −%5…−%6, testte −%5…−%8 kaybettiriyor (oranın ima ettiğinden 2-5 puan az tutuyor; marj + hafif aşırı iyimserlik; her iki dönemde de hepsi eksi).
- 2.40+ grubunda tutma ima edilenin üstünde (%40.7 vs %37.9, iki sezonda da). Ancak testte n=28; kanıt yok. Uzun oranlı Üst'ler hafif az fiyatlanıyor olabilir; ama bu, test örneği yetersiz olduğundan sınanamadı.
- iddaa'da fiilen 1.60+ kalan alt küme (Bet365 > 1.818): eğitim n=8577 getiri açılışta −%3.9, iddaa ×0.88 −%15.4; test n=1153 getiri −%6.4 / −%17.7.
- Ölçüm notu: bu bölümdeki "iddaa ×0.88" sütunu Bet365 >1.60 olan *aynı maçların* iddaa karşılığıdır; iddaa'da 1.60+ olanlar yalnız Bet365 >1.82 olanlardır. Gerçek iddaa oranlarıyla karşılaştırma Bölüm 4'te.

## 2) Oran hareketi (açılış → kapanış) ve CLV

Sınıflar: kapanış oranı açılışa göre < −%2 (düştü), ±%2 (sabit), > +%2 (yükseldi). CLV = açılış oranı / kapanış oranı − 1 (açılışta almanın oran kazancı).

Eğitim

| Hareket | n | Tutma | Açılış ima | Kapanış ima | Getiri açılışta al | Getiri kapanışta al | iddaa ×0.88 (açılış) | CLV (oran) |
|---|---|---|---|---|---|---|---|---|
| düştü(<-%2) | 3948 | %51.8 | %51.0 | %54.2 | +2.1% | -3.9% | -10.1% | +6.3% |
| sabit(±%2) | 3771 | %49.6 | %51.5 | %51.5 | -4.1% | -4.1% | -15.6% | +0.1% |
| yükseldi(>+%2) | 4259 | %45.9 | %50.5 | %47.3 | -9.0% | -2.9% | -19.9% | -6.3% |
| TÜMÜ | 11978 | %49.0 | %50.9 | %50.9 | -3.8% | -3.6% | -15.3% | -0.1% |

Test

| Hareket | n | Tutma | Açılış ima | Kapanış ima | Getiri açılışta al | Getiri kapanışta al | iddaa ×0.88 (açılış) | CLV (oran) |
|---|---|---|---|---|---|---|---|---|
| düştü(<-%2) | 746 | %55.0 | %53.3 | %56.8 | +2.7% | -3.7% | -9.7% | +6.5% |
| sabit(±%2) | 661 | %51.1 | %54.5 | %54.5 | -6.6% | -6.6% | -17.8% | +0.0% |
| yükseldi(>+%2) | 719 | %50.5 | %53.3 | %49.8 | -5.4% | +0.9% | -16.8% | -6.4% |
| TÜMÜ | 2126 | %52.3 | %53.7 | %53.7 | -3.0% | -3.1% | -14.6% | +0.1% |

Okuma:
- Oran düşünce (para Üst'e gelince) Üst gerçekten daha sık tutuyor (eğitimde tutma %51.8, açılışın ima ettiği %51.0; oran yükselen grupta tutma %45.9 vs ima %50.5). Yani kapanış çizgisi açılıştan *daha doğru*: hareket bilgi taşıyor. Açılışta almanın düşen gruptaki kazancı (+%2.1/+%2.7) ancak o hareketi *önceden* bilerek elde edilir; yükselen grupta aynı açılış alımı −%9.0 (eğitim) kaybettirir. Ortalama CLV ≈ %0.
- **Uygulanabilir olan kapanıştan almaktır:** getiri eğitim -3.6%, test -3.1%; hiçbir hareket grubunda kapanıştan alma kâr getirmiyor (testteki yükselen grup +%0.9, n=719, hata payı ±%6.9 → gürültü).
- iddaa'da açılış/kapanış ayrımı bu verideki Bet365 serisinden bağımsız; iddaa_db'de açılış ve kapanış oranı neredeyse aynı (Üst: ima 0.548 / 0.546).

## 3) Value arayışı: maç öncesi özellikler, filtre taraması ve model

**Yöntem.** Özellikler yalnızca maç tarihinden *önceki* maçlardan hesaplandı (son 10 maç, en az 5; ev/dep son 5 yer formu; lig ortalaması o güne kadar). Evren: Bet365 açılış Üst >1.60 ve her iki takımda ≥5 geçmiş maç (eğitim n=10.924, test n=1.909; baz ROI eğitim −%3.4, test −%3.4). Filtre eşikleri yalnızca eğitimden (çeyrek/kantil) alındı.

**Denenen filtre sayısı: 720** (108 tekli: 18 özellik × yüksek/düşük × %20/%33/%50 dilimi; 612 ikili: 153 özellik çifti × 4 yön kombinasyonu, %40 dilimleri). 714 tanesi eğitimde n≥300. Özellikler: beklenen gol (atılan/yenen), iki takımın toplam gol ortalaması, son10 Üst oranı, son10 KG Var oranı, şut, isabetli şut, korner ortalamaları, favorilik (1X2 marjsız), lig Üst/gol ortalaması, ev/dep yer formu, sezon dönemi, piyasa Üst olasılığı/oranı. KG oranı özelliği (football-data'da yok) yerine KG *sonuç* oranı kullanıldı.

**Seçim kuralı:** eğitimde ROI>0 ve her iki eğitim sezonunda da ROI>0 ve test n≥100.

- Geçen filtre: **13**; testte pozitif olan: **5**; geçenlerin ortalama test ROI'si **-2.5%** (test baz ROI'si −%3.4).
- Eğitimde t>1.645 (tek taraflı %5) olan filtre: **1** (en iyisi t=1.79; 720 denemeyle Bonferroni p ≈ 1).
- n_test≥100 olan 665 filtrenin testte pozitif getirenleri 89 (%13); eğitim-test ROI korelasyonu 0.03; testte ROI>0 olanların hiçbiri iddaa ×0.88'de pozitif değil (en iyi −%1.5).
- iddaa ×0.88 ile eğitimde bile ROI>0 olan filtre: **0**.

| Filtre (eğitimde ROI>0, iki sezonda da) | n eğitim | ROI eğitim | t | n test | Tutma test | ROI test (açılış) | ROI test (iddaa ×0.88) |
|---|---|---|---|---|---|---|---|
| lig_gol düşük %40 & p_u_ac yüksek %40 | 1109 | +4.8% | 1.79 | 175 | %56.6 | +0.6% | -11.5% |
| lig_gol düşük %40 & h_ga10 düşük %40 | 2067 | +2.6% | 1.13 | 159 | %51.6 | -0.7% | -12.6% |
| lig_gol düşük %40 & a_ga10 düşük %40 | 2204 | +1.9% | 0.85 | 175 | %53.7 | +2.7% | -9.6% |
| sut10_ort yüksek %40 & h_ga10 düşük %40 | 1483 | +1.7% | 0.69 | 454 | %51.1 | -6.7% | -17.9% |
| kor10_ort yüksek %40 & a_ga10 düşük %40 | 1740 | +1.3% | 0.55 | 283 | %52.3 | -4.7% | -16.1% |
| ust10_ort düşük %40 & sut10_ort yüksek %40 | 1396 | +1.2% | 0.45 | 384 | %51.6 | -2.4% | -14.1% |
| lig_gol düşük %40 & a_gf10 yüksek %40 | 1517 | +1.1% | 0.42 | 150 | %54.0 | +2.9% | -9.5% |
| fav yüksek %40 & lig_gol düşük %40 | 1559 | +0.8% | 0.30 | 152 | %55.9 | +3.7% | -8.8% |

Testte "en iyi görünen" filtreler (bu seçim yanlılıklıdır: 665 filtreden test sonucuna bakarak en iyisini seçmek; eğitimde hepsi negatif):

| Filtre | n eğitim | ROI eğitim | n test | ROI test (açılış) | ROI test (iddaa) |
|---|---|---|---|---|---|
| lig_gol düşük %40 & h_gf10 yüksek %40 | 1788 | -1.1% | 187 | +11.9% | -1.5% |
| form_yer yüksek %40 & a_ga10 düşük %40 | 1611 | -3.3% | 320 | +9.2% | -3.9% |
| ust10_ort yüksek %40 & lig_gol düşük %40 | 1883 | -1.8% | 197 | +7.8% | -5.2% |
| fav yüksek %40 & a_ga10 düşük %40 | 1852 | -2.9% | 258 | +7.7% | -5.2% |
| isut10_ort yüksek %40 & a_gf10 düşük %40 | 1639 | -1.3% | 385 | +6.8% | -6.0% |

### Lojistik model

P(2.5 Üst) ~ piyasa logit(marjsız açılış olasılığı) + beklenen gol + son10 Üst/KG oranları + yer formu + lig Üst oranı + favorilik + sezon dönemi (+ şut/isabetli şut/korner). Eğitim 2024-25+2025-26 (tüm maçlar), test 2026-27.

| Model (test 2026-27, tüm maçlar) | n | Log-kayıp (düşük iyi) | Brier | AUC |
|---|---|---|---|---|
| piyasa(açılış, ham) | 2757 | 0.6680 | 0.2377 | 0.604 |
| piyasa-yalnız lojistik | 2757 | 0.6674 | 0.2375 | 0.604 |
| piyasa+gol özellikleri | 2757 | 0.6679 | 0.2377 | 0.605 |
| piyasa+tüm özellikler(şut/korner dahil) | 2757 | 0.6677 | 0.2376 | 0.605 |
| özellikler (piyasa YOK) | 2757 | 0.6732 | 0.2403 | 0.585 |

Piyasa kapanış olasılığının log-kaybı aynı maçlarda 0.6652 (açılıştan iyi): özellikler piyasanın bilmediği bir şey eklemiyor. Piyasasız özellik modeli belirgin zayıf (AUC 0.585 vs 0.604). Model katsayıları: piyasa logit'i baskın (0.37-0.39 standartlaşmış), diğerleri |≤0.05|.

**Modelin piyasadan yüksek bulduğu 1.60+ seçimler — test (2026-27)**

Model A: piyasa+gol özellikleri

| Seçim | n | Tutma | Model p | Piyasa ima | Getiri (açılış) | Getiri (kapanış) | iddaa ×0.88 | %95 hata |
|---|---|---|---|---|---|---|---|---|
| tüm 1.60+ | 1909 | %52.1 | %51.6 | %53.8 | -3.4% | -3.3% | -15.0% | ±%4.2 |
| edge ≥ 0.02 | 243 | %57.2 | %55.9 | %56.2 | +0.6% | +0.3% | -11.4% | ±%11.0 |
| edge ≥ 0.03 | 56 ⚠küçük | %60.7 | %58.0 | %57.5 | +5.6% | +5.3% | -7.0% | ±%22.5 |
| edge ≥ 0.04 | 10 ⚠küçük | %70.0 | %60.2 | %59.0 | +17.2% | +17.9% | +3.1% | ±%50.2 |
| edge ≥ 0.05 | 1 ⚠küçük | %0.0 | %62.0 | %59.9 | -100.0% | -100.0% | -100.0% | – |
| edge ≥ 0.07 | 0 | – | – | – | – | – | – | – |
| model EV(açılış)>0 ve edge≥0.03 | 44 ⚠küçük | %63.6 | %57.7 | %56.9 | +11.2% | +11.2% | -2.2% | ±%25.2 |
| model p×odds×0.88>1 (iddaa'da +EV) | 0 | – | – | – | – | – | – | – |

Model B: piyasa+tüm özellikler(şut/korner dahil)

| Seçim | n | Tutma | Model p | Piyasa ima | Getiri (açılış) | Getiri (kapanış) | iddaa ×0.88 | %95 hata |
|---|---|---|---|---|---|---|---|---|
| tüm 1.60+ | 1909 | %52.1 | %51.8 | %53.8 | -3.4% | -3.3% | -15.0% | ±%4.2 |
| edge ≥ 0.02 | 463 | %56.8 | %55.7 | %55.7 | +2.0% | +1.5% | -10.3% | ±%8.2 |
| edge ≥ 0.03 | 188 | %61.7 | %57.4 | %56.6 | +8.8% | +7.6% | -4.3% | ±%12.4 |
| edge ≥ 0.04 | 57 ⚠küçük | %66.7 | %59.3 | %57.8 | +15.0% | +11.8% | +1.2% | ±%21.4 |
| edge ≥ 0.05 | 11 ⚠küçük | %72.7 | %60.5 | %58.2 | +24.2% | +24.8% | +9.3% | ±%47.4 |
| edge ≥ 0.07 | 0 | – | – | – | – | – | – | – |
| model EV(açılış)>0 ve edge≥0.03 | 166 | %63.3 | %57.1 | %56.2 | +12.1% | +10.8% | -1.4% | ±%13.1 |
| model p×odds×0.88>1 (iddaa'da +EV) | 0 | – | – | – | – | – | – | – |

Aynı seçim kuralının *eğitim* dönemi (model içi, iyimser — eğitim ROI'si bile zayıf):

| Seçim | n | Tutma | Model p | Piyasa ima | Getiri (açılış) | Getiri (kapanış) | iddaa ×0.88 | %95 hata |
|---|---|---|---|---|---|---|---|---|
| tüm 1.60+ | 10924 | %49.2 | %49.2 | %51.0 | -3.4% | -3.3% | -15.0% | ±%1.9 |
| edge ≥ 0.02 | 2408 | %54.2 | %53.2 | %53.1 | +2.2% | +2.4% | -10.1% | ±%3.8 |
| edge ≥ 0.03 | 771 | %56.0 | %55.4 | %54.4 | +3.0% | +3.1% | -9.4% | ±%6.5 |
| edge ≥ 0.04 | 162 | %55.6 | %57.5 | %55.8 | -0.3% | +0.6% | -12.3% | ±%13.9 |
| edge ≥ 0.05 | 15 ⚠küçük | %60.0 | %59.3 | %57.1 | +4.5% | +7.2% | -8.0% | ±%44.9 |
| edge ≥ 0.07 | 0 | – | – | – | – | – | – | – |

| Seçim | n | Tutma | Model p | Piyasa ima | Getiri (açılış) | Getiri (kapanış) | iddaa ×0.88 | %95 hata |
|---|---|---|---|---|---|---|---|---|
| tüm 1.60+ | 10924 | %49.2 | %49.2 | %51.0 | -3.4% | -3.3% | -15.0% | ±%1.9 |
| edge ≥ 0.02 | 2907 | %53.5 | %52.6 | %52.2 | +2.4% | +1.9% | -9.9% | ±%3.5 |
| edge ≥ 0.03 | 1282 | %53.0 | %54.0 | %52.8 | +0.6% | -0.0% | -11.5% | ±%5.2 |
| edge ≥ 0.04 | 412 | %53.2 | %55.5 | %53.6 | -1.1% | -1.5% | -13.0% | ±%9.1 |
| edge ≥ 0.05 | 95 ⚠küçük | %56.8 | %57.3 | %54.4 | +5.4% | +4.6% | -7.2% | ±%18.8 |
| edge ≥ 0.07 | 3 ⚠küçük | %66.7 | %57.4 | %52.3 | +34.3% | +30.0% | +18.2% | ±%132.5 |

Yürüyen kontrol (2024-25'te kur, 2025-26'da sına, model A): edge≥0.03 → n=462, getiri +%0.7, iddaa ×0.88 −%11.4; edge≥0.05 → n=42 ⚠, −%9.5.

Yorum: test sezonunda model B'nin edge≥0.03 seçimleri açılış oranlarıyla +%8.8 (n=188, ±%12.4) gösteriyor; ancak aynı kural eğitimde +%0.6, yürüyen testte +%0.7 verdi, hata payı sıfırı içeriyor ve iddaa oranlarında hepsi negatif. Bunu "value" olarak değil, **izleme adayı** olarak ele alıyoruz.

**Korner üreten takım gol de üretiyor mu?** Son10 maç başı korner ile maçın toplam golü korelasyonu 0.076 (şut 0.125; piyasa Üst olasılığı 0.228; son10 korner ile beklenen gol 0.178). Korner çeyreklerine göre:

| Son10 maç başı korner (çeyrek) | n | Üst tutma | Piyasa p (açılış) | Fark |
|---|---|---|---|---|
| Q1 düşük | 3722 | %48.8 | %48.2 | +0.6% |
| Q2 | 3860 | %52.8 | %50.6 | +2.2% |
| Q3 | 3447 | %52.6 | %52.4 | +0.2% |
| Q4 yüksek | 3650 | %55.9 | %54.8 | +1.1% |

Üst oranı yüksek-korner takımlarda yalnızca ~%1 puan piyasanın üstünde — piyasa bunu zaten içeriyor.

Not: test sezonu (Ağu-Ara) gol bakımından daha yüksek (tutma %52.1 vs eğitimin aynı ayları %48.6/%49.1) ama piyasa da bunu fiyatladı (ima %53.8); baz ROI aynı (−%3.4).

## 4) KG Var

**4a) football-data'da KG oranı yok.** Sonuç sıklığı; "KG Var başabaş oranı" = 1/sıklık (marj yok sayılarak: iddaa oranı bunun üstünde olmalı ki value olsun).

Üst açılış oran grubuna göre — eğitim

| Grup | n | KG Var | 2.5 Üst | İkisi birlikte | KG Var (Üst olan maçlarda) | Üst (KG Var olan maçlarda) | KG Var başabaş oran |
|---|---|---|---|---|---|---|---|
| <=1.60 | 2257 | %58.3 | %65.3 | %49.4 | %75.7 | %84.7 | 1.72 |
| 1.60-1.75 | 2776 | %57.6 | %58.0 | %46.9 | %80.9 | %81.4 | 1.74 |
| 1.75-1.90 | 2133 | %53.7 | %51.1 | %40.2 | %78.7 | %74.9 | 1.86 |
| 1.90-2.10 | 4078 | %51.4 | %47.1 | %38.5 | %81.9 | %75.0 | 1.95 |
| 2.10-2.40 | 2290 | %50.2 | %42.1 | %35.4 | %83.9 | %70.5 | 1.99 |
| 2.40+ | 701 | %48.6 | %40.7 | %34.8 | %85.6 | %71.6 | 2.06 |

Üst açılış oran grubuna göre — test

| Grup | n | KG Var | 2.5 Üst | İkisi birlikte | KG Var (Üst olan maçlarda) | Üst (KG Var olan maçlarda) | KG Var başabaş oran |
|---|---|---|---|---|---|---|---|
| <=1.60 | 899 | %60.3 | %67.1 | %52.5 | %78.3 | %87.1 | 1.66 |
| 1.60-1.75 | 775 | %58.1 | %60.8 | %47.7 | %78.6 | %82.2 | 1.72 |
| 1.75-1.90 | 480 | %54.2 | %50.4 | %41.0 | %81.4 | %75.8 | 1.85 |
| 1.90-2.10 | 650 | %53.1 | %47.5 | %40.9 | %86.1 | %77.1 | 1.88 |
| 2.10-2.40 | 193 | %53.4 | %40.9 | %34.7 | %84.8 | %65.0 | 1.87 |
| 2.40+ | 28 | %50.0 | %35.7 | %25.0 | %70.0 | %50.0 | 2.00 |

Favoriliğe göre (1X2 marjsız favori olasılığı) — eğitim

| Grup | n | KG Var | 2.5 Üst | İkisi birlikte | KG Var (Üst olan maçlarda) | Üst (KG Var olan maçlarda) | KG Var başabaş oran |
|---|---|---|---|---|---|---|---|
| <%40 (dengeli) | 2794 | %54.9 | %46.7 | %39.5 | %84.5 | %72.0 | 1.82 |
| %40-50 | 5585 | %54.1 | %48.9 | %41.0 | %83.8 | %75.8 | 1.85 |
| %50-60 | 3333 | %53.8 | %52.5 | %42.4 | %80.8 | %78.8 | 1.86 |
| %60-70 | 1593 | %52.5 | %59.0 | %43.5 | %73.7 | %82.9 | 1.91 |
| >%70 (büyük fav.) | 930 | %49.7 | %66.2 | %43.2 | %65.3 | %87.0 | 2.01 |

Favoriliğe göre — test

| Grup | n | KG Var | 2.5 Üst | İkisi birlikte | KG Var (Üst olan maçlarda) | Üst (KG Var olan maçlarda) | KG Var başabaş oran |
|---|---|---|---|---|---|---|---|
| <%40 (dengeli) | 539 | %55.3 | %50.3 | %41.6 | %82.7 | %75.2 | 1.81 |
| %40-50 | 1213 | %57.3 | %54.1 | %45.5 | %84.1 | %79.4 | 1.75 |
| %50-60 | 706 | %60.3 | %58.5 | %48.7 | %83.3 | %80.8 | 1.66 |
| %60-70 | 356 | %51.4 | %62.1 | %44.4 | %71.5 | %86.3 | 1.95 |
| >%70 (büyük fav.) | 211 | %53.1 | %72.5 | %47.9 | %66.0 | %90.2 | 1.88 |

Okuma: KG Var, Üst oranı düştükçe artar (%57.6 → %48.6); Üst gelen maçların ≈%80'inde KG Var da vardır; KG Var olan maçların %70-85'i Üst'tür. İkisinin birlikte gerçekleşmesi 1.60-1.75 grubunda %47, 2.40+ grubunda %35 (eğitim): kombine bahsin adil oranı 2.1-2.9. Büyük favori maçlarda (>%70) KG Var yalnız %49.7 (test %53), buna karşılık Üst %66-72 → favori maçlarda "Üst var, KG Yok" daha olası; dengeli maçlarda KG Var Üst'ten sık. Sıklığın marjsız oran karşılığı 1.7-2.0; iddaa KG Var oranları bu seviyedeyse value yoktur (aşağıda gerçek veri).

**4b) Gerçek iddaa oranları (iddaa_db, 10-19 Aralık 2026; sonuçlu 1711 maç; w[3]/w[5] skorla %100 tutarlı doğrulandı).** Getiri iddaa'nın kendi oranıyla (çarpan yok).

| Pazar | iddaa oran grubu | n | Tutma | Oranın ima ettiği | Getiri (açılış oranı) | Getiri (kapanış oranı) | %95 hata |
|---|---|---|---|---|---|---|---|
| iddaa 2.5 Üst | 1.60+ | 550 | %43.1 | %54.8 | -22.0% | -21.5% | ±%7.6 |
| iddaa 2.5 Üst | 1.60-1.75 | 239 | %52.3 | %59.6 | -12.1% | -11.6% | ±%10.7 |
| iddaa 2.5 Üst | 1.75-1.90 | 152 | %40.8 | %54.7 | -25.6% | -24.9% | ±%14.3 |
| iddaa 2.5 Üst | 1.90-2.20 | 129 ⚠küçük | %33.3 | %48.9 | -31.5% | -31.0% | ±%16.8 |
| iddaa 2.5 Üst | 2.20+ | 30 ⚠küçük | %23.3 | %41.4 | -42.1% | -41.7% | ±%38.3 |
| iddaa 2.5 Üst | kapanış>1.60 (kapanıştan al) | 614 | %45.8 | %54.4 | -16.5% | -16.5% | ±%7.3 |
| iddaa KG Var | 1.60+ | 583 | %46.7 | %55.1 | -14.9% | -15.1% | ±%7.5 |
| iddaa KG Var | 1.60-1.75 | 269 | %47.6 | %59.8 | -20.6% | -20.6% | ±%10.0 |
| iddaa KG Var | 1.75-1.90 | 150 | %49.3 | %54.6 | -9.6% | -9.8% | ±%14.7 |
| iddaa KG Var | 1.90-2.20 | 128 ⚠küçük | %45.3 | %49.7 | -8.4% | -7.7% | ±%17.5 |
| iddaa KG Var | 2.20+ | 36 ⚠küçük | %33.3 | %41.6 | -17.9% | -22.2% | ±%39.2 |
| iddaa KG Var | kapanış>1.60 (kapanıştan al) | 656 | %47.9 | %54.9 | -12.8% | -12.8% | ±%7.0 |

- iddaa marjı: 1/Üst+1/Alt ortalaması 1.206 (n=1382), 1/KGV+1/KGY 1.208 (n=1644): ödeme oranı ≈%83. Bet365'in 1.05'ine göre çarpan 1.05/1.206 ≈ 0.87.
- 1.60+ Üst: tutma %43.1 vs marjsız piyasa olasılığı ≈%45; getiri -22.0%. 1.60+ KG Var: tutma %46.7 vs ≈%45; getiri -14.9%. Hiçbir oran grubunda pozitif getiri yok; en az kaybettiren KG Var 1.75-2.20 grupları (−%8…−%10) ama n=150/128 (⚠ küçük; ±%15-17 hata payı).
- Örneklem çoğunlukla alt lig / gençler / amatör ligler (İspanya 3. Fed., Gençler Onur, Kenya vb.); büyük liglerde 1.60+ Üst n=145 (−%23.0), KG Var n=195 (−%16.2). 9 gün = kısa süre; sonuçlar gösterge, kanıt değil.
- iddaa_db'deki bizim `sim` olasılıkları yalnız 74 (Üst) / 77 (KG Var) 1.60+ maçta var ve çok az seçim üretiyor (n≤1); değerlendirilemedi.

## 5) Avrupa kupaları vs lig (p_u25 marjsız; 1.60+ karşılığı p_u25<0.57)

Kupa verisinde oran yok; getiri adil oran (1/p), Bet365 tahmini (1/(p×1.05)) ve iddaa tahmini (×0.88) olarak *hesaplandı* (gerçek oran değildir). p_u25 olan 1.176 kupa maçının 718'i 2026-27, 365'i 2025-26.

| Kaynak | Bant | n | Piyasa p | Tutma | Fark | KG Var | Adil oranla (marjsız) | Bet365 tahmini (%5 marj) | iddaa tahmini (×0.88) |
|---|---|---|---|---|---|---|---|---|---|
| Avrupa kupaları | p<0.57 (Üst 1.60+ karşılığı) | 621 | %49.6 | %50.6 | +0.9% | %50.1 | +1.7% | -3.2% | -14.8% |
| Avrupa kupaları | TÜMÜ | 1176 | %57.2 | %57.9 | +0.7% | %53.6 | +1.3% | -3.5% | -15.1% |
| Lig (eğitim) | p<0.57 (Üst 1.60+ karşılığı) | 11112 | %47.4 | %48.0 | +0.7% | %52.4 | +1.5% | -3.3% | -14.9% |
| Lig (eğitim) | TÜMÜ | 14247 | %50.8 | %51.6 | +0.7% | %53.7 | +1.5% | -3.3% | -14.9% |
| Lig (test 26-27) | p<0.57 (Üst 1.60+ karşılığı) | 1885 | %49.7 | %50.5 | +0.8% | %54.4 | +1.3% | -3.5% | -15.1% |
| Lig (test 26-27) | TÜMÜ | 3025 | %55.0 | %56.7 | +1.7% | %56.7 | +2.7% | -2.2% | -13.9% |

| Kupa / sezon (p_u25<0.57) | n | Piyasa p | Tutma | KG Var |
|---|---|---|---|---|
| Avrupa Ligi | 176 | %49.7 | %51.1 | %50.0 |
| Konferans Ligi | 340 | %49.4 | %50.9 | %49.1 |
| Şampiyonlar Ligi | 105 ⚠küçük | %50.5 | %48.6 | %53.3 |
| TÜMÜ | 621 | %49.6 | %50.6 | %50.1 |
| sezon 23-24 | 34 ⚠küçük | %50.2 | %35.3 | %50.0 |
| sezon 24-25 | 21 ⚠küçük | %50.5 | %52.4 | %33.3 |
| sezon 25-26 | 218 | %48.8 | %51.4 | %49.1 |
| sezon 26-27 | 348 | %50.1 | %51.4 | %51.7 |

- Kupalarda tutma (%50.6) piyasayla (%49.6) aynı: ligle fark yok. Şampiyonlar Ligi'nde tutma %48.6 (n=105 ⚠ küçük) — düşük ama anlamlı değil. KG Var kupalarda %50.1 (bu bantta) / %53.6 (tüm p_u25 maçları), lig %54.2.
- 23-24 ve 24-25 sezonlarında p_u25 verisi çok az (n=34/21); sezon karşılaştırması yapılamaz.

## 6) Yarınki maçlara uygulanabilir fonksiyon

`/home/claude/korner/kod/v25_kural.py` → `v25_degerlendir(iddaa_ust, ev_gecmis, dep_gecmis, iddaa_alt=None, iddaa_kg_var=None, lig_ust_orani=None, fav_olasilik=None)`.

- Girdi: iddaa Üst oranı (varsa Alt oranı → marjsız p), iki takımın son maçları (`{"gf":..,"ga":..}`, eski→yeni, ≥5 maç), isteğe bağlı lig Üst oranı ve iddaa KG Var oranı.
- Çıktı: `deger_adayi` ∈ {VALUE, İZLE, HAYIR}, `p_model`, `p_piyasa`, `edge`, `model_ev` (iddaa oranıyla), `adil_oran`, `gerekce`, `kg_var` (model olasılığı, bilgi amaçlı).
- Kural: iddaa oranı ≥1.60; **İZLE** = model piyasadan ≥%3 yüksek; **VALUE** = ek olarak model p × iddaa oranı > 1. Model: piyasa logit + beklenen gol + son10 Üst/KG oranı + lig Üst oranı (katsayılar `cikti/v25_model.json`).
- **Dürüst test sonucu (model 2024-25+2025-26 ile kuruldu, 2026-27'de sınandı):**

| Dönem | Seçim (kural fonksiyonu) | n | Tutma | Getiri (açılış) | Getiri (iddaa ×0.88) |
|---|---|---|---|---|---|
| egitim(iyimser) | Bet365>1.60: hepsi | 10155 | %49.1 | -3.6% | -15.2% |
| egitim(iyimser) | Bet365>1.60 & edge>=0.03 | 490 | %55.5 | +1.4% | -10.8% |
| egitim(iyimser) | iddaa-karşılığı>=1.60 (Bet365>1.818): hepsi | 7263 | %46.1 | -3.8% | -15.3% |
| egitim(iyimser) | iddaa-karşılığı>=1.60 & edge>=0.03 (=İZLE) | 239 | %54.4 | +6.4% | -6.3% |
| egitim(iyimser) | iddaa-karşılığı>=1.60 & edge>=0.03 & model EV(iddaa)>0 (=VALUE) | 0 | – | – | – |
| test 2026-27 | Bet365>1.60: hepsi | 1909 | %52.1 | -3.4% | -15.0% |
| test 2026-27 | Bet365>1.60 & edge>=0.03 | 49 ⚠küçük | %61.2 | +4.9% | -7.7% |
| test 2026-27 | iddaa-karşılığı>=1.60 (Bet365>1.818): hepsi | 1013 | %46.6 | -6.1% | -17.3% |
| test 2026-27 | iddaa-karşılığı>=1.60 & edge>=0.03 (=İZLE) | 9 ⚠küçük | %22.2 | -58.8% | -63.7% |
| test 2026-27 | iddaa-karşılığı>=1.60 & edge>=0.03 & model EV(iddaa)>0 (=VALUE) | 0 | – | – | – |

Test log-kaybı: model 0.6677 vs piyasa 0.6680 (fark ihmal edilebilir). İZLE (iddaa karşılığı 1.60+ ve edge≥0.03) testte yalnız n=9 seçim üretti, 2'si tuttu (−%59) — örnek küçük, ama kural testte tutunmadı. VALUE hiç oluşmadı. **Yani bu fonksiyon "bahis ver" değil, "bu maçta modelin piyasadan ayrıştığı yer var mı" göstergesidir; kâr vaat etmez.** KG Var modeli yalnız sabit orana göre biraz daha iyi log-kayıp veriyor (0.6794 vs 0.6858); KG oranına karşı test edilemedi.

## 7) Sınıflandırma: en az kaybettiren ve izlemeye değer

| Aday | Kanıt (n, test) | Durum |
|---|---|---|
| **En az kaybettiren:** Bet365 Üst 1.60-1.75 (iddaa ≈1.41-1.54) | eğitim −%2.0 (n=2776), test +%2.6 (n=775, ±%5.8); iddaa ×0.88: −%13.8 / −%9.7 | Açılışta bile kâr yok; iddaa'da −%10…−%14 |
| iddaa'da gerçek 1.60+ Üst en az kaybettiren | 1.60-1.75: −%12.1 (n=239) | 9 günlük veri |
| iddaa'da gerçek KG Var en az kaybettiren | 1.75-2.20: −%8…−%10 (n=278, ⚠ küçük) | örnek çok küçük |
| İzlemeye değer: Bet365 Üst 2.40+ | eğitim +%7.1 (n=701, ±%9.6; iki sezonda +%7.3/+%6.8); test n=28 ⚠ | iddaa ×0.88'de −%5.8; sınanamadı, veri biriktirilmeli |
| İzlemeye değer: model B edge≥0.03 | test +%8.8 (n=188, ±%12.4); eğitim +%0.6; yürüyen +%0.7 | iddaa ×0.88'de −%4.3; kalıcı değil |
| İzlemeye değer: oran düşüşü + kapanıştan al | kapanışta −%3.9 (eğitim) / −%3.7 (test) | edge yok |

## 8) Sınırlamalar
- iddaa karşılığı ×0.88 yaklaşık; gerçek iddaa Üst/Alt toplamı 1.206 (Bet365 ~1.05). Lig verisinde iddaa oranı yok; iddaa_db yalnız 9 gün ve çoğunlukla alt lig.
- Test sezonu (16 Aralık'a kadar) ~1.900 uygun maç; ROI hata payı ≈ ±%4.5 (tümü), alt gruplarda ±%10-25.
- Geçmiş maç özellikleri sezonlar arası takım değişimini (transfer, teknik direktör) bilmiyor; yeni terfi eden takımlarda <5 maç varsa model devre dışı.
- Aynı veride 720 filtre denendi; tüm "bulgular" bu çoklu denemeyle okunmalı.
- Avrupa kupası getirileri gerçek oran değil, marjsız olasılıktan tahmin.
- Kod: `kod/v25_veri.py` (özellikler), `v25_analiz1/2/3.py`, `v25_kural.py` (model + fonksiyon), `v25_rapor.py` (bu rapor).
