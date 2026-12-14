# Analiz Planı (ön kayıt)

**Proje:** "Yorgunum" ne ölçüyor? SoccerMon wellness öz-bildirimlerinin ölçüm kalitesi ve tahmin değerlendirmesindeki sızıntı
**Sürüm:** 1.0 (veriye bakılmadan önce yazıldı)
**Tarih:** 11 Aralık 2026
**Durum:** Veri henüz indirilmedi. Bu plan, gerçek veriye ait herhangi bir sonuç görülmeden önce sabitlendi. Bundan sonraki her değişiklik, aşağıdaki "Sapmalar" bölümüne tarih ve gerekçeyle eklenir; önceki metin silinmez.

---

## 1. Amaç ve özgünlük

SoccerMon (Midoglu ve ark. 2024, Scientific Data) iki Norveç elit kadın futbol takımından 2020–2021 sezonlarında toplanan öz-bildirim ve GPS verisini CC BY 4.0 ile yayımlar. Bu proje yalnızca **öz-bildirim (subjective) arşivini** kullanır.

Bu veri setiyle yapılmış bulduğumuz önceki çalışmalar ağırlıkla **sakatlık tahmini** veya **hazırlık (readiness) tahmini** yapar:

- Veri setinin kendi makalesi: tek değişkenli LSTM ile hazırlık tahmini, %80 eğitim / %20 test, MSE ≈ 0,7. Bölmenin kronolojik olup olmadığı makalede açıkça belirtilmiyor.
- `varunrout/player-availability-analysis` (GitHub): sakatlık başlangıcı için titiz bir sızıntı denetimi, oyuncu-içi/oyuncular-arası varyans payları (yorgunluk %28,2, hazırlık %33,5 oyuncular arası), görülmemiş oyuncu testleri.
- `zacfrappier/SoccerMon-Injury-Prediction` (GitHub): sakatlık tahmini, eksik veri ve imputasyon denetimleri.
- arXiv'de SoccerGuard, DeepHit tabanlı sakatlık çalışmaları ve imputasyon karşılaştırmaları.

**Bu projenin farkı:** Wellness anketini bir *tahmin girdisi* olarak değil, bir *ölçüm aracı* olarak denetlemek. Sorulan soru "Hangi model daha iyi?" değil, "Bu sayılar neyi ve ne kadar iyi ölçüyor, ve bu ölçümü tahmin ederken değerlendirme yöntemi sonucu ne kadar değiştiriyor?" Sakatlık ve hastalık verisi **hiç kullanılmaz** (Bölüm 7).

## 2. Veri

- **Kaynak:** Zenodo kaydı 10033832, dosya `subjective.zip` (705,8 kB), MD5 `a3e86aeca611f77c9331a535eae00bf7`. Lisans: CC BY 4.0.
- **Kullanılan dosyalar:**
  - `wellness/{fatigue, mood, readiness, sleep_duration, sleep_quality, soreness, stress}.csv`: tarih × oyuncu geniş tablolar.
  - `training-load/daily_load.csv`: tarih × oyuncu geniş tablo.
  - `training-load/session.json`: oyuncu anahtarlı seans listesi (`date, duration, rpe, srpe`). Yalnızca seans sayısı ve yük için.
- **Kullanılmayan dosyalar (bilinçli olarak):** `injury/`, `illness/`, `game-performance/`, tüm GPS (objective) arşivleri. Kod bu klasörleri okumaz; okuma girişimi testle engellenir.
- **Beklenen biçim** (iki bağımsız açık kaynak kod deposundan çıkarıldı, ilk gün doğrulanacak): ilk sütun tarih (`gg.aa.yyyy`), diğer sütunlar `TeamA-…`/`TeamB-…` oyuncu kimlikleri, boş hücre = yanıt yok.

## 3. İlk gün Go/No-Go kapısı (`scripts/day1_gonogo.py`)

Her madde "GEÇTİ / KALDI / BELİRSİZ" olarak raporlanır. Çıktıda oyuncu kimliği bulunmaz.

