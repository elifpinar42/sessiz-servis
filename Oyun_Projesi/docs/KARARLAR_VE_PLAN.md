# Karar bekleyen konular ve görsel varlık planı

## Karar listesi

Hiçbiri değiştirilmedi; oyun eski hâlinde. Seçim senaryo sahibinindir.

| Konu | Kaynak ne diyor | Oyunda şu an | Seçenekler |
|---|---|---|---|
| Mektubun imzası | `C2_Ana_Senaryo_Bolum_05-10.md:463` "— V." | "— Sıla" (`scripts/main.gd:95`, `assets/models/not1_mektup`) | "— Sıla" kalsın · "— S." · "— V." |
| "K." kısaltması | `C3_Ana_Senaryo_Bolum_11-15.md:138`, `:146` ("Arayan K. … Benim."), `:242` ("Diyet — K."); `H2_…_Bolum_11-20_ve_Final.md:41`. Kaynakta K. açıkça Alp'tır, ama harfin nereden geldiği yazmaz. Referans klasörlerinde Alp'ın eski adı Kael olduğu için oradan kalmış görünüyor | Kaynaktaki gibi "K." (`data/stages_more.json:2065`, `:2070`, `:2557`) | "K." kalsın · "A." olsun |
| 20.4 "…Üç." | `C4_Ana_Senaryo_Bolum_16-20_ve_Final.md:500–501` ve `:575`: isteğe bağlı, onay bekler | Yok (Bölüm 20 "Telefon kapandı." ile biter) | Eklensin · eklenmesin |
| 9C'de Nuray ile Barış | `C2_Ana_Senaryo_Bolum_05-10.md:472`: Sıla konuşmayı kapı aralığından "yakalar (Dinle)"; görünüp görünmediklerini yazmaz | Gündüz aralıktan görünürler (`scripts/level.gd:675`) | Görünsünler · yalnızca sesleri gelsin |
| Kasa kodu | Kaynak kendi içinde çelişir: `C4:197` "üç haneli"; `C4:211`, `:218` ve `:280` altı haneli, 120309 | Altı haneli, 120309 (`data/stages_more.json:5913`, `:6889`) | Altı kalsın ve C4:197 düzeltilsin · üç haneli yeni bulmaca |

## Karakter görünüşleri

Ayrıntı: `REFERANS_KARSILASTIRMA.md`. Referansı olan dokuz karakterin giysisi ve saçı yeniden yapıldı. Hiçbiri "referansa uygun" sayılmamalıdır: yüzler referans kişilerin kopyası değildir.

- **Kesimler yapıldı:** Haluk'un önlüğü ve takımı, Cemal'in takımı ve bıyığı, Ece'nin blazerı, Nehir'in ceketi, Defne'nin eteği, Aysel'in hırkası, Orhan'ın hırkası ve sakalı, Rıfat'ın telsizi; toplu ve küt saçlar. Kalan küçük farklar karakter karakter yazılıdır.
- **Referansı yok, önce görsel ya da onay gerekir (8):** Hatice, Meltem, Tuna, Görevli, Hemşire, Alp'ın hastane hâli, iki K2 hastası.
- Sağlık ekibi, Denetçi ve Doktor ayrı model değildir: Görevli ve Tuna modelleri.

## Yeni kararlar (sahneleme; kaynak ayrıntı vermez)

| Konu | Oyunda | Seçenek |
|---|---|---|
| 18.3 kadrajı | Alp ampulü içerken yüzü ve monitör görünür; acı belirtisi oynatılmaz | Böyle kalsın · yüz kadraj dışı kalsın |
| Orhan'ın kâğıdı (19.3) | Katlı durur, içi gösterilmez: kaynak ne yazdığını söylemez | İçeriği yazılırsa açılır |
| İlk grup fotoğrafı (18.2) | Yalnızca arka yüzü görünür; referanstaki aile fotoğrafı "genç doktorlar" tarifine uymuyor | Yeni referans · yalnızca arka yüz |
| Palto (19.2, 19.5) | Aynı koyu palto modeli iki kişide de kullanılır; renk ve kesim üretim tercihi | Ayrı modeller |
| Nuray'ın dolabındaki kutu (16.4–16.6) | Kutu masanın üstünde durur; Rıfat anahtarlığı oradan alıp Aysel'e verir. Kaynak yerini yazmaz | Böyle kalsın · Nuray'ın üstünden alınsın |
| Oda 216'daki dolap (15.2) | Alp dolabı duvar boyunca yana çeker; kazıma arkasından çıkar | Böyle kalsın · arka tahta açılsın |
| Mutfaktaki öteki iki mavi etiketli tepsi (15.1) | Etiketleri boş; kaynak yalnızca harfleri söyler | Böyle kalsın · "R." ve "B." yazılsın |

## Modellenmemiş 22 obje, önem sırasıyla

Modellenen 58 obje listeden çıkarıldı (`VARLIK_MANIFESTI.md`). Son turda 12 obje eklendi; üç yapışkan işaret bileklik ve sepet modellerinin, ŞAFAK etiketi dolabın, Final bilekliği Alp'ın modelinin parçasıdır.

Önce oynanan sahnede oyuncunun baktığı ya da dokunduğu şeyler. "Yan" olanlar arka planda kalır.

### 1. Bölüm 20 ve Final — 1 obje

| Sıra | Kimlik | Ad | Sahne | Önem | Referans görsel |
|---|---|---|---|---|---|
| 1 | `OBJ_MEZARLIK_KAYIT` | Mezarlık Kayıt Listesi (K-14…K-17) | C3 12.2; D 2 | yan | yok |

### 2. Bölüm 9–17 — 5 obje

