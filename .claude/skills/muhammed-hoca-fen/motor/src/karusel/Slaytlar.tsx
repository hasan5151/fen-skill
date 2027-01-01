import React from 'react';
import {BASLIK} from '../fontlar';
import type {Slayt, Veri} from '../tipler';
import {DortluIzgara} from '../bilesenler/DortluIzgara';
import {TekSutun} from '../bilesenler/TekSutun';
import {cozumMetni, Filigran, Kabuk, Marka, renkler, soruMetni} from '../bilesenler/Ortak';
import {A4_GEN, A4_YUK, FasikulKapak, mebDuzeni} from '../fasikul/Sayfalar';
import {
  SenaryoTablosu,
  senaryoGoster,
  senaryoSayisi,
  tabloSoruToplami,
  YaziliSigdirilmisCozum,
  YaziliSutun,
  yaziliMi,
} from '../bilesenler/Yazili';
import {SenaryoAciklamasi, YaziliKapak} from '../fasikul/YaziliSayfalar';

export const K_GEN = 1080;
export const K_YUK = 1350;

const ikiHane = (n: number) => String(n).padStart(2, '0');

const AltBant: React.FC<{v: Veri; no: number; toplam: number; ince?: boolean}> = ({v, no, toplam, ince}) => {
  const R = renkler(v);
  return (
    <div
      style={{
        position: 'absolute',
        left: 0,
        right: 0,
        bottom: 0,
        height: ince ? 80 : 92,
        background: R.koyu,
        display: 'flex',
        alignItems: 'center',
        padding: '0 40px',
      }}
    >
      {/* Bantta yalnız Instagram adresi durur; çağrı metni son slayttadır (kullanıcı isteği). */}
      <div style={{fontSize: 30, fontWeight: 700, color: '#fff'}}>{v.marka.hesap}</div>
      <div style={{marginLeft: 'auto', fontFamily: BASLIK, fontWeight: 800, fontSize: 36, color: R.sari}}>
        {ikiHane(no)} / {ikiHane(toplam)}
      </div>
    </div>
  );
};

const IcerikSlayti: React.FC<{
  v: Veri;
  baslik: string;
  alt: string;
  no: number;
  toplam: number;
  panel: boolean;
  children: (gen: number, yuk: number) => React.ReactNode;
}> = ({v, baslik, alt, no, toplam, panel, children}) => {
  const R = renkler(v);
  const p = v.proje;
  // MEB düzeninde sayfa uzun olduğu için başlık ve alt bant incelir, içerik alanı büyür.
  const ince = mebDuzeni(v);
  const UST = ince ? 64 : 84;
  const BANT = ince ? 90 : 116;
  const PX = ince ? 16 : 22;
  const PT = UST + BANT + 5 + (ince ? 12 : 17);
  const PB = 1350 - (ince ? 80 : 92) - (ince ? 12 : 16);
  const IC = ince ? 10 : 14;
  return (
    <Kabuk gen={K_GEN} yuk={K_YUK} zemin={R.zemin}>
      <div style={{height: UST, display: 'flex', alignItems: 'center', padding: '0 40px'}}>
        <Marka v={v} boyut={ince ? 30 : 34} />
        <span style={{marginLeft: 'auto', fontFamily: BASLIK, fontWeight: 700, fontSize: ince ? 26 : 30, color: R.koyu}}>
          {p.sinif} · {p.sinav}
        </span>
      </div>
      <div
        style={{
          height: BANT,
          background: R.koyu,
          padding: '0 40px',
          display: 'flex',
          flexDirection: 'column',
          justifyContent: 'center',
        }}
      >
        <div
          style={{
            fontFamily: BASLIK,
            fontWeight: 800,
            fontSize: (baslik.length > 34 ? 44 : baslik.length > 26 ? 50 : 58) * (ince ? 0.84 : 1),
            lineHeight: 1,
            color: R.sari,
            textTransform: 'uppercase',
            whiteSpace: 'nowrap',
            overflow: 'hidden',
          }}
        >
          {baslik}
        </div>
        <div style={{fontSize: ince ? 19 : 21, fontWeight: 600, color: '#fff', marginTop: ince ? 4 : 6}}>{alt}</div>
      </div>
      <div style={{height: 5, background: R.sari}} />
      <div
        style={{
          position: 'absolute',
          left: PX,
          right: PX,
          top: PT,
          height: PB - PT,
          background: panel ? '#fff' : 'transparent',
          borderRadius: 16,
          boxShadow: panel ? '0 4px 18px rgba(14,59,67,0.07)' : 'none',
          padding: IC,
        }}
      >
        {panel && !yaziliMi(v) ? <Filigran v={v} boyut={86} /> : null}
        {children(K_GEN - 2 * PX - 2 * IC, PB - PT - 2 * IC)}
        {panel && yaziliMi(v) ? <Filigran v={v} boyut={86} ust /> : null}
      </div>
      <AltBant v={v} no={no} toplam={toplam} ince={ince} />
    </Kabuk>
  );
};

