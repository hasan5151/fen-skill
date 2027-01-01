"""Yazılı biçimi (proje.json: "format": "yazili"): açık uçlu yazılı provası.

Bölüm = senaryo (MEB konu-soru dağılım tablosundaki senaryo). Her senaryo bir prova kâğıdıdır:
ilk sayfada kâğıt başlığı (ad, sınıf, puan tablosu, yönerge) ve 1. soru, sonra sayfada 2 soru;
ardından o kâğıdın çözüm ve puanlama sayfaları. Soru şeması `references/yazili-format.md`'dedir.
"""
from __future__ import annotations

import math
import os
import re
import traceback
from collections import Counter

from .ortak import deger, esit, json_yaz, liste, marka, yaz

ALTI_CIZILI = ("en az", "en fazla", "en çok", "en büyük", "en küçük", "olamaz", "değildir", "kesinlikle",
               "sadece", "yalnızca", "yalnız")
CEVAP_ALANI_ZORUNLU = ("no", "bolum", "kazanim", "puan", "kok", "cozum", "hatalar", "kontrol")


def yazili_mi(proje):
    return (proje.get("format") or "fasikul") == "yazili"


def senaryo_goster(proje):
    """false: tek kâğıt; senaryo tablosu ve senaryo adları basılmaz."""
    return (proje.get("yazili") or {}).get("senaryo_goster", True) is not False


def _ayar(proje):
    y = proje.get("yazili")
    if not isinstance(y, dict):
        raise ValueError("proje.json: format 'yazili' için 'yazili' bloğu gerekli (references/yazili-format.md)")
    return y


# ------------------------------------------------------------------ doğrulama
class Sonuc:
    def __init__(self):
        self.hatalar: list[str] = []
        self.uyarilar: list[str] = []

    def hata(self, s):
        self.hatalar.append(s)

    def uyari(self, s):
        self.uyarilar.append(s)


def _isaretleme(no, ad, metin, r):
    if not isinstance(metin, str):
        return
    if metin.count("{") != metin.count("}"):
        r.hata(f"Soru {no} {ad}: süslü parantezler dengesiz: {metin[:60]}")
    if re.search(r"√\s", metin):
        r.hata(f"Soru {no} {ad}: √ işaretinden sonra boşluk var: {metin[:60]}")
    if "sqrt(" in metin:
        r.hata(f"Soru {no} {ad}: metinde sqrt( kullanılmış; √ veya √{{...}} yaz.")
    if any(ord(ch) < 32 and ch not in "\n" for ch in metin):
        r.hata(f"Soru {no} {ad}: metinde kontrol karakteri var (bozuk \\frac?): {metin[:60]!r}")


def _beklenen(soru, madde=None):
    kaynak = madde if madde is not None else soru
    if kaynak.get("cevap_deger") is not None:
        return deger(str(kaynak["cevap_deger"]))
    return deger(kaynak.get("cevap") or "")


def _kontrol(s, r):
    no = s.get("no")
    kod = s.get("kontrol")
    if not kod:
        r.hata(f"Soru {no}: 'kontrol' kodu yok (cevap Python ile doğrulanmalı).")
        return
    import math as _m

    import sympy
    ad = {k: getattr(sympy, k) for k in dir(sympy) if not k.startswith("_")}
    from .dogrula import caprazla, fenotip, oncul, yargi_sec
    ad.update({"caprazla": caprazla, "fenotip": fenotip, "oncul": oncul, "yargi_sec": yargi_sec})
    ad["math"] = _m
    try:
        exec(compile(kod, f"<soru {no} kontrol>", "exec"), ad)
    except Exception as e:  # noqa: BLE001
        r.hata(f"Soru {no}: kontrol kodu hata verdi: {e.__class__.__name__}: {e}")
        r.hata("    " + " | ".join(traceback.format_exc().strip().splitlines()[-3:]))
        return
    if "CEVAP" not in ad:
        r.hata(f"Soru {no}: kontrol kodu CEVAP değişkenini atamadı.")
        return
    cev = ad["CEVAP"]
    maddeler = s.get("maddeler") or []

    def karsilastir(beklenen, bulunan, etiket):
        b2 = bulunan if isinstance(bulunan, str) else sympy.sympify(bulunan)
        if not esit(beklenen, b2):
            r.hata(f"Soru {no}{etiket}: kontrol CEVAP={bulunan} buldu ama JSON cevabı {beklenen}.")

    if maddeler:
        if not isinstance(cev, dict):
            r.hata(f"Soru {no}: maddeli soruda CEVAP bir sözlük olmalı: {{'a': ..., 'b': ...}}.")
            return
        for m in maddeler:
            h = m.get("harf")
            if h not in cev:
                r.hata(f"Soru {no}: CEVAP['{h}'] yok.")
                continue
            karsilastir(_beklenen(s, m), cev[h], f" ({h} maddesi)")
    else:
        karsilastir(_beklenen(s), cev, "")


