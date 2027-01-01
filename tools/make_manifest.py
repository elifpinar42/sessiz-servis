"""Asset manifest: reference folders (read-only) + what really exists in the game -> docs/VARLIK_MANIFESTI.md + docs/varlik_manifesti.json

python tools/make_manifest.py <Karakterler dir> <Objeler dir>

"done" is never typed by hand: an asset counts as modelled only if its GLB exists; triangles, clips and size are read from that file.
"""
import sys, os, re, json, struct, glob

REF_C, REF_O = sys.argv[1:3]
ROOT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "Oyun_Projesi")

ALIAS = {"CHR_VEYRA": "CHR_SILA", "CHR_KAEL": "CHR_ALP", "OBJ_DEFTER_VEYRA": "OBJ_DEFTER_SILA", "OBJ_DOSYA_VEYRA": "OBJ_DOSYA_SILA",
         "OBJ_HARITA_KAEL": "OBJ_HARITA_ALP", "OBJ_KAEL_TELEFON": "OBJ_ALP_TELEFON"}
SLICE = {  # game id: (files, where it is used in the playable game, known deviations)
    "CHR_SILA": (["assets/characters/sila.glb"], "Açılış planı, Hat planı, çağrı portresi (tüm bölümler)", "Yüzde yalnızca göz kırpma, hafif gülümseme ve kaygı var; dudak hareketi yok; birinci şahıs bedeni yok"),
    "CHR_ALP": (["assets/characters/alp.glb"], "Açılış planı, Hat planı, çağrı portresi, Final (oturan)", "Yüzde yalnızca göz kırpma, hafif gülümseme ve kaygı var; dudak hareketi yok; ceketin alt cepleri referansta yok"),
    "OBJ_DOLAP_PLAKA_3DUGME": (["assets/models/dolap_plaka_3dugme/dolap_plaka_3dugme.glb"], "9A dolabı: gövde, menteşeli kapak, 3 ayrı düğme; Yıl 1'de △ ve — aşınmış", ""),
    "OBJ_SERVIS_CIZELGE": (["assets/models/servis_cizelge/servis_cizelge.glb"], "9A ödülü, dolap rafı (Yıl 1)", ""),
    "OBJ_KAGIT_SEMBOL": (["assets/models/kagit_sembol/kagit_sembol.glb"], "9A ipucu, arşiv masası (Yıl 1)", "Referans kâğıda oyundaki şiir satırları eklendi"),
    "OBJ_DUVAR_TELEFONU_KOSE": (["assets/models/duvar_telefonu/duvar_telefonu.glb", "assets/models/duvar_telefonu/ahize.glb"], "Arşivdeki Hat noktası (tüm Hat sahneleri) + eldeki ahize", "Referans hemşire köşesi telefonudur; aynı model arşivde kullanılıyor"),
    "OBJ_ANAHTAR_216": (["assets/models/anahtar_216/anahtar_216.glb"], "9B, saatin arkasındaki kanca (Yıl 0)", "Oyunda 1,5 kat ölçekli; 214/216 yazılı künye oyun metninden eklendi"),
    # second batch
    "CHR_NURAY_DEMIRTAS": (["assets/characters/nuray.glb"], "9C'de yalnızca sesi (Yıl 0); Bölüm 1–4, 7, 8, 10, 13, 16, 19, 20", "Yüzde yalnızca göz kırpma, hafif gülümseme ve kaygı var; dudak hareketi yok; şakaklardaki kırlar referanstan daha az belirgin; kimlik kartında okunur yazı yok"),
    "CHR_ZEKI": (["assets/characters/zeki.glb"], "Bölüm 2, 10 (arşiv), 19 (hastane girişi)", "Yüzde yalnızca göz kırpma, hafif gülümseme ve kaygı var; dudak hareketi yok; saç referanstan biraz daha gür ve gri; kemer yeleğin altında kalıyor; kimlik kartında okunur yazı yok"),
    "CHR_BARIS": (["assets/characters/baris.glb"], "9C'de yalnızca sesi (Yıl 0); Bölüm 11 (K2), 12, 16, 18 (K2), 19 (giriş, K2)", "Yüzde yalnızca göz kırpma, hafif gülümseme ve kaygı var; dudak hareketi yok; ayakkabı aşınması hafif; kimlik kartında okunur yazı yok"),
    "OBJ_DUVAR_SAATI_HEMSIRE": (["assets/models/duvar_saati/duvar_saati.glb"], "9B, hemşire istasyonu duvarı (Yıl 0); kayınca kanca ve anahtar görünür. Yıl 0 koridorunda 9A ve 9C'de de asılı", "Akrep/yelkovan sabit (çalışmaz)"),
    "OBJ_YANGIN_TALIMAT_PANOSU": (["assets/models/yangin_panosu/yangin_panosu.glb"], "9B, aynı kanca (Yıl 1); kayınca bant izi ve ok görünür", "OYUN İÇİN YAZILMIŞ METİN: kaynak belgede madde metni yok. Boyut 40×60 cm dikey; referans önerisi 60×40 cm yatay tahliye planı. Dikey bırakıldı: C2 9B 'talimat panosu' diyor ve 60 cm boy kancayı, bant izini, oku ve gizli karonun yarısından fazlasını örtüyor"),
    "OBJ_INDEKS_SS0417": (["assets/models/indeks_kartlari/indeks_kartlari.glb"], "9C, arşiv indeks çekmecesi (Yıl 1); SS-0417 ve çeldirici SS-0471 ayrı kartlar, seçilince döner", "Ön yüzde yalnızca numara var: ayrıntı, bulmaca önceden çözülmesin diye arka yüzde"),
    "OBJ_NOT1": (["assets/models/not1_mektup/not1_mektup.glb"], "9B, Oda 214 dolabı (Yıl 1); arka tahta öne devrilince ardında görünür", "İmza kaynaktaki gibi \"— V.\" (C2:463)"),
    # priority props
    "OBJ_AMPUL_SAFAK": (["assets/models/ampul_safak/ampul_safak.glb"], "Bölüm 18: kasa çekmecesi, eldeki ampul, K2 hastaları", ""),
    "OBJ_KASA_6HANE": (["assets/models/kasa_6hane/kasa_6hane.glb"], "Başhekim odası (Bölüm 4, 8, 14, 17–19), bonsainin arkasında; kapı ve çekmece açılır", "Boya düz gri; çizik ve aşınma yok denecek kadar az"),
    "OBJ_ONAY_DEFTERI": (["assets/models/onay_defteri/onay_defteri.glb"], "Bölüm 18: çekmece açılınca masada", "Referans görseli yok; biçim üretim tercihidir"),
    "OBJ_YATAK_K2": (["assets/models/yatak_k2/yatak_k2.glb"], "K2, beş yatak (Bölüm 11, 12, 15, 16, 18, 19)", "Referans görseli yok; biçim üretim tercihidir"),
    "OBJ_MONITOR_K2": (["assets/models/monitor_k2/monitor_k2.glb"], "K2, yatak başları ve Bölüm 18 masası", "Referans görseli yok; biçim üretim tercihidir"),
    "OBJ_ANAHTARLIK_NURAY": (["assets/models/anahtarlik_nuray/anahtarlik_nuray.glb"], "Bölüm 16 (Aysel uzatır), Bölüm 18 (masada)", ""),
    "OBJ_KAYIT_CIHAZI": (["assets/models/kayit_cihazi/kayit_cihazi.glb"], "Başhekim masası (Bölüm 14, 17, 19); Ece eline alır", ""),
    "OBJ_KARTPOSTAL": (["assets/models/kartpostal/kartpostal.glb"], "Bölüm 19 (Sıla → Aysel → Alp), Bölüm 20 ve Final (K-17 taşı)", "Yazılar oyunun metninden; referanstaki İngilizce tabela ve adres kullanılmadı"),
    "OBJ_BONSAI": (["assets/models/bonsai/bonsai.glb"], "Başhekim odası", ""),
    "OBJ_FOTO_ILK_GRUP": (["assets/models/foto_ilk_grup/foto_ilk_grup.glb"], "Bölüm 18: masada, arka yüzü üstte", "Yalnızca arka yüz (\"İlk grup.\") görünür; kişilerin olduğu ön yüz yapılmadı"),
    "OBJ_FINCAN_IKI": (["assets/models/fincan/fincan.glb"], "Bölüm 19: Haluk içer", "Tek fincan; Bölüm 5'teki iki fincanlık sahnede kullanılmıyor"),
    # story batch
    "CHR_AYSEL": (["assets/characters/aysel.glb"], "Bölüm 2, 3, 4, 8, 14, 16, 18, 19, 20", "Hırka kolu ön kolda toplanır, ucunda fitilli manşet var. Kalan: kıvrımlar referanstan az, gevşek saç telleri yok. Yüzde yalnızca göz kırpma, hafif gülümseme ve kaygı var; dudak hareketi yok"),
    "CHR_CEMAL": (["assets/characters/cemal.glb"], "Bölüm 3, 17, 19", "Açık ceket, uzun kravat, kemer, düz paça ve ince kır bıyık yapıldı. Kalan: yüz referanstan genç; gömleğin üst kenarı yaka altında biraz görünür. Yüzde yalnızca göz kırpma, hafif gülümseme ve kaygı var; dudak hareketi yok"),
    "CHR_DEFNE": (["assets/characters/defne.glb"], "Bölüm 1", "Uzun gri etek, koyu çorap ve küt saç eklendi. Kalan: saç ortadan ayrık ve daha düz, üst yakalı gömlek (referansta yuvarlak yaka). Yüzde yalnızca göz kırpma, hafif gülümseme ve kaygı var; dudak hareketi yok"),
    "CHR_ECE_KARAMAN": (["assets/characters/ece.glb"], "Bölüm 1, 3, 10, 16, 19", "Açık blazer, örgü kazak, düz paça ve askılı kart yapıldı. Kalan: saç daha düz. Yüzde yalnızca göz kırpma, hafif gülümseme ve kaygı var; dudak hareketi yok"),
    "CHR_GUL": (["assets/characters/gul.glb"], "Bölüm 7", "At kuyruğu, yaka kartı ve siyah ayakkabı eklendi. Kalan: ayakkabı babet değil, kol biraz kısa. Yüzde yalnızca göz kırpma, hafif gülümseme ve kaygı var; dudak hareketi yok"),
    "CHR_HALUK_ERENSOY": (["assets/characters/haluk.glb"], "Bölüm 8, 14, 17, 19", "Cepte kalem var, önlük eteği otururken dizi izler. Kalan: pantolon kesimi referanstan dar, yüz daha genç. Yüzde yalnızca göz kırpma, hafif gülümseme ve kaygı var; dudak hareketi yok"),
    "CHR_NEHIR": (["assets/characters/nehir.glb"], "Bölüm 1, 2, 3, 4, 19", "Kot dokusu, dikiş ve yüze düşen bukleler yapıldı. Kalan: küçük farklar yaka ve ceket boyunda. Yüzde yalnızca göz kırpma, hafif gülümseme ve kaygı var; dudak hareketi yok"),
    "CHR_ORHAN": (["assets/characters/orhan.glb"], "Bölüm 1, 2, 4, 5, 8, 19", "Uzun kollu kahverengi hırka, ekose gömlek, dolgun kır sakal ve kahverengi ayakkabı eklendi. Kalan: terlik değil bağcıksız ayakkabı. Yüzde yalnızca göz kırpma, hafif gülümseme ve kaygı var; dudak hareketi yok"),
    "CHR_RIFAT": (["assets/characters/rifat.glb"], "Bölüm 7, 16, 19", "Düğmeli polo yaka, görünür fermuar ve daha iri gövde yapıldı. Kalan: polo yakasının ucu ceket yakasının yanından az taşar. Yüzde yalnızca göz kırpma, hafif gülümseme ve kaygı var; dudak hareketi yok"),
    # puzzle and staging props of chapters 10-17
    "OBJ_BARIS_GUNLUK": (["assets/models/baris_gunluk/baris_gunluk.glb"], "K2 masası", "Yazılar okunmayan çizgilerdir: kaynak defterin metnini vermez"),
    "OBJ_BOZUK_PARA": (["assets/models/bozuk_para/bozuk_para.glb"], "Bölüm 16: Sıla vidayı bununla söker", "Referans Amerikan dolarıdır; kaynak para birimini yazmaz, oyunda yalnızca \"1\" yazar"),
    "OBJ_BUTCE_SK": (["assets/models/butce_sk/butce_sk.glb"], "Bölüm 17: Cemal'in masası; bir satırı sarı işaretli", "Tablo sadeleştirildi, İngilizce metin alınmadı"),
    "OBJ_CERCEVE_SUKUN_2009": (["assets/models/cerceve_sukun_2009/cerceve_sukun_2009.glb"], "Başhekim odası duvarı; Bölüm 17'de yakından okunur", "Oyunda 1,7 kat büyük; kaynakta metni olmayan maddeler okunmaz çizgidir, süsleme daha sade"),
    "OBJ_DEFTER_SILA": (["assets/models/defter_sila/defter_sila.glb"], "Bölüm 10: Sıla'nın yatağında", "Yazılar okunmayan çizgidir; öteki bölümlerde defter yalnızca arayüzdedir"),
    "OBJ_DOLAP_ARKA_TAHTA": (["assets/models/dolap_arka_tahta/dolap_arka_tahta.glb"], "Bölüm 15: Oda 216, Alp yana çeker", "9B'deki dolap bundan ayrıdır, hâlâ kutu geometridir"),
    "OBJ_DOLAP_S": (["assets/models/dolap_s/dolap_s.glb"], "K2; Bölüm 15'te ŞAFAK etiketiyle", "Referanstan dar; boyası daha yıpranmış, üstte havalandırma yarığı var"),
    "OBJ_EFSANE_KAGIDI": (["assets/models/efsane_kagidi/efsane_kagidi.glb"], "Bölüm 15: mutfak dolabı kapağının içi; yalnızca Yıl 0", "Kumaş değil kâğıt"),
    "OBJ_HOCAM_DEFTERI": (["assets/models/hocam_defteri/hocam_defteri.glb"], "Bölüm 16: Nuray'ın masasının alt çekmecesi", "İngilizce metin alınmadı"),
    "OBJ_KAGIT_BARDAK": (["assets/models/kagit_bardak/kagit_bardak.glb"], "Bölüm 10: Sıla'nın ilacı", ""),
    "OBJ_KAPAK_V2144": (["assets/models/kapak_v2144/kapak_v2144.glb"], "Bölüm 10: Zeki düşürür", "Kenar yıpranması az"),
    "OBJ_KLASOR_MAVI_ETIKETLI": (["assets/models/klasor_mavi_etiketli/klasor_mavi_etiketli.glb"], "K2 kayıt odası: 22 klasör", "Hepsi aynı kalınlıkta; etiketlerde okunur yazı yok"),
    "OBJ_KOPRU_KAZIMA": (["assets/models/kopru_kazima/kopru_kazima.glb"], "Bölüm 15: Oda 216, dolabın arkasındaki duvar", "Referanstan sade; altında kaynağın notu yazılı"),
    "OBJ_KOPRU_NOT": (["assets/models/kopru_kazima/kopru_kazima.glb"], "Kazımanın altında, aynı model", "Ayrı kâğıt değildir; duvara kurşun kalemle yazılı üretildi"),
    "OBJ_PLASTIK_BARDAK_FINAL": (["assets/models/plastik_bardak_final/plastik_bardak_final.glb"], "Final: biri dolu biri boş iki bardak", "Referans görseli yok; biçim üretim tercihidir"),
    "OBJ_MANDAL_VIDA": (["assets/models/mandal_vida/mandal_vida.glb"], "Bölüm 16: terapi odasının balkon penceresi", "Referans görseli yok; biçim üretim tercihidir"),
    "OBJ_PANO_KAPI_YENI": (["assets/models/pano_kapi_yeni/pano_kapi_yeni.glb"], "Zemin kat koridoru (Bölüm 10, 11)", "Referans görseli yok; biçim üretim tercihidir"),
    "OBJ_POSTIT_SUCLAMAK": (["assets/models/postit_suclamak/postit_suclamak.glb"], "Bölüm 16: alt çekmece", "Referans görseli yok; biçim üretim tercihidir"),
    "OBJ_SOGUTUCU_SK9": (["assets/models/sogutucu_sk9/sogutucu_sk9.glb"], "K2 deposu (Bölüm 11, 15)", "Referans görseli yok; biçim üretim tercihidir"),
    "OBJ_SS0534": (["assets/models/ss0534/ss0534.glb"], "Bölüm 15: K2 kayıt odası masası", "Referans görseli yok; biçim üretim tercihidir"),
    "OBJ_TEPSI_MAVI": (["assets/models/tepsi_mavi/tepsi_mavi.glb"], "Bölüm 13 ve 15: mutfak tezgâhı (13'te boş mavi etiketli tepsi_duz)", "Referans görseli yok; biçim üretim tercihidir"),
    "OBJ_TUSTAKIM_4RENK": (["assets/models/tustakim_4renk/tustakim_4renk.glb"], "Bölüm 11: pano kapısının yanı; düğmelere basılır", "Referans görseli yok; biçim üretim tercihidir. Oyunda 3 kat büyük: düğmeler rahat seçilsin diye"),
    "OBJ_MINE_INDEKS": (["assets/models/mine_indeks/mine_indeks.glb"], "Bölüm 10: arşiv masası", "Referans görseli yok; biçim üretim tercihidir"),
    "OBJ_MINE_TABURCU": (["assets/models/mine_taburcu/mine_taburcu.glb"], "Bölüm 10: arşiv masası", "Referans görseli yok; biçim üretim tercihidir"),
    "OBJ_MUTFAK_DEFTER": (["assets/models/mutfak_defter/mutfak_defter.glb"], "Bölüm 15: mutfak tezgâhı", "Referans görseli yok; biçim üretim tercihidir"),
    "OBJ_YEDEK_ANAHTAR_BASHEKIM": (["assets/models/yedek_anahtar_bashekim/yedek_anahtar_bashekim.glb"], "Bölüm 17: Cemal uzatır", "Referans görseli yok; biçim üretim tercihidir"),
    # text-only scenes and close-up props (build_props4.py, build_props5.py)
    "OBJ_BILEKLIK": (["assets/models/bileklik_halka/bileklik_halka.glb", "assets/models/bileklik_cizgi/bileklik_cizgi.glb"], "Bölüm 2 (○) ve 3 (—): Sıla bandını kaldırınca yakından", "Ad ve barkod yok: yalnızca bandın iç yüzü görünür. Kişilerin bileğinde düz beyaz bant var"),
    "OBJ_YAPISKAN_HALKA": (["assets/models/bileklik_halka/bileklik_halka.glb"], "Bölüm 2: bandın altında, aynı model", "Referans görseli yok; biçim üretim tercihidir"),
    "OBJ_YAPISKAN_CIZGI": (["assets/models/bileklik_cizgi/bileklik_cizgi.glb"], "Bölüm 3: bandın altında, aynı model", "Referans görseli yok; biçim üretim tercihidir"),
    "OBJ_YAPISKAN_UCGEN": (["assets/models/cop_sepeti/cop_sepeti.glb"], "Bölüm 2: sepetin dibinde, aynı model; Orhan'la konuşmadan görünmez", "Referans görseli yok; biçim üretim tercihidir"),
    "OBJ_COP_SEPETI_BOS": (["assets/models/cop_sepeti/cop_sepeti.glb"], "Bölüm 2: Oda 216", "Torbanın kıvrımları daha sade"),
    "OBJ_ARABA_SESSIZ_SERVIS": (["assets/models/araba_servis/araba_servis.glb", "assets/models/battaniye/battaniye.glb"], "Bölüm 3: gece koridoru; battaniyeli, uyuyan hasta", "Sırt iki yastık (referansta tek parça); battaniye katlı değil, hastanın üstünde (C1 3.4)"),
    "OBJ_ALP_TELEFON": (["assets/models/alp_telefon/alp_telefon.glb"], "Alp'ın dairesi (masada); Bölüm 20: taşın yanında", "Ekranı boş; mesajlar ve çağrılar arayüzde"),
    "OBJ_ETIKET_SAFAK": (["assets/models/dolap_s/dolap_s.glb"], "Bölüm 15: K2'deki ince dolabın üstünde, aynı model", "Referansta yalnızca ŞAFAK yazar; oyunda kaynağın uzun metni de var"),
    "OBJ_BILEKLIK_FINAL": (["assets/characters/alp_hasta.glb"], "Final: Alp'ın bileğinde, karakter modelinin parçası", "Çıtçıtı ve delikleri yok, düz beyaz bant"),
    "OBJ_SAKSI_ILAC": (["assets/models/saksi_ilac/saksi_ilac.glb"], "Oda 212 pencere pervazı (Bölüm 8, 10, 13); 13'te kenarda hap", "Referans görseli yok; biçim üretim tercihidir"),
    "OBJ_NOT_NDEMIRTAS": (["assets/models/not_ndemirtas/not_ndemirtas.glb"], "Bölüm 13: Alp'ın yatağında", "Referans görseli yok; biçim üretim tercihidir"),
    "OBJ_TEMIZLIK_DOLABI": (["assets/models/temizlik_dolabi/temizlik_dolabi.glb"], "Zemin kat koridoru; Bölüm 11'de Sıla içine saklanır", "Referans görseli yok; biçim, boy ve yer üretim tercihidir"),
    # chapters 1-8 and 12 (build_props6.py)
    "OBJ_SS0417": (["assets/models/ss0417/ss0417.glb"], "Bölüm 12: K2 kayıt odası masası", "Referans görseli yok; biçim üretim tercihidir. Yalnızca seçim formu okunur; öteki sayfalar belge penceresinde"),
    "OBJ_SS0231": (["assets/models/ss0231/ss0231.glb"], "Bölüm 12: aynı masada", "Referans görseli yok; biçim üretim tercihidir. Kaynak 'yanındaki raflarda' der; okunsun diye masaya kondu"),
    "OBJ_SS0303": (["assets/models/ss0303/ss0303.glb"], "Bölüm 12: aynı masada", "Referans görseli yok; biçim üretim tercihidir. Kaynak 'yanındaki raflarda' der; okunsun diye masaya kondu"),
    "OBJ_MEZARLIK_KAYIT": (["assets/models/mezarlik_kayit/mezarlik_kayit.glb"], "Bölüm 12: aynı masada", "Referans görseli yok; biçim üretim tercihidir. K-14 ve K-15 adları okunmaz: kaynak vermez"),
    "OBJ_DOSYA_SILA": (["assets/models/dosya_sila/dosya_sila.glb"], "Bölüm 2: istasyon bankosu, kutular görüldükten sonra", "İngilizce metin alınmadı; kaynağın vermediği satırlar okunmaz çizgidir"),
    "OBJ_LEVHA_FIZIK_TEDAVI_KAPALI": (["assets/models/levha_fizik_tedavi/levha_fizik_tedavi.glb"], "Bölüm 3: zemin kat, boyası farklı duvar", "Referans görseli yok; biçim üretim tercihidir"),
    "OBJ_KART_ZK3": (["assets/models/kart_zk3/kart_zk3.glb"], "Bölüm 2: Zeki düşürür, kamera yaklaşır", "Barkod ve İngilizce yazı yok: kaynakta yalnızca ZK-3 okunur"),
    "OBJ_KOLI_MAVI": (["assets/models/koli_mavi/koli_mavi.glb", "assets/models/koli_arabasi/koli_arabasi.glb"], "Bölüm 2: Nuray'ın ittiği arabada sekiz koli (`koli_arabasi`)", "Referansta dört koli; etiket yazısı okunmaz"),
    "OBJ_YEMEK_ARABASI": (["assets/models/yemek_arabasi/yemek_arabasi.glb"], "Mutfak, yemekhane ve 9A arşivi", "Referans görseli yok; biçim üretim tercihidir"),
    "OBJ_GUN_SALONU_SAATI": (["assets/models/gun_salonu_saati/gun_salonu_saati.glb"], "Gün salonu; 9.33'ü gösterir", "Akrep ve yelkovan sabit; saniye ibresi yok"),
    "OBJ_ANKESORLU_TELEFON_BAHCE": (["assets/models/ankesorlu_telefon/ankesorlu_telefon.glb"], "Bahçe ve hastane kapısı; Yıl 1'de hoparlörü bantlı", "Referanstaki marka ve İngilizce yazılar yok; boya aşınması daha az"),
    "OBJ_BAKIMDA_KAGIT": (["assets/models/bakimda_kagit/bakimda_kagit.glb"], "Bölüm 8: 214'ün kapısı", "Kâğıt referanstan düz"),
    "OBJ_POSTIT_YARIM": (["assets/models/postit_yarim/postit_yarim.glb"], "Bölüm 7: resepsiyon", "Referans görseli yok; biçim üretim tercihidir"),
    "OBJ_RESIM_KOPRU": (["assets/models/resim_kopru/resim_kopru.glb"], "Bölüm 1: gün salonu masası; oyuncu çizince ev eklenir", "Referans görseli yok; biçim üretim tercihidir"),
    "OBJ_TAKVIM_ODA214": (["assets/models/takvim_oda214/takvim_oda214.glb"], "Bölüm 1: Oda 214 duvarı", "Referans görseli yok; biçim üretim tercihidir. Kaynak hangi günlerin işaretli olduğunu yazmaz; C2 9'daki çizelge gibi pazartesi ve perşembe seçildi"),
    "OBJ_KROKI_SAHIL": (["assets/models/kroki_sahil/kroki_sahil.glb"], "Oda 214, yatağın başı (Yıl 0)", "Referans görseli yok; biçim üretim tercihidir"),
    "OBJ_HARITA_ALP": (["assets/models/harita_alp/harita_alp.glb"], "Bölüm 1, 2, 4: Alp'ın masası", "Uydurma bir kıyı: gerçek harita kullanılmadı"),
    "OBJ_PLAN_HASTANE": (["assets/models/plan_hastane/plan_hastane.glb"], "Bölüm 2, 3: imar arşivi masası", "Referans görseli yok; biçim üretim tercihidir. Koridor ölçek çizgisine göre 24 m çizildi"),
    "OBJ_PLAN_FARKI": (["assets/models/plan_farki/plan_farki.glb"], "Bölüm 3: fark bulununca masada", "Referans görseli yok; biçim üretim tercihidir"),
    "OBJ_RUHSAT": (["assets/models/ruhsat/ruhsat.glb"], "Bölüm 2, 3: imar arşivi rafı", "Referans görseli yok; biçim üretim tercihidir"),
    "OBJ_TELEFON_KARTI": (["assets/models/telefon_karti/telefon_karti.glb"], "Bölüm 3, 4: ankesörlü telefonun rafı", "Referans görseli yok; biçim üretim tercihidir"),
    "OBJ_ZEMIN_KARO": (["assets/models/zemin_karo/zemin_karo.glb"], "Zemin kat koridoru: 56 sıra, 280 karo", "Referans görseli yok; biçim üretim tercihidir"),
}
EXTRA = [("hatice", "Hatice; mutfak önlüğü eklendi"), ("meltem", "Meltem"), ("tuna", "Tuna; ayrıca Bölüm 19'daki Denetçi, Nuray'a eşlik eden görevli ve sağlık ekibinden biri"), ("gorevli", "Final Görevlisi; ayrıca Bölüm 19'daki Doktor ve sağlık ekibinden ikisi (maskeli)"), ("hemsire", "Final Hemşiresi"),
         ("alp_hasta", "Final: Alp, hastane kıyafeti ve bileklik"), ("hasta_k", "K2 hastası"), ("hasta_e", "K2 hastası")]  # no reference folder
