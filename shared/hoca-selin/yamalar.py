"""Hoca + Selin: hazır pozlardan canlılık yamaları (poz/ -> yama/ + agiz.json, goz.json, varliklar.ts). Yeni görsel gerekmez.
  ağız   dudak çizgisinden aşağısı (alt dudak + çene) kaydırılır, arası ağız içiyle doldurulur; 3 kademe, 0 = kapalı
  göz    yarı ve kapalı göz kapağı (selin-zipla zaten kapalı)
  kalem  selin-not: el + kalem ayrı katman, defter önde · kaşı  selin-kafa: el ayrı katman
Yeni poz gelirse P, GOZ (ve gerekirse EL/KASI) tablolarına noktaları eklenir; tuval hazirla.py ile aynıdır (816x1008).
  .venv/Scripts/python shared/hoca-selin/yamalar.py [kontrol-klasoru]"""
import json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
import numpy as np
from PIL import Image

# dudak çizgisi: sol köşe, orta, sağ köşe (hazirla.py tuvali, 816x1008) · cene: hareketin söndüğü mesafe · acik: pozun kendi ağız açıklığı
P = {
 'hoca-anlat': dict(d=[(385, 271), (415, 282), (452, 268)], cene=52), 'hoca-parmak': dict(d=[(376, 274), (410, 286), (442, 276)], cene=50),
 'hoca-dusun': dict(d=[(365, 274), (396, 277), (424, 284)], cene=26, en=8), 'hoca-kol': dict(d=[(370, 291), (400, 282), (430, 277)], cene=48),
 'hoca-alkis': dict(d=[(375, 274), (410, 282), (445, 275)], cene=50), 'hoca-selam': dict(d=[(374, 273), (408, 286), (444, 276)], cene=50),
 'selin-tamam': dict(d=[(356, 300), (386, 312), (427, 298)], cene=46), 'selin-kafa': dict(d=[(385, 327), (401, 315), (422, 316)], cene=40, en=11),
 'selin-not': dict(d=[(401, 325), (431, 337), (456, 334)], cene=34, en=11),
 'selin-anlat': dict(d=[(358, 298), (391, 303), (428, 299)], cene=58, acik=20), 'selin-sok': dict(d=[(391, 325), (409, 311), (427, 324)], cene=52, acik=19),
 'selin-zipla': dict(d=[(379, 292), (415, 297), (451, 302)], cene=62, acik=31),
}
def kontrol(im, ad):
    if len(sys.argv) > 1: im.save(Path(sys.argv[1]) / f'{ad}-kademe.png')
sm = lambda t: (lambda x: x * x * (3 - 2 * x))(np.clip(t, 0, 1))

def ornekle(im, x, y):
    y0 = np.clip(np.floor(y).astype(int), 0, im.shape[0] - 2); f = np.clip(y - y0, 0, 1)[..., None]
    return im[y0, x] * (1 - f) + im[y0 + 1, x] * f

