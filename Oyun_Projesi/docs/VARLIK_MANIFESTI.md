# Varlık manifesti

`tools/make_manifest.py` tarafından üretilir; elle düzenlemeyin. Makinece okunur hali: `varlik_manifesti.json`.

- **Karakter:** 14 referans, **14** modeli oyunda.
- **Obje:** 80 referans, **80** modeli oyunda. 40 objenin referans görseli yok (yalnızca `object.md`).
- "Model: YOK" olan hiçbir varlık üretilmedi. Hedef yol, model yapıldığında konacağı yerdir.
- Referans görselleri 3B model değildir ve depoya kopyalanmadı.

## Kimlik eşlemesi

Referans klasörleri eski adları taşır. Klasör kimliği korunur, oyunda ve depoda sağdaki kimlik kullanılır.

| Referans kimliği | Oyun kimliği |
|---|---|
| `CHR_VEYRA` | `CHR_SILA` |
| `CHR_KAEL` | `CHR_ALP` |
| `OBJ_DEFTER_VEYRA` | `OBJ_DEFTER_SILA` |
| `OBJ_DOSYA_VEYRA` | `OBJ_DOSYA_SILA` |
| `OBJ_HARITA_KAEL` | `OBJ_HARITA_ALP` |
| `OBJ_KAEL_TELEFON` | `OBJ_ALP_TELEFON` |

## Oyundaki modeller

