# SoccerMon Üzerine Literatür Taraması ve Bu Çalışmanın Konumlandırılması

**Kapsam:** SoccerMon veri setinin yayın makalesi, veriyi kullanan hakemli makaleler, ön baskılar (arXiv), lisansüstü tezler ve açık kaynaklı GitHub projeleri. Her çalışma mümkün olduğunda kendi sayfasından okunmuş, okunamayanlar Bölüm 5'te belirtilmiştir.

---

## 1. Özet

**Veri seti yayınıyla ilişki.** Veri setini tanıtan makale (Midoglu ve ark., 2024) bir *veri yayınıdır*: veriyi tanıtır, rapor sayılarını ve maddeler arası korelasyon matrisini sunar, eksik verinin kayda değer düzeyde olduğunu belirtir ve tek bir örnek deney yapar (LSTM ile hazırlık tahmini, %80/%20 bölme, MSE ≈ 0,7). Bu çalışma ise anketin **ölçüm kalitesini**, **eksik verinin nedenini**, maddeler arası ilişkilerin **iki düzeydeki** (oyuncular arası ve oyuncu-içi) farkını ve hazırlık tahmini sonucunun **doğrulama yöntemine** ne ölçüde bağlı olduğunu inceler. Bu analizlerin hiçbiri veri seti makalesinde yer almamaktadır.

**Sonraki çalışmalarla ilişki.** SoccerMon üzerinde taranan 20'den fazla çalışmanın büyük çoğunluğu wellness puanlarını sakatlık, hazırlık veya yük tahmininde **girdi değişkeni** olarak kullanır. Puanların ölçüm özelliklerini (yanıt stilleri, maddeye göre değişkenlik, eksikliğin nedeni) sistematik biçimde denetleyen bir çalışmaya bu taramada rastlanmamıştır. Yalnızca bir çalışma (Bölüm 3.3), iki madde için sınırlı dağılım gözlemlerini ve maddelere göre ICC değerlerini yan ürün olarak raporlamaktadır. Bazı bileşenler başka çalışmalarda da ele alınmıştır; bunlar Bölüm 4.1'de ayrıca listelenmiştir.

---

## 2. Veri seti yayını

**Midoglu ve ark. (2024), *Scientific Data* 11, 553**

| Yayının kapsadığı | Yayının kapsamadığı |
|---|---|
| 2 takım, 2 sezon, 33.849 öz-bildirim ve 10.075 GPS raporunun tanıtımı | Maddelerin ölçüm kalitesinin değerlendirilmesi |
| 17.002 wellness raporu (11.026 Takım A, 5.976 Takım B); eksik verinin kayda değer olduğu bilgisi | Eksikliğin neyle ilişkili olduğunun incelenmesi |
| Maddeler arası korelasyon matrisi (tek düzeyde) | Oyuncu-içi ve oyuncular arası ilişkinin ayrıştırılması |
| Örnek deney: LSTMPlus, önceki 7 gün → ertesi gün hazırlık, tüm takımla eğitim, %80/%20 bölme, MSE ≈ 0,7 | Bölmenin kronolojik mi rastgele mi olduğunun ve baz model kullanılıp kullanılmadığının belirtilmesi |
| Ölçeklerin metin açıklamaları ve PmSys ekran görüntüsü (Şekil 2): hazırlık 1 = "hiç hazır değil" … 10 = "sabırsızlanıyorum"; yorgunluk 1 = "çok yorgun" … 5 = "çok dinç"; uyku kalitesi 1 = "uykusuzluk" … 5 = "mükemmel uyku" | Ölçek yönünün metinde yazılması: yön yalnızca şekildeki ekranlardan okunabilir ve ruh hali, kas ağrısı ve stres ekranları şekilde yer almaz. Tablo 1'de stres 1–10 olarak geçerken ana metin kalan maddeleri 1–5 olarak anar |

---

## 3. SoccerMon'u kullanan çalışmalar

### 3.1 Veriyi toplayan grubun (Simula/SimulaMet) çalışmaları

