import React, {useEffect, useLayoutEffect, useRef, useState} from 'react';
import {continueRender, delayRender} from 'remotion';
import {BASLIK} from '../fontlar';
import type {Bolum, Soru, Veri} from '../tipler';
import {Mat} from './Mat';
import {useOlcum} from './Olcum';
import {renkler} from './Ortak';
import {GORSEL_BUYUK} from './SoruHucresi';

/**
 * Yazılı biçimi (proje.format === 'yazili'): açık uçlu yazılı provası.
 * Mantıksal sayfa 1000 × 1318 px (TekSutun ile aynı ölçek; 20 px gövde PDF'te 11 pt).
 * Soru hücresinde cevap alanı kalan bütün yüksekliği doldurur; en az CEVAP_EN_AZ px kalmazsa
 * "[CEVAP]" uyarısı verilir (soruyu tam sayfa yap ya da metni kısalt).
 */
export const Y_GEN = 1000;
export const Y_YUK = 1318;
export const UST_BILGI_YUK = 356;
const GOVDE = 20;
const CEVAP_EN_AZ = 160; // sorunun tek çözüm alanı (maddeler dahil)

export const yaziliMi = (v: Veri) => v.proje.format === 'yazili';
/** false ise tek kâğıt: senaryo tablosu, senaryo adları ve açıklamaları basılmaz. */
export const senaryoGoster = (v: Veri) => v.proje.yazili?.senaryo_goster !== false;
/** Resmî tablodaki senaryo sayısı (yazılmış kâğıt sayısından bağımsız). */
export const senaryoSayisi = (v: Veri) => v.proje.yazili?.kazanimlar[0]?.senaryo.length ?? v.proje.bolumler.length;
/** Tabloya göre i. senaryonun (0 tabanlı) soru sayısı. */
export const senaryoSoruSayisi = (v: Veri, i: number) =>
  (v.proje.yazili?.kazanimlar ?? []).reduce((t, k) => t + (k.senaryo[i] ?? 0), 0);
export const tabloSoruToplami = (v: Veri) =>
  Array.from({length: senaryoSayisi(v)}, (_, i) => senaryoSoruSayisi(v, i)).reduce((a, b) => a + b, 0);
const bolumBul = (v: Veri, no: number) => v.proje.bolumler.find((b) => b.no === no)!;
const kagitSorulari = (v: Veri, b: Bolum) =>
  Array.from({length: b.son - b.ilk + 1}, (_, i) => v.sorular[String(b.ilk + i)]).filter(Boolean);

/** Cevap alanlarının yüksekliğini ölçer; yetmeyen alanı [CEVAP] ile raporlar. */
const useCevapOlcum = (etiket: string, enAz: number) => {
  const ref = useRef<HTMLDivElement>(null);
  const [h] = useState(() => delayRender('Cevap alanı ' + etiket));
  useLayoutEffect(() => {
    let bitti = false;
    document.fonts.ready.then(() => {
      requestAnimationFrame(() => {
        if (bitti) return;
        bitti = true;
        const kutular = ref.current ? Array.from(ref.current.querySelectorAll('.cevap-alani')) : [];
        kutular.forEach((k) => {
          const y = (k as HTMLElement).offsetHeight;
          if (y < enAz) {
            console.warn(`[CEVAP] ${etiket}: cevap alanı ${Math.round(y)} px; en az ${enAz} px olmalı (tam sayfa yap ya da metni kısalt)`);
          }
        });
        continueRender(h);
      });
    });
  }, [etiket, enAz, h]);
  return ref;
};

