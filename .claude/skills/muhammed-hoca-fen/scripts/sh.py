#!/usr/bin/env python3
"""Muhammed Hoca Sıfır Hata — 8. sınıf Fen Bilimleri fasikül ve karusel üretim aracı.

Komutlar (proje klasörü = bir fasikülün klasörü):
  python sh.py kur                         Motoru (Remotion) kurar / günceller
  python sh.py yeni <proje> [--format yazili]   Boş proje iskeleti (fasikül ya da açık uçlu yazılı provası)
  python sh.py dogrula <proje>             Soruları doğrular (kontrol kodlarını çalıştırır)
  python sh.py derle <proje>               Görselleri çizer, sayfaları planlar, veri.json yazar
  python sh.py bas <proje> [--hedef hepsi|karusel|fasikul|gorseller] [--sayfalar 3,4] [--onizleme]
  python sh.py hepsi <proje> [--onizleme]  dogrula + derle + bas
  python sh.py temizle <proje>             Ara dosyaları siler (build/, sayfa PDF'leri, önizlemeler)

Çıkmış LGS fen bilimleri soruları arşivi:
  python sh.py arsiv durum                 Arşiv durumu + Haziran kuralı (yeni sınav aranmalı mı?)
  python sh.py arsiv tarih <yıl> <YYYY-AA-GG>   Açıklanan sınav tarihini kaydeder
  python sh.py arsiv indir [--yil 2025]    Eksik kitapçıkları indirir
  python sh.py arsiv ozet                  Konu × yıl soru sayısı tablosu
  python sh.py arsiv ara --konu "Basınç" [--yil 2025] [--kelime deney] [--sadece-ana]
  python sh.py arsiv goster <yıl> <no>     Sorunun kitapçık sayfasını PNG yapar (okumak için)
  python sh.py arsiv ekle <yıl> <bağlantı> [--pdf dosya]   Yeni yılın kitapçığını ekler
  python sh.py arsiv dogrula               Dizin kayıtlarını denetler
  python sh.py arsiv egilim [--konu "Basınç"]   Ünite payları, kök türleri, görsel türleri, örnek sorular
  python sh.py arsiv ornek-ekle <eğitim yılı> <sıra> [--url U | --pdf F] [--tarih YYYY-AA-GG]
  python sh.py arsiv ornek-kontrol         Sonuçsuz örnek soru aramasını kaydeder (7 gün tekrar aranmaz)
  python sh.py arsiv deneme-ekle <sezon> <no> [--url U | --pdf F] [--tarih YYYY-AA-GG]   MEBİ denemesi ekler
  python sh.py arsiv deneme-takvim <sezon> <başlangıç..bitiş>,<...>   Sezonun deneme takvimini kaydeder
  python sh.py arsiv deneme-kontrol        Sonuçsuz deneme aramasını kaydeder (7 gün tekrar aranmaz)

Ortam değişkenleri:
  MUHAMMED_HOCA_MOTOR  Motor klasörü (varsayılan: ~/muhammed-hoca-motor)
  REMOTION_TARAYICI  Kullanılacak Chrome yolu (boşsa Remotion kendi tarayıcısını indirir)
  SIFIR_HATA_ARSIV   Çıkmış soru arşivi klasörü (varsayılan: ~/sifir-hata-arsiv)
"""
from __future__ import annotations

import os
import sys

# Depo içindeyken paketler depodaki .venv'dedir. İlk kullanımda .venv ve eksik paketler burada kendiliğinden kurulur; ayrıca kurulum komutu gerekmez.
# Skill tek başına kopyalandıysa (yanında kur.py yoksa) bu bölümün etkisi yoktur.
_DEPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../.."))
_VENV = os.path.join(_DEPO, ".venv", *(("Scripts", "python.exe") if os.name == "nt" else ("bin", "python")))
_PAKET = {"sympy": "sympy", "fontTools": "fonttools", "pypdf": "pypdf", "pypdfium2": "pypdfium2", "PIL": "pillow", "certifi": "certifi"}


