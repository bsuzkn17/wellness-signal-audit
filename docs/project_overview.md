# What Does "I'm Tired" Measure? Auditing Daily Wellness Self-Reports in Elite Women's Football

**"Yorgunum" Ne Ölçüyor? Futbolcuların günlük wellness anketleri üzerine bir veri analizi**

Profesyonel futbol kulüplerinde oyuncular her sabah telefonlarından kısa bir anket doldurur. Yorgunluklarını, uyku kalitelerini ve sürelerini, kas ağrılarını, stres düzeylerini, ruh hallerini ve antrenmana ne kadar hazır hissettiklerini puanlarlar. Teknik ekipler bu puanlara bakarak antrenman yükünü ayarlar ve sakatlık riskini izler. Son yıllarda aynı puanlar, oyuncunun durumunu tahmin eden yapay zekâ modellerine de veri olarak verilmeye başlandı.

## Veri

Bu projede kullanılan veri, **SoccerMon** adlı açık bir veri seti. Norveç'teki Simula Research Laboratory araştırmacıları tarafından hazırlandı ve 2024'te *Scientific Data* dergisinde yayımlandı (Midoglu ve ark., 2024). Veri, Norveç kadınlar birinci liginden iki elit takımın 2020 ve 2021 sezonlarını kapsıyor. Bu sürede 50 oyuncunun PmSys adlı uygulamayla girdiği yaklaşık 17 bin günlük anket ile antrenman yükü kayıtlarını içeriyor. Oyuncular verilerinin açık yayımlanmasına onay vermiş. Veri CC BY 4.0 lisansıyla, kaynak gösterildiği sürece herkesin kullanımına açık.

## Bu veriyle yapılmış çalışmalar

Veri seti yayımlandığından beri üzerinde çeşitli çalışmalar yapıldı. Örneğin Long, Li ve Zhang (2026, *PLOS ONE*), oyuncunun ertesi gün hazırlık puanının düşüp düşmeyeceğini tahmin etmeye çalıştı. Liu ve Li (2026, *PLOS ONE*) oyuncu-içi yük sapmalarının ve yük–wellness etkileşimlerinin alt ekstremite ağrısıyla ilişkisini inceledi. Başka araştırmacılar da sakatlık tahmini için farklı yapay zekâ yöntemleri denedi. Bu çalışmaların çoğunun ortak noktası, anket puanlarını bir tahmin modelinin **girdisi** olarak kullanmaları; puanların ölçüm kalitesi (yanıt değişkenliği, eksik günlerin nedeni) genellikle ayrıca incelenmiyor. Ayrıntılı literatür taraması [`literatur_ve_ozgunluk.md`](literatur_ve_ozgunluk.md) dosyasındadır.

## Bu proje ne yapıyor?

Bu proje bir adım geriye gidip puanların ölçüm kalitesini sınıyor: **Bu puanlar gerçekte ne ölçüyor?**

- Oyuncular anketi günün durumuna göre mi dolduruyor, yoksa alışkanlıkla her gün benzer puanlar mı veriyor?
- Anketin doldurulmadığı günler rastgele mi, yoksa belirli durumlarda mı artıyor?
- Takım genelinde görülen bir ilişki, tek bir oyuncu için de geçerli mi?
- Bu puanlarla kurulan tahmin modellerinin başarısı, nasıl test edildiklerine göre ne kadar değişiyor ve "dünkü puanı tekrar et" gibi en basit tahminden gerçekten daha iyiler mi?

## Kime faydası var?

- **Kulüplerdeki performans analistleri ve antrenörler:** Hangi anket sorusunun gerçekten bilgi taşıdığını, hangisinin birçok oyuncuda neredeyse hiç değişmediğini görebilirler. Takım ortalamasına değil, oyuncunun kendi normaline bakmanın neden önemli olduğunu ve eksik anketlerin hangi durumlarda arttığını öğrenebilirler. Bir yapay zekâ ürününe karar verirken de sormaları gereken soruyu görürler: "Bu model basit bir ortalamadan daha mı iyi?"
- **Spor bilimi araştırmacıları:** Wellness anketlerinin güvenilirliği konusunda uzun süredir dile getirilen kaygıları, açık bir veri setinde sayılarla ve herkesin tekrarlayabileceği biçimde gösteren bir örnek bulurlar.
- **Veri bilimiyle uğraşanlar:** Bir modelin başarısının test yöntemine bağlı olarak nasıl olduğundan iyi görünebileceğini somut bir örnek üzerinden görürler.
- **Veri setini hazırlayan ekip:** Belgelerde eksik ya da çelişkili kalan noktalar için (ölçek yönünün yalnızca ekran görüntülerinde ve ikincil kaynaklarda bulunması, stres ölçeğinin aralığı, dinlenme günlerinin nasıl kaydedildiği gibi) bir sonraki sürümde işe yarayacak geri bildirim alır.

## Kaynaklar

- Midoglu, C. ve ark. (2024). A large-scale multivariate soccer athlete health, performance, and position monitoring dataset. *Scientific Data*, 11, 553. https://pmc.ncbi.nlm.nih.gov/articles/PMC11139986
- SoccerMon veri seti, Zenodo (CC BY 4.0). https://zenodo.org/records/10033832
- Long, H., Li, L. ve Zhang, L. (2026). *PLOS ONE*, 21(9), e0358036. https://journals.plos.org/plosone/article?id=10.1371%2Fjournal.pone.0358036
- Liu, Y. ve Li, H. (2026). *PLOS ONE*, 21(11), e0362663. https://pmc.ncbi.nlm.nih.gov/articles/PMC13766280
