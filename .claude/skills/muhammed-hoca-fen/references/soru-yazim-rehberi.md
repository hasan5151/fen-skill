# Soru yazım rehberi (8. sınıf Fen Bilimleri)

Hedef: MEB'in LGS'de sorduğu **yeni nesil fen** soru tarzı. **Dört türün hepsi** bu tarzdadır; sunuşun ölçüsü konunun gerçek LGS sorularıdır (`lgs-uslup.md`: önce bütün çıkmış soruları oku, üslup notunu yaz). İkiz dışındaki sorular bir çıkmış soruya bağlı olmak zorunda değildir; kendi kurgun olabilir. Her soru bir deney, model, günlük hayat uygulaması ya da veri üzerinden düşündürür. Her yanlış şık adı konabilen bir **kavram yanılgısından** ya da süreç hatasından gelir. Fasikülün iddiası **"Sıfır Hata"**dır: öğrenci yanlış yaptığında hangi yanılgıya düştüğünü çözüm sayfasında görür.

## 1. Dört soru türü

| Tür (`tur`) | Etiket | Ne yapar | Zorluk / süre |
|---|---|---|---|
| `anahtar` | ANAHTAR SORU | Alt konunun temel düşünme kalıbını **LGS'deki sunuşuyla** (deney/model + kök kalıbı) en sade hâliyle öğretir. Tek görsel, tek adım; ama düz bilgi sorusu değildir. Bölümün ilk soruları bunlardır. | ★★★, 50–75 sn |
| `ikiz` | ÇIKMIŞ SORU İKİZİ · YIL | Bir MEB LGS fen sorusunun **düşünme yolunu** korur; bağlam, görsel ve ayrıntılar yenidir. | ★★★★, 80–110 sn |
| `ozgun` | ÖZGÜN SORU | Aynı kazanımı farklı ve beklenmedik bir durumda kullandırır; kendi kurgundur. | ★★★–★★★★, 70–100 sn |
| `aday` | {YIL} ADAY SORUSU | MEB'in sıradaki adımda sorabileceği tarzdadır: yeni bir teknoloji uygulaması, iki kazanımı birleştiren deney, değişken kontrolü ya da "kesinlikle / olabilir" kararı. | ★★★★–★★★★★, 90–130 sn |

**Varsayılan dağılım** (100 soru için): 24 anahtar, 22 ikiz, 30 özgün, 24 aday. Diğer soru sayıları için bu oranı ölçekle.

**Kök türü dağılımı** (fasikül geneli; `sh.py dogrula` denetler):
- **öncüllü (I-II-III) %30–45** — LGS 2023–2026'da %46,
- **olumsuz kök %5–10** — LGS 2023–2026'da %5, 2018–2026'da %13,
- en az birkaç **tablolu şık** ve bir-iki **şekilli şık** (tam sayfa) sorusu,
- her bölümde en az bir **değişken kontrolü / deney tasarımı** sorusu.

**Bölüm içi sıra:** önce anahtar sorular, sonra ikiz, özgün ve aday sorular karışık. Her sayfa iki soruluk olduğundan yan yana duran iki soru farklı türde ve farklı kök kalıbında olsun.

### İkiz soru nasıl kurulur
1. Çıkmış soruyu dizinden seç: `sh.py arsiv ara --konu "<konu>"`. Sayfasını `sh.py arsiv goster <yıl> <no>` ile aç, soruyu kendin çöz ve dizindeki cevapla karşılaştır. Düşünme yolunu tek cümleyle yaz, ör. "yoğunluğun sıvı basıncına etkisini ölçmek için yalnız sıvı cinsini değiştirip derinliği sabit tutma" (2025-8).
2. **Yeni bir bağlam** seç: farklı alet, farklı canlı, farklı günlük durum (traktör yerine tekne çapası; fotokopi yerine elektrostatik boya). Kavram ve tuzak aynı kalır.
3. Orijinal sorudaki tuzağı koru ya da benzerini kur (ör. iki değişkeni birlikte değiştiren seçenek; çekmeyi yalnız zıt yükle açıklayan öncül).
4. `ikiz_kaynak` alanlarını doldur: `yil`, `soru_no`, `kitapcik`, `kazanim` (ör. F.8.3.1.2), `kaynak` (kitapçık bağlantısı), `dusunme_yolu`.
5. Orijinalin metnini, şekil çizimini ve şıklarını kopyalama.

