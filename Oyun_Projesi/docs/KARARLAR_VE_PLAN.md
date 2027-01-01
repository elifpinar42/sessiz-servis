# Karar bekleyen konular ve görsel varlık planı

## Karar listesi

Hiçbiri değiştirilmedi; oyun eski hâlinde. Seçim senaryo sahibinindir.

| Konu | Kaynak ne diyor | Oyunda şu an | Seçenekler |
|---|---|---|---|
| Mektubun imzası | `C2_Ana_Senaryo_Bolum_05-10.md:463` "— V." | "— Sıla" (`scripts/main.gd:94`, `assets/models/not1_mektup`) | "— Sıla" kalsın · "— S." · "— V." |
| "K." kısaltması | `C3_Ana_Senaryo_Bolum_11-15.md:138`, `:146` ("Arayan K. … Benim."), `:242` ("Diyet — K."); `H2_…_Bolum_11-20_ve_Final.md:41`. Kaynakta K. açıkça Alp'tır, ama harfin nereden geldiği yazmaz. Referans klasörlerinde Alp'ın eski adı Kael olduğu için oradan kalmış görünüyor | Kaynaktaki gibi "K." (`data/stages_more.json:1489`, `:1494`, `:1938`) | "K." kalsın · "A." olsun |
| 20.4 "…Üç." | `C4_Ana_Senaryo_Bolum_16-20_ve_Final.md:500–501` ve `:575`: isteğe bağlı, onay bekler | Yok (Bölüm 20 "Telefon kapandı." ile biter) | Eklensin · eklenmesin |
| 9C'de Nuray ile Barış | `C2_Ana_Senaryo_Bolum_05-10.md:472`: Sıla konuşmayı kapı aralığından "yakalar (Dinle)"; görünüp görünmediklerini yazmaz | Gündüz aralıktan görünürler (`scripts/level.gd:761`) | Görünsünler · yalnızca sesleri gelsin |
| Kasa kodu | Kaynak kendi içinde çelişir: `C4:197` "üç haneli"; `C4:211`, `:218` ve `:280` altı haneli, 120309 | Altı haneli, 120309 (`data/stages_more.json:4448`, `:4485`) | Altı kalsın ve C4:197 düzeltilsin · üç haneli yeni bulmaca |

## Karakter görünüşleri

17 yeni karakter modeli **referans görsellerle karşılaştırılmadı**; yüz, saç ve kıyafetleri üretim tercihidir, doğru kabul edilmemelidir.

- **Referansı var, karşılaştırma yapılacak (9):** Aysel, Cemal, Defne, Ece, Gül, Haluk, Nehir, Orhan, Rıfat.
- **Referansı yok, önce görsel ya da onay gerekir (8):** Hatice, Meltem, Tuna, Görevli, Hemşire, Alp'ın hastane hâli, iki K2 hastası.
- Sağlık ekibi ve Nuray'a eşlik eden görevli ayrı model değildir: Görevli ve Tuna modelleri (ekipte maske ve farklı kıyafet rengi). Kendi modelleri istenirse referans gerekir.

## Modellenmemiş 71 obje, önem sırasıyla

Önce oynanan sahnede oyuncunun baktığı ya da dokunduğu şeyler. "Yan" olanlar arka planda kalır.

### 1. Bölüm 18–19 (oynanan, şu an basit geometri ya da hiç görünmeyenler) — 14 obje

