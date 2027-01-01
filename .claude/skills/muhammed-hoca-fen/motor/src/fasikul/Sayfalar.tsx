import React from 'react';
import {BASLIK} from '../fontlar';
import type {Sayfa, Veri} from '../tipler';
import {DortluIzgara} from '../bilesenler/DortluIzgara';
import {TekSutun} from '../bilesenler/TekSutun';
import {cozumMetni, Filigran, Kabuk, Marka, renkler, soruMetni} from '../bilesenler/Ortak';
import {yaziliMi} from '../bilesenler/Yazili';
import {YaziliSayfa} from './YaziliSayfalar';

// A4 (CSS px, 96 dpi): PDF sayfası tam A4 çıkar.
export const A4_GEN = 794;
export const A4_YUK = 1123;
const KENAR = 30;
const UST = 38;
const BANT = 64;
const ALT = 34;

export const SayfaCercevesi: React.FC<{
  v: Veri;
  baslik: string;
  alt: string;
  sayfaNo: number;
  children: React.ReactNode;
}> = ({v, baslik, alt, sayfaNo, children}) => {
  const R = renkler(v);
  const p = v.proje;
  return (
    <Kabuk gen={A4_GEN} yuk={A4_YUK} zemin="#ffffff">
      <div
        style={{
          height: UST,
          display: 'flex',
          alignItems: 'center',
          padding: `0 ${KENAR + 6}px`,
          background: R.zemin,
        }}
      >
        <Marka v={v} boyut={17} />
        <span style={{marginLeft: 'auto', fontFamily: BASLIK, fontWeight: 700, fontSize: 15, color: R.koyu}}>
          {p.sinif} · {p.sinav}
        </span>
      </div>
      <div
        style={{
          height: BANT,
          background: R.koyu,
          padding: `0 ${KENAR + 6}px`,
          display: 'flex',
          flexDirection: 'column',
          justifyContent: 'center',
        }}
      >
        <div
          style={{
            fontFamily: BASLIK,
            fontWeight: 800,
            fontSize: 30,
            color: R.sari,
            textTransform: 'uppercase',
            lineHeight: 1,
            letterSpacing: '0.01em',
          }}
        >
          {baslik}
        </div>
        <div style={{fontSize: 11.5, fontWeight: 600, color: '#ffffff', opacity: 0.92, marginTop: 4}}>{alt}</div>
      </div>
      <div style={{height: 3, background: R.sari}} />
      <div style={{position: 'absolute', left: KENAR, right: KENAR, top: UST + BANT + 3 + 10, bottom: ALT + 6}}>
        {yaziliMi(v) ? null : <Filigran v={v} boyut={64} />}
        {children}
        {yaziliMi(v) ? <Filigran v={v} boyut={64} ust /> : null}
      </div>
      <div
        style={{
          position: 'absolute',
          left: KENAR,
          right: KENAR,
          bottom: 0,
          height: ALT,
          borderTop: `1px solid ${R.cizgi}`,
          display: 'flex',
          alignItems: 'center',
          fontSize: 10.5,
          color: R.gri,
        }}
      >
        <span style={{flex: 1}}>{v.marka.hesap}</span>
        <span
          style={{
            flex: 1,
            textAlign: 'center',
            fontFamily: BASLIK,
            fontWeight: 700,
            fontSize: 12,
            letterSpacing: '0.14em',
            color: R.koyu,
          }}
        >
          {v.marka.imza}
        </span>
        <span style={{flex: 1, textAlign: 'right', fontFamily: BASLIK, fontWeight: 800, fontSize: 16, color: R.mercan}}>
          {sayfaNo}
        </span>
      </div>
    </Kabuk>
  );
};

export const ICERIK_GEN = A4_GEN - 2 * KENAR;
export const ICERIK_YUK = A4_YUK - (UST + BANT + 3 + 10) - (ALT + 6);