def yama(im, p, kademe):
    (lx, ly), (mx, my), (rx, ry) = p['d']; c = np.polyfit([lx, mx, rx], [ly, my, ry], 2)
    x0, x1 = lx - 6, rx + 7; y0 = int(min(ly, my, ry)) - 8; y1 = int(max(ly, my, ry)) + p['cene'] + 14 + p.get('acik', 0)
    Y, X = np.mgrid[y0:y1, x0:x1].astype(float); xi = X.astype(int)
    u = (X - (lx + rx) / 2) / ((rx - lx) / 2); prof = np.sqrt(np.clip(1 - u ** 2, 0, 1)); dudak = np.polyval(c, X)
    son = lambda ys: 1 - sm(((ys - dudak) / p['cene'] - .30) / .70)
    if 'acik' in p:                                     # poz zaten açık: kapatmak için alt dudak yukarı çekilir (3 = pozun kendisi)
        cek = p['acik'] * .72 * (1 - kademe / 3) * prof; kal = p['acik'] * prof - cek
        ys = Y + cek
        for _ in range(12): ys = Y + cek * son(ys - p['acik'] * prof)
        out = ornekle(im, xi, np.where(Y > dudak + kal, ys, Y))
    else:
        ac = p.get('en', 15) * kademe / 3 * prof
        ys = Y - ac
        for _ in range(12): ys = Y - ac * son(ys)
        alt = Y > dudak
        out = ornekle(im, xi, np.where(alt, np.maximum(ys, dudak), Y))
        ic = np.clip(Y - dudak + .5, 0, 1) * np.clip(dudak + ac - Y + .5, 0, 1) * (ac > .8)
        t = np.clip((Y - dudak) / np.maximum(ac, 1), 0, 1)
        renk = np.array([58, 20, 20.]) * (1 - t[..., None]) + np.array([92, 30, 30.]) * t[..., None]
        dil = sm((t - .55) / .25) * sm((.72 - np.abs(u)) / .2) * (kademe >= 2)
        renk = renk * (1 - dil[..., None]) + np.array([196, 92, 88.]) * dil[..., None]
        dis_h = np.minimum(ac * .36, 4.6); dis = np.clip(dudak + 1 + dis_h - Y + .5, 0, 1) * np.clip(Y - dudak - .6, 0, 1) * sm((.80 - np.abs(u)) / .12) * (kademe >= 2)
        renk = renk * (1 - dis[..., None]) + np.array([244, 236, 222.]) * dis[..., None]
        out[..., :3] = out[..., :3] * (1 - ic[..., None]) + renk * ic[..., None]
    return Image.fromarray(np.clip(out, 0, 255).round().astype(np.uint8)), x0, y0

def yamalar():
    yer = {}
    kon = Image.new('RGB', (12 * 150, 4 * 150), (90, 130, 110))
    for i, (ad, p) in enumerate(P.items()):
        tam = Image.open(HERE / f'poz/{ad}.png'); im = np.asarray(tam).astype(float); acik = 'acik' in p
        for k in range(4):
            y = None
            if (k > 0) if not acik else (k < 3):
                y, x0, y0 = yama(im, p, k); y.save(HERE / f'yama/{ad}-{k}.png'); yer[ad] = dict(x=x0, y=y0, w=y.width, h=y.height, ilk=0 if acik else 1, son=2 if acik else 3)
            t = tam.copy()
            if y: t.paste(y, (x0, y0))
            mx, my = p['d'][1]; m = t.crop((mx - 75, my - 85, mx + 75, my + 65)); kon.paste(m, (i * 150, k * 150), m)
    (HERE / 'agiz.json').write_text(json.dumps(yer), encoding='utf-8'); kontrol(kon, 'agiz')

# selin-not: el + kalem ayrı katman. Köşeler (330, 390)'dan 4x büyütülmüş yakın görüntüde işaretlendi.
EL = [(92,78),(100,55),(128,48),(195,92),(262,160),(322,234),(345,238),(366,252),(382,288),(412,312),(438,350),(458,395),(436,408),(405,425),(388,440),(352,470),(325,502),
      (240,500),(205,520),(180,545),(155,550),(125,522),(100,462),(98,420),(120,350),(170,300),(212,252),(232,238),(150,143)]
