import React from 'react';
import { AbsoluteFill, Audio, Composition, registerRoot, staticFile, useCurrentFrame } from 'remotion';
import cfg from '../production.json';
import data from './data.json';
import mouth from './mouth.json';
import diyalog from './diyalog.json';
import { Ifade, R, Sahne, Satir, agizlar } from '../../../shared/hoca-selin/kit';

/** Hoca + Selin kalıbı: pozlar ve tahta W[n] kelime zamanlarına bağlanır. data.json'u plan, mouth.json'u mouth, diyalog.json'u diyalog yazar.
 *  Tam videoda açılış için TitleOpener (shared/remotion/opener) Sahne'nin üstüne konur. */
const D = diyalog as Satir[], W = data.W as number[];
const Reel = () => {
  const f = useCurrentFrame(), g = f / 30, uc = W[5];
  return <AbsoluteFill>
    <Audio src={staticFile('voice.wav')} />
    <Sahne g={g} data={data} satirlar={D} ses={agizlar(mouth, D, data, f)}
      tahta={<>
        <Ifade x={540} y={430} size={104} g={g} par={[{ s: 'Dünya:', c: R.mavi }, { s: '42 kg' }]} />
        <Ifade x={540} y={640} size={104} g={g} par={[{ s: 'Ay:', c: R.sari }, g < uc ? { s: '? kg' } : { s: '7 kg', c: R.turuncu, t: uc }]} />
      </>}
      hoca={[[0, 'suphe'], [uc, 'dusun'], [W[7] - .1, 'parmak'], [W[10] - .1, 'anlat']]}
      selin={[[0, 'kafa'], [W[0] - .1, 'anlat'], [uc, 'tamam'], [W[7], 'kafa'], [W[11], 'not']]} />
  </AbsoluteFill>;
};
registerRoot(() => <Composition id={cfg.composition} component={Reel} durationInFrames={data.durationInFrames} fps={data.fps} width={1080} height={1920} />);
