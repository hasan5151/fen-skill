"""Konu sırası denetimi (fen): bir fasikülün soruları yalnız o üniteyi ve ondan ÖNCE işlenen üniteleri kullanır.

8. sınıf Fen Bilimleri ünite sırası (MEB 2018 programı; 2026-2027'de 8. sınıfta geçerli):
1. Mevsimler ve İklim → 2. DNA ve Genetik Kod → 3. Basınç → 4. Madde ve Endüstri →
5. Basit Makineler → 6. Enerji Dönüşümleri ve Çevre Bilimi → 7. Elektrik Yükleri ve Elektrik Enerjisi
5–7. sınıf konuları (hücre, mitoz/mayoz, kuvvet ve enerji, ışık, saf madde ve karışım, elektrik devreleri,
maddenin hâlleri, ısı ve sıcaklık …) her zaman kullanılabilir.

Denetim, proje konusundan SONRA gelen ünitelere özgü ifadeleri (işaretleri) soru metinlerinde arar.
Gerçekten gerekiyorsa sorunun `konu_sirasi_onay` alanına gerekçe yazılır; proje.json `izinli_uniteler` belirli
sonraki ünitelere izin verir, `son_unite` fasikülün kapsadığı en son üniteyi elle belirler.
Not: Mevsimler ve İklim'deki "yüksek/alçak basınç" (rüzgâr) Basınç ünitesinin işareti sayılmaz; işaretler
katı/sıvı/gaz basıncı ve açık hava basıncıdır.
"""
from __future__ import annotations

import json
import re

# (ünite adı, proje konusunda aranan adlar, o üniteye özgü metin işaretleri — küçük harf, Türkçe)
UNITELER = [
    ("Mevsimler ve İklim", ["mevsim", "iklim"], []),
    ("DNA ve Genetik Kod", ["dna", "genetik", "kalıtım"], [r"\bdna\b", r"nükleotit", r"kromozom", r"mutasyon",
                                                         r"modifikasyon", r"adaptasyon", r"biyoteknoloji", r"fenotip",
                                                         r"genotip", r"çaprazla", r"çekinik", r"kalıtım"]),
    ("Basınç", ["basınç"], [r"katı basıncı", r"sıvı basıncı", r"gaz basıncı", r"gazların basıncı",
                             r"açık hava basıncı", r"\bpascal"]),
    ("Madde ve Endüstri", ["madde ve endüstri", "periyodik", "asit"], [r"periyodik", r"ametal", r"yarı metal",
                                                                      r"\basit", r"\bbaz\b", r"bazik", r"turnusol",
                                                                      r"\bph\b", r"kimyasal tepkime", r"öz ısı",
                                                                      r"erime ısısı", r"buharlaşma ısısı"]),
    ("Basit Makineler", ["basit makine"], [r"kaldıraç", r"palanga", r"eğik düzlem", r"çıkrık", r"sabit makara",
                                           r"hareketli makara", r"basit makine"]),
    ("Enerji Dönüşümleri ve Çevre Bilimi", ["enerji dönüşüm", "çevre bilimi"], [r"fotosentez", r"oksijenli solunum",
                                                                               r"oksijensiz solunum", r"besin zinciri",
                                                                               r"karbon döngü", r"azot döngü",
                                                                               r"sürdürülebilir", r"geri dönüşüm"]),
    ("Elektrik Yükleri ve Elektrik Enerjisi", ["elektrik"], [r"elektroskop", r"topraklama", r"yüklenme",
                                                             r"elektriklenme", r"paratoner", r"santral"]),
]

ALANLAR = ("bilgi", "baglam", "baglam_sonra", "kok", "siklar", "veri_kartlari", "cozum", "hatalar", "gorsel",
           "maddeler", "puanlama")
# ≤ ve ≥, LGS bilgi satırlarında tanım koşulu olarak geçer ("b ≥ 0 olmak üzere"); orada sayılmaz.
BILGIDE_SERBEST = set()


def _kucuk(s: str) -> str:
    return s.replace("İ", "i").replace("I", "ı").lower()


def konu_indeksi(konu: str) -> int | None:
    """Proje konusunun ünite sırasındaki yeri (birden çok ünite geçiyorsa en sonuncusu)."""
    k = _kucuk(konu or "")
    bulunan = [i for i, (_, adlar, _) in enumerate(UNITELER) if any(a in k for a in adlar)]
    return max(bulunan) if bulunan else None


def kapsam_indeksi(proje) -> int | None:
    """Fasikülün son ünitesi: proje.json `son_unite` > proje konusu ve bölüm konuları (yazılıda) içinde en sonraki."""
    if proje.get("son_unite"):
        return konu_indeksi(proje["son_unite"])
    adaylar = [konu_indeksi(proje.get("konu", ""))]
    adaylar += [konu_indeksi(b.get("konu", "")) for b in proje.get("bolumler", []) if isinstance(b, dict)]
    adaylar = [a for a in adaylar if a is not None]
    return max(adaylar) if adaylar else None


def denetle(proje, sorular, r) -> None:
    i = kapsam_indeksi(proje)
    if i is None:
        r.uyari("Konu sırası denetlenemedi: proje konusu ünite listesinde yok; proje.json'a \"son_unite\" yaz "
                "(ör. \"Basınç\").")
        return
    izinli = {_kucuk(u) for u in (proje.get("izinli_uniteler") or [])}
    sonrakiler = [(ad, isaret) for ad, _, isaret in UNITELER[i + 1:] if isaret and _kucuk(ad) not in izinli]
    for s in sorular:
        if s.get("konu_sirasi_onay"):
            continue
        metin = _kucuk(" ".join(json.dumps(s.get(a), ensure_ascii=False) for a in ALANLAR if s.get(a) is not None))
        bilgisiz = _kucuk(" ".join(json.dumps(s.get(a), ensure_ascii=False) for a in ALANLAR
                                   if a != "bilgi" and s.get(a) is not None))
        for ad, isaretler in sonrakiler:
            bul = [p for p in isaretler if re.search(p, bilgisiz if p in BILGIDE_SERBEST else metin)]
            if bul:
                isaret = bul[0].replace(chr(92) + "b", "").replace("(?!k)", "").replace(chr(92) * 2, chr(92))
                r.hata(f"Soru {s.get('no')}: '{ad}' ünitesine ait görünüyor ({isaret}); bu ünite "
                       f"'{UNITELER[i][0]}' konusundan sonra işlenir. Soru yalnız bu konuyu ve önceki konuları "
                       f"kullanmalı (references/lgs-uslup.md §5). Gerçekten gerekiyorsa 'konu_sirasi_onay' alanına gerekçe yaz.")
