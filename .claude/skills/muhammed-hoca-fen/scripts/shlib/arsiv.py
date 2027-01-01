"""Çıkmış LGS FEN BİLİMLERİ soruları arşivi: indirme, Haziran kuralı, dizinde arama, yeni yıl ekleme.

Skill ile gelen veriler (salt okunur):   <skill>/arsiv/lgs_kaynaklar.json, lgs_dizin.json (fen soruları)
Bilgisayardaki arşiv (yazılabilir):      SIFIR_HATA_ARSIV (varsayılan ~/sifir-hata-arsiv; matematik skill'iyle ortak)
    lgs/<yıl>_sayisal.pdf    indirilen kitapçıklar (sayısal bölüm: matematik + fen; iki skill aynı PDF'leri kullanır)
    fen_ek_kaynaklar.json    sonradan eklenen yıllar (arsiv ekle) — matematik skill'inin ek_*.json dosyalarından ayrı
    fen_ek_dizin.json        sonradan eklenen yılların fen soru dizini
    sayfalar/                arsiv goster çıktıları (PNG; sayfa adıyla, iki skill ortak kullanır)
"""
from __future__ import annotations

import datetime as _dt
import json
import os
import re
import ssl
import sys
import urllib.request

from .ortak import yaz

SKILL_KOK = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
VERI = os.path.join(SKILL_KOK, "arsiv")
ILK_YIL = 2018
SINAV_AYI = 6  # LGS her yıl Haziran'da yapılır; kitapçıklar sınav günü ya da 1–2 gün içinde yayımlanır.
AYLAR = ["", "Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık"]

KONULAR = [
    ("Mevsimler ve İklim", "F.8.1"),
    ("DNA ve Genetik Kod", "F.8.2"),
    ("Basınç", "F.8.3"),
    ("Madde ve Endüstri", "F.8.4"),
    ("Basit Makineler", "F.8.5"),
    ("Enerji Dönüşümleri ve Çevre Bilimi", "F.8.6"),
    ("Elektrik Yükleri ve Elektrik Enerjisi", "F.8.7"),
    ("Program Dışı", "2013"),  # 2018 sınavı 2013 programıyla yapıldı; bugünkü 8. sınıf programında olmayan konular
]
KONU_ADLARI = [k for k, _ in KONULAR]
KONU_KODU = dict(KONULAR)
# Aramada konu adının yerine geçen kelime kökleri (aksansız, küçük harf)
KONU_TAKMA = {
    "Mevsimler ve İklim": ("mevsim", "iklim", "donence", "golge", "hava olay", "hava hareket"),
    "DNA ve Genetik Kod": ("dna", "genetik", "kalitim", "nukleot", "kromozom", "mutasyon", "modifikasyon",
                           "adaptasyon", "biyotekno", "caprazla", "genotip", "fenotip", "klon"),
    "Basınç": ("basinc",),
    "Madde ve Endüstri": ("madde", "periyodik", "element", "kimyasal", "fiziksel degis", "tepkime", "asit", "baz",
                          "isi", "hal degis", "oz isi", "endustri"),
    "Basit Makineler": ("basit makine", "makine", "kaldirac", "makara", "palanga", "egik duzlem", "cikrik", "disli",
                        "vida", "kasnak"),
    "Enerji Dönüşümleri ve Çevre Bilimi": ("enerji donus", "besin", "fotosentez", "solunum", "dongu", "cevre",
                                           "surdurulebilir", "geri donusum", "ekosistem", "kuresel isinma"),
    "Elektrik Yükleri ve Elektrik Enerjisi": ("elektrik", "yuk", "elektroskop", "topraklama", "elektriklen"),
    "Program Dışı": ("program disi", "2013"),
}


# ------------------------------------------------------------------ yardımcılar
def arsiv_klasoru():
    return os.path.abspath(os.path.expanduser(os.environ.get("SIFIR_HATA_ARSIV", "~/sifir-hata-arsiv")))


def _oku(yol, bos):
    if not os.path.exists(yol):
        return bos
    with open(yol, encoding="utf-8") as f:
        return json.load(f)


def _yaz_json(yol, veri):
    os.makedirs(os.path.dirname(yol), exist_ok=True)
    with open(yol, "w", encoding="utf-8") as f:
        json.dump(veri, f, ensure_ascii=False, indent=1)


def _ek_kaynak_yolu():
    return os.path.join(arsiv_klasoru(), "fen_ek_kaynaklar.json")


def _ek_dizin_yolu():
    return os.path.join(arsiv_klasoru(), "fen_ek_dizin.json")


def _kardes_ek(ad):
    """Matematik skill'inin (sifir-hata-fasikul) aynı arşive yazdığı ek dosya (salt okunur; yalnız haber vermek için)."""
    return _oku(os.path.join(arsiv_klasoru(), ad), {})


def kaynaklar():
    """{yıl(int): kayıt} — skill verisi + bilgisayarda eklenenler."""
    k = {int(y): v for y, v in _oku(os.path.join(VERI, "lgs_kaynaklar.json"), {"yillar": {}})["yillar"].items()}
    for y, v in _oku(_ek_kaynak_yolu(), {"yillar": {}})["yillar"].items():
        k[int(y)] = v
    return dict(sorted(k.items()))


def dizin():
    """Tüm soru kayıtları (skill + ek). Ek dizindeki bir yıl, skill'deki aynı yılın yerine geçer."""
    ana = _oku(os.path.join(VERI, "lgs_dizin.json"), {"sorular": []})["sorular"]
    ek = _oku(_ek_dizin_yolu(), {"sorular": []})["sorular"]
    ek_yillar = {s["yil"] for s in ek}
    return [s for s in ana if s["yil"] not in ek_yillar] + ek


def pdf_yolu(yil):
    return os.path.join(arsiv_klasoru(), "lgs", f"{yil}_sayisal.pdf")


def _katla(s):
    """Türkçe duyarlı küçük harf + aksan sadeleştirme (arama için)."""
    s = s.replace("İ", "i").replace("I", "ı").lower()
    return s.translate(str.maketrans("çğıöşüâîû", "cgiosuaiu"))


def planli_sinavlar():
    """{yıl: date} — açıklanmış ama henüz arşivde olmayan sınav tarihleri (skill + bilgisayar)."""
    p = dict(_oku(os.path.join(VERI, "lgs_kaynaklar.json"), {}).get("planli_sinavlar", {}))
    p.update(_oku(_ek_kaynak_yolu(), {}).get("planli_sinavlar", {}))
    return {int(y): _dt.date.fromisoformat(t) for y, t in p.items()}


def _tarih_yaz(t):
    return f"{t.day} {AYLAR[t.month]} {t.year}"


def sinav_durumu(yil, bugun=None):
    """Arşivde olmayan bir yıl için: ('bekle' | 'ara', sınav tarihi ya da None).

    Haziran kuralı: kitapçıklar sınav günü ya da 1–2 gün içinde yayımlanır.
    - Sınav tarihi biliniyorsa: sınav gününden itibaren aranır, öncesinde aranmaz.
    - Bilinmiyorsa: Haziran başından itibaren aranır (önce tarih, sonra kitapçık).
    - Geçmiş yıllar her zaman aranır.
    """
    bugun = bugun or _dt.date.today()
    tarih = planli_sinavlar().get(yil)
    if yil < bugun.year:
        return "ara", tarih
    if tarih:
        return ("ara" if bugun >= tarih else "bekle"), tarih
    return ("ara" if bugun.month >= SINAV_AYI else "bekle"), None


def eksik_yillar(bugun=None):
    """Kitapçığı aranması gereken yıllar (Haziran kuralına göre)."""
    bugun = bugun or _dt.date.today()
    bilinen = set(kaynaklar())
    return [y for y in range(ILK_YIL, bugun.year + 1)
            if y not in bilinen and sinav_durumu(y, bugun)[0] == "ara"]


def tarih_kaydet(yil, tarih):
    t = _dt.date.fromisoformat(tarih)
    if t.year != yil:
        sys.exit("Tarih ile yıl uyuşmuyor.")
    ekk = _oku(_ek_kaynak_yolu(), {"yillar": {}})
    ekk.setdefault("planli_sinavlar", {})[str(yil)] = t.isoformat()
    _yaz_json(_ek_kaynak_yolu(), ekk)
    yaz(f"{yil} LGS tarihi kaydedildi: {_tarih_yaz(t)}. Kitapçık o günden itibaren aranacak.")


