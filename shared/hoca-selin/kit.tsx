import { sharedFont } from '../fonts/fonts';
import React from 'react';
import { AbsoluteFill, Audio, Img, Sequence, cancelRender, continueRender, delayRender, useVideoConfig } from 'remotion';
import { V } from './varliklar';
import yer from './agiz.json';
import gozYer from './goz.json';
import K from './katman.json';
import { clamp, lerp, lin, pop, q } from '../remotion/art';
import { ID } from '../remotion/opener';

/** Hoca + Selin keçe sınıf kiti (skill: .claude/skills/hoca-selin). Karakterler hazır pozlardır (kaynak/*.webp → hazirla.py),
 *  kodla karakter çizilmez; el, kol, baş ve bakış pozdan ayrılmış katmanlardır (katmanlar.py) ve kendiliğinden oynar.
 *  Keçe dünya SVG; doku tek nötr görselin 'overlay' binmesi. Karakter hareketi saniyede 15 adım (stop-motion hissi).
 *  KAMERA SABİTTİR: yakınlaşma/kaydırma eklenmez; hareket tahtada ve karakterlerdedir. */

const h = delayRender('fonts');
Promise.all([[ID.font.family, ID.font.file, String(ID.font.weight)], ['Display', 'ArchivoBlack.ttf', '400'], ['Sans', 'Archivo.ttf', '100 900']].map(([n, u, w]) =>
  new FontFace(n, `url(${sharedFont(u)})`, { weight: w }).load().then(f => { document.fonts.add(f); })))
  .then(() => continueRender(h)).catch(e => cancelRender(e));

export const R = { duvar: '#C6BAE6', supur: '#8E7CC3', zemin: '#E58A6B', zemin2: '#D9785A', cer: '#F0B64A', cerKoyu: '#C98A22', tahta: '#22305A', dikis: '#FFF6E2',
  beyaz: '#FBF7EC', sari: '#FFD23F', turuncu: '#FF9F5A', yesil: '#6FE3A5', mercan: '#FF6B5E', mavi: '#8FC7FF', plaka: '#1B2446' };
export const DIS = 'Display, Impact, sans-serif';
const KEC = V.kece;
const k15 = (g: number) => Math.floor(g * 15 + 1e-6) / 15;

let ctx: CanvasRenderingContext2D | null = null;
export const en = (s: string, size: number) => { ctx = ctx ?? document.createElement('canvas').getContext('2d')!; ctx.font = `400 ${size}px Display`; return ctx.measureText(s).width; };

/* ---------- keçe parçalar ---------- */
/** Keçe harf: gölge + dolgu + kenar dikişi. y = taban çizgisi. */
export const Harf = ({ x, y, s, size, c = R.beyaz, anchor = 'start', dikis = true }: { x: number; y: number; s: string; size: number; c?: string; anchor?: 'start' | 'middle'; dikis?: boolean }) =>
  <g fontFamily={DIS} fontSize={size} textAnchor={anchor}>
    <text x={x + size * 0.03} y={y + size * 0.06} fill="#0b1026" opacity={0.45}>{s}</text>
    <text x={x} y={y} fill={c}>{s}</text>
    {dikis && size > 60 && <text x={x} y={y} fill="none" stroke="#0b1026" strokeOpacity={0.34} strokeWidth={size * 0.02} strokeDasharray={`${size * 0.075} ${size * 0.06}`}>{s}</text>}
  </g>;