1. **Bütünlük:** İndirilen dosyanın MD5'i yukarıdakiyle aynı mı?
2. **Lisans:** Arşiv içinde ayrı bir README/LICENSE varsa CC BY 4.0 ile çelişiyor mu?
3. **Şema:** Beklenen dosyalar var mı, tarih sütunu ayrıştırılabiliyor mu, oyuncu sütunları `TeamA-`/`TeamB-` önekli mi, tüm wellness dosyalarında oyuncu kümesi ve tarih dizini aynı mı?
4. **Değer aralıkları:** Her maddenin gözlenen değerleri belgelenen ölçekte mi (yorgunluk, ruh hali, uyku kalitesi, kas ağrısı 1–5; hazırlık 1–10; stres 1–5 veya 1–10 — makale çelişkili; uyku süresi saat)? Ondalıklı değer var mı?
5. **Sayılar:** Oyuncu sayısı (makale: 50), wellness rapor sayısı (makale: 17.002) ile tutarlı mı?
6. **Ölçek yönü:** Her maddede yüksek değerin "iyi" mi "kötü" mü olduğu belgelenmiş mi? Belgelenmemişse bu **BELİRSİZ** olarak işaretlenir ve madde yönü verinin kendisinden *çıkarılmaz* (çıkarım döngüsel olur). Yön gerektiren yorumlar yönü belirsiz olarak raporlanır.

**Kriter:** 1, 3 ve 5 geçerse analiz başlar. 6 belirsiz kalırsa analiz sürer ama yön içeren cümleler yazılmaz.

## 4. Araştırma soruları ve analizler

### S1. Ölçüm kalitesi: bu yanıtlar ne kadar "bilgi" taşıyor?

Her oyuncu × madde için (yalnızca betimsel, çıkarımsal test yok):

| Metrik | Tanım |
|---|---|
| Kapsama | Oyuncunun kayıtlı olduğu dönemde (ilk–son yanıt arası) yanıt verdiği gün oranı |
| Mod payı | Yanıtların oyuncunun en sık verdiği değere eşit olma oranı |
| Kullanılan ölçek | Kullanılan farklı değer sayısı / ölçekteki değer sayısı |
| Oyuncu-içi SS | Oyuncunun o maddedeki standart sapması |
| "Düz çizgi" günü | 1–5 ölçekli tüm maddelerin aynı gün aynı değere sahip olması |
| Kopya gün | Tüm maddelerin bir önceki günle birebir aynı olması |
| En uzun seri | Aynı değerin art arda en uzun tekrarı (gün) |
| Bilgisiz oyuncu | Oyuncu-içi SS < 0,25 olan (neredeyse hep aynı yanıtı veren) oyuncu oranı |

Eşikler (0,25) önceden sabittir; duyarlılık analizi olarak 0,10 ve 0,50 da raporlanır.

### S2. Eksiklik rastgele mi?

Bir oyuncunun kayıtlı olduğu her gün için "wellness yanıtı var mı?" (0/1) değişkeni modellenir:

- **Model:** Lojistik regresyon, yanıt ~ önceki günün yükü (log1p) + aynı haftanın günü + takım + oyuncu sabit etkisi. Standart hatalar oyuncuya göre kümelenir.
- **Önceden belirtilen hipotez:** Önceki günün yükü yanıt olasılığıyla ilişkilidir (yön önceden belirtilmez). İlişki yoksa "bu kapsamda yükle ilişkili eksiklik bulunamadı" yazılır.
- **Dikkat:** "Seans kaydı yok" dinlenme demek değildir; yük sıfır ile yük bilinmiyor ayrı tutulur.

### S3. Oyuncu-içi ve oyuncular-arası ilişkiler

- Her madde için oyuncular arası varyans payı (ICC(1), tek yönlü rastgele etki modeli). Yorgunluk ve hazırlık için önceki çalışmanın değerleri (%28,2, %33,5) ile **karşılaştırma** olarak raporlanır, yeni bulgu olarak sunulmaz.
- Madde çiftleri arasındaki korelasyon iki düzeyde: (a) oyuncu ortalamaları arasında (oyuncular-arası), (b) oyuncu ortalamasından sapmalar arasında (oyuncu-içi). İki düzeyde işaretin veya büyüklüğün farklılaşması "ekolojik yanılgı" örneği olarak raporlanır.
- Karma etkili model: hazırlık ~ yorgunluk_sapma + yorgunluk_oyuncu_ort + (1 | oyuncu). Diğer maddeler için aynı yapı ikincil analiz.

### S4. Sızıntı merdiveni: hazırlığı tahmin etmek ne kadar zor?

