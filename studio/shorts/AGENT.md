# Neuron Snack (eski adı Tales & Notes) · Viral Shorts stüdyosu: günlük ÜRETİM talimatı (her sabah)

> **21 Aralık 2026 (kullanıcı onayı):** Önce `GROWTH.md` §A–§F'yi oku; bu dosyayla çelişirse GROWTH.md §A–§F geçerli. Özet: %60 göz/dikkat, aksiyon 0. saniyede, kapanış kartı yok, seviye sistemi + "Brain Test Day N" serisi, Snack Squad (`state.json → squad`), bonus cevabı ertesi gün (`bonus_pending`), uzun video yok (cumartesi üretim yok), skorlar sadece 72 saatten eski videolarla. **Bu görev yorumlara cevap YAZMAZ** (yorum görevi yazar).
> **Teknik (22 Aralık):** Göz/dikkat spec'lerinde `levels_mode: true` (giriş/kapanış ekranı yok, sayaç 0. saniyede başlar; `stroop`, `shadow`, `tangle`, `ghost`, `oddone`, `shellgame`, `vanish`, `where`, `pausepick`, `slowchange`, `dotmotion`, `spinodd`, `twins`, `eyelie`, `truesize` destekler, diğer göz formatları yeniden kullanılmadan önce eklenmeli). Ortak alanlar (`formats/common.py → series_overlay`): `brain_day`, `bonus_text`, `squad_invite: true` (şerit iki kez), `strip_y`, `prev_bonus` ("Last bonus answer" şeridi; örn. "9 blocks"; değeri kuyrukta ondan ÖNCEKİ Brain Test videosunun `bonus_answer`'ıdır, `bonus_pending` yalnızca kuyrukta önünde Brain Test yoksa kullanılır), `squad_names: [..]` (karşılama şeridi), `strip_first: [satır1, satır2]` (ilk şeritte Squad daveti yerine cevap çağrısı, 25 Aralık). `ghost` rakam yerine hayvan (`shape`) ya da harf (`letter`, bulunan harfler altta birikip gizli kelimeyi kurar) da gösterir. `pausepick` ve `pausestop` cevapsızdır: `brain_day`/`bonus_text` kullanılmaz, `loop_fade: 0` şart (yoksa sonda durdurulan kart bulanık çıkar); resimler `brand/emoji/`. `brain_day` videoya gömülüdür: kuyruk sırası değişirse numara için yeniden render gerekir. Yarışlar kazanandan 1,5 sn sonra biter (`win_tail`). Windsor kotası doluysa istatistik için `python3 yt_api.py stats` / `check` çalışır.


Bu dosyayı her gün otomatik çalışan oturum izler. Kanal: "Neuron Snack" (eski adı Tales & Notes) (Windsor `youtube` hesap id: 148790).
**Kullanıcı "dur" diyene kadar** her sabah günün videoları üretilir ve hazır bekletilir (`pending`). **Bu görev yükleme yapmaz.** Yayını ayrı "anlık paylaşım" görevi yapar: her slot saatinde sıradaki videoyu hemen herkese açık yükler (`PUBLISH.md`). Sadece YouTube'a yüklenir; Instagram, TikTok ya da başka hesaba hiçbir şey paylaşılmaz. Instagram görevi ayrıdır (`studio/apt13/INSTAGRAM.md`). Apartman 13'e yeni bölüm yüklenmez.

## 0. Hazırlık
1. Repo: `muratxxxsak-ops/Son-Durak` (push erişimiyle). Repo kökünde: `bash studio/shorts/setup.sh`
2. Oku: `studio/shorts/PLAN.md` (araştırma + kurallar), `state.json`, `REPORT.md`'nin en üstü.
3. `studio/shorts/STOP` dosyası varsa ya da `state.json → active` false ise: üretim ve yükleme yapma. Sadece analizi yap, raporla, bitir.
4. Windsor `get_connectors` ile youtube hesabını kontrol et.

## 1. Analiz (önce bu)
1. `get_data` (youtube) ile son 14 günün videolarını oku: `video, video_title, video_view_count, video_like_count, video_comment_count, published_at`. Varsa `views, average_view_percentage, engaged_views` de oku.
2. `state.json → uploads[]` kayıtlarını video id ile eşleştir. `stats` alanını güncelle (izlenme, beğeni, yorum, ölçüm tarihi).
3. Format bazında ortalama izlenmeyi, abone/1.000 izlenme, `engaged_views/views` oranını ve `average_view_percentage` değerini hesapla ve `state.json → format_scores` alanına yaz. Yayından **72 saat** geçmemiş videolar hesaba katılmaz (YouTube Analytics 2–3 gün geriden gelir; boş gelmesi hata değildir).
4. ~~Yorum yanıtı~~ (21 Aralık: kaldırıldı, yorumlara sadece yorum görevi cevap verir). Bunun yerine `state.json → squad` içindeki `used:false` kayıtlar ve `bonus_pending` bugünün ilk göz/dikkat videosunda kullanılır (GROWTH.md §C).

