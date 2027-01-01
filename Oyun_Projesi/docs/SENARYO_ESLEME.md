# Senaryo eşlemesi — Bölüm 1–Final

Kanonik kaynak `Belgeler/C1–C4`; `H1–H2` yalnızca uygulama ayrıntısı içindir. Replikler elle yazılmadı:

- Bölüm 1–8: `tools/make_story.py` replikleri C1/C2'den kopyalar ve `data/stages_early.json` dosyasını üretir. Kullanılmayan kaynak satırı kalırsa hata verir (48 sahne, 328 satır, 0 eksik).
- Bölüm 10–20: `data/stages_more.json`.
- `tools/check_dialogue.py`, oynayan botun ekranda gördüğü satırları kaynakla karşılaştırır: eksik, sırası bozuk, fazladan tekrarlanan ya da kaynakta olmayan satır varsa hata verir.

## Bölüm 1 — "Çay Soğumadan"

| Sahne | Kim oynar / yer | Karakterler, nesneler | Oyuncunun yaptığı |
|---|---|---|---|
| 1.1 Uyanış | Sıla, Oda 214 | Nehir; pencere, çekmece (kartpostal), takvim, Defter | Dört nesneye bakar, Nehir'le konuşur |
| 1.2 İlaç saati | Sıla, hemşire istasyonu | Nuray, Meltem; ilaç, su | İlacı alır |
| 1.3 Gün salonu | Sıla, gün salonu | Defne, Orhan, Nehir; sembollü kâğıt, köprü çizimi | Kâğıda bakar, köprüye ev çizer |
| 1.4 Terapi | Sıla, terapi odası | Dr. Ece | Konuşur |
| 1.5 Telefon | Sıla köşede, Alp dairede | Telefon; harita ve rehber | Alp dört aday arasından kitabevini bulur; bulmadan konuşma ilerlemez |
| 1.6 Gece | Sıla, Oda 214 | Tekerlek sesi, Defter | Kapıya yaklaşıp dinler, "02.10" notunu yazar |

