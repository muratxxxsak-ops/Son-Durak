# Neuron Snack · BÜYÜME PLANI — ÜRETİM VE PAYLAŞIM GÖREVLERİ BUNU HER GÜN UYGULAR

> **22 Aralık 2026 · KULLANICI KARARI: TAM YARATICI SERBESTLİK, ONAY YOK (en üstteki kural, aşağıdaki her şeyden önce gelir).** Kullanıcının sözü: "Yeni videolar için onayımı istemene gerek yok, sen incele bak sonrasında paylaş. İstediğin zaman konsepti değiştirebilirsin, farklı tarzlarda yapabilirsin, sana kalmış. Benim senden tek istediğim abone ve izlenme."
> - **Kullanıcıya onay sorma.** Yeni videolar, yeni formatlar, konsept/tarz değişiklikleri, kuyruk sırası ve main'e merge için kart ya da soru yok. Üretim görevi videoları kendisi inceler (`engine.py --still` kareleri, `check_unique.py`, süre, yazı taşması, okunabilirlik, doğru bilgi) ve geçenleri doğrudan main'e push edip kuyruğa koyar. Geçmeyeni düzeltir ya da atar.
> - **Tek ölçüt abone ve izlenme.** §A'daki oranlar, formatlar, seriler ve görsel stil başlangıç noktasıdır, kural değildir: veri (abone/1.000 izlenme, izlenme, retention, `yt_api.py stats`) daha iyisini gösteriyorsa karışımı, konsepti ve tarzı değiştir; yeni türler dene. Gerekçeyi REPORT.md'ye yaz, kullanıcıya sabah özetinde tek satırla bildir.
> - **Paylaşım sıklığı** da bu kapsamda: günde 2 ile başlandı; veri video başına izlenmenin düşmediğini gösterirse 3'e, sonra 4'e çıkarılabilir (paylaşım görevine yeni slot gerekiyorsa raporda belirt). Onay gerekmez, bildirim yeterli.
> - **Paylaşım saatleri de serbest (kullanıcı, 22 Aralık 14:11 TR):** "a dan z ye tüm kontroller sende istediğini yap paylaşım zamanlarını bile kafana göre ayarlayabılırsın ne istersen". Şu an 19:00 ve 23:00 TR (ABD doğu 11:00 ve 15:00). Veri (ilk 24 saat izlenmesi, ülke dağılımı) başka saatlerin daha iyi olduğunu gösterirse üretim görevi yeni saatleri gerekçesiyle REPORT.md'ye ve `state.json → slots_local`'a yazar; zamanlanmış görevi güncelleyebiliyorsa saatleri kendisi değiştirir, yapamıyorsa sabah özetinde belirtir. Onay gerekmez.
> - **Değişmeyen sınırlar (serbestlik bunları kapsamaz):** sadece bu YouTube kanalı; sahte etkileşim, satın alınmış abone, sub4sub, teşvikli abonelik yok; başkasının videosu/müziği/görüntüsü yok (sadece format fikri); uydurma istatistik ve yanlış bilgi yok; aynı video asla iki kez yüklenmez; kanaldaki videolar silinmez; YouTube politikalarına uyulur; studio/apt13'e dokunulmaz.

> **21 Aralık 2026 güncellemesi (kullanıcı onayı, bu dosyada en üstteki kural geçerli):** Kullanıcı: "abone ve izlenme odaklı olmamız lazım, daha çok ve daha hızlı abone kasmamız gerek." Tüm otomasyon artık tek projeden yönetiliyor (üretim, paylaşım, yorum görevleri). Aşağıdaki **§A–§F** eski bölümlerle çelişirse **§A–§F geçerlidir**. Gerekçe: 21 Aralık kanal incelemesi (retention eğrileri, format bazlı abone kazancı).

## §A. İçerik karışımı (yeni)
- **%60 · Göz/dikkat (abone getiren aile):** oddone, gizli harf/sayı, spotdiff, illusion, shellgame, shadow, stroop, tangle ve bu aileden yeni varyantlar. 13 abonenin çoğu bu aileden geldi (s006 oddone 3.068 izlenme +5 abone).
- **30 Aralık: yarışlar PARK EDİLDİ** (son üçü 738–1.000 izlenme, s026 ve s027 0 abone, s030 analytics henüz yok; REPORT 2026-12-30). Karışım şimdilik ~%90 göz/dikkat, %10 deneme. Eski oran:
- **%30 · Renk Yarışları:** sadece tutan mekanikler (territory, escape, lastball, marblerace, sumo ve yeni mekanikler). **Plinko park edildi** (≤568 izlenme).
- **%10 · Deneme:** haftada en fazla 1 yeni tür.
- Kuyruk sırası: göz/dikkat → göz/dikkat → yarış → … (aynı format art arda gelmez).

## §B. Retention kuralları (her yeni video, zorunlu)
- **Aksiyon 0. saniyede başlar.** Bulmaca/yarış ilk karede ekranda ve hareket halinde olur. Sesli giriş (`hook_say`) **en fazla 6 kelime / 1,5 sn** ve aksiyonun ÜSTÜNE konuşulur; giriş bitene kadar beklenmez. Neden: yarışlarda izleyicinin ~%30'u 4–7. saniyede, sesli giriş bitip yarış başlarken çıkıyor.
- **Kapanış kartı yok.** Son 3 saniyedeki "Tomorrow / Subscribe" ekranı kaldırıldı (`race_overlay` artık `end_card: true` verilmedikçe çizmez). Cevap/kazanan gösterildikten en geç **1 sn** sonra video ilk kareye döner. Neden: son ~%12'de izleyicinin üçte biri çıkıyordu ve döngü bozuluyordu.
- Süre **18–30 sn** (ideal 20–25).
- Bonus soru kalabilir ama ayrı bir ekran olarak değil, son seviyenin cevabıyla aynı karede, alt şeritte.

