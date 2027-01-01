import React from 'react';
import { AbsoluteFill, Img } from 'remotion';
import { F } from './art';
import grain from './sticker-grain.png';

/** Çıkartma kiti. Çıkartma (die-cut vinyl) stili: animation-styles 51 sticker-explainer tekniği yeniden yazıldı, kod kopyalanmadı.
 *  Beyaz kesim payı (bulanık alfa eşiği), koyu mürekkep kontur, düşen gölge, "şak" diye yapışma eğrisi, iki karede bir adım. */

export const INK = '#1b1424';
export const COL = {
  yellow: '#FFD23F', pink: '#FF6FA6', sky: '#59C3FF', mint: '#5BE0BD', orange: '#FF8A3D', coral: '#FF5A5F',
  wood: '#D08A4C', woodDark: '#A9652E', white: '#FFFFFF', navy: '#1C2252', paper: '#FFF7E8',
};
export const BG = { blue: '#2342E2', teal: '#0E9C86', navy: '#1C2252', green: '#1F7A5A', cherry: '#E23B4E', orange: '#F2662F', ocean: '#0E7C9B', sun: '#FFC531' };

const clamp = (x: number) => Math.min(1, Math.max(0, x));
/** Parça parça doğrusal eğri (kare cinsinden). */
const curve = (x: number, xs: number[], ys: number[]) => {
  if (x <= xs[0]) return ys[0];
  for (let i = 1; i < xs.length; i++) if (x <= xs[i]) return ys[i - 1] + (ys[i] - ys[i - 1]) * (x - xs[i - 1]) / (xs[i] - xs[i - 1]);
  return ys[ys.length - 1];
};
export const ease = (x: number) => { const p = clamp(x); return p < 0.5 ? 4 * p * p * p : 1 - Math.pow(-2 * p + 2, 3) / 2; };
export const rnd = (i: number) => { const x = Math.sin(i * 91.7 + 47.3) * 24634.6345; return x - Math.floor(x); };
/** İki karede bir adım (el yapımı his). */
export const step = (g: number) => Math.floor(g * 15 + 1e-6) / 15;

/** Yapışma: büyük ve eğik gelir, ezilir, oturur. null = henüz yok. */
export const slap = (g: number, t0: number) => {
  const p = (step(g) - t0) * 30;
  if (p < 0) return null;
  return { s: curve(p, [0, 2, 4, 8], [1.8, 0.92, 1.05, 1]), r: curve(p, [0, 2, 4, 8], [10, -4, 2, 0]) };
};
/** Sökülme: kalkar, döner, ekrandan uçar. Dönen değer: dx, dy, r, s, op. */
export const peel = (g: number, t0: number, dx: number, dy: number, rot = 30, d = 0.5) => {
  const p = (step(g) - t0) / d;
  if (p <= 0) return { dx: 0, dy: 0, r: 0, s: 1, op: 1 };
  const lift = clamp(p / 0.25), fly = ease(clamp((p - 0.2) / 0.8));
  return { dx: dx * fly, dy: dy * fly - 30 * lift, r: -6 * lift + rot * fly, s: 1 + 0.08 * lift, op: 1 - clamp((p - 0.85) / 0.15) };
};
/** Yeniden yapıştırma sırasındaki küçük titreme (4 karede bir). */
export const jig = (g: number, k: number, amp = 1.2) => (rnd(Math.floor(g * 7.5) + k * 13) - 0.5) * 2 * amp;

/** Kesim payı + gölge filtresi. Filtre dönüşümsüz bir dış <g>'ye uygulanır; dönüşümler içeride. */
export const Defs = () => <defs>
  <filter id="die" filterUnits="userSpaceOnUse" x={-200} y={-200} width={1480} height={2320}>
    <feGaussianBlur in="SourceAlpha" stdDeviation={8} result="b" />
    <feComponentTransfer in="b" result="m"><feFuncA type="linear" slope={16} intercept={-0.5} /></feComponentTransfer>
    <feFlood floodColor="#ffffff" result="w" />
    <feComposite in="w" in2="m" operator="in" result="halo" />
    <feGaussianBlur in="m" stdDeviation={5} result="sb" />
    <feOffset in="sb" dx={6} dy={11} result="so" />
    <feFlood floodColor="#070b2e" floodOpacity={0.45} result="sc" />
    <feComposite in="sc" in2="so" operator="in" result="sh" />
    <feMerge><feMergeNode in="sh" /><feMergeNode in="halo" /><feMergeNode in="SourceGraphic" /></feMerge>
  </filter>