/** Üs (10⁻⁴): yazı tipinde ⁻⁰⁴…⁹ yok, bu yüzden küçültülüp yükseltilerek çizilir. Eksi gerçek eksi işaretidir (−). */
export const US = { boy: .56, kalk: .44, ara: .05 };
export const usEn = (s: string, size: number) => en(s, size * US.boy) + size * US.ara;
/** bit: önceki parçaya bitişik (2√3 = { s: '2' }, { s: '3', kok: true, bit: true }). harf: karakter karakter renk (√(4·3) içinde 4 turuncu, 3 mavi); null = henüz yok, yeri boş. */
export type Par = { s: string; c?: string; kok?: boolean; t?: number; bit?: boolean; harf?: (string | null)[]; /** üs: { s: '10', us: '−4' }; usHarf karakter karakter renk (null = henüz yok, yeri boş) */ us?: string; usHarf?: (string | null)[] };
export const kokPay = (size: number) => size * 0.62;
/** İfadenin yerleşimi: parçaların sol kenarı ve genişliği (t'si gelmemiş parça da yer tutar, satır kaymaz). */
export const duzen = (par: Par[], size: number, x: number) => {
  const w = par.map(p => en(p.s, size) + (p.kok ? kokPay(size) + size * 0.08 : 0) + (p.us ? usEn(p.us, size) : 0)), ara = par.map((p, i) => i === 0 ? 0 : size * (p.bit ? 0.03 : 0.26));
  const top = w.reduce((a, b) => a + b, 0) + ara.reduce((a, b) => a + b, 0); let cx = x - top / 2;
  return { top, yer: par.map((_, i) => { const x0 = cx + ara[i]; cx = x0 + w[i]; return { x: x0, w: w[i] }; }) };
};
/** Tek satır ifade; kök işareti kodla çizilir (üst çizgi sayının tamamını örter). Parça t anında düşerek yapışır. */
export const Ifade = ({ x, y, size, par, g }: { x: number; y: number; size: number; par: Par[]; g: number }) => {
  const { yer: Y } = duzen(par, size, x);
  return <g>{par.map((p, i) => {
    const x0 = Y[i].x, w = Y[i].w, a = p.t === undefined ? 1 : pop(g, p.t, 0.4);
    if (a <= 0) return null;
    const mx = x0 + w / 2, my = y - size * 0.36, k = p.kok ? kokPay(size) : 0, c = p.c ?? R.beyaz;
    const d = `M${x0 + size * .03} ${y - size * .3} L${x0 + size * .16} ${y - size * .38} L${x0 + size * .31} ${y + size * .02} L${x0 + size * .52} ${y - size * .98} L${x0 + w} ${y - size * .98}`;
    return <g key={i} transform={`translate(${mx} ${my}) rotate(${(1 - a) * -12}) scale(${a > 1 ? 1 + (a - 1) * .4 : lerp(.7, 1, a)}) translate(${-mx} ${-my})`} opacity={clamp(a * 2)}>
      {p.kok && <g fill="none" strokeLinejoin="round" strokeLinecap="round">
        <path d={d} stroke="#0b1026" strokeOpacity={0.45} strokeWidth={size * .105} transform={`translate(${size * .03} ${size * .06})`} />
        <path d={d} stroke={c} strokeWidth={size * .105} /><path d={d} stroke="#0b1026" strokeOpacity={.34} strokeWidth={size * .02} strokeDasharray={`${size * .075} ${size * .06}`} />
      </g>}
      {p.harf ? [...p.s].map((h, n) => p.harf![n] && <Harf key={n} x={x0 + k + en(p.s.slice(0, n), size)} y={y} s={h} size={size} c={p.harf![n]!} />) : <Harf x={x0 + k} y={y} s={p.s} size={size} c={c} />}
      {p.us && [...p.us].map((h, n) => { const uc = p.usHarf ? p.usHarf[n] : c; return uc && <Harf key={`us${n}`} x={x0 + k + en(p.s, size) + size * US.ara + en(p.us!.slice(0, n), size * US.boy)} y={y - size * US.kalk} s={h} size={size * US.boy} c={uc} />; })}
    </g>;
  })}</g>;
};
/** Dikişli keçe şerit. */
export const Serit = ({ x, y, w, hh, c, r = 26, rot = 0, children }: { x: number; y: number; w: number; hh: number; c: string; r?: number; rot?: number; children?: React.ReactNode }) =>
  <g transform={`translate(${x} ${y}) rotate(${rot})`}>
    <rect x={-w / 2 + 5} y={-hh / 2 + 10} width={w} height={hh} rx={r} fill="#1a1030" opacity={0.3} />
    <rect x={-w / 2} y={-hh / 2} width={w} height={hh} rx={r} fill={c} />
    <rect x={-w / 2 + 10} y={-hh / 2 + 10} width={w - 20} height={hh - 20} rx={r - 8} fill="none" stroke={R.dikis} strokeOpacity={0.75} strokeWidth={3.5} strokeDasharray="15 11" />
    {children}
  </g>;
export const Dugme = ({ x, y }: { x: number; y: number }) => <g transform={`translate(${x} ${y})`}>
  <circle cx={3} cy={6} r={25} fill="#1a1030" opacity={.35} /><circle r={25} fill={R.mercan} /><circle r={17} fill="none" stroke="#b93d35" strokeWidth={4} />
  {[[-6, -6], [6, -6], [-6, 6], [6, 6]].map(([a, b], i) => <circle key={i} cx={a} cy={b} r={3.4} fill="#7d241f" />)}
</g>;

