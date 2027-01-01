"""Sıfır Hata çizim stili: tuval, renkler, gölge, metin ölçümü, kök işareti, ölçü çizgisi.

Tüm görseller düz vektör (SVG) üretilir. Kurallar (references/gorsel-rehberi.md):
- Dolgu: açık→koyu doğrusal geçiş (ışık sol üstten).
- Kenar: aynı rengin en koyu tonu, 1.6 px, yuvarlak köşe.
- Gölge: nesnenin altında yumuşak oval (radyal geçiş).
- Metin: Noto Sans; matematik için kök (√) bu modülde çizilir.
"""
from __future__ import annotations

import json
import math
import os
import re
from functools import lru_cache
from xml.sax.saxutils import escape

_BURASI = os.path.dirname(os.path.abspath(__file__))
_FONTLAR = os.path.normpath(os.path.join(_BURASI, "..", "..", "fonts"))
_MARKA = os.path.normpath(os.path.join(_BURASI, "..", "..", "..", "marka.json"))

with open(_MARKA, encoding="utf-8") as _f:
    MARKA = json.load(_f)
R = MARKA["renkler"]

# Nesne malzemeleri: [açık, orta, koyu, kenar]
MALZEME = {
    "mavi":    ["#CFE6F8", "#86BDEA", "#4F8FCB", "#2F6A9E"],
    "yesil":   ["#D3EFC4", "#93CF72", "#62A847", "#3E7F2C"],
    "turuncu": ["#FFE0BF", "#F7A962", "#E07F33", "#B45A19"],
    "mor":     ["#E6DCF7", "#BBA2E6", "#9071CD", "#6A4AA3"],
    "sari":    ["#FFF2C2", "#F9D867", "#E8B629", "#B98A0B"],
    "kirmizi": ["#F9CFC9", "#EC8578", "#D2544A", "#A0352A"],
    "gri":     ["#F1F3F1", "#CDD3CF", "#A0A9A4", "#6E7772"],
    "kahve":   ["#F3DFBE", "#DDAE73", "#B98446", "#8A5A2B"],
    "krem":    ["#FFFDF6", "#F6ECD6", "#E4D4B0", "#BFAE86"],
    "petrol":  ["#D3E8EA", "#69A7AE", "#2F6F78", "#0E3B43"],
    "cam":     ["#EEF8FC", "#CBE8F4", "#97CDE3", "#5A9FBD"],
    "pembe":   ["#FBDDE7", "#F2A3BD", "#DB6E93", "#A94467"],
}
# Veri/etiket kartı pastelleri (sayfa ile aynı): zemin, kenar
PASTEL = R["pastel"]

METIN = R["metin"]
GRI = R["gri"]


# Pastel adlarının malzeme karşılığı (renk('nane', 2) gibi kullanımlar için)
_ESLESME = {"nane": "yesil", "seftali": "turuncu", "lila": "mor"}


def renk(ad: str, ton: int = 1) -> str:
    """renk('mavi', 0..3) -> hex. Hex verilirse aynen döner."""
    if ad.startswith("#"):
        return ad
    return MALZEME[_ESLESME.get(ad, ad)][ton]


def pastel(ad: str):
    """Etiket/veri kartı rengi: (zemin, kenar)."""
    if ad in PASTEL:
        return PASTEL[ad]
    return [renk(ad, 0), renk(ad, 2)]


# ---------------------------------------------------------------- font ölçümü
class _Font:
    def __init__(self, dosya):
        from fontTools.ttLib import TTFont
        f = TTFont(os.path.join(_FONTLAR, dosya))
        self.upm = f["head"].unitsPerEm
        self.cmap = f.getBestCmap()
        self.hmtx = f["hmtx"].metrics

    def gen(self, ch):
        g = self.cmap.get(ord(ch))
        if g is None:
            return None
        return self.hmtx[g][0] / self.upm


@lru_cache(maxsize=None)
def _font(kalin: bool, italik: bool = False):
    if italik:
        return _Font("NotoSans-700i.ttf" if kalin else "NotoSans-400i.ttf")
    return _Font("NotoSans-700.ttf" if kalin else "NotoSans-400.ttf")


@lru_cache(maxsize=None)
def _sembol():
    return _Font("Sembol.ttf")


def metin_genisligi(s: str, boyut: float, kalin: bool = False, italik: bool = False) -> float:
    f = _font(kalin, italik)
    t = 0.0
    for ch in s:
        g = f.gen(ch)
        if g is None:
            g = _sembol().gen(ch) or 0.6
        t += g
    return t * boyut


# ---------------------------------------------------------------- matematik metni
# "7√3 dm", "√0,45 m", "√{a²·b}", "√75'i" -> parçalar
_KOK = re.compile(r"√\{([^{}]*)\}|√([0-9A-Za-z,²³⁴]+)")