# ------------------------------------------------------------------ indirme
def _indir(url, hedef):
    os.makedirs(os.path.dirname(hedef), exist_ok=True)
    istek = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"})
    gecici = hedef + ".part"
    try:   # python.org'un Mac Python'u sistem sertifikalarını bulamayabilir
        import certifi
        guvenli = ssl.create_default_context(cafile=certifi.where())
    except ImportError:
        guvenli = ssl.create_default_context()
    with urllib.request.urlopen(istek, timeout=120, context=guvenli) as y, open(gecici, "wb") as f:
        while True:
            parca = y.read(1 << 16)
            if not parca:
                break
            f.write(parca)
    with open(gecici, "rb") as f:
        bas = f.read(5)
    if bas != b"%PDF-":
        os.remove(gecici)
        raise ValueError("İnen dosya PDF değil (bağlantı bir sayfaya ya da hata sayfasına gidiyor olabilir).")
    os.replace(gecici, hedef)


def indir(yil=None):
    k = kaynaklar()
    yillar = [yil] if yil else list(k)
    hatali = []
    for y in yillar:
        if y not in k:
            yaz(f"{y}: kaynak listesinde yok. Önce `sh.py arsiv ekle {y} <bağlantı>`.")
            hatali.append(y)
            continue
        hedef = pdf_yolu(y)
        if os.path.exists(hedef):
            yaz(f"{y}: zaten var")
            continue
        try:
            _indir(k[y]["url"], hedef)
            yaz(f"{y}: indirildi ({os.path.getsize(hedef) // 1024} KB)")
        except Exception as e:  # noqa: BLE001
            yaz(f"{y}: İNDİRİLEMEDİ — {e}\n      Bağlantı: {k[y]['url']}")
            hatali.append(y)
    if hatali:
        yaz("\nİnmeyen kitapçıklar için kullanıcıdan PDF'i istemek gerekir; dosyayı "
            f"{os.path.join(arsiv_klasoru(), 'lgs')} klasörüne <yıl>_sayisal.pdf adıyla koy.")
    if yil is None:
        hatali += seri_indir("ornek") + seri_indir("deneme")
    return hatali


# ------------------------------------------------------------------ durum (Haziran kuralı)
def durum(bugun=None):
    bugun = bugun or _dt.date.today()
    k = kaynaklar()
    d = dizin()
    inen = [y for y in k if os.path.exists(pdf_yolu(y))]
    yaz(f"Arşiv klasörü : {arsiv_klasoru()}")
    yaz(f"Kitapçıklar   : {len(inen)}/{len(k)} indirildi" + ("" if len(inen) == len(k) else
        f" (eksik: {', '.join(str(y) for y in k if y not in inen)} → `sh.py arsiv indir`)"))
    yillar = sorted({s["yil"] for s in d})
    eksik_dizin = [s for s in d if not s.get("konu") or not s.get("dusunme_yolu")]
    yaz(f"Dizin         : {len(d)} soru, {yillar[0]}–{yillar[-1]}" if yillar else "Dizin         : boş")
    if eksik_dizin:
        yaz(f"                {len(eksik_dizin)} kayıt eksik (konu/düşünme yolu boş) → `sh.py arsiv dogrula`")
    kardes = {int(y): v for y, v in _kardes_ek("ek_kaynaklar.json").get("yillar", {}).items()}
    for y in sorted(set(kardes) - set(k)):
        yaz(f"\nMatematik skill'i {y} kitapçığını arşive eklemiş ama fen dizininde yok. Ekle: "
            f"`sh.py arsiv ekle {y} {kardes[y].get('url', '<bağlantı>')}`" + (" (PDF zaten bilgisayarda)" if os.path.exists(pdf_yolu(y)) else ""))
    ek = eksik_yillar(bugun)
    if ek:
        yaz(f"\nYENİ SINAV KONTROLÜ GEREKLİ ({bugun.isoformat()}): {', '.join(map(str, ek))} LGS kitapçığı arşivde yok.")
        tarihsiz = [y for y in ek if y == bugun.year and not planli_sinavlar().get(y)]
        if tarihsiz:
            yaz(f"  0. {tarihsiz[0]} LGS tarihi kayıtlı değil. Sınav henüz yapılmadıysa tarihini bul, "
                f"`sh.py arsiv tarih {tarihsiz[0]} <YYYY-AA-GG>` ile kaydet ve kitapçığı o güne kadar arama.")
        yaz("  1. Web'de bir kez ara: \"<yıl> LGS soru kitapçıkları ve cevap anahtarları\" (meb.gov.tr duyurusu).")
        yaz("  2. Sayısal bölüm A kitapçığının PDF bağlantısını bul (genelde cdn.eba.gov.tr/yardimcikaynaklar/<yıl>/06/...).")
        yaz("  3. `sh.py arsiv ekle <yıl> <bağlantı>` çalıştır, sonra 20 fen sorusunun dizin kaydını doldur.")
        yaz("  Kitapçık sınav günü ya da 1–2 gün içinde yayımlanır. Henüz yoksa ya da inmezse arşivdeki yıllarla devam et; "
            "bu fasikül için tekrar arama, sonraki fasikülde yeniden bakılır.")
    else:
        sonraki = bugun.year if bugun.year not in kaynaklar() else bugun.year + 1
        _, tarih = sinav_durumu(sonraki, bugun)
        if tarih:
            ne_zaman = (f"{sonraki} LGS'si {_tarih_yaz(tarih)} tarihinde. Kitapçık sınav günü ya da 1–2 gün içinde "
                        f"yayımlanır; {_tarih_yaz(tarih)} öncesinde arama yapma.")
        else:
            ne_zaman = (f"{sonraki} LGS'si Haziran'da yapılır; Haziran'dan önce arama yapma. Tarih açıklanınca "
                        f"`sh.py arsiv tarih {sonraki} <YYYY-AA-GG>` ile kaydedebilirsin.")
        yaz(f"\nYeni sınav kontrolü: GEREKMİYOR. Arşiv {max(kaynaklar())} sınavına kadar tam. {ne_zaman}")
    seri_durum("ornek", bugun)
    seri_durum("deneme", bugun)
    return ek


# ------------------------------------------------------------------ arama
def konu_eslesir(sorgu, ad):
    """Kullanıcının yazdığı konu (ör. 'olasılık', 'kareköklü', '8.1.3') bu üniteye mi işaret ediyor?"""
    if not sorgu or not ad:
        return False
    q = _katla(sorgu).strip()
    if q == KONU_KODU.get(ad) or q in _katla(ad):
        return True
    for t in q.split():
        if len(t) < 3:
            continue
        for a in KONU_TAKMA.get(ad, ()):
            a = a.strip()
            if t.startswith(a) or (len(t) >= 4 and a.startswith(t)):
                return True
    return False


def _eslesir(s, konu, kelime, ek_dahil):
    """(eşleşti mi, rol) — rol 'ana' ya da 'ek'."""
    rol = "ana"
    if konu:
        if konu_eslesir(konu, s.get("konu", "")) or (len(konu) >= 4 and _katla(konu) in _katla(s.get("alt_konu", ""))):
            rol = "ana"
        elif ek_dahil and any(konu_eslesir(konu, x) for x in s.get("ek_konular", [])):
            rol = "ek"
        else:
            return False, None
    if kelime:
        q = _katla(kelime)
        alanlar = " ".join(str(s.get(a, "")) for a in ("alt_konu", "dusunme_yolu", "tuzak", "baglam", "gorsel"))
        if q not in _katla(alanlar):
            return False, None
    return True, rol


def ara(konu=None, yil=None, kelime=None, ek_dahil=True, ornek=False, deneme=False):
    d = dizin()
    sonuc = []
    for s in d:
        if yil and s["yil"] != yil:
            continue
        ok, rol = _eslesir(s, konu, kelime, ek_dahil)
        if ok:
            sonuc.append((rol, s))
    sonuc.sort(key=lambda t: (t[0] != "ana", t[1]["yil"], t[1]["no"]))
    k = kaynaklar()
    for rol, s in sonuc:
        isaret = "" if rol == "ana" else "  [ek konu]"
        yaz(f"{s['yil']}-{s['no']:02d}  s.{s['sayfa']:<2} cevap {s.get('dogru', '?')}  {s.get('konu', '')} › "
            f"{s.get('alt_konu', '')}{isaret}{_bicim(s)}")
        yaz(f"         düşünme yolu: {s.get('dusunme_yolu', '')}")
        if s.get("tuzak"):
            yaz(f"         tuzak       : {s['tuzak']}")
        yaz(f"         bağlam/görsel: {s.get('baglam', '')} · {s.get('gorsel', '') or '—'}")
    yaz(f"\n{len(sonuc)} soru ({sum(1 for r, _ in sonuc if r == 'ana')} ana konu, "
        f"{sum(1 for r, _ in sonuc if r == 'ek')} ek konu).")
    yillar = sorted({s['yil'] for _, s in sonuc})
    if yillar:
        yaz("Kaynak bağlantıları (A kitapçığı):")
        for y in yillar:
            if y in k:
                yaz(f"  {y}: {k[y]['url']}")
    if ornek:
        _seri_ara("ornek", konu, kelime, ek_dahil)
    if deneme:
        _seri_ara("deneme", konu, kelime, ek_dahil)
    return [s for _, s in sonuc]