def soru_dogrula(s, y, r):
    no = s.get("no")
    for alan in CEVAP_ALANI_ZORUNLU:
        if alan not in s or s[alan] in (None, "", []):
            r.hata(f"Soru {no}: '{alan}' alanı eksik.")
    kodlar = {k["kod"] for k in y.get("kazanimlar", [])}
    if s.get("kazanim") and s["kazanim"] not in kodlar:
        r.hata(f"Soru {no}: kazanım {s['kazanim']} senaryo tablosunda yok.")
    p = s.get("puan")
    if not (isinstance(p, int) and 1 <= p <= 40):
        r.hata(f"Soru {no}: puan 1-40 arası tam sayı olmalı.")
        p = 0
    maddeler = s.get("maddeler") or []
    if maddeler:
        harfler = [m.get("harf") for m in maddeler]
        if harfler != [chr(97 + i) for i in range(len(maddeler))]:
            r.hata(f"Soru {no}: madde harfleri a, b, c … sırasıyla olmalı: {harfler}")
        mp = 0
        for m in maddeler:
            if not m.get("metin") or not m.get("cevap"):
                r.hata(f"Soru {no}: {m.get('harf')} maddesinde metin ya da cevap eksik.")
            if not (isinstance(m.get("puan"), int) and m["puan"] >= 1):
                r.hata(f"Soru {no}: {m.get('harf')} maddesinin puanı pozitif tam sayı olmalı.")
            else:
                mp += m["puan"]
        if p and mp != p:
            r.hata(f"Soru {no}: madde puanları toplamı {mp}, soru puanı {p} olmalı.")
    elif not s.get("cevap"):
        r.hata(f"Soru {no}: 'cevap' eksik (maddesiz soruda zorunlu).")
    adimlar = s.get("cozum") or []
    ap = 0
    for i, a in enumerate(adimlar):
        if not isinstance(a, dict) or not a.get("metin"):
            r.hata(f"Soru {no}: cozum[{i}] {{'metin': …, 'puan': …}} biçiminde olmalı.")
            continue
        if not (isinstance(a.get("puan"), int) and a["puan"] >= 1):
            r.hata(f"Soru {no}: cozum[{i}] puanı pozitif tam sayı olmalı.")
        else:
            ap += a["puan"]
        if len(a["metin"]) > 125:
            r.uyari(f"Soru {no}: çözüm adımı {i + 1} uzun ({len(a['metin'])} karakter).")
    if p and adimlar and ap != p:
        r.hata(f"Soru {no}: çözüm adımlarının puanları toplamı {ap}, soru puanı {p} olmalı (dereceli puanlama).")
    if not (2 <= len(adimlar) <= 6):
        r.uyari(f"Soru {no}: çözüm {len(adimlar)} adım; 2-6 adım önerilir.")
    notlar = s.get("hatalar") or []
    if not isinstance(notlar, list) or not (1 <= len(notlar) <= 3):
        r.hata(f"Soru {no}: 'hatalar' 1-3 maddelik liste olmalı (Sıfır Hata Notu: puan kaybettiren hatalar).")
        notlar = notlar if isinstance(notlar, list) else []
    for n in notlar:
        if len(n) > 110:
            r.uyari(f"Soru {no}: Sıfır Hata Notu uzun ({len(n)} karakter): {n[:50]}…")
    metinler = [("bilgi", s.get("bilgi")), ("kok", s.get("kok")), ("cevap", s.get("cevap"))]
    metinler += [(f"baglam[{i}]", x) for i, x in enumerate(liste(s.get("baglam")))]
    metinler += [(f"baglam_sonra[{i}]", x) for i, x in enumerate(liste(s.get("baglam_sonra")))]
    metinler += [(f"madde[{m.get('harf')}]", m.get("metin")) for m in maddeler]
    metinler += [(f"madde[{m.get('harf')}].cevap", m.get("cevap")) for m in maddeler]
    metinler += [(f"cozum[{i}]", a.get("metin") if isinstance(a, dict) else a) for i, a in enumerate(adimlar)]
    metinler += [(f"hatalar[{i}]", x) for i, x in enumerate(notlar)]
    for ad, m in metinler:
        _isaretleme(no, ad, m, r)
    kok = (s.get("kok") or "") + " " + " ".join(m.get("metin", "") for m in maddeler)
    if "**" in kok:
        r.uyari(f"Soru {no}: kökte ** kullanılmış; LGS'de vurgu altı çizilerek yapılır: __en az__.")
    for kelime in ALTI_CIZILI:
        for mm in re.finditer(r"(?<![\wçğıöşü])" + kelime + r"(?![\wçğıöşü])", kok, flags=re.IGNORECASE):
            if kok[:mm.start()].count("__") % 2 == 0:
                r.uyari(f"Soru {no}: kökteki '{mm.group(0)}' altı çizili olmalı (__{mm.group(0)}__).")
    uz = sum(len(x) for x in liste(s.get("baglam")) + liste(s.get("baglam_sonra")))
    if uz > 430:
        r.uyari(f"Soru {no}: bağlam {uz} karakter; cevap alanına yer kalmayabilir.")
    _kontrol(s, r)


