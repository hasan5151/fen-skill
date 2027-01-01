import React from 'react';

export const C = {
  cream: '#F2EEE3', ink: '#111111', bg: '#121212', panel: '#1D1D20', panel2: '#2A2A2F', line: '#3A3A40',
  yellow: '#F7D117', red: '#E8302F', green: '#35D07F', blue: '#4C8DFF', purple: '#B48CFF', orange: '#FF9F43',
  muted: '#8C8C93', white: '#F6F5F0', navy: '#0E1A33', navy2: '#16264A', teal: '#0B2A30', teal2: '#123B45', mint: '#3DDC97', ice: '#EAF6FA', water: '#0F5B7A', coral: '#FF6B5E',
};
export const F = { display: 'Display, Impact, sans-serif', sans: 'Sans, Arial, sans-serif', mono: 'Mono, Consolas, monospace' };

export const clamp = (x: number) => Math.min(1, Math.max(0, x));
export const lerp = (a: number, b: number, p: number) => a + (b - a) * p;
const outCubic = (x: number) => 1 - Math.pow(1 - x, 3);
const outBack = (x: number) => { const c1 = 1.70158, c3 = c1 + 1; return 1 + c3 * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2); };
/** eased 0..1 progress starting at time a (seconds) lasting d */
export const q = (g: number, a: number, d = 0.45) => outCubic(clamp((g - a) / d));
export const lin = (g: number, a: number, d = 0.45) => clamp((g - a) / d);
export const pop = (g: number, a: number, d = 0.5) => { const x = clamp((g - a) / d); return x <= 0 ? 0 : outBack(x); };
/** damped shake offset after time a */
export const shake = (g: number, a: number, amp = 14, d = 0.5) => { const x = g - a; if (x < 0 || x > d) return 0; return Math.sin(x * 60) * amp * (1 - x / d); };
export const typed = (s: string, g: number, a: number, d: number) => s.slice(0, Math.round(s.length * lin(g, a, d)));

type TP = { x: number; y: number; size?: number; color?: string; font?: string; weight?: number; anchor?: 'start' | 'middle' | 'end'; children: React.ReactNode; opacity?: number; ls?: number };
export const T = ({ x, y, size = 40, color = C.white, font = F.sans, weight = 700, anchor = 'start', children, opacity = 1, ls = 0 }: TP) =>
  <text x={x} y={y} fontSize={size} fill={color} fontFamily={font} fontWeight={weight} textAnchor={anchor} opacity={opacity} letterSpacing={ls}>{children}</text>;

export const Check = ({ x, y, s = 1, color = C.green }: { x: number; y: number; s?: number; color?: string }) =>
  <g transform={`translate(${x} ${y}) scale(${s})`}><circle r={40} fill={color} /><path d="M-18 1 L-5 14 L19 -13" stroke={C.ink} strokeWidth={9} fill="none" strokeLinecap="round" strokeLinejoin="round" /></g>;
export const Cross = ({ x, y, s = 1, color = C.red }: { x: number; y: number; s?: number; color?: string }) =>
  <g transform={`translate(${x} ${y}) scale(${s})`}><circle r={40} fill={color} /><path d="M-15 -15 L15 15 M15 -15 L-15 15" stroke={C.white} strokeWidth={9} strokeLinecap="round" /></g>;

export const Person = ({ x, y, s = 1, color = C.blue, op = 1 }: { x: number; y: number; s?: number; color?: string; op?: number }) =>
  <g transform={`translate(${x} ${y}) scale(${s})`} opacity={op}><circle cx={0} cy={-62} r={26} fill={color} /><path d="M-38 0 Q-38 -30 0 -30 Q38 -30 38 0 Z" fill={color} /></g>;
