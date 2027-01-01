// Basım betiği: veri.json -> karusel PNG'leri, fasikül PDF sayfaları, görsel kontrol sayfaları.
// Kullanım (sh.py bas bunu çağırır):
//   node render.mjs --veri <veri.json> --cikti <klasör> [--hedef hepsi|karusel|fasikul|gorseller]
//                   [--sayfalar 1,3,5] [--onizleme] [--olcek 1]
// Ortam: REMOTION_TARAYICI=<chrome yolu> verilirse o kullanılır (yoksa Remotion kendi
// Chrome Headless Shell'ini ilk seferde indirir).
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {bundle} from '@remotion/bundler';
import {openBrowser, renderStill, selectComposition} from '@remotion/renderer';

const BURASI = path.dirname(fileURLToPath(import.meta.url));

const arg = (ad, vars) => {
  const i = process.argv.indexOf('--' + ad);
  if (i === -1) return vars;
  const s = process.argv[i + 1];
  return s && !s.startsWith('--') ? s : true;
};

const veriYolu = arg('veri');
const cikti = path.resolve(arg('cikti', 'out'));
const hedef = arg('hedef', 'hepsi');
const sadece = arg('sayfalar', null);
const onizleme = Boolean(arg('onizleme', false));
if (!veriYolu) {
  console.error('--veri gerekli');
  process.exit(2);
}
const veri = JSON.parse(fs.readFileSync(veriYolu, 'utf-8'));
fs.mkdirSync(cikti, {recursive: true});

const secili = (n) =>
  !sadece || String(sadece).split(',').map((x) => parseInt(x, 10)).includes(n);

const rapor = {uyarilar: [], dosyalar: {karusel: [], fasikul_pdf: [], fasikul_onizleme: [], gorseller: []}};
let simdiki = '';
const logla = (l) => {
  const metin = (l.text || '').toString();
  if (metin.includes('[TASMA]') || metin.includes('[GORSEL]') || metin.includes('[CEVAP]') || metin.includes('[FONT]')) {
    rapor.uyarilar.push(`${simdiki}: ${metin}`);
    console.log(`  ! ${simdiki}: ${metin}`);
  } else if (l.type === 'error') {
    rapor.uyarilar.push(`${simdiki}: HATA ${metin}`);
    console.log(`  ! ${simdiki}: HATA ${metin}`);
  }
};

console.log('Paketleniyor...');
const serveUrl = await bundle({entryPoint: path.join(BURASI, 'src', 'index.ts'), onProgress: () => {}});
const tarayici = await openBrowser('chrome', {
  browserExecutable: process.env.REMOTION_TARAYICI || null,
  chromeMode: process.env.REMOTION_TARAYICI ? 'chrome-for-testing' : 'headless-shell',
});

const inputProps = {veri};
const bas = async (id, kare, cikis, imageFormat, scale = 1) => {
  const composition = await selectComposition({serveUrl, id, inputProps, puppeteerInstance: tarayici});
  await renderStill({
    composition,
    serveUrl,
    frame: kare,
    output: cikis,
    imageFormat,
    scale,
    inputProps,
    puppeteerInstance: tarayici,
    onBrowserLog: logla,
    overwrite: true,
    timeoutInMilliseconds: 60000,
  });
};

try {
  if (hedef === 'hepsi' || hedef === 'karusel') {
    const d = path.join(cikti, 'karusel');
    fs.mkdirSync(d, {recursive: true});
    const n = veri.karusel.slaytlar.length;
    for (let i = 0; i < n; i++) {
      if (!secili(i + 1)) continue;
      simdiki = `karusel ${i + 1}`;
      const f = path.join(d, `${String(i + 1).padStart(2, '0')}.png`);
      console.log(`Karusel ${i + 1}/${n}`);
      await bas('Karusel', i, f, 'png');
      rapor.dosyalar.karusel.push(f);
    }
  }
  if (hedef === 'hepsi' || hedef === 'fasikul') {
    const d = path.join(cikti, '_fasikul_sayfalar');
    fs.mkdirSync(d, {recursive: true});
    const n = veri.fasikul.sayfalar.length;
    for (let i = 0; i < n; i++) {
      if (!secili(i + 1)) continue;
      simdiki = `fasikül s.${i + 1}`;
      const ad = String(i + 1).padStart(3, '0');
      console.log(`Fasikül ${i + 1}/${n}`);
      const f = path.join(d, `${ad}.pdf`);
      await bas('Fasikul', i, f, 'pdf');
      rapor.dosyalar.fasikul_pdf.push(f);
      if (onizleme) {
        const o = path.join(cikti, 'onizleme');
        fs.mkdirSync(o, {recursive: true});
        const fp = path.join(o, `fasikul_${ad}.jpeg`);
        await bas('Fasikul', i, fp, 'jpeg', 1.5);
        rapor.dosyalar.fasikul_onizleme.push(fp);
      }
    }
  }
  if (hedef === 'gorseller') {
    const d = path.join(cikti, 'onizleme');
    fs.mkdirSync(d, {recursive: true});
    const comp = await selectComposition({serveUrl, id: 'Gorseller', inputProps, puppeteerInstance: tarayici});
    for (let i = 0; i < comp.durationInFrames; i++) {
      simdiki = `görseller ${i + 1}`;
      const f = path.join(d, `gorseller_${i + 1}.jpeg`);
      await bas('Gorseller', i, f, 'jpeg');
      rapor.dosyalar.gorseller.push(f);
    }
  }
} finally {
  await tarayici.close({silent: true});
}

fs.writeFileSync(path.join(cikti, 'rapor.json'), JSON.stringify(rapor, null, 2), 'utf-8');
console.log(rapor.uyarilar.length ? `UYARI: ${rapor.uyarilar.length} sorun (rapor.json)` : 'Tamam: uyarı yok.');