</defs>;

/** Tek çıkartma: filtre dışta, konum/dönüş/ölçek içeride. */
export const St: React.FC<{ x: number; y: number; r?: number; s?: number; op?: number; children: React.ReactNode }> = ({ x, y, r = 0, s = 1, op = 1, children }) =>
  <g filter="url(#die)" opacity={op}><g transform={`translate(${x} ${y}) rotate(${r}) scale(${s})`}>{children}</g></g>;

/** Yapışarak gelen çıkartma. */
export const Slap: React.FC<{ g: number; t0: number; x: number; y: number; r?: number; s?: number; children: React.ReactNode }> = ({ g, t0, x, y, r = 0, s = 1, children }) => {
  const a = slap(g, t0);
  if (!a) return null;
  return <St x={x} y={y} r={r + a.r} s={s * a.s}>{children}</St>;
};

/** Kelime çıkartması: kalın yazı, mürekkep kontur; beyaz pay filtreden. y = yazının görsel ortası. */
export const Word: React.FC<{ text: string; size: number; fill?: string; ls?: number }> = ({ text, size, fill = COL.yellow, ls = 0 }) =>
  <text textAnchor="middle" y={size * 0.36} fontFamily={F.display} fontSize={size} letterSpacing={ls} fill={fill} stroke={INK}
    strokeWidth={size * 0.085} strokeLinejoin="round" paintOrder="stroke">{text}</text>;

export const starPath = (r0: number, r1: number, n: number) => {
  let d = '';
  for (let i = 0; i < n * 2; i++) {
    const a = (i / (n * 2)) * Math.PI * 2 - Math.PI / 2, r = i % 2 ? r0 : r1;
    d += `${i ? 'L' : 'M'}${(Math.cos(a) * r).toFixed(1)},${(Math.sin(a) * r).toFixed(1)} `;
  }
  return d + 'Z';
};
export const Burst: React.FC<{ r: number; fill: string; text?: string; size?: number; tf?: string }> = ({ r, fill, text, size = 80, tf = COL.white }) =>
  <g>
    <path d={starPath(r * 0.72, r, 12)} fill={fill} stroke={INK} strokeWidth={8} strokeLinejoin="round" />
    {text && <text textAnchor="middle" y={size * 0.36} fontFamily={F.display} fontSize={size} fill={tf} stroke={INK} strokeWidth={size * 0.09} strokeLinejoin="round" paintOrder="stroke">{text}</text>}
  </g>;

/** Kitap: orijin alt orta. */
export const Book: React.FC<{ w: number; h: number; color: string; letter?: string; tilt?: number }> = ({ w, h, color, letter, tilt = 0 }) =>
  <g transform={`rotate(${tilt} 0 0)`}>
    <rect x={-w / 2} y={-h} width={w} height={h} rx={w * 0.12} fill={color} stroke={INK} strokeWidth={Math.max(5, w * 0.06)} strokeLinejoin="round" />
    <rect x={-w / 2 + w * 0.12} y={-h + h * 0.08} width={w * 0.76} height={h * 0.05} rx={h * 0.025} fill={INK} opacity={0.82} />
    <rect x={-w / 2 + w * 0.12} y={-h * 0.13} width={w * 0.76} height={h * 0.05} rx={h * 0.025} fill={INK} opacity={0.82} />
    <rect x={-w / 2 + w * 0.1} y={-h + h * 0.2} width={w * 0.08} height={h * 0.56} rx={w * 0.04} fill="#fff" opacity={0.55} />
    {letter && <text x={w * 0.03} y={-h / 2 + w * 0.22} textAnchor="middle" fontFamily={F.display} fontSize={w * 0.62} fill={INK}>{letter}</text>}
  </g>;

