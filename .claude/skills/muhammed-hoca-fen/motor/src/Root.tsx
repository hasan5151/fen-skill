import React from 'react';
import {CalculateMetadataFunction, Composition, staticFile, useCurrentFrame} from 'remotion';
import {fontlariYukle} from './fontlar';
import type {Veri} from './tipler';
import {A4_GEN, A4_YUK, FasikulSayfasi} from './fasikul/Sayfalar';
import {K_GEN, K_YUK, KaruselSlayti} from './karusel/Slaytlar';
import {ICERIK_GEN} from './bilesenler/SoruHucresi';
import {Kabuk} from './bilesenler/Ortak';

fontlariYukle();

type Props = {veri: Veri | null};

// Studio'da önizleme için veri public/veri.json'dan okunur; render.mjs ise veriyi
// inputProps olarak verir.
const veriAl = async (props: Props): Promise<Veri> => {
  if (props.veri) return props.veri;
  const r = await fetch(staticFile('veri.json'));
  return (await r.json()) as Veri;
};

const fasikulMeta: CalculateMetadataFunction<Props> = async ({props}) => {
  const veri = await veriAl(props);
  return {durationInFrames: Math.max(1, veri.fasikul.sayfalar.length), props: {veri}};
};
const karuselMeta: CalculateMetadataFunction<Props> = async ({props}) => {
  const veri = await veriAl(props);
  return {durationInFrames: Math.max(1, veri.karusel.slaytlar.length), props: {veri}};
};
const GORSEL_SAYFA = 8;
const gorselMeta: CalculateMetadataFunction<Props> = async ({props}) => {
  const veri = await veriAl(props);
  const n = Object.values(veri.sorular).filter((s) => s.gorsel).length;
  return {durationInFrames: Math.max(1, Math.ceil(n / GORSEL_SAYFA)), props: {veri}};
};

const Fasikul: React.FC<Props> = ({veri}) => {
  const f = useCurrentFrame();
  return veri ? <FasikulSayfasi v={veri} i={f} /> : null;
};
const Karusel: React.FC<Props> = ({veri}) => {
  const f = useCurrentFrame();
  return veri ? <KaruselSlayti v={veri} i={f} /> : null;
};

/** Görsel kontrol sayfası: soru görselleri, hücredeki gerçek genişlikleriyle. */
const Gorseller: React.FC<Props> = ({veri}) => {
  const f = useCurrentFrame();
  if (!veri) return null;
  const liste = Object.values(veri.sorular)
    .filter((s) => s.gorsel)
    .slice(f * GORSEL_SAYFA, (f + 1) * GORSEL_SAYFA);
  return (
    <Kabuk gen={1240} yuk={1754} zemin="#fff">
      <div style={{display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 24, padding: 30}}>
        {liste.map((s) => {
          const g = s.gorsel!;
          const k = Math.min(g.olcek ?? 1, ICERIK_GEN / g.gen);
          return (
            <div key={s.no} style={{border: '1px dashed #ccd', padding: 10}}>
              <div style={{fontSize: 14, color: '#888', marginBottom: 6}}>
                soru {s.no} · {Math.round(g.gen)}×{Math.round(g.yuk)} → {Math.round(g.gen * k)}×{Math.round(g.yuk * k)}
              </div>
              <div
                style={{width: g.gen * k, height: Math.min(g.yuk * k, g.max_yuk ?? 320), margin: '0 auto'}}
                dangerouslySetInnerHTML={{
                  __html: g.svg.replace('<svg ', '<svg style="width:100%;height:100%" preserveAspectRatio="xMidYMid meet" '),
                }}
              />
            </div>
          );
        })}
      </div>
    </Kabuk>
  );
};

export const Root: React.FC = () => (
  <>
    <Composition
      id="Fasikul"
      component={Fasikul}
      width={A4_GEN}
      height={A4_YUK}
      fps={1}
      durationInFrames={1}
      defaultProps={{veri: null}}
      calculateMetadata={fasikulMeta}
    />
    <Composition
      id="Karusel"
      component={Karusel}
      width={K_GEN}
      height={K_YUK}
      fps={1}
      durationInFrames={1}
      defaultProps={{veri: null}}
      calculateMetadata={karuselMeta}
    />
    <Composition
      id="Gorseller"
      component={Gorseller}
      width={1240}
      height={1754}
      fps={1}
      durationInFrames={1}
      defaultProps={{veri: null}}
      calculateMetadata={gorselMeta}
    />
  </>
);
