"""Hoca + Selin: kaynak/hoca.webp ve kaynak/selin.webp poz sayfalarını (3x2, düz pembe zemin) ayrı şeffaf
PNG'lere ayırır (poz/), beyaz çıkartma kenarı ekler ve sahnenin nötr keçe dokusunu üretir. Sonra sırayla yamalar.py ve katmanlar.py çalıştırılır.
  .venv/Scripts/python shared/hoca-selin/hazirla.py [kontrol-sayfasi.png]"""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
HERE = Path(__file__).resolve().parent
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

POZ = {'hoca': ['anlat', 'parmak', 'dusun', 'kol', 'alkis', 'selam'],
       'selin': ['tamam', 'anlat', 'kafa', 'sok', 'not', 'zipla']}
HW, UP, BASE, H = 170, 405, 405, 420      # tuval (kaynak px): yarı genişlik, taban çizgisi, yükseklik
S = 2.4; KENAR = 13                       # büyütme, beyaz kenar (büyütülmüş px)
LEKE = {('selin', 'anlat'): (480, 495, 514, 606)}      # kenardan uzakta, arada kalmış pembe zemin (tuval px): koltuk altı

def bulanik(x, s):
    n = int(3 * s + 1); k = np.exp(-np.arange(-n, n + 1) ** 2 / (2 * s * s)); k /= k.sum()
    p = np.pad(x, n)
    p = sum(c * p[i:i + x.shape[0], :] for i, c in enumerate(k))
    return sum(c * p[:, i:i + x.shape[1]] for i, c in enumerate(k))

def matte(rgb, koru=None):
    bg = np.median(np.concatenate([rgb[:6].reshape(-1, 3), rgb[-6:].reshape(-1, 3)]), axis=0)
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    pembe = np.minimum(r - g, b - g) / min(bg[0] - bg[1], bg[2] - bg[1])
    a = 1 - np.clip((pembe - .10) / .70, 0, 1)
    yakin = np.asarray(Image.fromarray(((pembe > .45) * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(11))) > 0
    if koru: x0, y0, x1, y1 = koru; a[y0:y1, x0:x1] = 1.0      # mor silgi (Selin'in kalemi) pembe zemin sanılmasın
    f = np.clip((rgb - (1 - a[..., None]) * bg) / np.maximum(a[..., None], .12), 0, 255)
    # kenar bandında (webp renk sızıntısı) renk içeriden taşınır, parlaklık pikselin kendisinden gelir
    ic = np.asarray(Image.fromarray((((a > .97) & (r - g < np.where(rgb @ np.array([.3, .59, .11]) > 135, 82, 110)) & ((b < g - 8) | (r <= g + 25))) * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(5))) > 0
    ext, w = f * ic[..., None], ic.astype(float)
    dolu = np.zeros_like(f); kalan = np.ones(a.shape, bool)
    for s in (1.2, 2.5, 5, 10):
        bw = bulanik(w, s); m = kalan & (bw > .04)
        for k in range(3): dolu[..., k][m] = (bulanik(ext[..., k], s) / np.maximum(bw, 1e-4))[m]
        kalan &= ~m
    lum = lambda c: c @ np.array([.3, .59, .11])
    kat = np.clip(lum(f) / np.maximum(lum(dolu), 1), .72, 1.25) * (a > .5) + (a <= .5)
    band = ~ic & yakin & ~kalan
    f = np.where(band[..., None], dolu * kat[..., None], f)
    kalinti = np.minimum(f[..., 0] - f[..., 1], f[..., 2] - f[..., 1])
    a = np.where(yakin & (kalinti > 38), 0.0, a)                       # dar boşlukta kalan zemin -> beyaz pay
    f[..., 2] = np.where(yakin & (f[..., 0] > f[..., 1]), np.minimum(f[..., 2], f[..., 1]), f[..., 2])
    if koru: f[y0:y1, x0:x1] = rgb[y0:y1, x0:x1]; a[y0:y1, x0:x1] = 1.0
    return np.clip(f, 0, 255), a

def daire_genislet(a, r):
    y, x = np.mgrid[-r:r + 1, -r:r + 1]; k = ((x * x + y * y) <= r * r).astype(float)
    s = (a.shape[0] + 2 * r, a.shape[1] + 2 * r)
    c = np.fft.irfft2(np.fft.rfft2(a, s) * np.fft.rfft2(k, s), s)[r:r + a.shape[0], r:r + a.shape[1]]
    return np.clip(c / 6, 0, 1)

def kutu(a, n):
    """kutu bulanıklığı (ilk iki eksen), yarıçap n"""
    for e in (0, 1):
        c = np.cumsum(np.pad(a, [(n + 1, n) if i == e else (0, 0) for i in range(a.ndim)]), e); u = c.shape[e]
        a = (np.take(c, np.arange(2 * n + 1, u), e) - np.take(c, np.arange(0, u - 2 * n - 1), e)) / (2 * n + 1)
    return a

def leke(a, ek=None):
    """Parmak ve saç uçlarında kalan pembe zemin çevredeki ten/saç/kazak rengini alır. Yalnızca saydam zemine yakın piksellere (ve ek kutuya) bakar: ağız içi ve mor kalem uzak kalır."""
    r, g, b, al = (a[..., k] for k in range(4)); buyut = lambda m, n: np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(n))) > 0
    yakin = buyut(al < 128, 49)
    if ek: yakin[ek[1]:ek[3], ek[0]:ek[2]] = True
    m = buyut(yakin & (al > 5) & (r - g > 32) & (b > g + 2), 5); kaynak = (~m & (al > 245) & (r - b > 25)).astype(float); c, kalan = a.copy(), m.copy()
    for n in (2, 4, 8, 16):
        w = kutu(kaynak, n); y = kalan & (w > .06); c[y, :3] = kutu(a[..., :3] * kaynak[..., None], n)[y] / w[y][:, None]; kalan &= ~y
    return c

