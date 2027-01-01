"""Soru doğrulayıcı.

Her soru için:
  * zorunlu alanlar, numaralama, bölüm sırası, tür dağılımı,
  * işaretleme (√, {}, \\frac) sağlamlığı,
  * 'kontrol' kodunu çalıştırır: DOGRU tek ve JSON'daki 'dogru' ile aynı olmalı;
    HATALAR her yanlış şıkkı kendi hata modeliyle üretmeli (HATALAR['B'] == 'B'),
  * şık değerleri birbirinden farklı olmalı,
  * cevap harfi dağılımı ve uzunluk sezgileri (uyarı),
  * fen: öncüllü (I-II-III) ve olumsuz kök oranları, tablolu şıkların hücre sayısı.
"""
from __future__ import annotations

import math
import re
import traceback
from collections import Counter

from .ortak import HARFLER, _ROMA, deger, esit, liste

TURLER = ("anahtar", "ikiz", "ozgun", "aday")
# LGS kitapçıklarında soru kökünde altı çizilen kelimeler (references/lgs-uslup.md §3b)
ALTI_CIZILI = ("en az", "en fazla", "en çok", "en büyük", "en küçük", "olamaz", "değildir", "kesinlikle",
               "sadece", "yalnızca", "yalnız", "yanlıştır", "yanlış")
# Olumsuz ekli yüklemler (sağlayamaz, söylenemez, gözlemlenmez, verilemez …): LGS fen kitapçıklarında altı çizilir.
OLUMSUZ_YUKLEM = re.compile(r"(?<![\wçğıöşü])[\wçğıöşü]+(?:amaz|emez|maz|mez)(?:lar)?(?:d[ıiuü]r|t[ıiuü]r)?(?![\wçğıöşü])",
                            re.IGNORECASE)
OLUMSUZ_KOK = re.compile(r"olamaz|değildir|yanlış|[\wçğıöşü](?:amaz|emez|maz|mez)(?:lar)?(?:d[ıiuü]r|t[ıiuü]r)?\b",
                         re.IGNORECASE)


def olumsuz_mu(kok: str) -> bool:
    return bool(OLUMSUZ_KOK.search((kok or "").replace("__", "")))


def oncullu_mu(s) -> bool:
    return sum(1 for h in HARFLER if str(deger(_sik_metni(s, h))).startswith("öncül:")) >= 3


def _sik_metni(s, h):
    v = (s.get("siklar") or {}).get(h, "")
    return v if isinstance(v, str) else (v or {}).get("metin", "")


# ------------------------------------------------------------------ fen kontrol yardımcıları
def oncul(*dogrular, **isaret):
    """Öncüllü sorularda doğru (ya da öğrencinin doğru sandığı) öncüllerin kümesi.

    oncul('I', 'III') ya da oncul(I=True, II=False, III=True) → şıktaki "I ve III" ile eşleşen değer.
    DOGRU = sik(oncul(I=True, II=False, III=True)); HATALAR = {'A': sik(oncul('II')), …}
    """
    adlar = list(dogrular) + [k for k, v in isaret.items() if v]
    if not adlar:
        raise AssertionError("oncul(): en az bir öncül doğru olmalı (LGS'de 'hiçbiri' şıkkı yoktur)")
    for a in adlar:
        if a not in _ROMA:
            raise AssertionError(f"oncul(): '{a}' bir öncül adı değil (I, II, III, IV)")
    return "öncül:" + ",".join(sorted(set(adlar), key=_ROMA.index))


def yargi_sec(tablo, olumsuz=False):
    """Kavramsal (sözel) sorular: her şıkkın doğru/yanlış olduğu gerekçesiyle yazılır.

    tablo = {'A': (False, 'Mevsimler uzaklıktan değil eksen eğikliğinden olur'), 'B': (True, '…'), …}
    Olumlu kökte ("hangisi doğrudur / söylenebilir") tam bir şık doğru, olumsuz kökte ("hangisi yanlıştır /
    söylenemez / olamaz") tam bir şık yanlış olmalıdır. (DOGRU, HATALAR) döner: DOGRU, HATALAR = yargi_sec({...})
    """
    if sorted(tablo) != list(HARFLER):
        raise AssertionError("yargi_sec(): tablo A, B, C, D şıklarının dördünü de içermeli")
    for h, v in tablo.items():
        if not (isinstance(v, (tuple, list)) and len(v) == 2 and isinstance(v[0], bool)):
            raise AssertionError(f"yargi_sec(): {h} için (True/False, 'gerekçe') yaz")
        if not isinstance(v[1], str) or len(v[1].strip()) < 8:
            raise AssertionError(f"yargi_sec(): {h} şıkkının gerekçesi boş ya da çok kısa")
    hedef = [h for h, (d, _) in tablo.items() if d != olumsuz]
    if len(hedef) != 1:
        tur = "yanlış" if olumsuz else "doğru"
        raise AssertionError(f"yargi_sec(): {tur} şık sayısı {len(hedef)} ({hedef}); tam 1 olmalı")
    return hedef[0], {h: h for h in HARFLER if h != hedef[0]}


