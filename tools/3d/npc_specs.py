"""Supporting cast for build_character.py: base build + differences.

The story files (Belgeler/B, C1-C4) give ages and roles for these people but almost no looks; clothes, hair and colours
follow the reference sheets in Karakterler where one exists, faces and everything else are production choices, not canon. Blink targets close the eyes of the sleeping K2 patients.
"""
import os

KEYS = "anahtarlik"
CARD = ("yaka_karti", "makara", "askim")
HOOD = ("Baris_Kapson", "Baris_Ip")
LAB = CARD + HOOD + ("eldiven", "Baris_Kargo", "Baris_Kapak")
YF, YM = "skins/young_caucasian_female/young_caucasian_female.mhmat", "skins/young_caucasian_male/young_caucasian_male.mhmat"
MF, MM = "skins/middleage_caucasian_female/x.mhmat", "skins/middleage_caucasian_male/x.mhmat"
OM = "skins/old_caucasian_male/x.mhmat"
SLEEP = {} if os.environ.get("SS_AWAKE") else {"eyeBlinkLeft": 1.0, "eyeBlinkRight": 1.0}    # open-eyed build for add_wake_morph.py


def m(g, age, weight, height, muscle=0.4, prop=0.5):
    return dict(gender=g, age=age, muscle=muscle, weight=weight, proportions=prop, height=height)


