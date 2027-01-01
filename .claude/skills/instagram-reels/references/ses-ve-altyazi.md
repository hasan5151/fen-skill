# Ses, zaman ve altyazı

Ses kararları `AGENTS.md` → "Ses" bölümündedir. Burada zamanlama ve altyazı var.

## Sıra

Onaylı senaryo → `voice` (tek istek) → `align` → `plan` → çizim → render → `verify asr`.

- `voice`: `work/raw-voice.mp3` varsa API'ye gitmez. Yeni çekim kredi harcar (`voice s22`, seçmek için `voice use:s22`).
- `align`: kelime zamanlarını sesten yeniden ölçer (çevrimdışı Whisper). ElevenLabs'in verdiği zamanlar sesten 0,2–1 sn erken gelebildiği için bu adım atlanmaz.
- Süreyi karakter sayısından bölmek hizalama değildir.

## Okunuş

Ekranda görünen ile söylenen ayrılır: `{söylenen|ekranda}`.

| Ekranda | Anlatımda |
|---|---|
| 100 Pa | `{yüz pascal\|100 Pa}` |
| 9,8 m/s² | `{dokuz virgül sekiz metre bölü saniye kare\|9,8 m/s²}` |
| F = m·a | `{kuvvet eşittir kütle çarpı ivme\|F = m·a}` |
| DNA | `{de-ne-aa\|DNA}` |
| 10⁻⁵ | `{on üzeri eksi beş\|10⁻⁵}` |

- Kapanan parantezden hemen sonra noktalama gelmez. İstekten önce şu boş dönmeli: `grep -nE '\}[,.:;?!]' work/narration.txt`
- Boşluk içeren parça tek altyazı kelimesi sayılır. Uzunsa `production.json` → `caption_box_px` değerini 840 yap ve kareye bak.
- Cevap şıkkı harf ve değerle birlikte söylenir ("C şıkkı, yirmi newton"); B ile D seste karışabilir.
- Whisper "eksi" sözcüğünü yutabilir; `verify asr` eksik gösterirse hemen yeni ses isteme, o bölümü ayrıca dinlet.

## Altyazı

- Şablondaki gibi öbek öbek gelir, söylenen kelime renklenir; en az 50 px, alttan 330 px yukarıda, en çok iki satır.
- Açılış ekranı kaybolunca başlar.
- Açık zeminde koyu yazı ve açık hale, koyu zeminde beyaz yazı kullan.
- Çizimle çakışıyorsa çizimi taşı, altyazıyı kaldırma.

## Ses denetimi

- `plan` konuşmayı yaklaşık −15 LUFS'a getirir. `verify checks` çıkan MP4'ü yeniden ölçer.
- Son kelime kesilmemeli; arka plan müziği konuşmayı örtmemeli.
- Ajan sesi kulakla denetleyemez: bunu söyle, şüpheli saniyeleri kullanıcıya yaz.