| Sıra | Kimlik | Ad | Sahne | Önem | Referans görsel |
|---|---|---|---|---|---|
| 2 | `OBJ_SS0417` | SS-0417 Dosyası (5 sayfa) | C3 12.1; H2 SCN_12_01 | ana | yok |
| 3 | `OBJ_YEMEK_ARABASI` | Yemek Arabası | C1 3.5; C2 9.0 | yan | yok |
| 4 | `OBJ_ZEMIN_KARO` | Zemin Karosu (60 cm) | C1 3.3; C2 9B, 10.5; H1 SCN_03_03 | yan | yok |
| 5 | `OBJ_SS0231` | SS-0231 (Mine) Dosyası | C3 12.2 | yan | yok |
| 6 | `OBJ_SS0303` | SS-0303 (Defne) Dosyası | C3 12.2 | yan | yok |

### 3. Yalnızca Bölüm 0–8 — 16 obje

| Sıra | Kimlik | Ad | Sahne | Önem | Referans görsel |
|---|---|---|---|---|---|
| 7 | `OBJ_ANKESORLU_TELEFON_BAHCE` | Bahçe Ankesörlü Telefonu | C1 0.1, 3.9, 4.3; C2 7.1; H2 EK1 | ana | 1 |
| 8 | `OBJ_DOSYA_SILA` | Sıla'nın Hasta Dosyası | C1 2.7; H1 SCN_02_07 | ana | 1 |
| 9 | `OBJ_LEVHA_FIZIK_TEDAVI_KAPALI` | 3-B 'Fizik Tedavi — Kapalı' Levhası | C1 2.5, 3.3; D 4 | ana | yok |
| 10 | `OBJ_HARITA_ALP` | Alp'in Masa Haritası | C1 1.5 | yan | 1 |
| 11 | `OBJ_KART_ZK3` | Zeki'nin Arşiv Kartı (ZK-3) | C1 2.4; H1 SCN_02_04 | yan | 1 |
| 12 | `OBJ_KOLI_MAVI` | Mavi Etiketli Koli | C1 2.5; H1 SCN_02_05 | yan | 1 |
| 13 | `OBJ_KROKI_SAHIL` | Sıla'nın Sahil Kasabası Krokisi | C1 1.1 | yan | yok |
| 14 | `OBJ_PLAN_FARKI` | Plan Farkı Notu (10 m) | C1 3.3; H1 SCN_03_03 | yan | yok |
| 15 | `OBJ_PLAN_HASTANE` | Hastanenin Resmî İnşaat Planı | C1 2.6, 3.3; H1 SCN_02_06 | yan | yok |
| 16 | `OBJ_POSTIT_YARIM` | Yarım Numara Notu | C2 7.4; H1 SCN_07_04 | yan | yok |
| 17 | `OBJ_RESIM_KOPRU` | Defne'nin Köprü Resmi | C1 1.3; H1 SCN_01_03 | yan | yok |
| 18 | `OBJ_TAKVIM_ODA214` | Oda 214 Duvar Takvimi | C1 1.1 | yan | yok |
| 19 | `OBJ_TELEFON_KARTI` | Telefon Kartı | C1 0.3 | yan | yok |
| 20 | `OBJ_BAKIMDA_KAGIT` | 'Bakımda' Kâğıdı (214) | C2 8.3; H1 SCN_08_03 | yan | 1 |
| 21 | `OBJ_GUN_SALONU_SAATI` | Gün Salonu Saati (3 dk ileri) | C1 1.4 | yan | 1 |
| 22 | `OBJ_RUHSAT` | Hastane Ruhsat Dosyası | C1 2.6; H1 SCN_02_06 | yan | yok |

**Varlık listesinde olmayan ama yapılanlar:** sedye, palto, Orhan'ın katlı kâğıdı. Listeye eklenmeleri karar ister.

## Yeni sahneleme tercihleri (3.6, 3.7, 11.2, 13, 16.4, 17.2)

Kaynakta yazmayan ayrıntılar `SENARYO_ESLEME.md` içinde "Kaynakta belirtilmeyen tercihler" altındadır. Hikâye değişmedi.

## Sade kalan odalar, önem sırasıyla

Bütün kapalı odalara süpürgelik ve ışığın altında görünen tavan lambası, pencereli odalara ortak manzara eklendi. Kalan: 9B'deki Oda 214'ün penceresi (`scripts/level.gd`) hâlâ eski manzarayı gösterir. Aşağıdaki sıra duvar ve mobilya için geçerlidir.

1. **Bölüm 18–19:** K2 gözlem koğuşu (yataklar, monitörler, çelik kapı açılmıyor) → Başhekim odası (kasa, çerçeve, bonsai) → Hastane girişi (ambulans ve giriş kapısı görünmüyor) → Oda 214 → Gün salonu → Dinlenme köşesi → Oda 212.
2. **Bölüm 20 ve Final:** Mezarlık → Final odası → Arşiv koridoru.
3. **Bölüm 9–17:** 1. kat koridorları (kovalamaca) → Başhemşire odası → Arşiv → Oda 216 → Mutfak → İdari müdür odası → Terapi odası.
4. **Bölüm 1–8:** Hemşire istasyonu → 2. kat koridoru → Yemekhane → Bahçe → Hastane kapısı → Alp'ın dairesi → Zemin kat ve merdiven → Oda 209 → Belediye imar arşivi.

Havada duran oda adları kaldırıldı (yer adı varışta kısa süre yazılır); görev işaretleri küçük noktalara indi, adları yalnızca yaklaşınca okunur. Kapı üstü levhaları ve 9A/9C yönlendirme yazıları duruyor. Odaların mobilyaları ve duvarları hâlâ sade.