def caprazla(a, b):
    """Tek karakter çaprazlaması: caprazla('Mm', 'mm') → {'Mm': 1/2, 'mm': 1/2} (Rational oranlar)."""
    import sympy
    if len(a) != 2 or len(b) != 2 or a.lower() != b.lower() or len(set(a.lower())) != 1:
        raise AssertionError("caprazla(): 'Mm' gibi iki harfli, aynı gene ait genotipler ver")
    out = {}
    for x in a:
        for y in b:
            g = "".join(sorted(x + y, key=lambda c: (c.islower(), c)))
            out[g] = out.get(g, 0) + sympy.Rational(1, 4)
    return out


def fenotip(oranlar):
    """caprazla() çıktısından fenotip oranları: {'baskın': …, 'çekinik': …}."""
    b = sum((v for g, v in oranlar.items() if any(c.isupper() for c in g)), 0)
    return {"baskın": b, "çekinik": 1 - b}


class Sonuc:
    def __init__(self):
        self.hatalar: list[str] = []
        self.uyarilar: list[str] = []

    def hata(self, s):
        self.hatalar.append(s)

    def uyari(self, s):
        self.uyarilar.append(s)


def _isaretleme(no, ad, metin, r: Sonuc):
    if not isinstance(metin, str):
        return
    if metin.count("{") != metin.count("}"):
        r.hata(f"Soru {no} {ad}: süslü parantezler dengesiz: {metin[:60]}")
    if re.search(r"√\s", metin):
        r.hata(f"Soru {no} {ad}: √ işaretinden sonra boşluk var (kök içi boş kalır): {metin[:60]}")
    if re.search(r"√\d+[a-zçğıöşü]{2,}", metin):
        r.uyari(f"Soru {no} {ad}: kökten sonra birim bitişik görünüyor ('√8cm' yerine '√8 cm' yaz): {metin[:60]}")
    if "sqrt(" in metin:
        r.hata(f"Soru {no} {ad}: metinde sqrt( kullanılmış; √ veya √{{...}} yaz.")


def _kontrol_calistir(s, degerler, r: Sonuc):
    no = s.get("no")
    kod = s.get("kontrol")
    if not kod:
        r.hata(f"Soru {no}: 'kontrol' kodu yok (çözüm Python ile doğrulanmalı).")
        return
    import sympy

    def sik(v):
        bul = [h for h in HARFLER if esit(degerler[h], v if isinstance(v, str) else sympy.sympify(v))]
        if len(bul) != 1:
            raise AssertionError(f"sik({v}) şıklarda {len(bul)} kez bulundu (1 olmalı)")
        return bul[0]

    def uygun(kosul):
        out = []
        for h in HARFLER:
            try:
                if kosul(degerler[h]):
                    out.append(h)
            except TypeError:
                pass
        return out

    def tek(lst):
        if len(lst) != 1:
            raise AssertionError(f"koşulu sağlayan şık sayısı {len(lst)} (1 olmalı): {lst}")
        return lst[0]

    # Önce sympy adları, sonra skill adları: belgedeki S (şık değerleri) sympy.S ile ezilmesin.
    ad = {k: getattr(sympy, k) for k in dir(sympy) if not k.startswith("_")}
    ad.update({"S": degerler, "sik": sik, "uygun": uygun, "tek": tek, "math": math, "oncul": oncul,
               "yargi_sec": yargi_sec, "caprazla": caprazla, "fenotip": fenotip})
    try:
        exec(compile(kod, f"<soru {no} kontrol>", "exec"), ad)
    except Exception as e:  # noqa: BLE001
        r.hata(f"Soru {no}: kontrol kodu hata verdi: {e.__class__.__name__}: {e}")
        tb = traceback.format_exc().strip().splitlines()[-3:]
        r.hata("    " + " | ".join(tb))
        return
    dogru = ad.get("DOGRU")
    if dogru not in HARFLER:
        r.hata(f"Soru {no}: kontrol kodu DOGRU'yu bir harf (A-D) olarak atamadı.")
        return
    if dogru != s.get("dogru"):
        r.hata(f"Soru {no}: kontrol DOGRU={dogru} buldu ama JSON 'dogru'={s.get('dogru')}.")
    hat = ad.get("HATALAR") or {}
    for h in HARFLER:
        if h == dogru:
            continue
        if h not in hat:
            r.hata(f"Soru {no}: {h} şıkkı için hata modeli yok (HATALAR['{h}'] = sik(<hatalı hesap>)).")
        elif hat[h] != h:
            r.hata(f"Soru {no}: HATALAR['{h}'] hatalı hesabı {hat[h]} şıkkına götürüyor, {h} olmalı.")
    if dogru in hat:
        r.hata(f"Soru {no}: doğru şık ({dogru}) için hata modeli yazılmış.")