def _bicim(s):
    b = [x for x, v in (("öncüllü", s.get("oncullu")), ("OLUMSUZ KÖK", s.get("olumsuz"))) if v]
    return f"  [{', '.join(b)}]" if b else ""


def ozet():
    d = dizin()
    yillar = sorted({s["yil"] for s in d})
    yaz("Konu".ljust(38) + "".join(str(y)[2:].rjust(4) for y in yillar) + "  Top.")
    for ad in KONU_ADLARI:
        say = [sum(1 for s in d if s["yil"] == y and s.get("konu") == ad) for y in yillar]
        yaz(ad.ljust(38) + "".join(str(n or "·").rjust(4) for n in say) + f"{sum(say):6d}")


# ------------------------------------------------------------------ sayfa görüntüsü
def goster(yil, no, olcek=2.0):
    if isinstance(yil, str) and not yil.isdigit():
        return seri_goster(yil, no, olcek)
    yil = int(yil)
    s = next((x for x in dizin() if x["yil"] == yil and x["no"] == no), None)
    if s is None:
        sys.exit(f"{yil}-{no} dizinde yok.")
    pdf = pdf_yolu(yil)
    if not os.path.exists(pdf):
        if indir(yil):
            sys.exit(1)
    try:
        import pypdfium2 as pdfium
    except ImportError:
        sys.exit("pip install pypdfium2")
    belge = pdfium.PdfDocument(pdf)
    hedef = os.path.join(arsiv_klasoru(), "sayfalar", f"{yil}_s{s['sayfa']:02d}.png")
    os.makedirs(os.path.dirname(hedef), exist_ok=True)
    if not os.path.exists(hedef):
        belge[s["sayfa"] - 1].render(scale=olcek).to_pil().save(hedef)
    yaz(hedef)
    yaz(f"(Bu sayfada {yil} LGS fen bilimleri {no}. soru var; sayfada iki soru yan yana olabilir. Cevap: {s.get('dogru', '?')})")
    return hedef


# ------------------------------------------------------------------ yeni yıl ekleme
def _metinler(belge):
    return [belge[i].get_textpage().get_text_range() for i in range(len(belge))]


def _anahtar_sayfasi(metinler):
    """Cevap anahtarı sayfası: sondan başa ilk 'CEVAP ANAHTARI' geçen sayfa (son sayfa boş arka kapak olabilir)."""
    for t in reversed(metinler):
        if "CEVAP ANAHTAR" in t.upper():
            return t
    return metinler[-1]


def _cevap_anahtari(son_sayfa, adet=20, sira=2):
    """Anahtar sayfasındaki 1–N dizileri: birincisi matematik, ikincisi FEN BİLİMLERİ (kitapçıkta matematik önce gelir)."""
    diziler, cur = [], {}
    for m in re.finditer(r"(?m)^\s*(\d{1,2})\s*[.)]\s*([A-D])\b", son_sayfa):
        n = int(m.group(1))
        if n == 1:
            if cur:
                diziler.append(cur)
            cur = {1: m.group(2)}
        elif n == len(cur) + 1:
            cur[n] = m.group(2)
    if cur:
        diziler.append(cur)
    diziler = [d for d in diziler if len(d) >= adet]
    if len(diziler) < sira:
        return None
    d = diziler[sira - 1]
    return "".join(d[i] for i in range(1, adet + 1))


_SORU_BASI = r"^\s*{n}\.\s+[A-ZÇĞİÖŞÜ0-9\"“'‘(]"  # soru başı: numara + büyük harf (şekil içindeki '2. zincir' gibi yazılar elenir)


def _fen_sayfalari(metinler, adet=20):
    """Fen sorularının sayfaları: 'MATEMATİK TESTİ BİTTİ' sayfasından sonra, cevap anahtarı sayfasından önce."""
    bas = None
    for i, t in enumerate(metinler):
        u = t.upper()
        if "MATEMAT" in u and ("BİTTİ" in u or "BITTI" in u):
            bas = i + 1
            break
    if bas is None:
        return None, {}
    son = len(metinler) - 1
    for i in range(len(metinler) - 1, bas, -1):
        if "CEVAP ANAHTAR" in metinler[i].upper():
            son = i - 1
    sayfa = {}
    beklenen, i0 = 1, bas
    while beklenen <= adet:
        desen = re.compile(_SORU_BASI.format(n=beklenen))
        bulundu = False
        for i in range(i0, son + 1):
            if any(desen.match(x) for x in _soru_satirlari(metinler[i])):
                sayfa[beklenen] = i + 1
                i0 = i
                bulundu = True
                break
        if not bulundu:
            break
        beklenen += 1
    if not sayfa:
        return None, {}
    return [min(sayfa.values()), max(sayfa.values())], sayfa


def ekle(yil, url, pdf=None):
    hedef = pdf_yolu(yil)
    if pdf:
        os.makedirs(os.path.dirname(hedef), exist_ok=True)
        with open(pdf, "rb") as f:
            veri = f.read()
        if not veri.startswith(b"%PDF-"):
            sys.exit("Verilen dosya PDF değil.")
        with open(hedef, "wb") as f:
            f.write(veri)
    elif not os.path.exists(hedef):
        try:
            _indir(url, hedef)
        except Exception as e:  # noqa: BLE001
            sys.exit(f"İndirilemedi: {e}\nKullanıcıdan PDF'i iste ve `sh.py arsiv ekle {yil} <bağlantı> --pdf <dosya>` çalıştır.")
    try:
        import pypdfium2 as pdfium
    except ImportError:
        sys.exit("pip install pypdfium2")
    belge = pdfium.PdfDocument(hedef)
    metinler = _metinler(belge)
    aralik, sayfalar = _fen_sayfalari(metinler)
    anahtar = _cevap_anahtari(_anahtar_sayfasi(metinler))
    m = re.search(r"(\d{2})\.(\d{2})\.(\d{4})", _anahtar_sayfasi(metinler))
    tarih = f"{m.group(3)}-{m.group(2)}-{m.group(1)}" if m else None
    sorunlar = []
    if not aralik:
        sorunlar.append("fen bölümünün başı ('MATEMATİK TESTİ BİTTİ' sayfası) bulunamadı")
    if len(sayfalar) != 20:
        sorunlar.append(f"fen soru sayfaları eksik bulundu ({len(sayfalar)}/20)")
    if not anahtar:
        sorunlar.append("fen cevap anahtarı (anahtar sayfasındaki ikinci 1–20 dizisi) okunamadı")
    kayit = {"tarih": tarih, "kitapcik": "A", "url": url, "sayfa_sayisi": len(belge),
             "fen_sayfalar": aralik, "cevap_anahtari": anahtar}
    ekk = _oku(_ek_kaynak_yolu(), {"yillar": {}})
    ekk["yillar"][str(yil)] = kayit
    _yaz_json(_ek_kaynak_yolu(), ekk)

    ekd = _oku(_ek_dizin_yolu(), {"sorular": []})
    mevcut = {s["no"]: s for s in ekd["sorular"] if s["yil"] == yil}
    yeni = []
    for n in range(1, 21):
        s = mevcut.get(n) or {"yil": yil, "no": n, "konu": "", "unite": "", "alt_konu": "", "ek_konular": [],
                              "dusunme_yolu": "", "tuzak": "", "baglam": "", "gorsel": "", "olumsuz": False,
                              "oncullu": False}
        s["sayfa"] = sayfalar.get(n, s.get("sayfa", 0))
        s["dogru"] = anahtar[n - 1] if anahtar else s.get("dogru", "")
        yeni.append(s)
    ekd["sorular"] = [s for s in ekd["sorular"] if s["yil"] != yil] + yeni
    _yaz_json(_ek_dizin_yolu(), ekd)

    yaz(f"{yil} eklendi: {hedef}")
    yaz(f"  sınav tarihi {tarih or '?'} · fen sayfaları {aralik or '?'} · fen cevap anahtarı {anahtar or '?'}")
    for s in sorunlar:
        yaz(f"  DİKKAT: {s} — sayfaları `python <skill>/scripts/pdf_sayfa.py {hedef} <sayfa>` ile açıp "
            f"{_ek_dizin_yolu()} içinde elle düzelt.")
    yaz(f"\nŞimdi 20 fen sorusunun her biri için {_ek_dizin_yolu()} dosyasında konu, alt_konu, ek_konular, düşünme yolu, "
        "tuzak, bağlam, görsel, olumsuz ve oncullu alanlarını doldur (sayfaları `sh.py arsiv goster "
        f"{yil} <no>` ile aç). Bitince `sh.py arsiv dogrula`.")


