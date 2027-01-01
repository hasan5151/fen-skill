"""Soru 9: çatıdaki su deposu ve katlardaki musluklar (sıvı basıncı, derinlik)."""
from shlib.cizim import *


def ciz():
    c = Cizim(270, 300, "bina")
    taban = 272
    kat_yuk = 40
    x0, x1 = 50, 180
    # bina ve katlar
    for k in range(5):
        y = taban - (k + 1) * kat_yuk
        c.kutu(x0, y, x1 - x0, kat_yuk, "krem", r=0, kalinlik=1.3)
        for p in range(3):
            c.ekle(f'<rect x="{x0 + 14 + p * 40}" y="{y + 11}" width="22" height="18" fill="{renk("cam", 1)}" '
                   f'stroke="{renk("cam", 3)}" stroke-width="1"/>')
    # depo
    dx, dy, dw, dh = 82, 26, 70, 40
    c.kutu(dx, dy, dw, dh, "gri", r=4)
    c.ekle(f'<rect x="{dx + 3}" y="{dy + 9}" width="{dw - 6}" height="{dh - 12}" fill="{SIVI["su"][1]}"/>')
    c.cizgi(dx + 3, dy + 9, dx + dw - 3, dy + 9, SIVI["su"][2], 1.3)
    c.metin(dx + dw / 2, dy + 30, "Su", 12, False, SIVI["su"][2])
    c.metin(dx + dw / 2, dy - 8, "Su deposu", 12, True)
    c.ekle(f'<rect x="{dx + 8}" y="{dy + dh}" width="6" height="{taban - 5 * kat_yuk - dy - dh}" fill="{renk("gri", 2)}"/>')
    c.ekle(f'<rect x="{dx + dw - 14}" y="{dy + dh}" width="6" height="{taban - 5 * kat_yuk - dy - dh}" fill="{renk("gri", 2)}"/>')
    # boru
    px = 196
    c.yol(f"M{dx + dw} {dy + dh - 6} L{px} {dy + dh - 6} L{px} {taban - 14}", kenar=renk("mavi", 3), kalinlik=5)
    for kat in (1, 3, 5):
        y = taban - (kat - 1) * kat_yuk - 22
        c.yol(f"M{px} {y} L{px + 16} {y} L{px + 16} {y + 8}", kenar=renk("mavi", 3), kalinlik=4)
        c.ekle(f'<rect x="{px + 9}" y="{y - 6}" width="12" height="5" rx="2" fill="{R["mercan"]}"/>')
        c.metin(px + 26, y + 5, f"{kat}. kat", 12, True, hiza="sol")
    yer_cizgisi(c, 20, 262, taban, "Yer (yatay)")
    return c
