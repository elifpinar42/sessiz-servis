# Senaryo eşlemesi — Bölüm 1–Final

Kanonik kaynak `Belgeler/C1–C4`; `H1–H2` yalnızca uygulama ayrıntısı içindir. Replikler elle yazılmadı:

- Bölüm 1–8: `tools/make_story.py` replikleri C1/C2'den kopyalar ve `data/stages_early.json` dosyasını üretir. Kullanılmayan kaynak satırı kalırsa hata verir (47 sahne, 328 satır, 0 eksik).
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
| Not-1 imzası | Oyunda "— Sıla". C2:463 "— V." diyor. D12 adı değiştirdi ama imzayı anmıyor. **Açık** |
| "K." ve eski Kael adı | Kaynakta "Arayan 'K.'" ve "Diyet — K." duruyor. Karar kaydı olmadan toplu değişiklik yapılmadı |
| Bölüm 17 kasası | C4:197 üç haneli der; C4:211'de Sıla bunu "Üç haneli değil… altı" diye düzeltir, C4:280 ve 120309 kodu da altı hanelidir. Oyun altı haneli. Kaynaktaki 197. satır düzeltilmeyi bekliyor |
| 20.4 "…Üç." | C4:575 bu satıra "isteğe bağlı" diyor; oyuna eklenmedi, onay bekliyor |
| 9C Nuray ve Barış | C2:472: Sıla konuşmayı kapı aralığından "yakalar (Dinle)"; görünüp görünmediklerini yazmaz. Oyunda aralıktan görünürler (önceki sahneleme). Bölüm 13'te yalnızca sesleri var |
| 8'de Sıla | Kaynak o gün Sıla'nın ne yaptığını yazmıyor; ona görev uydurulmadı |
| 11'deki melodi tarifi (H8) | C3 melodiyi anlatır ama cümleleri vermez; yedi satır F belgesinden alınmış. Korundu |
| Yeni telefon sahneleri T2/T3 | Yalnızca F belgesinde [YENİ] işaretli; C1–C4'te olmadığı için eklenmedi |

## Bilinen eksikler

- Denetçi Tuna'nın, Doktor Görevli'nin modelini kullanır. Kartpostalın ve alınan anahtarlığın elde modeli yok.
- **18.4 büyük ölçüde var:** Barış üç yatağa tek tek gider; yakın planda üç hasta gözlerini açar ve başını kaldırır, üçü uyanmadan sahne ilerlemez. Yalnızca yazı: elin dudağa gidişi, monitör ritminin düzelmesi, "Neredeyim?" mırıltısı, Alp'ın yatağın kenarına oturması.
- **19.3 kısmen var:** Nuray ve Orhan'la konuşma sahnededir; hastaların sedyeye alınması yalnızca yazıdır, yataklar sahne başlamadan boştur.
- 20.3: Nuray'ın elini Sıla'nın omzuna koyması gösterilmez.
- Yüz ifadesi, dudak hareketi ve "yüzünü elleriyle kapatma" gibi özel hareketler yok.
- Odalar basit geometridir; etiketler ve renkli görev işaretleri duruyor.
