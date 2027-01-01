# shared/: video skill'lerinin ortak altyapısı

Bütün videolar buradaki tek kopyayı kullanır; video klasörüne kopyalanmaz. Bir videoya farklı sürüm gerekiyorsa aynı adlı dosya o videonun klasörüne konur, `run.py` önce onu çalıştırır.

| Yol | İçerik |
|---|---|
| `new.py` | Yeni video klasörü: `python shared/new.py Fen/<ad>` ya da `Fizik/<ad>` |
| `run.py` | Adım başlatıcı: `python shared/run.py Fen/<ad> <adım>` |
| `sablon/`, `seed/` | Yeni videoya kopyalanan iskelet ve taslaklar |
| `pipeline/` | `voice` (ElevenLabs), `diyalog` (Hoca + Selin, iki ses), `align` (kelime zamanını sesten ölçer), `plan` (storyboard, altyazı, zaman çizelgesi), `words` (kelime numarası denetimi), `mouth` (sesten ağız), `efekt` (kodla ses efekti), `verify` (kapılar), `strip` (kare şeridi) |
| `remotion/` | `render.mjs`, açılış (`opener.tsx`), palet ve yardımcılar (`art.tsx`), çizim kitleri: `brick.tsx` (oyuncak tuğla), `sticker.tsx` (çıkartma), `pen.tsx` (kareli defter ve kalem) |
| `html/render_kagit.mjs` | Kâğıt kolaj sahnesini MP4'e çevirir |
| `cizgi/` | Çizgi film kiti, karakterler, mekânlar, dizi hafızası (`seriler.json`) |
| `hoca-selin/` | Hoca + Selin sahnesi, pozlar, ağız ve göz yamaları, hareketli kol/baş katmanları, kısık efektler |
| `fonts/`, `licenses/` | Yazı tipleri ve lisans metinleri |

## Adımlar

`P=Fen/<ad>` ya da `P=Fizik/<ad>`.

```bash
python shared/run.py $P voice [s22 | use:s22 | rebuild]   # kredi harcar; raw-voice.mp3 varsa istek atmaz
python shared/run.py $P align                             # kelime zamanlarını sesten ölçer
python shared/run.py $P plan [--no-audio]                 # storyboard.json, captions.json, src/data.json, captions.srt
python shared/run.py $P words [save | check]              # src/ içindeki W[n] hangi kelime
python shared/run.py $P diyalog [say | hoca:s22 | use:hoca-s22]   # Hoca + Selin: voice + align yerine
python shared/run.py $P mouth | efekt                     # ağız hareketi, ses efektleri
python shared/run.py $P render [stills [id,id] | frame 0,120 | preview]
python shared/run.py $P render_kagit stills 0,1.5 | final # kâğıt kolaj
python shared/run.py $P verify checks | asr
python shared/run.py $P strip [sn [süre [fps]]]
```

Video yazan her adımdan önce storyboard denetimi ve kelime numarası denetimi çalışır; biri kalırsa render başlamaz. Bilerek atlamak için `--skip-gate`.

## Yazı tipleri

- **Remotion:** `import { sharedFont } from '../../../shared/fonts/fonts'`, sonra `sharedFont('Archivo.ttf')`.
- **Kâğıt kolaj HTML'i:** `url('../../shared/fonts/Archivo.ttf')`.
- **Altyazı ölçümü:** `production.json` → `caption_font`.
