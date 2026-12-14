# Sonuçlar: "Yorgunum" Ne Ölçüyor?

**Veri:** SoccerMon öz-bildirim arşivi (`subjective.zip`, MD5 `a3e86aeca611f77c9331a535eae00bf7`), CC BY 4.0
**Tarih:** 11 Aralık 2026
**Kapsam:** Ön kayıtlı analizler (S1–S4) ve sonuçlar görüldükten sonra yapılmış, açıkça etiketlenmiş keşifsel analizler (D5)
**Tekrar üretim:** `make all` (veya README'deki komutlar). İki bağımsız çalıştırma birebir aynı sayıları verdi.

---

## 0. Beş cümlelik özet

1. **Veri sağlam:** Dosya bütünlüğü, şema ve sayılar makaleyle tutarlı (50 oyuncu, 17.008 rapor günü). Makale stres ölçeğini Tablo 1'de 1–10, ana metinde 1–5 olarak veriyor; veride 1–5 çıktı.
2. **Anketin bilgi değeri maddeye göre çok değişiyor:** Stres maddesinde oyuncuların %31'i neredeyse hep aynı yanıtı veriyor; yorgunluk ve kas ağrısında bu oran %2–4.
3. **Eksik veri sanıldığı yerden gelmiyor:** Yoğun antrenmandan sonra anketin daha az doldurulduğuna dair kanıt yok. Eksiklik, uygulamayı kullanmama dönemlerinin günlerce sürmesinden kaynaklanıyor. Bu süreçte veri setinde "dinlenme günü" ile "kayıt girilmemiş gün"ün ayırt edilemediği ortaya çıktı.
4. **Oyuncular arası ilişkiler, oyuncu-içi ilişkilerden çok daha güçlü:** Örneğin yorgunluk ile kas ağrısı oyuncu ortalamaları düzeyinde r = 0,86, aynı oyuncunun günlük değişiminde r = 0,33.
5. **Hazırlık tahmininde rastgele bölmenin yarattığı iyimserlik bu veride küçük:** Ama bilerek eklenen bir sızıntı, rastgele bölmede hiç görünmezken oyuncu dışarıda bırakılınca açıkça ortaya çıkıyor. Basit bir "son 7 günün ortalaması" ridge regresyon kadar iyi.

---

## 1. İlk gün kontrolü (Go/No-Go)

| Kontrol | Sonuç |
|---|---|
| Bütünlük (MD5) | Geçti |
| Lisans | Arşivde ayrı lisans dosyası yok; Zenodo kaydı ve makale CC BY 4.0 |
| Şema | Geçti: 7 wellness dosyasında oyuncu kümesi ve tarih dizini aynı |
| Değer aralıkları | Tüm 1–5 maddeler 1–5, hazırlık 1–10, stres **1–5**; ölçek dışı veya ondalıklı değer yok. Uyku süresi 1–12 saat |
| Sayılar | 50 oyuncu (27 + 23), 17.008 rapor günü (makale: 17.002) |
| Ölçek yönü | Hazırlık belgeli (yüksek = daha hazır); diğer 1–5 maddeler belirsiz (kontrol anındaki durum; güncelleme için aşağıdaki not ve Bölüm 6) |

*Güncelleme (14 Aralık 2026):* Veri seti makalesinin yayıncı sayfasındaki Şekil 2 (PmSys ekran görüntüleri) yorgunluk (1 = "çok yorgun", 5 = "çok dinç") ve uyku kalitesi (1 = "uykusuzluk", 5 = "mükemmel uyku") için de yönü doğrudan göstermektedir. Ruh hali, kas ağrısı ve stres ekranları şekilde yer almaz; ancak Jarmann (2023) Tablo 2.1 (Wiik ve ark. 2019'a dayanarak) beş 1–5 maddenin tümü için yönü verir. Stres maddesinde 1 = "çok stresli", 5 = "çok rahat" olduğundan **yüksek puan daha az stres** anlamına gelir. Kontrol sonucu (GO) bu güncellemeden etkilenmez.

**Karar: GO.** Stresin 1–5 olması, analizlerden önce plana Sapma D4 olarak işlendi.

---

## 2. S1 — Yanıtlar ne kadar bilgi taşıyor?

En az 30 raporu olan 49 oyuncu üzerinden (aktif dönemdeki ortanca kapsama: %74).

| Madde | Ortanca oyuncu-içi SS | SS < 0,25 olan oyuncu | Ortanca normalize entropi | Ortanca en sık yanıt payı | Aynı değerin ortanca en uzun serisi (gün) |
|---|---|---|---|---|---|
| Yorgunluk | 0,53 | %4 | 0,46 | %69 | 19 |
| Ruh hali | 0,45 | %12 | 0,37 | %79 | 37 |
| Uyku kalitesi | 0,62 | %2 | 0,55 | %63 | 19 |
| Kas ağrısı | 0,57 | %2 | 0,49 | %60 | 18 |
| **Stres** | **0,44** | **%31** | **0,34** | **%81** | **50** |
| Hazırlık (1–10) | 1,07 | eşik uygulanmaz | 0,60 | %46 | 9 |

**Duyarlılık (SS eşiği):** Stres için eşik 0,10 / 0,25 / 0,35 / 0,50 alındığında "bilgisiz" oyuncu oranı %8 / %31 / %41 / %61; yorgunluk için %0 / %4 / %18 / %37. Sıralama eşikten bağımsız: stres ve ruh hali en az değişen maddeler.

**Gün düzeyinde yanıt stilleri (beş 1–5 maddenin hepsinin dolu olduğu günler):**
- Beş maddeye de aynı puanın verildiği ("düz çizgi") günlerin oranı oyuncu başına ortanca **%22**; 49 oyuncudan **8'inde** günlerin yarısından fazlası böyle.
- Tüm yanıtların bir önceki günle birebir aynı olduğu ("kopya") günlerin oranı ortanca **%17**; **7** oyuncuda yarıdan fazla.

**Yorum:** Saw ve ark. (2015)'in sporcularla görüşerek anlattığı "yanıt normalleşmesi" bu veride sayısal olarak görünüyor ve maddeye göre çok farklı. Stres maddesi oyuncuların üçte birinde neredeyse sabit; bu oyuncular için stres puanının günlük karar desteği olarak bilgi değeri düşük. Bu, oyuncuların gerçekten stressiz olduğu anlamına gelmez; yalnızca anketin bu farkı yakalamadığı anlamına gelir.

---

## 3. S2 — Eksik veri rastgele mi?

### 3.1 Ön kayıtlı analiz
Oyuncu sabit etkili lojistik model (haftanın günü kontrollü, oyuncuya göre kümelenmiş standart hata), 50 oyuncu, 25.003 oyuncu-günü, genel yanıt oranı %68:

- Önceki günün yükü (log) katsayısı **+0,249** (%95 GA 0,209 ile 0,289). Yani önceki gün yük arttıkça anket doldurma olasılığı **artıyor**.
- Duyarlılık modeli (GLMM) aynı sonucu veriyor: +0,249.

Yanıt oranları: önceki gün yük kaydı yoksa %46; pozitif yükün dört çeyreğinde %85, %85, %86, %85.

### 3.2 Keşifsel analiz (D5, ön kayıtlı değil)
Grafik, ilişkinin yük yoğunluğundan değil "sıfır yük" günlerinden geldiğini düşündürdü. İnceleme şunu gösterdi:

- **Veri yapısı bulgusu:** `daily_load` dosyasında, seans kaydı girilmemiş her gün yük 0 olarak doldurulmuş (10.909 sıfır yüklü günün 10.903'ünde hiç seans kaydı yok). Bu veri setinde **dinlenme günü ile "uygulamaya kayıt girilmemiş gün" ayırt edilemiyor.** Ön kayıtlı plandaki "yük sıfır ile yük bilinmiyor ayrı tutulur" ilkesi bu yüzden uygulanamadı.
- **Yalnızca antrenman günlerinden sonra:** Yük yoğunluğu ile ertesi gün anket doldurma arasında ilişki yok (katsayı −0,025, %95 GA −0,109 ile 0,059).
- **Önceki günün etkileşimine göre:**

| Dün yük kaydı | Dün anket | Bugün anket doldurma oranı | n |
|---|---|---|---|
| Var | Var | %88 | 12.444 |
| Yok | Var | %81 | 4.514 |
| Var | Yok | %62 | 1.627 |
| Yok | Yok | %21 | 6.368 |

**Yorum:** "Yorgun günler eksik kalıyor" hipotezine bu veride destek yok. Eksiklik, oyuncunun uygulamayı birkaç gün kullanmaması gibi **etkileşim kopukluklarından** kaynaklanıyor. Pratik sonuç: eksiklik izlenirken bakılacak sinyal yük değil, art arda boş geçen günler. Bulgu keşifsel olduğu için başka bir veride doğrulanması gerekir.

---

## 4. S3 — "Kim olduğun" ve "o gün"

### 4.1 Oyuncular arası varyans payı (ICC)

| Madde | ICC(1) |
|---|---|
| Ruh hali | 0,42 |
| Stres | 0,39 |
| Hazırlık | 0,34 |
| Kas ağrısı | 0,33 |
| Yorgunluk | 0,29 |
| Uyku kalitesi | 0,26 |
| Uyku süresi | 0,17 |

Yorgunluk (0,285) ve hazırlık (0,340) değerleri, aynı veri setinde bağımsız bir projenin raporladığı %28,2 ve %33,5 ile neredeyse aynı. Bu, iki farklı kod tabanının aynı sonuca ulaştığını gösteren bir **bağımsız tekrar**.

### 4.2 İki düzeyde korelasyon
21 madde çiftinin hiçbirinde işaret iki düzey arasında değişmiyor, ama büyüklük çok farklı:

| Çift | Oyuncular arası r | Oyuncu-içi r |
|---|---|---|
| Yorgunluk – kas ağrısı | 0,86 | 0,33 |
| Ruh hali – stres | 0,83 | 0,50 |
| Yorgunluk – ruh hali | 0,79 | 0,24 |
| Uyku kalitesi – kas ağrısı | 0,71 | 0,12 |
| Yorgunluk – hazırlık | 0,58 | 0,45 |
| Uyku süresi – hazırlık | 0,43 | 0,14 |

**Karma etkili model:** Bir oyuncunun yorgunluk puanı kendi ortalamasından 1 puan saptığında hazırlık puanı ortalama **+1,03** (%95 GA 0,997 ile 1,058) değişiyor; oyuncu ortalamaları arasındaki eğim +1,38 (%95 GA 0,82 ile 1,94).

**Yorum:** Oyuncular arası korelasyonların bu kadar yüksek olması, bazı oyuncuların tüm maddelere genel olarak yüksek, bazılarının düşük puan verdiği bir **yanıt stili** etkisine işaret ediyor. Sonuç olarak "uykusu kötü oyuncuların kas ağrısı da yüksek" gibi takım düzeyindeki bir gözlem (r = 0,71), "bir oyuncu kötü uyuduğu gün kas ağrısı da artar" (r = 0,12) şeklinde bireye uygulanamaz. Bu, ekolojik yanılgının somut bir örneği.

**Ölçek yönü notu:** Hazırlık ile diğer tüm maddeler arasındaki oyuncu-içi korelasyonlar pozitif. Bu, 1–5 maddelerin hepsinin "yüksek = daha iyi" yönünde kodlanmış olmasıyla uyumludur. Yorgunlukta 5 = "çok dinç" ve uyku kalitesinde 5 = "mükemmel uyku" olduğu veri seti makalesinin Şekil 2'sinde doğrudan görülür. Kas ağrısı (5 = "harika hissediyorum"), ruh hali (5 = "çok iyi ruh hali") ve stres (5 = "çok rahat") için yön, Jarmann (2023) Tablo 2.1'den bilinir; bu, ikincil bir kaynaktır. Tüm 1–5 maddelerin hazırlıkla pozitif ilişkili olması, bu yönlerle (stres için yüksek puan = daha az stres) tutarlıdır. Plan gereği yön bu korelasyonlardan çıkarılmaz (Sapma D3); üç madde için yazarlardan teyit alınabilir.

---

## 5. S4 — Hazırlığı tahmin etmek

Hedef: ertesi günün hazırlık puanı (1–10). Beceri = 1 − MAE(model) / MAE(dünkü değer). Köşeli parantez: oyuncu kümeli bootstrap ile %95 GA.

| Doğrulama | 7 günlük ortalama | Ridge | Gradyan artırma |
|---|---|---|---|
| V1 Rastgele satır | 0,078 | 0,084 [0,036; 0,126] | 0,144 [0,093; 0,188] |
| V2 + sızıntılı ön işleme | 0,078 | 0,084 [0,037; 0,127] | — |
| V3 Kronolojik | 0,041 | 0,057 [−0,008; 0,110] | 0,127 [0,060; 0,178] |
| V4 İleri zincirleme | 0,082 | 0,081 [0,029; 0,123] | 0,134 [0,087; 0,173] |
| V5 Oyuncu dışarıda | 0,081 | 0,081 [0,037; 0,118] | 0,113 [0,056; 0,157] |
| V6 Takım dışarıda | 0,081 | 0,073 [0,026; 0,109] | 0,084 [0,021; 0,135] |

Ortalama mutlak hata (MAE) dünkü değer için 0,78–0,82, en iyi modelde 0,67–0,73 puan.

### Hipotezler
- **H1 (rastgele bölme daha iyimser) — zayıf destek.** Gradyan artırmada beceri V1'de 0,144, V3–V5'te 0,113–0,134. Fark 0,01–0,03 ve güven aralıkları büyük ölçüde örtüşüyor. Ridge'de V1 ile V4–V5 aynı (0,084 / 0,081). Bu kurulumda (yalnızca geçmiş günlere dayanan özellikler, oyuncu kimliği yok) rastgele bölmenin yarattığı iyimserlik küçük. Asıl düşüş başka bir takıma aktarımda (V6: 0,084).
- **H2 (modellerin bazlara göre becerisi küçük) — destek.** Modeller dünkü değeri %6–14 geçiyor. Ama ridge, basit "son 7 günün ortalaması"ndan neredeyse hiç daha iyi değil (0,081 ile 0,081). "Dünkü değer" bu veride zayıf bir baz; çünkü eksik günler yüzünden "dün" çoğu zaman birkaç gün önce demek. Adil kıyas noktası 7 günlük ortalama.
- **H3 (dünkü değerin hatası makaledeki ≈ 0,7 MSE ile aynı mertebede) — kısmen.** Dünkü değerin MSE'si 1,55–1,75, en iyi modelinki 0,90–1,07. Makaledeki değerin yaklaşık 1,3–2,5 katı. Makaledeki kurulum (oyuncu seçimi, bölme biçimi, eksik değer işlemi) tam olarak bilinmediği için bu fark makale hakkında bir hüküm değildir.

### Sızıntı ancak doğru şemada görünür (pozitif kontrol)
Modele, test günlerinin hedeflerini de içeren bir "oyuncu ortalaması" özelliği bilerek eklendiğinde:

| | Yalnızca eğitimden hesaplanan | Test hedefleri dahil (sızıntılı) |
|---|---|---|
| V1 Rastgele satır | 0,100 | 0,100 |
| V3 Kronolojik | 0,065 | 0,073 |
| V5 Oyuncu dışarıda | 0,035 | **0,092** |

Aynı sızıntı rastgele bölmede **hiç görünmüyor**, oyuncu dışarıda bırakıldığında beceriyi 2,6 kat şişiriyor. Ders: bir değerlendirme şeması sızıntıyı yalnızca *kendisinin ayırdığı* bilgi türü için yakalayabilir.

### Sıfır testi
Hedef tüm satırlar arasında karıştırıldığında ridge'in becerisi altı şemanın hepsinde en fazla 0,0013 (eşik 0,02). Boru hattında test etiketlerinin özelliklere girdiği bir sızıntı yok.

---

## 6. Sınırlılıklar

- **Ölçek yönü:** Hazırlık, yorgunluk ve uyku kalitesinin yönü veri seti makalesinin Şekil 2'sinden bilinir. Kas ağrısı, ruh hali ve stresin yönü yalnızca ikincil bir kaynaktan (Jarmann 2023, Tablo 2.1) bilinir; stres maddesinde yüksek puanın daha az stres anlamına geldiği unutulmamalıdır. Bulgular yön gerektirmeyecek şekilde yazıldı.
- **Dinlenme ile kayıt yok ayrımı yapılamıyor** (Bölüm 3.2); S2'nin ön kayıtlı sonucu bu yüzden "yük" değil "kayıt girilmiş gün" etkisi olarak okunmalı.
- **Maç günü bilgisi kullanılmadı** (kapsam dışı klasörde). Haftanın günü kontrolü bunun bir kısmını yakalıyor.
- **Örneklem:** 2 takım, 49–50 oyuncu, 2 sezon. Bulgular başka kulüplere veya erkek futboluna doğrudan genellenemez.
- **Keşifsel bulgular** (Bölüm 3.2) ön kayıtlı değildir ve doğrulama gerektirir.
- **Gelecekteki görülmemiş oyuncu** (zaman + oyuncu birlikte) senaryosu test edilmedi.

---

## 7. Bir kulüp performans analisti için anlamı

1. **Maddeleri ayrı ayrı değerlendir:** Stres ve ruh hali maddeleri birçok oyuncu için neredeyse sabit; tek başına karar sinyali olarak zayıf. Yorgunluk, uyku kalitesi ve kas ağrısı daha fazla günlük değişim taşıyor.
2. **Takım düzeyindeki ilişkileri bireye uygulama:** Oyuncular arasındaki güçlü ilişkiler büyük ölçüde yanıt stilinden geliyor. Bireysel izlemede oyuncunun kendi ortalamasından sapmaya bakmak gerekiyor.
3. **Eksikliği izle, ama doğru sinyalle:** Eksiklik yoğun günlerden sonra değil, kullanım kopukluklarında artıyor. Art arda boş günler bir uyarı sinyali olabilir.
4. **"Dinlenme" ile "kayıt yok"u veri toplama aşamasında ayır:** Aksi halde yük verisi sessizce yanlış yorumlanır.
5. **Tahmin modellerini basit bazlarla kıyasla:** Bu veride son 7 günün ortalaması, doğrusal bir modelle aynı performansı gösteriyor.

---

## 8. Çıktı dosyaları (`results/real/`)

| Dosya | İçerik |
|---|---|
| `gonogo.md`, `gonogo.json` | İlk gün kontrolü |
| `summary.json` | S1–S3 özet sayıları |
| `tables/s2_*.csv/json` | Yanıt oranları ve keşifsel S2 tabloları |
| `tables/s3_icc.csv`, `tables/s3_two_level_correlations.csv` | ICC ve iki düzeyli korelasyonlar |
| `tables/s4_ladder_metrics.csv`, `tables/s4_shuffled_target_check.csv` | Sızıntı merdiveni ve sıfır testi |
| `figures/*.png` | Beş grafik |
| `run_log.jsonl` | Tüm çalıştırmaların silinemez günlüğü |

Hiçbir çıktı oyuncu kimliği içermiyor; her çalıştırmanın sonunda otomatik olarak tarandı.

---

## Kaynaklar

- Midoglu, C. ve ark. (2024). *Scientific Data*, 11, 553. https://pmc.ncbi.nlm.nih.gov/articles/PMC11139986
- SoccerMon, Zenodo 10033832 (CC BY 4.0). https://zenodo.org/records/10033832
- Saw, A. E., Main, L. C. ve Gastin, P. B. (2015). *J Sports Sci Med*, 14(1), 137–146. https://pmc.ncbi.nlm.nih.gov/articles/PMC4306765
- Duignan, C. ve ark. (2020). *J Athl Train*, 55(9), 944–953. https://pmc.ncbi.nlm.nih.gov/articles/PMC7534939
- `varunrout/player-availability-analysis` (ICC karşılaştırması). https://github.com/varunrout/player-availability-analysis

---

## Ek not (11 ve 14 Aralık 2026): literatür taraması sonrası atıf düzeltmeleri

- **Sıfır yük bulgusunun önceliği.** Bölüm 3.2'deki bulgu, yani veri setinde seans olmayan günlere yük olarak 0 yazıldığı ve bu yüzden dinlenme ile kayıt girilmemiş antrenmanın ayırt edilemediği, bu projeden önce Liu ve Li (2026, *PLOS ONE* e0362663) tarafından ve `Clement0242/athlete-data-governance` deposunda belgelenmiştir. Bu projenin katkısı, sorunu hesaba katarak eksikliğin yük yoğunluğuyla değil kullanım kopukluklarıyla ilişkili olduğunu göstermesidir.
- **Ölçek yönü.** Liu ve Li (2026), veri seti makalesindeki PmSys ekran görüntüsüne dayanarak yorgunlukta yüksek puanın "daha dinç", Jarmann (2023) tezine dayanarak kas ağrısında 5'in "harika hissediyorum" olduğunu aktarır. Şekil 2 (14 Aralık 2026'da doğrudan incelendi) hazırlık, yorgunluk ve uyku kalitesi için yönü doğrular; ruh hali, kas ağrısı ve stres ekranları şekilde yer almaz. Jarmann (2023) tezinin Tablo 2.1'i (Wiik ve ark. 2019'a dayanarak) beş 1–5 maddenin tümü için ölçek uçlarını verir ve Liu ve Li'nin aktarımını doğrular. Bu, Bölüm 4.2'deki gözlemle (tüm maddelerin hazırlıkla pozitif ilişkili olması) tutarlıdır.
- **H3 bağlamı.** Aynı ekibin aynı verideki hazırlık tahmini çalışması (Kulakou ve ark. 2022) en iyi MSE'yi ≈ 1,19 olarak raporlar. Bu değer, veri seti makalesindeki ≈ 0,7'den farklıdır ve bu projedeki en iyi modelin 0,90–1,07 aralığına daha yakındır. Kurulumlar farklı olduğundan bu yalnızca bağlamdır.
- **Ek çalışma (14 Aralık 2026).** Atıf taramasında bulunan "Limited prediction of self-rated performance in elite female footballers" (2026) çalışması, ruh hali ve stres maddelerinde sınırlı dağılım gözlemlemiştir; bu, Bölüm 2'deki bulguyla (stres ve ruh hali en az değişen maddeler) yönce tutarlıdır. Çalışma farklı bir hedef ve örneklemle (maç öncesi kayıtlar) yürütüldüğünden sayısal olarak karşılaştırılmamıştır.
- Ayrıntılı karşılaştırma: `docs/literatur_ve_ozgunluk.md`.
