# SoccerMon Üzerine Literatür Taraması ve Bu Çalışmanın Konumlandırılması

**Kapsam:** SoccerMon veri setinin yayın makalesi, veriyi kullanan hakemli makaleler, ön baskılar (arXiv), lisansüstü tezler ve açık kaynaklı GitHub projeleri. Her çalışma mümkün olduğunda kendi sayfasından okunmuş, okunamayanlar Bölüm 5'te belirtilmiştir.

---

## 1. Özet

**Veri seti yayınıyla ilişki.** Veri setini tanıtan makale (Midoglu ve ark., 2024) bir *veri yayınıdır*: veriyi tanıtır, rapor sayılarını ve maddeler arası korelasyon matrisini sunar, eksik verinin kayda değer düzeyde olduğunu belirtir ve tek bir örnek deney yapar (LSTM ile hazırlık tahmini, %80/%20 bölme, MSE ≈ 0,7). Bu çalışma ise anketin **ölçüm kalitesini**, **eksik verinin nedenini**, maddeler arası ilişkilerin **iki düzeydeki** (oyuncular arası ve oyuncu-içi) farkını ve hazırlık tahmini sonucunun **doğrulama yöntemine** ne ölçüde bağlı olduğunu inceler. Bu analizlerin hiçbiri veri seti makalesinde yer almamaktadır.

**Sonraki çalışmalarla ilişki.** SoccerMon üzerinde taranan yaklaşık 20 çalışmanın büyük çoğunluğu wellness puanlarını sakatlık veya hazırlık tahmininde **girdi değişkeni** olarak kullanır. Puanların kendisinin ne kadar bilgi taşıdığını (yanıt stilleri, maddeye göre değişkenlik) ölçen bir çalışmaya bu taramada rastlanmamıştır. Bazı bileşenler ise başka çalışmalarda da ele alınmıştır; bunlar Bölüm 4.1'de ayrıca listelenmiştir.

---

## 2. Veri seti yayını

**Midoglu ve ark. (2024), *Scientific Data* 11, 553**

