import React from 'react';

/** ÖRNEK KARAKTER (claude-cizgi-film reposundan) — Pamuk: astronot kasklı turuncu kedi. Tamamı elle yazılmış SVG.
 *  Çizim kuralları (.claude/skills/cizgi-film/references/cizim-kurallari.md): kalın koyu kontur, düz dolgu + tek ton gölge (clipPath ile), büyük parlak gözler.
 *  Yerleşim: taban noktası (x, y) = patilerin altı; s ölçek. Bütün hareket prop'lardan gelir, bileşen kendi başına zaman tutmaz.
 *  blink 0..1 göz kapanması · kuyruk derece · agiz 0..1 konuşma açıklığı · bak yatay göz kayması (px) · kask görünürlüğü
 *  `id` aynı karede birden çok Pamuk varken clipPath kimliklerinin çakışmasını önler. */
export const PAMUK = {
  kontur: '#2a1a12', tuy: '#f2a35c', tuyKoyu: '#d9803c', cizgi: '#c76c2c', krem: '#ffe3c2', pembe: '#ffb3b0', burun: '#f2737a',
  cam: '#e6f4ff', celik: '#c9d3e0', celikKoyu: '#8c9bb0', kirmizi: '#e35d4a',
};
const C = PAMUK;

export const Pamuk: React.FC<{ id: string; x?: number; y?: number; s?: number; don?: number; blink?: number; kuyruk?: number; agiz?: number; bak?: number; kask?: boolean }> =
  ({ id, x = 540, y = 1250, s = 1, don = 0, blink = 0, kuyruk = 0, agiz = 0, bak = 0, kask = true }) => {
    const ey = 34 * (1 - 0.92 * blink);
    return <g transform={`translate(${x} ${y}) rotate(${don}) scale(${s}) translate(-540 -1250)`}>
      <defs>
        <clipPath id={`${id}-govde`}><path d="M418,1250 C392,1150 420,1070 470,1040 L610,1040 C660,1070 690,1150 662,1250 Z" /></clipPath>
        <clipPath id={`${id}-bas`}><path d="M540,850 C640,850 708,900 712,975 C716,1050 650,1092 540,1092 C430,1092 364,1050 368,975 C372,900 440,850 540,850 Z" /></clipPath>
        <linearGradient id={`${id}-cam`} x1="0" y1="0" x2="1" y2="1"><stop offset="0" stopColor="#dff2ff" stopOpacity=".38" /><stop offset=".5" stopColor="#bfe3ff" stopOpacity=".1" /><stop offset="1" stopColor="#9fd0ff" stopOpacity=".22" /></linearGradient>
      </defs>
      {/* kuyruk */}
      <g transform={`rotate(${kuyruk} 640 1225)`}>
        <path d="M640 1225 C760 1215 770 1120 720 1080" fill="none" stroke={C.kontur} strokeWidth={50} strokeLinecap="round" />
        <path d="M640 1225 C760 1215 770 1120 720 1080" fill="none" stroke={C.tuy} strokeWidth={36} strokeLinecap="round" />
        <path d="M745 1150 l26 -6 M742 1185 l26 4" stroke={C.cizgi} strokeWidth={10} strokeLinecap="round" />
      </g>
      {/* gövde + tek ton gölge */}
      <path d="M418,1250 C392,1150 420,1070 470,1040 L610,1040 C660,1070 690,1150 662,1250 Z" fill={C.tuy} stroke={C.kontur} strokeWidth={8} />
      <g clipPath={`url(#${id}-govde)`}>
        <path d="M400 1040 H500 C470 1110 470 1190 500 1260 H400 Z" fill={C.tuyKoyu} />
        <ellipse cx={548} cy={1170} rx={70} ry={95} fill={C.krem} />
        <path d="M630 1100 l40 -10 M640 1140 l38 -4" stroke={C.cizgi} strokeWidth={12} strokeLinecap="round" />
      </g>
      <ellipse cx={502} cy={1240} rx={40} ry={24} fill={C.krem} stroke={C.kontur} strokeWidth={7} />
      <ellipse cx={588} cy={1240} rx={40} ry={24} fill={C.krem} stroke={C.kontur} strokeWidth={7} />
      <path d="M495 1236 v12 M510 1236 v12 M581 1236 v12 M596 1236 v12" stroke="#c99b78" strokeWidth={4} strokeLinecap="round" />
      {kask && <>
        <ellipse cx={540} cy={1076} rx={148} ry={30} fill={C.celik} stroke={C.kontur} strokeWidth={7} />
        <path d="M410 1080 Q540 1112 670 1080" fill="none" stroke={C.celikKoyu} strokeWidth={8} />
        <circle cx={610} cy={1092} r={9} fill={C.kirmizi} stroke={C.kontur} strokeWidth={4} />
      </>}
      {/* kulaklar */}
      <path d="M400 930 L392 790 Q400 776 414 784 L505 868 Z" fill={C.tuy} stroke={C.kontur} strokeWidth={8} strokeLinejoin="round" />
      <path d="M416 900 L414 815 L478 872 Z" fill={C.pembe} />
      <path d="M680 930 L688 790 Q680 776 666 784 L575 868 Z" fill={C.tuy} stroke={C.kontur} strokeWidth={8} strokeLinejoin="round" />
      <path d="M664 900 L666 815 L602 872 Z" fill={C.pembe} />
      {/* baş */}
      <path d="M540,850 C640,850 708,900 712,975 C716,1050 650,1092 540,1092 C430,1092 364,1050 368,975 C372,900 440,850 540,850 Z" fill={C.tuy} stroke={C.kontur} strokeWidth={8} />
      <g clipPath={`url(#${id}-bas)`}>
        <path d="M360 960 C390 1060 450 1100 560 1100 L360 1110 Z" fill={C.tuyKoyu} />
        <ellipse cx={540} cy={1052} rx={110} ry={52} fill={C.krem} />
        <path d="M540 858 v38 M510 862 l6 30 M570 862 l-6 30" stroke={C.cizgi} strokeWidth={11} strokeLinecap="round" />
        <path d="M370 990 l40 -6 M372 1020 l38 2 M710 990 l-40 -6 M708 1020 l-38 2" stroke={C.cizgi} strokeWidth={10} strokeLinecap="round" />
      </g>
      {/* gözler */}
      <ellipse cx={478 + bak} cy={975} rx={27} ry={ey} fill="#22160f" />
      <ellipse cx={602 + bak} cy={975} rx={27} ry={ey} fill="#22160f" />
      {blink < 0.5 && <>
        <circle cx={487 + bak} cy={962} r={10} fill="#fff" /><circle cx={611 + bak} cy={962} r={10} fill="#fff" />
        <circle cx={470 + bak} cy={990} r={5} fill="#fff" /><circle cx={594 + bak} cy={990} r={5} fill="#fff" />
      </>}
      <ellipse cx={430} cy={1025} rx={26} ry={14} fill="#ff8f86" opacity={0.7} />
      <ellipse cx={650} cy={1025} rx={26} ry={14} fill="#ff8f86" opacity={0.7} />
      {/* burun + ağız (agiz > 0 iken açık) */}
      <path d="M526 1012 H554 L540 1028 Z" fill={C.burun} stroke={C.kontur} strokeWidth={5} strokeLinejoin="round" />
      <path d="M540 1028 v8 M540 1036 q-14 16 -28 4 M540 1036 q14 16 28 4" fill="none" stroke={C.kontur} strokeWidth={6} strokeLinecap="round" />
      {agiz > 0.05
        ? <ellipse cx={540} cy={1050 + 6 * agiz} rx={16 + 6 * agiz} ry={6 + 16 * agiz} fill="#7a2a33" stroke={C.kontur} strokeWidth={5} />
        : <path d="M528 1044 q12 22 24 0 Z" fill="#e8505b" stroke={C.kontur} strokeWidth={4} />}
      <path d="M420 1036 l-70 -10 M420 1050 l-68 8 M660 1036 l70 -10 M660 1050 l68 8" stroke={C.kontur} strokeWidth={4} strokeLinecap="round" />
      {/* cam kask */}
      {kask && <>
        <circle cx={540} cy={955} r={200} fill={`url(#${id}-cam)`} stroke={C.cam} strokeWidth={7} opacity={0.95} />
        <circle cx={540} cy={955} r={200} fill="none" stroke={C.kontur} strokeWidth={3} opacity={0.5} />
        <path d="M395 880 A160 160 0 0 1 500 790" fill="none" stroke="#fff" strokeWidth={16} strokeLinecap="round" opacity={0.8} />
        <path d="M392 930 A160 160 0 0 1 396 905" fill="none" stroke="#fff" strokeWidth={16} strokeLinecap="round" opacity={0.8} />
        <ellipse cx={655} cy={1060} rx={34} ry={14} fill="#fff" opacity={0.3} transform="rotate(-35 655 1060)" />
      </>}
    </g>;
  };

