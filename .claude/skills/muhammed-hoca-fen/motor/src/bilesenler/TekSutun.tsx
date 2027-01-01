import React, {useEffect, useLayoutEffect, useRef, useState} from 'react';
import {continueRender, delayRender} from 'remotion';
import type {Veri} from '../tipler';
import {CozumKarti} from './CozumKarti';
import {useOlcum} from './Olcum';
import {renkler} from './Ortak';
import {SoruHucresi} from './SoruHucresi';

/**
 * FEN düzeni (LGS fen kitapçığı): soru sayfasında iki sütun, her sütunda bir soru (sol n, sağ n+1);
 * aralarında dikey çizgi. tam_sayfa soru tam genişlikte tek başına durur.
 * MEB düzeni: tek sütun. Soru sayfasında iki soru alt alta (üst yarı, alt yarı), çözüm
 * sayfasında soru sırasıyla en çok dört çözüm. Mantıksal ölçü 1000 × 1318 px: A4 içerik
 * alanına (734 × 968 CSS px) 0,734 ölçekle oturur; 20 px gövde yazısı PDF'te 11 pt olur.
 * Karuselde aynı içerik aynı oranla küçültülür (sayfanın birebir kopyası).
 */
export const TEK_GEN = 1000;
export const TEK_YUK = 1318;
export const SAYFA_SORU = 2;
// Karuselde slaytta tek soru: içerik daha dar bir satıra dizilip slayt genişliğine büyütülür
// (1080 px slaytta gövde yazısı ~24 px).
const TEK_SLAYT_GEN = 840;

const CozumSutunu: React.FC<{v: Veri; sorular: number[]; golge?: boolean}> = ({v, sorular, golge}) => {
  const R = renkler(v);
  const {ref, tasma} = useOlcum(`çözüm sayfası ${sorular[0]}–${sorular[sorular.length - 1]}`);
  return (
    <div
      ref={ref}
      style={{
        width: TEK_GEN,
        height: TEK_YUK,
        display: 'flex',
        flexDirection: 'column',
        gap: 16,
        padding: '14px 0',
        overflow: 'hidden',
        outline: tasma ? `3px dashed ${R.mercan}` : 'none',
        outlineOffset: -4,
      }}
    >
      {sorular.map((no) => {
        const s = v.sorular[String(no)];
        return s ? <CozumKarti key={no} v={v} s={s} gen={TEK_GEN} buyuk golge={golge} /> : null;
      })}
    </div>
  );
};

/**
 * Karusel çözüm slaytı: kartlar doğal yükseklikte dizilir, sonra kutuya sığacak en büyük
 * ölçek seçilir (genişlikte en çok 1:1). İki çözüm slaytı boş kalmadan doldurur.
 */
const SigdirilmisCozum: React.FC<{
  v: Veri;
  sorular: number[];
  gen: number;
  yuk: number;
  golge?: boolean;
  ortala?: boolean;
  mGen?: number;
}> = ({v, sorular, gen, yuk, golge, ortala, mGen = TEK_GEN}) => {
  const ref = useRef<HTMLDivElement>(null);
  const [olcek, setOlcek] = useState<number | null>(null);
  const [ust, setUst] = useState(0);
  const [h] = useState(() => delayRender('Çözüm slaytı sığdırma'));
  useLayoutEffect(() => {
    document.fonts.ready.then(() => {
      requestAnimationFrame(() => {
        const yukseklik = Math.max(ref.current ? ref.current.scrollHeight : TEK_YUK, 1);
        const k = Math.min(gen / mGen, yuk / yukseklik);
        setUst(ortala ? Math.max(0, (yuk - yukseklik * k) / 2) : 0);
        setOlcek(k);
      });
    });
  }, [gen, yuk, ortala, mGen]);
  useEffect(() => {
    if (olcek !== null) continueRender(h);
  }, [olcek, h]);
  const k = olcek ?? gen / mGen;
  return (
    <div style={{width: gen, height: yuk, position: 'relative'}}>
      <div
        ref={ref}
        style={{
          position: 'absolute',
          left: (gen - mGen * k) / 2,
          top: ust,
          width: mGen,
          display: 'flex',
          flexDirection: 'column',
          gap: 18,
          transform: `scale(${k})`,
          transformOrigin: 'top left',
          visibility: olcek === null ? 'hidden' : 'visible',
        }}
      >
        {sorular.map((no) => {
          const s = v.sorular[String(no)];
          return s ? <CozumKarti key={no} v={v} s={s} gen={mGen} buyuk golge={golge} /> : null;
        })}
      </div>
    </div>
  );
};

