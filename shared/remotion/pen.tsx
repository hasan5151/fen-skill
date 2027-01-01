import React from 'react';
import { Img, useCurrentFrame } from 'remotion';
import { F, clamp } from './art';
import paper from './notebook-paper.jpg';

/** Kareli defter + tükenmez kalem kiti.
 *  animation-styles 05 notepad-doodle tekniği kareli defter için yeniden yazıldı (kod kopyalanmadı; MIT: shared/licenses/LICENSE-animation-styles.txt):
 *  - zemin: shared/remotion/notebook-paper.jpg (krem sayfa, mavi kareler, kırmızı kenar çizgisi; spiral şerit ve doodle yok)
 *  - tükenmez kalem: tek vuruşlu el yazısı rakam yolları stroke-dashoffset ile gerçekten yazılır (font yok)
 *  - el titremesi: mürekkep katmanı 3 karede bir tohum değiştiren hafif yer değiştirme filtresiyle "kaynar" (Math.random yok)
 *  Renk anlam taşır: mavi normal, kırmızı ayrılan son rakam / hata, yeşil onay, sarı fosforlu kalem sonuç. */

export const K = {
  ink: '#1F3AA8', red: '#D2263B', green: '#158F55', hi: '#FFE14D', pencil: '#6F7687', dark: '#1B2033', paper: '#FBF8EE',
};
export const CELL = 60;

/* Tek vuruşlu rakam/simge yolları. Kutu: genişlik `w`, yükseklik 160 (taban 160). */
const G: Record<string, { w: number; d: string }> = {
  '0': { w: 100, d: 'M50 6 C20 6 8 40 8 80 C8 124 22 155 50 155 C78 155 92 124 92 80 C92 38 80 6 50 6 Z' },
  '1': { w: 64, d: 'M8 36 L40 6 L40 156' },
  '2': { w: 100, d: 'M10 42 C12 16 32 5 52 5 C76 5 91 21 91 44 C91 74 62 102 10 155 L95 155' },
  '3': { w: 100, d: 'M12 26 C24 10 38 5 54 5 C76 5 90 20 90 40 C90 62 72 76 46 76 C76 76 94 94 94 116 C94 142 74 156 50 156 C32 156 16 148 8 134' },
  '4': { w: 104, d: 'M66 6 L8 110 L98 110 M74 52 L74 156' },
  '5': { w: 100, d: 'M88 6 L24 6 L15 72 C30 62 43 59 56 59 C80 59 94 79 94 105 C94 135 74 156 48 156 C30 156 16 148 8 136' },
  '6': { w: 100, d: 'M82 16 C72 8 62 5 52 5 C24 5 9 40 9 90 C9 130 25 156 52 156 C78 156 94 136 94 108 C94 80 76 64 52 64 C30 64 14 80 9 98' },
  '7': { w: 100, d: 'M8 6 L94 6 L42 156' },
  '8': { w: 100, d: 'M50 76 C26 76 13 62 13 40 C13 18 29 5 50 5 C71 5 87 18 87 40 C87 62 74 76 50 76 C22 76 7 94 7 116 C7 140 26 156 50 156 C74 156 93 140 93 116 C93 94 78 76 50 76 Z' },
  '9': { w: 100, d: 'M91 58 C86 80 70 92 50 92 C26 92 9 74 9 48 C9 22 27 5 50 5 C76 5 91 24 91 56 L90 112 C88 140 70 156 46 156 C30 156 18 150 10 140' },
  '+': { w: 96, d: 'M48 44 L48 124 M8 84 L88 84' },
  '×': { w: 92, d: 'M14 52 L78 116 M78 52 L14 116' },
  '=': { w: 96, d: 'M8 66 L88 66 M8 106 L88 106' },
  '?': { w: 92, d: 'M12 42 C12 18 30 5 50 5 C72 5 88 19 88 41 C88 63 68 72 54 86 C48 92 48 102 48 114 M48 146 L48 153' },
  '÷': { w: 96, d: 'M8 84 L88 84 M48 40 L48 46 M48 122 L48 128' },
  '-': { w: 76, d: 'M8 84 L68 84' },
  '−': { w: 76, d: 'M8 84 L68 84' },
  ',': { w: 34, d: 'M20 140 C22 150 20 162 8 176' },
  '.': { w: 28, d: 'M14 146 L14 153' },
  '…': { w: 120, d: 'M16 146 L16 153 M60 146 L60 153 M104 146 L104 153' },
  'x': { w: 100, d: 'M12 82 C32 70 46 86 52 110 C58 134 70 158 92 150 M90 80 C72 74 60 94 51 116 C42 138 30 158 10 150' },
  '!': { w: 40, d: 'M20 6 L20 112 M20 146 L20 153' },
  '(': { w: 56, d: 'M48 2 C18 36 10 62 10 82 C10 104 18 128 48 160' },
  ')': { w: 56, d: 'M8 2 C38 36 46 62 46 82 C46 104 38 128 8 160' },
  ' ': { w: 44, d: '' },
};
const GAP = 22;

