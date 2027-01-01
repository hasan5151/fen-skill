"""Hoca + Selin: kısık ses efektleri (ses/*.wav). Kodla üretilir, kayıt ya da lisanslı dosya yok; sabit tohum, her çalıştırmada aynı dosyalar.
  alkis1-3  tek el çırpması (üç ayrı tını, art arda aynı ses duyulmasın) · pit  tahtaya konan parça · parilti  doğru cevap
Kit (Sesler) bunları kendisi yerleştirir ve konuşmanın altında tutar.
  .venv/Scripts/python shared/hoca-selin/sesler.py"""
import sys, wave
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import numpy as np
from yamalar import varliklar

SR = 48000; an = lambda sn: np.arange(int(sn * SR)) / SR
def bant(x, alt, ust):
    """yumuşak bant geçiren süzgeç (Hz)"""
    f = np.fft.rfftfreq(len(x), 1 / SR); return np.fft.irfft(np.fft.rfft(x) * np.exp(-(np.log(np.maximum(f, 1) / np.sqrt(alt * ust)) / (np.log(ust / alt) / 2)) ** 2), len(x))
def alkis(r): t = an(.12); return bant(r.normal(0, 1, len(t)), 700, 2600) * np.exp(-t * 55)
def pit(r, f=400): t = an(.14); return np.sin(2 * np.pi * (f * t - f * 1.3 * t * t)) * np.exp(-t * 34) + .25 * bant(r.normal(0, 1, len(t)), 300, 1400) * np.exp(-t * 60)
def parilti():
    t = an(.9); return sum(np.where(t >= i * .075, np.sin(2 * np.pi * f * (t - i * .075)) * np.exp(-np.maximum(t - i * .075, 0) * 7), 0) for i, f in enumerate((1047, 1319, 1568, 2093)))

def kaydet(ad, x):
    with wave.open(str(HERE / f'ses/{ad}.wav'), 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x / np.abs(x).max() * .9 * 32767).astype(np.int16).tobytes())
    print(f'ses/{ad}.wav', round(len(x) / SR, 2), 'sn')

if __name__ == '__main__':
    (HERE / 'ses').mkdir(exist_ok=True); r = np.random.default_rng(3)
    for i in (1, 2, 3): kaydet(f'alkis{i}', alkis(r))
    kaydet('pit', pit(r)); kaydet('parilti', parilti()); varliklar()
