# Önceki çalışmalar ve farklılaşma

Bu not, projenin hangi açıdan özgün olduğunu ve neyi *yeniden yapmadığını* belgeler. 11 Aralık 2026 itibarıyla bulunan çalışmalar:

| Çalışma | Ne yapıyor | Bu projeyle örtüşme | Fark |
|---|---|---|---|
| Midoglu ve ark. 2024, *Scientific Data* (veri seti makalesi) | Tek değişkenli LSTM (tsai LSTMPlus) ile ertesi günün hazırlığını önceki 7 günden tahmin; %80/%20 bölme; MSE ≈ 0,7 | Aynı hedef (hazırlık) | Yeni model önerilmiyor. Bölmenin kronolojik olup olmadığı makalede açık değil; biz aynı hedefte altı doğrulama şemasını ve kalıcılık bazını yan yana koyuyoruz. Makale hakkında hüküm vermiyoruz. |
| `varunrout/player-availability-analysis` (GitHub) | Sakatlık başlangıcı riski: titiz ön kayıt, sızıntı denetimi, görülmemiş oyuncu testleri, oyuncu-içi/arası varyans payları (yorgunluk %28,2, hazırlık %33,5) | Sızıntı disiplini, oyuncu-içi/arası ayrıştırma, wellness eksikliğinin sakatlıkla ilişkisi | Hedef sakatlık değil. Wellness maddeleri burada *girdi* değil *ölçülen şey*. Yanıt stilleri, ölçek kullanımı, maddelerin iki düzeyde ilişkisi ve eksikliğin **yükle** ilişkisi incelenmiyor. ICC değerlerini bağlam olarak kullanıyoruz, yeni bulgu diye sunmuyoruz. |
| `zacfrappier/SoccerMon-Injury-Prediction` (GitHub) | Sakatlık tahmini, DeepHit yeniden üretimi, eksik veri ve takvim denetimleri | Eksik veri betimlemesi | Sakatlık verisi kullanılmıyor; amaç tahmin değil ölçüm kalitesi. |
| SoccerGuard (arXiv 2411.08901), DeepHit tabanlı sakatlık çalışması (arXiv 2601.19479), imputasyon karşılaştırması (arXiv 2610.41226), "latent memory states" (arXiv 2608.06290) | Sakatlık sınıflandırması / süreye kalan zaman / eksik değer doldurma / temsil öğrenme | Aynı veri | Bunların hiçbiri öz-bildirimin ölçüm kalitesini doğrudan ölçmüyor (bulduğumuz kadarıyla). İmputasyon ana konu yapılmıyor. |

**Mimari:** Hiçbir çalışmanın boru hattı, klasör yapısı veya model mimarisi kopyalanmadı. Dosya yapısını (geniş tablolar, `TeamA-`/`TeamB-` sütunları, `gg.aa.yyyy` tarih) iki açık deponun yükleme kodundan öğrendik; bu bilgi ilk gün Go/No-Go taramasında gerçek arşivle doğrulanacak.

**Arama sınırlılığı:** Bu tarama web araması, GitHub kod araması ve iki deponun belgelerinin okunmasıyla yapıldı. Spor bilimi dergilerindeki (ör. *IJSPP*, *Sports Medicine*) wellness anketi psikometrisi literatürü ayrıca taranmalı; muhtemelen genel olarak "öz-bildirim izleme ölçeklerinin güvenilirliği" konusunda çalışmalar vardır. Bizim katkımız bu veri seti ve bu sorular birleşimi.

## Spor bilimi literatürü: öz-bildirim izlemenin ölçüm sorunları

Bu bölüm, ilk taramadaki "arama sınırlılığı" notunu kısmen kapatmak için eklendi (11 Aralık 2026).

- **Saw, Main ve Gastin (2015), *Journal of Sports Science & Medicine* 14(1):137–146** — Sporcularla yapılan nitel görüşme çalışması (n = 30). Öz-bildirimde bilinçli yanlılık ("iyi görünme" veya "kötü görünme"), yaklaşık yarısının zaman zaman dürüst olmayan yanıt verdiğini kabul etmesi, cezaya dayalı uyum zorlamasının dikkatsiz doldurmaya yol açması, geriye dönük doldurma ve **"yanıt normalleşmesi" / anket yorgunluğu** (aynı yanıtları tekrar tekrar verme) tartışılıyor. Bunlar betimsel, nicel bir ölçüm değil.
- **Duignan ve ark. (2020), *Journal of Athletic Training* 55(9):944–953** — Takım sporlarında tek maddelik wellness ölçümleri ile antrenman yükü ilişkisi üzerine sistematik derleme. Uygulamada kullanılan özel ölçümlerin çoğunun ampirik geçerlilik ve güvenilirlik kanıtına dayanmadığını, en çok gözlemi olan çalışmalarda yükle ilişkinin önemsiz ile orta arasında kaldığını ve **eksik verinin nedenlerinin genellikle raporlanmadığını** belirtiyor; ölçüm özelliklerinin belirlenmesi gerektiği sonucuna varıyor.

**Konumlandırma:** Bu iki çalışmanın sorun olarak işaret ettiği şeyleri (yanıt normalleşmesi, ölçek kullanımı farkları, eksikliğin nedeni, ölçüm özellikleri) bu proje herkese açık, yayımlanmış bir veri setinde nicel ve tekrar üretilebilir biçimde ölçüyor. Projenin iddiası "ilk kez bu sorular soruluyor" değil, "bu sorular SoccerMon üzerinde açık kodla ve ön kayıtlı olarak ilk kez yanıtlanıyor (bulduğumuz kadarıyla)" şeklindedir.

**Doğrulama notu:** Yukarıdaki arXiv numaralı çalışmalar (SoccerGuard, DeepHit, imputasyon, latent memory states) bu projeyi değerlendiren bir araştırma ajanının raporundan alındı; makale metinleri bu belgeyi yazan tarafından ayrıca okunmadı.

## Güncelleme (11 Aralık 2026, gerçek veri sonuçlarından sonra)

Genişletilmiş literatür taraması `docs/literatur_ve_ozgunluk.md` içindedir. Öne çıkan değişiklikler:
- İlk taramada bulunmayan iki hakemli çalışma eklendi: **Long, Li, Zhang (2026, *PLOS ONE* e0358036)**, hazırlık düşüşü tahmini, zamansal ve sporcu gruplu doğrulama ile; **Liu ve Li (2026, *PLOS ONE* e0362663)**, oyuncu-içi yük–wellness ve alt ekstremite ağrısı, ön kayıtlı. İkincisi sıfır yük sorununu bizden önce belgelemiştir.
- Yukarıdaki "Doğrulama notu"ndaki arXiv çalışmaları artık kendi sayfalarından doğrulandı. Düzeltme: imputasyon çalışmasında (2610.41226) SoccerMon ekteki veri setlerinden biri olarak kullanılıyor.
- Ayrıca: Kulakou ve ark. (2022) hazırlık tahmini, Chatzidimitriou ve Tserpes (2026) dakika düzeyinde sakatlık, `Clement0242/athlete-data-governance` veri kalitesi ambarı ve diğer GitHub projeleri.