## §C. Abone ve bağlılık mekanikleri (her video)
1. **Seviye sistemi:** göz/dikkat videoları 3–5 seviyeli olur, etiketler büyük: "LEVEL 1 · EASY" → "LEVEL 5 · IMPOSSIBLE". Ekranda sürekli "SCORE ?/N" sayacı. Başlık ve açıklama skor yorumuna çağırır ("Comment your score /5").
2. **Numaralı günlük seri:** göz/dikkat videoları "Brain Test Day N" serisidir (`state.json → brain_day`, her yayında +1; başlangıç 1). Başlık kalıbı: `<merak kancası> · Brain Test Day N` (40–70 karakter). Yarışlar "Color Race #N" olarak kalır ama başlıkta numara sona gelir, kanca öne.
3. **Yarına bağ:** son seviyede, alt şeritte küçük yazı: "Day N+1 is harder · Subscribe" (ayrı ekran değil, en fazla 1,5 sn).
4. **Merak boşluğu:** bonus sorunun cevabı videoda verilmez; ertesi günün videosunda ilk seviyede üst şeritte "Yesterday's bonus: B ✓" olarak gösterilir (`state.json → bonus_pending`).
5. **Snack Squad (izleyici anma, kullanıcı fikri 21 Aralık):** Davet her videoda **3 yerde görünür** olur: (a) videoda alt şerit, oyunu kapatmadan, iki kez (ilk 3 sn ve son seviyede, her biri ~2,5 sn): "Comment 👋 to join the Snack Squad · your name in tomorrow's video!"; (b) açıklamanın **ilk satırı**: "👋 Comment 👋 to join the Snack Squad, your name appears in tomorrow's video!"; (c) isimlerin gösterildiği videoda şeridin altında küçük yazı: "Want your name here? Comment 👋". Yorum görevi **sadece katılmak isteyenlerin** (yorumunda 👋 olan ya da "squad", "add me", "my name", "join" gibi açıkça isteyen) görünen adlarını `state.json → squad[]` içine `{name, date, used:false}` olarak ekler (aynı ad bir kez; günde en fazla 40). Üretim görevi ertesi günün **ilk** videosunda, 1. seviyenin üstünde 2–3 sn'lik şerit koyar: "Welcome to the Snack Squad: Ali · Mia · Kenji …" (1–6 ad sabit, fazlası kayan yazı; en fazla 40 ad). Kullanılan kayıtlar `used:true` olur. Kurallar: sadece görünen ad (@ işareti, link, e-posta, kişisel bilgi yok); uygunsuz/spam/reklam adı kullanılmaz; **abonelik şartı konmaz** ("Subscribe and we'll show your name" denmez; YouTube teşvikli abone kuralı). Squad boşsa şerit konmaz. Eski `shoutouts[]` alanı yerine `squad[]` kullanılır.
6. **Abone kartı:** ortadaki 2,4 sn'lik `sub_nudge` kalır; en heyecanlı ana (son seviyeye giriş / yarışın ortası) konur, oyunun önemli yerini kapatmaz.
7. **Uydurma istatistik yasak:** "only 3% can find it" gibi oranlar kullanılmaz (doğrulanamaz). Yerine "Level 5 is IMPOSSIBLE", "Can you beat level 5?" gibi iddiasız kancalar.
8. **Kanal açıklaması ve oynatma listeleri:** Windsor kanal açıklamasını değiştiremiyor ve oynatma listesi oluşturamıyor. Kullanıcı listeleri ("Brain Test Daily", "Color Race") oluşturursa id'leri `state.json → playlists`'e yazılır ve paylaşım görevi her videoyu listesine ekler.

## §D. Uzun videolar şimdilik DURDURULDU
- L001–L003 toplam ~25 izlenme aldı. Kanal 300 aboneye ulaşana kadar uzun video üretilmez ve yüklenmez. **Pazar günleri de Short yüklenir.** Cumartesi uzun video üretimi yapılmaz.
- 300 abonede: en iyi Shorts'ların derlemesi ("Brain Test Marathon") olarak yeniden değerlendirilir.

## §E. Ölçüm
- YouTube Analytics 2–3 gün geriden gelir. **Format skorları ve "en iyi/en kötü" kararları sadece 72 saatten eski videolarla** yapılır; daha yeni videolar için "analytics henüz yok" yazılır, sorun olarak raporlanmaz.
- Raporda her gün: abone (`subscriber_count`), son 7 gün abone kazancı, formata göre abone/1.000 izlenme. Ana metrik **abone/1.000 izlenme**, ikinci metrik engaged/views.

## §F. Yorumlar
- Yorumlara **sadece yorum görevi** cevap verir. Üretim ve paylaşım görevleri cevap yazmaz.
- Abone daveti en fazla her 4 cevapta 1 kez. Diğer cevaplar izleyiciyle sohbet eder (skor sor, seviye sor).

---

## (Eski plan, 10 Aralık — §A–§F ile çelişmeyen kısımları geçerli)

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