NPCS = {
    # nurses and staff (tunic build)
    "aysel": dict(base="nuray", drop=(KEYS, "Nuray_CepG"), hirka=(0.055, 0.065, 0.120), spec=dict(kuyruk=(-0.005, 0.27, 0.15), macro=m(0.0, 0.70, 0.57, 0.47), skin=MF, skin_mix=None, skin_tint=(0.95, 0.87, 0.79), c1=(0.50, 0.63, 0.84), c2=(0.13, 0.15, 0.23),
        face={"head-round": 0.45, "nose-scale-vert-incr": 0.1, "mouth-angles-down": 0.35, "eyebrows-angle-up": 0.6, "l-eye-bag-incr": 0.65, "r-eye-bag-incr": 0.65, "l-cheek-volume-incr": 0.2, "r-cheek-volume-incr": 0.2},
        hair=(0.10, 0.075, 0.062), scalp=(0.085, 0.066, 0.056), silver=(0.02, 0.03, 0.03, 0.04, 0.05, 0.05, 0.3, 0.35))),
    "hemsire": dict(base="nuray", clips=("bend",), drop=(KEYS,), spec=dict(macro=m(0.0, 0.56, 0.45, 0.53), skin=YF, skin_mix=None, skin_tint=(0.97, 0.90, 0.83), c1=(0.80, 0.82, 0.82),
        face={"head-oval": 0.6, "nose-width1-decr": 0.3, "mouth-angles-up": 0.35, "l-cheek-bones-incr": 0.2, "r-cheek-bones-incr": 0.2},
        hair=(0.27, 0.185, 0.12), scalp=(0.22, 0.155, 0.11), silver=(0,) * 8)),
    "meltem": dict(base="nuray", drop=(KEYS,), spec=dict(macro=m(0.0, 0.50, 0.47, 0.50), skin=YF, skin_mix=None, skin_tint=(0.98, 0.90, 0.82), c1=(0.70, 0.60, 0.66),
        face={"head-round": 0.35, "mouth-angles-up": 0.3, "nose-point-width-decr": 0.3, "l-eye-scale-incr": 0.2, "r-eye-scale-incr": 0.2}, hair=(0.30, 0.19, 0.115), scalp=(0.24, 0.16, 0.10), silver=(0,) * 8)),
    "hatice": dict(base="nuray", drop=(KEYS,) + CARD, spec=dict(macro=m(0.0, 0.76, 0.74, 0.44), skin=MF, skin_tint=(0.95, 0.85, 0.76), c1=(0.86, 0.84, 0.79),
        face={"head-round": 0.7, "l-cheek-volume-incr": 0.45, "r-cheek-volume-incr": 0.45, "mouth-angles-up": 0.5, "neck-double-incr": 0.4, "nose-width1-decr": 0.0}, hair=(0.12, 0.09, 0.075), scalp=(0.10, 0.078, 0.066))),
    # cardigan build
    "ece": dict(base="sila", build="suit", drop=("bileklik",), spec=dict(blazer=True, acik=0.050, paca=0.080, gozluk=True, kut=0.118, dalga=0.35, shoes="clothes/shoes03/shoes03.mhclo", shoe=(1.0, (0.55, 0.55, 0.56)), macro=m(0.0, 0.60, 0.42, 0.55, prop=0.6), skin=MF, skin_tint=(0.98, 0.90, 0.82), c1=(0.055, 0.135, 0.145), pantolon=(0.075, 0.075, 0.08), c3=(0.42, 0.42, 0.43),
        face={"head-rectangular": 0.25, "nose-hump-incr": 0.15, "nose-scale-vert-incr": 0.25, "chin-prominent-incr": 0.2, "l-cheek-bones-incr": 0.35, "r-cheek-bones-incr": 0.35}, hair=(0.115, 0.075, 0.055), scalp=(0.10, 0.068, 0.052))),
    "gul": dict(base="sila", hair_as="nuray", drop=("bileklik",), kart=True, spec=dict(kuyruk=(0.005, 0.30, 0.20), silver=(0,) * 8, shoes="clothes/shoes03/shoes03.mhclo", shoe=(1.0, (0.55, 0.55, 0.56)), macro=m(0.0, 0.57, 0.50, 0.49), skin=YF, skin_tint=(0.97, 0.89, 0.80), c1=(0.92, 0.88, 0.80), c2=(0.12, 0.13, 0.20), c3=(0.74, 0.33, 0.31),
        face={"head-oval": 0.6, "mouth-angles-up": 0.4, "l-cheek-volume-incr": 0.2, "r-cheek-volume-incr": 0.2}, hair=(0.17, 0.115, 0.085), scalp=(0.145, 0.10, 0.075))),
    "nehir": dict(base="sila", build="alp", hair_as="nuray", spec=dict(kot=True, bukle=True, kuyruk=(0.070, 0.30, 1.0), silver=(0,) * 8, shoes="clothes/shoes02/shoes02.mhclo", shoe=(None, (0.84, 0.83, 0.80)), macro=m(0.0, 0.51, 0.40, 0.46, prop=0.55), skin=YF, skin_tint=(0.94, 0.85, 0.76), c1=(0.80, 0.56, 0.17), c2=(0.085, 0.105, 0.155), c3=(0.205, 0.265, 0.335), ao=0.12,
        face={"head-rectangular": 0.2, "nose-point-width-decr": 0.3, "mouth-upperlip-volume-decr": 0.2, "eyebrows-trans-down": 0.3, "l-eye-bag-incr": 0.2, "r-eye-bag-incr": 0.2}, hair=(0.15, 0.10, 0.075), scalp=(0.125, 0.085, 0.065))),
    "defne": dict(base="sila", seed=11, etek=True, spec=dict(kut=0.128, dalga=0.7, shoes="clothes/shoes03/shoes03.mhclo", shoe=(1.0, (0.55, 0.55, 0.56)), macro=m(0.0, 0.47, 0.38, 0.45, prop=0.6), skin=YF, skin_tint=(1.0, 0.91, 0.84), c1=(0.90, 0.87, 0.81), c2=(0.33, 0.33, 0.34), c3=(0.34, 0.10, 0.13),
        face={"head-round": 0.5, "mouth-angles-up": 0.5, "l-eye-scale-incr": 0.35, "r-eye-scale-incr": 0.35, "nose-scale-vert-incr": 0.0}, hair=(0.30, 0.14, 0.095), scalp=(0.24, 0.12, 0.085))),
    # vest build
    "orhan": dict(base="zeki", drop=("gozluk",) + CARD, bileklik=True, hirka=(0.225, 0.150, 0.105), spec=dict(ekose=(0.55, 0.34, 0.22), sakal_boy=0.017, shoes="clothes/shoes03/shoes03.mhclo", shoe=(None, (0.30, 0.215, 0.16)), macro=m(1.0, 0.93, 0.42, 0.46, 0.33, 0.45), skin=OM, skin_tint=(0.93, 0.87, 0.81), c1=(0.31, 0.205, 0.145), c1b=(0.27, 0.18, 0.125), c2=(0.155, 0.155, 0.16), c3=(0.33, 0.35, 0.42), c3b=(0.50, 0.43, 0.38),
        face={"head-oval": 0.4, "nose-point-down": 0.4, "l-eye-bag-incr": 0.7, "r-eye-bag-incr": 0.7, "mouth-laugh-lines-in": 0.6, "eyebrows-angle-up": 0.3}, hair=(0.42, 0.40, 0.385), scalp=(0.42, 0.37, 0.34), beard=(0.8, (0.52, 0.50, 0.48)), silver=(0.95,) * 8, silver_col=(0.62, 0.61, 0.59))),
    "haluk": dict(base="zeki", build="suit", drop=CARD, spec=dict(coat=(0.84, 0.85, 0.87), gozluk=True, kravat=(0.06, 0.08, 0.16), shoes="clothes/shoes03/shoes03.mhclo", shoe=(1.0, (0.55, 0.55, 0.56)), macro=m(1.0, 0.79, 0.50, 0.58, 0.45, 0.6), skin=MM, skin_tint=(0.95, 0.88, 0.82), c1=(0.075, 0.088, 0.145), c3=(0.60, 0.70, 0.84),
        face={"head-rectangular": 0.5, "chin-prominent-incr": 0.3, "nose-hump-incr": 0.25, "mouth-angles-up": 0.15, "mouth-laugh-lines-in": 0.3}, hair=(0.36, 0.35, 0.34), scalp=(0.38, 0.33, 0.30), beard=(0.0, (0.4, 0.38, 0.36)), silver=(0.9,) * 8, silver_col=(0.56, 0.555, 0.55))),
    "cemal": dict(base="zeki", build="suit", drop=("gozluk",) + CARD, spec=dict(acik=0.062, paca=0.082, skin_mix=("skins/old_caucasian_male", 0.45), kravat=(0.30, 0.045, 0.06), biyik=0.0062, shoes="clothes/shoes03/shoes03.mhclo", shoe=(1.0, (0.55, 0.55, 0.56)), macro=m(1.0, 0.86, 0.95, 0.50), skin=MM, skin_tint=(0.93, 0.85, 0.77), c1=(0.125, 0.125, 0.135), c3=(0.90, 0.90, 0.90),
        face={"head-round": 0.5, "l-cheek-volume-incr": 0.35, "r-cheek-volume-incr": 0.35, "neck-double-incr": 0.35, "mouth-angles-down": 0.2}, hair=(0.115, 0.095, 0.085), scalp=(0.11, 0.09, 0.08), silver=(0.55,) * 8, silver_col=(0.44, 0.43, 0.42), beard=(0.22, (0.17, 0.145, 0.13)))),
    # hoodie/scrub build
    "rifat": dict(base="baris", drop=HOOD + ("eldiven",), yaka=True, telsiz=True, spec=dict(polo=True, boy=0.0, fermuar=0.0075, sac_boy=0.26, shoes="clothes/shoes01/shoes01.mhclo", shoe=(0.9, (0.13, 0.13, 0.135)), macro=m(1.0, 0.68, 0.92, 0.56, 0.68), skin=MM, skin_tint=(0.90, 0.82, 0.74), c1=(0.10, 0.20, 0.145), c2=(0.105, 0.105, 0.11), c3=(0.10, 0.10, 0.105),
        face={"head-rectangular": 0.6, "chin-width-incr": 0.4, "nose-hump-incr": 0.35, "eyebrows-trans-down": 0.4, "mouth-angles-down": 0.2}, hair=(0.085, 0.07, 0.062), scalp=(0.08, 0.066, 0.058), scalp_k=1.0, silver=(0.02,) * 8, beard=(1.0, (0.13, 0.11, 0.10)))),
    "tuna": dict(base="baris", hair_as="alp", drop=LAB, spec=dict(macro=m(1.0, 0.52, 0.50, 0.52), skin=YM, skin_tint=(0.98, 0.90, 0.83), c1=(0.80, 0.80, 0.78), c2=(0.42, 0.30, 0.20), c3=(0.20, 0.23, 0.31),
        face={"head-round": 0.45, "mouth-angles-up": 0.3, "l-cheek-volume-incr": 0.2, "r-cheek-volume-incr": 0.2}, hair=(0.24, 0.165, 0.115), scalp=(0.19, 0.135, 0.10), beard=(0.55, (0.24, 0.17, 0.12)))),
    "gorevli": dict(base="baris", clips=("reach",), hair_as="zeki", drop=LAB[:3] + HOOD + LAB[5:], spec=dict(macro=m(1.0, 0.60, 0.48, 0.54, 0.45), skin=MM, skin_tint=(0.96, 0.88, 0.80), c1=(0.86, 0.87, 0.87), c2=(0.47, 0.60, 0.69), c3=(0.40, 0.52, 0.61),
        face={"head-oval": 0.5, "mouth-angles-up": 0.4, "eyebrows-angle-up": 0.3, "mouth-laugh-lines-in": 0.2}, hair=(0.15, 0.115, 0.095), scalp=(0.13, 0.10, 0.085), scalp_k=0.8, silver=(0,) * 8, beard=(0.2, (0.17, 0.14, 0.12)))),
    "hasta_e": dict(base="baris", hair_as="alp", drop=LAB + ("fermuar", "Baris_Cep"), bileklik=True, spec=dict(macro=m(1.0, 0.66, 0.42, 0.50), skin=MM, skin_tint=(0.97, 0.92, 0.88), c1=(0.70, 0.77, 0.80), c2=(0.74, 0.80, 0.82), c3=(0.70, 0.77, 0.80),
        face=dict({"head-oval": 0.4, "l-eye-bag-incr": 0.4, "r-eye-bag-incr": 0.4}, **SLEEP), beard=(0.7, (0.2, 0.17, 0.15)))),
    "hasta_k": dict(base="nuray", drop=(KEYS, "saat", "Nuray_Cep") + CARD, bileklik=True, spec=dict(macro=m(0.0, 0.58, 0.40, 0.48), skin=YF, skin_mix=None, skin_tint=(0.98, 0.92, 0.87), c1=(0.70, 0.77, 0.80),
        face=dict({"head-oval": 0.5, "l-eye-bag-incr": 0.3, "r-eye-bag-incr": 0.3}, **SLEEP), silver=(0,) * 8, hair=(0.17, 0.12, 0.09), scalp=(0.14, 0.10, 0.08))),
    # Alp as he is in the Final: hospital gown under a plain knitted jumper, wristband. Same face as "alp".
    "alp_hasta": dict(base="baris", hair_as="alp", like="alp", drop=LAB + ("fermuar", "Baris_Cep"), bileklik=True, situp=True, seed=7, spec=dict(c1=(0.69, 0.76, 0.79), c2=(0.30, 0.315, 0.34), c3=(0.66, 0.73, 0.76), etek=0.20)),
}