## 2. Günün planı (günde 1 yayın, 7 Aralık kararı)
- **ÖNCE `GROWTH.md`'yi oku ve uygula (10 Aralık, kullanıcı hedefi: 1000 abone + izlenme saati).** GROWTH.md ile bu bölüm çelişirse GROWTH.md geçerlidir: içerik karışımı %70 Renk Yarışları / %20 göz-dikkat / %10 deneme; explain, facts, chat, riddle, mindtrick, düz quiz park edildi ("her gün en az 2 öğren/merak videosu" kuralı kaldırıldı); numaralı seri ve abone çağrısı; uzun videoda Color Ball Tournament; raporda hedefe ilerleme.
- **Yönetim (7 Aralık akşam):** Kullanıcı kanalın bütün yönetimini Claude'a bıraktı. Hedef: izlenme ve abone artışı. Karar verirken veriye bak (format_scores, retention, yorumlar), kararını REPORT.md'ye gerekçesiyle yaz.
- **22 Aralık: günde 2 yükleme (kendi API'miz, `PUBLISH.md` üst blok).** Paylaşım görevi 19:00 ve 23:00'te birer video yükler. Bu görevin işi kuyrukta **6 bekleyen video** olmasını sağlamak: yeni video sayısı = 6 − `pending` sayısı (en az 2, en fazla 4). Analiz için Windsor yerine `python3 studio/shorts/yt_api.py stats --days 14` ve `recent --days 14` kullanılabilir. Sıklığı artırma kararı GROWTH.md'deki 22 Aralık kullanıcı kararına göre veriyle verilir (onay gerekmez, raporda bildir). Kuyruk 6 ya da daha fazlaysa en az 2 video üret; günün yeni format/varyant videosunu üret ve kuyruğun **başına değil, en iyi skorlu formatların arkasına** koy.
- **Kuyruk sırası performansa göre:** `format_scores`'a göre en iyi formatlar öne alınır (aynı format art arda gelmeden). İlk veri (7 Aralık): escape 1.150 izlenme / 11 beğeni; quiz 49; explain 3; chat 0. Yani "izle + tahmin et" (escape, count, illusion, oddone, stroop) formatları "dinle" (explain, chat, facts) formatlarından önce gelir, ta ki veri aksini gösterene kadar.
- **Kazanan formata yatırım:** Bir video kanal ortalamasının 3 katını geçerse, o formatın **farklı mekanikli** yeni varyantı (ör. escape: halka sayısı, yerçekimi, labirent, eliminasyon turnuvası) 2 gün içinde kuyruğa girer. Aynı video tekrar edilmez, mekanik değişir.
- ~~Cumartesi uzun video~~ (21 Aralık: durduruldu, GROWTH.md §D). Pazar günü de Short yüklenir.
- **Kullanıcının kesin kuralı: her video bir öncekinden farklı olacak, aynı video asla iki kez paylaşılmayacak.** Bu yüzden:
  - Bir format günde en fazla 1 kez kullanılır. Aynı format art arda gelmez, önceki günün son formatıyla da başlanmaz.
  - Aynı format tekrar kullanılırken **alt tarzı da değişir**: farklı konu/tema (ör. quiz: bilim → tarih → coğrafya → film), farklı mekanik (ör. escape: halka sayısı, top sayısı, yerçekimi, şekil, melodi), farklı tür (ör. chat: korku → komedi → gizem → romantik), farklı palet, arka plan, müzik, ses ve hız. Format + palet + arka plan + müzik kombinasyonu son 30 videoda kullanılmışsa kullanılmaz.
  - Kullanılmış soru, bilgi, hikâye, bilmece, seviye, kanca cümlesi ve başlık (`state.json → used` ve bütün `specs/`) asla tekrar kullanılmaz.
  - **Sadece İngilizce** (kullanıcı kararı). Sesler dönüşümlü kullanılır.
  - Hepsi aynı çatı altında: izleyiciyi oyuna katan merak/zekâ videoları (PLAN.md §5). İçerik sütunları PLAN.md §7'de: her gün en az 2 öğren/merak/gizem videosu (`explain` ya da `facts`). Bilgiler doğrulanır.
  - **Her gün en az 1 yeni format ya da büyük varyant** ekle (PLAN.md §2'deki listeden ya da araştırmadan çıkan yeni bir viral fikirden). `formats/<ad>.py` olarak yaz, `build/setup/draw/sfx` arayüzünü kullan. Yeni format o günün videolarından biri olur ve `state.json → formats`'a eklenir.
  - Haftada bir (pazartesi) WebSearch ile güncel viral Shorts trendlerine bak. Yeni fikirleri PLAN.md'deki "sıradaki formatlar" listesine ekle.
- En iyi performans gösteren formatlar (`format_scores`) diğerlerinden önce seçilir, ama yukarıdaki kurallar yine geçerlidir.
- İçerik kalitesi:
  - **İlk karede (0. saniye) kanca yazısı ekranda olmalı.** Boş ya da sıfırdan büyüyen açılış olmaz.
  - **Kurgu şablonu (kullanıcı, 7 Aralık): s015 `count` videosu örnek kurgudur.** Her yeni video PLAN.md §8'deki 6 adımlı kurguya uyar: soru üstte + meydan okumanın kendisi ortada + ipucu/ters köşe cümlesi altta (0. saniyede), ilerleme çubuğu, geri sayım, adım adım açılan cevap (sayaç + pop sesi + crunch), sonda yorumlara bırakılan bonus soru.
  - Video 15–35 saniye arası olmalı. Quiz en fazla 4 soru, oddone en fazla 3 seviye.
  - Başlık 40–70 karakter olmalı, aranabilir anahtar kelime + merak içermeli. Açıklamada 2–4 alakalı hashtag olmalı.
  - PLAN.md §5'teki algoritma kurallarına uy.
  - Sonda bir etkileşim çağrısı olmalı.
  - Bilgiler doğru olmalı. Emin değilsen o bilgiyi kullanma. Uydurma istatistik ("insanların %3'ü...") kullanma.
  - Kan, vahşet, hayvana eziyet ya da gerçek kişi taklidi olmaz.
  - **Özgünlük (kullanıcı kuralı):** Başkasının videosu, görüntüsü, müziği ya da metni asla kullanılmaz. Sadece format mantığı alınır. Neuron Snack imza stili korunur (PLAN.md §6: Snacky maskot, crunch sesi, pop altyazı, döngü, oyuna çağıran ton).
- Sesler: **VOICES.md'ye bak.** Varsayılan Kokoro (Apache-2.0, ticari serbest, yerel). Kullanıcının seçtiği 15 ses, dönüşümlü: `af_alloy`, `af_bella`, `af_jessica`, `af_nicole`, `am_adam`, `am_echo`, `am_liam`, `am_onyx`, `am_santa`, `bf_alice`, `bf_emma`, `bf_isabella`, `bm_daniel`, `bm_fable`, `bm_lewis`. Aynı sesi art arda kullanma. Spec'te `"voice": "af_heart"` yazman yeter. edge-tts (`en-US-AvaNeural` vb.) yalnızca Kokoro çalışmazsa yedek.

## 3. Üretim
1. Her video için `specs/sNNN.json` yaz. Numara: `state.json → next_id`. Spec içinde `title`, `description`, `tags` alanları da olmalı. Mevcut spec'leri örnek al.
2. Kontrol: `python3 engine.py specs/sNNN.json --still 1,5,10,...` çalıştır, `/tmp/cs/sNNN.jpg`'yi aç. Yazı taşması, okunmayan renk, boş kare, üst üste binme varsa düzelt.
3. Video üret: `python3 engine.py specs/sNNN.json`. 3 videoyu paralel çalıştırabilirsin.
4. Kopyala: `cp out/sNNN.mp4 ../../media/shorts/sNNN.mp4` (100 MB altında olmalı).
5. Commit + push. Ardından `https://son-durak.vercel.app/media/shorts/sNNN.mp4` adresinin 200/206 dönmesini bekle (30 sn aralıklarla, en fazla ~5 dk).

## 4. Kuyruğa ekleme (yükleme YOK)
- Her yeni video için `check_unique.py sNNN` çalıştır. Geçmezse içerik ve stili değiştir, yeniden üret.
- `state.json → uploads[]` sonuna şu kaydı ekle: `{id, video_id: null, status: "pending", format, lang, title, palette, music, voice, md5}`. Kullanılan soruları, bilgileri ve hikâyeyi `used` listesine ekle.
- Yüklemeyi `PUBLISH.md` görevi slot saatinde yapar.

## 5. Rapor
1. `studio/shorts/REPORT.md` en üstüne bugünün özetini yaz:
   - dün paylaşılan videolar (saat, format, dil, başlık, id) ve kuyruğa eklenen yeni videolar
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
