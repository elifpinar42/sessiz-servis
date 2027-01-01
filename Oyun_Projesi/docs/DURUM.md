# Durum — gerçekten var olanlar ve olmayanlar

> Bölümler tarih sırasıyladır. En güncel durum **en alttadır**; üstteki eski ifadelerle çelişirse alttaki geçerlidir.

**Hangi bilgi ne zamandan?** Eski satırlar silinmedi. Aşağıdaki tablo, eski bölümlerden hangilerinin artık geçersiz olduğunu gösterir.

| Bölüm | Anlattığı sürüm | Bugün |
|---|---|---|
| VAR / YOK (ilk iki bölüm), Aşama 2-6 | İlk prototip, yalnızca 9A, Godot 4.7.2 | **Geçersiz:** manken, "karakter yok", "4.8 kurulu değil" |
| Bölüm 9B ve 9C; Bölüm 10–20 ve Final | Kutu odalı sürüm, M ile mekân seçme | **Kısmen geçersiz:** kovalamaca (16.6), gizlenme ve Belirti artık oynanıyor; iki oyunculu test bütün bölümleri kapsıyor |
| Çevrim içi lobi; Sunucu yayında; v1.1.0 | `main` dalındaki yayımlanmış sürüm | Sunucu ve sürüm bilgisi için geçerli. `feature/realistic-3d-assets` yayımlanmadı |
| Gerçekçi 3B dikey dilim; ikinci grup; Denetim düzeltmeleri | `feature/realistic-3d-assets`, ilk adımlar | Model sayıları **geçersiz**; güncel sayı `VARLIK_MANIFESTI.md` |
| Oynanabilir hikâye ve sonrası | Aynı dal, sonraki adımlar | Geçerli; sayılarda en alttaki bölüm esastır |

## VAR (oyunda çalışıyor, test edildi)
- 25 adet CC0 3B model (Poly Haven) ve 9 PBR doku; `assets/LICENSES.md`.
- Koridor + arşiv mekânı, iki zaman varyantı, gerçek ışıklar, floresan, sis, SSAO.
- Etkileşimler, Hat paneli, belge, dolap bulmacası, sonuç ekranı.
- **İki oyunculu ENet bağlantısı (LAN/çevrim içi):** Sıla=sunucu, Alp=istemci, aynı oturumda eşzamanlı; durum olayları RPC ile eşitlenir.
  Test: iki ayrı Godot süreci aynı makinede (127.0.0.1) baştan sona oynadı.
- Üretilmiş sentetik ses: ortam uğultusu, ayak sesi, düğme tonları (hazır ses dosyası YOK).

## YOK / GEÇİCİ
- **3B karakter modelleri ve animasyonlar YOK** (Sıla, Alp, Nuray, Haluk...). Poly Haven'da insan yok; girişsiz CC0 gerçekçi animasyonlu karakter bulunamadı.
- Oyun içi **sesli sohbet YOK**: Hat metinle; isterseniz harici sesli sohbet kullanın.
- Gerçek internet üzerinden bağlantı için port yönlendirme/VPN gerekir; yalnızca LAN/loopback test edildi.
- Raflar boş; küçük belgeler/dosyalar rafa dizilmedi; kapılar tek parça kutu geometrisi (dokulu).
- Dolap, plaka ve duvar/zemin mimarisi kutu tabanlı geometridir (PBR dokulu); esyalar gerçek modeldir.
- Godot **4.7.2** ile test edildi; 4.8 kurulu değil.
- Fare bakışı ve gerçek klavye girişleri otomatik testte simüle edilmedi (hareket ve E tuşu edildi).
---
## GÜNCELLEME — Aşama 2-6 (telefon, kamera, manken)

**Gerçekten eklenenler**
- Hikâye Hattı artık sohbet değil, **telefon görüşmesi**: sağ üstte çağrı paneli (arayan, durum, süre, "HAT PARAZİTİ" durumu, canlı 3B portre), altta altyazı (son 2 satır), konuşma sırası F ile. Satırlar yalnızca F_Diyalog §H4'ten; yeni replik yok. Alp'ın "Açıldı" ve "Çizelgeler…" satırları gerçek oyun olayına (dolap açıldı / belge okundu) bağlı.
- **Telefon (P)**: Mesajlar (C2 §5.3 mesajı, zaman damgası, "iletilmedi / yanıt yok"), Defter (Sıla, C2 satırları), **Çağrı kayıtları** (görüşme dökümü yeniden okunur).
- **Oyuncu kanalı (T)**: oyun dışı, net modda; hikâye hattından ayrı ve "oyun dışı" etiketli.
- **Dış kamera**: (1) açılış planı (kimin nerede olduğunu gösterir), (2) ahize kaldırma/Hat bağlanma planı. Letterbox, E ile atlanır, bittiğinde kontrol aynı oyuncuya döner; konum/rol/ağ bozulmaz.
- Raflar kolilar/dosya yığınlarıyla dolduruldu.

**DÜRÜST UYARILAR**
- Karakterler **geçici mankendir** (`scripts/mannequin.gd`, kapsül/küre; idle, yürüme, telefonu kulağa alma). Gerçek, rigli, gerçekçi Sıla/Alp modeli YOK; ekranda "GEÇİCİ MANKEN" etiketi görünür.
- **Seslendirme yok.** Çağrı sesi yalnızca sentetik hat tonu/parazit + altyazı.
- Birinci şahıs modeli yok (kendi bedenin görünmez).
- Ağ testi yalnızca aynı bilgisayarda (127.0.0.1) iki işlemle yapıldı; gerçek LAN/internet denenmedi. Sesli sohbet yok.
- Godot 4.7.2 ile test edildi (4.8 kurulu değil). Fare bakışı ve gerçek tuş olayları otomatik testte simüle edilmedi.