### Aday soru nasıl kurulur
Aday soru, sınavda çıkacak sorunun tahmini değildir; MEB'in gittiği yöne uygun **tarzda** yazılmış sorudur. Dayanakları:
1. **Eğilim:** `sh.py arsiv egilim --konu "<konu>"` — yıllara göre soru sayısı, alt konular, kök türleri (öncüllü/olumsuz), görsel türleri, son 3 sınavın ve örnek soruların düşünme yolları.
2. **MEB örnek soruları:** `sh.py arsiv ara --konu "<konu>" --ornek`.
3. **MEBİ denemeleri:** `sh.py arsiv ara --konu "<konu>" --deneme` (arşivde varsa).

Kurarken:
- Son yıllarda artan biçimi kullan: öncüllü yargılar, "__kesinlikle__", teknoloji uygulaması (fotokopi, hava temizleyici, gergi sistemi), iki üniteyi birleştiren durum (ör. Madde ve Endüstri + Enerji: fotosentezde gaz miktarı; Basınç + Basit Makineler).
- Çok adımlı karar iste: verilerden belirlenebilen–belirlenemeyen ayrımı, olası durumlar, değişken kontrolü.
- Örnek ya da deneme sorusunun metnini ve şeklini kopyalama; yalnız tarzını al.
- `aday_dayanak` alanına dayanağı kısaca yaz (ör. "Eğilim: öncüllü elektrik soruları 2024–2026'da her yıl; örnek 2024-2025_2-10").

## 2. Bir sorunun anatomisi (sayfadaki sırayla)

1. **Etiket satırı:** tür + yıldızlar + "hedef ≈ N sn" (motor üretir).
2. **Bilgi kutusu kullanılmaz** (`bilgi` boş). Gereken tanım ya da kural bağlamın ilk cümlesi olur: "Aynı tür elektrik yükleri birbirini iter, farklı tür yükler birbirini çeker."
3. **Bağlam** (`baglam`): 2–5 cümle, toplam en fazla ~450 karakter. Deney adımları sırayla; gözlem cümlesi ("… gözlemleniyor.") ve koşullar ("Sürtünmeler önemsenmemektedir.") ayrı cümle. Kişiler: "bir öğrenci", "bir araştırmacı", "bir öğretmen" ya da kısa adlar (Elif, Can, Ece, Mert…).
4. **Görsel** (`gorsel`): düzenek, model, şema, tablo ya da grafik. Etiketler görselde: "Basınçölçer", "Cam kap", "Yer (yatay)", "Şekil I".
5. **Bağlam sonrası** (`baglam_sonra`, isteğe bağlı): görselden sonraki gözlem ya da koşul cümlesi.
6. **Soru kökü** (`kok`): kalın basılır. Öncüllü soruda kök ikiye bölünür: öncüller **`baglam_sonra`'ya** satır satır yazılır ("I. …", "II. …", "III. …") ve kök "yargılarından hangileri doğrudur?" olur. Vurgulanacak sözcükler `__…__`.
7. **Şıklar:** tam dört şık (A–D).

Öncüllü soru biçimi (JSON):
```json
"baglam_sonra": ["Buna göre bu deneyle ilgili;", "I. Renkli tabakanın oluşması fiziksel bir değişimdir.",
                 "II. Çözeltinin rengi kimyasal tepkime sonucunda değişmiştir.", "III. Çinkonun kütlesi değişmemiştir."],
"kok": "yargılarından hangileri doğrudur?",
"siklar": {"A": "Yalnız II", "B": "I ve II", "C": "II ve III", "D": "I, II ve III"}
```