const bolumBul = (v: Veri, no: number) => v.proje.bolumler.find((b) => b.no === no)!;
// fen (LGS fen kitapçığı, iki sütun) ve meb (tek sütun) düzenleri aynı sayfa iskeletini kullanır;
// soru sayfasındaki dizilimi TekSutun seçer.
export const mebDuzeni = (v: Veri) => ['meb', 'fen'].includes(v.proje.duzen ?? 'fen');

// ------------------------------------------------------------------ kapak
export const FasikulKapak: React.FC<{v: Veri}> = ({v}) => {
  const R = renkler(v);
  const p = v.proje;
  const uz = p.konu.length;
  const bBoyut = uz <= 14 ? 90 : uz <= 22 ? 74 : uz <= 32 ? 60 : 50;
  const turler: [number, string][] = [
    [p.dagilim.anahtar, 'Anahtar soru'],
    [p.dagilim.ikiz, 'Çıkmış soru ikizi'],
    [p.dagilim.ozgun, 'Özgün soru'],
    [p.dagilim.aday, `${p.aday_yili} aday sorusu`],
  ].filter(([n]) => (n as number) > 0) as [number, string][];
  return (
    <Kabuk gen={A4_GEN} yuk={A4_YUK} zemin={R.zemin}>
      <div style={{height: 54, display: 'flex', alignItems: 'center', padding: '0 40px'}}>
        <Marka v={v} boyut={21} />
        <span
          style={{
            marginLeft: 'auto',
            background: R.koyu,
            color: R.sari,
            fontFamily: BASLIK,
            fontWeight: 800,
            fontSize: 15,
            letterSpacing: '0.08em',
            padding: '4px 12px',
            borderRadius: 6,
          }}
        >
          KONU FASİKÜLÜ
        </span>
      </div>
      <div style={{background: R.koyu, height: 430, padding: '40px 40px 0', position: 'relative', overflow: 'hidden'}}>
        <svg
          viewBox="0 0 60 100"
          style={{position: 'absolute', right: -30, bottom: -60, width: 360, height: 420, opacity: 0.1}}
        >
          <path
            d="M2 63 L15 56 L33 97 L59 1.5 L100 1.5"
            fill="none"
            stroke={R.sari}
            strokeWidth={5}
            strokeLinejoin="round"
          />
        </svg>
        <div style={{fontFamily: BASLIK, fontWeight: 800, fontSize: 40, lineHeight: 1, color: '#fff'}}>
          {p.sinif} <span style={{color: R.sari, margin: '0 10px'}}>│</span>
          <span style={{color: R.sari}}>{p.sinav}</span>
        </div>
        <div
          style={{
            marginTop: 46,
            fontFamily: BASLIK,
            fontWeight: 800,
            fontSize: 20,
            letterSpacing: '0.2em',
            color: R.sari,
          }}
        >
          {v.marka.slogan}
        </div>
        <div
          style={{
            marginTop: 10,
            fontFamily: BASLIK,
            fontWeight: 800,
            fontSize: bBoyut,
            lineHeight: 0.95,
            color: '#fff',
            textTransform: 'uppercase',
            maxWidth: 640,
          }}
        >
          {p.konu}
        </div>
      </div>
      <div style={{display: 'flex', padding: '34px 40px 0', gap: 40}}>
        <div style={{flex: '1 1 0'}}>
          <div style={{fontFamily: BASLIK, fontWeight: 800, fontSize: 96, lineHeight: 0.9, color: R.koyu}}>
            {p.soru_sayisi} SORU
          </div>
          <div style={{fontSize: 17, fontWeight: 700, color: R.mercan, margin: '8px 0 16px'}}>
            {p.bolumler.length} bölüm · Cevap anahtarı
          </div>
          {turler.map(([n, ad]) => (
            <div key={ad} style={{display: 'flex', alignItems: 'baseline', gap: 14, marginBottom: 4}}>
              <span
                style={{fontFamily: BASLIK, fontWeight: 800, fontSize: 36, color: R.mercan, width: 46, lineHeight: 1.05}}
              >
                {n}
              </span>
              <span style={{fontSize: 18, fontWeight: 700, color: R.koyu}}>{ad}</span>
            </div>
          ))}
          <div style={{marginTop: 14, fontSize: 15, fontWeight: 600, color: R.koyu}}>
            Adım adım çözümler · {v.marka.not_basligi}
          </div>
        </div>
        <div style={{flex: '1 1 0'}}>
          <div
            style={{
              fontFamily: BASLIK,
              fontWeight: 800,
              fontSize: 18,
              letterSpacing: '0.16em',
              color: R.gri,
              marginBottom: 10,
            }}
          >
            BÖLÜMLER
          </div>
          {p.bolumler.map((b) => (
            <div key={b.no} style={{display: 'flex', alignItems: 'center', gap: 12, marginBottom: 11}}>
              <span
                style={{
                  width: 30,
                  height: 30,
                  borderRadius: 8,
                  background: R.koyu,
                  color: R.sari,
                  fontFamily: BASLIK,
                  fontWeight: 800,
                  fontSize: 19,
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  flex: '0 0 auto',
                }}
              >
                {b.no}
              </span>
              <span style={{fontSize: 16, fontWeight: 600, lineHeight: 1.2}}>{b.baslik}</span>
            </div>
          ))}
        </div>
      </div>
      <div
        style={{
          position: 'absolute',
          left: 0,
          right: 0,
          bottom: 0,
          height: 120,
          background: R.koyu,
          display: 'flex',
          alignItems: 'center',
          padding: '0 40px',
        }}
      >
        <span style={{fontFamily: BASLIK, fontWeight: 800, fontSize: 46, color: R.sari, letterSpacing: '0.02em'}}>
          {v.marka.imza}
        </span>
        <span style={{marginLeft: 'auto', color: '#fff', fontSize: 17, fontWeight: 600}}>{v.marka.hesap}</span>
      </div>
    </Kabuk>
  );
};