// ------------------------------------------------------------------ 3D kitap (kapak)
const Kitap: React.FC<{v: Veri; gen: number}> = ({v, gen}) => {
  const olcek = gen / A4_GEN;
  const yuk = A4_YUK * olcek;
  const D = gen * 0.1;
  return (
    <div style={{perspective: 2200, width: gen + 80, height: yuk + 90, position: 'relative'}}>
      <div
        style={{
          position: 'absolute',
          left: 0,
          right: 0,
          bottom: 8,
          height: 60,
          background: 'radial-gradient(ellipse at center, rgba(14,42,48,0.35) 0%, rgba(14,42,48,0.12) 45%, rgba(14,42,48,0) 70%)',
        }}
      />
      <div
        style={{
          position: 'absolute',
          left: 30,
          top: 10,
          width: gen,
          height: yuk,
          transformStyle: 'preserve-3d',
          transform: 'rotateY(-24deg) rotateX(4deg)',
        }}
      >
        {/* sayfa kenarları (sağ yüz) */}
        <div
          style={{
            position: 'absolute',
            left: (gen - D) / 2,
            top: 3,
            width: D,
            height: yuk - 6,
            transform: `rotateY(90deg) translateZ(${gen / 2 - 2}px)`,
            background:
              'repeating-linear-gradient(90deg, #ffffff 0px, #ffffff 2px, #E4E8E2 2px, #E4E8E2 3px)',
            boxShadow: 'inset 0 0 12px rgba(0,0,0,0.12)',
          }}
        />
        {/* sırt (sol yüz) */}
        <div
          style={{
            position: 'absolute',
            left: (gen - D) / 2,
            top: 0,
            width: D,
            height: yuk,
            transform: `rotateY(-90deg) translateZ(${gen / 2}px)`,
            background: renkler(v).koyu_2,
          }}
        />
        {/* ön kapak */}
        <div
          style={{
            position: 'absolute',
            inset: 0,
            transform: `translateZ(${D / 2}px)`,
            overflow: 'hidden',
            borderRadius: '2px 6px 6px 2px',
            boxShadow: 'inset 6px 0 10px rgba(0,0,0,0.25)',
          }}
        >
          <div style={{width: A4_GEN, height: A4_YUK, transform: `scale(${olcek})`, transformOrigin: 'top left'}}>
            {yaziliMi(v) ? <YaziliKapak v={v} /> : <FasikulKapak v={v} />}
          </div>
          <div
            style={{
              position: 'absolute',
              inset: 0,
              background: 'linear-gradient(100deg, rgba(255,255,255,0) 40%, rgba(255,255,255,0.16) 60%, rgba(255,255,255,0) 75%)',
            }}
          />
        </div>
      </div>
    </div>
  );
};