def ham(ad, poz):
    """Pozun kenarsız hâli: 816x1008 RGBA (0-255), beyaz pay yok. katmanlar.py de buradan keser."""
    i = POZ[ad].index(poz); im = np.asarray(Image.open(HERE / f'kaynak/{ad}.webp').convert('RGB')).astype(float); cx, cy = (i % 3) * 416, (i // 3) * 416
    f, a = matte(im[cy:cy + 416, cx:cx + 416], (180, 154, 204, 178) if (ad, poz) == ('selin', 'not') else None)
    ys = np.where((a > .5).sum(1) > 3)[0]; taban = ys.max()
    if poz == 'zipla': taban, mx = 397, 193                         # havada: diğer pozların taban çizgisi
    else:
        xs = np.where((a[taban - 25:taban] > .5).any(0))[0]; mx = (xs.min() + xs.max()) / 2
    t = np.zeros((H, 2 * HW, 4)); ox, oy = int(round(HW - mx)), BASE - taban
    for y in range(416):
        ty = y + oy
        if 0 <= ty < H:
            x0, x1 = max(0, -ox), min(416, 2 * HW - ox)
            t[ty, x0 + ox:x1 + ox, :3] = f[y, x0:x1] * a[y, x0:x1, None]; t[ty, x0 + ox:x1 + ox, 3] = a[y, x0:x1] * 255
    boy = (int(2 * HW * S), int(H * S))
    kn = [np.asarray(Image.fromarray(t[..., k].astype(np.float32)).resize(boy, Image.LANCZOS)) for k in range(4)]
    al = np.clip(kn[3] / 255, 0, 1); al = np.clip((al - .18) / .74, 0, 1)
    renk = np.stack([np.clip(k / np.maximum(kn[3] / 255, .02), 0, 255) for k in kn[:3]], -1)
    renk = np.asarray(Image.fromarray(renk.astype(np.uint8)).filter(ImageFilter.UnsharpMask(2.4, 70, 2))).astype(float)
    return leke(np.dstack([renk, al * 255]), LEKE.get((ad, poz)))

def pay(al):
    """beyaz çıkartma kenarının örtüsü (0-1)"""
    dis = daire_genislet((al > .5).astype(float), KENAR)
    return np.asarray(Image.fromarray((dis * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.6))) / 255

BEYAZ = np.array([252, 249, 242.])
def bir(i):
    ad, poz = i; a = ham(ad, poz); al = a[..., 3] / 255
    p = Image.fromarray(np.dstack([a[..., :3] * al[..., None] + BEYAZ * (1 - al[..., None]), np.maximum(pay(al), al) * 255]).round().astype(np.uint8))
    p.save(HERE / f'poz/{ad}-{poz}.png', optimize=True); return ad, poz, p.resize((340, 420), Image.LANCZOS)

def kes():
    kontrol = Image.new('RGB', (6 * 340, 2 * 420), (120, 160, 140))
    with ProcessPoolExecutor(6) as ex:
        for n, (ad, poz, m) in enumerate(ex.map(bir, [(ad, poz) for ad, ps in POZ.items() for poz in ps])):
            kontrol.paste(m, (n % 6 * 340, n // 6 * 420), m); print(ad, poz)
    if len(sys.argv) > 1: kontrol.save(sys.argv[1])

def kece():
    """nötr gri keçe: kısa lifler + bulutsu ton farkı; sahnede 'overlay' ile bütün parçalara biner"""
    rng = np.random.default_rng(7); W, Hh = 1080, 1920
    im = Image.new('L', (W, Hh), 128); d = ImageDraw.Draw(im)
    for _ in range(150000):
        x, y = rng.uniform(0, W), rng.uniform(0, Hh); a = rng.uniform(0, np.pi); L = rng.uniform(5, 17)
        d.line([x, y, x + L * np.cos(a), y + L * np.sin(a)], fill=int(np.clip(128 + rng.normal(0, 30), 40, 215)), width=int(rng.integers(1, 3)))
    a = np.asarray(im.filter(ImageFilter.GaussianBlur(.7))).astype(float)
    bulut = np.asarray(Image.fromarray(rng.uniform(0, 255, (24, 14)).astype(np.uint8)).resize((W, Hh), Image.BICUBIC)).astype(float)
    a = 128 + (a - a.mean()) * 1.05 + (bulut - bulut.mean()) * .07
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(HERE / 'poz/kece.jpg', quality=88)

if __name__ == '__main__':
    kes()
    if not (HERE / 'poz/kece.jpg').exists(): kece()