// ------------------------------------------------------------------ içindekiler
export const Icindekiler: React.FC<{v: Veri; sayfaNo: number}> = ({v, sayfaNo}) => {
  const R = renkler(v);
  const p = v.proje;
  const cozumSayfasi = (b: number) =>
    v.fasikul.sayfalar.findIndex((s) => s.tip === 'cozum' && s.bolum === b) + 1;
  const turAciklama: [string, string, string][] = [
    ['anahtar', v.marka.tur_etiketleri.anahtar.metin, 'Konunun temel düşünme kalıbı. Bölüme bununla başla.'],
    [
      'ikiz',
      v.marka.tur_etiketleri.ikiz.metin + ' · YIL',
      'MEB’in o yıl sorduğu sorunun düşünme yolu; yeni bağlam, yeni sayılar.',
    ],
    ['ozgun', v.marka.tur_etiketleri.ozgun.metin, 'Aynı kazanımı farklı bir durumda kullandırır.'],
    [
      'aday',
      v.marka.tur_etiketleri.aday.metin.replace('{yil}', String(p.aday_yili)),
      'MEB’in sıradaki adımda sorabileceği tarzda yeni nesil soru.',
    ],
  ];
  return (
    <SayfaCercevesi v={v} baslik="İçindekiler" alt={`${p.konu} · ${p.soru_sayisi} soru`} sayfaNo={sayfaNo}>
      <div style={{padding: '14px 10px', fontSize: 14}}>
        <div style={{display: 'flex', fontSize: 11, fontWeight: 700, color: R.gri, letterSpacing: '0.1em', padding: '0 4px 6px'}}>
          <span style={{flex: 1}}>BÖLÜM</span>
          <span style={{width: 120, textAlign: 'center'}}>SORULAR</span>
          <span style={{width: 80, textAlign: 'center'}}>SORU S.</span>
          <span style={{width: 80, textAlign: 'center'}}>ÇÖZÜM S.</span>
        </div>
        {p.bolumler.map((b) => (
          <div
            key={b.no}
            style={{
              display: 'flex',
              alignItems: 'center',
              padding: '9px 4px',
              borderTop: `1px solid ${R.cizgi}`,
            }}
          >
            <span style={{flex: 1, display: 'flex', alignItems: 'center', gap: 12}}>
              <span
                style={{
                  width: 28,
                  height: 28,
                  borderRadius: 7,
                  background: R.koyu,
                  color: R.sari,
                  fontFamily: BASLIK,
                  fontWeight: 800,
                  fontSize: 18,
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                }}
              >
                {b.no}
              </span>
              <span style={{fontWeight: 700, fontSize: 16}}>{b.baslik}</span>
            </span>
            <span style={{width: 120, textAlign: 'center'}}>
              {b.ilk}–{b.son}
            </span>
            <span style={{width: 80, textAlign: 'center', fontWeight: 700, color: R.mercan}}>{b.sayfa}</span>
            <span style={{width: 80, textAlign: 'center', fontWeight: 700, color: R.yesil}}>{cozumSayfasi(b.no)}</span>
          </div>
        ))}
        <div style={{borderTop: `1px solid ${R.cizgi}`}} />
        <div
          style={{fontFamily: BASLIK, fontWeight: 800, fontSize: 22, color: R.koyu, margin: '30px 0 10px', letterSpacing: '0.04em'}}
        >
          SORU TÜRLERİ
        </div>
        {turAciklama.map(([t, ad, ac]) => (
          <div key={t} style={{display: 'flex', gap: 16, marginBottom: 9, alignItems: 'baseline'}}>
            <span
              style={{
                width: 220,
                flex: '0 0 auto',
                fontWeight: 700,
                fontSize: 12.5,
                letterSpacing: '0.07em',
                color: v.marka.tur_etiketleri[t].renk,
              }}
            >
              {ad}
            </span>
            <span style={{fontSize: 14}}>{ac}</span>
          </div>
        ))}
        <div
          style={{fontFamily: BASLIK, fontWeight: 800, fontSize: 22, color: R.koyu, margin: '26px 0 10px', letterSpacing: '0.04em'}}
        >
          NASIL ÇALIŞMALI?
        </div>
        {[
          ['Yıldızlar', 'Zorluk derecesi: ★★★ orta, ★★★★ zor, ★★★★★ çok zor.'],
          ['hedef ≈ sn', 'Bu soruya sınavda ayırman gereken süre. Süre tut, aşarsan not al.'],
          [
            v.marka.not_basligi,
            'Çözüm sayfasında her yanlış şıkkın hangi hatadan geldiği yazar. Yanlış yaptığında hatanı oradan bul.',
          ],
          mebDuzeni(v)
            ? ['Çözümler', 'Her bölümün çözümleri, bölümün sorularından sonra soru sırasıyla gelir.']
            : ['Aynı yer', 'Her çözüm, sorunun sayfadaki yerinde durur: sol üstteki sorunun çözümü sol üsttedir.'],
        ].map(([a, b]) => (
          <div key={a} style={{display: 'flex', gap: 16, marginBottom: 8, alignItems: 'baseline'}}>
            <span style={{width: 220, flex: '0 0 auto', fontWeight: 700, color: R.koyu}}>{a}</span>
            <span>{b}</span>
          </div>
        ))}
      </div>
    </SayfaCercevesi>
  );
};