def hepsini_dogrula(proje, sorular):
    r = Sonuc()
    y = _ayar(proje)
    if not sorular:
        r.hata("Hiç soru yok (sorular/*.json).")
        return r
    nolar = [s.get("no") for s in sorular]
    if nolar != list(range(1, len(sorular) + 1)):
        r.hata(f"Numaralar 1..{len(sorular)} kesintisiz olmalı (kâğıt içi numara otomatik verilir).")
    bol = [s.get("bolum") for s in sorular]
    if bol != sorted(bol):
        r.hata("Senaryo (bolum) numaraları soru sırasıyla artan olmalı.")
    senaryolar = [b["no"] for b in proje.get("bolumler", [])]
    toplam_puan = y.get("toplam_puan", 100)
    kazanimlar = y.get("kazanimlar", [])
    for k in kazanimlar:
        if len(k.get("senaryo", [])) != len(senaryolar):
            r.hata(f"Senaryo tablosu: {k.get('kod')} için {len(senaryolar)} değer olmalı.")
    for i, sn in enumerate(senaryolar):
        ss = [s for s in sorular if s.get("bolum") == sn]
        beklenen = {k["kod"]: k["senaryo"][i] for k in kazanimlar if i < len(k.get("senaryo", [])) and k["senaryo"][i]}
        gercek = Counter(s.get("kazanim") for s in ss)
        gereken = sum(beklenen.values())
        eksik_kagit = len(ss) < gereken
        bildir = r.uyari if eksik_kagit else r.hata
        if eksik_kagit:
            r.uyari(f"Senaryo {sn}: {len(ss)}/{gereken} soru yazıldı (kâğıt eksik).")
        for kod in sorted(set(beklenen) | set(gercek)):
            if beklenen.get(kod, 0) != gercek.get(kod, 0) and not (eksik_kagit and gercek.get(kod, 0) < beklenen.get(kod, 0)):
                bildir(f"Senaryo {sn}: {kod} kazanımından {gercek.get(kod, 0)} soru var, tabloya göre {beklenen.get(kod, 0)} olmalı.")
        puan = sum(s.get("puan") or 0 for s in ss)
        if ss and puan != toplam_puan:
            bildir(f"Senaryo {sn}: puanlar toplamı {puan}, {toplam_puan} olmalı.")
    for s in sorular:
        if s.get("bolum") not in senaryolar:
            r.hata(f"Soru {s.get('no')}: bolum={s.get('bolum')} proje.json'da tanımlı değil.")
        soru_dogrula(s, y, r)
    from .konu_sirasi import denetle as konu_sirasi_denetle
    konu_sirasi_denetle(proje, sorular, r)
    return r


