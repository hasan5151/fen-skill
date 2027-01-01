# Veri şeması

## Proje klasörü

```
<proje>/
  proje.json           kapsam ve ayarlar
  kaynaklar.md         MEB araştırma notları (kazanım, çıkmış soru, örnek soru tabloları, LGS üslup notu)
  sorular/bolum1.json  her bölümün soruları (JSON dizi)
  gorseller/s018.py    özel çizim betikleri (gerekirse)
  build/               derleme çıktısı (veri.json, svg'ler) — geçici
  cikti/               teslim: PDF, karusel/, gonderi_metni.txt
```

## proje.json

```json
{
  "konu": "Basınç",
  "sinif": "8. SINIF",
  "sinav": "LGS 2027",
  "aday_yili": 2027,
  "anahtar_kelime": "BASINÇ",
  "soru_sayisi": 100,
  "dagilim": {"anahtar": 24, "ikiz": 22, "ozgun": 30, "aday": 24},
  "bolumler": [{"no": 1, "baslik": "Katı Basıncı"}],
  "duzen": "fen",
  "karusel_slayt_soru": 1,
  "karusel_sayfalari": null,
  "karusel_sorular": null,
  "hashtagler": null
}
```

- `sinif` ve `sinav` olduğu gibi yazılır; büyük harf kullanılır.
- `soru_sayisi` ve `dagilim` hedef değerlerdir. Sayılar tutmazsa doğrulayıcı uyarır; karusel ve kapak gerçekte yazılan sayıları gösterir.
- `duzen`: `"fen"` (varsayılan; LGS fen kitapçığı gibi iki sütun, sayfada 2 soru yan yana), `"meb"` (tek sütun, 2 soru alt alta) ya da `"dortlu"` (2×2).
- `karusel_slayt_soru`: karuselin soru slaytında 1 soru (fen varsayılanı; büyük yazı) ya da 2 soru (fasikül sayfasının aynısı, iki sütun).
- `karusel_sayfalari`: slaytta 2 soru iken elle seçim (fasikül sayfa numaraları). `karusel_sorular`: slaytta 1 soru iken elle seçim (soru numaraları). `null` → otomatik.
- `hashtagler`: boşsa `#lgs2027 #8sınıffen #fenbilimleri #<konu> #lgsfen #yeninesilsorular #ücretsizpdf #<hesap>` üretilir.

## Soru nesnesi

```json
{
  "no": 7,
  "bolum": 2,
  "tur": "ikiz",
  "ikiz_kaynak": {
    "yil": 2026, "soru_no": 10, "kitapcik": "A", "kazanim": "F.8.3.1.2",
    "kaynak": "https://cdn.eba.gov.tr/yardimcikaynaklar/2026/06/trlgs/a_2026_sayisal.pdf",
    "dusunme_yolu": "Esnek zarın alt bölmelerde daha çok şişmesini derinlikle artan sıvı basıncına bağlama."
  },
  "zorluk": 4,
  "hedef_sn": 100,
  "baglam": ["Sıvı basıncıyla ilgili bir etkinlikte …"],
  "gorsel": {"cizim": "sivi_kaplari", "args": {"kaplar": [ … ]}},
  "baglam_sonra": ["Bu gözlemlere göre;", "I. …", "II. …", "III. …"],
  "kok": "yargılarından hangileri doğrudur?",
  "siklar": {"A": "Yalnız I", "B": "I ve III", "C": "II ve III", "D": "I, II ve III"},
  "dogru": "B",
  "cozum": ["I. Doğru: …", "II. Yanlış: …", "III. Doğru: …", "Doğru yargılar I ve III."],
  "hatalar": {"A": "… olabilirsin.", "C": "…", "D": "…"},
  "kontrol": "I, II, III = True, False, True\nDOGRU = sik(oncul(I=I, II=II, III=III))\nHATALAR = {…}"
}
```

