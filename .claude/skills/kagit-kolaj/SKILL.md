---
name: kagit-kolaj
description: Fen ve fizik konularını kâğıt kolaj / kâğıt kesme (stop-motion) görünümünde 9:16 videoya çevirir; yapay zekâ görseli olmadan, saf SVG filtreleriyle (yırtık kenar, gölge, kâğıt dokusu), saniyede 10 adımlık hareketle ve kelimeye hizalı altyazıyla. HTML+SVG sahnesi Edge ya da Chrome ile kare kare MP4'e çevrilir. Kullanıcı kâğıt kolaj, kâğıt kesme ya da stop-motion kâğıt görünümü istediğinde, tam video ya da kısa deneme için kullanılır. Fotoğraf kolajı ya da gerçek kişi kesikleri için değildir.
---

# Kâğıt kolaj (kâğıt kesme)

Yırtık kenarlı, beyaz çıkartma payı olan, gölgeli, kâğıt dokulu parçalar; hareket saniyede 10 adımda (stop-motion). Parçalar bizim çizdiğimiz vektör şekillerdir. Günlük nesnelerle yapılan karşılaştırmalara iyi gider: yoğunluk, yüzme, alan-basınç, hacim, enerji dönüşümü.

Bu bir görünüm skill'idir: tam videoda kazanım, onay, ses, açılış, altyazı ve `post.md` kuralları `AGENTS.md` ile `instagram-reels`'ten gelir. Kısa deneme yapıldıysa bunun tam video olmadığını teslimde söyle.

## Başlangıç

`P=Fen/<ad>` ya da `Fizik/<ad>`.

1. `python shared/new.py $P`, sonra `assets/starter/` içindekileri (`index.html`, `scene.js`, `src/data.json`, `src/words.json`) üstüne kopyala; Remotion iskeletini (`src/index.tsx`, `src/shots.tsx`) sil.
   Örnek sahne "Buz neden yüzer?": gerçek oranlı batma (%91,7), yükselen su düzeyi, aynı kütlede %9 hacim artışı.
2. **Ses ve kelimeler:** `voice` → `align` → `plan`. Kelime zamanlarını `src/data.json`'daki `words`, `W`, `WE` listelerinden `src/words.json`'a yaz (`{text, s, e}`, saniye).
3. **Sahne:** `scene.js` içindeki `dusme`, `olcek`, `sonuc` fonksiyonlarını konuya göre yeniden yaz; `GROUPS`'u altyazı öbeklerine göre güncelle. `bg()`, `caps()`, yardımcılar ve filtreler kalır. Sahne fonksiyonu saftır: `Date.now` ve `Math.random` yok, titreşim `hs()`'ten gelir.
4. **Kareler:** `python shared/run.py $P render_kagit stills 0,1.5,3` → `work/qa/t*.png`.
5. **Final:** `python shared/run.py $P render_kagit final` → `output/reel.mp4`. Yaklaşık 0,5 sn/kare; 35 sn'lik video 9 dakikayı bulur, arka planda çalıştır.

Yazı tipleri ve render betiği kopyalanmaz; `index.html` onları `../../shared/` altından okur.

## Parça sözlüğü (`scene.js`)

- `torn(seed, inner)`: yırtık kenar + gölge; 1–4 arası dört farklı yırtık.
- `rectP(w, h, fill, pad, r)`, `circP(r, fill, pad)`: beyaz çıkartma paylı parça, merkezi (0,0).
- `G(x, y, rot, sc, inner, id, tq, amp)`: konum, dönüş, ölçek ve stop-motion titreşimi.
- `qt(t)`: hareket zamanı (10 adım/sn). Altyazı gerçek zamanla çizilir.
- `caps(t)`: kâğıt şerit + sarı vurgu; 840 px'i aşarsa küçülür.
- Palet: `#0F1B2D` lacivert, `#FFD23F` hardal, `#3DDC97` nane, `#FF6B5E` mercan, `#EAF6FA` buz, `#2B5C86` / `#3A75A6` mavi.
- Cümle başına tek görsel olay. Yazı en çok iki düzey: etiket + altyazı.

## Görüntü kalitesi

1. `feDisplacementMap` kenar yumuşatmaz. Renderer 2160×3840 çizip lanczos ile indirir (`SS=2`); bunu kapatma.
2. Kâğıt tanesi 1 piksele yaklaşırsa görüntü pikselli görünür: `baseFrequency` 0.55, katman opaklığı .3 kalsın. Doku sabittir, kıpırdamaz.
3. İnce pürüz katmanı seyrek olsun (0.2, scale 4); yoksa kenar testere dişine döner.
4. Rengi PNG'den değil **MP4'ten çıkarılan kareden** denetle.

## Doğrulama

- `ffprobe`: 1080×1920, 30 fps, kare sayısı = süre × 30, `color_space=bt709`, ses süresi = video süresi.
- MP4'ten bir karenin 360×360 kırpımını 3 kat büyüt: kenar ve doku yumuşak mı?
- Tam videoda ayrıca açılış 0. karede tam, `plan` ve `verify` kapıları geçmiş, `post.md` hazır olmalı.