- **Hedef:** Hazırlık(t), 1–10.
- **Girdiler:** Hazırlık(t−1 … t−7), diğer altı maddenin t−1 değerleri, yük(t−1). Eksik gecikmeler için gösterge değişkenleri; doldurma (imputation) yalnızca eğitim kümesinden öğrenilir.
- **Baz modeller (önce bunlar):** B0 eğitim genel ortalaması; B1 oyuncunun eğitim ortalaması; B2 son gözlenen değer (kalıcılık); B3 son 7 günün ortalaması.
- **Modeller:** M1 Ridge regresyon (havuzlanmış); M2 Histogram tabanlı gradyan artırma. Hiperparametreler yalnızca eğitim kümesi içindeki iç doğrulamayla seçilir.
- **Doğrulama şemaları (merdiven):**

| Basamak | Şema | Beklenen sızıntı |
|---|---|---|
| V1 | Satır düzeyinde rastgele %80/%20 | En yüksek (komşu günler eğitim ve testte) |
| V2 | V1 + ölçekleme ve doldurma tüm veriden öğrenilir | V1 + ön işleme sızıntısı |
| V3 | Kronolojik tek kesme (%80/%20), 7 günlük boşlukla | Zamansal sızıntı yok |
| V4 | Kayan başlangıçlı ileri zincirleme (aylık katlar), 7 günlük boşluk | Zamansal sızıntı yok, daha kararlı tahmin |
| V5 | Bir oyuncuyu dışarıda bırakma | Oyuncular arası genelleme |
| V6 | Bir takımı dışarıda bırakma (A→B, B→A) | Takımlar arası aktarım |

- **Metrikler:** MAE (birincil), RMSE, MSE (makaleyle karşılaştırma için), ve **kalıcılığa göre beceri** = 1 − MAE(model) / MAE(B2). Belirsizlik: oyuncu kümeli bootstrap (1.000 tekrar), %95 aralık.
- **Önceden belirtilen hipotezler:**
  - H1: V1'deki beceri, V3–V5'teki becerinin üzerindedir (sızıntı).
  - H2: V3–V5'te modellerin kalıcılık bazına göre becerisi küçüktür (aralık sıfırı kapsayabilir).
  - H3: Kalıcılık bazının MSE'si, makalede raporlanan ≈ 0,7 ile aynı büyüklük mertebesindedir. (Makalenin bölme yöntemi belirsiz olduğu için bu yalnızca bağlam olarak sunulur, makale hakkında bir hüküm olarak değil.)
- **Akıl sağlığı testi:** Her şemada hedef, oyuncu içinde karıştırıldığında beceri sıfıra yakın çıkmalıdır; çıkmıyorsa boru hattında sızıntı vardır ve analiz durur.

## 5. Dışlama kuralları

- S1 ve S3: en az 30 wellness yanıtı olan oyuncular. Duyarlılık: dışlama yok.
- S4: hedef gününde hazırlık yanıtı olmayan satırlar dışlanır (hedef bilinmiyor). Girdilerdeki eksiklik dışlama nedeni değildir.
- Hiçbir oyuncu, sonuçlara bakılarak dışlanmaz.

## 6. Raporlama

- Birincil sonuçlar Bölüm 4'teki tablolardır. Ek analizler "keşifsel" olarak etiketlenir.
- Her sayı, onu üreten komut ve verinin MD5'i ile birlikte kayıt altına alınır (`results/run_log.jsonl`).
- "Hipotez desteklenmedi" ve "fark bulunamadı" geçerli ve raporlanacak sonuçlardır.

## 7. Etik ve gizlilik (hukuki tavsiye değildir)

- Veri, oyuncuların açık yayına yazılı onayı ve Norveç Veri Koruma Kurumu onayıyla anonimleştirilerek yayımlanmıştır. Bu proje yine de iki küçük takımla çalıştığı için yeniden kimliklendirme riskini ciddiye alır.
- **Sakatlık, hastalık ve maç performansı verisi okunmaz.** Wellness maddeleri (ruh hali, stres, uyku) sağlıkla ilişkili sayılabileceğinden yalnızca toplulaştırılmış biçimde raporlanır.
- **Yayımlanan hiçbir çıktıda oyuncu kimliği, oyuncu bazında tarihli seri veya tekil satır bulunmaz.** Oyuncu düzeyindeki dağılımlar yalnızca kimliksiz, sıralanmış biçimde gösterilir. Bu kural otomatik testle denetlenir.
- Ham veri ve türetilmiş veri repoya konmaz; indirme betiği ve atıf verilir.
- Hiçbir analiz, bir oyuncunun veya takımın kim olduğunu tahmin etmeye yönelik değildir.