// ------------------------------------------------------------------ soru / çözüm sayfaları
export const SoruSayfasi: React.FC<{v: Veri; sayfa: Extract<Sayfa, {tip: 'soru'}>}> = ({v, sayfa}) => {
  const b = bolumBul(v, sayfa.bolum);
  return (
    <SayfaCercevesi
      v={v}
      baslik={b.baslik}
      alt={`Bölüm ${b.no} · ${soruMetni(sayfa.sorular)}`}
      sayfaNo={sayfa.sayfa_no}
    >
      {mebDuzeni(v) ? (
        <TekSutun v={v} sorular={sayfa.sorular} tip="soru" gen={ICERIK_GEN} yuk={ICERIK_YUK} />
      ) : (
        <DortluIzgara v={v} sorular={sayfa.sorular} tip="soru" gen={ICERIK_GEN} yuk={ICERIK_YUK} />
      )}
    </SayfaCercevesi>
  );
};

export const CozumSayfasi: React.FC<{v: Veri; sayfa: Extract<Sayfa, {tip: 'cozum'}>}> = ({v, sayfa}) => {
  const b = bolumBul(v, sayfa.bolum);
  return (
    <SayfaCercevesi
      v={v}
      baslik="Adım adım çözümler"
      alt={`Bölüm ${b.no} · ${b.baslik} · ${cozumMetni(sayfa.sorular)}`}
      sayfaNo={sayfa.sayfa_no}
    >
      {mebDuzeni(v) ? (
        <TekSutun v={v} sorular={sayfa.sorular} tip="cozum" gen={ICERIK_GEN} yuk={ICERIK_YUK} />
      ) : (
        <DortluIzgara v={v} sorular={sayfa.sorular} tip="cozum" gen={ICERIK_GEN} yuk={ICERIK_YUK} />
      )}
    </SayfaCercevesi>
  );
};