def _hazirla():
    import importlib
    import importlib.util
    import subprocess
    if not os.environ.get("SH_VENV"):
        if not os.path.isfile(_VENV):
            if not os.path.isfile(os.path.join(_DEPO, "kur.py")):
                return
            if sys.version_info < (3, 10):
                sys.exit(f"Python 3.10+ gerekir (bu: {sys.version.split()[0]})")
            print("İlk kullanım: Python ortamı kuruluyor (bir kez)", file=sys.stderr, flush=True)
            if subprocess.call([sys.executable, "-m", "venv", os.path.join(_DEPO, ".venv")], stdout=sys.stderr):
                sys.exit("Python ortamı kurulamadı.")
        sys.exit(subprocess.call([_VENV, os.path.abspath(__file__), *sys.argv[1:]], env={**os.environ, "SH_VENV": "1"}))
    eksik = [p for m, p in _PAKET.items() if importlib.util.find_spec(m) is None]
    if eksik:
        print("Eksik Python paketleri kuruluyor (bir kez): " + ", ".join(eksik), file=sys.stderr, flush=True)
        if subprocess.call([sys.executable, "-m", "pip", "install", "--disable-pip-version-check", "-q", *eksik], stdout=sys.stderr):
            sys.exit("Paketler kurulamadı; internet bağlantısını denetleyip aynı komutu yeniden çalıştır.")
        importlib.invalidate_caches()


if __name__ == "__main__":
    _hazirla()

import argparse
import filecmp
import json
import os
import shutil
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from shlib.ortak import MOTOR_KAYNAK, json_yaz, proje_oku, sorulari_oku, yaz  # noqa: E402

WINDOWS = os.name == "nt"


def motor_klasoru():
    return os.path.abspath(os.path.expanduser(os.environ.get("MUHAMMED_HOCA_MOTOR", "~/muhammed-hoca-motor")))


def _kopyala_agac(kaynak, hedef):
    for kok, dizinler, dosyalar in os.walk(kaynak):
        dizinler[:] = [d for d in dizinler if d not in ("node_modules", "out", ".remotion")]
        rel = os.path.relpath(kok, kaynak)
        os.makedirs(os.path.join(hedef, rel), exist_ok=True)
        for f in dosyalar:
            k, h = os.path.join(kok, f), os.path.join(hedef, rel, f)
            if not os.path.exists(h) or not filecmp.cmp(k, h, shallow=False):
                shutil.copy2(k, h)


def kur(sessiz=False):
    """Motoru skill içinden kopyalar; gerekirse npm install çalıştırır."""
    m = motor_klasoru()
    os.makedirs(m, exist_ok=True)
    eski_paket = None
    pj = os.path.join(m, "package.json")
    if os.path.exists(pj):
        with open(pj, encoding="utf-8") as f:
            eski_paket = f.read()
    _kopyala_agac(MOTOR_KAYNAK, m)
    with open(pj, encoding="utf-8") as f:
        yeni_paket = f.read()
    kardes = os.path.expanduser("~/sifir-hata-motor/node_modules")
    if not os.path.isdir(os.path.join(m, "node_modules")) and os.path.isdir(os.path.join(kardes, "remotion")):
        # Matematik skill'inin motoru kuruluysa paketleri (ve Remotion'un indirdiği Chrome'u) oradan kopyala.
        yaz(f"Paketler {kardes} klasöründen kopyalanıyor…")
        shutil.copytree(kardes, os.path.join(m, "node_modules"), symlinks=True)
    if eski_paket != yeni_paket or not os.path.isdir(os.path.join(m, "node_modules", "remotion")):
        yaz(f"npm install çalışıyor: {m}")
        r = subprocess.run("npm install --no-audit --no-fund", cwd=m, shell=True)
        if r.returncode != 0:
            sys.exit("npm install başarısız. Node.js 18+ kurulu mu? (node -v)")
    eksik = []
    for mod in ("sympy", "fontTools", "pypdf", "pypdfium2", "PIL"):
        try:
            __import__(mod)
        except ImportError:
            eksik.append({"fontTools": "fonttools", "PIL": "pillow"}.get(mod, mod))
    if eksik:
        sys.exit("Eksik Python paketleri: pip install " + " ".join(eksik))
    if not sessiz:
        yaz(f"Motor hazır: {m}")
        from shlib import arsiv
        yaz("\nÇıkmış soru arşivi:")
        arsiv.indir()
    return m


