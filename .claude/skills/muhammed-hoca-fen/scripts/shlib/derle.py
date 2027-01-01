"""Görselleri üretir, sayfaları planlar, karusel slaytlarını seçer, veri.json ve gönderi metnini yazar."""
from __future__ import annotations

import math
import os
import runpy

from . import cizim as C
from .cizim import nesneler as N
from .ortak import HARFLER, json_yaz, liste, marka, yaz

# Sayfa düzenleri: soru ve çözüm sayfası başına soru sayısı.
#   fen    (varsayılan) LGS fen kitapçığı: iki sütun, sayfada 2 soru yan yana; tam_sayfa soru tam genişlik, tek başına
#   meb    tek sütun, sayfada 2 soru alt alta (matematik kitapçığı düzeni)
#   dortlu eski 2×2 ızgara
DUZENLER = {"fen": {"soru": 2, "cozum": 4}, "meb": {"soru": 2, "cozum": 4}, "dortlu": {"soru": 4, "cozum": 4}}
# Fen düzeninde bir sütunun içerik genişliği (mantıksal px; motor/src/bilesenler/SoruHucresi.tsx, dar=true):
# 500 − 2·14 − 40 − 8 = 424. Görseller 1,45 kat basıldığından sütuna sığan en geniş çizim ≈ 292 px'tir.
SUTUN_ICERIK = 424
GORSEL_BUYUK = 1.45


def duzen_al(proje):
    d = proje.get("duzen") or "fen"
    if d not in DUZENLER:
        raise ValueError(f"proje.json: duzen '{d}' tanınmıyor (fen, meb ya da dortlu)")
    return d


# ------------------------------------------------------------------ görseller
def _cizim_kur(spec):
    if "cizim" not in spec:
        raise ValueError("gorsel: 'cizim' ya da 'betik' gerekli")
    ad = spec["cizim"]
    if ad == "yan_yana":
        parcalar = [_cizim_kur(p) for p in spec["parcalar"]]
        return C.yan_yana(parcalar, spec.get("bosluk", 24), hiza=spec.get("hiza", "ust"))
    fn = getattr(N, ad, None)
    if fn is None:
        raise ValueError(f"bilinmeyen çizim: {ad} (scripts/shlib/cizim/nesneler.py)")
    return fn(**spec.get("args", {}))


# LGS ölçü alt sınırları (references/gorsel-rehberi.md "LGS standardı")
EN_AZ_HUCRE = 16      # kareli zeminde kare kenarı, çizim px (≈ 4,5 mm)
EN_AZ_DAIRE_R = 72    # daire grafiği yarıçapı (≈ 40 mm çap)
EN_AZ_GRAFIK_YUK = 110


def _olcu_denetle(no, spec, uyarilar):
    if not isinstance(spec, dict):
        return
    for p in spec.get("parcalar", []) or []:
        _olcu_denetle(no, p, uyarilar)
    ad, a = spec.get("cizim"), spec.get("args", {}) or {}
    if ad in ("lgs_sutun", "lgs_cizgi"):
        if a.get("zemin", "kareli") == "kareli" and a.get("hucre", 16) < EN_AZ_HUCRE:
            uyarilar.append(f"Soru {no}: {ad} kare kenarı {a.get('hucre')} px; LGS standardı en az {EN_AZ_HUCRE} px.")
        if a.get("zemin", "kareli") != "kareli" and a.get("yuk", 130) < EN_AZ_GRAFIK_YUK:
            uyarilar.append(f"Soru {no}: {ad} çizim alanı yüksekliği {a.get('yuk')} px; en az {EN_AZ_GRAFIK_YUK} px.")
        # Fen grafiklerinde "Grafik: …" başlığı zorunlu değildir (LGS fen; lgs-uslup.md §3a); eksen adları zorunludur.
        if not a.get("y_baslik") or not a.get("x_baslik"):
            uyarilar.append(f"Soru {no}: {ad} eksen adı eksik (y_baslik ve x_baslik; LGS standardı).")
    if ad == "daire_grafik" and a.get("r", 80) < EN_AZ_DAIRE_R:
        uyarilar.append(f"Soru {no}: daire grafiği r = {a.get('r')} px; LGS standardı en az {EN_AZ_DAIRE_R} px.")


