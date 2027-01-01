"""Konuşan karakterin ağız açıklığı, gerçek sesten: public/voice.wav'ın kare başına RMS zarfı -> src/mouth.json ({fps, v: 0-100}).

  python shared/run.py Fen/<ad> mouth        (önce `plan`: public/voice.wav ve src/data.json gerekir)

Hiçbir şey tahmin edilmez ya da elle yazılmaz: değer dışa aktarılan konuşmanın zarfıdır (gürültü tabanı ve tepe yüzdeliklerle
normalleştirilir, sessizlik = kapalı ağız). Hangi karakterin ne zaman konuştuğunu çekim kodu seçer: shared/cizgi/kit.tsx -> agiz().
Çizgi film skill'i (.claude/skills/cizgi-film) ve sunucu karakterli videolar için."""
import json
import subprocess

import numpy as np
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from reelpath import FFMPEG, production_dir, require  # noqa: E402

R = require(production_dir())
data = json.loads((R / 'src/data.json').read_text(encoding='utf-8'))
fps, n = data['fps'], data['durationInFrames']
pcm = subprocess.run([FFMPEG, '-v', 'error', '-i', str(R / 'public/voice.wav'),
                      '-ac', '1', '-ar', '16000', '-f', 's16le', '-'], capture_output=True, check=True).stdout
a = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768
hop = 16000 / fps
win = lambda i: a[int(max(0, (i + .5) * hop - hop)):int(min(len(a), (i + .5) * hop + hop))]
rms = np.array([float(np.sqrt(np.mean(win(i) ** 2))) if len(win(i)) else 0.0 for i in range(n)])
floor, top = np.percentile(rms, 12), np.percentile(rms, 90)
v = np.clip((rms - floor) / (top - floor + 1e-9), 0, 1)
v = np.convolve(v, [0.25, 0.5, 0.25], mode='same')
v = np.where(v < 0.12, 0, v) ** 0.85
(R / 'src/mouth.json').write_text(json.dumps({'fps': fps, 'v': [int(round(x * 100)) for x in v]}), encoding='utf-8')
print('src/mouth.json:', n, 'frames; open', int((v > 0).sum()), f'({(v > 0).mean() * 100:.0f}%)')