def soru_dogrula(s, r: Sonuc, aday_yili=None):
    no = s.get("no")
    for alan in ("no", "bolum", "tur", "zorluk", "hedef_sn", "baglam", "kok", "siklar", "dogru", "cozum", "hatalar"):
        if alan not in s or s[alan] in (None, "", []):
            if alan == "baglam" and s.get("gorsel"):
                continue
            r.hata(f"Soru {no}: '{alan}' alanı eksik.")
    if r.hatalar and any(f"Soru {no}: 'siklar'" in h for h in r.hatalar):
        return
    if s.get("tur") not in TURLER:
        r.hata(f"Soru {no}: tur {TURLER} içinden olmalı.")
    if s.get("tur") == "ikiz":
        k = s.get("ikiz_kaynak") or {}
        for alan in ("yil", "soru_no", "kaynak", "dusunme_yolu"):
            if not k.get(alan):
                r.hata(f"Soru {no}: ikiz_kaynak.{alan} eksik (çıkmış soru araştırmasından doldur).")
        if k.get("yil") and not (2018 <= int(k["yil"]) <= 2100):
            r.hata(f"Soru {no}: ikiz_kaynak.yil geçersiz.")
        elif k.get("yil") and k.get("soru_no"):
            from .arsiv import kaynak_bul
            try:
                kayit = kaynak_bul(int(k["yil"]), int(k["soru_no"]))
            except (TypeError, ValueError):
                kayit = None
            if kayit is None:
                r.uyari(f"Soru {no}: ikiz_kaynak {k['yil']}-{k['soru_no']} çıkmış soru dizininde yok "
                        "(LGS dışı bir kaynaksa sorun değil; LGS ise yıl/soru no'yu `sh.py arsiv ara` ile kontrol et).")
    kok = s.get("kok") or ""
    if "**" in kok:
        r.uyari(f"Soru {no}: kökte ** kullanılmış; kök zaten kalın basılır. LGS'de vurgu altı çizilerek yapılır: __en az__.")
    kok_d = re.sub(r"en (büyük ortak bölen|küçük ortak kat)\w*", "", kok, flags=re.IGNORECASE)  # terimler çizilmez
    eslesmeler = [m for kelime in ALTI_CIZILI
                  for m in re.finditer(r"(?<![\wçğıöşü])" + kelime + r"(?![\wçğıöşü])", kok_d, flags=re.IGNORECASE)]
    eslesmeler += list(OLUMSUZ_YUKLEM.finditer(kok_d))
    for m in eslesmeler:
        once = kok_d[:m.start()]
        if once.count("__") % 2 == 0:
            r.uyari(f"Soru {no}: kökteki '{m.group(0)}' altı çizili olmalı (LGS'deki gibi __{m.group(0)}__).")
    if s.get("tur") == "aday" and not (s.get("aday_dayanak") or "").strip():
        r.uyari(f"Soru {no}: aday_dayanak boş. Aday sorunun hangi eğilime ya da MEB örnek sorusuna dayandığını yaz "
                "(`sh.py arsiv egilim --konu <konu>`, `sh.py arsiv ara --konu <konu> --ornek`).")
    z = s.get("zorluk", 0)
    if not (isinstance(z, int) and 1 <= z <= 5):
        r.hata(f"Soru {no}: zorluk 1-5 arası tam sayı olmalı.")
    hs = s.get("hedef_sn", 0)
    if not (isinstance(hs, (int, float)) and 20 <= hs <= 300):
        r.hata(f"Soru {no}: hedef_sn 20-300 arası olmalı.")
    siklar = s.get("siklar") or {}
    if sorted(siklar.keys()) != list(HARFLER):
        r.hata(f"Soru {no}: siklar tam olarak A, B, C, D olmalı.")
        return
    if s.get("dogru") not in HARFLER:
        r.hata(f"Soru {no}: dogru A-D olmalı.")
    # işaretleme
    for ad, m in [("bilgi", s.get("bilgi")), ("kok", s.get("kok"))] + \
            [(f"baglam[{i}]", p) for i, p in enumerate(liste(s.get("baglam")))] + \
            [(f"baglam_sonra[{i}]", p) for i, p in enumerate(liste(s.get("baglam_sonra")))] + \
            [(f"cozum[{i}]", p) for i, p in enumerate(liste(s.get("cozum")))] + \
            [(f"hatalar[{h}]", p) for h, p in (s.get("hatalar") or {}).items()] + \
            [(f"siklar[{h}]", (p if isinstance(p, str) else p.get("metin"))) for h, p in siklar.items()]:
        _isaretleme(no, ad, m, r)
    # değerler
    bas = s.get("sik_basliklari")
    if bas:
        if not (isinstance(bas, list) and len(bas) >= 2):
            r.hata(f"Soru {no}: sik_basliklari en az iki sütun başlığı olan bir liste olmalı.")
        else:
            for h in HARFLER:
                hucre = [x for x in _sik_metni(s, h).split("|")]
                if len(hucre) != len(bas):
                    r.hata(f"Soru {no}: {h} şıkkında {len(hucre)} hücre var; sik_basliklari {len(bas)} sütun "
                           "(hücreleri ' | ' ile ayır).")
    acik = s.get("degerler") or {}
    degerler = {}
    for h in HARFLER:
        metin = siklar[h] if isinstance(siklar[h], str) else siklar[h].get("metin", "")
        degerler[h] = deger(acik[h]) if h in acik else deger(metin)
    for i, a in enumerate(HARFLER):
        for b in HARFLER[i + 1:]:
            if esit(degerler[a], degerler[b]):
                r.hata(f"Soru {no}: {a} ve {b} şıkları aynı değerde ({degerler[a]}).")
    # hatalar metni
    hat = s.get("hatalar") or {}
    for h in HARFLER:
        if h != s.get("dogru") and not hat.get(h):
            r.hata(f"Soru {no}: hatalar['{h}'] açıklaması eksik (Sıfır Hata Notu).")
    if s.get("dogru") in hat:
        r.hata(f"Soru {no}: doğru şık için hata açıklaması yazılmış.")
    # kontrol kodu
    _kontrol_calistir(s, degerler, r)
    # uzunluk sezgileri
    satirlar_ = liste(s.get("baglam")) + liste(s.get("baglam_sonra"))
    oncul_satir = [p for p in satirlar_ if re.match(r"\s*(I{1,3}|IV)\.\s", p or "")]
    baglam_uz = sum(len(p) for p in satirlar_ if p not in oncul_satir)
    if baglam_uz > 520:
        r.uyari(f"Soru {no}: bağlam {baglam_uz} karakter (öncüller hariç); sütuna sığmayabilir (hedef ≤ 450).")
    for p in oncul_satir:
        if len(p) > 170:
            r.uyari(f"Soru {no}: öncül çok uzun ({len(p)} karakter): {p[:40]}…")
    c = liste(s.get("cozum"))
    if not (2 <= len(c) <= 6):
        r.uyari(f"Soru {no}: çözüm {len(c)} adım; 3-6 adım önerilir.")
    for i, a in enumerate(c):
        if len(a) > 120:
            r.uyari(f"Soru {no}: çözüm adımı {i + 1} uzun ({len(a)} karakter); tek satıra yakın tut.")
    for h, a in hat.items():
        if len(a) > 95:
            r.uyari(f"Soru {no}: hatalar['{h}'] uzun ({len(a)}); kısa bir cümle olmalı.")
    if s.get("gorsel") is None and s.get("tur") == "aday" and not s.get("veri_kartlari") and not oncullu_mu(s):
        r.uyari(f"Soru {no}: aday soruda görsel, veri kartı ya da öncül yok; LGS fen sorularının ~%70'inde görsel var.")


