"""Hazır nesneler. Her fonksiyon içeriğine göre boyutlanmış bir Cizim döndürür.

Ölçek: sorudaki gerçek değerler değil, okunaklı oranlar kullanılır. Değer etiketleri
(√98 cm gibi) her zaman yazıyla verilir; öğrenci cetvelle ölçmeye çalışmamalı.
"""
from __future__ import annotations

import math
import random

from .stil import (Cizim, MALZEME, PASTEL, METIN, GRI, R, renk, pastel, mat_genislik,
                   metin_genisligi)


# ------------------------------------------------------------------ cetvel
def cetvel(bas=0, son=10, birim="cm", olcek=44, ince=False, cubuklar=(), ortuler=(),
           ust_etiket_boyut=13):
    """Cetvel + üstünde çubuk/kapaklar.

    cubuklar: [{"bas": 2.4, "son": 8.3, "malzeme": "petrol"}]  (ucu ortüler altında kalabilir)
    ortuler:  [{"bas": 2, "son": 3, "etiket": "Sol ucu örten kapak"}]
    """
    n = son - bas
    sol = 24
    gen = n * olcek + 2 * sol + 26
    ust = 40 if ortuler else 12
    bar_y = ust + 6
    cet_y = bar_y + 44
    yuk = cet_y + 62
    c = Cizim(gen, yuk, "cetvel")
    X = lambda v: sol + (v - bas) * olcek

    # çubuklar
    for cb in cubuklar:
        x1, x2 = X(cb["bas"]), X(cb["son"])
        m = cb.get("malzeme", "petrol")
        c.kutu(x1, bar_y + 10, x2 - x1, 16, m, r=4)
        c.ekle(f'<rect x="{x1 + 4:.1f}" y="{bar_y + 13:.1f}" width="{x2 - x1 - 8:.1f}" height="3" rx="1.5" fill="#ffffff" opacity="0.55"/>')
    # örtüler (kapaklar)
    for o in ortuler:
        x1, x2 = X(o["bas"]), X(o["son"])
        c.kutu(x1, bar_y, x2 - x1, 36, "gri", r=4, dolgu=c.gecis("kapak", ["#7D8A90", "#5C6A71", "#4A575E"]),
               kenar="#3A454B")
        if o.get("etiket"):
            c.metin((x1 + x2) / 2, ust - 8, o["etiket"], ust_etiket_boyut, True, METIN)
            c.cizgi((x1 + x2) / 2, ust - 4, (x1 + x2) / 2, bar_y - 1, GRI, 1.1)
    # cetvel gövdesi
    c.golge(gen / 2, cet_y + 52, gen * 0.48, 6)
    c.kutu(6, cet_y, gen - 12, 46, "krem", r=6)
    for i in range(int(n * (10 if ince else 2)) + 1):
        v = bas + i / (10 if ince else 2)
        x = X(v)
        tam = abs(v - round(v)) < 1e-9
        yarim = abs(v * 2 - round(v * 2)) < 1e-9
        h = 16 if tam else (10 if yarim else 6)
        c.cizgi(x, cet_y, x, cet_y + h, METIN if tam else GRI, 1.4 if tam else 1.0)
        if tam:
            c.metin(x, cet_y + 34, str(int(round(v))), 14, True)
    c.metin(X(son) + 18, cet_y + 34, birim, 12, False, GRI)
    return c


# ------------------------------------------------------------------ sayı doğrusu
def sayi_dogrusu(bas, son, adim=1, olcek=60, noktalar=(), araliklar=()):
    """noktalar: [{"deger": 4.47, "etiket": "√20", "malzeme": "mercan"}]
    araliklar: [{"bas": 4, "son": 5, "malzeme": "sari"}]"""
    sol = 30
    n = son - bas
    gen = n * olcek + 2 * sol
    yuk = 110
    c = Cizim(gen, yuk, "sd")
    X = lambda v: sol + (v - bas) * olcek
    y = 62
    for a in araliklar:
        c.kutu(X(a["bas"]), y - 9, X(a["son"]) - X(a["bas"]), 18, a.get("malzeme", "sari"), r=9, kalinlik=0)
    c.cizgi(sol - 18, y, gen - sol + 18, y, METIN, 2)
    c.yol(f"M{gen - sol + 18} {y} l-9 -6 l0 12 z", dolgu=METIN)
    c.yol(f"M{sol - 18} {y} l9 -6 l0 12 z", dolgu=METIN)
    k = 0
    while bas + k * adim <= son + 1e-9:
        v = bas + k * adim
        c.cizgi(X(v), y - 8, X(v), y + 8, METIN, 1.6)
        c.metin(X(v), y + 30, f"{v:g}".replace(".", ","), 15, True)
        k += 1
    for p in noktalar:
        col = R.get(p.get("malzeme", "mercan"), renk(p.get("malzeme", "kirmizi"), 2))
        c.daire(X(p["deger"]), y, 6.5, col, "#ffffff", 2)
        if p.get("etiket"):
            c.metin(X(p["deger"]), y - 18, p["etiket"], 15, True, col)
    return c


# ------------------------------------------------------------------ ızgara / plan
def izgara(satir, sutun, hucre=30, bolgeler=(), cerceve="koyu", etiketler=()):
    """Birim karelerden plan. bolgeler: [{"dikdortgen": [r0,c0,r1,c1], "malzeme": "mavi"}]
    veya [{"hucreler": [[r,c],...], "malzeme": "seftali"}]. r1/c1 dahil değil.
    etiketler: [{"r": 1.5, "c": 2, "metin": "A"}] (hücre koordinatında)."""
    p = 10
    gen, yuk = sutun * hucre + 2 * p, satir * hucre + 2 * p
    c = Cizim(gen, yuk, "iz")
    c.ekle(f'<rect x="{p}" y="{p}" width="{sutun * hucre}" height="{satir * hucre}" fill="#ffffff"/>')
    for b in bolgeler:
        m = b.get("malzeme", "mavi")
        dolgu = renk(m, 1)
        hs = b.get("hucreler") or [
            (r, cc) for r in range(b["dikdortgen"][0], b["dikdortgen"][2])
            for cc in range(b["dikdortgen"][1], b["dikdortgen"][3])
        ]
        for r, cc in hs:
            c.ekle(f'<rect x="{p + cc * hucre}" y="{p + r * hucre}" width="{hucre}" height="{hucre}" fill="{dolgu}"/>')
    for i in range(satir + 1):
        c.cizgi(p, p + i * hucre, p + sutun * hucre, p + i * hucre, "#9AA5A0", 1)
    for j in range(sutun + 1):
        c.cizgi(p + j * hucre, p, p + j * hucre, p + satir * hucre, "#9AA5A0", 1)
    for b in bolgeler:
        if "dikdortgen" in b:
            r0, c0, r1, c1 = b["dikdortgen"]
            c.ekle(f'<rect x="{p + c0 * hucre}" y="{p + r0 * hucre}" width="{(c1 - c0) * hucre}" height="{(r1 - r0) * hucre}" '
                   f'fill="none" stroke="{renk(b.get("malzeme", "mavi"), 3)}" stroke-width="2.2"/>')
    if cerceve:
        c.ekle(f'<rect x="{p}" y="{p}" width="{sutun * hucre}" height="{satir * hucre}" fill="none" '
               f'stroke="{R["koyu"]}" stroke-width="2.4"/>')
    for e in etiketler:
        c.metin(p + e["c"] * hucre, p + e["r"] * hucre + 5, e["metin"], 15, True)
    return c