# scenes per character come from Belgeler/H1-H2 (SCN blocks that name them)
CHR_SCN = {
    "CHR_AYSEL": "02_02 03_04 03_05 04_04 08_03 14_03 16_06 19_01 19_04 19_05 20_02 20_04", "CHR_BARIS": "02_04 09C 11_03 12_04 16_06 18_03 18_04 20_04",
    "CHR_CEMAL": "03_07 17_01 20_04", "CHR_DEFNE": "01_03 02_01 02_02 12_02 15_02 20_01 20_04", "CHR_ECE_KARAMAN": "01_04 03_06 10_03 16_02 16_03 20_04",
    "CHR_GUL": "07_02 20_04", "CHR_HALUK_ERENSOY": "08_01 13_02 17_02 17_04 19_02 20_04", "CHR_NEHIR": "01_01 01_03 02_01 03_02 03_04 04_05 19_04 20_04",
    "CHR_NURAY_DEMIRTAS": "01_02 02_02 02_04 02_05 03_04 04_04 04_05 07_03 08_02 09C 10_06 13_02 16_04 16_06 19_03 20_02 20_04",
    "CHR_ORHAN": "01_03 02_03 04_02 08_04 19_03 19_04 20_04", "CHR_RIFAT": "07_03 16_06 19_01 20_04", "CHR_ZEKI": "02_04 09A 10_04 19_01 20_04",
    "CHR_SILA": "tüm bölümler", "CHR_ALP": "tüm bölümler + Final"}
