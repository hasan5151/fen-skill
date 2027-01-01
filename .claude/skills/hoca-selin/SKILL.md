---
name: hoca-selin
description: Hoca ve Selin'in keçe sınıfta tahta başında konuştuğu 9:16 fen ya da fizik dersi videosu üretir; hazır 3B görünümlü pozlar, iki ses (Hoca = Liam, Selin = Jessica), gerçek sesten ağız, konuşurken oynayan eller, birbirine ve tahtaya bakan gözler, alkış, not alma, konuşma balonu altyazı, sabit kamera. Kullanıcı "Hoca ve Selin", "hoca-selin", "Selin'li video", "keçe sınıf", "hoca öğrenci konuşması" dediğinde ya da bir soruyu veya kavram yanılgısını öğretmen-öğrenci diyaloğuyla anlatmak istediğinde kullanılır.
---

# Hoca + Selin (keçe sınıfta diyalog)

Selin bir cevap verir, çoğu zaman tuzağa düşer; Hoca kuralı hemen söylemek yerine sordurarak düzelttirir; tahta konuşmayla birlikte değişir. En iyi konu **yaygın bir kavram yanılgısıdır**: kütle/ağırlık, ısı/sıcaklık, hız/sürat, "ağır cisim önce düşer", "nötr cisimde yük yoktur".

Bu bir görünüm + konuşma skill'idir: kurallar `AGENTS.md` ve `instagram-reels`'ten gelir, burada yalnızca farklar yazar.

## Değişmeyenler

- **Kamera sabit.** Yakınlaşma, kaydırma, yakın plan yok; hareket tahtada ve karakterlerdedir. `production.json` → `"fixed_stage": true` storyboard denetiminin yalnızca mekân/kamera çeşitliliği kotalarını kapatır; yazı boyutu, zamanlama ve eylem denetimleri sürer.
- **Sesler:** Hoca = Liam, Selin = Jessica, ikisi de `eleven_v4`; yalnızca bu skill'de.
- **Karakterler hazır pozlardır**, kodla çizilmez. Yeni poz gerekirse kullanıcıdan istenir.
- **Balon = altyazı** (kelime hizalı, söylenen kelime renkli). Ayrıca alt bant altyazı konmaz.
- **Soru videosunda** soru açılıştan hemen sonra tahtada tam ve durgun görünür; doğru cevap baştan yazılmaz. Selin'in yanlış cevabı serbesttir ama yanlış olduğu çözümde gösterilir.

## Ortak parçalar (kopyalanmaz)

```
shared/hoca-selin/kit.tsx        Sahne (bütün kare), Tahta, Ifade (eşitlik satırı), Harf, Serit, Carpi, Dugme, Balon, Kar, agizlar, YER, R (renkler)
shared/hoca-selin/poz, yama      poz PNG'leri + ağız/göz/kalem/kaşıma yamaları
shared/hoca-selin/katman, ses    hareketli kol, el ve baş katmanları + bakış yamaları; kodla üretilen kısık efektler (alkış, pıt, parıltı)
shared/hoca-selin/kaynak         poz sayfaları. Yalnızca poz değişirse, bu sırayla: hazirla.py → poz/, yamalar.py → yama/, katmanlar.py → katman/ (sesler.py → ses/ ayrıdır)
shared/pipeline/diyalog.py       iki sesli anlatım: `voice` ve `align` adımlarının yerine geçer
.claude/skills/hoca-selin/assets/ornek/   çalışan kalıp: production.json, shots.json, src/index.tsx, work/narration.txt
```

| Kim | Pozlar | Ne zaman |
|---|---|---|
| hoca | `anlat` `parmak` | anlatırken; soru sorarken, önemli yerde |
| hoca | `kol` | Selin **doğru yoldayken** dinler: gülümser, repliğin sonunda başıyla onaylar |
| hoca | `suphe` `dusun` | Selin yanılırken ya da düşünürken: kuşkulu yüz, onay yok |
| hoca | `alkis` `selam` | doğru cevapta (eller çırpar, sesi duyulur); kapanışta (el sallar) |
| selin | `anlat` `tamam` | cevap verirken; emin olunca |
| selin | `kafa` `not` | düşünürken; Hoca anlatırken (kalem yazar) |
| selin | `sok` `zipla` | hatasını görünce; doğruyu bulunca (`zip` ile) |

