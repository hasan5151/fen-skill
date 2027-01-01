import React from 'react';
import { Tuval, Yildizlar, mixHex, type Kamera } from '../kit';

/** ÖRNEK MEKÂNLAR (Pamuk dizisi, claude-cizgi-film reposundan). Her mekân tam ekran 1080x1920 SVG'dir (`Tuval`, shared/cizgi/kit.tsx); `children` karakter katmanıdır
 *  (arka plan ile ön plan arasına çizilir). `kamera` = { z: yakınlaşma, x, y: odak noktası } ile sahne içi kamera hareketi yapılır. `g` = global saniye. */
const K = '#2a1a12';

/** Gece odası: kemerli pencere, ay, çatılar, pervaz, yatak ve yün yumağı. gok 0 = gece mavisi, 1 = mor. */
export const Oda: React.FC<{ id: string; g: number; kamera?: Kamera; gok?: number; rota?: number; children?: React.ReactNode }> = ({ id, g, kamera, gok = 0, rota = 0, children }) => {
  const s1 = mixHex('#16245a', '#3a1a5c', gok), s2 = mixHex('#2f4596', '#7a3aa8', gok), s3 = mixHex('#5a5fae', '#c06bc4', gok);
  return <Tuval kamera={kamera} arka="#2a2550">
    <defs>
      <linearGradient id={`${id}-duvar`} x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#2a2550" /><stop offset="1" stopColor="#3a2f5c" /></linearGradient>
      <linearGradient id={`${id}-gok`} x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor={s1} /><stop offset=".7" stopColor={s2} /><stop offset="1" stopColor={s3} /></linearGradient>
      <radialGradient id={`${id}-ay`}><stop offset="0" stopColor="#fff4cf" stopOpacity=".55" /><stop offset="1" stopColor="#fff4cf" stopOpacity="0" /></radialGradient>
      <radialGradient id={`${id}-lamba`} cx="0" cy="1" r="1"><stop offset="0" stopColor="#ffb35c" stopOpacity=".55" /><stop offset=".6" stopColor="#ff8a4c" stopOpacity=".12" /><stop offset="1" stopColor="#ff8a4c" stopOpacity="0" /></radialGradient>
      <clipPath id={`${id}-pen`}><path d="M250,1240 V700 A290,290 0 0 1 830,700 V1240 Z" /></clipPath>
    </defs>
    <rect x={-400} y={-400} width={1880} height={2720} fill={`url(#${id}-duvar)`} />
    <g fill="#5b4f8f" opacity={0.55}>
      <path d="M110 640l8 18 20 2-15 13 5 19-18-10-18 10 5-19-15-13 20-2z" /><path d="M960 600l6 14 15 1-11 10 4 15-14-8-14 8 4-15-11-10 15-1z" />
      <path d="M150 1060l6 14 15 1-11 10 4 15-14-8-14 8 4-15-11-10 15-1z" /><path d="M930 1010l8 18 20 2-15 13 5 19-18-10-18 10 5-19-15-13 20-2z" />
    </g>
    <g clipPath={`url(#${id}-pen)`}>
      <rect x={240} y={400} width={600} height={860} fill={`url(#${id}-gok)`} />
      <circle cx={680} cy={700} r={300} fill={`url(#${id}-ay)`} />
      <Yildizlar g={g} n={[[320, 560, 4], [400, 660, 3], [300, 820, 5], [470, 500, 3], [560, 590, 4], [790, 900, 3], [430, 900, 3], [780, 560, 5], [360, 745, 5]]} />
      <circle cx={680} cy={690} r={138} fill="#fff1c4" stroke={K} strokeWidth={7} />
      <path d="M680,552 A138,138 0 0 1 680,828 A110,138 0 0 0 680,552 Z" fill="#f2d98f" />
      <circle cx={635} cy={650} r={24} fill="#f0d893" /><circle cx={715} cy={740} r={32} fill="#f0d893" /><circle cx={700} cy={625} r={13} fill="#f0d893" />
      <path d="M240 1150 L330 1080 L420 1150 V1260 H240 Z M560 1260 V1120 L640 1060 L720 1120 L760 1100 L840 1150 V1260 Z" fill="#1b2046" />
      <rect x={300} y={1130} width={22} height={26} fill="#ffcf70" /><rect x={650} y={1140} width={22} height={26} fill="#ffcf70" />
      {rota > 0 && <path d="M790 1130 C840 980 780 870 735 820" fill="none" stroke="#ffd23f" strokeWidth={7} strokeDasharray="4 18" strokeLinecap="round" opacity={rota} />}
    </g>
    <path d="M250,1240 V700 A290,290 0 0 1 830,700 V1240" fill="none" stroke={K} strokeWidth={44} />
    <path d="M250,1240 V700 A290,290 0 0 1 830,700 V1240" fill="none" stroke="#9b6644" strokeWidth={30} />
    <path d="M262,1240 V702 A278,278 0 0 1 540,422" fill="none" stroke="#c2875c" strokeWidth={7} />
    <path d="M540,412 V1240 M250,860 H830" stroke={K} strokeWidth={26} />
    <path d="M540,412 V1240 M250,860 H830" stroke="#9b6644" strokeWidth={13} />
    <path d="M190 1236 H890 L910 1290 H170 Z" fill="#b97a50" stroke={K} strokeWidth={7} strokeLinejoin="round" />
    <rect x={170} y={1290} width={740} height={44} fill="#8a5636" stroke={K} strokeWidth={7} />
    <path d="M200 1250 H880" stroke="#dca07a" strokeWidth={6} strokeLinecap="round" />
    {children}
    <path d="M-40 1920 V1530 C120 1470 300 1500 420 1560 C520 1610 560 1720 560 1920 Z" fill="#3f6fc4" stroke="#1a1430" strokeWidth={8} />
    <path d="M-40 1600 C110 1550 280 1570 400 1630" fill="none" stroke="#6b97e3" strokeWidth={14} strokeLinecap="round" />
    <circle cx={860} cy={1700} r={62} fill="#e35d4a" stroke="#1a1430" strokeWidth={7} />
    <path d="M812 1680 q48 -26 96 8 M806 1712 q54 -30 108 6 M830 1652 q40 30 50 104" fill="none" stroke="#b9402f" strokeWidth={7} />
    <rect x={-400} y={-400} width={1880} height={2720} fill={`url(#${id}-lamba)`} />
  </Tuval>;
};

