# Apartman 13 · Instagram Reels görevi

Her gün 09:00 ve 21:00'de (Europe/Istanbul) çalışır, günde 2 bölüm (kullanıcı kararı, 8 Aralık: Windsor kotası YouTube'a kalsın diye 3'ten 2'ye indirildi). Her çalışmada **tek bir bölüm** paylaşır.

- Hesap: **sadece** `keddyyy_mz` (Windsor instagram hesap id: `17841400481672218`). `murat250sr1` veya başka hiçbir hesaba paylaşma. TikTok'a paylaşma.
- Sıra: Instagram 1. bölümden başlar ve kendi sırasıyla ilerler (YouTube'un gerisinden gelebilir).

## Adımlar
1. Repoyu güncelle (`git pull`). `studio/apt13/LOCK` olsa bile bu görev çalışır (sadece hazır videoyu paylaşır).
2. `state.json → instagram` oku. `N = next_ep`. `N > 40` ise hiçbir şey yapma.
3. Çift paylaşım kontrolü: `instagram.posts[]` içinde `ep == N` varsa paylaşma; `next_ep`'i düzelt ve çık. Ayrıca Windsor instagram verisinden (get_fields → son 3 günün medya başlıkları/caption'ları) "N. Bölüm" geçen bir Reels var mı bak; varsa onu kaydet, tekrar paylaşma.
4. Video: `https://son-durak.vercel.app/media/apt13/apartman-13-bolum-NN.mp4` 200 dönmeli. Dönmüyorsa paylaşma, bu slotu atla (bölüm bir sonraki çalışmada paylaşılır) ve kullanıcıya bildirim gönder.
5. Caption: İlk satır `Apartman 13 · N. Bölüm: <Başlık>`. Sonra YouTube'daki o bölümün açıklamasının özet kısmı (yoksa `bNN/senaryo.txt`'ten 2–3 cümle, spoiler yok). Sonra "Her gün 09:00 ve 21:00'de yeni bölüm." ve en fazla 5 hashtag: #apartman13 #korku #korkuhikayeleri #gerilim #reels
6. Windsor `instagram` → `create_video_post` (account `17841400481672218`): `video_url`, `caption`, `share_to_feed: true`, `is_ai_generated: true`.
7. Dönen media id'yi `instagram.posts[]` içine `{ "ep": N, "media_id": "...", "posted_at": "<ISO saat>" }` olarak ekle, `next_ep = N + 1`. Commit + push.
8. Hata olursa aynı bölümü tekrar deneme; sadece bir kez yeniden dene, olmazsa kullanıcıya bildirim gönder. Başarılı normal paylaşımlarda bildirim gönderme.