---
## GÜNCELLEME — Bölüm 9B ve 9C (Godot 4.8)

**Gerçekten eklenenler (otomatik test: 9A→9B→9C baştan sona geçti, Godot 4.8 headless)**
- **Bölüm tablosu (`STAGES`)**: 9A biter bitmez bitiş ekranında "Sonraki bulmaca →" ile 9B, sonra 9C. Menüden doğrudan 9B/9C ile de başlanır (tek bilgisayar). Ağda ev_start bölüm numarası taşır.
- **9B "Saatin Arkası"** (C2 §9B + F_Diyalog H5): hemşire istasyonu duvarı, 25 cm numaralı karo ızgarası (kapı kenarından 11. karo, tavandan 3. karo). Yıl 0: saatin arkası, kanca + pirinç anahtar "214/216". Yıl 1: yangın talimatı panosu, kanca, bant izi, kazınmış ok (aşağı). Sıla karo sayılarını seçiciyle tarif eder; Alp bir karo aşağıdaki karoyu iter, anahtarı bulur, koridordaki 214'ü açar (Oda 214: toplanmış yatak, pencerede ağaç, gevşek arka tahtalı dolap), Sıla'nın mektubunu okur. Hat metni H5'ten.
- **9C "Bir Numara, İki Kayıt"** (C2 §9C + F_Diyalog H6): Sıla personel kapısı aralığından Nuray/Barış konuşmasını dinler (metin belgeden). Alp arşiv indeks çekmecesinde SS-0417 ve SS-0471 kartlarını görür; Sıla'nın "dört-bir-yedi" sözüyle doğru kartı açar ("Bodrum, K2"). Yanlış kart = deneme sayılır. Hat metni H6'dan.
- Defter, her bölüm sonunda yeni satır alır (Telefon › Defter).
- 9A'nın çözülmüş dolabı sonraki bölümlerde Yıl 1'de açık durur; 9A nesneleri 9B/9C'de devre dışıdır.

**DÜRÜST UYARILAR**
- Yeni karakter/manken/model eklenmedi; yalnızca mevcut geçici manken ve CC0 modeller kullanıldı. Oda 214, karo duvarı, personel kapısı ve kartlar kutu/primitif geometridir.
- 9B/9C'de gündüz keşif süresi ve saat bilgisi belgede verilmediği için HUD'da "GÜNDÜZ" yazar; Hat saatleri belgeden (02.20 / 02.15).
- 9C'de "Bölüm 7 numarası" arşiv defteri arka kapağındaki bir satırla gösterilir (belge yalnızca "Alp bu numarayı biliyor" der).
- Aynı bilgisayarda tek süreçle test edildi; yeni bölümlerde iki süreçli ENet testi yapılmadı (9A için önceki test geçerli). Fare bakışı/gerçek tuş girdisi otomatik testte yok.
- Godot 4.8.stable ile içe aktarıldı ve çalıştırıldı; `project.godot` "4.7" özelliğini koruyor.


---

## GÜNCELLEME — Bölüm 10–20 ve Final (Godot 4.8)

**VAR (çalışıyor, headless otomatik testten geçti: `--autotest --autotest-all`):**
- Bölüm 10 → 20 + Final, sırayla "Sonraki →" ile açılır; menüden de doğrudan seçilebilir.
- Hikâye verisi `data/stages_more.json` (üretici betik: oturum scratchpad'i; veri elle de düzenlenebilir). Hat diyalogları (H7–H13, H-Son) `Belgeler/F_Diyalog…` metninden birebir; belge/sahne metinleri C2–C4'ten.
- Odalar `scripts/dyn.gd`: ilkel geometri (koridor, arşiv, Oda 212/214/216, mutfak, terapi odası, Başhemşire odası, idari müdür, Başhekim odası, giriş, K2, mezarlık, Final odası). Mekânlar arası geçiş **M tuşu** (hastane haritası yürüyüşü yok).
- Bulmacalar: Mine'nin İki Günü (seçim), Sessiz Melodi (4 renkli düğme, sarı-sarı-mavi-yeşil-sarı, Hat kapısı), Eksik Sayfa (seçim), Mavi Etiket (seçim), Mandal (Sıla gevşetir → Alp'ın penceresi açılır), kasa 120309 (kod girişi) + üçgen çekmece, Şafak/üç ampul.
- Hat'sız bölümler: 16, 18, 19 (belgede Hat yok). Hat sonrası devam bölümleri: 11 (K2), 17 (Haluk'la son çay).
- Final: mezarlıktan yükselen kamera → beyaz geçiş → oda (16.40, iki bardak, ağaç + su deposu penceresi, telefon yok) → Görevli/Hemşire/Alp replikleri → kararma. Açıklama kartı yok.
- Kullanıcı izniyle yalnızca Final için iki yeni geçici manken görünümü (Görevli, Hemşire) eklendi; Alp oturur.