const BAYRAK: [number, number, string, number][] = [[70, 58, R.mercan, 8], [210, 88, R.sari, 7], [352, 96, '#5CBFA5', 0], [500, 78, R.mercan, -7], [650, 52, R.sari, -8], [800, 42, '#5CBFA5', -4], [950, 40, R.mercan, 0]];
/** Sınıf. Bayraklar hafifçe sallanır, doğru cevapta (zip) kısa süre canlanır. */
export const Oda = ({ g: gg = 0, zip }: { g?: number; zip?: number }) => { const g = k15(gg), u = zip === undefined ? -1 : g - zip, cos = u > 0 ? Math.min(1, u / .2) * Math.exp(-1.6 * u) : 0; return <g>
  <rect x={-400} y={-400} width={1880} height={1920} fill={R.duvar} />
  {/* bayrak ipi */}
  <path d="M-20 26 Q270 128 540 70 T1100 30" fill="none" stroke={R.supur} strokeWidth={7} />
  {BAYRAK.map(([x, y, c, r], i) =>
    <g key={i} transform={`translate(${x} ${y}) rotate(${r + 3.2 * Math.sin(g * 2.1 + i * .9) + cos * 10 * Math.sin(u * 7 + i * .9)})`}><path d="M-38 6 L46 6 L4 88 Z" fill="#1a1030" opacity={.22} /><path d="M-42 0 L42 0 L0 80 Z" fill={c} /><path d="M-30 7 L30 7 L0 64 Z" fill="none" stroke={R.dikis} strokeOpacity={.7} strokeWidth={3} strokeDasharray="10 8" /></g>)}
  <rect x={-400} y={1500} width={1880} height={900} fill={R.zemin} />
  {[1610, 1740, 1890].map((y, i) => <line key={y} x1={-400} x2={1480} y1={y} y2={y} stroke={R.dikis} strokeOpacity={.4} strokeWidth={4} strokeDasharray={`${20 + i * 6} ${15 + i * 4}`} />)}
  <rect x={-400} y={1478} width={1880} height={40} fill={R.supur} /><line x1={-400} x2={1480} y1={1498} y2={1498} stroke={R.dikis} strokeOpacity={.6} strokeWidth={3.5} strokeDasharray="15 11" />
</g>; };
const rs = (n: number) => { const s = Math.sin(n * 127.1 + 3.7) * 43758.5453; return s - Math.floor(s); };
/** Keçe konfeti: t anında tahtanın arkasından dökülür, yere konup kalır. Tahtanın ve karakterlerin arkasındadır, yazıya değmez. */
const Konfeti = ({ g: gg, t }: { g: number; t: number }) => { const g = k15(gg); return <g>{Array.from({ length: 30 }, (_, i) => {
  const u = g - t - rs(i) * .5; if (u <= 0) return null;
  const y1 = 1560 + rs(i + 40) * 290, p = clamp(u * (620 + rs(i + 80) * 260) / (y1 - 800)), x = 70 + rs(i + 120) * 940 + Math.sin(u * 5 + i) * 26 * (1 - p), b = 15 + rs(i + 160) * 9, c = [R.mercan, R.sari, '#5CBFA5', R.supur, R.beyaz][i % 5];
  const sek = (ek: object) => i % 3 === 0 ? <path d={`M${-b} ${-b * .8} L${b} ${-b * .8} L0 ${b} Z`} {...ek} /> : i % 3 === 1 ? <circle r={b * .85} {...ek} /> : <rect x={-b} y={-b * .6} width={b * 2} height={b * 1.2} rx={5} {...ek} />;
  return <g key={i} transform={`translate(${x} ${800 + (y1 - 800) * p}) rotate(${(1 - p) * u * (rs(i + 200) - .5) * 700 + i * 47}) scale(${p >= 1 ? 1 : .55 + .45 * Math.abs(Math.cos(u * 6 + i))} 1)`}>
    {sek({ fill: '#1a1030', opacity: .25, transform: 'translate(3 5)' })}{sek({ fill: c })}{i % 3 === 1 && <circle r={b * .5} fill="none" stroke={R.dikis} strokeOpacity={.7} strokeWidth={2.5} strokeDasharray="5 4" />}</g>; })}</g>; };
export const B = { x: 60, y: 150, w: 960, h: 850 };
export const Tahta = ({ children, h = B.h }: { children?: React.ReactNode; h?: number }) => <g>
  <rect x={B.x + 8} y={B.y + 20} width={B.w} height={h} rx={44} fill="#1a1030" opacity={.32} />
  <rect x={B.x} y={B.y} width={B.w} height={h} rx={44} fill={R.cer} />
  <rect x={B.x + 13} y={B.y + 13} width={B.w - 26} height={h - 26} rx={34} fill="none" stroke={R.dikis} strokeOpacity={.85} strokeWidth={4} strokeDasharray="17 12" />
  <rect x={B.x + 46} y={B.y + 46} width={B.w - 92} height={h - 92} rx={18} fill={R.cerKoyu} />
  <rect x={B.x + 52} y={B.y + 56} width={B.w - 104} height={h - 108} rx={16} fill={R.tahta} />
  {[[B.x + 28, B.y + 28], [B.x + B.w - 28, B.y + 28], [B.x + 28, B.y + h - 28], [B.x + B.w - 28, B.y + h - 28]].map(([x, y], i) => <Dugme key={i} x={x} y={y} />)}
  {children}
</g>;

/* ---------- replikler ---------- */
export type Kim = 'hoca' | 'selin';
/** src/diyalog.json (shared/pipeline/diyalog.py yazar): bir replik = konuşan + kelime aralığı (data.words indeksleri, ikisi de dahil). */
export type Satir = { kim: Kim; ilk: number; son: number };
type Veri = { words: string[]; W: number[]; WE: number[]; phrases: { s: number; e: number; w: number[] }[] };
/** Sabit yerleşim (1080x1920): tahta üstte, balon arada, Hoca solda (aynalı), Selin sağda. */
export const YER = { tahtaH: 680, balonY: 904, hoca: { x: 275, y: 1790, boy: 775 }, selin: { x: 805, y: 1790, boy: 695 } };