# ------------------------------------------------------------------ sayfa planı
def _satir(metin, karakter=92):
    duz = re.sub(r"\\frac\{([^{}]*)\}\{([^{}]*)\}", lambda m: "x" * max(len(m.group(1)), len(m.group(2))), metin or "")
    return max(1, math.ceil(len(duz) / karakter))


def _cozum_yuksekligi(s):
    """Çözüm kartının yaklaşık yüksekliği (mantıksal px, 1000 genişlik)."""
    h = 13 + 14 + 34 + 8 + 20 + 8  # dolgu, başlık, etiket, boşluklar
    maddeler = s.get("maddeler") or []
    cevap = " · ".join(f"{m['harf']}) {m.get('cevap', '')}" for m in maddeler) if maddeler else (s.get("cevap") or "")
    h += 28 * _satir("Cevap: " + cevap, 80) + (12 if "\\frac" in cevap else 0) + 8
    for a in s.get("cozum") or []:
        t = a.get("metin", "") if isinstance(a, dict) else str(a)
        h += 27 * _satir(t, 86) + (14 if "\\frac" in t else 0) + 3
    notlar = s.get("hatalar") or []
    if notlar:
        h += 16 + 26
        for n in notlar:
            h += 24 * _satir(n, 92) + (12 if "\\frac" in n else 0)
    return h


def _cevap_sayfalari(bolumler, sorular_d):
    sayfalar, simdiki, yuk = [], [], 0
    for b in bolumler:
        n = b["son"] - b["ilk"] + 1
        h = 32 + math.ceil(n / 2) * 24
        if simdiki and yuk + h > 900:
            sayfalar.append(simdiki)
            simdiki, yuk = [], 0
        simdiki.append(b["no"])
        yuk += h
    if simdiki:
        sayfalar.append(simdiki)
    return sayfalar


