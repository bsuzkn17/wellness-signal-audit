# Önceki çalışmalar ve farklılaşma

Bu belge, projenin hangi bakımdan farklılaştığını ve hangi işleri yeniden yapmadığını özetler. Ayrıntılı tarama, okuma düzeyleri ve sınırlılıklar [`literatur_ve_ozgunluk.md`](literatur_ve_ozgunluk.md) içindedir.

| Çalışma | İçerik | Bu projeyle örtüşme | Fark |
|---|---|---|---|
| Midoglu ve ark. (2024), *Scientific Data* (veri seti makalesi) | Tek değişkenli LSTM (tsai LSTMPlus) ile ertesi günün hazırlığını önceki 7 günden tahmin; %80/%20 bölme; MSE ≈ 0,7 | Aynı hedef (hazırlık) | Yeni model önerilmez. Bölmenin kronolojik olup olmadığı makalede belirtilmez; bu projede aynı hedef altı doğrulama şemasıyla ve kalıcılık bazıyla birlikte değerlendirilir. Makale hakkında hüküm verilmez. |
| Long, Li ve Zhang (2026, *PLOS ONE*) | Ertesi gün hazırlık düşüşü tahmini; zamansal, sporcu gruplu ve takım dışarıda doğrulama | Doğrulama şemaları | Hedef modelin katkısıdır; doğrulama seçiminin kendisinin sonucu ne kadar değiştirdiği ölçülmez. |
| Liu ve Li (2026, *PLOS ONE*) | Oyuncu-içi yük–wellness ilişkisi ve alt ekstremite ağrısı; ön kayıtlı | Oyuncu-içi yaklaşım; sıfır yük sorununun belgelenmesi | Ağrı sonucu; wellness maddelerinin ölçüm kalitesi ve eksikliğin nedeni incelenmez. |
| "Limited prediction of self-rated performance in elite female footballers" (2026) | Maç öncesi göstergelerle öz-değerlendirilen performansın tahmini; oyuncu gruplu doğrulama; ICC ve ruh hali ile stres için sınırlı dağılım gözlemi | Ölçüm özelliklerine yan ürün olarak değinir | Hedef performans tahminidir; tam vaka analizi kullanılır, eksikliğin mekanizması incelenmez, maddeler sistematik biçimde denetlenmez. |
| `varunrout/player-availability-analysis` (GitHub) | Sakatlık başlangıcı riski: ön kayıt, sızıntı denetimi, görülmemiş oyuncu testleri, oyuncu-içi/arası varyans payları (yorgunluk %28,2, hazırlık %33,5) | Sızıntı disiplini, oyuncu-içi/arası ayrıştırma | Hedef sakatlık değildir. Wellness maddeleri girdi değil, ölçülen şeydir: yanıt stilleri, ölçek kullanımı, maddelerin iki düzeyde ilişkisi ve eksikliğin yükle ilişkisi ele alınır. ICC değerleri bağlam olarak kullanılır, yeni bulgu olarak sunulmaz. |
| `zacfrappier/SoccerMon-Injury-Prediction` (GitHub) | Sakatlık tahmini, DeepHit yeniden üretimi, eksik veri ve takvim denetimleri | Eksik veri betimlemesi | Sakatlık verisi kullanılmaz; amaç tahmin değil ölçüm kalitesidir. |
| SoccerGuard (arXiv 2411.08901), DeepHit tabanlı sakatlık çalışması (arXiv 2601.19479), imputasyon karşılaştırması (arXiv 2610.41226), "latent memory states" (arXiv 2608.06290) | Sakatlık sınıflandırması, sürelere dayalı tahmin, eksik değer doldurma, temsil öğrenme | Aynı veri | Taranan kaynaklara göre bunların hiçbiri öz-bildirimin ölçüm kalitesini doğrudan ölçmez. İmputasyon ana konu değildir. |

**Kod ve mimari.** Hiçbir çalışmanın boru hattı, klasör yapısı veya model mimarisi kopyalanmamıştır. Dosya yapısı (geniş tablolar, `TeamA-`/`TeamB-` sütunları, `gg.aa.yyyy` tarih biçimi) iki açık deponun yükleme kodundan öğrenilmiş ve ilk gün kontrolünde gerçek arşivle doğrulanmıştır (`results/real/gonogo.md`). Lisans durumu için bkz. [`THIRD_PARTY.md`](../THIRD_PARTY.md).

## Spor bilimi literatürü: öz-bildirim izlemenin ölçüm sorunları

- **Saw, Main ve Gastin (2015), *Journal of Sports Science & Medicine* 14(1):137–146.** Sporcularla yapılan nitel görüşme çalışması (n = 30). Öz-bildirimde bilinçli yanlılık ("iyi görünme" veya "kötü görünme"), yaklaşık yarısının zaman zaman dürüst olmayan yanıt verdiğini kabul etmesi, cezaya dayalı uyum zorlamasının dikkatsiz doldurmaya yol açması, geriye dönük doldurma ve **"yanıt normalleşmesi" / anket yorgunluğu** (aynı yanıtları tekrar tekrar verme) tartışılır. Bulgular betimseldir, nicel bir ölçüm değildir.
- **Duignan ve ark. (2020), *Journal of Athletic Training* 55(9):944–953.** Takım sporlarında tek maddelik wellness ölçümleri ile antrenman yükü ilişkisi üzerine sistematik derleme. Uygulamada kullanılan özel ölçümlerin çoğunun ampirik geçerlilik ve güvenilirlik kanıtına dayanmadığını, en çok gözlemi olan çalışmalarda yükle ilişkinin önemsiz ile orta arasında kaldığını ve **eksik verinin nedenlerinin genellikle raporlanmadığını** belirtir; ölçüm özelliklerinin belirlenmesi gerektiği sonucuna varır.

## Konumlandırma

Bu iki çalışmanın sorun olarak işaret ettiği noktaları (yanıt normalleşmesi, ölçek kullanımı farkları, eksikliğin nedeni, ölçüm özellikleri) bu proje, herkese açık yayımlanmış bir veri setinde nicel ve tekrar üretilebilir biçimde ölçer. Projenin iddiası, bu soruların ilk kez sorulduğu değil, SoccerMon üzerinde açık kodla ve ön kayıtlı olarak sistematik biçimde yanıtlandığıdır; bu değerlendirme taranan kaynaklarla sınırlıdır.
