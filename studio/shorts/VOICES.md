# Ses kütüphanesi (seslendirme)

Kullanıcı isteği (13 Ara 2026): videolarda kullanmak için çok sayıda kaliteli, insan gibi konuşan hazır ses. Bu dosya hangi seslerin nereden geldiğini ve lisansını kaydeder.

## 1. Ana kaynak: Kokoro TTS (önerilen, varsayılan)
- Açık ağırlıklı model, **Apache-2.0 lisansı** → para kazanan YouTube videoları dahil ticari kullanım serbest, isim verme şartı yok.
- Bilgisayarda/oturumda yerel çalışır: ücretsiz, kota yok, API anahtarı yok.
- Model dosyaları: https://github.com/thewh1teagle/kokoro-onnx/releases/tag/model-files-v1.0 (`kokoro-v1.0.onnx`, `voices-v1.0.bin`). `engine.py` ilk kullanımda `/tmp/kokoro`'ya indirir, `pip install kokoro-onnx soundfile` yapar.
- Spec'te `"voice": "af_heart"` gibi Kokoro adı yazmak yeter; engine otomatik Kokoro'yu kullanır.
- 28 İngilizce ses (Amerikan 20, İngiliz 8). Toplam 54 ses (Japonca, Çince, İspanyolca, Fransızca, Hintçe, İtalyanca, Portekizce de var). **Türkçe yok.**
- Ses kataloğu dinleme dosyası: kullanıcıya `Neuron_Snack_ses_katalogu.mp3` olarak gönderildi ("Voice number N" sırası aşağıdaki tabloyla aynı).

| No | Ses | Tür | Kalite notu (model yazarının puanı) | Kullanım önerisi |
|---|---|---|---|---|
| 1 | af_alloy | 🇺🇸 kadın | C | yedek |
| 2 | af_aoede | 🇺🇸 kadın | C+ | anlatım |
| 3 | af_bella | 🇺🇸 kadın | **A-** | ⭐ enerjik yarış / quiz |
| 4 | af_heart | 🇺🇸 kadın | **A** | ⭐ ana anlatıcı |
| 5 | af_jessica | 🇺🇸 kadın | D | kullanma |
| 6 | af_kore | 🇺🇸 kadın | C+ | anlatım |
| 7 | af_nicole | 🇺🇸 kadın (fısıltımsı) | B- | ⭐ illüzyon / sakin, ASMR tonu |
| 8 | af_nova | 🇺🇸 kadın | C | yedek |
| 9 | af_river | 🇺🇸 kadın | D | kullanma |
| 10 | af_sarah | 🇺🇸 kadın | C+ | anlatım |
| 11 | af_sky | 🇺🇸 kadın | C- | yedek |
| 12 | am_adam | 🇺🇸 erkek | F+ | kullanma |
| 13 | am_echo | 🇺🇸 erkek | D | kullanma |
| 14 | am_eric | 🇺🇸 erkek | D | kullanma |
| 15 | am_fenrir | 🇺🇸 erkek | C+ | ⭐ heyecanlı spiker |
| 16 | am_liam | 🇺🇸 erkek | D | kullanma |
| 17 | am_michael | 🇺🇸 erkek | C+ | ⭐ erkek ana anlatıcı |
| 18 | am_onyx | 🇺🇸 erkek (kalın) | D | gerilim cümleleri |
| 19 | am_puck | 🇺🇸 erkek | C+ | ⭐ eğlenceli / maskot |
| 20 | am_santa | 🇺🇸 erkek (Noel Baba) | D- | yılbaşı özel |
| 21 | bf_alice | 🇬🇧 kadın | D | kullanma |
| 22 | bf_emma | 🇬🇧 kadın | B- | ⭐ İngiliz kadın anlatıcı |
| 23 | bf_isabella | 🇬🇧 kadın | C | yedek |
| 24 | bf_lily | 🇬🇧 kadın | D | kullanma |
| 25 | bm_daniel | 🇬🇧 erkek | D | kullanma |
| 26 | bm_fable | 🇬🇧 erkek | C | hikâye |
| 27 | bm_george | 🇬🇧 erkek | C | ⭐ belgesel tonu |
| 28 | bm_lewis | 🇬🇧 erkek | D+ | yedek |

**Dönüşümlü kullanım (KULLANICININ SEÇİMİ, 13 Ara 2026 — katalog no 1 3 5 7 12 13 16 18 20 21 22 23 25 26 28):**
af_alloy, af_bella, af_jessica, af_nicole, am_adam, am_echo, am_liam, am_onyx, am_santa, bf_alice, bf_emma, bf_isabella, bm_daniel, bm_fable, bm_lewis.
Sadece bu 15 sesi sırayla kullan; aynı sesi art arda iki videoda kullanma. Listede olmayan seslere (ör. af_heart) kullanıcı istemedikçe geçme.

## 2. Eski kaynak: edge-tts (Microsoft Edge sesleri) — artık yedek
- Kod hâlâ destekliyor (`en-US-AvaNeural` gibi adlar).
- **Dikkat:** Microsoft, Azure aboneliği olmadan bu servisin ticari kullanımının kurallarına aykırı olabileceğini söylüyor. Para kazanma (YPP) riski olmasın diye yeni videolarda Kokoro kullan.

## 3. En gerçekçi seçenek (isteğe bağlı, ücretli): ElevenLabs
- Binlerce gerçek insan sesinden klonlanmış "Voice Library", Türkçe sesler dahil, en doğal sonuç.
- Ücretsiz plan ticari kullanıma **izin vermez** ve isim verme ister. Para kazanan kanal için en az Starter (~6 $/ay) gerekir.
- API bu ortamdan erişilebilir; kullanıcı ElevenLabs hesabı açıp API anahtarı verirse engine'e eklenebilir. (claude.ai'daki ElevenLabs bağlayıcısı sesli asistan ajanları içindir, seslendirme için değil.)

## 4. Türkçe (Apartman 13 gibi Türkçe içerik için)
- Kokoro'da Türkçe yok. Seçenekler: ElevenLabs (ücretli, en iyi), Azure AI Speech `tr-TR` sesleri (ücretli katmanda ticari serbest).
