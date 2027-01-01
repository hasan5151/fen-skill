import React from 'react';
import { F, clamp, lerp } from './art';

export { F, clamp, lerp };
export type SP = { g: number; W: number[] };

/** Tuğla oyuncak paleti (animation-styles 58 brick-toy fikri, 2D SVG olarak yeniden çizildi; kod kopyalanmadı). MIT atfı: shared/licenses/LICENSE-animation-styles.txt. */
export const K = {
  bg: '#F6E6C6', floor: '#E7CF9E', plate: '#38A866', ink: '#262630', mid: '#4C5160', gray: '#B9BEC6', white: '#F7F6F1',
  red: '#E4483A', yellow: '#FFD23F', blue: '#2F6FE0', green: '#3DB56B', orange: '#FF9A3D', purple: '#8A5CF6', teal: '#22A7A0',
  night: '#18213D', night2: '#23305A', led: '#6BF29A', ledOff: '#3A3F4C', warn: '#FFB02E',
};
export const GROUND = 1240;

/** '#rrggbb' ya da mix()'in döndürdüğü 'rgb(r,g,b)' */
const hx = (s: string) => s.startsWith('#') ? [1, 3, 5].map(i => parseInt(s.slice(i, i + 2), 16)) : (s.match(/\d+/g) ?? ['0', '0', '0']).slice(0, 3).map(Number);
export const mix = (a: string, b: string, t: number) => {
  const A = hx(a), B = hx(b);
  return `rgb(${A.map((v, i) => Math.round(v + (B[i] - v) * clamp(t))).join(',')})`;
};
export const lite = (c: string) => mix(c, '#FFFFFF', 0.3);
export const shade = (c: string) => mix(c, '#000000', 0.25);
export const deep = (c: string) => mix(c, '#000000', 0.45);

/* zaman yardımcıları (g = küresel saniye) */
const smooth = (x: number) => { x = clamp(x); return x * x * (3 - 2 * x); };
export const seg = (g: number, a: number, b: number) => clamp((g - a) / (b - a));
export const ss = (g: number, a: number, b: number) => smooth(seg(g, a, b));
export const eo = (x: number) => 1 - Math.pow(1 - clamp(x), 3);
export const ei = (x: number) => Math.pow(clamp(x), 2);
/** taşmalı belirme 0 -> ~1.08 -> 1 */
export const pp = (g: number, a: number, d = 0.4) => {
  if (g <= a) return 0;
  const x = clamp((g - a) / d), c1 = 1.70158, c3 = c1 + 1;
  return 1 + c3 * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2);
};
/** yukarıdan düşen tuğla: t anında y0'dan y1'e yerçekimiyle düşer, oturunca küçük sekme */
export const fall = (g: number, t: number, y1: number, y0 = -200, d = 0.38) => {
  const e = (g - t) / d;
  if (e <= 0) return y0;
  if (e < 1) return lerp(y0, y1, e * e);
  const k = g - t - d;
  return y1 - Math.abs(Math.sin(k * 16)) * 18 * Math.max(0, 1 - k / 0.3);
};
export const wob = (g: number, amp: number, f = 9) => Math.sin(g * f) * amp;
export const hash = (a: number, b = 0) => {
  let x = Math.imul((a | 0) ^ 0x2c1b3c6d, 0x297a2d39) ^ Math.imul((b | 0) + 11, 0x5bd1e995);
  x = Math.imul(x ^ (x >>> 15), 0x2c1b3c6d); x ^= x >>> 12;
  return (x >>> 0) / 4294967296;
};

/** tam tuval SVG katmanı */
export const Svg: React.FC<{ children: React.ReactNode }> = ({ children }) =>
  <svg viewBox="0 0 1080 1920" width={1080} height={1920} style={{ position: 'absolute', left: 0, top: 0 }}>{children}</svg>;

export const Tx: React.FC<{ x: number; y: number; s: string; size?: number; c?: string; font?: string; w?: number; a?: 'start' | 'middle' | 'end'; op?: number; sc?: number; rot?: number }> =
  ({ x, y, s, size = 56, c = K.ink, font = F.sans, w = 900, a = 'middle', op = 1, sc = 1, rot = 0 }) =>
    <text transform={`translate(${x} ${y}) rotate(${rot}) scale(${sc})`} fontFamily={font} fontWeight={w} fontSize={size} fill={c} textAnchor={a} opacity={op} xmlSpace="preserve">{s}</text>;

/** krem zemin + yeşil taban plakası (studlu) + alt bant */
export const Bg: React.FC<{ plate?: boolean; y?: number; x0?: number; x1?: number }> = ({ plate = true, y = GROUND, x0 = 40, x1 = 1040 }) => <>
  <rect width={1080} height={1920} fill={K.bg} />
  <rect y={y + 40} width={1080} height={1920 - y} fill={K.floor} />
  {plate && <Plate x={x0} y={y} w={x1 - x0} />}
</>;

export const Plate: React.FC<{ x: number; y: number; w: number; c?: string; op?: number }> = ({ x, y, w, c = K.plate, op = 1 }) => {
  const n = Math.max(1, Math.floor(w / 60));
  return <g opacity={op}>
    {Array.from({ length: n }, (_, i) => <rect key={i} x={x + (i + 0.5) * (w / n) - 16} y={y - 8} width={32} height={12} rx={4} fill={lite(c)} />)}
    <rect x={x} y={y} width={w} height={40} rx={8} fill={c} />
    <rect x={x} y={y + 28} width={w} height={12} rx={6} fill={shade(c)} />
  </g>;
};

