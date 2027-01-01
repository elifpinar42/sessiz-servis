# Referans karşılaştırması

Referans klasörleri (`Karakterler`, `Objeler`) yalnızca okundu, depoya kopyalanmadı. Her satırdaki kimlik klasör adıdır; karakter görselleri dört açılı dönüş sayfasıdır, nesnelerde dosya `S2_main.png` (iki görselli olanlarda ayrıca `S3_views.png`).

**Hiçbir model için "referansa uygun" denmiyor.** Aşağıda düzeltilen ve kalan farklar ayrı yazılıdır. Yüzler referans kişilerin kopyası değildir; yüz ifadesi yoktur.

## Karakterler (14 görsel)

| Kimlik | Referansta | Oyunda / bu turda düzeltilen | Kalan fark |
|---|---|---|---|
| `CHR_AYSEL` | Koyu saç, alçak at kuyruğu; açık mavi V yaka önlük, lacivert hırka ve pantolon, beyaz ayakkabı, yaka kartı, saat | Önlük açık maviye, pantolon laciverte çekildi; kilo biraz arttı | Hırka yok, saç topuz |
| `CHR_BARIS` | Dağınık koyu saç; koyu kapüşonlu, lacivert önlük üstü, kargo pantolon, cebinde eldiven, beyaz spor ayakkabı | Referanstan kurulmuştu, değişmedi | Ayakkabı aşınması hafif |
| `CHR_CEMAL` | İri yapı, bıyık, kırlaşmış kısa saç; koyu gri takım, beyaz gömlek, bordo kravat, siyah ayakkabı | Renkler koyu gri ve beyaza çekildi; kilo arttı | Ceket, kravat ve bıyık yok; yüz referanstan genç |
| `CHR_DEFNE` | Kızıl-kahve küt saç; bordo hırka, kırık beyaz üst, uzun gri etek, koyu çorap, bileklik | Saç kızıla, hırka bordoya, alt griye çekildi | Etek yerine pantolon; saç uzun ve dalgalı |
| `CHR_ECE_KARAMAN` | Koyu küt saç, gözlük; petrol yeşili blazer, gri boğazlı kazak, siyah pantolon, askılı kart | Renkler petrol yeşili, gri ve siyaha çekildi | Blazer kesimi, boğazlı yaka, küt saç, gözlük ve kart yok |
| `CHR_GUL` | Uzun koyu at kuyruğu; mercan hırka, krem bluz, lacivert pantolon, yaka kartı, babet | Renkler ve saç tonu referansa yaklaştırıldı | Saç açık; kart ve babet yok |
| `CHR_HALUK_ERENSOY` | Kır saç, gözlük; beyaz önlük, lacivert takım, açık mavi gömlek, lacivert kravat | Yelek ve pantolon laciverte, gömlek açık maviye çekildi | Beyaz önlük, ceket ve kravat yok |
| `CHR_KAEL (Alp)` | Kıvırcık koyu saç, kısa sakal; koyu yeşil gömlek-ceket, koyu tişört, siyah pantolon, kahve bot, saat | Referanstan kurulmuştu, değişmedi | Alt cepler referansta yok |
| `CHR_NEHIR` | Büyük kıvırcık at kuyruğu; kot ceket, hardal üst, koyu kot, beyaz spor ayakkabı, bileklik | Renkler kot mavisi, hardal ve koyu maviye çekildi | Ceket kesimi ve kot dokusu, toplu saç, beyaz ayakkabı yok |
| `CHR_NURAY_DEMIRTAS` | Topuz, hafif kır; adaçayı yeşili önlük ve pantolon, üçgen plaketli anahtarlık, yaka kartı, beyaz ayakkabı | Referanstan kurulmuştu, değişmedi | Şakaklardaki kır daha az belirgin |
| `CHR_ORHAN` | Kır saç ve sakal; kahverengi uzun kollu hırka, ekose gömlek, gri pantolon, bileklik, terlik | Yelek kahveye, gömlek gri-mavi/kahve çizgiye, pantolon griye çekildi | Hırkanın kolu yok; ekose değil çizgili; sakal kısa, terlik yok |
| `CHR_RIFAT` | İri yapı, çok kısa saç ve sakal; siyah ceket, koyu yeşil polo, siyah kargo, yaka kartı, telsiz | Renkler siyah ve koyu yeşile çekildi; kilo arttı | Saç uzun, ayakkabı beyaz, telsiz yok |
| `CHR_VEYRA (Sıla)` | Koyu dalgalı saç; mavi hırka, krem gömlek, koyu gri pantolon, bileklik, siyah ayakkabı | Referanstan kurulmuştu, değişmedi | Belirgin fark görülmedi |
| `CHR_ZEKI` | Koyu-kır saç, gözlük; bej süveter yelek, çizgili mavi gömlek, kahverengi pantolon, kemerde kart | Referanstan kurulmuştu, değişmedi | Saç biraz daha gür; kemer yelek altında |