PROJE_SABLONU = {
    "konu": "KONU ADI",
    "sinif": "8. SINIF",
    "sinav": "LGS 2027",
    "aday_yili": 2027,
    "anahtar_kelime": "KELİME",
    "soru_sayisi": 100,
    "dagilim": {"anahtar": 24, "ikiz": 22, "ozgun": 30, "aday": 24},
    "bolumler": [
        {"no": 1, "baslik": "Bölüm başlığı 1"},
        {"no": 2, "baslik": "Bölüm başlığı 2"},
        {"no": 3, "baslik": "Bölüm başlığı 3"},
        {"no": 4, "baslik": "Bölüm başlığı 4"},
        {"no": 5, "baslik": "Bölüm başlığı 5"},
    ],
    "duzen": "fen",
    "karusel_slayt_soru": 1,
    "karusel_sayfalari": None,
    "karusel_sorular": None,
    "hashtagler": None,
}

YAZILI_SABLONU = {
    "format": "yazili",
    "konu": "Yazılı Provası",
    "sinif": "8. SINIF",
    "sinav": "1. DÖNEM 2. YAZILI",
    "aday_yili": 2027,
    "anahtar_kelime": "YAZILI",
    "bolumler": [{"no": i, "baslik": f"Senaryo {i}"} for i in range(1, 7)],
    "yazili": {
        "sinav": "1. DÖNEM 2. YAZILI",
        "egitim_yili": "2026-2027",
        "sure_dk": 40,
        "toplam_puan": 100,
        "yonerge": ["Sınav süresi 40 dakikadır.", "Her sorunun puanı sorunun yanında yazılıdır.",
                    "Çözümünüzü işlem göstererek cevap alanına yazınız."],
        "kaynak": "MEB ÖDSGM konu-soru dağılım tablosu (yıl, tarih, bağlantı)",
        "kazanimlar": [{"kod": "F.8.x.x.x", "ad": "Kazanımın tam adı", "kisa": "Kısa ad", "konu": "Konu",
                        "senaryo": [0, 0, 0, 0, 0, 0]}],
    },
    "karusel_sayfalari": None,
    "hashtagler": None,
}

KAYNAK_SABLONU = """# Kaynak araştırması — {konu}

## LGS üslup notu (references/lgs-uslup.md §1; konunun bütün çıkmış soruları okunduktan sonra yazılır)
- Görsel dili:
- Veri verme ve tanım cümlesi:
- Kurgu (deney, model, günlük hayat, değişken kontrolü):
- Kök kalıpları (öncüllü / kesinlikle / olabilir / olumsuz):
- Şık türleri:

## Kazanımlar (MEB öğretim programı)
| Kod | Kazanım | Bölüm |
|---|---|---|

## Çıkmış sorular (MEB LGS kitapçıkları)
| Yıl | Kitapçık | Soru no | Kazanım | Düşünme yolu (1-2 cümle) | Kaynak bağlantısı | İkiz soru no |
|---|---|---|---|---|---|---|

## MEB örnek soruları, MEBİ denemeleri ve eğilim (aday sorular için)
Eğilim özeti (`sh.py arsiv egilim --konu <konu>`): alt konular, kök türleri (öncüllü / olumsuz), görsel türleri.

| Kaynak (örnek 2025-2026_2 / deneme 2026-2027_D02) | Soru no | Düşünme yolu | Aday soru no |
|---|---|---|---|
"""


