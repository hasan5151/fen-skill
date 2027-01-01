"""Soru 12: su dolu bardağın ağzına karton konup ters çevrilmesi."""
from shlib.cizim import *


def _bardak(c, x, y_ust, ters):
    """Hafif konik bardak; ters=True ise ağzı aşağıda. x sol kenar, y_ust bardağın üst sınırı."""
    w_ag, w_dip, h = 70, 54, 96
    if not ters:
        ag_y, dip_y = y_ust, y_ust + h
    else:
        ag_y, dip_y = y_ust + h, y_ust
    cx = x + w_ag / 2
    su = SIVI["su"]
    c.yol(f"M{cx - w_ag / 2 + 2} {ag_y + (2 if not ters else -2)} L{cx - w_dip / 2 + 2} {dip_y + (-2 if not ters else 2)} "
          f"L{cx + w_dip / 2 - 2} {dip_y + (-2 if not ters else 2)} L{cx + w_ag / 2 - 2} {ag_y + (2 if not ters else -2)} Z",
          dolgu=c.gecis("su", [su[0], su[1]]))
    c.yol(f"M{cx - w_ag / 2} {ag_y} L{cx - w_dip / 2} {dip_y} L{cx + w_dip / 2} {dip_y} L{cx + w_ag / 2} {ag_y}",
          kenar=KENAR_RENK, kalinlik=2)
    ky = ag_y - 5 if not ters else ag_y
    c.ekle(f'<rect x="{cx - w_ag / 2 - 8}" y="{ky}" width="{w_ag + 16}" height="5" fill="{renk("kahve", 1)}" '
           f'stroke="{renk("kahve", 3)}" stroke-width="1.1"/>')
    return cx, ag_y, dip_y


KENAR_RENK = "#2B3A42"


def ciz():
    c = Cizim(270, 175, "bardak")
    cx1, ag1, _ = _bardak(c, 22, 34, False)
    c.metin(cx1, 22, "Karton", 12, False, GRI)
    c.metin(cx1, 162, "Şekil I", 13, True)
    ok(c, 112, 86, 150, 86, GRI, 1.6)
    cx2, ag2, _ = _bardak(c, 170, 26, True)
    c.metin(cx2 + 50, ag2 + 4, "Karton", 12, False, GRI, hiza="sol")
    c.metin(cx2, 162, "Şekil II", 13, True)
    c.metin(cx2, 76, "Su", 12, False, SIVI["su"][2])
    c.metin(cx1, 92, "Su", 12, False, SIVI["su"][2])
    return c