const KOK = /(√\d+(?:,\d+)?|[⁻⁰¹²³⁴⁵⁶⁷⁸⁹]+)/, UST = '⁰¹²³⁴⁵⁶⁷⁸⁹';
const parcala = (s: string) => s.split(KOK).filter(Boolean);
/** "⁻⁴" → "−4"; üs değilse null. */
const ust = (p: string) => p[0] === '⁻' || UST.includes(p[0]) ? [...p].map(h => h === '⁻' ? '−' : String(UST.indexOf(h))).join('') : null;
const kelimeEn = (s: string, size: number) => parcala(s).reduce((a, p) => a + (p[0] === '√' ? size * .56 + en(p.slice(1), size) : ust(p) ? usEn(ust(p)!, size) : en(p, size)), 0);
/** Balon kelimesi; √ ve üs (⁻⁴) yazı tipinden değil kodla çizilir (√ üst çizgisi sayıyı örter). */
const Kelime = ({ x, s, size, c }: { x: number; s: string; size: number; c: string }) => {
  let cx = x;
  return <>{parcala(s).map((p, i) => { const x0 = cx, kok = p[0] === '√', u = ust(p); cx += kelimeEn(p, size);
    if (u) return <text key={i} x={x0 + size * US.ara} y={-size * US.kalk} fontFamily={DIS} fontSize={size * US.boy} fill={c}>{u}</text>;
    return <g key={i}>{kok && <path d={`M${x0 + size * .03} ${-size * .3} L${x0 + size * .13} ${-size * .37} L${x0 + size * .27} ${size * .02} L${x0 + size * .46} ${-size * .92} L${cx} ${-size * .92}`} fill="none" stroke={c} strokeWidth={size * .1} strokeLinejoin="round" strokeLinecap="round" />}
      <text x={kok ? x0 + size * .56 : x0} fontFamily={DIS} fontSize={size} fill={c}>{kok ? p.slice(1) : p}</text></g>; })}</>;
};
/** Konuşma balonu = altyazı: plan'ın kelime hizalı öbekleri (data.phrases), konuşana göre renk ve yer; söylenen kelime renklenir. */
export const Balon = ({ g, data, satirlar, size = 56 }: { g: number; data: Veri; satirlar: Satir[]; size?: number }) => {
  const i = data.phrases.findIndex((p, k) => g >= p.s - .05 && g < Math.min(p.e + .35, (data.phrases[k + 1]?.s ?? 1e9) - .05)); if (i < 0) return null;
  const ph = data.phrases[i], kim = satirlar.find(r => ph.w[0] >= r.ilk && ph.w[0] <= r.son)?.kim ?? 'hoca', hoca = kim === 'hoca';
  const bos = size * .27, enler = ph.w.map(w => kelimeEn(data.words[w], size)), ic = enler.reduce((a, b) => a + b, 0) + bos * (ph.w.length - 1), w = ic + 84;
  const x = Math.min(1015 - w / 2, Math.max(65 + w / 2, hoca ? 400 : 690)), kx = Math.min(w / 2 - 56, Math.max(56 - w / 2, YER[kim].x - x));
  let cx = -ic / 2;
  return <g transform={`translate(${x} ${YER.balonY}) scale(${lerp(.86, 1, pop(g, ph.s - .05, .22))}) rotate(${hoca ? -.8 : .8})`}>
    <path d={`M${kx - 34} 40 L${kx + 30} 40 L${kx + (hoca ? -4 : 4)} ${hoca ? 84 : 150} Z`} fill={hoca ? R.plaka : R.beyaz} />
    <rect x={-w / 2 + 5} y={-46} width={w} height={108} rx={30} fill="#1a1030" opacity={.28} />
    <rect x={-w / 2} y={-54} width={w} height={108} rx={30} fill={hoca ? R.plaka : R.beyaz} />
    <rect x={-w / 2 + 9} y={-45} width={w - 18} height={90} rx={23} fill="none" stroke={hoca ? R.sari : R.mercan} strokeOpacity={.85} strokeWidth={3.5} strokeDasharray="13 10" />
    <g transform="translate(0 20)">{ph.w.map((k, n) => { const x0 = cx; cx += enler[n] + bos; const o = g >= data.W[k] - .03;
      return <Kelime key={k} x={x0} s={data.words[k]} size={size} c={hoca ? (o ? R.sari : R.beyaz) : (o ? '#D8432F' : R.plaka)} />; })}</g>
  </g>;
};
/** Konuşanın ağız açıklığı (src/mouth.json, gerçek sesten); susan 0. Karakterle aynı adım: 15/sn. */
export const agizlar = (mouth: { v: number[] }, satirlar: Satir[], data: Veri, frame: number) => {
  const g = frame / 30, v = (mouth.v[Math.min(mouth.v.length - 1, Math.floor(frame / 2) * 2)] ?? 0) / 100, r = satirlar.find(r => g >= data.W[r.ilk] - .08 && g < data.WE[r.son] + .15);
  return { hoca: r?.kim === 'hoca' ? v : 0, selin: r?.kim === 'selin' ? v : 0 };
};

