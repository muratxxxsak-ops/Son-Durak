// Hazır taslaklar – yönetim panelinde "Taslağı yükle" ile forma doldurulur.
export const INTRO =
  "42 SD 317 plakalı otobüs, her gece Konya'dan kalkan son seferdir. Ama bu gece yolu bambaşka bir yere çıkacak. " +
  "Önünde 41 durak var. Her durakta otobüse yeni yolcular binecek, bazıları ise bir daha görünmeyecek. " +
  "Sen de bu otobüstesin. Koltuğun seni bekliyor. Her gün bir durak, her gün bir seçim. " +
  "Rıza'nın ne yapacağına sen karar vereceksin. Son Durak'a kim varacak, orada ne bekliyor? Bunu kimse bilmiyor... henüz.";

export const DRAFTS = {
  "1": {
    number: 1,
    stop: "1. DURAK",
    title: "03:17",
    intro: INTRO,
    body: [
      "Şoför Rıza, Konya'dan kalkan son seferin dönüş yolundadır. Otobüs boştur, radyoda sadece cızırtı vardır. Saat 03:17'yi gösterdiğinde farlar bir anlığına söner.",
      "Farlar geri yandığında yol değişmiştir. Asfalt bitmiş, toprak bir yol başlamıştır. Navigasyon \"Konum bulunamadı\" yazar. Uzakta tek bir sokak lambası yanar.",
      "Lambanın altında eski, paslı bir durak tabelası vardır: \"1. DURAK\". Tabelanın altında silik harflerle bir ok ve şu yazı: \"Son Durak'a 41 durak\". Durakta yolcular bekler. Kimse konuşmaz, kimse el kaldırmaz. Hepsi aynı anda başını kaldırıp otobüse bakar.",
      "Rıza saate bakar: 03:17. Saniye ilerlemiyor. Dikiz aynasında, boş olması gereken arka koltukta, bir an için bir siluet görür. Tekrar baktığında kimse yoktur.",
      "Duraktaki yolculardan biri yavaşça kapıya yaklaşır ve cama vurur. Bir kez. İki kez."
    ].join("\n\n"),
    choices: [
      { key: "A", text: "Rıza kapıyı açar ve yolcuları alır." },
      { key: "B", text: "Rıza kapıyı açmadan gaza basar." },
      { key: "C", text: "Rıza kapıyı açmaz, camı aralayıp yolcuya \"Nereye gidiyorsunuz?\" diye sorar." }
    ]
  },
  "2A": {
    number: 2, stop: "2. DURAK", title: "Kapı açıldı", intro: "",
    body: [
      "Kapı tıslayarak açılır. Yolcular tek tek biner, her biri boş bir koltuğa oturur. Hiçbiri bilet uzatmaz.",
      "Son binen yaşlı bir kadındır. Rıza'nın yanından geçerken fısıldar: \"Geç kaldın evladım. Biz seni yıllardır bekliyoruz.\"",
      "Otobüs kalkar. Saat hâlâ 03:17. Dikiz aynasında Rıza bir şey fark eder: aynada yolcuların hiçbirinin yansıması yoktur. Sadece bir tanesinin vardır. 7 numaralı koltuktaki yolcunun."
    ].join("\n\n"),
    choices: [
      { key: "A", text: "Rıza 7 numaralı yolcuyla konuşur." },
      { key: "B", text: "Rıza bir şey fark etmemiş gibi sürmeye devam eder." }
    ]
  },
  "2B": {
    number: 2, stop: "2. DURAK", title: "Gaza basıldı", intro: "",
    body: [
      "Rıza gaza basar. Durak geride kalır, yolcular kıpırdamadan otobüsün arkasından bakar. Rıza rahat bir nefes alır.",
      "Beş dakika sonra yine bir sokak lambası belirir. Yine paslı bir tabela vardır: \"1. DURAK\". Aynı yolcular, aynı yerde bekler. Ama bu sefer ellerinde bavul yoktur, hepsi Rıza'ya el sallar.",
      "Telsiz cızırdar ve bir ses yalnızca tek kelime söyler: \"Kaçamazsın.\""
    ].join("\n\n"),
    choices: [
      { key: "A", text: "Bu sefer kapıyı açar." },
      { key: "B", text: "Otobüsü geri çevirip geldiği yoldan dönmeye çalışır." }
    ]
  },
  "2C": {
    number: 2, stop: "2. DURAK", title: "Cam aralandı", intro: "",
    body: [
      "Rıza kapıyı açmadı. Camı yalnızca bir parmak aralığı kadar araladı. İçeri soğuk ve nemli bir hava doldu. \"Nereye gidiyorsunuz?\" diye sordu.",
      "Cama vuran genç adam bir süre hiç konuşmadı. Arka koltuklarda yolcular nefesini tuttu. Gölge fısıldadı: \"Murat… onun ayakları yere değmiyor.\" Murat başını çevirdi: \"Sus. Bakma ona.\"",
      "Adam cebinden buruşuk bir otobüs bileti çıkarıp camın aralığından içeri uzattı. Biletin üstünde soluk bir tarih vardı: 14 Kasım 1987. Varış yeri: \"Son Durak\". Yolcu adı: Rıza.",
      "Adam gülümsedi: \"Senin gittiğin yere.\"",
      "Arka sıralarda Nur, Baran ve Deli Ahmet hâlâ uyuyordu. Hiçbir şey duymadılar. Ya da öyle sandılar."
    ].join("\n\n"),
    choices: [
      { key: "A", text: "Bileti alır ve kapıyı açar." },
      { key: "B", text: "Bileti yırtıp camı kapatır." }
    ]
  },
  "3A": {
    number: 3, stop: "3. DURAK", title: "Bilet", intro: "",
    body: [
      "Rıza bileti aldı. Kâğıt buz gibi olması gerekirken avucunda sıcacıktı. Kapı tıslayarak açıldı.",
      "Genç adam binmedi. Durakta bekleyen yolcular tek tek, ses çıkarmadan bindi ve boş koltuklara oturdu. Adam dışarıdan gülümsedi: \"Ben sonraki durakta binerim.\" Kapı kendiliğinden kapandı.",
      "Gölge fısıldadı: \"Murat… arkandaki adam nefes almıyor.\" Murat kıpırdamadı: \"Biliyorum. Ensemde soğukluğunu hissediyorum.\"",
      "Nur uyandı: \"Otobüs neden kendi kendine gidiyor?\" Baran ayağa fırladı: \"Rıza abi, direksiyonu bırakmışsın!\" Rıza ellerine baktı. Direksiyona hiç dokunmuyordu.",
      "Telsiz cızırdadı: \"Yolcu Rıza. 1987'de inmediğin durağa hoş geldin.\""
    ].join("\n\n"),
    choices: [
      { key: "A", text: "Rıza direksiyonu zorla tutup otobüsü durdurmaya çalışır." },
      { key: "B", text: "Rıza yolculara arka kapıdan inmelerini söyler." }
    ]
  },
  "3B": {
    number: 3, stop: "3. DURAK", title: "Yırtık bilet", intro: "",
    body: [
      "Rıza bileti ikiye yırtıp camı kapattı. Parçalar torpidonun üstüne düştü. Bir an sonra kendi kendilerine birleştiler.",
      "Dışarı baktığında genç adam yoktu. Durakta kimse kalmamıştı. Camın üstünde yalnızca bir el izi vardı. İçeriden.",
      "Otobüs yola çıktı. Farların ışığında paslı bir tabela belirdi: \"1. DURAK\". Deli Ahmet uyandı: \"Abi, biz buradan geçmedik mi?\" Baran saate baktı: \"Saat hâlâ 03:17.\"",
      "Gölge titredi: \"Arka koltukta biri var.\" Murat döndü. Koltuk boştu, ama minderi sırılsıklamdı.",
      "Rıza dişlerini sıktı: \"Bu yol beni bırakmıyor.\" Telsizden tek kelime geldi: \"Kaçamazsın.\""
    ].join("\n\n"),
    choices: [
      { key: "A", text: "Rıza otobüsü durdurup arka koltuğa bakmaya gider." },
      { key: "B", text: "Rıza gaza basıp yolu sonuna kadar sürer." }
    ]
  },
  "4B": {
    number: 4, stop: "4. DURAK", title: "Sis", intro: "",
    body: [
      "Rıza'nın sesi otobüsün içinde yankılandı: \"Herkes arka kapıya! Otobüs durmuyorsa biz ineriz!\"",
      "Arka kapı tıslayarak açıldı. Otobüs hâlâ gidiyordu ama dışarıda yol yoktu. Sadece sis vardı. Kalın, beyaz, kıpırtısız bir sis.",
      "Baran öne atıldı: \"Ben önden gidiyorum. Murat, arkamda dur.\" Murat bağırdı: \"Baran, dur! Basamağın altında yer yok!\" Baran ayağını sise uzattı. Ne toprak vardı ne asfalt. Mert onu kolundan yakalayıp geri çekti: \"Burası yol değil. Burası… hiçbir yer.\"",
      "Gölge fısıldadı: \"Sisin içinde biri var. Bize el sallıyor.\" Kapının hemen dışında, bileti uzatan o genç adam duruyordu. Gülümsedi: \"Biletsiz inilmez. Kurallar böyle, Rıza.\"",
      "Saliha isyan etti: \"Biz bilet almadık ki! Yol kenarında el salladık, otobüs kendisi durdu!\" Öznur'un sesi titriyordu: \"O zaman biz neden bindik? Bizi kim çağırdı?\"",
      "Arkadan bir hışırtı geldi. Yüzsüz yolcuların hepsi aynı anda ayağa kalkmış, koridorun ortasında sessizce dikiliyordu.",
      "Talha kıpırdamadan konuştu: \"Rıza abi… ben en öne oturmuştum. Arkamda kimse olmasın demiştim. Şu an tam arkamda biri nefes alıyor.\" Nur fısıldadı: \"Talha, sakın dönme. Sakın arkana bakma.\"",
      "Talha dönmedi. Ama dikiz aynasında Rıza her şeyi gördü. Talha'nın arkasındaki yolcunun yüzü yoktu, ama aynada bir yansıması vardı. O yansıma Rıza'nın kendisiydi. 1987'deki genç hâli.",
      "Telsiz cızırdadı: \"Yolcu Rıza. Yolcular inemez. Önce sen inmelisin. Ya da onlara kim olduklarını sorabilirsin. Süren doluyor.\"",
      "Murat bağırdı: \"Rıza abi, ne olacaksa olsun. Ama bir karar ver!\" Saliha kapıyı gösterdi: \"Kapı kapanıyor! Çabuk!\""
    ].join("\n\n"),
    choices: [
      { key: "A", text: "Rıza ilk inen olur ve sisin içine adım atar." },
      { key: "B", text: "Rıza kapıları kilitler ve yüzsüz yolculara kim olduklarını sorar." }
    ]
  },
  "5A": {
    number: 5, stop: "5. DURAK", title: "Beni bırakmayın", intro: "",
    body: [
      "Rıza basamaktan sise adım attı. Ayağının altında hiçbir şey yoktu. Ama düşmedi. Sis onu bir yere taşıyordu.",
      "Baran arkasından bağırdı: \"Abi, dur! Yalnız gitme!\" Son anda Rıza'nın koluna yapıştı. Arka kapı bir anda kapandı. Ve ikisi birden sisin içinde kayboldu.",
      "Otobüs durmadı. Şoförsüz, yoluna devam etti. 31 numaralı koltuk boştu. Basamakta sadece Baran'ın tek bir ayakkabısı kalmıştı.",
      "Murat ayağa fırladı: \"Baran! Baran nerede?\" Gölge fısıldadı: \"Sis onu aldı. Rıza abiyi de.\"",
      "Talha öne eğildi: \"Direksiyon kendi kendine dönüyor. Birinin bu otobüsü sürmesi lazım. En öndeki benim, ben geçiyorum.\" Nur onu durdurdu: \"Talha, oturma o koltuğa! Orası Rıza abinin yeri.\"",
      "Sisin içinde Rıza gözlerini açtı. Bir otobüs durağındaydı. Tabela yepyeniydi, boyası hâlâ parlıyordu: \"Konya. 14 Kasım 1987.\"",
      "Durakta, elinde biletle genç bir adam bekliyordu. Rıza onun yüzüne baktı ve kalbi durdu. Bu kendisiydi. Yirmi yaşındaki Rıza. Genç adam mırıldandı: \"Bu otobüse binme diyorlar. Ama binmezsem eve dönemem.\" Rıza'nın sesi titredi: \"Binme evlat. O otobüs bir daha hiç durmuyor.\"",
      "Uzaktan farlar göründü. 42 SD 317 yaklaşıyordu. Direksiyonda kimse yoktu. En arka camda ise Baran'ın yüzü vardı. Avuçlarını cama dayamış bağırıyordu, ama hiç ses gelmiyordu.",
      "Otobüste Saliha telsizi gösterdi: \"Telsizden Rıza abinin sesi geliyor!\" Telsiz cızırdadı: \"Beni duyan var mı? Nerede olduğumu bilmiyorum. Ama Baran yanımda değil.\" Öznur'un yüzü bembeyaz oldu: \"Baran Rıza abiyle değilse… kiminle?\"",
      "Mert arkayı gösterdi: \"Arka cama bakın! Biri dışarıdan vuruyor!\" Camda, sisin içinden bir el izi belirdi. Sonra buğunun üstüne, parmakla yazılmış gibi üç kelime yazıldı: \"Beni bırakmayın.\"",
      "Murat herkese döndü: \"Ya kapıyı açıp onu içeri çekeceğiz, ya da Talha bu otobüsü buradan çıkaracak. Karar verin!\""
    ].join("\n\n"),
    choices: [
      { key: "A", text: "Yolcular arka kapıyı açıp Baran'ı içeri çekmeye çalışır." },
      { key: "B", text: "Talha direksiyona geçer ve otobüsü sisin içinden geri sürer." }
    ]
  },
  "6A": {
    number: 6, stop: "6. DURAK", title: "Zincir", intro: "",
    body: [
      "Murat arka kapının koluna asıldı. Kapı tıslayarak açıldı ve otobüsün içine buz gibi bir sis doldu. Sisin içinden bir el uzanıyordu. Murat bağırdı: \"Tuttum! Elini tuttum! Ama bir şey onu geri çekiyor!\"",
      "Mert herkese seslendi: \"Murat'ı bırakmayın! Herkes birbirine tutunsun!\" Gölge, Murat'ın beline sarıldı. Mert Gölge'ye, Saliha Mert'e, Öznur ve Nur da Saliha'ya. Koridorda kol kola bir zincir oldular. Yüzsüz yolcular ise yerlerinden kıpırdamadan izliyordu.",
      "Talha şoför koltuğundan bağırdı: \"Otobüs hızlanıyor! Direksiyonu tutmazsam hepimiz savrulacağız!\" Saliha karşılık verdi: \"Talha, sen yolu tut! Biz Baran'ı tutuyoruz!\" Nur saydı: \"Bir… iki… üç… Şimdi çekin!\"",
      "Zincir bir anda geriye savruldu. Baran, sisin içinden koridora yuvarlandı. Sırılsıklamdı, tir tir titriyordu. Arka kapı arkasından gürültüyle kapandı. Öznur ayakkabısını uzattı: \"Baran! İyi misin? Al, ayakkabın burada.\"",
      "Baran nefes nefese anlattı: \"Rıza abiyi gördüm. Sisin içinde bir durak vardı. 1987 yazıyordu. Rıza abi genç hâliyle konuşuyordu.\" Gölge sordu: \"Başka ne gördün?\" Baran'ın sesi titredi: \"Sisin içinde bir otobüs daha var. Aynı plaka, 42 SD 317. İçindeki yolcuların yüzü yoktu. Ama koltuk numaraları… bizim numaralarımızdı.\"",
      "Otobüste kimse nefes almadı. Sonra telsiz cızırdadı. Rıza'nın sesi çok uzaklardan geliyordu: \"Beni duyuyor musunuz? Otobüs durağa yaklaşıyor. Genç hâlim binmek üzere. Elinde biletim var.\"",
      "Telsizden genç bir ses duyuldu: \"Sen kimsin amca? Neden bana öyle bakıyorsun?\" Rıza'nın cevabı geldi: \"Ben senin… yarınınım evlat. Ve ne yapacağıma yolcularım karar verecek.\""
    ].join("\n\n"),
    choices: [
      { key: "A", text: "Rıza genç hâlinin biletini alıp yırtar ve onu otobüse bindirmez." },
      { key: "B", text: "Rıza genç hâlinin elinden tutar ve otobüse onunla birlikte biner." }
    ]
  },
  "7A": {
    number: 7, stop: "7. DURAK", title: "Yüzler", intro: "",
    body: [
      "Rıza, genç hâlinin elinden bileti aldı ve ikiye yırttı. Parçalar sisin içinde süzülüp kayboldu. Genç Rıza bağırdı: \"Ne yapıyorsun amca? O benim eve dönüş biletimdi!\" Rıza'nın sesi titriyordu: \"Bu otobüs seni eve götürmüyor evlat. Beni kırk yıldır bu yolda tutuyor.\"",
      "Farlar durağa vurdu. Otobüsün kapısı açıldı ve bekledi. Kimse binmedi. Sonra kapı kapandı ve otobüs, sisin içine bomboş gitti.",
      "Aynı anda bizim otobüs sarsıldı. Sis yavaş yavaş çekildi ve farların önünde ilk kez gerçek bir asfalt yol belirdi. Talha haykırdı: \"Yol! Bakın, gerçek bir yol var!\" Gölge arkayı gösterdi: \"Yüzsüz yolculara bakın… Bir şey oluyor.\"",
      "Yüzsüz yolcuların yüzleri, buğulu bir camın arkasından bakıyormuş gibi belirmeye başladı. 5 numaralı koltuktaki kadının yüzü netleşti. Elinde sararmış bir bilet vardı. \"Benim adım Selma. 14 Kasım 1987'de bu otobüse binen son yolcuydum. Şoförümüz genç bir delikanlıydı. Adı Rıza'ydı.\"",
      "Murat şaşkınlıkla sordu: \"Yani Rıza abi… sizin şoförünüz müydü?\" Selma başını salladı: \"O gece otobüs yoldan çıktı. Hepimiz o gecede kaldık. Ama şoför binmediyse… belki o gece hiç yaşanmayacak.\"",
      "Arka kapı açıldı. Sisin içinden Rıza girdi. Sırılsıklamdı ama gülümsüyordu. Direksiyona oturdu, sonra dikiz aynasına baktı. Aynada kendi yansıması yoktu. Nur fısıldadı: \"Rıza abi… aynada yoksun.\" Rıza sakindi: \"Biliyorum kızım. Belki ben de artık o gecede kaldım. Ama siz kurtulabilirsiniz.\"",
      "Telsiz cızırdadı: \"Son Durak'a 35 durak kaldı. Yolcu listesi güncellendi. Bir yolcu fazla.\" Saliha dondu kaldı: \"Bir yolcu fazla mı? Kim?\""
    ].join("\n\n"),
    choices: [
      { key: "A", text: "Rıza otobüsü durdurur ve herkesi tek tek sayar." },
      { key: "B", text: "Rıza Selma'ya o gece otobüste kimlerin olduğunu sorar." }
    ]
  },
  "8A": {
    number: 8, stop: "8. DURAK", title: "Sayım", intro: "",
    body: [
      "Rıza frene bastı. Otobüs, kırk yıldır ilk kez, kendi isteğiyle durdu. Farlar yol kenarındaki paslı bir tabelayı aydınlattı: \"Son Durak 35 km.\"",
      "Rıza ayağa kalktı: \"Kimse yerinden kalkmasın. Herkesi tek tek sayacağım.\" Koridorda ağır ağır yürüdü. Her koltuğun önünde durdu, her yüze tek tek baktı. Sonunda durdu: \"Kırk iki koltuk. Ama bu otobüste kırk üç kişi nefes alıyor.\"",
      "Mert şaşkınlıkla sordu: \"Nasıl yani? Biri koltuksuz mu yolculuk ediyor?\" Talha arkayı gösterdi: \"Rıza abi… arka basamakta biri oturuyor.\"",
      "En arkada, kapının basamağında, dizlerini karnına çekmiş küçük bir çocuk oturuyordu. Üstünde, ona büyük gelen, eski bir okul önlüğü vardı. Nur yanına çömeldi: \"Merhaba… Korkma. Senin adın ne?\" Çocuk fısıldadı: \"Bilet almadım. Ama annem bu otobüse bin dedi. Beni şoför amcaya emanet etti.\"",
      "Selma'nın sesi titredi: \"Bu çocuk… o gece benim yanımda oturuyordu. Adı Yusuf'tu. Kazadan sonra onu hiç bulamadılar.\"",
      "Telsiz cızırdadı. Ses her zamankinden soğuktu: \"Fazla yolcu tespit edildi. Bir sonraki durakta bir yolcu inmek zorunda.\" Saliha bağırdı: \"Kim inecek? Rıza abi, kim inecek?\""
    ].join("\n\n"),
    choices: [
      { key: "A", text: "Rıza \"Ben inerim\" der ve şoför koltuğunu Yusuf'a emanet eder." },
      { key: "B", text: "Rıza telsizden 1987'ye seslenir ve Yusuf'un annesini arar." }
    ]
  }
};
