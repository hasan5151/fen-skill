# LGS fen üslubu — bütün soru türleri için zorunlu

Fasikülün **her** sorusu LGS fen bilimleri tarzındadır: anahtar, ikiz, özgün ve aday. Türler zorlukta ve kaynağında ayrılır, **sunuşta ayrılmaz**. Anahtar soru da LGS'nin görsel dilini, veri verme biçimini ve kök kalıbını kullanır; yalnız en sade hâlidir. "Fotosentezde hangi gaz kullanılır?" gibi düz bilgi sorusu yazılmaz: her soru bir durum, deney, model ya da veri üzerinden düşündürür.

**Hedef tarzdır, bir çıkmış soruya bağlılık değil.** İkiz dışındaki sorular (anahtar, özgün, aday) tamamen kendi kurgun olabilir. Ölçü şudur: bu soru LGS kitapçığında dursa yadırganmaz mı? Çıkmış sorular tarzı öğrendiğin ölçüdür; her soruyu türetmek için bir kalıp değildir.

Aşağıdaki sayılar arşivdeki 180 LGS fen sorusunun (2018–2026) ve 90 MEB örnek fen sorusunun tek tek okunmasıyla çıkarılmıştır (`arsiv/lgs_dizin.json`, `ornek_dizin.json`).

## 1. Yazmadan önce: konunun gerçek sorularını aç (her fasikülde, bir kez)

1. `sh.py arsiv ara --konu "<ünite ya da alt konu>"` ile konunun bütün çıkmış sorularını listele (ör. `--konu basınç`, `--konu kalıtım`, `--konu "F.8.6"`). Alt konu adı da aranır.
2. **Hepsinin** sayfasını `sh.py arsiv goster <yıl> <no>` ile aç ve oku; yalnız ikiz yazacakların değil. Aynısını konunun MEB örnek soruları için yap (`--ornek`).
3. `kaynaklar.md`'ye **"LGS üslup notu"** bölümü yaz. En az şunları kaydet:
   - görsel dili: hangi şekiller (deney düzeneği, model, şema, tablo, grafik), nasıl adlandırılıyor (Şekil I, 1. düzenek, I. aşama),
   - veri verme: hangi bilgi görselde, hangisi metinde (deney adımları, gözlem cümlesi, koşul listesi),
   - bağlamın ilk cümlesi: kavramın tanımı ya da kuralı veriliyor mu ("Sıvı basıncı derinlikle artar."),
   - kurgu: bilimsel süreç (hipotez, değişken, kontrol grubu), model yorumu, günlük hayat uygulaması,
   - kök kalıpları: "hangileri doğrudur?" (öncüllü), "__kesinlikle__", "olabilir", olumsuz kökler,
   - şık türleri: öncül birleşimleri, uzun yargı cümleleri, tablolu şıklar, şekilli şıklar.
4. Plan onayında (onay kapısı 1) bu notun özetini göster.

## 2. Kaynak alanları

| Tür | Alan | Durum |
|---|---|---|
| ikiz | `ikiz_kaynak` | Zorunlu: çıkmış sorunun yılı, numarası, düşünme yolu. |
| aday | `aday_dayanak` | Önerilir: eğilim ve MEB örnek/deneme sorusu. |
| anahtar, özgün | `dayanak` | **İsteğe bağlı.** Soru belirli bir çıkmış sorunun sunuşundan ya da düşünme yolundan geliyorsa yaz (ör. "2025-08: yoğunluğun etkisi için derinliği sabit tutma"); kendi kurgunsa boş bırak. |

`dayanak` basılmaz ve boşsa uyarı verilmez. Kullanıcı bir sorunun neye dayandığını sorarsa dürüst cevap ver: kendi kurgunsa öyle söyle. Dayanak uydurulmaz: yalnız açıp okuduğun sorular yazılır.

## 3. Genel LGS fen sunuşu

### Sayfa ve uzunluk
- LGS fen kitapçığı **iki sütunludur**: sayfada iki soru yan yana durur, aralarında dikey çizgi vardır. Geniş tablo (2025-10: 12 aylık sıcaklık tablosu), üç panelli uygulama (2026-11, 2026-14) ya da yan yana dört deney görseli olan soru **tam genişlikte, sayfada tek başına** durur. Fasikülde de öyle: `"tam_sayfa": true`.
- Bir sütun ≈ 82 mm'dir. Görseller sütun genişliğine sığacak biçimde çizilir (≤ 290 px; `gorsel-rehberi.md`).
- Bağlam 2–6 cümle olabilir; fen soruları matematikten uzundur. Deney adımları sırayla anlatılır ("Önce …, sonra …, daha sonra …").

