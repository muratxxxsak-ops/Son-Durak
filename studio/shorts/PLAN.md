# Tales & Notes · Viral Shorts planı (5 Aralık 2026)

Apartman 13 dizisinin yeni bölüm yüklemesi durduruldu. Zamanlanmış 21–30. bölümler 10–13 Aralık'ta kendi saatlerinde yayınlanacak. Kanal artık **her gün 6 farklı Shorts** yayınlıyor. **Dil: sadece İngilizce** (kullanıcı kararı, 5 Aralık; algoritma araştırması §5). Konu serbest ama hepsi aynı çatı altında: **izleyiciyi oyuna katan merak/zekâ videoları**. Her video bir öncekinden farklı formatta ve tarzda olmalı.

## 1. Araştırma: milyonlarca izlenen Shorts'ta ortak olan şeyler
Kaynaklar: Virlo'nun en çok izlenen 50 Shorts çalışması (20 Kasım 2026), aifreeforever "2026'nın en çok izlenen Shorts'ları" listesi, virvid/anijam format analizleri, YouTube'un Temmuz 2026 "özgün olmayan içerik" politikası.

**Sayılar**
- En çok izlenen 50 Shorts'un hepsi 100 milyonun üstünde, 3 tanesi 1 milyarı geçmiş.
- Ortanca süre 22 saniye. Videoların %70'i 30 saniyenin altında.

**En iyi çalışan içerikler**
- Oyun ve meydan okuma: MrBeast "Guess The Animal" 1,02 milyar, "Guess the Letter" 707 milyon.
- Komedi skeçleri.
- Kendin yap ve el işi.
- Tatmin edici (satisfying) videolar.
- Çocuk şarkıları.
- Hayvanlar.
- Yemek.

**Ortak kurallar**
1. **Sonuç önce gelir.** İlk 1–2 saniyede en çarpıcı görüntü ya da merak boşluğu verilir, logo ya da giriş yapılmaz. İlk 2 saniyede güçlü kanca atan videolar %19 daha fazla izleyici tutuyor.
2. **Görüntü konuşmadan önemlidir.** İzleyicilerin %85'i sessiz izliyor. Bu yüzden her videoda büyük yazı ve kelime kelime altyazı olmalı.
3. **Görüntü her 2–3 saniyede değişmeli.** Sahne değişimi, zoom ya da yazı patlaması dikkati tazeler.
4. **Döngü ve tekrar izleme.** Kısa, kendi içinde tamamlanan videolar %100'ün üstünde izlenme oranına çıkabiliyor. Sonu başa bağlanan kurgu buna yardım eder.
5. **Etkileşim çağrısı.** "Kaç tane bildin?", "Rengini yorumlara yaz", "Sen olsan ne yapardın?" gibi sorular yorum getirir. Yorumlar da dağıtımı artırır.
6. **Seri ve tutarlılık.** En iyi kanallar ayda 18–22 Shorts paylaşıyor. Biz günde 6 hedefliyoruz.

**Risk: YouTube'un "özgün olmayan içerik" politikası (Temmuz 2026)**
- Şablondan seri üretilmiş, birbirine çok benzeyen videolar para kazanamaz.
- İzleyiciyi üzmek için tasarlanmış içerik (ör. eziyet çeken hayvan) yasak.
- Gerçek kişilerin yapay zekâ kopyaları yasak.

Bu yüzden kural şu: **her video farklı formatta, farklı renk ve müzikle, farklı içerikle** yapılacak. Bilgiler doğrulanacak ve uydurma istatistik kullanılmayacak. Başka kanalların videolarından görüntü, müzik ya da metin kopyalanmayacak. Sadece format fikri örnek alınacak. Bütün görüntüler kodla çiziliyor, müzik prosedürel olarak üretiliyor ve kamu malı melodiler kullanılıyor.

