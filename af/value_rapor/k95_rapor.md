# Toplam Korner 9.5 Üst — Metrik Çalışması ve Test Edilmiş Model

*Veri: lig.csv (19 lig, 2024-25 / 2025-26 / 2026-27 ≈ 16 Aralık'a kadar), avrupa.json, iddaa_db.json. Eğitim: 2024-25 + 2025-26 (n=12,137); **test: 2026-27 (n=2,854)** — test sezonuna model kurulurken dokunulmadı. Her maç yalnız o tarihten ÖNCEKİ maçlarla tahmin edildi (sızıntı sınaması: gelecek veri silindiğinde özellikler birebir aynı çıkıyor).*

## 0. Ne bulduk? (10 madde)

1. **9.5 Üst yazı-tura gibi.** Taban oran: 2024-25 50.0%, 2025-26 50.6%, test sezonu 2026-27 53.3% (n=3,025). 8.5 Üst 65%, 10.5 Üst 42% (test). Test sezonunda ortalama korner 9.7 → 10.01'e çıktı; yani oranlar sezondan sezona kayıyor, model bu kaymayı ligin son 365 günlük ortalamasıyla kısmen yakalıyor.
2. **Toplam korner büyük ölçüde şans.** Standart sapma ≈3.4; modelin beklenen korneri ile gerçek toplam arasındaki korelasyon test sezonunda **0.18** (açıklanan varyans ≈ %3). Ayırma gücü (AUC) 8.5 / 9.5 / 10.5 hatlarında 0.573 / 0.574 / 0.576 (0.50 = yazı-tura). Bu, 'korner tahmin edilebilir' demek için zayıf, ama sıfır da değil.
3. **Model naif yöntemlerden iyi ama çok az.** 9.5'te test log-loss: B-model 0.6820, takım-ortalaması tek özellik 0.6863, ligin son-365-gün oranı 0.6901, sabit %50 0.6931 (test oranını önceden bilen 'hindsight' sabit: 0.6909). Lig-taban karşısında kazanç 0.0080 (%95 GA 0.0040–0.0121) — istatistiksel olarak sıfırdan büyük ama pratikte küçük. Gradient boosting (0.6844) ve Poisson/NB (0.6822) lojistikten daha iyi değil.
4. **En iyi ayıran metrikler** (9.5 Üst, tek başına AUC, test): son 10 maç beklenen korner 0.564, son 2 sezon 0.562, 2.5Ü'den beklenen gol 0.547, ev/dep ayrımlı 0.558, şut 0.546. Faul ters çalışıyor (0.476: faulü çok olan takım maçları kornersiz kalıyor), beraberlik olasılığı yüksekse korner az (0.459). Hakem (0.513), kupa geçmişi, dinlenme, hafta sonu, ay: pratikte sıfır sinyal.
5. **Güvenli dilimler 9.5'te çok dar.** Model P(9.5 Üst) ≥ %65: n=103 maç, tuttu 70.9% (GA 61%–79%); ≥ %70: n=13 (77%, örnek küçük); ≥ %75: n=1 — yani fiilen yok. Kalibrasyon makul: tahmin %60–65 → gerçek 61.5% (n=325); %65–70 → 70.0% (n=90).
6. **8.5'te yüksek yüzdeli dilimler bol ama ucuz; 10.5'te Alt tarafı güçlü.** (iddaa 8.5 Üst oranı ort. 1.33 → başa baş %75, marj %21; n=257.) 8.5 Üst, model ≥ %65: n=1394, 70.1%; ≥ %70: n=631, 71.5%; ≥ %75: n=156, 78.8%. 10.5'te P(Üst) ≤ %30 (yani Alt ≥ %70): n=88, Alt tuttu 76.1% (örnek küçük). 9.5'e çıkmak, aynı sinyalin mutlak olasılığını %50 civarına yaklaştırıyor; yüksek hit-rate dilimi bulmak zorlaşıyor.
7. **Favori gücü korneri biraz artırıyor.** Açılış 1X2'de favori ≥ %70 olan maçlarda (n=1107, 3 sezon) ortalama 10.27 korner, 9.5 Üst 56.6%; favori < %40 olanlarda (n=3140) 9.56 ve 48.5%. Büyük favori kendi payını artırıyor (7.4 vs 2.9), toplam ise sadece ~0.7 artıyor. Sonuç sonrası bilgiler (devre arası favori geride: 10.11 korner; favori önde: 9.56) maç öncesi kullanılamaz.
8. **Dağılım:** 3 sezonda ≤8 korner %38, 9–11 %33, 12+ %29. En sık toplamlar 10 (11.6%), 9 (11.5%), 8 (11.4%), 11 (10.3%). 9.5 barajı dağılımın tam orta yerinde (9 ve 10 en yoğun iki değer): küçük sinyaller bile tek başına %60+ üretmiyor.
9. **Liste/eşleşme:** Ligler arası fark kalıcı (lig Üst-oranı korelasyonu 24-25→25-26: 0.73; 24-26→26-27: 0.66). Takım farkı kısmen kalıcı: 24-26'daki korner sapmasının yalnız ~%34'ü 26-27'ye taşınıyor (n=304 takım). 24-26'nın en yüksek 15 takımı test sezonunda 9.5 Üst 58.5% (n=234; eğitimde 59.9%); en düşük 14 takım 46.1% (n=217; eğitimde 35.1%) — alt liste ortalamaya dönüyor. İki takım da korner-yüksekse test: 62.9% (n=143, eğitim 60.5% n=430); ikisi de düşükse 40.3% (n=67, eğitim 41.4% n=507).
10. **iddaa fiyatı karşısında kanıtlanmış üstünlük yok.** iddaa 9.5 (kapanış, n=280): Üst tuttu 50.7%, iddaa'nın marjsız ihtimali 52.6%, ortalama marj 20.9%; her maça Üst oynamak -20.4%, Alt oynamak -13.9% getiri. Modelle eşleşebilen 138 maçta log-loss: model 0.6942 / iddaa 0.6857 / sabit 0.6930 — model iddaa'dan iyi değil (korelasyon 0.89). Örnek küçük, ama fiyat tarafı net: iddaa'nın kendi ihtimali ≥ %60 olan maçlarda Üst oranı ort. 1.32 (başa baş ≈ %76); modelin 9.5'teki en iyi diliminin (≥%65) test isabeti %71 (GA %61–79) bu eşiğin altında kalıyor veya ona yakın — marjı sürekli aşan bir avantaj gösterilemedi.

> **Önemli veri notu (indeks hatası):** Görev metninde K9.5Ü için `ac[11]/ka[11]`, sonuç için `w[10]` yazıyordu. Verideki 280 sonuçlu maçla doğruladım: **K9.5 Üst = `ac[10]`/`ka[10]`, sonuç `w[9]`**; `ac[11]`/`ka[11]`/`w[10]` K9.5 **Alt**'tir (w[10] ile 'korner>9.5' uyumu %0, 'korner<9.5' uyumu %100). 8.5 Üst = ka[8], w[7]; 10.5 Üst = ka[12], w[11]. Bu rapor doğru indeksleri kullanıyor.

> **Dürüstlük notu:** Model sadece ‘takımlar korner-yüksek mi’ ve piyasa bilgisinden küçük bir ipucu çıkarıyor; hiçbir dilim ‘kesin’ değildir. Denenen: 28 tek-metrik, keşif aşamasında ~75 lojistik yapılandırma (özellik seti × C × 3 hat), 13 ablasyon eğitimi, 3 gradient boosting. C=0.01 değeri 2025-26 doğrulamasıyla seçildi; ancak keşif sırasında test sonuçlarına da baktım (hangi özellik setinin işe yaradığını ona göre elemedim: ana model hep ‘tüm özellikler’). Dilim eşikleri (%65/70/75) test'ten önce belirlenip hepsi raporlandı.

## 1. Korner metrikleri

### 1.1 Nasıl hesaplandı
- Her maç için yalnız **o günden önceki** maçlar (aynı gün bile dışarıda). Takımın her geçmiş maçı, **o maçın ligine ve o günün son-365-gün lig ortalamasına** göre ‘sapma’ olarak saklanır; küçük örnekte sıfıra çekilir: sapma = Σ(sapma)/(n+k), k=3–6.
- Pencereler: **sezon** (içinde bulunulan sezon), **son 2 sezon**, **son 10 maç**, **son 5 maç**; **ev/deplasman ayrımı** (evdeki ev sahibi, dışarıdaki deplasman, son 2 sezon). Lig maçları ile Avrupa kupası maçları **ayrı** tutulur (kupa için ayrı özellik).
- **Beklenen toplam korner (E_*)** = ligin son-365-gün ortalaması + ev takımı korner sapması + deplasman takımı korner sapması (attığı+yediği). Ev/dep korneri ayrı: HK = ev takımının attığı + deplasmanın yediği; DK = tersi.
- Şut / isabetli şut / faul: iki takımın (atılan+yenen) ligine göre sapması. Favorilik: açılış 1X2'den marjsız olasılık. Beklenen gol: açılış 2.5Ü/A'dan marjsız P(Üst) → Poisson ile λ. Asya handikap çizgisi: |ah_cizgi|.
- **Avrupa↔lig takım eşleştirmesi:** ESPN'deki 388 takım adından 105'i (%27) lig.csv'deki 422 takımdan biriyle eşleşti (elle alias sözlüğü + normalize ad; yanlış-pozitifler ‘Valmiera≠Almeria’, ‘Wolfsberger≠Wolfsburg’ gibi benzer adlar özellikle dışarıda bırakıldı). Kupa maçlarının %54'inde en az bir, %24'inde iki takım da lig.csv'de var (kalan takımlar 19 ligin dışında: Ferencvaros, Celje, Qarabag…). Lig maçlarının ~%33'inde en az bir takımın önceki kupa maçı var (24-25 %32, 25-26 %34, 26-27 %32).
- Her iki takımın da **≥5 önceki lig maçı** olmalı (aksi halde maç eğitim/teste alınmadı): eğitim 12,137/13,140, test 2,854/3,025. (24-25'in ilk haftaları geçmişsiz olduğundan düşüyor.)

### 1.2 Tek tek güç: hangi metrik 10+ korneri (9.5 Üst) ayırıyor?
AUC: metriğin tek başına 9.5 Üst'ü ayırma gücü (0.50 = hiç). Korelasyon: toplam korner ile Pearson. Kesin mekanizma değil, betimsel; 28 metrik denendi, küçük farklar şans olabilir (eğitim ve test sütunları birbirini doğruluyorsa daha güvenilir).

| metrik | aciklama | auc_egitim | auc_test | kor_egitim | kor_test |
|---|---|---|---|---|---|
| E_l10 | Beklenen toplam korner — son 10 maç | 0.550 | 0.564 | 0.123 | 0.148 |
| E_s2 | Beklenen toplam korner — son 2 sezon | 0.559 | 0.562 | 0.137 | 0.142 |
| E_ven | Beklenen toplam korner — ev sahibi evde / deplasman dışarıda (son 2 sezon) | 0.551 | 0.558 | 0.117 | 0.135 |
| E_l5 | Beklenen toplam korner — son 5 maç | 0.539 | 0.556 | 0.100 | 0.123 |
| E_sez | Beklenen toplam korner — bu sezon (iki takımın korner sapmaları toplamı + lig ort.) | 0.553 | 0.554 | 0.131 | 0.135 |
| xg | Beklenen toplam gol (2.5Ü oranından) | 0.554 | 0.547 | 0.117 | 0.121 |
| SH_s2 | İki takımın şut (atılan+yenen) sapması, son 2 sezon | 0.543 | 0.546 | 0.097 | 0.101 |
| HK_s2 | Ev sahibi korneri: ev takımının attığı + deplasmanın yediği (son 2 sezon, sapma) | 0.538 | 0.542 | 0.083 | 0.088 |
| pdraw | Beraberlik olasılığı | 0.459 | 0.459 | -0.086 | -0.090 |
| SH_l10 | Şut sapması, son 10 maç | 0.536 | 0.539 | 0.092 | 0.110 |
| lg_kor | Ligin son 365 gün korner ortalaması | 0.548 | 0.538 | 0.106 | 0.110 |
| SOT_s2 | İsabetli şut sapması, son 2 sezon | 0.531 | 0.537 | 0.066 | 0.104 |
| HK_l10 | Ev sahibi korner (son 10 maç) | 0.532 | 0.537 | 0.073 | 0.092 |
| HK_ven | Ev sahibi korner (evde/dışarıda ayrımlı) | 0.533 | 0.536 | 0.067 | 0.075 |
| DK_l10 | Deplasman korner (son 10 maç) | 0.508 | 0.527 | 0.033 | 0.050 |
| FO_s2 | Faul sapması (iki takım toplamı), son 2 sezon | 0.461 | 0.476 | -0.085 | -0.042 |
| fav | Favori gücü (açılış 1X2 marjsız, max(p1,p2)) | 0.521 | 0.519 | 0.055 | 0.048 |
| p1m2 | p(ev) − p(dep) | 0.517 | 0.519 | 0.033 | 0.038 |
| ah | mutlak Asya handikap çizgisimutlak  (açılış) | 0.519 | 0.518 | 0.055 | 0.050 |
| DK_s2 | Deplasman korneri: dep. takımının attığı + ev takımının yediği (son 2 sezon, sapma) | 0.507 | 0.516 | 0.025 | 0.024 |
| DK_ven | Deplasman korner (evde/dışarıda ayrımlı) | 0.506 | 0.515 | 0.020 | 0.037 |
| hakem | Hakemin geçmiş korner sapması (yalnız İngiltere/İskoçya) | 0.509 | 0.513 | 0.013 | 0.024 |
| hafta_sonu | Cumartesi/Pazar | 0.505 | 0.511 | 0.010 | 0.046 |
| avr_yorgun | Son 4 günde Avrupa maçı oynayan takım sayısı | 0.503 | 0.492 | 0.003 | -0.029 |
| kis | Aralık-Şubat | 0.502 | 0.508 | 0.003 | 0.021 |
| dinlenme_min | En az dinlenen takımın dinlenme günü (≤10) | 0.494 | 0.503 | -0.017 | 0.004 |
| kupa | Avrupa kupası korner sapması (son ≤8 kupa maçı, iki takım) | 0.505 | 0.503 | 0.024 | 0.012 |
| sezon_sonu | Nisan-Mayıs | 0.498 | — | -0.006 | — |

Yorum: Güçlü olan hep ‘tempo/üretim’ ekseni — takımların korner geçmişi, şut, beklenen gol. **Faul sayısı** ters yönde (çok faul = çok duraksama). **Beraberlik olasılığı** yüksek maçlar (dengeli/temkinli) az korner. Takvim, hakem, Avrupa yorgunluğu, kupa korner geçmişi ve dinlenme günü **ihmal edilebilir**. ‘Son 5 maç’ ‘son 10 maçtan’ daha gürültülü; ev/deplasman ayrımı toplam için ek kazanç getirmedi (E_ven ≈ E_s2).

**Dilim tabloları (eğitimde belirlenen 5’lik kesimler; test sonucu yanda)**

*Beklenen korner (son 2 sezon)*


| dilim | aralik | n_egitim | ust95_egitim | n_test | ust95_test | ort_test | ust85_test | ust105_test |
|---|---|---|---|---|---|---|---|---|
| 1 | <8.80 | 2428 | 42.8% | 419 | 44.4% | 9.27 | 54.7% | 36.0% |
| 2 | 8.80–9.38 | 2427 | 46.4% | 423 | 50.6% | 9.74 | 63.4% | 39.2% |
| 3 | 9.38–9.89 | 2427 | 51.7% | 495 | 48.9% | 9.69 | 64.2% | 37.0% |
| 4 | 9.89–10.54 | 2427 | 52.2% | 675 | 56.1% | 10.12 | 67.3% | 43.6% |
| 5 | ≥10.54 | 2428 | 57.3% | 842 | 59.6% | 10.67 | 69.5% | 48.9% |

*Beklenen korner (son 10 maç)*


| dilim | aralik | n_egitim | ust95_egitim | n_test | ust95_test | ort_test | ust85_test | ust105_test |
|---|---|---|---|---|---|---|---|---|
| 1 | <8.60 | 2428 | 44.5% | 435 | 46.0% | 9.38 | 57.5% | 33.3% |
| 2 | 8.60–9.34 | 2427 | 46.3% | 470 | 48.9% | 9.59 | 62.6% | 39.6% |
| 3 | 9.34–9.99 | 2427 | 50.2% | 527 | 49.3% | 9.82 | 61.9% | 39.7% |
| 4 | 9.99–10.78 | 2427 | 52.9% | 614 | 55.9% | 10.06 | 65.5% | 43.3% |
| 5 | ≥10.78 | 2428 | 56.3% | 808 | 60.6% | 10.73 | 72.0% | 49.5% |

*Beklenen gol (2.5Ü'den)*


| dilim | aralik | n_egitim | ust95_egitim | n_test | ust95_test | ort_test | ust85_test | ust105_test |
|---|---|---|---|---|---|---|---|---|
| 1 | <2.43 | 2382 | 43.5% | 148 | 41.9% | 8.79 | 53.4% | 26.4% |
| 2 | 2.43–2.60 | 2454 | 46.9% | 393 | 51.7% | 9.73 | 62.3% | 38.9% |
| 3 | 2.60–2.77 | 2439 | 50.8% | 499 | 50.7% | 9.67 | 63.1% | 38.1% |
| 4 | 2.77–2.96 | 2197 | 52.1% | 694 | 50.6% | 9.90 | 62.2% | 41.5% |
| 5 | ≥2.96 | 2665 | 56.5% | 1120 | 58.4% | 10.53 | 69.9% | 47.9% |

*Faul sapması*


| dilim | aralik | n_egitim | ust95_egitim | n_test | ust95_test | ort_test | ust85_test | ust105_test |
|---|---|---|---|---|---|---|---|---|
| 1 | <-1.93 | 2428 | 53.7% | 483 | 54.7% | 10.11 | 64.4% | 45.1% |
| 2 | -1.93–-0.65 | 2427 | 52.5% | 613 | 58.9% | 10.33 | 67.9% | 46.7% |
| 3 | -0.65–0.54 | 2427 | 51.2% | 661 | 51.3% | 9.92 | 65.2% | 40.2% |
| 4 | 0.54–2.16 | 2427 | 48.5% | 643 | 52.1% | 10.05 | 63.8% | 40.1% |
| 5 | ≥2.16 | 2428 | 44.4% | 454 | 49.3% | 9.64 | 63.0% | 39.2% |

*Favori gücü*


| dilim | aralik | n_egitim | ust95_egitim | n_test | ust95_test | ort_test | ust85_test | ust105_test |
|---|---|---|---|---|---|---|---|---|
| 1 | <0.40 | 2422 | 47.4% | 514 | 51.6% | 9.82 | 63.2% | 38.7% |
| 2 | 0.40–0.45 | 2412 | 49.1% | 593 | 52.3% | 9.88 | 63.4% | 41.5% |
| 3 | 0.45–0.51 | 2447 | 50.5% | 577 | 53.7% | 10.07 | 64.5% | 41.1% |
| 4 | 0.51–0.59 | 2428 | 50.1% | 553 | 52.8% | 10.08 | 65.5% | 44.1% |
| 5 | ≥0.59 | 2428 | 53.1% | 617 | 56.1% | 10.24 | 67.9% | 45.4% |

### 1.3 Favorilik ve ‘büyük favoriler çok korner kullanır mı?’ (3 sezon, açılış 1X2)

| favori olasılığı | n | ort. toplam korner | Üst9.5 | ≤8 | 12+ | favori korneri | rakip korneri |
|---|---|---|---|---|---|---|---|
| <40% | 3140 | 9.56 | 48.5% | 40.2% | 26.2% | 4.90 | 4.66 |
| 40-45% | 3581 | 9.68 | 49.7% | 38.5% | 28.1% | 5.24 | 4.45 |
| 45-50% | 2725 | 9.77 | 51.2% | 37.8% | 29.0% | 5.52 | 4.26 |
| 50-55% | 2141 | 9.89 | 52.5% | 36.5% | 30.3% | 5.81 | 4.08 |
| 55-60% | 1641 | 9.82 | 49.8% | 38.3% | 28.8% | 5.93 | 3.88 |
| 60-70% | 1830 | 9.87 | 52.6% | 35.9% | 30.9% | 6.46 | 3.41 |
| 70%+ | 1107 | 10.27 | 56.6% | 31.5% | 33.3% | 7.36 | 2.91 |

Evet, favori kendi kornerini belirgin artırıyor (≥%70 favoride 7.4 vs 2.9), ama rakibin kornerleri o kadar düşüyor ki **toplam** yalnız ~0.7 artıyor. Toplam bazında en iyi ‘favori’ sinyali ‘kesin favori’ değil, ‘gol beklentisi yüksek maç’.

### 1.4 Sonuç sonrası betimsel ilişkiler (maç öncesi BİLİNMEZ; tahminde kullanılmadı)
**Kırmızı kart** (3 sezon):


| kırmızı | n | ort_kor | Üst9.5 | Üst10.5 | ≤8 |
|---|---|---|---|---|---|
| 0 | 13475 | 9.80 | 51.4% | 39.7% | 37.2% |
| 1 | 2377 | 9.67 | 48.9% | 37.6% | 39.3% |
| 2+ | 313 | 9.38 | 44.7% | 35.1% | 46.0% |


| durum | n | ev_kor | dep_kor | toplam |
|---|---|---|---|---|
| Kırmızı yok | 13475 | 5.37 | 4.43 | 9.80 |
| Yalnız ev sahibi kırmızı | 1129 | 4.37 | 5.18 | 9.55 |
| Yalnız deplasman kırmızı | 1375 | 6.08 | 3.63 | 9.71 |

Kırmızı kart toplam korneri biraz azaltıyor (2+ kırmızıda 9.38, n=313), ama asıl etki **dağılımda**: kırmızı yiyen takım ~0.8–1.0 korner kaybediyor, rakibi ~0.7 kazanıyor. Dakika bilgisi olmadığından erken/geç kırmızı ayrılamadı.

**İlk yarı gol ve skor durumu:**


| İY toplam gol | n | ort_kor | Üst9.5 | Üst10.5 | ≤8 |
|---|---|---|---|---|---|
| 0 | 4704 | 9.86 | 51.7% | 40.0% | 36.7% |
| 1 | 5905 | 9.78 | 51.3% | 39.3% | 37.1% |
| 2 | 3561 | 9.68 | 49.6% | 38.8% | 39.8% |
| 3+ | 1995 | 9.72 | 50.1% | 38.2% | 37.7% |


| final gol farkı | n | ort_kor | Üst9.5 | Üst10.5 | ≤8 |
|---|---|---|---|---|---|
| beraberlik | 4199 | 9.92 | 52.3% | 40.9% | 36.3% |
| 1 fark | 6352 | 9.83 | 51.7% | 39.9% | 37.2% |
| 2 fark | 3230 | 9.73 | 50.6% | 37.9% | 37.5% |
| 3+ fark | 2384 | 9.43 | 46.6% | 36.6% | 41.6% |


| devre arası (favori açısından) | n | ort_kor | Üst9.5 | Üst10.5 | ≤8 |
|---|---|---|---|---|---|
| favori geride | 3378 | 10.11 | 55.2% | 44.1% | 33.6% |
| ilk yarı berabere | 6573 | 9.81 | 51.1% | 39.5% | 37.5% |
| favori önde | 6214 | 9.56 | 48.3% | 36.4% | 40.1% |

Gol sayısı ile korner arasında neredeyse ilişki yok (0 gol: 9.82, 5+ gol: 9.63). **Fark büyüdükçe korner azalıyor** (3+ farkta 9.43, 9.5 Üst %46.6) ve **favori devre arasında geride ise** korner artıyor (10.11 vs favori önde 9.56). Korner farkı ile gol farkı korelasyonu yalnız 0.05: ‘çok korner = gol’ değil. Bunların hepsi sonuç sonrası; canlı bahis için fikir verir, ön-maç modeline girmez.

### 1.5 Takvim

| ay | n | ort_kor | Üst9.5 | Üst10.5 | ≤8 |
|---|---|---|---|---|---|
| 1 | 1399 | 9.67 | 51.9% | 39.0% | 37.9% |
| 2 | 1470 | 9.70 | 49.6% | 37.1% | 37.4% |
| 3 | 1375 | 9.57 | 48.1% | 37.2% | 40.4% |
| 4 | 1500 | 9.66 | 49.3% | 38.1% | 39.4% |
| 5 | 1041 | 9.68 | 49.8% | 37.2% | 39.1% |
| 8 | 1696 | 9.82 | 51.4% | 39.5% | 37.7% |
| 9 | 1889 | 9.86 | 51.7% | 40.4% | 36.6% |
| 10 | 2011 | 9.90 | 51.8% | 39.9% | 37.6% |
| 11 | 1943 | 9.86 | 52.4% | 40.4% | 35.8% |
| 12 | 1814 | 9.88 | 51.2% | 41.5% | 36.5% |


| hs | n | ort_kor | Üst9.5 | Üst10.5 | ≤8 |
|---|---|---|---|---|---|
| hafta içi (Pzt–Cum) | 4232 | 9.68 | 49.7% | 38.1% | 38.7% |
| hafta sonu (Cmt/Paz) | 11933 | 9.81 | 51.3% | 39.7% | 37.3% |


| yerel başlama saati | n | ort_kor | Üst9.5 | Üst10.5 | ≤8 |
|---|---|---|---|---|---|
| <14 | 2277 | 10.03 | 53.5% | 41.2% | 34.2% |
| 14-16 | 6418 | 9.85 | 51.8% | 40.6% | 37.2% |
| 17-19 | 5925 | 9.64 | 49.7% | 37.8% | 38.8% |
| 20+ | 1545 | 9.62 | 47.8% | 36.7% | 40.2% |

Ay etkisi yok denecek kadar az (9.57–9.90 arası, sezon başı hafif yüksek). Erken saat (<14) 10.03 vs akşam (20+) 9.62 çıkıyor, ama bu büyük ölçüde **hangi ligin ne saatte oynadığıyla** (İngiltere/İskoçya öğle, Güney Avrupa akşam) karışıyor; model içinde saat kullanılmadı.

**Hakem:** yalnız İngiltere + İskoçya'da var (5,735 maç, ≥30 maçlı 89 hakem). Hakemin geçmiş korner sapması sonraki maçları ayırmıyor (AUC 0.513); 24-26 ile 26-27 sapmaları arasındaki korelasyon 0.13 (n=77 hakem). ‘Korner hakemi’ efsanesi bu veride zayıf.

### 1.6 Kullanıcının atlamış olabileceği etkenler (eklenenler ve sonuç)
| Etken | Gerekçe | Sonuç |
|---|---|---|
| **Ligin güncel korner seviyesi** | Sezondan sezona kayıyor (test sezonunda +0.3 korner) | Tek başına AUC 0.538; modele girince kalibrasyonu taşıyor. |
| **Beklenen gol (2.5Ü oranı)** | Tempo/açık oyun göstergesi, takım korner geçmişinden bağımsız bilgi | Piyasa değişkenlerinin en güçlüsü (AUC 0.547) |
| **Beraberlik olasılığı** | Dengeli/temkinli maç = az korner | AUC 0.459 (ters) |
| **Faul** | Oyun akışının kesilmesi korneri azaltır | Ters işaretli sinyal (AUC 0.476) ama modele katkısı yok denecek kadar az |
| **Avrupa yorgunluğu / dinlenme günü** | Rotasyon, tempo | Sinyal yok (AUC ≈ 0.50) |
| **Kupa korner geçmişi** | Takımın Avrupa'daki oyun tarzı | Sinyal yok; ayrıca kupa maçlarında ortalama korner daha düşük (aşağıda) |

Avrupa kupası (ESPN, korneri olan maçlar):


| kupa | n | ort. toplam korner | Üst9.5 |
|---|---|---|---|
| Avrupa Ligi | 746 | 8.90 | 45.7% |
| Konferans Ligi | 1069 | 6.20 | 30.8% |
| Şampiyonlar Ligi | 795 | 9.04 | 45.8% |

## 2. Model testi (eğitim 2024-25+2025-26 → test 2026-27)

**Modeller.** (A) yalnız takım geçmişi + lig seviyesi + hakem/dinlenme/takvim; (B) = A + piyasa (favori gücü, p(ev)−p(dep), beraberlik olasılığı, beklenen gol). Lojistik regresyon (L2, C=0.01; standartlaştırılmış özellikler), her hat (8.5/9.5/10.5) için ayrı. Karşılaştırma: Poisson/NB toplam korner modeli (aşırı yayılım α=0.014), gradient boosting (derinlik 3), tek özellikli takım-ortalama modeli, yalnız piyasa modeli, sabit oranlar.

### 2.1 8.5 Üst — test sezonu (n=2,854; gerçek Üst oranı 64.7%)

| model | logloss | brier | auc | ort_tahmin |
|---|---|---|---|---|
| Sabit (eğitim oranı) | 0.6501 | 0.2287 | — | 61.6% |
| Lig son-365g oranı | 0.6470 | 0.2274 | 0.541 | 62.7% |
| Tek özellik: E_s2 (takım ort.) | 0.6438 | 0.2258 | 0.558 | 63.1% |
| Yalnız piyasa (1X2, 2.5Ü) | 0.6428 | 0.2254 | 0.563 | 64.0% |
| A: takım geçmişi (lojistik) | 0.6410 | 0.2246 | 0.569 | 64.0% |
| B: geçmiş+piyasa (lojistik) | 0.6397 | 0.2240 | 0.573 | 64.6% |
| B: Poisson/NB toplam korner | 0.6398 | 0.2241 | 0.572 | 65.1% |
| B: Gradient boosting | 0.6412 | 0.2246 | 0.568 | 64.1% |
| Hindsight: test'in gerçek oranı (sabit) | 0.6477 | 0.2276 | — | 65.0% |

### 2.2 9.5 Üst — test sezonu (n=2,854; gerçek Üst oranı 53.3%)

| model | logloss | brier | auc | ort_tahmin |
|---|---|---|---|---|
| Sabit (eğitim oranı) | 0.6931 | 0.2500 | — | 50.1% |
| Lig son-365g oranı | 0.6901 | 0.2485 | 0.532 | 51.6% |
| Tek özellik: E_s2 (takım ort.) | 0.6863 | 0.2466 | 0.559 | 51.4% |
| Yalnız piyasa (1X2, 2.5Ü) | 0.6861 | 0.2465 | 0.558 | 52.7% |
| A: takım geçmişi (lojistik) | 0.6834 | 0.2452 | 0.569 | 52.4% |
| B: geçmiş+piyasa (lojistik) | 0.6820 | 0.2445 | 0.574 | 53.2% |
| B: Poisson/NB toplam korner | 0.6822 | 0.2446 | 0.572 | 53.5% |
| B: Gradient boosting | 0.6844 | 0.2457 | 0.564 | 53.1% |
| Hindsight: test'in gerçek oranı (sabit) | 0.6909 | 0.2489 | — | 53.4% |

### 2.3 10.5 Üst — test sezonu (n=2,854; gerçek Üst oranı 42.2%)

| model | logloss | brier | auc | ort_tahmin |
|---|---|---|---|---|
| Sabit (eğitim oranı) | 0.6842 | 0.2455 | — | 38.4% |
| Lig son-365g oranı | 0.6810 | 0.2439 | 0.536 | 39.9% |
| Tek özellik: E_s2 (takım ort.) | 0.6777 | 0.2423 | 0.557 | 39.8% |
| Yalnız piyasa (1X2, 2.5Ü) | 0.6750 | 0.2411 | 0.565 | 41.1% |
| A: takım geçmişi (lojistik) | 0.6729 | 0.2400 | 0.571 | 41.3% |
| B: geçmiş+piyasa (lojistik) | 0.6715 | 0.2394 | 0.576 | 42.0% |
| B: Poisson/NB toplam korner | 0.6712 | 0.2392 | 0.576 | 42.0% |
| B: Gradient boosting | 0.6747 | 0.2409 | 0.571 | 40.5% |
| Hindsight: test'in gerçek oranı (sabit) | 0.6811 | 0.2440 | — | 42.3% |

Hindsight satırı hile: test oranını önceden bilmek; gerçek hayatta yoktur. En iyi modelin bile ona göre farkı çok küçük. Hat ne olursa olsun yapı aynı: B ≳ A > tek özellik > lig-taban > sabit; GB ve NB B'yi geçmiyor.

### 2.4 Kalibrasyon (B-model) ve ‘güvenli’ dilimler

**8.5 Üst — tahmin edilen olasılık aralığına göre gerçek (test)**


| aralik | n | ort_tahmin | gercek | ci_alt | ci_ust |
|---|---|---|---|---|---|
| 0.00–0.50 | 39 | 48.4% | 51.3% | 36% | 66% |
| 0.50–0.55 | 208 | 53.1% | 51.0% | 44% | 58% |
| 0.55–0.60 | 467 | 57.6% | 60.2% | 56% | 65% |
| 0.60–0.65 | 746 | 62.7% | 63.0% | 59% | 66% |
| 0.65–0.70 | 763 | 67.5% | 68.9% | 66% | 72% |
| 0.70–0.75 | 475 | 72.0% | 69.1% | 65% | 73% |
| 0.75–0.80 | 139 | 76.7% | 77.0% | 69% | 83% |
| 0.80–1.01 | 17 | 81.0% | 94.1% | 73% | 99% |

**9.5 Üst — tahmin edilen olasılık aralığına göre gerçek (test)**


| aralik | n | ort_tahmin | gercek | ci_alt | ci_ust |
|---|---|---|---|---|---|
| 0.00–0.40 | 36 | 38.3% | 33.3% | 20% | 50% |
| 0.40–0.45 | 279 | 43.0% | 41.9% | 36% | 48% |
| 0.45–0.50 | 583 | 47.7% | 49.2% | 45% | 53% |
| 0.50–0.55 | 832 | 52.6% | 52.0% | 49% | 55% |
| 0.55–0.60 | 696 | 57.4% | 57.6% | 54% | 61% |
| 0.60–0.65 | 325 | 62.0% | 61.5% | 56% | 67% |
| 0.65–0.70 | 90 | 66.8% | 70.0% | 60% | 78% |
| 0.70–1.01 | 13 | 71.4% | 76.9% | 50% | 92% |

**10.5 Üst — tahmin edilen olasılık aralığına göre gerçek (test)**


| aralik | n | ort_tahmin | gercek | ci_alt | ci_ust |
|---|---|---|---|---|---|
| 0.00–0.30 | 88 | 28.3% | 23.9% | 16% | 34% |
| 0.30–0.35 | 399 | 32.8% | 34.6% | 30% | 39% |
| 0.35–0.40 | 666 | 37.7% | 38.4% | 35% | 42% |
| 0.40–0.45 | 768 | 42.4% | 44.0% | 41% | 48% |
| 0.45–0.50 | 549 | 47.3% | 45.4% | 41% | 50% |
| 0.50–0.55 | 261 | 52.0% | 48.7% | 43% | 55% |
| 0.55–1.01 | 123 | 57.9% | 62.6% | 54% | 71% |


**8.5 — eşik dilimleri (B-model, test). ‘Alt’ satırları = P(Üst) düşük olan maçlarda Alt'ın tutması.**


| esik | n | tuttu | oran | ci_alt | ci_ust | ort_tahmin | adil_oran | küçük |
|---|---|---|---|---|---|---|---|---|
| Üst: P ≥ 0.60 | 2140 | 1447 | 67.6% | 66% | 70% | 67.5% | 1.48 |  |
| Üst: P ≥ 0.65 | 1394 | 977 | 70.1% | 68% | 72% | 70.1% | 1.43 |  |
| Üst: P ≥ 0.70 | 631 | 451 | 71.5% | 68% | 75% | 73.3% | 1.4 |  |
| Üst: P ≥ 0.75 | 156 | 123 | 78.8% | 72% | 85% | 77.2% | 1.27 |  |
| Üst: P ≥ 0.80 | 17 | 16 | 94.1% | 73% | 99% | 81.0% | 1.06 | örnek küçük |

**9.5 — eşik dilimleri (B-model, test). ‘Alt’ satırları = P(Üst) düşük olan maçlarda Alt'ın tutması.**


| esik | n | tuttu | oran | ci_alt | ci_ust | ort_tahmin | adil_oran | küçük |
|---|---|---|---|---|---|---|---|---|
| Üst: P ≥ 0.60 | 428 | 273 | 63.8% | 59% | 68% | 63.3% | 1.57 |  |
| Üst: P ≥ 0.65 | 103 | 73 | 70.9% | 61% | 79% | 67.4% | 1.41 | örnek küçük |
| Üst: P ≥ 0.70 | 13 | 10 | 76.9% | 50% | 92% | 71.4% | 1.3 | örnek küçük |
| Üst: P ≥ 0.75 | 1 | 1 | 100.0% | 21% | 100% | 75.2% | 1.0 | örnek küçük |
| Alt: P(Üst) ≤ 0.40 | 36 | 24 | 66.7% | 50% | 80% | 61.7% | 1.5 | örnek küçük |
| Alt: P(Üst) ≤ 0.35 | 2 | 1 | 50.0% | 9% | 91% | 65.8% | 2.0 | örnek küçük |

**10.5 — eşik dilimleri (B-model, test). ‘Alt’ satırları = P(Üst) düşük olan maçlarda Alt'ın tutması.**


| esik | n | tuttu | oran | ci_alt | ci_ust | ort_tahmin | adil_oran | küçük |
|---|---|---|---|---|---|---|---|---|
| Üst: P ≥ 0.60 | 26 | 19 | 73.1% | 54% | 86% | 61.8% | 1.37 | örnek küçük |
| Alt: P(Üst) ≤ 0.40 | 1153 | 738 | 64.0% | 61% | 67% | 64.7% | 1.56 |  |
| Alt: P(Üst) ≤ 0.35 | 487 | 328 | 67.4% | 63% | 71% | 68.0% | 1.48 |  |
| Alt: P(Üst) ≤ 0.30 | 88 | 67 | 76.1% | 66% | 84% | 71.7% | 1.31 | örnek küçük |
| Alt: P(Üst) ≤ 0.25 | 3 | 3 | 100.0% | 44% | 100% | 75.8% | 1.0 | örnek küçük |

‘adil_oran’ = 1/gerçekleşen oran: bu dilimden marjsız fiyat; iddaa o maçlar için bunun altında, ≈ 1/(oran × 1.2) civarında sunuyor (Bölüm 5).

Not (A-modeli, yalnız takım geçmişi) dilimleri k95_sonuc.json içinde `dilimler_A`.

### 2.5 Hangi özellik grubu modele katkı veriyor? (9.5, test log-loss; düşük = iyi)

| grup | ll_test | auc_test |
|---|---|---|
| TÜMÜ (B) | 0.6820 | 0.574 |
| − Korner geçmişi (E_*, lig ort.) (çıkarıldı) | 0.6843 | 0.562 |
| yalnız: Korner geçmişi (E_*, lig ort.) | 0.6851 | 0.565 |
| − Şut / isabetli şut (çıkarıldı) | 0.6828 | 0.572 |
| yalnız: Şut / isabetli şut | 0.6858 | 0.558 |
| − Faul (çıkarıldı) | 0.6820 | 0.574 |
| yalnız: Faul | 0.6895 | 0.542 |
| − Piyasa (1X2, 2.5Ü) (çıkarıldı) | 0.6834 | 0.569 |
| yalnız: Piyasa (1X2, 2.5Ü) | 0.6861 | 0.558 |
| − Kupa/hakem/dinlenme/yorgunluk (çıkarıldı) | 0.6823 | 0.573 |
| yalnız: Kupa/hakem/dinlenme/yorgunluk | 0.6896 | 0.541 |
| − Takvim (hafta sonu/kış/sezon sonu) (çıkarıldı) | 0.6823 | 0.574 |
| yalnız: Takvim (hafta sonu/kış/sezon sonu) | 0.6896 | 0.540 |

En çok kaybettiren gruplar: korner geçmişi ve piyasa; şut küçük katkı; faul, kupa/hakem/dinlenme ve takvim neredeyse sıfır.

**B-model 9.5 katsayıları (standartlaştırılmış; işaret/yön için):**


| ozellik | katsayi |
|---|---|
| xg | 0.106 |
| E_s2 | 0.075 |
| p1m2 | 0.043 |
| lg_kor | 0.042 |
| E_l10 | 0.042 |
| FO_s2 | -0.036 |
| SH_s2 | 0.030 |
| SH_l10 | 0.029 |
| hafta_sonu | 0.020 |
| hakem | 0.020 |
| fav | -0.019 |
| SOT_s2 | -0.019 |

### 2.6 Dayanıklılık
- **Genişleyen pencere (aylık yeniden eğitim, 9.5):** log-loss 0.6824, AUC 0.573, ort. tahmin 53.2% (sabit eğitimli B: 0.6820, 0.574). Sonuç değişmiyor.
- **Aylık sürüklenme (B, 9.5, test):**


| ay | n | tahmin | gercek | ort_kor |
|---|---|---|---|---|
| 2026-08 | 409 | 51.6% | 50.4% | 9.78 |
| 2026-09 | 640 | 52.6% | 51.9% | 9.96 |
| 2026-10 | 750 | 53.7% | 54.5% | 10.17 |
| 2026-11 | 654 | 53.8% | 53.5% | 9.97 |
| 2026-12 | 400 | 54.3% | 56.2% | 10.21 |

- **Lig bazında test (B, 9.5):**


| lig | n | tahmin | gercek |
|---|---|---|---|
| Almanya 2. Bundesliga | 125 | 60.0% | 63.2% |
| İngiltere League One | 219 | 58.1% | 62.6% |
| İskoçya Premiership | 105 | 56.1% | 59.0% |
| İngiltere Championship | 252 | 57.7% | 58.3% |
| Almanya Bundesliga | 117 | 58.0% | 57.3% |
| İngiltere League Two | 216 | 53.7% | 56.0% |
| İspanya La Liga | 162 | 51.8% | 53.7% |
| İngiltere National | 196 | 51.9% | 52.6% |
| Hollanda Eredivisie | 132 | 61.2% | 51.5% |
| İspanya La Liga 2 | 188 | 48.4% | 51.1% |
| Belçika Pro Lig | 116 | 57.0% | 50.9% |
| İtalya Serie A | 150 | 48.6% | 50.7% |
| İngiltere Premier Lig | 150 | 53.1% | 50.7% |
| İtalya Serie B | 151 | 50.7% | 49.7% |
| Portekiz Liga | 116 | 47.8% | 49.1% |
| Fransa Ligue 1 | 126 | 51.3% | 48.4% |
| Türkiye Süper Lig | 121 | 49.4% | 47.9% |
| Fransa Ligue 2 | 125 | 46.5% | 44.8% |
| Yunanistan Süper Lig | 87 | 44.5% | 43.7% |

Lig başına n≈90–250 olduğundan ±5–8 puanlık sapma beklenen gürültü düzeyinde (standart hata ≈ 3–5 puan). Dikkat çeken tek büyük sapma Eredivisie (tahmin %61 → gerçek %52, n=132) ve Belçika (%57 → %51); İngiltere League One ve 2. Bundesliga'da model biraz az Üst demiş. Lig düzeyinde kalıcı bir yanlılık kanıtı yok, ama bu liglerde dikkatli olun.

### 2.7 Kupa maçlarında (modelin eğitimi dışı)

| hat | n | gercek | ort_tahmin | ll_model | ll_sabit_gercek | auc |
|---|---|---|---|---|---|---|
| 8.5 | 278 | 53.6% | 64.9% | 0.7188 | 0.6906 | 0.549 |
| 9.5 | 278 | 45.0% | 53.8% | 0.7053 | 0.6881 | 0.546 |
| 10.5 | 278 | 34.5% | 44.1% | 0.6567 | 0.6445 | 0.576 |

Lig-modeli kupa maçlarını **~9–11 puan fazla Üst** tahmin ediyor (kupa maçlarında korner daha az). Yani bu model kupa için kalibre DEĞİL; kullanmak için ayrı kalibrasyon gerekir (kupa verisi: iki takımı da lig.csv'de olan, n≈278 — az). Rapor ve kod ligler içindir.

## 3. Toplam korner dağılımı

**Bantlar: genel ve sezonlara göre**


| sezon | n | ≤8 | 9-11 | 12+ | ort | Üst9.5 |
|---|---|---|---|---|---|---|
| 2024-25 | 6586 | 38.2% | 33.7% | 28.1% | 9.71 | 50.0% |
| 2025-26 | 6554 | 38.1% | 33.5% | 28.4% | 9.74 | 50.6% |
| 2026-27 | 3025 | 35.3% | 32.7% | 31.9% | 10.01 | 53.3% |

**Lig bazında (3 sezon birlikte)** — Üst9.5'e göre sıralı


| lig | n | ≤8 | 9-11 | 12+ | ort | Üst9.5 | sd |
|---|---|---|---|---|---|---|---|
| İskoçya Premiership | 561 | 26.0% | 37.3% | 36.7% | 10.68 | 61.7% | 3.42 |
| İngiltere Premier Lig | 910 | 32.9% | 36.0% | 31.1% | 10.08 | 56.8% | 3.37 |
| Almanya 2. Bundesliga | 747 | 30.9% | 33.9% | 35.2% | 10.35 | 56.6% | 3.39 |
| İngiltere Championship | 1356 | 32.7% | 32.4% | 34.9% | 10.30 | 55.8% | 3.39 |
| İngiltere National | 255 | 34.5% | 33.7% | 31.8% | 10.06 | 54.5% | 3.42 |
| Belçika Pro Lig | 748 | 32.8% | 36.2% | 31.0% | 10.13 | 53.6% | 3.41 |
| İngiltere League One | 1323 | 35.1% | 33.1% | 31.7% | 10.03 | 53.6% | 3.52 |
| Hollanda Eredivisie | 754 | 32.1% | 34.6% | 33.3% | 10.18 | 53.4% | 3.29 |
| Almanya Bundesliga | 728 | 37.9% | 30.6% | 31.5% | 9.82 | 52.6% | 3.39 |
| İngiltere League Two | 1330 | 36.8% | 34.8% | 28.3% | 9.80 | 52.4% | 3.35 |
| Türkiye Süper Lig | 782 | 40.9% | 32.9% | 26.2% | 9.53 | 48.7% | 3.34 |
| İspanya La Liga | 922 | 40.8% | 31.3% | 27.9% | 9.66 | 48.6% | 3.46 |
| İspanya La Liga 2 | 1122 | 40.3% | 34.3% | 25.4% | 9.41 | 47.6% | 3.23 |
| İtalya Serie B | 930 | 42.9% | 30.2% | 26.9% | 9.35 | 46.8% | 3.28 |
| Fransa Ligue 1 | 738 | 41.9% | 32.8% | 25.3% | 9.47 | 46.3% | 3.40 |
| Portekiz Liga | 737 | 41.8% | 33.2% | 25.0% | 9.42 | 45.9% | 3.36 |
| Fransa Ligue 2 | 746 | 42.4% | 33.5% | 24.1% | 9.36 | 45.8% | 3.25 |
| İtalya Serie A | 910 | 44.6% | 32.1% | 23.3% | 9.21 | 44.4% | 3.40 |
| Yunanistan Süper Lig | 566 | 48.6% | 33.2% | 18.2% | 8.79 | 40.3% | 3.10 |

**Lig bazında (yalnız test sezonu 2026-27)**


| lig | n | ≤8 | 9-11 | 12+ | ort | Üst9.5 | sd |
|---|---|---|---|---|---|---|---|
| Almanya 2. Bundesliga | 135 | 25.2% | 29.6% | 45.2% | 11.04 | 63.7% | 3.37 |
| İngiltere League One | 219 | 25.1% | 36.5% | 38.4% | 10.77 | 62.6% | 3.48 |
| İskoçya Premiership | 105 | 21.9% | 36.2% | 41.9% | 11.23 | 59.0% | 3.63 |
| İngiltere Championship | 252 | 32.9% | 29.0% | 38.1% | 10.46 | 58.3% | 3.49 |
| Almanya Bundesliga | 117 | 30.8% | 30.8% | 38.5% | 10.47 | 57.3% | 3.25 |
| İngiltere League Two | 226 | 36.3% | 30.1% | 33.6% | 10.00 | 56.2% | 3.65 |
| İngiltere National | 255 | 34.5% | 33.7% | 31.8% | 10.06 | 54.5% | 3.42 |
| İspanya La Liga | 162 | 40.7% | 25.3% | 34.0% | 9.98 | 53.7% | 3.86 |
| Belçika Pro Lig | 126 | 32.5% | 35.7% | 31.7% | 10.33 | 51.6% | 3.70 |
| Hollanda Eredivisie | 142 | 32.4% | 32.4% | 35.2% | 10.13 | 51.4% | 3.35 |
| İngiltere Premier Lig | 150 | 38.7% | 36.0% | 25.3% | 9.73 | 50.7% | 3.34 |
| İtalya Serie A | 150 | 36.7% | 30.7% | 32.7% | 9.91 | 50.7% | 3.51 |
| İtalya Serie B | 170 | 41.2% | 26.5% | 32.4% | 9.68 | 50.6% | 3.24 |
| İspanya La Liga 2 | 198 | 37.4% | 36.9% | 25.8% | 9.55 | 49.5% | 3.20 |
| Fransa Ligue 1 | 126 | 41.3% | 33.3% | 25.4% | 9.46 | 48.4% | 3.14 |
| Türkiye Süper Lig | 135 | 42.2% | 35.6% | 22.2% | 9.29 | 47.4% | 3.32 |
| Portekiz Liga | 125 | 44.8% | 34.4% | 20.8% | 9.17 | 46.4% | 3.40 |
| Fransa Ligue 2 | 135 | 40.7% | 35.6% | 23.7% | 9.35 | 44.4% | 2.98 |
| Yunanistan Süper Lig | 97 | 39.2% | 39.2% | 21.6% | 8.99 | 43.3% | 3.39 |

**Favori gücüne göre bantlar (3 sezon)**


| favori olasılığı | n | ≤8 | 9-11 | 12+ | ort | Üst9.5 | sd |
|---|---|---|---|---|---|---|---|
| <40% | 3140 | 40.2% | 33.6% | 26.2% | 9.56 | 48.5% | 3.33 |
| 40-45% | 3581 | 38.5% | 33.4% | 28.1% | 9.68 | 49.7% | 3.34 |
| 45-50% | 2725 | 37.8% | 33.2% | 29.0% | 9.77 | 51.2% | 3.40 |
| 50-55% | 2141 | 36.5% | 33.2% | 30.3% | 9.89 | 52.5% | 3.43 |
| 55-60% | 1641 | 38.3% | 32.9% | 28.8% | 9.82 | 49.8% | 3.38 |
| 60-70% | 1830 | 35.9% | 33.2% | 30.9% | 9.87 | 52.6% | 3.47 |
| 70%+ | 1107 | 31.5% | 35.1% | 33.3% | 10.27 | 56.6% | 3.40 |

**En çok tekrar eden toplam korner değerleri (3 sezon, n=16,165)**


| toplam | n | pay | kum |
|---|---|---|---|
| 0 | 2 | 0.0% | 0.0% |
| 1 | 19 | 0.1% | 0.1% |
| 2 | 65 | 0.4% | 0.5% |
| 3 | 205 | 1.3% | 1.8% |
| 4 | 460 | 2.8% | 4.6% |
| 5 | 748 | 4.6% | 9.3% |
| 6 | 1187 | 7.3% | 16.6% |
| 7 | 1564 | 9.7% | 26.3% |
| 8 | 1836 | 11.4% | 37.6% |
| 9 | 1853 | 11.5% | 49.1% |
| 10 | 1877 | 11.6% | 60.7% |
| 11 | 1671 | 10.3% | 71.1% |
| 12 | 1407 | 8.7% | 79.8% |
| 13 | 1032 | 6.4% | 86.1% |
| 14 | 801 | 5.0% | 91.1% |
| 15 | 575 | 3.6% | 94.7% |
| 16 | 354 | 2.2% | 96.9% |
| 17 | 210 | 1.3% | 98.2% |

Değer sırası: 10 > 9 > 8 > 11 > 7 > 12. Yani ‘10 veya 9 korner’ tek başına ≈ %23. 9.5 Üst, ‘9 olmadı, 10+ oldu’ demek; 9 gelince Üst kaybeder, 10 gelince kazanır, ve bu iki değer neredeyse eşit sıklıkta. Sınırda kalan maç payı büyük olduğu için küçük tahmin sapmaları sonucu değiştirir.

## 4. Lig ve takım listeleri (9.5 Üst)

### 4.1 Ligler (Üst 9.5; eğitim sezonları + test)

| lig | n_24-26 | ort_24-26 | u95_24-25 | u95_25-26 | u95_26-27 | n_26-27 | ort_26-27 | u95_24-26 |
|---|---|---|---|---|---|---|---|---|
| İskoçya Premiership | 456 | 10.55 | 66.2% | 58.3% | 59.0% | 105 | 11.23 | 62.3% |
| İngiltere Premier Lig | 760 | 10.15 | 59.7% | 56.3% | 50.7% | 150 | 9.73 | 58.0% |
| İngiltere Championship | 1104 | 10.27 | 55.3% | 55.1% | 58.3% | 252 | 10.46 | 55.2% |
| Almanya 2. Bundesliga | 612 | 10.20 | 56.9% | 53.3% | 63.7% | 135 | 11.04 | 55.1% |
| Belçika Pro Lig | 622 | 10.09 | 50.8% | 57.2% | 51.6% | 126 | 10.33 | 54.0% |
| Hollanda Eredivisie | 612 | 10.19 | 50.3% | 57.5% | 51.4% | 142 | 10.13 | 53.9% |
| İngiltere League One | 1104 | 9.89 | 50.7% | 52.9% | 62.6% | 219 | 10.77 | 51.8% |
| Almanya Bundesliga | 611 | 9.70 | 51.5% | 52.0% | 57.3% | 117 | 10.47 | 51.7% |
| İngiltere League Two | 1104 | 9.76 | 49.6% | 53.6% | 56.2% | 226 | 10.00 | 51.6% |
| Türkiye Süper Lig | 647 | 9.58 | 51.0% | 46.7% | 47.4% | 135 | 9.29 | 49.0% |
| İspanya La Liga | 760 | 9.59 | 46.8% | 48.2% | 53.7% | 162 | 9.98 | 47.5% |
| İspanya La Liga 2 | 924 | 9.38 | 47.0% | 47.4% | 49.5% | 198 | 9.55 | 47.2% |
| Fransa Ligue 2 | 611 | 9.36 | 48.7% | 43.6% | 44.4% | 135 | 9.35 | 46.2% |
| İtalya Serie B | 760 | 9.28 | 42.9% | 48.9% | 50.6% | 170 | 9.68 | 45.9% |
| Fransa Ligue 1 | 612 | 9.48 | 43.8% | 48.0% | 48.4% | 126 | 9.46 | 45.9% |
| Portekiz Liga | 612 | 9.48 | 44.1% | 47.4% | 46.4% | 125 | 9.17 | 45.8% |
| İtalya Serie A | 760 | 9.07 | 46.1% | 40.3% | 50.7% | 150 | 9.91 | 43.2% |
| Yunanistan Süper Lig | 469 | 8.74 | 39.1% | 40.3% | 43.3% | 97 | 8.99 | 39.7% |
| İngiltere National | — | — | — | — | 54.5% | 255 | 10.06 | — |

Lig farkı kalıcı: 24-25 ile 25-26 Üst oranları arasındaki korelasyon 0.73; 24-26 ortalaması ile 26-27 arasında 0.66. **En verimli (Üst 9.5) ligler:** İskoçya Premiership, İngiltere (PL, Championship), 2. Bundesliga, Belçika, Hollanda. **En kötüler (9.5 Alt adayı):** Yunanistan (%40), Serie A, Fransa Ligue 1/2, Portekiz, Serie B. Dikkat: test sezonunda Serie A %50.7 (24-26'da %43.2) ve League One %62.6 (24-26'da %51.8) eğilimden saptı; lig ortalamaları sezonlar arası ±1 korner oynayabiliyor.

### 4.2 Takımlar (24-26 verisi, n ≥ 40 maç; ‘sapma’ = maçlarındaki toplam kornerin aynı lig-sezon ortalamasından farkı)

**En yüksek 15 (9.5 Üst eğilimli) — ve test sezonunda ne oldu**


| takım | lig | n 24-26 | ort. korner | sapma | Üst9.5 | n 26-27 | ort 26-27 | sapma 26-27 | Üst9.5 26-27 |
|---|---|---|---|---|---|---|---|---|---|
| Barcelona | İspanya La Liga | 76 | 11.11 | 1.51 | 71% | 17 | 9.29 | -0.68 | 47% |
| Crawley Town | İngiltere League Two | 92 | 11.09 | 1.30 | 65% | 18 | 10.11 | 0.12 | 33% |
| Wolfsburg | Almanya 2. Bundesliga | 68 | 10.99 | 1.29 | 66% | 15 | 12.53 | 1.49 | 87% |
| Barnsley | İngiltere League One | 92 | 10.98 | 1.09 | 55% | 19 | 13.11 | 2.33 | 89% |
| Nice | Fransa Ligue 1 | 68 | 10.54 | 1.07 | 59% | 14 | 9.50 | 0.04 | 71% |
| Vallecano | İspanya La Liga | 76 | 10.63 | 1.04 | 62% | 16 | 11.62 | 1.65 | 69% |
| Nacional | Portekiz Liga | 68 | 10.49 | 1.01 | 60% | 14 | 9.36 | 0.19 | 64% |
| Lyon | Fransa Ligue 1 | 68 | 10.49 | 1.01 | 51% | 14 | 10.00 | 0.54 | 64% |
| Westerlo | Belçika Pro Lig | 80 | 11.10 | 1.01 | 64% | 14 | 9.50 | -0.83 | 43% |
| Rodez | Fransa Ligue 2 | 68 | 10.32 | 0.96 | 57% | 15 | 10.87 | 1.52 | 73% |
| Go Ahead Eagles | Hollanda Eredivisie | 68 | 11.13 | 0.94 | 59% | 16 | 10.50 | 0.37 | 56% |
| Lecce | İtalya Serie A | 76 | 10.00 | 0.93 | 53% | 15 | 9.53 | -0.38 | 47% |
| Famalicao | Portekiz Liga | 68 | 10.40 | 0.92 | 54% | 14 | 9.36 | 0.19 | 57% |
| Cordoba | İspanya La Liga 2 | 84 | 10.30 | 0.91 | 57% | 18 | 9.78 | 0.23 | 44% |
| Newcastle | İngiltere Premier Lig | 76 | 11.03 | 0.88 | 63% | 15 | 9.60 | -0.13 | 33% |

**En düşük 15 (9.5 Alt adayı)**


| takım | lig | n 24-26 | ort. korner | sapma | Üst9.5 | n 26-27 | ort 26-27 | sapma 26-27 | Üst9.5 26-27 |
|---|---|---|---|---|---|---|---|---|---|
| Freiburg | Almanya Bundesliga | 68 | 8.25 | -1.45 | 32% | 13 | 8.08 | -2.39 | 15% |
| Celta | İspanya La Liga | 76 | 8.26 | -1.33 | 26% | 16 | 7.94 | -2.04 | 25% |
| Getafe | İspanya La Liga | 76 | 8.33 | -1.26 | 33% | 16 | 9.44 | -0.54 | 44% |
| Milton Keynes Dons | İngiltere League One | 92 | 8.60 | -1.16 | 37% | 19 | 10.79 | 0.02 | 68% |
| Moreirense | Portekiz Liga | 68 | 8.35 | -1.12 | 31% | 14 | 7.93 | -1.24 | 36% |
| Como | İtalya Serie A | 76 | 7.97 | -1.09 | 32% | 15 | 10.33 | 0.42 | 53% |
| Gillingham | İngiltere League Two | 92 | 8.67 | -1.09 | 36% | 19 | 9.68 | -0.31 | 63% |
| Elche | İspanya La Liga | 80 | 8.45 | -1.04 | 30% | 16 | 9.06 | -0.91 | 31% |
| Alanyaspor | Türkiye Süper Lig | 70 | 8.56 | -1.02 | 36% | 15 | 8.47 | -0.82 | 33% |
| Dender | Belçika Pro Lig | 75 | 9.11 | -0.98 | 41% | — | — | — | — |
| Schalke 04 | Almanya Bundesliga | 68 | 9.22 | -0.98 | 40% | 13 | 8.85 | -1.62 | 38% |
| Santa Clara | Portekiz Liga | 68 | 8.53 | -0.95 | 37% | 14 | 10.14 | 0.97 | 64% |
| Motherwell | İskoçya Premiership | 76 | 9.62 | -0.93 | 46% | 18 | 11.22 | -0.01 | 67% |
| Marseille | Fransa Ligue 1 | 68 | 8.56 | -0.92 | 35% | 14 | 9.36 | -0.10 | 43% |
| Dunkerque | Fransa Ligue 2 | 68 | 8.47 | -0.89 | 35% | 15 | 9.33 | -0.01 | 47% |

**Kalıcılık testi:** 24-26 sapması ile 26-27 sapması arasında korelasyon 0.18 (n=304 takım, 26-27'de ≥10 maçı olanlar), regresyon eğimi 0.34. Üst liste: eğitimde sapma +1.06 → testte +0.47, 9.5 Üst 59.9% → 58.5% (n=234 maç). Alt liste: sapma -1.08 → -0.58, 9.5 Üst 35.1% → 46.1% (n=217 maç). Yani takım listeleri yarı yarıya ortalamaya dönüyor; ‘Alt’ listesi özellikle iddialı olmamalı. Tek tek takımlar için n≈14–19 test maçı var: sayıların çoğu gürültü (Barcelona +1.51 → −0.68; Westerlo +1.01 → −0.83).

### 4.3 Eşleşmeler: iki takımın korner seviyesi (maç anında, son 2 sezon sapması; yüksek ≥ +0.5, düşük ≤ −0.5)
**Eğitim sezonları (24-26)**


| eşleşme | n | ort_kor | Üst8.5 | Üst9.5 | ci | Üst10.5 |
|---|---|---|---|---|---|---|
| 1) İkisi de korner-yüksek (≥ +0.5) | 430 | 10.70 | 72.6% | 60.5% | 56–65% | 50.9% |
| 2) Biri yüksek, diğeri nötr | 2737 | 10.18 | 67.5% | 55.0% | 53–57% | 43.0% |
| 3) Biri düşük, diğeri nötr | 3091 | 9.33 | 57.1% | 45.9% | 44–48% | 33.9% |
| 3b) İkisi de nötr | 4506 | 9.68 | 61.1% | 49.9% | 48–51% | 38.2% |
| 4) Biri yüksek biri düşük | 866 | 9.66 | 62.0% | 50.5% | 47–54% | 39.1% |
| 5) İkisi de korner-düşük (≤ −0.5) | 507 | 8.93 | 52.3% | 41.4% | 37–46% | 30.4% |