/** Karton roket (Pamuk'un aracı). alev 0..1, g titreme için. */
export const Roket: React.FC<{ x: number; y: number; don?: number; s?: number; alev?: number; g?: number }> = ({ x, y, don = 0, s = 1, alev = 0, g = 0 }) =>
  <g transform={`translate(${x} ${y}) rotate(${don}) scale(${s})`}>
    {alev > 0 && <g transform={`scale(1 ${alev * (0.85 + 0.15 * Math.sin(g * 40))})`}>
      <path d="M-34 0 Q0 150 34 0 Z" fill="#ff9f43" stroke={C.kontur} strokeWidth={6} />
      <path d="M-18 0 Q0 90 18 0 Z" fill="#ffd23f" />
    </g>}
    <path d="M-46 0 V-170 Q0 -260 46 -170 V0 Z" fill="#d9a46a" stroke={C.kontur} strokeWidth={7} strokeLinejoin="round" />
    <path d="M10 -238 Q40 -210 46 -170 V0 H18 V-170 Q18 -215 10 -238 Z" fill="#bf8650" />
    <circle cx={0} cy={-150} r={20} fill="#8fd3ff" stroke={C.kontur} strokeWidth={6} />
    <path d="M-46 -40 L-80 0 H-46 Z M46 -40 L80 0 H46 Z" fill={C.kirmizi} stroke={C.kontur} strokeWidth={6} strokeLinejoin="round" />
    <text x={0} y={-70} textAnchor="middle" fontSize={30} fill={C.kontur} style={{ fontFamily: 'Sans', fontWeight: 900, fontStretch: '70%' }}>AY-1</text>
  </g>;
