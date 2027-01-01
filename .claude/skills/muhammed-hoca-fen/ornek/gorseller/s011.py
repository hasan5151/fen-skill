"""Soru 11: dört düzenek (şekilli şıklar, 2×2). Basınçölçerlerin sıvı yüzeyine uzaklığı görsel olarak verilir."""
from shlib.cizim import *


def _panel(ad, kaplar):
    p = sivi_kaplari(kaplar, bosluk=20, yer=True)
    c = Cizim(p.gen, p.yuk + 26, "panel")
    c.yerlestir(p, 0, 0)
    c.metin(p.gen / 2, p.yuk + 18, ad, 13.5, True)
    return c


def ciz():
    def kap(bicim, h_olcer, deger, sivi="su", ad="Su", taraf="sol"):
        return {"bicim": bicim, "gen": 74, "yuk": 112, "sivi": 92, "sivi_malzeme": sivi, "sivi_ad": ad,
                "olcerler": [{"h": h_olcer, "taraf": taraf, "deger": deger}]}
    p1 = _panel("1. düzenek", [kap("dik", 62, "3 Pa"), kap("dik", 32, "6 Pa", taraf="sag")])
    p2 = _panel("2. düzenek", [kap("dik", 32, "6 Pa"), kap("dik", 32, "5 Pa", "zeytinyagi", "Zeytinyağı", "sag")])
    p3 = _panel("3. düzenek", [kap("genis_taban", 32, "6 Pa"), kap("dar_taban", 32, "6 Pa", taraf="sag")])
    p4 = _panel("4. düzenek", [kap("genis_taban", 52, "4 Pa"), kap("dar_taban", 32, "6 Pa", taraf="sag")])
    ust = yan_yana([p1, p2], bosluk=18)
    alt = yan_yana([p3, p4], bosluk=18)
    c = Cizim(max(ust.gen, alt.gen), ust.yuk + alt.yuk + 22, "dortlu")
    c.yerlestir(ust, 0, 0)
    c.cizgi(10, ust.yuk + 10, c.gen - 10, ust.yuk + 10, "#D5DBD3", 1.2, kesik=True)
    c.yerlestir(alt, 0, ust.yuk + 22)
    return c
