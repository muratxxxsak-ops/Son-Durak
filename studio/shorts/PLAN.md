# Tales & Notes · Viral Shorts planı (5 Aralık 2026)

Apartman 13 dizisinin yeni bölüm yüklemesi durduruldu. Zamanlanmış 21–30. bölümler 10–13 Aralık'ta kendi saatlerinde yayınlanacak. Kanal artık **her gün 6 farklı Shorts** yayınlıyor. Videolar Türkçe ve İngilizce karışık, konu serbest. Her video bir öncekinden farklı formatta ve tarzda olmalı.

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
| `quiz` | Bilgi yarışması, "5/5 yapabilir misin" | 30–45 sn | TR/EN |
| `escape` | Fizik simülasyonu, "hangi top önce kaçar" (satisfying + yorum tahmini) | 25–35 sn | EN ağırlıklı |
| `illusion` | Göz yanılması, "noktaya 15 sn bak" | 35–45 sn | TR/EN |
| `facts` | Art arda şaşırtıcı bilgiler, kinetik yazı | 20–35 sn | TR/EN |
| `chat` | Mesajlaşma hikâyesi, ters köşe son (korku/gerilim/komedi) | 30–45 sn | TR/EN |
| `oddone` | "Farklı olanı bul", zorlaşan seviyeler | 25–35 sn | TR/EN |

**Sıradaki formatlar (her 2 günde en az 1 yeni format ya da büyük varyant eklenecek):**
- `riddle`: bilmece + geri sayım
- `mindtrick`: "aklından bir sayı tut" matematik hilesi
- `wyr`: "hangisini seçerdin" oylaması
- `stroop`: renk adı testi / refleks testi
- `count`: "kaç üçgen var" sayma bulmacası
- `flag`: bayrak/harita tahmini
- `race`: veri yarışı (doğrulanmış veriyle)
- `story60`: 60 saniyelik ters köşeli anlatı (illüstrasyonlu)
- `satisfying2`: farklı fizik simülasyonları (yükselen toplar, domino, sarkaçlar)
- `timer`: "10.00'da durdur" refleks oyunu

## 3. Çeşitlilik kuralları (her gün)
- **Kesin kural (kullanıcı, 5 Aralık): her video bir öncekinden farklı olur, aynı video asla iki kez paylaşılmaz.** `check_unique.py` her yüklemeden önce bunu denetler: aynı dosya, aynı başlık, tekrar eden içerik, son 30 videoda kullanılmış stil kombinasyonu ya da önceki videoyla aynı format varsa yüklemeyi engeller.
- Her gün en az 1 yeni format ya da büyük varyant eklenir.
- Günün 6 videosu **6 farklı format** olur. Aynı format art arda iki kez gelmez, bir gün önceki son videoyla da aynı formatta başlanmaz.
- Dil dağılımı: günde 3 Türkçe + 3 İngilizce, sırayla dönüşümlü.
- Renk paleti, arka plan stili, müzik ruh hali, ses ve hız art arda tekrarlanmaz.
- Daha önce kullanılmış soru, bilgi, bilmece, hikâye ya da başlık tekrar kullanılmaz (`state.json → used`).
- Her video kendi seed'iyle üretilir (fizik ve ızgara düzeni hep farklı).
- Analize göre en iyi performans gösteren formatlar önce seçilir, ama bir format günde en fazla 1 kez kullanılır. Her gün en az 1 deneme/yeni fikir videosu olur.

## 4. Yayın takvimi
- Saatler (Europe/Istanbul): **08:00 · 11:00 · 13:00 · 17:00 · 19:00 · 23:00**. Bunlar Apartman 13'ün 09:00/15:00/21:00 slotlarıyla çakışmaz.
- YouTube günde yaklaşık 10 yükleme kabul ediyor. Günlük 6 yükleme bu sınırın içinde kalıyor.
- Videolar **anlık paylaşılır** (kullanıcı tercihi, 5 Aralık): her sabah 06:07'de üretim görevi kuyruğu 6 videoya tamamlar. Her slot saatinde paylaşım görevi sıradaki videoyu hemen herkese açık yükler. Böylece günlük yükleme sınırı tek seferde dolmaz ve hata olursa sadece bir slot etkilenir.