| Yayının kapsadığı | Yayının kapsamadığı |
|---|---|
| 2 takım, 2 sezon, 33.849 öz-bildirim ve 10.075 GPS raporunun tanıtımı | Maddelerin ölçüm kalitesinin değerlendirilmesi |
| 17.002 wellness raporu (11.026 Takım A, 5.976 Takım B); eksik verinin kayda değer olduğu bilgisi | Eksikliğin neyle ilişkili olduğunun incelenmesi |
| Maddeler arası korelasyon matrisi (tek düzeyde) | Oyuncu-içi ve oyuncular arası ilişkinin ayrıştırılması |
| Örnek deney: LSTMPlus, önceki 7 gün → ertesi gün hazırlık, tüm takımla eğitim, %80/%20 bölme, MSE ≈ 0,7 | Bölmenin kronolojik mi rastgele mi olduğunun ve baz model kullanılıp kullanılmadığının belirtilmesi |
| Ölçeklerin metin açıklamaları ve PmSys ekran görüntüsü | Ölçek yönünün metinde açıkça yazılması (Tablo 1'de stres 1–10, metinde 1–5) |

---

## 3. SoccerMon'u kullanan çalışmalar

### 3.1 Veriyi toplayan grubun (Simula/SimulaMet) çalışmaları

| Çalışma | İçerik | Not |
|---|---|---|
| Wiik ve ark. (OsloMet, konferans) | PmSys verisiyle LSTM kullanarak hazırlıkta "zirve" günlerinin tahmini | SoccerMon öncesi PmSys verisi |
| Ragab (2022), OsloMet yüksek lisans tezi | LSTM ile hazırlık tahmini; tek değişkenli, çok adımlı çerçeve | Veri seti makalesindeki deneyin kaynağı |
| Kulakou, Ragab, Midoglu ve ark. (2022), *Engineering Proceedings* 18(1):37 | 13 zaman serisi modeliyle hazırlık tahmini; tek değişkenli model çok değişkenliden iyi; en iyi MSE ≈ 1,19; takımla eğitim genelde bireysel eğitimden iyi | Bölme yöntemi belirtilmemiş; naif baz model yok |
| Hoel (2023), UiO yüksek lisans tezi | GPS verisinden özellik çıkarma ve görselleştirme | GPS odaklı |
| Jarmann (2023), UiO yüksek lisans tezi | Sağkalım analiziyle sakatlık risk faktörleri | Kas ağrısı ölçeğinin uç değerlerini belgeler (1 = "çok ağrılı", 5 = "harika hissediyorum"; Liu ve Li 2026'nın aktarımıyla) |

### 3.2 Sakatlık tahmini

| Çalışma | İçerik | Doğrulama |
|---|---|---|
| **SoccerGuard** (arXiv 2411.08901, 2024) | Wellness, yük ve maç istatistikleriyle kadın futbolunda sakatlık tahmini çerçevesi; 37 oyuncu | — |
| **Catterall, Midoglu, Lynch** (arXiv 2601.19479, 2026) | DeepHit sağkalım modeliyle sakatlığa kalan süre tahmini; üç farklı eksik veri doldurma stratejisi | Kronolojik ve oyuncu dışarıda (LOPO) |
| **Chatzidimitriou ve Tserpes** (arXiv 2609.03790, 2026) | Dakika düzeyindeki izleme verisinin seans düzeyindeki sakatlık etiketleriyle eşleştirilmesi; Takım A 2020, 27 sporcu | Sporcu bazında ayrık doğrulama, kümeli bootstrap |
| **Liu ve Li** (*PLOS ONE* 21(11): e0362663, Kasım 2026) | Oyuncu-içi yük sapmaları ve yük × wellness etkileşimlerinin alt ekstremite ağrısıyla ilişkisi; OSF'de ön kayıtlı; Firth lojistik regresyon, karma model, oyuncu kümeli bootstrap | — |

**Liu ve Li (2026), bu çalışmayla en çok örtüşen yayındır.** Örtüşme üç noktadadır:

1. **Sıfır yük sorunu.** Seans olmayan günlerde yükün 0 olarak kaydedildiği, dolayısıyla dinlenme ile kayıt girilmemiş antrenmanın ayırt edilemediği bu yayında belgelenmiştir. Yazarlar bu nedenle ön kayıtlarındaki bir duyarlılık analizini yapamamıştır.
2. **Ölçek yönü.** Veri seti makalesindeki PmSys ekran görüntüsüne dayanarak yorgunlukta yüksek puanın "daha dinç" anlamına geldiği, Jarmann (2023) tezine dayanarak da kas ağrısında 5'in "harika hissediyorum" demek olduğu aktarılmıştır.
3. **Oyuncu-içi yaklaşım.** Yük ve wellness oyuncu-içi z-skorlarına dönüştürülmüştür. Buna karşılık oyuncular arası katsayı ayrıca tahmin edilmemiş, wellness maddelerinin ölçüm kalitesine (değişkenlik, tekrarlayan yanıtlar, ICC) bakılmamıştır. Eksik veri tam vaka analizi ve ağırlıklandırmayla ele alınmış, eksikliğin yükle ilişkisi test edilmemiştir.

### 3.3 Hazırlık tahmini

| Çalışma | İçerik | Doğrulama | Baz model |
|---|---|---|---|
| **Long, Li, Zhang** (*PLOS ONE* 21(9): e0358036, Eylül 2026) | Ertesi gün hazırlık *düşüşünün* (oyuncuya özgü 0,5 SS) sınıflandırılması; yük ve wellness eklemenin yalnızca hazırlığa göre katkısı (AUC 0,70 → 0,76); kalibrasyon | 2020'de eğitim, 2021'de test; ayrıca sporcu gruplu ve takım dışarıda | Yalnızca "bugünkü hazırlık" modeli; dünkü değer veya oyuncu ortalaması yok |
| Baimet, yüksek lisans tezi (GitHub, R) | Ertesi gün hazırlık sınıflandırması, SHAP, hazırlık ile maç performansı ilişkisi, CLARA kümeleme | Kronolojik | — |

**Long ve ark. (2026), bu çalışmanın hazırlık tahmini bölümüne (S4) en yakın yayındır.** Aradaki fark amaçtadır: Long ve ark. uygun doğrulama şemalarını (zamansal, sporcu gruplu, takım dışarıda) kullanarak bir modelin katkısını ölçer. Bu çalışma ise *doğrulama seçiminin kendisinin* sonucu ne kadar değiştirdiğini ölçer: rastgele bölmeyi diğer şemalarla yan yana koyar ve dünkü değer ile 7 günlük ortalama gibi naif bazlarla kıyaslar. Long ve ark. rastgele bölmeyle bir karşılaştırma raporlamamakta; eksikliğin mekanizmasının belirlenemediğini, ölçüm kalitesi ile oyuncu-içi/arası ayrıştırmanın yapılmadığını kendileri belirtmektedir.

### 3.4 Yöntem çalışmaları (SoccerMon'u örnek veri olarak kullanan)

| Çalışma | İçerik |
|---|---|
| **Lee** (arXiv 2608.06290, 2026) | "Latent Memory Table": sporcunun geçmişini özetleyen temsil öğrenme yöntemi; SoccerMon vaka çalışması |
| **Sahdra, Yacef, Lee, Kay** (arXiv 2610.41226, 2026) | Uzun dönemli sporcu öz-izleme verisinde 6 eksik veri doldurma yönteminin karşılaştırması; SoccerMon ekteki veri setlerinden biri (günlük düzeye indirgendiğinde %51 eksik) |

### 3.5 Açık kaynaklı GitHub projeleri

| Depo | İçerik | Bu çalışmayla ilişkisi |
|---|---|---|
| `varunrout/player-availability-analysis` | Sakatlık riski; ön kayıt, sızıntı denetimi, görülmemiş oyuncu testi; ICC (yorgunluk %28,2, hazırlık %33,5) | ICC değerleri bu çalışmada bağımsız olarak yeniden elde edildi |
| `zacfrappier/SoccerMon-Injury-Prediction` | Sakatlık tahmini, eksik veri ve takvim denetimleri | Eksik verinin betimlenmesi |
| `Clement0242/athlete-data-governance` | dbt ve DuckDB ile yönetişimli veri ambarı; 108 kalite kuralı. Bulgular: kalp hızının 82 bpm'de takılı kaldığı kayıtlar, sağlayıcının günlük yükünün seans raporlarıyla uyuşmaması (3 oyuncu, 110 gün), oyuncuların iki kez farklı kodlarla anonimleştirilmesi, "seans yok" ile "rapor yok"un ikisinin de 0 yazılması | Sıfır yük sorunu; veri kalitesi denetimi yaklaşımı (wellness yanıt stillerine bakılmıyor) |
| `longhj-sd/soccer-readiness-decline-monitoring` | Long ve ark. (2026) makalesinin kodu | S4'e yakın |
| `Baimet/msc-athlete-monitoring-dissertation` | Yüksek lisans tezi kodu (R) | Hazırlık tahmini |
| `prithvi-kaizen/Athlete-Load` | Açıklanabilir sakatlık riski paneli; kronolojik %70/15/15 bölme | — |
| `Svetlana2006/Athlete-Injury-Prediction` | Sakatlık prototipi; Transformer ve AutoGluon denemeleri | — |
| `vaggoulas149/minute-level-injury-risk-monitoring` | Chatzidimitriou ve Tserpes (2026) çalışmasının kodu | — |
| `Julie-Landrevie/vestiaire-metrics` | Kadınlara özgü hız eşikleriyle GPS analizi; seans bildirilmemiş oyuncuyu "yük düşük" değil "dinlenme mi, unutma mı?" diye işaretliyor | Sıfır yük sorununun farkında |

---

## 4. Bu çalışmanın katkısı

### 4.1 Önceki çalışmalarda da bulunan unsurlar

Aşağıdaki unsurlar bu çalışmanın özgün katkısı olarak sunulmamaktadır.

| Konu | Kaynak |
|---|---|
| Sıfır yükün "seans yok" ile aynı olduğu, dinlenmenin ayırt edilemediği | Liu ve Li (2026); `Clement0242/athlete-data-governance`; `vestiaire-metrics` |
| Oyuncu-içi standardizasyon | Liu ve Li (2026); `Athlete-Load` (28 günlük z-skorlar) |
| Zamansal ve sporcu gruplu doğrulama | Long ve ark. (2026); Catterall ve ark. (2026); `varunrout` |
| Yorgunluk ve hazırlık için ICC | `varunrout` (bu çalışmada bağımsız olarak aynı değerler elde edildi) |
| SoccerMon'da ön kayıtlı analiz | Liu ve Li (2026, OSF); `varunrout` |
| Yorgunluk ve kas ağrısının ölçek yönü | Liu ve Li (2026), veri seti makalesine ve Jarmann (2023) tezine dayanarak |

### 4.2 Taranan kaynaklarda bulunmayan unsurlar

| Katkı | Gerekçe |
|---|---|
| **Madde ve oyuncu düzeyinde ölçüm kalitesi:** oyuncu-içi SS, normalize entropi, en sık yanıt payı, düz çizgi günleri, kopya günler, aynı değerin en uzun serisi | Taranan SoccerMon çalışmalarında wellness yanıtlarının bilgi değeri ölçülmemiştir; Liu ve Li (2026) ile Long ve ark. (2026) bunu yapmadıklarını kendileri raporlamaktadır. Bulgu: stres maddesinde oyuncuların %31'i neredeyse sabit yanıt verirken yorgunlukta bu oran %4'tür |
| **Eksikliğin mekanizmasına yönelik test:** yük yoğunluğu ile ertesi gün yanıt verme arasında ilişki yok; eksiklik, uygulama kullanımındaki kopuklukların sürmesiyle açıklanıyor (%88'e karşı %21) | Long ve ark. (2026) mekanizmanın belirlenemediğini, Liu ve Li (2026) ise bunu test etmediklerini belirtmektedir. Sıfır yük sorununun kendisi bilinmektedir; bu çalışmanın katkısı, sorunu hesaba katarak eksikliğin neye bağlı olduğunu göstermektir |
| **21 madde çiftinin iki düzeyli korelasyonu:** oyuncular arası ilişkiler oyuncu-içi ilişkilerden belirgin biçimde güçlü (örn. yorgunluk–kas ağrısı için 0,86'ya karşı 0,33); yanıt stili ve ekolojik yanılgı | Veri seti makalesi tek düzeyli bir korelasyon matrisi sunar; taranan diğer çalışmalar iki düzeyi ayırmaz |
| **Doğrulama merdiveni:** aynı modelin rastgele, kronolojik, ileri zincirleme, oyuncu dışarıda ve takım dışarıda doğrulamayla yan yana değerlendirilmesi; dünkü değer ve 7 günlük ortalama bazlarıyla kıyas | Uygun doğrulamayı kullanan çalışmalar vardır; ancak rastgele bölmeyle karşılaştırma ve naif bazlarla kıyas birlikte yapılmamıştır. Bulgu: ridge regresyon 7 günlük ortalamadan anlamlı biçimde iyi değildir |
| **Pozitif kontrol:** bilerek eklenen bir sızıntının rastgele bölmede görünmemesi, oyuncu dışarıda bırakıldığında ise beceriyi 2,6 kat şişirmesi | Bu veriyle böyle bir gösterim taranan kaynaklarda bulunmamıştır |
| **Ön kayıtlı çalışma süreci:** AI kodlama ajanıyla çalışmada yönetişim kuralları (`AGENTS.md`), insana ait testler ve silinemez günlük | Bilimsel değil, yöntemsel bir katkıdır |

### 4.3 Konumlandırma ifadesi

> SoccerMon üzerindeki çalışmalar wellness puanlarını tahmin girdisi olarak kullanmaktadır. Bu çalışma, aynı puanların ölçüm kalitesini, eksikliğin nedenini ve iki düzeydeki ilişkilerini, taranan kaynaklar içinde ilk kez sayısal olarak denetlemekte ve hazırlık tahmininde doğrulama seçiminin sonucu ne kadar değiştirdiğini naif bazlarla göstermektedir. Veri setinin sıfır yük sorunu Liu ve Li (2026) tarafından daha önce belgelenmiştir; bu çalışma sorunu hesaba katarak eksikliğin mekanizmasını incelemektedir.

---

## 5. Kapsam ve sınırlılıklar

- *Scientific Data* makale sayfasına (nature.com) erişilemediğinden aynı makalenin PMC sürümü okunmuştur. PmSys ekran görüntüsü (Şekil 2) bir görsel olduğu için içeriği doğrudan okunamamış; yorgunluk ölçeğinin yönü Liu ve Li (2026)'nın aktarımına dayanmaktadır.
- Jarmann (2023) tezi doğrudan okunmamış; kas ağrısı ölçeğinin uç değerleri Liu ve Li (2026)'nın aktarımına dayanmaktadır.
- Wiik ve ark. ile Hoel (2023) çalışmalarının yalnızca özet ve tanıtım metinleri okunmuştur.
- Ruh hali, uyku kalitesi ve stres maddelerinin ölçek yönü için yayımlanmış bir belge bulunamamıştır.
- Tarama web araması ve GitHub ile sınırlıdır. Google Scholar atıf listesi taranmamıştır; özellikle konferans bildirileri ve tezlerde atlanmış çalışmalar olabilir.
- Veri seti makalesindeki MSE (≈ 0,7) ile Kulakou ve ark. (2022)'deki en iyi MSE (≈ 1,19) birbirinden farklıdır. Bu çalışmanın en iyi modeli 0,90–1,07 aralığındadır. Kurulumlar farklı olduğundan bu değerler yalnızca bağlam olarak sunulmuştur.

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
- GitHub projeleri: https://github.com/varunrout/player-availability-analysis, https://github.com/zacfrappier/SoccerMon-Injury-Prediction, https://github.com/Clement0242/athlete-data-governance, https://github.com/longhj-sd/soccer-readiness-decline-monitoring, https://github.com/Baimet/msc-athlete-monitoring-dissertation, https://github.com/prithvi-kaizen/Athlete-Load, https://github.com/Svetlana2006/Athlete-Injury-Prediction, https://github.com/vaggoulas149/minute-level-injury-risk-monitoring, https://github.com/Julie-Landrevie/vestiaire-metrics
