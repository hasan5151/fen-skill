import React from 'react';
import { Tuval, Yildizlar, type Kamera } from '../kit';

/** FEN / FİZİK mekân ve nesneleri: Dunya, Ay, Top, Ip, Etiket, Uzay, TahtaOdasi, Yaz. Çizim kuralları: .claude/skills/cizgi-film/references/cizim-kurallari.md
 *  (kalın sıcak koyu kontur #2a1a12, düz dolgu + tek ton gölge, sınırlı palet). Mekânlar 1080x1920 `Tuval`; `children` = karakter katmanı. */
const K = '#2a1a12';
export const RENK = {
  okyanus: '#3f86d8', okyanusKoyu: '#2d68b4', kara: '#63c071', karaKoyu: '#479a55',
  ay: '#ffe7a6', ayKoyu: '#e8c878', krater: '#d9b562', ip: '#e0a64a', ipKoyu: '#a8702a', sari: '#FFD23F', mercan: '#FF6B5E', nane: '#3DDC97', lacivert: '#0F1B2D',
};
const M = RENK;
const YILDIZ = [[90, 180, 4], [260, 120, 3], [420, 260, 5], [700, 150, 3], [880, 230, 4], [990, 420, 3], [140, 520, 3], [960, 720, 5], [70, 900, 4], [1010, 1080, 3], [180, 1210, 4], [860, 1320, 3], [620, 420, 2], [330, 640, 2], [760, 560, 3]];

/** Dünya: ortası (x, y), yarıçap r. Basit kıtalar, sol tarafta tek ton gölge. */
export const Dunya: React.FC<{ id: string; x: number; y: number; r: number; don?: number }> = ({ id, x, y, r, don = 0 }) =>
  <g transform={`translate(${x} ${y}) scale(${r / 100}) rotate(${don})`}>
    <defs><clipPath id={`${id}-dunya`}><circle r={100} /></clipPath></defs>
    <circle r={100} fill={M.okyanus} />
    <g clipPath={`url(#${id}-dunya)`}>
      <path d="M-70 -60 C-40 -80 0 -70 10 -40 C20 -10 -20 0 -30 25 C-40 50 -70 40 -80 10 C-90 -20 -95 -45 -70 -60 Z" fill={M.kara} />
      <path d="M30 -20 C60 -35 95 -10 90 20 C85 50 55 45 45 70 C35 90 10 80 15 55 C20 30 5 0 30 -20 Z" fill={M.kara} />
      <path d="M-20 60 C0 55 20 70 10 90 C0 105 -30 100 -35 85 C-40 72 -35 63 -20 60 Z" fill={M.kara} />
      <path d="M-100 -100 H-30 C-70 -50 -70 50 -30 100 H-100 Z" fill={M.okyanusKoyu} opacity={0.55} />
      <path d="M-60 -92 C-20 -100 30 -96 60 -80" fill="none" stroke="#fff" strokeWidth={6} strokeLinecap="round" opacity={0.35} />
    </g>
    <circle r={100} fill="none" stroke={K} strokeWidth={700 / r > 6 ? 6 : 700 / r} />
  </g>;

/** Ay: ortası (x, y), yarıçap r. */
export const Ay: React.FC<{ id: string; x: number; y: number; r: number }> = ({ id, x, y, r }) =>
  <g transform={`translate(${x} ${y}) scale(${r / 100})`}>
    <defs><clipPath id={`${id}-ay`}><circle r={100} /></clipPath></defs>
    <circle r={150} fill="#fff4cf" opacity={0.12} />
    <circle r={100} fill={M.ay} />
    <g clipPath={`url(#${id}-ay)`}>
      <path d="M-100 -100 H-40 C-80 -40 -80 40 -40 100 H-100 Z" fill={M.ayKoyu} opacity={0.8} />
      <circle cx={-25} cy={-30} r={20} fill={M.krater} /><circle cx={40} cy={20} r={26} fill={M.krater} /><circle cx={-10} cy={50} r={12} fill={M.krater} /><circle cx={45} cy={-50} r={10} fill={M.krater} />
    </g>
    <circle r={100} fill="none" stroke={K} strokeWidth={7} />
  </g>;

/** Halat: kalın sarı-kahve çizgi + bükülme şeritleri. d = SVG yolu. */
export const Ip: React.FC<{ d: string; w?: number; op?: number }> = ({ d, w = 14, op = 1 }) =>
  <g opacity={op}>
    <path d={d} fill="none" stroke={K} strokeWidth={w + 8} strokeLinecap="round" />
    <path d={d} fill="none" stroke={M.ip} strokeWidth={w} strokeLinecap="round" />
    <path d={d} fill="none" stroke={M.ipKoyu} strokeWidth={w * 0.45} strokeDasharray={`${w * 0.5} ${w * 0.9}`} strokeLinecap="round" />
  </g>;

