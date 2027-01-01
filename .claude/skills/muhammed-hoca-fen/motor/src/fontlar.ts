import {continueRender, delayRender, staticFile} from 'remotion';

// Fontlar motorla birlikte gelir (public/fonts), internet gerekmez.
const LISTE: {aile: string; dosya: string; agirlik: string; stil?: string}[] = [
  {aile: 'Noto Sans', dosya: 'NotoSans-400.woff2', agirlik: '400'},
  {aile: 'Noto Sans', dosya: 'NotoSans-600.woff2', agirlik: '600'},
  {aile: 'Noto Sans', dosya: 'NotoSans-700.woff2', agirlik: '700'},
  {aile: 'Noto Sans', dosya: 'NotoSans-400i.woff2', agirlik: '400', stil: 'italic'},
  {aile: 'Noto Sans', dosya: 'NotoSans-700i.woff2', agirlik: '700', stil: 'italic'},
  {aile: 'Barlow Condensed', dosya: 'BarlowCondensed-700.woff2', agirlik: '700'},
  {aile: 'Barlow Condensed', dosya: 'BarlowCondensed-800.woff2', agirlik: '800'},
  {aile: 'Sembol', dosya: 'Sembol.woff2', agirlik: '400'},
];

let yuklendi = false;

export const fontlariYukle = () => {
  if (yuklendi || typeof document === 'undefined') return;
  yuklendi = true;
  const h = delayRender('Fontlar yükleniyor');
  Promise.all(
    LISTE.map((f) => {
      const ff = new FontFace(f.aile, `url(${staticFile('fonts/' + f.dosya)}) format('woff2')`, {
        weight: f.agirlik,
        style: f.stil ?? 'normal',
      });
      return ff.load().then((y) => document.fonts.add(y));
    }),
  )
    .then(() => continueRender(h))
    .catch((e) => {
      console.error('[FONT] ' + e);
      continueRender(h);
    });
};

export const GOVDE = "'Noto Sans', 'Sembol', sans-serif";
export const BASLIK = "'Barlow Condensed', 'Noto Sans', 'Sembol', sans-serif";