| Çalışma | İçerik | Not |
|---|---|---|
| Wiik ve ark. (2019, CBMI) | PmSys verisiyle LSTM kullanarak hazırlıkta "zirve" günlerinin tahmini | SoccerMon öncesi PmSys verisi |
| Ragab (2022), OsloMet yüksek lisans tezi | LSTM ile hazırlık tahmini; tek değişkenli, çok adımlı çerçeve | Veri seti makalesindeki deneyin kaynağı |
| Kulakou, Ragab, Midoglu ve ark. (2022), *Engineering Proceedings* 18(1):37 | 13 zaman serisi modeliyle hazırlık tahmini; tek değişkenli model çok değişkenliden iyi; en iyi MSE ≈ 1,19; takımla eğitim genelde bireysel eğitimden iyi | Bölme yöntemi belirtilmemiş; naif baz model yok |
| Hoel (2023), UiO yüksek lisans tezi | GPS verisinden özellik çıkarma ve görselleştirme | GPS odaklı |
| Jarmann (2023), UiO yüksek lisans tezi | Sağkalım analiziyle sakatlık risk faktörleri (öz-bildirilen yük ve wellness verisi, kadın takımları) | Beş 1–5 wellness maddesinin ölçek uçlarını tablolaştırır (Tablo 2.1, Wiik ve ark. 2019'a dayanarak). Eksik wellness değerlerini ölçek dışı bir değer olan 0 ile doldurur ve bunun yapay olarak düşük değerler yaratabileceğini sınırlılık olarak belirtir; eksikliğin nedenini test etmez |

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
| **"Limited prediction of self-rated performance in elite female footballers"** (*Int J Clin Health Psychol*, 2026) | Maçtan önceki gün ölçülen wellness ve yük göstergelerinin, oyuncunun kendi önceki ortalamasının altındaki öz-değerlendirilen maç performansını (takım, hücum, savunma) öngörmesi; iki kulüp, 2020–2021 | Oyuncu gruplu yinelenen çapraz doğrulama; ek olarak oyuncu dışarıda, 2020 → 2021 ve kulüp dışarıda | 7 günlük wellness ortalaması, eşik ve yaygınlık bazları |

**"Limited prediction" çalışması, ölçüm kalitesi bakımından bu çalışmayla en çok örtüşen ikinci yayındır.** Hedefi performans tahminidir; fakat yan çıktı olarak ruh hali ve stres maddelerinde sınırlı dağılım gözlemlemekte (nedenin kararlı durum, ölçek ucu kullanımı veya sosyal beğenirlik olabileceğini, verinin bunları ayırt edemediğini belirtmekte), maddeler için ICC raporlamakta ve oyuncu-içi/arası varyansı ayrıştırmaktadır. Eksik veriyi tam vaka analiziyle ele almakta, eksikliğin mekanizmasını incelememekte ve wellness maddelerini bir dış ölçüte karşı doğrulamamaktadır. Stres ölçeğindeki 1–5 ile 1–10 tutarsızlığını not edip çözmemiştir. Aradaki fark kapsamdadır: bu çalışma ölçüm özelliklerini birincil konu olarak, tüm maddeler ve oyuncu düzeyinde sistematik biçimde inceler.

**Long ve ark. (2026), bu çalışmanın hazırlık tahmini bölümüne (S4) en yakın yayındır.** Aradaki fark amaçtadır: Long ve ark. uygun doğrulama şemalarını (zamansal, sporcu gruplu, takım dışarıda) kullanarak bir modelin katkısını ölçer. Bu çalışma ise *doğrulama seçiminin kendisinin* sonucu ne kadar değiştirdiğini ölçer: rastgele bölmeyi diğer şemalarla yan yana koyar ve dünkü değer ile 7 günlük ortalama gibi naif bazlarla kıyaslar. Long ve ark. rastgele bölmeyle bir karşılaştırma raporlamamakta; eksikliğin mekanizmasının belirlenemediğini, ölçüm kalitesi ile oyuncu-içi/arası ayrıştırmanın yapılmadığını kendileri belirtmektedir.

### 3.4 Yöntem ve yük sınıflandırma çalışmaları (SoccerMon'u örnek veri olarak kullanan)

| Çalışma | İçerik |
|---|---|
| **Mu ve ark.** (*BMC Sports Sci Med Rehabil* 18:602, 2026) | Federe öğrenme (FedAvg, FedProx) ile merkezi eğitime denk yük riski sınıflandırması; 50 oyuncu; 7 yük, 7 wellness ve 7 eksiklik göstergesinden oluşan 21 özellik; hedef: sonraki 7 günlük ortalama ACWR'nin üç sınıfı; naif süreklilik bazıyla kıyas. Eksiklik göstergeleri, eksikliğin bilgi taşıyabileceği varsayımıyla girdi yapılmış, varsayım test edilmemiştir; yalnızca yük özellikleri tam özellik kümesiyle eşdeğer sonuç vermiştir |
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
| Yorgunluk ve hazırlık için ICC | `varunrout` (bu çalışmada bağımsız olarak aynı değerler elde edildi); yedi wellness maddesi için ICC ve oyuncu-içi/arası varyans ayrıştırması: "Limited prediction" (2026), farklı ve daha dar bir örneklemle (maç öncesi kayıtlar) |
| Ruh hali ve stres maddelerinde sınırlı dağılım gözlemi (nedeni ayırt edilemeden) | "Limited prediction" (2026) |
| Oyuncu gruplu doğrulamada oyuncu-içi/arası ayrımı gözeten tasarım | "Limited prediction" (2026) |
| Eksiklik göstergelerinin model girdisi olarak kullanılması | Mu ve ark. (2026) |
| SoccerMon'da ön kayıtlı analiz | Liu ve Li (2026, OSF); `varunrout` |
| Hazırlık, yorgunluk ve uyku kalitesinin ölçek yönü | Veri seti makalesi, Şekil 2 (doğrudan ekran görüntülerinden) |
| Beş 1–5 maddenin (yorgunluk, kas ağrısı, uyku kalitesi, ruh hali, stres) ölçek yönü ve uçları | Jarmann (2023), Tablo 2.1 (Wiik ve ark. 2019'a dayanarak); Liu ve Li (2026) kas ağrısı için aynı uçları aktarır |

### 4.2 Taranan kaynaklarda bulunmayan unsurlar

| Katkı | Gerekçe |
|---|---|
| **Madde ve oyuncu düzeyinde ölçüm kalitesi:** oyuncu-içi SS, normalize entropi, en sık yanıt payı, düz çizgi günleri, kopya günler, aynı değerin en uzun serisi | Taranan çalışmalarda wellness yanıtlarının bilgi değeri sistematik biçimde ölçülmemiştir. Liu ve Li (2026) ile Long ve ark. (2026) bunu yapmadıklarını kendileri raporlamaktadır; "Limited prediction" (2026) ise yalnızca ruh hali ve stres için sınırlı dağılım gözlemlemekte ve nedenini ayırt edememektedir. Bulgu: stres maddesinde oyuncuların %31'i neredeyse sabit yanıt verirken yorgunlukta bu oran %4'tür; stresin en az bilgi taşıyan madde olması, "Limited prediction"ın gözlemiyle tutarlıdır |
| **Eksikliğin mekanizmasına yönelik test:** yük yoğunluğu ile ertesi gün yanıt verme arasında ilişki yok; eksiklik, uygulama kullanımındaki kopuklukların sürmesiyle açıklanıyor (%88'e karşı %21) | Long ve ark. (2026) mekanizmanın belirlenemediğini, Liu ve Li (2026) ise bunu test etmediklerini belirtmektedir. "Limited prediction" (2026) tam vaka analizi kullanıp mekanizmayı incelemediğini, Mu ve ark. (2026) ise eksiklik göstergelerini test etmeden girdi yaptığını göstermektedir. Jarmann (2023) eksikliğin olası nedenlerini (sezon süresi, takım değişikliği, günlük raporlamanın yorucu olması, yalnızca antrenman ve maç günlerinde raporlama) varsayım olarak sıralar, ancak test etmez. Sıfır yük sorununun kendisi bilinmektedir; bu çalışmanın katkısı, sorunu hesaba katarak eksikliğin neye bağlı olduğunu göstermektir |
| **21 madde çiftinin iki düzeyli korelasyonu:** oyuncular arası ilişkiler oyuncu-içi ilişkilerden belirgin biçimde güçlü (örn. yorgunluk–kas ağrısı için 0,86'ya karşı 0,33); yanıt stili ve ekolojik yanılgı | Veri seti makalesi tek düzeyli bir korelasyon matrisi sunar. "Limited prediction" (2026) varyansı ICC ile ayrıştırır, ancak maddeler arası ilişkileri iki düzeyde ayrı ayrı tahmin etmez; taranan diğer çalışmalar iki düzeyi ayırmaz |
| **Doğrulama merdiveni:** aynı modelin rastgele, kronolojik, ileri zincirleme, oyuncu dışarıda ve takım dışarıda doğrulamayla yan yana değerlendirilmesi; dünkü değer ve 7 günlük ortalama bazlarıyla kıyas | Uygun doğrulamayı kullanan çalışmalar vardır; ancak rastgele bölmeyle karşılaştırma ve naif bazlarla kıyas birlikte yapılmamıştır. Bulgu: ridge regresyon 7 günlük ortalamadan anlamlı biçimde iyi değildir |
| **Pozitif kontrol:** bilerek eklenen bir sızıntının rastgele bölmede görünmemesi, oyuncu dışarıda bırakıldığında ise beceriyi 2,6 kat şişirmesi | Bu veriyle böyle bir gösterim taranan kaynaklarda bulunmamıştır |
| **Ön kayıtlı çalışma süreci:** AI kodlama ajanıyla çalışmada yönetişim kuralları (`AGENTS.md`), insana ait testler ve silinemez günlük | Bilimsel değil, yöntemsel bir katkıdır |

### 4.3 Konumlandırma ifadesi

> SoccerMon üzerindeki çalışmalar wellness puanlarını büyük ölçüde tahmin girdisi olarak kullanmaktadır; ölçüm özelliklerine yalnızca bir çalışma yan ürün olarak değinmektedir. Bu çalışma, aynı puanların ölçüm kalitesini, eksikliğin nedenini ve iki düzeydeki ilişkilerini, taranan kaynaklar içinde sistematik biçimde ve sayısal olarak denetlemekte; hazırlık tahmininde doğrulama seçiminin sonucu ne kadar değiştirdiğini naif bazlarla göstermektedir. Veri setinin sıfır yük sorunu Liu ve Li (2026) tarafından daha önce belgelenmiştir; bu çalışma sorunu hesaba katarak eksikliğin mekanizmasını incelemektedir.

---

## 5. Kapsam, yöntem ve sınırlılıklar

### 5.1 Tarama yöntemi

1. **Veri seti yayını.** Makalenin yayıncı sayfası (Tablo 1 ve PmSys ekran görüntüleri dahil, Şekil 2) birincil kaynaktan doğrudan incelenmiştir.
2. **Atıf taraması.** Veri seti makalesine atıf yapan 22 kayıt (Semantic Scholar dizini) başlık ve özet düzeyinde taranmıştır. GPS, video ve olay verisine, başka spor dallarına veya genel sensör uygulamalarına yönelik kayıtlar elenmiş; wellness, hazırlık, sakatlık ve yük verisiyle ilgili olanlar incelenmiştir.
3. **Ek kaynaklar.** arXiv, PMC, yayıncı sayfaları, lisansüstü tez depoları ve GitHub web aramasıyla taranmıştır.

### 5.2 Okuma düzeyi

| Düzey | Çalışmalar |
|---|---|
| Birincil kaynaktan ayrıntılı | Midoglu ve ark. (2024); "Limited prediction" (2026); Mu ve ark. (2026) |
| Kendi sayfasından (özet ve temel bulgular düzeyinde) | Liu ve Li (2026); Long ve ark. (2026); Catterall ve ark. (2026); Chatzidimitriou ve Tserpes (2026); Lee (2026); Sahdra ve ark. (2026); Kulakou ve ark. (2022); SoccerGuard (2024) |
| Birincil kaynaktan, ilgili bölümler (ölçek tablosu, eksik veri bölümleri, anahtar sözcük taraması) | Jarmann (2023) |
| Yalnızca özet veya tanıtım metni | Wiik ve ark. (2019); Hoel (2023) |

### 5.3 Sınırlılıklar

- **Ölçek yönü.** Hazırlık, yorgunluk ve uyku kalitesinin yönü veri seti makalesinin Şekil 2'sinden doğrulanmıştır. Beş 1–5 maddenin tümü için yön ve ölçek uçları Jarmann (2023) Tablo 2.1'de verilir; bu tablo Wiik ve ark. (2019)'a dayanır ve Wiik ve ark.'nın tam metni okunmamıştır. Ruh hali, kas ağrısı ve stres ekranları Şekil 2'de bulunmadığından bu üç maddenin yönü ikincil bir tabloya dayanır. Stres maddesinde yüksek puan *daha az stres* anlamına gelir (1 = "çok stresli", 5 = "çok rahat"); bu, madde adından beklenenin tersidir ve yorumlarda dikkate alınmalıdır.
- **Jarmann (2023).** Tezin tam metnine erişilmiş; ölçek tablosu (Tablo 2.1) ve eksik veri bölümleri (4.1.2 ve 5.4.2) incelenmiştir. Sağkalım analizi ve sakatlık sonuçları bu çalışmanın konusu dışında olduğundan ayrıntılı okunmamıştır.
- **Wiik ve ark. (2019) ile Hoel (2023).** Wiik ve ark. SoccerMon öncesi PmSys verisini kullanır ve Jarmann'ın ölçek tablosunun kaynağıdır; yalnızca özeti okunmuştur, dolayısıyla tablo ikincil aktarımla bilinir. Hoel (2023) GPS verisine odaklandığı ve wellness puanlarının ölçüm özellikleriyle ilgili görünmediği için tam metni okunmamıştır.
- **Atıf kapsamı.** Atıf taraması tek bir dizinle yapılmıştır (veri seti makalesinin yayıncı sayfası 25 atıf göstermektedir). Makaleye değil yalnızca Zenodo veri kaydına atıf yapan çalışmalar, Google Scholar veya Scopus taranmadığı için kapsam dışı kalmış olabilir; özellikle konferans bildirileri ve tezlerde atlanmış çalışmalar olabilir.
- **MSE karşılaştırması.** Veri seti makalesindeki MSE (≈ 0,7) ile Kulakou ve ark. (2022)'deki en iyi MSE (≈ 1,19) birbirinden farklıdır. Bu çalışmanın en iyi modeli 0,90–1,07 aralığındadır. Kurulumlar farklı olduğundan bu değerler yalnızca bağlam olarak sunulmuştur.

---

## Kaynaklar

- Midoglu ve ark. (2024), *Scientific Data*. https://www.nature.com/articles/s41597-024-03386-x (PMC sürümü: https://pmc.ncbi.nlm.nih.gov/articles/PMC11139986)
- "Limited prediction of self-rated performance in elite female footballers" (2026), *International Journal of Clinical and Health Psychology*. https://pmc.ncbi.nlm.nih.gov/articles/PMC13743877
- Mu ve ark. (2026), *BMC Sports Science, Medicine and Rehabilitation* 18:602. https://doi.org/10.1186/s13102-026-02020-0
- Kulakou ve ark. (2022), *Engineering Proceedings*. https://mdpi.com/2673-4591/18/1/37
- Ragab (2022), OsloMet tezi. https://oda.oslomet.no/oda-xmlui/handle/11250/3017375
- Wiik ve ark. (2019), "Predicting peak readiness-to-train of soccer players using long short-term memory recurrent neural networks", CBMI 2019. https://doi.org/10.1109/CBMI.2019.8877406 (OsloMet kaydı: https://oda.oslomet.no/oda-xmlui/handle/10642/8299)
- Jarmann (2023), "Identifying Injury Risk Factors for Elite Soccer Teams Using Survival Analysis", UiO yüksek lisans tezi. https://hdl.handle.net/10852/103907
- Hoel (2023), UiO tezi. https://home.simula.no/~paalh/students/LarsHoel-UiO.2023.pdf
- SoccerGuard, arXiv 2411.08901. https://arxiv.org/pdf/2411.08901
- Catterall, Midoglu, Lynch (2026), arXiv 2601.19479. https://arxiv.org/abs/2601.19479
- Chatzidimitriou ve Tserpes (2026), arXiv 2609.03790. https://arxiv.org/abs/2609.03790
- Lee (2026), arXiv 2608.06290. https://arxiv.org/abs/2608.06290
- Sahdra ve ark. (2026), arXiv 2610.41226. https://arxiv.org/pdf/2610.41226
- Long, Li, Zhang (2026), *PLOS ONE* e0358036. https://journals.plos.org/plosone/article?id=10.1371%2Fjournal.pone.0358036
- Liu ve Li (2026), *PLOS ONE* e0362663. https://pmc.ncbi.nlm.nih.gov/articles/PMC13766280
- GitHub projeleri: https://github.com/varunrout/player-availability-analysis, https://github.com/zacfrappier/SoccerMon-Injury-Prediction, https://github.com/Clement0242/athlete-data-governance, https://github.com/longhj-sd/soccer-readiness-decline-monitoring, https://github.com/Baimet/msc-athlete-monitoring-dissertation, https://github.com/prithvi-kaizen/Athlete-Load, https://github.com/Svetlana2006/Athlete-Injury-Prediction, https://github.com/vaggoulas149/minute-level-injury-risk-monitoring, https://github.com/Julie-Landrevie/vestiaire-metrics