DEFTER = [(222,655),(490,367),(800,367),(800,560),(480,730),(240,716)]
def kalem():
    from PIL import ImageDraw, ImageFilter
    x0, y0, w, h = 330, 390, 200, 190
    im = np.asarray(Image.open(HERE / 'poz/selin-not.png').crop((x0, y0, x0 + w, y0 + h))).astype(float)
    def maske(k, buyut=0):
        m = Image.new('L', (w * 4, h * 4)); ImageDraw.Draw(m).polygon(k, fill=255)
        if buyut: m = m.filter(ImageFilter.MaxFilter(buyut * 8 + 1))
        return np.asarray(m.resize((w, h), Image.LANCZOS).filter(ImageFilter.GaussianBlur(.5))).astype(float) / 255
    el, defter, genis = maske(EL), maske(DEFTER), maske(EL, 3)
    # elin altı: çevredeki kazak rengi içeri yayılır (yalnızca birkaç piksellik kenar görünür)
    bos = np.maximum(genis, defter) > .02; dolu = im.copy(); dolu[bos] = 0; ag = (~bos).astype(float)
    # yalnızca kazak sarısı kaynak olsun
    sari = (im[..., 0] > 150) & (im[..., 2] < 95) & (im[..., 0] - im[..., 1] < 95); ag *= sari; top = np.zeros((h, w, 3)); kal = np.ones((h, w), bool)
    def bul(a, s):
        n = int(3 * s); k = np.exp(-np.arange(-n, n + 1) ** 2 / (2 * s * s)); k /= k.sum(); p = np.pad(a, n)
        p = sum(c * p[i:i + h, :] for i, c in enumerate(k)); return sum(c * p[:, i:i + w] for i, c in enumerate(k))
    for s_ in (3, 6, 12, 25):
        b = bul(ag, s_); m = kal & (b > .05)
        for q in range(3): top[..., q][m] = (bul(im[..., q] * ag, s_) / np.maximum(b, 1e-4))[m]
        kal &= ~m
    taban = im.copy(); g = genis[..., None]; taban[..., :3] = im[..., :3] * (1 - g) + top * g
    d = defter[..., None]; taban[..., :3] = taban[..., :3] * (1 - d) + im[..., :3] * d
    kay = lambda a, ad: Image.fromarray(np.clip(a, 0, 255).round().astype(np.uint8)).save(HERE / f'yama/{ad}.png')
    kay(taban, 'not-taban'); kay(np.dstack([im[..., :3], el * 255]), 'not-el'); kay(np.dstack([im[..., :3], defter * 255]), 'not-defter')

def yay(im, kaynak):
    """kaynak piksellerinin rengini bütün kutuya yayar (önce en yakın çevre)"""
    h, w = kaynak.shape; ag = kaynak.astype(float); top = np.zeros((h, w, 3)); kal = np.ones((h, w), bool)
    def bul(a, s):
        n = int(3 * s); k = np.exp(-np.arange(-n, n + 1) ** 2 / (2 * s * s)); k /= k.sum(); q = np.pad(a, n)
        q = sum(c * q[i:i + h, :] for i, c in enumerate(k)); return sum(c * q[:, i:i + w] for i, c in enumerate(k))
    for s_ in (2, 4, 8, 16, 32):
        b = bul(ag, s_); m = kal & (b > .06)
        for q in range(3): top[..., q][m] = (bul(im[..., q] * ag, s_) / np.maximum(b, 1e-4))[m]
        kal &= ~m
    return top