def dogrula():
    hatalar = []
    k = kaynaklar()
    for s in dizin():
        etiket = f"{s['yil']}-{s['no']:02d}"
        if s.get("konu") not in KONU_ADLARI:
            hatalar.append(f"{etiket}: konu geçersiz ya da boş ('{s.get('konu', '')}'). Geçerli konular: {', '.join(KONU_ADLARI)}")
        elif s.get("unite") != KONU_KODU[s["konu"]]:
            hatalar.append(f"{etiket}: unite '{KONU_KODU[s['konu']]}' olmalı.")
        for x in s.get("ek_konular", []):
            if x not in KONU_ADLARI:
                hatalar.append(f"{etiket}: ek konu geçersiz: {x}")
        if len(s.get("dusunme_yolu", "")) < 25:
            hatalar.append(f"{etiket}: düşünme yolu boş ya da çok kısa.")
        if not s.get("alt_konu"):
            hatalar.append(f"{etiket}: alt_konu boş.")
        for a in ("olumsuz", "oncullu"):
            if not isinstance(s.get(a), bool):
                hatalar.append(f"{etiket}: {a} true/false olmalı.")
        if s.get("dogru") not in ("A", "B", "C", "D"):
            hatalar.append(f"{etiket}: dogru A–D olmalı.")
        ka = (k.get(s["yil"]) or {}).get("cevap_anahtari")
        if ka and s.get("dogru") != ka[s["no"] - 1]:
            hatalar.append(f"{etiket}: cevap anahtarıyla uyuşmuyor ({s.get('dogru')} ≠ {ka[s['no'] - 1]}).")
    sayac = {}
    for s in dizin():
        sayac[s["yil"]] = sayac.get(s["yil"], 0) + 1
    for y in k:
        if sayac.get(y) != 20:
            hatalar.append(f"{y}: dizinde {sayac.get(y, 0)}/20 soru var.")
    oh, on = seri_dogrula("ornek")
    dh, dn = seri_dogrula("deneme")
    hatalar += oh + dh
    for h in hatalar:
        yaz("HATA   " + h)
    yaz(f"\nFen dizini: {sum(sayac.values())} çıkmış soru + {on} örnek soru + {dn} deneme sorusu · {len(hatalar)} hata")
    return hatalar


def kaynak_bul(yil, no):
    """Doğrulayıcı için: dizindeki kayıt (yoksa None)."""
    return next((s for s in dizin() if s["yil"] == yil and s["no"] == no), None)


# ================================================================== MEB SERİLERİ: ÖRNEK SORULAR + MEBİ DENEMELERİ
# Kimlikler: örnek  "<eğitim yılı>_<sıra>"     ör. 2025-2026_2
#            deneme "<eğitim yılı>_D<no:02>"   ör. 2026-2027_D02
SEZON_AYLARI = (9, 10, 11, 12, 1, 2, 3, 4, 5, 6)  # sezon Eylül'de başlar, Haziran'da biter
ORNEK_ARALIK_GUN = 28   # son örnek kitapçıktan bu kadar gün sonra yenisi aranır
TEKRAR_GUN = 7          # sonuçsuz bir aramadan sonra bu kadar gün beklenir
YENIDEN_ARAMA_GUN = 28  # PDF'i bekleyen kitapçıklar için resmî kopya bu aralıkla yeniden aranabilir

SERILER = {
    "ornek": {"ad": "MEB örnek soru kitapçığı (ÖDSGM)", "kisa": "örnek", "adet": 10, "klasor": "ornek",
              "komut": "ornek-ekle", "kontrol": "ornek-kontrol"},
    "deneme": {"ad": "MEBİ LGS denemesi (Temel Eğitim Genel Müdürlüğü)", "kisa": "deneme", "adet": 20,  # 20 fen sorusu
               "klasor": "deneme", "komut": "deneme-ekle", "kontrol": "deneme-kontrol"},
}


def _seri_yollari(tur):
    a = arsiv_klasoru()
    return (os.path.join(VERI, f"{tur}_kaynaklar.json"), os.path.join(VERI, f"{tur}_dizin.json"),
            os.path.join(a, f"fen_ek_{tur}_kaynaklar.json"), os.path.join(a, f"fen_ek_{tur}_dizin.json"))


def kimlik(tur, ey, sira):
    return f"{ey}_D{int(sira):02d}" if tur == "deneme" else f"{ey}_{int(sira)}"


def tur_bul(kid):
    return "deneme" if "_D" in kid else "ornek"


def _kid(egitim_yili_, sira):  # geriye dönük uyum (örnek)
    return kimlik("ornek", egitim_yili_, sira)


def egitim_yili(bugun=None):
    """Sezon Eylül–Haziran: Eylül ve sonrası yeni eğitim yılı."""
    bugun = bugun or _dt.date.today()
    y = bugun.year if bugun.month >= 9 else bugun.year - 1
    return f"{y}-{y + 1}"


def seri_kaynaklar(tur):
    """(kitapçıklar {kimlik: kayıt}, bilinen ama PDF'i arşivde olmayan [kayıt]) — skill + bilgisayar."""
    vk, _, ek_k, _ = _seri_yollari(tur)
    ana = _oku(vk, {"kitapciklar": {}, "bilinen": []})
    ek = _oku(ek_k, {"kitapciklar": {}, "bilinen": []})
    kit = dict(ana.get("kitapciklar", {}))
    kit.update(ek.get("kitapciklar", {}))
    bilinen, gorulen = [], set()
    for b in ek.get("bilinen", []) + ana.get("bilinen", []):
        kid = kimlik(tur, b["egitim_yili"], b["sira"])
        if kid not in kit and kid not in gorulen:
            gorulen.add(kid)
            bilinen.append(b)
    return dict(sorted(kit.items())), sorted(bilinen, key=lambda b: (b["egitim_yili"], b["sira"]))


def seri_takvim(tur="deneme"):
    """{sezon: [{no, baslangic, bitis}]} — skill + bilgisayar (bilgisayardaki aynı sezonu geçersiz kılar)."""
    vk, _, ek_k, _ = _seri_yollari(tur)
    t = dict(_oku(vk, {}).get("sezonlar", {}))
    t.update(_oku(ek_k, {}).get("sezonlar", {}))
    return {k: v.get("takvim", []) for k, v in t.items()}


def seri_dizin(tur):
    _, vd, _, ek_d = _seri_yollari(tur)
    ana = _oku(vd, {"sorular": []})["sorular"]
    ek = _oku(ek_d, {"sorular": []})["sorular"]
    ek_kit = {s["kitapcik"] for s in ek}
    return [s for s in ana if s["kitapcik"] not in ek_kit] + ek


def seri_pdf_yolu(tur, kid):
    return os.path.join(arsiv_klasoru(), SERILER[tur]["klasor"], f"{kid}.pdf")


def seri_indir(tur):
    kit, _ = seri_kaynaklar(tur)
    hatali = []
    for kid, k in kit.items():
        hedef = seri_pdf_yolu(tur, kid)
        if os.path.exists(hedef):
            continue
        if not k.get("url"):
            yaz(f"{SERILER[tur]['kisa']} {kid}: PDF arşivde yok. Kullanıcıdan iste: `sh.py arsiv "
                f"{SERILER[tur]['komut']} {k['egitim_yili']} {k['sira']} --pdf <dosya>`")
            continue
        try:
            _indir(k["url"], hedef)
            yaz(f"{SERILER[tur]['kisa']} {kid}: indirildi ({os.path.getsize(hedef) // 1024} KB)")
        except Exception as e:  # noqa: BLE001
            yaz(f"{SERILER[tur]['kisa']} {kid}: İNDİRİLEMEDİ — {e}\n      Bağlantı: {k['url']}")
            hatali.append(kid)
    return hatali


def ornek_indir():  # geriye dönük uyum
    return seri_indir("ornek")


def _son_kontrol(tur):
    t = _oku(_seri_yollari(tur)[2], {}).get("son_kontrol")
    return _dt.date.fromisoformat(t) if t else None


def kontrol_kaydet(tur, bugun=None):
    bugun = bugun or _dt.date.today()
    yol = _seri_yollari(tur)[2]
    ek = _oku(yol, {"kitapciklar": {}, "bilinen": []})
    ek["son_kontrol"] = bugun.isoformat()
    _yaz_json(yol, ek)
    yaz(f"{SERILER[tur]['kisa'].capitalize()} araması kaydedildi ({_tarih_yaz(bugun)}); {TEKRAR_GUN} gün tekrar aranmayacak.")


def ornek_kontrol_kaydet(bugun=None):  # geriye dönük uyum
    kontrol_kaydet("ornek", bugun)


