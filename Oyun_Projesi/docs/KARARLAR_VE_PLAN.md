# Karar bekleyen konular ve görsel varlık planı

## Karar listesi

Beş kararı senaryo sahibi 1 Ocak 2027'de verdi; hepsi uygulandı.

| Konu | Karar | Oyunda |
|---|---|---|
| Mektubun imzası | "— V." (C2:463) | Belge penceresi ve mektup modeli "— V." |
| "K." kısaltması | Kalsın | Değişmedi: C3:138, :146, :242'deki gibi |
| 20.4 "…Üç." | Kaynaktaki biçimde eklensin | Telefon karardıktan sonra Alp "(kısık) …Üç." der (C4:500–501) |
| 9C'de Nuray ile Barış | Görünmesin, sesleri duyulsun | Kapı aralık, kimse görünmez; boğuk konuşma sesi kapının ardından gelir |
| Kasa kodu | Kaynak incelensin | 120309 korundu. Yalnızca C4:197 "üç haneli" der; C4:211'de Sıla bunu "altı" diye düzeltir, C4:218, :256, :280–281, :556 ile D, E, F ve H2 altı haneyi doğrular |

**Doğrulama (2 Ocak 2027, son dosyalarla):**

| Karar | Oyundaki dosya | Test | Açılıp bakılan görüntü |
|---|---|---|---|
| "— V." | `scripts/main.gd` `LETTER`; `assets/models/not1_mektup`; `tools/3d/make_documents.py` | `shots`: mektup, tahta çekilince açılır | Not-1 penceresinde "— V." |
| "K." | `data/stages_more.json` Bölüm 12 ve 13 | `play` ve diyalog karşılaştırması, Bölüm 12–13 | Bölüm 12: "Arayan K. … Benim." Tepsideki "Diyet — K." yalnızca metinde doğrulandı |
| "…Üç." | `scripts/main.gd` `_fall()` | `play` Bölüm 20, diyalog 18/18 satır | Alp yerde, ekranda "(kısık) …Üç." |
| 9C yalnızca ses | `scripts/level.gd` `staff_voice`; `scripts/main.gd` `_murmur()` | `parts` ve `netplay`: kapı aralık, görünen kimse yok, ses çalıyor; gece ses de yok | Kapı aralığında kimse yok. Ses dosyası boş değil; kulakla dinlenmedi |
| 120309 | `data/stages_more.json` Bölüm 17 ve 18 | `play` ve `netplay` Bölüm 17–18: kasa bu kodla açılır | Bölüm 18: "KASA (altı haneli)", kapak açık |

**Kaynakta kalan tek tutarsızlık:** C4:197. `Belgeler/` salt okunur olduğu için düzeltilmedi.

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

## Nesneler

Listedeki 80 nesnenin hepsi bir sahnede (`VARLIK_MANIFESTI.md`). 40 nesnenin referans görseli yoktur: biçimleri yorumdur, referans gibi sunulmaz. Listede olmayan ilan bilgisayarı (Bölüm 2) ve haber kupürü (Bölüm 5) de artık sahnededir; ikisi de yorumdur.

## Yeni sahneleme tercihleri (3.6, 3.7, 11.2, 13, 16.4, 17.2)

Kaynakta yazmayan ayrıntılar `SENARYO_ESLEME.md` içinde "Kaynakta belirtilmeyen tercihler" altındadır. Hikâye değişmedi.

## Seslendirme: bekleyen gereksinim

Dudak hareketi yapıldı, **seslendirme yapılmadı**. Projede ses kaydı ve lisansı doğrulanmış bir ses üretme yöntemi yok. Windows sesleri (Tolga, Zira) için dağıtım izni veren resmî bir metin bulunamadı; Piper'ın Türkçe seslerinin veri kümesi lisansı doğrulanamadı. İkisi de kullanılmadı.

Gereken: depo kökündeki `SESLENDIRME_LISTESI.csv` içindeki satırların, kullanım izni yazılı kayıtları. Dosyalar listedeki adla `assets/voice/` klasörüne (`.ogg` ya da `.wav`, tek kanal) konur ve Godot'da içe aktarılır. Kod değişmez: satır ses kadar sürer, dudak aynı süreye yayılır, geçilen satırın sesi kesilir.

## Odalar — yapılan ve kalan

Bütün kapalı odalara süpürgelik ve ışığın altında görünen tavan lambası, pencereli odalara ortak manzara eklendi. Kalan: 9B'deki Oda 214'ün penceresi (`scripts/level.gd`) hâlâ eski manzarayı gösterir. Aşağıdaki sıra duvar ve mobilya için geçerlidir.

1. **Bölüm 18–19:** K2 gözlem koğuşu (yataklar, monitörler, çelik kapı açılmıyor) → Başhekim odası (kasa, çerçeve, bonsai) → Hastane girişi (ambulans ve giriş kapısı görünmüyor) → Oda 214 → Gün salonu → Dinlenme köşesi → Oda 212.
2. **Bölüm 20 ve Final:** Mezarlık → Final odası → Arşiv koridoru.
3. **Bölüm 9–17:** 1. kat koridorları (kovalamaca) → Başhemşire odası → Arşiv → Oda 216 → Mutfak → İdari müdür odası → Terapi odası.
4. **Bölüm 1–8:** Hemşire istasyonu → 2. kat koridoru → Yemekhane → Bahçe → Hastane kapısı → Alp'ın dairesi → Zemin kat ve merdiven → Oda 209 → Belediye imar arşivi.

Havada duran oda adları kaldırıldı (yer adı varışta kısa süre yazılır); görev işaretleri küçük noktalara indi, adları yalnızca yaklaşınca okunur. Kapı üstü levhaları ve 9A/9C yönlendirme yazıları duruyor. 2 Ocak 2027: kapalı odaların çoğu ve bahçe yeni eşyayla dolduruldu, işaretler ince halkaya çevrildi (`GORSEL_YON.md`). Yukarıdaki sıra, bundan sonra ayrıntı eklenecekse geçerlidir; 9A ve 9B'nin ayrı kurulan odalarına, 1. kat kovalamaca koridorlarına ve K2'ye dokunulmadı.