Görsel sütuna sığmalı (≤ 290 px genişlik). Sığmıyorsa görsel küçültülmez; soru tam sayfa yapılır (`"tam_sayfa": true`). Her sayfada (2 soru) en az bir görselli soru bulunsun; tamamen sözel soru fasikülün en çok %25'i olsun (LGS'de ≈ %25).

## 3. Şıklar ve çeldiriciler

- **Her yanlış şık bir yanılgıdan gelir.** Önce konunun yanılgılarını listele (`lgs-uslup.md` §4), sonra şıkları bunlardan üret. Fen'de çeldiricinin kaynakları:
  - **kavram yanılgısı:** mevsim = uzaklık; basınç = yalnız ağırlık; sabit makara kuvvet kazandırır; solunum oksijen verir; modifikasyon kalıtsaldır; çekme = zıt yük,
  - **veriyi aşma:** verilmeyen bir bilgiyi kesin saymak ("kesinlikle" sorularında en güçlü çeldirici),
  - **değişken hatası:** iki değişkeni birlikte değiştiren düzenek; bağımlı ile bağımsız değişkeni karıştırmak,
  - **yön/ters okuma:** besin ağında ok yönünü ters okumak; artar/azalır karıştırmak,
  - **kısmi doğru:** öncüllerden yalnız birini görmek (öncüllü sorularda "Yalnız I" çeldiricisi).
- **Öncüllü şıklar:** dört şık, doğru kümeyi ve en olası üç yanlış kümeyi içerir; her yanlış küme bir öncülde yapılan belirli bir yanılgıyı gösterir. "I, II ve III" her soruda olmak zorunda değildir. Şık sırası: Yalnız I < Yalnız II < Yalnız III < I ve II < I ve III < II ve III < I, II ve III.
- **Yargı şıkları** tek cümle, birbirine yakın uzunlukta; doğru şık en uzun olmasın.
- **Tablolu şıklar:** `sik_basliklari` ile başlık, hücreler `|` ile ayrılır (`veri-semasi.md`).
- **Doğru cevap dağılımı:** her harf %20–30; aynı harf üst üste dört kez gelmez.
- "Hiçbiri", "Hepsi" şıkkı kullanılmaz.

## 4. Çözüm ve Sıfır Hata Notu

- `cozum`: 3–5 adım, her adım tek satıra yakın (≤ 110 karakter), tek bir gerekçe. Öncüllü sorularda her öncül için bir adım ("I. Doğru: …", "II. Yanlış: …"). Son adım sonucu söyler.
- `hatalar`: her yanlış şık için tek cümle, "…olabilirsin." ile biter ve yanılgıyı adlandırır. Örnek: "Kumdaki izi yalnız ağırlığa bağlayıp temas alanını hesaba katmamış olabilirsin."
- Doğru şık için açıklama yazılmaz.

## 5. Dil ve biçim

- Türkçe yazım kurallarına uyulur; ondalık virgül (0,5), sıcaklık "20 °C", birimler boşlukla ("6 Pa", "100 mL").
- Kimyasal formüllerde alt simge: metinde `CO_{2}`, `H_{2}O` ya da doğrudan Unicode `CO₂`, `H₂O`; görsellerde Unicode.
- Terimler programdaki gibidir: nükleotid/nükleotit (kitapçıktaki gibi "nükleotid"), alel, genotip, fenotip, saf döl, melez döl, modifikasyon, adaptasyon, ayraç, öz ısı, hâl değişimi, topraklama, nötr.
- Program sınırları aşılmaz: basınç/basit makineler/ısıda hesap yok, kalıtımda yalnız bezelye ve tek karakter, DNA'da sayısal hesap yok (`meb-arastirma.md` §1).
- Sorular kendi içinde tutarlı olmalı: görseldeki etiket ile metin aynı olmalı.
- Gerçek kişi, marka ya da kurum adı kullanılmaz; gerçek yer adı (Halfeti gibi) LGS'deki ölçüde kullanılabilir. Güvenli ve öğrenci yaşına uygun deneyler seçilir.

