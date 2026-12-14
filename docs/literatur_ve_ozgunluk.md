# SoccerMon Üzerine Yapılmış Çalışmalar ve Bu Projenin Farkı

**Tarih:** 11 Aralık 2026
**Kapsam:** Veri setinin kendi makalesi, SoccerMon'u kullanan hakemli makaleler, ön baskılar (arXiv), tezler ve açık GitHub projeleri. Her çalışma mümkün olduğunca kendi sayfasından okundu; okunamayanlar belirtildi.

---

## 1. Kısa cevap

**Veri setinin kendi makalesinden farkımız:** Makale bir *veri yayını*. Veriyi tanıtıyor, rapor sayılarını ve maddeler arası korelasyon matrisini veriyor, eksik verinin "kayda değer" olduğunu söylüyor ve tek bir örnek deney yapıyor: LSTM ile hazırlık tahmini, %80/%20 bölme, MSE ≈ 0,7. Bölmenin nasıl yapıldığı belirtilmiyor. Bizim çalışmamız ise anketin **ölçüm kalitesini**, **eksikliğin nedenini**, ilişkilerin **iki düzeyde** nasıl değiştiğini ve tahmin sonucunun **doğrulama yöntemine** ne kadar bağlı olduğunu ölçüyor. Makalenin hiçbiri yapmadığı analizler bunlar.

**Diğer çalışmalardan farkımız:** SoccerMon üzerinde bulduğumuz 20'ye yakın çalışmanın neredeyse hepsi wellness puanlarını sakatlık veya hazırlık tahmininde **girdi** olarak kullanıyor. Puanların kendisinin ne kadar bilgi taşıdığını (yanıt stilleri, maddeye göre değişkenlik) ölçen bir çalışma bulamadık. Ancak bazı parçalarımız başkaları tarafından da yapılmış; aşağıda dürüstçe ayırıyoruz.

---

## 2. Veri setinin kendi makalesi

**Midoglu ve ark. (2024), *Scientific Data* 11, 553**

| Ne yapıyor | Ne yapmıyor |
|---|---|
| 2 takım, 2 sezon, 33.849 öz-bildirim ve 10.075 GPS raporunu tanıtıyor | Maddelerin ölçüm kalitesini değerlendirmiyor |
| 17.002 wellness raporu (11.026 Takım A, 5.976 Takım B); eksik verinin kayda değer olduğunu belirtiyor | Eksikliğin neyle ilişkili olduğunu incelemiyor |
| Maddeler arası korelasyon matrisi (tek düzeyde, oyuncu-içi/arası ayrımı yok) | Oyuncu-içi ve oyuncular-arası ilişkiyi ayırmıyor |
| Örnek deney: LSTMPlus, önceki 7 gün → ertesi gün hazırlık, tüm takımla eğitim, %80/%20, MSE ≈ 0,7 | Bölmenin kronolojik mi rastgele mi olduğunu, baz model kullanılıp kullanılmadığını belirtmiyor |
| Ölçeklerin "metin açıklamaları" olduğunu söylüyor, PmSys ekranının görüntüsünü veriyor | Ölçeklerin yönünü metinde açıkça yazmıyor; Tablo 1'de stres 1–10, metinde 1–5 |

---

## 3. SoccerMon'u kullanan diğer çalışmalar

### 3.1 Simula/SimulaMet grubunun kendi çalışmaları (veriyi toplayan ekip)