## 8. Sapmalar

### D1 — Akıl sağlığı testinin tasarımı değişti (11 Aralık 2026, gerçek veri görülmeden önce)

- **Planlanan:** Hedef oyuncu içinde karıştırılır; beceri sıfıra yakın çıkmalı.
- **Sorun:** Sentetik veride bu test, sızıntı imkânı olmayan şemalarda bile (V5 oyuncu dışarıda, V6 takım dışarıda) ridge için 7 günlük ortalamaya (B3) göre yaklaşık %10 beceri verdi. Kök neden: oyuncu içinde karıştırılan hedef hâlâ oyuncunun ortalama düzeyini taşıyor ve bu düzey gerçek gecikmelerden ve diğer maddelerden meşru biçimde öğrenilebiliyor. Ridge bu düzeyi 7 günlük ortalamadan daha iyi kestiriyor. Yani test sızıntıyı değil meşru öğrenmeyi ölçüyordu; geçerli bir sıfır testi değildi.
- **Yeni tasarım:** Hedef **tüm satırlar arasında** karıştırılır ve ridge, eğitim genel ortalamasıyla (B0) kıyaslanır. Bu durumda girdilerle hedef arasında hiçbir meşru bağ kalmaz; beceri ≥ 0,02 sızıntı sayılır. Testin gücünü göstermek için V1'de **pozitif kontrol** eklendi: test etiketlerini içeren oyuncu ortalaması özelliği (kasıtlı sızıntı) ile yalnızca eğitimden hesaplanan sürüm kıyaslanır; sızıntılı kol önde çıkmalıdır.
- **Sınırlılık:** Küresel karıştırma, test etiketlerinin özelliklere girmesi türündeki sızıntıları yakalar; komşu günlerin otokorelasyonundan gelen "zamansal" iyimserliği yakalamaz. O tür iyimserlik zaten merdivenin kendisinde (V1 ile V3–V5 farkı) ölçülüyor.
- **Bu değişiklik sentetik veri üzerinde, gerçek veriye ait hiçbir sonuç görülmeden yapıldı.**

### D2 — Bilgi notu: ölçek yönü kısmen belgelendi (11 Aralık 2026, gerçek veri görülmeden önce)

- Plan değişmedi; Go/No-Go madde 6 için yeni bir kaynak bulundu.
- SoccerMon verisi PmSys uygulamasıyla toplandı. Aynı uygulamanın kardeş veri seti PMData'nın makalesi (Thambawita ve ark. 2020, ACM MMSys'20, Bölüm 3.2) **hazırlık** için yönü belgeliyor: 0 "hiç hazır değil", 10 "daha iyi hissedemem, her şeye hazırım". SoccerMon makalesi aynı maddeyi 1–10 olarak veriyor; alt sınırın 0 mı 1 mi olduğu Go/No-Go madde 4'te gözlenen aralıkla kontrol edilecek.
- 1–5 ölçekli maddeler (yorgunluk, ruh hali, uyku kalitesi, kas ağrısı, stres) için aynı makale yalnızca "3 normal, 1–2 normalin altı, 4–5 normalin üstü" diyor; yön **belirsiz kalıyor**. Bu maddeler için "yüksek = iyi" türü cümle yazılmaz; yazarlara soru sorulabilir.

### D3 — Dış değerlendirme sonrası eklemeler (11 Aralık 2026, gerçek veri görülmeden önce)

Proje tanımı 4 ayrı değerlendirici perspektifiyle incelendi. Kabul edilen, reddedilen ve zaten uygulanmış olanlar:

**Kabul edildi ve uygulandı**
1. **S1 eşiğinin kapsamı:** Oyuncu-içi SS < 0,25 eşiği (ve duyarlılık eşikleri) yalnızca 1–5 ölçekli maddelere uygulanır. Hazırlık (1–10), uyku süresi (saat) ve ölçeği belirsiz stres bu eşikle değerlendirilmez. (Kodda eşik tüm maddelere uygulanıyordu; düzeltildi.) 94 gün "3", 6 gün "4" veren bir oyuncunun SS'si 0,239'dur, yani eşik tek başına kırılgandır.
2. **S1 ek metrikleri:** Ölçekten bağımsız **normalize Shannon entropisi** (0 = hep aynı yanıt, 1 = ölçeğin tüm değerleri eşit sıklıkta) eklendi. Duyarlılık eşiklerine **0,35** eklendi (0,10 / 0,25 / 0,35 / 0,50).
3. **S2 duyarlılık modeli:** Ana model **oyuncu sabit etkili lojistik regresyon olarak kalır** (ön kayıtlı; sorulan soru oyuncu-içi ilişki, sabit etkiler oyuncular arası karışıklığı tamamen ayıklar; oyuncu başına gün sayısı yüzlerle ifade edildiğinden "incidental parameters" yanlılığı ihmal edilebilir düzeydedir). Buna ek olarak **rastgele kesişimli lojistik model (GLMM)**, oyuncunun ortalama yükünü ayrı bir terim olarak içerecek şekilde (Mundlak) duyarlılık analizi olarak raporlanır. Bu model her gün dolduran oyuncuları da örneklemde tutar. Sentetik veride iki model aynı etkiyi buluyor (−0,353 ve −0,352; yerleştirilen −0,35).
4. **V4 netleştirmesi:** V4'te eğitim penceresi **genişleyen (expanding)** tiptedir: her aylık test katı için, o aydan 7 gün öncesine kadarki tüm veri eğitimde kullanılır.

**Zaten uygulanmıştı**
- S2 modelinde **haftanın günü** sabit etkisi baştan beri var (izin günü etkisini ayırmak için).
- "Yük kaydı yok" ile "yük sıfır" ayrımı baştan beri var.
- Oyuncu düzeyindeki grafikler kimliksiz, sıralı ve tarih/takım etiketsiz; uç değerler işaretlenmiyor.

**Sınırlılık olarak eklendi (kapsam değişmedi)**
- **Maç günü (MD) döngüsü:** Maç günü bilgisi maç performansı klasöründe ve bu klasör kapsam dışında. Haftanın günü sabit etkisi bu döngünün bir kısmını yakalar; kalan kısmı sınırlılık olarak raporlanır.
- **"Gelecekteki görülmemiş oyuncu" (zaman + oyuncu birlikte):** V1–V6'ya eklenmedi; tartışma bölümünde not edilecek.

**Reddedildi**
- **1–5 maddelerin yönünü veriden çıkarmak** (ör. hazırlıkla korelasyonun işaretinden): Bu, Go/No-Go madde 6'daki ilkeye aykırıdır. Yön bu yolla çıkarılırsa S3'teki maddeler arası korelasyonların işareti hakkındaki her yorum döngüsel olur. Yön yalnızca belgeden veya yazarlardan öğrenilir. Bu korelasyonlar betimsel olarak raporlanabilir, ama yön çıkarımı için kullanılmaz.

### D4 — Stres ölçeği Go/No-Go sonucuyla belirlendi (11 Aralık 2026, Go/No-Go'dan sonra, analizlerden önce)

- Go/No-Go madde 4: gerçek veride stres değerleri 1–5 aralığında (n = 16.997, ölçek dışı veya ondalıklı değer yok). Makaledeki 1–10 ifadesi veride karşılık bulmuyor.
- Bu nedenle stres 1–5 maddeler arasına alındı: S1'deki SS eşikleri, entropi ve "düz çizgi" / "kopya gün" kontrolleri artık beş maddeyle (yorgunluk, ruh hali, uyku kalitesi, kas ağrısı, stres) yapılır. Plan Bölüm 4 S1 zaten "1–5 ölçekli tüm maddeler" diyordu; bu değişiklik planı daraltmıyor, belirsizliği çözüyor.
- Go/No-Go sonucu: 1 (MD5), 3 (şema), 5 (50 oyuncu; 17.008 rapor günü, makalede 17.002) geçti → **GO**. Ölçek yönü (madde 6) hazırlık dışında belirsiz.
- Bu değişiklik yapılırken S1–S4'ün hiçbir sonucu görülmemişti.

### D5 — S2 sonrası keşifsel analiz (11 Aralık 2026, S1–S4 sonuçları görüldükten SONRA)

Bu bölümdeki her şey **keşifseldir, ön kayıtlı değildir** ve sonuçlar görüldükten sonra yapılmıştır.

