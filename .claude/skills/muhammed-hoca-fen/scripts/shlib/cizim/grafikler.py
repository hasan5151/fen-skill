"""LGS tarzı veri ve olasılık çizimleri.

LGS kitapçıklarındaki sunuş (references/lgs-uslup.md):
- Grafikler "Grafik: …" başlığıyla verilir; eksenler ok uçludur, y ekseninin adı okun üstünde,
  x ekseninin adı okun sağındadır.
- Sütunların üstüne sayı yazılmaz. Değer ya kareli zeminden (bir değer ya da toplam metinde verilir,
  öğrenci bir karenin değerini bulur) ya da eksende yalnız gerekli değerlerin kesik çizgiyle
  işaretlenmesinden okunur.
- Olasılıkta torbalar kapalı çizilir; içerik metinde verilir.

Bütün yazılar ≥ 12 px (MEB düzeninde 1,45 kat basılır).
"""
from __future__ import annotations

import math

from .stil import Cizim, METIN, GRI, R, renk, pastel, mat_genislik, metin_genisligi

IZGARA = "#C5D3DD"
SERI_MALZ = ["mavi", "sari", "pembe", "yesil", "turuncu", "mor"]
ISARETLER = ["daire", "kare", "ucgen", "eskenar"]


# ------------------------------------------------------------------ ortak yardımcılar
def _s(v):
    """Sayıyı Türkçe ondalıkla yazar (2.5 → 2,5)."""
    if isinstance(v, str):
        return v
    if isinstance(v, float) and v.is_integer():
        v = int(v)
    return f"{v:g}".replace(".", ",")


def _seriler(seriler, malzemeler=None):
    if not seriler:
        return []
    if not isinstance(seriler[0], dict):
        seriler = [{"ad": "", "degerler": list(seriler)}]
    out = []
    for i, s in enumerate(seriler):
        s = dict(s)
        s.setdefault("malzeme", (malzemeler or SERI_MALZ)[i % len(malzemeler or SERI_MALZ)])
        s.setdefault("isaret", ISARETLER[i % len(ISARETLER)])
        s.setdefault("ad", "")
        out.append(s)
    return out


def _satirla(metin, boyut, kalin, en_fazla):
    """Kelimeleri en_fazla px genişliğe göre satırlara böler."""
    satirlar, simdiki = [], ""
    for k in str(metin).split():
        aday = (simdiki + " " + k).strip()
        if simdiki and metin_genisligi(aday, boyut, kalin) > en_fazla:
            satirlar.append(simdiki)
            simdiki = k
        else:
            simdiki = aday
    if simdiki:
        satirlar.append(simdiki)
    return satirlar or [""]


def _baslik_olc(baslik, en_fazla=330, boyut=13.5):
    """'Grafik: Ağaç Sayıları' → (önek, satırlar, genişlik, yükseklik). Önek kalın, kalanı normal."""
    if not baslik:
        return None
    if ":" in baslik and baslik.index(":") < 12:
        onek, kalan = baslik.split(":", 1)
        onek, kalan = onek + ":", kalan.strip()
    else:
        onek, kalan = "", baslik
    ow = metin_genisligi(onek, boyut, True) + (5 if onek else 0)
    satirlar = _satirla(kalan, boyut, False, en_fazla - ow)
    w = ow + max(metin_genisligi(s, boyut) for s in satirlar)
    return onek, satirlar, w, len(satirlar) * (boyut + 4) + 2, ow


def _baslik_ciz(c, olcu, x_orta, y_ust, boyut=13.5):
    if not olcu:
        return
    onek, satirlar, w, h, ow = olcu
    x0 = x_orta - w / 2
    y = y_ust + boyut
    if onek:
        c.metin(x0, y, onek, boyut, True, hiza="sol")
    for s in satirlar:
        c.metin(x0 + ow, y, s, boyut, False, hiza="sol")
        y += boyut + 4


def _ok(c, x1, y1, x2, y2, kal=1.6):
    c.cizgi(x1, y1, x2, y2, METIN, kal)
    a = math.atan2(y2 - y1, x2 - x1)
    u = 7
    p1 = (x2 - u * math.cos(a - 0.42), y2 - u * math.sin(a - 0.42))
    p2 = (x2 - u * math.cos(a + 0.42), y2 - u * math.sin(a + 0.42))
    c.yol(f"M{x2:.1f} {y2:.1f} L{p1[0]:.1f} {p1[1]:.1f} L{p2[0]:.1f} {p2[1]:.1f} Z", dolgu=METIN, kenar=METIN, kalinlik=1)