| Çalışma | Ne yapıyor | Not |
|---|---|---|
| Wiik ve ark. (OsloMet, konferans) | PmSys verisinden LSTM ile hazırlıkta "zirve" günlerini tahmin | SoccerMon öncesi PmSys verisi |
| Ragab (2022), OsloMet yüksek lisans tezi | LSTM ile hazırlık tahmini; tek değişkenli, çok adımlı çerçeve | SoccerMon makalesindeki deneyin kaynağı |
| Kulakou, Ragab, Midoglu ve ark. (2022), *Engineering Proceedings* 18(1):37 | 13 zaman serisi modeliyle hazırlık tahmini. Tek değişkenli model çok değişkenliden iyi. En iyi MSE ≈ 1,19. Takımla eğitim genelde bireysel eğitimden iyi | Bölme yöntemi belirtilmemiş; naif baz model yok |
| Hoel (2023), UiO yüksek lisans tezi | GPS verisinden özellik çıkarma ve görselleştirme | GPS odaklı |
| Jarmann (2023), UiO yüksek lisans tezi | Sağkalım analiziyle sakatlık risk faktörleri | Kas ağrısı ölçeğinin uçlarını belgeliyor (1 = "çok ağrılı", 5 = "harika hissediyorum"; Liu ve Li 2026'nın aktarımıyla) |

### 3.2 Sakatlık tahmini

| Çalışma | Ne yapıyor | Doğrulama |
|---|---|---|
| **SoccerGuard** (arXiv 2411.08901, 2024) | Wellness, yük ve maç istatistikleriyle kadın futbolunda sakatlık tahmini çerçevesi; 37 oyuncu | — |
| **Catterall, Midoglu, Lynch** (arXiv 2601.19479, 2026) | DeepHit sağkalım modeliyle "sakatlığa kalan süre" tahmini; üç farklı eksik veri doldurma stratejisi | Kronolojik ve **oyuncu dışarıda** (LOPO) |
| **Chatzidimitriou ve Tserpes** (arXiv 2609.03790, 2026) | Dakika düzeyindeki izleme verisini seans düzeyindeki sakatlık etiketleriyle eşleştirme yöntemi; Takım A 2020, 27 sporcu | Sporcu bazında ayrık doğrulama, kümeli bootstrap |
| **Liu ve Li** (*PLOS ONE* 21(11): e0362663, Kasım 2026) | Oyuncu-içi yük sapmaları ve yük × wellness etkileşimlerinin alt ekstremite ağrısıyla ilişkisi. **OSF'de ön kayıtlı.** Firth lojistik, karma model, oyuncu kümeli bootstrap | — |

**Liu ve Li (2026) bizim için en önemli çalışma**, çünkü üç noktada örtüşüyor:
1. **Sıfır yük sorunu:** Veri setinde seans olmayan günlerde yükün 0 yazıldığını, bu yüzden dinlenme ile kayıt girilmemiş antrenmanın ayırt edilemediğini **bizden önce belgelemişler.** Ön kayıtlarındaki bir duyarlılık analizini bu yüzden yapamamışlar.
2. **Ölçek yönü:** Veri seti makalesindeki PmSys ekran görüntüsüne dayanarak yorgunlukta yüksek puanın "daha dinç" demek olduğunu, Jarmann (2023) tezine dayanarak da kas ağrısında 5'in "harika hissediyorum" demek olduğunu yazıyorlar.
3. **Oyuncu-içi yaklaşım:** Yük ve wellness'ı oyuncu-içi z-skorlarına çeviriyorlar. Ancak oyuncular-arası katsayıyı ayrıca tahmin etmiyorlar ve wellness maddelerinin ölçüm kalitesine (değişkenlik, tekrar eden yanıtlar, ICC) bakmıyorlar. Eksik veriyi tam vaka analizi ve ağırlıklandırmayla ele alıyorlar ama eksikliğin yükle ilişkisini test etmiyorlar.

### 3.3 Hazırlık tahmini

| Çalışma | Ne yapıyor | Doğrulama | Baz model |
|---|---|---|---|
| **Long, Li, Zhang** (*PLOS ONE* 21(9): e0358036, Eylül 2026) | Ertesi gün hazırlık *düşüşünü* (oyuncuya özgü 0,5 SS) sınıflandırma; yük ve wellness eklemenin sadece hazırlığa göre katkısı (AUC 0,70 → 0,76); kalibrasyon | 2020'de eğit, 2021'de test et; ayrıca sporcu gruplu ve takım dışarıda | Yalnızca "bugünkü hazırlık" modeli; dünkü değer veya oyuncu ortalaması yok |
| Baimet, yüksek lisans tezi (GitHub, R) | Ertesi gün hazırlık sınıflandırması, SHAP, hazırlık ile maç performansı ilişkisi, CLARA kümeleme | Kronolojik | — |

**Long ve ark. (2026) bizim S4'e en yakın çalışma.** Fark şurada: onlar *doğru* doğrulamayı (zamansal, sporcu gruplu, takım dışarıda) kullanıp bir modelin katkısını ölçüyor. Biz *doğrulama seçiminin kendisinin* sonucu ne kadar değiştirdiğini ölçüyoruz: rastgele bölmeyi doğru şemalarla yan yana koyup dünkü değer ve 7 günlük ortalama gibi naif bazlarla kıyaslıyoruz. Makale rastgele bölmeyle bir karşılaştırma raporlamıyor; eksikliğin mekanizmasının belirlenemediğini, ölçüm kalitesi veya oyuncu-içi/arası ayrıştırma yapılmadığını kendisi söylüyor.

### 3.4 Yöntem çalışmaları (SoccerMon'u örnek veri olarak kullanan)

| Çalışma | Ne yapıyor |
|---|---|
| **Lee** (arXiv 2608.06290, 2026) | "Latent Memory Table": sporcunun geçmişini özetleyen bir temsil öğrenme yöntemi; SoccerMon vaka çalışması |
| **Sahdra, Yacef, Lee, Kay** (arXiv 2610.41226, 2026) | Uzun dönemli sporcu öz-izleme verisinde 6 eksik veri doldurma yönteminin kıyaslaması; SoccerMon ekteki veri setlerinden biri (günlük düzeye indirgendiğinde %51 eksik) |

### 3.5 Açık kaynak GitHub projeleri

| Depo | Ne yapıyor | Bizimle örtüşme |
|---|---|---|
| `varunrout/player-availability-analysis` | Sakatlık riski; ön kayıt, sızıntı denetimi, görülmemiş oyuncu testi; ICC (yorgunluk %28,2, hazırlık %33,5) | ICC (bizim değerlerimiz aynı çıktı) |
| `zacfrappier/SoccerMon-Injury-Prediction` | Sakatlık tahmini, eksik veri ve takvim denetimleri | Eksik veri betimlemesi |
| **`Clement0242/athlete-data-governance`** | dbt + DuckDB ile "yönetişimli" veri ambarı; 108 kalite kuralı. Bulguları: kalp hızının 82 bpm'de takılı kaldığı kayıtlar, sağlayıcının günlük yükünün seans raporlarıyla uyuşmaması (3 oyuncu, 110 gün), oyuncuların iki kez farklı kodlarla anonimleştirilmesi, **"seans yok" ile "rapor yok"un ikisinin de 0 yazılması** | Sıfır yük sorunu; veri kalitesi denetimi yaklaşımı (ama wellness yanıt stillerine bakmıyor) |
| `longhj-sd/soccer-readiness-decline-monitoring` | Long ve ark. (2026) makalesinin kodu | S4'e yakın |
| `Baimet/msc-athlete-monitoring-dissertation` | Yüksek lisans tezi kodu (R) | Hazırlık tahmini |
| `prithvi-kaizen/Athlete-Load` | Açıklanabilir sakatlık riski paneli, kronolojik %70/15/15 | — |
| `Svetlana2006/Athlete-Injury-Prediction` | Sakatlık prototipi, Transformer ve AutoGluon denemeleri | — |
| `vaggoulas149/minute-level-injury-risk-monitoring` | Chatzidimitriou ve Tserpes (2026) kodu | — |
| `Julie-Landrevie/vestiaire-metrics` | Kadınlara özgü hız eşikleriyle GPS analizi; "seans bildirilmemiş" oyuncuyu "yük düşük" değil "dinlenme mi, unutma mı?" diye işaretliyor | Sıfır yük sorununun farkında |

---

## 4. Bizim çalışmamızda gerçekten yeni olan ve olmayan

### 4.1 Başkalarının da yaptığı (bizim katkımız değil)

| Konu | Kim yaptı |
|---|---|
| Sıfır yükün "seans yok" ile aynı olduğu, dinlenmenin ayırt edilemediği | Liu ve Li (2026); Clement0242; vestiaire-metrics |
| Oyuncu-içi standardizasyon fikri | Liu ve Li (2026); Athlete-Load (28 günlük z-skorlar) |
| Zamansal ve sporcu gruplu doğrulama | Long ve ark. (2026); Catterall ve ark. (2026); varunrout |
| Yorgunluk ve hazırlık için ICC | varunrout (biz bağımsız olarak aynı değerleri bulduk) |
| SoccerMon'da ön kayıtlı analiz | Liu ve Li (2026, OSF); varunrout |
| Yorgunluk ve kas ağrısının ölçek yönü | Liu ve Li (2026), veri seti makalesi ve Jarmann (2023) tezine dayanarak |

### 4.2 Bulabildiğimiz kadarıyla yeni olan

| Katkı | Neden yeni |
|---|---|
| **Madde ve oyuncu düzeyinde ölçüm kalitesi:** oyuncu-içi SS, normalize entropi, en sık yanıt payı, düz çizgi günleri, kopya günler, aynı değerin en uzun serisi | Hiçbir SoccerMon çalışması wellness yanıtlarının bilgi değerini ölçmüyor. Liu ve Li (2026) ve Long ve ark. (2026) bunu açıkça yapmadıklarını raporluyor. Bulgu: stres maddesinde oyuncuların %31'i neredeyse sabit yanıt veriyor, yorgunlukta %4 |
| **Eksikliğin mekanizmasına dair test:** yük yoğunluğu ile ertesi gün yanıt verme arasında ilişki yok; eksiklik, uygulama kullanımındaki kopuklukların sürmesiyle açıklanıyor (%88'e karşı %21) | Long ve ark. (2026) mekanizmanın belirlenemediğini, Liu ve Li (2026) bunu test etmediklerini söylüyor. Sıfır yük sorununun *kendisi* bilinen bir şey; bizim katkımız bu sorunu hesaba katarak eksikliğin neye bağlı olduğunu göstermek |
| **21 madde çiftinin iki düzeyli korelasyonu:** oyuncular arası ilişkiler oyuncu-içi ilişkilerden çok güçlü (ör. 0,86'ya karşı 0,33); yanıt stili ve ekolojik yanılgı | Veri seti makalesi tek düzeyde korelasyon matrisi veriyor; diğerleri iki düzeyi ayırmıyor |
| **Doğrulama merdiveni:** aynı modelin rastgele, kronolojik, ileri zincirleme, oyuncu dışarıda ve takım dışarıda doğrulamayla yan yana değerlendirilmesi; dünkü değer ve 7 günlük ortalama bazları | Doğru doğrulamayı kullanan çalışmalar var, ama hiçbiri rastgele bölmeyle *karşılaştırma* ve naif bazlarla kıyas yapmıyor. Bulgu: ridge regresyon 7 günlük ortalamadan iyi değil |
| **Pozitif kontrol:** kasıtlı bir sızıntının rastgele bölmede görünmeyip oyuncu dışarıda bırakılınca 2,6 kat şişirme yaratması | Literatürde bu veriyle böyle bir gösterim bulamadık |
| **AI kodlama ajanıyla ön kayıtlı çalışma süreci** (AGENTS.md, insana ait testler, silinemez günlük) | Bilimsel değil, yöntemsel/eğitsel bir katkı |

### 4.3 Projenin konumlandırılması (güncel ve dürüst cümle)

> "SoccerMon üzerinde yapılmış çalışmalar wellness puanlarını tahmin girdisi olarak kullanıyor. Bu proje, aynı puanların ölçüm kalitesini, eksikliğin nedenini ve iki düzeydeki ilişkilerini ilk kez sayısal olarak denetliyor (bulabildiğimiz kadarıyla) ve hazırlık tahmininde doğrulama seçiminin sonucu ne kadar değiştirdiğini naif bazlarla gösteriyor. Veri setinin sıfır yük sorunu Liu ve Li (2026) tarafından daha önce belgelenmiştir; biz bu sorunu hesaba katarak eksikliğin mekanizmasını inceliyoruz."

---

## 5. Kendi belgelerimizde yapılması gereken düzeltmeler

1. **`sonuclar.md` Bölüm 3.2:** Sıfır yük bulgusu bizim keşfimiz gibi sunuluyor. Liu ve Li (2026) ve Clement0242'ye atıf eklenmeli. **(Yapıldı, ek not olarak.)**
2. **Ölçek yönü:** Yorgunluk ve kas ağrısı için yön, ikincil kaynaklarla belgeli (yüksek = daha iyi). Ruh hali, uyku kalitesi ve stres için hâlâ belge yok. Yazarlara gidecek e-posta yine anlamlı ama artık daha dar. **(Plana D6 notu eklendi.)**
3. **`prior_work.md`:** Yeni bulunan çalışmalar eklendi; daha önce ajandan aktarılıp doğrulanmamış arXiv çalışmaları artık kendi sayfalarından doğrulandı. **(Yapıldı.)**
4. **Bağlam notu (H3):** Kulakou ve ark. (2022) aynı ekibin aynı verideki hazırlık tahmininde en iyi MSE'yi ≈ 1,19 olarak raporluyor; veri seti makalesindeki ≈ 0,7 ile tutarsız görünüyor. Bizim en iyi modelimiz 0,90–1,07. Kurulumlar farklı olduğundan karşılaştırma yalnızca bağlam.

---

## 6. Okunamayan veya doğrulanamayan kaynaklar

- *Scientific Data* makale sayfası (nature.com) bu ortamdan açılamadı; aynı makalenin PMC sürümü okundu. Makaledeki PmSys ekran görüntüsü (Şekil 2) bir resim olduğu için içeriği doğrudan okunamadı; yorgunluk yönü Liu ve Li (2026)'nın aktarımına dayanıyor.
- Jarmann (2023) tezi doğrudan okunmadı; kas ağrısı uçları Liu ve Li (2026)'nın aktarımına dayanıyor.
- Wiik ve ark. ile Hoel (2023) tezlerinin yalnızca özet/tanıtım metinleri okundu.
- Bu tarama web araması ve GitHub ile sınırlıydı. Google Scholar atıf listesi taranmadı; özellikle konferans bildirileri ve tezlerde atlanmış çalışma olabilir.

---

## Kaynaklar

- Midoglu ve ark. (2024), *Scientific Data*. https://pmc.ncbi.nlm.nih.gov/articles/PMC11139986
- Kulakou ve ark. (2022), *Engineering Proceedings*. https://mdpi.com/2673-4591/18/1/37
- Ragab (2022), OsloMet tezi. https://oda.oslomet.no/oda-xmlui/handle/11250/3017375
- Wiik ve ark., OsloMet. https://oda.oslomet.no/oda-xmlui/handle/10642/8299
- Hoel (2023), UiO tezi. https://home.simula.no/~paalh/students/LarsHoel-UiO.2023.pdf
- SoccerGuard, arXiv 2411.08901. https://arxiv.org/pdf/2411.08901
- Catterall, Midoglu, Lynch (2026), arXiv 2601.19479. https://arxiv.org/abs/2601.19479
- Chatzidimitriou ve Tserpes (2026), arXiv 2609.03790. https://arxiv.org/abs/2609.03790
- Lee (2026), arXiv 2608.06290. https://arxiv.org/abs/2608.06290
- Sahdra ve ark. (2026), arXiv 2610.41226. https://arxiv.org/pdf/2610.41226
- Long, Li, Zhang (2026), *PLOS ONE* e0358036. https://journals.plos.org/plosone/article?id=10.1371%2Fjournal.pone.0358036
- Liu ve Li (2026), *PLOS ONE* e0362663. https://pmc.ncbi.nlm.nih.gov/articles/PMC13766280
- GitHub: https://github.com/varunrout/player-availability-analysis, https://github.com/zacfrappier/SoccerMon-Injury-Prediction, https://github.com/Clement0242/athlete-data-governance, https://github.com/longhj-sd/soccer-readiness-decline-monitoring, https://github.com/Baimet/msc-athlete-monitoring-dissertation, https://github.com/prithvi-kaizen/Athlete-Load, https://github.com/Svetlana2006/Athlete-Injury-Prediction, https://github.com/vaggoulas149/minute-level-injury-risk-monitoring, https://github.com/Julie-Landrevie/vestiaire-metrics