export const inkWidth = (text: string, h: number) => {
  const s = h / 160;
  return ([...text].reduce((a, ch) => a + (G[ch]?.w ?? 60) + GAP, 0) - GAP) * s;
};

/** `text` ortası `cx` olacak şekilde dizilince her karakterin orta x'i. */
export const centers = (text: string, cx: number, h: number) => {
  const s = h / 160;
  let x = cx - inkWidth(text, h) / 2;
  return [...text].map(ch => { const w = (G[ch]?.w ?? 60) * s; const c = x + w / 2; x += w + GAP * s; return c; });
};

/** El yazısı tükenmez kalem: `p` 0..1 bütün metnin yazılma ilerlemesi (karakterler sırayla). x = `anchor`, y = taban. */
export const Ink: React.FC<{ text: string; x: number; y: number; h: number; p?: number; color?: string; anchor?: 'start' | 'middle' | 'end'; sw?: number; op?: number }> =
  ({ text, x, y, h, p = 1, color = K.ink, anchor = 'middle', sw, op = 1 }) => {
    if (p <= 0 || op <= 0) return null;
    const s = h / 160;
    const total = inkWidth(text, h);
    const x0 = anchor === 'middle' ? x - total / 2 : anchor === 'end' ? x - total : x;
    const chars = [...text];
    const drawn = chars.filter(c => c !== ' ').length;
    let cx = 0, k = 0;
    const width = (sw ?? Math.max(5, h * 0.075)) / s;
    return <g transform={`translate(${x0} ${y - h}) scale(${s})`} opacity={op}>
      {chars.map((ch, i) => {
        const g = G[ch]; const gx = cx; cx += (g?.w ?? 60) + GAP;
        if (!g || !g.d) return null;
        const pi = clamp(p * drawn - k); k++;
        if (pi <= 0) return null;
        return <path key={i} d={g.d} transform={`translate(${gx} 0)`} pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - pi}
          stroke={color} strokeWidth={width} fill="none" strokeLinecap="round" strokeLinejoin="round" />;
      })}
    </g>;
  };

/** Kalemle yazılmış kelime (Archivo, soldan sağa açılan maske ile). */
export const Word: React.FC<{ text: string; x: number; y: number; size: number; p?: number; color?: string; anchor?: 'start' | 'middle' | 'end'; op?: number; weight?: number }> =
  ({ text, x, y, size, p = 1, color = K.ink, anchor = 'middle', op = 1, weight = 800 }) => {
    if (p <= 0 || op <= 0) return null;
    const w = text.length * size * 0.66 + 40;
    const left = anchor === 'middle' ? x - w / 2 : anchor === 'end' ? x - w : x - 20;
    const id = `wm-${text.replace(/[^A-Za-z0-9]/g, '')}-${Math.round(x)}-${Math.round(y)}`;
    return <g opacity={op}>
      <clipPath id={id}><rect x={left} y={y - size * 1.2} width={w * p} height={size * 1.6} /></clipPath>
      <text x={x} y={y} fontSize={size} fill={color} fontFamily={F.sans} fontWeight={weight} textAnchor={anchor} clipPath={`url(#${id})`}>{text}</text>
    </g>;
  };

/** Elle çizilmiş yol (ok, kutu, halka, çizik): `p` ile çizilir. */
export const Stroke: React.FC<{ d: string; p?: number; color?: string; w?: number; op?: number }> =
  ({ d, p = 1, color = K.ink, w = 7, op = 1 }) => {
    if (p <= 0 || op <= 0) return null;
    return <path d={d} pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - clamp(p)} stroke={color} strokeWidth={w} fill="none"
      strokeLinecap="round" strokeLinejoin="round" opacity={op} />;
  };

