import React from 'react';
import {BASLIK} from '../fontlar';
import type {Sayfa, Veri} from '../tipler';
import {Kabuk, Marka, renkler} from '../bilesenler/Ortak';
import {Mat} from '../bilesenler/Mat';
import {SenaryoTablosu, senaryoGoster, senaryoSayisi, senaryoSoruSayisi, tabloSoruToplami, YaziliSutun} from '../bilesenler/Yazili';
import {A4_GEN, A4_YUK, ICERIK_GEN, ICERIK_YUK, SayfaCercevesi} from './Sayfalar';

// Yazılı biçimi (proje.format === 'yazili') sayfaları: kapak, senaryo tablosu, prova kâğıtları,
// çözüm ve puanlama sayfaları, cevap anahtarı.

const bolumBul = (v: Veri, no: number) => v.proje.bolumler.find((b) => b.no === no)!;
const siraMetni = (v: Veri, sorular: number[]) => {
  const s = sorular.map((n) => v.sorular[String(n)]?.sira ?? n);
  return s.length > 1 ? `${s[0]}–${s[s.length - 1]}` : `${s[0]}`;
};
const konuListesi = (v: Veri) => {
  const y = v.proje.yazili!;
  const out: string[] = [];
  y.kazanimlar.forEach((k) => {
    if (!out.includes(k.konu)) out.push(k.konu);
  });
  return out;
};

