# Neuron Snack · BÜYÜME PLANI (10 Aralık 2026, kullanıcı hedefi) — ÜRETİM VE PAYLAŞIM GÖREVLERİ BUNU HER GÜN UYGULAR

**Kullanıcı (10 Aralık 23:24):** "Kanal senin, nasıl istersen öyle yap. Abone ve izlenme kas; 10 binlerce, yüz binlerce izlenme alacak duruma getir. Hedef 1000 abone ve izlenme saati. Hedefe ulaşana kadar devam et."

## 0. Hedef (YouTube İş Ortağı Programı)
- **1.000 abone** VE şunlardan biri:
  - **4.000 saat** herkese açık **uzun video** izlenme süresi (son 12 ay). Shorts izlenme süresi bu 4.000 saate **sayılmaz**.
  - ya da **10 milyon** geçerli Shorts izlenmesi (son 90 gün).
- Bu yüzden iki kol birlikte yürür: **Shorts = keşif ve abone**, **haftalık uzun video = izlenme saati**.
- Her sabahki raporda hedefe ilerleme yazılır: abone / 1000, uzun video izlenme saati / 4000, 90 günlük Shorts izlenmesi / 10M.
- Hedefe ulaşılınca kullanıcıya bir kez kutlama bildirimi gönderilir; kanal durmaz, büyümeye devam eder.
- **Hile yok:** satın alınmış izlenme/abone, bot, sub4sub, aynı videoyu yeniden yükleme yasak (kanal kapanır). Büyüme sadece içerikle.

## 1. Veri (10 Aralık): ne tutuyor
| aile | videolar | izlenme |
|---|---|---|
| Top yarışı / eleme (escape, lastball) | 2 | 1.294 · 1.208 |
| Göz yanılması (illusion) | 1 | 1.104 (12 beğeni, ilk 3 yorum) |
| Quiz | 1 | 77 |
| Explain / chat / count | 3 | 5 · 1 · 1 |
Sonuç: **"izle + renk seç + sonucu bekle"** ve **"gözünü kandıran görsel"** kitle buluyor. Dinlemeye dayalı (explain, facts, chat, riddle, mindtrick) ve düz quiz bulmuyor.

## 2. İçerik karışımı (yeni karar, veri değişene kadar)
- **%70 · Renk Yarışları (kazanan aile):** escape, lastball, plinko ve her hafta yeni bir fizik mekaniği. Fikir havuzu: misket yarışı pisti (rampalar, huniler), eleme turnuvası (16 renk → 1), yerçekimi tersine dönen arena, labirentten kaçış, yükselen su / lav kaçışı, dönen çoklu halkalar, bölünen toplar (her çarpışmada çoğalan), "son kalan kazanır" sumo halkası, kale kuşatması (toplar duvar yıkar), saat yönünde yarış pisti. Sonuçlar daima simülasyondan; sahte/önceden seçilmiş kazanan yok.
- **%20 · Göz ve dikkat:** illusion (farklı illüzyon türleri: negatif sonrası görüntü, renk sabitliği, hareket illüzyonu, boyut illüzyonu), oddone, stroop, count, spotdiff. Görsel ve sessiz izlenebilir olmalı.
- **%10 · Deneme:** her hafta en fazla 1 yeni tür denenir. 3 günde kanal ortancasının yarısına ulaşmayan tür park edilir.
- **Park edildi (şimdilik üretme):** explain, facts, chat/story, riddle, mindtrick, düz quiz. Kuyruktaki bu videolar `status: "parked"`. İleride veri değişirse geri alınır.
- Çeşitlilik kuralı aynen geçerli (kullanıcı kuralı): aynı video asla iki kez, aynı mekanik art arda iki gün yok, her videoda farklı seed/palet/arena/müzik. Renk Yarışları günlük olsa da **mekanik ve arena her gün değişir**.

## 3. Seri ve abone dönüşümü (her Renk Yarışı videosunda)
- **ABONE DAVETİ HER VİDEODA (kullanıcı, 12 Aralık: "insanları abone olmaya davet etmek lazım"; o gün 7 abone):**
  - Shorts: motor her videoya ortada (varsayılan %45, `sub_at`/`sub_y` ile ayarlanır) 2,4 sn'lik kırmızı "SUBSCRIBE" kartı koyar (`formats/common.py → sub_nudge`). `sub_text` formata göre: "New color race every day" / "New illusion every week" / "New brain test every day". Kart oyunun önemli yerini (cevap, skor, kazanan) kapatmamalı; stills ile kontrol et. İllüzyonda bakma süresinde değil, açıklamadan sonra.
  - Açıklamanın 2. satırı: "Subscribe so you never miss a race 🔔" (formata uygun sürümü).
  - Uzun videolar: her ara ekranda (kura, tur geçişleri) 5 sn'lik "SUBSCRIBE" kartı (`long_tournament.py → render_seg`), açıklamada "🔔 Subscribe for new ball races every week.", sonda abone çağrısı.
  - Yorum yanıtlarında uygun yerde "Subscribe so you can see if your color wins tomorrow!" gibi davet.