/** Futbol topu: ortası (x, y), yarıçap r. */
export const Top: React.FC<{ id: string; x: number; y: number; r: number; don?: number }> = ({ id, x, y, r, don = 0 }) =>
  <g transform={`translate(${x} ${y}) scale(${r / 100}) rotate(${don})`}>
    <defs><clipPath id={`${id}-top`}><circle r={100} /></clipPath></defs>
    <circle r={100} fill="#fbfbf7" />
    <g clipPath={`url(#${id}-top)`}>
      <path d="M0 -32 L30 -10 L19 26 L-19 26 L-30 -10 Z" fill={K} />
      {[0, 72, 144, 216, 288].map(a => <g key={a} transform={`rotate(${a})`}><path d="M0 -32 L0 -62" stroke={K} strokeWidth={6} /><path d="M-28 -104 L0 -62 L28 -104 Z" fill={K} /></g>)}
      <path d="M-100 -100 H-45 C-85 -40 -85 40 -45 100 H-100 Z" fill="#d9dccf" opacity={0.7} />
    </g>
    <circle r={100} fill="none" stroke={K} strokeWidth={7} />
  </g>;

/** Etiket: eğik sarı kutu (kimlikteki vurgu kutusunun çizgi film hâli). */
export const Etiket: React.FC<{ x: number; y: number; t: string; fs?: number; renk?: string; yazi?: string; rot?: number; s?: number }> = ({ x, y, t, fs = 60, renk = M.sari, yazi = M.lacivert, rot = -3, s = 1 }) => {
  const w = t.length * fs * 0.62 + fs * 0.9, h = fs * 1.45;
  return <g transform={`translate(${x} ${y}) rotate(${rot}) scale(${s})`}>
    <rect x={-w / 2} y={-h / 2 + 8} width={w} height={h} rx={h * 0.25} fill={K} />
    <rect x={-w / 2} y={-h / 2} width={w} height={h} rx={h * 0.25} fill={renk} stroke={K} strokeWidth={6} />
    <text x={0} y={fs * 0.36} fontSize={fs} fontFamily="Display, Impact, sans-serif" fill={yazi} textAnchor="middle">{t}</text>
  </g>;
};

/** Uzay: koyu gök, yıldızlar. Dünya/Ay/ip gibi nesneler children ile çizilir. */
export const Uzay: React.FC<{ id: string; g: number; kamera?: Kamera; children?: React.ReactNode }> = ({ id, g, kamera, children }) =>
  <Tuval kamera={kamera} arka="#0b1230">
    <defs><radialGradient id={`${id}-sis`} cx=".5" cy=".4" r=".8"><stop offset="0" stopColor="#2a2f6e" stopOpacity=".9" /><stop offset="1" stopColor="#0b1230" stopOpacity="0" /></radialGradient></defs>
    <rect x={-600} y={-600} width={2280} height={3120} fill={`url(#${id}-sis)`} />
    <Yildizlar g={g} n={YILDIZ} />
    <g transform="translate(0 960)"><Yildizlar g={g + 1} n={YILDIZ} /></g>
    {children}
  </Tuval>;

/** Tahta odası: sıcak mor duvar, ahşap çerçeveli yeşil tahta (x 90-990, y 330-1130), tebeşir rafı, zemin y 1500.
 *  Tahta yazıları children ile tahta koordinatında çizilir (TEBESIR rengi). `on` = ön katman (Pamuk). */
export const TEBESIR = '#f4f1e6';
export const TahtaOdasi: React.FC<{ id: string; g: number; kamera?: Kamera; children?: React.ReactNode; on?: React.ReactNode }> = ({ id, kamera, children, on }) =>
  <Tuval kamera={kamera} arka="#2a2550">
    <defs>
      <linearGradient id={`${id}-duvar`} x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#2a2550" /><stop offset="1" stopColor="#3a2f5c" /></linearGradient>
      <radialGradient id={`${id}-isik`} cx=".5" cy=".3" r=".7"><stop offset="0" stopColor="#ffb35c" stopOpacity=".18" /><stop offset="1" stopColor="#ffb35c" stopOpacity="0" /></radialGradient>
    </defs>
    <rect x={-600} y={-600} width={2280} height={3120} fill={`url(#${id}-duvar)`} />
    <rect x={-600} y={1500} width={2280} height={1200} fill="#5a3a2a" />
    <line x1={-600} x2={1680} y1={1500} y2={1500} stroke={K} strokeWidth={8} />
    <rect x={60} y={300} width={960} height={860} rx={22} fill="#a8703f" stroke={K} strokeWidth={8} />
    <rect x={90} y={330} width={900} height={800} rx={10} fill="#2f5a46" stroke={K} strokeWidth={5} />
    <path d="M100 340 H980 V420 C700 380 400 460 100 400 Z" fill="#3a6b55" opacity={0.5} />
    <rect x={120} y={1150} width={840} height={26} rx={8} fill="#8a5a32" stroke={K} strokeWidth={6} />
    <rect x={200} y={1134} width={70} height={18} rx={6} fill={TEBESIR} stroke={K} strokeWidth={3} />
    <rect x={300} y={1138} width={50} height={14} rx={6} fill="#ffd9a0" stroke={K} strokeWidth={3} />
    <rect x={-600} y={-600} width={2280} height={3120} fill={`url(#${id}-isik)`} />
    {children}
    {on}
  </Tuval>;

/** Tebeşir yazısı (tahta için). */
export const Yaz: React.FC<{ x: number; y: number; t: string; fs?: number; renk?: string; op?: number; anchor?: 'start' | 'middle' | 'end' }> = ({ x, y, t, fs = 72, renk = TEBESIR, op = 1, anchor = 'middle' }) =>
  <text x={x} y={y} fontSize={fs} fontFamily="Sans, Arial, sans-serif" fontWeight={800} fill={renk} textAnchor={anchor} opacity={op}>{t}</text>;
