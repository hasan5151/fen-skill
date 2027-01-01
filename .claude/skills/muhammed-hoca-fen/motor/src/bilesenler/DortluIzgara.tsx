import React from 'react';
import type {Veri} from '../tipler';
import {CozumKarti} from './CozumKarti';
import {renkler} from './Ortak';
import {HUCRE_GEN, SoruHucresi} from './SoruHucresi';

/**
 * 2×2 ızgara, sütun sırasıyla: sol üst n, sol alt n+1, sağ üst n+2, sağ alt n+3.
 * Mantıksal genişlik 2×540 px; gerçek kutuya ölçeklenir.
 */
export const DortluIzgara: React.FC<{
  v: Veri;
  sorular: number[];
  tip: 'soru' | 'cozum';
  gen: number;
  yuk: number;
  golge?: boolean;
}> = ({v, sorular, tip, gen, yuk, golge}) => {
  const R = renkler(v);
  const olcek = gen / (2 * HUCRE_GEN);
  const mYuk = yuk / olcek;
  const hYuk = mYuk / 2;
  return (
    <div style={{width: gen, height: yuk, position: 'relative'}}>
      <div
        style={{
          width: 2 * HUCRE_GEN,
          height: mYuk,
          transform: `scale(${olcek})`,
          transformOrigin: 'top left',
          position: 'absolute',
          left: 0,
          top: 0,
        }}
      >
        {tip === 'soru' ? (
          <>
            <div
              style={{
                position: 'absolute',
                left: HUCRE_GEN - 1,
                top: 14,
                bottom: 14,
                width: 2,
                background: R.mercan,
                opacity: 0.28,
              }}
            />
            <div
              style={{
                position: 'absolute',
                top: hYuk - 1,
                left: 14,
                right: 14,
                height: 1.5,
                background: R.cizgi,
              }}
            />
          </>
        ) : null}
        {sorular.map((no, i) => {
          const s = v.sorular[String(no)];
          if (!s) return null;
          const sutun = Math.floor(i / 2);
          const satir = i % 2;
          return (
            <div key={no} style={{position: 'absolute', left: sutun * HUCRE_GEN, top: satir * hYuk}}>
              {tip === 'soru' ? (
                <SoruHucresi v={v} s={s} yuk={hYuk} />
              ) : (
                <CozumKarti v={v} s={s} yuk={hYuk} golge={golge} />
              )}
            </div>
          );
        })}
      </div>
    </div>
  );
};