- **Neden:** Ön kayıtlı S2 modeli, önceki günün yükü arttıkça anket doldurma olasılığının arttığını gösterdi (katsayı +0,25). Yanıt oranları grafiği bu ilişkinin yük yoğunluğundan değil, "sıfır yük" günlerinden geldiğini düşündürdü. Sıfır yüklü günlerin oranı (%43,6) elit futbol için dinlenme olarak yüksek göründü.
- **Bulgu 1 (veri yapısı):** `daily_load` dosyasında yük, seans kaydı olmayan her günde 0 olarak doldurulmuş: 10.909 sıfır yüklü günün 10.903'ünde hiç seans kaydı yok; pozitif yüklü günlerin hepsinde kayıt var. Yani bu veri setinde **"dinlenme" ile "o gün uygulamaya kayıt girilmemesi" ayırt edilemiyor.** Plandaki "yük sıfır ile yük bilinmiyor ayrı tutulur" ilkesi bu veride uygulanamadı; `load_prev_known` değişkeni bu ayrımı yapamıyor. Bu, ön kayıtlı S2 modelinin yorumunu sınırlar.
- **Bulgu 2:** Yalnızca antrenman günlerinden sonraki günlerde, yükün yoğunluğu ile anket doldurma arasında ilişki bulunmadı (katsayı −0,025, %95 GA −0,109 ile 0,059; 49 oyuncu, 14.018 gün).
- **Bulgu 3:** Bugünkü yanıt oranı, önceki gün anket doldurulup doldurulmamasına göre ayrıldığında: önceki gün anket var ve yük kaydı var %88; anket var, yük kaydı yok %81; anket yok, yük kaydı var %62; anket yok, yük kaydı yok %21. Eksiklik büyük ölçüde **uygulama kullanımındaki kopuklukların sürmesinden** geliyor.
- **Ek grafik ve tablo:** `s2_exploratory_engagement.png/.csv`, `s2_exploratory.json`, `s2_exploratory_zero_load.json`. S2 grafiğindeki "0 (dinlenme)" etiketi "0 (kayıt yok)" olarak düzeltildi.

### D6 — Bilgi notu: ölçek yönü ve önceki çalışmalar (11 Aralık 2026, sonuçlardan sonra)

