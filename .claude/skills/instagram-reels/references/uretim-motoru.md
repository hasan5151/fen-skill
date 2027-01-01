# Render motoru

- **Remotion** (React + TypeScript + SVG). İskelet `shared/sablon/`, `python shared/new.py Fen/<ad>` ile kopyalanır. Kâğıt kolaj HTML/SVG'dir ve `render_kagit` ile çıkar.
- Ölçüm ve kodlama: `ffmpeg`, `ffprobe` (`node_modules/` içinde; `run.py` PATH'e ekler).
- Remotion belgeleri: [API](https://www.remotion.dev/docs/api), [ses](https://www.remotion.dev/docs/media/audio), [lisans](https://www.remotion.dev/docs/license). Seçenekleri kurulu sürümle doğrula.

## Video klasörü

```text
Fen/<ad>/            (lise: Fizik/<ad>/)
  production.json    id, başlık, opener.lines, altyazı ölçüsü
  shots.json         çekim planı (elle yazılır)
  src/               index.tsx, shots.tsx; data.json'u plan üretir
  public/            voice.wav ve videoya özgü görseller
  work/              narration.txt, raw-voice.mp3, storyboard.json, captions.json
  output/            reel.mp4, captions.srt, review/
  post.md            paylaşım paketi, kazanım, kaynaklar
```

## Aynı kare, aynı görüntü

- Animasyon `frame` ve `fps`'ten hesaplanır. `Date.now()`, `Math.random()`, ağdan gelen varlık ve CSS animasyonu yok; rastgelelik gerekiyorsa sabit tohum.
- Kare = ms / 1000 × fps; saniye, milisaniye ve kareyi karıştırma.
- Renk karıştırıcılara 6 haneli renk ver (`#000000`; `#000` değil).

## Komutlar

```bash
python shared/run.py $P render stills [id,id]    # çekim başına önce / eylem / sonra karesi → work/qa/
python shared/run.py $P render frame 120,2174    # belirli kareler
python shared/run.py $P render preview           # yarım boy
python shared/run.py $P render                   # final: output/reel.mp4
```

## İlkeler

- Çekim başına ayrı bileşen; tek dev bileşen yok.
- Fiziksel değerler hesap fonksiyonunda durur, çizim onları okur.
- Çekimin **son karesine** de bak: çakışma, kesilen yazı, yarım kalan sayaç orada görünür.
- Aynı anda tek render çalıştır. Bellek yetmezse `RENDER_CONCURRENCY=4`. Yeni render alınmadan son iyi MP4 silinmez.
- Remotion "Target closed" derse önce çizim kodundaki hatayı ara (tanımsız değer), sonra belleği.