/** Replik aralıkları (sn): bakış, el ve baş hareketleri bunlardan çıkar. son = repliğin son öbeğinin başı (tek öbekse repliğin başı). */
export type Replik = { kim: Kim; a: number; b: number; son: number };
const replikler = (satirlar: Satir[], data: Veri): Replik[] => satirlar.map(r => {
  const o = data.phrases.filter(p => p.w[0] >= r.ilk && p.w[0] <= r.son); return { kim: r.kim, a: data.W[r.ilk], b: data.WE[r.son], son: o.length > 1 ? o[o.length - 1].s : data.W[r.ilk] }; });

/* ---------- karakterler ---------- */
/** Bakış: 'on' = pozun kendi bakışı (izleyiciye), 'es' = karşısındaki kişiye, 'tahta' = yukarı, tahtaya. */
export type Bakis = 'on' | 'es' | 'tahta';
/** [başlangıç sn, poz, ek?]. Hareketler kendiliğinden gelir, ek yalnızca yönlendirir: bak bakışı sabitler; salla: Hoca'nın parmağı "yok yok" der.
 *  Aynı poz art arda yazılırsa poz yeniden kurulmaz, yalnızca ek değişir: [W[8], 'parmak'], [W[12], 'parmak', { salla: true }], [W[15], 'parmak']. */
export type Poz = [number, string, { bak?: Bakis; salla?: boolean }?];
const KW = 816, KH = 1008, TABAN = 972; // hazirla.py tuvali: 340x420 x 2.4, taban 405
type Kutu = { x: number; y: number; w: number; h: number };
const Yama = ({ ad, p = { x: 0, y: 0, w: KW, h: KH } }: { ad: string; p?: Kutu }) => <Img src={V[ad]} style={{ position: 'absolute', left: p.x, top: p.y, width: p.w, height: p.h }} />;
/** Ağız kademesi: gerçek sesin zarfından 0..3 (yamalar.py). Yaması olmayan kademe pozun kendisidir. */
const Agiz = ({ ad, ses }: { ad: string; ses?: number }) => {
  const p = (yer as Record<string, Kutu & { ilk: number; son: number }>)[ad];
  if (ses === undefined || !p) return null;
  const n = ses < .1 ? 0 : ses < .38 ? 1 : ses < .7 ? 2 : 3;
  return n < p.ilk || n > p.son ? null : <Yama ad={`${ad}-${n}`} p={p} />;
};
/** Göz kırpma: 2,6-4 sn'de bir, yarı → kapalı → yarı (~0,27 sn); zaman tohumlu, iki karakter aynı anda kırpmaz. */
const Goz = ({ ad, kim, g }: { ad: string; kim: string; g: number }) => {
  const p = (gozYer as Record<string, Kutu>)[ad]; if (!p) return null;
  const per = kim === 'hoca' ? 3.3 : 2.7, t = g + (kim === 'hoca' ? 1.1 : 2.0), n = Math.floor(t / per), s = Math.sin(n * 91.7 + per * 47.3) * 24634.63;
  const u = Math.floor((t - n * per - (s - Math.floor(s)) * (per - 1)) * 15 + 1e-6), k = u === 0 || u === 3 ? 1 : u === 1 || u === 2 ? 2 : 0;
  return k ? <Yama ad={`${ad}-goz${k}`} p={p} /> : null;
};
const Bak = ({ ad, yon }: { ad: string; yon: Bakis }) => { const p = (K.bak as Record<string, Kutu>)[ad]; return p && yon !== 'on' ? <Yama ad={`${ad}-${yon}`} p={p} /> : null; };
/** Kendiliğinden bakış: dinleyen konuşana bakar; Selin hesaplarken tahtaya, sonucu (repliğin son öbeği) söylerken Hoca'ya bakar; Hoca anlatırken izleyiciye döner. */
const bakis = (kim: Kim, poz: string, g: number, konusma: Replik[]): Bakis => {
  const r = konusma.filter(r => g >= r.a - .1).pop();
  if (kim === 'hoca') return poz !== 'selam' && (r?.kim === 'selin' || ['alkis', 'kol', 'suphe', 'dusun'].includes(poz)) ? 'es' : 'on';
  if (poz === 'anlat') return r?.kim === 'selin' && g < r.son - .05 ? 'tahta' : 'es';
  return poz === 'tamam' && r?.kim === 'selin' ? 'es' : 'on';
};
/** Baş kaşıma: el bilekten saçın içine doğru gidip gelir (kaşı, kaşı, dur). */
const kasima = (g: number) => (g % 1.5 < 1.05 ? 1 : 0);
const Kasi = ({ g }: { g: number }) => {
  const st: React.CSSProperties = { position: 'absolute', left: 190, top: 120, width: 150, height: 160 }, a = kasima(g), s = (Math.sin(g * 19) + 1) / 2;
  return <><Img src={V['kafa-taban']} style={st} />
    <Img src={V['kafa-el']} style={{ ...st, transformOrigin: '55px 137px', transform: `translate(${a * s * 1.5}px, ${a * s * 2.5}px) rotate(${a * s * 10}deg)` }} /></>;
};
/** Not alma: el + kalem bilekten oynar (yaz, yaz, dur), defter önde kalır. */
const Kalem = ({ g }: { g: number }) => {
  const u = g % 1.6, yaz = u < 1.2 ? 1 : 0, st: React.CSSProperties = { position: 'absolute', left: 330, top: 390, width: 200, height: 190 };
  const r = yaz * Math.sin(g * 13) * 4.5 - (1 - yaz) * 3, dx = yaz * (u * 5 - 3 + Math.sin(g * 13 + .6) * 2) - (1 - yaz) * 3, dy = yaz * Math.sin(g * 19) * 2.2 - (1 - yaz) * 3;
  return <><Img src={V['not-taban']} style={st} />
    <Img src={V['not-el']} style={{ ...st, transformOrigin: '32px 116px', transform: `translate(${dx}px, ${dy}px) rotate(${r}deg)` }} />
    <Img src={V['not-defter']} style={st} /></>;
};
/** Hareketli pozun parçaları (katmanlar.py). Önce bütün beyaz paylar, sonra bütün renkler: dikiş yerinde çıkartma kenarı doğru kalır. ic = parçayla birlikte dönen yüz. */
type Parca = { ad: string; m?: number[]; r?: number; dx?: number; dy?: number; ic?: React.ReactNode };
const Parcalar = ({ list }: { list: Parca[] }) => <>{['-kenar', ''].map(ek => list.map(({ ad, m = [0, 0], r = 0, dx = 0, dy = 0, ic }) =>
  <div key={ad + ek} style={{ position: 'absolute', left: 0, top: 0, width: KW, height: KH, transformOrigin: `${m[0]}px ${m[1]}px`, transform: `translate(${dx}px, ${dy}px) rotate(${r}deg)` }}><Yama ad={ad + ek} />{!ek && ic}</div>))}</>;