def sayfa_plani(proje, sorular):
    bolumler = []
    for b in proje["bolumler"]:
        nolar = [s["no"] for s in sorular if s["bolum"] == b["no"]]
        if not nolar:
            continue
        bolumler.append({"no": b["no"], "baslik": b["baslik"], "ilk": min(nolar), "son": max(nolar), "sayfa": 0})
    sd = {s["no"]: s for s in sorular}
    tam = {s["no"] for s in sorular if s.get("tam_sayfa")}
    sayfalar = [{"tip": "kapak"}] + ([{"tip": "senaryo_tablosu"}] if senaryo_goster(proje) else [])
    SINIR = 1318 - 24
    for b in bolumler:
        nolar = list(range(b["ilk"], b["son"] + 1))
        b["sayfa"] = len(sayfalar) + 1
        sayfalar.append({"tip": "soru", "bolum": b["no"], "sorular": [nolar[0]], "ust": True})
        grup = []
        for n in nolar[1:]:
            if n in tam:
                if grup:  # tam sayfadan önce tek kalan soru da sayfanın tamamını kullanır
                    sayfalar.append({"tip": "soru", "bolum": b["no"], "sorular": grup, **({"tam": True} if len(grup) == 1 else {})})
                    grup = []
                sayfalar.append({"tip": "soru", "bolum": b["no"], "sorular": [n], "tam": True})
                continue
            grup.append(n)
            if len(grup) == 2:
                sayfalar.append({"tip": "soru", "bolum": b["no"], "sorular": grup})
                grup = []
        if grup:
            sayfalar.append({"tip": "soru", "bolum": b["no"], "sorular": grup, "tam": True})
        b["cozum_sayfa"] = len(sayfalar) + 1
        grup, yuk = [], 0
        for n in nolar:
            h = _cozum_yuksekligi(sd[n])
            if grup and yuk + 14 + h > SINIR:
                sayfalar.append({"tip": "cozum", "bolum": b["no"], "sorular": grup})
                grup, yuk = [], 0
            grup.append(n)
            yuk += h + (14 if len(grup) > 1 else 0)
        if grup:
            sayfalar.append({"tip": "cozum", "bolum": b["no"], "sorular": grup})
    for grup in _cevap_sayfalari(bolumler, sd):
        sayfalar.append({"tip": "cevap", "bolumler": grup})
    for i, s in enumerate(sayfalar):
        if s["tip"] != "kapak":
            s["sayfa_no"] = i + 1
    return bolumler, sayfalar


# ------------------------------------------------------------------ karusel
def karusel_plani(proje, sorular_d, sayfalar):
    """Senaryolu: kapak, tablo, S1 (kâğıt başı), Ç1, S2, S3, Ç3, S4, son (9 slayt).
    Tek kâğıt: kapak, S1 (kâğıt başı), S2, Ç2, S3, S4, Ç4, S5, son (9 slayt)."""
    soru_sf = [s for s in sayfalar if s["tip"] == "soru"]
    if not senaryo_goster(proje):
        elle = proje.get("karusel_sayfalari")
        if elle:
            secilen = [sayfalar[n - 1] for n in elle if 0 < n <= len(sayfalar) and sayfalar[n - 1]["tip"] == "soru"][:5]
        else:
            ilk = next((s for s in soru_sf if s.get("ust")), None)
            kalan = [s for s in soru_sf if s is not ilk]
            # kâğıdın farklı yerlerinden, görselli sayfalara öncelik vererek 4 sayfa
            kalan.sort(key=lambda s: (-sum(2 for n in s["sorular"] if sorular_d[n].get("gorsel")), sayfalar.index(s)))
            secilen = ([ilk] if ilk else []) + sorted(kalan[:4], key=lambda s: sayfalar.index(s))
        sl = [{"tip": "kapak"}]
        for k, sf in enumerate(secilen):
            sl.append({"tip": "soru", "bolum": sf["bolum"], "sorular": sf["sorular"], "ust": bool(sf.get("ust"))})
            if k in (1, 3):
                sl.append({"tip": "cozum", "bolum": sf["bolum"], "sorular": sf["sorular"]})
        sl.append({"tip": "cta"})
        return {"slaytlar": sl, "slayt_soru": 2}
    elle = proje.get("karusel_sayfalari")
    if elle:
        secilen = [sayfalar[n - 1] for n in elle if 0 < n <= len(sayfalar) and sayfalar[n - 1]["tip"] == "soru"][:4]
    else:
        def puan(sf):
            ss = [sorular_d[n] for n in sf["sorular"]]
            return len(ss) * 3 + sum(2 for x in ss if x.get("gorsel")) + sum(1 for x in ss if x.get("maddeler"))
        ilk = next((s for s in soru_sf if s.get("ust")), None)
        secilen = [ilk] if ilk else []
        kullanilan = {ilk["bolum"]} if ilk else set()
        adaylar = sorted([s for s in soru_sf if not s.get("ust")], key=lambda s: -puan(s))
        for s in adaylar:  # önce farklı senaryolardan
            if len(secilen) >= 4:
                break
            if s["bolum"] not in kullanilan:
                secilen.append(s)
                kullanilan.add(s["bolum"])
        for s in adaylar:
            if len(secilen) >= 4:
                break
            if s not in secilen:
                secilen.append(s)
        secilen = [secilen[0]] + sorted(secilen[1:], key=lambda s: sayfalar.index(s)) if secilen else []
    sl = [{"tip": "kapak"}, {"tip": "tablo"}]
    for k, sf in enumerate(secilen):
        sl.append({"tip": "soru", "bolum": sf["bolum"], "sorular": sf["sorular"], "ust": bool(sf.get("ust"))})
        if k in (0, 2):
            sl.append({"tip": "cozum", "bolum": sf["bolum"], "sorular": sf["sorular"]})
    sl.append({"tip": "cta"})
    return {"slaytlar": sl, "slayt_soru": 2}


