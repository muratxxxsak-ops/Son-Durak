# Neuron Snack · Haftalık UZUN VİDEO talimatı (her cumartesi üretilir, pazar 19:00 yüklenir)

> **DURDURULDU (21 Aralık 2026, kullanıcı onayı, GROWTH.md §D):** Kanal 300 aboneye ulaşana kadar uzun video üretilmez ve yüklenmez.

Karar (7 Aralık, kanal yönetimi Claude'da): Shorts kanalı keşfettirir ama abone ve izlenme süresi uzun videodan gelir. Haftada 1 uzun video eklenir. Günlük yükleme hakkı 1 olduğu için pazar günü Shorts yerine uzun video yüklenir.

## 1. Neden bu format, bu süre
- 2026 verisi: uzun video izlenmesi yıllık +%76; YouTube'un önerdiği videoların ortalama süresi 80 dk'dan 40 dk'ya indi, en popüler videoların ortalaması ~28 dk (Little Dot, Metricool).
- Kanal yeni ve abonesi yok. Bu yüzden **pilot süre 8–15 dk**: üretimi doğrulanabilir, dosya 100 MB Windsor sınırına iyi kalitede sığar, izlenme oranı ölçülür. Ortalama izlenme yüzdesi %35'i geçerse süre kademeli olarak 20–30 dk'ya çıkar (yükleme sınırı aşılırsa bitrate düşürülür).
- Konu çatısı Shorts ile aynı: **merak / gizem / şaşırtıcı bilgi + izleyiciyi oyuna katma**. Shorts'tan uzun videoya köprü: her uzun videonun 1–2 bölümü ayrı Shorts'a da dönüşür ("Full story on our channel").

## 2. Seri sırası (her hafta bir sonraki, kullanılanlar `state.json → longform`)
**10 Aralık güncellemesi (GROWTH.md §4, veri: top yarışları ve illüzyonlar kazanıyor):** Yeni sıra (1) **Color Ball Tournament · Season 1** (16 renk eleme ağacı, 12–15 dk, sonuçlar simülasyondan, görüntü tamamen kodla), (2) **30 Optical Illusions That Break Your Brain** (12–15 dk), (3) **Color Ball Tournament · Season 2** (20 dk). Aşağıdaki eski liste bunlardan sonra, verilere göre kullanılır.

1. **10 Space Mysteries Scientists Still Can't Explain** (Wow! Signal, Tabby's Star, Oumuamua, Hubble tension, Fermi paradox, Great Attractor, fast radio bursts, dark matter; sadece belgelenmiş uzay olayları)
2. **The Ultimate Brain Test: 40 Puzzles, Illusions & Riddles** (oyun formatlarının uzun hali; TV'de ailece oynanır, bölüm sonlarında puan tablosu)
3. **Deep Ocean Mysteries** (belgelenmiş olaylar)
4. **50 Facts That Sound Fake But Are True** (her bilgi kaynaklı)
5. **History's Strangest Unsolved Mysteries**
Sonrası: verilere göre en iyi giden seri tipi tekrarlanır (ör. "Space Mysteries Part 2").

## 3. Üretim kuralları
- **Araştırma:** Her iddia WebSearch ile en az 1 güvenilir kaynaktan doğrulanır (NASA, ESA, üniversite, büyük yayın). Emin olunmayan bilgi kullanılmaz; açık sorular "still debated" diye söylenir. Kaynak listesi açıklamaya yazılır.
- **Metin:** Kendi cümlelerimiz, ~140 kelime/dk. İlk 30 sn: en çarpıcı gizem + "bu videonun sonunda en tuhafı" vaadi. Her bölüm 60–120 sn, bölüm başında soru, sonunda mini ters köşe. Ortada ve sonda tek kelimelik yorum çağrısı ("Which one do you think is aliens? Comment the number.").
- **Görüntü:** Tamamen kodla çizilir (yatay 1280×720, 24 fps). Her bölüm kendi şemasıyla: yıldız haritası, ışık eğrisi grafiği, zaman çizelgesi, ölçek karşılaştırması. Ekran 5–8 sn'de bir değişir (zoom, yeni etiket, sayaç). Stok video, indirilmiş görüntü, gerçek kişi görseli **yok** (PLAN.md §6). Snacky maskot köşede, bölüm geçişlerinde crunch sesi.
- **Ses:** edge-tts, sakin anlatıcı (`en-US-AndrewNeural` ya da `en-GB-RyanNeural`), hız −5%…0%. Arka planda prosedürel ambient müzik, konuşmanın altında −24 dB.
- **Şablon tuzağına düşme (YouTube Temmuz 2026 politikası):** Her uzun video farklı görsel dil, farklı yapı ve özgün araştırma içerir. Aynı şablona sadece metin değiştirip basılmaz.
- **Dosya:** `media/long/LNNN.mp4`, **< 95 MB**. Hedef bitrate = 95 MB × 8 / süre(sn) − 64 kbps ses; ffmpeg 2-pass libx264 `-preset veryfast`. 
- **Kapak (thumbnail):** `media/long/LNNN_thumb.png` (1280×720, büyük 3–4 kelime + tek güçlü görsel). Windsor kapak yükleyemiyor; kullanıcıya bildirimde "istersen Studio'dan kapak yükle" notu düşülür. Bu yüzden videonun ilk karesi de kapak kalitesinde tasarlanır.
- **Açıklama:** 2 cümle özet, bölüm zaman damgaları (00:00 …), kaynaklar, 3 hashtag. Kategori 27 (Education).

## 4. Yükleme (pazar, PUBLISH.md §4)
- **Kullanıcı kararı (10 Aralık):** İlk uzun video(lar)ı kullanıcı kendisi YouTube'a yükler. Video hazır olunca kullanıcıya PUBLISH.md §12'deki elle paylaşım paketi (indirme linki, kapak linki, başlık, açıklama + zaman damgaları + kaynaklar, etiketler, ayarlar, adımlar) gönderilir; kayıt `manual_sent` olur, takibi PUBLISH.md §13. Elle yüklemede Windsor'un 100 MB sınırı yoktur; yine de Vercel'de barındırılabilmesi için dosya makul boyutta tutulur.
- `state.json → longform[]` kaydı: `{id, title, status: "ready"|"published"|"rejected", file, md5, duration_s, video_id, published_at, chapters}`.
- Yükleme öncesi: aynı başlık kanalda var mı, md5 daha önce yüklendi mi kontrol et. Sonra `upload_video` (public, category 27, made_for_kids false). Başarılıysa `published` yap.
- Pazar günü yüklenemezse pazartesi 19:00 slotu uzun videoyu dener (Shorts bir gün bekler).

## 5. Ölçüm
- Yüklemeden 3 gün sonra: `views, average_view_duration, average_view_percentage, subscribers_gained`. REPORT.md'ye yaz. Kural: ort. izlenme %35+ → süreyi uzat; %20 altı → girişi kısalt, bölümleri hızlandır, sonraki konuyu değiştir.