## 6. Kontrol kodu (zorunlu)

Her sorunun `kontrol` alanı cevabı **gerekçesiyle üreten** kısa bir Python kodudur. Fen sorularının çoğu kavramsal olduğundan üç biçim kullanılır:

**a) Öncüllü sorular** — her öncülün doğruluğu yazılır, doğru şık bundan bulunur; her yanlış şık, bir öncülde yapılan yanılgıyla üretilir:
```python
I   = True    # Sıvı, temas ettiği her yüzeye basınç uygular.
II  = False   # Sıvı basıncı yönle değişmez; fark derinlikten gelir.
III = True    # Alt bölmeler daha derinde.
DOGRU = sik(oncul(I=I, II=II, III=III))      # "I ve III"
HATALAR = {
    'A': sik(oncul('III')),            # I'i (her yüzeye basınç) görmemiş
    'B': sik(oncul('I', 'II')),        # II'yi Pascal ilkesiyle karıştırıp doğru saymış, III'ü kaçırmış
    'D': sik(oncul('I', 'II', 'III')), # II'yi de doğru saymış
}
```

**b) Yargı şıklı sorular** — her şıkkın doğru/yanlış olduğu gerekçesiyle tabloya yazılır; olumlu kökte tam bir doğru, olumsuz kökte tam bir yanlış şık olmalıdır:
```python
DOGRU, HATALAR = yargi_sec({
    'A': (False, "Uzaklık mevsimleri belirlemez; Ocak'ta Dünya Güneş'e daha yakındır."),
    'B': (True,  "Eksen eğikliği nedeniyle ışınların geliş açısı yarım kürelere göre değişir."),
    'C': (False, "Ekvator'a eşit uzaklıktaki şehirler aynı tarihte farklı açıyla ışın alabilir."),
    'D': (False, "Dönme hareketi gece–gündüzü oluşturur, mevsimleri değil."),
})                                   # olumsuz kökte: yargi_sec({...}, olumsuz=True)
```
Gerekçeleri çift tırnakla yaz (kesme işaretli sözcükler tek tırnağı bozar). JSON'da kod tek satırlık dizedir; çift tırnaklar `\"` olur.

**c) Hesaba dayalı karşılaştırmalar** (eşit bölmeli kaldıraç, ip parçası sayısı, çaprazlama oranı, eşit ısı) — sympy ile:
```python
o1 = fenotip(caprazla('Mm', 'Mm'))['çekinik']   # 1/4
o2 = fenotip(caprazla('Mm', 'mm'))['çekinik']   # 1/2
II = o2 > o1
```
Hesaplar yalnız doğrulama içindir; soruda bağıntı ya da hesap istenmez.

`sik()`, `uygun()`, `tek()`, `oncul()`, `yargi_sec()`, `caprazla()`, `fenotip()` ve doğrulayıcının denetledikleri `veri-semasi.md`'dedir.

## 7. Kontrol listesi (her bölüm sonunda)

- [ ] `sh.py dogrula` hatasız; uyarılar gözden geçirildi (öncüllü ve olumsuz kök oranları dahil).
- [ ] Her sayfada en az bir görselli soru; yan yana iki soru farklı tür ve farklı kök kalıbında.
- [ ] İkiz soruların kaynakları `kaynaklar.md` ile aynı ve dizindeki kayıtla eşleşiyor.
- [ ] Her aday sorunun `aday_dayanak` alanı dolu.
- [ ] Program sınırı aşılmadı (hesap yok, yalnız bezelye, tek karakter).
- [ ] Bütün sorular `kaynaklar.md`'deki LGS üslup notuna uygun (görsel dili, tanım cümlesi, kök kalıbı).
- [ ] Bağlamlar birbirini tekrar etmiyor (aynı alet/canlı en fazla iki kez).
- [ ] Zorluk bölüm içinde kademeli artıyor; her bölümde en az bir ★★★★ soru var.