def parcala(s: str):
    """Metni [('duz', ...), ('kok', ...)] parçalarına ayırır."""
    out, i = [], 0
    for m in _KOK.finditer(s):
        if m.start() > i:
            out.append(("duz", s[i:m.start()]))
        out.append(("kok", m.group(1) if m.group(1) is not None else m.group(2)))
        i = m.end()
    if i < len(s):
        out.append(("duz", s[i:]))
    return out


def mat_genislik(s: str, boyut: float, kalin=False) -> float:
    t = 0.0
    for tip, p in parcala(s):
        w = metin_genisligi(p, boyut, kalin)
        t += w + (0.70 * boyut if tip == "kok" else 0)
    return t


def kok_yolu(x: float, taban: float, boyut: float, ic_gen: float) -> str:
    """Kök işareti + üst çizgi için path d. x: işaretin sol ucu, taban: yazı tabanı."""
    ust = taban - 0.90 * boyut
    a = (x, taban - 0.34 * boyut)
    b = (x + 0.13 * boyut, taban - 0.40 * boyut)
    c = (x + 0.30 * boyut, taban + 0.08 * boyut)
    d = (x + 0.56 * boyut, ust)
    e = (x + 0.62 * boyut + ic_gen + 0.06 * boyut, ust)
    return "M{:.1f} {:.1f} L{:.1f} {:.1f} L{:.1f} {:.1f} L{:.1f} {:.1f} L{:.1f} {:.1f}".format(*a, *b, *c, *d, *e)


# ---------------------------------------------------------------- tuval
# Aynı sayfaya gömülen SVG'lerde id çakışmasın diye: komut her soru için ONEK'i
# soru numarasına ayarlar (ör. "s017"). Elle çizerken değiştirmen gerekmez.
ONEK = "sh"
_SAYAC = 0


def onek_ayarla(s: str):
    global ONEK, _SAYAC
    ONEK, _SAYAC = s, 0