/** Alkış dört adımda bir kapanır; aynı hesap sesi de yerleştirir (Sesler). */
const alkisIlk = (t0: number) => Math.ceil(t0 * 15 - 1e-6), ALKIS = [21, 11, -3, 10], KAPALI = 2;
/** Hoca dinlerken (kol) başıyla onaylar: Selin'in repliğinin sonunda, uzun replikte arada da. */
const onay = (g: number, konusma: Replik[]) => {
  let n = 0; for (const r of konusma) if (r.kim === 'selin') { let t = r.b - .35; do { const u = (g - t) / .62; if (u > 0 && u < 1) n += Math.sin(u * Math.PI * 2) ** 2 * (1 - u * .35); t -= 2.1; } while (t > r.a + .3); }
  return n;
};
type An = { poz: string; /** pozun kurulduğu an */ t0: number; /** ekin başladığı an */ t1: number; ek?: Poz[2]; /** videonun ilk pozu: kurulma hareketi yok */ ilk: boolean };
const simdi = (pozlar: Poz[], g: number, zip = 1e9): An => {
  let i = 0; while (i + 1 < pozlar.length && g >= pozlar[i + 1][0]) i++;
  let j = i; while (j > 0 && pozlar[j - 1][1] === pozlar[i][1]) j--;
  const [t1, poz, ek] = pozlar[i], t0 = pozlar[j][0], yer = zip + .6;
  if (poz === 'zipla' && g >= yer) return { poz: 'tamam', t0: yer, t1: yer, ilk: false };                                  // yere inince havada kalmaz
  return { poz, t0: poz === 'tamam' && pozlar[j - 1]?.[1] === 'zipla' ? Math.min(t0, yer) : t0, t1, ek, ilk: j === 0 };
};
/** Karakterin gövdesi + yüzü. Yeni katmanlı poz: katmanlar.py'ye noktaları, buraya hareketi eklenir. */
const Govde = ({ kim, an: { poz, t0, t1, ek, ilk }, g, ses, konusma }: { kim: Kim; an: An; g: number; ses?: number; konusma: Replik[] }) => {
  const ad = `${kim}-${poz}`, dt = g - t0, m = (K.kol as Record<string, number[]>)[ad], yon = ek?.bak ?? bakis(kim, poz, g, konusma);
  const soz = Math.max(0, ...konusma.filter(r => r.kim === kim).map(r => clamp((g - r.a + .1) / .25) * clamp((r.b + .3 - g) / .3)));   // konuşuyor mu: replik boyunca 1, başta ve sonda yumuşar
  const kur = (a: number) => ilk ? 0 : a * Math.exp(-7 * dt) * Math.cos(10 * dt);                                          // poza girerken el aşağıdan savrulup durur
  const yuz = (y: string) => <><Agiz ad={y} ses={ses} /><Bak ad={y} yon={yon} />{poz === 'not' && <Kalem g={g} />}{poz === 'kafa' && <Kasi g={g} />}<Goz ad={y} kim={kim} g={g} /></>;  // göz en üstte: kaşıma katmanı sol göze kadar uzanır
  if (ad === 'hoca-kol') { const n = onay(g, konusma); return <Parcalar list={[{ ad: 'hoca-kol-govde' }, { ad: 'hoca-alkis-bas', m: [400, 330], dx: -6, dy: 1 + n * 8, r: -3.2 * (ilk ? 1 : clamp(dt / .4)) - n * 3.5, ic: yuz('hoca-alkis') }]} />; }
  if (ad === 'hoca-suphe') { const s = Math.sin(dt * 2.4); return <Parcalar list={[{ ad: 'hoca-kol-govde' }, { ad: 'hoca-kol-bas', m: [400, 330], dx: s * 3, r: s * 2.4, ic: yuz('hoca-kol') }]} />; }
  if (ad === 'hoca-alkis') { const a = ALKIS[Math.max(0, Math.round(g * 15) - alkisIlk(t0)) % 4], r = Math.max(0, a) * .38;
    return <><Parcalar list={[{ ad: `${ad}-govde` }, { ad: `${ad}-sag`, m: [505, 490], dx: a, dy: 1, r: -r }, { ad: `${ad}-sol`, m: [325, 490], dx: -a, dy: 1, r }]} />{yuz(ad)}</>; }
  const aci = poz === 'selam' ? 13 * Math.sin(dt * 11) * clamp(dt / .15)
    : poz === 'parmak' ? (ek?.salla ? 11 * Math.sin((g - t1) * 12) : 1.5 * Math.sin(g * 5) + soz * 2 * Math.sin(g * 7.3)) + kur(-9)
      : poz === 'tamam' ? 1.4 * Math.sin(g * 2.6) + soz * 2.5 * Math.sin(g * 6.5) + kur(-14)
        : 1.3 * Math.sin(g * 1.9) + soz * (6 * Math.sin(g * 4.7) + 2.5 * Math.sin(g * 8.1 + 1)) + kur(-12);                // anlat: konuşurken el eşlik eder
  return <>{m ? <Parcalar list={[{ ad: `${ad}-govde` }, { ad: `${ad}-onkol`, m, r: aci }]} /> : <Yama ad={ad} />}{yuz(ad)}</>;
};
export const Kar = ({ kim, pozlar, g: gg, x: x0, y, boy, ayna, zip, ses, konusma = [] }: { kim: Kim; pozlar: Poz[]; g: number; x: number; y: number; boy: number; ayna?: boolean; zip?: number; /** gerçek sesin zarfı 0..1; verilmezse ağız pozdaki gibi kalır */ ses?: number; konusma?: Replik[] }) => {
  const g = k15(gg), an = simdi(pozlar, g, zip), { poz } = an, dt = g - an.t0, k = boy / 900;
  const x = x0 - (poz === 'zipla' ? boy * .055 : 0);                                // açılan kol ekran kenarına değmesin
  const cok = zip !== undefined && g >= zip - .2 && g < zip ? .085 * Math.sin((g - zip + .2) / .2 * Math.PI / 2) : 0;      // zıplamadan önce çöker
  const ez = (an.ilk ? 0 : -0.13 * Math.exp(-7 * dt) * Math.cos(20 * dt)) - cok;    // poz değişince ezilip toparlanma
  const nef = Math.sin(g * 2.3 + (ayna ? 0 : 1.7)) * 0.006, kon = (ses ?? 0) > .08 ? Math.abs(Math.sin(g * 8.5)) * .5 : 0;
  const rot = Math.sin(g * 1.5 + (ayna ? 0 : 2)) * 0.7 + (kon ? Math.sin(g * 8.5) * 1.1 : 0) + (poz === 'kafa' ? kasima(g) * Math.sin(g * 19) * .5 : 0);
  const zp = zip === undefined ? 0 : clamp((g - zip) / 0.62), hava = zip !== undefined && zp < 1 ? Math.sin(zp * Math.PI) * 95 : 0;
  return <>
    <div style={{ position: 'absolute', left: x - boy * .2, top: y - boy * .035, width: boy * .4, height: boy * .07, borderRadius: '50%', background: '#3a1420', opacity: .34 * (1 - hava / 260), filter: 'blur(9px)', transform: `scale(${1 - hava / 400})` }} />
    <div style={{ position: 'absolute', width: KW, height: KH, left: x - KW / 2, top: y - TABAN, transformOrigin: `${KW / 2}px ${TABAN}px`,
      transform: `translateY(${-hava - kon * 7}px) rotate(${rot}deg) scale(${k * (1 - ez * .6) * (ayna ? -1 : 1)}, ${k * (1 + ez + nef)})`, filter: 'drop-shadow(0px 9px 7px rgba(35,14,40,.38))' }}>
      <Govde kim={kim} an={an} g={g} ses={ses} konusma={konusma} />
    </div>
  </>;
};

