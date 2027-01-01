import React from 'react';
import {BASLIK, GOVDE} from '../fontlar';
import {MAT_CSS} from './Mat';
import type {Soru, Veri} from '../tipler';

export const renkler = (v: Veri) => v.marka.renkler as Record<string, any>;

/** Sayfanın kökü: global CSS + zemin. */
export const Kabuk: React.FC<{
  gen: number;
  yuk: number;
  zemin: string;
  children: React.ReactNode;
}> = ({gen, yuk, zemin, children}) => (
  <div
    lang="tr"
    style={{
      position: 'relative',
      width: gen,
      height: yuk,
      background: zemin,
      overflow: 'hidden',
      fontFamily: GOVDE,
      color: '#1F2A30',
      WebkitFontSmoothing: 'antialiased',
    }}
  >
    <style>{MAT_CSS + 'p{margin:0}*{box-sizing:border-box}'}</style>
    {children}
  </div>
);

/** "MUHAMMED HOCA · SIFIR HATA" yazı markası (logo yok; marka.json). */
export const Marka: React.FC<{v: Veri; boyut: number; acik?: boolean}> = ({v, boyut, acik}) => {
  const R = renkler(v);
  return (
    <span style={{fontFamily: BASLIK, fontWeight: 800, fontSize: boyut, letterSpacing: '0.02em', lineHeight: 1}}>
      <span style={{color: acik ? '#ffffff' : R.koyu}}>{v.marka.marka_ust}</span>
      <span style={{color: acik ? R.sari : R.mercan, margin: '0 0.25em'}}>·</span>
      <span style={{color: acik ? R.sari : R.mercan}}>{v.marka.marka_alt}</span>
    </span>
  );
};

export const Yildizlar: React.FC<{n: number; boyut: number; renk: string}> = ({n, boyut, renk}) => (
  <span style={{display: 'inline-flex', gap: boyut * 0.12, marginLeft: boyut * 0.4, verticalAlign: '-0.1em'}}>
    {Array.from({length: n}).map((_, i) => (
      <svg key={i} width={boyut} height={boyut} viewBox="0 0 24 24">
        <path
          d="M12 2.2l2.95 6.3 6.85.8-5.07 4.7 1.35 6.8L12 17.4l-6.08 3.4 1.35-6.8L2.2 9.3l6.85-.8z"
          fill={renk}
        />
      </svg>
    ))}
  </span>
);

export const turEtiketi = (v: Veri, s: Soru): {metin: string; renk: string} => {
  const t = v.marka.tur_etiketleri[s.tur];
  let metin: string = t.metin.replace('{yil}', String(v.proje.aday_yili));
  if (s.tur === 'ikiz' && s.ikiz_kaynak?.yil) metin += ` · ${s.ikiz_kaynak.yil}`;
  return {metin, renk: t.renk};
};

/** Çapraz soluk hesap adı (filigran). */
export const Filigran: React.FC<{v: Veri; boyut: number; ust?: boolean}> = ({v, boyut, ust}) => (
  <div
    style={{
      position: 'absolute',
      inset: 0,
      zIndex: ust ? 5 : 'auto',
      display: 'flex',
      alignItems: 'center',
      justifyContent: 'center',
      pointerEvents: 'none',
    }}
  >
    <div
      style={{
        transform: 'rotate(-28deg)',
        fontFamily: BASLIK,
        fontWeight: 800,
        fontSize: boyut,
        color: renkler(v).koyu,
        opacity: 0.03,
        whiteSpace: 'nowrap',
        letterSpacing: '0.04em',
      }}
    >
      {v.marka.hesap}
    </div>
  </div>
);

export const aralikMetni = (sorular: number[]) =>
  sorular.length > 1 ? `${sorular[0]}–${sorular[sorular.length - 1]}` : `${sorular[0]}`;
// "1–2. sorular" / "3. soru"
export const soruMetni = (sorular: number[]) => `${aralikMetni(sorular)}. soru${sorular.length > 1 ? 'lar' : ''}`;
// "1–2. soruların çözümleri" / "3. sorunun çözümü"
export const cozumMetni = (sorular: number[]) =>
  `${aralikMetni(sorular)}. ${sorular.length > 1 ? 'soruların çözümleri' : 'sorunun çözümü'}`;
