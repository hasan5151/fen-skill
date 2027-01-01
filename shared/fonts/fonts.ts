// Ortak fontlar (tek kopya). Remotion üretimleri fontu buradan içe aktarır; webpack dosyayı pakete kendisi koyar,
// bu yüzden üretimin public/ klasöründe font kopyası tutulmaz. Kullanım (Fen/<ad>/src/index.tsx):
//   import { sharedFont } from '../../../shared/fonts/fonts';
//   new FontFace('Sans', `url(${sharedFont('Archivo.ttf')})`, { weight: '100 900' })
import Archivo from './Archivo.ttf';
import ArchivoBlack from './ArchivoBlack.ttf';
import JetBrainsMono from './JetBrainsMono.ttf';

const FONTS: Record<string, string> = {
  'Archivo.ttf': Archivo,
  'ArchivoBlack.ttf': ArchivoBlack,
  'JetBrainsMono.ttf': JetBrainsMono,
};

/** Dosya adından (ör. brand/identity.json → font.file) paketlenmiş font URL'si. Bilinmeyen ad yüksek sesle hata verir. */
export const sharedFont = (file: string): string => {
  const url = FONTS[file];
  if (!url) throw new Error(`shared/fonts: "${file}" yok (bilinenler: ${Object.keys(FONTS).join(', ')})`);
  return url;
};