/** Fosforlu kalem çizgisi (x1 -> x2, yükseklik `h`), soldan sağa sürülür. Mürekkebin ALTINDA çizilmeli. */
export const Hi: React.FC<{ x1: number; x2: number; y: number; h: number; p: number; color?: string; op?: number }> =
  ({ x1, x2, y, h, p, color = K.hi, op = 0.75 }) => {
    if (p <= 0) return null;
    return <path d={`M${x1} ${y} L${x1 + (x2 - x1) * clamp(p)} ${y + 3}`} stroke={color} strokeWidth={h} strokeLinecap="round" opacity={op} fill="none" />;
  };

/** Elle çizilmiş kutu: köşeler hafif kayık (belirlenimci), çizgi biraz taşar. */
export const box = (x1: number, y1: number, x2: number, y2: number, k = 0) => {
  const j = (i: number) => Math.sin((k + 1) * 12.9898 + i * 78.233) * 4;
  return `M${x1 + j(1)} ${y1 + j(2)} L${x2 + j(3)} ${y1 + j(4)} L${x2 + j(5)} ${y2 + j(6)} L${x1 + j(7)} ${y2 + j(8)} Z M${x1 + j(1)} ${y1 + j(2)} L${x1 + 14 + j(9)} ${y1 + j(10)}`;
};
export const ring = (cx: number, cy: number, rx: number, ry = rx) =>
  `M${cx + rx} ${cy} C${cx + rx} ${cy + ry * 0.56} ${cx + rx * 0.56} ${cy + ry} ${cx} ${cy + ry} C${cx - rx * 0.56} ${cy + ry} ${cx - rx} ${cy + ry * 0.56} ${cx - rx} ${cy}` +
  ` C${cx - rx} ${cy - ry * 0.56} ${cx - rx * 0.56} ${cy - ry} ${cx} ${cy - ry} C${cx + rx * 0.6} ${cy - ry} ${cx + rx * 1.04} ${cy - ry * 0.5} ${cx + rx * 1.02} ${cy + ry * 0.12}`;
export const check = (x: number, y: number, s = 1) => `M${x - 30 * s} ${y} L${x - 8 * s} ${y + 26 * s} L${x + 36 * s} ${y - 32 * s}`;
export const cross = (x: number, y: number, s = 1) => `M${x - 30 * s} ${y - 30 * s} L${x + 30 * s} ${y + 30 * s} M${x + 30 * s} ${y - 30 * s} L${x - 30 * s} ${y + 30 * s}`;

/** Kutulu rakam: tek karakter, etrafında elle çizilmiş kare. Kutu ve rakam ayrı ilerler. */
export const Cell: React.FC<{ ch: string; x: number; y: number; h: number; p?: number; bp?: number; color?: string; boxColor?: string; k?: number; op?: number; hi?: number }> =
  ({ ch, x, y, h, p = 1, bp = 1, color = K.ink, boxColor, k = 0, op = 1, hi = 0 }) => {
    if (op <= 0) return null;
    const bw = h * 0.82, top = y - h * 1.12, bot = y + h * 0.14;
    return <g opacity={op}>
      {hi > 0 && <Hi x1={x - bw / 2 + 8} x2={x + bw / 2 - 8} y={(top + bot) / 2} h={bot - top - 20} p={hi} />}
      <Stroke d={box(x - bw / 2, top, x + bw / 2, bot, k)} p={bp} color={boxColor ?? color} w={Math.max(4, h * 0.035)} />
      <Ink text={ch} x={x} y={y} h={h * 0.86} p={p} color={color} />
    </g>;
  };
/** Kutulu sayı için hücre ortaları: adım 0,95h. */
export const slots = (n: number, cx: number, h: number) => new Array(n).fill(0).map((_, i) => cx + (i - (n - 1) / 2) * h * 0.95);

