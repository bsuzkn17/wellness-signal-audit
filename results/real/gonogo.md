| Kontrol | Durum | Ayrıntı |
|---|---|---|
| 1_integrity | GEÇTİ | MD5 a3e86aeca611f77c9331a535eae00bf7 |
| 2_license | GEÇTİ | arşivde belge dosyası: yok; kayıt ve makale lisansı: CC BY 4.0 |
| 3_schema | GEÇTİ | sorunlar: yok; wellness oyuncu kümeleri aynı: True; tarih dizinleri aynı: True; tarihler tekil: True |
| 4_ranges | BELİRSİZ | fatigue: n=16992, min=1, max=5, ondalık=0, ölçek dışı=0; mood: n=16999, min=1, max=5, ondalık=0, ölçek dışı=0; readiness: n=16997, min=1, max=10, ondalık=0, ölçek dışı=0; sleep_quality: n=16994, min=1, max=5, ondalık=0, ölçek dışı=0; soreness: n=16999, min=1, max=5, ondalık=0, ölçek dışı=0; stress: n=16997, min=1, max=5, ondalık=0, ölçek dışı=0; sleep_duration: n=16981, min=1, max=12, ondalık=5437 (stres üst sınırı belgede çelişkili, elle değerlendir) |
| 5_counts | GEÇTİ | oyuncu=50 (makale 50), takımlar={'TeamA': 27, 'TeamB': 23}, wellness rapor günü=17008 (makale 17.002) |
| 6_scale_direction | BELİRSİZ | readiness: yön belgeli (PMData makalesi, aynı PmSys uygulaması: düşük = hazır değil, yüksek = her şeye hazır). 1-5 maddeler (fatigue, mood, sleep_quality, soreness, stress): yalnızca '3 normal, 1-2 altı, 4-5 üstü' belgeli, yön belirsiz. Veriden çıkarılmaz (analysis_plan.md D2). |

**Karar:** GO (kriter: 1, 3 ve 5 geçmeli)