Boy ve omuz genişliği referanstan ölçülmedi: görsellerde ölçek yok. Boylar üretim tercihidir.

**Karar gerektiren kalan farklar:** Haluk'un beyaz önlüğü, Cemal'in takım elbisesi, Ece'nin blazerı, Nehir'in kot ceketi, Defne'nin eteği, Aysel'in hırkası ve toplu/küt saçlar yeni giysi ve saç geometrisi ister. Renk ayarıyla kapanmaz.

## Nesneler: modeli olanlar

| Kimlik | Görsel | Referansta | Oyunda | Kalan fark |
|---|---|---|---|---|
| `OBJ_AMPUL_SAFAK` | 2 | 7 cm cam ampul, ince boyun, düz mavi bant | Yapıldı: aynı boyun ve bant | Cam oyunda referanstan donuk |
| `OBJ_ANAHTAR_216` | 2 | Eskimiş pirinç, halka başlı anahtar | Önceden yapılmıştı | Oyunda 1,5 kat büyük |
| `OBJ_ANAHTARLIK_NURAY` | 2 | Halka, 3 pirinç + 2 nikel anahtar, üçgen plaket ve dişli ucu | Yapıldı | – |
| `OBJ_BONSAI` | 1 | S gövde, yassı koyu yeşil oval saksı | Yapıldı | Yaprak kümeleri daha sade |
| `OBJ_DOLAP_PLAKA_3DUGME` | 1 | Aşınmış metal dolapta üç yuvarlak düğmeli plaka | Önceden yapılmıştı | – |
| `OBJ_DUVAR_SAATI_HEMSIRE` | 1 | Beyaz kadran, siyah rakam, ince saniye ibresi | Önceden yapılmıştı | İbreler çalışmaz |
| `OBJ_DUVAR_TELEFONU_KOSE` | 1 | Bej, tuşlu duvar telefonu, kıvrımlı kordon | Önceden yapılmıştı | – |
| `OBJ_FINCAN_IKI` | 1 | İki beyaz fincan, biri kurumuş kahve izli | Biri yapıldı (19.2, çay dolu) | Bölüm 5'teki ikili yok |
| `OBJ_FOTO_ILK_GRUP` | 1 | Renkli aile fotoğrafı, yıpranmış kenar | Arka yüzü yapıldı ("İlk grup.") | Ön yüz yapılmadı: referanstaki kişiler kaynağın "genç doktorlar" tarifine uymuyor |
| `OBJ_INDEKS_SS0417` | 1 | Ataçlı, daktilo yazılı sarı kart | Önceden yapılmıştı | Yazı oyunun metni; cevap arka yüzde |
| `OBJ_KAGIT_SEMBOL` | 1 | Çizgili kâğıtta ○ — △ | Önceden yapılmıştı | Şiir satırları eklendi |
| `OBJ_KARTPOSTAL` | 1 | Krem kenarlı, mavi tabelalı kitapçı; arkada yazı ve pul | Yapıldı; "Mavi Sayfa" yazıyor | Referanstaki İngilizce tabela ve adres bilerek alınmadı |
| `OBJ_KASA_6HANE` | 1 | Düz gri kasa, solda kol, sağda kadran, altta çekmece | Yapıldı; kapı ve çekmece açılır | Aşınma az; şifre hiçbir yerinde görünmez |
| `OBJ_KAYIT_CIHAZI` | 1 | Siyah, ekranlı, kırmızı kayıt tuşu, yeşil ışık | Yapıldı | – |
| `OBJ_ANKESORLU_TELEFON_BAHCE` | 1 | Mavi-gri ankesör, yanında taş çeşme | Hazır CC0 ankesör modeli var | Renk ve biçim farklı; çeşme basit |
| `OBJ_ARABA_SESSIZ_SERVIS` | 1 | Mavi döşemeli, küçük tekerlekli taşıma koltuğu | Hazır CC0 tekerlekli sandalye var | Büyük tekerlekli; biçim farklı |