**Kendiliğinden çalışır**, çekim kodu yalnızca pozu ve zamanını verir: ağız, göz kırpma, kalem, kaşıma; konuşurken el; bakış (dinleyen konuşana, Selin hesaplarken tahtaya, sonucu söylerken Hoca'ya); alkış ve sesi; sallanan bayraklar.

**İstenirse yönlendirilir:**
- `zip={W[n]}` doğru cevap anıdır: Selin çöker, zıplar, inince kendiliğinden `tamam` olur; konfeti dökülür, parıltı duyulur. Yanlış cevapta kullanılmaz. Selin'in listesinde aynı ana `zipla` yazılır.
- `pit={[W[n], …]}` tahtaya bir şey konduğu anlarda kısık "pıt"; videoda 3–5 kez yeter.
- Pozun üçüncü değeri: `[W[n], 'parmak', { salla: true }]` parmak "yok yok" der; `[W[n], 'anlat', { bak: 'tahta' }]` bakışı sabitler (`'on'` izleyici, `'es'` karşısındaki, `'tahta'`). Aynı pozu yeniden yazmak pozu baştan kurmaz, yalnızca eki değiştirir.

## Akış

`P=Fen/<ad>` ya da `Fizik/<ad>`, `run="python shared/run.py $P"`.

1. **Klasör:** `python shared/new.py $P`, sonra `assets/ornek/` içindekileri üstüne kopyala ve `src/shots.tsx`'i sil (tek sahne `src/index.tsx`'tedir). `production.json` → `id`, `title`, `opener.lines`.
2. **Senaryo → onay** (tam metin + iki ses isteği). Bir replik bir blok:
   ```
   #hoca
   {Altmış newton|60 N} ağırlığındaki bir taş Ay'da kaç newton gelir?

   #selin bosluk=1.2
   Buldum hocam!
   ```
   - İlk cümle başlığı söyler. Replik 3–14 kelime; uzun anlatımı böl, araya Selin'i sok.
   - **Nedeni açıkça söylenir:** yanlışı çürütmek yetmez, Hoca kuralı ve koşulunu bir cümleyle verir.
   - **Tek soru = tek yol,** okulda öğretilen en kısa yöntem. Taslakta birden fazla fikir varsa çıkar.
   - Selin yalnızca onaylamaz: tahmin eder, ölçer, sonucu kendisi bulur. Kuralı en sonda Hoca toplar.
   - Süre 35–50 sn (yaklaşık 550 karakter ≈ 42 sn). Sayıları Python ile doğrula.
3. **Ses:** `$run diyalog say` (karakter sayısı, istek yok), onaydan sonra `$run diyalog`. Kişi başına bir istek atar, replikleri gerçek sessizlikten keser, kelimeleri hizalar. `DİNLE` uyarısı çıkan repliği kontrol et. `voice` ve `align` çalıştırılmaz.
4. **Plan:** `shots.json` (çekim = konuşma adımı) → `$run plan` → `$run mouth` → `$run words`.
5. **Sahne:** tek `Sahne`; `tahta`, `hoca`, `selin` zamanları `W[n]`'e bağlanır. Açılış için `TitleOpener` sahnenin üstüne konur, bitince kalkar.
   - `Ifade` parçaları: `{ s: 'G' }, { s: '=' }, { s: 'm·g', t: W[12] }`. Sonradan gelecek parçayı listeye baştan koy, `t` ver: yeri ayrılır, satır kaymaz. Kök `{ s: '3', kok: true }`, bitişik `bit: true`, üs `{ s: '10', us: '−4' }` (gerçek eksi `−`). `harf` karakter karakter renk verir.
   - Tahtada formülden çok **olay** çiz: terazi, dinamometre, kuvvet oku, grafik. Kazanım formülü dışlıyorsa (8. sınıf) tahtaya da yazma.
   - Yazı alanı x 125–955, y 215–765. Ana ifade 100–150 px, etiket ≥ 42 px.
   - Yanlış cevap turuncu ve `Carpi` ile çizilir, doğru cevap yeşil. Hoca yanlış cevabı `kol` ile dinlemez (onaylıyor gibi görünür): `suphe` ya da `dusun`.
6. **Kare incelemesi:** `$run render stills`; balon Hoca'nın saçına ya da tahtaya değiyor mu, tahtada taşma var mı, 0. kare tam mı.
7. **Final:** `$run render`, `$run verify checks`, `$run verify asr`, sonra `post.md`.

## Sınırlar

Ağız gerçek sesin şiddetini izler, harf harf dudak senkronu değildir. Kaynak pozlar küçüktür (yaklaşık 375 px); karakter çok büyütülürse yumuşar.
