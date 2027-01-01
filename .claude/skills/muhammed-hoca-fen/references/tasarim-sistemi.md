# Tasarım sistemi

Tasarım sabittir. Proje bazında değiştirilmez; marka değişirse yalnız `marka.json` güncellenir.

## Marka (`marka.json`)

- Yazı markası: **MUHAMMED HOCA · SIFIR HATA** (Muhammed Hoca Sıfır Hata). Logo yok.
- Ders adı (`ders`): **FEN BİLİMLERİ** — yazılı provası başlıklarında ve karusel kapağında.
- Hesap: **@muhammed.hoca_fen_fizik**. Karuselin kapağında, son slaytında ve fasikülün alt bilgisinde yazar; sayfaların ortasında soluk, çapraz filigran olarak da durur.
- Slogan: **YENİ NESİL SORULAR** (kapakta). İmza: **HEDEF: SIFIR HATA**.
- Çözümdeki hata bölümünün başlığı: **Sıfır Hata Notu — Bu şıkkı seçtiysen:**

## Renkler

| Ad | Hex | Kullanım |
|---|---|---|
| koyu (petrol) | #0E3B43 | başlık bantları, alt bant, marka |
| zemin | #F4F6F1 | karusel zemini, üst şerit |
| sarı | #F5B700 | bant başlıkları, vurgu, yıldızlar, anahtar kelime |
| mercan | #D94B3D | soru numarası, şık harfleri, "SIFIR HATA", Sıfır Hata Notu |
| yeşil | #1E8E5A / #E3F3EA | "Cevap B" kutucuğu, aday etiketi |
| amber | #B7791F | özgün etiketi, çözüm adım numaraları |
| metin | #1F2A30 | gövde metni |
| gri | #6B7780 | ikincil metin, "hedef ≈ sn" |
| bilgi | #FFF6DC / #F2D27A | Bilgi kutusu |
| pasteller | mavi #DCEBF7 · şeftali #FBE3D3 · nane #DFF2E6 · lila #E9E2F5 · sarı #FFF1C7 · gri #ECEFEA | veri kartları, etiketler |

Tür etiketi renkleri: anahtar koyu, ikiz mercan, özgün amber, aday yeşil.

## Yazı tipleri (motorla gelir, internet gerekmez)

- **Barlow Condensed 700/800:** başlıklar, marka, soru numaraları, sayfa numaraları.
- **Noto Sans 400/600/700 (+ italik):** gövde, şıklar, çözümler.
- **Sembol:** Noto Sans Math'ten alınmış küçük bir alt küme (≈ → ★ ✓ vb.).

Lisanslar `lisanslar/` klasöründedir (SIL OFL).

## Ölçüler

**Fasikül (A4, 794×1123 CSS px):**
- üst şerit 38 px, bant 64 px,
- 30 px kenar boşluğu,
- alt bilgi 34 px: hesap, imza, sayfa no.
- Chrome sayfayı 210,2 × 297,3 mm basar; `sh.py bas` sayfaları birleştirirken tam A4'e (210 × 297 mm) ölçekler.

