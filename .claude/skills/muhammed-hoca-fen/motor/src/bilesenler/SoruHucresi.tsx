import React from 'react';
import {BASLIK} from '../fontlar';
import type {Soru, Veri} from '../tipler';
import {gorunurUzunluk, Mat} from './Mat';
import {useOlcum} from './Olcum';
import {renkler, turEtiketi, Yildizlar} from './Ortak';

// Mantıksal ölçüler (hücre 540 px genişliğe göre). Sayfalar bunu ölçekler.
export const HUCRE_GEN = 540;
const PAD_X = 22;
const NO_GEN = 40;
export const ICERIK_GEN = HUCRE_GEN - 2 * PAD_X - NO_GEN - 8;
const GOVDE = 20;
// MEB düzeni (tek sütun): görseller çizildikleri boyutun bu katıyla basılır; böylece
// görseldeki 12 px yazı A4'te ~9,5 pt olur.
export const GORSEL_BUYUK = 1.45;

// LGS'deki öncül satırları ("I. …", "II. …") asılı girintiyle dizilir.
const ONCUL = /^\s*(I{1,3}|IV|V)\.\s/;
const paragrafStili = (p: string): React.CSSProperties =>
  ONCUL.test(p) ? {flex: '0 0 auto', paddingLeft: '1.9em', textIndent: '-1.9em'} : {flex: '0 0 auto'};

const sikSutun = (s: Soru, buyuk: boolean, dar = false): number => {
  if (s.sik_duzeni) return s.sik_duzeni;
  const m = Math.max(...(['A', 'B', 'C', 'D'] as const).map((k) => gorunurUzunluk(s.siklar[k].metin)));
  // dar: fen düzeninde yarım genişlikte sütun (LGS fen: "A) Yalnız II   B) I ve II" iki sütun)
  if (m <= (dar ? 6 : buyuk ? 16 : 6)) return 4;
  if (m <= (dar ? 18 : buyuk ? 40 : 22)) return 2;
  return 1;
};

/** LGS fen'deki tablolu şıklar: başlık satırı + her şıkta hücreler ("Değişir | Azalır"). */
const TabloSiklar: React.FC<{v: Veri; s: Soru; buyuk: boolean}> = ({v, s, buyuk}) => {
  const R = renkler(v);
  const bas = s.sik_basliklari ?? [];
  const hucre = (k: 'A' | 'B' | 'C' | 'D') => s.siklar[k].metin.split('|').map((x) => x.trim());
  return (
    <div
      style={{
        display: 'grid',
        gridTemplateColumns: `auto repeat(${bas.length}, 1fr)`,
        columnGap: 14,
        rowGap: buyuk ? 5 : 3,
        alignItems: 'baseline',
        marginTop: buyuk ? 4 : 0,
        flex: '0 0 auto',
      }}
    >
      <span />
      {bas.map((b, i) => (
        <span
          key={'b' + i}
          style={{fontWeight: 700, fontSize: '0.86em', textAlign: 'center', lineHeight: 1.2, paddingBottom: 3}}
        >
          <Mat s={b} />
        </span>
      ))}
      {(['A', 'B', 'C', 'D'] as const).map((k) => (
        <React.Fragment key={k}>
          <b style={{color: R.mercan}}>{k})</b>
          {hucre(k).map((x, i) => (
            <span key={k + i} style={{textAlign: 'center'}}>
              <Mat s={x} />
            </span>
          ))}
        </React.Fragment>
      ))}
    </div>
  );
};

