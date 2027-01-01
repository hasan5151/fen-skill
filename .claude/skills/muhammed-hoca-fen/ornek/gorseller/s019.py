"""Soru 19: aynı yükseklikte delikleri olan özdeş kaplardan fışkıran su ve tuzlu su."""
from shlib.cizim import *


def _kap(c, x, taban, sivi, ad, delik_h, yon, menzil, etiket):
    g, h, s = 58, 120, 104
    ust, alt, ken = SIVI[sivi]
    c.ekle(f'<rect x="{x + 1.5}" y="{taban - s}" width="{g - 3}" height="{s - 1.5}" fill="{c.gecis(sivi, [ust, alt])}"/>')
    c.cizgi(x + 1.5, taban - s, x + g - 1.5, taban - s, ken, 1.3)
    c.yol(f"M{x} {taban - h} L{x} {taban} L{x + g} {taban} L{x + g} {taban - h}", kenar="#2B3A42", kalinlik=2.4)
    c.metin(x + g / 2, taban - s / 2 + 18, ad, 12, False, ken)
    dx = x if yon < 0 else x + g
    dy = taban - delik_h
    hedef = dx + yon * menzil
    c.yol(f"M{dx} {dy} Q{dx + yon * menzil * 0.55} {dy - 4} {hedef} {taban}", kenar=ken, kalinlik=3.2)
    c.daire(dx, dy, 2.6, "#2B3A42")
    c.metin(x + g / 2, taban + 22, etiket, 13, True)


def ciz():
    c = Cizim(290, 196, "fiskirma")
    taban = 150
    _kap(c, 82, taban, "su", "Su", 40, -1, 62, "K")
    _kap(c, 152, taban, "tuzlu_su", "Tuzlu su", 40, 1, 80, "L")
    yer_cizgisi(c, 4, 286, taban, "")
    c.metin(286, taban + 42, "Yer (yatay)", 12, False, GRI, hiza="sag")
    return c