**FEN düzeni (varsayılan, `duzen: "fen"`):** LGS fen kitapçığı gibi iki sütun. İçerik alanı mantıksal 1000 × 1318 px (A4'te 0,734 ölçek; 20 px gövde = 11 pt).
- Soru sayfası: iki soru yan yana (her sütun 500 × 1318), aralarında 3 px dikey çizgi. Sütun içi kenar boşluğu 14 px, soru numarası 40 px; içerik genişliği 424 px ≈ 83 mm (LGS fen sütunu ≈ 82 mm).
- Görseller 1,45 kat basılır: sütuna sığan en geniş çizim ≈ 292 px. Daha genişi `derle` uyarısı verir; soru `tam_sayfa` yapılır (tam genişlik, sayfada tek soru).
- Şıklar sütunda: ≤ 6 karakter dört sütun, ≤ 18 karakter iki sütun (öncül şıkları "Yalnız II  I ve III" iki sütun), daha uzunu tek sütun ve asılı girintili. Tablolu şıklar (`sik_basliklari`) başlık satırıyla ızgara olarak dizilir.
- Çözüm sayfaları MEB düzenindeki gibidir (tek sütun, sayfada en çok 4 çözüm).
- Karusel varsayılanı slaytta 1 soru (`karusel_slayt_soru: 1`).

**MEB düzeni (`duzen: "meb"`):** tek sütun. İçerik alanı mantıksal 1000 × 1318 px'tir; A4'te 0,734 ölçekle basılır, yani 20 px gövde yazısı 11 pt olur.
- Soru sayfası: iki soru hücresi alt alta (her biri 1000 × 659), aralarında gri çizgi.
- Soru hücresi: gövde 20 px (11 pt), bilgi 18,5 px, etiket 14 px, soru no 30 px (Barlow); şıklar tek satırda (≤ 16 karakter dört sütun, ≤ 40 iki sütun).
- Görseller çizildikleri boyutun 1,45 katı basılır: görseldeki 12 px yazı ≈ 9,5 pt (MEB 8–9 pt). Görsel yerine sığmak için %85'in altına küçülürse `[GORSEL]` uyarısı çıkar.
- Çözüm sayfası: en çok 4 çözüm kartı alt alta, doğal yükseklikte; adımlar 19,5 px (≈ 10,7 pt), Sıfır Hata Notu 17,5 px (≈ 9,6 pt). Sütun taşarsa `[TASMA]` çıkar.

**Karusel (1080×1350), MEB düzeni:**
- üst şerit 64 px, lacivert bant 90 px (başlık 49 px) + 5 px sarı çizgi, alt bant 80 px: yalnız Instagram adresi ve "02 / 09" (kapak bandında adres ve "HEDEF: SIFIR HATA"; "Takip et · Beğen · Yoruma yaz" çağrısı yalnız son slaytta ve gönderi metninde durur, kullanıcı isteği 23.12.2026); beyaz panel kenarlardan 16 px içeride.
- Slaytta 2 soru (`karusel_slayt_soru: 2`): fasikül sayfasının içeriği aynı oranla ≈ 0,8'e küçültülür (gövde ≈ 16 px).
- Slaytta 1 soru (`karusel_slayt_soru: 1`): soru mantıksal 840 px genişliğe dizilir ve slayt genişliğine büyütülür (gövde ≈ 24 px).
- Çözüm slaytı: kartlar doğal yükseklikte dizilir ve slayta sığacak en büyük ölçek seçilir.

**Dörtlü düzen (eski, `duzen: "dortlu"`):** 2×2 ızgara, sütun sırası (sol üst n, sol alt n+1, sağ üst n+2, sağ alt n+3); hücre mantıksal 540 px (fasikülde ≈ 0,67, karuselde ≈ 0,93); karusel üst şeridi 84 px, bandı 116 px, alt bandı 92 px; çözüm sayfası soru sayfasıyla aynı yerleşimi kullanır.

## Dosyalar

| Dosya | İçerik |
|---|---|
| `motor/src/bilesenler/TekSutun.tsx` | FEN düzeni (iki sütun soru sayfası) ve MEB düzeni (tek sütun); çözüm sayfası; karuselde tek soru ve çözüm sığdırma |
| `motor/src/bilesenler/DortluIzgara.tsx` | dörtlü (eski) 2×2 ızgara |
| `motor/src/bilesenler/SoruHucresi.tsx` | soru hücresi (dar = fen sütunu), şık sütunları, tablolu şıklar, taşma ölçümü |
| `motor/src/bilesenler/CozumKarti.tsx` | çözüm kartı ve Sıfır Hata Notu |
| `motor/src/bilesenler/Mat.tsx` | kök/kesir işaretleme ve CSS |
| `motor/src/fasikul/Sayfalar.tsx` | fasikül kapak, içindekiler, soru, çözüm, cevap anahtarı sayfaları |
| `motor/src/karusel/Slaytlar.tsx` | karusel kapak (3D kitap), soru ve çözüm slaytları, son slayt |
| `motor/render.mjs` | basım: PNG/PDF, taşma raporu |

Tasarımda bir değişiklik istenirse ilgili bileşeni düzenle, `ornek/` projesini yeniden bas ve kontrol et.