CHR_WAVE = {"CHR_NURAY_DEMIRTAS": 1, "CHR_ZEKI": 1, "CHR_BARIS": 1, "CHR_HALUK_ERENSOY": 2, "CHR_ECE_KARAMAN": 2, "CHR_AYSEL": 2}
BATCH2 = {"CHR_NURAY_DEMIRTAS", "CHR_ZEKI", "CHR_BARIS", "OBJ_DUVAR_SAATI_HEMSIRE", "OBJ_YANGIN_TALIMAT_PANOSU", "OBJ_INDEKS_SS0417", "OBJ_NOT1",
          "OBJ_AMPUL_SAFAK", "OBJ_KASA_6HANE", "OBJ_ONAY_DEFTERI", "OBJ_YATAK_K2", "OBJ_MONITOR_K2", "OBJ_ANAHTARLIK_NURAY", "OBJ_KAYIT_CIHAZI", "OBJ_KARTPOSTAL", "OBJ_BONSAI", "OBJ_FOTO_ILK_GRUP", "OBJ_FINCAN_IKI"} | {k for k in SLICE if k.startswith("OBJ_")} - {"OBJ_DOLAP_PLAKA_3DUGME", "OBJ_SERVIS_CIZELGE", "OBJ_KAGIT_SEMBOL", "OBJ_DUVAR_TELEFONU_KOSE", "OBJ_ANAHTAR_216"}
