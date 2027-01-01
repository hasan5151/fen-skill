---
name: instagram-reels
description: Fen Bilimleri (ortaokul) ve Fizik (lise) konularından seslendirmeli, altyazılı, kodla çizilmiş 9:16 ders videosu (Instagram Reels) üretir ya da onarır; MEB kazanımını doğrular, senaryoyu yazar, gerçek sese hizalar, Remotion ile render eder ve paylaşım metnini verir. Kullanıcı "fen reelsi", "fizik reelsi", "ders videosu", "bu konuyu videoya çevir", "deneyi anlatan video" dediğinde ya da basınç, kuvvet, hareket, enerji, elektrik, ısı, ışık, dalga, madde, DNA, mevsimler gibi bir konuyu video olarak istediğinde kullanılır.
---

# Fen ve Fizik Reel'i

Kullanıcı video istiyorsa plan ya da kod değil, **render edilmiş videoyu** teslim et. Önce depo kökündeki `AGENTS.md`'yi oku; onay, ses, ekran ve teslim kuralları oradadır, burada tekrarlanmaz.

Hedef, animasyonlu slayt değil **tek bir olayı izleten kısa bir film**: aynı deney, cisim ya da soru baştan sona sürer; mekân, ölçek ve bakış açısı değişir. Öğrenci sesi kapatsa bile neyin neden değiştiğini görmeli.

## Referanslar (sırasıyla)

1. `references/mufredat.md`: kazanım nasıl doğrulanır, sınırlar.
2. `references/stil-secimi.md`: hangi konu hangi çizim stiliyle.
3. `references/yonetmenlik.md`: anlatı, çekim çeşitliliği, olay gösterme ölçütü.
4. `references/storyboard.md`: senaryodan `shots.json`'a.
5. `references/ses-ve-altyazi.md`, `references/uretim-motoru.md`: ses, hizalama, Remotion.
6. `references/okunabilirlik.md`, `references/mekanizmalar.md`: telefonda okunabilirlik, hareket kalıpları.
7. `references/inceleme-ve-kapilar.md`: denetimler ve yayın ölçütü.
8. `references/instagram-dagitim.md`: güvenli alan, kapak, caption.

## Akış

`P=Fen/<ad>` (ortaokul) ya da `P=Fizik/<ad>` (lise). Adımlar: `python shared/run.py $P <adım>`.

### 1. Kazanım ve doğruluk
Sınıfı ve kazanımı belirle, sınırlarını oku, `post.md`'ye kodu ve bağlantıyı yaz. Videoda geçecek sayıları, birimleri ve oranları Python ile hesapla. Kazanımın izin vermediği formül, terim ya da ayrıntı ne ekrana ne anlatıma girer.

### 2. Klasör ve senaryo
`python shared/new.py $P`. Anlatımı `work/narration.txt`'ye yaz:
- İlk cümle başlığı söyler. Ardından ilk 1,5 saniyede görünür bir olay başlar.
- Omurga: gündelik gözlem ya da yanlış beklenti → deney/olay → nedeni → sonuç. Tek video, tek fikir.
- Kısa cümle, günlük sözcük. Terim ilk geçtiğinde görüntüyle tanıtılır.
- Yaygın kavram yanılgısı varsa göster ve olayla çürüt; kuralın nedeni bir cümleyle açıkça söylenir.

**Burada dur:** tam metni, karakter sayısını, seçtiğin stili ve kazanımı kullanıcıya göster, onay al.

### 3. Ses ve zaman
`voice` (kredi, bir kez) → `align`. Kelime zamanları gerçek sesten ölçülür; süreyi eşit bölmek hizalama değildir. Teknik sözcüklerin okunuşunu ASR çıktısından denetle.

### 4. Çekim planı
`shots.json`: her çekim gerçek bir kelimeye bağlanır (`word_index` + `expect`) ve önce → eylem → sonra durumunu yazar. `plan` bunu `work/storyboard.json`'a çevirir. Beş ve daha çok çekimde en az 3 çekim ailesi ve 3 ölçek; art arda üç çekim aynı dünyada geçmez. Denetim kalırsa tasarımı düzelt, sayıyı tutturmak için metin uydurma.

### 5. Çizim
- `src/shots.tsx`: çekim başına bir bileşen `({ g, W })`. Hareket `g` (saniye) ve `W[n]` (kelime başlangıcı) ile hesaplanır. `Math.random`, `Date`, CSS animasyonu yok.
- İlk çekim `TitleOpener`; `production.json` → `opener.lines`.
- Çizim kitleri: `shared/remotion/` (`art`, `brick`, `sticker`, `pen`), uzay ve tahta sahneleri `shared/cizgi/mekanlar/Uzay.tsx`.
- **Renk anlam taşır ve film boyu değişmez** (ör. kırmızı kuvvet, mavi sıvı, yeşil yalnızca doğru).
- Ok uzunluğu büyüklükle orantılı, yönü doğru; ölçekli çizimde cm/px sabit.
- Filmin tamamını kurmadan önce zor bir çekimin karesini render edip bak (`render stills <id>`).

### 6. Render ve denetim
`render stills` → `render` → `verify checks` → `verify asr`. Kareleri gerçekten aç ve incele; son karelere de bak. `editorial.json` yalnızca videoyu gerçekten izleyip dinleyen biri tarafından doldurulur; yapılmadıysa "izlenmedi" diye yaz.

### 7. Teslim
MP4'ün yolu, caption ve 5 hashtag (kopyalanabilir biçimde), geçen ve geçmeyen kapılar, doğrulanamayan noktalar.

## Zayıf videoda hızlı tanı

- **Baştan sona aynı ekran:** hikâyeyi koru, 2–3 çekimi başka ölçekte ya da mekânda yeniden kur.
- **Yazı hareketten çok:** anlatımdaki fiili görünür işleme çevir, ana nesneyi büyüt.
- **Şema var, olay yok:** girdi → değişim → sonuç göster; değişmeyen şemayı at.
- **Kapılar geçti ama video sıkıcı:** kapılar yalnızca teknik hatayı yakalar; en zayıf çekimi başka bir mekanizmayla yeniden yap.