/** Raf: orijin tahtanın üst orta noktası. */
export const Shelf: React.FC<{ w: number; t?: number }> = ({ w, t = 34 }) =>
  <g>
    {[-w * 0.32, w * 0.32].map((x, i) =>
      <path key={i} d={`M${x - t * 0.9},${t - 2} L${x + t * 0.9},${t - 2} L${x - t * 0.9},${t * 3.2} Z`} fill={COL.woodDark} stroke={INK} strokeWidth={6} strokeLinejoin="round" />)}
    <rect x={-w / 2} y={0} width={w} height={t} rx={t * 0.3} fill={COL.wood} stroke={INK} strokeWidth={7} />
    <rect x={-w / 2 + 16} y={t * 0.22} width={w - 32} height={t * 0.18} rx={t * 0.09} fill="#fff" opacity={0.35} />
  </g>;

/** Kesik çizgili boş yuva (kitap yeri). Orijin alt orta. */
export const Slot: React.FC<{ w: number; h: number; color?: string; sw?: number }> = ({ w, h, color = '#fff', sw = 7 }) =>
  <rect x={-w / 2} y={-h} width={w} height={h} rx={w * 0.12} fill="none" stroke={color} strokeWidth={sw} strokeDasharray={`${sw * 3} ${sw * 2.2}`} strokeLinecap="round" />;

/** Piyon (arkadaş). Orijin taban orta. */
export const Pawn: React.FC<{ color: string; s?: number }> = ({ color, s = 1 }) =>
  <g transform={`scale(${s})`}>
    <path d="M-62,0 L62,0 Q66,-22 44,-30 L26,-34 Q14,-90 28,-112 L-28,-112 Q-14,-90 -26,-34 L-44,-30 Q-66,-22 -62,0 Z" fill={color} stroke={INK} strokeWidth={7} strokeLinejoin="round" />
    <rect x={-40} y={-128} width={80} height={22} rx={11} fill={color} stroke={INK} strokeWidth={7} />
    <circle cx={0} cy={-170} r={44} fill={color} stroke={INK} strokeWidth={7} />
    <circle cx={-14} cy={-184} r={11} fill="#fff" opacity={0.6} />
  </g>;

/** Sandalye (yandan). Orijin oturağın orta noktası. */
export const Chair: React.FC<{ color?: string }> = ({ color = COL.wood }) =>
  <g>
    <rect x={44} y={-190} width={30} height={196} rx={10} fill={color} stroke={INK} strokeWidth={7} />
    <rect x={-74} y={-6} width={148} height={28} rx={10} fill={color} stroke={INK} strokeWidth={7} />
    <rect x={-66} y={20} width={22} height={120} rx={8} fill={COL.woodDark} stroke={INK} strokeWidth={6} />
    <rect x={46} y={20} width={22} height={120} rx={8} fill={COL.woodDark} stroke={INK} strokeWidth={6} />
    <rect x={52} y={-170} width={14} height={150} rx={6} fill="#fff" opacity={0.3} />
  </g>;

/** Sahne: renkli kapak zemini, soluk kâğıt şekilleri, kâğıt tanesi (shared/remotion/sticker-grain.png, sticker_grain.py ile bir kez üretilir), sonra çıkartmalar. */
export const Stage: React.FC<{ bg: string; seed?: number; children: React.ReactNode }> = ({ bg, seed = 1, children }) => {
  const sh = [0, 1, 2].map(i => ({ x: 80 + rnd(seed * 7 + i) * 860, y: 160 + rnd(seed * 11 + i) * 1300, r: (rnd(seed * 3 + i) - 0.5) * 40, w: 180 + rnd(seed + i * 5) * 160 }));
  return <AbsoluteFill style={{ background: bg }}>
    <svg viewBox="0 0 1080 1920" width={1080} height={1920} style={{ position: 'absolute', inset: 0 }}>
      <g fill="#fff" opacity={0.07}>
        {sh.map((s, i) => i === 1
          ? <circle key={i} cx={s.x} cy={s.y} r={s.w * 0.5} />
          : <rect key={i} x={s.x - s.w / 2} y={s.y - s.w * 0.3} width={s.w} height={s.w * 0.6} rx={s.w * 0.18} transform={`rotate(${s.r} ${s.x} ${s.y})`} />)}
      </g>
    </svg>
    <Img src={grain} style={{ position: 'absolute', inset: 0, width: 1080, height: 1920, opacity: 0.5, mixBlendMode: 'multiply' }} />
    <svg viewBox="0 0 1080 1920" width={1080} height={1920} style={{ position: 'absolute', inset: 0 }}>
      <Defs />
      {children}
    </svg>
  </AbsoluteFill>;
};
