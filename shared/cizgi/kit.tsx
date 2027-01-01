import React from 'react';
import { Audio, Sequence, staticFile } from 'remotion';
import { clamp, q } from '../remotion/art';

/** Çizgi film kiti (skill: .claude/skills/cizgi-film).
 *  Bütün animasyon global saniyeden (`g`) ve gerçek kelime başlangıçlarından (`W[i]`) hesaplanır; Math.random / Date / CSS animasyonu yok. */

export type Kamera = { z?: number; x?: number; y?: number };

/** Tam ekran 1080x1920 SVG sahne; `kamera` = { z: yakınlaşma, x, y: odak noktası }. */
export const Tuval: React.FC<{ kamera?: Kamera; arka: string; children: React.ReactNode }> = ({ kamera = {}, arka, children }) => {
  const { z = 1, x = 540, y = 960 } = kamera;
  return <svg viewBox="0 0 1080 1920" width={1080} height={1920} style={{ position: 'absolute', inset: 0, background: arka }}>
    <g transform={`translate(540 960) scale(${z}) translate(${-x} ${-y})`}>{children}</g>
  </svg>;
};

export const Yildizlar: React.FC<{ g: number; n: number[][]; renk?: string }> = ({ g, n, renk = '#fff6dc' }) =>
  <g fill={renk}>{n.map(([x, y, r], i) => <circle key={i} cx={x} cy={y} r={r * (0.75 + 0.25 * Math.sin(g * 3 + i * 1.7))} />)}</g>;

/** Göz kırpma: `every` saniyede bir 0,12 sn kapalı (1 = kapalı). */
export const blink = (g: number, every = 3.2, off = 0) => (((g + off) % every) < 0.12 ? 1 : 0);

export const mix = (a: number, b: number, k: number) => a + (b - a) * k;

/** İki hex rengi karıştır. */
export const mixHex = (a: string, b: string, k: number) => {
  const pa = [1, 3, 5].map(i => parseInt(a.slice(i, i + 2), 16)), pb = [1, 3, 5].map(i => parseInt(b.slice(i, i + 2), 16));
  return '#' + pa.map((v, i) => Math.round(v + (pb[i] - v) * k).toString(16).padStart(2, '0')).join('');
};

/** Gerçek sesten ağız açıklığı 0..1. `m` = src/mouth.json (`python shared/run.py $P mouth`, public/voice.wav'ın kare başına RMS zarfı).
 *  Yalnızca o karakterin repliği süresince açılır: s = W[ilk kelime] - 0.05, e = W[son kelime + 1] (ya da son kelimenin bitişi). */
export const agiz = (m: { fps: number; v: number[] }, g: number, s: number, e: number) =>
  g < s || g > e ? 0 : (m.v[Math.min(m.v.length - 1, Math.max(0, Math.round(g * m.fps)))] ?? 0) / 100;

/** Sahne geçişinde kısa "yerine oturma" ölçeği (1.05 → 1), çekim başlangıcı `a`. */
export const otur = (g: number, a: number) => 1 + 0.05 * (1 - q(g, a, 0.35));

/** Konuşmayan karakterin hafif nefesi (ölçek ±%1). */
export const nefes = (g: number, off = 0) => 1 + 0.01 * Math.sin((g + off) * 2.4);

/** Ses efektleri (kodla üretilir: `python shared/run.py $P efekt` → public/efekt/*.wav). `s` = saniye (genelde W[i]), `ses` 0..1.
 *  Konuşmanın altında kalsın: varsayılan 0.35; konuşma sırasında 0.5'i geçme (ASR ve altyazı kapıları sesi dinler). */
export type Efekt = { ad: 'pop' | 'vuus' | 'zil' | 'roket' | 'parilti' | 'adim'; s: number; ses?: number };
export const Efektler: React.FC<{ list: Efekt[]; fps: number }> = ({ list, fps }) =>
  <>{list.map((e, i) => <Sequence key={i} from={Math.max(0, Math.round(e.s * fps))}>
    <Audio src={staticFile(`efekt/${e.ad}.wav`)} volume={clamp(e.ses ?? 0.35)} />
  </Sequence>)}</>;