def ornek_kontrol_gerekli(bugun=None):
    """Örnek soru kuralı: (gerekli mi, açıklama).

    - Sezon dışında (Temmuz–Ağustos) aranmaz.
    - Bu eğitim yılının en son kitapçığından 28 gün geçmediyse aranmaz.
    - Sonuçsuz bir aramadan (`arsiv ornek-kontrol`) sonra 7 gün aranmaz.
    """
    bugun = bugun or _dt.date.today()
    if bugun.month not in SEZON_AYLARI:
        return False, "sezon dışı (sezon Eylül–Haziran)"
    ey = egitim_yili(bugun)
    kit, bilinen = seri_kaynaklar("ornek")
    tarihler = [_dt.date.fromisoformat(k["tarih"]) for k in list(kit.values()) + bilinen
                if k.get("egitim_yili") == ey and k.get("tarih")]
    son = max(tarihler) if tarihler else None
    if son and (bugun - son).days < ORNEK_ARALIK_GUN:
        return False, f"{ey} yılının son örnek kitapçığı {_tarih_yaz(son)} tarihli; {ORNEK_ARALIK_GUN} gün dolmadı"
    sk = _son_kontrol("ornek")
    if sk and (bugun - sk).days < TEKRAR_GUN:
        return False, f"son arama {_tarih_yaz(sk)}; {TEKRAR_GUN} gün dolmadı"
    return True, (f"{ey} için son örnek kitapçık {_tarih_yaz(son)} tarihli" if son
                  else f"{ey} için kayıtlı örnek kitapçık yok")


def deneme_kontrol_gerekli(bugun=None):
    """Deneme kuralı: (gerekli mi, açıklama, eksik denemeler [takvim kaydı]).

    - Sezon dışında (Temmuz–Ağustos) aranmaz.
    - Sezonun takvimi kayıtlı değilse önce takvim aranır.
    - Bir denemenin haftası bittikten sonra (bitiş gününün ertesi) kitapçık arşivde ya da 'bilinen'de yoksa aranır.
    - Sonuçsuz bir aramadan (`arsiv deneme-kontrol`) sonra 7 gün aranmaz.
    """
    bugun = bugun or _dt.date.today()
    if bugun.month not in SEZON_AYLARI:
        return False, "sezon dışı (sezon Eylül–Haziran)", []
    ey = egitim_yili(bugun)
    sk = _son_kontrol("deneme")
    yakin = bool(sk and (bugun - sk).days < TEKRAR_GUN)
    takvim = seri_takvim("deneme").get(ey)
    if not takvim:
        if yakin:
            return False, f"{ey} takvimi kayıtlı değil; son arama {_tarih_yaz(sk)}, {TEKRAR_GUN} gün dolmadı", []
        return True, f"{ey} sezonunun MEBİ deneme takvimi kayıtlı değil", []
    kit, bilinen = seri_kaynaklar("deneme")
    var = set(kit) | {kimlik("deneme", b["egitim_yili"], b["sira"]) for b in bilinen}
    eksik = [t for t in takvim if _dt.date.fromisoformat(t["bitis"]) < bugun
             and kimlik("deneme", ey, t["no"]) not in var]
    if not eksik:
        sonraki = next((t for t in takvim if _dt.date.fromisoformat(t["bitis"]) >= bugun), None)
        if sonraki:
            return False, (f"bitmiş denemelerin hepsi kayıtlı; sıradaki {sonraki['no']}. deneme "
                           f"{_tarih_yaz(_dt.date.fromisoformat(sonraki['baslangic']))}–"
                           f"{_tarih_yaz(_dt.date.fromisoformat(sonraki['bitis']))}, bitince aranır"), []
        return False, f"{ey} sezonunun bütün denemeleri kayıtlı", []
    if yakin:
        return False, f"son arama {_tarih_yaz(sk)}; {TEKRAR_GUN} gün dolmadı", eksik
    return True, f"{', '.join(str(t['no']) for t in eksik)}. deneme bitti ve arşivde yok", eksik


def seri_durum(tur, bugun=None):
    bugun = bugun or _dt.date.today()
    S = SERILER[tur]
    kit, bilinen = seri_kaynaklar(tur)
    d = seri_dizin(tur)
    baslik = "Örnek sorular " if tur == "ornek" else "MEBİ denemeleri"
    kardes = _kardes_ek(f"ek_{tur}_kaynaklar.json").get("kitapciklar", {})
    for kid in sorted(set(kardes) - set(kit)):
        kk = kardes[kid]
        yaz(f"\nMatematik skill'i {SERILER[tur]['kisa']} kitapçığı {kid}'i eklemiş ama fen dizininde yok. Ekle: "
            f"`sh.py arsiv {S['komut']} {kk['egitim_yili']} {kk['sira']} "
            + (f"--pdf {seri_pdf_yolu(tur, kid)}" if os.path.exists(seri_pdf_yolu(tur, kid)) else f"--url {kk.get('url')}")
            + (f" --tarih {kk['tarih']}" if kk.get("tarih") else "") + "`")
    yaz(f"\n{baslik}: {len(kit)} kitapçık arşivde, dizinde {len(d)} fen sorusu"
        + (f" ({', '.join(sorted({s['egitim_yili'] for s in d}))})" if d else ""))
    eksik_pdf = [k for k in kit if kit[k].get("url") and not os.path.exists(seri_pdf_yolu(tur, k))]
    if eksik_pdf:
        yaz(f"                PDF'i bilgisayarda olmayan: {', '.join(eksik_pdf)} → `sh.py arsiv indir`")
    if bilinen:
        bugunku = [b for b in bilinen if b.get("kaydedildi") == bugun.isoformat()]
        eski = [b for b in bilinen if b not in bugunku]
        etiket = (lambda b: f"{b['egitim_yili']}/{b['sira']}"
                  + (f" ({_tarih_yaz(_dt.date.fromisoformat(b['tarih']))})" if b.get("tarih") else ""))
        if bugunku:
            yaz("                YENİ KAYDEDİLDİ, PDF YOK: " + ", ".join(map(etiket, bugunku)))
            yaz("                Kullanıcıya şimdi BİR KEZ söyle: MEBİ'ye (mebi.eba.gov.tr; EBA, e-Devlet ya da MEBBİS ile) "
                "girip " + ("Sınavlar > LGS Örnek Sorular" if tur == "ornek" else "Denemeler/Taramalar")
                + "'dan SAYISAL kitapçığı indirsin ve versin; gelince "
                f"`sh.py arsiv {S['komut']} <eğitim yılı> <sıra> --pdf <dosya>`.")
        if eski:
            yaz("                PDF bekleniyor (kullanıcıya daha önce söylendi, tekrar sorma; verirse ekle): "
                + ", ".join(map(etiket, eski)))
            sk = _son_kontrol(tur)
            if not sk or (bugun - sk).days >= YENIDEN_ARAMA_GUN:
                yaz(f"                İsteğe bağlı: bunların resmî kopyası okul/ÖDM sitelerine sonradan eklenmiş olabilir; "
                    f"{YENIDEN_ARAMA_GUN} günde bir kez arayabilirsin (sonra `sh.py arsiv {S['kontrol']}`).")
    if tur == "ornek":
        gerekli, neden = ornek_kontrol_gerekli(bugun)
        if gerekli:
            yaz(f"\nYENİ ÖRNEK SORU KONTROLÜ GEREKLİ: {neden}.")
            yaz("  1. Web'de bir kez ara: \"LGS örnek soru kitapçıkları yayımlandı\" (meb.gov.tr haberleri). Yayın tarihini ve sırasını not et.")
            yaz("  2. Herkese açık RESMÎ PDF ara: cdn.eba.gov.tr, il ÖDM siteleri (…odm.meb.gov.tr), MEB okul siteleri "
                "(…meb.k12.tr; meb_iys_dosyalar altında). Ör. \"<ay> ayı LGS sayısal örnek sorular meb.k12.tr\".")
            yaz("     Bulursan: `sh.py arsiv ornek-ekle <eğitim yılı> <sıra> --url <bağlantı> --tarih <YYYY-AA-GG>`.")
            yaz("     Bulamazsan (yalnız MEBİ'deyse): `sh.py arsiv ornek-ekle <eğitim yılı> <sıra> --tarih <YYYY-AA-GG>` "
                "(PDF'siz kayıt); sonra `arsiv durum` kullanıcıya ne söyleneceğini gösterir.")
            yaz("  3. Yeni kitapçık yoksa: `sh.py arsiv ornek-kontrol` (7 gün tekrar aranmaz).")
            yaz("  Blog, Google Drive gibi resmî olmayan kopyaları kullanma.")
        else:
            yaz(f"Yeni örnek soru kontrolü: GEREKMİYOR ({neden}).")
    else:
        gerekli, neden, eksik = deneme_kontrol_gerekli(bugun)
        if gerekli and not eksik:
            ey = egitim_yili(bugun)
            yaz(f"\nDENEME TAKVİMİ KONTROLÜ GEREKLİ: {neden}.")
            yaz(f"  1. Web'de bir kez ara: \"{ey} MEBİ LGS deneme takvimi\" (MEBİ ana sayfasındaki takvim PDF'i ya da "
                "meb.gov.tr / meb.k12.tr duyuruları).")
            yaz(f"  2. Kaydet: `sh.py arsiv deneme-takvim {ey} <1. denemenin başlangıcı..bitişi>,<2. ...>` "
                "(ör. 2026-11-02..2026-11-08,2026-12-07..2026-12-13).")
            yaz("  3. Bulamazsan: `sh.py arsiv deneme-kontrol` (7 gün tekrar aranmaz).")
        elif gerekli:
            ey = egitim_yili(bugun)
            yaz(f"\nYENİ DENEME KONTROLÜ GEREKLİ: {neden}.")
            for t in eksik:
                yaz(f"  • {t['no']}. deneme ({t['baslangic']}..{t['bitis']}): herkese açık RESMÎ kopya ara — MEB okul siteleri "
                    f"(…meb.k12.tr) ve il/ilçe MEM siteleri (…meb.gov.tr) denemeleri meb_iys_dosyalar altında yayımlar. "
                    f"Ör. \"MEBİ {t['no']}. deneme sayısal pdf meb.k12.tr\".")
            yaz(f"  Bulursan: `sh.py arsiv deneme-ekle {ey} <no> --url <bağlantı> --tarih <bitiş>`.")
            yaz(f"  Bulamazsan: `sh.py arsiv deneme-ekle {ey} <no> --tarih <bitiş>` (PDF'siz kayıt); sonra `arsiv durum` "
                "kullanıcıya ne söyleneceğini gösterir.")
            yaz("  Blog, Google Drive gibi resmî olmayan kopyaları kullanma. Hiçbir şey bulamazsan `sh.py arsiv deneme-kontrol`.")
        else:
            yaz(f"Yeni deneme kontrolü: GEREKMİYOR ({neden}).")