# göz elipsleri (cx, cy, rx, ry), hazirla.py tuvali; zıplama pozunda gözler zaten kapalı
GOZ = {
 'hoca-anlat': [(375, 209, 14, 12), (452, 203, 15, 13.5)], 'hoca-parmak': [(372, 209, 14.5, 12), (448, 212, 15, 13)], 'hoca-dusun': [(367, 202, 14, 12.5), (439, 210.5, 14, 14)],
 'hoca-kol': [(348, 221, 16.5, 12.5), (418, 208, 18, 12.5)], 'hoca-alkis': [(371.5, 210, 14.5, 12), (449, 210, 15, 12.5)], 'hoca-selam': [(376, 209, 14.5, 12), (452.5, 212.5, 14.5, 12.5)],
 'selin-tamam': [(347, 240.5, 23.5, 22), (436, 243.5, 26.5, 22.5)], 'selin-anlat': [(351, 238, 24, 21.5), (439, 243.5, 26, 23)], 'selin-kafa': [(347, 260, 24.5, 21.5), (433, 242, 26.5, 22)],
 'selin-sok': [(363, 244, 26, 23.5), (455.5, 244, 27, 23.5)], 'selin-not': [(395.5, 266.5, 27, 22), (482, 273, 23, 21)],
}
def gozler():
    yer = {}; kon = Image.new('RGB', (11 * 180, 3 * 110), (90, 130, 110))
    for i, (ad, gz) in enumerate(GOZ.items()):
        tam = Image.open(HERE / f'poz/{ad}.png'); hoca = ad.startswith('hoca')
        x0, x1 = int(min(c[0] - c[2] for c in gz)) - 14, int(max(c[0] + c[2] for c in gz)) + 14
        y0, y1 = int(min(c[1] - c[3] for c in gz)) - 14, int(max(c[1] + c[3] for c in gz)) + 14
        im = np.asarray(tam.crop((x0, y0, x1, y1))).astype(float); Y, X = np.mgrid[y0:y1, x0:x1].astype(float)
        lum = im[..., :3] @ np.array([.3, .59, .11]); goz = np.zeros(X.shape, bool)
        for cx, cy, rx, ry in gz: goz |= ((X - cx) / (rx + (2 if hoca else 5))) ** 2 + ((Y - cy) / (ry + (2 if hoca else 5))) ** 2 < 1
        ten = ~goz & (lum > (98 if hoca else 135)) & (im[..., 0] - im[..., 2] > 35) & (im[..., 0] - im[..., 2] < 135) & (im[..., 3] > 250)
        renk = yay(im, ten); pay, yum = (1.5, .8) if hoca else (5, .3)
        yer[ad] = dict(x=x0, y=y0, w=x1 - x0, h=y1 - y0)
        for kad in (1, 2):
            out = im.copy()
            for cx, cy, rx, ry in gz:
                u = np.clip((X - cx) / rx, -1, 1); kav = np.sqrt(1 - u ** 2)
                r = np.sqrt(((X - cx) / (rx + pay)) ** 2 + ((Y - cy) / (ry + pay)) ** 2); ic = np.clip((1 - r) * rx * yum + (.5 if hoca else .1), 0, 1)
                kapak = cy + ry * (.10 + .52 * kav) if kad == 2 else cy + ry * (-.30 + .18 * kav)       # kirpik çizgisi
                t = np.clip((Y - (cy - ry)) / (2 * ry), 0, 1)
                golge = (1 - .13 * np.exp(-((t - .10) / .10) ** 2) + .035 * np.exp(-((t - .5) / .22) ** 2))[..., None]
                ust = np.clip(kapak - Y + .5, 0, 1) * ic; alt = (np.clip(Y - kapak + .5, 0, 1) * ic) if kad == 2 else 0 * ic
                for m, g_ in ((ust, golge), (alt, 1.0)): out[..., :3] = out[..., :3] * (1 - m[..., None]) + renk * g_ * m[..., None]
                kal = (1.25 if hoca else 1.9) * (.45 + .55 * kav); c = np.clip(kal - np.abs(Y - kapak) + .5, 0, 1) * np.clip((1 - np.abs(X - cx) / rx) * rx + .5, 0, 1)
                out[..., :3] = out[..., :3] * (1 - c[..., None]) + np.array([52, 26, 20.]) * c[..., None]
            y = Image.fromarray(np.clip(out, 0, 255).round().astype(np.uint8)); y.save(HERE / f'yama/{ad}-goz{kad}.png')
            t_ = tam.copy(); t_.paste(y, (x0, y0)); mx, my = (x0 + x1) // 2, (y0 + y1) // 2; m_ = t_.crop((mx - 90, my - 50, mx + 90, my + 60)); kon.paste(m_, (i * 180, kad * 110), m_)
        m_ = tam.crop((mx - 90, my - 50, mx + 90, my + 60)); kon.paste(m_, (i * 180, 0), m_)
    (HERE / 'goz.json').write_text(json.dumps(yer), encoding='utf-8'); kontrol(kon, 'goz')