| Sıra | Kimlik | Ad | Sahne | Önem | Referans görsel |
|---|---|---|---|---|---|
| 1 | `OBJ_AMPUL_SAFAK` | Şafak Ampulü (x4) | C4 18.2-18.4; H2 SCN_18_02 | ana | 2 |
| 2 | `OBJ_YATAK_K2` | K2 Hasta Yatağı | C3 11.3 | yan | yok |
| 3 | `OBJ_MONITOR_K2` | K2 Hasta Monitörleri | C3 11.3; C4 18.3-18.4 | yan | yok |
| 4 | `OBJ_KASA_6HANE` | Kasa (6 haneli) | C4 17.2-17.3, 18.2; H2 SCN_17_02 | ana | 1 |
| 5 | `OBJ_ONAY_DEFTERI` | Onay Defteri (H.E.) | C4 18.2; H2 SCN_18_02 | ana | yok |
| 6 | `OBJ_ANAHTARLIK_NURAY` | Nuray'ın Üçgen Plaketli Anahtarlığı | C1 1.2; C4 16.4, 17.3, 18.2; H1 SCN_01_02; H2 SCN_16_04 | ana | 2 |
| 7 | `OBJ_KAYIT_CIHAZI` | Haluk'un Kayıt Cihazı (yeşil ışık) | C4 14.1, 17.4, 19.2; H2 SCN_14_01 | ana | 1 |
| 8 | `OBJ_KARTPOSTAL` | Kartpostal (Mavi Sayfa) | C1 1.1, 1.5, 4.3; C4 19.4, 20.1; H1 SCN_01_05 | ana | 1 |
| 9 | `OBJ_BONSAI` | Bonsai (Başhekim Odası) | C2 8.1; C4 18.2, 19.2 | yan | 1 |
| 10 | `OBJ_CERCEVE_SUKUN_2009` | Sükûn Protokolü Çerçevesi (12 Mart 2009) | C4 17.2-17.3, 18.2; H2 SCN_17_02 | ana | 1 |
| 11 | `OBJ_BILEKLIK` | Hasta Bilekliği | C1 0.2, 2.3, 3.8; H1 SCN_02_03 | ana | 1 |
| 12 | `OBJ_ETIKET_SAFAK` | ŞAFAK Etiketi | C3 15.3, 18.2 | yan | 1 |
| 13 | `OBJ_FOTO_ILK_GRUP` | İlk Grup Fotoğrafı | C4 18.2; H2 | yan | 1 |
| 14 | `OBJ_YEDEK_ANAHTAR_BASHEKIM` | Başhekim Odası Yedek Anahtarı | C4 17.1; H2 SCN_17_01 | yan | yok |

### 2. Bölüm 20 ve Final — 3 obje

| Sıra | Kimlik | Ad | Sahne | Önem | Referans görsel |
|---|---|---|---|---|---|
| 15 | `OBJ_BILEKLIK_FINAL` | Final Odası Bilekliği | C4 Final; H2 SCN_F_01 | ana | 1 |
| 16 | `OBJ_MEZARLIK_KAYIT` | Mezarlık Kayıt Listesi (K-14…K-17) | C3 12.2; D 2 | yan | yok |
| 17 | `OBJ_PLASTIK_BARDAK_FINAL` | Final Odası Plastik Bardakları | H2 SCN_F_01 | yan | yok |

### 3. Bölüm 9–17 — 30 obje

