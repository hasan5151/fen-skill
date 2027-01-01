"""8. sınıf Fen Bilimleri çizimleri (LGS fen kitapçıklarının görsel dili).

Her fonksiyon içeriğine göre boyutlanmış bir Cizim döndürür. Kurallar (references/gorsel-rehberi.md):
- Yazılar ≥ 12 px (görseller 1,45 kat basılır; 12 px ≈ 9,5 pt). Değerler etikette yazar.
- Fen düzeninde soru sütununa sığan en geniş çizim ≈ 290 px'tir; daha geniş çizim tam sayfa soruda kullanılır.
- Zemin/yer çizgileri "Yer (yatay)" yazısıyla, tavan taralı çizgiyle gösterilir (LGS'deki gibi).
- Kimyasal formüllerde alt simge için Unicode kullan: CO₂, H₂O, O₂ (fontta var).
"""
from __future__ import annotations

import math

from .stil import Cizim, METIN, GRI, R, renk, pastel, mat_genislik, metin_genisligi

KENAR = "#2B3A42"          # çizim kenarı (LGS'deki koyu kontur)
SIVI = {                   # sıvı dolguları: (üst, alt, kenar)
    "su": ("#DDF0FB", "#A9D6F2", "#5A9FBD"),
    "tuzlu_su": ("#C9E4F5", "#86BEE3", "#3F7FAF"),
    "yag": ("#FFF1B8", "#F4D266", "#C2A02A"),
    "zeytinyagi": ("#EEF2B5", "#CBD26A", "#8E9628"),
    "alkol": ("#F3E6FA", "#D9C2EE", "#9C7CC2"),
    "civa": ("#EEF0F2", "#B8BEC4", "#6E7780"),
    "cozelti_mavi": ("#CFE3FF", "#7FA9EC", "#3E6CB8"),
    "renksiz": ("#F7FBFD", "#E6F1F7", "#9FB8C6"),
    "kirmizi": ("#FBD3CF", "#EE8D82", "#B4473C"),
    "yesil": ("#DDF2D2", "#9FD58A", "#4F9A3A"),
    "sari": ("#FFF4C9", "#F6DB74", "#BE9B1F"),
    "pembe": ("#FCE1EA", "#F3A9C2", "#B65A7B"),
}
BAZ_RENK = {"A": "sari", "T": "kirmizi", "G": "yesil", "C": "mavi", "U": "mor"}
ESLENIK = {"A": "T", "T": "A", "G": "C", "C": "G"}


# ================================================================== ortak yardımcılar
def ok(c, x1, y1, x2, y2, renk_=None, kal=1.8, uc=8, kesik=False):
    """Uçlu ok (x2, y2 ucunda)."""
    r_ = renk_ or KENAR
    a = math.atan2(y2 - y1, x2 - x1)
    xb, yb = x2 - uc * 0.8 * math.cos(a), y2 - uc * 0.8 * math.sin(a)
    c.cizgi(x1, y1, xb, yb, r_, kal, kesik=kesik)
    p1 = (x2 - uc * math.cos(a - 0.4), y2 - uc * math.sin(a - 0.4))
    p2 = (x2 - uc * math.cos(a + 0.4), y2 - uc * math.sin(a + 0.4))
    c.yol(f"M{x2:.1f} {y2:.1f} L{p1[0]:.1f} {p1[1]:.1f} L{p2[0]:.1f} {p2[1]:.1f} Z", dolgu=r_, kenar=r_, kalinlik=1)


def satirlar(metin, boyut=13, en_fazla=None, kalin=False):
    """'\\n' ile ve (verilirse) genişliğe göre satırlara böler."""
    out = []
    for parca in str(metin).split("\n"):
        if not en_fazla:
            out.append(parca)
            continue
        simdiki = ""
        for k in parca.split():
            aday = (simdiki + " " + k).strip()
            if simdiki and metin_genisligi(aday, boyut, kalin) > en_fazla:
                out.append(simdiki)
                simdiki = k
            else:
                simdiki = aday
        out.append(simdiki)
    return out


def cok_satir(c, x, y_ust, metin, boyut=13, kalin=False, renk_=None, hiza="orta", en_fazla=None, aralik=None):
    """Çok satırlı yazı; y_ust ilk satırın üstü. Yüksekliği döndürür."""
    ss = satirlar(metin, boyut, en_fazla, kalin)
    a = aralik or boyut + 3
    for i, s in enumerate(ss):
        c.metin(x, y_ust + boyut * 0.95 + i * a, s, boyut, kalin, renk_, hiza=hiza)
    return len(ss) * a


def yer_cizgisi(c, x1, x2, y, yazi="Yer (yatay)", boyut=12, tarali=True, yazi_x=None):
    """Kalın yatay zemin çizgisi, altında kısa tarama ve sağ altta 'Yer (yatay)'."""
    c.cizgi(x1, y, x2, y, KENAR, 2.2)
    if tarali:
        x = x1 + 4
        while x < x2 - 4:
            c.cizgi(x, y + 1, x - 7, y + 8, GRI, 1)
            x += 9
    if yazi:
        c.metin(yazi_x if yazi_x is not None else x2, y + 25, yazi, boyut, False, GRI, hiza="sag")


def tavan(c, x1, x2, y, yazi=None, boyut=12):
    c.cizgi(x1, y, x2, y, KENAR, 2.2)
    x = x1 + 4
    while x < x2 - 2:
        c.cizgi(x, y - 1, x + 7, y - 8, GRI, 1)
        x += 9
    if yazi:
        c.metin(x2, y - 12, yazi, boyut, False, GRI, hiza="sag")


def _desen(c, ad):
    """Periyodik tablo ve lejant desenleri (LGS: 'farklı desenlerle taranarak')."""
    pid = f"{c.onek}_desen_{ad}"
    if pid not in c.tanimlar:
        if ad == "metal":       # çapraz tarama
            ic = (f'<rect width="8" height="8" fill="#E8EEF5"/>'
                  f'<path d="M-2 2 L2 -2 M0 8 L8 0 M6 10 L10 6" stroke="#5F7C99" stroke-width="1.1"/>')
        elif ad == "ametal":    # noktalı
            ic = '<rect width="8" height="8" fill="#FFF6DA"/><circle cx="4" cy="4" r="1.3" fill="#B68B16"/>'
        elif ad == "yarimetal":  # yatay çizgili
            ic = '<rect width="8" height="8" fill="#E5F4E3"/><path d="M0 2 L8 2 M0 6 L8 6" stroke="#4E9A48" stroke-width="1"/>'
        elif ad == "soygaz":    # dikey çizgili
            ic = '<rect width="8" height="8" fill="#F1E8FA"/><path d="M2 0 L2 8 M6 0 L6 8" stroke="#8A63B8" stroke-width="1"/>'
        else:                   # boş
            ic = '<rect width="8" height="8" fill="#ffffff"/>'
        c.tanimlar[pid] = f'<pattern id="{pid}" width="8" height="8" patternUnits="userSpaceOnUse">{ic}</pattern>'
    return f"url(#{pid})"


# ================================================================== şemalar
def _kutu_olc(metin, boyut, en_fazla):
    ss = satirlar(metin, boyut, en_fazla)
    w = max(metin_genisligi(s, boyut) for s in ss) + 18
    h = len(ss) * (boyut + 3) + 10
    return w, h


def _kenar_noktasi(cx, cy, w, h, dx, dy, pay=4):
    """Merkezi (cx, cy) olan w×h kutusunun (dx, dy) yönündeki kenar noktası."""
    if dx == 0 and dy == 0:
        return cx, cy
    tx = (w / 2 + pay) / abs(dx) if dx else 1e9
    ty = (h / 2 + pay) / abs(dy) if dy else 1e9
    t = min(tx, ty)
    return cx + dx * t, cy + dy * t


def akis_semasi(kutular, oklar=(), boyut=13, kutu_malzeme="mavi", en_fazla=130, kenar_bosluk=12, gen=None, yuk=None):
    """Kutular ve oklar: besin zinciri/ağı, madde döngüsü, aşama ve kavram şemaları.

    kutular: [{"id": "b", "metin": "Bitki", "x": 80, "y": 200, "malzeme": "yesil", "cerceve": True}]
             x, y kutunun merkezidir (px). metin '\\n' ile bölünebilir; uzun metin en_fazla px'te kırılır.
             "cerceve": False → kutusuz yazı (ör. 'Atmosferdeki karbondioksit').
    oklar:   [{"a": "b", "b": "t", "no": 1, "egri": 0, "kesik": False, "etiket": None}]
             a'dan b'ye ok. Besin ilişkisinde ok besinden tüketene gider. "no" okun ortasına numara
             dairesi koyar (döngü şemalarındaki ①②); "egri" (px) oku yana büker; "etiket" okun yanına yazı.
    """
    olc = {}
    for k in kutular:
        w, h = _kutu_olc(k["metin"], boyut, k.get("en_fazla", en_fazla))
        olc[k["id"]] = (k["x"], k["y"], w, h)
    xs = [x - w / 2 for x, y, w, h in olc.values()] + [x + w / 2 for x, y, w, h in olc.values()]
    ys = [y - h / 2 for x, y, w, h in olc.values()] + [y + h / 2 for x, y, w, h in olc.values()]
    dx0, dy0 = kenar_bosluk - min(xs), kenar_bosluk - min(ys)
    W = gen or (max(xs) - min(xs) + 2 * kenar_bosluk)
    H = yuk or (max(ys) - min(ys) + 2 * kenar_bosluk)
    c = Cizim(W, H, "sema")
    for o in oklar:
        ax, ay, aw, ah = olc[o["a"]]
        bx, by, bw, bh = olc[o["b"]]
        ax, ay, bx, by = ax + dx0, ay + dy0, bx + dx0, by + dy0
        eg = o.get("egri", 0)
        mx, my = (ax + bx) / 2, (ay + by) / 2
        L = math.hypot(bx - ax, by - ay) or 1
        nx, ny = -(by - ay) / L, (bx - ax) / L
        kx, ky = mx + nx * eg, my + ny * eg
        p1 = _kenar_noktasi(ax, ay, aw, ah, kx - ax, ky - ay)
        p2 = _kenar_noktasi(bx, by, bw, bh, kx - bx, ky - by)
        r_ = o.get("renk") or KENAR
        if eg:
            # ikinci dereceden eğri + uç
            c.yol(f"M{p1[0]:.1f} {p1[1]:.1f} Q{kx:.1f} {ky:.1f} {p2[0]:.1f} {p2[1]:.1f}", kenar=r_, kalinlik=1.8)
            a = math.atan2(p2[1] - ky, p2[0] - kx)
            u = 8
            q1 = (p2[0] - u * math.cos(a - 0.4), p2[1] - u * math.sin(a - 0.4))
            q2 = (p2[0] - u * math.cos(a + 0.4), p2[1] - u * math.sin(a + 0.4))
            c.yol(f"M{p2[0]:.1f} {p2[1]:.1f} L{q1[0]:.1f} {q1[1]:.1f} L{q2[0]:.1f} {q2[1]:.1f} Z", dolgu=r_, kenar=r_, kalinlik=1)
            ox, oy = 0.25 * p1[0] + 0.5 * kx + 0.25 * p2[0], 0.25 * p1[1] + 0.5 * ky + 0.25 * p2[1]
        else:
            ok(c, p1[0], p1[1], p2[0], p2[1], r_, 1.8, kesik=o.get("kesik", False))
            ox, oy = (p1[0] + p2[0]) / 2, (p1[1] + p2[1]) / 2
        if o.get("no") is not None:
            c.daire(ox, oy, 10, "#ffffff", KENAR, 1.4)
            c.metin(ox, oy + 4.5, str(o["no"]), 12.5, True)
        if o.get("etiket"):
            c.metin(ox + nx * 14 + 4, oy + ny * 14 + 4, o["etiket"], 12, False, GRI, hiza="sol" if nx >= 0 else "sag")
    for k in kutular:
        x, y, w, h = olc[k["id"]]
        x, y = x + dx0, y + dy0
        if k.get("cerceve", True):
            zemin, kenar = pastel(k.get("malzeme", kutu_malzeme))
            c.ekle(f'<rect x="{x - w / 2:.1f}" y="{y - h / 2:.1f}" width="{w:.1f}" height="{h:.1f}" rx="5" '
                   f'fill="{zemin}" stroke="{KENAR}" stroke-width="1.3"/>')
        cok_satir(c, x, y - h / 2 + 5, k["metin"], boyut, k.get("kalin", False), en_fazla=k.get("en_fazla", en_fazla))
    return c