// ------------------------------------------------------------------ yazılı kapağı
const YaziliKarKapak: React.FC<{v: Veri}> = ({v}) => {
  const R = renkler(v);
  const p = v.proje;
  const y = p.yazili!;
  const n = senaryoSayisi(v);
  return (
    <Kabuk gen={K_GEN} yuk={K_YUK} zemin={R.zemin}>
      <div style={{display: 'flex', flexDirection: 'column', height: '100%'}}>
        <div style={{height: 90, display: 'flex', alignItems: 'center', padding: '0 40px', flex: '0 0 auto'}}>
          <Marka v={v} boyut={36} />
          <span
            style={{
              marginLeft: 'auto',
              background: R.koyu,
              color: R.sari,
              fontFamily: BASLIK,
              fontWeight: 800,
              fontSize: 26,
              letterSpacing: '0.08em',
              padding: '6px 16px',
              borderRadius: 8,
            }}
          >
            YAZILIYA HAZIRLIK
          </span>
        </div>
        <div
          style={{
            height: 120,
            background: R.koyu,
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            fontFamily: BASLIK,
            fontWeight: 800,
            fontSize: 84,
            color: '#fff',
            flex: '0 0 auto',
          }}
        >
          {p.sinif}
          <span style={{color: R.sari, margin: '0 26px'}}>│</span>
          <span style={{color: R.sari}}>{v.marka.ders ?? 'FEN BİLİMLERİ'}</span>
        </div>
        <div style={{height: 6, background: R.sari, flex: '0 0 auto'}} />
        <div
          style={{
            textAlign: 'center',
            fontFamily: BASLIK,
            fontWeight: 800,
            fontSize: 44,
            letterSpacing: '0.16em',
            color: R.mercan,
            marginTop: 30,
          }}
        >
          {y.sinav}
        </div>
        <div
          style={{
            textAlign: 'center',
            fontFamily: BASLIK,
            fontWeight: 800,
            fontSize: p.konu.length <= 16 ? 150 : 112,
            lineHeight: 0.9,
            color: R.koyu,
            textTransform: 'uppercase',
            padding: '6px 40px 0',
          }}
        >
          {p.konu}
        </div>
        <div style={{flex: '1 1 auto', display: 'flex', alignItems: 'center', padding: '0 30px 0 56px'}}>
          <div style={{flex: '1 1 0'}}>
            <div style={{fontFamily: BASLIK, fontWeight: 800, fontSize: 118, lineHeight: 0.9, color: R.koyu}}>
              {senaryoGoster(v) ? `${n} SENARYO` : `${p.soru_sayisi} SORU`}
            </div>
            <div style={{fontSize: 31, fontWeight: 700, color: R.mercan, margin: '10px 0 22px'}}>
              {senaryoGoster(v)
                ? `${tabloSoruToplami(v)} açık uçlu soru · ${y.sure_dk} dk’lık kâğıtlar`
                : `Açık uçlu · ${y.toplam_puan} puan · ${y.sure_dk} dakika`}
            </div>
            {(senaryoGoster(v)
              ? [`MEB’in ${n} senaryosuna birebir uygun`, 'Adım adım puanlama anahtarı', `${v.marka.not_basligi} her soruda`]
              : ['Gerçek yazılı düzeninde kâğıt', 'Adım adım puanlama anahtarı', `${v.marka.not_basligi} her soruda`]
            ).map((t) => (
              <div key={t} style={{display: 'flex', alignItems: 'baseline', gap: 16, marginBottom: 6}}>
                <span style={{fontFamily: BASLIK, fontWeight: 800, fontSize: 40, color: R.yesil}}>✓</span>
                <span style={{fontSize: 31, fontWeight: 700, color: R.koyu}}>{t}</span>
              </div>
            ))}
          </div>
          <div style={{flex: '0 0 auto'}}>
            <Kitap v={v} gen={330} />
          </div>
        </div>
        <div
          style={{flex: '0 0 auto', height: 236, background: R.koyu, display: 'flex', alignItems: 'center', padding: '0 44px'}}
        >
          <div style={{fontSize: 46, fontWeight: 700, color: '#fff'}}>{v.marka.hesap}</div>
          <div
            style={{marginLeft: 'auto', textAlign: 'right', fontFamily: BASLIK, fontWeight: 800, fontSize: 50, lineHeight: 1, color: '#fff'}}
          >
            HEDEF:
            <br />
            <span style={{color: R.sari}}>{v.marka.marka_alt}</span>
          </div>
        </div>
      </div>
    </Kabuk>
  );
};

