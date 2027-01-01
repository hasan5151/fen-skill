import React from 'react';
import identity from '../../brand/identity.json';

/** AÇILIŞ KİMLİĞİ (yalnızca ilk kare/açılış): her değer `brand/identity.json` dosyasından okunur. Bu dosyada renk, font adı,
 *  boyut veya konum yazılmaz; değiştirmek için kullanıcının açık isteği gerekir. 0. kare = kapak: ölçek/opaklık girişi yok.
 *  Videoya göre yalnızca `lines` (başlık, vurgulanan kelime) ve `children` (alttaki konu çizimi) değişir. */
export const ID = identity;
export type TitleLine = { text: string; accent?: boolean };

const lin = (g: number, a: number, d: number) => Math.min(1, Math.max(0, (g - a) / d));
const fit = (len: number, max: number) => Math.min(max, Math.floor(ID.title.widthPx / (len * ID.title.charWidthEm)));
const font = `"${ID.font.family}", Impact, sans-serif`;

export const TitleOpener: React.FC<{ g: number; lines: TitleLine[]; children?: React.ReactNode }> = ({ g, lines, children }) => {
  const t = ID.title, b = t.box;
  const exit = lin(g, t.holdSeconds, t.exitSeconds);
  const plain = lines.find(l => !l.accent) ?? lines[0];
  const accent = lines.find(l => l.accent);
  const s1 = fit(plain.text.length, t.maxPx);
  const s2 = accent ? Math.min(fit(accent.text.length, t.accentMaxPx), s1 * t.accentScale) : 0;
  const bw = accent ? accent.text.length * s2 * t.charWidthEm + b.padX * 2 : 0;
  return <svg viewBox={`0 0 ${ID.canvas.w} ${ID.canvas.h}`} width={ID.canvas.w} height={ID.canvas.h}>
    <rect width={ID.canvas.w} height={ID.canvas.h} fill={ID.background} />
    <g opacity={1 - exit} transform={`translate(0 ${-exit * t.exitLiftPx})`}>
      <text x={ID.canvas.w / 2} y={t.baselineY} fontSize={s1} fill={ID.colors.title} fontFamily={font} fontWeight={ID.font.weight} textAnchor="middle">{plain.text}</text>
      {accent && <g transform={`translate(${ID.canvas.w / 2} ${t.baselineY + s2 * b.offsetEm}) rotate(${b.rotateDeg})`}>
        <rect x={-bw / 2} y={-s2 * b.topEm} width={bw} height={s2 * b.heightEm} rx={b.radius} fill={ID.colors.accentBox} />
        <text x={0} y={s2 * b.textDyEm} fontSize={s2} fill={ID.colors.accentText} fontFamily={font} fontWeight={ID.font.weight} textAnchor="middle">{accent.text}</text>
      </g>}
    </g>
    {children}
  </svg>;
};