class Cizim:
    """Bir SVG tuvali. Ögeler string olarak eklenir; id'ler önekle benzersizleşir.

    c = Cizim(520, 260, onek="s17")
    c.ekle(...); svg_metni = c.svg()
    """

    def __init__(self, gen: float, yuk: float, onek: str | None = None):
        global _SAYAC
        self.gen, self.yuk = gen, yuk
        _SAYAC += 1
        kok = re.sub(r"[^A-Za-z0-9_]", "_", ONEK)
        self.onek = f"{kok}_{re.sub(r'[^A-Za-z0-9_]', '_', onek or 'c')}{_SAYAC}"
        self.ogeler: list[str] = []
        self.tanimlar: dict[str, str] = {}
        self._say = 0

    # --- temel
    def ekle(self, s: str):
        self.ogeler.append(s)
        return self

    def yeni_id(self, ad="x"):
        self._say += 1
        return f"{self.onek}_{ad}{self._say}"

    def svg(self) -> str:
        defs = "".join(self.tanimlar.values())
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.gen:.0f} {self.yuk:.0f}" '
            f'width="{self.gen:.0f}" height="{self.yuk:.0f}" font-family="Noto Sans, Sembol, sans-serif">'
            f"<defs>{defs}</defs>{''.join(self.ogeler)}</svg>"
        )

    def kaydet(self, yol: str):
        with open(yol, "w", encoding="utf-8") as f:
            f.write(self.svg())

    def grup(self, icerik: str, x=0, y=0, olcek=1.0):
        self.ekle(f'<g transform="translate({x:.1f},{y:.1f}) scale({olcek})">{icerik}</g>')

    def yerlestir(self, alt: "Cizim", x: float, y: float, olcek: float = 1.0):
        """Başka bir Cizim'i bu tuvale gömer (tanımlarıyla birlikte)."""
        self.tanimlar.update(alt.tanimlar)
        self.grup("".join(alt.ogeler), x, y, olcek)

    # --- dolgular
    def gecis(self, ad: str, ton_dizisi=None, dikey=True) -> str:
        """Malzeme adından doğrusal geçiş; url(#id) döner."""
        tonlar = ton_dizisi or [renk(ad, 0), renk(ad, 1), renk(ad, 2)]
        anahtar = f"lg_{ad}_{dikey}_{'_'.join(tonlar)}"
        gid = f"{self.onek}_" + re.sub(r"[^A-Za-z0-9]", "", anahtar)[:48]
        if gid not in self.tanimlar:
            x2, y2 = ("0", "1") if dikey else ("1", "0")
            n = len(tonlar) - 1
            duraklar = "".join(
                f'<stop offset="{i / n:.2f}" stop-color="{t}"/>' for i, t in enumerate(tonlar)
            )
            self.tanimlar[gid] = (
                f'<linearGradient id="{gid}" x1="0" y1="0" x2="{x2}" y2="{y2}">{duraklar}</linearGradient>'
            )
        return f"url(#{gid})"

    def silindir_gecis(self, ad: str) -> str:
        """Yatay silindir/rulo gövdesi: kenarlar koyu, orta parlak."""
        t = MALZEME[ad] if not ad.startswith("#") else [ad] * 4
        return self.gecis(ad + "_sil", [t[2], t[1], t[0], t[1], t[2]], dikey=False)

    def _golge_tanimi(self) -> str:
        gid = f"{self.onek}_golge"
        if gid not in self.tanimlar:
            self.tanimlar[gid] = (
                f'<radialGradient id="{gid}"><stop offset="0" stop-color="#0E2A30" stop-opacity="0.28"/>'
                f'<stop offset="0.6" stop-color="#0E2A30" stop-opacity="0.10"/>'
                f'<stop offset="1" stop-color="#0E2A30" stop-opacity="0"/></radialGradient>'
            )
        return f"url(#{gid})"

    # --- ilkel şekiller
    def golge(self, cx, cy, rx, ry=None):
        ry = ry if ry is not None else rx * 0.16
        self.ekle(f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="{self._golge_tanimi()}"/>')

    def kutu(self, x, y, w, h, malzeme="mavi", r=6, kenar=None, dolgu=None, kalinlik=1.6, golge=False, opak=1.0):
        """Yuvarlak köşeli, geçişli dikdörtgen."""
        if golge:
            self.golge(x + w / 2, y + h + 2, w * 0.55)
        d = dolgu or (self.gecis(malzeme) if not malzeme.startswith("#") else malzeme)
        k = kenar or (renk(malzeme, 3) if not malzeme.startswith("#") else "#00000033")
        self.ekle(
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{r}" '
            f'fill="{d}" stroke="{k}" stroke-width="{kalinlik}" opacity="{opak}"/>'
        )

    def cizgi(self, x1, y1, x2, y2, renk_=None, kalinlik=1.6, kesik=False, ok=False):
        ek = ' stroke-dasharray="6 5"' if kesik else ""
        self.ekle(
            f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{renk_ or METIN}" '
            f'stroke-width="{kalinlik}" stroke-linecap="round"{ek}/>'
        )

    def yol(self, d, dolgu="none", kenar=None, kalinlik=1.6, opak=1.0):
        self.ekle(
            f'<path d="{d}" fill="{dolgu}" stroke="{kenar or "none"}" stroke-width="{kalinlik}" '
            f'stroke-linejoin="round" stroke-linecap="round" opacity="{opak}"/>'
        )

    def daire(self, cx, cy, r, dolgu="#fff", kenar=None, kalinlik=1.6):
        self.ekle(
            f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="{dolgu}" '
            f'stroke="{kenar or "none"}" stroke-width="{kalinlik}"/>'
        )

    # --- metin (matematik destekli)
    def metin(self, x, y, s, boyut=15, kalin=False, renk_=None, hiza="orta", italik=False):
        """y = yazı tabanı. hiza: sol | orta | sag. √ desteklenir: '7√3 dm', '√{a²b}'."""
        r_ = renk_ or METIN
        w = mat_genislik(s, boyut, kalin)
        if hiza == "orta":
            x0 = x - w / 2
        elif hiza == "sag":
            x0 = x - w
        else:
            x0 = x
        fw = ' font-weight="700"' if kalin else ""
        fs = ' font-style="italic"' if italik else ""
        cx = x0
        for tip, p in parcala(s):
            pw = metin_genisligi(p, boyut, kalin)
            if tip == "kok":
                self.ekle(
                    f'<path d="{kok_yolu(cx, y, boyut, pw)}" fill="none" stroke="{r_}" '
                    f'stroke-width="{max(1.1, boyut * 0.07):.2f}" stroke-linejoin="round" stroke-linecap="round"/>'
                )
                cx += 0.62 * boyut
                self.ekle(
                    f'<text x="{cx:.1f}" y="{y:.1f}" font-size="{boyut}" fill="{r_}"{fw}{fs}>{escape(p)}</text>'
                )
                cx += pw + 0.08 * boyut
            else:
                self.ekle(
                    f'<text x="{cx:.1f}" y="{y:.1f}" font-size="{boyut}" fill="{r_}"{fw}{fs} '
                    f'xml:space="preserve">{escape(p)}</text>'
                )
                cx += pw
        return w

    def etiket(self, x, y, s, boyut=14, malzeme="mavi", kalin=True, ic_bosluk=7, hiza="orta"):
        """Pastel zeminli küçük etiket kutusu (ortası x,y)."""
        w = mat_genislik(s, boyut, kalin) + 2 * ic_bosluk + 4
        h = boyut * 1.55 + (0.2 * boyut if "√" in s else 0)
        x0 = x - w / 2 if hiza == "orta" else (x if hiza == "sol" else x - w)
        zemin, kenar = pastel(malzeme)
        self.ekle(
            f'<rect x="{x0:.1f}" y="{y - h / 2:.1f}" width="{w:.1f}" height="{h:.1f}" rx="6" '
            f'fill="{zemin}" stroke="{kenar}" stroke-width="1.3"/>'
        )
        self.metin(x0 + w / 2, y + boyut * 0.36 + (0.08 * boyut if "√" in s else 0), s, boyut, kalin)
        return w, h

    def iki_satir_etiket(self, x, y, ust, alt, malzeme="mavi", boyut=14, gen=None):
        """Başlık + değer kartı (ör. 'Mavi' / '√44 dm'). Ortası x, üstü y."""
        w = gen or max(mat_genislik(ust, boyut * 0.82), mat_genislik(alt, boyut, True)) + 26
        h = boyut * 3.1
        zemin, kenar = pastel(malzeme)
        self.ekle(
            f'<rect x="{x - w / 2:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="7" '
            f'fill="{zemin}" stroke="{kenar}" stroke-width="1.3"/>'
        )
        self.metin(x, y + boyut * 1.15, ust, boyut * 0.82, False, GRI)
        self.metin(x, y + boyut * 2.55, alt, boyut, True)
        return w, h

    # --- ölçü çizgileri
    def olcu_yatay(self, x1, x2, y, etiket=None, boyut=14, renk_=None, ust=True, uc=6):
        r_ = renk_ or METIN
        self.cizgi(x1, y, x2, y, r_, 1.3)
        self.cizgi(x1, y - uc, x1, y + uc, r_, 1.3)
        self.cizgi(x2, y - uc, x2, y + uc, r_, 1.3)
        if etiket:
            w = mat_genislik(etiket, boyut, True) + 10
            ty = y - 7 if ust else y + boyut + 6
            if not ust:
                pass
            self.ekle(
                f'<rect x="{(x1 + x2) / 2 - w / 2:.1f}" y="{ty - boyut * 1.05:.1f}" width="{w:.1f}" '
                f'height="{boyut * 1.4:.1f}" fill="#ffffff" opacity="0.92" rx="3"/>'
            )
            self.metin((x1 + x2) / 2, ty, etiket, boyut, True, r_)

    def olcu_dikey(self, x, y1, y2, etiket=None, boyut=14, renk_=None, sag=True, uc=6):
        r_ = renk_ or METIN
        self.cizgi(x, y1, x, y2, r_, 1.3)
        self.cizgi(x - uc, y1, x + uc, y1, r_, 1.3)
        self.cizgi(x - uc, y2, x + uc, y2, r_, 1.3)
        if etiket:
            w = mat_genislik(etiket, boyut, True)
            tx = x + 9 if sag else x - 9 - w
            self.ekle(
                f'<rect x="{tx - 3:.1f}" y="{(y1 + y2) / 2 - boyut * 0.85:.1f}" width="{w + 6:.1f}" '
                f'height="{boyut * 1.45:.1f}" fill="#ffffff" opacity="0.92" rx="3"/>'
            )
            self.metin(tx, (y1 + y2) / 2 + boyut * 0.36, etiket, boyut, True, r_, hiza="sol")

    def dik_aci(self, x, y, yon_x=1, yon_y=-1, a=12, renk_=None):
        r_ = renk_ or METIN
        self.yol(f"M{x + yon_x * a} {y} L{x + yon_x * a} {y + yon_y * a} L{x} {y + yon_y * a}", kenar=r_, kalinlik=1.3)


def yan_yana(cizimler, bosluk=24, onek="yy", alt_bosluk=0, hiza="ust"):
    """Cizim'leri yatay dizer. hiza: "ust" (varsayılan; LGS'deki gibi başlıklar aynı satırda),
    "alt" ya da "orta"."""
    gen = sum(c.gen for c in cizimler) + bosluk * (len(cizimler) - 1)
    yuk = max(c.yuk for c in cizimler) + alt_bosluk
    t = Cizim(gen, yuk, onek)
    x = 0
    for c in cizimler:
        if hiza == "ust":
            dy = 0
        elif hiza == "alt":
            dy = yuk - alt_bosluk - c.yuk
        else:
            dy = (yuk - c.yuk) / 2
        t.yerlestir(c, x, dy)
        x += c.gen + bosluk
    return t