export const KarKapak: React.FC<{v: Veri}> = ({v}) => {
  if (yaziliMi(v)) return <YaziliKarKapak v={v} />;
  const R = renkler(v);
  const p = v.proje;
  const uz = p.konu.length;
  const bBoyut = uz <= 12 ? 170 : uz <= 24 ? 146 : 112;
  const turler: [number, string][] = (
    [
      [p.dagilim.anahtar, 'Anahtar soru'],
      [p.dagilim.ikiz, 'Çıkmış soru ikizi'],
      [p.dagilim.ozgun, 'Özgün soru'],
      [p.dagilim.aday, `${p.aday_yili} aday sorusu`],
    ] as [number, string][]
  ).filter(([n]) => n > 0);
  return (
    <Kabuk gen={K_GEN} yuk={K_YUK} zemin={R.zemin}>
      <div style={{display: 'flex', flexDirection: 'column', height: '100%'}}>
        <div style={{height: 90, display: 'flex', alignItems: 'center', padding: '0 40px', flex: '0 0 auto'}}>
          <Marka v={v} boyut={36} />
          <span
            style={{
              marginLeft: 'auto',
              background: R.koyu,
              color: R.sari,
              fontFamily: BASLIK,
              fontWeight: 800,
              fontSize: 26,
              letterSpacing: '0.08em',
              padding: '6px 16px',
              borderRadius: 8,
            }}
          >
            KONU FASİKÜLÜ
          </span>
        </div>
        <div
          style={{
            height: 120,
            background: R.koyu,
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            fontFamily: BASLIK,
            fontWeight: 800,
            fontSize: 84,
            color: '#fff',
            flex: '0 0 auto',
          }}
        >
          {p.sinif}
          <span style={{color: R.sari, margin: '0 26px'}}>│</span>
          <span style={{color: R.sari}}>{p.sinav}</span>
        </div>
        <div style={{height: 6, background: R.sari, flex: '0 0 auto'}} />
        <div
          style={{
            textAlign: 'center',
            fontFamily: BASLIK,
            fontWeight: 800,
            fontSize: 38,
            letterSpacing: '0.22em',
            color: R.mercan,
            marginTop: 34,
          }}
        >
          {v.marka.slogan}
        </div>
        <div
          style={{
            textAlign: 'center',
            fontFamily: BASLIK,
            fontWeight: 800,
            fontSize: bBoyut,
            lineHeight: 0.9,
            color: R.koyu,
            textTransform: 'uppercase',
            padding: '8px 40px 0',
          }}
        >
          {p.konu}
        </div>
        <div style={{flex: '1 1 auto', display: 'flex', alignItems: 'center', padding: '0 30px 0 56px'}}>
          <div style={{flex: '1 1 0'}}>
            <div style={{fontFamily: BASLIK, fontWeight: 800, fontSize: 128, lineHeight: 0.9, color: R.koyu}}>
              {p.soru_sayisi} SORU
            </div>
            <div style={{fontSize: 30, fontWeight: 700, color: R.mercan, margin: '10px 0 22px'}}>
              {p.bolumler.length} bölüm · Cevap anahtarı
            </div>
            {turler.map(([n, ad]) => (
              <div key={ad} style={{display: 'flex', alignItems: 'baseline', gap: 20, marginBottom: 2}}>
                <span style={{fontFamily: BASLIK, fontWeight: 800, fontSize: 58, color: R.mercan, width: 70, lineHeight: 1.08}}>
                  {n}
                </span>
                <span style={{fontSize: 31, fontWeight: 700, color: R.koyu}}>{ad}</span>
              </div>
            ))}
            <div style={{fontSize: 28, fontWeight: 700, color: R.koyu, marginTop: 18}}>Adım adım çözümler</div>
          </div>
          <div style={{flex: '0 0 auto'}}>
            <Kitap v={v} gen={360} />
          </div>
        </div>
        <div
          style={{
            flex: '0 0 auto',
            height: 236,
            background: R.koyu,
            display: 'flex',
            alignItems: 'center',
            padding: '0 44px',
          }}
        >
          <div style={{fontSize: 46, fontWeight: 700, color: '#fff'}}>{v.marka.hesap}</div>
          <div
            style={{
              marginLeft: 'auto',
              textAlign: 'right',
              fontFamily: BASLIK,
              fontWeight: 800,
              fontSize: 50,
              lineHeight: 1,
              color: '#fff',
            }}
          >
            HEDEF:
            <br />
            <span style={{color: R.sari}}>{v.marka.marka_alt}</span>
          </div>
        </div>
      </div>
    </Kabuk>
  );
};