- **Numaralı seri:** "Color Race #N" (state.json → `race_no`, her yarışta +1). Başlık şablonu: `<merak kancası> · Color Race #N 🔴🔵🟢🟡` (40–70 karakter). Örn: "Only ONE Ball Escapes the Spinning Maze · Color Race #12".
- **0. saniye:** "PICK YOUR COLOR 👇" + renk sırası büyük yazıyla. Açıklamanın ilk satırı: "Comment your color BEFORE it starts! New race every day."
- **Son 2 saniye (döngüden hemen önce):** kazananın büyük gösterimi + "Tomorrow: Race #N+1 · Subscribe to see if your color wins" + Snacky. Döngü bozulmaz (son 0,4 sn ilk kareye geçer).
- **Skor tablosu:** Her yarışın kazanan rengi `state.json → race_wins` sayacına eklenir. Her 7. yarışta açılışta "Season leaderboard" gösterilir (izleyici "kendi renginin" serisini takip eder → abone sebebi).
- **Yorumlar:** Her paylaşımdan sonraki çalışmalarda yorumlara sıcak yanıt; "Your color won!" / "Red will get revenge in Race #N+1 😄" gibi seriyi besleyen yanıtlar. Günde en fazla 20.
- İllüzyon videolarında son ekran: "Follow for a new illusion every week" + soru ("What color did you see? 👇").

## 4. Uzun video (izlenme saati) — LONGFORM.md'nin yeni seri sırası
- Shorts'ta kanıtlanmış türün uzun hali: **"Color Ball Tournament"** (16 renk, eleme ağacı, gruplar, çeyrek final, yarı final, final; 12–20 dk). Bu tür izleyicinin sonuna kadar izlediği, uzun izlenme süreli bir tür (misket yarışı kanalları).
- Sıra: (1) Color Ball Tournament · Season 1 (12–15 dk) → (2) 30 Optical Illusions That Break Your Brain (12–15 dk) → (3) Color Ball Tournament · Season 2 (20 dk) → verilere göre.
- Her uzun video aynı haftanın Shorts'larında tanıtılır: Shorts açıklamasının sonuna "Full tournament on our channel 🏆".
- İlk uzun video(lar)ı kullanıcı kendisi yükler (10 Aralık kararı, PUBLISH.md §12 paketi).

## 5. Kuyruk ve sıra
- Paylaşım görevi `pending` olan **ilk** kaydı yükler; bu yüzden üretim görevi kuyruğu her sabah şu sıraya dizer: Renk Yarışı → göz/dikkat → Renk Yarışı → … (aynı mekanik art arda gelmez).
- **Günde 2 video (kullanıcı kararı, 10 Aralık 23:29):** Windsor günde 1 yükleme yapar (19:00). Kullanıcı her gün 1 videoyu da kendisi elle yükler. Paylaşım görevi her gün 19:00 çalışmasında, otomatik yüklemeden sonra kuyruktaki bir sonraki uygun videoyu (farklı aile/mekanik) `manual_sent` yapar ve kullanıcıya PUBLISH.md §14 paketini gönderir. Kullanıcı onu ertesi gün öğleden sonra (ABD sabahı, ~16:00 TR) yükler.
- Elle yüklenen videolar Windsor'un günlük hakkını kullanmaz; o gün kullanıcı yükleme yaptı diye otomatik yükleme atlanmaz.
- Üretim görevi bu yüzden günde 2–3 video üretir; kuyrukta en az 6 bekleyen video, bunların en az 4'ü Renk Yarışı olur.

## 6. Haftalık kontrol (her pazartesi raporu)
- Format aileleri: ortalama izlenme, beğeni/izlenme, yorum/izlenme, abone kazancı. En iyi mekanik bir sonraki haftanın ağırlığını alır.
- 7 gün üst üste kanal ortancası düşerse: kancayı, ilk kareyi ve başlık kalıbını değiştir (aileyi değil); REPORT.md'ye yaz.
