"""Hoca + Selin: hareketli uzuvlar ve bakış (kaynak/ -> katman/ + katman.json). Yeni görsel gerekmez; pozun kendisi parçalara ayrılır.
  uzuv   önkol, el ya da baş ayrı katman. Eklemde gövde de uzuv da aynı daireyi taşır: uzuv dönünce aralık açılmaz
  kenar  her parça iki PNG: <ad>-kenar (beyaz pay) ve <ad> (renk). Kit önce bütün payları, sonra bütün renkleri çizer; dikiş yerinde pay hep doğru kalır
  bakış  göz bebeği kaydırılmış göz yaması: es = karşısındaki kişiye, tahta = yukarı, tahtaya
Yeni poz gelirse KOL / IRIS tablolarına noktaları eklenir; tuval hazirla.py ile aynıdır (816x1008). Sıra: hazirla.py, yamalar.py, katmanlar.py.
  .venv/Scripts/python shared/hoca-selin/katmanlar.py"""
import json, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from hazirla import BEYAZ, ham, pay
from yamalar import GOZ, varliklar, yay

W, H = 816, 1008; Y, X = np.mgrid[0:H, 0:W].astype(float)
# önkol: m = dirsek (x, y, daire yarıçapı; daire üstteki kol kıvrımına ve alt kenara değer), k = dirsekten ele kadar parçayı çevreleyen çokgen
KOL = {
 'hoca-selam': dict(m=(208, 414, 44), k=[(233, 380), (240, 398), (236, 428), (216, 462), (178, 452), (154, 412), (134, 340), (96, 215), (146, 156), (264, 211), (266, 262), (226, 335)]),
 'hoca-parmak': dict(m=(222, 442, 45), k=[(246, 401), (253, 420), (251, 446), (230, 494), (188, 486), (160, 440), (152, 380), (134, 320), (146, 266), (184, 196), (222, 192), (244, 258), (264, 300), (242, 346), (244, 394)]),
 'hoca-anlat': dict(m=(281, 494, 46), k=[(256, 454), (262, 461), (280, 466), (296, 480), (300, 500), (292, 524), (278, 544), (220, 548), (180, 552), (108, 530), (92, 490), (125, 452), (148, 418), (178, 418), (216, 448), (236, 456)]),
 'selin-anlat': dict(m=(268, 488, 41), k=[(253, 438), (257, 450), (268, 464), (278, 486), (280, 506), (270, 540), (238, 540), (198, 516), (164, 490), (148, 465), (100, 442), (58, 410), (60, 378), (95, 362), (134, 378), (134, 348), (166, 343), (202, 396), (230, 412)]),
 'selin-tamam': dict(m=(264, 482, 45), k=[(257, 426), (261, 438), (272, 456), (280, 480), (280, 506), (270, 538), (234, 536), (198, 510), (172, 480), (148, 440), (148, 370), (184, 350), (188, 320), (226, 320), (233, 370), (240, 400), (250, 414)]),
}
# alkış: iki el manşetiyle birlikte (sol, sağ)
SOL = [(350, 452), (356, 446), (364, 430), (373, 416), (385, 403), (396, 393), (408, 389), (417, 394), (418, 404), (414, 412), (424, 411), (431, 420), (430, 432), (420, 450), (412, 464), (404, 481), (388, 495), (377, 506), (362, 512), (342, 520), (322, 524), (318, 500), (318, 478), (326, 463)]
SAG = [(400, 504), (402, 490), (404, 476), (409, 465), (416, 456), (427, 457), (432, 448), (441, 445), (452, 450), (459, 450), (462, 436), (465, 422), (474, 412), (484, 415), (489, 426), (489, 448), (492, 462), (506, 466), (516, 478), (516, 500), (506, 520), (486, 520), (466, 522), (446, 527), (428, 524), (410, 514)]
CENE = {'hoca-kol': [(338, 312), (350, 322), (362, 331), (380, 336.5), (400, 337.5), (420, 334), (436, 324), (444, 312)], 'hoca-alkis': [(354, 308), (362, 316), (374, 326), (390, 332), (408, 334), (426, 332), (442, 324), (456, 311)]}
BOYUN = [(351, 294), (346, 321), (356, 332), (368, 341), (400, 347), (426, 340), (440, 327), (444, 313), (442, 294)]           # hoca-kol: yakanın içinden çenenin arkasına
# göz bebeği (x, y, yarıçap): koyu bölgenin ölçülen merkezi. Kaynakta -x = öbür karakterin yönü (Hoca sahnede aynalıdır)
IRIS = {
 'hoca-anlat': [(375.9, 208.4, 10.7), (446.9, 204.1, 9.6)], 'hoca-parmak': [(373.3, 209.1, 10.8), (444.3, 211.2, 10.3)], 'hoca-dusun': [(366.7, 201.3, 10.3), (436.5, 208.7, 11.3)],
 'hoca-kol': [(348, 219.4, 11.5), (418.1, 207.1, 10.2)], 'hoca-alkis': [(373.1, 210.5, 9.7), (443.3, 210.2, 9.9)], 'hoca-selam': [(377.2, 208, 10.4), (448.8, 211.7, 10.3)],
 'selin-anlat': [(358.2, 243, 15.5), (438, 246, 16.2)], 'selin-tamam': [(354.4, 244.3, 15.4), (435.8, 245, 17)], 'selin-sok': [(368.6, 248.6, 15.6), (450.6, 248.6, 15.6)],
}
YON = {'hoca': dict(es=(-5, 0), tahta=(-4, -4)), 'selin': dict(es=(-7, 0), tahta=(-5, -6))}