**YOK / dürüst uyarılar:**
- Gerçek hastane haritası yürüyüşü yok; mekânlar prototip kısayolla seçilir. Kovalamaca (16.6), gizlenme, Belirti Sistemi (kamera salınımı, bulanıklık), Gerçeklik Göstergesi, fotoğraf çekme, ses filtresi uygulanmadı: ilgili sahneler belge/etkileşim olarak metinle verildi.
- Bölüm 10.1 saksı, 10.3–10.4, 13.x sahne arkası sesleri, 19.1 karşılaşmaları vb. hareketli sahne yerine etkileşim noktasındaki metin olarak oynanır.
- Alp'ın "…Üç." son sözü (20.4) isteğe bağlı ve onay beklediği için eklenmedi.
- Haluk'un dinleme/ayrıntı seçimlerinde (14.1, 17.4) anlatı sabittir; seçenek hangisi olursa olsun aynı sonuç.
- Görsel kontrol: arşiv, K2, Başhekim odası, mezarlık, Final kareleri bakıldı; tüm odalar tek tek gözle taranmadı. Odalar düz renk ilkel geometridir (PBR doku/CC0 model kullanılmadı).
- İki süreçli ENet testi yeni bölümlerde yapılmadı (olaylar `ev_dflag`/`ev_chk` ile ağa uygun yazıldı ama denenmedi). Gerçek fare/klavye ile oynanış otomatik testte yok.
- Not: Final ve ara bölümlerde yeni mannequin bakışları (Görevli, Hemşire) geçicidir.


---

## GÜNCELLEME — Çevrim içi lobi, sunucu, derleme

**VAR:**
- Sunucu listeli lobi: menüde sunucu adresi → "Sunucuya bağlan" → oda kur (karakteri kuran seçer) ya da listeden katıl. Eşleşince oyun başlar. Sunucu yalnızca oda listesi tutar ve iki oyuncu arasında olay iletir (`scripts/netrel.gd`, `--server` modu); oyun mantığı sunucuda çalışmaz.
- Eş ayrılırsa lobiye dönülür. LAN doğrudan host/katıl (sunucusuz) hâlâ menüde.
- Coolify için `Dockerfile` + `docker-compose.yml` (UDP 24680, headless Godot 4.8). Oyuncular `adres:24680` yazar; varsayılan adres `Oyun_Projesi/data/server.txt` dosyasından okunur (şu an boş → 127.0.0.1).
- Windows x64 derlemesi `export_presets.cfg` ile (`--export-release "Windows"`); derlenen exe tüm otomatik testten geçti.
- Özel GitHub deposu `bycandev/sessiz-servis`, release v1.0.0 (SessizServis-Windows.zip).

**Test edildi:** sunucu + 2 istemci ayrı süreçte, lobi → oda → 9A baştan sona (bitiş ekranı dahil).
**Test EDİLMEDİ (dürüst uyarı):** Coolify/Docker'da gerçek kurulum ve internet üzerinden bağlantı; lobi üzerinden Bölüm 10+ iki oyunculu akış (yalnızca tek süreçli otomatik test var); Docker imajı yerelde derlenmedi (Godot indirme adresi doğrulandı).
**Notlar:** exe imzasız (Windows SmartScreen uyarı verebilir). `yeni sürüm/` klasörü depoya konmadı.


---

## GÜNCELLEME — Sunucu yayında

- Coolify'da `the-other-end-of-yesterday` (Personal / production) Docker Compose ile deploy edildi; durum running. Adres: `oyun.bycan.dev:24680` (UDP, Cloudflare DNS-only A kaydı → 193.38.34.83).
- Doğrulandı: dışarıdan oyun istemcisi (`--autotest-ping --addr=oyun.bycan.dev:24680`) sunucuya bağlanıp lobiye girdi.
- Hâlâ test EDİLMEDİ: internet üzerinden iki gerçek oyuncunun oda kurup oynaması (yalnızca yerel 3 süreçli test + sunucuya bağlanma testi var); Bölüm 10+ iki oyunculu akış.
- Release: v1.0.1 (varsayılan adres oyun.bycan.dev:24680).


---

## GÜNCELLEME — v1.1.0: oyun adı ve sürüm uyarısı

- Oyun adı **Sessiz Servis** (menü başlığı, pencere adı, exe `SessizServis.exe`, release zip `SessizServis-Windows.zip`). Geçici "The Other End Of Yesterday" adı geri alındı; ana karakterler Sıla (Yıl 0) ve Alp (Yıl 1). GitHub deposu `sessiz-servis` olarak yeniden adlandırıldı.
- Sürüm uyarısı: istemci bağlanınca `c_hello(VERSION)` gönderir, sunucu kendi sürümünü (`s_version`) döner. Sunucu daha yeniyse menüde ve lobide "Yeni sürüm var" satırı + "Sürüm sayfasını aç" düğmesi çıkar. Sürümleri farklı iki oyuncu aynı odada eşleşemez (`c_join` hata döner).
- Sürüm numarası tek yerde: `scripts/main.gd` `VERSION`. Yeni sürüm çıkarırken: VERSION'ı artır → derle → release → **Coolify'da sunucuyu yeniden deploy et** (yoksa sunucu eski sürümü duyurur).
- Test edildi (yerel): yeni sürüm uyarısı, farklı sürümde eşleşme engeli, aynı sürümde 9A iki oyunculu, derlenmiş exe `AUTOTEST ALL OK`.
- Test edilmedi: uyarının ekranda görsel görünümü (headless test; yalnızca mantık doğrulandı); uyarı yalnızca sunucuya bağlanınca görünür.

---

## GÜNCELLEME — Gerçekçi 3B dikey dilim (`feature/realistic-3d-assets`, Godot 4.8)