/* ---------- sahne ---------- */
export const Doku = () => <>{[[0, 1], [1919, -1]].map(([t, s]) => <Img key={t} src={KEC} style={{ position: 'absolute', left: 0, top: t, width: 1080, height: 1920, mixBlendMode: 'overlay', opacity: .8, transform: `scaleY(${s})` }} />)}</>;
export const Kagit = ({ children }: { children: React.ReactNode }) => <svg viewBox="0 0 1080 1920" width={1080} height={1920} style={{ position: 'absolute', overflow: 'visible' }}>{children}</svg>;
export const Carpi = ({ g, t, x, y, w, hh }: { g: number; t: number; x: number; y: number; w: number; hh: number }) => <g strokeLinecap="round" fill="none">
  {[[-1, 0], [1, .16]].map(([s, d]) => { const p = q(g, t + d, .18); return p > 0 && <g key={s}>
    <line x1={x - w * s} y1={y - hh} x2={x - w * s + 2 * w * s * p} y2={y - hh + 2 * hh * p} stroke="#0b1026" strokeOpacity={.4} strokeWidth={34} transform="translate(5 11)" />
    <line x1={x - w * s} y1={y - hh} x2={x - w * s + 2 * w * s * p} y2={y - hh + 2 * hh * p} stroke={R.mercan} strokeWidth={34} />
    <line x1={x - w * s} y1={y - hh} x2={x - w * s + 2 * w * s * p} y2={y - hh + 2 * hh * p} stroke={R.dikis} strokeOpacity={.7} strokeWidth={4} strokeDasharray="14 14" />
  </g>; })}