# selin-kafa: saçını kaşıyan el ayrı katman. Köşeler (170, 60)'tan 4x büyütülmüş görüntüde.
KASI = [(208,772),(212,700),(232,600),(252,512),(328,420),(382,370),(440,353),(488,353),(508,360),(513,372),(503,385),(440,410),(425,450),(448,492),(466,540),(452,580),(425,612),(392,646),(366,640),(352,612),(348,680),(372,742),(384,806),(300,800)]
def kasi():
    from PIL import ImageDraw, ImageFilter
    x0, y0, w, h = 190, 120, 150, 160
    im = np.asarray(Image.open(HERE / 'poz/selin-kafa.png').crop((x0, y0, x0 + w, y0 + h))).astype(float)
    pem = Image.fromarray(((np.minimum(im[..., 0] - im[..., 1], im[..., 2] - im[..., 1] + 14) > 14) & (im[..., 3] > 200)).astype(np.uint8) * 255).filter(ImageFilter.MaxFilter(5))
    pem = np.asarray(pem) > 0; pem &= (np.mgrid[0:h, 0:w][1] > 78) & (np.mgrid[0:h, 0:w][0] < 75)       # parmak arasındaki pembe zemin lekesi -> saç rengi
    sac = (im[..., 0] - im[..., 2] > 85) & (im[..., 1] < 125) & ~pem; im[..., :3] = np.where(pem[..., None], yay(im, sac), im[..., :3])
    def maske(buyut=0):
        m = Image.new('L', (w * 4, h * 4)); ImageDraw.Draw(m).polygon([(x - (x0 - 170) * 4, y - (y0 - 60) * 4) for x, y in KASI], fill=255)
        if buyut: m = m.filter(ImageFilter.MaxFilter(buyut * 8 + 1))
        return np.asarray(m.resize((w, h), Image.LANCZOS).filter(ImageFilter.GaussianBlur(.6))).astype(float) / 255
    el, genis = maske(), maske(2); ten = (im[..., 0] > 190) & (im[..., 1] > 130) & (im[..., 2] > 85) & (im[..., 2] < 200)
    kaynak = (genis < .02) & (im[..., 3] > 250) & ~ten; g = genis[..., None]; taban = im.copy(); beyaz = np.median(im[..., :3][kaynak & (im[..., :3].min(-1) > 225)], 0)
    dis = Image.new('L', (w * 3, h * 3)); ImageDraw.Draw(dis).polygon([(0, 0), (318, 0), (318, 92), (250, 118), (200, 170), (165, 260), (150, 335), (135, 360), (0, 360)], fill=255)
    dis = np.asarray(dis.resize((w, h), Image.LANCZOS).filter(ImageFilter.GaussianBlur(1))).astype(float)[..., None] / 255
    taban[..., :3] = im[..., :3] * (1 - g) + (beyaz * dis + yay(im, kaynak) * (1 - dis)) * g
    kay = lambda a, ad: Image.fromarray(np.clip(a, 0, 255).round().astype(np.uint8)).save(HERE / f'yama/{ad}.png')
    kay(taban, 'kafa-taban'); kay(np.dstack([im[..., :3], el * 255]), 'kafa-el')
    a, b = Image.open(HERE / 'yama/kafa-taban.png'), Image.open(HERE / 'yama/kafa-el.png'); k = Image.new('RGB', (4 * 450, 480), (90, 130, 110))
    for i, r in enumerate((None, 0, 6, -6)):
        t = a.copy()
        if r is not None: e = b.rotate(-r, Image.BICUBIC, center=(55, 137)); t.alpha_composite(e)
        t = t.resize((450, 480), Image.LANCZOS); k.paste(t, (i * 450, 0), t)
    kontrol(k, 'kasi')

def varliklar():
    """kit.tsx'in içe aktardığı görsel ve ses tablosu: webpack dosyayı pakete kendisi koyar, üretimin public/ klasörüne kopya gerekmez"""
    ds = sorted(p.relative_to(HERE).as_posix() for k in ('poz', 'yama', 'katman', 'ses') if (HERE / k).is_dir() for p in (HERE / k).iterdir() if p.suffix in ('.png', '.jpg', '.wav'))
    assert len({Path(d).stem for d in ds}) == len(ds), 'aynı adlı iki dosya var (tablo anahtarı dosya adıdır)'
    sat = ['// yamalar.py, katmanlar.py ve sesler.py üretir, elle düzenlenmez.'] + [f"import v{i} from './{d}';" for i, d in enumerate(ds)]
    sat += ['export const V: Record<string, string> = {'] + [f"  '{Path(d).stem}': v{i}," for i, d in enumerate(ds)] + ['};', '']
    (HERE / 'varliklar.ts').write_text('\n'.join(sat), encoding='utf-8')

if __name__ == '__main__':
    yamalar(); kalem(); gozler(); kasi(); varliklar()