def ornek_durum(bugun=None):  # geriye dönük uyum
    seri_durum("ornek", bugun)


def deneme_takvim_kaydet(sezon, araliklar):
    if not re.fullmatch(r"\d{4}-\d{4}", sezon):
        sys.exit("Sezon 2026-2027 biçiminde olmalı.")
    takvim = []
    for no, parca in enumerate([p.strip() for p in araliklar.split(",") if p.strip()], 1):
        if ".." in parca:
            a, b = parca.split("..")
        else:
            b = parca
            a = (_dt.date.fromisoformat(b) - _dt.timedelta(days=6)).isoformat()
        _dt.date.fromisoformat(a)
        _dt.date.fromisoformat(b)
        takvim.append({"no": no, "baslangic": a, "bitis": b})
    yol = _seri_yollari("deneme")[2]
    ek = _oku(yol, {"kitapciklar": {}, "bilinen": []})
    ek.setdefault("sezonlar", {})[sezon] = {"takvim": takvim, "kaydedildi": _dt.date.today().isoformat()}
    _yaz_json(yol, ek)
    yaz(f"{sezon} deneme takvimi kaydedildi: {len(takvim)} deneme, "
        f"{takvim[0]['baslangic']} – {takvim[-1]['bitis']}." if takvim else "Takvim boş.")


_ATLA = re.compile(r"Bu testte|Bu kitapçıkta|Cevaplarınızı|^\s*\d{1,2}\.\s*DENEME", re.I)


def _soru_satirlari(metin):
    for satir in metin.splitlines():
        if not _ATLA.search(satir):
            yield satir


def _seri_fen_sayfalari(metinler, adet):
    """Fen sorularının sayfaları.

    Bölüm: matematik bölümünden sonra 'FEN B…' geçen ama 'MATEMAT…' geçmeyen ilk sayfadan (ya da 'MATEMATİK TESTİ BİTTİ'
    sayfasının ertesinden) cevap anahtarı sayfasına kadar. Her soru, bir önceki sorunun sayfasından başlanarak aranır.
    """
    def bul(n, bas, son):
        desen = re.compile(_SORU_BASI.format(n=n))
        for i in range(bas, son + 1):
            if any(desen.match(x) for x in _soru_satirlari(metinler[i])):
                return i
        return None
    bas = None
    for i, t in enumerate(metinler):
        u = t.upper()
        if "MATEMAT" in u and ("BİTTİ" in u or "BITTI" in u):
            bas = i + 1
            break
    if bas is None:
        for i in range(2, len(metinler)):
            u = metinler[i].upper()
            if "FEN B" in u and "MATEMAT" not in u:
                bas = i
                break
    if bas is None:
        return None, {}
    son = len(metinler) - 1
    for i in range(len(metinler) - 1, bas, -1):
        if "CEVAP ANAHTAR" in metinler[i].upper():
            son = i - 1
    ilk = bul(1, bas, son)
    if ilk is None:
        return None, {}
    sayfa = {1: ilk + 1}
    onceki = ilk
    for n in range(2, adet + 1):
        i = bul(n, onceki, son)
        if i is None:
            break
        sayfa[n] = i + 1
        onceki = i
    return [sayfa[1], max(sayfa.values())], sayfa


def seri_ekle(tur, ey, sira, url=None, pdf=None, tarih=None, adet=None):
    S = SERILER[tur]
    adet = adet or S["adet"]
    if not re.fullmatch(r"\d{4}-\d{4}", ey):
        sys.exit("Eğitim yılı 2026-2027 biçiminde olmalı.")
    kid = kimlik(tur, ey, sira)
    hedef_sinav = int(ey[-4:])
    if tarih:
        _dt.date.fromisoformat(tarih)
    yol = _seri_yollari(tur)[2]
    ek = _oku(yol, {"kitapciklar": {}, "bilinen": []})
    ek.setdefault("kitapciklar", {})
    ek.setdefault("bilinen", [])
    if not url and not pdf:
        if not tarih:
            sys.exit("PDF yoksa en azından --tarih ver (yayın tarihi ya da deneme haftasının son günü).")
        ek["bilinen"] = [b for b in ek["bilinen"] if kimlik(tur, b["egitim_yili"], b["sira"]) != kid]
        ek["bilinen"].append({"egitim_yili": ey, "sira": int(sira), "tarih": tarih, "hedef_sinav": hedef_sinav,
                              "yer": "MEBİ", "kaydedildi": _dt.date.today().isoformat()})
        _yaz_json(yol, ek)
        yaz(f"{kid} PDF'siz kaydedildi. `sh.py arsiv durum` kullanıcıya ne söyleneceğini gösterir.")
        return
    dosya = seri_pdf_yolu(tur, kid)
    os.makedirs(os.path.dirname(dosya), exist_ok=True)
    if pdf:
        with open(pdf, "rb") as f:
            veri = f.read()
        if not veri.startswith(b"%PDF-"):
            sys.exit("Verilen dosya PDF değil.")
        with open(dosya, "wb") as f:
            f.write(veri)
    else:
        try:
            _indir(url, dosya)
        except Exception as e:  # noqa: BLE001
            sys.exit(f"İndirilemedi: {e}")
    try:
        import pypdfium2 as pdfium
    except ImportError:
        sys.exit("pip install pypdfium2")
    metinler = _metinler(pdfium.PdfDocument(dosya))
    aralik, sayfalar = _seri_fen_sayfalari(metinler, adet)
    anahtar = _cevap_anahtari(_anahtar_sayfasi(metinler), adet)
    eski = ek["kitapciklar"].get(kid, {})
    tarih = tarih or eski.get("tarih")
    if not tarih:
        for b in seri_kaynaklar(tur)[1]:
            if kimlik(tur, b["egitim_yili"], b["sira"]) == kid:
                tarih = b.get("tarih")
    ek["kitapciklar"][kid] = {"egitim_yili": ey, "sira": int(sira), "tarih": tarih, "hedef_sinav": hedef_sinav,
                              "url": url, "fen_sayfalar": aralik, "soru_sayisi": adet, "cevap_anahtari": anahtar}
    ek["bilinen"] = [b for b in ek["bilinen"] if kimlik(tur, b["egitim_yili"], b["sira"]) != kid]
    _yaz_json(yol, ek)

    dyol = _seri_yollari(tur)[3]
    ekd = _oku(dyol, {"sorular": []})
    mevcut = {s["no"]: s for s in ekd["sorular"] if s["kitapcik"] == kid}
    yeni = []
    for n in range(1, adet + 1):
        s = mevcut.get(n) or {"kitapcik": kid, "egitim_yili": ey, "sira": int(sira), "hedef_sinav": hedef_sinav,
                              "no": n, "konu": "", "unite": "", "alt_konu": "", "ek_konular": [], "dusunme_yolu": "",
                              "tuzak": "", "baglam": "", "gorsel": "", "olumsuz": False, "oncullu": False}
        s["sayfa"] = sayfalar.get(n, s.get("sayfa", 0))
        s["dogru"] = anahtar[n - 1] if anahtar else s.get("dogru", "")
        yeni.append(s)
    ekd["sorular"] = [s for s in ekd["sorular"] if s["kitapcik"] != kid] + yeni
    _yaz_json(dyol, ekd)
    yaz(f"{S['kisa'].capitalize()} {kid} eklendi: {dosya}")
    yaz(f"  tarih {tarih or '?'} · fen sayfaları {aralik or '?'} · fen cevap anahtarı {anahtar or '?'}")
    if not aralik or len(sayfalar) != adet:
        yaz(f"  DİKKAT: {adet} sorunun sayfaları tam bulunamadı; düzen farklı olabilir. Sayfaları pdf_sayfa.py ile aç "
            f"ve {dyol} dosyasında elle düzelt (soru sayısı farklıysa --adet ile yeniden ekle).")
    if not anahtar:
        yaz("  DİKKAT: cevap anahtarı okunamadı (ilk yayımlanan deneme dosyalarında anahtar olmayabilir). "
            "Soruları çözüp 'dogru' alanlarını kendin doldur; emin olmadığın soruyu dizine koyma.")
    yaz(f"\nŞimdi {adet} fen sorusunun her biri için {dyol} dosyasında konu, alt_konu, ek_konular, düşünme yolu, tuzak, "
        f"bağlam, görsel, olumsuz ve oncullu alanlarını doldur (`sh.py arsiv goster {kid} <no>`). Bitince `sh.py arsiv dogrula`.")