</g>;

/** Açılış başlığındaki √ işaretlerinin üst çizgisi (kimlik fontunda yok). TitleOpener'ın İÇİNE çocuk olarak konur; ölçüler brand/identity.json'dan,
 *  TitleOpener'ın hesabıyla aynıdır. Yalnızca düz satır (vurgusuz) desteklenir. */
export const BaslikKok = ({ g, text }: { g: number; text: string }) => {
  const t = ID.title, s = Math.min(t.maxPx, Math.floor(t.widthPx / (text.length * t.charWidthEm))), cik = lin(g, t.holdSeconds, t.exitSeconds), kal = s * .085;
  ctx = ctx ?? document.createElement('canvas').getContext('2d')!; ctx.font = `${ID.font.weight} ${s}px "${ID.font.family}"`;
  const o = (a: string) => ctx!.measureText(a), x0 = ID.canvas.w / 2 - o(text).width / 2, m = o('√');
  return <g opacity={1 - cik} transform={`translate(0 ${-cik * t.exitLiftPx})`}>{[...text.matchAll(/√\d+/g)].map(r => {
    const a = x0 + o(text.slice(0, r.index)).width + m.actualBoundingBoxRight - kal * .6, b = x0 + o(text.slice(0, r.index! + r[0].length)).width + s * .03;
    return <rect key={r.index} x={a} y={t.baselineY - m.actualBoundingBoxAscent} width={b - a} height={kal} fill={ID.colors.title} />; })}</g>;
};

/** Kısık efektler (sesler.py): alkışta eller kapandıkça, doğru cevapta (zip) parıltı, pit anlarında pıt. Konuşmanın altında kalır. */
const Sesler = ({ hoca, zip, pit }: { hoca: Poz[]; zip?: number; pit: number[] }) => {
  const { fps, durationInFrames } = useVideoConfig(), l = pit.map(s => ({ ad: 'pit', s, v: .2 }));
  if (zip !== undefined) l.push({ ad: 'parilti', s: zip + .02, v: .145 });
  hoca.forEach(([t0, poz], i) => { if (poz !== 'alkis' || hoca[i - 1]?.[1] === 'alkis') return;
    const bit = hoca.slice(i).find(p => p[1] !== 'alkis')?.[0] ?? durationInFrames / fps;
    for (let k = alkisIlk(t0) + KAPALI, n = 0; k / 15 < bit - .05; k += 4, n++) l.push({ ad: `alkis${n % 3 + 1}`, s: k / 15, v: .12 + .045 * rs(k) }); });
  return <>{l.map(({ ad, s, v }, i) => <Sequence key={i} from={Math.max(0, Math.round(s * fps))} layout="none"><Audio src={V[ad]} volume={v} /></Sequence>)}</>;
};

/** Bütün sahne: oda + tahta (`tahta` = tahtadaki SVG) + doku + iki karakter + balon + kısık efektler. Pozlar [başlangıç sn, poz, ek?] listesidir.
 *  zip = doğru cevap anı: Selin çöker, zıplar, inince 'tamam' olur; konfeti dökülür, parıltı duyulur. pit = tahtaya bir şey konan anlar (sn). */
export const Sahne = ({ g, tahta, hoca, selin, ses, zip, pit = [], data, satirlar }: { g: number; tahta: React.ReactNode; hoca: Poz[]; selin: Poz[]; ses: { hoca: number; selin: number }; zip?: number; pit?: number[]; data: Veri; satirlar: Satir[] }) => {
  const konusma = replikler(satirlar, data);
  return <AbsoluteFill style={{ background: R.duvar }}>
    <Kagit><Oda g={g} zip={zip} />{zip !== undefined && <Konfeti g={g} t={zip + .04} />}<Tahta h={YER.tahtaH}>{tahta}</Tahta></Kagit><Doku />
    <Kar kim="hoca" ayna g={g} {...YER.hoca} ses={ses.hoca} pozlar={hoca} konusma={konusma} />
    <Kar kim="selin" g={g} {...YER.selin} ses={ses.selin} zip={zip} pozlar={selin} konusma={konusma} />
    <Kagit><Balon g={g} data={data} satirlar={satirlar} /></Kagit>
    <Sesler hoca={hoca} zip={zip} pit={pit} />
  </AbsoluteFill>;
};
