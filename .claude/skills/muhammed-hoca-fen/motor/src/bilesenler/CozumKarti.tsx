import React from 'react';
import {BASLIK} from '../fontlar';
import type {Soru, Veri} from '../tipler';
import {Mat} from './Mat';
import {useOlcum} from './Olcum';
import {renkler, turEtiketi} from './Ortak';
import {HUCRE_GEN} from './SoruHucresi';

/**
 * Çözüm kartı. Dörtlü düzende sabit yükseklikli bir hücredir; MEB düzeninde (buyuk) tam
 * genişlikte ve içeriği kadar yüksektir, sütunun taşmasını TekSutun ölçer.
 */
export const CozumKarti: React.FC<{v: Veri; s: Soru; yuk?: number; golge?: boolean; gen?: number; buyuk?: boolean}> = ({
  v,
  s,
  yuk,
  golge,
  gen = HUCRE_GEN,
  buyuk = false,
}) => {
  const R = renkler(v);
  const et = turEtiketi(v, s);
  const {ref, tasma} = useOlcum(`çözüm ${s.no}`);
  const yanlislar = (['A', 'B', 'C', 'D'] as const).filter((k) => k !== s.dogru && s.hatalar?.[k]);
  const f = buyuk
    ? {adim: 19.5, not: 17.5, no: 23, etiket: 13.5, cevap: 18, dolgu: '14px 22px 15px', arka: 0}
    : {adim: 17, not: 15, no: 22, etiket: 12.5, cevap: 17, dolgu: '14px 18px', arka: 12};
  return (
    <div style={{width: gen, height: buyuk ? 'auto' : yuk, padding: f.arka, flex: '0 0 auto'}}>
      <div
        ref={ref}
        style={{
          height: buyuk ? 'auto' : '100%',
          background: '#ffffff',
          border: `1.5px solid ${R.cizgi}`,
          borderRadius: 14,
          boxShadow: golge ? '0 3px 10px rgba(14,59,67,0.08)' : 'none',
          padding: f.dolgu,
          overflow: 'hidden',
          outline: tasma ? `3px dashed ${R.mercan}` : 'none',
          outlineOffset: -4,
          display: 'flex',
          flexDirection: 'column',
          gap: 8,
        }}
      >
        <div style={{display: 'flex', alignItems: 'center', gap: 10}}>
          <span
            style={{
              background: R.mercan,
              color: '#fff',
              fontFamily: BASLIK,
              fontWeight: 800,
              fontSize: f.no,
              borderRadius: 7,
              padding: '1px 10px',
              lineHeight: '28px',
            }}
          >
            {s.no}
          </span>
          <span style={{fontSize: f.etiket, fontWeight: 700, letterSpacing: '0.07em', color: et.renk}}>{et.metin}</span>
          <span
            style={{
              marginLeft: 'auto',
              background: R.yesil_zemin,
              color: R.yesil,
              fontWeight: 700,
              fontSize: f.cevap,
              borderRadius: 8,
              padding: '2px 12px',
            }}
          >
            Cevap {s.dogru}
          </span>
        </div>
        <ol style={{margin: 0, padding: 0, listStyle: 'none', fontSize: f.adim, lineHeight: 1.4}}>
          {s.cozum.map((a, i) => (
            <li key={i} style={{display: 'flex', gap: 8, marginBottom: 3}}>
              <b style={{color: R.sari_koyu, minWidth: 18, flex: '0 0 auto'}}>{i + 1}.</b>
              <span>
                <Mat s={a} />
              </span>
            </li>
          ))}
        </ol>
        {yanlislar.length ? (
          <div style={{borderTop: `1px dashed ${R.cizgi}`, paddingTop: 7, fontSize: f.not, lineHeight: 1.38}}>
            <div style={{fontWeight: 700, color: R.mercan, marginBottom: 3}}>
              {v.marka.not_basligi}
              <span style={{color: R.metin, fontWeight: 600}}> — {v.marka.not_alt}</span>
            </div>
            {yanlislar.map((k) => (
              <div key={k} style={{display: 'flex', gap: 6, color: '#3A464C'}}>
                <b style={{color: R.mercan, minWidth: 30, flex: '0 0 auto', whiteSpace: 'nowrap'}}>{k} →</b>
                <span>
                  <Mat s={s.hatalar[k]!} />
                </span>
              </div>
            ))}
          </div>
        ) : null}
      </div>
    </div>
  );
};