def gorsel_uret(kok, s):
    """Sorunun görselini üretir; {'svg','gen','yuk',...} veya None döner."""
    spec = s.get("gorsel")
    if not spec:
        return None
    uyarilar = []
    _olcu_denetle(s["no"], spec, uyarilar)
    for u in uyarilar:
        yaz("uyarı  " + u)
    C.onek_ayarla(f"s{int(s['no']):03d}")
    if "betik" in spec:
        yol = os.path.join(kok, spec["betik"])
        ns = runpy.run_path(yol, run_name="__gorsel__")
        if "ciz" not in ns:
            raise ValueError(f"{spec['betik']}: ciz() fonksiyonu yok")
        c = ns["ciz"]()
    else:
        c = _cizim_kur(spec)
    svg = c.svg()
    d = os.path.join(kok, "build", "gorseller")
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, f"s{int(s['no']):03d}.svg"), "w", encoding="utf-8") as f:
        f.write(svg)
    out = {"svg": svg, "gen": c.gen, "yuk": c.yuk}
    for k in ("olcek", "max_yuk"):
        if spec.get(k) is not None:
            out[k] = spec[k]
    return out


# ------------------------------------------------------------------ sayfa planı
def _cevap_sayfalari(bolumler):
    """Cevap anahtarını sayfalara böl (yaklaşık yükseklik tahmini)."""
    sayfalar, simdiki, yuk = [], [], 0
    for b in bolumler:
        h = 40 + math.ceil((b["son"] - b["ilk"] + 1) / 10) * 30
        if simdiki and yuk + h > 930:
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
    dz = DUZENLER[duzen_al(proje)]
    tam = {s["no"] for s in sorular if s.get("tam_sayfa")}
    sayfalar = [{"tip": "kapak"}, {"tip": "icindekiler"}]
    for b in bolumler:
        nolar = list(range(b["ilk"], b["son"] + 1))
        b["sayfa"] = len(sayfalar) + 1
        grup = []
        for n in nolar:
            if n in tam:  # tam sayfa soru kendi sayfasında durur
                if grup:
                    if len(grup) < dz["soru"]:
                        yaz(f"uyarı  Soru {grup[-1]} sayfasında tek kaldı (sonraki soru tam sayfa); sıralamayı değiştir.")
                    sayfalar.append({"tip": "soru", "bolum": b["no"], "sorular": grup})
                    grup = []
                sayfalar.append({"tip": "soru", "bolum": b["no"], "sorular": [n], "tam": True})
                continue
            grup.append(n)
            if len(grup) == dz["soru"]:
                sayfalar.append({"tip": "soru", "bolum": b["no"], "sorular": grup})
                grup = []
        if grup:
            sayfalar.append({"tip": "soru", "bolum": b["no"], "sorular": grup})
        for i in range(0, len(nolar), dz["cozum"]):
            sayfalar.append({"tip": "cozum", "bolum": b["no"], "sorular": nolar[i:i + dz["cozum"]]})
    for grup in _cevap_sayfalari(bolumler):
        sayfalar.append({"tip": "cevap", "bolumler": grup})
    for i, s in enumerate(sayfalar):
        if s["tip"] not in ("kapak",):
            s["sayfa_no"] = i + 1
    return bolumler, sayfalar


# ------------------------------------------------------------------ karusel seçimi
def karusel_slayt_soru(proje):
    """Karuselde bir soru slaytındaki soru sayısı: fen/MEB düzeninde 1 (fen varsayılanı; büyük yazı) ya da 2
    (fasikül sayfasının aynısı)."""
    d = duzen_al(proje)
    if d not in ("meb", "fen"):
        return DUZENLER[d]["soru"]
    n = int(proje.get("karusel_slayt_soru") or (1 if d == "fen" else 2))
    if n not in (1, 2):
        raise ValueError("proje.json: karusel_slayt_soru 1 ya da 2 olmalı")
    return n


def _soru_puani(x):
    return (bool(x.get("gorsel")) * 2 + (x["tur"] == "ikiz") * 2 + (x["tur"] == "aday")
            + bool(x.get("veri_kartlari")) + (x.get("zorluk", 3) >= 4))