/** studlu tuğla, önden: sol üst (x,y), genişlik w, yükseklik h */
export const Brick: React.FC<{ x: number; y: number; w: number; h: number; c: string; n?: number; op?: number; studs?: boolean; children?: React.ReactNode }> =
  ({ x, y, w, h, c, n, op = 1, studs = true, children }) => {
    const cnt = n ?? Math.max(1, Math.round(w / 62));
    const gap = w / cnt, sw = Math.min(40, gap * 0.6);
    return <g opacity={op}>
      {studs && Array.from({ length: cnt }, (_, i) => <g key={i}>
        <rect x={x + gap * (i + 0.5) - sw / 2} y={y - 13} width={sw} height={17} rx={5} fill={shade(c)} />
        <rect x={x + gap * (i + 0.5) - sw / 2} y={y - 15} width={sw} height={8} rx={4} fill={lite(c)} />
      </g>)}
      <rect x={x} y={y} width={w} height={h} rx={9} fill={c} />
      <rect x={x + 4} y={y + 3} width={w - 8} height={Math.min(11, h * 0.15)} rx={5} fill={lite(c)} />
      <rect x={x} y={y + h - 10} width={w} height={10} rx={5} fill={shade(c)} />
      <rect x={x} y={y} width={w} height={h} rx={9} fill="none" stroke={deep(c)} strokeWidth={3} />
      {children}
    </g>;
  };

/** etiket tuğlası: beyaz (veya renkli) tuğla üstünde yazı */
export const Chip: React.FC<{ x: number; y: number; s: string; size?: number; c?: string; ink?: string; sc?: number; op?: number; font?: string; studs?: boolean }> =
  ({ x, y, s, size = 56, c = K.white, ink = K.ink, sc = 1, op = 1, font = F.display, studs = true }) => {
    const w = s.length * size * (font === F.display ? 0.7 : 0.62) + size * 0.9, h = size * 1.5;
    return <g transform={`translate(${x} ${y}) scale(${sc})`} opacity={op}>
      <Brick x={-w / 2} y={-h / 2} w={w} h={h} c={c} studs={studs} />
      <Tx x={0} y={size * 0.36} s={s} size={size} c={ink} font={font} w={font === F.display ? 400 : 900} />
    </g>;
  };

/** kalın ok: (x1,y1) -> (x2,y2) */
export const Arrow: React.FC<{ x1: number; y1: number; x2: number; y2: number; c?: string; w?: number; p?: number; op?: number }> = ({ x1, y1, x2, y2, c = K.ink, w = 22, p = 1, op = 1 }) => {
  if (p <= 0) return null;
  const ex = lerp(x1, x2, p), ey = lerp(y1, y2, p), a = Math.atan2(ey - y1, ex - x1), hl = w * 2.1;
  const bx = ex - Math.cos(a) * hl, by = ey - Math.sin(a) * hl, nx = -Math.sin(a), ny = Math.cos(a);
  return <g opacity={op}>
    <line x1={x1} y1={y1} x2={bx} y2={by} stroke={c} strokeWidth={w} strokeLinecap="round" />
    <path d={`M${ex},${ey} L${bx + nx * w * 1.5},${by + ny * w * 1.5} L${bx - nx * w * 1.5},${by - ny * w * 1.5} Z`} fill={c} strokeLinejoin="round" stroke={c} strokeWidth={6} />
  </g>;
};

export const Check: React.FC<{ x: number; y: number; s?: number; p?: number }> = ({ x, y, s = 1, p = 1 }) => p <= 0 ? null :
  <g transform={`translate(${x} ${y}) scale(${s * p})`}><circle r={46} fill={K.green} stroke={deep(K.green)} strokeWidth={4} />
    <path d="M-21 2 L-6 18 L23 -16" stroke={K.white} strokeWidth={12} fill="none" strokeLinecap="round" strokeLinejoin="round" /></g>;
export const XMark: React.FC<{ x: number; y: number; s?: number; p?: number }> = ({ x, y, s = 1, p = 1 }) => p <= 0 ? null :
  <g transform={`translate(${x} ${y}) scale(${s * p})`}><circle r={46} fill={K.red} stroke={deep(K.red)} strokeWidth={4} />
    <path d="M-18 -18 L18 18 M18 -18 L-18 18" stroke={K.white} strokeWidth={12} strokeLinecap="round" /></g>;

/** tuğla oyuncak figürü (kafa + gövde), ayak noktası (x,y) */
export const Fig: React.FC<{ x: number; y: number; c: string; s?: number; op?: number; step?: number }> = ({ x, y, c, s = 1, op = 1, step = 0 }) =>
  <g transform={`translate(${x} ${y}) scale(${s})`} opacity={op}>
    <rect x={-20} y={-46} width={16} height={46} rx={5} fill={K.mid} transform={`rotate(${step * 12} -12 -46)`} />
    <rect x={4} y={-46} width={16} height={46} rx={5} fill={K.mid} transform={`rotate(${-step * 12} 12 -46)`} />
    <path d="M-30,-48 L-24,-104 L24,-104 L30,-48 Z" fill={c} stroke={deep(c)} strokeWidth={3} />
    <rect x={-10} y={-118} width={20} height={14} fill={K.yellow} />
    <rect x={-24} y={-160} width={48} height={44} rx={14} fill={K.yellow} stroke={deep(K.yellow)} strokeWidth={3} />
    <rect x={-10} y={-170} width={20} height={12} rx={4} fill={K.yellow} stroke={deep(K.yellow)} strokeWidth={3} />
    <circle cx={-8} cy={-142} r={3.5} fill={K.ink} /><circle cx={8} cy={-142} r={3.5} fill={K.ink} />
    <path d="M-8,-130 Q0,-124 8,-130" stroke={K.ink} strokeWidth={3} fill="none" strokeLinecap="round" />
  </g>;