def besin_agi(canlilar, iliskiler, kat_arasi=72, bosluk=22, boyut=13, numarali=False):
    """Besin zinciri/ağı; düzen otomatik: kat 0 (üretici) en altta.

    canlilar: [{"ad": "Ot", "kat": 0, "malzeme": "yesil"}, {"ad": "Çekirge", "kat": 1}, …] (aynı katta soldan sağa
              verilen sırayla). Harfli ağ için ad "K", "L" … olabilir.
    iliskiler: [("Ot", "Çekirge"), …] besinden tüketene ok. numarali=True → oklar 1, 2, … numaralanır.
    """
    katlar = {}
    for cn in canlilar:
        katlar.setdefault(cn.get("kat", 0), []).append(cn)
    en_ust = max(katlar)
    kutular = []
    genis = {}
    for k, ls in katlar.items():
        genis[k] = sum(_kutu_olc(cn["ad"], boyut, 120)[0] for cn in ls) + bosluk * (len(ls) - 1)
    W = max(genis.values())
    for k, ls in katlar.items():
        x = (W - genis[k]) / 2
        for cn in ls:
            w = _kutu_olc(cn["ad"], boyut, 120)[0]
            kutular.append({"id": cn["ad"], "metin": cn["ad"], "x": x + w / 2, "y": (en_ust - k) * kat_arasi,
                            "malzeme": cn.get("malzeme", "yesil" if k == 0 else "mavi"), "en_fazla": 120})
            x += w + bosluk
    oklar = [{"a": a, "b": b, **({"no": i + 1} if numarali else {})} for i, (a, b) in enumerate(iliskiler)]
    return akis_semasi(kutular, oklar, boyut)


def ekoloji_piramidi(katlar, gen=260, kat_yuk=34, baslik=None, boyut=13):
    """Ekoloji piramidi (enerji / birey sayısı / biyokütle). katlar: alttan üste ["Ot", "Çekirge", "Kurbağa", "Yılan"]."""
    n = len(katlar)
    ust = 22 if baslik else 6
    c = Cizim(gen + 20, ust + n * kat_yuk + 8, "piramit")
    if baslik:
        c.metin((gen + 20) / 2, 15, baslik, 13, True)
    for i, ad in enumerate(katlar):
        alt_w = gen * (n - i) / n
        ust_w = gen * (n - i - 1) / n
        y2 = ust + (n - i) * kat_yuk
        y1 = y2 - kat_yuk
        cx = (gen + 20) / 2
        m = ["yesil", "sari", "turuncu", "kirmizi", "mor"][i % 5]
        c.yol(f"M{cx - alt_w / 2:.1f} {y2:.1f} L{cx + alt_w / 2:.1f} {y2:.1f} L{cx + max(ust_w, 18) / 2:.1f} {y1:.1f} "
              f"L{cx - max(ust_w, 18) / 2:.1f} {y1:.1f} Z", dolgu=pastel(m)[0], kenar=KENAR, kalinlik=1.3)
        c.metin(cx, y1 + kat_yuk / 2 + boyut * 0.36, ad, boyut, False)
    return c


# ================================================================== basınç
def _kap_yolu(x, taban_y, bw, tw, h):
    """Simetrik kap kesiti: alt genişlik bw, üst genişlik tw, yükseklik h; sol alt köşe x (taban merkezli hizalanır)."""
    cx = x + max(bw, tw) / 2
    return [(cx - tw / 2, taban_y - h), (cx - bw / 2, taban_y), (cx + bw / 2, taban_y), (cx + tw / 2, taban_y - h)], cx


def sivi_kaplari(kaplar, bosluk=24, yer=True, boyut=13, olcu=False):
    """Yan yana sıvı kapları (sıvı basıncı soruları). Hepsi aynı yer çizgisine oturur.

    kaplar: [{"bicim": "dik" | "genis_taban" | "dar_taban", "gen": 80, "yuk": 130, "sivi": 90,
              "sivi_malzeme": "su" | "tuzlu_su" | "yag" | "zeytinyagi" | "alkol" | "civa" | …,
              "etiket": "K", "sivi_ad": "Su", "olcerler": [{"h": 40, "taraf": "sol" | "sag" | "taban", "deger": "6 Pa"}],
              "noktalar": [{"x": 0.5, "h": 30, "ad": "I"}], "tabana_gore": False}]
    gen: geniş kenar; dar kenar gen·0,55. sivi: sıvı yüksekliği (px). h: noktanın/ölçerin tabandan yüksekliği.
    olcu=True → her kabın yanına sıvı yüksekliği ölçü çizgisi ("h", "2h" için kap["olcu"] metni).
    """
    yerlesim = []
    x = 14
    for k in kaplar:
        g = k.get("gen", 80)
        b = k.get("bicim", "dik")
        bw, tw = (g, g) if b == "dik" else ((g, g * 0.55) if b == "genis_taban" else (g * 0.55, g))
        ekx = 46 if any(o.get("taraf") == "sol" for o in k.get("olcerler", [])) else 0
        x += ekx
        yerlesim.append((k, x, bw, tw))
        x += max(bw, tw) + bosluk + (46 if any(o.get("taraf") == "sag" for o in k.get("olcerler", [])) else 0) \
            + ((26 + metin_genisligi(k.get("olcu", ""), 12.5, True)) if olcu else 0)
    W = x - bosluk + 14
    etiketli = any(k.get("etiket") for k in kaplar)
    Hmax = max(k.get("yuk", 130) for k in kaplar)
    ust = 10 + (24 if any(o.get("taraf") in ("sol", "sag") for k in kaplar for o in k.get("olcerler", [])) else 0)
    taban = ust + Hmax + 4
    H = taban + (34 if etiketli else (30 if yer else 10)) + (16 if yer and etiketli else 0)
    c = Cizim(max(W, 160), H, "kaplar")
    for k, x0, bw, tw in yerlesim:
        h = k.get("yuk", 130)
        noktalar, cx = _kap_yolu(x0, taban, bw, tw, h)
        sh = min(k.get("sivi", h * 0.7), h)
        s_ust, s_alt, s_ken = SIVI.get(k.get("sivi_malzeme", "su"), SIVI["su"])
        # sıvı: kap duvarına göre o yükseklikteki genişlik
        oran = sh / h
        sw = bw + (tw - bw) * oran
        gid = c.gecis("sivi" + k.get("sivi_malzeme", "su"), [s_ust, s_alt])
        c.yol(f"M{cx - bw / 2 + 1.5:.1f} {taban - 1.5:.1f} L{cx + bw / 2 - 1.5:.1f} {taban - 1.5:.1f} "
              f"L{cx + sw / 2 - 1.5:.1f} {taban - sh:.1f} L{cx - sw / 2 + 1.5:.1f} {taban - sh:.1f} Z", dolgu=gid)
        c.cizgi(cx - sw / 2 + 1.5, taban - sh, cx + sw / 2 - 1.5, taban - sh, s_ken, 1.4)
        # kap kenarı (üstü açık)
        (a, b_, c_, d) = noktalar
        c.yol(f"M{a[0]:.1f} {a[1]:.1f} L{b_[0]:.1f} {b_[1]:.1f} L{c_[0]:.1f} {c_[1]:.1f} L{d[0]:.1f} {d[1]:.1f}",
              kenar=KENAR, kalinlik=2.4)
        if k.get("sivi_ad"):
            c.metin(cx, taban - sh / 2 + 5, k["sivi_ad"], 12.5, False, s_ken)
        if k.get("etiket"):
            c.metin(cx, taban + 25, k["etiket"], boyut + 1, True)
        for n in k.get("noktalar", []):
            ny = taban - n["h"]
            wy = bw + (tw - bw) * (n["h"] / h)
            nx = cx - wy / 2 + wy * n.get("x", 0.5)
            c.daire(nx, ny, 3.6, KENAR)
            c.metin(nx + 7, ny - 5, n["ad"], 12.5, True, hiza="sol")
        for o in k.get("olcerler", []):
            oh = o.get("h", sh / 2)
            if o.get("taraf") == "taban":  # tabana yerleştirilmiş ölçer (kabın içinde, tabanın ortasında)
                ox, oy = cx, taban - 14
            else:
                wy = bw + (tw - bw) * (oh / h)
                sol = o.get("taraf", "sol") == "sol"
                duvar = cx - wy / 2 if sol else cx + wy / 2
                ox, oy = duvar + (-26 if sol else 26), taban - oh
                c.cizgi(duvar, oy, ox + (10 if sol else -10), oy, KENAR, 2)
            c.daire(ox, oy, 11, "#ffffff", KENAR, 1.6)
            c.cizgi(ox, oy, ox + 6, oy - 5, R["mercan"], 1.6)
            c.daire(ox, oy, 1.8, KENAR)
            if o.get("deger"):
                if o.get("taraf") == "taban":
                    c.ekle(f'<rect x="{ox + 13:.1f}" y="{oy - 10:.1f}" width="{metin_genisligi(o["deger"], 12.5, True) + 6:.1f}" '
                           f'height="18" rx="3" fill="#ffffff" opacity="0.9"/>')
                    c.metin(ox + 16, oy + 4.5, o["deger"], 12.5, True, hiza="sol")
                else:
                    c.metin(ox, oy - 15, o["deger"], 12.5, True)
        if olcu:
            ox = cx + max(bw, tw) / 2 + 14
            c.olcu_dikey(ox, taban - sh, taban, k.get("olcu", ""), 12.5)
    if yer:  # harfler varsa 'Yer (yatay)' onların altına (çakışmasın)
        yer_cizgisi(c, 4, c.gen - 4, taban, "" if etiketli else "Yer (yatay)")
        if etiketli:
            c.metin(c.gen - 4, taban + 44, "Yer (yatay)", 12, False, GRI, hiza="sag")
    return c