### Bağlam türleri (sıklık sırasıyla)
1. **Deney / etkinlik:** "Bir deneyde …", "… ile ilgili bir etkinlikte …", "Bir öğrenci … hazırlıyor." Düzenek görselle verilir; gözlem cümlesi metindedir ("… gözlemleniyor.").
2. **Model / şema yorumu:** DNA modeli, besin ağı, karbon/azot döngüsü şeması, periyodik tablo kesiti, Dünya–Güneş konumu, tanecik modeli.
3. **Günlük hayat ve teknoloji uygulaması:** çamura batan traktör (makara), fotokopi makinesi, elektrostatik hava temizleyici, güneş paneli temizleme (elektrik yükü), sıcak su torbası (ısı), mandalinaya su püskürtme (hâl değişimi), balıkçı teknesi (çıkrık).
4. **Bilimsel süreç:** hipotez, bağımlı/bağımsız/kontrol edilen değişken, kontrol grubu, "bu karar hangi veriye dayanır?". Neredeyse her sınavda 2–4 soru (2025-8, 2024-10/11/19, 2023-16/19, 2022-6/10, 2021-13/19, 2020-13/16, 2019-3/18).

### Bilgi verme
- **Bilgi kutusu yoktur.** Gereken kural ya da tanım bağlamın **ilk cümlesidir**: "Basınç, birim yüzeye etki eden dik kuvvet olarak tanımlanır." (2019-10), "Sıvı basıncı derinlikle artar." (2020-15), "Elektriksel yük cinsleri farklı olan cisimler … birbirlerini çeker." (2019-8), "Hava olayları … İklim ise …" (2023-11). Bu yüzden fen fasikülünde `bilgi` alanı kullanılmaz.
- Formül ve hesap verilmez; program da girmez (P = F/A, Q = m·c·Δt, kaldıraç bağıntısı "matematiksel bağıntılara girilmez"). Sayısal veriler **karşılaştırma** içindir: eşit bölmeler, "6 Pa / 3 Pa", tablo değerleri, öz ısı tablosu, eşit süreler.
- Belirsizlik bilerek bırakılır ve kök onu sorar: "hangisi __kesinlikle__ doğrudur?", "hangileri doğru __olabilir__?", "kesin olarak belirlenebilmesi için hangisinin bilinmesi yeterlidir?".
- "… önemsenmemektedir" cümleleri koşul olarak yazılır: "Sürtünmeler ve ipin ağırlığı önemsenmemektedir.", "Isı alışverişinin sadece … arasında olduğu kabul ediliyor."

### Kök kalıpları
| Kalıp | Örnek | Not |
|---|---|---|
| Öncüllü | "Buna göre, I. …, II. …, III. … yargılarından hangileri doğrudur?" | **Son 4 sınavda 80 sorudan 37'si (%46).** 2018–2022'de 100'de 12. |
| Kesinlik | "… aşağıdakilerden hangisi __kesinlikle__ doğrudur?" / "… __kesinlikle__ belirlenebilir?" | Belirsiz veriyle doğru şık tek kesin olandır. |
| Olabilirlik | "… hangileri doğru __olabilir__?" / "… hangisi gibi olabilir?" | Birden çok durum mümkündür. |
| Olumsuz | "… hangisi __yanlıştır__?" / "… destek __sağlayamaz__?" / "… __olamaz__?" / "… __söylenemez__?" | 2018–2026: 180'de 24 (%13); son 4 sınav: 80'de 4 (%5). |
| Deney tasarımı | "… hangisi gibi olmalıdır?" / "… hangileri kullanılmalıdır?" / "… için hangisinin yapılması yeterlidir?" | Değişken kontrolü. |
| Veri–karar | "Bu karar aşağıdaki verilerin hangisinden yararlanılarak verilmiştir?" | 2025-10, 2026-4. |
| Açıklama | "… aşağıdakilerin hangisiyle açıklanır?" | 2026-3, 2022-11, 2019-9. |