# ------------------------------------------------------------------ gönderi metni
def gonderi_metni(proje, m, sorular):
    y = proje["yazili"]
    n = len(proje["bolumler"])
    sinif_no = "".join(ch for ch in proje["sinif"] if ch.isdigit())
    if not senaryo_goster(proje):
        satirlar = [
            f"📝 {proje['sinif']} {m.get('ders', 'FEN BİLİMLERİ')} | {y['sinav']} PROVASI",
            "",
            "Yazılıdan önce kendini dene: gerçek sınav düzeninde prova kâğıdı hazır!",
            f"🔹 {len(sorular)} açık uçlu soru · {y['sure_dk']} dakika · {y.get('toplam_puan', 100)} puan",
            "🔹 Kareköklü İfadeler, Veri Analizi, Olasılık ve Cebirsel İfadeler",
            "🔹 Adım adım puanlama anahtarı (hangi adım kaç puan)",
            f"🔹 Her soruda “{m['not_basligi']}”: puan kaybettiren hatalar",
            "",
            "Kâğıdı yazdır, süre tutarak çöz, sonra puanlama anahtarıyla kendini puanla. Kaydırıp örnek sayfalara bak 👉",
            "",
            "📥 Ücretsiz PDF için:",
            f"✅ {m['hesap']} hesabını takip et",
            "❤️ Bu gönderiyi beğen",
            f"💬 Yoruma {proje['anahtar_kelime']} yaz",
            "",
            "Hedef: Sıfır Hata.",
            "",
        ]
        etiketler = proje.get("hashtagler") or [
            f"#{sinif_no}sınıffen" if sinif_no else "#fenbilimleri", "#fenbilimleri",
            "#yazılıyahazırlık", "#yazılısınav", "#lgs" + str(proje.get("aday_yili", "")),
            "#ücretsizpdf", "#" + m["hesap"].lstrip("@"),
        ]
        satirlar.append(" ".join(etiketler))
        return "\n".join(satirlar)
    satirlar = [
        f"📝 {proje['sinif']} {m.get('ders', 'FEN BİLİMLERİ')} | {y['sinav']} PROVASI",
        "",
        f"MEB’in {n} senaryosuna birebir uygun prova kâğıtları hazır!",
        f"🔹 {n} senaryo · {len(sorular)} açık uçlu soru",
        f"🔹 Her kâğıt gerçek sınav gibi: {y['sure_dk']} dakika, {y.get('toplam_puan', 100)} puan",
        "🔹 Adım adım puanlama anahtarı (hangi adım kaç puan)",
        f"🔹 Her soruda “{m['not_basligi']}”: puan kaybettiren hatalar",
        "",
        "Okulunun hangi senaryoyu seçtiğini öğretmenine sor, o kâğıdı süre tutarak çöz. "
        "Kaydırıp senaryo tablosuna ve örnek sayfalara bak 👉",
        "",
        "📥 Ücretsiz PDF için:",
        f"✅ {m['hesap']} hesabını takip et",
        "❤️ Bu gönderiyi beğen",
        f"💬 Yoruma {proje['anahtar_kelime']} yaz",
        "",
        "Hedef: Sıfır Hata.",
        "",
    ]
    etiketler = proje.get("hashtagler") or [
        f"#{sinif_no}sınıffen" if sinif_no else "#fenbilimleri", "#fenbilimleri",
        "#yazılıyahazırlık", "#ortakyazılı", "#yazılısınav", "#lgs" + str(proje.get("aday_yili", "")),
        "#ücretsizpdf", "#" + m["hesap"].lstrip("@"),
    ]
    satirlar.append(" ".join(etiketler))
    return "\n".join(satirlar)


