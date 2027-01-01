# Yazılı biçimi — açık uçlu yazılı provası

`proje.json`'da `"format": "yazili"` olan projeler fasikül yerine **yazılı provası** basar: gerçek yazılı düzeninde, puanlı, açık uçlu bir kâğıt ve ardından çözüm ve puanlama sayfaları. Yeni proje: `sh.py yeni <proje> --format yazili`. Komutlar (`dogrula`, `derle`, `bas`, `hepsi`, `temizle`) aynıdır.

Başlıklarda ders adı "FEN BİLİMLERİ" yazar (`marka.json` → `ders`).

**Fen yazılıları:** 8. sınıf fen bilimleri yazılıları okul geneli yapılır; zümre MEB ÖDSGM konu-soru dağılım tablosundaki senaryolardan birini seçer. Sorular açık uçludur: deney/model yorumu, kısa gerekçe yazma, tablo/grafik okuma, çaprazlama sonucu yazma, kavram açıklama. Program sınırları yazılıda da geçerlidir (basınç ve basit makinelerde hesap yok; kalıtımda yalnız bezelye).

## Araştırma (yazmadan önce)

1. MEB ÖDSGM "Konu Soru Dağılım Tabloları" sayfasından ilgili dönemin **fen bilimleri** dosyasını indir (ör. 2026-2027 1. dönem: https://odsgm.meb.gov.tr/www/1donem-konu-soru-dagilim-tablolari-2026-2027/icerik/1724 → İlköğretim Fen Bilimleri; dosya adını sayfadan oku, odsgm.meb.gov.tr ve cdn.eba.gov.tr bu ağdan açılır). Tabloda her yazılı için birkaç **senaryo** (alternatif kazanım × soru sayısı dağılımı) vardır; okul zümresi birini seçer.
2. Tabloyu `proje.json` → `yazili.kazanimlar`'a işle. Kâğıt sayısı kadar sütun olur (her kâğıt bir senaryo).
3. Konunun LGS üslup notunu yaz (`lgs-uslup.md` §1): bütün çıkmış soruları oku. Yazılı soruları da LGS bağlamı, görsel standardı ve vurgu kurallarıyla yazılır; yalnız şık yoktur.

## proje.json

```json
{
 "format": "yazili",
 "konu": "Yazılı Provası",
 "sinif": "8. SINIF",
 "sinav": "1. DÖNEM 2. YAZILI",
 "aday_yili": 2027,
 "anahtar_kelime": "YAZILI",
 "bolumler": [{"no": 1, "baslik": "Prova Kâğıdı"}],
 "yazili": {
  "sinav": "1. DÖNEM 2. YAZILI",
  "egitim_yili": "2026-2027",
  "sure_dk": 40,
  "toplam_puan": 100,
  "yonerge": ["Sınav süresi 40 dakikadır.", "…"],
  "kaynak": "MEB ÖDSGM … (tarih, dosya)",
  "senaryo_goster": false,
  "kazanimlar": [
   {"kod": "F.8.3.1.2", "ad": "Tam kazanım adı", "kisa": "Kısa ad", "konu": "Basınç", "senaryo": [1]}
  ]
 }
}
```

- `bolumler`: her biri bir kâğıttır (bölüm = senaryo). `kazanimlar[].senaryo` dizisinin uzunluğu kâğıt sayısına eşittir; i. değer, i. kâğıtta o kazanımdan sorulacak soru sayısıdır.
- `senaryo_goster: false` → **tek kâğıt**: PDF'de, karuselde ve gönderi metninde "senaryo" geçmez, senaryo tablosu sayfası ve tablo slaytı basılmaz. Kullanıcı bunu tercih etti (23.12.2026): tek senaryo seç (en kapsamlısı), senaryoyu açıklama.
- `senaryo_goster` yoksa ya da `true` ise: kapak "N SENARYO", 2. sayfa "Senaryon hangisi?" tablosu, karuselde tablo slaytı.

## Soru şeması

```json
{
 "no": 1, "bolum": 1, "kazanim": "F.8.3.1.2", "puan": 9, "tam_sayfa": true,
 "dayanak": "2019-08: …",
 "bilgi": "…", "baglam": ["…"], "gorsel": {…}, "veri_kartlari": [], "baglam_sonra": [],
 "kok": "Buna göre aşağıdaki soruları cevaplayınız.",
 "maddeler": [
  {"harf": "a", "metin": "…", "puan": 4, "cevap": "24 m²"},
  {"harf": "b", "metin": "…", "puan": 5, "cevap": "130 tost", "cevap_deger": 130}
 ],
 "cozum": [{"metin": "a) …", "puan": 2}, {"metin": "…", "puan": 2}],
 "hatalar": ["Puan kaybettiren somut hata 1.", "Hata 2."],
 "kontrol": "CEVAP = {'a': sqrt(18) * sqrt(32), 'b': 130}"
}
```

| Alan | Kural |
|---|---|
| `kazanim` | `yazili.kazanimlar` içindeki bir kod. Her kâğıttaki kazanım sayıları tabloyla birebir aynı olmalı (`dogrula` denetler). |
| `puan` | Soru puanı; kâğıdın toplamı `toplam_puan` (100). Maddeli soruda madde puanlarının toplamı. |
| `maddeler` | Çok adımlı sorular a), b), c) maddeleriyle sorulur; her maddenin `puan` ve `cevap`ı vardır. Maddesiz soruda `cevap` zorunludur. |
| `cevap_deger` | Cevap metni sayıya çevrilemiyorsa (ör. "130 tost") makine değeri. |
| `cozum` | **Puanlama anahtarı**: her adım `{metin, puan}`; adım puanlarının toplamı soru puanıdır (dereceli puanlama). 2–6 adım, adım ≤ 125 karakter. |
| `hatalar` | **Sıfır Hata Notu**: o soruda puan kaybettiren 1–3 somut hata (≤ 110 karakter). |
| `kontrol` | Python; `CEVAP` atanır (maddeli soruda `{'a': …, 'b': …}`). Değerler JSON cevabıyla karşılaştırılır. Fen'de cevapların çoğu metindir (ör. "K kabı; derinlik daha fazla", "Mm ve mm"): metni kodda üret ve gerekçeyi `assert` ile doğrula (ör. `assert fenotip(caprazla('Mm','mm'))['çekinik'] == Rational(1,2)`). |
| `tam_sayfa` | Soru bir sayfanın tamamını kullanır. |

