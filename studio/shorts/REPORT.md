# Tales & Notes · Viral Shorts raporu

## 2026-12-06 (sabah üretimi, 06:10)
- **Dün paylaşılan:** yok. s009 (chat) 5 Aralık 18:59, 21:59, 23:27 ve 6 Aralık 00:59, 03:59 slotlarında yüklenemedi (önce YouTube günlük yükleme sınırı, sonra Windsor'un günlük YouTube API kotası). Kanalda henüz yeni Shorts yok.
- **Analiz:** Yapılamadı. Windsor `get_data` 06:09'da da "daily YouTube API quota used up" döndü (Pasifik gece yarısı ≈ 11:00 TR sıfırlanır). `format_scores` boş kaldı, yorum yanıtı verilemedi. 13:00 paylaşım görevi kota açılınca hem yüklemeyi hem yorumları yapacak.
- **Kuyruk:** 10 video zaten bekliyordu (6'nın üstünde), bu yüzden sadece günün zorunlu yeni format videosu üretildi.
- **Yeni format: `stroop`** (renk-kelime refleks testi: "Say the COLOR, not the word", 3 seviye hızlanır, cevap tablosu, sonda "Which level broke your brain?"). `formats/stroop.py`.
  - s014 · stroop · electric/rays/pulse · Ava · 33,7 sn · "Stroop Test: Say the COLOR, Not the Word 🎨 Level 3 Is Brutal" · check_unique OK.
- **Bugünkü slotlar (sıra):** 13:00 s009 chat → 16:00 s012 explain → 19:00 s002 escape → 22:00 s007 quiz → 01:00 s004 facts → 04:00 s014 stroop. Yarına kalan: s008 illusion, s013 explain, s006 oddone, s010 riddle, s011 mindtrick.
- **Öğrenilenler:** Henüz veri yok. İlk ölçüm, ilk yüklemeden 24 saat sonra.
- **Güncelleme:** Kullanıcı kanalın YouTube kimlik incelemesine takıldığını fark etti ve inceleme için başvurdu. 06:40'ta kullanıcı yükleme yapabildiğini bildirdi (kuyruk dışı kendi videosunu elle paylaştı, kuyruk değişmedi). Windsor kotası ~11:00'de açılınca 13:00 slotu s009 ile devam eder.
- **Sorunlar:** Windsor YouTube API kotası gece boyunca dolu kaldı; tüm yayın akışı ~11:00'e kadar bekliyor. Kuyruk birikiyor (11 bekleyen); yükleme düzelmezse yarın yeni üretim yine sadece 1 yeni format olur.

## 2026-12-05 (akşam güncellemesi)
- **Kanal dili: sadece İngilizce** (kullanıcı kararı). Türkçe videolar s001, s003 ve s005 hiç yüklenmedi, kuyruktan çıkarıldı. Yerlerine İngilizce s007 (uzay quizi), s008 (balon illüzyonu) ve s009 (ters köşe mesaj hikâyesi) üretildi.
- **Algoritma araştırması** PLAN.md §5'e eklendi. Önemli noktalar: test kitlesi, izlendi/kaydırıldı oranı, tek kitle/dil, en kısa süre, döngü.
- **Motor iyileştirmeleri:** İlk karede kanca artık ekranda. Son 0,4 saniye ilk kareye geçiş yapıyor (döngü). Ses sonda yumuşak bitiyor. Kuyruktaki tüm videolar bu ayarlarla yeniden üretildi.
- **Paylaşım saatleri** ABD/İngiltere kitlesine göre değişti (İstanbul): 13:00 · 16:00 · 19:00 · 22:00 · 01:00 · 04:00.
- **Kuyruk:** s009 chat → s002 escape → s007 quiz → s004 facts → s008 illusion → s006 oddone.

## 2026-12-05 (kurulum)
- **Karar:** Apartman 13 YouTube yüklemeleri durduruldu. Zamanlanmış 21–30. bölümler 10–13 Aralık'ta yayınlanacak. Kanal günde 6 farklı Shorts'a geçti (TR/EN karışık, konu serbest).
- **Araştırma:** En çok izlenen 50 Shorts'un ortanca süresi 22 sn. Öne çıkan kurallar: sonuç önce gelir, görüntü konuşmadan önemlidir, sahne 2–3 sn'de bir değişir, döngü ve yorum çağrısı kullanılır. YouTube'un Temmuz 2026 politikası şablon/tekrar içeriği cezalandırıyor, bu yüzden her video farklı formatta yapılıyor. Ayrıntılar: PLAN.md.
- **Motor:** `engine.py` ve 6 format eklendi: quiz, escape (fizik yarışı), illusion (ardıl görüntü), facts, chat (mesaj hikâyesi), oddone (farklı olanı bul). Edge-tts kelime zamanlı altyazı veriyor. Müzik prosedürel, melodiler kamu malı.
- **İlk 6 video (hazır, media/shorts):** s001 TR quiz · s002 EN escape · s003 TR illüzyon · s004 EN facts · s005 TR korku mesajlaşma · s006 EN farklı olanı bul.
- **Yükleme:** Bugün Apartman 13 için 10 yükleme yapıldığından YouTube günlük sınırı doluydu, yeni videolar yüklenemedi. Günlük görev 11:07'ye alındı (kullanıcı daha erken istedi). 6 Aralık'ta bu 6 video sırayla ilk boş slotlara yüklenecek. Sınır o saatte açılmamışsa 45 dk arayla 16:00'ya kadar yeniden denenir.