def yeni(kok, bicim="fasikul"):
    if os.path.exists(os.path.join(kok, "proje.json")):
        sys.exit("Bu klasörde zaten bir proje var.")
    os.makedirs(os.path.join(kok, "sorular"), exist_ok=True)
    os.makedirs(os.path.join(kok, "gorseller"), exist_ok=True)
    json_yaz(os.path.join(kok, "proje.json"), YAZILI_SABLONU if bicim == "yazili" else PROJE_SABLONU)
    with open(os.path.join(kok, "kaynaklar.md"), "w", encoding="utf-8") as f:
        f.write(KAYNAK_SABLONU.format(konu="KONU"))
    yaz(f"Proje oluşturuldu: {os.path.abspath(kok)}")


def dogrula_cmd(kok, sessiz=False):
    from shlib.dogrula import hepsini_dogrula
    proje = proje_oku(kok)
    sorular = sorulari_oku(kok)
    r = hepsini_dogrula(proje, sorular)
    for h in r.hatalar:
        yaz("HATA   " + h)
    for u in r.uyarilar:
        yaz("uyarı  " + u)
    yaz(f"\n{len(sorular)} soru · {len(r.hatalar)} hata · {len(r.uyarilar)} uyarı")
    return r


def derle_cmd(kok):
    from shlib.derle import derle
    proje = proje_oku(kok)
    sorular = sorulari_oku(kok)
    veri, hatalar = derle(kok, proje, sorular)
    for h in hatalar:
        yaz("HATA   " + h)
    return veri, hatalar


def _pdf_birlestir(kok, proje, cikti, veri):
    from pypdf import PdfWriter
    d = os.path.join(cikti, "_fasikul_sayfalar")
    n = len(veri["fasikul"]["sayfalar"])
    dosyalar = [os.path.join(d, f"{i:03d}.pdf") for i in range(1, n + 1)]
    if not all(os.path.exists(f) for f in dosyalar):
        yaz("Bazı fasikül sayfaları basılmadı; birleşik PDF oluşturulmadı.")
        return None
    w = PdfWriter()
    for f in dosyalar:
        w.append(f)
    # Chrome sayfayı 210,2 × 297,3 mm basıyor; tam A4'e (595,28 × 841,89 pt) ölçekle.
    for sayfa in w.pages:
        sayfa.scale_to(595.2756, 841.8898)
    ad = "".join(ch for ch in f"{proje['konu']} Fasikül" if ch.isalnum() or ch in " ._-")
    hedef = os.path.join(cikti, ad + ".pdf")
    from shlib.ortak import marka
    w.add_metadata({"/Title": f"{proje['konu']} — {proje['sinif']} {proje['sinav']}", "/Author": marka()["marka"]})
    with open(hedef, "wb") as f:
        w.write(f)
    shutil.rmtree(d, ignore_errors=True)
    yaz(f"Fasikül PDF: {hedef}")
    return hedef


def bas(kok, hedef="hepsi", sayfalar=None, onizleme=False):
    m = kur(sessiz=True)
    veri_yolu = os.path.join(kok, "build", "veri.json")
    if not os.path.exists(veri_yolu):
        sys.exit("Önce derle: python sh.py derle <proje>")
    shutil.copy2(veri_yolu, os.path.join(m, "public", "veri.json"))  # Studio önizlemesi için
    cikti = os.path.abspath(os.path.join(kok, "cikti"))
    komut = ["node", "render.mjs", "--veri", os.path.abspath(veri_yolu), "--cikti", cikti, "--hedef", hedef]
    if sayfalar:
        komut += ["--sayfalar", sayfalar]
    if onizleme:
        komut += ["--onizleme"]
    r = subprocess.run(komut, cwd=m, shell=False)
    if r.returncode != 0:
        sys.exit("Basım başarısız (yukarıdaki hataya bak).")
    with open(veri_yolu, encoding="utf-8") as f:
        veri = json.load(f)
    proje = proje_oku(kok)
    if hedef in ("hepsi", "fasikul") and not sayfalar:
        _pdf_birlestir(kok, proje, cikti, veri)
    g = os.path.join(kok, "build", "gonderi_metni.txt")
    if os.path.exists(g):
        shutil.copy2(g, os.path.join(cikti, "gonderi_metni.txt"))
    rp = os.path.join(cikti, "rapor.json")
    if os.path.exists(rp):
        with open(rp, encoding="utf-8") as f:
            rap = json.load(f)
        if rap["uyarilar"]:
            yaz("\nDÜZELTİLECEKLER:")
            for u in rap["uyarilar"]:
                yaz("  - " + u)
        else:
            yaz("\nTaşma/görsel uyarısı yok.")


