# Korner / value çalışması — ortak veri (DEĞİŞTİRME, sadece oku)
veri/lig.csv  — football-data.co.uk, 19 Avrupa ligi, 2024-25, 2025-26, 2026-27 (devam ediyor, ~Aralık'a kadar). 17.272 maç, 16.165'inde korner var.
  Kolonlar: sezon, lig_kod, lig, tarih (YYYY-MM-DD), saat, ev, dep, ev_gol, dep_gol, iy_ev, iy_dep, hakem (yalnız bazı liglerde),
  ev_sut, dep_sut, ev_isut (isabetli), dep_isut, ev_faul, dep_faul, ev_kor, dep_kor, ev_sari, dep_sari, ev_kirmizi, dep_kirmizi,
  ac_1/ac_x/ac_2 = AÇILIŞ 1X2 oranı (Bet365, yoksa ortalama), ka_* = KAPANIŞ. ac_u25/ac_a25 = 2.5 Üst/Alt açılış, ka_u25/ka_a25 kapanış.
  ah_cizgi / ka_ah_cizgi = Asya handikap çizgisi (ev, açılış/kapanış).
  NOT: Bu veride KORNER ORANI ve KG ORANI YOK. KG yalnız sonuç olarak (iki takım da gol attı mı) hesaplanır.
  NOT: Bet365 oranları iddaa'dan yüksektir (iddaa ~%83 öder, Bet365 ~%95). iddaa karşılığı için oranı yaklaşık x0.88 düşün (ayrıca raporda belirt).
veri/avrupa.json — ESPN, Şampiyonlar/Avrupa/Konferans Ligi 2023-2026, 3.473 maç (2.610'unda korner). Kupa = "kupa" maçları.
  Alanlar: kupa, t, ev, dep, ev_gol, dep_gol, ev_kor, dep_kor, ev_sut, ev_isut, ev_sari, ev_kirmizi (+dep_), iy_ev, iy_dep,
  p_ms = [ev, beraberlik, dep] marjsız kapanış olasılığı, p_u25 = 2.5 Üst marjsız olasılık (oran yok, olasılık var).
  Takım adları football-data'dakilerden farklı yazılır (ör. "Feyenoord Rotterdam" vs "Feyenoord"); eşleştirme gerekirse normalize et.
veri/iddaa_db.json — GERÇEK iddaa.com oranları, 10 Aralık 2026'dan beri (az ama gerçek). Anahtar = iddaa maç kodu.
  ev, dep, t, lig, ac = [zaman, MS1, MSX, MS2, 2.5Ü, 2.5A, KGV, KGY, K8.5Ü, K8.5A, K9.5Ü, K9.5A, K10.5Ü, K10.5A] açılış,
  ka = aynı sırada kapanış, sonuc = {skor, iy, kor (toplam korner)}, w = 13 pazarın tuttu(1)/tutmadı(0) listesi (ac'deki sırayla, zaman hariç),
  sim / sim_ac = modelimizin olasılıkları (aynı sıra). Yaklaşık 1.700 sonuçlu maç; kornerli ve korner oranlı ~250.
veri/iddaa_bulten_simdi.json — bugünkü iddaa bülteni (maclar[]: ms, ua{'2.5':[alt,üst]}, kg[var,yok], kor{'9.5':[alt,üst],...}).

YÖNTEM KURALLARI (herkes için):
- Zaman ayrımlı test: kuralı/modeli 2024-25 + 2025-26 ile kur, 2026-27 üzerinde SINA. Tek bir sezonda bulunan "kâr" kanıt değildir.
- Bir maçın tahmininde yalnız o maçtan ÖNCE bilinen bilgiyi kullan (son 10 maç = o tarihten önceki 10 maç). Gelecek sızıntısı yasak.
- Çok filtre dener de en iyisini seçersen bunu söyle; deneme sayısını raporla. n<150 olan grupları "örnek küçük" diye işaretle.
- Getiri hesaplarında hem açılış hem kapanış oranını ayrı ver. Bet365 oranı iddaa değildir; iddaa tahmini için x0.88.
- Çıktılar /home/claude/korner/cikti/ altına. Kod /home/claude/korner/kod/<senin_önekin>_*.py. Türkçe yaz.