export const SoruHucresi: React.FC<{v: Veri; s: Soru; yuk: number; gen?: number; buyuk?: boolean; dar?: boolean}> = ({
  v,
  s,
  yuk,
  gen = HUCRE_GEN,
  buyuk = false,
  dar = false, // fen düzeni: yarım genişlikte sütun (dar kenar boşluğu)
}) => {
  const R = renkler(v);
  const et = turEtiketi(v, s);
  const g = s.gorsel;
  const padX = dar ? 14 : buyuk ? 34 : PAD_X;
  const noGen = dar ? 40 : buyuk ? 46 : NO_GEN;
  const icerik = gen - 2 * padX - noGen - 8;
  const gKat = (buyuk ? GORSEL_BUYUK : 1) * (g?.olcek ?? 1);
  // Görsel doğal boyutunda (çizim · 1,45) basılır; küçültülmez. Genişliğe ya da yüksekliğe
  // sığmayıp küçülürse [GORSEL] raporlanır: çözüm soruyu tam sayfa yapmak (tam_sayfa: true)
  // ya da yan yana parçaları alt alta dizmektir; görsel küçültülmez.
  let gTaban = 0;
  let gDogal = 0;
  if (g) {
    gDogal = g.yuk * gKat;
    gTaban = g.yuk * Math.min(gKat, icerik / g.gen);
  }
  const {ref, tasma} = useOlcum(`soru ${s.no}`, gDogal || undefined, buyuk ? 0.99 : 0.6);
  const sut = sikSutun(s, buyuk, dar);

  return (
    <div
      ref={ref}
      style={{
        width: gen,
        height: yuk,
        padding: buyuk ? `22px ${padX}px 16px` : `16px ${PAD_X}px 14px`,
        display: 'flex',
        flexDirection: 'column',
        overflow: 'hidden',
        outline: tasma ? `3px dashed ${R.mercan}` : 'none',
        outlineOffset: -4,
        position: 'relative',
      }}
    >
      {/* etiket satırı */}
      <div
        style={{display: 'flex', alignItems: 'center', fontSize: buyuk ? 14 : 13, marginBottom: buyuk ? 10 : 8, flex: '0 0 auto'}}
      >
        <span style={{fontWeight: 700, letterSpacing: '0.07em', color: et.renk}}>{et.metin}</span>
        <Yildizlar n={s.zorluk} boyut={buyuk ? 14 : 13} renk={R.sari} />
        <span style={{marginLeft: 'auto', color: R.gri}}>hedef ≈ {s.hedef_sn} sn</span>
      </div>
      <div style={{display: 'flex', gap: 8, flex: '1 1 auto', minHeight: 0}}>
        <div
          style={{
            width: noGen,
            flex: '0 0 auto',
            fontFamily: BASLIK,
            fontWeight: 800,
            fontSize: buyuk ? 30 : 27,
            lineHeight: buyuk ? '28px' : '27px',
            color: R.mercan,
          }}
        >
          {s.no}.
        </div>
        <div
          style={{
            flex: '1 1 auto',
            minWidth: 0,
            display: 'flex',
            flexDirection: 'column',
            gap: buyuk ? 12 : 9,
            fontSize: GOVDE,
            lineHeight: 1.38,
            minHeight: 0,
          }}
        >
          {s.bilgi ? (
            <div
              style={{
                background: R.bilgi_zemin,
                border: `1.5px solid ${R.bilgi_kenar}`,
                borderRadius: 8,
                padding: buyuk ? '7px 14px 8px' : '6px 12px 7px',
                fontSize: buyuk ? 18.5 : 17.5,
                lineHeight: 1.42,
                flex: '0 0 auto',
              }}
            >
              <b style={{color: R.koyu, marginRight: 8, fontStyle: 'normal'}}>Bilgi</b>
              <i>
                <Mat s={s.bilgi} />
              </i>
            </div>
          ) : null}
          {s.baglam.map((p, i) => (
            <p key={i} style={paragrafStili(p)}>
              <Mat s={p} />
            </p>
          ))}
          {g ? (
            <div
              className="gorsel"
              style={{
                flex: `0 1 ${gTaban}px`,
                minHeight: 0,
                display: 'flex',
                justifyContent: 'center',
                alignItems: 'center',
                margin: buyuk ? '6px 0' : '2px 0',
              }}
            >
              <div
                style={{width: '100%', height: '100%', display: 'flex', justifyContent: 'center'}}
                dangerouslySetInnerHTML={{
                  __html: g.svg.replace(
                    '<svg ',
                    '<svg preserveAspectRatio="xMidYMid meet" style="width:100%;height:100%;max-width:' +
                      Math.round(g.gen * gKat) +
                      'px;display:block" ',
                  ),
                }}
              />
            </div>
          ) : null}
          {s.veri_kartlari?.length ? (
            <div style={{display: 'flex', flexWrap: 'wrap', justifyContent: 'center', gap: 10, flex: '0 0 auto'}}>
              {s.veri_kartlari.map((k, i) => {
                const [zemin, kenar] = R.pastel[k.renk ?? 'mavi'] ?? R.pastel.mavi;
                return (
                  <div
                    key={i}
                    style={{
                      background: zemin,
                      border: `1.5px solid ${kenar}`,
                      borderRadius: 9,
                      padding: '4px 14px 5px',
                      textAlign: 'center',
                      minWidth: 84,
                    }}
                  >
                    <div style={{fontSize: 13.5, color: R.gri, lineHeight: 1.3}}>
                      <Mat s={k.baslik} />
                    </div>
                    <div style={{fontSize: 19, fontWeight: 700, lineHeight: 1.35}}>
                      <Mat s={k.deger} />
                    </div>
                  </div>
                );
              })}
            </div>
          ) : null}
          {(s.baglam_sonra ?? []).map((p, i) => (
            <p key={'s' + i} style={paragrafStili(p)}>
              <Mat s={p} />
            </p>
          ))}
          <p style={{fontWeight: 700, flex: '0 0 auto', marginTop: 2}}>
            <Mat s={s.kok} />
          </p>
          {s.sik_basliklari?.length ? (
            <TabloSiklar v={v} s={s} buyuk={buyuk} />
          ) : (
            <div
              style={{
                display: 'grid',
                gridTemplateColumns: `repeat(${sut}, 1fr)`,
                columnGap: 12,
                rowGap: buyuk ? 6 : 4,
                marginTop: buyuk ? 4 : 0,
                flex: '0 0 auto',
              }}
            >
              {(['A', 'B', 'C', 'D'] as const).map((k) => (
                <div
                  key={k}
                  style={{
                    whiteSpace: sut === 4 ? 'nowrap' : 'normal',
                    paddingLeft: sut === 1 ? '1.6em' : 0,
                    textIndent: sut === 1 ? '-1.6em' : 0,
                  }}
                >
                  <b style={{color: R.mercan, marginRight: 6}}>{k})</b>
                  <Mat s={s.siklar[k].metin} />
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
