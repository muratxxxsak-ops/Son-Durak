# Apartman 13 · YouTube stüdyosu: günlük çalışma talimatı

> **DURDURULDU (5 Aralık 2026, kullanıcı isteği):** Apartman 13'e yeni YouTube yüklemesi yapılmaz. Zamanlanmış 21–30. bölümler yayına çıkar. Günlük görev artık `studio/shorts/AGENT.md`'yi uygular.

Bu dosya, her gün otomatik çalışan oturumun izlediği talimattır. Kanal: "Tales & Notes" (Windsor youtube hesap id: 148790). **Bu dizi Instagram'da sadece `keddyyy_mz` hesabında paylaşılır; o paylaşımları ayrı bir görev yapar (`INSTAGRAM.md`). Bu günlük YouTube görevi Instagram'a hiçbir şey paylaşmaz.**

## 0. Hazırlık
1. Repo: `muratxxxsak-ops/Son-Durak` (push erişimiyle ekle, klonla). Repo kökünde: `bash studio/apt13/setup.sh`
2. `studio/apt13/state.json`, `PLAN.md`, `REPORT.md` dosyalarını oku. Son iki bölümün `senaryo.txt` dosyasını oku (süreklilik için).
3. Windsor YouTube bağlantısını kontrol et (`get_connectors`). Bağlı değilse üretime yine devam et, yükleme adımını atla ve rapora yaz.

## 1. Kaç bölüm üretilecek
- **Kilit:** `studio/apt13/LOCK` dosyası varsa başka bir oturum bölüm üretiyor demektir. Bu durumda 2. ve 3. adımları (üretim ve yükleme) tamamen atla, sadece 4. ve 5. adımları yap.
- Önce bekleyenler: `state.json → youtube[]` içinde `video_id` boş (null) olan kayıtlar henüz yüklenmemiş bölümlerdir. Bunları bölüm sırasıyla 3. adımdaki gibi yükle. Kaydın `publish_at` saati geçmişse veya 1 saatten az kaldıysa, ondan sonraki ilk boş slota kaydır (sonraki kayıtları da sırayla kaydır). Yeni bölüm, her zaman listedeki son slottan sonraki slota gelir.
- Yayın saatleri her gün 09:00, 15:00, 21:00 (Europe/Istanbul).
- Hedef: yarının üç saati dolu olacak kadar bölümün zamanlanmış olması. `state.json → youtube[]` içinde en son `publish_at` hangi slotsa, ondan sonraki slotları sırayla doldur, ta ki yarın 21:00 dahil dolana kadar (en fazla 4 bölüm/çalışma).
- Bölüm 40'tan sonra yeni bölüm üretme; sadece analiz ve yorum adımlarını yap.

## 1b. Hazır senaryolar (Aralık 2026 güncellemesi)
- 7–40. bölümlerin senaryo, sahne ve boşluk dosyaları (`bNN/senaryo.txt`, `stage.py`, `gaps.json`) **zaten yazıldı**. Yeniden yazma.
- `state.json → youtube[]` içinde 40 bölümün hepsinin yayın saati belli. `video_id` boş olanlar henüz YouTube'a yüklenmemiş.
- Her çalışmada: `video_id` boş olan ilk bölümden başla. `media/apt13/apartman-13-bolum-NN.mp4` yoksa `bash make.sh bNN` ile üret (birkaç kare kontrol et), media'ya kopyala, push et, yükle. YouTube "exceeded the number of videos" hatası verene kadar sırayla devam et; hata gelince yüklemeyi bırak (ertesi gün devam edilir) ama sıradaki 3–4 bölümün videosunu yine de üretip push et.
- Yayın saati geçmiş ya da 1 saatten az kalmış bir bölümün `publish_at`'ını ilk boş slota kaydır ve sonrakileri de sırayla kaydır.

## 2. Bölüm üretimi (her bölüm N için, klasör `bNN`)
1. **Senaryo** `bNN/senaryo.txt`: ilk satır `# APARTMAN 13 · N. Bölüm "Başlık"`. Sonra `ETİKET|Konuşan|metin` satırları. Konuşan değeri voices.py'deki anahtarlardan biri olmalı (N, Kerem, Elif, Deniz, Ali, Husnu, Nermin, Emir, Saadet, KeremX, Kiraci).
   - 12–16 satır, toplam 1:30–2:00 dk. Anlatıcı en fazla satırların yarısı; gerisi diyalog.
   - PLAN.md'deki o bölümün olayını işle, önceki bölümlerle tutarlı ol, sonu bir soru veya sarsıntıyla bitsin.
   - Sadece Türkçe; kısa, doğal cümleler. Kan/vahşet yok.