### Şık türleri
- **Öncül birleşimleri** (iki sütun): `Yalnız I`, `Yalnız II`, `I ve II`, `I ve III`, `II ve III`, `I, II ve III` içinden dördü. Dört öncüllü (I–IV) sorular da vardır (2022-1, 2022-10, 2018-7).
- **Uzun yargı cümleleri** (tek sütun, her biri bir kavram yanılgısını sınar).
- **Tablolu şıklar:** başlıklı iki-üç sütun (2026-12 "Kuvvetin Yönü / Kuvvetin Büyüklüğü", 2026-18 "K / L / M çözeltisinin pH değeri", 2023-14 "I. bardaktaki / II. bardaktaki", 2022-6) → `sik_basliklari`.
- **Şekilli şıklar:** dört düzenek, dört model ya da dört grafik (2024-5 ekoloji piramidi, 2024-10, 2024-11, 2026-5, 2020-14). Her şık tam boyutta çizilir, 2 × 2 dizilir, soru tam sayfa yapılır.
- Harf/numara şıkları ("A) K B) L …", "A) 1 B) 2 …") görsel üzerindeki etiketleri sorar.

## 3a. Görsel standardı

Kullanılan her görsel LGS fen görsel dilindedir: deney düzenekleri ve aletler gerçekçi ve renkli, etiketli ("Cam kap", "Basınçölçer", "Yer (yatay)"); birden çok görsel "Şekil I / Şekil II", "1. düzenek / 2. düzenek", "I. aşama / II. aşama" diye adlandırılır. Grafiklerde eksen adları zorunludur; fen grafiklerinde "Grafik:" başlığı **zorunlu değildir** (çoğunda yoktur), değerler eksende yalnız gerekenler yazılarak verilir; bazı grafiklerde hiç sayı yoktur (2025-7 CO₂ grafiği, 2026-9 iz derinliği). Ölçüler ve küçültme yasağı `gorsel-rehberi.md` "LGS standardı" bölümündedir. Sütuna sığmayan soru tam sayfa yapılır; görsel küçültülmez.

## 3b. Vurgu (altı çizili) ve olumsuz kök

LGS fen kitapçıklarında vurgu **altı çizilerek** yapılır; kök zaten kalındır. Doğrulanmış örnekler (sayfa görüntülerinden): "__kesinlikle__ doğrudur" (2026-1), "hangisi __yanlıştır__?" (2026-6), "destek __sağlayamaz__?" (2025-4). Ayrıca "__olamaz__", "__değildir__", "__söylenemez__", "__verilemez__", "__kabul edilemez__", "__görülmez__", "__sadece__", "__en az__/__en çok__".

Kurallar:
- İşaretleme `__…__`'dir. Kökte `**…**` kullanılmaz (`sh.py dogrula` uyarır). Olumsuz ekli yüklemler (-amaz/-emez, -maz/-mez) ve "yanlıştır" otomatik denetlenir.
- **Olumsuz kök oranı:** fasikülde **%5–10** (100 soruda 5–10). Olumsuz kökte doğru şık koşulu sağlamayan tek yargıdır; diğer üç şık doğru yargılardır ve `hatalar` alanı neden doğru olduklarını değil, öğrencinin neden onları seçebileceğini söyler.
- **Öncüllü oran:** fasikülde **%30–45**. `sh.py dogrula` iki oranı da denetler.
- Bağlamda kritik koşulun altı çizilebilir (`__sadece__ sıvı ve ısıtıcı arasında`), sayılar ve sonuç cümleleri kalın yazılmaz.

## 4. Ünite notları

Yeni bir konuyu yazarken bu bölümden ilgili notu `kaynaklar.md`'deki üslup notuna aktar ve konunun sorularını açarak genişlet. Ünite payları her yıl çok kararlıdır (2024–2026, kapsamı daraltılmamış yıllar): **Madde ve Endüstri 5, Enerji Dönüşümleri 4, DNA ve Genetik Kod 3–4, Elektrik Yükleri 2–3, Basınç 2, Basit Makineler 2, Mevsimler ve İklim 1.** 2020 ve 2023 sınavları yalnız 1. dönem ünitelerinden (F.8.1–F.8.4) yapıldı.