def poli(k, buyut=0, yum=.8):
    """çokgen maskesi 0-1; buyut = dışa doğru px"""
    m = Image.new('L', (W * 3, H * 3)); ImageDraw.Draw(m).polygon([(x * 3, y * 3) for x, y in k], fill=255)
    if buyut: m = m.filter(ImageFilter.MaxFilter(buyut * 6 + 1))
    return np.asarray(m.resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(yum))).astype(float) / 255
def maskele(a, m): b = a.copy(); b[..., 3] *= m; return b
def kaydet(a, ad): Image.fromarray(np.clip(a, 0, 255).round().astype(np.uint8)).save(HERE / f'katman/{ad}.png', optimize=True)
def parca(a, ad):
    al = a[..., 3] / 255; k = np.empty((H, W, 4)); k[..., :3] = BEYAZ; k[..., 3] = np.maximum(pay(al), al) * 255
    kaydet(a, ad); kaydet(k, f'{ad}-kenar')
def doldur(a, sil, kaynak):
    """sil bölgesi çevredeki kaynak renginden dolar"""
    ys, xs = np.where(sil > .01); k = np.s_[ys.min() - 40:ys.max() + 40, xs.min() - 40:xs.max() + 40]; b = a[k].copy(); s = sil[k][..., None]
    b[..., :3] = b[..., :3] * (1 - s) + yay(b, (kaynak & (sil < .02))[k]) * s; c = a.copy(); c[k] = b; return c

def kol(a, ad):
    x, y, r = KOL[ad]['m']; d = r - np.hypot(X - x, Y - y); k = KOL[ad]['k']                     # uzvun dairesi kenara doğru erir: dönen doku üst kola yumuşak geçer
    parca(maskele(a, np.maximum(1 - poli(k, 1), np.clip(d + .5, 0, 1))), f'{ad}-govde'); parca(maskele(a, np.maximum(poli(k), np.clip(d / 12, 0, 1))), f'{ad}-onkol')
def alkis(a, ad):
    kazak = (a[..., 2] > a[..., 0] + 8) & (a[..., 3] > 250) & (Y < 535)
    parca(doldur(a, np.maximum(poli(SOL, 4, 1.5), poli(SAG, 4, 1.5)), kazak), f'{ad}-govde'); parca(maskele(a, poli(SOL, 1)), f'{ad}-sol'); parca(maskele(a, poli(SAG, 1)), f'{ad}-sag')
def bas_cizgi(k): return [(k[0][0] - 130, k[0][1] - 20), (k[0][0] - 20, k[0][1] - 18), *k, (k[-1][0] + 20, k[-1][1] - 18), (k[-1][0] + 130, k[-1][1] - 20), (640, 20), (180, 20)]
def bas(a, ad): parca(maskele(a, poli(bas_cizgi(CENE[ad]))), f'{ad}-bas')
def bassiz(a, ad):
    """baş silinir, arkasına boyun konur (baş eğilince görünen parça); rengi pozun kendi boynundan, çenenin hemen altından gelir"""
    k = CENE[ad]; cene = np.interp(X[0], [q[0] for q in k], [q[1] for q in k]); g = a.copy(); g[..., 3] *= 1 - poli(bas_cizgi(k), 1)
    g[..., 3][((X < 347) & (Y < 320)) | ((X > 444) & (Y < 311))] = 0                                     # çene kenarından kalan ince çizgi
    nx = (388, 400, 412, 424, 434); ten = [np.median(a[int(cene[x]) + 3:int(cene[x]) + 8, x - 2:x + 3, :3].reshape(-1, 3), 0) for x in nx]
    renk = np.stack([np.interp(X[0], (346, 372) + nx, [t[i] for t in (ten[0] * .7, ten[0] * .85, *ten)]) for i in range(3)], -1)
    b = renk * (.68 + .32 * np.clip((Y - cene + 22) / 24, 0, 1))[..., None]; ga = g[..., 3:] / 255; ba = poli(BOYUN)[..., None] * (1 - ga); al = ga + ba
    parca(np.dstack([(g[..., :3] * ga + b * ba) / np.maximum(al, 1e-4), al * 255]), f'{ad}-govde')