| Sıra | Kimlik | Ad | Sahne | Önem | Referans görsel |
|---|---|---|---|---|---|
| 18 | `OBJ_DOLAP_ARKA_TAHTA` | Dolap Arka Tahtası | C1 4.1, 4.5; C2 9B; H1 SCN_04_01 | ana | 1 |
| 19 | `OBJ_ALP_TELEFON` | Alp'in Telefonu | C2 5.3; C3 12.1, 14.1 | ana | 1 |
| 20 | `OBJ_BARIS_GUNLUK` | Barış'ın Günlüğü | C3 11.3; H2 SCN_11_03 | ana | 1 |
| 21 | `OBJ_DOLAP_S` | 'Ş—' Kilitli İnce Dolap | C3 11.3, 15.3; H2 SCN_15_03 | ana | 1 |
| 22 | `OBJ_HOCAM_DEFTERI` | 'Hocam' Defteri | C4 16.4; H2 SCN_16_04 | ana | 1 |
| 23 | `OBJ_MANDAL_VIDA` | Balkon Mandalı ve Vida | C4 16.1-16.2; H2 SCN_16_02 | ana | yok |
| 24 | `OBJ_PANO_KAPI_YENI` | Elektrik Panosu Kapısı | C2 10.5; C3 11.2; H1 SCN_10_05 | ana | yok |
| 25 | `OBJ_POSTIT_SUCLAMAK` | 'Başhemşireyi suçlamak kolay…' Notu | C4 16.4-16.5; H2 SCN_16_04 | ana | yok |
| 26 | `OBJ_SAKSI_ILAC` | Saksı (ilaç saklama) | C2 10.1; C3 13.1; H1 SCN_10_01 | ana | yok |
| 27 | `OBJ_SOGUTUCU_SK9` | SK-9 Soğutucu Dolap | C3 11.3, 15.3; H2 SCN_11_03 | ana | yok |
| 28 | `OBJ_SS0417` | SS-0417 Dosyası (5 sayfa) | C3 12.1; H2 SCN_12_01 | ana | yok |
| 29 | `OBJ_SS0534` | SS-0534 (Alp) Dosyası | C3 15.3; H2 SCN_15_03 | ana | yok |
| 30 | `OBJ_TEPSI_MAVI` | Mavi Etiketli Tepsi | C3 13.3, 15.1; H2 SCN_13_03 | ana | yok |
| 31 | `OBJ_TUSTAKIM_4RENK` | 4 Renkli Tuş Takımı | C3 11.2; H2 SCN_11_02 | ana | yok |
| 32 | `OBJ_YEMEK_ARABASI` | Yemek Arabası | C1 3.5; C2 9.0 | yan | yok |
| 33 | `OBJ_ZEMIN_KARO` | Zemin Karosu (60 cm) | C1 3.3; C2 9B, 10.5; H1 SCN_03_03 | yan | yok |
| 34 | `OBJ_BOZUK_PARA` | Bozuk Para | C4 16.2; H2 SCN_16_02 | yan | 1 |
| 35 | `OBJ_BUTCE_SK` | SK Bütçe Sayfaları | C1 3.7; C4 17.1; H1 SCN_03_07 | yan | 1 |
| 36 | `OBJ_EFSANE_KAGIDI` | Renk Efsanesi Kâğıdı | C3 15.1; H2 SCN_15_01 | yan | 1 |
| 37 | `OBJ_KAPAK_V2144` | Boş Dosya Kapağı V-2144/K | C2 10.4; H1 SCN_10_04 | yan | 1 |
| 38 | `OBJ_KLASOR_MAVI_ETIKETLI` | Mavi Etiketli Klasörler | C3 11.3 | yan | 1 |
| 39 | `OBJ_KOPRU_KAZIMA` | Duvara Kazınmış Köprü | C1 2.1; C3 15.2; H1 SCN_02_01 | yan | 1 |
| 40 | `OBJ_KOPRU_NOT` | Defne'nin Notu: 'Köprü hâlâ duruyor' | C3 15.2; H2 SCN_15_02 | yan | yok |
| 41 | `OBJ_MINE_INDEKS` | Mine İndeks Kartı (17 Eylül) | C2 10.2; H1 SCN_10_02 | yan | yok |
| 42 | `OBJ_MINE_TABURCU` | Mine'nin Sahte Taburcu Formu | C2 10.2; H1 SCN_10_02 | yan | yok |
| 43 | `OBJ_MUTFAK_DEFTER` | Mutfak Defteri | C3 15.1; H2 SCN_15_01 | yan | yok |
| 44 | `OBJ_NOT_NDEMIRTAS` | 'Odanız temizlenmiştir' Notu | C3 13.1; H2 SCN_13_01 | yan | yok |
| 45 | `OBJ_SS0231` | SS-0231 (Mine) Dosyası | C3 12.2 | yan | yok |
| 46 | `OBJ_SS0303` | SS-0303 (Defne) Dosyası | C3 12.2 | yan | yok |
| 47 | `OBJ_TEMIZLIK_DOLABI` | Temizlik Dolabı (Y0) | H2 SCN_11_02 | yan | yok |

### 4. Yalnızca Bölüm 0–8 — 24 obje