## Nesneler: referansı var, modeli yok

Hiçbiri bu turda yapılmadı. Çoğu oyunda yalnızca yazı ya da işaret olarak var.

| Kimlik | Referansta (parantez: oyundaki karşılığı) |
|---|---|
| `OBJ_BAKIMDA_KAGIT` | Bantlı beyaz kâğıtta BAKIMDA |
| `OBJ_BARIS_GUNLUK` | Spiralli, el yazılı açık defter |
| `OBJ_BILEKLIK` | Barkodlu beyaz hasta bilekliği (kişilerde düz beyaz bant var) |
| `OBJ_BILEKLIK_FINAL` | Yazısız beyaz bileklik (Final'de Alp'ta düz beyaz bant var) |
| `OBJ_BOZUK_PARA` | Eski gümüş dolar; kaynak para birimini yazmaz |
| `OBJ_BUTCE_SK` | Bir satırı sarı işaretli bütçe tablosu |
| `OBJ_CERCEVE_SUKUN_2009` | Koyu ahşap çerçeveli, mühürlü protokol (odada yazısız çerçeve var) |
| `OBJ_COP_SEPETI_BOS` | Gri plastik, torbalı boş sepet (hazır metal kova var) |
| `OBJ_DEFTER_VEYRA` | Siyah kapaklı, çizimli açık defter |
| `OBJ_DOLAP_ARKA_TAHTA` | Arkası gevşek ahşap dolap (9B'de kutu geometri) |
| `OBJ_DOLAP_S` | Gri, ince, kilitli metal dolap (K2'de kutu geometri) |
| `OBJ_DOSYA_VEYRA` | Klipsli hasta dosyası |
| `OBJ_EFSANE_KAGIDI` | Dolap kapağında bantlı renk açıklaması; yazısı bulmaca cevabıdır, erken gösterilmez |
| `OBJ_ETIKET_SAFAK` | Bantlı ŞAFAK etiketi |
| `OBJ_GUN_SALONU_SAATI` | Kirli beyaz duvar saati |
| `OBJ_HARITA_KAEL` | Katlı kıyı haritası, üstünde fincan |
| `OBJ_HOCAM_DEFTERI` | Çekmecede el yazılı defter |
| `OBJ_KAEL_TELEFON` | Koyu kılıflı, üç kameralı telefon |
| `OBJ_KAGIT_BARDAK` | Küçük kâğıt ilaç bardağı |
| `OBJ_KAPAK_V2144` | Krem dosya kapağı, V-2144/K |
| `OBJ_KART_ZK3` | Manyetik şeritli ZK-3 kartı |
| `OBJ_KLASOR_MAVI_ETIKETLI` | Raf dolusu mavi etiketli klasör |
| `OBJ_KOLI_MAVI` | Arabada dört mavi etiketli koli |
| `OBJ_KOPRU_KAZIMA` | Sıvaya kazınmış kemerli köprü |

## Referans görseli olmayıp yapılanlar — üretim tercihi

K2 yatağı, K2 monitörü, onay defteri, sedye, palto, Orhan'ın katlı kâğıdı. Kaynakta ölçü ve renk yok; Orhan'ın kâğıdında ne yazdığı da kaynakta yok, bu yüzden katlı durur.