def karusel_plani(proje, sorular_d, sayfalar):
    """kapak, S1, S2, Ç2, S3, S4, Ç4, S5, son slayt (9 slayt). S = soru sayfası ya da (slaytta
    1 soru seçiliyse) tek soru; Ç = önceki soru slaytının çözümleri."""
    adet = karusel_slayt_soru(proje)
    if adet == 1:
        elle = proje.get("karusel_sorular")
        if elle:
            nolar = [n for n in elle if n in sorular_d]
        else:
            # her bölümden en iyi soru, sonra tür çeşitliliği gözetilerek kalanlar
            en_iyi = {}
            for n, x in sorular_d.items():
                b = x["bolum"]
                if b not in en_iyi or _soru_puani(x) > _soru_puani(sorular_d[en_iyi[b]]):
                    en_iyi[b] = n
            nolar = sorted(en_iyi.values(), key=lambda n: -_soru_puani(sorular_d[n]))[:5]
            kalan = sorted((n for n in sorular_d if n not in nolar), key=lambda n: -_soru_puani(sorular_d[n]))
            while len(nolar) < 5 and kalan:
                turler = {sorular_d[n]["tur"] for n in nolar}
                yeni_tur = [n for n in kalan if sorular_d[n]["tur"] not in turler]
                n = (yeni_tur or kalan)[0]
                nolar.append(n)
                kalan.remove(n)
            nolar = sorted(nolar)
        secilen = [{"bolum": sorular_d[n]["bolum"], "sorular": [n]} for n in nolar]
    else:
        tam = DUZENLER[duzen_al(proje)]["soru"]
        adaylar = [(i, s) for i, s in enumerate(sayfalar) if s["tip"] == "soru" and len(s["sorular"]) == tam]
        elle = proje.get("karusel_sayfalari")
        if elle:
            secilen = [sayfalar[n - 1] for n in elle if 0 < n <= len(sayfalar) and sayfalar[n - 1]["tip"] == "soru"]
        else:
            def puan(sf):
                ss = [sorular_d[n] for n in sf["sorular"]]
                turler = {x["tur"] for x in ss}
                return (sum(1 for x in ss if x.get("gorsel")) * 2 + len(turler) * 2
                        + ("ikiz" in turler) * 2 + ("aday" in turler) + sum(1 for x in ss if x.get("veri_kartlari")))
            # her bölümden en iyi sayfa, sonra kalanlar
            en_iyi = {}
            for i, sf in adaylar:
                b = sf["bolum"]
                if b not in en_iyi or puan(sf) > puan(en_iyi[b][1]):
                    en_iyi[b] = (i, sf)
            sira = sorted(en_iyi.values(), key=lambda x: -puan(x[1]))
            secilen_i = [i for i, _ in sira[:5]]
            if len(secilen_i) < 5:
                kalan = sorted([x for x in adaylar if x[0] not in secilen_i], key=lambda x: -puan(x[1]))
                secilen_i += [i for i, _ in kalan[: 5 - len(secilen_i)]]
            secilen = [sayfalar[i] for i in sorted(secilen_i)]
    sl = [{"tip": "kapak"}]
    for k, sf in enumerate(secilen[:5]):
        sl.append({"tip": "soru", "bolum": sf["bolum"], "sorular": sf["sorular"]})
        if k in (1, 3):
            sl.append({"tip": "cozum", "bolum": sf["bolum"], "sorular": sf["sorular"]})
    sl.append({"tip": "cta"})
    return {"slaytlar": sl, "slayt_soru": adet}


# ------------------------------------------------------------------ gönderi metni
def tr_buyuk(s):
    return s.replace("i", "İ").replace("ı", "I").upper()


def _etiket(s):
    kucuk = s.replace("İ", "i").replace("I", "ı").lower()
    return "#" + "".join(ch for ch in kucuk if ch.isalnum())


def gonderi_metni(proje, m, sorular):
    d = proje["dagilim"]
    yillar = sorted({s["ikiz_kaynak"]["yil"] for s in sorular if s.get("tur") == "ikiz" and s.get("ikiz_kaynak")})
    yil_metni = f" (MEB {yillar[0]}–{yillar[-1]})" if len(yillar) > 1 else (f" (MEB {yillar[0]})" if yillar else "")
    satirlar = [
        f"📘 {tr_buyuk(proje['konu'])} | {proje['sinif']} · {proje['sinav']}",
        "",
        "Yeni nesil sorular, adım adım çözümler.",
        "",
        f"{proje['soru_sayisi']} soruluk {proje['konu']} fasikülü hazır!",
    ]
    for anahtar, ad in (("anahtar", "anahtar soru"), ("ikiz", "çıkmış soru ikizi" + yil_metni),
                        ("ozgun", "özgün soru"), ("aday", f"{proje['aday_yili']} aday sorusu")):
        if d.get(anahtar):
            satirlar.append(f"🔹 {d[anahtar]} {ad}")
    satirlar += [
        "",
        f"{len(proje['bolumler'])} bölüm, her soruda adım adım çözüm, her yanlış şık için “{m['not_basligi']}” ve cevap anahtarı. "
        "Kaydırıp örnek soruları ve çözümlerini incele 👉",
        "",
        "📥 Ücretsiz PDF için:",
        f"✅ {m['hesap']} hesabını takip et",
        "❤️ Bu gönderiyi beğen",
        f"💬 Yoruma {proje['anahtar_kelime']} yaz",
        "",
        "Hedef: Sıfır Hata.",
        "",
    ]
    sinif_no = "".join(ch for ch in proje["sinif"] if ch.isdigit())
    etiketler = proje.get("hashtagler") or [
        _etiket(proje["sinav"].replace(" ", "")),
        f"#{sinif_no}sınıffen" if sinif_no else "#fenbilimleri",
        "#fenbilimleri",
        _etiket(proje["konu"]),
        _etiket(proje["sinav"].split()[0] + "fen"),
        "#yeninesilsorular",
        "#ücretsizpdf",
        "#" + m["hesap"].lstrip("@"),
    ]
    satirlar.append(" ".join(etiketler))
    return "\n".join(satirlar)


