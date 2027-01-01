import React from 'react';

/*
  Metin işaretlemesi (Python tarafı ile aynı):
    √24  √0,45  √n  √a²b      -> kök (√ sonrası rakam/harf/virgül/üst simge dizisi)
    √{a² + b}  \sqrt{...}     -> karmaşık kök içi
    \frac{pay}{payda}         -> kesir (üst üste)
    **kalın**   *italik*      -> vurgu
    __altı çizili__           -> LGS vurgusu (en az, en fazla, olamaz, kesinlikle, sadece …)
    ^{2}  _{1}                -> üst / alt simge (² ³ gibi Unicode da olur)
*/

type Dugum =
  | string
  | {t: 'kok'; c: Dugum[]}
  | {t: 'kesir'; p: Dugum[]; q: Dugum[]}
  | {t: 'b'; c: Dugum[]}
  | {t: 'i'; c: Dugum[]}
  | {t: 'u'; c: Dugum[]}
  | {t: 'sup'; c: Dugum[]}
  | {t: 'sub'; c: Dugum[]};

const KOK_KARAKTER = /[0-9A-Za-z,²³⁴]/;

const kapanisBul = (s: string, i: number): number => {
  // s[i] === '{' ; eşleşen '}' indeksini döndür
  let d = 0;
  for (let k = i; k < s.length; k++) {
    if (s[k] === '{') d++;
    else if (s[k] === '}') {
      d--;
      if (d === 0) return k;
    }
  }
  return s.length - 1;
};

export const cozumle = (s: string): Dugum[] => {
  const out: Dugum[] = [];
  let buf = '';
  const bosalt = () => {
    if (buf) out.push(buf);
    buf = '';
  };
  let i = 0;
  while (i < s.length) {
    const ch = s[i];
    if (s.startsWith('**', i)) {
      const j = s.indexOf('**', i + 2);
      if (j > -1) {
        bosalt();
        out.push({t: 'b', c: cozumle(s.slice(i + 2, j))});
        i = j + 2;
        continue;
      }
    }
    if (s.startsWith('__', i)) {
      const j = s.indexOf('__', i + 2);
      if (j > -1) {
        bosalt();
        out.push({t: 'u', c: cozumle(s.slice(i + 2, j))});
        i = j + 2;
        continue;
      }
    }
    if (ch === '*' && s[i + 1] !== ' ') {
      const j = s.indexOf('*', i + 1);
      if (j > -1) {
        bosalt();
        out.push({t: 'i', c: cozumle(s.slice(i + 1, j))});
        i = j + 1;
        continue;
      }
    }
    if (s.startsWith('\\frac{', i)) {
      const a = i + 5;
      const b = kapanisBul(s, a);
      const c2 = kapanisBul(s, b + 1);
      bosalt();
      out.push({t: 'kesir', p: cozumle(s.slice(a + 1, b)), q: cozumle(s.slice(b + 2, c2))});
      i = c2 + 1;
      continue;
    }
    if (s.startsWith('\\sqrt{', i) || s.startsWith('√{', i)) {
      const a = s.indexOf('{', i);
      const b = kapanisBul(s, a);
      bosalt();
      out.push({t: 'kok', c: cozumle(s.slice(a + 1, b))});
      i = b + 1;
      continue;
    }
    if (ch === '√') {
      let j = i + 1;
      while (j < s.length && KOK_KARAKTER.test(s[j])) j++;
      // sondaki virgül noktalama ise içeri alma: "√2, √3" -> "2"
      while (j > i + 1 && s[j - 1] === ',' && (j >= s.length || s[j] === ' ')) j--;
      bosalt();
      out.push({t: 'kok', c: [s.slice(i + 1, j)]});
      i = j;
      continue;
    }
    if ((ch === '^' || ch === '_') && s[i + 1] === '{') {
      const b = kapanisBul(s, i + 1);
      bosalt();
      out.push({t: ch === '^' ? 'sup' : 'sub', c: cozumle(s.slice(i + 2, b))});
      i = b + 1;
      continue;
    }
    buf += ch;
    i++;
  }
  bosalt();
  return out;
};

export const Kok: React.FC<{children: React.ReactNode}> = ({children}) => (
  <span className="kok">
    <svg className="kok-i" viewBox="0 0 60 100" preserveAspectRatio="none" aria-hidden>
      <path d="M2 63 L15 56 L33 97 L59 1.5" />
    </svg>
    <span className="kok-ic">{children}</span>
  </span>
);

const ciz = (d: Dugum[], k = 'n'): React.ReactNode[] =>
  d.map((x, i) => {
    const key = `${k}-${i}`;
    if (typeof x === 'string') return <React.Fragment key={key}>{x}</React.Fragment>;
    switch (x.t) {
      case 'kok':
        return <Kok key={key}>{ciz(x.c, key)}</Kok>;
      case 'kesir':
        return (
          <span key={key} className="kesir">
            <span className="pay">{ciz(x.p, key + 'p')}</span>
            <span className="payda">{ciz(x.q, key + 'q')}</span>
          </span>
        );
      case 'b':
        return <b key={key}>{ciz(x.c, key)}</b>;
      case 'i':
        return <i key={key}>{ciz(x.c, key)}</i>;
      case 'u':
        return (
          <u key={key} className="altcizgi">
            {ciz(x.c, key)}
          </u>
        );
      case 'sup':
        return <sup key={key}>{ciz(x.c, key)}</sup>;
      case 'sub':
        return <sub key={key}>{ciz(x.c, key)}</sub>;
    }
    return null;
  });

export const Mat: React.FC<{s: string | null | undefined}> = ({s}) => {
  if (!s) return null;
  return <>{ciz(cozumle(s))}</>;
};

/** İşaretlemesiz görünür uzunluk (şık düzeni seçmek için). */
export const gorunurUzunluk = (s: string): number => {
  const say = (d: Dugum[]): number =>
    d.reduce<number>((t, x) => {
      if (typeof x === 'string') return t + x.length;
      if (x.t === 'kok') return t + 1 + say(x.c);
      if (x.t === 'kesir') return t + Math.max(say(x.p), say(x.q));
      return t + say((x as {c: Dugum[]}).c);
    }, 0);
  return say(cozumle(s));
};

/** Tüm sayfalarda kullanılan matematik CSS'i. */
export const MAT_CSS = `
.kok{position:relative;display:inline-block;padding-left:0.60em;margin:0 0.04em;white-space:nowrap;}
.kok-ic{display:inline-block;border-top:0.075em solid currentColor;padding:0.10em 0.08em 0 0.05em;line-height:1.05;}
.kok-i{position:absolute;left:0;top:0;width:0.62em;height:calc(100% + 0.06em);overflow:visible;}
.kok-i path{fill:none;stroke:currentColor;stroke-width:0.075em;stroke-linejoin:round;stroke-linecap:round;vector-effect:non-scaling-stroke;}
.kesir{display:inline-flex;flex-direction:column;align-items:center;vertical-align:middle;font-size:0.9em;margin:0 0.12em;line-height:1.15;}
.kesir .pay{border-bottom:0.07em solid currentColor;padding:0 0.18em 0.06em;}
.kesir .payda{padding:0.06em 0.18em 0;}
sup,sub{font-size:0.7em;line-height:0;}
.altcizgi{text-decoration:underline;text-decoration-thickness:0.08em;text-underline-offset:0.16em;}
`;
