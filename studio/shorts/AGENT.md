# Tales & Notes · Viral Shorts stüdyosu: günlük çalışma talimatı

Bu dosyayı her gün otomatik çalışan oturum izler. Kanal: "Tales & Notes" (Windsor `youtube` hesap id: 148790).
**Kullanıcı "dur" diyene kadar** her gün 6 yeni Shorts üretilir ve YouTube'a zamanlanır. Sadece YouTube'a yüklenir; Instagram, TikTok ya da başka hesaba hiçbir şey paylaşılmaz. Instagram görevi ayrıdır (`studio/apt13/INSTAGRAM.md`). Apartman 13'e yeni bölüm yüklenmez.

## 0. Hazırlık
1. Repo: `muratxxxsak-ops/Son-Durak` (push erişimiyle). Repo kökünde: `bash studio/shorts/setup.sh`
2. Oku: `studio/shorts/PLAN.md` (araştırma + kurallar), `state.json`, `REPORT.md`'nin en üstü.
3. `studio/shorts/STOP` dosyası varsa ya da `state.json → active` false ise: üretim ve yükleme yapma. Sadece analizi yap, raporla, bitir.
4. Windsor `get_connectors` ile youtube hesabını kontrol et.

## 1. Analiz (önce bu)
1. `get_data` (youtube) ile son 14 günün videolarını oku: `video, video_title, video_view_count, video_like_count, video_comment_count, published_at`. Varsa `views, average_view_percentage, engaged_views` de oku.
2. `state.json → uploads[]` kayıtlarını video id ile eşleştir. `stats` alanını güncelle (izlenme, beğeni, yorum, ölçüm tarihi).
3. Format bazında ortalama izlenmeyi hesapla ve `state.json → format_scores` alanına yaz. Yayından 24 saat geçmemiş videolar hesaba katılmaz.
4. Yeni yorumlara kısa, sıcak, videonun dilinde yanıt ver (`reply_to_comment`, günde en fazla 20). Spam ya da hakaret içeren yorumları `moderate_comment` → `heldForReview` yap.