export const TekSutun: React.FC<{
  v: Veri;
  sorular: number[];
  tip: 'soru' | 'cozum';
  gen: number;
  yuk: number;
  golge?: boolean;
  sigdir?: boolean;
  tek?: boolean; // karusel: slaytta tek soru (dar satır, büyük yazı)
}> = ({v, sorular, tip, gen, yuk, golge, sigdir, tek}) => {
  const R = renkler(v);
  if (tip === 'cozum' && sigdir) {
    return (
      <SigdirilmisCozum
        v={v}
        sorular={sorular}
        gen={gen}
        yuk={yuk}
        golge={golge}
        ortala={tek}
        mGen={tek ? TEK_SLAYT_GEN : TEK_GEN}
      />
    );
  }
  if (tip === 'soru' && tek) {
    const s = v.sorular[String(sorular[0])];
    const k = gen / TEK_SLAYT_GEN;
    return (
      <div style={{width: gen, height: yuk, position: 'relative'}}>
        <div
          style={{
            position: 'absolute',
            left: 0,
            top: 0,
            transform: `scale(${k})`,
            transformOrigin: 'top left',
          }}
        >
          {s ? <SoruHucresi v={v} s={s} yuk={yuk / k} gen={TEK_SLAYT_GEN} buyuk /> : null}
        </div>
      </div>
    );
  }
  const tamSayfa = tip === 'soru' && sorular.length === 1 && !!v.sorular[String(sorular[0])]?.tam_sayfa;
  const hYuk = tamSayfa ? TEK_YUK : TEK_YUK / SAYFA_SORU;
  const olcek = Math.min(gen / TEK_GEN, yuk / TEK_YUK);
  const sol = (gen - TEK_GEN * olcek) / 2;
  const ust = 0;
  const fen = (v.proje.duzen ?? 'fen') === 'fen';
  if (tip === 'soru' && fen && !tamSayfa) {
    const sGen = TEK_GEN / 2;
    return (
      <div style={{width: gen, height: yuk, position: 'relative'}}>
        <div
          style={{
            position: 'absolute',
            left: sol,
            top: ust,
            width: TEK_GEN,
            height: TEK_YUK,
            transform: `scale(${olcek})`,
            transformOrigin: 'top left',
          }}
        >
          {sorular.slice(0, SAYFA_SORU).map((no, i) => {
            const s = v.sorular[String(no)];
            if (!s) return null;
            return (
              <div key={no} style={{position: 'absolute', left: i * sGen, top: 0}}>
                <SoruHucresi v={v} s={s} yuk={TEK_YUK} gen={sGen} buyuk dar />
              </div>
            );
          })}
          <div
            style={{position: 'absolute', left: sGen - 1.5, top: 14, bottom: 14, width: 3, background: R.cizgi}}
          />
        </div>
      </div>
    );
  }
  return (
    <div style={{width: gen, height: yuk, position: 'relative'}}>
      <div
        style={{
          position: 'absolute',
          left: sol,
          top: ust,
          width: TEK_GEN,
          height: TEK_YUK,
          transform: `scale(${olcek})`,
          transformOrigin: 'top left',
        }}
      >
        {tip === 'soru' ? (
          <>
            {sorular.slice(0, SAYFA_SORU).map((no, i) => {
              const s = v.sorular[String(no)];
              if (!s) return null;
              return (
                <div key={no} style={{position: 'absolute', left: 0, top: i * hYuk}}>
                  <SoruHucresi v={v} s={s} yuk={hYuk} gen={TEK_GEN} buyuk />
                </div>
              );
            })}
            {sorular.length > 1 ? (
              <div
                style={{position: 'absolute', top: hYuk - 1, left: 20, right: 20, height: 1.5, background: R.cizgi}}
              />
            ) : null}
          </>
        ) : (
          <CozumSutunu v={v} sorular={sorular} golge={golge} />
        )}
      </div>
    </div>
  );
};