// ------------------------------------------------------------------ cevap anahtarı
export const CevapAnahtari: React.FC<{v: Veri; sayfa: Extract<Sayfa, {tip: 'cevap'}>}> = ({v, sayfa}) => {
  const R = renkler(v);
  return (
    <SayfaCercevesi v={v} baslik="Cevap anahtarı" alt={`${v.proje.konu} · ${v.proje.soru_sayisi} soru`} sayfaNo={sayfa.sayfa_no}>
      <div style={{padding: '10px 6px'}}>
        {sayfa.bolumler.map((bn) => {
          const b = bolumBul(v, bn);
          const nolar = Array.from({length: b.son - b.ilk + 1}, (_, i) => b.ilk + i);
          return (
            <div key={bn} style={{marginBottom: 18}}>
              <div style={{fontFamily: BASLIK, fontWeight: 800, fontSize: 19, color: R.koyu, marginBottom: 6}}>
                {b.no}. {b.baslik.toLocaleUpperCase('tr-TR')}
              </div>
              <div style={{display: 'grid', gridTemplateColumns: 'repeat(10, 1fr)', gap: 4}}>
                {nolar.map((n) => {
                  const s = v.sorular[String(n)];
                  return (
                    <div
                      key={n}
                      style={{
                        display: 'flex',
                        justifyContent: 'space-between',
                        padding: '3px 8px',
                        border: `1px solid ${R.cizgi}`,
                        borderRadius: 6,
                        fontSize: 13,
                        background: '#fff',
                      }}
                    >
                      <span style={{color: R.gri}}>{n}</span>
                      <b style={{color: R.yesil}}>{s?.dogru ?? '?'}</b>
                    </div>
                  );
                })}
              </div>
            </div>
          );
        })}
      </div>
    </SayfaCercevesi>
  );
};

export const FasikulSayfasi: React.FC<{v: Veri; i: number}> = ({v, i}) => {
  const s = v.fasikul.sayfalar[i];
  if (!s) return null;
  if (yaziliMi(v)) return <YaziliSayfa v={v} i={i} />;
  switch (s.tip) {
    case 'kapak':
      return <FasikulKapak v={v} />;
    case 'icindekiler':
      return <Icindekiler v={v} sayfaNo={i + 1} />;
    case 'soru':
      return <SoruSayfasi v={v} sayfa={s} />;
    case 'cozum':
      return <CozumSayfasi v={v} sayfa={s} />;
    case 'cevap':
      return <CevapAnahtari v={v} sayfa={s} />;
  }
  return null;
};