/** Çatı: gece göğü, ay, kiremit çatı ve baca. Roket/kedi `children` ile eklenir. duman 0..1 kalkış dumanı. */
export const Cati: React.FC<{ id: string; g: number; kamera?: Kamera; duman?: number; children?: React.ReactNode }> = ({ id, g, kamera, duman = 0, children }) =>
  <Tuval kamera={kamera} arka="#0f1a46">
    <defs><linearGradient id={`${id}-g`} x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#0f1a46" /><stop offset="1" stopColor="#3d4a9a" /></linearGradient></defs>
    <rect x={-400} y={-1400} width={1880} height={3720} fill={`url(#${id}-g)`} />
    <Yildizlar g={g} n={[[120, 420, 6], [300, 620, 4], [880, 520, 6], [760, 300, 4], [200, 900, 5], [960, 860, 4], [520, 380, 3], [640, 760, 4], [400, 120, 5], [820, -100, 4], [180, -300, 5], [600, -500, 4]]} />
    <circle cx={860} cy={420} r={90} fill="#fff1c4" stroke={K} strokeWidth={7} />
    <circle cx={835} cy={400} r={16} fill="#f0d893" /><circle cx={885} cy={450} r={20} fill="#f0d893" />
    <path d="M-100 1560 L180 1420 L360 1560 Z" fill="#232a5e" stroke={K} strokeWidth={8} strokeLinejoin="round" />
    <path d="M300 2200 V1500 L620 1300 L940 1500 V2200 Z" fill="#2c3570" stroke={K} strokeWidth={8} strokeLinejoin="round" />
    <path d="M330 1500 L620 1330 L910 1500" fill="none" stroke="#3b4688" strokeWidth={10} />
    <rect x={740} y={1330} width={70} height={140} fill="#3a2c4a" stroke={K} strokeWidth={7} />
    <rect x={420} y={1560} width={110} height={120} fill="#ffcf70" stroke={K} strokeWidth={7} /><rect x={680} y={1560} width={110} height={120} fill="#ffcf70" stroke={K} strokeWidth={7} />
    <path d="M475 1560 V1680 M420 1620 H530 M735 1560 V1680 M680 1620 H790" stroke={K} strokeWidth={6} />
    {[0, 1, 2, 3].map(i => <circle key={i} cx={560 + i * 40 + Math.sin(g * 5 + i) * 30} cy={1300 - i * 30} r={(40 + i * 18) * duman} fill="#e8e3f0" stroke={K} strokeWidth={6} opacity={0.9 * duman} />)}
    {children}
  </Tuval>;