def temizle(kok):
    for yol in ("build", os.path.join("cikti", "_fasikul_sayfalar"), os.path.join("cikti", "onizleme")):
        shutil.rmtree(os.path.join(kok, yol), ignore_errors=True)
    rp = os.path.join(kok, "cikti", "rapor.json")
    if os.path.exists(rp):
        os.remove(rp)
    yaz("Ara dosyalar silindi.")


def arsiv_main(argv):
    from shlib import arsiv
    ap = argparse.ArgumentParser(prog="sh.py arsiv")
    ap.add_argument("islem", choices=["durum", "tarih", "indir", "ozet", "ara", "goster", "ekle", "dogrula",
                                        "egilim", "ornek-ekle", "ornek-kontrol",
                                        "deneme-ekle", "deneme-kontrol", "deneme-takvim"])
    ap.add_argument("degerler", nargs="*", help="goster: <yıl ya da örnek kimliği> <no> · ekle: <yıl> <bağlantı> · "
                    "tarih: <yıl> <YYYY-AA-GG> · ornek-ekle/deneme-ekle: <eğitim yılı> <sıra> · deneme-takvim: <sezon> <aralıklar>")
    ap.add_argument("--yil", type=int)
    ap.add_argument("--konu")
    ap.add_argument("--kelime")
    ap.add_argument("--sadece-ana", action="store_true", help="Ek konu olarak geçen soruları gösterme")
    ap.add_argument("--pdf", help="ekle / ornek-ekle: elle indirilmiş PDF dosyası")
    ap.add_argument("--url", help="ornek-ekle: herkese açık PDF bağlantısı")
    ap.add_argument("--tarih", help="ornek-ekle: kitapçığın yayın tarihi (YYYY-AA-GG)")
    ap.add_argument("--adet", type=int, default=None, help="ornek-ekle / deneme-ekle: fen sorusu sayısı (10 / 20)")
    ap.add_argument("--ornek", action="store_true", help="ara: MEB örnek sorularını da listele")
    ap.add_argument("--deneme", action="store_true", help="ara: MEBİ deneme sorularını da listele")
    a = ap.parse_args(argv)
    if a.islem == "durum":
        arsiv.durum()
    elif a.islem == "tarih":
        if len(a.degerler) != 2:
            sys.exit("Kullanım: sh.py arsiv tarih <yıl> <YYYY-AA-GG>")
        arsiv.tarih_kaydet(int(a.degerler[0]), a.degerler[1])
    elif a.islem == "indir":
        sys.exit(1 if arsiv.indir(a.yil) else 0)
    elif a.islem == "ozet":
        arsiv.ozet()
    elif a.islem == "ara":
        arsiv.ara(a.konu, a.yil, a.kelime, ek_dahil=not a.sadece_ana, ornek=a.ornek, deneme=a.deneme)
    elif a.islem == "goster":
        if len(a.degerler) != 2:
            sys.exit("Kullanım: sh.py arsiv goster <yıl> <no>")
        arsiv.goster(a.degerler[0], int(a.degerler[1]))
    elif a.islem == "ekle":
        if len(a.degerler) != 2:
            sys.exit("Kullanım: sh.py arsiv ekle <yıl> <bağlantı> [--pdf dosya]")
        arsiv.ekle(int(a.degerler[0]), a.degerler[1], a.pdf)
    elif a.islem == "dogrula":
        sys.exit(1 if arsiv.dogrula() else 0)
    elif a.islem == "egilim":
        arsiv.egilim(a.konu)
    elif a.islem == "ornek-ekle":
        if len(a.degerler) != 2:
            sys.exit("Kullanım: sh.py arsiv ornek-ekle <eğitim yılı> <sıra> [--url U | --pdf F] [--tarih YYYY-AA-GG]")
        arsiv.seri_ekle("ornek", a.degerler[0], int(a.degerler[1]), a.url, a.pdf, a.tarih, a.adet)
    elif a.islem == "ornek-kontrol":
        arsiv.kontrol_kaydet("ornek")
    elif a.islem == "deneme-ekle":
        if len(a.degerler) != 2:
            sys.exit("Kullanım: sh.py arsiv deneme-ekle <sezon> <no> [--url U | --pdf F] [--tarih YYYY-AA-GG]")
        arsiv.seri_ekle("deneme", a.degerler[0], int(a.degerler[1]), a.url, a.pdf, a.tarih, a.adet)
    elif a.islem == "deneme-kontrol":
        arsiv.kontrol_kaydet("deneme")
    elif a.islem == "deneme-takvim":
        if len(a.degerler) != 2:
            sys.exit("Kullanım: sh.py arsiv deneme-takvim <sezon> <başlangıç..bitiş>,<başlangıç..bitiş>,...")
        arsiv.deneme_takvim_kaydet(a.degerler[0], a.degerler[1])