**Test sezonu (2026-27)**


| eşleşme | n | ort_kor | Üst8.5 | Üst9.5 | ci | Üst10.5 |
|---|---|---|---|---|---|---|
| 1) İkisi de korner-yüksek (≥ +0.5) | 143 | 10.87 | 70.6% | 62.9% | 55–70% | 49.7% |
| 2) Biri yüksek, diğeri nötr | 777 | 10.30 | 67.1% | 56.0% | 52–59% | 45.3% |
| 3) Biri düşük, diğeri nötr | 557 | 9.58 | 58.9% | 48.1% | 44–52% | 35.9% |
| 3b) İkisi de nötr | 1132 | 10.00 | 66.3% | 53.3% | 50–56% | 42.3% |
| 4) Biri yüksek biri düşük | 178 | 10.10 | 65.7% | 56.2% | 49–63% | 46.6% |
| 5) İkisi de korner-düşük (≤ −0.5) | 67 | 9.03 | 55.2% | 40.3% | 29–52% | 31.3% |

‘İkisi de yüksek’ eğitimde 60.5%, testte 62.9% (n=143); ‘ikisi de düşük’ eğitimde 41.4%, testte 40.3% (n=67, örnek küçük). Yön tutarlı, büyüklük model-dilimiyle benzer (≈%60 / ≈%40). Bu, ‘iki takım korner-yüksek’ filtresinin ~10 puan avantaj verdiğini, ama %65-70'e varmadığını gösteriyor — ve iddaa bu tür maçları zaten düşük Üst oranıyla fiyatlıyor (Bölüm 5: modelin ≥%60 dediği 25 iddaa maçında Üst oranı ort. 1.36).