| Sıra | Kimlik | Ad | Sahne | Önem | Referans görsel |
|---|---|---|---|---|---|
| 48 | `OBJ_ANKESORLU_TELEFON_BAHCE` | Bahçe Ankesörlü Telefonu | C1 0.1, 3.9, 4.3; C2 7.1; H2 EK1 | ana | 1 |
| 49 | `OBJ_ARABA_SESSIZ_SERVIS` | Sessiz Servis Arabası | C1 1.6, 3.4, 4.4; H1 SCN_03_04 | ana | 1 |
| 50 | `OBJ_DEFTER_SILA` | Sıla'nın Defteri | C1 1.1, 0.5; H1 SCN_01_01 | ana | 1 |
| 51 | `OBJ_DOSYA_SILA` | Sıla'nın Hasta Dosyası | C1 2.7; H1 SCN_02_07 | ana | 1 |
| 52 | `OBJ_LEVHA_FIZIK_TEDAVI_KAPALI` | 3-B 'Fizik Tedavi — Kapalı' Levhası | C1 2.5, 3.3; D 4 | ana | yok |
| 53 | `OBJ_COP_SEPETI_BOS` | Boş Çöp Sepeti (216) | C1 2.1, 2.3 | yan | 1 |
| 54 | `OBJ_FINCAN_IKI` | İki Fincan (biri kuru) | C2 5.1; D 7(10); H1 SCN_05_01 | yan | 1 |
| 55 | `OBJ_HARITA_ALP` | Alp'in Masa Haritası | C1 1.5 | yan | 1 |
| 56 | `OBJ_KART_ZK3` | Zeki'nin Arşiv Kartı (ZK-3) | C1 2.4; H1 SCN_02_04 | yan | 1 |
| 57 | `OBJ_KOLI_MAVI` | Mavi Etiketli Koli | C1 2.5; H1 SCN_02_05 | yan | 1 |
| 58 | `OBJ_KROKI_SAHIL` | Sıla'nın Sahil Kasabası Krokisi | C1 1.1 | yan | yok |
| 59 | `OBJ_PLAN_FARKI` | Plan Farkı Notu (10 m) | C1 3.3; H1 SCN_03_03 | yan | yok |
| 60 | `OBJ_PLAN_HASTANE` | Hastanenin Resmî İnşaat Planı | C1 2.6, 3.3; H1 SCN_02_06 | yan | yok |
| 61 | `OBJ_POSTIT_YARIM` | Yarım Numara Notu | C2 7.4; H1 SCN_07_04 | yan | yok |
| 62 | `OBJ_RESIM_KOPRU` | Defne'nin Köprü Resmi | C1 1.3; H1 SCN_01_03 | yan | yok |
| 63 | `OBJ_TAKVIM_ODA214` | Oda 214 Duvar Takvimi | C1 1.1 | yan | yok |
| 64 | `OBJ_TELEFON_KARTI` | Telefon Kartı | C1 0.3 | yan | yok |
| 65 | `OBJ_YAPISKAN_CIZGI` | Yapışkan: Çizgi (—) | C1 0.2, 3.8 | yan | yok |
| 66 | `OBJ_YAPISKAN_HALKA` | Yapışkan: Halka (○) | C1 0.2, 2.3 | yan | yok |
| 67 | `OBJ_YAPISKAN_UCGEN` | Yapışkan: Üçgen (△) | C1 0.2, 2.3, 3.4 | yan | yok |
| 68 | `OBJ_BAKIMDA_KAGIT` | 'Bakımda' Kâğıdı (214) | C2 8.3; H1 SCN_08_03 | yan | 1 |
| 69 | `OBJ_GUN_SALONU_SAATI` | Gün Salonu Saati (3 dk ileri) | C1 1.4 | yan | 1 |
| 70 | `OBJ_KAGIT_BARDAK` | Küçük Kâğıt İlaç Bardağı | C1 1.2; H1 SCN_01_02 | yan | 1 |
| 71 | `OBJ_RUHSAT` | Hastane Ruhsat Dosyası | C1 2.6; H1 SCN_02_06 | yan | yok |

**Listede olmayan ama 18–19'un kullandıkları:** sedye (19.3, şu an basit geometri), Haluk'un çay bardağı (19.2), Orhan'ın kâğıdı (19.3), Aysel'in paltosu (19.5). Varlık listesine eklenmesi karar ister.

## Sade kalan odalar, önem sırasıyla

1. **Bölüm 18–19:** K2 gözlem koğuşu (yataklar, monitörler, çelik kapı açılmıyor) → Başhekim odası (kasa, çerçeve, bonsai) → Hastane girişi (ambulans ve giriş kapısı görünmüyor) → Oda 214 → Gün salonu → Dinlenme köşesi → Oda 212.
2. **Bölüm 20 ve Final:** Mezarlık → Final odası → Arşiv koridoru.
3. **Bölüm 9–17:** 1. kat koridorları (kovalamaca) → Başhemşire odası → Arşiv → Oda 216 → Mutfak → İdari müdür odası → Terapi odası.
4. **Bölüm 1–8:** Hemşire istasyonu → 2. kat koridoru → Yemekhane → Bahçe → Hastane kapısı → Alp'ın dairesi → Zemin kat ve merdiven → Oda 209 → Belediye imar arşivi.

Her odada ortak eksik: havada duran oda adları ve sarı görev işaretleri.