- Plan değişmedi. Literatür taramasında Liu ve Li (2026, *PLOS ONE* e0362663) bulundu. Bu çalışma, veri seti makalesindeki PmSys ekran görüntüsüne dayanarak **yorgunlukta yüksek puan = daha dinç**, Jarmann (2023) tezine dayanarak **kas ağrısında 1 = "çok ağrılı", 5 = "harika hissediyorum"** olduğunu aktarıyor. Bu iki madde için yön artık ikincil kaynaklarla belgeli sayılır (doğrudan doğrulanmadı). Ruh hali, uyku kalitesi ve stres için yön hâlâ belirsiz.
- Aynı çalışma, sıfır yükün "seans yok" anlamına geldiğini (D5'teki Bulgu 1) bizden önce belgelemiştir; `sonuclar.md` buna göre atıf notu aldı.

### D7 — S5 ön kaydı: anket kalitesi tahmin başarısını etkiliyor mu? (14 Aralık 2026, S5 gerçek veride çalıştırılmadan önce)

**Durum:** Yazıldı ve kod sentetik veride sınandı. **Gerçek veride henüz çalıştırılmadı**; proje sahibinin onayından sonra çalıştırılacak. Bu metin onaydan sonra değiştirilirse değişiklik ayrı bir sapma olarak eklenir.

**Gerekçe:** S1, oyuncuların yanıt değişkenliğinin çok farklı olduğunu gösterdi; S4, hazırlık tahmininde modellerin basit bazları ancak az farkla geçtiğini. Hep benzer puan veren oyuncularda "dünkü değer" zaten doğruya yakın olduğu için hata küçük görünür, ama bu modelin bir şey öğrendiğini göstermez. Havuzlanmış S4 sonuçları bu iki etkiyi karıştırıyor olabilir.

**Gruplama:**
- Oyuncular, S1'deki kapsama kuralını sağlayanlar arasından (en az 30 rapor), beş 1–5 maddedeki (yorgunluk, ruh hali, uyku kalitesi, kas ağrısı, stres) **normalize entropilerinin ortalamasına** göre sıralanır ve eşit büyüklükte üç gruba ayrılır: düşük, orta, yüksek değişkenlik. Eşitlik durumunda sıralama oyuncu kodunun alfabetik sırasıyla bozulur.
- Gruplama hedef değişkeni (hazırlık) kullanmaz; model girdisi değildir, yalnızca sonuçları ayırmak için kullanılır.

**Analiz:**
- S4'teki tahminler (aynı modeller, aynı katlar) yeniden üretilir; **V4 (ileri zincirleme)** ve **V5 (oyuncu dışarıda)** şemaları için test satırları gruplara ayrılır.
- Her grup × şema için: oyuncu ve satır sayısı; dünkü değer (B2), 7 günlük ortalama (B3), ridge (M1) ve gradyan artırma (M2) için MAE; M1 ve M2'nin B2'ye ve B3'e göre becerisi; grup içinde oyuncu kümeli bootstrap ile %95 güven aralığı (1.000 tekrar).
- **Birincil karşılaştırma:** M2'nin B3'e göre becerisi, düşük ve yüksek değişkenlik grupları arasında; fark için grup içi bootstrap farklarından %95 aralık.

**Önceden belirtilen beklentiler:**
- E1: B2'nin (dünkü değer) MAE'si düşük değişkenlik grubunda yüksek değişkenlik grubundan küçüktür.
- E2: M2'nin B3'e göre becerisi düşük değişkenlik grubunda yüksek değişkenlik grubundan küçüktür.
- Beklentiler tutmazsa, aralık sıfırı kapsıyorsa veya ters yönde çıkarsa olduğu gibi raporlanır.

**Sınırlılık:** Grup başına yaklaşık 16 oyuncu olduğundan güven aralıkları geniş olacaktır; sonuçlar keşif değil, ön kayıtlı ama düşük güçlü bir karşılaştırmadır.

### D8 — Bilgi notu: ölçek yönü için birincil kaynak doğrulaması (14 Aralık 2026, sonuçlardan sonra)

- Plan, kod ve sonuçlar değişmedi. Veri seti makalesinin yayıncı sayfasındaki Şekil 2 (PmSys ekran görüntüleri) ve Tablo 1 doğrudan incelendi.
- **Yön, birincil kaynaktan belgelendi:** hazırlık (1 = "hiç hazır değil" … 10 = "sabırsızlanıyorum"), yorgunluk (1 = "çok yorgun" … 5 = "çok dinç"), uyku kalitesi (1 = "uykusuzluk" … 5 = "mükemmel uyku"). D6'daki yorgunluk için "ikincil kaynak" ifadesi bu doğrulamayla birincil kaynağa taşınmıştır.
- **Hâlâ belgesiz:** ruh hali ve stres için şekilde ekran yoktur; kas ağrısı için yalnızca ikincil aktarım (Jarmann 2023, Liu ve Li 2026 üzerinden) vardır. Bu üç madde için yön içeren cümle yazılmaz (Go/No-Go madde 6 ilkesi geçerlidir).
- **Stres ölçeği:** Tablo 1'de stres 1–10, ana metinde kalan maddeler 1–5 olarak geçer; bu çelişki D4'teki gözlemle (veride 1–5) birlikte okunmalıdır.
- Bu not yalnızca belgeleme içindir; hiçbir analiz kararını değiştirmez.

### D9 — Bilgi notu: ölçek yönü, ikincil kaynakla tamamlandı (14 Aralık 2026, sonuçlardan sonra)

- Plan, kod ve sonuçlar değişmedi. Jarmann (2023) tezinin tam metni incelendi. Tablo 2.1 (Wiik ve ark. 2019'a dayanarak) beş 1–5 maddenin ölçek uçlarını verir: yorgunluk 1 = "çok yorgun", 5 = "çok dinç"; kas ağrısı 1 = "çok ağrılı", 5 = "harika hissediyorum"; uyku kalitesi 1 = "uykusuzluk", 5 = "çok dinlendirici uyku"; ruh hali 1 = "çok kötü ruh hali", 5 = "çok iyi ruh hali"; stres 1 = "çok stresli", 5 = "çok rahat".
- Bu, D8'deki "hâlâ belgesiz" listesini daraltır: ruh hali, kas ağrısı ve stres için yön artık ikincil bir kaynaktan bilinir (birincil kaynakta bu üç madde için ekran yoktur). **Stres maddesinde yüksek puan daha az stres anlamına gelir.**
- Yön gerektiren yorumlarda bu madde ikincil kaynak olarak anılmalıdır. Tüm 1–5 maddelerin hazırlıkla pozitif ilişkili olması bu yönlerle tutarlıdır; yön, plan gereği, bu korelasyonlardan çıkarılmamıştır.
- Bu not yalnızca belgeleme içindir; hiçbir analiz kararını değiştirmez.