def _isaret(c, x, y, tur, m, r=4.6):
    d, k = renk(m, 2), renk(m, 3)
    if tur == "kare":
        c.ekle(f'<rect x="{x - r:.1f}" y="{y - r:.1f}" width="{2 * r:.1f}" height="{2 * r:.1f}" fill="{d}" stroke="{k}" stroke-width="1.3"/>')
    elif tur == "ucgen":
        h = r * 1.25
        c.ekle(f'<path d="M{x:.1f} {y - h:.1f} L{x + h:.1f} {y + h * 0.75:.1f} L{x - h:.1f} {y + h * 0.75:.1f} Z" fill="{d}" stroke="{k}" stroke-width="1.3" stroke-linejoin="round"/>')
    elif tur == "eskenar":
        c.ekle(f'<path d="M{x:.1f} {y - r * 1.3:.1f} L{x + r * 1.3:.1f} {y:.1f} L{x:.1f} {y + r * 1.3:.1f} L{x - r * 1.3:.1f} {y:.1f} Z" fill="{d}" stroke="{k}" stroke-width="1.3" stroke-linejoin="round"/>')
    else:
        c.daire(x, y, r, d, k, 1.3)


def _eksen_metni_olc(x_baslik, boyut=13):
    if not x_baslik:
        return [], 0
    satirlar = str(x_baslik).split("\n")
    return satirlar, max(metin_genisligi(s, boyut) for s in satirlar)


def _cerceve(n_sutun, sutun_gen, yuk, seriler, baslik, y_baslik, x_baslik, lejant, kat_yuk, lej_tip):
    """Eksenli grafik tuvali. (c, x0, y0) döner; çizim alanı x0..x0+W, y0..y0+yuk (y0 üst)."""
    W = n_sutun * sutun_gen
    xs, xw = _eksen_metni_olc(x_baslik)
    lej = lejant if lejant is not None else len(seriler) > 1
    lej_w = 0
    if lej:
        lej_w = max(mat_genislik(s["ad"], 13) for s in seriler) + (22 if lej_tip == "kutu" else 32)
    sol = 30
    if y_baslik:
        sol = max(sol, 14)
    sag = max(22 + (xw + 6 if xw else 0), lej_w + 14)
    bas = _baslik_olc(baslik, max(330, W + sol + sag - 10))
    ust = 4 + (bas[3] + 6 if bas else 0) + (20 if y_baslik else 0) + 16
    H = ust + yuk + kat_yuk + 4
    TW = sol + W + sag
    if bas:
        TW = max(TW, bas[2] + 8)
    c = Cizim(TW, H, "lgsg")
    x0 = sol
    if bas and bas[2] + 8 > sol + W + sag:
        pass
    _baslik_ciz(c, bas, TW / 2, 4)
    if y_baslik:
        c.metin(max(2, x0 - 16), ust - 20, y_baslik, 13, False, hiza="sol")
    y0 = ust
    if xs:
        yy = y0 + yuk + 5 - (len(xs) - 1) * 8
        for s in xs:
            c.metin(x0 + W + 24, yy, s, 13, False, hiza="sol")
            yy += 16
    if lej:
        ly = y0 + 4
        for s in seriler:
            m = s["malzeme"]
            if lej_tip == "kutu":
                c.ekle(f'<rect x="{x0 + W + 14:.1f}" y="{ly:.1f}" width="14" height="14" fill="{renk(m, 0)}" stroke="{renk(m, 3)}" stroke-width="1.2"/>')
                c.metin(x0 + W + 34, ly + 11.5, s["ad"], 13, False, hiza="sol")
            else:
                c.cizgi(x0 + W + 12, ly + 7, x0 + W + 36, ly + 7, renk(m, 3), 2.2)
                _isaret(c, x0 + W + 24, ly + 7, s["isaret"], m, 4)
                c.metin(x0 + W + 42, ly + 11.5, s["ad"], 13, False, hiza="sol")
            ly += 20
    return c, x0, y0, W


def _kategori_yazilari(c, x_merkezleri, y, kategoriler, dikey):
    for x, k in zip(x_merkezleri, kategoriler):
        if dikey:
            c.ekle(f'<g transform="rotate(-90 {x + 4.5:.1f} {y + 2:.1f})">')
            c.metin(x + 4.5, y + 2, k, 13, False, hiza="sag")
            c.ekle("</g>")
        else:
            c.metin(x, y + 15, k, 13, False)


def _kat_yuk(kategoriler, dikey):
    return (max(metin_genisligi(k, 13) for k in kategoriler) + 8) if dikey else 22