| Alan | Zorunlu | Açıklama |
|---|---|---|
| `no` | ✔ | 1'den başlayıp kesintisiz artar (bölümler arasında da). |
| `bolum` | ✔ | `proje.json` bölüm numarası; sorular bölüm sırasıyla dizilir. |
| `tur` | ✔ | `anahtar` · `ikiz` · `ozgun` · `aday` |
| `ikiz_kaynak` | ikizde ✔ | `yil`, `soru_no`, `kaynak`, `dusunme_yolu` zorunlu; `kazanim` (F.8.x.x.x), `kitapcik` isteğe bağlı. `yil`/`soru_no` fen dizinindeki kayıtla eşleşmeli (`sh.py arsiv ara`). |
| `dayanak` | — | İsteğe bağlı (anahtar/özgün): dayandığı çıkmış/örnek soru, kısa not. Basılmaz. |
| `aday_dayanak` | adayda önerilir | Eğilim ya da MEB örnek/deneme sorusu (ör. "örnek 2024-2025_2-10"). Basılmaz; boşsa uyarı. |
| `zorluk` | ✔ | 1–5 (yıldız) |
| `hedef_sn` | ✔ | 20–300 |
| `bilgi` | — | **Fen fasikülünde kullanılmaz**; tanım/kural bağlamın ilk cümlesidir (`lgs-uslup.md` §3). |
| `baglam` | ✔ | Paragraf dizisi (görselden önce) |
| `gorsel` | — | Aşağıya bak |
| `veri_kartlari` | — | `[{baslik, deger, renk}]` pastel kartlar (fen'de nadir; tablo tercih edilir) |
| `baglam_sonra` | — | Görselden sonraki paragraflar; **öncüller buraya satır satır** ("I. …"). |
| `kok` | ✔ | Soru kökü (kalın basılır). Vurgu `__…__`. |
| `siklar` | ✔ | `{"A": metin, …}`. Öncül şıkları `"Yalnız II"`, `"I ve III"`, `"I, II ve III"` biçimindedir. |
| `sik_basliklari` | — | Tablolu şıklar: `["Kuvvetin Yönü", "Kuvvetin Büyüklüğü"]`; her şık `"Değişir \| Azalır"` (hücreler ` \| ` ile ayrılır). |
| `degerler` | — | Şık metninden değer çıkarılamıyorsa makine değeri: `{"A": "4"}` |
| `sik_duzeni` | — | 1, 2 ya da 4 sütun; boşsa uzunluğa göre seçilir (fen sütununda ≤ 6 karakter 4, ≤ 18 karakter 2 sütun). |
| `dogru` | ✔ | A–D |
| `cozum` | ✔ | Adım dizisi (3–5) |
| `hatalar` | ✔ | Her yanlış şık için tek cümle |
| `kontrol` | ✔ | Python doğrulama kodu (aşağıda) |
| `tam_sayfa` | — | `true` → soru **tam genişlikte, sayfada tek başına** durur (geniş tablo, çok panelli görsel, şekilli şıklar). Görsel sütuna sığmıyorsa kullanılır; görsel küçültülmez. Tam sayfa sorunun öncesinde ve sonrasında sorular çift kalmalıdır. |

## Metin işaretlemesi

Bütün metin alanlarında (bağlam, kök, şıklar, çözüm, hatalar) kullanılabilir:

| Yazım | Görünüm | Not |
|---|---|---|
| `__altı çizili__` | LGS vurgusu | Kökte kesinlikle/yanlıştır/olamaz/sağlayamaz/sadece…; bağlamda kritik koşul. |
| `**kalın**`, `*italik*` | vurgu | Kökte kullanılmaz (kök zaten kalındır). |
| `_{2}`, `^{+}` | alt/üst simge | `CO_{2}`, `H_{2}O`, `Na^{+}`. Unicode `CO₂`, `H₂O` de olur. |
| `\frac{a}{b}` | kesir | Yalnız oran gerekiyorsa (çaprazlama olasılığı: `\frac{1}{4}`). JSON'da `\\frac`. |
| `√…` | kök | Fen'de gerekmez. |

## Şık değerleri

Doğrulayıcı şık metnini değere çevirir:
- Öncül şıkları kanonik değere: `"Yalnız II"` → `öncül:II`, `"I, II ve III"` → `öncül:I,II,III` (`oncul()` ile karşılaştırılır).
- Sayı + birim → sayı: `"6 Pa"`, `"20 °C"`, `"100 mL"`, `"0,385 J/g °C"` (birim atılır).
- Tablolu şık → hücreleri ` | ` ile birleştirilmiş metin.
- Diğer sözel şıklar metin olarak karşılaştırılır (büyük/küçük harf duyarsız). Metinden değer çıkmıyorsa `degerler` alanını kullan.

## kontrol kodu API'si

Kod, sympy'nin tamamı (`Rational`, `simplify` …) ve `math` yüklü olarak çalışır. Ek olarak:

| Ad | İş |
|---|---|
| `S` | Şık değerleri sözlüğü: `S['A']` |
| `sik(deger)` | Değere eşit olan şıkkın harfi. Eşit şık yoksa ya da birden çoksa hata. Metin de alır: `sik('Değişir \| Azalır')`. |
| `uygun(kosul)` | Koşulu sağlayan şık harfleri: `uygun(lambda x: x > 7)` |
| `tek(liste)` | Listede tam bir eleman olduğunu doğrular ve onu döndürür. |
| `oncul(*adlar, **isaret)` | Öncül kümesi: `oncul('I', 'III')` ya da `oncul(I=True, II=False, III=True)` → `sik()` ile şıkka çevrilir. |
| `yargi_sec(tablo, olumsuz=False)` | `{'A': (bool, 'gerekçe'), …}` → `(DOGRU, HATALAR)`. Olumlu kökte tam bir doğru, olumsuz kökte tam bir yanlış şık olmalı; her gerekçe dolu olmalı. |
| `caprazla('Mm', 'mm')` | Tek karakter çaprazlaması: `{'Mm': 1/2, 'mm': 1/2}` (Rational). |
| `fenotip(oranlar)` | `{'baskın': …, 'çekinik': …}` |

Kodun sonunda iki değişken atanmış olmalı:
- `DOGRU = 'B'`: doğru şık. Bir hesaptan ya da öncül/yargı tablosundan gelmeli; harfi elle yazma.
- `HATALAR = {'A': …, 'C': …, 'D': …}`: her yanlış şık için bir hata modeli. Doğrulayıcı `HATALAR[h] == h` olup olmadığına bakar. Öncüllü soruda her yanlış şık, öğrencinin yanlış değerlendirdiği öncüllerle üretilir (`sik(oncul('I', 'II'))  # II'yi doğru sanmış`); yargı sorusunda `yargi_sec` gerekçeleri hata modeli yerine geçer.

JSON içinde kod tek bir dizedir: satırlar `\n` ile ayrılır, çift tırnaklar `\"` olur. Uzun kodu önce bir `.py` dosyasında deneyip sonra JSON'a koymak hatayı azaltır.

## gorsel alanı

```json
{"cizim": "sivi_kaplari", "args": {"kaplar": [{"bicim": "dik", "gen": 70, "yuk": 110, "sivi": 80, "etiket": "K"}]}}
{"cizim": "yan_yana", "bosluk": 16, "hiza": "ust", "parcalar": [{"cizim": "beher", "args": {…}}, {"cizim": "isitici", "args": {}}]}
{"betik": "gorseller/s018.py", "olcek": 1.0}
```

- Görsel her zaman doğal boyutunda (çizim · 1,45) basılır. Fen sütununa en çok **≈ 290 px** genişlik sığar; `derle` daha genişini uyarır. Sığmazsa çizimi daralt (parçaları alt alta diz) ya da soruyu `tam_sayfa` yap.
- `olcek`: küçük çizimleri büyütür (varsayılan 1).
- JSON anahtarları tuple olamaz: `periyodik_tablo(semboller={(2, 1): "★"})` gibi tuple anahtarlı çizimleri betikte yaz.
- Hazır `cizim` adları ve parametreleri `gorsel-rehberi.md`'dedir.
