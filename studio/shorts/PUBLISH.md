# Tales & Notes · Shorts ANLIK PAYLAŞIM talimatı (her slot)

Bu görev her gün 13:00, 16:00, 19:00, 22:00, 01:00 ve 04:00'te (Europe/Istanbul) çalışır. Her çalışmada **tek bir video** paylaşır, videoyu **hemen herkese açık** yükler ve zamanlama kullanmaz. Sadece YouTube "Tales & Notes" hesabına yükler (Windsor `youtube`, hesap 148790). Instagram, TikTok ya da başka hesaba hiçbir şey paylaşmaz.

1. Repo: `muratxxxsak-ops/Son-Durak`. Repo kökünde `bash studio/shorts/setup.sh` çalıştır.
2. `studio/shorts/STOP` dosyası varsa ya da `state.json → active` false ise hiçbir şey yapmadan bitir.
3. `state.json → uploads[]` içinde `status: "pending"` olan **ilk** kaydı al.
   - Hiç bekleyen video yoksa: `AGENT.md` §2–§3 kurallarıyla hızlıca **1 yeni video** üret, `media/shorts`'a koy, push et ve onu kullan.
4. `python3 studio/shorts/check_unique.py sNNN` çalıştır. "TEKRAR VAR" çıkarsa bu videoyu atla ve `status: "rejected"` yap. Sıradaki bekleyen videoya geç; o yoksa yeni bir video üret.
5. Aynı videoyu iki kez yüklememek için kanalın son videolarını oku (`get_data` → `video, video_title, published_at`, son 3 gün). Aynı başlık zaten varsa yükleme. Kaydı `video_id` ile işaretle ve bitir.
6. `https://son-durak.vercel.app/media/shorts/sNNN.mp4` adresinin 200 ya da 206 döndüğünü kontrol et.
7. Windsor `youtube` → `upload_video` çağrısını spec'teki bilgilerle yap: `title`, `description`, `tags`, `category_id` (spec'te yoksa "24"), `made_for_kids: false`, **`privacy_status: "public"`**. `publish_at` verme.
8. `state.json → playlists` içinde videonun formatına uyan bir oynatma listesi varsa `add_video_to_playlist` ile ekle.
9. Yorumlar: son 7 günün yorumlarını oku (`comment_id, comment_video_id, comment_text, comment_author, comment_reply_count`). Yanıtlanmamış yorumlara kısa, sıcak ve videonun dilinde yanıt ver (`reply_to_comment`, bu çalışmada en fazla 8). Spam varsa `moderate_comment` → heldForReview yap. Yanıtlanan comment_id'leri `state.json → replied` listesine yaz.
10. Başarılı olursa kaydı güncelle: `video_id`, `status: "published"`, `published_at` (şu anki saat, +03:00), `md5`. Sonra commit + push et. Normal başarılı paylaşımda bildirim gönderme.
11. "exceeded the number of videos" ya da başka bir hata gelirse kaydı `pending` bırak, `last_error` alanına yaz, commit + push et. Sıradaki slot tekrar dener. Bir günde 2. kez hata alındıysa kullanıcıya kısa bir Türkçe bildirim gönder (PushNotification).
