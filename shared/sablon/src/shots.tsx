import React from 'react';
import cfg from '../production.json';
import { TitleOpener } from '../../../shared/remotion/opener';

/** PLACEHOLDER. Replace with one component per shot. Each shot must show before -> causal change -> after,
 *  driven by `g` (global seconds) and the real word starts in `W`, e.g. pop(g, W[12]). Fades alone are not an action.
 *
 *  ILK CEKIM = AÇILIŞ KİMLİĞİ (brand/identity.json, değişmez): `TitleOpener` başlığı ve 0. karede tam görünen tek küçük
 *  konu çizimini (`children`, identity.art.zone içinde, yalnızca identity paleti) gösterir. Açılıştan sonraki çekimlerde
 *  palet/stil serbesttir. Başlık satırları production.json -> opener.lines. */
export const Example: React.FC<{ g: number; W: number[] }> = ({ g }) =>
  <TitleOpener g={g} lines={cfg.opener.lines}>
    {/* konu çizimi buraya: tek küçük düz çizim, identity paleti */}
  </TitleOpener>;