# ------------------------------------------------------------------ derleme
def derle_yazili(kok, proje, sorular, gorsel_uret):
    m = marka()
    y = _ayar(proje)
    sorular_d, hatalar = {}, []
    sira = Counter()
    for s in sorular:
        try:
            g = gorsel_uret(kok, s)
        except Exception as e:  # noqa: BLE001
            hatalar.append(f"Soru {s['no']} görseli üretilemedi: {e}")
            g = None
        sira[s["bolum"]] += 1
        sorular_d[s["no"]] = {
            "no": s["no"], "bolum": s["bolum"], "tur": s.get("tur") or "ozgun", "ikiz_kaynak": None,
            "zorluk": s.get("zorluk", 3), "hedef_sn": s.get("hedef_sn", 0),
            "bilgi": s.get("bilgi"), "baglam": liste(s.get("baglam")), "gorsel": g,
            "veri_kartlari": s.get("veri_kartlari"), "baglam_sonra": liste(s.get("baglam_sonra")),
            "kok": s["kok"], "siklar": {}, "dogru": "", "cozum": [], "hatalar": {},
            "tam_sayfa": bool(s.get("tam_sayfa")),
            "sira": sira[s["bolum"]], "puan": s.get("puan"), "kazanim": s.get("kazanim"),
            "maddeler": [{"harf": x["harf"], "metin": x["metin"], "puan": x["puan"], "cevap": x.get("cevap")}
                         for x in (s.get("maddeler") or [])] or None,
            "cevap": s.get("cevap"),
            "adimlar": [{"metin": a["metin"], "puan": a["puan"]} for a in (s.get("cozum") or []) if isinstance(a, dict)],
            "notlar": list(s.get("hatalar") or []),
        }
    bolumler, sayfalar = sayfa_plani(proje, sorular)
    karusel = karusel_plani(proje, sorular_d, sayfalar)
    veri = {
        "marka": m,
        "proje": {
            "konu": proje["konu"], "sinif": proje["sinif"], "sinav": proje["sinav"],
            "aday_yili": proje.get("aday_yili", 0), "anahtar_kelime": proje["anahtar_kelime"],
            "soru_sayisi": len(sorular), "duzen": "meb", "format": "yazili", "yazili": y,
            "dagilim": {"anahtar": 0, "ikiz": 0, "ozgun": 0, "aday": 0}, "bolumler": bolumler,
        },
        "sorular": {str(k): v for k, v in sorular_d.items()},
        "fasikul": {"sayfalar": sayfalar, "toplam_sayfa": len(sayfalar)},
        "karusel": karusel,
    }
    json_yaz(os.path.join(kok, "build", "veri.json"), veri)
    with open(os.path.join(kok, "build", "gonderi_metni.txt"), "w", encoding="utf-8") as f:
        f.write(gonderi_metni(proje, m, sorular))
    yaz(f"Derlendi (yazılı): {len(sorular)} soru, {len(bolumler)} senaryo, {len(sayfalar)} sayfa, "
        f"{len(karusel['slaytlar'])} karusel slaytı.")
    secilen = [f"S{sl['bolum']}: {sl['sorular'][0]}" + (f"–{sl['sorular'][-1]}" if len(sl["sorular"]) > 1 else "")
               for sl in karusel["slaytlar"] if sl["tip"] == "soru"]
    yaz("Karuseldeki kâğıt sayfaları: " + ", ".join(secilen))
    return veri, hatalar