def ornek_ekle(ey, sira, url=None, pdf=None, tarih=None, adet=10):  # geriye dönük uyum
    seri_ekle("ornek", ey, sira, url, pdf, tarih, adet)


def seri_goster(kid, no, olcek=2.0):
    tur = tur_bul(kid)
    s = next((x for x in seri_dizin(tur) if x["kitapcik"] == kid and x["no"] == no), None)
    if s is None:
        sys.exit(f"{kid}-{no} {SERILER[tur]['kisa']} dizininde yok.")
    pdf = seri_pdf_yolu(tur, kid)
    if not os.path.exists(pdf):
        seri_indir(tur)
        if not os.path.exists(pdf):
            sys.exit(f"{kid} PDF'i yok.")
    import pypdfium2 as pdfium
    hedef = os.path.join(arsiv_klasoru(), "sayfalar", f"{tur}_{kid}_s{s['sayfa']:02d}.png")
    os.makedirs(os.path.dirname(hedef), exist_ok=True)
    if not os.path.exists(hedef):
        pdfium.PdfDocument(pdf)[s["sayfa"] - 1].render(scale=olcek).to_pil().save(hedef)
    yaz(hedef)
    yaz(f"(Bu sayfada {kid} {SERILER[tur]['kisa']} kitapçığı fen bilimleri {no}. soru var. Cevap: {s.get('dogru', '?')})")
    return hedef


def ornek_goster(kid, no, olcek=2.0):  # geriye dönük uyum
    return seri_goster(kid, no, olcek)


def _seri_ara(tur, konu, kelime, ek_dahil):
    sonuc = []
    for s in seri_dizin(tur):
        ok, rol = _eslesir(s, konu, kelime, ek_dahil)
        if ok:
            sonuc.append((rol, s))
    sonuc.sort(key=lambda t: (t[0] != "ana", t[1]["kitapcik"], t[1]["no"]))
    if tur == "ornek":
        yaz("\n— MEB ÖRNEK SORULARI (ÖDSGM; aday sorular için; ikiz kaynağı olarak kullanılmaz) —")
    else:
        yaz("\n— MEBİ DENEMELERİ (Temel Eğitim Genel Müdürlüğü; aday sorular için fikir havuzu; "
            "ikiz kaynağı olarak kullanılmaz, sınavı yazan birimin sorusu değildir) —")
    for rol, s in sonuc:
        isaret = "" if rol == "ana" else "  [ek konu]"
        yaz(f"{SERILER[tur]['kisa']} {s['kitapcik']}-{s['no']:02d}  s.{s['sayfa']:<2} cevap {s.get('dogru', '?')}  "
            f"{s.get('konu', '')} › {s.get('alt_konu', '')}{isaret}{_bicim(s)}")
        yaz(f"         düşünme yolu: {s.get('dusunme_yolu', '')}")
        if s.get("ek_konular"):
            yaz(f"         birleşen konular: {', '.join([s['konu']] + s['ek_konular'])}")
        yaz(f"         bağlam/görsel: {s.get('baglam', '')} · {s.get('gorsel', '') or '—'}")
    yaz(f"{len(sonuc)} {SERILER[tur]['kisa']} sorusu.")


def _ornek_ara(konu, kelime, ek_dahil):  # geriye dönük uyum
    _seri_ara("ornek", konu, kelime, ek_dahil)


def seri_dogrula(tur):
    hatalar = []
    kit, _ = seri_kaynaklar(tur)
    sayac = {}
    for s in seri_dizin(tur):
        etiket = f"{SERILER[tur]['kisa']} {s['kitapcik']}-{s['no']:02d}"
        sayac[s["kitapcik"]] = sayac.get(s["kitapcik"], 0) + 1
        if s.get("konu") not in KONU_ADLARI:
            hatalar.append(f"{etiket}: konu geçersiz ya da boş.")
        elif s.get("unite") != KONU_KODU[s["konu"]]:
            hatalar.append(f"{etiket}: unite '{KONU_KODU[s['konu']]}' olmalı.")
        for x in s.get("ek_konular", []):
            if x not in KONU_ADLARI:
                hatalar.append(f"{etiket}: ek konu geçersiz: {x}")
        if len(s.get("dusunme_yolu", "")) < 25:
            hatalar.append(f"{etiket}: düşünme yolu boş ya da çok kısa.")
        ka = (kit.get(s["kitapcik"]) or {}).get("cevap_anahtari")
        if s.get("dogru") not in ("A", "B", "C", "D"):
            hatalar.append(f"{etiket}: dogru A–D olmalı.")
        elif ka and s["dogru"] != ka[s["no"] - 1]:
            hatalar.append(f"{etiket}: cevap anahtarıyla uyuşmuyor.")
    for kid, k in kit.items():
        beklenen = k.get("soru_sayisi", SERILER[tur]["adet"])
        if sayac.get(kid, 0) != beklenen:
            hatalar.append(f"{SERILER[tur]['kisa']} {kid}: dizinde {sayac.get(kid, 0)}/{beklenen} soru var.")
    return hatalar, sum(sayac.values())


def ornek_dogrula():  # geriye dönük uyum
    return seri_dogrula("ornek")


# geriye dönük uyum: eski adlar
def ornek_kaynaklar():
    return seri_kaynaklar("ornek")


def ornek_dizin():
    return seri_dizin("ornek")


def ornek_pdf_yolu(kid):
    return seri_pdf_yolu("ornek", kid)


# ================================================================== EĞİLİM
GORSEL_TURLERI = [
    ("deney düzeneği", ("deney", "duzenek", "dusenek")),
    ("tablo", ("tablo",)),
    ("çizgi grafiği", ("cizgi grafi", "sicaklik–zaman", "sicaklik-zaman")),
    ("sütun grafiği", ("sutun",)),
    ("şema/model", ("sema", "model", "besin ag", "dongu")),
    ("periyodik tablo", ("periyodik",)),
    ("yerküre/Dünya–Güneş", ("yerkure", "dunya", "yorunge")),
    ("basit makine çizimi", ("makara", "kaldirac", "cikrik", "egik duzlem", "disli")),
    ("şekilli öncül/şık", ("sekilli", "siklar")),
    ("görsel yok", ("yok",)),
]


def gorsel_turleri(s):
    t = _katla(s.get("gorsel", "") or "yok")
    turler = [ad for ad, anahtarlar in GORSEL_TURLERI if any(a in t for a in anahtarlar)]
    return turler or ["çizim/model"]


def _yuzde(a, b):
    return f"%{round(100 * a / b)}" if b else "—"


def _ey_kisa(e):
    return f"{e[2:4]}-{e[7:9]}"


