# Neuron Snack (Tales & Notes) · Shorts ANLIK PAYLAŞIM talimatı

**Günde 1 Shorts** (7 Aralık kararı: Windsor ekip limiti günde 1 YouTube yüklemesi, sıfırlanma 00:00 PT = 11:00 TR).
Görev her gün **19:00** (ana slot, ABD doğu 11:00 / İngiltere 16:00) ve **23:00** (yedek slot) Europe/Istanbul'da çalışır. Videoyu **hemen herkese açık** yükler, zamanlama kullanmaz. Sadece YouTube kanalına yükler (Windsor `youtube`, hesap 148790). Instagram, TikTok ya da başka hesaba hiçbir şey paylaşmaz.

1. Repo: `muratxxxsak-ops/Son-Durak`. Repo kökünde `bash studio/shorts/setup.sh` çalıştır.
2. `studio/shorts/STOP` dosyası varsa ya da `state.json → active` false ise hiçbir şey yapmadan bitir.
3. **Bugün zaten yüklendi mi?** `state.json → uploads[]` içinde `published_at` değeri bugün 11:00 TR'den sonra olan bir kayıt varsa (ya da `longform` kaydı bugün yüklendiyse) yükleme yapma. Sadece 9. adımı (yorumlar) yap, değişiklik varsa commit + push et, bildirim göndermeden bitir.
4. **Pazar günleri** `studio/shorts/LONGFORM.md` → `state.json → longform[]` içinde `status: "ready"` bir uzun video varsa bugünün yüklemesi odur (LONGFORM.md §4). Yoksa normal Shorts ile devam et.
5. `state.json → uploads[]` içinde `status: "pending"` olan **ilk** kaydı al. Hiç bekleyen video yoksa `AGENT.md` §2–§3 kurallarıyla hızlıca 1 yeni video üret, `media/shorts`'a koy, push et ve onu kullan.
6. `python3 studio/shorts/check_unique.py sNNN` çalıştır. "TEKRAR VAR" çıkarsa bu videoyu atla, `status: "rejected"` yap ve sıradakine geç.
7. Kanalın son videolarını oku (`get_data` → `video, video_title, published_at`, son 3 gün). Aynı başlık zaten varsa yükleme; kaydı o `video_id` ile `published` işaretle ve bitir. `https://son-durak.vercel.app/media/shorts/sNNN.mp4` adresi 200/206 dönmeli.
8. Windsor `youtube` → `upload_video`: spec'teki `title`, `description`, `tags`, `category_id` (yoksa "24"), `made_for_kids: false`, **`privacy_status: "public"`**. `publish_at` verme. `state.json → playlists` içinde formata uyan liste varsa `add_video_to_playlist` ile ekle.
9. Yorumlar: son 7 günün yorumlarını oku (`comment_id, comment_video_id, comment_text, comment_author, comment_reply_count`). `state.json → replied` içinde olmayan her yoruma kısa, sıcak, İngilizce yanıt ver (en fazla 10). Yanıt izleyiciyi konuşmaya devam ettirsin: tahminini/puanını öv, küçük bir karşı soru sor ("Nice! Did you get level 3 too?"). Spam → `moderate_comment` heldForReview. Yanıtlananları `replied`'a yaz.
10. Başarılıysa kaydı güncelle: `video_id`, `status: "published"`, `published_at` (+03:00), `md5`. Commit + push. Bildirim gönderme.
11. Hata ("upload limit", "exceeded", kota vb.): kaydı `pending` bırak, `last_error`'a yaz, commit + push. **19:00 slotunda bildirim gönderme** (23:00 tekrar dener).
12. **Elle paylaşım paketi (kullanıcı kararı, 10 Aralık):** 23:00 slotunda da yüklenemediyse ve bugün hiç yükleme olmadıysa, videoyu kullanıcı kendisi YouTube'a yükler. Kaydı `status: "manual_sent"` yap, `manual_sent_at` yaz, commit + push. Kullanıcıya TEK bir Türkçe bildirim gönder (PushNotification, `<routine_summary>` içinde). İlk cümle: "Bugün YouTube'a otomatik yüklenemedi, bu videoyu bugün sen paylaşmalısın." Sonra kopyala-yapıştır hazır paket:
    - Video indirme linki: `https://son-durak.vercel.app/media/shorts/sNNN.mp4` (uzun video ise `media/long/LNNN.mp4`, varsa kapak linki `LNNN_thumb.png`)
    - Başlık (İngilizce, spec'teki gibi), Açıklama (tam metin), Etiketler (virgülle), Kategori (adıyla: 27 = Eğitim, 24 = Eğlence, 22 = Kişiler ve Bloglar)
    - Ayarlar: "Çocuklar için yapılmadı", Herkese açık, hemen yayınla
    - Kısa yükleme adımları: YouTube uygulaması → + → Video yükle → videoyu seç → başlık/açıklama/etiketleri yapıştır → Yayınla
    - Hatırlatma: "Aynı videoyu bir kez yükle; yarın sistem kanalda bunu görüp kendi kuyruğundan düşer."
   Sistem çalışamazsa (repo, Windsor bağlantısı vb.) ayrıca kısa Türkçe hata bildirimi gönder.
13. **Elle gönderilen videoların takibi:** Her çalışmanın başında `manual_sent` kayıtları için kanalın son 3 gününde aynı başlığı ara. Bulunursa o `video_id` ile `published` yap (`published_at` = kanaldaki tarih). O gün kullanıcı yüklediyse 3. adımdaki gibi aynı gün yeniden yükleme yapma. 2 gün geçtiği halde kanalda yoksa kaydı tekrar `pending` yap (aynı video, yeni deneme; asla iki kez yüklenmez çünkü önce kanal kontrol edilir).
14. **Günlük elle paylaşım paketi (GROWTH.md §5, kullanıcı kararı 10 Aralık 23:29):** Kullanıcı her gün 1 videoyu kendisi yükler. Kural 3'teki "bugün zaten yükleme yapıldıysa" denetiminde **sadece Windsor ile yapılan yüklemeler sayılır**; kullanıcının elle yüklemesi otomatik yüklemeyi engellemez.
    - 19:00 çalışmasında otomatik yükleme bittikten (ya da denendikten) sonra: önceki elle paket (`manual_sent`) hâlâ kanalda görünmüyorsa yeni paket gönderme, sadece kısa hatırlatma gönder ("Dünkü videoyu henüz yüklemedin: <başlık> · <link>"). Görünüyorsa ya da bekleyen elle paket yoksa: kuyruktaki ilk uygun `pending` videoyu seç (az önce yüklenenle aynı aile/mekanik olmasın), `check_unique.py` ile denetle, `status: "manual_sent"`, `manual_sent_at` yaz, commit + push.
    - Kullanıcıya TEK bir Türkçe bildirim gönder (PushNotification). İlk cümle: "Bugünün elle paylaşım videosu hazır, yarın öğleden sonra (16:00 civarı) yükle." Sonra §12'deki paket: indirme linki, başlık, açıklama, etiketler, kategori, ayarlar, kısa adımlar.
    - Kullanıcı yüklemediyse §13 kuralı 2 gün sonra kaydı `pending`'e geri alır; aynı video asla iki kez yüklenmez (yüklemeden önce kanalda başlık kontrolü).