Kâğıt içi soru numarası (`sira`) otomatik verilir. Sıra müfredat sırasıdır.

## Sayfa düzeni

- Kapak · (senaryolu ise senaryo tablosu) · her kâğıt için: **kâğıt başı** (ad, sınıf, numara, puan kutusu, soru başına puan tablosu, yönerge, kapsam) + 1. soru, sonra sayfada 1–2 soru · çözüm ve puanlama sayfaları · cevap anahtarı.
- **Cevap alanı** sorunun altında kalan bütün yüksekliği doldurur (kareli zemin, "ÇÖZÜM (a, b)" etiketi). En az 160 mantıksal px kalmazsa basım `[CEVAP]` uyarısı verir: soruyu `tam_sayfa` yap. LGS ölçüsünde görseli olan soruların çoğu tam sayfa olur; görsel küçültülmez.
- Filigran yazılı biçiminde içeriğin üstünde çizilir (cevap alanı onu örtmez).
- Çözüm sayfaları içerik yüksekliği tahminiyle paketlenir; taşarsa `[TASMA]` verir, adımları kısalt.

## Karusel ve gönderi metni

- Tek kâğıt: kapak, kâğıt başı sayfası, S2, Ç2, S3, S4, Ç4, S5, son slayt (9). Senaryolu: kapak, tablo, S1, Ç1, S2, S3, Ç3, S4, son.
- Kapak ve içerik slaytlarının alt bandında (fasikül biçiminde de) **yalnız Instagram adresi** durur ("Takip et · Beğen · Yoruma yaz" yazılmaz; kullanıcı isteği, 23.12.2026). Son slayt (çağrı) ve gönderi metnindeki çağrı durur.
- Anahtar kelime `anahtar_kelime` (ör. YAZILI).