## 2. Günün planı (6 video)
- Slotlar (Europe/Istanbul): 08:00, 11:00, 13:00, 17:00, 19:00, 23:00. Hedef: şu andan en az 1 saat sonraki **ilk 6 boş slotu** doldurmak. `state.json → uploads[]` içinde dolu olan slotlar boş sayılmaz. Önce `pending` (yüklenememiş) videolar yüklenir, sonra yeni videolar üretilir. Bir çalışmada toplam en fazla 6 yükleme yapılır (bekleyenler dahil). Yeni video sayısı = 6 − yüklenen bekleyen sayısı.
- **Kullanıcının kesin kuralı: her video bir öncekinden farklı olacak, aynı video asla iki kez paylaşılmayacak.** Bu yüzden:
  - Bir format günde en fazla 1 kez kullanılır. Aynı format art arda gelmez, önceki günün son formatıyla da başlanmaz.
  - Aynı format tekrar kullanılırken **alt tarzı da değişir**: farklı konu/tema (ör. quiz: bilim → tarih → coğrafya → film), farklı mekanik (ör. escape: halka sayısı, top sayısı, yerçekimi, şekil, melodi), farklı tür (ör. chat: korku → komedi → gizem → romantik), farklı palet, arka plan, müzik, ses ve hız. Format + palet + arka plan + müzik kombinasyonu son 30 videoda kullanılmışsa kullanılmaz.
  - Kullanılmış soru, bilgi, hikâye, bilmece, seviye, kanca cümlesi ve başlık (`state.json → used` ve bütün `specs/`) asla tekrar kullanılmaz.
  - 3 Türkçe + 3 İngilizce, dönüşümlü.
  - **Her gün en az 1 yeni format ya da büyük varyant** ekle (PLAN.md §2'deki listeden ya da araştırmadan çıkan yeni bir viral fikirden). `formats/<ad>.py` olarak yaz, `build/setup/draw/sfx` arayüzünü kullan. Yeni format o günün videolarından biri olur ve `state.json → formats`'a eklenir.
  - Haftada bir (pazartesi) WebSearch ile güncel viral Shorts trendlerine bak. Yeni fikirleri PLAN.md'deki "sıradaki formatlar" listesine ekle.
- En iyi performans gösteren formatlar (`format_scores`) diğerlerinden önce seçilir, ama yukarıdaki kurallar yine geçerlidir.
- İçerik kalitesi:
  - Kanca ilk 2 saniyede olmalı.
  - Video 20–45 saniye arası olmalı.
  - Sonda bir etkileşim çağrısı olmalı.
  - Bilgiler doğru olmalı. Emin değilsen o bilgiyi kullanma. Uydurma istatistik ("insanların %3'ü...") kullanma.
  - Kan, vahşet, hayvana eziyet ya da gerçek kişi taklidi olmaz. Başka kanalların içeriği kopyalanmaz.
- Sesler (edge-tts): TR → `tr-TR-AhmetNeural` / `tr-TR-EmelNeural`. EN → `en-US-AndrewNeural`, `en-US-AvaNeural`, `en-US-BrianNeural`, `en-US-EmmaNeural`, `en-GB-RyanNeural`, `en-GB-SoniaNeural` (dönüşümlü).

## 3. Üretim
1. Her video için `specs/sNNN.json` yaz. Numara: `state.json → next_id`. Spec içinde `title`, `description`, `tags` alanları da olmalı. Mevcut spec'leri örnek al.
2. Kontrol: `python3 engine.py specs/sNNN.json --still 1,5,10,...` çalıştır, `/tmp/cs/sNNN.jpg`'yi aç. Yazı taşması, okunmayan renk, boş kare, üst üste binme varsa düzelt.
3. Video üret: `python3 engine.py specs/sNNN.json`. 3 videoyu paralel çalıştırabilirsin.
4. Kopyala: `cp out/sNNN.mp4 ../../media/shorts/sNNN.mp4` (100 MB altında olmalı).
5. Commit + push. Ardından `https://son-durak.vercel.app/media/shorts/sNNN.mp4` adresinin 200/206 dönmesini bekle (30 sn aralıklarla, en fazla ~5 dk).

## 4. Yükleme (Windsor `youtube` → `upload_video`, hesap 148790)
- `video_url`: yukarıdaki adres.
- `title`: 100 karakter altında, merak uyandıran, videonun dilinde, sonunda `#shorts`.
- `description`: 1–2 cümle + etkileşim sorusu + en fazla 5 hashtag (videonun dilinde).
- `tags`: 5–10 etiket.
- `category_id`: bilgi/quiz/illüzyon için "27" (Eğitim), diğerleri için "24" (Eğlence).
- `made_for_kids`: false, `privacy_status`: "private", `publish_at`: slot saati (ör. `2026-12-07T08:00:00+03:00`).
- **Yüklemeden önce zorunlu kontrol:** `python3 check_unique.py sNNN`. "TEKRAR VAR" çıkarsa o videoyu YÜKLEME. Spec'i değiştir (yeni içerik, yeni stil), yeniden üret, tekrar kontrol et. Çıkan md5'i upload kaydına `md5` olarak yaz.
- Dönen video id'yi hemen `state.json → uploads[]` içine yaz: `{id, video_id, publish_at, format, lang, title, palette, music, voice}`. Kullanılan soruları, bilgileri ve hikâyeyi `used` listesine ekle.
- "exceeded the number of videos" hatası gelirse yüklemeyi durdur. Bu çalışmada hiç video yüklenemediyse `send_later` (claude-code-remote) ile 45 dakika sonrasına bu oturuma "Bekleyen Shorts yüklemelerini tekrar dene" mesajı kur ve yeniden dene. Saat 16:00'ya (Europe/Istanbul) kadar bu şekilde tekrar dene; slotları o anki saate göre yeniden hesapla. Sonra bırak. Kalan videolar `pending` olarak kalır ve ertesi gün önce bunlar yüklenir. Aynı videoyu iki kez yükleme: hata alırsan önce kanaldaki son videoları oku.

## 5. Rapor
1. `studio/shorts/REPORT.md` en üstüne bugünün özetini yaz:
   - zamanlanan videolar (saat, format, dil, başlık, id)
   - yeni eklenen format
   - dünkü en iyi ve en kötü videolar, format skorları
   - bir sonraki gün için öğrenilenler (hangi kanca, süre ya da tarz daha iyi çalıştı)
   - sorunlar
2. `state.json`, `REPORT.md`, `specs/` ve yeni `formats/` dosyalarını commit + push et.
3. PushNotification ile kullanıcıya 3–4 satırlık Türkçe özet gönder.

## Kurallar
- Sadece YouTube "Tales & Notes" hesabı. Başka platform ya da hesap yok.
- Takılırsan durma: yapabildiğin kadarını yap ve sorunu rapora yaz.
- Kullanıcı "dur" derse: `studio/shorts/STOP` dosyasını oluştur ve `state.json → active=false` yap.
