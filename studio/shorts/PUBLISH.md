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
11. Hata ("upload limit", "exceeded", kota vb.): kaydı `pending` bırak, `last_error`'a yaz, commit + push. **19:00 slotunda bildirim gönderme** (23:00 tekrar dener). **23:00 slotunda da yüklenemediyse** ve bugün hiç yükleme olmadıysa kullanıcıya kısa Türkçe bildirim gönder (PushNotification).
