# MEB kaynak araştırması (Fen Bilimleri)

Amaç: konunun **kazanımlarını**, **çıkmış LGS fen sorularını** (ikizler için; yerel arşivden), **MEB örnek fen sorularını** ve **MEBİ denemelerini** (aday sorular için) bulmak ve `kaynaklar.md`'ye kaydetmek. Bulunamayan bilgi uydurulmaz.

## 1. Kazanımlar ve program sınırları

8. sınıf, 2026-2027'de hâlâ **Fen Bilimleri Dersi Öğretim Programı (2018)**'na tabidir (Türkiye Yüzyılı Maarif Modeli 8. sınıfa kademeli geçişte sonra gelir; her yeni eğitim yılında `tymm.meb.gov.tr`'den kontrol et ve değiştiyse bu dosyayı güncelle). Program PDF'i: `https://mufredat.meb.gov.tr/Dosyalar/201812312311937-FEN%20B%C4%B0L%C4%B0MLER%C4%B0%20%C3%96%C4%9ERET%C4%B0M%20PROGRAMI2018.pdf` (bu ağdan curl ile iner; 8. sınıf s. 47–56).

| Ünite | Konular (kazanım kodları) |
|---|---|
| F.8.1 Mevsimler ve İklim | F.8.1.1 Mevsimlerin Oluşumu · F.8.1.2 İklim ve Hava Hareketleri |
| F.8.2 DNA ve Genetik Kod | F.8.2.1 DNA ve Genetik Kod · F.8.2.2 Kalıtım · F.8.2.3 Mutasyon ve Modifikasyon · F.8.2.4 Adaptasyon · F.8.2.5 Biyoteknoloji |
| F.8.3 Basınç | F.8.3.1 Basınç (katı, sıvı, gaz; günlük hayat uygulamaları) |
| F.8.4 Madde ve Endüstri | F.8.4.1 Periyodik Sistem · F.8.4.2 Fiziksel ve Kimyasal Değişimler · F.8.4.3 Kimyasal Tepkimeler · F.8.4.4 Asitler ve Bazlar · F.8.4.5 Maddenin Isı ile Etkileşimi · F.8.4.6 Türkiye'de Kimya Endüstrisi |
| F.8.5 Basit Makineler | F.8.5.1 Basit Makineler |
| F.8.6 Enerji Dönüşümleri ve Çevre Bilimi | F.8.6.1 Besin Zinciri ve Enerji Akışı · F.8.6.2 Enerji Dönüşümleri (fotosentez, solunum) · F.8.6.3 Madde Döngüleri ve Çevre Sorunları · F.8.6.4 Sürdürülebilir Kalkınma |
| F.8.7 Elektrik Yükleri ve Elektrik Enerjisi | F.8.7.1 Elektrik Yükleri ve Elektriklenme · F.8.7.2 Elektrik Yüklü Cisimler (topraklama) · F.8.7.3 Elektrik Enerjisinin Dönüşümü (santraller) |

**Soru yazarken uyulacak program sınırları** (kazanım açıklamalarından):
- F.8.3.1.1–2 Basınç: birim Pascal; **matematiksel bağıntılara girilmez**; gaz basıncının değişkenlerine girilmez; açık hava basıncı örneklenir; Pascal ilkesi uygulamaları (F.8.3.1.3).
- F.8.5.1.1 Basit makineler: sabit/hareketli makara, palanga, kaldıraç, eğik düzlem, çıkrık; dişli, vida, kasnak yalnız görselle ve ayrıntısız; **işten kazanç yoktur**; **matematiksel bağıntı yok**.
- F.8.4.5.1–2 Isı: **Q = m·c·Δt yok**, hâl değişiminde hesap yok; bağımlı/bağımsız/kontrol değişkenleri vurgulanır; hâl değişiminde sıcaklık sabit kalır; ısınma ve hâl değişimi grafikleri çizilip yorumlanır.
- F.8.4.1.2 Periyodik sistem: metal/yarı metal/ametal sınıflandırması; element özelliklerine girilmez; **soy gazlar** vurgulanır.
- F.8.4.3.1 Tepkimeler: tepkime denklemlerine formülle girilmez.
- F.8.4.4 Asit–baz: genel özellikler, günlük örnekler, doğal ayraçlar, pH ile çıkarım, maddelere etkileri, temizlik güvenliği, asit yağmurları.
- F.8.2.1.2–3 DNA: bağ adları yok; **nükleotit hesabı yok**; eşlenme deneyleri ve hesabı yok; DNA'daki hataların onarılabildiği belirtilir.
- F.8.2.2.2 Kalıtım: **yalnız bezelye**, **tek karakter** çaprazlaması; insanda cinsiyetin babadan gelen eşey kromozomuyla belirlendiği; akraba evliliğinin genetik sonuçları (F.8.2.2.3).
- F.8.2.4.1 Adaptasyonların kalıtsal olduğu vurgulanır. F.8.2.5.1 Islah, aşılama, gen aktarımı, klonlama, gen tedavisi örnekleri.
- F.8.6.1.1 Besin zinciri: parazit zincirleri yok; ekoloji piramidinde enerji, vücut büyüklüğü, birey sayısı, biyolojik birikim.
- F.8.6.2 Fotosentez ve solunum: denklemler yok; fotosentez yapay ışıkta da olur; etkenler ışık rengi, CO₂, su, ışık şiddeti, sıcaklık; bitkiler gece ve gündüz solunum yapar; enerji miktarları sayısal verilmez.
- F.8.7.2.1 **Nötr cisim yüksüz değildir**; F.8.7.2.2 topraklama ve güvenlik; F.8.7.3.3 santraller (hidroelektrik, termik, rüzgâr, jeotermal, nükleer).

Konunun kazanımlarını kod ve kısa metinle `kaynaklar.md`'deki tabloya yaz; her bölümü bir ya da iki kazanıma bağla.

## 2. Çıkmış LGS fen soruları — yerel arşiv ve dizin

Skill, 2018'den bu yana bütün LGS fen sorularının hazır dizinini taşır (`arsiv/lgs_dizin.json`, yıl başına 20 soru; toplam 180). Her kayıtta: yıl, soru no, kitapçık sayfası, **ünite** (`konu`, `unite` = F.8.x), **alt konu** (`alt_konu`), ek konular, düşünme yolu, tuzak, kısa bağlam, görsel türü, **olumsuz** (kökte olumsuz ifade), **oncullu** (I-II-III) ve doğru cevap. Kitapçık bağlantıları ve fen cevap anahtarları `arsiv/lgs_kaynaklar.json`'dadır (sayısal bölüm, A kitapçığı; `fen_sayfalar`, `cevap_anahtari` fen 1–20). PDF'ler `~/sifir-hata-arsiv/lgs/` klasöründedir (sayısal kitapçık matematiği de içerir). Bu skill'in bilgisayara yazdığı dosyalar `fen_` önekiyle ayrılır (`fen_ek_kaynaklar.json`, `fen_ek_dizin.json`, `fen_ek_ornek_*.json` …).

Ünite adları (`konu`): Mevsimler ve İklim · DNA ve Genetik Kod · Basınç · Madde ve Endüstri · Basit Makineler · Enerji Dönüşümleri ve Çevre Bilimi · Elektrik Yükleri ve Elektrik Enerjisi · **Program Dışı** (2018 sınavı 2013 programıyla yapıldı: hücre bölünmesi, mercekler, ses, deprem — bugünkü 8. sınıf programında yok; ikiz kaynağı yapma).

Alt konu adları (`alt_konu`) program konularının biraz daha ince hâlidir: "Nükleotit, Gen, DNA ve Kromozom" (F.8.2.1), "Kalıtım", "Mutasyon ve Modifikasyon", "Adaptasyon", "Biyoteknoloji", "Katı Basıncı" / "Sıvı Basıncı" (F.8.3.1), "Periyodik Sistem", "Fiziksel ve Kimyasal Değişimler", "Kimyasal Tepkimeler", "Asitler ve Bazlar", "Maddenin Isı ile Etkileşimi", "Kaldıraçlar" / "Makaralar" / "Eğik Düzlem" / "Çıkrık" / "Bileşik Makine" (F.8.5.1), "Besin Zinciri ve Enerji Akışı", "Fotosentez" (F.8.6.2), "Madde Döngüleri ve Çevre Sorunları", "Sürdürülebilir Kalkınma", "Elektrik Yükleri ve Elektriklenme", "Elektrik Yüklü Cisimler", "Elektrik Enerjisinin Dönüşümü", "Mevsimlerin Oluşumu", "İklim ve Hava Hareketleri".

**Her yeni fasikülün başında, bir kez:**

1. `sh.py arsiv durum` çalıştır. Komut **Haziran kuralını** uygular:
   - LGS her yıl Haziran'da yapılır; kitapçıklar sınav günü ya da 1–2 gün içinde yayımlanır. 2027 sınavı 13 Haziran 2027 olarak kayıtlıdır; o günden önce yeni sınav aranmaz.
   - Tarih kayıtlı değilse Haziran başından itibaren kontrol istenir; sınav henüz yapılmadıysa `sh.py arsiv tarih <yıl> <YYYY-AA-GG>` ile kaydet.
   - Kontrol gerekince web'de bir kez ara: "<yıl> LGS soru kitapçıkları ve cevap anahtarları". Sayısal bölüm A kitapçığının PDF bağlantısını bul (genelde `cdn.eba.gov.tr/yardimcikaynaklar/<yıl>/06/...`) ve `sh.py arsiv ekle <yıl> <bağlantı>` çalıştır.
   - `ekle` fen sayfalarını ("MATEMATİK TESTİ BİTTİ" sayfasından sonra) ve fen cevap anahtarını (anahtar sayfasındaki **ikinci** 1–20 dizisi) kendisi bulur, 20 boş dizin kaydı açar (`~/sifir-hata-arsiv/fen_ek_dizin.json`). Sayfaları `sh.py arsiv goster <yıl> <no>` ile açıp her kaydın `konu`, `unite`, `alt_konu`, `ek_konular`, `dusunme_yolu`, `tuzak`, `baglam`, `gorsel`, `olumsuz`, `oncullu` alanlarını doldur, sonra `sh.py arsiv dogrula`. Şekil içindeki "1. Aşama" gibi yazılar soru başı sanılabilir; sayfa numaralarını gözle doğrula.
   - İndirme engellenirse kullanıcıdan PDF'i iste: `sh.py arsiv ekle <yıl> <bağlantı> --pdf <dosya>`.
2. Konunun sorularını listele: `sh.py arsiv ara --konu "<ünite ya da alt konu>"` (ör. `basınç`, `kalıtım`, `F.8.6`, `periyodik`). `--yil`, `--kelime deney` ile daraltabilirsin. Çıktıda öncüllü ve olumsuz kökler işaretlidir. `sh.py arsiv ozet` ünite × yıl tablosunu verir.
3. İkiz yazacağın her sorunun sayfasını `sh.py arsiv goster <yıl> <no>` ile aç (PNG; sayfada iki soru yan yana olabilir) ve soruyu kendin çöz. Dizindeki düşünme yolu bir özettir; ikizi yazmadan önce orijinal soruyu mutlaka gör.
4. Seçtiğin soruları `kaynaklar.md`'deki "Çıkmış sorular" tablosuna yaz: yıl, kitapçık, soru no, kazanım, düşünme yolu (kendi cümlenle), kitapçık bağlantısı, ikiz soru no. Orijinal metni, şekli ve şıkları kopyalama.

Bir alt konuda yeterli çıkmış soru yoksa (Mevsimler yılda 1 soru; Sürdürülebilir Kalkınma, Biyoteknoloji az) aynı soruya iki farklı ikiz yazabilirsin; iki ikizin bağlamı ve tuzağı farklı olsun. Hâlâ yetmiyorsa eksik sayıyı özgün ya da aday türüne kaydır ve kullanıcıya bildir.

## 3. MEB örnek soruları — arşiv, kontrol kuralı ve eğilim

MEB (ÖDSGM), ders yılı boyunca LGS örnek soru kitapçıkları yayımlar; her sayısal kitapçıkta **10 fen sorusu** vardır. Bu kitapçıklar MEB'in yönelimini en iyi gösteren kaynaktır ve **aday soruların** dayanağıdır.

- **Skill'le gelenler:** `arsiv/ornek_dizin.json` 2023-2024, 2024-2025 ve 2025-2026'nın 9 kitapçığının fen dizinidir (90 soru). PDF'ler `~/sifir-hata-arsiv/ornek/` klasöründedir.
- **MEBİ'deki kitapçıklar:** 2025-2026'dan itibaren kitapçıklar MEBİ'de (giriş gerekli) yayımlanıyor. İl ÖDM (…odm.meb.gov.tr) ve okul siteleri (…meb.k12.tr) çoğu zaman `meb_iys_dosyalar` altında herkese açık kopya yayımlar. Bulursan `sh.py arsiv ornek-ekle <eğitim yılı> <sıra> --url <bağlantı> --tarih <YYYY-AA-GG>`. Resmî kopya yoksa `--tarih` ile PDF'siz kaydet. **MEBİ PDF'leri kullanıcıdan istenmez** (giriş istiyor). Blog, Drive gibi resmî olmayan kopyalar kullanılmaz.

**Örnek soru kontrol kuralı** (`sh.py arsiv durum`):
- Sezon Eylül–Haziran; Temmuz–Ağustos'ta aranmaz.
- Bu eğitim yılının son kitapçığından 28 gün geçmediyse aranmaz.
- "YENİ ÖRNEK SORU KONTROLÜ GEREKLİ" derse web'de bir kez ara; yoksa `sh.py arsiv ornek-kontrol` (7 gün tekrar aranmaz).

**Eğilim:** `sh.py arsiv egilim` ünite başına yıllık soru ortalamasını (son 3 sınav / önceki), **kök türlerini (öncüllü / olumsuz, yıllara göre)**, birleşen ünite çiftlerini, görsel türlerini ve örnek soruların ünite dağılımını verir. `--konu "<konu>"` tek ünitenin ayrıntısı: yıllara göre soru sayısı, görsel türleri, kök türleri, **alt konular**, son 3 sınavın ve örnek soruların düşünme yolları. 2020 ve 2023 sınavları yalnız 1. dönem üniteleriyle (F.8.1–F.8.4) yapıldı; komut bu yılları ortalamalara katmaz.

## 4. MEBİ denemeleri — takvim, kontrol kuralı

MEBİ, sezon boyunca Türkiye geneli LGS denemeleri yayımlar (2026-2027: 10 deneme); sayısal bölümde **20 fen sorusu** vardır. Denemeleri Temel Eğitim Genel Müdürlüğü hazırlar (LGS'yi yazan ÖDSGM değil): aday sorular için **fikir havuzudur**, ikiz kaynağı olarak kullanılmaz; `egilim` onları ayrı gösterir. Denemeler müfredat sırasını izler (erken denemelerde F.8.1–F.8.2).

Takvim `arsiv/deneme_kaynaklar.json`'dadır (2026-2027: 1. deneme 2–8 Kasım 2026 … 10. deneme 31 Mayıs–6 Haziran 2027). Kontrol kuralı (`sh.py arsiv durum`): bir denemenin haftası bitince arşivde yoksa önce resmî kopya ara (…meb.k12.tr, il/ilçe MEM siteleri); bulursan `sh.py arsiv deneme-ekle <sezon> <no> --url <bağlantı> --tarih <bitiş>`, bulamazsan `--tarih` ile PDF'siz kaydet. MEBİ denemeleri giriş istediği için kullanıcıdan istenmez. Eklenen denemenin 20 fen sorusunun dizin kaydını doldur (`sh.py arsiv goster <sezon>_D<no> <soru no>`), sonra `sh.py arsiv dogrula`.

## 5. kaynaklar.md biçimi

`sh.py yeni` boş tabloları oluşturur:

```
## Kazanımlar (MEB öğretim programı)
| Kod | Kazanım | Bölüm |

## Çıkmış sorular (MEB LGS kitapçıkları)
| Yıl | Kitapçık | Soru no | Kazanım | Düşünme yolu | Kaynak bağlantısı | İkiz soru no |

## MEB örnek soruları, MEBİ denemeleri ve eğilim (aday sorular için)
| Kaynak (örnek 2025-2026_2 / deneme 2026-2027_D02) | Soru no | Düşünme yolu | Aday soru no |
```

Bunlara **LGS üslup notu** bölümü eklenir (`lgs-uslup.md` §1). Her ikiz sorunun `ikiz_kaynak` alanı tablodaki satırla birebir aynı olmalı. Plan onayında (onay kapısı 1) bu tabloların özetini kullanıcıya göster.
