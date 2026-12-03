# Apartman 13 · Dizi Rehberi (özet)

Tam rehber: https://claude.ai/artifact/6ctjqB2943gTz3bBeGSdmL

## Öz
Yıldız ailesi, kirası şüphe uyandıracak kadar ucuz olan 12 katlı Sükûn Apartmanı'na taşınır. Binada 13. kat yoktur, ama asansör her gece 03:00'te kendiliğinden 13'e çıkar.
- Tür: korku, gerilim, gizem. Her bölüm 1,5–2 dk, bir korku anı ve kapanış sarsıntısıyla biter.
- Ton: ağır ve sessiz başlar. Kan ve vahşet gösterilmez; korku sesle, karanlıkla, beklemeyle kurulur.
- Büyük sır: 1987'de 13. kat yandı, yönetim katı duvarla kapattı. Kapının ardında kalan kiracı her yıl yeni bir kiracıyla yer değiştirmeye çalışıyor.

## Karakterler (senaryo etiketi | konuşan | ses anahtarı voices.py)
- N | N | Anlatıcı
- K | Kerem | Baba, 38, gece vardiyasında elektrikçi
- E | Elif | Anne, 35, evden çalışan çevirmen
- D | Deniz | Kızı, 15, meraklı ve inatçı
- A | Ali | Oğlu, 8, geceleri duvardaki "o" ile konuşuyor
- H | Husnu | Hüsnü Efendi, kapıcı, 67, kuralları bilen tek kişi
- NE | Nermin | Nermin Hanım, yönetici, kibar ama soğuk (1. kat)
- EM | Emir | 4. kattaki öğrenci, Deniz'in yardımcısı
- S | Saadet | Saadet Teyze, 7. kat, 1987'yi hatırlıyor
- KX | KeremX | 13. kattan dönen sahte Kerem (21. bölümden sonra)
- KI | Kiraci | 13. kattaki varlık, sesi duvarların içinden gelir

## Kurallar (Hüsnü Efendi'nin kâğıdı)
1. Saat 03:00'te asansöre binme.
2. Kapın üç kez çalınırsa açma. Dört kez çalınırsa açabilirsin.
3. Bir yerde "13" yazısı görürsen sesli okuma.
4. Kiranı ayın 13'ünde, elden, kapıcıya ver.
5. 9. kattaki kapalı daireye ışık yanarken bakma.
6. Seni adınla çağıran sesi takip etme. Annen bile olsa.

## Mekânlar (bg/ içindeki arka planlar)
ext (bina dışı), key, living (salon), hall, hall_night, panel (asansör paneli), void, door_in, kitchen_night, bedroom, cabin (asansör içi), boiler (kazan dairesi), kids_room.
Yeni mekân gerekirse apt_bg.py'ye eklenir; mümkünse var olanlar karartılarak/renklendirilerek kullanılır.

## 40 bölüm
### 1. Perde · Taşınma (1–10)
1. Ucuz Kira: Aile taşınır; Ali asansörde olmayan 13'ü sorar. ✅
2. Kurallar: Kapının altından atılmış kâğıt; Kerem güler, Elif saklar. ✅
3. 03:00: Deniz asansörün kendiliğinden yukarı çıktığını duyar. ✅
4. Üç Vuruş: Gece kapı üç kez çalınır; Ali kapıya yürür. ✅
5. Kapıcı: Hüsnü Efendi tek cümle söyler: "Dördüncüyü bekleyin." ✅
6. Ali'nin Arkadaşı: Ali duvara "o" ile konuşuyor. ✅
7. Saadet Teyze: "Siz on üçüncü ailesiniz."
8. Merdiven: Deniz kat numaralarını sayar; 12'den sonra bir basamak daha.
9. Boş Düğme: Asansörde 12'nin üstünde etiketsiz bir düğme belirir.
10. Ses: Elif, Kerem'in sesinin onu 03:00'te asansöre çağırdığını duyar. Kerem o saatte işte.

### 2. Perde · Kurallar Bozulur (11–20)
11. Emir: Deniz, 4. kattaki öğrenciden yardım ister.
12. Kira Günü: Ayın 13'ü; Kerem kirayı bankaya yatırır.
13. Işık: 9. kattaki mühürlü dairede ışık yanar.
14. Sesli Okuma: Ali bir kutunun üstündeki "13"ü yüksek sesle okur.
15. Kayıp Kat: Binanın planında 13. kat silinmiş.
16. 1987: Emir eski gazetede yangın haberini bulur.
17. İsimler: Yangında ölenlerin listesinde "Yıldız" soyadı.
18. Kazan Dairesi: Hüsnü Efendi'nin sakladığı anahtar.
19. Nermin Hanım: Yönetici bir şey biliyor ve aileyi tehdit ediyor.
20. Asansör: Kerem 03:00'te asansöre biner. Kapı 13'te açılır.

### 3. Perde · 13. Kat (21–30)
21. Kül Koridoru: Kerem 1987'de kalmış bir koridorda.
22. Kapı 1301: Kerem içeri girer; masada kendi fotoğrafı.
23. Dönen Kerem: Sabah eve dönen Kerem'in gölgesi yok.
24. Elif Fark Eder: Kerem sol eliyle yazıyor.
25. Ali Korkmuyor: "Bu babam değil ama iyi biri."
26. Saadet'in Sırrı: 1987'de 13. katı mühürleyen oydu.
27. Kiracı Konuşur: Duvardan gelen ses bir anlaşma önerir.
28. Deniz'in Planı: Emir ile kazan dairesine iner.
29. Hüsnü'nün İtirafı: Kapıcı, Kiracı'nın kardeşi.
30. Yer Değiştirme: Gerçek Kerem 13. katta, kapanan duvarın ardında.

### 4. Perde · Çıkış (31–40)
31. Dört Vuruş: Kapı dört kez çalınır; açan Deniz.
32. Merdivenle 13'e: Deniz ve Emir sayılmayan basamaktan çıkar.
33. 1987 Gecesi: Yangın gecesi tekrar yaşanıyor.
34. Kiracı'nın Yüzü: Varlık, 1987'de kapı ardında bırakılan biri.
35. Nermin'in Sonu: Yönetici kendi kuralını çiğner.
36. Elif'in Seçimi: Sahte Kerem mi, gerçek Kerem mi?
37. Ali'nin Arkadaşı: Duvardaki "o" Ali'yi korumuştu.
38. Duvar: Aile 13. katın duvarını içeriden açar.
39. Asansör İner: Herkes 12. katta, ama asansör yine 13'e çıkıyor.
40. On Dördüncü Aile: Yeni bir aile taşınıyor; Hüsnü Efendi kâğıdı kapının altından atar.