def katilar(cisimler, zemin="kum", bosluk=36, boyut=13, yer_yazisi=True):
    """Zemindeki katı cisimler (katı basıncı). Cisimler zemine 'iz' px kadar gömülür.

    cisimler: [{"gen": 60, "yuk": 40, "der": 24, "malzeme": "turuncu", "etiket": "K", "iz": 8,
                "ust": [{"gen": 40, "yuk": 30, "malzeme": "mavi"}]}]  (ust: üstüne konan cisimler, alttan üste)
    zemin: "kum" (noktalı) | "sunger" (gözenekli) | "masa" | "yer".
    """
    toplam = sum(cn.get("gen", 60) + cn.get("der", 22) * 0.6 for cn in cisimler) + bosluk * (len(cisimler) - 1)
    W = toplam + 40
    yuks = [cn.get("yuk", 40) + sum(u.get("yuk", 30) for u in cn.get("ust", [])) + cn.get("der", 22) * 0.45
            for cn in cisimler]
    ust = 12
    zy = ust + max(yuks) + 4           # zeminin üst yüzü
    zk = 34                             # zemin kalınlığı
    H = zy + zk + (26 if yer_yazisi else 8)
    c = Cizim(W, H, "katilar")
    # zemin
    if zemin in ("kum", "sunger"):
        dol = "#F3E2B8" if zemin == "kum" else "#FFE98A"
        ken = "#C9A25A" if zemin == "kum" else "#C9A21F"
        c.ekle(f'<rect x="6" y="{zy:.1f}" width="{W - 12:.1f}" height="{zk}" fill="{dol}" stroke="{ken}" stroke-width="1.4"/>')
        import random
        rnd = random.Random(3)
        for _ in range(int((W - 12) * zk / 55)):
            px, py = rnd.uniform(10, W - 10), rnd.uniform(zy + 4, zy + zk - 3)
            if zemin == "kum":
                c.daire(px, py, 0.9, ken)
            else:
                c.ekle(f'<ellipse cx="{px:.1f}" cy="{py:.1f}" rx="2.2" ry="1.4" fill="none" stroke="{ken}" stroke-width="0.8"/>')
        c.metin(W - 10, zy + zk - 7, "Kum" if zemin == "kum" else "Sünger", 12, False, "#8A6B2E", hiza="sag")
    else:
        c.ekle(f'<rect x="6" y="{zy:.1f}" width="{W - 12:.1f}" height="{zk * 0.45:.1f}" fill="{c.gecis("kahve")}" '
               f'stroke="{renk("kahve", 3)}" stroke-width="1.4"/>')
    x = 20
    for cn in cisimler:
        g, h, d = cn.get("gen", 60), cn.get("yuk", 40), cn.get("der", 22)
        iz = cn.get("iz", 0)
        m = cn.get("malzeme", "turuncu")
        taban = zy + iz
        if iz:
            c.ekle(f'<rect x="{x - 2:.1f}" y="{zy:.1f}" width="{g + d * 0.6 + 4:.1f}" height="{iz:.1f}" fill="#000" opacity="0.10"/>')
        _kutu3d(c, x, taban, g, h, d, m)
        if cn.get("etiket"):
            c.metin(x + g / 2, taban - h / 2 + 5, cn["etiket"], boyut + 1, True)
        yy = taban - h
        for u in cn.get("ust", []):
            ug, uh = u.get("gen", g * 0.7), u.get("yuk", 30)
            ux = x + (g - ug) / 2 + d * 0.15
            _kutu3d(c, ux, yy - d * 0.0, ug, uh, d * 0.7, u.get("malzeme", "mavi"))
            if u.get("etiket"):
                c.metin(ux + ug / 2, yy - uh / 2 + 5, u["etiket"], boyut, True)
            yy -= uh
        x += g + d * 0.6 + bosluk
    if yer_yazisi:
        c.metin(W - 8, zy + zk + 18, "Yer (yatay)", 12, False, GRI, hiza="sag")
    return c


def _kutu3d(c, x, taban, g, h, d, m):
    """Ön yüzü x..x+g, taban..taban-h olan dik prizma (üst ve yan yüz eğik)."""
    dx, dy = d * 0.6, d * 0.45
    c.yol(f"M{x:.1f} {taban - h:.1f} L{x + dx:.1f} {taban - h - dy:.1f} L{x + g + dx:.1f} {taban - h - dy:.1f} "
          f"L{x + g:.1f} {taban - h:.1f} Z", dolgu=renk(m, 0), kenar=renk(m, 3), kalinlik=1.4)
    c.yol(f"M{x + g:.1f} {taban - h:.1f} L{x + g + dx:.1f} {taban - h - dy:.1f} L{x + g + dx:.1f} {taban - dy:.1f} "
          f"L{x + g:.1f} {taban:.1f} Z", dolgu=renk(m, 2), kenar=renk(m, 3), kalinlik=1.4)
    c.ekle(f'<rect x="{x:.1f}" y="{taban - h:.1f}" width="{g:.1f}" height="{h:.1f}" fill="{c.gecis(m, [renk(m, 0), renk(m, 1)])}" '
           f'stroke="{renk(m, 3)}" stroke-width="1.4"/>')


# ================================================================== basit makineler
def kaldirac(bolme=6, bolme_gen=36, destek=0, noktalar=None, yukler=(), kuvvetler=(), cubuk_malzeme="kahve",
             yer=True, destek_tip="ucgen", boyut=13):
    """Eşit bölmeli çubuk (ağırlığı önemsiz). Konumlar bölme çizgilerinin indeksidir (0 … bolme).

    destek: destek noktasının indeksi (None → yok; 'duvar' için destek_tip="mafsal").
    noktalar: ["K", "L", "M", …] (bolme+1 harf; boş dize atlanır) çizgilerin üstüne yazılır.
    yukler: [{"konum": 4, "etiket": "P", "asili": False, "malzeme": "mavi", "gen": 30, "yuk": 30}]
            asili=True → iple çubuğun altına asılır; değilse çubuğun üstünde durur.
    kuvvetler: [{"konum": 0, "yon": "asagi" | "yukari", "etiket": "F", "uzunluk": 48}]
    """
    L = bolme * bolme_gen
    sol = 26
    ust_yuk = max([y.get("yuk", 30) for y in yukler if not y.get("asili")] + [0])
    ust_kuv = max([k.get("uzunluk", 48) for k in kuvvetler if k.get("yon", "asagi") == "asagi"] + [0])
    cy = 10 + max(ust_yuk + (18 if noktalar else 0), ust_kuv + 4, 22 if noktalar else 6)
    asili_alt = max([y.get("yuk", 30) + 26 for y in yukler if y.get("asili")] + [0])
    alt_kuv = max([k.get("uzunluk", 48) for k in kuvvetler if k.get("yon") == "yukari"] + [0])
    destek_alt = 36 if destek is not None and destek_tip == "ucgen" else 0
    zemin_y = cy + max(destek_alt, asili_alt + 12 if destek_alt else 0)
    H = max(zemin_y + (34 if yer and destek_alt else 8), cy + alt_kuv + 14, cy + asili_alt + 10)
    c = Cizim(L + 2 * sol, H, "kaldirac")
    X = lambda i: sol + i * bolme_gen  # noqa: E731
    # destek
    if destek is not None:
        dx = X(destek)
        if destek_tip == "ucgen":
            c.yol(f"M{dx:.1f} {cy + 6:.1f} L{dx - 14:.1f} {cy + 34:.1f} L{dx + 14:.1f} {cy + 34:.1f} Z",
                  dolgu=c.gecis("gri"), kenar=KENAR, kalinlik=1.5)
            if zemin_y > cy + 36:  # asılı yük varsa destek bir dikmeyle yere iner
                c.ekle(f'<rect x="{dx - 4:.1f}" y="{cy + 34:.1f}" width="8" height="{zemin_y - cy - 34:.1f}" '
                       f'fill="{renk("gri", 1)}" stroke="{KENAR}" stroke-width="1.2"/>')
            if yer:
                yer_cizgisi(c, max(4, dx - 44), min(L + 2 * sol - 4, dx + 44) if zemin_y > cy + 36 else L + 2 * sol - 4,
                            zemin_y, "Yer (yatay)" if zemin_y <= cy + 36 else "")
        else:
            c.daire(dx, cy, 6, "#ffffff", KENAR, 1.6)
    # çubuk
    c.ekle(f'<rect x="{sol - 4:.1f}" y="{cy - 5:.1f}" width="{L + 8:.1f}" height="10" rx="3" '
           f'fill="{c.gecis(cubuk_malzeme)}" stroke="{renk(cubuk_malzeme, 3)}" stroke-width="1.4"/>')
    for i in range(bolme + 1):
        c.cizgi(X(i), cy - 5, X(i), cy + 5, KENAR, 1.2)
    if noktalar:
        ustte = {y["konum"] for y in yukler if not y.get("asili")} | \
                {k["konum"] for k in kuvvetler if k.get("yon", "asagi") == "asagi"}
        for i, ad in enumerate(noktalar):
            if ad:
                dx_ = 9 if i in ustte else 0
                c.metin(X(i) + dx_, cy - 10, ad, 12.5, True, hiza="sol" if dx_ else "orta")
    for y in yukler:
        g, h = y.get("gen", 30), y.get("yuk", 30)
        xx = X(y["konum"])
        m = y.get("malzeme", "mavi")
        if y.get("asili"):
            c.cizgi(xx, cy + 5, xx, cy + 26, KENAR, 1.4)
            c.kutu(xx - g / 2, cy + 26, g, h, m, r=3)
            c.metin(xx, cy + 26 + h / 2 + 5, y.get("etiket", ""), boyut, True)
        else:
            c.kutu(xx - g / 2, cy - 5 - h, g, h, m, r=3)
            c.metin(xx, cy - 5 - h / 2 + 5, y.get("etiket", ""), boyut, True)
    for k in kuvvetler:
        xx = X(k["konum"])
        u = k.get("uzunluk", 48)
        if k.get("yon", "asagi") == "asagi":
            ok(c, xx, cy - 8 - u, xx, cy - 7, R["mercan"], 2.2)
            c.metin(xx + 8, cy - 8 - u + 12, k.get("etiket", "F"), boyut, True, R["mercan"], hiza="sol")
        else:
            ok(c, xx, cy + 8 + u, xx, cy + 7, R["mercan"], 2.2)
            c.metin(xx + 8, cy + 8 + u - 2, k.get("etiket", "F"), boyut, True, R["mercan"], hiza="sol")
    return c


def _makara(c, x, y, r, m="gri"):
    c.daire(x, y, r, c.gecis(m, [renk(m, 0), renk(m, 1), renk(m, 2)]), renk(m, 3), 1.6)
    c.daire(x, y, r * 0.62, "none", renk(m, 3), 1)
    c.daire(x, y, 3, KENAR)


