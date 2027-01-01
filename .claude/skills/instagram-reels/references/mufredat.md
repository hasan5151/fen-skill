# Müfredat: kazanımı doğrulama ve sınırlar

Kural: kazanım ve sınırları senaryodan **önce** resmî kaynaktan okunur. Hafızadan kazanım kodu yazılmaz. Kaynak ve kod `post.md`'ye gider, videoya girmez.

## Hangi sınıf hangi program (2026-2027)

Türkiye Yüzyılı Maarif Modeli kademeli geçiyor. Yeni bir eğitim yılında bu tabloyu `tymm.meb.gov.tr`'den denetle ve güncelle.

| Ders | Sınıf | Program | Kod biçimi |
|---|---|---|---|
| Fen Bilimleri | 5, 6, 7 | Maarif Modeli | `FB.7.…` |
| Fen Bilimleri | 8 | 2018 programı | `F.8.3.1.1` |
| Fizik | 9, 10, 11 | Maarif Modeli | `FİZ.11.1.9` |
| Fizik | 12 | 2018 programı | `12.…` |

- Maarif Modeli: `https://tymm.meb.gov.tr` → ders → sınıf → ünite. Öğrenme çıktısını ve "içerik çerçevesi" ile sınır cümlelerini oku.
- 2018 programları: `https://mufredat.meb.gov.tr`. PDF'i indirip kazanım açıklamalarını metinden oku.
- 8. sınıf üniteleri, kazanım kodları ve sınırlarının hazır özeti: `.claude/skills/muhammed-hoca-fen/references/meb-arastirma.md` §1.

Sayfa açılmıyorsa kullanıcıya söyle ve program metnini iste; tahminle devam etme.

## 8. sınıfta en sık aşılan sınırlar

| Konu | Girmez |
|---|---|
| Basınç | Formül ve hesap; gaz basıncını etkileyen değişkenler |
| Basit makineler | Formül ve hesap; işten kazanç varmış gibi anlatım |
| Isı ve sıcaklık | Q = m·c·Δt ve hâl değişimi hesabı |
| Kimyasal tepkimeler | Formüllü denklem, denkleştirme, mol |
| DNA | Bağ adları, nükleotid hesabı, "replikasyon" |
| Elektriklenme | Yükün miktarı, Coulomb yasası; artı yükün hareket ettiği anlatım. Nötr cisim "yüksüz" değildir |

## Lise fiziğinde dikkat

- Sınıfı kesinleştir: aynı konu farklı sınıfta farklı derinlikte işlenir. Örnek: 11. sınıf düzgün çembersel harekette (FİZ.11.1.9–10) çizgisel sürat, açısal hız, merkezcil ivme ve kuvvet vardır; merkezkaç kuvveti ve radyan program metninde geçmez, açısal momentum 12. sınıftadır.
- Formül ekranda durabilir, seslendirmede sözle anlatılır ("kuvvet, kütle çarpı ivmedir").
- Varsayımı göster ya da söyle: sürtünmesiz yüzey, hava direnci yok, ideal ip. Görüntü varsayıma uymalı.
- Vektörde yön ve uygulama noktası, grafikte eksen adı ve birim eksik kalmaz. Sayısal örnekte SI birimi ve anlamlı basamak tutarlıdır.

## Doğruluk denetimi (senaryo onayından önce)

- [ ] Kazanım kodu ve metni resmî sayfadan okundu, bağlantı `post.md`'de.
- [ ] Ekrandaki sayılar Python ile hesaplandı.
- [ ] Kazanımda geçmeyen bir fikir kullanıldıysa kullanıcıya ayrıca söylendi.
- [ ] Benzetmenin gerçekle ayrıldığı yer biliniyor; yanlış model yerleştirmiyor.
- [ ] Çizim fizik olarak mümkün (ok yönü, su seviyesi, gölge, yörünge, kütle dengesi).
