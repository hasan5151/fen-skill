"""Çizgi film ses efektlerini KODLA üretir (kayıt ya da lisanslı dosya yok; sabit tohum, her çalıştırmada aynı dosyalar).

  python shared/run.py Fen/<ad> efekt     -> Fen/<ad>/public/efekt/{pop,vuus,zil,roket,parilti,adim}.wav

Videoda kullanımı: shared/cizgi/kit.tsx -> <Efektler list=[{ ad: 'pop', s: W[12], ses: 0.35 }] fps={data.fps} />.
Yeni efekt: aşağıya bir fonksiyon yaz, main() içindeki listeye ve kit.tsx -> Efekt tipine ekle."""
import math
import random
import struct
import wave
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from reelpath import production_dir, require  # noqa: E402

SR = 44100
KOK = require(production_dir())


def yaz(ad, ornekler):
    tepe = max(1e-9, max(abs(x) for x in ornekler))
    hedef = KOK / 'public/efekt' / f'{ad}.wav'
    hedef.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(hedef), 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes(b''.join(struct.pack('<h', int(32767 * 0.85 * x / tepe)) for x in ornekler))
    print('  efekt:', hedef.relative_to(KOK))


def zarf(i, n, atak=0.01, dus=4.0):
    t = i / SR
    return min(1.0, t / atak) * math.exp(-dus * t / (n / SR))


def pop():
    n = int(SR * 0.18)
    return [math.sin(2 * math.pi * (900 - 2500 * i / n) * i / SR) * zarf(i, n, 0.002, 5) for i in range(n)]


def vuus(r):
    n = int(SR * 0.55); y = 0.0; out = []
    for i in range(n):
        k = 0.02 + 0.25 * math.sin(math.pi * i / n)            # süpürülen alçak geçiren filtre
        y += k * (r.uniform(-1, 1) - y)
        out.append(y * math.sin(math.pi * i / n))
    return out


def zil():
    n = int(SR * 1.2)
    return [sum(a * math.sin(2 * math.pi * f * i / SR) for f, a in ((1320, 1), (2640, .4), (3960, .2))) * zarf(i, n, 0.003, 5) for i in range(n)]


def roket(r):
    n = int(SR * 2.2); y = 0.0; out = []
    for i in range(n):
        y += 0.04 * (r.uniform(-1, 1) - y)
        gur = 0.6 + 0.4 * math.sin(2 * math.pi * 7 * i / SR)
        out.append((y * gur + 0.3 * math.sin(2 * math.pi * 55 * i / SR) * y) * min(1, i / (SR * 0.25)) * min(1, (n - i) / (SR * 0.6)))
    return out


def parilti():
    notalar = [1568, 1976, 2349, 3136]; d = int(SR * 0.09); out = []
    for j, f in enumerate(notalar):
        n = d * (2 if j == len(notalar) - 1 else 1)
        out += [math.sin(2 * math.pi * f * i / SR) * zarf(i, n, 0.002, 3) * 0.7 for i in range(n)]
    return out


def adim(r):
    out = []
    for _ in range(2):
        n = int(SR * 0.12); y = 0.0
        for i in range(n):
            y += 0.3 * (r.uniform(-1, 1) - y)
            out.append((y + 0.6 * math.sin(2 * math.pi * 120 * i / SR)) * zarf(i, n, 0.002, 6))
        out += [0.0] * int(SR * 0.18)
    return out


def main():
    r = random.Random(7)   # sabit tohum: aynı dosya
    for ad, f in (('pop', pop), ('vuus', lambda: vuus(r)), ('zil', zil), ('roket', lambda: roket(r)), ('parilti', parilti), ('adim', lambda: adim(r))):
        yaz(ad, f())


if __name__ == '__main__':
    main()