def makara_sistemi(tip="sabit", r=18, yuk_etiketi="P", kuvvet_etiketi="F", yuk_malzeme="turuncu", boyut=13):
    """Makara düzenekleri (ip ve makara ağırlıkları önemsiz).

    tip: "sabit"     tavana bağlı tek makara; ipin bir ucunda yük, öbür ucuna aşağı F.
         "hareketli" ipin bir ucu tavanda; yük hareketli makaraya asılı; F yukarı.
         "palanga"   bir sabit + bir hareketli makara; F aşağı.
    """
    W, H = 190, 250
    c = Cizim(W, H, "makara")
    tavan(c, 14, W - 14, 16)
    yg, yh = 46, 36
    if tip == "sabit":
        mx, my = W / 2, 56
        c.cizgi(mx, 16, mx, my, KENAR, 1.6)
        _makara(c, mx, my, r)
        c.cizgi(mx - r, my, mx - r, 168, KENAR, 1.6)
        c.kutu(mx - r - yg / 2, 168, yg, yh, yuk_malzeme, r=3)
        c.metin(mx - r, 168 + yh / 2 + 5, yuk_etiketi, boyut, True)
        c.cizgi(mx + r, my, mx + r, 150, KENAR, 1.6)
        ok(c, mx + r, 150, mx + r, 200, R["mercan"], 2.2)
        c.metin(mx + r + 8, 192, kuvvet_etiketi, boyut, True, R["mercan"], hiza="sol")
    elif tip == "hareketli":
        mx, my = W / 2, 150
        c.cizgi(mx - r, 16, mx - r, my, KENAR, 1.6)
        _makara(c, mx, my, r)
        c.cizgi(mx + r, my, mx + r, 70, KENAR, 1.6)
        ok(c, mx + r, 70, mx + r, 30, R["mercan"], 2.2)
        c.metin(mx + r + 8, 48, kuvvet_etiketi, boyut, True, R["mercan"], hiza="sol")
        c.cizgi(mx, my, mx, my + 34, KENAR, 1.6)
        c.kutu(mx - yg / 2, my + 34, yg, yh, yuk_malzeme, r=3)
        c.metin(mx, my + 34 + yh / 2 + 5, yuk_etiketi, boyut, True)
    else:  # palanga
        sx, sy = W / 2 + r, 54
        hx, hy = W / 2, 150
        c.cizgi(sx, 16, sx, sy, KENAR, 1.6)
        _makara(c, sx, sy, r)
        c.cizgi(hx - r, 16, hx - r, hy, KENAR, 1.6)           # ipin sabit ucu
        _makara(c, hx, hy, r)
        c.cizgi(hx + r, hy, sx - r, sy, KENAR, 1.6)            # hareketli → sabit
        c.cizgi(sx + r, sy, sx + r, 150, KENAR, 1.6)
        ok(c, sx + r, 150, sx + r, 196, R["mercan"], 2.2)
        c.metin(sx + r + 8, 190, kuvvet_etiketi, boyut, True, R["mercan"], hiza="sol")
        c.cizgi(hx, hy, hx, hy + 34, KENAR, 1.6)
        c.kutu(hx - yg / 2, hy + 34, yg, yh, yuk_malzeme, r=3)
        c.metin(hx, hy + 34 + yh / 2 + 5, yuk_etiketi, boyut, True)
    return c


def egik_duzlem(taban=230, yukseklik=100, yuk_etiketi="P", kuvvet_etiketi="F", h_yazi="h", l_yazi="ℓ",
                malzeme="kahve", kutu_malzeme="turuncu", boyut=13, yer=True):
    """Sürtünmesiz eğik düzlem: kutu yüzeyin ortasında, F yüzeye paralel. h (yükseklik) ve ℓ (boy) ölçüleriyle."""
    sol, ust = 16, 26
    W, H = taban + sol + 56, yukseklik + ust + (40 if yer else 16)
    c = Cizim(W, H, "egik")
    A = (sol, ust + yukseklik)              # sol alt
    B = (sol + taban, ust + yukseklik)      # sağ alt (dik açı)
    C = (sol + taban, ust)                  # tepe
    c.yol(f"M{A[0]} {A[1]} L{B[0]} {B[1]} L{C[0]} {C[1]} Z", dolgu=c.gecis(malzeme, [renk(malzeme, 0), renk(malzeme, 1)]),
          kenar=renk(malzeme, 3), kalinlik=1.6)
    c.dik_aci(B[0], B[1], -1, -1, 10)
    aci = math.atan2(C[1] - A[1], C[0] - A[0])
    mx, my = A[0] + (C[0] - A[0]) * 0.48, A[1] + (C[1] - A[1]) * 0.48
    kg, kh = 34, 26
    c.ekle(f'<g transform="rotate({math.degrees(aci):.2f} {mx:.1f} {my:.1f})">')
    c.kutu(mx - kg / 2, my - kh, kg, kh, kutu_malzeme, r=3)
    c.metin(mx, my - kh / 2 + 5, yuk_etiketi, boyut, True)
    c.ekle("</g>")
    ux, uy = math.cos(aci), math.sin(aci)
    nx, ny = uy, -ux
    bx, by = mx + ux * (kg / 2 + 2) + nx * -kh / 2 * -1 * 0, my + uy * (kg / 2 + 2)
    bx, by = bx - nx * 0 + (-nx) * (-kh / 2), by + (-ny) * (-kh / 2)
    ok(c, bx, by, bx + ux * 46, by + uy * 46, R["mercan"], 2.2)
    c.metin(bx + ux * 46 - 4, by + uy * 46 - 8, kuvvet_etiketi, boyut, True, R["mercan"], hiza="sag")
    if h_yazi:
        c.olcu_dikey(C[0] + 16, C[1], B[1], h_yazi, 13)
    if l_yazi:
        qx, qy = A[0] + (C[0] - A[0]) * 0.2, A[1] + (C[1] - A[1]) * 0.2
        c.metin(qx - math.sin(-aci) * 0 + nx * 13, qy + ny * 13 + 5, l_yazi, 14, True)
    if yer:
        yer_cizgisi(c, 4, W - 4, A[1], "Yer (yatay)")
    return c


def cikrik(R_=70, r=22, yuk_etiketi="P", kuvvet_etiketi="F", R_yazi="R", r_yazi="r", yuk_malzeme="turuncu", boyut=13):
    """Çıkrığın yandan görünüşü: kol ucu R yarıçaplı çember üzerinde döner, ip r yarıçaplı silindire sarılır."""
    W, H = 2 * R_ + 110, 2 * R_ + 120
    c = Cizim(W, H, "cikrik")
    cx, cy = W / 2 - 10, R_ + 20
    c.ekle(f'<circle cx="{cx}" cy="{cy}" r="{R_}" fill="none" stroke="{GRI}" stroke-width="1.3" stroke-dasharray="5 4"/>')
    c.daire(cx, cy, r, c.gecis("kahve"), renk("kahve", 3), 1.6)
    c.daire(cx, cy, 3, KENAR)
    # kol
    kx, ky = cx + R_ * math.cos(-0.35), cy + R_ * math.sin(-0.35)
    c.cizgi(cx, cy, kx, ky, KENAR, 4)
    c.daire(kx, ky, 5, renk("gri", 2), KENAR, 1.4)
    ok(c, kx, ky, kx + 34 * math.sin(0.35), ky + 34 * math.cos(0.35), R["mercan"], 2.2)
    c.metin(kx + 34 * math.sin(0.35) + 8, ky + 34 * math.cos(0.35) + 4, kuvvet_etiketi, boyut, True, R["mercan"], hiza="sol")
    # yarıçap yazıları
    c.cizgi(cx, cy, cx - R_ * 0.72, cy + R_ * 0.69, GRI, 1.2, kesik=True)
    c.metin(cx - R_ * 0.42, cy + R_ * 0.48, R_yazi, 13, True, hiza="sag")
    c.metin(cx + 4, cy - r - 5, r_yazi, 12.5, True, hiza="sol")
    # ip ve yük
    c.cizgi(cx - r, cy, cx - r, cy + R_ + 30, KENAR, 1.6)
    c.kutu(cx - r - 22, cy + R_ + 30, 44, 34, yuk_malzeme, r=3)
    c.metin(cx - r, cy + R_ + 30 + 22, yuk_etiketi, boyut, True)
    return c


def disliler(disliler_, boyut=13):
    """Birbirine geçmiş dişliler. disliler_: [{"r": 40, "dis": 12, "etiket": "K", "yon": "saat" | "ters" | None}]
    soldan sağa yan yana, birbirine değerek dizilir."""
    x = 14
    ys = max(d["r"] for d in disliler_) + 14
    yer_ = []
    for i, d in enumerate(disliler_):
        x += d["r"] + 4
        yer_.append((x, d))
        x += d["r"] + 2
    W, H = x + 14, 2 * ys + 22
    c = Cizim(W, H, "disli")
    for cx, d in yer_:
        rr, n = d["r"], d.get("dis", max(8, int(d["r"] / 4)))
        pts = []
        for k in range(n * 2):
            a = math.pi * k / n
            rad = rr + (4 if k % 2 == 0 else -2)
            pts.append(f"{cx + rad * math.cos(a):.1f},{ys + rad * math.sin(a):.1f}")
        c.ekle(f'<polygon points="{" ".join(pts)}" fill="{c.gecis("gri")}" stroke="{KENAR}" stroke-width="1.3"/>')
        c.daire(cx, ys, rr * 0.25, "#ffffff", KENAR, 1.3)
        if d.get("etiket"):
            c.metin(cx, ys + rr + 20, d["etiket"], boyut, True)
        if d.get("yon"):
            saat = d["yon"] == "saat"
            a1, a2 = (-2.4, -0.7) if saat else (-0.7, -2.4)
            rr2 = rr * 0.62
            p1 = (cx + rr2 * math.cos(a1), ys + rr2 * math.sin(a1))
            p2 = (cx + rr2 * math.cos(a2), ys + rr2 * math.sin(a2))
            c.yol(f"M{p1[0]:.1f} {p1[1]:.1f} A{rr2:.1f} {rr2:.1f} 0 0 {1 if saat else 0} {p2[0]:.1f} {p2[1]:.1f}",
                  kenar=R["mercan"], kalinlik=2)
            ok(c, p2[0] - (3 if saat else -3), p2[1] - 1, p2[0], p2[1], R["mercan"], 2, uc=7)
    return c