const CevapAlani: React.FC<{v: Veri; etiket?: string}> = ({v, etiket = ''}) => {
  const R = renkler(v);
  return (
    <div
      className="cevap-alani"
      style={{
        flex: '1 1 0',
        minHeight: 0,
        border: `1.5px dashed ${R.cizgi}`,
        borderRadius: 10,
        position: 'relative',
        backgroundColor: '#ffffff',
        backgroundImage: `linear-gradient(${R.cizgi}55 1px, transparent 1px), linear-gradient(90deg, ${R.cizgi}55 1px, transparent 1px)`,
        backgroundSize: '26px 26px',
        backgroundPosition: '-1px -1px',
      }}
    >
      <span
        style={{
          position: 'absolute',
          left: 10,
          top: 6,
          fontSize: 13,
          fontWeight: 700,
          letterSpacing: '0.08em',
          color: R.gri,
          background: '#fff',
          padding: '0 6px',
        }}
      >
        ÇÖZÜM{etiket ? <span style={{letterSpacing: '0.02em'}}> {etiket}</span> : null}
      </span>
    </div>
  );
};

const PuanEtiketi: React.FC<{v: Veri; puan: number; kucuk?: boolean}> = ({v, puan, kucuk}) => {
  const R = renkler(v);
  return (
    <span
      style={{
        fontSize: kucuk ? 15 : 16,
        fontWeight: 700,
        color: R.koyu,
        background: R.bilgi_zemin,
        border: `1.5px solid ${R.bilgi_kenar}`,
        borderRadius: 8,
        padding: kucuk ? '0 8px' : '1px 10px',
        whiteSpace: 'nowrap',
        flex: '0 0 auto',
      }}
    >
      {puan} puan
    </span>
  );
};

// ------------------------------------------------------------------ soru hücresi
export const YaziliSoruHucresi: React.FC<{v: Veri; s: Soru; yuk: number; gen?: number}> = ({v, s, yuk, gen = Y_GEN}) => {
  const R = renkler(v);
  const g = s.gorsel;
  const padX = 34;
  const noGen = 46;
  const icerik = gen - 2 * padX - noGen - 8;
  const gKat = GORSEL_BUYUK * (g?.olcek ?? 1);
  let gTaban = 0;
  let gDogal = 0;
  if (g) {
    gDogal = g.yuk * gKat;
    gTaban = g.yuk * Math.min(gKat, icerik / g.gen);
  }
  const {ref, tasma} = useOlcum(`soru ${s.no}`, gDogal || undefined, 0.99);
  const maddeler = s.maddeler ?? [];
  const cevapRef = useCevapOlcum(`soru ${s.no}`, CEVAP_EN_AZ);
  return (
    <div
      ref={ref}
      style={{
        width: gen,
        height: yuk,
        padding: `20px ${padX}px 18px`,
        display: 'flex',
        flexDirection: 'column',
        overflow: 'hidden',
        outline: tasma ? `3px dashed ${R.mercan}` : 'none',
        outlineOffset: -4,
      }}
    >
      <div style={{display: 'flex', gap: 8, flex: '1 1 auto', minHeight: 0}}>
        <div
          style={{
            width: noGen,
            flex: '0 0 auto',
            fontFamily: BASLIK,
            fontWeight: 800,
            fontSize: 30,
            lineHeight: '28px',
            color: R.mercan,
          }}
        >
          {s.sira ?? s.no}.
        </div>
        <div
          ref={cevapRef}
          style={{
            flex: '1 1 auto',
            minWidth: 0,
            display: 'flex',
            flexDirection: 'column',
            gap: 11,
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
                padding: '7px 14px 8px',
                fontSize: 18.5,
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
            <p key={i} style={{flex: '0 0 auto'}}>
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
                margin: '4px 0',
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
            <p key={'s' + i} style={{flex: '0 0 auto'}}>
              <Mat s={p} />
            </p>
          ))}
          <div style={{display: 'flex', gap: 14, alignItems: 'flex-start', flex: '0 0 auto'}}>
            <p style={{fontWeight: 700, flex: '1 1 auto'}}>
              <Mat s={s.kok} />
            </p>
            {!maddeler.length && s.puan ? <PuanEtiketi v={v} puan={s.puan} /> : null}
          </div>
          {maddeler.map((m) => (
            <div key={m.harf} style={{display: 'flex', gap: 8, alignItems: 'flex-start', flex: '0 0 auto', marginTop: -4}}>
              <b style={{color: R.mercan, width: 24, flex: '0 0 auto'}}>{m.harf})</b>
              <p style={{flex: '1 1 auto'}}>
                <Mat s={m.metin} />
              </p>
              <span style={{marginLeft: 6}}>
                <PuanEtiketi v={v} puan={m.puan} kucuk />
              </span>
            </div>
          ))}
          <CevapAlani v={v} etiket={maddeler.length ? `(${maddeler.map((m) => m.harf).join(', ')})` : ''} />
        </div>
      </div>
    </div>
  );
};