## 5. Fiyat kontrolü: iddaa 9.5 oranları

- iddaa_db'de 383 maçta korner oranı, 280'inde sonuç var (10–21 Aralık 2026). Marjsız ihtimal: (1/Üst)/(1/Üst+1/Alt). **Ortalama marj 20.9%** (Üst ort. 1.59, Alt ort. 1.77) — hedefin ‘%83 öder’ bilgisiyle uyumlu.
- Maç eşleştirme: iddaa ligi lig.csv'deki 13 ligden biriyse takım adları fuzzy+elle düzeltmeyle eşlendi; 136 maç eşleşti, lig.csv'de bulunan 125'unda **skor 125/125, toplam korner 124/125 birebir aynı** (eşleştirme doğru). Kupa maçlarından 7 tanesi (iki takım da 19 ligde) modele girebildi (kupa için kalibre değil, bkz. 2.7); Japonya/Suudi/Avustralya/Polonya vb. ligler (≈137 maç) için geçmiş yok → modelsiz.

**iddaa'nın kendi kalibrasyonu (korner sonuçlu maçlar)**


| hat | n | iddaa_ihtimali | gercek | ort_oran | marj | roi_ust | roi_alt |
|---|---|---|---|---|---|---|---|
| 8.5 Üst | 257 | 62.6% | 64.2% | 1.33 | 20.8% | -15.3% | -21.0% |
| 9.5 Üst (kapanış) | 280 | 52.6% | 50.7% | 1.59 | 20.9% | -20.4% | -13.9% |
| 9.5 Üst (açılış) | 65 | 51.6% | 53.8% | 1.62 | — | -13.3% | -20.6% |
| 10.5 Üst | 280 | 42.2% | 41.4% | 2.00 | 20.9% | -18.2% | -15.8% |