// ------------------------------------------------------------------ kapak
export const YaziliKapak: React.FC<{v: Veri}> = ({v}) => {
  const R = renkler(v);
  const p = v.proje;
  const y = p.yazili!;
  const n = senaryoSayisi(v);
  const kolon = Array.from({length: n}, (_, i) => i);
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
          YAZILIYA HAZIRLIK
        </span>
      </div>
      <div style={{background: R.koyu, height: 430, padding: '40px 40px 0', position: 'relative', overflow: 'hidden'}}>
        <svg viewBox="0 0 60 100" style={{position: 'absolute', right: -30, bottom: -60, width: 360, height: 420, opacity: 0.1}}>
          <path d="M2 63 L15 56 L33 97 L59 1.5 L100 1.5" fill="none" stroke={R.sari} strokeWidth={5} strokeLinejoin="round" />
        </svg>
        <div style={{fontFamily: BASLIK, fontWeight: 800, fontSize: 40, lineHeight: 1, color: '#fff'}}>
          {p.sinif} <span style={{color: R.sari, margin: '0 10px'}}>│</span>
          <span style={{color: R.sari}}>{v.marka.ders ?? 'FEN BİLİMLERİ'}</span>
        </div>
        <div style={{marginTop: 46, fontFamily: BASLIK, fontWeight: 800, fontSize: 22, letterSpacing: '0.16em', color: R.sari}}>
          {y.egitim_yili} · {y.sinav}
        </div>
        <div
          style={{
            marginTop: 10,
            fontFamily: BASLIK,
            fontWeight: 800,
            fontSize: p.konu.length <= 16 ? 86 : 66,
            lineHeight: 0.95,
            color: '#fff',
            textTransform: 'uppercase',
            maxWidth: 660,
          }}
        >
          {p.konu}
        </div>
        <div style={{marginTop: 18, fontSize: 18, fontWeight: 600, color: '#fff', opacity: 0.92, maxWidth: 620}}>
          {senaryoGoster(v)
            ? `MEB konu-soru dağılım tablosundaki ${n} senaryoya birebir uygun, puanlı ve çözümlü prova kâğıtları`
            : `${y.sinav.toLocaleLowerCase('tr-TR').replace(/^./, (c) => c.toLocaleUpperCase('tr-TR'))} kazanımlarına uygun, puanlı ve çözümlü prova kâğıdı`}
        </div>
      </div>
      <div style={{display: 'flex', padding: '30px 40px 0', gap: 40}}>
        <div style={{flex: '1 1 0'}}>
          <div style={{fontFamily: BASLIK, fontWeight: 800, fontSize: 88, lineHeight: 0.9, color: R.koyu}}>
            {senaryoGoster(v) ? `${n} SENARYO` : `${p.soru_sayisi} SORU`}
          </div>
          <div style={{fontSize: 17, fontWeight: 700, color: R.mercan, margin: '8px 0 14px'}}>
            {senaryoGoster(v)
              ? `${tabloSoruToplami(v)} açık uçlu soru · her kâğıt ${y.sure_dk} dakika`
              : `Açık uçlu · ${y.toplam_puan} puan · ${y.sure_dk} dakika`}
          </div>
          {(senaryoGoster(v) ? kolon : []).map((i) => (
            <div key={i} style={{display: 'flex', alignItems: 'baseline', gap: 12, marginBottom: 3}}>
              <span style={{fontFamily: BASLIK, fontWeight: 800, fontSize: 25, color: R.mercan, width: 112}}>Senaryo {i + 1}</span>
              <span style={{fontSize: 17, fontWeight: 700, color: R.koyu}}>{senaryoSoruSayisi(v, i)} soru</span>
            </div>
          ))}
        </div>
        <div style={{flex: '1 1 0'}}>
          <div style={{fontFamily: BASLIK, fontWeight: 800, fontSize: 18, letterSpacing: '0.16em', color: R.gri, marginBottom: 10}}>
            KONULAR
          </div>
          {konuListesi(v).map((k, i) => (
            <div key={k} style={{display: 'flex', alignItems: 'center', gap: 12, marginBottom: 11}}>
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
                {i + 1}
              </span>
              <span style={{fontSize: 16, fontWeight: 600, lineHeight: 1.2}}>{k}</span>
            </div>
          ))}
          <div style={{fontFamily: BASLIK, fontWeight: 800, fontSize: 18, letterSpacing: '0.16em', color: R.gri, margin: '18px 0 8px'}}>
            HER SORUDA
          </div>
          {['Adım adım puanlama anahtarı', `${v.marka.not_basligi}: puan kaybettiren hatalar`, 'Cevap anahtarı'].map((t) => (
            <div key={t} style={{fontSize: 16, fontWeight: 600, marginBottom: 6, display: 'flex', gap: 8}}>
              <span style={{color: R.yesil, fontWeight: 800}}>✓</span>
              {t}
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
        <span style={{fontFamily: BASLIK, fontWeight: 800, fontSize: 46, color: R.sari, letterSpacing: '0.02em'}}>{v.marka.imza}</span>
        <span style={{marginLeft: 'auto', color: '#fff', fontSize: 17, fontWeight: 600}}>{v.marka.hesap}</span>
      </div>
    </Kabuk>
  );
};

// ------------------------------------------------------------------ senaryo tablosu sayfası
export const SenaryoAciklamasi: React.FC<{v: Veri; boyut?: number}> = ({v, boyut = 15.5}) => {
  const R = renkler(v);
  const n = senaryoSayisi(v);
  return (
    <div
      style={{
        background: R.bilgi_zemin,
        border: `1.5px solid ${R.bilgi_kenar}`,
        borderRadius: 10,
        padding: '10px 16px',
        fontSize: boyut,
        lineHeight: 1.45,
      }}
    >
      <b style={{color: R.koyu}}>Senaryo nedir?</b> MEB, yazılıda hangi kazanımdan kaç soru sorulacağını {n} farklı
      dağılımla (senaryo) yayımladı. Okulunun {v.marka.ders_kucuk ?? 'fen bilimleri'} öğretmenleri bunlardan <b>birini</b> seçer ve soruları buna
      göre hazırlar. <b style={{color: R.mercan}}>Öğretmenine okulunun hangi senaryoyu seçtiğini sor, o kâğıdı çöz.</b>{' '}
      Hepsini çözersen konuların tamamını tekrar etmiş olursun.
    </div>
  );
};

const SenaryoSayfasi: React.FC<{v: Veri; sayfaNo: number}> = ({v, sayfaNo}) => {
  const R = renkler(v);
  const y = v.proje.yazili!;
  return (
    <SayfaCercevesi v={v} baslik="Senaryon hangisi?" alt={`${y.sinav} · MEB konu-soru dağılım tablosu`} sayfaNo={sayfaNo}>
      <div style={{padding: '4px 4px', display: 'flex', flexDirection: 'column', gap: 10}}>
        <SenaryoAciklamasi v={v} boyut={12.5} />
        <SenaryoTablosu v={v} gen={ICERIK_GEN - 8} sayfalar boyut={11} />
        <div style={{fontSize: 10, color: R.gri, lineHeight: 1.35}}>
          Kaynak: <Mat s={y.kaynak} />. Rakamlar, kazanımdan sorulacak soru sayısıdır; “–” o senaryoda o kazanımdan soru
          olmadığını gösterir.
        </div>
        <div style={{fontFamily: BASLIK, fontWeight: 800, fontSize: 18, color: R.koyu, marginTop: 4, letterSpacing: '0.04em'}}>
          NASIL ÇALIŞMALI?
        </div>
        {[
          ['Süre tut', `Her kâğıt gerçek sınav gibi ${y.sure_dk} dakikadır. Kâğıdı yazdır, süre tutarak çöz.`],
          ['İşlem göster', 'Açık uçlu sorularda puan adım adım verilir; yalnız sonucu yazmak puan kaybettirir.'],
          ['Kendini puanla', 'Çözüm sayfasındaki puanlama anahtarıyla her adımı puanla, toplamını kâğıdın başına yaz.'],
          [v.marka.not_basligi, 'Puan kaybettiğin yerde en sık yapılan hatayı oku; aynı hatayı yazılıda yapma.'],
        ].map(([a, b]) => (
          <div key={a} style={{display: 'flex', gap: 12, fontSize: 12, lineHeight: 1.4}}>
            <span style={{width: 120, flex: '0 0 auto', fontWeight: 700, color: R.koyu}}>{a}</span>
            <span>{b}</span>
          </div>
        ))}
      </div>
    </SayfaCercevesi>
  );
};

// ------------------------------------------------------------------ soru ve çözüm sayfaları
const KagitSayfasi: React.FC<{v: Veri; sayfa: Extract<Sayfa, {tip: 'soru'}>}> = ({v, sayfa}) => {
  const b = bolumBul(v, sayfa.bolum);
  const y = v.proje.yazili!;
  const n = sayfa.sorular.length;
  const toplam = b.son - b.ilk + 1;
  return (
    <SayfaCercevesi
      v={v}
      baslik={senaryoGoster(v) ? `${b.baslik} · Prova kâğıdı` : 'Prova kâğıdı'}
      alt={`${siraMetni(v, sayfa.sorular)}. soru${n > 1 ? 'lar' : ''} · Kâğıtta ${toplam} soru · Süre ${y.sure_dk} dakika`}
      sayfaNo={sayfa.sayfa_no}
    >
      <YaziliSutun
        v={v}
        bolum={sayfa.bolum}
        sorular={sayfa.sorular}
        tip="soru"
        gen={ICERIK_GEN}
        yuk={ICERIK_YUK}
        ust={sayfa.ust}
        tam={sayfa.tam}
      />
    </SayfaCercevesi>
  );
};

const PuanlamaSayfasi: React.FC<{v: Veri; sayfa: Extract<Sayfa, {tip: 'cozum'}>}> = ({v, sayfa}) => {
  const b = bolumBul(v, sayfa.bolum);
  const n = sayfa.sorular.length;
  return (
    <SayfaCercevesi
      v={v}
      baslik="Çözüm ve puanlama"
      alt={`${senaryoGoster(v) ? b.baslik + ' · ' : ''}${siraMetni(v, sayfa.sorular)}. soru${n > 1 ? 'ların' : 'nun'} çözüm${n > 1 ? 'leri' : 'ü'}`}
      sayfaNo={sayfa.sayfa_no}
    >
      <YaziliSutun v={v} bolum={sayfa.bolum} sorular={sayfa.sorular} tip="cozum" gen={ICERIK_GEN} yuk={ICERIK_YUK} />
    </SayfaCercevesi>
  );
};

// ------------------------------------------------------------------ cevap anahtarı
const YaziliCevapAnahtari: React.FC<{v: Veri; sayfa: Extract<Sayfa, {tip: 'cevap'}>}> = ({v, sayfa}) => {
  const R = renkler(v);
  return (
    <SayfaCercevesi v={v} baslik="Cevap anahtarı" alt={`${v.proje.konu} · ${v.proje.soru_sayisi} soru`} sayfaNo={sayfa.sayfa_no}>
      <div style={{padding: '6px 4px', display: 'flex', flexDirection: 'column', gap: 12}}>
        {sayfa.bolumler.map((bn) => {
          const b = bolumBul(v, bn);
          const nolar = Array.from({length: b.son - b.ilk + 1}, (_, i) => b.ilk + i);
          return (
            <div key={bn}>
              {senaryoGoster(v) ? (
                <div style={{fontFamily: BASLIK, fontWeight: 800, fontSize: 17, color: R.koyu, marginBottom: 4}}>
                  {b.baslik.toLocaleUpperCase('tr-TR')}
                </div>
              ) : null}
              <div style={{display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '3px 10px'}}>
                {nolar.map((n) => {
                  const s = v.sorular[String(n)];
                  if (!s) return null;
                  const m = s.maddeler ?? [];
                  return (
                    <div
                      key={n}
                      style={{
                        display: 'flex',
                        gap: 8,
                        padding: '2px 8px',
                        border: `1px solid ${R.cizgi}`,
                        borderRadius: 6,
                        fontSize: 11.5,
                        lineHeight: 1.45,
                        background: '#fff',
                      }}
                    >
                      <b style={{color: R.mercan, flex: '0 0 auto', minWidth: 16}}>{s.sira}.</b>
                      <span>
                        {m.length ? (
                          m.map((x, i) => (
                            <span key={x.harf}>
                              {i ? ' · ' : ''}
                              <b>{x.harf})</b> <Mat s={x.cevap ?? ''} />
                            </span>
                          ))
                        ) : (
                          <Mat s={s.cevap ?? ''} />
                        )}
                      </span>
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

export const YaziliSayfa: React.FC<{v: Veri; i: number}> = ({v, i}) => {
  const s = v.fasikul.sayfalar[i];
  if (!s) return null;
  switch (s.tip) {
    case 'kapak':
      return <YaziliKapak v={v} />;
    case 'senaryo_tablosu':
      return <SenaryoSayfasi v={v} sayfaNo={s.sayfa_no} />;
    case 'soru':
      return <KagitSayfasi v={v} sayfa={s} />;
    case 'cozum':
      return <PuanlamaSayfasi v={v} sayfa={s} />;
    case 'cevap':
      return <YaziliCevapAnahtari v={v} sayfa={s} />;
  }
  return null;
};
