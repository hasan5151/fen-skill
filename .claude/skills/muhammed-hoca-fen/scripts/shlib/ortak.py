"""Proje okuma, değer çözümleme ve ortak yardımcılar."""
from __future__ import annotations

import glob
import json
import os
import re
import sys

SKILL_KOK = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
MOTOR_KAYNAK = os.path.join(SKILL_KOK, "motor")
MARKA_YOLU = os.path.join(SKILL_KOK, "marka.json")
HARFLER = ("A", "B", "C", "D")


def yaz(*a):
    print(*a, flush=True)


def json_oku(yol):
    with open(yol, encoding="utf-8") as f:
        return json.load(f)


def json_yaz(yol, veri):
    os.makedirs(os.path.dirname(os.path.abspath(yol)), exist_ok=True)
    with open(yol, "w", encoding="utf-8") as f:
        json.dump(veri, f, ensure_ascii=False, indent=1)


def marka():
    return json_oku(MARKA_YOLU)


def proje_oku(kok):
    yol = os.path.join(kok, "proje.json")
    if not os.path.exists(yol):
        sys.exit(f"proje.json bulunamadı: {yol}")
    return json_oku(yol)


def sorulari_oku(kok):
    """sorular/*.json dosyalarındaki tüm soruları no sırasıyla döndürür."""
    sorular = []
    for yol in sorted(glob.glob(os.path.join(kok, "sorular", "*.json"))):
        icerik = json_oku(yol)
        if isinstance(icerik, dict):
            icerik = icerik.get("sorular", [icerik])
        for s in icerik:
            s["_dosya"] = os.path.basename(yol)
            sorular.append(s)
    sorular.sort(key=lambda s: s.get("no", 0))
    return sorular


def liste(x):
    if x is None:
        return []
    return x if isinstance(x, list) else [x]


# ------------------------------------------------------------------ şık metninden değer
_BIRIM = re.compile(
    r"\s*(N/m²|N/cm²|g/cm³|kg/m³|J/g °C|J/g°C|cal/g °C|cal/g°C|kWh|cm²|cm³|m²|m³|dm²|dm³|mm|cm|dm|km|mL|Pa|°C|cal|"
    r"kJ|J|N|V|W|m|sn|saniye|dk|dakika|saat|kg|g|lt|L|TL|kuruş|derece|°|tane|adet|kare|kişi|metre|santimetre|desimetre)\.?$"
)

# Öncüllü soruların şıkları: "Yalnız II", "I ve III", "I, II ve III", "II ve IV" … → "öncül:I,III"
_ROMA = ("I", "II", "III", "IV", "V")
_ONCUL = re.compile(r"^\s*(?:Yalnız|Sadece)?\s*((?:IV|V|I{1,3})(?:\s*(?:,|ve)\s*(?:IV|V|I{1,3}))*)\.?\s*$")


def oncul_metni(s: str) -> str | None:
    """Öncül şıkkını kanonik metne çevirir; öncül değilse None."""
    if not isinstance(s, str):
        return None
    t = s.replace("**", "").replace("__", "").strip()
    m = _ONCUL.match(t)
    if not m:
        return None
    parca = [x for x in re.split(r"\s*(?:,|ve)\s*", m.group(1)) if x]
    if not parca or any(x not in _ROMA for x in parca) or len(set(parca)) != len(parca):
        return None
    return "öncül:" + ",".join(sorted(parca, key=_ROMA.index))


def metinden_ifade(s: str) -> str | None:
    """'4√7' -> '4*sqrt(7)', '√{a+b}' -> 'sqrt(a+b)', '0,45' -> '0.45', '\\frac{5}{16}' -> '(5)/(16)'.
    Sayısal olmayan metinlerde None döner."""
    t = s.strip()
    t = _BIRIM.sub("", t)
    t = t.replace("**", "").replace("__", "")
    # \frac{a}{b}
    while "\\frac{" in t:
        m = re.search(r"\\frac\{([^{}]*)\}\{([^{}]*)\}", t)
        if not m:
            return None
        t = t[: m.start()] + f"(({m.group(1)})/({m.group(2)}))" + t[m.end():]
    t = t.replace("\\sqrt{", "√{")
    t = re.sub(r"√\{([^{}]*)\}", r"sqrt(\1)", t)
    t = re.sub(r"√([0-9a-zA-Z,]+)", r"sqrt(\1)", t)
    t = t.replace("·", "*").replace("×", "*").replace("−", "-").replace("÷", "/")
    t = t.replace("²", "**2").replace("³", "**3")
    t = re.sub(r"(\d),(\d)", r"\1.\2", t)
    t = re.sub(r"(\d)\s*(sqrt|\()", r"\1*\2", t)
    t = re.sub(r"\)\s*(sqrt|\(|\d)", r")*\1", t)
    if re.search(r"[^0-9.+\-*/() sqrtpi]", t.replace("sqrt", "").replace("pi", "")):
        return None
    if not re.search(r"\d", t):
        return None
    return t


def deger(s):
    """Şık değeri: sympy ifadesi ya da (sayısal değilse) kırpılmış metin."""
    import sympy
    if not isinstance(s, str):
        return sympy.nsimplify(s, rational=True) if isinstance(s, float) else sympy.sympify(s)
    o = oncul_metni(s)
    if o:
        return o
    if "|" in s:  # tablolu şık: "Değişir | Azalır" → hücreler metin olarak karşılaştırılır
        return " | ".join(x.strip() for x in s.split("|"))
    ifade = metinden_ifade(s)
    if ifade is None:
        return s.strip()
    try:
        return sympy.sympify(ifade, rational=True)
    except Exception:
        return s.strip()


def esit(a, b) -> bool:
    import sympy
    if isinstance(a, str) or isinstance(b, str):
        return str(a).strip().casefold() == str(b).strip().casefold()
    try:
        return bool(sympy.simplify(sympy.sympify(a) - sympy.sympify(b)) == 0)
    except Exception:
        return False
