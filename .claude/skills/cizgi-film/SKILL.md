---
name: cizgi-film
description: Fen ve fizik konularını kodla çizilmiş (SVG) karakterli, anlatımlı 9:16 çizgi film videosu ya da dizi bölümü olarak üretir; gerçek sesten ağız hareketi, kodla üretilmiş ses efektleri, kelime hizalı altyazı ve dizi hafızası (karakterler bölümden bölüme aynı kalır). Kullanıcı "çizgi film", "çizgi film bölümü / serisi", "yeni bölüm", "karakterli hikâye", "Pamuk" dediğinde ya da konuyu bir karakterin başından geçen hikâyeyle anlatmak istediğinde kullanılır. Yapay zekâ görsel/video modeli kullanmaz; bütün kareler kodla çizilir.
---

# Çizgi film (kodla çizilmiş karakterli ders videosu)

Bir fen ya da fizik kavramı, düz vektör karakterlerin başından geçen bir **olay** olarak anlatılır. Bütün kareler SVG olarak kodla çizilir. Bu bir görünüm + karakter skill'idir: kazanım, onay, ses, altyazı ve kapılar `AGENTS.md` ile `instagram-reels`'ten gelir. Önce onları oku; burada yalnızca farklar var.

## Farklar

- **Tek ses:** Liam hem anlatıcı hem karakterdir. Karakter repliği anlatıcı bağlamıyla kurulur (`Pamuk fısıldıyor: "…"`).
- **Açılış:** `TitleOpener` altındaki çizim tek, düz, kimlik paletiyle bir konu nesnesidir (ay, mıknatıs, termometre). Karakter açılıştan sonra girer.
- **Ağız:** `mouth` adımı gerçek sesin şiddetinden `src/mouth.json` üretir; `agiz()` yalnızca repliğin süresince açar.
- **Kavramı olay taşır, adı anlatıcı koyar.** Karakter dünyası fiziği bozmaz: Ay'da zıplama yavaş ve yüksek, uzayda ses yok. Bilerek yapılan çizgi film abartısı kavram yanılgısı doğuruyorsa çıkar.

## Ortak parçalar (kopyalanmaz, içe aktarılır)

```
shared/cizgi/kit.tsx               Tuval (kamera), Yildizlar, blink, mix, mixHex, agiz, otur, nefes, Efektler
shared/cizgi/karakterler/Pamuk.tsx Pamuk (astronot kedi) + Roket
shared/cizgi/mekanlar/Gece.tsx     Oda, Cati, AyYuzeyi, YatakOdasi, BalikBayragi
shared/cizgi/mekanlar/Uzay.tsx     Dunya, Ay, Top, Ip, Etiket, Uzay, TahtaOdasi, Yaz
shared/cizgi/seriler.json          dizi hafızası: tarz, karakterler, mekânlar, bölüm günlüğü
shared/pipeline/mouth.py           public/voice.wav → src/mouth.json
shared/pipeline/efekt.py           public/efekt/{pop,vuus,zil,roket,parilti,adim}.wav
```

Videodan içe aktarma: `import { Tuval, agiz, blink, Efektler } from '../../../shared/cizgi/kit';`. Hareket kolaylaştırmaları `shared/remotion/art.tsx`: `q`, `pop`, `lin`, `shake`, `clamp`, `lerp`.

## Akış

`P=Fen/<ad>` ya da `Fizik/<ad>`, `run="python shared/run.py $P"`.

1. **Kazanım ve konu:** `instagram-reels` → `references/mufredat.md`.
2. **Dizi hafızası:** `shared/cizgi/seriler.json`'u oku. Devam bölümünde karakterler ve tarz aynen kalır; yeni dünya gerekiyorsa yeni kayıt aç.
3. **Klasör:** `python shared/new.py $P`.
4. **Senaryo → onay:** `references/senaryo.md`. Sahne sahne göster: *görünen* + *söylenen* + karakter sayısı. Onay gelmeden ses üretme.
5. **Yeni karakter → onay:** önce tek durağan kare göster (`references/cizim-kurallari.md` çıtası). Var olan karakterde bu adım atlanır.
6. **Ses:** `$run voice`, `$run align`.
7. **Plan:** `shots.json` → `$run plan`, `$run mouth`, efekt varsa `$run efekt`.
8. **Çekimler** (`src/shots.tsx`, sahne başına bir bileşen):
   - Sahnede sese bağlı en az bir görünür değişim: düşer, erir, yüzer, uzar, kamera kayar. "Karakter konuşur" tek başına eylem değildir.
   - Konuşan: `agiz={agiz(mouth, g, W[a] - 0.05, W[b + 1])}` (a..b = repliğin kelimeleri).
   - Canlılık: `blink(g)`, `nefes(g)`, kuyruk `Math.sin(g * 3) * 8`; abartma.
   - Kamera sahneden sahneye değişir (yakın, geniş, takip); geçişte `otur(g, başlangıç)`.
   - Ekranda en çok kısa etiket; başlık ≥ 64 px, destek ≥ 42 px.
9. **Kare incelemesi:** `$run render stills`; yüz okunuyor mu, altyazı bandı (y ≈ 1440–1600) boş mu.
10. **Final:** `$run render`, `$run verify checks`, `$run verify asr`.
11. **Teslim ve hafıza:** `post.md`; `seriler.json` → `bolumler`'e `{ "uretim", "baslik", "ozet" }`.

## Sınırlar

Kodla çizimde karmaşık insan yüzü, gerçekçi doku ve kalabalık basit kalır; fikir bunu gerektiriyorsa sadeleştirmeyi öner. Ağız sesin şiddetini izler, dudak senkronu değildir.