# ================================================================== mevsimler
def dunya_gunes(tarih="21 Haziran", r=62, sehirler=(), donenceler=True, isinlar=True, gunes=False, boyut=12,
                eksen=True, golge=True):
    """Yerküre kesiti ve paralel Güneş ışınları (Güneş solda).

    tarih: "21 Haziran" (Kuzey yarım küre Güneş'e eğik), "21 Aralık" (Güney yarım küre eğik),
           "21 Mart" / "23 Eylül" (ışınlar Ekvator'a dik; eksen kesitte dik çizilir).
    sehirler: [{"ad": "K", "enlem": 40, "taraf": "sol" | "sag"}] enlem + kuzey, − güney (derece).
    Varsayılan ölçü (r=62, Güneş çizilmez, 'Güneş ışınları' yazılır) fen sütununa sığar (≈ 290 px).
    gunes=True ya da büyük r tam sayfa soruda kullanılır.
    """
    egim = {"21 Haziran": 23.5, "21 Aralık": -23.5}.get(tarih, 0.0)
    sol_bos = 112 if gunes else (52 if isinlar else 16)
    sag_bos = (metin_genisligi("Yengeç Dönencesi", boyut) + 14) if donenceler else (metin_genisligi("Ekvator", boyut) + 14)
    W = sol_bos + 2 * r + sag_bos
    H = 2 * r + 64
    c = Cizim(W, H, "dunya")
    cx, cy = sol_bos + r, H / 2
    # eksen yönü (kuzey kutbu): Güneş'e (sola) eğik → (-sin, -cos)
    t = math.radians(egim)
    ax, ay = -math.sin(t), -math.cos(t)
    px, py = -ay, ax              # eksene dik (sağa doğru +)
    if px < 0:
        px, py = -px, -py

    def nokta(enlem, taraf=1):
        f = math.radians(enlem)
        return (cx + r * (math.cos(f) * px * taraf + math.sin(f) * ax),
                cy + r * (math.cos(f) * py * taraf + math.sin(f) * ay))

    if gunes:
        gx, gy = 34, cy
        c.daire(gx, gy, 26, c.gecis("sari", ["#FFF4B0", "#F9D867", "#F2B92A"]), "#C98F12", 1.4)
        for k in range(12):
            a = math.pi * k / 6
            c.cizgi(gx + 31 * math.cos(a), gy + 31 * math.sin(a), gx + 39 * math.cos(a), gy + 39 * math.sin(a), "#E8A817", 2)
        c.metin(gx, gy + 54, "Güneş", boyut, True)
    # gece yarısı (Güneş'in tersi)
    c.daire(cx, cy, r, c.gecis("cam", ["#E7F4FB", "#BFE0F2"]), KENAR, 1.8)
    if golge:
        c.ekle(f'<path d="M{cx:.1f} {cy - r:.1f} A{r} {r} 0 0 1 {cx:.1f} {cy + r:.1f} Z" fill="#0E2A30" opacity="0.18"/>')
    # enlem çizgileri
    def enlem_cizgisi(enlem, yazi, kesik=True, kalin=1.2):
        a1, a2 = nokta(enlem, -1), nokta(enlem, 1)
        c.cizgi(a1[0], a1[1], a2[0], a2[1], KENAR, kalin, kesik=kesik)
        if yazi:
            c.metin(a2[0] + 8, a2[1] + 4, yazi, boyut, False, hiza="sol")
    enlem_cizgisi(0, "Ekvator", kesik=False, kalin=1.6)
    if donenceler:
        enlem_cizgisi(23.5, "Yengeç Dönencesi")
        enlem_cizgisi(-23.5, "Oğlak Dönencesi")
    if eksen:
        k1 = (cx + ax * (r + 16), cy + ay * (r + 16))
        k2 = (cx - ax * (r + 16), cy - ay * (r + 16))
        c.cizgi(k1[0], k1[1], k2[0], k2[1], GRI, 1.3, kesik=True)
    c.metin(cx + ax * (r + 28), cy + ay * (r + 28) + 4, "Kuzey", boyut, True)
    c.metin(cx - ax * (r + 28), cy - ay * (r + 28) + 8, "Güney", boyut, True)
    if isinlar:
        for k in range(-2, 3):
            yy = cy + k * r * 0.42
            # ışın Dünya'nın sol yüzeyine kadar
            dxp = math.sqrt(max(r * r - (yy - cy) ** 2, 0))
            ok(c, sol_bos - 46 if gunes else 4, yy, cx - dxp - 2, yy, "#D49A0F", 1.6)
        if not gunes:
            c.metin(4, cy - r - 16, "Güneş", boyut, False, "#A8740A", hiza="sol")
            c.metin(4, cy - r - 2, "ışınları", boyut, False, "#A8740A", hiza="sol")
    for s in sehirler:
        taraf = -1 if s.get("taraf", "sol") == "sol" else 1
        nx, ny = nokta(s["enlem"], taraf)
        c.daire(nx, ny, 4.2, R["mercan"], KENAR, 1.2)
        dx = -12 if taraf < 0 else 12
        c.metin(nx + dx, ny + (-6 if s["enlem"] >= 0 else 14), s["ad"], boyut + 0.5, True, hiza="sag" if taraf < 0 else "sol")
    return c


