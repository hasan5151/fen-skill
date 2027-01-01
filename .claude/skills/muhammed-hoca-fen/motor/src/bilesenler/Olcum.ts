import {useLayoutEffect, useRef, useState} from 'react';
import {continueRender, delayRender} from 'remotion';

/**
 * Hücre taşmasını ölçer. Taşma varsa konsola "[TASMA] ..." yazar (render.mjs bunu
 * rapor.json'a toplar) ve hücreye kırmızı çerçeve çizilir. Görsel çok küçüldüyse
 * "[GORSEL] ..." uyarısı verir.
 */
export const useOlcum = (etiket: string, gorselTaban?: number, esik = 0.6) => {
  const ref = useRef<HTMLDivElement>(null);
  const [tasma, setTasma] = useState(false);
  const [h] = useState(() => delayRender('Ölçüm ' + etiket));
  const bitti = useRef(false);
  useLayoutEffect(() => {
    let iptal = false;
    document.fonts.ready.then(() => {
      requestAnimationFrame(() => {
        if (bitti.current) return;
        bitti.current = true;
        if (iptal) {
          continueRender(h);
          return;
        }
        const el = ref.current;
        if (el) {
          const fazla = el.scrollHeight - el.clientHeight;
          if (fazla > 2) {
            console.warn(`[TASMA] ${etiket}: ${Math.round(fazla)} px taşıyor`);
            setTasma(true);
          }
          const g = el.querySelector('.gorsel') as HTMLElement | null;
          if (g && gorselTaban) {
            const oran = g.offsetHeight / gorselTaban;
            if (oran < esik) {
              console.warn(
                `[GORSEL] ${etiket}: görsel %${Math.round(oran * 100)} boyuta küçüldü (küçültme yok: soruyu tam sayfa yap ya da parçaları alt alta diz)`,
              );
            }
          }
        }
        continueRender(h);
      });
    });
    return () => {
      iptal = true;
    };
  }, [etiket, gorselTaban, esik, h]);
  return {ref, tasma};
};