# ------------------------------------------------------------------ bölünmüş dikdörtgen
def bolunmus_dikdortgen(parcalar, gen=320, yuk=110, alt_etiket=True, olculer=()):
    """Yatay parçalara ayrılmış dikdörtgen (cam, tarla, duvar...).
    parcalar: [{"oran": 1, "malzeme": "nane", "etiket": "Kare cam"}]
    olculer: [{"kenar": "alt"|"ust"|"sol"|"sag", "metin": "√27 cm", "parca": 0}]"""
    sol_et = max([mat_genislik(o["metin"], 13, True) for o in olculer if o["kenar"] == "sol"] or [0])
    sag_et = max([mat_genislik(o["metin"], 13, True) for o in olculer if o["kenar"] == "sag"] or [0])
    p_sol = max(24, sol_et + 34)
    p_sag = max(24, sag_et + 34)
    p_ust = 34
    alt = 38 if alt_etiket else 10
    if any(o["kenar"] == "alt" for o in olculer):
        alt += 30
    W, H = gen + p_sol + p_sag, yuk + p_ust + alt
    c = Cizim(W, H, "bd")
    top = sum(x.get("oran", 1) for x in parcalar)
    x = p_sol
    sinirlar = []
    for pc in parcalar:
        w = gen * pc.get("oran", 1) / top
        m = pc.get("malzeme", "seftali")
        z, k = pastel(m)
        c.ekle(f'<rect x="{x:.1f}" y="{p_ust}" width="{w:.1f}" height="{yuk}" fill="{z}" stroke="{k}" stroke-width="1.6"/>')
        if alt_etiket and pc.get("etiket"):
            ek = 30 if any(o["kenar"] == "alt" for o in olculer) else 0
            c.metin(x + w / 2, p_ust + yuk + 22 + ek, pc["etiket"], 13, False, GRI)
        sinirlar.append((x, w))
        x += w
    c.ekle(f'<rect x="{p_sol}" y="{p_ust}" width="{gen}" height="{yuk}" fill="none" stroke="{R["koyu"]}" stroke-width="2"/>')
    for o in olculer:
        px, pw = sinirlar[o.get("parca", 0)] if "parca" in o else (p_sol, gen)
        if o["kenar"] == "ust":
            c.olcu_yatay(px, px + pw, p_ust - 12, o["metin"], 13)
        elif o["kenar"] == "alt":
            c.olcu_yatay(px, px + pw, p_ust + yuk + 12, o["metin"], 13, ust=False)
        elif o["kenar"] == "sol":
            c.olcu_dikey(p_sol - 14, p_ust, p_ust + yuk, o["metin"], 13, sag=False)
        else:
            c.olcu_dikey(p_sol + gen + 14, p_ust, p_ust + yuk, o["metin"], 13)
    return c


# ------------------------------------------------------------------ şeritler / levhalar
def seritler(seritler, olcek=40, satir_yuk=26, satir_ara=12, olculer=(), canli=False):
    """Üst üste/yan yana şeritler (levha, kumaş, bant...). Birim = olcek px.
    seritler: [{"bas": 0, "uzunluk": 7, "satir": 0, "malzeme": "mavi", "etiket": "√98 cm"}]
    olculer:  [{"bas": 5, "son": 7, "metin": "√8 cm"}]  -> en altta kesikli çizgilerle gösterilir"""
    sol = 24
    sag_uc = max(s["bas"] + s["uzunluk"] for s in seritler)
    sol_uc = min([s["bas"] for s in seritler] + [o["bas"] for o in olculer])
    sat = max(s.get("satir", 0) for s in seritler) + 1
    ek_alt = 58 if olculer else 8
    W = (sag_uc - sol_uc) * olcek + 2 * sol
    H = sat * (satir_yuk + satir_ara) + ek_alt
    c = Cizim(W, H, "sr")
    X = lambda v: sol + (v - sol_uc) * olcek
    Y = lambda r: 6 + r * (satir_yuk + satir_ara)
    alt_y = Y(sat) - satir_ara + 14
    for o in olculer:
        c.cizgi(X(o["bas"]), 4, X(o["bas"]), alt_y, GRI, 1.1, kesik=True)
        c.cizgi(X(o["son"]), 4, X(o["son"]), alt_y, GRI, 1.1, kesik=True)
    for s in seritler:
        x1, x2 = X(s["bas"]), X(s["bas"] + s["uzunluk"])
        y = Y(s.get("satir", 0))
        m = s.get("malzeme", "mavi")
        if canli:
            z, k = c.gecis(m, [renk(m, 0), renk(m, 1)]), renk(m, 3)
        else:
            z, k = pastel(m)
        c.ekle(f'<rect x="{x1:.1f}" y="{y:.1f}" width="{x2 - x1:.1f}" height="{satir_yuk}" rx="4" fill="{z}" stroke="{k}" stroke-width="1.5" opacity="0.96"/>')
        if s.get("etiket"):
            c.metin((x1 + x2) / 2, y + satir_yuk * 0.70, s["etiket"], 13, True)
    for o in olculer:
        c.olcu_yatay(X(o["bas"]), X(o["son"]), alt_y, None, uc=5)
        c.etiket((X(o["bas"]) + X(o["son"])) / 2, alt_y + 22, o["metin"], 12, "gri")
    return c