# ------------------------------------------------------------------ sütun grafiği (LGS)
def lgs_sutun(kategoriler, seriler, zemin="kareli", satir=None, ymax=None, adim=None, isaretler=None,
              hucre=16, sutun_gen=22, yuk=130, baslik=None, y_baslik=None, x_baslik=None, lejant=None,
              grup_bosluk=None, kenar=1, kat_dikey=False, malzemeler=None, gizli=()):
    """LGS tarzı sütun grafiği. Sütunların üstüne sayı yazılmaz.

    zemin="kareli"   birim kareli zemin; değerler KARE sayısıdır. Ölçek metinde verilir (bir değer ya da toplam).
                     isaretler=[(kare, "metin")] verilirse y ekseninde o değerler yazılır (ör. [(0, "0")]).
    zemin="isaretli" gerçek değerler; y ekseninde yalnız `isaretler` (boşsa sütunların değerleri) yazılır ve
                     eksenden sütun tepesine kesik çizgi çekilir (LGS 2020-13, 2026-19 gibi).
    zemin="olcekli"  gerçek değerler; `adim` aralıklı düzenli ölçek ve soluk yatay çizgiler.
    seriler: [3, 5, 2] ya da [{"ad": "Kadın", "degerler": [...], "malzeme": "sari"}, …] (en çok 3 seri).
    malzemeler: tek seride kategori başına renk listesi; çok seride seri renkleri.
    gizli: [(seri, kategori)] — o sütun çizilmez, yerine '?' kutusu konur.
    """
    seriler = _seriler(seriler, malzemeler)
    n, k = len(kategoriler), len(seriler)
    gb = grup_bosluk if grup_bosluk is not None else (2 if k == 1 else 1)
    n_sutun = 2 * kenar + n * k + (n - 1) * gb
    gizli = [tuple(g) for g in gizli]
    tum = [v for s in seriler for v in s["degerler"] if v is not None]
    if zemin == "kareli":
        satir = satir or int(math.ceil(max(tum))) + 1
        sw, H = hucre, satir * hucre
        olcek = lambda v: v * hucre  # noqa: E731
    else:
        sw, H = sutun_gen, yuk
        ymax = ymax or max(tum) * 1.15
        olcek = lambda v: v / ymax * yuk  # noqa: E731
    kat_yuk = _kat_yuk(kategoriler, kat_dikey)
    c, x0, y0, W = _cerceve(n_sutun, sw, H, seriler, baslik, y_baslik, x_baslik, lejant, kat_yuk, "kutu")
    taban = y0 + H
    if zemin == "kareli":
        for i in range(n_sutun + 1):
            c.cizgi(x0 + i * sw, y0, x0 + i * sw, taban, IZGARA, 1)
        for j in range(satir + 1):
            c.cizgi(x0, y0 + j * hucre, x0 + W, y0 + j * hucre, IZGARA, 1)
        for kare, yazi in (isaretler or []):
            c.metin(x0 - 7, taban - kare * hucre + 4.5, _s(yazi), 13, False, hiza="sag")
    elif zemin == "olcekli":
        adim = adim or max(1, round(ymax / 5))
        for i in range(int(ymax // adim) + 1):
            v = i * adim
            y = taban - olcek(v)
            if v:
                c.cizgi(x0, y, x0 + W, y, "#E3E8E5", 1)
            c.cizgi(x0 - 4, y, x0, y, METIN, 1.2)
            c.metin(x0 - 8, y + 4.5, _s(v), 13, False, hiza="sag")
    # sütunlar
    merkezler, tepeler = [], {}
    for j in range(n):
        g0 = kenar + j * (k + gb)
        merkezler.append(x0 + (g0 + k / 2) * sw)
        for i, s in enumerate(seriler):
            m = s["malzeme"]
            if k == 1 and malzemeler and len(malzemeler) >= n:
                m = malzemeler[j]  # tek seride her kategori kendi rengiyle (LGS 2025-17 gibi)
            v = s["degerler"][j]
            x = x0 + (g0 + i) * sw
            if (i, j) in gizli or v is None:
                h = 2 * hucre if zemin == "kareli" else 30
                c.ekle(f'<rect x="{x + 1:.1f}" y="{taban - h:.1f}" width="{sw - 2:.1f}" height="{h:.1f}" fill="#ffffff" '
                       f'stroke="{renk(m, 3)}" stroke-width="1.3" stroke-dasharray="4 3"/>')
                c.metin(x + sw / 2, taban - h / 2 + 5, "?", 14, True, renk(m, 3))
                continue
            if v > 0:
                c.ekle(f'<rect x="{x:.1f}" y="{taban - olcek(v):.1f}" width="{sw:.1f}" height="{olcek(v):.1f}" '
                       f'fill="{c.gecis(m, [renk(m, 0), renk(m, 1)])}" stroke="{renk(m, 3)}" stroke-width="1.3"/>')
            tepeler.setdefault(v, []).append(x)
    if zemin == "isaretli":
        degerler = isaretler if isaretler is not None else sorted(tepeler)
        for v in degerler:
            y = taban - olcek(v)
            if v and v in tepeler:
                c.ekle(f'<line x1="{x0:.1f}" y1="{y:.1f}" x2="{max(tepeler[v]):.1f}" y2="{y:.1f}" stroke="{R["mercan"]}" '
                       f'stroke-width="1.1" stroke-dasharray="4 3"/>')
            c.cizgi(x0 - 4, y, x0, y, METIN, 1.2)
            c.metin(x0 - 8, y + 4.5, _s(v), 13, False, hiza="sag")
        if 0 not in degerler:
            c.metin(x0 - 8, taban + 4.5, "0", 13, False, hiza="sag")
    _kategori_yazilari(c, merkezler, taban + 2, kategoriler, kat_dikey)
    _ok(c, x0, taban, x0, y0 - 14)
    _ok(c, x0, taban, x0 + W + 18, taban)
    return c


# ------------------------------------------------------------------ çizgi grafiği (LGS)
def lgs_cizgi(kategoriler, seriler, zemin="kareli", satir=None, ymax=None, adim=None, isaretler=None,
              hucre=16, aralik=2, sutun_gen=44, yuk=130, baslik=None, y_baslik=None, x_baslik=None, lejant=None,
              kat_dikey=False, malzemeler=None):
    """LGS tarzı çizgi grafiği (en çok 3 seri). Noktaların yanına sayı yazılmaz.

    zemin="kareli": değerler KARE sayısıdır; kategoriler `aralik` kare arayla dikey ızgara çizgilerine oturur.
    zemin="isaretli": gerçek değerler; y ekseninde yalnız `isaretler` (boşsa noktaların değerleri) yazılır ve
                      eksenden noktaya kesik çizgi çekilir.
    zemin="olcekli": `adim` aralıklı düzenli ölçek.
    """
    seriler = _seriler(seriler, malzemeler or ["mavi", "turuncu", "yesil"])
    n = len(kategoriler)
    tum = [v for s in seriler for v in s["degerler"] if v is not None]
    if zemin == "kareli":
        satir = satir or int(math.ceil(max(tum))) + 1
        sw = hucre
        n_sutun = aralik * (n - 1) + 2
        H = satir * hucre
        X = lambda j: x0 + (1 + j * aralik) * hucre  # noqa: E731
        olcek = lambda v: v * hucre  # noqa: E731
    else:
        sw = sutun_gen
        n_sutun = n
        H = yuk
        ymax = ymax or max(tum) * 1.15
        X = lambda j: x0 + (j + 0.5) * sutun_gen  # noqa: E731
        olcek = lambda v: v / ymax * yuk  # noqa: E731
    kat_yuk = _kat_yuk(kategoriler, kat_dikey)
    c, x0, y0, W = _cerceve(n_sutun, sw, H, seriler, baslik, y_baslik, x_baslik, lejant, kat_yuk, "cizgi")
    taban = y0 + H
    if zemin == "kareli":
        for i in range(n_sutun + 1):
            c.cizgi(x0 + i * sw, y0, x0 + i * sw, taban, IZGARA, 1)
        for j in range(satir + 1):
            c.cizgi(x0, y0 + j * hucre, x0 + W, y0 + j * hucre, IZGARA, 1)
        for kare, yazi in (isaretler or []):
            c.metin(x0 - 7, taban - kare * hucre + 4.5, _s(yazi), 13, False, hiza="sag")
    elif zemin == "olcekli":
        adim = adim or max(1, round(ymax / 5))
        for i in range(int(ymax // adim) + 1):
            v = i * adim
            y = taban - olcek(v)
            if v:
                c.cizgi(x0, y, x0 + W, y, "#E3E8E5", 1)
            c.cizgi(x0 - 4, y, x0, y, METIN, 1.2)
            c.metin(x0 - 8, y + 4.5, _s(v), 13, False, hiza="sag")
    else:
        degerler = isaretler if isaretler is not None else sorted(set(tum))
        for v in degerler:
            y = taban - olcek(v)
            noktalar = [X(j) for s in seriler for j, d in enumerate(s["degerler"]) if d == v]
            if v and noktalar:
                c.ekle(f'<line x1="{x0:.1f}" y1="{y:.1f}" x2="{max(noktalar):.1f}" y2="{y:.1f}" stroke="{R["mercan"]}" '
                       f'stroke-width="1.1" stroke-dasharray="4 3"/>')
            c.cizgi(x0 - 4, y, x0, y, METIN, 1.2)
            c.metin(x0 - 8, y + 4.5, _s(v), 13, False, hiza="sag")
        if 0 not in degerler:
            c.metin(x0 - 8, taban + 4.5, "0", 13, False, hiza="sag")
    for j in range(n):
        c.cizgi(X(j), taban, X(j), taban + 4, METIN, 1.2)
    _kategori_yazilari(c, [X(j) for j in range(n)], taban + 2, kategoriler, kat_dikey)
    for s in seriler:
        m = s["malzeme"]
        d, yeni_parca = [], True  # değeri None olan noktada çizgi kesilir (gösterilmeyen değer)
        for j, v in enumerate(s["degerler"]):
            if v is None:
                yeni_parca = True
                continue
            d.append(f"{'M' if yeni_parca else 'L'}{X(j):.1f} {taban - olcek(v):.1f}")
            yeni_parca = False
        c.yol(" ".join(d), kenar=renk(m, 3), kalinlik=2.2)
    for s in seriler:
        for j, v in enumerate(s["degerler"]):
            if v is not None:
                _isaret(c, X(j), taban - olcek(v), s["isaret"], s["malzeme"])
    _ok(c, x0, taban, x0, y0 - 14)
    _ok(c, x0, taban, x0 + W + 18, taban)
    return c


# ------------------------------------------------------------------ tablo
def tablo(basliklar, satirlar, genislikler=None, boyut=14, satir_yuk=30, baslik=None, renk_="mavi",
          ilk_sutun_kalin=False, vurgu=(), kapali=(), kapali_yazi=""):
    """MEB tarzı tablo. basliklar: ['Bloklar', 'Ücret (TL)'] ya da None; satirlar: [['A', 20], …].
    baslik: 'Tablo: Bloklara Göre Bilet Ücretleri' (önek kalın). vurgu: [(satır, sütun)] sarı hücre.
    kapali: [(satır, sütun)] mavi kartla kapatılmış hücre (içine kapali_yazi yazılır; LGS 2024-19 gibi)."""
    ncol = len(satirlar[0]) if satirlar else len(basliklar)
    if genislikler is None:
        genislikler = []
        for j in range(ncol):
            w = mat_genislik(str(basliklar[j]), boyut, True) if basliklar else 0
            for r_ in satirlar:
                w = max(w, mat_genislik(_s(r_[j]), boyut, ilk_sutun_kalin and j == 0))
            genislikler.append(w + 24)
    tw = sum(genislikler)
    bas = _baslik_olc(baslik, max(tw, 300))
    ust = 4 + (bas[3] + 8 if bas else 0)  # başlık, grafik başlıklarıyla aynı yükseklikte (üstten 4 px)
    nrow = len(satirlar) + (1 if basliklar else 0)
    th = nrow * satir_yuk
    TW = max(tw + 4, (bas[2] + 8) if bas else 0)
    c = Cizim(TW, ust + th + 4, "tablo")
    _baslik_ciz(c, bas, TW / 2, 4)
    x0, y0 = (TW - tw) / 2, ust
    zemin, kenar = pastel(renk_)
    c.ekle(f'<rect x="{x0:.1f}" y="{y0}" width="{tw:.1f}" height="{th:.1f}" fill="#ffffff"/>')
    if basliklar:
        c.ekle(f'<rect x="{x0:.1f}" y="{y0}" width="{tw:.1f}" height="{satir_yuk}" fill="{zemin}"/>')
    ek = 1 if basliklar else 0
    for (ri, ci) in vurgu:
        c.ekle(f'<rect x="{x0 + sum(genislikler[:ci]):.1f}" y="{y0 + (ri + ek) * satir_yuk:.1f}" width="{genislikler[ci]:.1f}" '
               f'height="{satir_yuk}" fill="{pastel("sari")[0]}"/>')
    kap = [tuple(k) for k in kapali]
    for (ri, ci) in kap:
        c.ekle(f'<rect x="{x0 + sum(genislikler[:ci]) + 1:.1f}" y="{y0 + (ri + ek) * satir_yuk + 1:.1f}" '
               f'width="{genislikler[ci] - 2:.1f}" height="{satir_yuk - 2}" fill="{renk("mavi", 1)}"/>')
    y = y0
    if basliklar:
        x = x0
        for j, b in enumerate(basliklar):
            c.metin(x + genislikler[j] / 2, y + satir_yuk / 2 + boyut * 0.36, str(b), boyut, True)
            x += genislikler[j]
        y += satir_yuk
    for ri, r_ in enumerate(satirlar):
        x = x0
        for j, v in enumerate(r_):
            yazi = kapali_yazi if (ri, j) in kap else _s(v)
            c.metin(x + genislikler[j] / 2, y + satir_yuk / 2 + boyut * 0.36, yazi, boyut, ilk_sutun_kalin and j == 0)
            x += genislikler[j]
        y += satir_yuk
    for i in range(1, nrow):
        c.cizgi(x0, y0 + i * satir_yuk, x0 + tw, y0 + i * satir_yuk, kenar, 1.2)
    x = x0
    for w in genislikler[:-1]:
        x += w
        c.cizgi(x, y0, x, y0 + th, kenar, 1.2)
    c.ekle(f'<rect x="{x0:.1f}" y="{y0}" width="{tw:.1f}" height="{th:.1f}" fill="none" stroke="{kenar}" stroke-width="1.6"/>')
    return c


# ------------------------------------------------------------------ olasılık nesneleri
def _top(c, x, y, r, m, yazi=None, yazi_boyut=12):
    c.ekle(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{c.gecis(m, [renk(m, 0), renk(m, 1), renk(m, 2)])}" '
           f'stroke="{renk(m, 3)}" stroke-width="1.3"/>')
    c.ekle(f'<ellipse cx="{x - r * 0.35:.1f}" cy="{y - r * 0.4:.1f}" rx="{r * 0.32:.1f}" ry="{r * 0.2:.1f}" '
           f'fill="#ffffff" opacity="0.55"/>')
    if yazi is not None:
        c.metin(x, y + yazi_boyut * 0.36, str(yazi), yazi_boyut, True, METIN)


def _top_listesi(toplar):
    out = []
    for t in toplar or []:
        if isinstance(t, str):
            out.append((t, None))
        elif isinstance(t, dict):
            out.extend([(t["malzeme"], t.get("yazi"))] * t.get("adet", 1))
        else:
            out.extend([(t[0], t[2] if len(t) > 2 else None)] * t[1])
    return out


def torba(toplar=None, etiket=None, top_r=11, sutun_sayisi=None, malzeme="yesil", gen=None):
    """Bez torba. toplar=None → LGS'deki gibi kapalı torba, etiket gövdede yazar ('1. Torba').
    toplar=[("mavi", 3), ("kirmizi", 2)] → içindeki toplar görünür (ör. anahtar soruda); etiket altta."""
    liste = _top_listesi(toplar)
    n = len(liste)
    d = 2 * top_r + 4
    if n:
        sut = sutun_sayisi or max(3, min(6, math.ceil(math.sqrt(n * 1.6))))
        sat = math.ceil(n / sut)
        w, h = sut * d + 2 * top_r + 22, sat * d + 46
    else:
        w = gen or max(96, (metin_genisligi(etiket or "", 14, True) + 40))
        h = w * 0.78
    nw = w * 0.2
    W, H = w + 12, h + 30 + (34 if (etiket and n) else 0)
    c = Cizim(W, H, "torba")
    cx, ny = W / 2, 22
    c.golge(cx, ny + h + 2, w * 0.45)
    govde = (f"M{cx - nw:.1f} {ny} C{cx - w / 2 - 4:.1f} {ny + 10:.1f} {cx - w / 2 - 2:.1f} {ny + h:.1f} {cx - w * 0.3:.1f} {ny + h:.1f} "
             f"L{cx + w * 0.3:.1f} {ny + h:.1f} C{cx + w / 2 + 2:.1f} {ny + h:.1f} {cx + w / 2 + 4:.1f} {ny + 10:.1f} {cx + nw:.1f} {ny} Z")
    c.yol(govde, dolgu=c.gecis(malzeme, [renk(malzeme, 0), renk(malzeme, 1)]), kenar=renk(malzeme, 3), kalinlik=1.6)
    c.yol(f"M{cx - nw:.1f} {ny} L{cx - nw - 12:.1f} {ny - 16} L{cx + nw + 12:.1f} {ny - 16} L{cx + nw:.1f} {ny} Z",
          dolgu=renk(malzeme, 1), kenar=renk(malzeme, 3), kalinlik=1.4)
    c.ekle(f'<rect x="{cx - nw - 3:.1f}" y="{ny - 4:.1f}" width="{2 * nw + 6:.1f}" height="8" rx="4" fill="{R["koyu"]}"/>')
    if n:
        y0 = ny + h - 14 - top_r - (sat - 1) * d
        k = 0
        for i in range(sat):
            sn = min(sut, n - k)
            x0 = cx - (sn - 1) * d / 2
            for j in range(sn):
                m, yazi = liste[k]
                _top(c, x0 + j * d, y0 + i * d, top_r, m, yazi)
                k += 1
        if etiket:
            c.etiket(cx, ny + h + 22, etiket, 14, "gri")
    elif etiket:
        c.metin(cx, ny + h * 0.62, etiket, 14, True)
    return c


def top_kutusu(toplar, etiket=None, top_r=11, sutun_sayisi=None, malzeme="cam", etiket_renk="mavi"):
    """Ön yüzü saydam kutu; içindeki toplar görünür."""
    liste = _top_listesi(toplar)
    n = len(liste)
    d = 2 * top_r + 4
    sut = sutun_sayisi or max(3, min(7, math.ceil(math.sqrt(n * 1.8))))
    sat = math.ceil(n / sut)
    w, h = sut * d + 20, sat * d + 18
    W, H = w + 24, h + 24 + (34 if etiket else 0)
    c = Cizim(W, H, "tkutu")
    x0, y0 = 12, 12
    c.golge(W / 2, y0 + h + 3, w * 0.5)
    c.kutu(x0, y0, w, h, malzeme, r=6, kalinlik=1.6)
    k = 0
    for i in range(sat):
        sn = min(sut, n - k)
        bx = W / 2 - (sn - 1) * d / 2
        for j in range(sn):
            m, yazi = liste[k]
            _top(c, bx + j * d, y0 + h - 10 - top_r - i * d, top_r, m, yazi)
            k += 1
    if etiket:
        c.etiket(W / 2, y0 + h + 22, etiket, 14, etiket_renk)
    return c


def cark(dilimler, r=72, metin_boyut=15, baslangic=-90, etiket=None):
    """Dilimli çark ve tepede sabit ibre. dilimler: [{"metin": "1", "malzeme": "mavi", "pay": 1}] (pay: dilim büyüklüğü)."""
    W, H = 2 * r + 24, 2 * r + 40 + (34 if etiket else 0)
    c = Cizim(W, H, "cark")
    cx, cy = W / 2, r + 28
    c.golge(cx, cy + r + 4, r * 0.8)
    toplam = sum(d.get("pay", 1) for d in dilimler)
    a = baslangic
    for d in dilimler:
        aci = 360 * d.get("pay", 1) / toplam
        a1, a2 = math.radians(a), math.radians(a + aci)
        x1, y1 = cx + r * math.cos(a1), cy + r * math.sin(a1)
        x2, y2 = cx + r * math.cos(a2), cy + r * math.sin(a2)
        m = d.get("malzeme", "mavi")
        c.yol(f"M{cx:.1f} {cy:.1f} L{x1:.1f} {y1:.1f} A{r} {r} 0 {1 if aci > 180 else 0} 1 {x2:.1f} {y2:.1f} Z",
              dolgu=renk(m, 1), kenar=R["koyu"], kalinlik=1.5)
        if d.get("metin") is not None:
            orta = math.radians(a + aci / 2)
            c.metin(cx + r * 0.64 * math.cos(orta), cy + r * 0.64 * math.sin(orta) + metin_boyut * 0.36,
                    str(d["metin"]), metin_boyut, True)
        a += aci
    c.daire(cx, cy, r, "none", R["koyu"], 2.2)
    c.daire(cx, cy, 7, renk("gri", 1), R["koyu"], 1.5)
    c.yol(f"M{cx - 9:.1f} {cy - r - 18:.1f} L{cx + 9:.1f} {cy - r - 18:.1f} L{cx:.1f} {cy - r + 6:.1f} Z",
          dolgu=R["mercan"], kenar="#8E2A20", kalinlik=1.3)
    if etiket:
        c.etiket(cx, cy + r + 24, etiket, 14, "gri")
    return c


def kartlar(metinler, malzeme="krem", gen=46, yuk=60, bosluk=10, ters=(), boyut=20, malzemeler=None, alt_yazilar=None):
    """Yan yana kartlar. ters: arkası dönük kartların sırası (0'dan). alt_yazilar: kartların altındaki küçük yazı."""
    n = len(metinler)
    W = n * gen + (n - 1) * bosluk + 8
    c = Cizim(W, yuk + 12 + (20 if alt_yazilar else 0), "kart")
    for i, t in enumerate(metinler):
        x = 4 + i * (gen + bosluk)
        if i in ters:
            c.kutu(x, 4, gen, yuk, "petrol", r=6, kalinlik=1.5)
            c.ekle(f'<rect x="{x + 5}" y="9" width="{gen - 10}" height="{yuk - 10}" rx="4" fill="none" stroke="#ffffff" stroke-opacity="0.5" stroke-width="1.2"/>')
            c.metin(x + gen / 2, 4 + yuk / 2 + 7, "?", 19, True, "#ffffff")
        else:
            c.kutu(x, 4, gen, yuk, (malzemeler[i] if malzemeler else malzeme), r=6, kalinlik=1.5)
            c.metin(x + gen / 2, 4 + yuk / 2 + boyut * 0.36, str(t), boyut, True)
        if alt_yazilar:
            c.metin(x + gen / 2, yuk + 24, str(alt_yazilar[i]), 12.5, False, GRI)
    return c


def zar(deger, boyut=46, malzeme="krem"):
    c = Cizim(boyut + 6, boyut + 6, "zar")
    c.kutu(3, 3, boyut, boyut, malzeme, r=8, kalinlik=1.5)
    q = boyut / 4
    yer = {1: [(2, 2)], 2: [(1, 1), (3, 3)], 3: [(1, 1), (2, 2), (3, 3)], 4: [(1, 1), (3, 1), (1, 3), (3, 3)],
           5: [(1, 1), (3, 1), (2, 2), (1, 3), (3, 3)], 6: [(1, 1), (3, 1), (1, 2), (3, 2), (1, 3), (3, 3)]}[deger]
    for a, b in yer:
        c.daire(3 + a * q, 3 + b * q, boyut * 0.085, R["koyu"])
    return c


def top_dizisi(toplar, top_r=14, bosluk=8, yazi_boyut=13):
    """Yan yana renkli/numaralı toplar: [("mavi", 1, "3"), …] ya da ["mavi", …]."""
    liste = _top_listesi(toplar)
    n = len(liste)
    c = Cizim(n * 2 * top_r + (n - 1) * bosluk + 8, 2 * top_r + 10, "top")
    for i, (m, yazi) in enumerate(liste):
        _top(c, 4 + top_r + i * (2 * top_r + bosluk), top_r + 4, top_r, m, yazi, yazi_boyut)
    return c


def etiketli_kutu(etiket, gen=92, yuk=72, der=26, malzeme="krem", boyut=16):
    """Önden görünen, üstü ve yanı kısaltılmış (LGS 2023-20 gibi) kutu; ön yüzde etiket (I, II, A …)."""
    W, H = gen + der + 8, yuk + der * 0.6 + 8
    c = Cizim(W, H, "ekutu")
    x0, y0, dy = 4, 4 + der * 0.6, der * 0.6
    k = renk(malzeme, 3)
    c.yol(f"M{x0} {y0} L{x0 + der:.1f} {y0 - dy:.1f} L{x0 + gen + der:.1f} {y0 - dy:.1f} L{x0 + gen} {y0} Z",
          dolgu=renk(malzeme, 1), kenar=k, kalinlik=1.4)
    c.yol(f"M{x0 + gen} {y0} L{x0 + gen + der:.1f} {y0 - dy:.1f} L{x0 + gen + der:.1f} {y0 + yuk - dy:.1f} L{x0 + gen} {y0 + yuk} Z",
          dolgu=renk(malzeme, 2), kenar=k, kalinlik=1.4)
    c.ekle(f'<rect x="{x0}" y="{y0:.1f}" width="{gen}" height="{yuk}" fill="{c.gecis(malzeme, [renk(malzeme, 0), renk(malzeme, 1)])}" stroke="{k}" stroke-width="1.4"/>')
    c.metin(x0 + gen / 2, y0 + yuk / 2 + boyut * 0.36, str(etiket), boyut, True)
    return c


def abakus(degerler, basamaklar=None, boncuk_r=11, cubuk_yuk=150, ara=70, malzeme="mavi", altta_deger=True):
    """Abaküs: her çubukta değer kadar boncuk (LGS 2023-5). basamaklar: çubukların altındaki ad (yoksa değer yazılır)."""
    n = len(degerler)
    W = (n - 1) * ara + 2 * boncuk_r + 60
    H = cubuk_yuk + 44
    c = Cizim(W, H, "abakus")
    x0 = 30 + boncuk_r
    taban = cubuk_yuk + 8
    c.kutu(10, taban, W - 20, 12, "kahve", r=5, kalinlik=1.3)
    for i, d in enumerate(degerler):
        x = x0 + i * ara
        c.ekle(f'<rect x="{x - 3}" y="8" width="6" height="{taban - 8}" rx="3" fill="{c.gecis("kahve", [renk("kahve", 0), renk("kahve", 1)])}" stroke="{renk("kahve", 3)}" stroke-width="1"/>')
        for j in range(d):
            _top(c, x, taban - boncuk_r - 1 - j * (2 * boncuk_r + 1), boncuk_r, malzeme)
        yazi = basamaklar[i] if basamaklar else d
        c.metin(x, taban + 32, str(yazi), 14, False)
    return c


def boncuk_dizisi(dizi, renkler=None, r=14, ara=8, devam=True, harf=True):
    """İpe dizili harfli boncuklar (örnek 2025-2026_2-05 gibi). dizi: "MMMKK…"; renkler: {"M": "mavi", "K": "kirmizi"}."""
    renkler = renkler or {"M": "mavi", "K": "kirmizi", "S": "sari", "Y": "yesil", "T": "turuncu", "P": "pembe"}
    n = len(dizi)
    W = 20 + n * (2 * r + ara) + (40 if devam else 10)
    c = Cizim(W, 2 * r + 12, "boncuk")
    y = r + 6
    c.cizgi(6, y, W - (34 if devam else 6), y, "#3B2A24", 3)
    for i, h in enumerate(dizi):
        x = 16 + r + i * (2 * r + ara)
        _top(c, x, y, r, renkler.get(h, "gri"), h if harf else None, 12)
    if devam:
        c.metin(W - 18, y + 4, "· · ·", 14, True)
    return c


def kare_serit(dizi, renkler=None, hucre=34, harf=True, devam=False, bos=0):
    """Yan yana renkli kareler (LGS 2020-14, 2021-14 gibi). dizi: "SKMYT…"; bos: sondaki boş kare sayısı."""
    renkler = renkler or {"S": "sari", "K": "kirmizi", "M": "mavi", "Y": "yesil", "T": "turuncu", "P": "pembe", "B": "krem", "G": "gri"}
    n = len(dizi) + bos
    W = n * hucre + 8 + (40 if devam else 0)
    c = Cizim(W, hucre + 8, "serit")
    for i in range(n):
        x = 4 + i * hucre
        if i < len(dizi):
            m = renkler.get(dizi[i], "gri")
            c.ekle(f'<rect x="{x}" y="4" width="{hucre}" height="{hucre}" fill="{renk(m, 1)}" stroke="{R["koyu"]}" stroke-width="1.3"/>')
            if harf:
                c.metin(x + hucre / 2, 4 + hucre / 2 + 5, dizi[i], 14, True)
        else:
            c.ekle(f'<rect x="{x}" y="4" width="{hucre}" height="{hucre}" fill="#ffffff" stroke="{R["koyu"]}" stroke-width="1.3"/>')
    if devam:
        c.metin(4 + n * hucre + 20, 4 + hucre / 2 + 5, "· · ·", 14, True)
    return c


__all__ = ["lgs_sutun", "lgs_cizgi", "tablo", "torba", "top_kutusu", "cark", "kartlar", "zar", "top_dizisi",
           "etiketli_kutu", "abakus", "boncuk_dizisi", "kare_serit"]