Tüm varlıkların durumu: `docs/VARLIK_MANIFESTI.md` (14 karakterden **2**, 80 objeden **5** modellendi).

**VAR (oyunda, test edildi)**
- **Sıla ve Alp artık manken değil**, rigli gerçek modeldir: `assets/characters/{sila,alp}.glb`, 54 kemik, 1K dokular (deri 2K). Animasyonlar: `idle`, `walk`, `phone`, `sit`. Açılış planında, Hat planında, çağrı portresinde ve (Alp) Final'de görünürler. Kod: `scripts/character.gd`.
- **5 hero obje**: üç düğmeli dolap (ayrı kapak ve düğmeler, Yıl 1'de △ ve — aşınmış), gece servis çizelgesi, üç sembol kâğıdı, duvar telefonu + ahize (Yıl 1'de kablosu kesik), 214/216 anahtarı. Kutu tabanlı dolap, plaka, belge ve anahtar kaldırıldı.
- Belge yazıları referans fotoğraflarından değil oyunun kendi metninden dizildi (`tools/3d/make_documents.py`); Türkçe karakterler doğru.
- Hat planında karakter artık yüzü kameraya dönük, ahize elinde ve kordon telefona bağlı.
- Modeller betikle yeniden üretilir: `tools/3d/` (Blender 4.5 + MPFB 2.0). `.blend` dosyaları depoya konmadı.
- Düzeltme: arşiv masasındaki defter ve not kâğıtları tablanın altında, havada duruyordu; tablaya oturtuldu.

**YOK / EKSİK**
- **Diğer 12 karakterin ve 75 objenin modeli yok.** Final'deki Görevli ve Hemşire hâlâ geçici mankendir; ekranda öyle yazar.
- Yüz ifadesi, göz kırpma ve dudak hareketi yok (morph hedefi üretilmedi). Saç ve giysi fiziği yok.
- Birinci şahıs bedeni/eli yok. Karşı oyuncu sahnede görünmez (iki oyuncu farklı zamandadır); ağ protokolü değişmedi.
- Saç kart tabanlıdır, yakın planda kart kenarları seçilir. Alp'in ceketindeki alt cepler referansta yoktur.
- LOD üretimi Godot içe aktarıcısına bırakıldı; düşük donanımda başarım ölçülmedi.
- Bölüm 10–20 odaları hâlâ ilkel geometridir.