## 2. Format kütüphanesi (motor: `studio/shorts/engine.py`)
| format | ilham aldığı viral tür | süre | dil |
|---|---|---|---|
| `quiz` | Bilgi yarışması, "5/5 yapabilir misin" | 25–35 sn | EN |
| `escape` | Fizik simülasyonu, "hangi top önce kaçar" (satisfying + yorum tahmini) | 25–35 sn | EN |
| `illusion` | Göz yanılması, "noktaya 15 sn bak" | 30–40 sn | EN |
| `facts` | Art arda şaşırtıcı bilgiler, kinetik yazı | 20–30 sn | EN |
| `chat` | Mesajlaşma hikâyesi, ters köşe son (korku/gerilim/komedi) | 25–35 sn | EN |
| `riddle` | Bilmece, defter + düşünme sayacı | 25–35 sn | EN |
| `mindtrick` | "Aklından bir sayı tut", kara tahta | 20–30 sn | EN |
| `explain` | Merak/bilim/gizem anlatımı, hareketli şemalar ("Why is the sky blue?", "The Wow! Signal") | 25–35 sn | EN |
| `oddone` | "Farklı olanı bul", zorlaşan seviyeler | 25–35 sn | EN |
| `stroop` | Renk-kelime refleks testi (6 Aralık) | 30–35 sn | EN |
| `count` | "Kaç kare var?" sayma bulmacası, cevap koddan hesaplanır (7 Aralık) | 30–35 sn | EN |
| `lastball` | escape ailesi, yeni mekanik: tek dönen halka, genişleyen boşluk, düşen top elenir, "son kalan kazanır" (8 Aralık, kazanan formata yatırım) | 25–30 sn | EN |
| `plinko` | escape ailesi, yeni mekanik: çivili tahta, 5 top × 3 atış, 9 puanlı kutu (kenarlar 50), puan tablosu, en yüksek toplam kazanır; sonuçlar simülasyondan (9 Aralık) | 20–25 sn | EN |
| `marblerace` | Color Race ailesi, yeni mekanik: 6 zikzak rampa + zıplatan tümsekler + bitiş bayrağı, canlı lider ve sıralama, varış sırası simülasyondan (11 Aralık) | 22–28 sn | EN |
| `sumo` | Color Race ailesi, yeni mekanik: kuşbakışı küçülen yüzük, toplar birbirine hücum edip kenardan iter, düşen elenir, son kalan kazanır; her şey simülasyondan (12 Aralık) | 20–25 sn | EN |
| `illusion` mode `motion` | Hareket ardıl etkisi (şelale illüzyonu): dönen spirale bak, sonra durgun resim akıyor gibi görünür (12 Aralık) | 30–35 sn | EN |
| `territory` | Color Race ailesi, yeni mekanik: "Color Takeover" — 4 renkli karo tahta, her top sadece kendi renginde ilerler, çarptığı karoyu kendi rengine boyayıp geri seker; süre bitince en çok karo kazanır; canlı % çubuğu, lider değişimi, hepsi simülasyondan (13 Aralık) | 20–25 sn | EN |
| `growball` | Color Race ailesi, yeni mekanik: "Every Bounce Makes It Bigger" — yerçekimli yuvarlak arenada her duvar sekişi topu büyütür, büyük top küçüğü iter; hedef boyuta (%100) ilk ulaşan kazanır; canlı boyut çubukları, lider değişimi, hepsi simülasyondan (14 Aralık) | 18–22 sn | EN |
| `oddone` mode `shade` | Renk görme testi: aynı renkte noktalar arasında tonu biraz farklı olanı bul, seviye seviye fark küçülür (13 Aralık, en iyi format oddone'a yatırım) | 30–32 sn | EN |
| `lavarise` | Color Race ailesi, yeni mekanik: "Rising Lava Tower" — taş kulede kırık çıkıntılar arasında seken toplar, alttan hızlanarak yükselen lav; lavın değdiği çıkıntı erir, lava düşen top elenir, son kalan kazanır; her şey simülasyondan (17 Aralık) | 20–24 sn | EN |
| `shellgame` | Göz/dikkat ailesi, yeni format: "Follow the Ball" bardak oyunu — top bir bardağın altında gösterilir, bardaklar her turda hızlanarak karışır (3. turda 4 bardak, iki çift aynı anda yer değiştirir), geri sayım, boş bardaklar tek tek kalkar (pop), doğru bardak ding + crunch; cevap tohumdan simüle edilen takas listesinden (18 Aralık) | 30–35 sn | EN |
| `maze` | Color Race ailesi, yeni format: "Maze Race" — 15×15 labirent, 4 top köşelerden altın merkeze yarışır; her top kendi başına keşfeder (kavşakta denemediği rastgele yolu seçer, çıkmazda geri döner), güncel rota kalın çizgi, terk edilen çıkmazlar soluk kare; canlı "steps to the center" (gerçek en kısa yol mesafesi), lider değişimi; her şey tohumlu simülasyondan (19 Aralık) | 20–23 sn | EN |
| `shadow` | Göz/dikkat ailesi, yeni format: "Find the Right Shadow" — renkli blok oyuncak + 4 siyah gölge (A–D), yalnızca biri doğru; yanlışlar oyuncaktan TEK değişiklikle üretilir (blok eksik/fazla/yer değiştirmiş, uç bloğun şekli değişmiş, ayna görüntüsü); her seçenek piksel maskesiyle kontrol edilir, cevap tohumdan; açılışta farklı pikseller kırmızı parlar; sonda cevapsız BONUS bulmaca (yorum: A/B/C/D) (20 Aralık) | 28–31 sn | EN |
| `tangle` | Göz/dikkat ailesi, yeni format: "Who Gets the Cookie?" karışık çizgi bulmacası — üstte harfler (A–E), altta tabaklar, yalnızca birinde kurabiye; çizgiler seviye seviye tohumlu permütasyonla yer değiştirir (her sıra değişimi = tek, temiz X kesişimi, kodla sayılır); cevap permütasyon zincirinden; tur 2'den itibaren "dümdüz aşağı" tuzağı yasak; açılışta doğru çizgi parlayan noktayla izlenir; sonda cevapsız BONUS (21 Aralık) | 30–33 sn | EN |
| `ghost` | Göz/dikkat ailesi, yeni format: "Pause = It Vanishes" — tahta tamamen rastgele kumlanma; sayı aynı kumdan yapılır, sadece hareketiyle görünür, durdurulan karede yok olur; 5 seviye, cevaplar tohumdan (22 Aralık) | 22–25 sn | EN |
| `vanish` | Göz/dikkat ailesi, yeni format: "One of These Will Vanish" hafıza oyunu — çizilmiş nesneler gösterilir, hediye paketi kapısı kapanıp açılır, biri kaybolur; ilk seviyelerde yerinde "?" kalır, `shuffle: true` seviyelerde hepsi yer değiştirir; kaybolan nesne spec'te (`gone`), dizilim tohumdan; bonus: karışmadan önce sol üstte ne vardı (24 Aralık) | 25–28 sn | EN |
| `where` | Göz/dikkat ailesi, yeni format: "Where Does a Butterfly Taste?" — seviye başına çizilmiş bir hayvan, 3 işaretli vücut bölgesi (A/B/C), şaşırtıcı ama doğru cevap; bilgiler `formats/where.py → ANIMALS` içinde, yeni hayvan eklemeden önce kaynakla doğrulanır (25 Aralık) | 20–24 sn | EN |
| `pausepick` | "Durdur ve kartını çek" oyunu: "Pause to Reveal Your 2027" — her turda kartlar saniyede ~7 kez değişir, izleyici durdurup sonucunu yorumlar; desteler tohumla karıştırılır, sabit kart zemini (tam ekran yanıp sönme yok) (26 Aralık) | 18–22 sn | EN |
| `slowchange` | Göz/dikkat: "One Thing Is Slowly Changing" — çizilmiş sahnede tek şey yavaşça değişir, cevapta BEFORE/NOW (27 Aralık) | 24–28 sn | EN |
| `dotmotion` | Göz/dikkat: "Just Dots… Until They Move" — yalnızca eklem noktaları çizilen figürler (yürüyen insan, kuş, bisikletli, köpek, ip atlayan); durunca nokta yığını, hareket edince tanınır; zor seviyelerde yem noktalar; cevapta gövde çizilir. Hareket tamamen `FIGS` içindeki kendi formüllerimiz (28 Aralık) | 22–26 sn | EN |
| `spinodd` | Göz/dikkat: "One Spins the Wrong Way" — ızgarada aynı nesneler döner, biri ters yöne; başlangıç açıları rastgele, durdurulan karede ipucu yok; `dir`, `turn` (sn/tur), `jitter` (hız farkı) ile zorlaşır; nesneler `THINGS` içinde (29 Aralık) | 24–28 sn | EN |
| `twins` | Göz/dikkat: "Only TWO Are Twins" — her canavar farklı, yalnızca ikisi aynı; 6 özellik tohumdan, tek eş çift kodla denetlenir; `colors` azaldıkça ve `near` (tek özelliği farklı benzerler) arttıkça zorlaşır (30 Aralık) | 24–28 sn | EN |
| `ghost` rounds `count` | Göz/dikkat: "How Many Ghosts Are Hiding?" — kumlanmada küçük hayaletleri say; `moves`, `snow`, `float` ile zorlaşır (30 Aralık) | 22–26 sn | EN |
| `pausestop` | "Doğru anda durdur" oyunu: "Pause to Fix the Panda" — her karede canlı puan (0–100), durdurulan kare sonuçtur, 4 tur toplam 400; modlar `halves`, `slices`, `dial`, `watch` (10.00'da durdur); hareket kare numarasıyla hesaplanır, tam 100 karesi `setup`ta denetlenir (31 Aralık) | 18–22 sn | EN |
| `oddone` + `fact` | Her cevapta tek satırlık doğru bilgi (`fact`, `found_say`, `reveal`, `fact_label`); uzay çizimleri `formats/space.py` (31 Aralık) | 26–30 sn | EN |

**Sıradaki formatlar (her gün en az 1 yeni format ya da büyük varyant eklenecek):**
- `wyr`: "hangisini seçerdin" oylaması
- `count` varyantı: üçgen sayma (cevap yine koddan hesaplanmalı)
- `emoji`: emojilerden film/kelime tahmini (7 Aralık haftalık trend taraması)
- `flag`: bayrak/harita tahmini
- `race`: veri yarışı (doğrulanmış veriyle)
- `story60`: 60 saniyelik ters köşeli anlatı (illüstrasyonlu)
- `satisfying2`: farklı fizik simülasyonları (yükselen toplar, domino, sarkaçlar)
- `timer`: "10.00'da durdur" refleks oyunu
- (28 Aralık haftalık tarama: 2027 trend yazıları yeni bir bulmaca türü göstermiyor; öne çıkan ortak nokta seriler ve tekrar eden karakterler) Adaylar: `dotmotion` ikinci seti (at, yılan, dans, basketbol), `ghost` gizli kelime 2, `timer`, `count` üçgen
- (21 Aralık haftalık tarama: genel Shorts trend listeleri yeni bir bulmaca türü öne çıkarmadı; "eyes only / no fingers" tarzı takip bulmacaları ve skor yazdıran meydan okumalar sürüyor) Adaylar: `timer` (10.00'da durdur), `count` üçgen varyantı, `gates`; `tangle` yapıldı
- (14 Aralık haftalık tarama: misket/düşen top videoları 2026'da da "izlemeden duramama" türü olarak öne çıkıyor) Color Race adayları: `gates` (dönen kapılardan geçen eleme hunisi); `splitball` ve `maze` yapıldı

## 3. Çeşitlilik kuralları (her gün)
- **Kesin kural (kullanıcı, 5 Aralık): her video bir öncekinden farklı olur, aynı video asla iki kez paylaşılmaz.** `check_unique.py` her yüklemeden önce bunu denetler: aynı dosya, aynı başlık, tekrar eden içerik, son 30 videoda kullanılmış stil kombinasyonu ya da önceki videoyla aynı format varsa yüklemeyi engeller.
- Her gün en az 1 yeni format ya da büyük varyant eklenir.
- Günün 6 videosu **6 farklı format** olur. Aynı format art arda iki kez gelmez, bir gün önceki son videoyla da aynı formatta başlanmaz.
- Dil: sadece İngilizce. Sesler dönüşümlü (Andrew, Ava, Brian, Emma, Ryan, Sonia).
- Renk paleti, arka plan stili, müzik ruh hali, ses ve hız art arda tekrarlanmaz.
- Daha önce kullanılmış soru, bilgi, bilmece, hikâye ya da başlık tekrar kullanılmaz (`state.json → used`).
- Her video kendi seed'iyle üretilir (fizik ve ızgara düzeni hep farklı).
- Analize göre en iyi performans gösteren formatlar önce seçilir, ama bir format günde en fazla 1 kez kullanılır. Her gün en az 1 deneme/yeni fikir videosu olur.

## 4. Yayın takvimi
- **7 Aralık güncellemesi:** Windsor ekip limiti günde 1 YouTube yüklemesi. Yayın günde **1 Shorts, 19:00 TR** (ABD doğu 11:00, İngiltere 16:00), 23:00 yedek slot. Pazar günü Shorts yerine haftalık uzun video (`LONGFORM.md`). Aşağıdaki 6 slotlu düzen eskidir.
- Kitle İngilizce olduğu için saatler ABD/İngiltere'nin aktif saatlerine göre seçildi (Europe/Istanbul): **13:00 · 16:00 · 19:00 · 22:00 · 01:00 · 04:00**. Bunlar ABD doğu saatiyle 06:00 · 09:00 · 12:00 · 15:00 · 18:00 · 21:00'e denk geliyor.
- YouTube günde yaklaşık 10 yükleme kabul ediyor. Günlük 6 yükleme bu sınırın içinde kalıyor.
- Videolar **anlık paylaşılır** (kullanıcı tercihi, 5 Aralık): her sabah 06:07'de üretim görevi kuyruğu 6 videoya tamamlar. Her slot saatinde paylaşım görevi sıradaki videoyu hemen herkese açık yükler.

## 4b. Kanal kimliği
- Kanal adı **Neuron Snack** (@NeuronSnack1). Marka kiti `brand/` klasöründe. Video başlıkları ve yorum yanıtları bu kimliğe uygun yazılır (samimi, meraklı, oyuna çağıran).

## 5. Algoritma: keşfete nasıl düşülür (araştırma, 5 Aralık)
Kaynaklar: YouTube Shorts ürün sorumlusu Todd Sherman röportajı (Search Engine Journal), vidIQ Shorts algoritma rehberi (Ekim 2026), vidIQ "ilk 10 video" çalışması (Temmuz 2026, 448 bin kanal), AIR Media-Tech çok dilli kanal analizi.

**Nasıl çalışıyor?**
1. Her Shorts önce küçük bir **test kitlesine** gösterilir. Bu kitlede iyi sonuç verirse daha geniş kitlelere açılır (keşfet). Kötü sonuç verirse birkaç yüz izlenmede durur.
2. En önemli ilk sinyal **izlendi mi, kaydırıldı mı** oranıdır (Viewed vs Swiped away). Sonra izlenme yüzdesi ve tekrar izlenme (loop) gelir. Ardından beğeni, yorum, paylaşım ve abone gelir.
3. YouTube'a göre "algoritma, izleyicinin kendisidir". Kanal belirli bir kitleye hitap ettikçe test kitlesi daha isabetli seçilir. Her videoda farklı bir kitle hedeflenirse sistem tahmin etmek zorunda kalır. Diller de ayrı pazarlardır ve öneriler diller arasında serbestçe geçmez. Bu yüzden kanal **sadece İngilizce** oldu.
4. Yeni kanallarda Shorts'un ortanca izlenmesi ilk videodan itibaren ~1.300 civarında. Ama her kanalın ilk 10 videosundan biri ortancanın ~6,5 katına çıkıyor. Kanalların %48'i ilk 10 Shorts içinde en az bir kez 10.000 izlenmeyi geçiyor. Yani düzenli ve çok video paylaşmak, "patlayan" videoyu bulma şansını artırıyor. 200+ Shorts paylaşan kanallarda izlenme istikrarla yükseliyor.
5. En iyi süreler 13 sn ve 60 sn civarı. Asıl kural şu: fikri anlatan **en kısa süre**. Uzun giriş, yavaş tempo ve geciken sonuç öldürür.
6. Başlık, açıklama ve etiketler videonun aramada ve önerilerde anlaşılmasına yardım eder. Hashtag şart değil, birkaç tane alakalı olanı yeter.

**Uyguladığımız kurallar**
- **İlk kare = kanca.** Videonun 0. saniyesinde büyük yazı ve merak sorusu ekranda olur. Boş ekran, logo ya da yavaş açılış olmaz. Motor buna göre düzeltildi.
- **Döngü.** Son 0,4 saniye ilk kareye geçiş yapar. Video bitince baştan başladığında kesintisiz görünür ve tekrar izlenmeyi artırır.
- **Süre:** 15–35 sn. Quiz en fazla 4 soru, oddone en fazla 3 seviye.
- **Etkileşim:** Her video sonunda tek kelimeyle cevaplanabilecek bir soru sorulur ("Comment your score", "Which color?"). Yorumlar test kitlesinde güçlü sinyal verir.
- **Yorumlara hızlı yanıt.** Her paylaşım çalışması, önceki videolara gelen yeni yorumlara kısa ve sıcak yanıtlar verir. Yanıtlar konuşmayı uzatır.
- **Başlık:** 40–70 karakter. Hem aranabilir anahtar kelime ("optical illusion", "space quiz") hem merak içerir. 2–4 alakalı hashtag kullanılır.
- **Çatı kimlik:** Her video farklı format olsa da hepsi "izleyiciyi oyuna katan merak/zekâ" kategorisindedir: quiz, bulmaca, illüzyon, tahmin yarışı, şaşırtıcı bilgi, ters köşe hikâye.
- **Ölçüm:** Windsor'da "kaydırıldı" verisi yok. Bunun yerine `engaged_views / views` ve `average_view_percentage` takip edilir. Bu oranları yüksek olan formatlar daha sık seçilir.
- **Yapılmayacaklar:** Para ile izlenme ya da abone almak, "sub4sub", bot, aynı videoyu yeniden yüklemek, düşük performanslı videoları silmek. Bunlar kanala zarar verir.

**Kullanıcının elle yapabileceği ücretsiz destekler (isteğe bağlı)**
- Kanal adını ve açıklamasını İngilizce merak/zekâ temasına uygun yapmak.
- YouTube Studio'da "Brain Games", "Illusions", "Quizzes" gibi oynatma listeleri açmak. Windsor oynatma listesi oluşturamıyor ama id'leri `state.json → playlists`'e yazılırsa görevler videoları otomatik ekler.
- İlk saatlerde videoları kendi çevresinde paylaşmak (WhatsApp, diğer hesaplar).

## 6. Özgünlük ve Neuron Snack imza stili (kullanıcı, 5 Aralık)
**Kural: başkasının videosu, görüntüsü, müziği, sesi ya da metni asla kullanılmaz.** Viral videolardan sadece *mantık* (format fikri) alınır. Görünüş, ses ve kimlik tamamen bize ait olur.
- Bütün görüntüler `engine.py` ile kodla çizilir. Stok video, indirilmiş klip, ekran kaydı ya da yapay zekâyla taklit edilmiş görüntü kullanılmaz.
- Müzik prosedürel olarak üretilir. Melodiler sadece kamu malı eserlerden (Beethoven, Pachelbel, Grieg, halk ezgileri) alınır. Popüler şarkı ya da "trend ses" kullanılmaz.
- Sesler edge-tts ile seslendirilir. Gerçek kişi taklidi yapılmaz.
- Sorular, hikâyeler ve bilmeceler kendi cümlelerimizle yazılır. Klasik bilmeceler serbesttir ama başka kanalın senaryosu kopyalanmaz.

**İmza stili (her videoda, format ne olursa olsun):**
1. **Snacky maskot:** Isırılmış kurabiye gövdeli, gözlü nöron (kanal logosunun karakter hali). Sol üst köşede hafifçe sallanır ve göz kırpar. Doğru cevap ya da sonuç anında zıplar. Dikkati dağıtacağı formatlarda (illüzyon, mesajlaşma) gösterilmez: format dosyasında `BRAND_POS = None`.
2. **"Crunch" imza sesi:** Her cevap ya da sonuç anında küçük bir kurabiye ısırma sesi çalar. İzleyici zamanla bu sesi kanalla eşleştirir.
3. **Kelime kelime pop altyazı:** Konuşulan kelime renkli ve büyür.
4. **Döngü sonu:** Son 0,4 saniye ilk kareye bağlanır.
5. **Ton:** Samimi, meraklı, oyuna çağıran. Her video izleyiciye bir şey yaptırır: cevap ver, tahmin et, sayı tut, rengini seç.

Yeni format eklerken bu 5 imzayı koru. Mantık başka kanallarla aynı olabilir, ama görünüş ve his Neuron Snack'e ait olmalı.

## 7. İçerik sütunları (kullanıcı isteği: merak, gizem, bilim, öğrenme)
Kanal sadece oyun değil, **"lokmalık öğrenme"** kanalı. Her gün 6 video şu 5 sütundan dengeli seçilir. **En az 2 video öğren/merak/gizem** sütunundan olur:
1. **Oyna:** quiz, bilmece, farklı olanı bul, akıl okuma, tahmin yarışı
2. **Öğren:** bilim, uzay, insan vücudu, hayvanlar, "nasıl çalışır", tarih tuhaflıkları (`explain`, `facts`)
3. **Merak/Gizem:** çözülmemiş gizemler, tuhaf ama gerçek olaylar, kayıp şeyler, garip sinyaller (`explain`). Sadece belgelenmiş olaylar anlatılır. Spekülasyon spekülasyon olarak söylenir ("still debated", "nobody knows").
4. **Hikâye:** ters köşe mesajlaşma ve kısa hikâyeler (kurgu olduğu belli)
5. **İzle-tatmin:** fizik simülasyonları, göz yanılmaları

**Doğruluk kuralı:** Öğren ve Merak videolarındaki her bilgi bilinen güvenilir bilgiye dayanır. Emin olunmayan tarih, sayı ya da isim kullanılmaz; gerekirse WebSearch ile doğrulanır. Kanca merak uyandırır ama yalan söylemez.

## 8. Kurgu şablonu (kullanıcı kararı, 7 Aralık: "s015 kurgusunu örnek al")
Bütün videolar s015 (`count`, "How Many Squares Do You See?") kurgusunu izler. Format ne olursa olsun:
1. **0. saniye = meydan okumanın kendisi.** Üstte büyük soru ("HOW MANY SQUARES?"), ortada çözülecek şey (ızgara, ilk soru kartı, ilk bilmece, ilk harf ızgarası, yarış alanı), altta kısa bir ipucu ya da ters köşe cümle ("Hint: it's NOT nine", "Start looking NOW", "Pick your color NOW"). Sadece yazıdan oluşan açılış yok.
2. **Turlar:** 3 tur, her tur kolaydan zora. Üstte ilerleme çubuğu ve tur etiketi.
3. **Düşünme süresi:** 2,5–4 sn geri sayım halkası + tik-tak sesi. İzleyici cevabı kafasında verir.
4. **Adım adım cevap:** Cevap tek seferde değil, parça parça açılır (vurgulanan şekil, sayaç, pop sesi). Son sayıda ding + crunch ve Snacky zıplar. Sayısal cevaplar elle yazılmaz, koddan hesaplanır.
5. **Bonus soru ile bitiş:** Son ekranda cevabı verilmeyen bir bonus soru sorulur ("How many squares here? Comment your number!"). Bu yorum getirir. Son kare açılışa bağlanır (döngü).
6. **Süre 30–35 sn**, konuşma hızı +8–14%. 35 sn'yi geçen video kuyruğa girmez.

Uygulama: `quiz`, `oddone` ve `riddle` formatlarında açılış artık ilk soruyu/ızgarayı/bilmeceyi gösteriyor (`hook_preview`, varsayılan açık). `escape` formatına `hook_sub` eklendi. Kuyruktaki s002, s007, s006, s010 ve s013 bu kurguyla yeniden üretildi (7 Aralık).
