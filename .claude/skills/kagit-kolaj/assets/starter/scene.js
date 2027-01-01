// Kâğıt kolaj başlangıç sahnesi ("Buz neden yüzer?"): saf fonksiyon, window.REEL.seek(t) o ana ait SVG'yi çizer.
// Zaman kuantalama: parça hareketi 10 kare/sn "stop-motion" adımlarıyla, altyazı ise gerçek zamanla (okunabilirlik).
// Rastgelelik yok: titreşim, sin tabanlı sabit bir hash ile üretilir.
(async () => {
const W = 1080, H = 1920, STEP = 10;
const C = { cream: '#EFE6D2', kraft: '#D9B98A', ice: '#EAF6FA', paper: '#FBF8F0', navy: '#0F1B2D', mustard: '#FFD23F',
  mint: '#3DDC97', coral: '#FF6B5E', deep: '#2B5C86', deepL: '#3A75A6' };
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const seg = (t, a, b) => clamp((t - a) / (b - a));
const lerp = (a, b, k) => a + (b - a) * k;
const eOut = x => 1 - Math.pow(1 - x, 3), eIn = x => x * x * x;
const eBack = x => { const c1 = 1.70158, c3 = c1 + 1; return 1 + c3 * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2); };
const fr = x => x - Math.floor(x), hs = n => fr(Math.sin(n * 127.1 + 311.7) * 43758.5453);
const n2 = x => Math.round(x * 100) / 100;
const qt = t => Math.floor(t * STEP + 1e-6) / STEP;
const jit = (id, tq) => { const k = Math.round(tq * STEP);
  return [(hs(id * 3.1 + k * 1.7) - .5) * 5, (hs(id * 5.3 + k * 2.9) - .5) * 5, (hs(id * 7.7 + k * 4.1) - .5) * 1.4]; };
const G = (x, y, rot, sc, inner, id, tq, amp = 1) => { const j = jit(id, tq);
  return `<g transform="translate(${n2(x + j[0] * amp)} ${n2(y + j[1] * amp)}) rotate(${n2(rot + j[2] * amp)}) scale(${n2(sc)})">${inner}</g>`; };
const torn = (seed, inner) => `<g filter="url(#torn${seed})">${inner}</g>`;
// Kenarı beyaz "kesilmiş çıkartma" payı olan parçalar (merkez 0,0)
const rectP = (w, h, fill, pad = 11, r = 4) =>
  `<rect x="${-w / 2 - pad}" y="${-h / 2 - pad}" width="${w + 2 * pad}" height="${h + 2 * pad}" rx="${r}" fill="#fff"/>` +
  `<rect x="${-w / 2}" y="${-h / 2}" width="${w}" height="${h}" rx="${r}" fill="${fill}"/>`;
const circP = (r, fill, pad = 11) => `<circle r="${r + pad}" fill="#fff"/><circle r="${r}" fill="${fill}"/>`;
const text = (x, y, s, size, fill, fam, extra = '') =>
  `<text x="${x}" y="${y}" font-family="${fam}" font-size="${size}" fill="${fill}" text-anchor="middle" ${extra}>${s}</text>`;

// ---------- arka plan: sabit, katmanlı kağıtlar ----------
function bg() {
  let s = `<rect width="${W}" height="${H}" fill="${C.cream}"/>`;
  s += G(150, 330, 7, 1, torn(1, rectP(620, 560, C.ice, 12, 0)), 901, 0, 0);
  s += G(560, 1000, -4, 1, torn(2, rectP(1040, 980, C.kraft, 12, 0)), 902, 0, 0);
  s += G(120, 1500, 0, 1, torn(4, circP(120, C.mint, 12)), 903, 0, 0);
  s += G(985, 1480, 12, 1, torn(3, rectP(150, 280, C.deepL, 12, 0)), 904, 0, 0);
  return s;
}

// ---------- sahne A ve C: su kabında buz ----------
// Ölçek gerçektir: buz 0,917 g/cm³, su 1,00 g/cm³ → buzun %91,7'si suyun altında; su düzeyi batan hacim kadar yükselir.
const KAP = { w: 760, dip: 340, bos: -78 }, BUZ = { w: 420, h: 360, oran: .917 };   // kabın ortasına göre px; bos = buz yokken su düzeyi
const yuzDip = KAP.bos + BUZ.oran * BUZ.h * (1 - BUZ.w / KAP.w);                     // dengede buzun alt kenarı
function kap(tq, dip, x, y, id, ek = '') {
  const d = clamp((dip - KAP.bos) / (1 - BUZ.w / KAP.w), 0, BUZ.h), su = KAP.bos - d * BUZ.w / KAP.w;   // batan derinlik, yeni su düzeyi
  let s = torn(3, `<rect x="${-KAP.w / 2}" y="${n2(su)}" width="${KAP.w}" height="${n2(KAP.dip - su)}" fill="${C.deepL}"/>`);
  s += `<g transform="translate(0 ${n2(dip - BUZ.h / 2)})">${torn(1, rectP(BUZ.w, BUZ.h, C.ice, 9, 10))}<path d="M-150 -110 L-60 -40 L-90 40 M70 -120 L120 -30 L60 60" stroke="#B9DCEB" stroke-width="10" fill="none" stroke-linejoin="round"/></g>`;
  s += `<rect x="${-KAP.w / 2 + 6}" y="${n2(su)}" width="${KAP.w - 12}" height="${n2(KAP.dip - su - 4)}" fill="${C.deep}" opacity=".34"/>`;
  s += torn(2, `<path d="M${-KAP.w / 2 - 14} -420 V${KAP.dip + 14} H${KAP.w / 2 + 14} V-420" fill="none" stroke="${C.navy}" stroke-width="24" stroke-linejoin="round"/>`);
  return G(x, y, 0, 1, s + ek, id, tq, .6);
}
function dusme(tq) {
  const ex = eIn(seg(tq, 1.5, 1.85)); if (ex >= 1) return '';
  const u = tq - .5, dip = u < 0 ? lerp(-420, yuzDip, eIn(seg(tq, 0, .5))) : yuzDip + 95 * Math.exp(-2.6 * u) * Math.sin(8 * u);
  return kap(tq, dip, 540 - 1300 * ex, 900, 11);
}

// ---------- sahne B: aynı kütle, %9 daha çok yer (donunca hacim 1/0,917 = 1,09 kat) ----------
function olcek(tq) {
  const en = seg(tq, 1.75, 2.2), ex = eIn(seg(tq, 6.1, 6.4)); if (en <= 0 || ex >= 1) return '';
  const H0 = 560, don = seg(tq, 2.5, 3.0), h = H0 * lerp(1, 1 / BUZ.oran, eOut(seg(tq, 3.04, 3.6)));
  const silindir = (x, yuk, renk, ad, seed) => `<g transform="translate(${x} 0)">${torn(seed, `<rect x="-125" y="${n2(330 - yuk)}" width="250" height="${n2(yuk)}" fill="${renk}"/>`)}` +
    torn(2, `<path d="M-137 -400 V342 H137 V-400" fill="none" stroke="${C.navy}" stroke-width="22" stroke-linejoin="round"/>`) + text(0, 262, ad, 76, don > .5 && x > 0 ? C.navy : C.paper, 'Archivo Black') + '</g>';
  let s = silindir(-230, H0, C.deepL, 'SU', 3) + silindir(230, h, don > .5 ? C.ice : C.deepL, don > .5 ? 'BUZ' : 'SU', 1);
  if (tq > 2.9) s += `<line x1="-380" x2="380" y1="${330 - H0}" y2="${330 - H0}" stroke="${C.coral}" stroke-width="9" stroke-dasharray="26 18"/>`;
  const m = eBack(seg(tq, 4.4, 4.66)), f = eBack(seg(tq, 5.12, 5.38));
  if (m > 0) for (const x of [-230, 230]) s += `<g transform="translate(${x} 60) rotate(-4) scale(${n2(m)})">${torn(4, rectP(190, 104, C.mustard, 9, 8))}${text(0, 23, '1 kg', 64, C.navy, 'Archivo Black')}</g>`;
  if (f > 0) s += `<g transform="translate(300 -350) rotate(5) scale(${n2(f)})">${torn(2, rectP(250, 112, C.coral, 9, 8))}${text(0, 25, '+%9', 70, C.navy, 'Archivo Black')}</g>`;
  return G(540, 900 + (1 - eBack(en)) * 1300 - 1700 * ex, 0, 1, s, 12, tq, .6);
}

// ---------- sahne C: yoğunluklar ve sonuç ----------
function sonuc(tq) {
  const en = seg(tq, 6.2, 6.6); if (en <= 0) return '';
  const et = (t, x, y, s, renk, rot) => { const k = eBack(seg(tq, t, t + .26)); return k > 0 ? `<g transform="translate(${x} ${y}) rotate(${rot}) scale(${n2(k)})">${torn(4, rectP(s.length * 44 + 50, 104, renk, 9, 8))}${text(0, 23, s, 62, C.navy, 'Archivo Black')}</g>` : ''; };
  const ek = et(6.9, 0, -110, '0,92 g/cm³', C.mustard, -3) + et(7.2, 0, 220, '1,00 g/cm³', C.mint, 2);
  let s = kap(tq, yuzDip + Math.sin(tq * 4) * 5, 540 + 1300 * (1 - eOut(en)), 900, 13, ek);
  const d = seg(tq, 7.64, 7.86);
  if (d > 0) s += `<g opacity="${n2(Math.min(1, d * 4))}">${G(540, 400, -6, 1 + .9 * (1 - eOut(d)), torn(4, rectP(460, 170, C.paper, 12, 4)) + text(0, 36, 'YÜZER', 104, C.coral, 'Archivo Black', `stroke="${C.navy}" stroke-width="7" paint-order="stroke"`), 14, tq, .6)}</g>`;
  return s;
}

// ---------- altyazı (konuşmaya kelime kelime hizalı; kağıt şerit + sarı vurgu parçası) ----------
await Promise.all(['900 60px Archivo', '400 40px "Archivo Black"', '400 40px "JetBrains Mono"'].map(f => document.fonts.load(f)));
const WORDS = await (await fetch('src/words.json')).json();
const GROUPS = [[0, 1, 2], [3, 4, 5], [6], [7, 8], [9, 10, 11], [12], [13, 14], [15, 16]];   // altyazı öbekleri (words.json sırası)
const PHR = GROUPS.map((idx, k) => {
  const w = idx.map(i => WORDS[i]); const nextS = k + 1 < GROUPS.length ? WORDS[GROUPS[k + 1][0]].s : 99;
  const end = w[w.length - 1].e;
  return { w, show0: w[0].s - .03, show1: Math.min(nextS - .02, end + .3), end };
});
const cv = document.createElement('canvas').getContext('2d');
const measure = (txt, size) => { cv.font = `900 ${size}px Archivo`; return cv.measureText(txt).width; };
function caps(t) {
  const ph = PHR.find(p => t >= p.show0 && t < p.show1); if (!ph) return '';
  let size = 60; const gapEm = .26, CY = 1580;
  const calc = sz => { const ws = ph.w.map(w => measure(w.text, sz)); return { ws, total: ws.reduce((a, b) => a + b, 0) + gapEm * sz * (ph.w.length - 1) }; };
  let m = calc(size); if (m.total > 840) { size = Math.floor(size * 840 / m.total); m = calc(size); }
  let x = 540 - m.total / 2, hl = '', tx = '';
  ph.w.forEach((w, i) => {
    const cx = x + m.ws[i] / 2, nextS = i + 1 < ph.w.length ? ph.w[i + 1].s : ph.end + .2;
    if (t >= w.s && t < nextS) hl = `<g transform="translate(${n2(cx)} ${CY}) rotate(-1.5)"><g filter="url(#tornS)"><rect x="${n2(-m.ws[i] / 2 - 14)}" y="-56" width="${n2(m.ws[i] + 28)}" height="104" rx="8" fill="${C.mustard}"/></g></g>`;
    tx += text(n2(cx), CY + n2(size * .35), w.text, size, C.navy, 'Archivo', 'font-weight="900"');
    x += m.ws[i] + gapEm * size;
  });
  const strip = `<g transform="translate(540 ${CY})"><g filter="url(#tornC)"><rect x="${n2(-(m.total / 2 + 44))}" y="-74" width="${n2(m.total + 88)}" height="148" rx="6" fill="${C.paper}"/></g></g>`;
  return strip + hl + tx;
}

const main = document.getElementById('main');
const grain = `<rect width="${W}" height="${H}" filter="url(#grain)" opacity=".3" style="mix-blend-mode:multiply"/>`;
window.REEL = {
  ready: true,
  seek(t) {
    const tq = qt(t);
    main.innerHTML = bg() + dusme(tq) + olcek(tq) + sonuc(tq) + grain + caps(t);
  }
};
window.REEL.seek(0);
})();