// ------------------------------------------------------------------ son slayt
export const KarCta: React.FC<{v: Veri}> = ({v}) => {
  const R = renkler(v);
  const p = v.proje;
  const kart = (n: number, ust: string, alt: React.ReactNode, vurgu = false) => (
    <div
      style={{
        background: R.zemin,
        borderRadius: 22,
        display: 'flex',
        alignItems: 'center',
        gap: 34,
        padding: '26px 36px',
      }}
    >
      <div
        style={{
          width: 100,
          height: 100,
          borderRadius: 50,
          background: vurgu ? R.sari : R.koyu,
          color: vurgu ? R.koyu : '#fff',
          fontFamily: BASLIK,
          fontWeight: 800,
          fontSize: 60,
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          flex: '0 0 auto',
        }}
      >
        {n}
      </div>
      <div>
        <div style={{fontFamily: BASLIK, fontWeight: 800, fontSize: 44, color: R.koyu, lineHeight: 1}}>{ust}</div>
        <div style={{marginTop: 8}}>{alt}</div>
      </div>
    </div>
  );
  return (
    <Kabuk gen={K_GEN} yuk={K_YUK} zemin={R.koyu}>
      <div style={{padding: '0 50px', height: '100%', display: 'flex', flexDirection: 'column'}}>
        <div style={{height: 100, display: 'flex', alignItems: 'center'}}>
          <Marka v={v} boyut={36} acik />
          <span style={{marginLeft: 'auto', fontFamily: BASLIK, fontWeight: 700, fontSize: 32, color: '#fff'}}>
            {p.sinif} · {p.sinav}
          </span>
        </div>
        <div style={{height: 5, background: R.sari, borderRadius: 3}} />
        <div
          style={{
            marginTop: 70,
            fontFamily: BASLIK,
            fontWeight: 800,
            fontSize: yaziliMi(v) ? 112 : 150,
            lineHeight: 0.92,
            color: '#fff',
          }}
        >
          {yaziliMi(v) ? (senaryoGoster(v) ? 'PROVA KÂĞITLARININ' : 'PROVA KÂĞIDININ') : 'FASİKÜLÜN'}
        </div>
        <div style={{fontFamily: BASLIK, fontWeight: 800, fontSize: 118, lineHeight: 0.98, color: R.sari}}>
          ÇÖZÜMLÜ PDF’İNİ AL
        </div>
        <div style={{fontSize: 34, fontWeight: 700, color: '#fff', marginTop: 22, letterSpacing: '0.02em'}}>
          {yaziliMi(v)
            ? senaryoGoster(v)
              ? `${(p.yazili?.sinav ?? '').toLocaleUpperCase('tr-TR')} · ${senaryoSayisi(v)} SENARYO · ${tabloSoruToplami(v)} SORU`
              : `${(p.yazili?.sinav ?? '').toLocaleUpperCase('tr-TR')} PROVASI · ${p.soru_sayisi} SORU`
            : `${p.konu.toLocaleUpperCase('tr-TR')} · ${p.soru_sayisi} SORU`}
        </div>
        <div style={{height: 2, background: 'rgba(255,255,255,0.35)', margin: '40px 0 40px'}} />
        <div style={{display: 'flex', flexDirection: 'column', gap: 26}}>
          {kart(1, 'TAKİP ET', <span style={{fontSize: 40, fontWeight: 700, color: R.koyu}}>{v.marka.hesap}</span>)}
          {kart(2, 'BEĞEN', <span style={{fontSize: 40, fontWeight: 700, color: R.koyu}}>Bu gönderiyi beğen.</span>)}
          {kart(
            3,
            'YORUMA YAZ',
            <span
              style={{
                display: 'inline-block',
                background: R.sari,
                color: R.koyu,
                fontFamily: BASLIK,
                fontWeight: 800,
                fontSize: 58,
                lineHeight: 1,
                padding: '6px 26px 4px',
                borderRadius: 10,
              }}
            >
              {p.anahtar_kelime}
            </span>,
            true,
          )}
        </div>
        <div style={{marginTop: 'auto', marginBottom: 34}}>
          <div style={{height: 2, background: 'rgba(255,255,255,0.35)', marginBottom: 22}} />
          <div style={{display: 'flex', alignItems: 'center'}}>
            <span style={{fontSize: 30, fontWeight: 700, color: '#fff'}}>{v.marka.hesap}</span>
            <span style={{marginLeft: 'auto', fontFamily: BASLIK, fontWeight: 800, fontSize: 38, color: R.sari, letterSpacing: '0.06em'}}>
              {v.marka.imza}
            </span>
          </div>
        </div>
      </div>
    </Kabuk>
  );
};