# ------------------------------------------------------------------ kitaplık / raf
def raf(raflar, genislik=420, kitap_yuk=78, bos_etiket="Bu bölüm boş"):
    """raflar: her raf bir liste: {"adet": 7, "kalinlik": 22, "malzeme": "mavi"} veya
    {"bos": True, "etiket": "Sözlükler bu bölüme konacak"} (kalan genişliği kaplar)."""
    kalas, yan = 9, 12
    W = genislik + 2 * yan + 20
    H = len(raflar) * (kitap_yuk + 14 + kalas) + kalas + 26
    c = Cizim(W, H, "raf")
    x0 = 10
    c.golge(W / 2, H - 8, W * 0.46, 7)
    ahsap = c.gecis("kahve")
    c.ekle(f'<rect x="{x0}" y="6" width="{genislik + 2 * yan}" height="{H - 26}" rx="5" fill="{ahsap}" stroke="{renk("kahve", 3)}" stroke-width="1.6"/>')
    c.ekle(f'<rect x="{x0 + yan}" y="{6 + kalas}" width="{genislik}" height="{H - 26 - 2 * kalas}" fill="#FBF5EA"/>')
    y = 6 + kalas
    for rf in raflar:
        x = x0 + yan + 2
        tavan = y + 14
        for g in rf:
            if g.get("bos"):
                w = x0 + yan + genislik - 2 - x
                c.ekle(f'<rect x="{x + 4:.1f}" y="{tavan + 4:.1f}" width="{w - 8:.1f}" height="{kitap_yuk - 8}" rx="6" '
                       f'fill="none" stroke="{GRI}" stroke-width="1.4" stroke-dasharray="6 5"/>')
                c.metin(x + w / 2, tavan + kitap_yuk / 2 + 5, g.get("etiket", bos_etiket), 12, False, GRI)
                x += w
                continue
            m = g.get("malzeme", "mavi")
            for _ in range(g.get("adet", 1)):
                w = g.get("kalinlik", 20)
                h = kitap_yuk - (0 if g.get("esit", True) else random.randint(0, 10))
                c.ekle(f'<rect x="{x:.1f}" y="{tavan + kitap_yuk - h:.1f}" width="{w - 2:.1f}" height="{h:.1f}" rx="2.5" '
                       f'fill="{c.gecis(m, [renk(m, 1), renk(m, 0), renk(m, 1)], dikey=False)}" stroke="{renk(m, 3)}" stroke-width="1.2"/>')
                for yy in (0.18, 0.78):
                    c.ekle(f'<rect x="{x + 2:.1f}" y="{tavan + kitap_yuk - h + h * yy:.1f}" width="{w - 6:.1f}" height="3" fill="{renk(m, 2)}" opacity="0.8"/>')
                x += w
        y = tavan + kitap_yuk
        c.ekle(f'<rect x="{x0 + yan - 2}" y="{y:.1f}" width="{genislik + 4}" height="{kalas}" fill="{ahsap}" stroke="{renk("kahve", 3)}" stroke-width="1.2"/>')
        y += kalas
    return c


# ------------------------------------------------------------------ kart destesi
def deste(malzeme="mavi", gen=150, kat=16, derinlik=46):
    """Üstten açılı görünen kart destesi (kenar çizgileri kartları gösterir)."""
    kh = 3.2
    on_h = kat * kh
    W, H = gen + derinlik + 20, on_h + derinlik * 0.55 + 30
    c = Cizim(W, H, "deste")
    x0, y0 = 8, 8
    dx, dy = derinlik, derinlik * 0.5
    c.golge(x0 + (gen + dx) / 2, H - 10, (gen + dx) * 0.5, 7)
    # üst yüz
    ust = f"M{x0} {y0 + dy} L{x0 + dx} {y0} L{x0 + dx + gen} {y0} L{x0 + gen} {y0 + dy} Z"
    c.yol(ust, dolgu=c.gecis("krem"), kenar=renk(malzeme, 3), kalinlik=1.4)
    # ön yüz
    c.ekle(f'<rect x="{x0}" y="{y0 + dy}" width="{gen}" height="{on_h}" fill="{c.gecis(malzeme)}" stroke="{renk(malzeme, 3)}" stroke-width="1.4"/>')
    # yan yüz
    yan = f"M{x0 + gen} {y0 + dy} L{x0 + gen + dx} {y0} L{x0 + gen + dx} {y0 + on_h} L{x0 + gen} {y0 + dy + on_h} Z"
    c.yol(yan, dolgu=renk(malzeme, 2), kenar=renk(malzeme, 3), kalinlik=1.4)
    for i in range(1, kat):
        y = y0 + dy + i * kh
        c.cizgi(x0 + 2, y, x0 + gen - 2, y, "#ffffff", 0.9)
        c.ekle(f'<line x1="{x0 + gen + 1}" y1="{y:.1f}" x2="{x0 + gen + dx - 1}" y2="{y - dy:.1f}" stroke="#ffffff" stroke-width="0.7" opacity="0.7"/>')
    return c