| Kimlik | Nerede | Üçgen | Boyut | Animasyon | Referanstan sapma |
|---|---|---|---|---|---|
| `CHR_ALP` | Açılış planı, Hat planı, çağrı portresi, Final (oturan) | 88.404 | 7.02 MB | idle, walk, phone, sit | Yüzde yalnızca göz kırpma, hafif gülümseme ve kaygı var; dudak hareketi yok; ceketin alt cepleri referansta yok |
| `CHR_AYSEL` | Bölüm 2, 3, 4, 8, 14, 16, 18, 19, 20 | 114.602 | 8.43 MB | idle, walk, talk, sit | Hırka kolu ön kolda toplanır, ucunda fitilli manşet var. Kalan: kıvrımlar referanstan az, gevşek saç telleri yok. Yüzde yalnızca göz kırpma, hafif gülümseme ve kaygı var; dudak hareketi yok |
| `CHR_CEMAL` | Bölüm 3, 17, 19 | 78.160 | 7.28 MB | idle, walk, talk, sit | Açık ceket, uzun kravat, kemer, düz paça ve ince kır bıyık yapıldı. Kalan: yüz referanstan genç; gömleğin üst kenarı yaka altında biraz görünür. Yüzde yalnızca göz kırpma, hafif gülümseme ve kaygı var; dudak hareketi yok |
| `CHR_DEFNE` | Bölüm 1 | 87.482 | 7.76 MB | idle, walk, talk, sit | Uzun gri etek, koyu çorap ve küt saç eklendi. Kalan: saç ortadan ayrık ve daha düz, üst yakalı gömlek (referansta yuvarlak yaka). Yüzde yalnızca göz kırpma, hafif gülümseme ve kaygı var; dudak hareketi yok |
| `CHR_ECE_KARAMAN` | Bölüm 1, 3, 10, 16, 19 | 82.297 | 7.24 MB | idle, walk, talk, sit | Açık blazer, örgü kazak, düz paça ve askılı kart yapıldı. Kalan: saç daha düz. Yüzde yalnızca göz kırpma, hafif gülümseme ve kaygı var; dudak hareketi yok |
| `CHR_GUL` | Bölüm 7 | 114.772 | 8.50 MB | idle, walk, talk, sit | At kuyruğu, yaka kartı ve siyah ayakkabı eklendi. Kalan: ayakkabı babet değil, kol biraz kısa. Yüzde yalnızca göz kırpma, hafif gülümseme ve kaygı var; dudak hareketi yok |
| `CHR_HALUK_ERENSOY` | Bölüm 8, 14, 17, 19 | 101.748 | 7.17 MB | idle, walk, talk, sit | Cepte kalem var, önlük eteği otururken dizi izler. Kalan: pantolon kesimi referanstan dar, yüz daha genç. Yüzde yalnızca göz kırpma, hafif gülümseme ve kaygı var; dudak hareketi yok |
| `CHR_NEHIR` | Bölüm 1, 2, 3, 4, 19 | 122.442 | 11.33 MB | idle, walk, talk, sit | Kot dokusu, dikiş ve yüze düşen bukleler yapıldı. Kalan: küçük farklar yaka ve ceket boyunda. Yüzde yalnızca göz kırpma, hafif gülümseme ve kaygı var; dudak hareketi yok |
| `CHR_ORHAN` | Bölüm 1, 2, 4, 5, 8, 19 | 119.390 | 10.02 MB | idle, walk, talk, sit | Uzun kollu kahverengi hırka, ekose gömlek, dolgun kır sakal ve kahverengi ayakkabı eklendi. Kalan: terlik değil bağcıksız ayakkabı. Yüzde yalnızca göz kırpma, hafif gülümseme ve kaygı var; dudak hareketi yok |
| `CHR_RIFAT` | Bölüm 7, 16, 19 | 113.398 | 8.22 MB | idle, walk, talk, sit | Düğmeli polo yaka, görünür fermuar ve daha iri gövde yapıldı. Kalan: polo yakasının ucu ceket yakasının yanından az taşar. Yüzde yalnızca göz kırpma, hafif gülümseme ve kaygı var; dudak hareketi yok |
| `CHR_SILA` | Açılış planı, Hat planı, çağrı portresi (tüm bölümler) | 98.538 | 8.74 MB | idle, walk, phone, sit | Yüzde yalnızca göz kırpma, hafif gülümseme ve kaygı var; dudak hareketi yok; birinci şahıs bedeni yok |
| `OBJ_DOLAP_PLAKA_3DUGME` | 9A dolabı: gövde, menteşeli kapak, 3 ayrı düğme; Yıl 1'de △ ve — aşınmış | 11.508 | 1.14 MB | – | – |
| `OBJ_DUVAR_TELEFONU_KOSE` | Arşivdeki Hat noktası (tüm Hat sahneleri) + eldeki ahize | 13.558 | 0.68 MB | – | Referans hemşire köşesi telefonudur; aynı model arşivde kullanılıyor |
| `OBJ_KAGIT_SEMBOL` | 9A ipucu, arşiv masası (Yıl 1) | 504 | 0.24 MB | – | Referans kâğıda oyundaki şiir satırları eklendi |
| `OBJ_SERVIS_CIZELGE` | 9A ödülü, dolap rafı (Yıl 1) | 1.116 | 0.47 MB | – | **Yorum**, referans görseli yok. |
| `OBJ_ANAHTAR_216` | 9B, saatin arkasındaki kanca (Yıl 0) | 3.180 | 0.26 MB | – | Oyunda 1,5 kat ölçekli; 214/216 yazılı künye oyun metninden eklendi |
| `CHR_BARIS` | 9C'de yalnızca sesi (Yıl 0); Bölüm 11 (K2), 12, 16, 18 (K2), 19 (giriş, K2) | 115.441 | 8.40 MB | idle, walk, talk | Yüzde yalnızca göz kırpma, hafif gülümseme ve kaygı var; dudak hareketi yok; ayakkabı aşınması hafif; kimlik kartında okunur yazı yok |
| `CHR_NURAY_DEMIRTAS` | 9C'de yalnızca sesi (Yıl 0); Bölüm 1–4, 7, 8, 10, 13, 16, 19, 20 | 104.438 | 8.05 MB | idle, walk, talk | Yüzde yalnızca göz kırpma, hafif gülümseme ve kaygı var; dudak hareketi yok; şakaklardaki kırlar referanstan daha az belirgin; kimlik kartında okunur yazı yok |
| `CHR_ZEKI` | Bölüm 2, 10 (arşiv), 19 (hastane girişi) | 91.816 | 8.03 MB | idle, walk, talk | Yüzde yalnızca göz kırpma, hafif gülümseme ve kaygı var; dudak hareketi yok; saç referanstan biraz daha gür ve gri; kemer yeleğin altında kalıyor; kimlik kartında okunur yazı yok |
| `OBJ_DOLAP_ARKA_TAHTA` | Bölüm 15: Oda 216, Alp yana çeker | 840 | 0.69 MB | – | 9B'deki dolap bundan ayrıdır, hâlâ kutu geometridir |
| `OBJ_NOT1` | 9B, Oda 214 dolabı (Yıl 1); arka tahta öne devrilince ardında görünür | 1.728 | 0.60 MB | – | **Yorum**, referans görseli yok. İmza kaynaktaki gibi "— V." (C2:463) |
| `OBJ_DUVAR_SAATI_HEMSIRE` | 9B, hemşire istasyonu duvarı (Yıl 0); kayınca kanca ve anahtar görünür. Yıl 0 koridorunda 9A ve 9C'de de asılı | 5.692 | 0.46 MB | – | Akrep/yelkovan sabit (çalışmaz) |
| `OBJ_INDEKS_SS0417` | 9C, arşiv indeks çekmecesi (Yıl 1); SS-0417 ve çeldirici SS-0471 ayrı kartlar, seçilince döner | 2.124 | 0.73 MB | – | Ön yüzde yalnızca numara var: ayrıntı, bulmaca önceden çözülmesin diye arka yüzde |
| `OBJ_YANGIN_TALIMAT_PANOSU` | 9B, aynı kanca (Yıl 1); kayınca bant izi ve ok görünür | 1.920 | 0.92 MB | – | **Yorum**, referans görseli yok. OYUN İÇİN YAZILMIŞ METİN: kaynak belgede madde metni yok. Boyut 40×60 cm dikey; referans önerisi 60×40 cm yatay tahliye planı. Dikey bırakıldı: C2 9B 'talimat panosu' diyor ve 60 cm boy kancayı, bant izini, oku ve gizli karonun yarısından fazlasını örtüyor |
| `OBJ_YEMEK_ARABASI` | Mutfak, yemekhane ve 9A arşivi | 7.712 | 0.41 MB | – | **Yorum**, referans görseli yok. |
| `OBJ_ZEMIN_KARO` | Zemin kat koridoru: 56 sıra, 280 karo | 2 | 0.04 MB | – | **Yorum**, referans görseli yok. |
| `OBJ_ALP_TELEFON` | Alp'ın dairesi (masada); Bölüm 20: taşın yanında | 1.420 | 0.04 MB | – | Ekranı boş; mesajlar ve çağrılar arayüzde |
| `OBJ_AMPUL_SAFAK` | Bölüm 18: kasa çekmecesi, eldeki ampul, K2 hastaları | 2.444 | 0.13 MB | – | – |
| `OBJ_ANAHTARLIK_NURAY` | Bölüm 16 (Aysel uzatır), Bölüm 18 (masada) | 3.074 | 0.34 MB | – | – |
| `OBJ_BARIS_GUNLUK` | K2 masası | 4.800 | 0.57 MB | – | Yazılar okunmayan çizgilerdir: kaynak defterin metnini vermez |
| `OBJ_BILEKLIK_FINAL` | Final: Alp'ın bileğinde, karakter modelinin parçası | 95.321 | 7.62 MB | idle, walk, talk, sit, situp | Çıtçıtı ve delikleri yok, düz beyaz bant |
| `OBJ_CERCEVE_SUKUN_2009` | Başhekim odası duvarı; Bölüm 17'de yakından okunur | 102 | 0.42 MB | – | Oyunda 1,7 kat büyük; kaynakta metni olmayan maddeler okunmaz çizgidir, süsleme daha sade |
| `OBJ_DOLAP_S` | K2; Bölüm 15'te ŞAFAK etiketiyle | 2.056 | 0.58 MB | – | Referanstan dar; boyası daha yıpranmış, üstte havalandırma yarığı var |
| `OBJ_HOCAM_DEFTERI` | Bölüm 16: Nuray'ın masasının alt çekmecesi | 1.548 | 0.36 MB | – | İngilizce metin alınmadı |
| `OBJ_KARTPOSTAL` | Bölüm 19 (Sıla → Aysel → Alp), Bölüm 20 ve Final (K-17 taşı) | 864 | 0.31 MB | – | Yazılar oyunun metninden; referanstaki İngilizce tabela ve adres kullanılmadı |
| `OBJ_KASA_6HANE` | Başhekim odası (Bölüm 4, 8, 14, 17–19), bonsainin arkasında; kapı ve çekmece açılır | 5.982 | 0.68 MB | – | Boya düz gri; çizik ve aşınma yok denecek kadar az |
| `OBJ_KAYIT_CIHAZI` | Başhekim masası (Bölüm 14, 17, 19); Ece eline alır | 2.500 | 0.17 MB | – | – |
| `OBJ_MANDAL_VIDA` | Bölüm 16: terapi odasının balkon penceresi | 654 | 0.07 MB | – | **Yorum**, referans görseli yok. |
| `OBJ_ONAY_DEFTERI` | Bölüm 18: çekmece açılınca masada | 1.560 | 0.44 MB | – | **Yorum**, referans görseli yok. |
| `OBJ_PANO_KAPI_YENI` | Zemin kat koridoru (Bölüm 10, 11) | 4.468 | 0.46 MB | – | **Yorum**, referans görseli yok. |
| `OBJ_POSTIT_SUCLAMAK` | Bölüm 16: alt çekmece | 288 | 0.07 MB | – | **Yorum**, referans görseli yok. |
| `OBJ_SAKSI_ILAC` | Oda 212 pencere pervazı (Bölüm 8, 10, 13); 13'te kenarda hap | 5.980 | 0.66 MB | – | **Yorum**, referans görseli yok. |
| `OBJ_SOGUTUCU_SK9` | K2 deposu (Bölüm 11, 15) | 1.948 | 0.20 MB | – | **Yorum**, referans görseli yok. |
| `OBJ_SS0417` | Bölüm 12: K2 kayıt odası masası | 1.784 | 0.37 MB | – | **Yorum**, referans görseli yok. Yalnızca seçim formu okunur; öteki sayfalar belge penceresinde |
| `OBJ_SS0534` | Bölüm 15: K2 kayıt odası masası | 1.760 | 0.27 MB | – | **Yorum**, referans görseli yok. |
| `OBJ_TEPSI_MAVI` | Bölüm 13 ve 15: mutfak tezgâhı (13'te boş mavi etiketli tepsi_duz) | 2.342 | 0.21 MB | – | **Yorum**, referans görseli yok. |
| `OBJ_TUSTAKIM_4RENK` | Bölüm 11: pano kapısının yanı; düğmelere basılır | 1.048 | 0.03 MB | – | **Yorum**, referans görseli yok. Oyunda 3 kat büyük: düğmeler rahat seçilsin diye |
| `OBJ_BONSAI` | Başhekim odası | 12.600 | 1.31 MB | – | – |
| `OBJ_BOZUK_PARA` | Bölüm 16: Sıla vidayı bununla söker | 1.684 | 0.12 MB | – | Referans Amerikan dolarıdır; kaynak para birimini yazmaz, oyunda yalnızca "1" yazar |
| `OBJ_BUTCE_SK` | Bölüm 17: Cemal'in masası; bir satırı sarı işaretli | 1.556 | 0.32 MB | – | Tablo sadeleştirildi, İngilizce metin alınmadı |
| `OBJ_EFSANE_KAGIDI` | Bölüm 15: mutfak dolabı kapağının içi; yalnızca Yıl 0 | 552 | 0.10 MB | – | Kumaş değil kâğıt |
| `OBJ_ETIKET_SAFAK` | Bölüm 15: K2'deki ince dolabın üstünde, aynı model | 2.056 | 0.58 MB | – | Referansta yalnızca ŞAFAK yazar; oyunda kaynağın uzun metni de var |
| `OBJ_FOTO_ILK_GRUP` | Bölüm 18: masada, arka yüzü üstte | 280 | 0.09 MB | – | Yalnızca arka yüz ("İlk grup.") görünür; kişilerin olduğu ön yüz yapılmadı |
| `OBJ_KAPAK_V2144` | Bölüm 10: Zeki düşürür | 2.884 | 0.21 MB | – | Kenar yıpranması az |
| `OBJ_KLASOR_MAVI_ETIKETLI` | K2 kayıt odası: 22 klasör | 254 | 0.12 MB | – | Hepsi aynı kalınlıkta; etiketlerde okunur yazı yok |
| `OBJ_KOPRU_KAZIMA` | Bölüm 15: Oda 216, dolabın arkasındaki duvar | 2 | 0.12 MB | – | Referanstan sade; altında kaynağın notu yazılı |
| `OBJ_KOPRU_NOT` | Kazımanın altında, aynı model | 2 | 0.12 MB | – | **Yorum**, referans görseli yok. Ayrı kâğıt değildir; duvara kurşun kalemle yazılı üretildi |
| `OBJ_MEZARLIK_KAYIT` | Bölüm 12: aynı masada | 504 | 0.22 MB | – | **Yorum**, referans görseli yok. K-14 ve K-15 adları okunmaz: kaynak vermez |
| `OBJ_MINE_INDEKS` | Bölüm 10: arşiv masası | 516 | 0.10 MB | – | **Yorum**, referans görseli yok. |
| `OBJ_MINE_TABURCU` | Bölüm 10: arşiv masası | 240 | 0.14 MB | – | **Yorum**, referans görseli yok. |
| `OBJ_MONITOR_K2` | K2, yatak başları ve Bölüm 18 masası | 3.556 | 0.29 MB | – | **Yorum**, referans görseli yok. |
| `OBJ_MUTFAK_DEFTER` | Bölüm 15: mutfak tezgâhı | 1.548 | 0.56 MB | – | **Yorum**, referans görseli yok. |
| `OBJ_NOT_NDEMIRTAS` | Bölüm 13: Alp'ın yatağında | 504 | 0.08 MB | – | **Yorum**, referans görseli yok. |
| `OBJ_PLASTIK_BARDAK_FINAL` | Final: biri dolu biri boş iki bardak | 944 | 0.03 MB | – | **Yorum**, referans görseli yok. |
| `OBJ_SS0231` | Bölüm 12: aynı masada | 3.484 | 0.23 MB | – | **Yorum**, referans görseli yok. Kaynak 'yanındaki raflarda' der; okunsun diye masaya kondu |
| `OBJ_SS0303` | Bölüm 12: aynı masada | 3.724 | 0.24 MB | – | **Yorum**, referans görseli yok. Kaynak 'yanındaki raflarda' der; okunsun diye masaya kondu |
| `OBJ_TEMIZLIK_DOLABI` | Zemin kat koridoru; Bölüm 11'de Sıla içine saklanır | 2.544 | 0.48 MB | – | **Yorum**, referans görseli yok. |
| `OBJ_YATAK_K2` | K2, beş yatak (Bölüm 11, 12, 15, 16, 18, 19) | 12.868 | 1.34 MB | – | **Yorum**, referans görseli yok. |
| `OBJ_YEDEK_ANAHTAR_BASHEKIM` | Bölüm 17: Cemal uzatır | 1.124 | 0.09 MB | – | **Yorum**, referans görseli yok. |
| `OBJ_ANKESORLU_TELEFON_BAHCE` | Bahçe ve hastane kapısı; Yıl 1'de hoparlörü bantlı | 8.290 | 0.59 MB | – | Referanstaki marka ve İngilizce yazılar yok; boya aşınması daha az |
| `OBJ_ARABA_SESSIZ_SERVIS` | Bölüm 3: gece koridoru; battaniyeli, uyuyan hasta | 12.778 | 0.44 MB | – | Sırt iki yastık (referansta tek parça); battaniye katlı değil, hastanın üstünde (C1 3.4) |
| `OBJ_BILEKLIK` | Bölüm 2 (○) ve 3 (—): Sıla bandını kaldırınca yakından | 1.528 | 0.04 MB | – | Ad ve barkod yok: yalnızca bandın iç yüzü görünür. Kişilerin bileğinde düz beyaz bant var |
| `OBJ_DEFTER_SILA` | Bölüm 10: Sıla'nın yatağında | 1.592 | 0.34 MB | – | Yazılar okunmayan çizgidir; öteki bölümlerde defter yalnızca arayüzdedir |
| `OBJ_DOSYA_SILA` | Bölüm 2: istasyon bankosu, kutular görüldükten sonra | 2.016 | 0.38 MB | – | İngilizce metin alınmadı; kaynağın vermediği satırlar okunmaz çizgidir |
| `OBJ_LEVHA_FIZIK_TEDAVI_KAPALI` | Bölüm 3: zemin kat, boyası farklı duvar | 1.148 | 0.16 MB | – | **Yorum**, referans görseli yok. |
| `OBJ_COP_SEPETI_BOS` | Bölüm 2: Oda 216 | 772 | 0.12 MB | – | Torbanın kıvrımları daha sade |
| `OBJ_FINCAN_IKI` | Bölüm 19: Haluk içer | 1.628 | 0.10 MB | – | Tek fincan; Bölüm 5'teki iki fincanlık sahnede kullanılmıyor |
| `OBJ_HARITA_ALP` | Bölüm 1, 2, 4: Alp'ın masası | 504 | 0.19 MB | – | Uydurma bir kıyı: gerçek harita kullanılmadı |
| `OBJ_KART_ZK3` | Bölüm 2: Zeki düşürür, kamera yaklaşır | 518 | 0.02 MB | – | Barkod ve İngilizce yazı yok: kaynakta yalnızca ZK-3 okunur |
| `OBJ_KOLI_MAVI` | Bölüm 2: Nuray'ın ittiği arabada sekiz koli (`koli_arabasi`) | 7.820 | 0.71 MB | – | Referansta dört koli; etiket yazısı okunmaz |
| `OBJ_KROKI_SAHIL` | Oda 214, yatağın başı (Yıl 0) | 504 | 0.27 MB | – | **Yorum**, referans görseli yok. |
| `OBJ_PLAN_FARKI` | Bölüm 3: fark bulununca masada | 504 | 0.24 MB | – | **Yorum**, referans görseli yok. |
| `OBJ_PLAN_HASTANE` | Bölüm 2, 3: imar arşivi masası | 504 | 0.49 MB | – | **Yorum**, referans görseli yok. Koridor ölçek çizgisine göre 24 m çizildi |
| `OBJ_POSTIT_YARIM` | Bölüm 7: resepsiyon | 3.200 | 0.13 MB | – | **Yorum**, referans görseli yok. |
| `OBJ_RESIM_KOPRU` | Bölüm 1: gün salonu masası; oyuncu çizince ev eklenir | 1.008 | 0.45 MB | – | **Yorum**, referans görseli yok. |
| `OBJ_TAKVIM_ODA214` | Bölüm 1: Oda 214 duvarı | 504 | 0.24 MB | – | **Yorum**, referans görseli yok. Kaynak hangi günlerin işaretli olduğunu yazmaz; C2 9'daki çizelge gibi pazartesi ve perşembe seçildi |
| `OBJ_TELEFON_KARTI` | Bölüm 3, 4: ankesörlü telefonun rafı | 882 | 0.04 MB | – | **Yorum**, referans görseli yok. |
| `OBJ_YAPISKAN_CIZGI` | Bölüm 3: bandın altında, aynı model | 730 | 0.02 MB | – | **Yorum**, referans görseli yok. |
| `OBJ_YAPISKAN_HALKA` | Bölüm 2: bandın altında, aynı model | 798 | 0.02 MB | – | **Yorum**, referans görseli yok. |
| `OBJ_YAPISKAN_UCGEN` | Bölüm 2: sepetin dibinde, aynı model; Orhan'la konuşmadan görünmez | 772 | 0.12 MB | – | **Yorum**, referans görseli yok. |
| `OBJ_BAKIMDA_KAGIT` | Bölüm 8: 214'ün kapısı | 564 | 0.19 MB | – | Kâğıt referanstan düz |
| `OBJ_GUN_SALONU_SAATI` | Gün salonu; 9.33'ü gösterir | 4.476 | 0.31 MB | – | Akrep ve yelkovan sabit; saniye ibresi yok |
| `OBJ_KAGIT_BARDAK` | Bölüm 10: Sıla'nın ilacı | 1.248 | 0.06 MB | – | – |
| `OBJ_RUHSAT` | Bölüm 2, 3: imar arşivi rafı | 3.672 | 0.24 MB | – | **Yorum**, referans görseli yok. |

## Referans klasörü olmayan nesneler

**Yorum:** referans görseli yok; biçimleri yazılı tariften ve `GORSEL_YON.md` kurallarından türetildi.

| Dosya | Nerede | Üçgen | Boyut |
|---|---|---|---|
| `assets/models/sedye/sedye.glb` | Bölüm 19: üç sedye | 7.536 | 0.73 MB |
| `assets/models/palto/palto.glb` | Bölüm 19: Haluk'un kolunda, Aysel'in Alp'a verdiği palto | 17.264 | 1.06 MB |
| `assets/models/fotokopi/fotokopi.glb` | Bölüm 10: Ece'nin başında durduğu fotokopi makinesi | 2.460 | 0.24 MB |
| `assets/models/cekmeceli_dolap/cekmeceli_dolap.glb` | Bölüm 16: Nuray'ın çekmeceleri | 1.312 | 0.45 MB |
| `assets/models/taburcu_bos/taburcu_bos.glb` | Bölüm 16: üst çekmecedeki boş formlar | 1.680 | 0.26 MB |
| `assets/models/odeme_emri/odeme_emri.glb` | Bölüm 17: Cemal'in masasındaki ikinci kâğıt | 240 | 0.12 MB |
| `assets/models/tepsi_duz/tepsi_duz.glb` | Bölüm 13 ve 15: adı yazılmamış mavi etiketli tepsiler | 2.352 | 0.19 MB |
| `assets/models/klasor_duz/klasor_duz.glb` | Bölüm 3: Ece'nin ceketine sakladığı klasör | 1.280 | 0.15 MB |
| `assets/models/hap/hap.glb` | Bölüm 13: saksıdaki hap | 256 | 0.01 MB |
| `assets/models/kasik/kasik.glb` | Bölüm 13: Alp'ın çorba kaşığı | 820 | 0.03 MB |
| `assets/models/kaktus/kaktus.glb` | Bölüm 16: Nuray'ın masası | 10.436 | 0.84 MB |
| `assets/models/foto_genc_nuray/foto_genc_nuray.glb` | Bölüm 16: Nuray'ın duvarındaki gençlik fotoğrafı | 470 | 1.42 MB |
| `assets/models/takvim_kasim/takvim_kasim.glb` | Bölüm 8: Oda 212 duvarı | 504 | 0.21 MB |
| `assets/models/takvim_aralik/takvim_aralik.glb` | Bölüm 5: Alp'ın dairesi; 14 Aralık işaretsiz | 504 | 0.21 MB |
| `assets/models/bilgisayar/bilgisayar.glb` | Bölüm 2: imar arşivi masası; ekranda gece vardiyası ilanları (etkileşimli) | 3.806 | 0.42 MB |
| `assets/models/haber_kupuru/haber_kupuru.glb` | Bölüm 5: imar arşivi masası (etkileşimli) | 504 | 0.45 MB |
| `assets/models/hasta_yatagi/hasta_yatagi.glb` | Oda 209, 212, 214, 216, Final ve Alp'ın dairesi | 9.060 | 1.36 MB |
| `assets/models/komodin/komodin.glb` | Hasta odaları | 1.388 | 0.17 MB |
| `assets/models/masa_salon/masa_salon.glb` | Gün salonu | 948 | 0.12 MB |
| `assets/models/masa_yemekhane/masa_yemekhane.glb` | Yemekhane | 684 | 0.10 MB |
| `assets/models/koltuk/koltuk.glb` | Dinlenme köşesi, terapi odası, gün salonu | 4.192 | 0.35 MB |
| `assets/models/radyator/radyator.glb` | Pencere altları | 15.240 | 0.61 MB |
| `assets/models/perde/perde.glb` | Pencereler | 1.832 | 0.14 MB |
| `assets/models/hali/hali.glb` | Terapi, başhemşire, gün salonu, daire | 8 | 0.20 MB |
| `assets/models/kapi_oda/kapi_oda.glb` | Oda kapıları (açılmaz) | 992 | 0.29 MB |
| `assets/models/kapi_metal/kapi_metal.glb` | 3-B, giriş ve teknik kapılar (açılmaz) | 884 | 0.33 MB |
| `assets/models/banko_istasyon/banko_istasyon.glb` | Hemşire istasyonu | 1.172 | 0.12 MB |
| `assets/models/banko_giris/banko_giris.glb` | Hastane girişi | 1.388 | 0.21 MB |
| `assets/models/tezgah_mutfak/tezgah_mutfak.glb` | Mutfak | 1.172 | 0.16 MB |
| `assets/models/tezgah_servis/tezgah_servis.glb` | Yemekhane | 1.820 | 0.18 MB |
| `assets/models/tezgah_istasyon/tezgah_istasyon.glb` | Hemşire istasyonu | 740 | 0.14 MB |
| `assets/models/tezgah_daire/tezgah_daire.glb` | Alp'ın dairesi | 956 | 0.11 MB |
| `assets/models/ocak/ocak.glb` | Mutfak | 3.516 | 0.31 MB |
| `assets/models/dosya_dolabi/dosya_dolabi.glb` | Bürolar ve arşiv | 1.324 | 0.23 MB |
| `assets/models/pano_mantar/pano_mantar.glb` | Giriş, istasyon, yemekhane, terapi | 1.308 | 0.23 MB |
| `assets/models/bank_koridor/bank_koridor.glb` | 1. kat koridoru, Bölüm 14 | 1.128 | 0.27 MB |
| `assets/models/bank_bahce/bank_bahce.glb` | Bahçe | 692 | 0.25 MB |
| `assets/models/agac/agac.glb` | Bahçe, hastane kapısı | 17.912 | 1.02 MB |
| `assets/models/su_deposu/su_deposu.glb` | Bahçede uzakta | 2.072 | 0.39 MB |
| `assets/models/cesme/cesme.glb` | Bahçe | 840 | 0.19 MB |
| `assets/models/korkuluk/korkuluk.glb` | Merdiven | 464 | 0.25 MB |
| `assets/models/menfez/menfez.glb` | Koridor, mutfak, yemekhane | 552 | 0.16 MB |
| `assets/models/elektrik_anahtari/elektrik_anahtari.glb` | Oda kapılarının yanı | 216 | 0.04 MB |

## Referans klasörü olmayan karakter modelleri

**Yorum:** referans görseli yok; görünüşleri yazılı rolden ve `GORSEL_YON.md` kurallarından türetildi.

| Dosya | Kim | Üçgen | Boyut |
|---|---|---|---|
| `assets/characters/hatice.glb` | Hatice; mutfak önlüğü eklendi | 103.600 | 7.79 MB |
| `assets/characters/meltem.glb` | Meltem | 102.904 | 7.80 MB |
| `assets/characters/tuna.glb` | Tuna; ayrıca Bölüm 19'daki Denetçi, Nuray'a eşlik eden görevli ve sağlık ekibinden biri | 95.949 | 7.37 MB |
| `assets/characters/gorevli.glb` | Final Görevlisi; ayrıca Bölüm 19'daki Doktor ve sağlık ekibinden ikisi (maskeli) | 91.773 | 7.21 MB |
| `assets/characters/hemsire.glb` | Final Hemşiresi | 105.162 | 7.99 MB |
| `assets/characters/alp_hasta.glb` | Final: Alp, hastane kıyafeti ve bileklik | 95.321 | 7.62 MB |
| `assets/characters/hasta_k.glb` | K2 hastası | 102.194 | 7.27 MB |
| `assets/characters/hasta_e.glb` | K2 hastası | 95.039 | 7.00 MB |

## Dalga 0 — Dikey dilim

| Kimlik | Ad | Sahne / kaynak | Öncelik | Yöntem | Ref. görsel | Model | Hedef yol |
|---|---|---|---|---|---|---|---|
| `CHR_ALP` | Alp | tüm bölümler + Final | hero | 3d_model + rig | 1 | **oyunda** | `assets/characters/alp.glb` |
| `CHR_AYSEL` | Aysel | 02_02 03_04 03_05 04_04 08_03 14_03 16_06 19_01 19_04 19_05 20_02 20_04 | hero | 3d_model + rig | 1 | **oyunda** | `assets/characters/aysel.glb` |
| `CHR_CEMAL` | Cemal Bey | 03_07 17_01 20_04 | hero | 3d_model + rig | 1 | **oyunda** | `assets/characters/cemal.glb` |
| `CHR_DEFNE` | Defne | 01_03 02_01 02_02 12_02 15_02 20_01 20_04 | hero | 3d_model + rig | 1 | **oyunda** | `assets/characters/defne.glb` |
| `CHR_ECE_KARAMAN` | Dr. Ece Karaman | 01_04 03_06 10_03 16_02 16_03 20_04 | hero | 3d_model + rig | 1 | **oyunda** | `assets/characters/ece.glb` |
| `CHR_GUL` | Gül | 07_02 20_04 | hero | 3d_model + rig | 1 | **oyunda** | `assets/characters/gul.glb` |
| `CHR_HALUK_ERENSOY` | Prof. Dr. Haluk Erensoy | 08_01 13_02 17_02 17_04 19_02 20_04 | hero | 3d_model + rig | 1 | **oyunda** | `assets/characters/haluk.glb` |
| `CHR_NEHIR` | Nehir | 01_01 01_03 02_01 03_02 03_04 04_05 19_04 20_04 | hero | 3d_model + rig | 1 | **oyunda** | `assets/characters/nehir.glb` |
| `CHR_ORHAN` | Orhan | 01_03 02_03 04_02 08_04 19_03 19_04 20_04 | hero | 3d_model + rig | 1 | **oyunda** | `assets/characters/orhan.glb` |
| `CHR_RIFAT` | Rıfat | 07_03 16_06 19_01 20_04 | hero | 3d_model + rig | 1 | **oyunda** | `assets/characters/rifat.glb` |
| `CHR_SILA` | Sıla | tüm bölümler | hero | 3d_model + rig | 1 | **oyunda** | `assets/characters/sila.glb` |
| `OBJ_DOLAP_PLAKA_3DUGME` | Üç Düğmeli Dolap Plakası | C2 9A; H1 SCN_09A | hero | 3d_model | 1 | **oyunda** | `assets/models/dolap_plaka_3dugme/dolap_plaka_3dugme.glb` |
| `OBJ_DUVAR_TELEFONU_KOSE` | Hemşire Dinlenme Köşesi Duvar Telefonu | C1 1.5; C2 8.6; H2 EK1 | hero | 3d_model | 1 | **oyunda** | `assets/models/duvar_telefonu/duvar_telefonu.glb`<br>`assets/models/duvar_telefonu/ahize.glb` |
| `OBJ_KAGIT_SEMBOL` | Orhan'ın Üç Sembol Kâğıdı | C1 0.2, 1.3 | hero | texture_only | 1 | **oyunda** | `assets/models/kagit_sembol/kagit_sembol.glb` |
| `OBJ_SERVIS_CIZELGE` | Gece Servis Çizelgesi | C2 9A; D 6; H1 SCN_09A | hero | texture_only | yok | **oyunda** | `assets/models/servis_cizelge/servis_cizelge.glb` |
| `OBJ_ANAHTAR_216` | 216 / Yedek Anahtar (saatin arkası) | C2 9B; C3 14.3; H2 SCN_14_03 | normal | simple_mesh | 2 | **oyunda** | `assets/models/anahtar_216/anahtar_216.glb` |

## Dalga 1 — Bölüm 9 sahnelerini tamamlayanlar

| Kimlik | Ad | Sahne / kaynak | Öncelik | Yöntem | Ref. görsel | Model | Hedef yol |
|---|---|---|---|---|---|---|---|
| `CHR_BARIS` | Barış | 02_04 09C 11_03 12_04 16_06 18_03 18_04 20_04 | hero | 3d_model + rig | 1 | **oyunda** | `assets/characters/baris.glb` |
| `CHR_NURAY_DEMIRTAS` | Nuray Demirtaş | 01_02 02_02 02_04 02_05 03_04 04_04 04_05 07_03 08_02 09C 10_06 13_02 16_04 16_06 19_03 20_02 20_04 | hero | 3d_model + rig | 1 | **oyunda** | `assets/characters/nuray.glb` |
| `CHR_ZEKI` | Zeki | 02_04 09A 10_04 19_01 20_04 | hero | 3d_model + rig | 1 | **oyunda** | `assets/characters/zeki.glb` |
| `OBJ_DOLAP_ARKA_TAHTA` | Dolap Arka Tahtası | C1 4.1, 4.5; C2 9B; H1 SCN_04_01 | hero | simple_mesh | 1 | **oyunda** | `assets/models/dolap_arka_tahta/dolap_arka_tahta.glb` |
| `OBJ_NOT1` | Not-1 (Sıla'nın Mektubu) | C1 4.1; C2 9B; H1 SCN_04_01, SCN_09B | hero | texture_only | yok | **oyunda** | `assets/models/not1_mektup/not1_mektup.glb` |
| `OBJ_DUVAR_SAATI_HEMSIRE` | Hemşire İstasyonu Duvar Saati | C2 9B; H2 EK1 | normal | simple_mesh | 1 | **oyunda** | `assets/models/duvar_saati/duvar_saati.glb` |
| `OBJ_INDEKS_SS0417` | SS-0417 İndeks Kartı | C2 9C; H1 SCN_09C | normal | texture_only | 1 | **oyunda** | `assets/models/indeks_kartlari/indeks_kartlari.glb` |
| `OBJ_YANGIN_TALIMAT_PANOSU` | Yangın Talimat Panosu | C2 9B; H2 EK1 | normal | texture_only | yok | **oyunda** | `assets/models/yangin_panosu/yangin_panosu.glb` |
| `OBJ_YEMEK_ARABASI` | Yemek Arabası | C1 3.5; C2 9.0 | normal | simple_mesh | yok | **oyunda** | `assets/models/yemek_arabasi/yemek_arabasi.glb` |
| `OBJ_ZEMIN_KARO` | Zemin Karosu (60 cm) | C1 3.3; C2 9B, 10.5; H1 SCN_03_03 | normal | simple_mesh | yok | **oyunda** | `assets/models/zemin_karo/zemin_karo.glb` |

## Dalga 2 — Bölüm 10–20 + Final, öncelikli

| Kimlik | Ad | Sahne / kaynak | Öncelik | Yöntem | Ref. görsel | Model | Hedef yol |
|---|---|---|---|---|---|---|---|
| `OBJ_ALP_TELEFON` | Alp'in Telefonu | C2 5.3; C3 12.1, 14.1 | hero | simple_mesh | 1 | **oyunda** | `assets/models/alp_telefon/alp_telefon.glb` |
| `OBJ_AMPUL_SAFAK` | Şafak Ampulü (x4) | C4 18.2-18.4; H2 SCN_18_02 | hero | simple_mesh | 2 | **oyunda** | `assets/models/ampul_safak/ampul_safak.glb` |
| `OBJ_ANAHTARLIK_NURAY` | Nuray'ın Üçgen Plaketli Anahtarlığı | C1 1.2; C4 16.4, 17.3, 18.2; H1 SCN_01_02; H2 SCN_16_04 | hero | 3d_model | 2 | **oyunda** | `assets/models/anahtarlik_nuray/anahtarlik_nuray.glb` |
| `OBJ_BARIS_GUNLUK` | Barış'ın Günlüğü | C3 11.3; H2 SCN_11_03 | hero | simple_mesh | 1 | **oyunda** | `assets/models/baris_gunluk/baris_gunluk.glb` |
| `OBJ_BILEKLIK_FINAL` | Final Odası Bilekliği | C4 Final; H2 SCN_F_01 | hero | simple_mesh | 1 | **oyunda** | `assets/characters/alp_hasta.glb` |
| `OBJ_CERCEVE_SUKUN_2009` | Sükûn Protokolü Çerçevesi (12 Mart 2009) | C4 17.2-17.3, 18.2; H2 SCN_17_02 | hero | simple_mesh | 1 | **oyunda** | `assets/models/cerceve_sukun_2009/cerceve_sukun_2009.glb` |
| `OBJ_DOLAP_S` | 'Ş—' Kilitli İnce Dolap | C3 11.3, 15.3; H2 SCN_15_03 | hero | simple_mesh | 1 | **oyunda** | `assets/models/dolap_s/dolap_s.glb` |
| `OBJ_HOCAM_DEFTERI` | 'Hocam' Defteri | C4 16.4; H2 SCN_16_04 | hero | simple_mesh | 1 | **oyunda** | `assets/models/hocam_defteri/hocam_defteri.glb` |
| `OBJ_KARTPOSTAL` | Kartpostal (Mavi Sayfa) | C1 1.1, 1.5, 4.3; C4 19.4, 20.1; H1 SCN_01_05 | hero | simple_mesh | 1 | **oyunda** | `assets/models/kartpostal/kartpostal.glb` |
| `OBJ_KASA_6HANE` | Kasa (6 haneli) | C4 17.2-17.3, 18.2; H2 SCN_17_02 | hero | 3d_model | 1 | **oyunda** | `assets/models/kasa_6hane/kasa_6hane.glb` |
| `OBJ_KAYIT_CIHAZI` | Haluk'un Kayıt Cihazı (yeşil ışık) | C4 14.1, 17.4, 19.2; H2 SCN_14_01 | hero | simple_mesh | 1 | **oyunda** | `assets/models/kayit_cihazi/kayit_cihazi.glb` |
| `OBJ_MANDAL_VIDA` | Balkon Mandalı ve Vida | C4 16.1-16.2; H2 SCN_16_02 | hero | simple_mesh | yok | **oyunda** | `assets/models/mandal_vida/mandal_vida.glb` |
| `OBJ_ONAY_DEFTERI` | Onay Defteri (H.E.) | C4 18.2; H2 SCN_18_02 | hero | simple_mesh | yok | **oyunda** | `assets/models/onay_defteri/onay_defteri.glb` |
| `OBJ_PANO_KAPI_YENI` | Elektrik Panosu Kapısı | C2 10.5; C3 11.2; H1 SCN_10_05 | hero | 3d_model | yok | **oyunda** | `assets/models/pano_kapi_yeni/pano_kapi_yeni.glb` |
| `OBJ_POSTIT_SUCLAMAK` | 'Başhemşireyi suçlamak kolay…' Notu | C4 16.4-16.5; H2 SCN_16_04 | hero | texture_only | yok | **oyunda** | `assets/models/postit_suclamak/postit_suclamak.glb` |
| `OBJ_SAKSI_ILAC` | Saksı (ilaç saklama) | C2 10.1; C3 13.1; H1 SCN_10_01 | hero | simple_mesh | yok | **oyunda** | `assets/models/saksi_ilac/saksi_ilac.glb` |
| `OBJ_SOGUTUCU_SK9` | SK-9 Soğutucu Dolap | C3 11.3, 15.3; H2 SCN_11_03 | hero | 3d_model | yok | **oyunda** | `assets/models/sogutucu_sk9/sogutucu_sk9.glb` |
| `OBJ_SS0417` | SS-0417 Dosyası (5 sayfa) | C3 12.1; H2 SCN_12_01 | hero | simple_mesh | yok | **oyunda** | `assets/models/ss0417/ss0417.glb` |
| `OBJ_SS0534` | SS-0534 (Alp) Dosyası | C3 15.3; H2 SCN_15_03 | hero | simple_mesh | yok | **oyunda** | `assets/models/ss0534/ss0534.glb` |
| `OBJ_TEPSI_MAVI` | Mavi Etiketli Tepsi | C3 13.3, 15.1; H2 SCN_13_03 | hero | simple_mesh | yok | **oyunda** | `assets/models/tepsi_mavi/tepsi_mavi.glb` |
| `OBJ_TUSTAKIM_4RENK` | 4 Renkli Tuş Takımı | C3 11.2; H2 SCN_11_02 | hero | 3d_model | yok | **oyunda** | `assets/models/tustakim_4renk/tustakim_4renk.glb` |

## Dalga 3 — Bölüm 10–20 + Final, diğer

| Kimlik | Ad | Sahne / kaynak | Öncelik | Yöntem | Ref. görsel | Model | Hedef yol |
|---|---|---|---|---|---|---|---|
| `OBJ_BONSAI` | Bonsai (Başhekim Odası) | C2 8.1; C4 18.2, 19.2 | normal | simple_mesh | 1 | **oyunda** | `assets/models/bonsai/bonsai.glb` |
| `OBJ_BOZUK_PARA` | Bozuk Para | C4 16.2; H2 SCN_16_02 | normal | simple_mesh | 1 | **oyunda** | `assets/models/bozuk_para/bozuk_para.glb` |
| `OBJ_BUTCE_SK` | SK Bütçe Sayfaları | C1 3.7; C4 17.1; H1 SCN_03_07 | normal | texture_only | 1 | **oyunda** | `assets/models/butce_sk/butce_sk.glb` |
| `OBJ_EFSANE_KAGIDI` | Renk Efsanesi Kâğıdı | C3 15.1; H2 SCN_15_01 | normal | texture_only | 1 | **oyunda** | `assets/models/efsane_kagidi/efsane_kagidi.glb` |
| `OBJ_ETIKET_SAFAK` | ŞAFAK Etiketi | C3 15.3, 18.2 | normal | texture_only | 1 | **oyunda** | `assets/models/dolap_s/dolap_s.glb` |
| `OBJ_FOTO_ILK_GRUP` | İlk Grup Fotoğrafı | C4 18.2; H2 | normal | texture_only | 1 | **oyunda** | `assets/models/foto_ilk_grup/foto_ilk_grup.glb` |
| `OBJ_KAPAK_V2144` | Boş Dosya Kapağı V-2144/K | C2 10.4; H1 SCN_10_04 | normal | simple_mesh | 1 | **oyunda** | `assets/models/kapak_v2144/kapak_v2144.glb` |
| `OBJ_KLASOR_MAVI_ETIKETLI` | Mavi Etiketli Klasörler | C3 11.3 | normal | simple_mesh | 1 | **oyunda** | `assets/models/klasor_mavi_etiketli/klasor_mavi_etiketli.glb` |
| `OBJ_KOPRU_KAZIMA` | Duvara Kazınmış Köprü | C1 2.1; C3 15.2; H1 SCN_02_01 | normal | texture_only | 1 | **oyunda** | `assets/models/kopru_kazima/kopru_kazima.glb` |
| `OBJ_KOPRU_NOT` | Defne'nin Notu: 'Köprü hâlâ duruyor' | C3 15.2; H2 SCN_15_02 | normal | texture_only | yok | **oyunda** | `assets/models/kopru_kazima/kopru_kazima.glb` |
| `OBJ_MEZARLIK_KAYIT` | Mezarlık Kayıt Listesi (K-14…K-17) | C3 12.2; D 2 | normal | texture_only | yok | **oyunda** | `assets/models/mezarlik_kayit/mezarlik_kayit.glb` |
| `OBJ_MINE_INDEKS` | Mine İndeks Kartı (17 Eylül) | C2 10.2; H1 SCN_10_02 | normal | texture_only | yok | **oyunda** | `assets/models/mine_indeks/mine_indeks.glb` |
| `OBJ_MINE_TABURCU` | Mine'nin Sahte Taburcu Formu | C2 10.2; H1 SCN_10_02 | normal | texture_only | yok | **oyunda** | `assets/models/mine_taburcu/mine_taburcu.glb` |
| `OBJ_MONITOR_K2` | K2 Hasta Monitörleri | C3 11.3; C4 18.3-18.4 | normal | simple_mesh | yok | **oyunda** | `assets/models/monitor_k2/monitor_k2.glb` |
| `OBJ_MUTFAK_DEFTER` | Mutfak Defteri | C3 15.1; H2 SCN_15_01 | normal | texture_only | yok | **oyunda** | `assets/models/mutfak_defter/mutfak_defter.glb` |
| `OBJ_NOT_NDEMIRTAS` | 'Odanız temizlenmiştir' Notu | C3 13.1; H2 SCN_13_01 | normal | texture_only | yok | **oyunda** | `assets/models/not_ndemirtas/not_ndemirtas.glb` |
| `OBJ_PLASTIK_BARDAK_FINAL` | Final Odası Plastik Bardakları | H2 SCN_F_01 | normal | simple_mesh | yok | **oyunda** | `assets/models/plastik_bardak_final/plastik_bardak_final.glb` |
| `OBJ_SS0231` | SS-0231 (Mine) Dosyası | C3 12.2 | normal | simple_mesh | yok | **oyunda** | `assets/models/ss0231/ss0231.glb` |
| `OBJ_SS0303` | SS-0303 (Defne) Dosyası | C3 12.2 | normal | simple_mesh | yok | **oyunda** | `assets/models/ss0303/ss0303.glb` |
| `OBJ_TEMIZLIK_DOLABI` | Temizlik Dolabı (Y0) | H2 SCN_11_02 | normal | simple_mesh | yok | **oyunda** | `assets/models/temizlik_dolabi/temizlik_dolabi.glb` |
| `OBJ_YATAK_K2` | K2 Hasta Yatağı | C3 11.3 | normal | simple_mesh | yok | **oyunda** | `assets/models/yatak_k2/yatak_k2.glb` |
| `OBJ_YEDEK_ANAHTAR_BASHEKIM` | Başhekim Odası Yedek Anahtarı | C4 17.1; H2 SCN_17_01 | normal | simple_mesh | yok | **oyunda** | `assets/models/yedek_anahtar_bashekim/yedek_anahtar_bashekim.glb` |

## Dalga 4 — Yalnızca Bölüm 0–8'de geçenler

| Kimlik | Ad | Sahne / kaynak | Öncelik | Yöntem | Ref. görsel | Model | Hedef yol |
|---|---|---|---|---|---|---|---|
| `OBJ_ANKESORLU_TELEFON_BAHCE` | Bahçe Ankesörlü Telefonu | C1 0.1, 3.9, 4.3; C2 7.1; H2 EK1 | hero | 3d_model | 1 | **oyunda** | `assets/models/ankesorlu_telefon/ankesorlu_telefon.glb` |
| `OBJ_ARABA_SESSIZ_SERVIS` | Sessiz Servis Arabası | C1 1.6, 3.4, 4.4; H1 SCN_03_04 | hero | 3d_model | 1 | **oyunda** | `assets/models/araba_servis/araba_servis.glb`<br>`assets/models/battaniye/battaniye.glb` |
| `OBJ_BILEKLIK` | Hasta Bilekliği | C1 0.2, 2.3, 3.8; H1 SCN_02_03 | hero | simple_mesh | 1 | **oyunda** | `assets/models/bileklik_halka/bileklik_halka.glb`<br>`assets/models/bileklik_cizgi/bileklik_cizgi.glb` |
| `OBJ_DEFTER_SILA` | Sıla'nın Defteri | C1 1.1, 0.5; H1 SCN_01_01 | hero | simple_mesh | 1 | **oyunda** | `assets/models/defter_sila/defter_sila.glb` |
| `OBJ_DOSYA_SILA` | Sıla'nın Hasta Dosyası | C1 2.7; H1 SCN_02_07 | hero | simple_mesh | 1 | **oyunda** | `assets/models/dosya_sila/dosya_sila.glb` |
| `OBJ_LEVHA_FIZIK_TEDAVI_KAPALI` | 3-B 'Fizik Tedavi — Kapalı' Levhası | C1 2.5, 3.3; D 4 | hero | simple_mesh | yok | **oyunda** | `assets/models/levha_fizik_tedavi/levha_fizik_tedavi.glb` |
| `OBJ_COP_SEPETI_BOS` | Boş Çöp Sepeti (216) | C1 2.1, 2.3 | normal | simple_mesh | 1 | **oyunda** | `assets/models/cop_sepeti/cop_sepeti.glb` |
| `OBJ_FINCAN_IKI` | İki Fincan (biri kuru) | C2 5.1; D 7(10); H1 SCN_05_01 | normal | simple_mesh | 1 | **oyunda** | `assets/models/fincan/fincan.glb` |
| `OBJ_HARITA_ALP` | Alp'in Masa Haritası | C1 1.5 | normal | texture_only | 1 | **oyunda** | `assets/models/harita_alp/harita_alp.glb` |
| `OBJ_KART_ZK3` | Zeki'nin Arşiv Kartı (ZK-3) | C1 2.4; H1 SCN_02_04 | normal | simple_mesh | 1 | **oyunda** | `assets/models/kart_zk3/kart_zk3.glb` |
| `OBJ_KOLI_MAVI` | Mavi Etiketli Koli | C1 2.5; H1 SCN_02_05 | normal | simple_mesh | 1 | **oyunda** | `assets/models/koli_mavi/koli_mavi.glb`<br>`assets/models/koli_arabasi/koli_arabasi.glb` |
| `OBJ_KROKI_SAHIL` | Sıla'nın Sahil Kasabası Krokisi | C1 1.1 | normal | texture_only | yok | **oyunda** | `assets/models/kroki_sahil/kroki_sahil.glb` |
| `OBJ_PLAN_FARKI` | Plan Farkı Notu (10 m) | C1 3.3; H1 SCN_03_03 | normal | texture_only | yok | **oyunda** | `assets/models/plan_farki/plan_farki.glb` |
| `OBJ_PLAN_HASTANE` | Hastanenin Resmî İnşaat Planı | C1 2.6, 3.3; H1 SCN_02_06 | normal | texture_only | yok | **oyunda** | `assets/models/plan_hastane/plan_hastane.glb` |
| `OBJ_POSTIT_YARIM` | Yarım Numara Notu | C2 7.4; H1 SCN_07_04 | normal | texture_only | yok | **oyunda** | `assets/models/postit_yarim/postit_yarim.glb` |
| `OBJ_RESIM_KOPRU` | Defne'nin Köprü Resmi | C1 1.3; H1 SCN_01_03 | normal | texture_only | yok | **oyunda** | `assets/models/resim_kopru/resim_kopru.glb` |
| `OBJ_TAKVIM_ODA214` | Oda 214 Duvar Takvimi | C1 1.1 | normal | texture_only | yok | **oyunda** | `assets/models/takvim_oda214/takvim_oda214.glb` |
| `OBJ_TELEFON_KARTI` | Telefon Kartı | C1 0.3 | normal | simple_mesh | yok | **oyunda** | `assets/models/telefon_karti/telefon_karti.glb` |
| `OBJ_YAPISKAN_CIZGI` | Yapışkan: Çizgi (—) | C1 0.2, 3.8 | normal | texture_only | yok | **oyunda** | `assets/models/bileklik_cizgi/bileklik_cizgi.glb` |
| `OBJ_YAPISKAN_HALKA` | Yapışkan: Halka (○) | C1 0.2, 2.3 | normal | texture_only | yok | **oyunda** | `assets/models/bileklik_halka/bileklik_halka.glb` |
| `OBJ_YAPISKAN_UCGEN` | Yapışkan: Üçgen (△) | C1 0.2, 2.3, 3.4 | normal | texture_only | yok | **oyunda** | `assets/models/cop_sepeti/cop_sepeti.glb` |
| `OBJ_BAKIMDA_KAGIT` | 'Bakımda' Kâğıdı (214) | C2 8.3; H1 SCN_08_03 | background | texture_only | 1 | **oyunda** | `assets/models/bakimda_kagit/bakimda_kagit.glb` |
| `OBJ_GUN_SALONU_SAATI` | Gün Salonu Saati (3 dk ileri) | C1 1.4 | background | simple_mesh | 1 | **oyunda** | `assets/models/gun_salonu_saati/gun_salonu_saati.glb` |
| `OBJ_KAGIT_BARDAK` | Küçük Kâğıt İlaç Bardağı | C1 1.2; H1 SCN_01_02 | background | simple_mesh | 1 | **oyunda** | `assets/models/kagit_bardak/kagit_bardak.glb` |
| `OBJ_RUHSAT` | Hastane Ruhsat Dosyası | C1 2.6; H1 SCN_02_06 | background | texture_only | yok | **oyunda** | `assets/models/ruhsat/ruhsat.glb` |