// ------------------------------------------------------------------ kâğıt başlığı
export const KagitUstBilgi: React.FC<{v: Veri; b: Bolum; gen?: number}> = ({v, b, gen = Y_GEN}) => {
  const R = renkler(v);
  const y = v.proje.yazili!;
  const sorular = kagitSorulari(v, b);
  const toplam = sorular.reduce((t, s) => t + (s.puan ?? 0), 0);
  const konular: [string, number][] = [];
  sorular.forEach((s) => {
    const k = y.kazanimlar.find((x) => x.kod === s.kazanim);
    const ad = k?.konu ?? '?';
    const var_ = konular.find((x) => x[0] === ad);
    if (var_) var_[1]++;
    else konular.push([ad, 1]);
  });
  const hucre: React.CSSProperties = {
    border: `1.3px solid ${R.cizgi}`,
    textAlign: 'center',
    fontSize: 17,
    padding: '3px 0',
  };
  const alan = (ad: string, w: number | string) => (
    <div style={{flex: typeof w === 'number' ? `0 0 ${w}px` : w, display: 'flex', alignItems: 'flex-end', gap: 8}}>
      <span style={{fontWeight: 700, fontSize: 17, color: R.koyu, whiteSpace: 'nowrap'}}>{ad}:</span>
      <span style={{flex: 1, borderBottom: `1.5px dotted ${R.gri}`, height: 22}} />
    </div>
  );
  return (
    <div style={{width: gen, height: UST_BILGI_YUK, padding: '16px 34px 10px', display: 'flex', flexDirection: 'column', gap: 10}}>
      <div style={{border: `2px solid ${R.koyu}`, borderRadius: 12, overflow: 'hidden', flex: '0 0 auto'}}>
        <div
          style={{
            background: R.koyu,
            color: '#fff',
            padding: '8px 16px 9px',
            display: 'flex',
            alignItems: 'center',
            gap: 14,
          }}
        >
          <div>
            <div style={{fontSize: 15, fontWeight: 600, opacity: 0.9, letterSpacing: '0.04em'}}>
              {y.egitim_yili} EĞİTİM ÖĞRETİM YILI · {v.proje.sinif} {v.marka.ders ?? 'FEN BİLİMLERİ'}
            </div>
            <div style={{fontFamily: BASLIK, fontWeight: 800, fontSize: 31, lineHeight: 1.05, color: R.sari, letterSpacing: '0.01em'}}>
              {y.sinav} PROVASI{senaryoGoster(v) ? ` · ${b.baslik.toLocaleUpperCase('tr-TR')}` : ''}
            </div>
          </div>
          <div style={{marginLeft: 'auto', textAlign: 'right', fontSize: 16, fontWeight: 700, lineHeight: 1.35}}>
            {sorular.length} soru · {y.sure_dk} dakika
            <br />
            <span style={{color: R.sari}}>Toplam {toplam} puan</span>
          </div>
        </div>
        <div style={{display: 'flex', gap: 22, padding: '12px 16px 10px', alignItems: 'flex-end'}}>
          {alan('Adı Soyadı', '1 1 auto')}
          {alan('Sınıfı', 150)}
          {alan('No', 110)}
          <div
            style={{
              flex: '0 0 auto',
              border: `2px solid ${R.mercan}`,
              borderRadius: 8,
              width: 104,
              height: 44,
              position: 'relative',
            }}
          >
            <span
              style={{position: 'absolute', left: 8, top: 2, fontSize: 12, fontWeight: 800, letterSpacing: '0.1em', color: R.mercan}}
            >
              PUAN
            </span>
          </div>
        </div>
      </div>
      <table style={{borderCollapse: 'collapse', width: '100%', tableLayout: 'fixed', flex: '0 0 auto'}}>
        <tbody>
          <tr>
            <td style={{...hucre, width: 112, fontWeight: 700, background: R.zemin, color: R.koyu}}>Soru</td>
            {sorular.map((s) => (
              <td key={s.no} style={{...hucre, fontWeight: 700, background: R.zemin}}>
                {s.sira}
              </td>
            ))}
            <td style={{...hucre, width: 92, fontWeight: 700, background: R.zemin, color: R.koyu}}>Toplam</td>
          </tr>
          <tr>
            <td style={{...hucre, fontWeight: 700, color: R.koyu}}>Puanı</td>
            {sorular.map((s) => (
              <td key={s.no} style={hucre}>
                {s.puan}
              </td>
            ))}
            <td style={{...hucre, fontWeight: 700}}>{toplam}</td>
          </tr>
          <tr>
            <td style={{...hucre, fontWeight: 700, color: R.koyu}}>Aldığı</td>
            {sorular.map((s) => (
              <td key={s.no} style={{...hucre, height: 30}} />
            ))}
            <td style={hucre} />
          </tr>
        </tbody>
      </table>
      <div style={{display: 'flex', gap: 18, fontSize: 15.5, lineHeight: 1.35, color: '#3A464C', flex: '0 0 auto'}}>
        <div style={{flex: '1 1 0'}}>
          {y.yonerge.map((t, i) => (
            <div key={i} style={{display: 'flex', gap: 6}}>
              <span style={{color: R.mercan, fontWeight: 800}}>•</span>
              <span>
                <Mat s={t} />
              </span>
            </div>
          ))}
        </div>
        <div style={{flex: '0 0 300px', borderLeft: `2px solid ${R.cizgi}`, paddingLeft: 14}}>
          <div style={{fontWeight: 700, color: R.koyu}}>Bu kâğıdın kapsamı</div>
          {konular.map(([ad, n]) => (
            <div key={ad}>
              {ad}: <b>{n} soru</b>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};

// ------------------------------------------------------------------ çözüm (puanlama) kartı
export const YaziliCozumKarti: React.FC<{v: Veri; s: Soru; gen?: number; golge?: boolean}> = ({v, s, gen = Y_GEN, golge}) => {
  const R = renkler(v);
  const {ref, tasma} = useOlcum(`çözüm ${s.no}`);
  const k = v.proje.yazili?.kazanimlar.find((x) => x.kod === s.kazanim);
  const maddeler = s.maddeler ?? [];
  return (
    <div style={{width: gen, flex: '0 0 auto'}}>
      <div
        ref={ref}
        style={{
          background: '#ffffff',
          border: `1.5px solid ${R.cizgi}`,
          borderRadius: 14,
          boxShadow: golge ? '0 3px 10px rgba(14,59,67,0.08)' : 'none',
          padding: '13px 22px 14px',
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
              fontSize: 23,
              borderRadius: 7,
              padding: '1px 10px',
              lineHeight: '28px',
            }}
          >
            {s.sira}
          </span>
          <span style={{fontSize: 13.5, fontWeight: 700, letterSpacing: '0.06em', color: R.koyu}}>
            {s.kazanim}
            {k?.kisa ? <span style={{color: R.gri, fontWeight: 600, letterSpacing: 0}}> · {k.kisa}</span> : null}
          </span>
          <span
            style={{
              marginLeft: 'auto',
              background: R.yesil_zemin,
              color: R.yesil,
              fontWeight: 700,
              fontSize: 17,
              borderRadius: 8,
              padding: '2px 12px',
              whiteSpace: 'nowrap',
            }}
          >
            {s.puan} puan
          </span>
        </div>
        <div style={{fontSize: 19.5, lineHeight: 1.4, display: 'flex', flexWrap: 'wrap', gap: '2px 22px'}}>
          <b style={{color: R.yesil}}>Cevap:</b>
          {maddeler.length ? (
            maddeler.map((m) => (
              <span key={m.harf}>
                <b>{m.harf})</b> <Mat s={m.cevap ?? ''} />
              </span>
            ))
          ) : (
            <span>
              <Mat s={s.cevap ?? ''} />
            </span>
          )}
        </div>
        <div style={{fontSize: 13, fontWeight: 700, letterSpacing: '0.08em', color: R.gri}}>PUANLAMA</div>
        <ol style={{margin: 0, padding: 0, listStyle: 'none', fontSize: 19, lineHeight: 1.38}}>
          {(s.adimlar ?? []).map((a, i) => (
            <li key={i} style={{display: 'flex', gap: 8, marginBottom: 3, alignItems: 'flex-start'}}>
              <b style={{color: R.sari_koyu, minWidth: 18, flex: '0 0 auto'}}>{i + 1}.</b>
              <span style={{flex: '1 1 auto'}}>
                <Mat s={a.metin} />
              </span>
              <span
                style={{
                  flex: '0 0 auto',
                  fontSize: 15,
                  fontWeight: 700,
                  color: R.yesil,
                  border: `1.5px solid ${R.yesil}`,
                  borderRadius: 7,
                  padding: '0 7px',
                  marginTop: 2,
                  whiteSpace: 'nowrap',
                }}
              >
                +{a.puan}
              </span>
            </li>
          ))}
        </ol>
        {s.notlar?.length ? (
          <div style={{borderTop: `1px dashed ${R.cizgi}`, paddingTop: 7, fontSize: 17, lineHeight: 1.38}}>
            <div style={{fontWeight: 700, color: R.mercan, marginBottom: 3}}>
              {v.marka.not_basligi}
              <span style={{color: R.metin, fontWeight: 600}}> — {v.marka.not_alt_yazili ?? 'Puan kaybettiren hatalar:'}</span>
            </div>
            {s.notlar.map((n, i) => (
              <div key={i} style={{display: 'flex', gap: 8, color: '#3A464C'}}>
                <b style={{color: R.mercan, flex: '0 0 auto'}}>✗</b>
                <span>
                  <Mat s={n} />
                </span>
              </div>
            ))}
          </div>
        ) : null}
      </div>
    </div>
  );
};

// ------------------------------------------------------------------ sayfa içerikleri
/** Yazılı soru/çözüm sayfasının içeriği (mantıksal 1000 × 1318, verilen kutuya ölçeklenir). */
export const YaziliSutun: React.FC<{
  v: Veri;
  bolum: number;
  sorular: number[];
  tip: 'soru' | 'cozum';
  gen: number;
  yuk: number;
  ust?: boolean;
  tam?: boolean;
  golge?: boolean;
}> = ({v, bolum, sorular, tip, gen, yuk, ust, tam, golge}) => {
  const olcek = Math.min(gen / Y_GEN, yuk / Y_YUK);
  const sol = (gen - Y_GEN * olcek) / 2;
  const b = bolumBul(v, bolum);
  return (
    <div style={{width: gen, height: yuk, position: 'relative'}}>
      <div
        style={{
          position: 'absolute',
          left: sol,
          top: 0,
          width: Y_GEN,
          height: Y_YUK,
          transform: `scale(${olcek})`,
          transformOrigin: 'top left',
        }}
      >
        {tip === 'soru' ? (
          <SoruYerlesimi v={v} b={b} sorular={sorular} ust={!!ust} tam={!!tam} />
        ) : (
          <CozumSutunu v={v} sorular={sorular} golge={golge} />
        )}
      </div>
    </div>
  );
};

const SoruYerlesimi: React.FC<{v: Veri; b: Bolum; sorular: number[]; ust: boolean; tam: boolean}> = ({v, b, sorular, ust, tam}) => {
  const R = renkler(v);
  const ustYuk = ust ? UST_BILGI_YUK : 0;
  const kalan = Y_YUK - ustYuk;
  const tek = ust || tam || sorular.length === 1; // tek soru sayfanın kalanını kullanır
  const adet = tek ? 1 : 2;
  const hYuk = kalan / (tek ? 1 : 2);
  return (
    <>
      {ust ? <KagitUstBilgi v={v} b={b} /> : null}
      {sorular.slice(0, adet).map((no, i) => {
        const s = v.sorular[String(no)];
        return s ? (
          <div key={no} style={{position: 'absolute', left: 0, top: ustYuk + i * hYuk}}>
            <YaziliSoruHucresi v={v} s={s} yuk={hYuk} />
          </div>
        ) : null;
      })}
      {adet > 1 ? (
        <div style={{position: 'absolute', top: ustYuk + hYuk - 1, left: 20, right: 20, height: 1.5, background: R.cizgi}} />
      ) : null}
    </>
  );
};

const CozumSutunu: React.FC<{v: Veri; sorular: number[]; golge?: boolean}> = ({v, sorular, golge}) => {
  const R = renkler(v);
  const {ref, tasma} = useOlcum(`çözüm sayfası ${sorular[0]}–${sorular[sorular.length - 1]}`);
  return (
    <div
      ref={ref}
      style={{
        width: Y_GEN,
        height: Y_YUK,
        display: 'flex',
        flexDirection: 'column',
        gap: 14,
        padding: '12px 0',
        overflow: 'hidden',
        outline: tasma ? `3px dashed ${R.mercan}` : 'none',
        outlineOffset: -4,
      }}
    >
      {sorular.map((no) => {
        const s = v.sorular[String(no)];
        return s ? <YaziliCozumKarti key={no} v={v} s={s} golge={golge} /> : null;
      })}
    </div>
  );
};

/** Karusel çözüm slaytı: kartlar doğal yükseklikte dizilir, kutuya sığacak en büyük ölçek seçilir. */
export const YaziliSigdirilmisCozum: React.FC<{v: Veri; sorular: number[]; gen: number; yuk: number}> = ({
  v,
  sorular,
  gen,
  yuk,
}) => {
  const ref = useRef<HTMLDivElement>(null);
  const [olcek, setOlcek] = useState<number | null>(null);
  const [h] = useState(() => delayRender('Yazılı çözüm slaytı sığdırma'));
  useLayoutEffect(() => {
    document.fonts.ready.then(() => {
      requestAnimationFrame(() => {
        const y = Math.max(ref.current ? ref.current.scrollHeight : Y_YUK, 1);
        setOlcek(Math.min(gen / Y_GEN, yuk / y));
      });
    });
  }, [gen, yuk]);
  useEffect(() => {
    if (olcek !== null) continueRender(h);
  }, [olcek, h]);
  const k = olcek ?? gen / Y_GEN;
  return (
    <div style={{width: gen, height: yuk, position: 'relative'}}>
      <div
        ref={ref}
        style={{
          position: 'absolute',
          left: (gen - Y_GEN * k) / 2,
          top: 0,
          width: Y_GEN,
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
          return s ? <YaziliCozumKarti key={no} v={v} s={s} golge /> : null;
        })}
      </div>
    </div>
  );
};

// ------------------------------------------------------------------ senaryo tablosu
/** MEB konu-soru dağılım tablosu: kazanım × senaryo. sayfalar=true ise kâğıt/çözüm sayfa numaraları da yazılır. */
export const SenaryoTablosu: React.FC<{v: Veri; gen: number; sayfalar?: boolean; boyut?: number}> = ({
  v,
  gen,
  sayfalar,
  boyut = 15,
}) => {
  const R = renkler(v);
  const y = v.proje.yazili!;
  const kolon = Array.from({length: senaryoSayisi(v)}, (_, i) => i);
  const bolBul = (i: number) => v.proje.bolumler.find((b) => b.no === i + 1);
  const konular: string[] = [];
  y.kazanimlar.forEach((k) => {
    if (!konular.includes(k.konu)) konular.push(k.konu);
  });
  const toplam = kolon.map((i) => senaryoSoruSayisi(v, i));
  const hucre: React.CSSProperties = {
    border: `1.2px solid ${R.cizgi}`,
    padding: `${boyut * 0.28}px ${boyut * 0.4}px`,
    fontSize: boyut,
    lineHeight: 1.25,
    textAlign: 'center',
  };
  const kolGen = Math.round(boyut * 4.1);
  return (
    <table style={{borderCollapse: 'collapse', width: gen, tableLayout: 'fixed', background: '#fff'}}>
      <colgroup>
        <col />
        {kolon.map((i) => (
          <col key={i} style={{width: kolGen}} />
        ))}
      </colgroup>
      <thead>
        <tr>
          <th style={{...hucre, textAlign: 'left', background: R.koyu, color: '#fff', fontWeight: 700}}>Kazanım</th>
          {kolon.map((i) => (
            <th key={i} style={{...hucre, background: R.koyu, color: R.sari, fontFamily: BASLIK, fontWeight: 800, fontSize: boyut * 1.15}}>
              S{i + 1}
            </th>
          ))}
        </tr>
      </thead>
      <tbody>
        {konular.map((konu) => (
          <React.Fragment key={konu}>
            <tr>
              <td
                colSpan={kolon.length + 1}
                style={{...hucre, textAlign: 'left', background: R.zemin, fontWeight: 800, color: R.koyu, letterSpacing: '0.03em'}}
              >
                {konu}
              </td>
            </tr>
            {y.kazanimlar
              .filter((k) => k.konu === konu)
              .map((k) => (
                <tr key={k.kod}>
                  <td style={{...hucre, textAlign: 'left'}}>
                    <b style={{color: R.koyu}}>{k.kod.replace(/^M\./, '')}</b> <span>{k.kisa ?? k.ad}</span>
                  </td>
                  {kolon.map((i) => {
                    const n = k.senaryo[i] ?? 0;
                    return (
                      <td
                        key={i}
                        style={{
                          ...hucre,
                          fontWeight: 800,
                          color: n ? R.koyu : R.cizgi,
                          background: n ? (n > 1 ? '#FFE7A3' : R.bilgi_zemin) : '#fff',
                        }}
                      >
                        {n || '–'}
                      </td>
                    );
                  })}
                </tr>
              ))}
          </React.Fragment>
        ))}
        <tr>
          <td style={{...hucre, textAlign: 'left', fontWeight: 800, background: R.koyu, color: '#fff'}}>Toplam soru</td>
          {toplam.map((t, i) => (
            <td key={i} style={{...hucre, fontWeight: 800, background: R.koyu, color: R.sari, fontFamily: BASLIK, fontSize: boyut * 1.25}}>
              {t}
            </td>
          ))}
        </tr>
        {sayfalar ? (
          <>
            <tr>
              <td style={{...hucre, textAlign: 'left', fontWeight: 700}}>Prova kâğıdı (sayfa)</td>
              {kolon.map((i) => (
                <td key={i} style={{...hucre, fontWeight: 800, color: R.mercan}}>
                  {bolBul(i)?.sayfa ?? '–'}
                </td>
              ))}
            </tr>
            <tr>
              <td style={{...hucre, textAlign: 'left', fontWeight: 700}}>Çözüm ve puanlama (sayfa)</td>
              {kolon.map((i) => (
                <td key={i} style={{...hucre, fontWeight: 800, color: R.yesil}}>
                  {bolBul(i)?.cozum_sayfa ?? '–'}
                </td>
              ))}
            </tr>
          </>
        ) : null}
      </tbody>
    </table>
  );
};