def yorunge(konumlar=("21 Haziran", "23 Eylül", "21 Aralık", "21 Mart"), etiketler=None, gen=290, yuk=200, boyut=12):
    """Dünya'nın Güneş çevresindeki dört konumu; eksen her konumda aynı yöne eğik.

    Sıra: sol, üst (arka), sağ, alt (ön). etiketler: konum yazılarının yerine ("I. konum" …).
    Eksen hep sağ üste eğiktir; bu yüzden SAĞ konumda Kuzey yarım küre Güneş'ten uzağa (21 Aralık),
    SOL konumda Güneş'e (21 Haziran) eğik görünür. Varsayılan sıra buna göredir (sol 21 Haziran, sağ 21 Aralık).
    """
    W, H = gen, yuk
    c = Cizim(W, H, "yorunge")
    cx, cy = W / 2, H / 2
    rx, ry = W / 2 - 44, H / 2 - 42
    c.ekle(f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="none" stroke="{GRI}" stroke-width="1.3" stroke-dasharray="6 4"/>')
    c.daire(cx, cy, 20, c.gecis("sari", ["#FFF4B0", "#F9D867", "#F2B92A"]), "#C98F12", 1.3)
    c.metin(cx, cy + 36, "Güneş", boyut, True)
    yerler = [(cx - rx, cy), (cx, cy - ry), (cx + rx, cy), (cx, cy + ry)]
    yazi = etiketler or konumlar
    t = math.radians(23.5)
    for (x, y), ad in zip(yerler, yazi):
        er = 15
        c.daire(x, y, er, c.gecis("cam", ["#E7F4FB", "#9CCBE6"]), KENAR, 1.3)
        ax, ay = math.sin(t), -math.cos(t)
        c.cizgi(x - ax * (er + 6), y - ay * (er + 6), x + ax * (er + 6), y + ay * (er + 6), KENAR, 1.2)
        c.cizgi(x - ay * er, y + ax * er, x + ay * er, y - ax * er, KENAR, 0.9)
        dy = -er - 10 if y <= cy else er + 20
        if y == cy:
            dy = er + 22
        w = metin_genisligi(ad, boyut, True) + 8
        c.ekle(f'<rect x="{x - w / 2:.1f}" y="{y + dy - boyut:.1f}" width="{w:.1f}" height="{boyut + 5:.1f}" rx="3" fill="#ffffff" opacity="0.9"/>')
        c.metin(x, y + dy, ad, boyut, True)
    return c


# ================================================================== DNA ve kalıtım
def dna_modeli(dizi="ATGCAT", eslenik=None, basamak=28, gen=150, isaretli=(), gizli=(), zincir_adlari=None, boyut=13):
    """Çift zincirli DNA merdiveni (dikey). dizi: 1. zincirin bazları (soldan okunur, yukarıdan aşağı).

    eslenik: 2. zincir; None → A–T, G–C kuralıyla tamamlanır ("" bırakılırsa yalnız 1. zincir çizilir: eşlenme modeli).
    isaretli: [(ilk, son, "Gen")] basamak aralığını sağda köşeli ayraçla işaretler.
    gizli: [(zincir, i)] o bazın yerine '?' (zincir 1 ya da 2).
    zincir_adlari: ("1. zincir", "2. zincir")
    """
    n = len(dizi)
    if eslenik is None:
        eslenik = "".join(ESLENIK.get(b, "?") for b in dizi)
    ust = 26 if zincir_adlari else 8
    H = ust + n * basamak + 10
    sag = 70 if isaretli else 12
    W = gen + 28 + sag
    c = Cizim(W, H, "dna")
    x1, x2 = 20, 20 + gen
    c.ekle(f'<rect x="{x1 - 7}" y="{ust - 4}" width="12" height="{n * basamak + 6}" rx="5" fill="{c.gecis("petrol", [renk("petrol", 0), renk("petrol", 1)])}" stroke="{renk("petrol", 3)}" stroke-width="1.3"/>')
    if eslenik:
        c.ekle(f'<rect x="{x2 - 5}" y="{ust - 4}" width="12" height="{n * basamak + 6}" rx="5" fill="{c.gecis("petrol", [renk("petrol", 0), renk("petrol", 1)])}" stroke="{renk("petrol", 3)}" stroke-width="1.3"/>')
    if zincir_adlari:
        c.metin(x1, 15, zincir_adlari[0], 12, False, GRI)
        if eslenik:
            c.metin(x2, 15, zincir_adlari[1], 12, False, GRI)
    yarim = (x2 - x1) / 2
    for i in range(n):
        y = ust + i * basamak + basamak / 2
        for z, (xa, b) in enumerate(((x1 + 5, dizi[i]), (x1 + 5 + yarim, eslenik[i] if eslenik else None)), start=1):
            if b is None:
                continue
            m = BAZ_RENK.get(b, "gri")
            w = yarim - 6
            c.ekle(f'<rect x="{xa:.1f}" y="{y - 9:.1f}" width="{w:.1f}" height="18" rx="3" fill="{pastel(m)[0]}" '
                   f'stroke="{renk(m, 3)}" stroke-width="1.2"/>')
            yazi = "?" if (z, i) in [tuple(g) for g in gizli] else b
            c.metin(xa + w / 2, y + 5, yazi, boyut, True)
    for ilk, son, ad in isaretli:
        ya, yb = ust + ilk * basamak + 2, ust + (son + 1) * basamak - 2
        xx = x2 + 16
        c.yol(f"M{xx:.1f} {ya:.1f} L{xx + 6:.1f} {ya:.1f} L{xx + 6:.1f} {yb:.1f} L{xx:.1f} {yb:.1f}", kenar=R["mercan"], kalinlik=1.8)
        c.metin(xx + 12, (ya + yb) / 2 + 5, ad, 12.5, True, R["mercan"], hiza="sol")
    return c


def nukleotit(baz="A", etiketler=True, sembol=None, boyut=12.5):
    """Bir nükleotit: fosfat (daire) – şeker (beşgen) – organik baz (dikdörtgen).
    sembol: {"fosfat": "★", "seker": "▲", "baz": "■"} verilirse adların yerine semboller yazılır."""
    W, H = 210, 92
    c = Cizim(W, H, "nukleotit")
    fx, fy = 30, 40
    c.daire(fx, fy, 18, pastel("sari")[0], KENAR, 1.4)
    sx, sy = 98, 46
    pts = [(sx + 24 * math.cos(math.radians(-90 + 72 * k)), sy + 24 * math.sin(math.radians(-90 + 72 * k))) for k in range(5)]
    c.cizgi(fx + 18, fy, sx - 22, sy - 6, KENAR, 1.6)
    c.ekle('<polygon points="' + " ".join(f"{x:.1f},{y:.1f}" for x, y in pts) + f'" fill="{pastel("nane")[0]}" stroke="{KENAR}" stroke-width="1.4"/>')
    bx = 150
    c.cizgi(sx + 23, sy, bx, sy, KENAR, 1.6)
    c.ekle(f'<rect x="{bx}" y="{sy - 16}" width="48" height="32" rx="4" fill="{pastel(BAZ_RENK.get(baz, "mavi"))[0]}" stroke="{KENAR}" stroke-width="1.4"/>')
    if sembol:
        c.metin(fx, fy + 5, sembol.get("fosfat", ""), 14, True)
        c.metin(sx, sy + 5, sembol.get("seker", ""), 14, True)
        c.metin(bx + 24, sy + 5, sembol.get("baz", ""), 14, True)
    else:
        c.metin(bx + 24, sy + 5, baz, 14, True)
    if etiketler and not sembol:
        c.metin(fx, fy + 36, "Fosfat", boyut, False, GRI)
        c.metin(sx, sy + 40, "Şeker", boyut, False, GRI)
        c.metin(bx + 24, sy + 34, "Organik baz", boyut, False, GRI)
    return c


def punnett(ebeveyn1="Mm", ebeveyn2="Mm", hucre=52, gizli=(), boyut=14, baslik=None):
    """Punnett karesi: üstte 1. ebeveynin, solda 2. ebeveynin gametleri; hücrelerde yavru genotipleri.
    gizli: [(satır, sütun)] '?' yazılır."""
    g1, g2 = list(ebeveyn1), list(ebeveyn2)
    ust = 24 if baslik else 4
    W, H = hucre * 3 + 12, ust + hucre * 3 + 8
    c = Cizim(W, H, "punnett")
    if baslik:
        c.metin(W / 2, 16, baslik, 13, True)
    x0, y0 = 6, ust
    for j, g in enumerate(g1):
        c.ekle(f'<rect x="{x0 + (j + 1) * hucre}" y="{y0}" width="{hucre}" height="{hucre}" fill="{pastel("sari")[0]}" stroke="{KENAR}" stroke-width="1.2"/>')
        c.metin(x0 + (j + 1.5) * hucre, y0 + hucre / 2 + 5, g, boyut, True)
    for i, g in enumerate(g2):
        c.ekle(f'<rect x="{x0}" y="{y0 + (i + 1) * hucre}" width="{hucre}" height="{hucre}" fill="{pastel("sari")[0]}" stroke="{KENAR}" stroke-width="1.2"/>')
        c.metin(x0 + hucre / 2, y0 + (i + 1.5) * hucre + 5, g, boyut, True)
        for j, h in enumerate(g1):
            gen = "".join(sorted(h + g, key=lambda ch: (ch.islower(), ch)))
            c.ekle(f'<rect x="{x0 + (j + 1) * hucre}" y="{y0 + (i + 1) * hucre}" width="{hucre}" height="{hucre}" fill="#ffffff" stroke="{KENAR}" stroke-width="1.2"/>')
            c.metin(x0 + (j + 1.5) * hucre, y0 + (i + 1.5) * hucre + 5, "?" if (i, j) in [tuple(x) for x in gizli] else gen, boyut, True)
    return c


def soyagaci(bireyler, evlilikler=(), cocuklar=(), aralik=64, kusak_arasi=78, r=14, boyut=12.5, lejant=None):
    """Soyağacı. bireyler: [{"id": "a", "cins": "e" | "k", "x": 0, "kusak": 0, "ozellik": True, "etiket": "1"}]
    (x: aynı kuşakta sıra indeksi, kuşak 0 en üstte). evlilikler: [("a", "b")]. cocuklar: [("a", "b", ["c", "d"])].
    ozellik=True → dolu şekil (özelliği gösteren birey). lejant: ("Özelliği gösteren", "Göstermeyen")."""
    B = {b["id"]: b for b in bireyler}
    X = lambda b: 30 + b["x"] * aralik  # noqa: E731
    Y = lambda b: 26 + b["kusak"] * kusak_arasi  # noqa: E731
    W = max(60 + max(b["x"] for b in bireyler) * aralik, 170 if lejant else 0)
    H = 60 + max(b["kusak"] for b in bireyler) * kusak_arasi + (46 if lejant else 0)
    c = Cizim(W, H, "soyagaci")
    for a, b in evlilikler:
        c.cizgi(X(B[a]), Y(B[a]), X(B[b]), Y(B[b]), KENAR, 1.6)
    for a, b, ls in cocuklar:
        mx, my = (X(B[a]) + X(B[b])) / 2, Y(B[a])
        ys = my + kusak_arasi / 2
        c.cizgi(mx, my, mx, ys, KENAR, 1.6)
        xs = [X(B[k]) for k in ls]
        c.cizgi(min(xs + [mx]), ys, max(xs + [mx]), ys, KENAR, 1.6)
        for k in ls:
            c.cizgi(X(B[k]), ys, X(B[k]), Y(B[k]) - r, KENAR, 1.6)
    for b in bireyler:
        x, y = X(b), Y(b)
        dol = renk("petrol", 2) if b.get("ozellik") else "#ffffff"
        if b["cins"] == "e":
            c.ekle(f'<rect x="{x - r}" y="{y - r}" width="{2 * r}" height="{2 * r}" fill="{dol}" stroke="{KENAR}" stroke-width="1.6"/>')
        else:
            c.daire(x, y, r, dol, KENAR, 1.6)
        if b.get("etiket"):
            c.metin(x, y + r + 15, b["etiket"], boyut, True)
    if lejant:
        ly = H - 42
        c.ekle(f'<rect x="12" y="{ly}" width="14" height="14" fill="{renk("petrol", 2)}" stroke="{KENAR}"/>')
        c.metin(32, ly + 12, lejant[0], 12, False, hiza="sol")
        c.ekle(f'<rect x="12" y="{ly + 20}" width="14" height="14" fill="#fff" stroke="{KENAR}"/>')
        c.metin(32, ly + 32, lejant[1], 12, False, hiza="sol")
    return c


# ================================================================== madde ve endüstri
_SINIF = {  # ilk 4 periyodun A grupları: (periyot, grup) → sınıf
    (1, 1): "ametal", (1, 8): "soygaz",
    (2, 1): "metal", (2, 2): "metal", (2, 3): "yarimetal", (2, 4): "ametal", (2, 5): "ametal", (2, 6): "ametal",
    (2, 7): "ametal", (2, 8): "soygaz",
    (3, 1): "metal", (3, 2): "metal", (3, 3): "metal", (3, 4): "yarimetal", (3, 5): "ametal", (3, 6): "ametal",
    (3, 7): "ametal", (3, 8): "soygaz",
    (4, 1): "metal", (4, 2): "metal", (4, 3): "metal", (4, 4): "yarimetal", (4, 5): "yarimetal", (4, 6): "ametal",
    (4, 7): "ametal", (4, 8): "soygaz",
}
_SEMBOL = {(1, 1): "H", (1, 8): "He", (2, 1): "Li", (2, 2): "Be", (2, 3): "B", (2, 4): "C", (2, 5): "N", (2, 6): "O",
           (2, 7): "F", (2, 8): "Ne", (3, 1): "Na", (3, 2): "Mg", (3, 3): "Al", (3, 4): "Si", (3, 5): "P", (3, 6): "S",
           (3, 7): "Cl", (3, 8): "Ar", (4, 1): "K", (4, 2): "Ca", (4, 3): "Ga", (4, 4): "Ge", (4, 5): "As",
           (4, 6): "Se", (4, 7): "Br", (4, 8): "Kr"}
SINIF_ADI = {"metal": "Metal", "ametal": "Ametal", "yarimetal": "Yarı metal", "soygaz": "Soy gaz"}


def periyodik_tablo(periyot=4, hucre=32, desen="otomatik", sinif=None, semboller=None, element_sembolu=False,
                    numarali=None, grup_basliklari=True, periyot_no=True, lejant=True, sadece_bunlar=None, boyut=13):
    """A gruplarından oluşan periyodik tablo kesiti (1A–8A, 1.–periyot. periyotlar; LGS'deki gibi).

    desen: "otomatik" → hücreler metal/ametal/yarı metal/soy gaz desenleriyle taranır (gerçek sınıflar);
           "yok" → hepsi boş (öğrenci yerini bilir).
    sinif: {(periyot, grup): "metal" | "ametal" | "yarimetal" | "soygaz" | "bos"} desen üzerine yazar.
    semboller: {(p, g): "★"} hücreye sembol/harf koyar (soruda gizli element). element_sembolu=True → gerçek
               sembolleri (H, He, Li …) yazar. numarali: {(p, g): "I"} bölge numarası.
    sadece_bunlar: [(p, g)] yalnız bu hücreler çizilir (kısmi tablo).
    """
    sol = 24 if periyot_no else 6
    ust = 22 if grup_basliklari else 6
    W = sol + 8 * hucre + 10
    lej_h = 48 if lejant and desen != "yok" else 0
    H = ust + periyot * hucre + 8 + lej_h
    c = Cizim(W, H, "periyodik")
    for g in range(1, 9):
        if grup_basliklari:
            c.metin(sol + (g - 0.5) * hucre, ust - 7, f"{g}A", 12, True, GRI)
    for p in range(1, periyot + 1):
        if periyot_no:
            c.metin(sol - 8, ust + (p - 0.5) * hucre + 4.5, str(p), 12, True, GRI, hiza="sag")
        for g in range(1, 9):
            if (p, g) not in _SINIF:
                continue
            if sadece_bunlar and (p, g) not in [tuple(x) for x in sadece_bunlar]:
                continue
            x, y = sol + (g - 1) * hucre, ust + (p - 1) * hucre
            s = (sinif or {}).get((p, g)) or (_SINIF[(p, g)] if desen == "otomatik" else "bos")
            c.ekle(f'<rect x="{x:.1f}" y="{y:.1f}" width="{hucre}" height="{hucre}" fill="{_desen(c, s)}" '
                   f'stroke="{KENAR}" stroke-width="1.2"/>')
            yazi = (semboller or {}).get((p, g)) or ((numarali or {}).get((p, g)))
            if not yazi and element_sembolu:
                yazi = _SEMBOL[(p, g)]
            if yazi:
                c.ekle(f'<rect x="{x + hucre / 2 - 10:.1f}" y="{y + hucre / 2 - 10:.1f}" width="20" height="20" rx="4" fill="#ffffff" opacity="0.85"/>')
                c.metin(x + hucre / 2, y + hucre / 2 + 5, yazi, boyut, True)
    if lej_h:
        ly = ust + periyot * hucre + 12
        for i, s in enumerate(("metal", "yarimetal", "ametal", "soygaz")):
            lx = sol + (i % 2) * 4 * hucre
            yy = ly + (i // 2) * 20
            c.ekle(f'<rect x="{lx}" y="{yy}" width="14" height="14" fill="{_desen(c, s)}" stroke="{KENAR}" stroke-width="1"/>')
            c.metin(lx + 19, yy + 11.5, SINIF_ADI[s], 12, False, hiza="sol")
    return c


def ph_cetveli(isaretler=(), gen=252, boyut=12.5, yazilar=True):
    """0–14 pH cetveli: kırmızı (asit) → yeşil (nötr) → mor (baz). isaretler: [{"ph": 3, "ad": "K"}] üstte ok + ad."""
    ust = 34 if isaretler else 8
    W, H = gen + 30, ust + 60
    c = Cizim(W, H, "ph")
    x0, x1 = 15, 15 + gen
    gid = c.gecis("ph", ["#D9372B", "#F08A24", "#F6D32D", "#7BC043", "#2E9E6B", "#3A7CC2", "#6A3D9A"], dikey=False)
    c.ekle(f'<rect x="{x0}" y="{ust}" width="{gen}" height="18" rx="3" fill="{gid}" stroke="{KENAR}" stroke-width="1.2"/>')
    for v in range(15):
        x = x0 + gen * v / 14
        c.cizgi(x, ust + 18, x, ust + 24, KENAR, 1.1)
        c.metin(x, ust + 37, str(v), 12, v == 7)
    if yazilar:
        c.metin(x0, ust + 54, "Asit", 12, True, "#B4382D", hiza="sol")
        c.metin(x0 + gen / 2, ust + 54, "Nötr", 12, True, "#2E7D4F")
        c.metin(x1, ust + 54, "Baz", 12, True, "#5B3A8F", hiza="sag")
    for i in isaretler:
        x = x0 + gen * i["ph"] / 14
        ok(c, x, ust - 22, x, ust - 2, KENAR, 1.6, uc=7)
        c.metin(x, ust - 25, i["ad"], 13, True)
    return c


# ---------------------------------------------------------------- laboratuvar malzemeleri (betiklerde birleştirilir)
def beher(gen=70, yuk=86, sivi=50, sivi_malzeme="su", etiket=None, ad=None, olcek_cizgisi=True):
    """Beher (üstü açık, hafif ağızlı). sivi: sıvı yüksekliği px. etiket alta, ad sıvının içine yazılır."""
    W, H = gen + 16, yuk + (30 if etiket else 12)
    c = Cizim(W, H, "beher")
    x0, y0, y1 = 8, 6, 6 + yuk
    s_ust, s_alt, s_ken = SIVI.get(sivi_malzeme, SIVI["su"])
    if sivi:
        c.ekle(f'<rect x="{x0 + 2}" y="{y1 - sivi:.1f}" width="{gen - 4}" height="{sivi - 2:.1f}" fill="{c.gecis("b" + sivi_malzeme, [s_ust, s_alt])}"/>')
        c.cizgi(x0 + 2, y1 - sivi, x0 + gen - 2, y1 - sivi, s_ken, 1.3)
    c.yol(f"M{x0 - 4} {y0} L{x0} {y0 + 4} L{x0} {y1} L{x0 + gen} {y1} L{x0 + gen} {y0 + 4} L{x0 + gen + 4} {y0}",
          kenar=KENAR, kalinlik=2)
    if olcek_cizgisi:
        for k in range(1, 4):
            yy = y1 - yuk * k / 4
            c.cizgi(x0 + gen - 14, yy, x0 + gen - 3, yy, GRI, 1)
    if ad:
        c.metin(x0 + gen / 2, y1 - max(sivi, 24) / 2 + 5, ad, 12, False, s_ken)
    if etiket:
        c.metin(x0 + gen / 2, y1 + 20, etiket, 13, True)
    return c


def deney_tupu(yuk=110, gen=30, sivi=40, sivi_malzeme="su", tipa=False, etiket=None, ad=None, kati=None):
    """Deney tüpü. kati: {"yuk": 14, "renk": "#6B4E9A"} tabanda katı madde; tipa=True → mantar tıpa."""
    W, H = gen + 24, yuk + (30 if etiket else 12) + (10 if tipa else 0)
    c = Cizim(W, H, "tup")
    x0, y0 = 12, 6 + (10 if tipa else 0)
    y1 = y0 + yuk - gen / 2
    s_ust, s_alt, s_ken = SIVI.get(sivi_malzeme, SIVI["su"])
    d = (f"M{x0} {y0} L{x0} {y1} A{gen / 2} {gen / 2} 0 0 0 {x0 + gen} {y1} L{x0 + gen} {y0}")
    if sivi:
        ys = y0 + yuk - sivi
        c.yol(f"M{x0 + 1.5} {ys:.1f} L{x0 + 1.5} {y1} A{gen / 2 - 1.5} {gen / 2 - 1.5} 0 0 0 {x0 + gen - 1.5} {y1} L{x0 + gen - 1.5} {ys:.1f} Z",
              dolgu=c.gecis("t" + sivi_malzeme, [s_ust, s_alt]))
        c.cizgi(x0 + 1.5, ys, x0 + gen - 1.5, ys, s_ken, 1.2)
    if kati:
        kh = kati.get("yuk", 12)
        c.yol(f"M{x0 + 2} {y0 + yuk - kh:.1f} Q{x0 + gen / 2} {y0 + yuk - kh - 5:.1f} {x0 + gen - 2} {y0 + yuk - kh:.1f} "
              f"L{x0 + gen - 2} {y1} A{gen / 2 - 2} {gen / 2 - 2} 0 0 1 {x0 + 2} {y1} Z", dolgu=kati.get("renk", "#8C6BB1"))
    c.yol(d, kenar=KENAR, kalinlik=1.8)
    c.cizgi(x0 - 3, y0, x0 + gen + 3, y0, KENAR, 1.8)
    if tipa:
        c.ekle(f'<path d="M{x0 - 1} {y0 - 12} L{x0 + gen + 1} {y0 - 12} L{x0 + gen - 2} {y0 + 6} L{x0 + 2} {y0 + 6} Z" '
               f'fill="{c.gecis("kahve")}" stroke="{renk("kahve", 3)}" stroke-width="1.3"/>')
    if ad:
        c.metin(x0 + gen / 2, y0 + yuk - sivi / 2, ad, 12, False, s_ken)
    if etiket:
        c.metin(x0 + gen / 2, y0 + yuk + 20, etiket, 13, True)
    return c


def isitici(gen=74, yazi="Isıtıcı"):
    """Elektrikli ısıtıcı (ocak) — kabın altına konur."""
    c = Cizim(gen + 10, 40, "isitici")
    c.kutu(5, 12, gen, 22, "gri", r=4)
    for k in range(3):
        c.yol(f"M{18 + k * 20} 10 q4 -5 0 -9", kenar=R["mercan"], kalinlik=1.6)
    if yazi:
        c.metin(5 + gen / 2, 28, yazi, 11.5, False)
    return c


def termometre(yuk=120, oran=0.5, etiket=None, olcek=False):
    """Termometre; oran: sıvı sütunu (0–1)."""
    c = Cizim(40, yuk + (24 if etiket else 8), "termo")
    x = 20
    c.ekle(f'<rect x="{x - 6}" y="4" width="12" height="{yuk - 14}" rx="6" fill="#ffffff" stroke="{KENAR}" stroke-width="1.4"/>')
    c.daire(x, yuk - 6, 9, "#D2544A", KENAR, 1.4)
    h = (yuk - 26) * oran
    c.ekle(f'<rect x="{x - 2.5}" y="{yuk - 14 - h:.1f}" width="5" height="{h + 4:.1f}" fill="#D2544A"/>')
    if olcek:
        for k in range(6):
            yy = yuk - 18 - (yuk - 30) * k / 5
            c.cizgi(x + 6, yy, x + 11, yy, GRI, 1)
    if etiket:
        c.metin(x, yuk + 18, etiket, 12.5, True)
    return c


def bitki(boy=90, saksi=True, yaprak=5):
    """Saksıda bitki (fotosentez deneyleri)."""
    W, H = 90, boy + (40 if saksi else 6)
    c = Cizim(W, H, "bitki")
    cx = W / 2
    taban = boy + 4
    c.cizgi(cx, taban, cx, 10, "#3E7F2C", 3)
    for k in range(yaprak):
        y = taban - 16 - k * (boy - 26) / max(yaprak - 1, 1)
        s = -1 if k % 2 else 1
        c.yol(f"M{cx} {y:.1f} q{s * 14} {-16} {s * 30} {-4} q{-s * 14} {12} {-s * 30} {4} Z",
              dolgu=c.gecis("yesil"), kenar="#3E7F2C", kalinlik=1.2)
    if saksi:
        c.yol(f"M{cx - 28} {taban} L{cx + 28} {taban} L{cx + 21} {taban + 34} L{cx - 21} {taban + 34} Z",
              dolgu=c.gecis("turuncu"), kenar=renk("turuncu", 3), kalinlik=1.4)
        c.ekle(f'<rect x="{cx - 31}" y="{taban - 3}" width="62" height="8" rx="2" fill="{renk("turuncu", 2)}" stroke="{renk("turuncu", 3)}" stroke-width="1.2"/>')
    return c


def isik_kaynagi(r=14, isinlar=True, etiket=None):
    """Ampul/lamba; isinlar=True → çevresinde kısa ışık çizgileri."""
    c = Cizim(2 * r + 40, 2 * r + 50 + (16 if etiket else 0), "isik")
    cx, cy = r + 20, r + 20
    if isinlar:
        for k in range(8):
            a = math.pi * k / 4
            c.cizgi(cx + (r + 5) * math.cos(a), cy + (r + 5) * math.sin(a), cx + (r + 13) * math.cos(a),
                    cy + (r + 13) * math.sin(a), "#E8A817", 1.8)
    c.daire(cx, cy, r, c.gecis("sari", ["#FFFBE0", "#FBE27A", "#F2B92A"]), "#C98F12", 1.4)
    c.ekle(f'<rect x="{cx - r * 0.5:.1f}" y="{cy + r - 2:.1f}" width="{r:.1f}" height="{r * 0.7:.1f}" fill="{renk("gri", 2)}" stroke="{KENAR}" stroke-width="1.1"/>')
    if etiket:
        c.metin(cx, 2 * r + 56, etiket, 12.5, True)
    return c


def cam_fanus(gen=160, yuk=150, etiket=None):
    """Kapalı cam fanus (çan) — içine betikte bitki, mum vb. yerleştirilir."""
    c = Cizim(gen + 12, yuk + 16, "fanus")
    x0, y1 = 6, yuk + 6
    c.yol(f"M{x0} {y1} L{x0} {30} Q{x0} 6 {x0 + 30} 6 L{x0 + gen - 30} 6 Q{x0 + gen} 6 {x0 + gen} 30 L{x0 + gen} {y1}",
          dolgu="#EAF6FC", kenar="#5A9FBD", kalinlik=2, opak=0.75)
    c.cizgi(x0 - 4, y1, x0 + gen + 4, y1, KENAR, 2.4)
    c.yol(f"M{x0 + 14} 40 Q{x0 + 14} 18 {x0 + 34} 16", kenar="#ffffff", kalinlik=3, opak=0.9)
    if etiket:
        c.metin(x0 + gen - 8, 26, etiket, 12, False, GRI, hiza="sag")
    return c


# ================================================================== elektrik
def _yukler(c, cx, cy, r, dagilim, boyut=12):
    """Kürenin içine + ve − işaretleri. dagilim: 'notr' | '+' | '-' | 'kutuplu-sol-' | 'kutuplu-sol+'."""
    def arti(x, y):
        c.cizgi(x - 4, y, x + 4, y, "#B23A2E", 1.8)
        c.cizgi(x, y - 4, x, y + 4, "#B23A2E", 1.8)

    def eksi(x, y):
        c.cizgi(x - 4, y, x + 4, y, "#2F5E9E", 1.8)
    k = r * 0.48
    if dagilim == "notr":
        for (x, y, s) in ((-k, -k * 0.6, 1), (k, -k * 0.6, 0), (-k, k * 0.6, 0), (k, k * 0.6, 1)):
            (arti if s else eksi)(cx + x, cy + y)
    elif dagilim in ("+", "-"):
        for (x, y) in ((-k, -k * 0.6), (k, -k * 0.6), (-k, k * 0.6), (k, k * 0.6), (0, 0)):
            (arti if dagilim == "+" else eksi)(cx + x, cy + y)
    elif dagilim.startswith("kutuplu"):
        sol_isaret = dagilim[-1]
        for y in (-r * 0.33, r * 0.33):
            (arti if sol_isaret == "+" else eksi)(cx - r * 0.56, cy + y)
            (eksi if sol_isaret == "+" else arti)(cx + r * 0.56, cy + y)


def yuklu_kureler(kureler, ip=True, bosluk=26, r=26, boyut=13, tavan_yazi=None):
    """Asılı (yalıtkan ip) ya da yalıtkan saplı iletken küreler.

    kureler: [{"etiket": "K", "yuk": "notr" | "+" | "-" | "kutuplu-sol-" | "kutuplu-sol+" | None, "temas": False,
               "malzeme": "gri"}] — temas=True olan küre bir öncekine değer (aradaki boşluk sıfır).
    ip=True → tavandan iple asılı; False → alttan yalıtkan sap üstünde.
    """
    x = 16
    yer_ = []
    for i, k in enumerate(kureler):
        if i and not k.get("temas"):
            x += bosluk
        yer_.append((x + r, k))
        x += 2 * r
    W = x + 16
    H = (70 if ip else 30) + 2 * r + (26 if ip else 70)
    c = Cizim(W, H, "kureler")
    cy = (64 if ip else 16) + r
    if ip:
        tavan(c, 8, W - 8, 14, tavan_yazi)
    for cx, k in yer_:
        if ip:
            c.cizgi(cx, 14, cx, cy - r, KENAR, 1.3)
        else:
            c.ekle(f'<rect x="{cx - 4}" y="{cy + r}" width="8" height="46" fill="{renk("kahve", 1)}" stroke="{renk("kahve", 3)}" stroke-width="1.2"/>')
            c.ekle(f'<rect x="{cx - 18}" y="{cy + r + 46}" width="36" height="7" rx="2" fill="{renk("kahve", 2)}" stroke="{renk("kahve", 3)}" stroke-width="1.2"/>')
        m = k.get("malzeme", "gri")
        c.daire(cx, cy, r, c.gecis(m, [renk(m, 0), renk(m, 1), renk(m, 2)]), renk(m, 3), 1.6)
        c.ekle(f'<ellipse cx="{cx - r * 0.35:.1f}" cy="{cy - r * 0.42:.1f}" rx="{r * 0.28:.1f}" ry="{r * 0.16:.1f}" fill="#fff" opacity="0.6"/>')
        if k.get("yuk"):
            _yukler(c, cx, cy, r, k["yuk"])
        if k.get("etiket"):
            c.metin(cx, cy + r + 18 if ip else cy - r - 8, k["etiket"], boyut, True)
    return c


def yuklu_cubuk(yuk="+", gen=130, etiket=None, sap=True, malzeme="mor"):
    """Yüklü çubuk (yatay); sap=True → sol ucunda yalıtkan sap."""
    W, H = gen + (46 if sap else 12), 46 + (18 if etiket else 0)
    c = Cizim(W, H, "cubuk")
    x0 = 40 if sap else 6
    if sap:
        c.ekle(f'<rect x="6" y="17" width="38" height="12" rx="4" fill="{renk("kahve", 1)}" stroke="{renk("kahve", 3)}" stroke-width="1.2"/>')
    c.ekle(f'<rect x="{x0}" y="14" width="{gen}" height="18" rx="9" fill="{c.gecis(malzeme, [renk(malzeme, 0), renk(malzeme, 1)])}" stroke="{renk(malzeme, 3)}" stroke-width="1.4"/>')
    if yuk:
        for k in range(4):
            x = x0 + 22 + k * (gen - 40) / 3
            if yuk == "+":
                c.cizgi(x - 4, 23, x + 4, 23, "#B23A2E", 1.8)
                c.cizgi(x, 19, x, 27, "#B23A2E", 1.8)
            else:
                c.cizgi(x - 4, 23, x + 4, 23, "#2F5E9E", 1.8)
    if etiket:
        c.metin(x0 + gen / 2, 52, etiket, 12.5, True)
    return c


def elektroskop(yapraklar="acik", yuk=None, etiket=None, topuz_yuk=None):
    """Elektroskop: topuz, iletken çubuk, cam kap içinde iki yaprak.
    yapraklar: "acik" | "kapali" | "az_acik". yuk: yapraklardaki işaret ("+", "-", None)."""
    W, H = 130, 190 + (18 if etiket else 0)
    c = Cizim(W, H, "elektroskop")
    cx = W / 2
    c.daire(cx, 22, 14, c.gecis("gri", [renk("gri", 0), renk("gri", 1), renk("gri", 2)]), renk("gri", 3), 1.5)
    if topuz_yuk:
        for dx in (-5, 5):
            if topuz_yuk == "+":
                c.cizgi(cx + dx - 3, 22, cx + dx + 3, 22, "#B23A2E", 1.6)
                c.cizgi(cx + dx, 19, cx + dx, 25, "#B23A2E", 1.6)
            else:
                c.cizgi(cx + dx - 3, 22, cx + dx + 3, 22, "#2F5E9E", 1.6)
    c.cizgi(cx, 36, cx, 128, renk("gri", 3), 3.5)
    # cam kap
    c.yol(f"M{cx - 50} 180 L{cx - 50} 92 Q{cx - 50} 70 {cx - 26} 70 L{cx + 26} 70 Q{cx + 50} 70 {cx + 50} 92 L{cx + 50} 180 Z",
          dolgu="#EAF6FC", kenar="#5A9FBD", kalinlik=1.8, opak=0.8)
    c.ekle(f'<rect x="{cx - 10}" y="62" width="20" height="12" fill="{renk("kahve", 1)}" stroke="{renk("kahve", 3)}" stroke-width="1.2"/>')
    c.cizgi(cx - 56, 180, cx + 56, 180, KENAR, 2)
    aci = {"acik": 32, "az_acik": 16, "kapali": 3}[yapraklar]
    for s in (-1, 1):
        a = math.radians(aci) * s
        x2, y2 = cx + 34 * math.sin(a), 128 + 34 * math.cos(a)
        c.yol(f"M{cx} 128 L{x2:.1f} {y2:.1f}", kenar="#C98F12", kalinlik=5)
        if yuk:
            mx, my = cx + 22 * math.sin(a) + 9 * s, 128 + 22 * math.cos(a)
            if yuk == "+":
                c.cizgi(mx - 3, my, mx + 3, my, "#B23A2E", 1.6)
                c.cizgi(mx, my - 3, mx, my + 3, "#B23A2E", 1.6)
            else:
                c.cizgi(mx - 3, my, mx + 3, my, "#2F5E9E", 1.6)
    if etiket:
        c.metin(cx, 200, etiket, 12.5, True)
    return c


# ================================================================== grafik: sürekli zaman grafiği
def zaman_grafigi(seriler, x_max, y_max, y_min=0, x_isaretler=(), y_isaretler=(), x_baslik="Zaman (dakika)",
                  y_baslik="Sıcaklık (°C)", baslik=None, gen=210, yuk=140, kesik=True, lejant=None, boyut=12.5):
    """Sürekli (parça parça doğrusal) çizgi grafiği: ısınma–soğuma, hâl değişimi, basınç–zaman (LGS fen dili).

    seriler: [{"ad": "K", "noktalar": [[0, 20], [5, 80], [10, 80], [15, 100]], "malzeme": "mavi"}]
    x_isaretler / y_isaretler: eksende yazılacak değerler (yalnız bunlar yazılır; düzenli ölçek yoktur).
    kesik=True → işaretli değerlerle noktalar arasında eksenlere kesik çizgi.
    Değer verilmeyecekse işaretleri boş bırak (yalnız eğrinin biçimi okunur).
    """
    from .grafikler import _baslik_olc, _baslik_ciz, _ok, _isaret, _seriler
    seriler = _seriler(seriler, ["mavi", "turuncu", "yesil"])
    bas = _baslik_olc(baslik, max(gen + 60, 260))
    sol = 14 + max([metin_genisligi(str(v), 12.5) for v in y_isaretler] + [10]) + 8
    ust = 4 + (bas[3] + 6 if bas else 0) + 22
    lej = lejant if lejant is not None else len(seriler) > 1
    sag = max(26, (60 if lej else 0))
    W = max(sol + gen + sag, sol + gen + 20 - metin_genisligi(x_baslik, 12.5) * 0 )
    H = ust + yuk + 46
    c = Cizim(W, H, "zaman")
    _baslik_ciz(c, bas, W / 2, 4)
    x0, y0 = sol, ust
    taban = y0 + yuk
    X = lambda t: x0 + gen * t / x_max  # noqa: E731
    Y = lambda v: taban - yuk * (v - y_min) / (y_max - y_min)  # noqa: E731
    c.metin(max(2, x0 - 12), ust - 12, y_baslik, 12.5, False, hiza="sol")
    c.metin(x0 + gen + 16, taban + 34, x_baslik, 12.5, False, hiza="sag")
    if y_min < 0:
        c.cizgi(x0, Y(0), x0 + gen, Y(0), GRI, 1, kesik=True)
    for v in y_isaretler:
        y = Y(v)
        c.cizgi(x0 - 4, y, x0, y, METIN, 1.2)
        c.metin(x0 - 7, y + 4.5, str(v).replace(".", ",").replace("-", "−"), 12.5, False, hiza="sag")
        if kesik:
            xs = [X(t) for s in seriler for t, d in s["noktalar"] if d == v]
            if xs:
                c.ekle(f'<line x1="{x0:.1f}" y1="{y:.1f}" x2="{max(xs):.1f}" y2="{y:.1f}" stroke="{GRI}" stroke-width="1" stroke-dasharray="4 3"/>')
    for t in x_isaretler:
        x = X(t)
        c.cizgi(x, taban, x, taban + 4, METIN, 1.2)
        c.metin(x, taban + 17, str(t).replace(".", ","), 12.5, False)
        if kesik:
            ys = [Y(d) for s in seriler for tt, d in s["noktalar"] if tt == t]
            if ys and t:
                c.ekle(f'<line x1="{x:.1f}" y1="{taban:.1f}" x2="{x:.1f}" y2="{min(ys):.1f}" stroke="{GRI}" stroke-width="1" stroke-dasharray="4 3"/>')
    for s in seriler:
        m = s["malzeme"]
        d = " ".join(f"{'M' if i == 0 else 'L'}{X(t):.1f} {Y(v):.1f}" for i, (t, v) in enumerate(s["noktalar"]))
        c.yol(d, kenar=renk(m, 3) if len(seriler) > 1 else KENAR, kalinlik=2.3)
        if s.get("ad") and not lej:
            t, v = s["noktalar"][-1]
            c.metin(X(t) + 6, Y(v) + 4, s["ad"], 12.5, True, hiza="sol")
    if lej:
        ly = ust
        for s in seriler:
            c.cizgi(x0 + gen + 14, ly + 7, x0 + gen + 34, ly + 7, renk(s["malzeme"], 3), 2.3)
            c.metin(x0 + gen + 38, ly + 11.5, s["ad"], 12.5, False, hiza="sol")
            ly += 18
    _ok(c, x0, taban, x0, y0 - 10)
    _ok(c, x0, taban, x0 + gen + 16, taban)
    if 0 not in x_isaretler:
        c.metin(x0, taban + 17, "0", 12.5, False)
    return c