def hepsini_dogrula(proje, sorular) -> Sonuc:
    from .yazili import hepsini_dogrula as yazili_dogrula, yazili_mi
    if yazili_mi(proje):  # açık uçlu yazılı provası
        return yazili_dogrula(proje, sorular)
    r = Sonuc()
    if not sorular:
        r.hata("Hiç soru yok (sorular/*.json).")
        return r
    nolar = [s.get("no") for s in sorular]
    beklenen = list(range(1, len(sorular) + 1))
    if nolar != beklenen:
        eksik = sorted(set(beklenen) - set(nolar))
        cift = [n for n, k in Counter(nolar).items() if k > 1]
        r.hata(f"Numaralar 1..{len(sorular)} kesintisiz olmalı. Eksik: {eksik[:10]} Tekrar: {cift[:10]}")
    bol = [s.get("bolum") for s in sorular]
    if bol != sorted(bol):
        r.hata("Bölüm numaraları soru sırasıyla artan olmalı (bir bölümün soruları ardışık).")
    bolum_nolari = {b["no"] for b in proje.get("bolumler", [])}
    for s in sorular:
        if s.get("bolum") not in bolum_nolari:
            r.hata(f"Soru {s.get('no')}: bolum={s.get('bolum')} proje.json'da tanımlı değil.")
    # sayfa düzeni: bölümün son sayfası yarım kalmasın
    duzen = proje.get("duzen") or "fen"
    if duzen not in ("fen", "meb", "dortlu"):
        r.hata(f"proje.json: duzen '{duzen}' tanınmıyor (fen, meb ya da dortlu).")
    sayfa_soru = 4 if duzen == "dortlu" else 2
    bolumler_ = proje.get("bolumler", [])
    for b in bolumler_[:-1]:  # son bölümün yarım sayfası sorun değil
        # tam sayfa sorular kendi sayfasında durur; yalnız ötekiler çift olmalı
        adet = sum(1 for s in sorular if s.get("bolum") == b["no"] and not s.get("tam_sayfa"))
        if adet and adet % sayfa_soru and len(sorular) >= 2 * sayfa_soru:
            r.uyari(f"Bölüm {b['no']}: tam sayfa olmayan {adet} soru; {sayfa_soru}'nin katı değil, bir soru sayfada tek kalır.")
    if proje.get("karusel_slayt_soru") not in (None, 1, 2):
        r.hata("proje.json: karusel_slayt_soru 1 ya da 2 olmalı.")
    for s in sorular:
        soru_dogrula(s, r, proje.get("aday_yili"))
    # dağılım
    say = Counter(s.get("tur") for s in sorular)
    hedef = proje.get("dagilim") or {}
    for t in TURLER:
        if hedef.get(t) is not None and hedef.get(t) != say.get(t, 0):
            r.uyari(f"Tür dağılımı: {t} hedef {hedef.get(t)}, mevcut {say.get(t, 0)}.")
    if proje.get("soru_sayisi") and proje["soru_sayisi"] != len(sorular):
        r.uyari(f"Soru sayısı: hedef {proje['soru_sayisi']}, mevcut {len(sorular)}.")
    # kök türleri (references/lgs-uslup.md §3b: LGS fen 2023–2026'da öncüllü %46, olumsuz %5)
    n_s = len(sorular)
    if n_s >= 20:
        onc = sum(1 for s in sorular if oncullu_mu(s))
        ols = sum(1 for s in sorular if olumsuz_mu(s.get("kok", "")))
        if onc / n_s < 0.25:
            r.uyari(f"Öncüllü (I-II-III) soru oranı %{100 * onc / n_s:.0f}; LGS fen son 4 sınavda %46. "
                    "Fasikülde %30–45 hedeflenir.")
        if not (0.03 <= ols / n_s <= 0.15):
            r.uyari(f"Olumsuz kök oranı %{100 * ols / n_s:.0f} ({ols} soru); %5–10 hedeflenir.")
    # cevap dağılımı
    cev = [s.get("dogru") for s in sorular]
    n = len(cev)
    if n >= 12:
        for h in HARFLER:
            o = cev.count(h) / n
            if o < 0.17 or o > 0.33:
                r.uyari(f"Cevap dağılımı: {h} oranı %{o * 100:.0f} (%20-30 aralığı hedeflenir).")
    seri = 1
    for i in range(1, n):
        seri = seri + 1 if cev[i] == cev[i - 1] else 1
        if seri == 4:
            r.uyari(f"Sorular {i - 2}-{i + 1}: dört soru üst üste aynı cevap ({cev[i]}).")
    # konu sırası: sonra işlenecek ünitenin bilgisi kullanılmaz (references/lgs-uslup.md §5)
    from .konu_sirasi import denetle as konu_sirasi_denetle
    konu_sirasi_denetle(proje, sorular, r)
    return r
