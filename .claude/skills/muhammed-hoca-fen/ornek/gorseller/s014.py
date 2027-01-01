"""Soru 14: hidrolik kaldıraç (Pascal ilkesi)."""
from shlib.cizim import *


def ciz():
    c = Cizim(286, 222, "hidrolik")
    su = SIVI["yag"]
    taban = 196
    # sol dar silindir: x 24..54, sağ geniş silindir: x 150..256; alt boru y 170..196
    sol_x0, sol_x1 = 24, 54
    sag_x0, sag_x1 = 150, 256
    sol_piston_y, sag_piston_y = 96, 118
    d = (f"M{sol_x0} {sol_piston_y} L{sol_x0} {taban} L{sag_x1} {taban} L{sag_x1} {sag_piston_y} "
         f"L{sag_x0} {sag_piston_y} L{sag_x0} 170 L{sol_x1} 170 L{sol_x1} {sol_piston_y} Z")
    c.yol(d, dolgu=c.gecis("yag", [su[0], su[1]]))
    c.yol(f"M{sol_x0} 40 L{sol_x0} {taban} L{sag_x1} {taban} L{sag_x1} 70", kenar="#2B3A42", kalinlik=2.4)
    c.yol(f"M{sol_x1} 40 L{sol_x1} 170 L{sag_x0} 170 L{sag_x0} 70", kenar="#2B3A42", kalinlik=2.4)
    # pistonlar
    c.kutu(sol_x0 + 1, sol_piston_y - 10, sol_x1 - sol_x0 - 2, 10, "gri", r=1)
    c.kutu(sag_x0 + 1, sag_piston_y - 12, sag_x1 - sag_x0 - 2, 12, "gri", r=1)
    ok(c, (sol_x0 + sol_x1) / 2, 46, (sol_x0 + sol_x1) / 2, sol_piston_y - 12, R["mercan"], 2.2)
    c.metin(sol_x0 - 6, 62, "F", 14, True, R["mercan"], hiza="sag")
    # araba (kutu ve tekerlekler)
    ax = sag_x0 + 12
    c.kutu(ax, sag_piston_y - 48, 82, 24, "kirmizi", r=6)
    c.kutu(ax + 16, sag_piston_y - 64, 46, 18, "kirmizi", r=6)
    for tx in (ax + 18, ax + 64):
        c.daire(tx, sag_piston_y - 20, 8, "#3A3F44", "#1F2A30", 1.2)
    c.metin(39, 24, "Küçük piston", 12, False, GRI)
    c.metin(203, 24, "Büyük piston", 12, False, GRI)
    c.metin(100, 188, "Sıvı", 12, False, su[2])
    return c