/** Ok başı olan kavis: (x1,y1) -> (x2,y2), kontrol noktası `bend` kadar dik kayar. */
export const Arc: React.FC<{ x1: number; y1: number; x2: number; y2: number; bend: number; p: number; color?: string; w?: number }> =
  ({ x1, y1, x2, y2, bend, p, color = K.ink, w = 7 }) => {
    if (p <= 0) return null;
    const mx = (x1 + x2) / 2, my = (y1 + y2) / 2 + bend;
    const d = `M${x1} ${y1} Q${mx} ${my} ${x2} ${y2}`;
    const a = Math.atan2(y2 - my, x2 - mx);
    const hp = clamp((p - 0.85) / 0.15);
    const L = 26;
    const head = `M${x2 - L * Math.cos(a - 0.5)} ${y2 - L * Math.sin(a - 0.5)} L${x2} ${y2} L${x2 - L * Math.cos(a + 0.5)} ${y2 - L * Math.sin(a + 0.5)}`;
    return <g>
      <Stroke d={d} p={clamp(p / 0.85)} color={color} w={w} />
      {hp > 0 && <Stroke d={head} p={hp} color={color} w={w} />}
    </g>;
  };

/** Kesik kalem çizgisi: parçalar sırayla çizilir. */
export const Dashed: React.FC<{ x1: number; y1: number; x2: number; y2: number; p: number; n?: number; color?: string; w?: number; op?: number }> =
  ({ x1, y1, x2, y2, p, n = 8, color = K.red, w = 6, op = 1 }) => {
    if (p <= 0 || op <= 0) return null;
    return <g opacity={op}>{new Array(n).fill(0).map((_, i) => {
      const a = i / n, b = Math.min((i + 0.55) / n, p);
      if (p <= a) return null;
      return <line key={i} x1={x1 + (x2 - x1) * a} y1={y1 + (y2 - y1) * a} x2={x1 + (x2 - x1) * b} y2={y1 + (y2 - y1) * b}
        stroke={color} strokeWidth={w} strokeLinecap="round" />;
    })}</g>;
  };

/** Karalama (üstünü çizme): kutu içinde zikzak. */
export const Scribble: React.FC<{ x1: number; y1: number; x2: number; y2: number; p: number; n?: number; color?: string; w?: number; op?: number }> =
  ({ x1, y1, x2, y2, p, n = 9, color = K.red, w = 8, op = 1 }) => {
    let d = `M${x1} ${y1}`;
    for (let i = 1; i <= n; i++) {
      const t = i / n;
      d += ` L${i % 2 ? x2 : x1} ${y1 + (y2 - y1) * t + Math.sin(i * 3.1) * 8}`;
    }
    return <Stroke d={d} p={p} color={color} w={w} op={op} />;
  };

/** Defter sayfası: zemin görseli + titreyen mürekkep katmanı (children) + titremeyen üst katman (over).
 *  `zoom` > 1 yalnızca kâğıdı (kareleri) `focus` noktası çevresinde büyütür: yakın çekim hissi; mürekkep ölçüsü çekimde ayrıca seçilir. */
export const Page: React.FC<{ children: React.ReactNode; under?: React.ReactNode; over?: React.ReactNode; zoom?: number; focus?: [number, number] }> = ({ children, under, over, zoom = 1, focus = [540, 960] }) => {
  const f = useCurrentFrame();
  const k = Math.floor(f / 3) % 4;
  return <>
    <Img src={paper} style={zoom === 1 ? { position: 'absolute', inset: 0, width: 1080, height: 1920 }
      : { position: 'absolute', inset: 0, width: 1080, height: 1920, transform: `scale(${zoom})`, transformOrigin: `${focus[0]}px ${focus[1]}px` }} />
    <svg viewBox="0 0 1080 1920" width={1080} height={1920} style={{ position: 'absolute', inset: 0 }}>
      <defs>
        <filter id="wob" filterUnits="userSpaceOnUse" x={0} y={0} width={1080} height={1920}>
          <feTurbulence type="fractalNoise" baseFrequency="0.035" numOctaves={1} seed={2 + k * 5} result="w" />
          <feDisplacementMap in="SourceGraphic" in2="w" scale={4} xChannelSelector="R" yChannelSelector="G" />
        </filter>
      </defs>
      <g style={{ mixBlendMode: 'multiply' }}>{under}</g>
      <g filter="url(#wob)">{children}</g>
      {over}
    </svg>
  </>;
};

export { clamp };
