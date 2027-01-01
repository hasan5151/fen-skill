"""Soru 18: kapağı kapalı su şişesi önce tabanı, sonra kapağı masaya değecek biçimde."""
from shlib.cizim import *


def _sise(c, x, taban, ters):
    """Şişe: gövde 46×110, omuz, boyun ve kapak. ters=True → kapak aşağıda (masada)."""
    g, h = 46, 104
    boyun_g, boyun_h, kapak_h = 18, 16, 10
    su = SIVI["su"]
    cx = x + g / 2
    if not ters:
        govde_alt, govde_ust = taban, taban - h
        omuz = govde_ust - 16
        c.yol(f"M{cx - g / 2 + 2} {govde_alt - 2} L{cx - g / 2 + 2} {govde_alt - 62} L{cx + g / 2 - 2} {govde_alt - 62} "
              f"L{cx + g / 2 - 2} {govde_alt - 2} Z", dolgu=c.gecis("su", [su[0], su[1]]))
        c.yol(f"M{cx - g / 2} {govde_alt} L{cx - g / 2} {govde_ust} Q{cx - g / 2} {omuz} {cx - boyun_g / 2} {omuz} "
              f"L{cx - boyun_g / 2} {omuz - boyun_h} L{cx + boyun_g / 2} {omuz - boyun_h} L{cx + boyun_g / 2} {omuz} "
              f"Q{cx + g / 2} {omuz} {cx + g / 2} {govde_ust} L{cx + g / 2} {govde_alt} Z", kenar="#5A9FBD", kalinlik=2,
              dolgu="none")
        c.kutu(cx - boyun_g / 2 - 2, omuz - boyun_h - kapak_h, boyun_g + 4, kapak_h, "mavi", r=2)
    else:
        kapak_alt = taban
        boyun_alt = kapak_alt - kapak_h
        omuz = boyun_alt - boyun_h
        govde_alt = omuz - 16
        govde_ust = govde_alt - h
        c.kutu(cx - boyun_g / 2 - 2, boyun_alt, boyun_g + 4, kapak_h, "mavi", r=2)
        c.yol(f"M{cx - boyun_g / 2 + 2} {boyun_alt - 1} L{cx - boyun_g / 2 + 2} {omuz} Q{cx - g / 2 + 2} {omuz} "
              f"{cx - g / 2 + 2} {govde_alt} L{cx - g / 2 + 2} {govde_alt - 28} L{cx + g / 2 - 2} {govde_alt - 28} "
              f"L{cx + g / 2 - 2} {govde_alt} Q{cx + g / 2 - 2} {omuz} {cx + boyun_g / 2 - 2} {omuz} "
              f"L{cx + boyun_g / 2 - 2} {boyun_alt - 1} Z", dolgu=c.gecis("su", [su[0], su[1]]))
        c.yol(f"M{cx - g / 2} {govde_ust} L{cx - g / 2} {govde_alt} Q{cx - g / 2} {omuz} {cx - boyun_g / 2} {omuz} "
              f"L{cx - boyun_g / 2} {boyun_alt} L{cx + boyun_g / 2} {boyun_alt} L{cx + boyun_g / 2} {omuz} "
              f"Q{cx + g / 2} {omuz} {cx + g / 2} {govde_alt} L{cx + g / 2} {govde_ust} Z", kenar="#5A9FBD", kalinlik=2,
              dolgu="none")
    return cx


def ciz():
    c = Cizim(250, 216, "sise")
    taban = 160
    c.ekle(f'<rect x="10" y="{taban}" width="230" height="10" fill="{c.gecis("kahve")}" stroke="{renk("kahve", 3)}" stroke-width="1.3"/>')
    cx1 = _sise(c, 44, taban, False)
    cx2 = _sise(c, 160, taban, True)
    c.metin(cx1, taban + 30, "1. durum", 13, True)
    c.metin(cx2, taban + 30, "2. durum", 13, True)
    c.metin(240, taban + 46, "Masa (yatay)", 12, False, GRI, hiza="sag")
    return c