# ------------------------------------------------------------------ rulo (kurdele, kablo, kumaş)
def rulo(malzeme="mavi", cap=96, uzun_uc=True):
    """Önden görünen rulo: halkalar, karton göbek, sarkan uç."""
    W, H = cap * 1.45 + 16, cap * 1.18 + 20
    c = Cizim(W, H, "rulo")
    cx, cy, r = 10 + cap * 0.5, 8 + cap * 0.5, cap * 0.5
    derin = cap * 0.42
    c.golge(cx + derin * 0.5, cy + r + 6, r * 1.25, 7)
    # gövde (arkaya uzanan silindir)
    c.ekle(f'<rect x="{cx:.1f}" y="{cy - r:.1f}" width="{derin:.1f}" height="{2 * r:.1f}" fill="{c.gecis(malzeme, [renk(malzeme, 1), renk(malzeme, 2), renk(malzeme, 3)])}"/>')
    c.ekle(f'<ellipse cx="{cx + derin:.1f}" cy="{cy:.1f}" rx="{r * 0.34:.1f}" ry="{r:.1f}" fill="{renk(malzeme, 2)}" stroke="{renk(malzeme, 3)}" stroke-width="1.4"/>')
    c.cizgi(cx, cy - r, cx + derin, cy - r, renk(malzeme, 3), 1.4)
    c.cizgi(cx, cy + r, cx + derin, cy + r, renk(malzeme, 3), 1.4)
    # sarkan uç
    if uzun_uc:
        c.yol(f"M{cx + derin * 0.7:.1f} {cy + r * 0.96:.1f} q{-6:.1f} {r * 0.45:.1f} {-r * 0.9:.1f} {r * 0.42:.1f} "
              f"l{-4:.1f} {-r * 0.22:.1f} q{r * 0.75:.1f} {r * 0.02:.1f} {r * 0.86:.1f} {-r * 0.45:.1f} z",
              dolgu=renk(malzeme, 1), kenar=renk(malzeme, 3), kalinlik=1.3)
    # ön yüz: halkalar
    c.ekle(f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{r * 0.34:.1f}" ry="{r:.1f}" fill="{renk(malzeme, 1)}" stroke="{renk(malzeme, 3)}" stroke-width="1.6"/>')
    for k in range(1, 6):
        f = 1 - k * 0.11
        c.ekle(f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{r * 0.34 * f:.1f}" ry="{r * f:.1f}" fill="none" stroke="{renk(malzeme, 2 if k % 2 else 0)}" stroke-width="1.1"/>')
    c.ekle(f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{r * 0.13:.1f}" ry="{r * 0.36:.1f}" fill="{renk("kahve", 1)}" stroke="{renk("kahve", 3)}" stroke-width="1.3"/>')
    c.ekle(f'<ellipse cx="{cx + 1.5:.1f}" cy="{cy:.1f}" rx="{r * 0.07:.1f}" ry="{r * 0.24:.1f}" fill="{renk("kahve", 3)}" opacity="0.55"/>')
    return c


# ------------------------------------------------------------------ makara
def makara(malzeme="mavi", gen=100, yuk=140):
    W, H = gen + 24, yuk + 26
    c = Cizim(W, H, "makara")
    cx = W / 2
    ey = gen * 0.16
    c.golge(cx, H - 10, gen * 0.6, 7)
    ust_y, alt_y = 10 + ey, H - 16 - ey
    # gövde (iplik)
    gw = gen * 0.78
    c.ekle(f'<rect x="{cx - gw / 2:.1f}" y="{ust_y:.1f}" width="{gw:.1f}" height="{alt_y - ust_y:.1f}" fill="{c.silindir_gecis(malzeme)}"/>')
    random.seed(7)
    for i in range(int((alt_y - ust_y) / 4.2)):
        y = ust_y + 6 + i * 4.2
        c.ekle(f'<path d="M{cx - gw / 2 + 2:.1f} {y:.1f} Q{cx:.1f} {y + 3.4:.1f} {cx + gw / 2 - 2:.1f} {y + 0.8:.1f}" fill="none" stroke="{renk(malzeme, 3)}" stroke-width="0.8" opacity="0.55"/>')
    # alt flanş
    c.ekle(f'<ellipse cx="{cx:.1f}" cy="{alt_y + 6:.1f}" rx="{gen / 2:.1f}" ry="{ey:.1f}" fill="{renk("kahve", 2)}" stroke="{renk("kahve", 3)}" stroke-width="1.5"/>')
    c.ekle(f'<ellipse cx="{cx:.1f}" cy="{alt_y:.1f}" rx="{gen / 2:.1f}" ry="{ey:.1f}" fill="{c.gecis("kahve")}" stroke="{renk("kahve", 3)}" stroke-width="1.5"/>')
    c.ekle(f'<rect x="{cx - gw / 2:.1f}" y="{alt_y - ey * 0.4:.1f}" width="{gw:.1f}" height="{ey * 0.4:.1f}" fill="{c.silindir_gecis(malzeme)}"/>')
    # üst flanş
    c.ekle(f'<path d="M{cx - gen / 2:.1f} {ust_y:.1f} L{cx - gen / 2:.1f} {ust_y - 6:.1f} A{gen / 2:.1f} {ey:.1f} 0 0 1 {cx + gen / 2:.1f} {ust_y - 6:.1f} L{cx + gen / 2:.1f} {ust_y:.1f} A{gen / 2:.1f} {ey:.1f} 0 0 1 {cx - gen / 2:.1f} {ust_y:.1f} Z" fill="{renk("kahve", 2)}" stroke="{renk("kahve", 3)}" stroke-width="1.5"/>')
    c.ekle(f'<ellipse cx="{cx:.1f}" cy="{ust_y - 6:.1f}" rx="{gen / 2:.1f}" ry="{ey:.1f}" fill="{c.gecis("kahve")}" stroke="{renk("kahve", 3)}" stroke-width="1.5"/>')
    c.ekle(f'<ellipse cx="{cx:.1f}" cy="{ust_y - 6:.1f}" rx="{gen * 0.12:.1f}" ry="{ey * 0.3:.1f}" fill="{renk("kahve", 3)}"/>')
    return c


# ------------------------------------------------------------------ karo pano / vitray
def karo_pano(desen, hucre=34, malzemeler=None, kapak=None, kapak_etiket="Kapak", vurgu_cevre=False):
    """desen: ["MKMK", "KMKM", ...] harf -> malzeme (malzemeler sözlüğü).
    kapak: [r0, c0, r1, c1] (r1/c1 dahil değil) — örten gri blok.
    vurgu_cevre: açıkta kalan bölgenin dış çevresini mercan çizgiyle göster (kapak sağ üstteyse)."""
    mz = malzemeler or {"M": "petrol", "K": "krem", "S": "sari", "Y": "yesil", "T": "turuncu"}
    sat, sut = len(desen), len(desen[0])
    p = 12
    W, H = sut * hucre + 2 * p, sat * hucre + 2 * p
    c = Cizim(W, H, "pano")
    for r, satir in enumerate(desen):
        for k, ch in enumerate(satir):
            m = mz.get(ch, "krem")
            col = renk(m, 2 if m == "petrol" else 1)
            c.ekle(f'<rect x="{p + k * hucre}" y="{p + r * hucre}" width="{hucre}" height="{hucre}" fill="{col}" stroke="#ffffff" stroke-width="1.6"/>')
    if kapak:
        r0, c0, r1, c1 = kapak
        c.kutu(p + c0 * hucre, p + r0 * hucre, (c1 - c0) * hucre, (r1 - r0) * hucre, "gri",
               r=2, dolgu=c.gecis("kapak", ["#8A969B", "#6B787E"]), kenar="#4A575E", kalinlik=1.6)
        c.metin(p + (c0 + c1) / 2 * hucre, p + (r0 + r1) / 2 * hucre + 5, kapak_etiket, 14, True, "#ffffff")
    c.ekle(f'<rect x="{p}" y="{p}" width="{sut * hucre}" height="{sat * hucre}" fill="none" stroke="{R["koyu"]}" stroke-width="2.2"/>')
    if vurgu_cevre and kapak:
        r0, c0, r1, c1 = kapak
        X = lambda k: p + k * hucre
        Y = lambda r: p + r * hucre
        d = (f"M{X(0)} {Y(0)} L{X(c0)} {Y(0)} L{X(c0)} {Y(r1)} L{X(c1)} {Y(r1)} "
             f"L{X(sut)} {Y(r1)} L{X(sut)} {Y(sat)} L{X(0)} {Y(sat)} Z") if (r0 == 0 and c1 == sut) else ""
        if d:
            c.yol(d, kenar=R["mercan"], kalinlik=3)
    return c


# ------------------------------------------------------------------ dokulu alan (çim, parke, su)
def dokulu_alan(gen=140, yuk=140, doku="cim", cerceve=True, etiket=None):
    """Dokulu yüzey: doku = cim | parke | su | cam. etiket: ortaya yazılır ('58 m²')."""
    c = Cizim(gen + 20, yuk + 24, "alan")
    x, y = 10, 8
    c.golge(x + gen / 2, y + yuk + 7, gen * 0.55, 6)
    if cerceve:
        c.ekle(f'<rect x="{x - 5}" y="{y - 5}" width="{gen + 10}" height="{yuk + 10}" rx="4" fill="#E9ECE8" stroke="#8D9792" stroke-width="1.4"/>')
    if doku == "cim":
        c.ekle(f'<rect x="{x}" y="{y}" width="{gen}" height="{yuk}" fill="{c.gecis("yesil", [renk("yesil", 1), renk("yesil", 2)])}" stroke="{renk("yesil", 3)}" stroke-width="1.5"/>')
        random.seed(gen * 7 + yuk)
        for _ in range(int(gen * yuk / 90)):
            px, py = x + 4 + random.random() * (gen - 8), y + 6 + random.random() * (yuk - 8)
            c.ekle(f'<path d="M{px:.1f} {py:.1f} l-1.5 -5 M{px:.1f} {py:.1f} l1.6 -5.5" stroke="{renk("yesil", 3)}" stroke-width="0.9" opacity="0.55"/>')
    elif doku == "parke":
        c.ekle(f'<rect x="{x}" y="{y}" width="{gen}" height="{yuk}" fill="{renk("kahve", 1)}" stroke="{renk("kahve", 3)}" stroke-width="1.5"/>')
        for i in range(1, int(yuk / 14) + 1):
            c.cizgi(x, y + i * 14, x + gen, y + i * 14, renk("kahve", 2), 1)
            off = 30 if i % 2 else 0
            for j in range(off, int(gen), 60):
                c.cizgi(x + j, y + (i - 1) * 14, x + j, y + i * 14, renk("kahve", 2), 1)
    elif doku == "su":
        c.ekle(f'<rect x="{x}" y="{y}" width="{gen}" height="{yuk}" fill="{c.gecis("cam")}" stroke="{renk("cam", 3)}" stroke-width="1.5"/>')
        for i in range(1, int(yuk / 18)):
            yy = y + i * 18
            c.yol(f"M{x + 10} {yy} q10 -5 20 0 t20 0 t20 0", kenar="#ffffff", kalinlik=1.4, opak=0.8)
    else:  # cam / düz
        c.ekle(f'<rect x="{x}" y="{y}" width="{gen}" height="{yuk}" fill="{c.gecis("cam")}" stroke="{renk("cam", 3)}" stroke-width="1.5"/>')
        c.yol(f"M{x + gen * 0.15} {y + yuk * 0.85} L{x + gen * 0.55} {y + yuk * 0.15}", kenar="#ffffff", kalinlik=4, opak=0.6)
    if etiket:
        c.etiket(x + gen / 2, y + yuk / 2, etiket, 15, "gri")
    return c


# ------------------------------------------------------------------ prizma / blok
def prizma(gen=120, yuk=70, der=60, malzeme="turuncu", etiketler=None):
    """İzometrik dikdörtgenler prizması. etiketler: {"gen": "...", "yuk": "...", "der": "..."}"""
    dx, dy = der * 0.7, der * 0.4
    e = etiketler or {}
    sol = 20 + (mat_genislik(e["yuk"], 13, True) + 26 if e.get("yuk") else 0)
    sag = 20 + (mat_genislik(e["der"], 13, True) + 14 if e.get("der") else 0)
    W, H = sol + gen + dx + sag, yuk + dy + 60
    c = Cizim(W, H, "prz")
    x0, y0 = sol, 14 + dy
    c.golge(x0 + (gen + dx) / 2, y0 + yuk + 10, (gen + dx) * 0.55, 8)
    c.yol(f"M{x0} {y0} L{x0 + dx} {y0 - dy} L{x0 + dx + gen} {y0 - dy} L{x0 + gen} {y0} Z", dolgu=renk(malzeme, 0), kenar=renk(malzeme, 3))
    c.ekle(f'<rect x="{x0}" y="{y0}" width="{gen}" height="{yuk}" fill="{c.gecis(malzeme)}" stroke="{renk(malzeme, 3)}" stroke-width="1.6"/>')
    c.yol(f"M{x0 + gen} {y0} L{x0 + gen + dx} {y0 - dy} L{x0 + gen + dx} {y0 - dy + yuk} L{x0 + gen} {y0 + yuk} Z", dolgu=renk(malzeme, 2), kenar=renk(malzeme, 3))
    if e.get("gen"):
        c.olcu_yatay(x0, x0 + gen, y0 + yuk + 16, e["gen"], 13, ust=False)
    if e.get("yuk"):
        c.olcu_dikey(x0 - 12, y0, y0 + yuk, e["yuk"], 13, sag=False)
    if e.get("der"):
        c.metin(x0 + gen + dx / 2 + 10, y0 + yuk - dy / 2 + 20, e["der"], 13, True, hiza="sol")
    return c


# ------------------------------------------------------------------ çokgen (geometri)
def cokgen(noktalar, kose_etiketleri=(), kenar_etiketleri=(), dik_acilar=(), malzeme="nane", kalinlik=2.2, ek_cizgiler=()):
    """noktalar: [(x,y), ...] piksel. kenar_etiketleri: [(i, "7√3 cm")] i. kenar = n[i]->n[i+1].
    dik_acilar: [i] köşe indeksleri. ek_cizgiler: [((x1,y1),(x2,y2), kesik?)]"""
    xs, ys = [p[0] for p in noktalar], [p[1] for p in noktalar]
    pad = 30 + max([mat_genislik(et, 14, True) * 0.6 for _, et in kenar_etiketleri] or [0])
    ox, oy = min(xs) - pad, min(ys) - pad
    W, H = max(xs) - min(xs) + 2 * pad, max(ys) - min(ys) + 2 * pad
    c = Cizim(W, H, "ckg")
    P = [(x - ox, y - oy) for x, y in noktalar]
    z, k = pastel(malzeme)
    c.yol("M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in P) + " Z", dolgu=z, kenar=R["koyu"], kalinlik=kalinlik)
    for (a, b, kesik) in ek_cizgiler:
        c.cizgi(a[0] - ox, a[1] - oy, b[0] - ox, b[1] - oy, R["koyu"], 1.6, kesik=kesik)
    gx, gy = sum(x for x, _ in P) / len(P), sum(y for _, y in P) / len(P)
    for i in dik_acilar:
        x, y = P[i]
        a, b = P[i - 1], P[(i + 1) % len(P)]
        def bir(v):
            L = math.hypot(*v) or 1
            return (v[0] / L * 13, v[1] / L * 13)
        u, v = bir((a[0] - x, a[1] - y)), bir((b[0] - x, b[1] - y))
        c.yol(f"M{x + u[0]:.1f} {y + u[1]:.1f} L{x + u[0] + v[0]:.1f} {y + u[1] + v[1]:.1f} L{x + v[0]:.1f} {y + v[1]:.1f}", kenar=R["koyu"], kalinlik=1.3)
    for i, ad in kose_etiketleri:
        x, y = P[i]
        vx, vy = x - gx, y - gy
        L = math.hypot(vx, vy) or 1
        c.metin(x + vx / L * 18, y + vy / L * 18 + 5, ad, 16, True)
    for i, et in kenar_etiketleri:
        (x1, y1), (x2, y2) = P[i], P[(i + 1) % len(P)]
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        nx, ny = mx - gx, my - gy
        L = math.hypot(nx, ny) or 1
        w = mat_genislik(et, 14, True)
        c.metin(mx + nx / L * (14 + w * 0.25), my + ny / L * 16 + 5, et, 14, True, R["koyu"])
    return c


# ------------------------------------------------------------------ koordinat düzlemi
def koordinat(xmin=-1, xmax=6, ymin=-1, ymax=6, birim=36, noktalar=(), dogrular=(), dogru_parcalari=(), izgara=True):
    """noktalar: [{"x":2,"y":3,"etiket":"A"}]; dogrular: [{"m":0.5,"b":1,"malzeme":"mercan","etiket":"d"}]
    dogru_parcalari: [{"a":(0,0),"b":(4,2)}]"""
    p = 34
    W, H = (xmax - xmin) * birim + 2 * p, (ymax - ymin) * birim + 2 * p
    c = Cizim(W, H, "koord")
    X = lambda v: p + (v - xmin) * birim
    Y = lambda v: p + (ymax - v) * birim
    if izgara:
        for i in range(xmin, xmax + 1):
            c.cizgi(X(i), Y(ymin), X(i), Y(ymax), "#E1E6E3", 1)
        for j in range(ymin, ymax + 1):
            c.cizgi(X(xmin), Y(j), X(xmax), Y(j), "#E1E6E3", 1)
    c.cizgi(X(xmin), Y(0), X(xmax) + 10, Y(0), METIN, 1.8)
    c.cizgi(X(0), Y(ymin), X(0), Y(ymax) - 10, METIN, 1.8)
    c.yol(f"M{X(xmax) + 14} {Y(0)} l-9 -5 l0 10 z", dolgu=METIN)
    c.yol(f"M{X(0)} {Y(ymax) - 14} l-5 9 l10 0 z", dolgu=METIN)
    c.metin(X(xmax) + 14, Y(0) - 10, "x", 14, True, GRI)
    c.metin(X(0) + 14, Y(ymax) - 10, "y", 14, True, GRI)
    for i in range(xmin, xmax + 1):
        if i:
            c.cizgi(X(i), Y(0) - 4, X(i), Y(0) + 4, METIN, 1.2)
            c.metin(X(i), Y(0) + 18, str(i), 12, False, GRI)
    for j in range(ymin, ymax + 1):
        if j:
            c.cizgi(X(0) - 4, Y(j), X(0) + 4, Y(j), METIN, 1.2)
            c.metin(X(0) - 10, Y(j) + 4, str(j), 12, False, GRI, hiza="sag")
    c.metin(X(0) - 9, Y(0) + 17, "0", 12, False, GRI, hiza="sag")
    for d in dogrular:
        m, b = d["m"], d["b"]
        x1, x2 = xmin, xmax
        pts = [(x, m * x + b) for x in (x1, x2)]
        col = R.get(d.get("malzeme", "mercan"), renk(d.get("malzeme", "kirmizi"), 2))
        c.cizgi(X(pts[0][0]), Y(pts[0][1]), X(pts[1][0]), Y(pts[1][1]), col, 2.4)
    for s in dogru_parcalari:
        col = R.get(s.get("malzeme", "koyu"), renk(s.get("malzeme", "petrol"), 2))
        c.cizgi(X(s["a"][0]), Y(s["a"][1]), X(s["b"][0]), Y(s["b"][1]), col, 2.4)
    for n in noktalar:
        c.daire(X(n["x"]), Y(n["y"]), 5, R["mercan"], "#ffffff", 1.6)
        if n.get("etiket"):
            c.metin(X(n["x"]) + 9, Y(n["y"]) - 8, n["etiket"], 14, True, hiza="sol")
    c.ekle(f'<rect x="0" y="0" width="{W}" height="{H}" fill="none"/>')
    return c


# ------------------------------------------------------------------ sütun grafiği
def sutun_grafik(kategoriler, degerler, ymax=None, adim=None, eksen="", malzemeler=None, gen=380, yuk=220,
                 deger_etiketi=False):
    n = len(kategoriler)
    ymax = ymax or max(degerler) * 1.2
    adim = adim or max(1, round(ymax / 5))
    sol, alt, ust = 46, 36, 26 if deger_etiketi else 16
    W, H = gen + sol + 16, yuk + alt + ust
    c = Cizim(W, H, "graf")
    Y = lambda v: ust + yuk - v / ymax * yuk
    v = 0
    while v <= ymax + 1e-9:
        c.cizgi(sol, Y(v), sol + gen, Y(v), "#E1E6E3", 1)
        c.metin(sol - 8, Y(v) + 4, f"{v:g}".replace(".", ","), 12, False, GRI, hiza="sag")
        v += adim
    bw = gen / n * 0.56
    ms = malzemeler or ["mavi", "turuncu", "yesil", "mor", "sari", "kirmizi"]
    for i, (k, d) in enumerate(zip(kategoriler, degerler)):
        x = sol + gen / n * (i + 0.5) - bw / 2
        m = ms[i % len(ms)]
        c.ekle(f'<rect x="{x:.1f}" y="{Y(d):.1f}" width="{bw:.1f}" height="{Y(0) - Y(d):.1f}" rx="3" fill="{c.gecis(m, [renk(m, 1), renk(m, 2)])}" stroke="{renk(m, 3)}" stroke-width="1.3"/>')
        c.metin(x + bw / 2, Y(0) + 20, k, 13, True)
        if deger_etiketi:
            c.metin(x + bw / 2, Y(d) - 7, f"{d:g}".replace(".", ","), 14, True, renk(m, 3))
    c.cizgi(sol, ust, sol, Y(0), METIN, 1.6)
    c.cizgi(sol, Y(0), sol + gen, Y(0), METIN, 1.6)
    if eksen:
        c.ekle(f'<text x="12" y="{ust + yuk / 2:.0f}" font-size="12" fill="{GRI}" transform="rotate(-90 12 {ust + yuk / 2:.0f})" text-anchor="middle">{eksen}</text>')
    return c


# ------------------------------------------------------------------ daire grafiği
def daire_grafik(dilimler, r=80, baslangic=-90, baslik=None, ad_boyut=15, aci_boyut=13, lejant=None):
    """Daire grafiği, MEB çizim düzeninde: koyu yarıçaplar, açı yayı ve yayın hemen dışında
    açı yazısı, içinde nokta olan dik açı karesi. Yazılar birbirine, yaylara ve yarıçaplara
    binmeyecek biçimde yerleştirilir; dar dilimde açı yazısı dilim boyunca döner.

    dilimler: [{"ad": "A", "aci": 90, "malzeme": "yesil", "goster": "dik"}, ...]
      aci      derece; toplam 360. Dilimler `baslangic` açısından (-90 = saat 12) saat yönünde dizilir.
      goster   "aci" → yay + açı yazısı, "dik" → dik açı karesi (aci 90 olmalı), None → açı verilmez
               (öğrencinin bulacağı dilim).
      aci_yazi açı yazısı yerine başka bir metin (ör. "2x"); yoksa "120°".
      ad_renk  dilim adının rengi; yoksa malzemenin koyu tonu.
    baslik: grafiğin üstündeki tek satırlık başlık (ör. "Grafik 2: Pazar").
    lejant: None → dilim adları dilimlere sığmazsa (uzun adlar) hepsi sağdaki lejanta yazılır;
            True → her zaman lejant; False → sığmayan ad dairenin dışına yazılır.
    """
    toplam = sum(d["aci"] for d in dilimler)
    if abs(toplam - 360) > 1e-6:
        raise ValueError(f"daire_grafik: açıların toplamı {toplam}°, 360° olmalı")
    yay_r = max(16.0, r * 0.21)

    def yon(aci):
        a = math.radians(aci)
        return math.cos(a), math.sin(a)

    def kutu(x, y, w, h, don=0.0):
        """Merkezi (x, y) olan w × h yazı kutusunun köşeleri (don derece döndürülmüş)."""
        ux, uy = yon(don)
        vx, vy = -uy, ux
        return [(x + sx * w / 2 * ux + sy * h / 2 * vx, y + sx * w / 2 * uy + sy * h / 2 * vy)
                for sx in (-1, 1) for sy in (-1, 1)]

    def zarf(k, bosluk=0.0):
        xs, ys = [p[0] for p in k], [p[1] for p in k]
        return (min(xs) - bosluk, min(ys) - bosluk, max(xs) + bosluk, max(ys) + bosluk)

    def cakisir(a, b):
        return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]

    def dilimde(k, a1, aci, pay=3.0, ic_r=0.0):
        """Köşelerin hepsi dilimin içinde mi (yarıçaplara ve çembere `pay` kadar uzak)?"""
        for x, y in k:
            d = math.hypot(x, y)
            if d > r - pay or d < ic_r:
                return False
            if aci >= 360 - 1e-9:
                continue
            rel = (math.degrees(math.atan2(y, x)) - a1) % 360
            if rel > aci:
                return False
            for sinir in (a1, a1 + aci):
                ux, uy = yon(sinir)
                if x * ux + y * uy > 0 and abs(x * uy - y * ux) < pay:
                    return False
        return True

    araliklar, a = [], baslangic
    for d in dilimler:
        araliklar.append((a, d["aci"]))
        a += d["aci"]

    # --- yerleşim (merkez 0,0): önce açı yazıları, sonra dilim adları
    yazilar = []   # (x, y, metin, boyut, renk, don)
    dolu = []      # dolu bölgelerin zarfları
    for d, (a1, aci) in zip(dilimler, araliklar):
        if d.get("goster") != "aci":
            continue
        orta = a1 + aci / 2
        yazi = d.get("aci_yazi") or f"{d['aci']:g}°"
        w, h = metin_genisligi(yazi, aci_boyut, True) + 2, aci_boyut * 1.0
        ux, uy = yon(orta)
        secim = None
        dl = yay_r + 3
        while dl < r * 0.85 and secim is None:
            k = kutu(dl * ux, dl * uy, w, h)
            if dilimde(k, a1, aci, 3, yay_r + 2):
                secim = (dl * ux, dl * uy, k, 0.0)
            dl += 1.5
        if secim is None:  # dar dilim: yazıyı dilim boyunca döndür
            don = orta if (orta % 360) <= 90 or (orta % 360) >= 270 else orta + 180
            dl = yay_r + 3 + w / 2
            while dl < r - 3 - w / 2 and secim is None:
                k = kutu(dl * ux, dl * uy, w, h, don)
                if dilimde(k, a1, aci, 2, yay_r + 2):
                    secim = (dl * ux, dl * uy, k, don)
                dl += 1.5
        if secim is None:
            dl = yay_r + 4 + w / 2
            secim = (dl * ux, dl * uy, kutu(dl * ux, dl * uy, w, h), 0.0)
        x, y, k, don = secim
        yazilar.append((x, y, yazi, aci_boyut, R["koyu"], don))
        dolu.append(zarf(k, 2))
    ad_yerleri, sigmayan = [], []
    for d, (a1, aci) in zip(dilimler, araliklar):
        ad = d.get("ad")
        if not ad:
            continue
        orta = a1 + aci / 2
        renk_ = d.get("ad_renk") or renk(d.get("malzeme", "mavi"), 3)
        g = d.get("goster")
        ic_r = yay_r * 1.3 + 4 if g == "dik" else (yay_r + 4 if g == "aci" else 8)
        secim = None
        for boyut in (ad_boyut, ad_boyut - 2):
            w, h = metin_genisligi(ad, boyut, True) + 2, boyut * 1.0
            for rf in (0.64, 0.58, 0.70, 0.52, 0.76, 0.46, 0.82, 0.40):
                for af in (0, -0.15, 0.15, -0.28, 0.28, -0.38, 0.38):
                    if aci < 360 and abs(af) * aci > aci / 2:
                        continue
                    ux, uy = yon(orta + af * aci)
                    x, y = rf * r * ux, rf * r * uy
                    k = kutu(x, y, w, h)
                    if dilimde(k, a1, aci, 4, ic_r) and not any(cakisir(zarf(k, 5), z) for z in dolu + [z for *_, z in ad_yerleri]):
                        secim = (x, y, boyut, zarf(k, 2))
                        break
                if secim:
                    break
            if secim:
                break
        if secim:
            x, y, boyut, z = secim
            ad_yerleri.append((x, y, ad, boyut, renk_, z))
        else:
            sigmayan.append((d, orta, ad, renk_))
    lejant_modu = lejant is True or (lejant is None and bool(sigmayan))
    lejant_satirlari = []
    if lejant_modu:
        lejant_satirlari = [(d.get("ad"), d.get("malzeme", "mavi")) for d in dilimler if d.get("ad")]
    else:
        for x, y, ad, boyut, renk_, z in ad_yerleri:
            yazilar.append((x, y, ad, boyut, renk_, 0.0))
            dolu.append(z)
        for d, orta, ad, renk_ in sigmayan:  # dar dilim: adı dairenin dışına yaz
            w, h = metin_genisligi(ad, ad_boyut, True) + 2, ad_boyut * 1.0
            ux, uy = yon(orta)
            dn = r + 7 + abs(ux) * w / 2 + abs(uy) * h / 2
            x, y = dn * ux, dn * uy
            yazilar.append((x, y, ad, ad_boyut, renk_, 0.0))
            dolu.append(zarf(kutu(x, y, w, h), 2))
    LJ_SATIR, LJ_BOYUT = 22, 13
    if lejant_satirlari:
        lj_x = r + 20
        lj_w = 20 + max(metin_genisligi(ad, LJ_BOYUT) for ad, _ in lejant_satirlari)
        lj_y = -len(lejant_satirlari) * LJ_SATIR / 2
        dolu.append((lj_x, lj_y, lj_x + lj_w, lj_y + len(lejant_satirlari) * LJ_SATIR))

    # --- tuval boyutu
    xs = [-r, r] + [z[0] for z in dolu] + [z[2] for z in dolu]
    ys = [-r, r] + [z[1] for z in dolu] + [z[3] for z in dolu]
    pad = 6
    cw, ch = max(xs) - min(xs), max(ys) - min(ys)
    # LGS başlığı: "Grafik:" kalın, gerisi normal; uzunsa satıra bölünür
    from .grafikler import _baslik_olc, _baslik_ciz
    bas = _baslik_olc(baslik, max(cw + 2 * pad, 260)) if baslik else None
    bas_h = (bas[3] + 10) if bas else 0
    W = max(cw + 2 * pad, (bas[2] + 10) if bas else 0)
    H = bas_h + ch + 2 * pad
    c = Cizim(W, H, "dg")
    cx = (W - cw) / 2 - min(xs)
    cy = bas_h + pad - min(ys)
    if bas:
        _baslik_ciz(c, bas, W / 2, 4)

    def nokta(rr, aci):
        ux, uy = yon(aci)
        return cx + rr * ux, cy + rr * uy

    # --- dilimler, yarıçaplar, çember
    for d, (a1, aci) in zip(dilimler, araliklar):
        dolgu = pastel(d.get("malzeme", "mavi"))[0]
        if aci >= 360 - 1e-9:
            c.daire(cx, cy, r, dolgu=dolgu)
            continue
        x1, y1 = nokta(r, a1)
        x2, y2 = nokta(r, a1 + aci)
        c.yol(f"M{cx:.1f} {cy:.1f} L{x1:.1f} {y1:.1f} A{r} {r} 0 {1 if aci > 180 else 0} 1 {x2:.1f} {y2:.1f} Z",
              dolgu=dolgu)
    if len(dilimler) > 1:
        for a1, _ in araliklar:
            x, y = nokta(r, a1)
            c.cizgi(cx, cy, x, y, R["koyu"], 1.6)
    c.daire(cx, cy, r, dolgu="none", kenar=R["koyu"], kalinlik=2)
    # --- açı işaretleri
    for d, (a1, aci) in zip(dilimler, araliklar):
        g = d.get("goster")
        if g == "dik":
            q = yay_r * 0.72
            ux, uy = yon(a1)
            vx, vy = yon(a1 + aci)
            p1 = (cx + q * ux, cy + q * uy)
            p2 = (cx + q * (ux + vx), cy + q * (uy + vy))
            p3 = (cx + q * vx, cy + q * vy)
            c.yol(f"M{p1[0]:.1f} {p1[1]:.1f} L{p2[0]:.1f} {p2[1]:.1f} L{p3[0]:.1f} {p3[1]:.1f}",
                  kenar=R["koyu"], kalinlik=1.3)
            c.daire(cx + q * (ux + vx) / 2, cy + q * (uy + vy) / 2, 1.9, dolgu=R["koyu"])
        elif g == "aci":
            x1, y1 = nokta(yay_r, a1)
            x2, y2 = nokta(yay_r, a1 + aci)
            c.yol(f"M{x1:.1f} {y1:.1f} A{yay_r:.1f} {yay_r:.1f} 0 {1 if aci > 180 else 0} 1 {x2:.1f} {y2:.1f}",
                  kenar=R["koyu"], kalinlik=1.3)
    # --- lejant
    for i, (ad, m) in enumerate(lejant_satirlari):
        yy = cy + lj_y + i * LJ_SATIR + 4
        c.ekle(f'<rect x="{cx + lj_x:.1f}" y="{yy:.1f}" width="13" height="13" rx="2" fill="{pastel(m)[0]}" '
               f'stroke="{R["koyu"]}" stroke-width="1.1"/>')
        c.metin(cx + lj_x + 20, yy + 11, ad, LJ_BOYUT, False, hiza="sol")
    # --- yazılar
    for x, y, yazi, boyut, renk_, don in yazilar:
        X, Y = cx + x, cy + y
        once = len(c.ogeler)
        c.metin(X, Y + boyut * 0.36, yazi, boyut, True, renk_)
        if don:
            parca = "".join(c.ogeler[once:])
            del c.ogeler[once:]
            c.ekle(f'<g transform="rotate({don:.1f} {X:.1f} {Y:.1f})">{parca}</g>')
    return c


# ------------------------------------------------------------------ LGS tarzı grafikler ve olasılık nesneleri
from .grafikler import (lgs_sutun, lgs_cizgi, tablo, torba, top_kutusu, cark, kartlar, zar,  # noqa: E402,F401
                        top_dizisi, etiketli_kutu, abakus, boncuk_dizisi, kare_serit)


# ------------------------------------------------------------------ fen bilimleri nesneleri (fen.py)
from .fen import (akis_semasi, besin_agi, ekoloji_piramidi, sivi_kaplari, katilar, kaldirac, makara_sistemi, egik_duzlem, cikrik, disliler, dunya_gunes, yorunge, dna_modeli, nukleotit, punnett, soyagaci, periyodik_tablo, ph_cetveli, beher, deney_tupu, isitici, termometre, bitki, isik_kaynagi, cam_fanus, yuklu_kureler, yuklu_cubuk, elektroskop, zaman_grafigi)  # noqa: E402,F401
from .fen import ok, yer_cizgisi, tavan, cok_satir  # noqa: E402,F401