def kabuk(m):
    """maskenin dışbükey kabuğu (köşe listesi)"""
    ys, xs = np.where(m); n = sorted(set(zip(xs.tolist(), ys.tolist()))); k = []
    for sira in (n, n[::-1]):
        u = []
        for q in sira:
            while len(u) > 1 and (u[-1][0] - u[-2][0]) * (q[1] - u[-2][1]) - (u[-1][1] - u[-2][1]) * (q[0] - u[-2][0]) <= 0: u.pop()
            u.append(q)
        k += u[:-1]
    return k
def goz_aki(a, goz, iris, koyu):
    """göz akı pikselleri (parlak, az doygun) ve göz açıklığı. Gözlük gölgesindeki gözde az çıkar: yeterince bulunana dek eşik gevşer. koyu: bebeğin kenarından kaç px açıklığa girer (Selin'de eksi: bebek kirpiğe değer, kirpik silinmesin)"""
    (cx, cy, rx, ry), (ix, iy, r) = goz, iris; enb, enk = a[..., :3].max(-1), a[..., :3].min(-1); d = np.hypot(X - ix, Y - iy); ic = np.hypot((X - cx) / rx, (Y - cy) / ry) < 1
    for fark, alt in ((60, 125), (60, 110), (66, 100), (70, 90)):
        m = ic & (enb - enk < fark) & (enk > alt) & (d > r + 1); m &= np.asarray(Image.fromarray(m).convert('L').filter(ImageFilter.BoxBlur(1))) > 110     # tek kalan pikseller (kirpik arası, çil) sayılmaz
        if (m & (d > r + 2)).sum() >= 16: return m & (d > r + 2), m | (ic & (d < r + koyu)), d
    raise SystemExit(f'göz akı bulunamadı: {goz}')
def ak_rengi(a, ak, hedef):
    """hedef piksellerin rengi: o gözün akı; yakın ve az doygun olan ağır basar (gölge geçişi korunur)"""
    sy, sx = np.where(ak); ty, tx = np.where(hedef); k = a[sy, sx, :3]
    w = ((ty[:, None] - sy) ** 2 + (tx[:, None] - sx) ** 2 + 4.) ** -1.5 * np.exp((k.min(-1) - k.max(-1)) / 12); c = np.zeros((H, W, 3)); c[ty, tx] = w @ k / w.sum(1, keepdims=True); return c
def bakis(a, ad):
    """göz açıklığı = göz akı + bebek (GOZ elipsi yalnızca arama alanı); eski bebek göz akıyla silinir, bebek kaydırılıp açıklığın içine konur"""
    kim = ad.split('-')[0]; gz = []
    for goz, iris in zip(GOZ[ad], IRIS[ad]): ak, tum, d = goz_aki(a, goz, iris, 1.5 if kim == 'hoca' else -1); gz.append((iris, d, ak, poli(kabuk(tum), 0, .6)))
    ac_t = sum(g[3] for g in gz) > 0; xs, ys = np.where(ac_t.any(0))[0], np.where(ac_t.any(1))[0]; x0, x1, y0, y1 = (int(v) for v in (xs.min() - 2, xs.max() + 3, ys.min() - 2, ys.max() + 3))
    for yon, (dx, dy) in YON[kim].items():
        out = a.copy(); kay = np.roll(a, (dy, dx), (0, 1))
        for (ix, iy, r), d, ak, ac in gz:
            for m, c in ((np.clip(r + 6 - d, 0, 1) * ac, ak_rengi(a, ak, (ac > 0) & (d < r + 6))), (np.clip(r + 1 - np.hypot(X - ix - dx, Y - iy - dy), 0, 1) * ac, kay[..., :3])):
                out[..., :3] = out[..., :3] * (1 - m[..., None]) + c * m[..., None]
        kaydet(out[y0:y1, x0:x1], f'{ad}-{yon}')
    return dict(x=x0, y=y0, w=x1 - x0, h=y1 - y0)

def poz(ad):
    a = ham(*ad.split('-'))
    if ad in KOL: kol(a, ad)
    if ad == 'hoca-alkis': alkis(a, ad)
    if ad in CENE: bas(a, ad)
    if ad == 'hoca-kol': bassiz(a, ad)
    return ad, bakis(a, ad)

if __name__ == '__main__':
    (HERE / 'katman').mkdir(exist_ok=True)
    with ProcessPoolExecutor(6) as ex: bak = dict(ex.map(poz, IRIS))
    (HERE / 'katman.json').write_text(json.dumps(dict(kol={ad: v['m'][:2] for ad, v in KOL.items()}, bak=bak)), encoding='utf-8'); varliklar()
    print('katman/', len(list((HERE / 'katman').glob('*.png'))), 'görsel')