### F.8.1 Mevsimler ve İklim — 13 soru
- Kurgular: Dünya–Güneş konumundan mevsim (2023-9, örnek 2025-2026_1-01); öğle gölge boyundan konum (2023-10, örnek 2024-2025_3-01, 2025-2026_3-01); 21 Haziran / 21 Aralık'ta birim yüzeye düşen enerji (2026-8, 2020-12); aylık sıcaklık tablosundan yarım küre (2025-10, 2019-13); kış uykusu/olay takviminden yarım küre (örnek 2023-2024_3-01); iklim–hava olayı ayrımı (2023-11, 2021-11, 2020-9).
- Görseller: yerküre kesiti ve paralel ışınlar (`dunya_gunes`), yörünge konumları (`yorunge`), sıcaklık tablosu, gölge boyu sütun grafiği (sayısız).
- Yanılgılar: mevsimleri Güneş'e uzaklıkla açıklamak; Ekvator'a eşit uzaklıktaki şehirlerin her tarihte eşit enerji aldığını sanmak; aynı anda iki yarım kürede aynı mevsim; bir yılın hava olayını iklim saymak.

### F.8.2 DNA ve Genetik Kod — 41 soru (en geniş ünite)
- Alt konular: DNA modeli ve eşlenme (2026-1, 2025-1, 2023-3, 2022-1, 2021-1, 2020-1/3), kalıtım/çaprazlama (her yıl 1–2: 2026-2, 2025-2, 2024-2, 2023-1/4, 2022-2, 2021-2/3), mutasyon–modifikasyon (2026-3, 2024-4, 2023-5/6, 2021-4, 2020-5/6), adaptasyon (2025-3, 2023-8, 2022-3, 2020-7, 2019-7), biyoteknoloji (2024-3, 2023-7, 2022-4, 2021-5, 2020-8).
- Program sınırları: çaprazlamalarda **yalnız bezelye** karakterleri ve **tek karakter**; nükleotit sayısı/eşlenme hesabı yok; bağ adları yok.
- Kurgular: iki kuşaklı çaprazlamada ebeveyn genotipini sonuçtan bulma; "kesinlikle doğrudur" ile hangi genotipin belirlenebildiği; modifikasyonu doğrulayan deney (aynı bireyden yavru/dal başka ortamda); klon bireyin çekirdeği; gen aktarımının kalıtsal olması.
- Görseller: renkli baz merdiveni (`dna_modeli`), sembollü nükleotit (`nukleotit`), çaprazlama şeması (`akis_semasi`), Punnett karesi (`punnett`; LGS'de nadir, çözümde kullan), aşama şemaları.
- Yanılgılar: çevrenin mutasyona yol açtığını sanmak; modifikasyonu kalıtsal saymak; melezi saf döl sanmak; eşlenmede yeni DNA'nın eski iplik içermediğini sanmak; adaptasyonun bireyin isteğiyle oluştuğunu sanmak.

### F.8.3 Basınç — 22 soru (katı 11, sıvı 11)
- Kurgular: kum/sünger iz derinliğiyle katı basıncı (2026-9, 2025-9, 2023-12/13, 2021-13, 2020-11/13/16); deney tasarımında değişken kontrolü (2024-10/11, 2023-16, 2022-10, 2025-8); derinlik–basınç ve günlük hayat (2026-10, 2023-14/15, 2022-11, 2020-15).
- Program sınırı: **matematiksel bağıntı yok**; basınç değerleri yalnız karşılaştırma için (6 Pa, 3 Pa); gaz basıncının değişkenleri yok.
- Görseller: zemindeki bloklar (`katilar`), sıvı kapları ve basınçölçerler (`sivi_kaplari`), iz derinliği sütun grafiği (sayısız; `lgs_sutun(..., zemin="isaretli", isaretler=[])`).
- Yanılgılar: basıncı yalnız ağırlığa bağlamak; sıvı basıncını sıvı miktarına/kap şekline bağlamak; Pascal ilkesiyle derinlik etkisini karıştırmak; iki değişkeni birlikte değiştiren düzeneği seçmek.

### F.8.4 Madde ve Endüstri — 44 soru (en çok soru)
- Alt konular: periyodik sistem (her yıl 1: desenli tablo, sembollü hücreler), fiziksel–kimyasal değişim ve kimyasal tepkime (her yıl 1–2), asitler ve bazlar (her yıl 1: ayraç renkleri, pH), maddenin ısıyla etkileşimi (her yıl 2: ısı alışverişi, hâl değişimi grafiği).
- Program sınırı: Q = m·c·Δt yok; hâl değişiminde hesap yok; element özelliklerine girilmez, soy gazlar vurgulanır.
- Kurgular: desenli periyodik tabloda grup/periyot/sınıf yargıları; deney gözleminden değişim türü; ayraç tablosundan asit/baz ve pH aralığı; eşit ısı/eşit süre verilerinden kütle–öz ısı karşılaştırması; sıcaklık–zaman grafiğinde kütle artınca ne değişir.
- Görseller: desenli periyodik tablo (`periyodik_tablo`), deney tüpü/beher/ısıtıcı (`deney_tupu`, `beher`, `isitici`), ayraç tablosu (`tablo`), pH cetveli (`ph_cetveli`), sıcaklık–zaman grafiği (`zaman_grafigi`).
- Yanılgılar: renk değişimini her zaman kimyasal saymak; çözünmeyi kimyasal değişim sanmak; kimyasal tepkimede atom türünün değiştiğini sanmak; erime sıcaklığının kütleyle değiştiğini sanmak; öz ısısı büyük maddenin daha çok ısındığını sanmak; aynı renk = aynı tür (farklı ayraçlarda).

### F.8.5 Basit Makineler — 14 soru
- Kurgular: makara düzenekleri (2026-11 traktör, 2024-13, 2021-15, örnek gergi sistemi); kaldıraçta destek/yük/kuvvet yeri (2026-12, 2024-12, 2022-13, 2021-14); çıkrıkta kol ve silindir yarıçapı (2025-12, 2022-12, örnek tornavida); eğik düzlemde boy–yükseklik (2025-11, 2018-8).
- Program sınırı: matematiksel bağıntı yok; **işten kazanç yoktur**; dişli, vida, kasnak ayrıntısız. Karşılaştırmalar eşit bölmeli çubuk ve ip parçası sayısıyla yapılır.
- Görseller: `kaldirac`, `makara_sistemi`, `egik_duzlem`, `cikrik`, `disliler`.
- Yanılgılar: sabit makaranın kuvvet kazancı sağladığını sanmak; uzun eğik düzlemde kuvvetin hep azaldığını (eğim aynıysa değişmez) unutmak; çubuğun kola dik değil eksene paralel takıldığında kolu uzatmadığını görmemek; basit makinenin işten kazandırdığını sanmak.

### F.8.6 Enerji Dönüşümleri ve Çevre Bilimi — 26 soru
- Alt konular: besin zinciri/ağı ve ekoloji piramidi (2026-4, 2025-4, 2024-5, 2022-5, 2021-6, 2019-1), fotosentez ve solunum deneyleri (2026-5, 2025-5, 2024-6, 2022-6, 2021-7, 2019-3, 2018-4), madde döngüleri ve çevre sorunları (karbon 2026-6, 2022-7; azot 2025-6, 2024-7, 2021-8, 2019-4; CO₂ grafiği 2025-7; küresel ısınma 2024-8), sürdürülebilirlik (geri dönüşüm 2026-7, ekolojik ayak izi 2022-8, su 2019-5).
- Program sınırı: fotosentez/solunum denklemleri yok; ışık rengi, CO₂, su, ışık şiddeti, sıcaklık etkenleri; bitkiler gece ve gündüz solunum yapar; piramitte enerji, vücut büyüklüğü, birey sayısı, biyolojik birikim.
- Görseller: `besin_agi`, `ekoloji_piramidi`, `akis_semasi` (döngüler, numaralı oklar), cam fanus–bitki–ışık düzenekleri (`cam_fanus`, `bitki`, `isik_kaynagi`), çizgi grafiği.
- Yanılgılar: enerjinin üst basamaklara doğru arttığını sanmak; ayrıştırıcıların CO₂'yi azalttığını sanmak; solunumda oksijen verildiğini sanmak; yeniden kullanımı geri dönüşüm saymak; azot gazının bitkilerce doğrudan kullanıldığını sanmak.

### F.8.7 Elektrik Yükleri ve Elektrik Enerjisi — 16 soru
- Kurgular: itme–çekme gözlemlerinden yük durumları (2025-14, 2022-15, 2019-8, örnekler); dokunma ve etki ile elektriklenme (2026-13, örnek 2025-2026_1-10); topraklama (2026-14, 2018-11); teknoloji uygulamaları (fotokopi 2026-15, hava temizleyici 2025-13, güneş paneli 2024-15, tüplü televizyon 2022-14, boyama 2019-9); elektroskop (2019-12, 2018-13); enerji dönüşümü modelleri (2025-15).
- Program vurgusu: **nötr cisim yüksüz değildir** (+ ve − eşit); çekme hem zıt yükle hem yüklü–nötr arasında olur; itme yalnız aynı yükle.
- Görseller: `yuklu_kureler` (iple asılı / yalıtkan saplı, temas eden), `yuklu_cubuk`, `elektroskop`, cihaz şemaları (`akis_semasi` + betik).
- Yanılgılar: her çekmeyi zıt yük sanmak; etki ile yüklenmede iki kürenin de çubukla aynı yükü aldığını sanmak; pozitif yüklerin hareket ettiğini sanmak; kapları birbirine bağlamayı topraklama saymak.


## 5. Konu sırası — sonra işlenecek ünite sorulmaz

Fasikül, ünitesi okulda işlendiği hafta kullanılır. Her soru **yalnız o ünitenin ve ondan önce işlenen ünitelerin** bilgisiyle çözülebilmelidir. Önceki ünitelerle harmanlamak serbesttir; sonraki bir ünitenin kavramı soruda, öncüllerde, çözümde ve Sıfır Hata Notunda geçmez.

**8. sınıf Fen Bilimleri ünite sırası** (MEB 2018 programı; 2026-2027'de 8. sınıfta bu program uygulanır):

| Sıra | Ünite | Sonraki fasiküllerde kullanılmayan işaretler |
|---|---|---|
| 1 | Mevsimler ve İklim (F.8.1) | — |
| 2 | DNA ve Genetik Kod (F.8.2) | DNA, nükleotit, kromozom, mutasyon, modifikasyon, adaptasyon, kalıtım, çaprazlama, biyoteknoloji |
| 3 | Basınç (F.8.3) | katı/sıvı/gaz basıncı, açık hava basıncı (Mevsimler'deki yüksek/alçak basınç alanları serbesttir) |
| 4 | Madde ve Endüstri (F.8.4) | periyodik sistem, metal/ametal/yarı metal, asit, baz, pH, turnusol, kimyasal tepkime, öz ısı, erime/buharlaşma ısısı |
| 5 | Basit Makineler (F.8.5) | kaldıraç, makara, palanga, eğik düzlem, çıkrık |
| 6 | Enerji Dönüşümleri ve Çevre Bilimi (F.8.6) | fotosentez, solunum türleri, besin zinciri, madde döngüleri, sürdürülebilirlik, geri dönüşüm |
| 7 | Elektrik Yükleri ve Elektrik Enerjisi (F.8.7) | yüklenme, elektroskop, topraklama, paratoner, santraller |

- **Her zaman serbest (5–7. sınıf):** hücre, mitoz ve mayoz, kuvvet ve enerji (kinetik/potansiyel), ışık, maddenin hâlleri, ısı ve sıcaklık, saf madde ve karışım, elektrik devreleri, Güneş sistemi.
- **İkiz kuralı:** LGS sorusu sonraki bir üniteyi de kullanıyorsa düşünme yolu korunur, sonraki ünitenin parçası atılır ya da önceki bilgiyle söylenir; uyarlama `ikiz_kaynak.dusunme_yolu`'na ve `kaynaklar.md`'ye yazılır.
- **Denetim:** `sh.py dogrula`, `scripts/shlib/konu_sirasi.py`'deki işaretleri arar ve sonraki üniteye ait görüneni **hata** sayar. Konu `proje.json` `konu` alanından bulunur; bulunamazsa `"son_unite": "Basınç"` yazılır. Karma/deneme fasikülünde `"izinli_uniteler": [...]`; tek soruda yanlış alarmda `"konu_sirasi_onay": "<gerekçe>"`. İşaret listesi tam değildir: yazarken tabloya bakarak kendin de denetle.
\n