def main():
    for akis in (sys.stdout, sys.stderr):  # Windows konsolunda Türkçe karakterler için
        try:
            akis.reconfigure(encoding="utf-8")
        except Exception:  # noqa: BLE001
            pass
    if len(sys.argv) > 1 and sys.argv[1] == "arsiv":
        arsiv_main(sys.argv[2:])
        return
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("komut", choices=["kur", "yeni", "dogrula", "derle", "bas", "hepsi", "temizle"])
    ap.add_argument("proje", nargs="?")
    ap.add_argument("--hedef", default="hepsi", choices=["hepsi", "karusel", "fasikul", "gorseller"])
    ap.add_argument("--sayfalar", default=None, help="Yalnız bu sayfalar/slaytlar (1 tabanlı): 3,4,9")
    ap.add_argument("--onizleme", action="store_true", help="Fasikül sayfalarının JPEG önizlemesini de üret")
    ap.add_argument("--zorla", action="store_true", help="Doğrulama hatası olsa da derle")
    ap.add_argument("--format", default="fasikul", choices=["fasikul", "yazili"], help="yeni: proje biçimi")
    a = ap.parse_args()
    if a.komut == "kur":
        kur()
        return
    if not a.proje:
        sys.exit("Proje klasörü gerekli.")
    kok = os.path.abspath(a.proje)
    if a.komut == "yeni":
        yeni(kok, a.format)
    elif a.komut == "dogrula":
        r = dogrula_cmd(kok)
        sys.exit(1 if r.hatalar else 0)
    elif a.komut == "derle":
        r = dogrula_cmd(kok)
        if r.hatalar and not a.zorla:
            sys.exit("Doğrulama hataları var; düzelt ya da --zorla kullan.")
        _, h = derle_cmd(kok)
        if h:
            sys.exit(1)
    elif a.komut == "bas":
        bas(kok, a.hedef, a.sayfalar, a.onizleme)
    elif a.komut == "hepsi":
        r = dogrula_cmd(kok)
        if r.hatalar and not a.zorla:
            sys.exit("Doğrulama hataları var; düzelt ya da --zorla kullan.")
        _, h = derle_cmd(kok)
        if h:
            sys.exit(1)
        bas(kok, "hepsi", None, a.onizleme)
    elif a.komut == "temizle":
        temizle(kok)


if __name__ == "__main__":
    main()