ROI: 1 birim sabit bahisle, her maça Üst (veya Alt) oynamanın ortalama getirisi (marj yüzünden hepsi eksi; 9.5 açılış n=65, çok küçük).

**9.5 Üst: iddaa ihtimaline göre gerçek (kapanış)**


| iddaa marjsız ihtimal | n | ort_p | gercek | ort_oran |
|---|---|---|---|---|
| <50% | 93 | 46.1% | 41.9% | 1.81 |
| 50-55% | 94 | 52.6% | 56.4% | 1.57 |
| 55-60% | 59 | 57.0% | 50.8% | 1.45 |
| 60-65% | 33 | 62.4% | 60.6% | 1.32 |
| 65%+ | 1 | 67.5% | 0.0% | 1.23 |

iddaa'nın fiyatı yönünü doğru veriyor (yüksek ihtimal → daha çok tutuyor) ama 280 maçta kalibrasyon gürültülü; 55-60% diliminde ihtimal fazla yüksek çıkmış (n=59, örnek küçük).

**Model ile iddaa karşılaştırması** (iki takımın da ≥5 maçlık geçmişi olan 138 maç; model = B, iddaa açılış 1X2 ve 2.5'ten marjsız olasılık, Bet365 değil iddaa girdisi):


| kaynak | ort_ihtimal | logloss | brier |
|---|---|---|---|
| Model B | 54.4% | 0.6942 | 0.2504 |
| iddaa kapanış (marjsız) | 52.7% | 0.6857 | 0.2463 |
| Sabit (örneğin gerçek oranı) | 50.7% | 0.6930 | — |
| Model A (yalnız geçmiş) | — | 0.6898 | — |

Gerçek 9.5 Üst oranı bu örneklemde 50.7%. Model ve iddaa ihtimalleri çok benzer (korelasyon 0.89); iddaa log-loss'u modelden biraz daha iyi — örnek (n=138) farkı yorumlamak için çok küçük, ama ‘modelin iddaa'dan iyi olduğu’ kanıtı yok.
(Ekte, iddaa_db'deki önceki ‘sim’ model kolonu ile: sim log-loss 0.6937; aynı 136 maçta iddaa 0.6853, B-model 0.6934.)

**Modelin iddaa'dan farklı düşündüğü yerler**


| grup | n | p_model | p_iddaa | tuttu | oran | ort_ust_oran | roi_ust | roi_alt |
|---|---|---|---|---|---|---|---|---|
| Model ≥ iddaa + 0.05 (model daha çok Üst diyor) | 17 | 58.0% | 51.2% | 7 | 41.2% | 1.66 | -33.6% | 1.0% |
| Model ≥ iddaa + 0.03 | 44 | 55.5% | 50.5% | 20 | 45.5% | 1.67 | -24.9% | -7.2% |
| mutlak fark < 0.03 (aynı fikir) | 90 | 53.9% | 53.6% | 47 | 52.2% | 1.57 | -19.4% | -15.0% |
| Model ≤ iddaa − 0.03 | 4 | 52.8% | 56.6% | 3 | 75.0% | 1.47 | 13.2% | -47.0% |
| Hepsi | 138 | 54.4% | 52.7% | 70 | 50.7% | 1.60 | -20.2% | -13.4% |

Modelle iddaa'nın ihtimal farkı küçük (standart sapma 0.029); model 0.05'ten fazla ayrıştığında (17 maç) hep Üst yönünde ayrışıyor ve bu **17 maçta Üst yalnız 7 kez tuttu (%41)**; model ≥ %65 dediği 9 maçta 4 tuttu. Hepsi çok küçük örnek; ‘modelin farklı düşündüğü yerde haklı çıktığına’ dair destek yok. Aşırı ayrışan örnekler:


| ev | dep | tarih | lig | model P(Üst) | iddaa P(Üst) | Üst oranı | korner | Üst tuttu mu |
|---|---|---|---|---|---|---|---|---|
| PSG | Paris | 2026-12-12 | Fransa Ligue 1 | 55% | 46% | 1.80 | 14 | evet |
| Cardiff City | Southampton | 2026-12-12 | İngiltere Championship | 70% | 62% | 1.34 | 19 | evet |
| Club Brugge | Westerlo | 2026-12-13 | Belçika Pro Lig | 71% | 62% | 1.33 | 13 | evet |
| Bayern Münih | Werder Bremen | 2026-12-18 | Almanya Bundesliga | 67% | 59% | 1.41 | 9 | hayır |
| V. Entella | SS Arezzo | 2026-12-13 | İtalya Serie B | 48% | 39% | 2.10 | 9 | hayır |
| Heerenveen | Go Ahead Eagles | 2026-12-12 | Hollanda Eredivisie | 67% | 60% | 1.39 | 8 | hayır |
| Groningen | Feyenoord | 2026-12-13 | Hollanda Eredivisie | 60% | 53% | 1.56 | 10 | evet |
| Mantova 1911 | Benevento | 2026-12-12 | İtalya Serie B | 53% | 46% | 1.79 | 7 | hayır |
| Rizespor | Başakşehir | 2026-12-13 | Türkiye Süper Ligi | 55% | 49% | 1.71 | 14 | evet |
| AC Pisa | Ascoli | 2026-12-12 | İtalya Serie B | 59% | 53% | 1.58 | 12 | evet |
| Cremonese | Carrarese C. 1908 | 2026-12-13 | İtalya Serie B | 54% | 47% | 1.75 | 4 | hayır |
| Cadiz | CE Sabadell | 2026-12-12 | İspanya 2. Lig | 48% | 42% | 1.97 | 11 | evet |
| Real Betis | Santander | 2026-12-12 | İspanya La Liga | 69% | 63% | 1.31 | 9 | hayır |
| Brest | Troyes | 2026-12-12 | Fransa Ligue 1 | 48% | 42% | 1.98 | 7 | hayır |

**Fiyat gerçeği:** iddaa 9.5 Üst oranı ortalama 1.59 → başa baş isabet %63. Modelin dilimi P ≥ %65'te test isabeti %71 (GA 61%–79%); bu tür maçlar için iddaa Üst oranı ≈ 1.30–1.40 olur (başa baş %71–77; 280 maçlık örnekte iddaa ihtimali ≥ %60 olan maçlarda ortalama oran 1.32). Güven aralığı başa baş bandının tamamını içeriyor. Yani 9.5'te, marj dahil, tutarlı bir fiyat avantajı **bu veriyle gösterilemiyor**. Bet365 oranları iddaa değildir (iddaa ~x0.88): lig.csv'de korner oranı hiç olmadığından kâr hesabı yalnız iddaa_db örneğiyle yapılabildi.

## 6. Kod ve çıktılar
- `/home/claude/korner/kod/k95_model.py` — özellik üretimi + model + `tahmin(ev, dep, lig, tarih, ...)`; `python3 k95_model.py --egit` modeli yeniden kurar ve `cikti/k95_model.json` yazar.
- `/home/claude/korner/kod/k95_isim.py` — Avrupa↔lig takım adı eşleştirme; `k95_analiz.py`, `k95_rapor.py` — bu raporu üretir (`python3 k95_rapor.py`).
- `/home/claude/korner/cikti/k95_model.json` — katsayılar (A ve B model, 8.5/9.5/10.5 lojistik + Poisson/NB), `k95_sonuc.json` — ana sayılar.

```python
from k95_model import tahmin
tahmin('Arsenal','Chelsea','İngiltere Premier Lig','2026-12-20')
# piyasa verilirse (oran=(1,X,2,2.5Ü,2.5A)) B modeli kullanılır
tahmin('Arsenal','Chelsea','İngiltere Premier Lig','2026-12-20', oran=(1.9,3.6,4.2,1.8,2.0))
```
`tahmin` çıktısı: `P_8.5_ust`, `P_9.5_ust`, `P_10.5_ust` (lojistik), `_nb` (Poisson/NB), `beklenen_korner`, kullanılan model (A/B), takımların geçmiş maç sayısı; <5 maçlık geçmişte uyarı.

## 7. Sınırlar
- Kupa maçları için kalibre değil; hakem yalnız İngiltere/İskoçya; maç öncesi kadro/sakatlık/hava verisi yok. Skor durumu, kırmızı kart, ilk yarı golü gibi sonuç sonrası değişkenler tahmine girmedi.
- iddaa örneği küçük (280 sonuçlu, 138 eşleşen; açılış oranı yalnız 65 maçta); kâr/zarar sonuçlarına dayanarak karar vermeyin.
- Test sezonu yalnız Ağustos–16 Aralık; bahar dönemi (Nisan-Mayıs) test edilemedi.
- Takım bazlı sapmaların yarısı ortalamaya dönüyor: takım listelerini sinyal değil, ‘hafif eğilim’ olarak okuyun.