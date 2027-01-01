# Varlik kaynaklari ve lisanslar

Asagida ayrica belirtilenler disindaki 3B modeller ve PBR dokular **Poly Haven** (https://polyhaven.com) kaynaklidir ve **CC0 (Kamu Malı)** lisanslidir.
Indirme tarihi: 2026-12-20. Cozunurluk: 1k. API: https://api.polyhaven.com

## Modeller (assets/models)
steel_frame_shelves_01, steel_frame_shelves_02, vintage_cabinet_01, metal_office_desk, korean_public_payphone_01,
clipboard, binder_notebook, office_notepads, stationery_supplies, mounted_fluorescent_lights, wheelchair_01,
industrial_storage_cart, painted_wooden_chair_01, metal_stool_01, fire_alarm, cardboard_box_01,
metal_trash_can, desk_lamp_arm_01, worn_metal_rack, vintage_wooden_drawer_01, potted_plant_02, security_camera_01,
standing_chalkboard_01, medical_box

## Dokular (assets/textures)
old_linoleum_flooring_01, painted_plaster_wall, worn_plaster_wall, ceiling_interior, concrete_floor_worn_001,
peeling_painted_wall, green_metal_rust, metal_plate, old_wooden_floor_01

## Ses
Hazir ses dosyasi KULLANILMADI, seslendirme yok (neden ve gereken kayitlar: `docs/KARARLAR_VE_PLAN.md`, depo kokunde `SESLENDIRME_LISTESI.csv`). Ortam uğultusu, adim ve etkilesim sesleri kodla uretilmis basit sentetik seslerdir.

## Bu oyun icin uretilen modeller
dolap_plaka_3dugme, servis_cizelge, kagit_sembol, duvar_telefonu (+ ahize), anahtar_216,
duvar_saati, yangin_panosu, indeks_kartlari, not1_mektup
Ikinci grup (`tools/3d/build_props2.py`, `tools/3d/make_documents2.ps1`): ampul_safak, kasa_6hane, onay_defteri, yatak_k2,
monitor_k2, sedye, kartpostal, kayit_cihazi, bonsai, anahtarlik_nuray, foto_ilk_grup, fincan, palto. Sifirdan uretildi; dis varlik, indirilen model ya da referans fotografi icermez.
Ucuncu grup (`tools/3d/build_props3.py`, `tools/3d/make_documents3.ps1`): hocam_defteri, mutfak_defter, defter_sila, baris_gunluk, postit_suclamak,
taburcu_bos, mine_taburcu, mine_indeks, butce_sk, odeme_emri, kapak_v2144, ss0534, klasor_mavi_etiketli, kopru_kazima, efsane_kagidi, cerceve_sukun_2009,
tepsi_mavi, tepsi_duz, yedek_anahtar_bashekim, bozuk_para, mandal_vida, kagit_bardak, plastik_bardak_final, cekmeceli_dolap, dolap_arka_tahta, dolap_s,
sogutucu_sk9, pano_kapi_yeni, tustakim_4renk, fotokopi. Sifirdan uretildi; dis varlik, indirilen model ya da referans fotografi icermez.
Dorduncu grup (`tools/3d/build_props4.py`, `tools/3d/render_foto.py`, `tools/3d/make_documents3.ps1`): klasor_duz, temizlik_dolabi, saksi_ilac, hap, kaktus, kasik, not_ndemirtas,
foto_genc_nuray (cercedeki resim oyunun kendi karakter modellerinden alinmis bir goruntudur). Sifirdan uretildi; dis varlik ya da referans fotografi icermez.
Besinci grup (`tools/3d/build_props5.py`, `tools/3d/render_manzara.py`): bileklik_halka, bileklik_cizgi, araba_servis, battaniye, cop_sepeti, alp_telefon ve
pencere manzarasi (assets/textures/manzara/manzara.jpg). Sifirdan uretildi; dis varlik ya da referans fotografi icermez.
Altinci grup (`tools/3d/build_props6.py`, `tools/3d/make_documents6.py`): ss0417, ss0231, ss0303, mezarlik_kayit, dosya_sila, ruhsat, levha_fizik_tedavi,
kart_zk3, telefon_karti, koli_mavi, koli_arabasi, yemek_arabasi, gun_salonu_saati, ankesorlu_telefon, bakimda_kagit, postit_yarim, resim_kopru, zemin_karo,
harita_alp, kroki_sahil, takvim_oda214, takvim_kasim, takvim_aralik, plan_hastane, plan_farki. Sifirdan uretildi; gercek harita, dis varlik ya da referans fotografi icermez.
Yedinci grup (`tools/3d/build_props7.py`, `tools/3d/make_documents7.py`): bilgisayar, haber_kupuru, hali, hasta_yatagi, komodin, masa_salon, masa_yemekhane, koltuk, radyator,
kapi_oda, kapi_metal, banko_istasyon, banko_giris, tezgah_mutfak, tezgah_servis, tezgah_istasyon, tezgah_daire, ocak, bank_bahce, bank_koridor, agac, su_deposu, cesme, perde,
dosya_dolabi, pano_mantar, korkuluk, menfez, elektrik_anahtari. Sifirdan uretildi; indirilen model, doku ya da referans fotografi icermez. Gorunusleri yorumdur.
Hatice'nin mutfak onlugu (`tools/3d/add_apron.py`) de sifirdan uretildi.
korean_public_payphone_01 artik hicbir sahnede kullanilmiyor; depoda duruyor.
Geometri ve dokular `tools/3d/build_props.py` ve `tools/3d/make_documents.py` ile sifirdan uretildi; dis varlik icermez.
Yazilar Windows yazi tipleriyle dizilip geometriye/dokuya cevrildi (Arial Bold, Courier New, Segoe Print/Script); yazi tipi dosyasi dagitilmaz.
Referans fotograflari yalnizca tasarim kaynagidir, depoda ve dokularda yer almaz.

## Karakterler (assets/characters)
Bu klasordeki butun .glb dosyalari: `tools/3d/build_character.py` (ve `npc_specs.py`) ile, MPFB 2.0 (MakeHuman) temel insan modeli uzerine kuruldu.
MakeHuman temel mesh, hedefler ve asagidaki varliklar **CC0**'dir (http://www.makehumancommunity.org):
- MakeHuman sistem varliklari: young_caucasian_female/male, middleage_caucasian_female,
  old_caucasian_female/male deri, high-poly goz, eyelashes01, eyebrow001, eyebrow009,
  female_elegantsuit01, male_casualsuit02, male_casualsuit03, male_casualsuit05, male_elegantsuit01 (Haluk, Cemal, Ece), shoes01, shoes02, shoes03, shoes04
- MRT (toigo): toigo_fisherman_sweater, toigo_wool_pants
- Topluluk giysileri: namuhekam_male_polo_shirt (Nuray formasi), elvs_crude_t-shirt_male (Baris formasi)
Sac (at kuyrugu, kut sac, sakal, biyik), beyaz onluk, hirkalar, etek, bogazli yaka, telsiz, bileklik, saat, gozluk, kimlik kartlari, anahtarlik, eldiven, kapuson, cepler, dugmeler, kumas renkleri ve animasyonlar bu oyun icin uretildi. MPFB'nin kendisi (GPL) dagitilmaz.
Ust disler: MakeHuman teeth_base (CC0; lisans dosyanin basinda yazili, Eylul 2020 surumu).
Goz kirpma, gulumseme, kaygi ve dudak (agiz, yuvar) bicim hedefleri (`tools/3d/add_face_morphs.py`) MPFB ile gelen MakeHuman yuz birimlerinden (CC0) hesaplandi.