def egilim(konu=None, son=3):
    k = kaynaklar()
    d = dizin()
    yillar = sorted({s["yil"] for s in d})
    dar = {y for y, v in k.items() if v.get("dar_kapsam")}
    son_y = yillar[-son:]
    once_y = [y for y in yillar if y not in son_y and y not in dar]
    od = seri_dizin("ornek")
    dd = seri_dizin("deneme")
    if konu:
        return _konu_egilimi(konu, d, od, dd, yillar, son_y, once_y, dar)

    yaz(f"ÇIKMIŞ SORULAR — KONU BAŞINA YILLIK ORTALAMA SORU (son {son} sınav: {son_y[0]}–{son_y[-1]}; "
        f"önceki: {', '.join(map(str, once_y))})")
    if dar:
        yaz(f"  Not: {', '.join(map(str, sorted(dar)))} sınavlarında kapsam daraltılmıştı "
            "(yalnız 1. dönem konuları); bu yıllar 'önceki' ortalamasına katılmadı.")
    yaz("  " + "Konu".ljust(38) + "önceki".rjust(8) + f"son {son}".rjust(8) + "  yön")
    for ad in KONU_ADLARI:
        o = sum(1 for s in d if s["yil"] in once_y and s["konu"] == ad) / max(len(once_y), 1)
        n = sum(1 for s in d if s["yil"] in son_y and s["konu"] == ad) / max(len(son_y), 1)
        yon = "↑" if n - o >= 0.5 else ("↓" if o - n >= 0.5 else "·")
        yaz("  " + ad.ljust(38) + f"{o:8.1f}{n:8.1f}  {yon}")

    yaz("\nBİRLEŞİK SORU ORANI (birden çok üniteyi birleştiren sorular)")
    yaz("  " + " · ".join(f"{y}: {_yuzde(sum(1 for s in d if s['yil'] == y and s.get('ek_konular')), 20)}"
                          for y in yillar))
    for etiket, kume in (("örnek", od), ("deneme", dd)):
        for ey in sorted({s["egitim_yili"] for s in kume}):
            ss = [s for s in kume if s["egitim_yili"] == ey]
            yaz(f"  {etiket} {ey}: {_yuzde(sum(1 for s in ss if s.get('ek_konular')), len(ss))} ({len(ss)} soru)")

    yaz("\nKÖK TÜRLERİ (öncüllü I-II-III / olumsuz kök)")
    for y in yillar:
        ss = [s for s in d if s["yil"] == y]
        yaz(f"  {y}: öncüllü {sum(1 for s in ss if s.get('oncullu'))}/{len(ss)} · olumsuz {sum(1 for s in ss if s.get('olumsuz'))}/{len(ss)}")
    if od:
        yaz(f"  örnek sorular: öncüllü {_yuzde(sum(1 for s in od if s.get('oncullu')), len(od))} · "
            f"olumsuz {_yuzde(sum(1 for s in od if s.get('olumsuz')), len(od))}")

    yaz("\nEN SIK BİRLEŞEN ÜNİTE ÇİFTLERİ (çıkmış + ÖDSGM örnek; denemeler katılmadı)")
    ciftler = {}
    for s in d + od:
        for x in s.get("ek_konular", []):
            c = tuple(sorted((s["konu"], x)))
            ciftler[c] = ciftler.get(c, 0) + 1
    for (a, b), n in sorted(ciftler.items(), key=lambda t: -t[1])[:8]:
        yaz(f"  {n:2d} × {a} + {b}")

    yaz("\nGÖRSEL TÜRLERİ (soru yüzdesi)")
    gruplar = [("önceki sınavlar", [s for s in d if s["yil"] in once_y]),
               (f"son {son} sınav", [s for s in d if s["yil"] in son_y]),
               ("örnek sorular", od)]
    if dd:
        gruplar.append(("MEBİ denemeleri", dd))
    yaz("  " + "Tür".ljust(24) + "".join(g.rjust(18) for g, _ in gruplar))
    for ad, _ in GORSEL_TURLERI + [("çizim/model", ())]:
        yaz("  " + ad.ljust(24) + "".join(_yuzde(sum(1 for s in ss if ad in gorsel_turleri(s)), len(ss)).rjust(18)
                                         for _, ss in gruplar))

    if od:
        yaz("\nÖRNEK SORULAR (ÖDSGM) — ÜNİTE DAĞILIMI (eğitim yılına göre)")
        eyl = sorted({s["egitim_yili"] for s in od})
        yaz("  " + "Konu".ljust(38) + "".join(_ey_kisa(e).rjust(10) for e in eyl))
        for ad in KONU_ADLARI:
            yaz("  " + ad.ljust(38) + "".join(str(sum(1 for s in od if s["egitim_yili"] == e and s["konu"] == ad) or "·").rjust(10)
                                             for e in eyl))
    if dd:
        yaz("\nMEBİ DENEMELERİ (Temel Eğitim Genel Müdürlüğü) — ÜNİTE DAĞILIMI (denemeye göre)")
        yaz("  Not: denemeler müfredat sırasını izler; erken denemelerde yalnız ilk üniteler vardır. Sınavı yazan birim ÖDSGM'dir.")
        kitl = sorted({s["kitapcik"] for s in dd})
        yaz("  " + "Konu".ljust(38) + "".join(k_.split("_")[-1].rjust(6) for k_ in kitl))
        for ad in KONU_ADLARI:
            yaz("  " + ad.ljust(38) + "".join(str(sum(1 for s in dd if s["kitapcik"] == k_ and s["konu"] == ad) or "·").rjust(6)
                                             for k_ in kitl))
    for tur in ("ornek", "deneme"):
        _, bilinen = seri_kaynaklar(tur)
        if bilinen:
            yaz(f"\nUyarı: şu {SERILER[tur]['kisa']} kitapçıkları arşivde yok (MEBİ): "
                + ", ".join(f"{b['egitim_yili']}/{b['sira']}" for b in bilinen)
                + ". En güncel işaret bunlarda; `arsiv durum` ne yapılacağını gösterir.")


def _konu_egilimi(konu, d, od, dd, yillar, son_y, once_y, dar):
    def ilgili(s):
        return konu_eslesir(konu, s.get("konu", "")) or any(konu_eslesir(konu, x) for x in s.get("ek_konular", []))
    ana = [s for s in d if konu_eslesir(konu, s.get("konu", ""))]
    if not ana and not any(ilgili(s) for s in d):
        sys.exit(f"'{konu}' dizinde bulunamadı. Konular: {', '.join(KONU_ADLARI)}")
    ad = ana[0]["konu"] if ana else konu
    yaz(f"{ad.replace('i', 'İ').upper()} — EĞİLİM")
    yaz("\nYıllara göre soru sayısı (ana konu + ek konu olarak):")
    yaz("  " + " · ".join(f"{y}: {sum(1 for s in d if s['yil'] == y and s['konu'] == ad)}"
                          f"+{sum(1 for s in d if s['yil'] == y and ad in s.get('ek_konular', []))}"
                          + ("*" if y in dar else "") for y in yillar))
    if dar & set(yillar):
        yaz("  * kapsam daraltılmış yıl (yalnız 1. dönem konuları)")
    ilgililer = [s for s in d + od if ilgili(s)]
    ciftler = {}
    for s in ilgililer:
        for x in [s["konu"]] + s.get("ek_konular", []):
            if x != ad:
                ciftler[x] = ciftler.get(x, 0) + 1
    if ciftler:
        yaz("\nBirlikte sorulduğu üniteler (çıkmış + ÖDSGM örnek):")
        for x, n in sorted(ciftler.items(), key=lambda t: -t[1]):
            yaz(f"  {n:2d} × {x}")
    gt = {}
    for s in ilgililer:
        for t in gorsel_turleri(s):
            gt[t] = gt.get(t, 0) + 1
    yaz("\nGörsel türleri: " + ", ".join(f"{t} {n}" for t, n in sorted(gt.items(), key=lambda t: -t[1])))
    yaz(f"Kök türleri: öncüllü {sum(1 for s in ilgililer if s.get('oncullu'))}/{len(ilgililer)} · "
        f"olumsuz {sum(1 for s in ilgililer if s.get('olumsuz'))}/{len(ilgililer)}")
    alt = {}
    for s in ilgililer:
        alt[s.get("alt_konu", "")] = alt.get(s.get("alt_konu", ""), 0) + 1
    yaz("Alt konular: " + ", ".join(f"{a} {n}" for a, n in sorted(alt.items(), key=lambda t: -t[1])))

    def satir(onek, s):
        bir = f" (+ {', '.join(s['ek_konular'])})" if s.get("ek_konular") and s["konu"] == ad else (
            f" (ana: {s['konu']})" if s["konu"] != ad else "")
        return f"  {onek}{bir}: {s['dusunme_yolu']}  [{s.get('gorsel') or '—'}]{_bicim(s)}"

    yaz(f"\nSon {len(son_y)} sınavdaki sorular:")
    for s in [s for s in d if s["yil"] in son_y and ilgili(s)]:
        yaz(satir(f"{s['yil']}-{s['no']:02d}", s))
    oo = [s for s in od if ilgili(s)]
    if oo:
        yaz("\nMEB örnek sorularında (ÖDSGM):")
        for s in sorted(oo, key=lambda s: (s["kitapcik"], s["no"])):
            yaz(satir(f"örnek {s['kitapcik']}-{s['no']:02d}", s))
    do = [s for s in dd if ilgili(s)]
    if do:
        yaz("\nMEBİ denemelerinde (Temel Eğitim GM; fikir havuzu):")
        for s in sorted(do, key=lambda s: (s["kitapcik"], s["no"])):
            yaz(satir(f"deneme {s['kitapcik']}-{s['no']:02d}", s))
    for tur in ("ornek", "deneme"):
        _, bilinen = seri_kaynaklar(tur)
        if bilinen:
            yaz(f"\nUyarı: şu {SERILER[tur]['kisa']} kitapçıkları arşivde yok (MEBİ): "
                + ", ".join(f"{b['egitim_yili']}/{b['sira']}" for b in bilinen) + ".")