**TEST** (Godot 4.8.stable, Windows, aynı bilgisayar)
- İçe aktarma: hatasız.
- `--autotest --autotest-all` (9A → Final): geçti. Pencereli ekran görüntüsü testleri (9A, 9B/9C, 10–20 + Final): geçti.
- İki süreçli ENet ve sunucu + iki istemcili lobi testi (9A, 127.0.0.1): geçti.
- Çıkışta görülebilen `2 ObjectDB instances were leaked` uyarısı bu daldan önceki sürümde de var.
- Lobi sunucusu `assets` klasörü olmadan (Docker'daki gibi) açılıyor.
- Denenmedi: gerçek LAN/internet, dışa aktarılmış `.exe`, fare bakışı ve elle oynanış.

---

## GÜNCELLEME — Gerçekçi 3B, ikinci grup: Nuray, Zeki, Barış + Bölüm 9'un kalan 4 objesi (Godot 4.8)

Toplam: 14 karakterden **5**, 80 objeden **9** modellendi (`docs/VARLIK_MANIFESTI.md`).

**VAR (oyunda, test edildi)**
- **Nuray, Zeki, Barış**: `assets/characters/{nuray,zeki,baris}.glb`; Sıla/Alp ile aynı 54 kemik ve aynı üretim betiği. Klipler: `idle`, `walk`, `talk`. Telefon tutmadıkları için `phone` klibi üretilmedi.
- **Sahnedeki yerleri**: 9C'de (Yıl 0) personel kapısı gerçekten aralık; arkasındaki küçük odada Nuray ile Barış konuşur. Bölüm 10 Zeki; 12 ve 18 Barış; 16 Nuray (oda) ve Nuray + Barış (K2 kapısı); 19 Zeki + Barış (giriş), Nuray + Barış (K2); 20 Nuray (telefon başı). Bölüm 13'te yalnızca sesleri duyulduğu için figür konmadı.
- Bölüm 10–20'de kişiler `data/stages_more.json` içindeki `who` alanıyla yerleşir (`scripts/dyn.gd`). Etkileşim kimlikleri, ağ olayları ve görev kaydı değişmedi. Kişilerin gövde çarpışması vardır; gizlenince o da kapanır.
- **Duvar saati** (Yıl 0) ve **yangın talimatı panosu** (Yıl 1): aynı kancada; ikisi de kayınca arkasındaki ipucu görünür. Eski hazır saat modeli duvara gömülüydü ve anahtar önceden görünüyordu; düzeldi.
- **SS-0417 / SS-0471 kartları**: çekmecenin üstünde iki ayrı kart; doğru kart açılınca döner ve "Bodrum, K2" okunur.
- **Sıla'nın mektubu (Not-1)**: arka tahta açılınca dolapta belirir. İmza "— Sıla" (eski ad kısaltması "V." oyundan kalktı).

**YOK / EKSİK**
- Diğer 9 karakterin ve 71 objenin modeli yok. Final'deki Görevli ve Hemşire hâlâ geçici mankendir (bu gruba dahil değildi).
- Yeni karakterler sahnede durur ya da konuşur; yürüme klibi var ve çalışıyor ama oyunda yürüdükleri bir sahne yok.
- Yüz ifadesi, göz kırpma, dudak hareketi, saç/giysi fiziği yok. Saç kart tabanlıdır, yakında kenarlar seçilir.
- Bölüm 10–20 odaları hâlâ ilkel geometridir; kişilerin üstündeki etiket ve renkli görev işareti duruyor.
- Yangın talimatının maddeleri oyun için yazıldı; kaynak belgede yoktur. Nuray ve Barış'ın 9C'de aralıktan **görünmesi** de bir sahneleme kararıdır; kaynak yalnızca duyulduklarını söyler.
- `assets/models/wall_clock` artık kullanılmıyor, depoda bırakıldı. (Sonraki güncellemede silindi.)

**TEST** (Godot 4.8.stable, Windows, aynı bilgisayar)
- İçe aktarma: hatasız. `--autotest --autotest-all` (9A → Final): geçti. Pencereli görüntü testleri: geçti.
- İki süreçli ENet ve sunucu + iki istemcili lobi testi (9A, 127.0.0.1): geçti.
- Göz hizasından etkileşim ışını denetimi: saat, pano, mektup dolabı, çekmece, iki kart, personel kapısı ve kişilerin bulunduğu odalardaki noktalar doğru nesneye gidiyor.
- Denenmedi: fareyle elle oynanış, gerçek LAN/internet, dışa aktarılmış `.exe`, düşük donanımda başarım, 9B ve sonrasının iki süreçli ağ testi.

---

## GÜNCELLEME — Denetim düzeltmeleri (`feature/realistic-3d-assets`, Godot 4.8)

**DÜZELDİ**
- **Nuray'ın forması**: polo gömleğin etek ucu aşağı çekilince eski yırtmaçlar katlanıyor, ön ceplerin bir parçası da sırta yapışıyordu. Belden aşağısı temiz yüzey olarak yeniden kuruldu (`tools/3d/build_character.py` `new_skirt`), cepler önde.
- **9C**: Nuray ile Barış yalnızca gündüz (Faz 1) görünür ve konuşur. Gece Hat'ında kapı kapalı, oda boş, "dinle" noktası kapalı (`level.gd` `staff_talk`).
- **PERSONEL** yazısı kapı kanadına bağlı; kapıyla döner.
- **Etkileşim yazıları**: Türkçe bilmeyen `capitalize()`/`to_upper()` yerine `scripts/tr_text.gd` ("Barış", "K2 Kapısı").
- **Final**: Görevli ve Hemşire konuşurken kadrajda, yüzleri kameraya dönük. İkisi de hâlâ yüz hatları olmayan **geçici manken**.
- **Arka tahta** (9B): "çek" deyince tahta gerçekten öne devrilir, mektup ardında görünür, sonra okunur. Tahta basit kutu geometrisidir; `OBJ_DOLAP_ARKA_TAHTA` modeli hâlâ YOK.
- **Karo duvar** artık 9A ve 9C'de de var; sayı etiketleri yalnızca 9B'de.
- Yangın panosu: "elektrik vanası" hatası düzeltildi ("Elektriği kesin, oksijen vanasını kapatın.").
- Kullanılmayan `assets/models/wall_clock` silindi (`LICENSES.md` güncellendi; varlık manifestinde zaten yoktu).

**BİLİNÇLİ TERCİHLER**
- 9C'de Nuray ile Barış aralıktan **görünür**; kaynak (C2 9C) yalnızca duyulduklarını söyler. Sahneleme tercihidir.
- Pano maddeleri **oyun için yazılmıştır**, kaynak belgede yoktur. Pano 40×60 cm dikeydir; referans önerisi 60×40 cm yatay tahliye planıdır. Kaynak "talimat panosu" dediği ve dikey boy arkadaki izleri örttüğü için dikey bırakıldı.
- Not-1 imzası "— Sıla" (karar D12: Veyra → Sıla). `Belgeler/C2_Ana_Senaryo_Bolum_05-10.md` satır 463'te eski "— V." duruyor; `Belgeler/` salt okunur olduğu için değiştirilmedi.

**TEST** — `powershell -File tools\run_tests.ps1` (geçici kopyada çalışır; depoya yazmaz)
- Çıkış kodu: 0 = hepsi geçti, 1 = kontrol kaldı ya da betik/motor hatası, 2 = zaman aşımı. "OK" yalnızca hepsi geçince yazılır. `--autotest-fail` kasıtlı hatayla bunu sınar.
- `--autotest --autotest-all` (9A → Final; `--autotest-part=1-4` gibi bölünebilir), `--autotest-shots`, `--autotest-shots2`, `--autotest-input` (gerçek tuş/fare olayları, pencere ister).
- Ekransız testteki yürüme yalnızca hareket fiziğini sınar; fare kilidi koşulu atlanır. Gerçek girdi testi `--autotest-input`'tur.
- **İki oyunculu testler (`--autotest-host/client`, `--lobby`) yalnızca 9A'yı kapsar.** 9B–20 iki oyunculu olarak denenmedi.
- Denenmedi: bir insanın baştan sona oynaması, gerçek LAN/internet, dışa aktarılmış `.exe`, düşük donanım.

---

## GÜNCELLEME — Oynanabilir hikâye: Bölüm 1–20 + Final (`feature/realistic-3d-assets`, Godot 4.8)

Ayrıntı ve kaynak farkları: `docs/SENARYO_ESLEME.md`. **Üstteki eski "YOK" satırlarından karakter modelleri, geçici manken, Bölüm 1–8 ve yürüyen karakterlerle ilgili olanlar artık geçersizdir.**

**VAR**
- **Bölüm 1–8** eklendi (`data/stages_early.json`, 47 sahne). Dosya `tools/make_story.py` ile kaynaktan üretilir; elle düzenlemeyin.
- **Sahne motoru** (`scripts/scene.gd`): kişiler yürür, oyuncu yaklaşır, saklanır, bir şeye basar; kaybederse sahne yeniden başlar.
- Bölüm 10–19 konuşmaları metin penceresi yerine sahnede geçer. 11.3, 16.6, 20.2–20.4 ve Final yeniden sahnelendi.
- 17 yeni karakter modeli. Final'de manken yok.
- Akış düzeltmeleri: sıra kilitleri (11, 16, 17, 19), mezar taşı numaraları ve tek telefon (20), kayıt odasını kapatan on kat büyük raf, ters duran sandalyeler, aramadan sonra ekranda kalan telefon paneli.

**EKSİK**
- 71 objenin gerçek modeli yok; odalar basit geometridir, etiketler ve renkli görev işaretleri duruyor.
- Eş bağlantısı: 5 sn sessizlikte ekranda uyarı, 20 sn'de kopma; yaklaşık 12 sn'lik donma bağlantıyı koparmaz. Kopan eş yeniden katılabilir ama oyun Bölüm 1'den başlar.
- Yüz ifadesi ve dudak hareketi yok. (18.4 ve 19.3 sonraki güncellemede sahnelendi, aşağıya bakın.)

**TEST** — `powershell -File tools\run_tests.ps1` (geçici kopyada)
- `play`: bot bütün bölümleri yürüyerek ve E ile oynar; ışınlanmaz, ilerleme durumunu doğrudan yazmaz. Kilitli olması gereken her şeyi de dener. Ardından replikler kaynakla karşılaştırılır.
- `late`: 2, 8, 11, 16'da kaybetme ve yeniden başlama. `keys`: Bölüm 1 ve 9A gerçek W/E tuş olaylarıyla.
- Eski `--autotest-all` ve durum atlatan bölüm testleri kaldırıldı.
- `netplay`: iki ayrı işlem, her biri yalnızca kendi rolünü oynar; Bölüm 1–20 + Final, aynı bilgisayarda (127.0.0.1), doğrudan bağlantı. Lobi sunucusu üzerinden yalnızca 9A denendi.
- Test edilmedi: gerçek LAN/internet, dışa aktarılmış `.exe`, düşük donanım, bir insanın baştan sona oynaması.

---

## GÜNCELLEME — 18.4, 19.3 ve kopma testleri (`feature/realistic-3d-assets`, Godot 4.8)

- **18.4 ve 19.3 sahnede.** Ayrıntı ve hâlâ yalnızca yazı olan anlar: `docs/SENARYO_ESLEME.md`. Karar bekleyen konular ve varlık sırası: `docs/KARARLAR_VE_PLAN.md`.
- **Yeniden katılma kaldığı yerden sürdürmez.** Kopan oyuncu geri gelince oyun iki taraf için de **Bölüm 1'den** başlar; o ana kadarki ilerleme gider. Kayıt ve devam etme özelliği yoktur.
- Ampul, monitör ekranı ve sedye kodla kurulan basit geometridir, gerçek model değildir.

**TEST** — `tools\run_tests.ps1` içindeki yeni gruplar
- `drop`: iki ayrı işlem. Biri penceresini kapatır, işlemi öldürülür ya da 12 sn donar (oyunda ve bölüm açılırken); doğrudan bağlantı, ayrıca kapatma ve çökme için lobi. Kalan taraf yalnızca oyuncunun gördüğünü okur: uyarı satırı, menü ve lobi yazısı, bölüm. Çökmeden sonra üçüncü bir işlem yeniden katılır; Bölüm 5'te kopan oyunun Bölüm 1'den başladığı sınanır. Süreleri test ölçer, oyunun koduna ölçüm satırı eklenmez.
- `skip`: 18 ve 19, geç tuşuna sürekli basılarak. Sahnedeki olayların tamamı yine sırasıyla gerçekleşmelidir.
- `scenes`: 18 ve 19 pencerede, görüntülerle.
- Her olay, sahnedeki durum ölçülünce yazılır: ampul dudağa 4 cm'den yakın mı, ritim düzenli mi, gözler açık mı, hasta sedyenin üstünde ve Barış yanında mı.
- Özet, sonuçları beş gruba ayırır: içe aktarma, tek oyunculu, pencereli, iki oyunculu, kopma ve yeniden katılma.

---

## GÜNCELLEME — 9A süresi, 18.3, 19.2–19.5, 20, Final kapısı, referanslar (`feature/realistic-3d-assets`, Godot 4.8)

Sahne ayrıntısı ve **hâlâ yalnızca yazı olan anlar**: `SENARYO_ESLEME.md`. Referans farkları: `REFERANS_KARSILASTIRMA.md`. Bekleyen kararlar: `KARARLAR_VE_PLAN.md`.

- **Oyun:** 9A'da 40 saniye, dönen Zeki, saklanma ve en çok üç deneme; 18.3, 19.2–19.5 ve 20'deki omuz dokunuşu sahnede; Final'de gerçek kapı ve koridor.
- **Görsel:** 13 yeni model (11 listedeki obje, sedye, palto); dokuz karakterde renk, saç tonu ve kilo düzeltmesi. **80 objeden 60'ının modeli yok; karakterlerde kesim farkları duruyor.**
- Oda adları kalktı, görev işaretleri küçük noktalara indi.
- **Düzeltilen hatalar:** 9A'da kapı eşikteki oyuncunun üstüne kapanabiliyordu; kasa kapağı açılmayabiliyordu; K2 masasındaki sandalye tersti; Zeki'nin adımları oyuncunun adım sesini kalıcı kısıyordu. İki oyuncuda Final'i önce bitiren ayrılınca ötekinin Final'i yarıda kesiliyordu.

**TEST** — yeni denetimler `tools\run_tests.ps1` gruplarının içindedir
- 16, 18, 19 ve 20'de sahne olayları sırasıyla beklenir. Her olay sahneden ölçülür: el hedefe yeterince yakın mı, ampul dudakta mı, ritim aynı mı kaldı, zil telefonun yerinden mi geliyor, kasa açık mı.
- `play`, `late`, `skip`, `netplay`, `keys`: bot yürür ve E ile oynar. `parts` ve `9a` motor denetimidir, işaretleri doğrudan verir. `shots`, `shots2` oyuncuyu ışınlayıp görüntü alır; oynanış kanıtı değildir.
- **Test edilmedi:** gerçek LAN/internet, dışa aktarılmış `.exe`, düşük donanım (başarım ölçülmedi), bir insanın baştan sona oynaması.

---

## GÜNCELLEME — 10–18 sahneleri, 16.6 devri, yeni giysi ve nesneler (`feature/realistic-3d-assets`, Godot 4.8)

- **Oyun:** 16.6'da anahtarlık Rıfat → Aysel → Alp yoluyla geçer; devirden önce alınamaz. 10, 14, 15, 16.4, 17.1 ve 18.1'de yazıyla geçen eylemler sahnede; 11'in tuş takımı ve 13'ün tepsisi gerçek nesne. Ayrıntı, kaynakta belirtilmeyen tercihler ve kalanlar: `SENARYO_ESLEME.md`.
- **Görsel:** dokuz karakterin giysi ve saç kesimi referansa göre yeniden yapıldı; 30 yeni nesne modeli. **80 objeden 34'ünün modeli yok.** Karşılaştırma: `REFERANS_KARSILASTIRMA.md`.
- **Test betiği, sertifika uyarısı:** "Failed to read the root certificate store" iletisini Godot'nun `get_system_ca_certificates` işlevi yazar; Windows kök sertifika deposunu (`CertOpenSystemStore "ROOT"`) vermeyince çıkar. Oyun TLS bağlantısı açmaz. Betik yalnızca bu iletiyi "ORTAM UYARISI" olarak ayrı yazar; öteki bütün içe aktarma hataları testi düşürür. Uyarı bu bilgisayarda yeniden oluşmadı; ayrım, örnek bir günlükle sınandı.
- **Test betiği, kapanış:** alt süreçler artık `Get-CimInstance` (yetki ister) yerine Windows süreç listesinden bulunur. Yalnızca betiğin başlattığı süreçler kapatılır; biri kalırsa "TEMIZLIK BASARISIZ" yazılır ve test düşer.
- **Test edilmedi:** gerçek LAN/internet, dışa aktarılmış `.exe`, düşük donanım (başarım ölçülmedi), bir insanın baştan sona oynaması.

---

## GÜNCELLEME — Yazıda kalan sahneler, karakter düzeltmeleri, yakın plan nesneler (`feature/realistic-3d-assets`, Godot 4.8, 2027-01-01)

- **Oyun:** 3.6, 3.7, 11.2, 13, 16.4 ve 17.2 artık sahnede. Ayrıntı ve kaynakta yazmayan tercihler: `SENARYO_ESLEME.md`.
- **Karakterler:** Ece, Cemal, Nehir, Rıfat, Haluk ve Aysel referansla yeniden karşılaştırılıp düzeltildi. Her karakterin referans dosyası ve kalan farkı: `REFERANS_KARSILASTIRMA.md`. Sekiz karakterin referansı yok.
- **Nesneler:** bileklik (○ ve —), çöp sepeti (△), gece koltuğu ve battaniye, Alp'ın telefonu, temizlik dolabı, saksı ve hap, not, kaşık, kaktüs, gençlik fotoğrafı, Ece'nin klasörü. **80 objeden 22'sinin modeli yok.**
- **Odalar:** ortak pencere manzarası, ışığın altında görünen tavan lambası, süpürgelik. Duvarlar ve mobilyalar hâlâ sade. 9B'deki Oda 214 ayrı kurulduğu için penceresinde eski, düz ağaç şekli duruyor.
- **Düzeltilen hatalar:** 16'da çekmeceler odaya bakmadan açılabiliyordu; gece koltuğundaki hasta havada oturuyordu; Oda 216'da sepet yoktu, oyuncu boş yere bakıyordu; 18.1'de Aysel'in yüzü karanlıkta kalıyordu.
- **Son görüntü kontrolünde düzeltilenler:** Aysel'in parmakları eksikti (hırkanın altındaki teni silen kural onları da siliyordu); mavi önlük ensede ve arka etekte hırkadan taşıyordu; 16.6'daki anahtarlık aktarımında Aysel'in yüzü karanlıktaydı, iki dolgu ışığı eklendi.
- **Test:** `skip` artık 2, 3, 11, 13, 16, 17, 18 ve 19'u sınar: geç tuşuna sürekli basılsa da sahnedeki olayların hepsi sırasıyla gerçekleşir.
- **Değişmeyenler:** karar bekleyen beş konu (`KARARLAR_VE_PLAN.md`).
- **Test edilmedi:** gerçek LAN/internet, dışa aktarılmış `.exe`, düşük donanım (başarım ölçülmedi), bir insanın baştan sona oynaması.

---

## GÜNCELLEME — Beş senaryo kararı, kalan 22 nesne, yüz (2 Ocak 2027)

**YAPILDI**
- Not-1 imzası "— V."; "K." kaldı; 20.4'te "…Üç."; 9C'de kimse görünmez, yalnızca boğuk ses gelir; kasa 120309 (`KARARLAR_VE_PLAN.md`).
- Aysel: hırka kolu ön kolda toplanır, fitilli manşet; etek köşesindeki lekeler gitti.
- 16.6: anahtarlık elden sarkar; Aysel aldıktan sonra kamera yaklaşır, metal seçilir.
- Kalan 22 nesne modellendi ve sahnesine kondu: 80 nesnenin hepsi oyunda. Bölüm 12'de üç dosya ve mezarlık listesi kayıt odasının masasında; etkileşim kimlikleri aynı, iki noktanın yeri masaya taşındı.
- Yüz: iskelette yüz kemiği yok. K2'de uyuyan iki hasta dışında 20 karakter biçim hedefiyle göz kırpar; gülümseme ve kaygı yalnızca kaynaktaki sahne notlarında ("gülümser", "korkuyla") çıkar.

**YOK / TERCİH**
- Dudak hareketi ve seslendirme yok. 9C'deki ses sözsüz bir mırıltıdır; kulakla dinlenip onaylanmadı.
- Sekiz karakterin ve 40 nesnenin referansı yok; görünüşleri üretim tercihidir.
- Takvimde hangi günlerin işaretli olduğu, köprü resminin ve krokinin çizimi, harita kıyısı, levhanın rengi kaynakta yazmaz.
- Bölüm 2'deki ilan bilgisayarının ve Bölüm 5'teki haber kupürünün modeli yok: 80 nesnelik listede de yoklar.

**TEST:** bütün gruplar (`tools/run_tests.ps1`) bu dosyalarla geçti. Denenmedi: gerçek LAN/internet, `.exe`, düşük donanım, insan oynanışı.

---

## GÜNCELLEME — Koli arabası, ilan bilgisayarı, kupür, dudak, odalar (2 Ocak 2027)

**Başlangıç notu:** iş `feature/realistic-3d-assets` dalında, `d887a6b` üzerinde, temiz çalışma klasörüyle başladı; `main` = `9df59c3`. O gün eksik olanlar: arabayı iten eller, ilan bilgisayarı ve kupür modeli, dudak hareketi, seslendirme, sade odalar.

**YAPILDI**
- **Araba:** Nuray (2.4) ve Aysel (3.4) tutamağı iki eliyle kavrar; yürürken el ayrılmaz. Oyun içi test sapmayı ölçer (en çok 2 cm).
- **İlan bilgisayarı (Bölüm 2) ve haber kupürü (Bölüm 5):** imar arşivinde gerçek nesne; kamera yaklaşır, sonra belge penceresi açılır. Okunur yazı yalnızca kaynaktakilerdir.
- **Dudak:** 22 karakterin hepsinde ağız biçimleri ve üst dişler var. Dudak, altyazıdaki satırın yazımına ve süresine göre oynar; susan kişininki oynamaz. Hece düzeyinde ses eşlemesi değildir, çünkü ses yoktur.
- **Ses yolu:** `assets/voice/` içinde satırın dosyası varsa oyun onu çalar, dudağı ve satır süresini ona uydurur. Geçici bir deneme sesiyle sınandı; deneme dosyası depoda yoktur.
- **Odalar:** 29 yeni model (`tools/3d/build_props7.py`), yağlı boya duvar çizgisi, kapılar, perdeler. Görev işaretleri ince halkaya çevrildi.
- **Referansı olmayan 40 nesne ve 8 karakter:** manifestten doğrulandı, tek tek görüldü, "Yorum" diye işaretlendi. Hatice'ye mutfak önlüğü eklendi.

**YOK / TERCİH**
- **Seslendirme yok.** Kayıt ya da lisansı doğrulanmış ses üretme yöntemi bulunamadı. Gereken 736 satır: depo kökündeki `SESLENDIRME_LISTESI.csv` (Godot `.csv` dosyasını çeviri sandığı için oyun klasörüne konmadı).
- Yeni eşyaların görünüşü yorumdur. Süs kapıları açılmaz.
- 9A ve 9B'nin ayrı kurulan odaları, 1. kat kovalamaca koridorları ve K2 bu turda değişmedi.
- Bölüm 2'de bir oyun kopyasının en yüksek bellek kullanımı 1471 MB'den 1607 MB'ye çıktı (başsız ölçüm).

**TEST:** bütün gruplar (`tools/run_tests.ps1`) bu oyun dosyalarıyla geçti; testlerden önceki ve sonraki dosya özeti aynı. İlk koşu bellek yetmediği için kalmıştı (aynı anda 12 oyun); betik artık tek oyunculu testleri boş belleğe göre açar, geçme koşulları gevşetilmedi. Betik, penceresi yarıda kapanan testi çıkış kodu 0 olduğu için geçmiş sayıyordu; artık bitiş satırı yoksa test kalır. Denenmedi: gerçek LAN/internet, `.exe`, düşük donanım, insan oynanışı, gerçek seslendirme.