# ------------------------------------------------------------------ ana derleme
def derle(kok, proje, sorular):
    from .yazili import derle_yazili, yazili_mi
    if yazili_mi(proje):  # açık uçlu yazılı provası (references/yazili-format.md)
        return derle_yazili(kok, proje, sorular, gorsel_uret)
    m = marka()
    sorular_d = {}
    hatalar = []
    for s in sorular:
        try:
            g = gorsel_uret(kok, s)
        except Exception as e:  # noqa: BLE001
            hatalar.append(f"Soru {s['no']} görseli üretilemedi: {e}")
            g = None
        siklar = {h: {"metin": s["siklar"][h] if isinstance(s["siklar"][h], str) else s["siklar"][h]["metin"]} for h in HARFLER}
        sorular_d[s["no"]] = {
            "no": s["no"],
            "bolum": s["bolum"],
            "tur": s["tur"],
            "ikiz_kaynak": {"yil": s["ikiz_kaynak"]["yil"]} if s.get("ikiz_kaynak") else None,
            "zorluk": s["zorluk"],
            "hedef_sn": s["hedef_sn"],
            "bilgi": s.get("bilgi"),
            "baglam": liste(s.get("baglam")),
            "gorsel": g,
            "veri_kartlari": s.get("veri_kartlari"),
            "baglam_sonra": liste(s.get("baglam_sonra")),
            "kok": s["kok"],
            "siklar": siklar,
            "sik_duzeni": s.get("sik_duzeni"),
            "sik_basliklari": s.get("sik_basliklari"),
            "dogru": s["dogru"],
            "cozum": liste(s.get("cozum")),
            "hatalar": s.get("hatalar") or {},
            "tam_sayfa": bool(s.get("tam_sayfa")),
        }
    if duzen_al(proje) == "fen":
        for s in sorular:
            g = sorular_d[s["no"]]["gorsel"]
            if g and not s.get("tam_sayfa") and g["gen"] * GORSEL_BUYUK * (g.get("olcek") or 1) > SUTUN_ICERIK + 1:
                yaz(f"uyarı  Soru {s['no']}: görsel {g['gen']:.0f} px geniş; sütuna en çok "
                    f"{SUTUN_ICERIK / GORSEL_BUYUK / (g.get('olcek') or 1):.0f} px sığar. Çizimi daralt (parçaları alt alta diz) "
                    "ya da soruyu tam sayfa yap (\"tam_sayfa\": true). Görsel küçültülmez.")
    bolumler, sayfalar = sayfa_plani(proje, sorular)
    karusel = karusel_plani(proje, sorular_d, sayfalar)
    veri = {
        "marka": m,
        "proje": {
            "konu": proje["konu"],
            "sinif": proje["sinif"],
            "sinav": proje["sinav"],
            "aday_yili": proje["aday_yili"],
            "anahtar_kelime": proje["anahtar_kelime"],
            "soru_sayisi": len(sorular),
            "duzen": duzen_al(proje),
            "dagilim": {t: sum(1 for s in sorular if s["tur"] == t) for t in ("anahtar", "ikiz", "ozgun", "aday")},
            "bolumler": bolumler,
        },
        "sorular": {str(k): v for k, v in sorular_d.items()},
        "fasikul": {"sayfalar": sayfalar, "toplam_sayfa": len(sayfalar)},
        "karusel": karusel,
    }
    json_yaz(os.path.join(kok, "build", "veri.json"), veri)
    p_for_caption = dict(proje, soru_sayisi=len(sorular), dagilim=veri["proje"]["dagilim"])
    with open(os.path.join(kok, "build", "gonderi_metni.txt"), "w", encoding="utf-8") as f:
        f.write(gonderi_metni(p_for_caption, m, sorular))
    yaz(f"Derlendi: {len(sorular)} soru, {len(sayfalar)} fasikül sayfası, {len(karusel['slaytlar'])} karusel slaytı.")
    secilen = [f"{sl['sorular'][0]}–{sl['sorular'][-1]}" if len(sl["sorular"]) > 1 else str(sl["sorular"][0])
               for sl in karusel["slaytlar"] if sl["tip"] == "soru"]
    yaz(("Karuseldeki sorular: " if karusel["slayt_soru"] == 1 else "Karuseldeki soru sayfaları: ") + ", ".join(secilen))
    return veri, hatalar