export const KaruselSlayti: React.FC<{v: Veri; i: number}> = ({v, i}) => {
  const sl = v.karusel.slaytlar[i] as Slayt;
  const toplam = v.karusel.slaytlar.length;
  if (!sl) return null;
  if (sl.tip === 'kapak') return <KarKapak v={v} />;
  if (sl.tip === 'cta') return <KarCta v={v} />;
  if (sl.tip === 'tablo') {
    return (
      <IcerikSlayti
        v={v}
        baslik="Senaryon hangisi?"
        alt={`${v.proje.yazili?.sinav ?? ''} · MEB konu-soru dağılımı`}
        no={i + 1}
        toplam={toplam}
        panel
      >
        {(g) => (
          <div style={{display: 'flex', flexDirection: 'column', gap: 16, padding: '6px 4px'}}>
            <SenaryoAciklamasi v={v} boyut={23} />
            <SenaryoTablosu v={v} gen={g - 8} boyut={19} />
          </div>
        )}
      </IcerikSlayti>
    );
  }
  const b = v.proje.bolumler.find((x) => x.no === sl.bolum)!;
  if (yaziliMi(v)) {
    const siralar = sl.sorular.map((n) => v.sorular[String(n)]?.sira ?? n);
    const aralik = siralar.length > 1 ? `${siralar[0]}–${siralar[siralar.length - 1]}` : `${siralar[0]}`;
    if (sl.tip === 'soru') {
      return (
        <IcerikSlayti
          v={v}
          baslik={senaryoGoster(v) ? `${b.baslik} · Prova kâğıdı` : 'Prova kâğıdı'}
          alt={`${aralik}. soru${siralar.length > 1 ? 'lar' : ''} · Kâğıttan bir sayfa`}
          no={i + 1}
          toplam={toplam}
          panel
        >
          {(g, y) => (
            <YaziliSutun
              v={v}
              bolum={sl.bolum}
              sorular={sl.sorular}
              tip="soru"
              gen={g}
              yuk={y}
              ust={sl.ust}
              tam={sl.sorular.length === 1 && !sl.ust}
            />
          )}
        </IcerikSlayti>
      );
    }
    return (
      <IcerikSlayti
        v={v}
        baslik="Çözüm ve puanlama"
        alt={`${senaryoGoster(v) ? b.baslik + ' · ' : ''}${aralik}. soru${siralar.length > 1 ? 'ların' : 'nun'} çözüm${siralar.length > 1 ? 'leri' : 'ü'}`}
        no={i + 1}
        toplam={toplam}
        panel={false}
      >
        {(g, y) => <YaziliSigdirilmisCozum v={v} sorular={sl.sorular} gen={g} yuk={y} />}
      </IcerikSlayti>
    );
  }
  const tek = (v.karusel.slayt_soru ?? 2) === 1 && mebDuzeni(v);
  if (sl.tip === 'soru') {
    return (
      <IcerikSlayti
        v={v}
        baslik={b.baslik}
        alt={`${soruMetni(sl.sorular)} · ${tek ? 'Fasikülden' : 'Fasikülden bir sayfa'}`}
        no={i + 1}
        toplam={toplam}
        panel
      >
        {(g, y) =>
          mebDuzeni(v) ? (
            <TekSutun v={v} sorular={sl.sorular} tip="soru" gen={g} yuk={y} tek={tek} />
          ) : (
            <DortluIzgara v={v} sorular={sl.sorular} tip="soru" gen={g} yuk={y} />
          )
        }
      </IcerikSlayti>
    );
  }
  return (
    <IcerikSlayti
      v={v}
      baslik="Adım adım çözümler"
      alt={cozumMetni(sl.sorular)}
      no={i + 1}
      toplam={toplam}
      panel={false}
    >
      {(g, y) =>
        mebDuzeni(v) ? (
          <TekSutun v={v} sorular={sl.sorular} tip="cozum" gen={g} yuk={y} golge sigdir tek={tek} />
        ) : (
          <DortluIzgara v={v} sorular={sl.sorular} tip="cozum" gen={g} yuk={y} golge />
        )
      }
    </IcerikSlayti>
  );
};
