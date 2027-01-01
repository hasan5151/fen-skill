---
name: "muhammed-hoca-fen"
description: Muhammed Hoca Sıfır Hata (@muhammed.hoca_fen_fizik) markasıyla 8. sınıf Fen Bilimleri için LGS tarzı konu fasikülü (A4 PDF, iki sütunlu LGS fen düzeni, çözümlü) ya da açık uçlu yazılı provası ve 9 slaytlık Instagram karuseli + gönderi metni üretir. Kullanıcı bir fen konusu/ünitesi (mevsimler, DNA, kalıtım, basınç, madde ve endüstri, basit makineler, enerji dönüşümleri, elektrik yükleri…) verip "fasikül", "soru fasikülü", "yazılıya hazırlık", "karusel", "yeni nesil soru seti" istediğinde ya da Muhammed Hoca adı geçtiğinde kullan. Video istekleri için değildir (onlar `instagram-reels`).
---

> **Yazılı biçimi:** "Yazılıya hazırlık / yazılı provası" isteniyorsa proje `"format": "yazili"` ile açılır (`sh.py yeni <proje> --format yazili`). Kurallar, şema ve sayfa düzeni `references/yazili-format.md`'dedir; aşağıdaki iş akışı (araştırma, onay, doğrulama, basım, bağımsız kontrol, temizlik) aynen geçerlidir.

# Muhammed Hoca Sıfır Hata — Fen Bilimleri Fasikülü

Bir 8. sınıf fen konusu için **yeni nesil soru fasikülü** (A4 PDF, LGS fen kitapçığı gibi iki sütunlu) ve ondan kesilen **Instagram karuseli** (1080×1350 PNG, 9 slayt) ile **gönderi metni** üretir. Tasarım, soru dili ve çeldirici mantığı sabittir; kapsamı (konu/ünite, sınav, soru sayısı) her seferinde kullanıcı verir.

Çıktılar: `<proje>/cikti/<Konu> Fasikül.pdf`, `<proje>/cikti/karusel/01..09.png`, `<proje>/cikti/gonderi_metni.txt`.

Skill tek başına çalışır: motoru, çizim kütüphanesi, doğrulama yardımcıları, LGS fen soru dizini ve rehberleri kendi klasöründedir. Depodaki `shared/` altyapısını kullanmaz.

## Değişmeyen kurallar