**Bitiş ve geçiş:** gece notu yazılınca bölüm kapanır, Bölüm 2 (yemekhane, Defne'nin boş yeri) açılır.

**Kabul ölçütleri (bot sınar):** yürüyerek ve E ile baştan sona biter; sırası gelmeyen nokta ve yer açılmaz; yanlış kitabevi ilerletmez; kitabevi bulunmadan arama ilerlemez; gece sahnesi bitmeden bölüm kapanmaz; kaynak repliklerin tamamı sırasıyla söylenir.

## Bölüm 2–8

| Bölüm | Oynanan sahneler | Geri çevrilen kısayollar / kaybetme |
|---|---|---|
| 2 | Yemekhane, Oda 216, istasyon, Orhan, çöpteki üçgen, arşiv kapısı, kutular, dosya; Alp: ruhsat, plan, ilanlar | Dosyaya bakarken geç kalan yakalanır, sahne baştan başlar |
| 3 | Çelişki Panosu, Nehir, karo sayma, duvar, 02.10 servis arabası, Aysel, Ece, Cemal, bileklik; Alp: plan ölçümü, fark | Duvar, Alp farkı bulmadan açılmaz |
| 4 | İz bırakma, Orhan, son gece, Nehir, kayıt, Alp'ın beklemesi ve Haluk'un araması | Sahneler sırayla açılır |
| 5 | İlaç, Orhan, Mine'nin izi, dinlenme köşesi; Alp: sabah, mesaj, Tuna, 02.10 telefonu | Sahneler sırayla açılır |
| 6 | İlk Hat konuşması ve Alp'ın kararı | Konuşma bitmeden karar yok |
| 7 | Dosya kapağı; Alp: kapı, Gül, Nuray, yırtık not | Gizli not eşin bilgisiyle çözülür |
| 8 | Haluk, Oda 212, 214 kapısı, Orhan, Hatice, kesik kablo, 02.10 saklanma | Saklanmayan yakalanır, sahne baştan başlar |

## Yeniden sahnelenen yerler (10–Final)

| Kaynak | Oyunda |
|---|---|
| 11.3 K2 | Beş yatak, üç uyuyan hasta, kayıt odası, SK-9, "Ş—" dolabı, Barış'ın günlüğü; Barış girince oyuncu saklanır, görülürse sahne yeniden başlar. Günlük okunmadan bölüm bitmez |
| 16.6 | Nuray yürür, oyuncu izler, 216 kestirmesi, kapıları oyuncunun isteğiyle Rıfat kilitler, Barış K2 kapısında durdurur, Aysel ve Rıfat katılır; anahtarlık alınır |
| 20.2–20.4 | Nuray önde yürür; telefon tek yerde çalar ve açılır; son geri çekilme gösterilir |
| Final | Görevli, sonra Hemşire kapıdan girer; Alp hastane kıyafetli ve bileklikli, başını kaldırır; açıklama yazısı yok |

## Oyun için yazılmış metin (kaynakta yok)

- Görev satırları, tuş ipuçları, yer adları ve bir nesneye bakınca çıkan kısa anlatımlar (kaynaktaki sahne tarifinden kısaltıldı).
- Bölüm 1: üç yanlış kitabevi adı. Kaynak yalnızca dört aday olduğunu ve birinin uyduğunu söyler.
- Bölüm 11 panosu: "Taburcu formu" ve "Mavi tepsi" kart başlıkları.
- Yangın talimat panosunun maddeleri (9B, 9C).

## Kaynak farkları — karar bekliyor, hiçbiri kendiliğinden değiştirilmedi

| Konu | Durum |
|---|---|
| Not-1 imzası | "— V." (C2:463). Karar verildi, uygulandı |
| "K." ve eski Kael adı | Kaynakta "Arayan 'K.'" ve "Diyet — K." duruyor. Karar kaydı olmadan toplu değişiklik yapılmadı |
| Bölüm 17 kasası | Altı haneli, 120309. Yalnızca C4:197 "üç haneli" der; öteki bütün satırlar altı haneyi doğrular. C4:197 düzeltilmeyi bekliyor |
| 20.4 "…Üç." | C4:500–501, :575. Karar verildi: telefon karardıktan sonra Alp söyler |
| 9C Nuray ve Barış | C2:472. Karar verildi: yalnızca sesleri duyulur, kimse görünmez |
| 8'de Sıla | Kaynak o gün Sıla'nın ne yaptığını yazmıyor; ona görev uydurulmadı |
| 11'deki melodi tarifi (H8) | C3 melodiyi anlatır ama cümleleri vermez; yedi satır F belgesinden alınmış. Korundu |
| Yeni telefon sahneleri T2/T3 | Yalnızca F belgesinde [YENİ] işaretli; C1–C4'te olmadığı için eklenmedi |

## Bölüm durumu

"Tam": kaynaktaki konuşmaların hepsi söylenir, olaylar sahnede oynanır. "Kısmen": konuşmalar tamdır, yazılan an sahnede gösterilmez. Odaların basit geometri olması ve yüz ifadesi olmaması bütün bölümlerde geçerlidir, tek tek yazılmadı.

| Bölüm | Durum | Kalan |
|---|---|---|
| 1, 2, 4, 5, 6, 7 | Tam | Bölüm 2'deki ilan bilgisayarı ve Bölüm 5'teki haber kupürü masada gerçek nesnedir; kamera yaklaşır, sonra belge penceresi açılır |
| 3 | Tam | 3.4'te hastanın bilekliğindeki △ battaniyenin yanında seçilmez |
| 8 | Tam | Kaynak Sıla'ya görev vermez; uydurulmadı |
| 9 (9A, 9B, 9C) | Tam | 9C'deki sesler sözsüz, üretilmiş bir mırıltıdır; sözler yazıyla gelir |
| 10 | Tam | – |
| 11 | Tam | – |
| 12 | Tam | – |
| 13 | Tam | Uykuya yenilme bulanıklık ve kararmayla verilir; oyuncunun bedeni görünmez |
| 14, 15 | Tam | – |
| 16 | Tam | 16.6 aktarımı sahnede: kutu → Rıfat → Aysel → Alp |
| 17 | Tam | – |
| 18 | Tam | 18.3 içme ve 18.4 uyanma sahnede; acı belirtisi oynatılmaz |
| 19 | Tam | Çay, kayıt cihazı, sedyeler, palto, kartpostal, bahçe sahnede; Orhan'ın kâğıdının içi kaynakta yok |
| 20 | Tam | 20.3 omuz dokunuşu ve 20.4 "…Üç." sahnede |
| Final | Tam | – |

## Bilinen eksikler

- Denetçi Tuna'nın, Doktor Görevli'nin modelini kullanır. 
- **18.4 sahnede:** Barış R., B., M. sırasıyla yataklara gider; her birinde elini ve ampulü hastanın dudağına götürür, monitördeki düzensiz ritim düzelir, hasta gözlerini açıp başını kaldırır. Sonra bir hasta "Neredeyim?" der, Barış onlara dönük yanıtlar, oyuncu yatağa gidip E ile oturur, kamera üç yüzü dolaşır. Bu planlar geçilemez. "Neredeyim?" diyenin kim olduğunu kaynak yazmaz ("biri"); oyunda "Hasta" yazar.
- **19.3 sahnede:** üç kişilik maskeli sağlık ekibi uyanık hastaları yataktan sedyeye çeker, Barış her birinin yanındadır; Nuray bir görevliyle geçer ve konuşur; sedyeler koğuştan çıkar, K2 boşalır; ardından Orhan konuşur. Sahneleme tercihleri: ekibin üç kişi olması (kaynak sayı vermez), sedyelerin sırası, Orhan'ın K2 boşaldıktan sonra görünmesi, görevlilerde Denetçi ve Doktor modellerinin kullanılması.
- **9A (Sıla):** içeri girince 40 saniye başlar; etiket ve plaka bu sürede akılda tutulur, yanıt ekranda ya da notlarda yazılmaz. Zeki koridordan yürüyerek döner; raf arkasına saklanılır ya da çıkılır. Görülürse iki kayıt silinir, baştan denenir. Gece Alp'ın en çok üç denemesi vardır; erken ya da yanlış düğme ilerlemeyi bozmaz.
- **18.2–18.3 sahnede:** kasanın kapağı ve üçgen delikli çekmecesi açılır; defter, fotoğraf ve anahtarlık masada görünür. Oyuncu masaya oturur, ampulü içer: el ve ampul dudağa gider. Ardından 30 saniye sessizlik; masadaki monitörün ritmi **düzelmez**. Acı belirtisi oynatılmaz.
- **19.2 sahnede:** Haluk çayını içer, masada yeşil ışıklı kayıt cihazı; Ece cihazı eline alır ("Bu, her şeyin kaydı."), Haluk paltosunu alıp bonsainin yanında durur, Denetçi'yle çıkar.
- **19.3:** Orhan katlı kâğıt uzatır (içi gösterilmez), Alp'ın bileğinde △ görünür.
- **19.4 sahnede:** Sıla'nın eli Nehir'in omzunda, Nehir'in eli onun üstünde; Orhan'ın bileğinde ○; kartpostal Aysel'in önlük cebine girer; pencerede ışık söner.
- **19.5 sahnede:** Aysel paltoyu, sonra cebinden kartpostalı verir; oyuncu gece bahçesinde çeşmenin yanından arka kapıya ve mezarlık yoluna yürür.
- **20:** zil, telefonun asılı olduğu yerden gelir ve aynı telefon açılır; Nuray elini Sıla'nın omzuna koyar; kartpostal K-17'nin üstünde kalır. **Final:** batı duvarında gerçek kapı ve arkasında koridor var; Görevli ve Hemşire oradan yürüyerek girer.
- **10 sahnede:** Ece, Başhekim'in "özel görüş" dosyalarını fotokopiden geçirir, Alp köşeden izler; Zeki dosyayı düşürür, boş "V-2144/K" kapağı yerde kalır, oyuncu kapağı alır; Mine'nin formu ve fişi arşiv masasındadır; pano kapısı yenidir.
- **13 sahnede:** "Diyet — K." tepsisi tezgâhtadır; oyuncu önce ona bakar.
- **14 sahnede:** Alp bankta uyanır, Aysel yanında oturur, kalkarken anahtarı düşürür; anahtar yerdeyken alınır. Oda 216 anahtarsız açılmaz.
- **15 sahnede:** Yıl 0'da dolap kapağının içinde renk kâğıdı asılıdır, Yıl 1'de yoktur; mutfak defteri, üç mavi etiketli tepsi, 216'daki dolap yana çekilince köprü kazıması ve altındaki not, kayıt odasında SS-0534, ŞAFAK etiketli dolap görünür.
- **16 sahnede:** Sıla vidayı bozuk parayla söker, pencere aralanır; Nuray'ın iki çekmecesi açılır: boş taburcu formları, "Hocam" defteri, yapışkan not. **16.6:** Rıfat anahtarlığı kutudan alır, Aysel'e verir, Aysel Alp'a uzatır. Anahtarlık devirden önce alınamaz ve K2 kapısı açılmaz; bölüm sonunda Alp'tadır, 18'de kullanılır.
- **17 sahnede:** Aysel Sıla'yı odaya getirir ve çıkar; çerçeve yakından okunur; Alp SK bütçe sayfalarını Cemal'in masasına koyar, Cemal yedek anahtarı verir.
- **18.1 sahnede:** Aysel eğilir, Alp'ın koluna uzanır, oyuncu ayağa kalkar.
- **Kaynakta belirtilmeyen tercihler** (kaynak olayı söyler, ayrıntısını söylemez): kutunun masada durması ve Rıfat'ın anahtarlığı oradan alması · Zeki'nin dosyasının türü, kapağı Alp'ın yerden alması · fotokopi makinesinin görünüşü · bankın yeri · 216'daki dolabın yana kayması · mutfak dolabının ve çekmeceli dolabın yeri · iki tepsinin etiketinin boş olması · balkon penceresinin ve mandalın yeri · Cemal'in masanın arkasında durması, anahtarın kırmızı künyesi · Aysel'in Sıla'yı getirip çıkması · 18.1'de tuttuğu kol ve durduğu taraf.
- **Yazıdan sahneye geçen son yedi an** (önceki sürümde yalnızca yazıydı):
  - **3.6:** Ece klasörle gelir, oyuncu yaklaşır, Ece klasörü ceketinin içine kaydırır.
  - **3.7:** Cemal SK sayfalarını iki eliyle tutar; yakından görünür.
  - **11.2:** Sıla temizlik dolabına girer, kapı kapanır; panjur aralığından koridor görünür, adımlar ve melodi duyulur, melodi Defter'e yazılır.
  - **13.1 ve akşam:** saksıdaki hap görülüp alınır, yataktaki not okunur; çorbadan sonra görüntü bulanır, salınır ve kararır.
  - **16.4:** masada kaktüs, duvarda genç Nuray'ın iki hastayla fotoğrafı; çekmeceler bu bakıştan sonra açılır.
  - **17.2:** oyuncu çerçeveye bakarken göz ucuyla kasayı sayar; kasaya dik bakınca sayım ilerlemez.
  - Ölçülen olaylar sırasıyla beklenir. Sahne atlanarak ya da sırası bozularak bölüm bitirilemez.
- **Yakından görünen nesneler:** 2.3'te bilekliğin altındaki ○ ve sepetin dibindeki △, 3.8'de —. Sepetteki △ Orhan'la konuşmadan önce görünmez. 3.4'te araba yüksek sırtlı koltuktur, hasta battaniyeye sarılı uyur.
- **Bu anlarda kaynakta belirtilmeyen tercihler:** klasörün rengi ve boyu, ceketin hangi tarafına girdiği · Cemal'in sayfa sayısı ve tutuşu · temizlik dolabının yeri, boyu ve panjurlu kapısı · hapın saksının kenarında durması, notun yatağın üstünde olması · kaşık, çorbanın rengi, bulanma ve kararma süresi · kaktüsün masadaki, fotoğrafın duvardaki yeri; fotoğraftaki iki hastanın görünüşü · kasayı sayma biçimi ve süresi (6 saniye) · kamera açıları · bilekliğin görüşün önünde tek başına durması (oyuncunun eli yok) · battaniyenin rengi.
- **Hâlâ yalnızca yazı ya da belge penceresi olan anlar:** listedeki sahnelerden kalan yok. Plan, ruhsat, SS-0417/0231/0303 dosyaları ve Mine'nin kayıtları belge penceresinde okunur; masada gerçek kâğıt olarak durmaz (`KARARLAR_VE_PLAN.md`).
- Alp, 19.5'te aldığı paltoyu mezarlıkta üstünde taşımaz (model yok). Oyuncunun kendi eli yoktur: elindeki kart ve ampul görüşün önünde durur.
- **Arabayı iten kişiler (2.4 Nuray, 3.4 Aysel):** eller tutamağı kavrar, yürürken ayrılmaz; oyun içi test elin tutamaktan 2 cm'den çok açılmadığını ölçer.
- **Dudak:** altyazıdaki satırı söyleyen kişinin dudağı, satırın yazımına göre oynar; susan kişininki oynamaz. 18.4'te "Neredeyim?" diyen hastanın kim olduğunu kaynak yazmaz; Barış'ın yanındaki hasta seçildi.
- **Haber kupürü ve ilan ekranı:** okunur yazılar yalnızca C1 ve C2'deki sözlerdir. Haberin gövdesi, müdürlük açıklamasının metni ve ilanların ayrıntısı kaynakta yok; okunmaz çizgidir.
- Seslendirme yok. "Yüzünü elleriyle kapatma" gibi özel hareketler yok.
- Oda eşyasının çoğu yorumdur (`GORSEL_YON.md`); süs kapıları açılmaz. Görev işaretleri oyuncuya yardım için duruyor.