WAVE = {0: "Dikey dilim", 1: "Bölüm 9 sahnelerini tamamlayanlar", 2: "Bölüm 10–20 + Final, öncelikli", 3: "Bölüm 10–20 + Final, diğer", 4: "Yalnızca Bölüm 0–8'de geçenler"}


def glb_info(p):
    b = open(p, "rb").read()
    n = struct.unpack("<I", b[12:16])[0]
    j = json.loads(b[20:20 + n])
    used = [nd["mesh"] for nd in j["nodes"] if "mesh" in nd]
    tris = sum(j["accessors"][pr["indices"]]["count"] // 3 for m in used for pr in j["meshes"][m]["primitives"])
    return {"tris": tris, "mb": round(len(b) / 1e6, 2), "clips": [a["name"] for a in j.get("animations", [])], "bones": len(j["skins"][0]["joints"]) if j.get("skins") else 0}


def chapters(src):
    c = {int(x) for x in re.findall(r"SCN_(\d\d)", src)} | {int(x) for x in re.findall(r"(\d+)\.\d", src)} | {9 for _ in re.findall(r"9[ABC]", src)}
    if "Final" in src or "SCN_F" in src:
        c.add(21)
    return sorted(c)


rows = []
for kind, ref in (("character", REF_C), ("object", REF_O)):
    for d in sorted(os.listdir(ref)):
        mp = os.path.join(ref, d, "meta.json")
        if not os.path.exists(mp):
            continue
        m = json.load(open(mp, encoding="utf-8-sig"))
        gid = ALIAS.get(d, d)
        pngs = glob.glob(os.path.join(ref, d, "**", "*.png"), recursive=True)
        files, use, dev = SLICE.get(gid, ([], "", ""))
        if not pngs:                                         # no picture: the look comes from the written description
            dev = ("**Yorum**, referans görseli yok. " + re.sub(r"^Referans görseli yok(; biçim[^.]* üretim tercihidir)?[.;]? ?", "", dev)).strip()
        ok = bool(files) and all(os.path.exists(os.path.join(ROOT, f)) for f in files)
        name = m.get("name", d).replace("Veyra", "Sıla").replace("Kael", "Alp")
        if kind == "character":
            scn = CHR_SCN[gid]
            wave = 0 if gid in SLICE and gid not in BATCH2 else CHR_WAVE.get(gid, 3)
            prio = "hero" if wave < 3 else "normal"
            tgt = files or ["assets/characters/%s.glb" % gid[4:].lower()]
            method = "3d_model + rig"
        else:
            scn = m["source"]
            ch = chapters(scn)
            prio, method = m["priority"], m["build_method"]
            wave = 0 if gid in SLICE and gid not in BATCH2 else 1 if 9 in ch else 4 if ch and max(ch) < 9 else 2 if prio == "hero" else 3
            low = gid[4:].lower()
            tgt = files or ["assets/models/%s/%s.glb" % (low, low)]
        rows.append({"id": gid, "ref_id": d, "kind": kind, "name": name, "scenes": scn, "priority": prio, "method": method, "wave": wave,
                     "ref_images": len(pngs), "model": "in_game" if ok else "missing", "target": tgt, "used_in_game": use, "deviations": dev,
                     "facts": {f: glb_info(os.path.join(ROOT, f)) for f in files} if ok else {}})

rows.sort(key=lambda r: (r["wave"], {"hero": 0, "normal": 1, "background": 2}[r["priority"]], r["kind"], r["id"]))
os.makedirs(os.path.join(ROOT, "docs"), exist_ok=True)
json.dump({"note": "generated by tools/make_manifest.py; ref_id = folder name in the reference set, id = canonical in-game id", "alias": ALIAS, "assets": rows},
          open(os.path.join(ROOT, "docs", "varlik_manifesti.json"), "w", encoding="utf-8", newline="\n"), ensure_ascii=False, indent=1)

done = [r for r in rows if r["model"] == "in_game"]
nc, no = sum(r["kind"] == "character" for r in rows), sum(r["kind"] == "object" for r in rows)
o = ["# Varlık manifesti", "",
     "`tools/make_manifest.py` tarafından üretilir; elle düzenlemeyin. Makinece okunur hali: `varlik_manifesti.json`.", "",
     "- **Karakter:** %d referans, **%d** modeli oyunda." % (nc, sum(r["kind"] == "character" for r in done)),
     "- **Obje:** %d referans, **%d** modeli oyunda. %d objenin referans görseli yok (yalnızca `object.md`)." % (no, sum(r["kind"] == "object" for r in done), sum(r["kind"] == "object" and not r["ref_images"] for r in rows)),
     "- \"Model: YOK\" olan hiçbir varlık üretilmedi. Hedef yol, model yapıldığında konacağı yerdir.",
     "- Referans görselleri 3B model değildir ve depoya kopyalanmadı.", "",
     "## Kimlik eşlemesi", "", "Referans klasörleri eski adları taşır. Klasör kimliği korunur, oyunda ve depoda sağdaki kimlik kullanılır.", "",
     "| Referans kimliği | Oyun kimliği |", "|---|---|"] + ["| `%s` | `%s` |" % kv for kv in ALIAS.items()]
o += ["", "## Oyundaki modeller", "", "| Kimlik | Nerede | Üçgen | Boyut | Animasyon | Referanstan sapma |", "|---|---|---|---|---|---|"]
for r in done:
    f = list(r["facts"].values())
    o.append("| `%s` | %s | %s | %.2f MB | %s | %s |" % (r["id"], r["used_in_game"], format(sum(x["tris"] for x in f), ",").replace(",", "."), sum(x["mb"] for x in f), ", ".join(f[0]["clips"]) or "–", r["deviations"] or "–"))
o += ["", "## Referans klasörü olmayan nesneler", "", "**Yorum:** referans görseli yok; biçimleri yazılı tariften ve `GORSEL_YON.md` kurallarından türetildi.", "", "| Dosya | Nerede | Üçgen | Boyut |", "|---|---|---|---|"]
for f, who in (("sedye", "Bölüm 19: üç sedye"), ("palto", "Bölüm 19: Haluk'un kolunda, Aysel'in Alp'a verdiği palto"),
               ("fotokopi", "Bölüm 10: Ece'nin başında durduğu fotokopi makinesi"), ("cekmeceli_dolap", "Bölüm 16: Nuray'ın çekmeceleri"), ("taburcu_bos", "Bölüm 16: üst çekmecedeki boş formlar"),
               ("odeme_emri", "Bölüm 17: Cemal'in masasındaki ikinci kâğıt"), ("tepsi_duz", "Bölüm 13 ve 15: adı yazılmamış mavi etiketli tepsiler"), ("klasor_duz", "Bölüm 3: Ece'nin ceketine sakladığı klasör"),
               ("hap", "Bölüm 13: saksıdaki hap"), ("kasik", "Bölüm 13: Alp'ın çorba kaşığı"), ("kaktus", "Bölüm 16: Nuray'ın masası"), ("foto_genc_nuray", "Bölüm 16: Nuray'ın duvarındaki gençlik fotoğrafı"), ("takvim_kasim", "Bölüm 8: Oda 212 duvarı"), ("takvim_aralik", "Bölüm 5: Alp'ın dairesi; 14 Aralık işaretsiz"),
               ("bilgisayar", "Bölüm 2: imar arşivi masası; ekranda gece vardiyası ilanları (etkileşimli)"),
               ("haber_kupuru", "Bölüm 5: imar arşivi masası (etkileşimli)"),
               ("hasta_yatagi", "Oda 209, 212, 214, 216, Final ve Alp'ın dairesi"),
               ("komodin", "Hasta odaları"),
               ("masa_salon", "Gün salonu"),
               ("masa_yemekhane", "Yemekhane"),
               ("koltuk", "Dinlenme köşesi, terapi odası, gün salonu"),
               ("radyator", "Pencere altları"),
               ("perde", "Pencereler"),
               ("hali", "Terapi, başhemşire, gün salonu, daire"),
               ("kapi_oda", "Oda kapıları (açılmaz)"),
               ("kapi_metal", "3-B, giriş ve teknik kapılar (açılmaz)"),
               ("banko_istasyon", "Hemşire istasyonu"),
               ("banko_giris", "Hastane girişi"),
               ("tezgah_mutfak", "Mutfak"),
               ("tezgah_servis", "Yemekhane"),
               ("tezgah_istasyon", "Hemşire istasyonu"),
               ("tezgah_daire", "Alp'ın dairesi"),
               ("ocak", "Mutfak"),
               ("dosya_dolabi", "Bürolar ve arşiv"),
               ("pano_mantar", "Giriş, istasyon, yemekhane, terapi"),
               ("bank_koridor", "1. kat koridoru, Bölüm 14"),
               ("bank_bahce", "Bahçe"),
               ("agac", "Bahçe, hastane kapısı"),
               ("su_deposu", "Bahçede uzakta"),
               ("cesme", "Bahçe"),
               ("korkuluk", "Merdiven"),
               ("menfez", "Koridor, mutfak, yemekhane"),
               ("elektrik_anahtari", "Oda kapılarının yanı")):
    i = glb_info(os.path.join(ROOT, "assets", "models", f, f + ".glb"))
    o.append("| `assets/models/%s/%s.glb` | %s | %s | %.2f MB |" % (f, f, who, format(i["tris"], ",").replace(",", "."), i["mb"]))
o += ["", "## Referans klasörü olmayan karakter modelleri", "", "**Yorum:** referans görseli yok; görünüşleri yazılı rolden ve `GORSEL_YON.md` kurallarından türetildi.", "", "| Dosya | Kim | Üçgen | Boyut |", "|---|---|---|---|"]
for f, who in EXTRA:
    i = glb_info(os.path.join(ROOT, "assets", "characters", f + ".glb"))
    o.append("| `assets/characters/%s.glb` | %s | %s | %.2f MB |" % (f, who, format(i["tris"], ",").replace(",", "."), i["mb"]))
for w in range(0, 5):
    o += ["", "## Dalga %d — %s" % (w, WAVE[w]), "", "| Kimlik | Ad | Sahne / kaynak | Öncelik | Yöntem | Ref. görsel | Model | Hedef yol |", "|---|---|---|---|---|---|---|---|"]
    for r in [r for r in rows if r["wave"] == w]:
        o.append("| `%s` | %s | %s | %s | %s | %s | %s | %s |" % (r["id"], r["name"].replace("|", "/"), r["scenes"], r["priority"], r["method"], r["ref_images"] or "yok",
                                                                   "**oyunda**" if r["model"] == "in_game" else "YOK", "<br>".join("`%s`" % t for t in r["target"])))
open(os.path.join(ROOT, "docs", "VARLIK_MANIFESTI.md"), "w", encoding="utf-8", newline="\n").write("\n".join(o) + "\n")
print(nc, no, "in game:", [(r["id"], r["facts"]) for r in done])
print({w: sum(r["wave"] == w for r in rows) for w in WAVE})
