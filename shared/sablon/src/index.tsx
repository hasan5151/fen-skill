import { sharedFont } from '../../../shared/fonts/fonts';
import React from 'react';
import { AbsoluteFill, Audio, Composition, cancelRender, continueRender, delayRender, registerRoot, staticFile, useCurrentFrame } from 'remotion';
import cfg from '../production.json';
import data from './data.json';
import { C, F } from '../../../shared/remotion/art';
import * as S from './shots';
import { ID } from '../../../shared/remotion/opener';

// One entry per shot id in shots.json. EVERY shot is a different mechanism/world: never a recoloured card.
const SHOTS: Record<string, React.FC<{ g: number; W: number[] }>> = {
  example: S.Example,
};
const W = data.W as number[];

const fontHandle = delayRender('fonts');
Promise.all([[ID.font.family, ID.font.file, String(ID.font.weight)], ['Display', 'ArchivoBlack.ttf', '400'], ['Sans', 'Archivo.ttf', '100 900'], ['Mono', 'JetBrainsMono.ttf', '100 800']].map(([n, u, w]) =>
  new FontFace(n, `url(${sharedFont(u)})`, { weight: w }).load().then(f => { document.fonts.add(f); })))
  .then(() => continueRender(fontHandle))
  .catch(e => cancelRender(e));   // a missing font fails loudly instead of hanging until the 30 s timeout

/** Speech-aligned phrase captions. Keep them inside the 880 px box and above the Instagram UI zone. */
const Captions = ({ g }: { g: number }) => {
  const ph = data.phrases.find((p, i) => g >= p.s - 0.05 && g < Math.min(p.e + 0.35, data.phrases[i + 1]?.s ?? 1e9));
  if (!ph) return null;
  return <div style={{ position: 'absolute', left: 100, width: 880, bottom: 330, textAlign: 'center', fontFamily: F.sans, fontWeight: 900, fontSize: 62, lineHeight: 1.1 }}>
    {ph.w.map((wi, k) => <span key={k} style={{ color: g >= W[wi] ? C.yellow : C.white, marginRight: '0.26em', marginLeft: /^[:;,.?!]+$/.test(data.words[wi]) ? '-0.26em' : 0 }}>{data.words[wi]}</span>)}
  </div>;
};

const Reel = () => {
  const frame = useCurrentFrame(); const g = frame / data.fps;
  const shot = data.shots.find(s => frame >= s.start_frame && frame < s.end_frame) ?? data.shots[data.shots.length - 1];
  const Shot = SHOTS[shot.id];
  return <AbsoluteFill style={{ background: C.bg }}>
    <Audio src={staticFile('voice.wav')} />
    {Shot && <Shot g={g} W={W} />}
    <Captions g={g} />
  </AbsoluteFill>;
};

registerRoot(() => <Composition id={cfg.composition} component={Reel} durationInFrames={data.durationInFrames} fps={data.fps} width={1080} height={1920} />);