- **Her soru LGS fen tarzındadır: anahtar, ikiz, özgün ve aday.** Türler zorlukta ve kaynağında ayrılır, sunuşta ayrılmaz. Her soru bir deney, model/şema, günlük hayat uygulaması ya da veri üzerinden düşündürür; düz bilgi ("hangi gaz kullanılır?") sorusu yazılmaz. Hedef LGS tarzıdır, bir çıkmış soruya bağlılık değil: ikiz dışındaki sorular tamamen kendi kurgun olabilir. Tarzı öğrenmek için soru yazmadan önce konunun **bütün** çıkmış sorularını açıp okumak zorunludur (`references/lgs-uslup.md`).
- **Kök türleri LGS'deki gibidir.** Fasikülün **%30–45'i I-II-III öncüllüdür** (LGS 2023–2026: %46), **%5–10'u olumsuz köklüdür** (son 4 sınav %5, 2018–2026 %13). Tablolu şıklar ve "__kesinlikle__ / olabilir" kökleri kullanılır; her bölümde en az bir değişken kontrolü / deney tasarımı sorusu vardır. `sh.py dogrula` oranları denetler.
- **Vurgu LGS'deki gibidir.** Kökte "kesinlikle, yanlıştır, olamaz, değildir, sadece, en az/en çok" ve olumsuz ekli yüklemler (sağlayamaz, söylenemez, gözlemlenmez) **altı çizili** yazılır: `__kesinlikle__` (kök zaten kalındır; `**…**` kullanılmaz). Bilgi kutusu kullanılmaz; gereken tanım ya da kural bağlamın ilk cümlesidir.
- **Konu sırası: sonra işlenecek ünitenin bilgisi kullanılmaz.** Fasikül, ünitesi okulda işlendiği anda çözülebilmelidir. Soru yalnız o üniteyi, ondan **önce** işlenen 8. sınıf ünitelerini ve 5–7. sınıf bilgisini kullanır; önceki ünitelerle harmanlanabilir, sonrakilerle asla (ör. Basınç fasikülünde kaldıraç, periyodik sistem, elektroskop yok). LGS'de iki üniteyi birleştiren soru, sonraki ünitenin parçası atılarak ikizlenir. Ünite sırası `references/lgs-uslup.md` §5; `sh.py dogrula` sonraki ünitenin işaretlerini hata sayar.
- **Program sınırları aşılmaz** (`references/meb-arastirma.md` §1): basınç, basit makineler ve ısıda matematiksel bağıntı/hesap yok; kalıtımda yalnız bezelye ve tek karakter; DNA'da nükleotit hesabı yok; denklemler yok.
- **Görseller LGS standardındadır ve asla küçültülmez.** Fen sayfası iki sütunludur: **sütuna en çok ≈ 292 px genişliğinde çizim sığar** (görseller 1,45 kat basılır; yazılar ≥ 12 px ≈ 9,5 pt). Sığmıyorsa görsel ya da yazı küçültülmez; çizim daraltılır ya da soru **tam sayfa** yapılır (`"tam_sayfa": true` → tam genişlik, sayfada tek soru; LGS'deki geniş tablo ve çok panelli sorular gibi). Ayrıntılar `references/gorsel-rehberi.md`.
- **Marka:** `marka.json` (Muhammed Hoca Sıfır Hata, @muhammed.hoca_fen_fizik, ders "FEN BİLİMLERİ", petrol–sarı–mercan paleti). Logo yok; marka yazıyla gösterilir. Rakip yayınların adı, logosu, sloganı ve soru metinleri asla kullanılmaz.
- **Sayfa düzeni LGS fen kitapçığı gibidir** (`"duzen": "fen"`): iki sütun, sayfada 2 soru yan yana, aralarında dikey çizgi; soru metni 11 pt; her çözüm sayfasında soru sırasıyla en çok 4 çözüm (tek sütun); PDF tam A4. Karuselde slaytta 1 soru (büyük yazı) varsayılandır.
- **Basım Remotion ile yapılır** (`motor/`). Remotion çalışmazsa başka bir araca geçmeden önce kullanıcıya sor.
- **Her soru Python ile doğrulanır** (`kontrol` kodu): öncüllü sorularda her öncülün doğruluğu (`oncul`), yargı şıklı sorularda her şıkkın doğru/yanlış gerekçesi (`yargi_sec`), karşılaştırmalarda hesap (`caprazla`, sympy). Doğrulamadan geçmeyen soru basılmaz.
- **Görseller Python ile vektör çizilir** (`scripts/shlib/cizim`, fen nesneleri `fen.py`). Dışarıdan resim, yapay zekâ görseli ya da başkasının çizimi kullanılmaz.
- **Çıkmış soru ikizi:** MEB sorusunun metni, bağlamı ve şekli kopyalanmaz; yalnız düşünme yolu korunur. Kaynağı (yıl, soru no, bağlantı) `kaynaklar.md`'ye ve sorunun `ikiz_kaynak` alanına yazılır. Doğrulanamayan bir kaynak uydurulmaz. 2018 sınavının "Program Dışı" soruları ikiz kaynağı yapılmaz.
- **Biten işte ara dosyaları temizle** (`sh.py temizle`). Teslim dosyalarını ve `sorular/`, `gorseller/`, `proje.json`, `kaynaklar.md` kaynaklarını bırak.

## Kurulum (kendiliğinden)

Kullanıcıdan kurulum komutu istenmez; eksikler ilk kullanımda iner:

- `sh.py`'nin ilk çalışması Python ortamını ve paketleri kurar. İlk komutu tek başına çalıştır (ör. `sh.py arsiv durum`), bitince ötekilere geç.
- `sh.py arsiv goster` istenen kitapçık bilgisayarda yoksa indirir (`~/sifir-hata-arsiv/`, hepsi yaklaşık 110 MB).
- İlk `bas`, motoru `~/muhammed-hoca-motor` klasörüne kurar; sonrakiler motor dosyalarını eşitler.

Gerekenler: Python 3.10+ ve Node.js 22.12+. Bunlar yoksa kullanıcıya söyle. Kitapçık "İNDİRİLEMEDİ" derse çoğu zaman bağlantı sorunudur: bir kez daha dene, yine inmezse kullanıcıya bildir ve PDF'i iste; çıkmış sorular okunmadan soru yazılmaz. İstenirse hepsi önceden kurulur: `sh.py kur`. Skill'in arşive yazdığı dosyalar `fen_` önekini taşır.

## İş akışı

`<skill>` bu SKILL.md'nin klasörü, `<proje>` fasikülün klasörüdür. Komutlar `python <skill>/scripts/sh.py ...` biçimindedir.

1. **Kapsamı al.** Kullanıcı konu/ünite, sınav ve (varsa) soru sayısını verir. Verilmezse varsayılanlar: 100 soru, dağılım 24 anahtar / 22 ikiz / 30 özgün / 24 aday, 4–5 bölüm (alt konulara göre). Bu oranı istenen sayıya göre ölçekle.
2. **Projeyi aç:** `sh.py yeni <proje>`. `proje.json`'u doldur: konu, sınıf, sınav, aday yılı, bölüm başlıkları ve anahtar kelime (konudan türetilen tek büyük harfli kelime: BASINÇ, DNA, KALDIRAÇ, ELEKTRİK). `duzen` "fen", `karusel_slayt_soru` 1 kalır.
   - Bölüm başlıkları program konularını izler (ör. Basınç: Katı Basıncı · Sıvı Basıncı · Gaz Basıncı ve Pascal İlkesi · Basınç Deneyleri).
   - Bölüm soru sayılarını çift seç; her soru sayfasında 2 soru vardır.
3. **Araştır** (`references/meb-arastirma.md`):
   - `sh.py arsiv durum` çalıştır. "YENİ SINAV KONTROLÜ GEREKLİ" demedikçe web'de çıkmış soru arama; arşiv tamdır. (2027: 13 Haziran 2027; o günden önce aranmaz.)
   - Konunun çıkmış sorularını dizinden listele: `sh.py arsiv ara --konu "<ünite ya da alt konu>"`. **Hepsinin** sayfasını ve konunun MEB örnek sorularını `sh.py arsiv goster <yıl> <no>` ile aç, oku ve çöz.
   - `kaynaklar.md`'ye **LGS üslup notu** yaz: görsel dili, veri verme, tanım cümlesi, kurgu, kök kalıpları, şık türleri (`references/lgs-uslup.md` §1, ünite notları §4). Bu not yazılmadan soru yazılmaz.
   - Aday sorular için `sh.py arsiv egilim --konu "<konu>"` ve `sh.py arsiv ara --konu "<konu>" --ornek --deneme`.
   - Kazanımları ve program sınırlarını `meb-arastirma.md` §1'den al; MEB örnek sorularını bul.
   - Hepsini `kaynaklar.md`'ye tablo olarak yaz.
4. **Onay kapısı 1 — plan.** Kullanıcıya kısa bir plan göster:
   - bölümler ve her bölümün soru sayısı, tür dağılımı, kök türleri (öncüllü/olumsuz sayısı),
   - LGS üslup notunun özeti,
   - ikiz sorulara karşılık gelen çıkmış sorular (yıl ve soru no),
   - aday soruların dayanağı (eğilim, MEB örnek soruları),
   - önerilen anahtar kelime.
5. **İlk bölümün ilk iki sayfasını yaz** (4 soru), doğrula, derle ve bas. Kullanıcıya göster (**onay kapısı 2**): karusel görünümü (`sh.py bas <proje> --hedef karusel --sayfalar 2`) ve fasikül sayfaları (`--hedef fasikul --sayfalar 3,4 --onizleme`). Kullanıcı tercih ederse iki onay kapısı tek soruda birleştirilir.
6. **Kalan soruları bölüm bölüm yaz.** Her bölümü `sorular/bolumN.json` dosyasına yaz ve her bölümden sonra `sh.py dogrula <proje>` çalıştır. Soru yazımı için `references/soru-yazim-rehberi.md`, veri biçimi için `references/veri-semasi.md` belirleyicidir.
7. **Görselleri çiz.** Hazır nesne varsa `gorsel.cizim`'i, yoksa `gorseller/sNNN.py` betiğini kullan (`references/gorsel-rehberi.md`). `sh.py derle <proje>` sütuna sığmayan görselleri uyarır; `sh.py bas <proje> --hedef gorseller` ile hepsini toplu bas ve `cikti/onizleme/gorseller_*.jpeg` dosyalarına bak.
8. **Hepsini bas:** `sh.py hepsi <proje> --onizleme` (bellek darsa fasikülü `--hedef fasikul --sayfalar …` ile parça parça, karuseli `--hedef karusel` ile ayrı bas). Sonra:
   - `cikti/rapor.json`'daki her uyarıyı düzelt: `[GORSEL]` görsel küçülmüş demektir; görseli küçültme, çizimi daralt ya da soruyu tam sayfa yap. `[TASMA]` görülürse metni sadeleştir ya da soruyu tam sayfa yap. Tam sayfa soruların öncesinde ve sonrasında sorular çift kalsın.
   - Karusel PNG'lerinin hepsine ve fasikülün tüm soru sayfası önizlemelerine bak: taşma, üst üste binme, okunmayan etiket, hatalı Türkçe karakter, sütun çizgisine değen görsel kalmamalı.
9. **Bağımsız kontrol.** Alt ajan aracın varsa, her bölümden en az 3 soruyu cevabı görmeyen ayrı bir ajana çözdür ve sonuçları cevap anahtarıyla karşılaştır. Uyuşmazlık varsa soruyu düzelt (kavramsal sorularda belirsiz yargı en sık nedendir).
10. **Teslim et ve temizle.** PDF'i, karusel PNG'lerini ve `gonderi_metni.txt`'yi kullanıcıya ver, sonra `sh.py temizle <proje>` çalıştır.

Kullanıcı yalnız karusel ya da yalnız birkaç soru isterse aynı akışı küçük ölçekte uygula. Karusel her zaman fasikülün sorularından kesilir: slaytta 1 soru ise en az 5 soru, slaytta 2 soru ise en az 5 dolu soru sayfası (10 soru) gerekir.

## Komutlar

| Komut | İş |
|---|---|
| `sh.py kur` | Motoru kurar/günceller, Python paketlerini denetler |
| `sh.py yeni <proje> [--format yazili]` | `proje.json`, `kaynaklar.md`, `sorular/`, `gorseller/` iskeleti |
| `sh.py dogrula <proje>` | Şema + kontrol kodları + işaretleme + dağılım + kök türü oranları |
| `sh.py derle <proje>` | Görselleri çizer (sütun genişliğini denetler), sayfa/karusel planını ve `build/veri.json`'u yazar |
| `sh.py bas <proje> [--hedef karusel\|fasikul\|gorseller] [--sayfalar 2,5] [--onizleme]` | Remotion ile basar; fasikül sayfalarını tek PDF'te birleştirir |
| `sh.py hepsi <proje> [--onizleme]` | dogrula + derle + bas |
| `sh.py temizle <proje>` | `build/`, sayfa PDF'leri, önizlemeler ve raporu siler |
| `sh.py arsiv durum` | Arşiv durumu, Haziran kuralı |
| `sh.py arsiv tarih <yıl> <YYYY-AA-GG>` | Açıklanan sınav tarihini kaydeder |
| `sh.py arsiv ara --konu "<konu>" [--yil 2025] [--kelime deney] [--sadece-ana] [--ornek] [--deneme]` | Fen dizininde arar (ünite › alt konu, düşünme yolu, tuzak, öncüllü/olumsuz işareti, sayfa, cevap) |
| `sh.py arsiv goster <yıl ya da kimlik> <no>` | Sorunun kitapçık sayfasını PNG yapar (ör. `2025 4`, örnek `2024-2025_2 6`) |
| `sh.py arsiv ozet` | Ünite × yıl soru sayısı tablosu |
| `sh.py arsiv indir [--yil 2025]` | Eksik kitapçıkları indirir |
| `sh.py arsiv ekle <yıl> <bağlantı> [--pdf dosya]` | Yeni yılın kitapçığını ekler; fen sayfalarını ve fen cevap anahtarını bulur, boş dizin kayıtları açar |
| `sh.py arsiv dogrula` | Dizin kayıtlarını ve cevap anahtarı uyumunu denetler |
| `sh.py arsiv egilim [--konu "<konu>"]` | Ünite payları, kök türleri (öncüllü/olumsuz), alt konular, görsel türleri, örnek soruların dağılımı |
| `sh.py arsiv ornek-ekle <eğitim yılı> <sıra> [--url U \| --pdf F] [--tarih T]` | MEB örnek soru kitapçığı ekler (10 fen sorusu) |
| `sh.py arsiv ornek-kontrol` | Sonuçsuz örnek soru aramasını kaydeder |
| `sh.py arsiv deneme-ekle <sezon> <no> [--url U \| --pdf F] [--tarih T]` | MEBİ denemesi ekler (20 fen sorusu) |
| `sh.py arsiv deneme-takvim <sezon> <başlangıç..bitiş>,<...>` | Deneme takvimini kaydeder |
| `sh.py arsiv deneme-kontrol` | Sonuçsuz deneme aramasını kaydeder |

Ortam değişkenleri: `MUHAMMED_HOCA_MOTOR` (motor klasörü, varsayılan `~/muhammed-hoca-motor`), `REMOTION_TARAYICI` (hazır bir Chrome yolu), `SIFIR_HATA_ARSIV` (kitapçık arşivi, varsayılan `~/sifir-hata-arsiv`).

Skill'deki `arsiv/` verisi salt okunurdur ve **fen** dizinidir (180 LGS + 90 örnek fen sorusu). Sonradan eklenen yıllar bilgisayardaki arşiv klasörüne `fen_ek_*.json` olarak yazılır; skill güncellense de kaybolmaz.

Karuselin soru slaytında kaç soru olacağını `"karusel_slayt_soru"` belirler: `1` (fen varsayılanı) her slayta tek soruyu büyük yazıyla koyar; `2` fasikül sayfasının (iki sütun) küçültülmüş hâlidir. Elle seçim: slaytta 1 soru iken `"karusel_sorular": [2, 7, 11, 16, 20]`, 2 soru iken `"karusel_sayfalari": [3, 5, 9, 13, 17]`. Hashtag'leri değiştirmek için `"hashtagler": [...]`.

## Karusel düzeni (sabit)

1 kapak · 2 soru · 3 soru · 4 çözüm (3'ün) · 5 soru · 6 soru · 7 çözüm (6'nın) · 8 soru · 9 "PDF'ini al" slaytı.

Soru slaytları farklı bölümlerden ve tür çeşitliliği en yüksek sorulardan otomatik seçilir. Çözüm slaytı, önceki soru slaytının çözümlerini slaytı dolduracak boyutta gösterir.

Fasikülde sorular sayfada yan yana durur (solda n, sağda n+1). Her bölümün çözümleri, bölümün soru sayfalarından sonra soru sırasıyla gelir (sayfada en çok 4 çözüm).

## Örnek

`ornek/` klasörü 20 soruluk eksiksiz bir projedir (Basınç; 4 bölüm, 4 türün hepsi, öncüllü, olumsuz köklü, tablolu şıklı ve tam sayfa sorular, hazır fen çizimleri ve özel betik). Yeni bir proje yazmadan önce `ornek/sorular/bolum2.json` ile `ornek/gorseller/` dosyalarını oku; JSON alanlarının ayrıntı düzeyi bunlar gibi olmalı. Sunuşun ölçüsü örnek proje değil, konunun gerçek LGS sorularıdır (`references/lgs-uslup.md`).

## Referanslar

- `references/lgs-uslup.md`: LGS fen sunuşu, sayısal gözlemler (öncüllü/olumsuz oranları, ünite payları), kök kalıpları, şık türleri, vurgu, **yedi ünitenin notları** (kurgular, görseller, yanılgılar). **Soru yazmadan önce oku.**
- `references/soru-yazim-rehberi.md`: Dört tür, kök türü dağılımı, öncüllü soru biçimi, kavram yanılgısına dayalı çeldiriciler, çözüm ve Sıfır Hata Notu, kontrol kodu biçimleri. **Soru yazmadan önce oku.**
- `references/veri-semasi.md`: `proje.json` ve soru JSON alanları (`sik_basliklari`, öncül şıkları), metin işaretlemesi (alt simge), `kontrol` API'si (`oncul`, `yargi_sec`, `caprazla`, `fenotip`).
- `references/gorsel-rehberi.md`: Sütun genişliği sınırı, fen nesneleri ve imzaları, LGS ölçüleri, özel betik şablonu.
- `references/meb-arastirma.md`: Kazanımlar ve program sınırları, fen arşivi ve Haziran kuralı, MEB örnek soruları, MEBİ denemeleri.
- `references/tasarim-sistemi.md`: Marka, renkler, fontlar, fen düzeni ölçüleri.
- `references/yazili-format.md`: Açık uçlu yazılı provası biçimi.
- `arsiv/lgs_dizin.json`, `arsiv/lgs_kaynaklar.json`: 2018–2026 LGS fen soru dizini (180 soru) ve kitapçık bağlantıları, fen cevap anahtarları.
- `arsiv/ornek_dizin.json`, `arsiv/ornek_kaynaklar.json`: MEB örnek soru kitapçıklarının fen dizini (9 kitapçık, 90 soru).
- `arsiv/deneme_dizin.json`, `arsiv/deneme_kaynaklar.json`: MEBİ LGS denemeleri — 2026-2027 takvimi (PDF'ler arşivde yok).