2. **Boşluklar** `bNN/gaps.json`: `{"start": 3.5, "<satır no>": 1.2, ..., "tail": 4.0}` (dramatik duraklamalar).
3. **Sahne** `bNN/stage.py`: b04–b06'daki `stage.py` dosyalarını şablon al. `EPNO, TITLE`, `stage(t)` → `(img, fx, fy, zoom)`, `STING1`, `STING2`, `TENSE0`, `FLICK`, `SFX` (knock/motor/ding/creak/breath/tap/fire). Konuşan karakter kolunu kaldırsın (`talk([...])`), sahneler satır sınırlarında değişsin.
4. **Yapım**: `bash make.sh bNN` (studio/apt13 içinde). Sonra kontrol: `mkdir -p /tmp/cs && cd bNN && python3 ep.py still 2 10 20 35 50 65 80 95` ve görüntüyü aç; karakterler üst üste, yazı taşması, boş kare varsa düzelt ve yeniden yap.
5. Çıktıyı `media/apt13/apartman-13-bolum-NN.mp4` olarak kopyala (100 MB altı olmalı).
6. `state.json → rendered_through` güncelle.

## 3. Yayına alma
1. Değişiklikleri commit + push et. `https://son-durak.vercel.app/media/apt13/apartman-13-bolum-NN.mp4` adresi 200 dönene kadar bekle (en fazla ~5 dk, 30 sn aralıklarla dene).
2. Windsor `youtube` → `upload_video`:
   - `video_url`: yukarıdaki adres
   - `title`: `Apartman 13 · N. Bölüm: <Başlık> #Shorts` (100 karakter altı)
   - `description`: 2–3 cümle merak uyandıran özet (spoiler yok) + "Her gün 09:00 · 15:00 · 21:00'de yeni bölüm." + en fazla 5 hashtag (#apartman13 #korku #korkuhikayeleri #gerilim #shorts gibi)
   - `tags`: 5–8 etiket, `category_id`: "24", `made_for_kids`: false
   - `privacy_status`: "private", `publish_at`: slot saati, ör. `2026-12-04T09:00:00+03:00` (YouTube o saatte herkese açık yapar)
3. Dönen video id'yi `state.json → youtube[]` içine `{ "ep": N, "video_id": "...", "publish_at": "...", "title": "..." }` olarak ekle.

## 4. Analiz ve bakım (her çalışmada)
1. `get_fields` ile youtube alanlarını doğrula, sonra son 14 günün video bazlı görüntülenme, beğeni, yorum, izlenme süresi, abone kazanımı verisini oku.
2. Yeni yorumlara kanal adına kısa, sıcak, spoiler vermeyen Türkçe yanıt ver (`reply_to_comment`). Hakaret/spam içeren yorumları `moderate_comment` → `heldForReview` yap. Günde en fazla 20 yanıt.
3. Yayından 48 saat geçmiş ve kanal ortalamasının yarısından az izlenen bir bölüm varsa başlığını daha merak uyandırıcı yap (`update_video_details`, sadece başlık). Aynı videoyu bir kez değiştir; değişikliği REPORT.md'ye yaz.
4. Oynatma listesi id'si `state.json → playlist_id` varsa yeni videoları ekle.

## 5. Rapor
1. `REPORT.md` en üstüne bugünün özeti: üretilen bölümler, zamanlanan saatler, toplam görüntülenme/abone değişimi, en iyi bölüm, yapılan değişiklikler, sorunlar.
2. state.json ve REPORT.md'yi commit + push et.
3. Kullanıcıya 3–4 satırlık Türkçe bildirim gönder (PushNotification).

## Kurallar
- Bu görev sadece YouTube'a yükler. Instagram paylaşımı yalnızca `INSTAGRAM.md` görevinin işidir ve yalnızca `keddyyy_mz` hesabına yapılır. `murat250sr1` Instagram hesabına, TikTok'a veya başka bir hesaba asla paylaşım yapma.
- Bir yükleme hata verirse aynı videoyu iki kez yükleme; önce kanaldaki son videoları oku.
- Takıldığın bir şey olursa durma: yapabildiğin kadarını yap, sorunu rapora yaz.