/** Ay yüzeyi: uzakta Dünya, kraterler. ayak 0..1 yeni ayak izlerinin görünürlüğü (gizem). */
export const AyYuzeyi: React.FC<{ id: string; g: number; kamera?: Kamera; iz?: number; children?: React.ReactNode }> = ({ g, kamera, iz = 0, children }) =>
  <Tuval kamera={kamera} arka="#0d1233">
    <Yildizlar g={g} n={[[100, 380, 5], [260, 560, 3], [420, 300, 4], [900, 380, 5], [980, 700, 3], [700, 520, 3], [160, 820, 4], [560, 640, 3]]} />
    <circle cx={820} cy={720} r={110} fill="#3f8fe0" stroke={K} strokeWidth={7} />
    <path d="M760 660 q40 -30 70 10 q-20 40 -60 20 Z M840 760 q40 -10 50 30 q-40 20 -60 0 Z" fill="#3fcf8e" />
    <path d="M-400 2300 V1340 Q300 1250 540 1300 Q820 1350 1480 1270 V2300 Z" fill="#d9d4c3" stroke={K} strokeWidth={8} />
    <ellipse cx={240} cy={1520} rx={110} ry={30} fill="#bdb6a2" stroke={K} strokeWidth={6} />
    <ellipse cx={850} cy={1620} rx={140} ry={36} fill="#bdb6a2" stroke={K} strokeWidth={6} />
    <ellipse cx={560} cy={1780} rx={80} ry={22} fill="#bdb6a2" stroke={K} strokeWidth={5} />
    {/* gizemli iz: kedi patisi değil, üç parmaklı büyük iz */}
    {[0, 1, 2, 3].map(i => { const v = Math.min(1, Math.max(0, iz * 4 - i)); return <g key={i} opacity={v} transform={`translate(${980 - i * 120} ${1420 + (i % 2) * 60}) rotate(-20)`}>
      <ellipse rx={30} ry={22} fill="#a59e88" /><circle cx={-26} cy={-30} r={10} fill="#a59e88" /><circle cx={0} cy={-38} r={10} fill="#a59e88" /><circle cx={26} cy={-30} r={10} fill="#a59e88" />
    </g>; })}
    {children}
  </Tuval>;

/** Bayrak: balık desenli. dik 0..1 dikilme. */
export const BalikBayragi: React.FC<{ x: number; y: number; dik: number; g: number }> = ({ x, y, dik, g }) =>
  <g transform={`translate(${x} ${y}) rotate(${-70 * (1 - dik)})`}>
    <rect x={-6} y={-330} width={12} height={330} fill="#c9d3e0" stroke={K} strokeWidth={5} />
    <path d={`M6 -330 q85 ${-10 + Math.sin(g * 4) * 10} 170 0 v110 q-85 ${10 + Math.sin(g * 4 + 1) * 10} -170 0 Z`} fill="#e35d4a" stroke={K} strokeWidth={6} />
    <path d="M50 -275 q40 -30 80 0 q-40 30 -80 0 Z M130 -275 l26 -18 v36 Z" fill="#fff" />
  </g>;

/** Yatak odası: uyuyan ev sahibi. uyan 0..1 (0 uyuyor, 1 gözler açık, doğrulmuş). */
export const YatakOdasi: React.FC<{ id: string; g: number; kamera?: Kamera; uyan?: number; children?: React.ReactNode }> = ({ g, kamera, uyan = 0, children }) =>
  <Tuval kamera={kamera} arka="#2b2650">
    <rect x={620} y={560} width={320} height={420} rx={20} fill="#203a7a" stroke={K} strokeWidth={10} />
    <circle cx={800} cy={700} r={60} fill="#fff1c4" stroke={K} strokeWidth={6} />
    <path d="M780 560 V980 M620 770 H940" stroke={K} strokeWidth={12} />
    <rect x={120} y={1060} width={120} height={180} rx={14} fill="#6b4a3a" stroke={K} strokeWidth={8} />
    <path d="M150 1060 L180 980 L210 1060 Z" fill="#ffd23f" stroke={K} strokeWidth={6} opacity={0.4 + 0.6 * uyan} />
    <rect x={60} y={1180} width={760} height={360} rx={30} fill="#7b4a8c" stroke={K} strokeWidth={10} />
    <ellipse cx={220} cy={1190} rx={150} ry={70} fill="#f6f1ea" stroke={K} strokeWidth={8} />
    <g transform={`translate(250 1150) rotate(${-25 * uyan}) translate(-250 -1150) translate(0 ${-40 * uyan})`}>
      <circle cx={250} cy={1150} r={80} fill="#f0c49a" stroke={K} strokeWidth={8} />
      <path d="M180 1100 q70 -70 150 -10 q-40 -10 -60 20 q-50 -30 -90 -10 Z" fill="#4a2c1f" stroke={K} strokeWidth={6} />
      {uyan < 0.6
        ? <path d="M215 1160 q15 10 30 0 M265 1160 q15 10 30 0" fill="none" stroke={K} strokeWidth={6} strokeLinecap="round" />
        : <><circle cx={230} cy={1158} r={11} fill={K} /><circle cx={280} cy={1158} r={11} fill={K} /><ellipse cx={256} cy={1195} rx={12} ry={8} fill={K} /></>}
    </g>
    <path d="M60 1250 Q440 1180 820 1260 V1540 H60 Z" fill="#4f7bd0" stroke={K} strokeWidth={10} />
    {uyan < 0.3 && <text x={360} y={1040 - (g * 20) % 40} fontSize={70} fill="#cfcbff" style={{ fontFamily: 'Sans', fontWeight: 900 }}>Z z</text>}
    {children}
  </Tuval>;
