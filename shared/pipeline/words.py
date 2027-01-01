"""Kelime numarası haritası: src/ içindeki W[n] / WE[n] kullanımlarının hangi kelimeye denk geldiğini gösterir ve kaymayı yakalar.

  python shared/run.py <P> words          # tablo + sorunlar; temizse kaydı (work/wordmap.json) şu anki numaralarla günceller
  python shared/run.py <P> words save     # kaymayı kabul et: şu anki eşleşmeyi kayıt yap (kodu bilerek yeni kelimelere bağladıktan sonra)
  python shared/run.py <P> words check    # yalnızca sorunlar, kayda dokunmaz; `--init` ile temizse kaydı günceller (render kapısı böyle çağırır)

Neden: çekimlerin içindeki animasyonlar elle yazılmış W[47] gibi numaralarla konuşmaya bağlı ve
plan yalnızca çekim BAŞLANGICINI (`word_index` + `expect`) denetliyor. Anlatım değişip ses yeniden alınınca ya da bir noktalama
ayrı kelime olunca ("{ver|Where}:" -> ":") numaralar sessizce başka kelimeye kayar. Bu adım:
  * HATA: numara kelime sayısını aşıyorsa (JS'de undefined -> NaN zamanlama, sessiz bozulma);
  * HATA: kayıttaki kelimeyle şimdiki kelime farklıysa (kayma); bilerek değiştirdiysen tabloya bakıp `words save`;
  * UYARI: numara yalnızca noktalama olan bir kelimeye denk geliyorsa.
Yalnızca Remotion kaynağı (src/**/*.tsx|ts|jsx|js) taranır; HTML üretimleri kelime dizisine başka ad verir (ör. TW), taranmaz.
Kelimeler ve zamanlar plan'ın yazdığı src/data.json'dan (production.json -> data_path) okunur; plan yoksa adım bir şey yapmaz.
Çıkış kodu: 1 = hata var, 0 = temiz (uyarılar çıkışı değiştirmez)."""
import json
import re
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from reelpath import production_dir, require  # noqa: E402

USE = re.compile(r'(?<![\w$])(WE|W)\[\s*(\d+)\s*\]')
EXTS = ('.tsx', '.ts', '.jsx', '.js')
SNAP = 'work/wordmap.json'


def load_words(R):
    """(kelimeler, başlangıç saniyeleri) ya da plan yoksa None."""
    try:
        cfg = json.loads((R / 'production.json').read_text(encoding='utf-8'))
    except (OSError, ValueError):
        cfg = {}
    p = R / cfg.get('data_path', 'src/data.json')
    if not p.is_file():
        return None
    d = json.loads(p.read_text(encoding='utf-8'))
    W = d.get('W') or []
    words = d.get('words')
    if not words or len(words) != len(W):
        tw = R / 'work/tts-words.json'
        if not tw.is_file():
            return None
        words = [w['text'] for w in json.loads(tw.read_text(encoding='utf-8'))['words']]
    return words, W


def scan(R):
    """{numara: [(dosya, satır, 'W' | 'WE'), ...]} kaynak sırasıyla."""
    uses = {}
    src = R / 'src'
    if not src.is_dir():
        return uses
    for f in sorted(src.rglob('*')):
        if f.suffix not in EXTS or not f.is_file():
            continue
        rel = f.relative_to(R).as_posix()
        for ln, line in enumerate(f.read_text(encoding='utf-8', errors='replace').splitlines(), 1):
            for m in USE.finditer(line):
                uses.setdefault(int(m.group(2)), []).append((rel, ln, m.group(1)))
    return uses


PUNCT = re.compile(r'^[:;,.?!…"\'“”‘’()\[\]]+$')   # okunmayan noktalama; "=", "÷", "−" seslendirilen sözcüktür, sayılmaz


def is_punct(s):
    return bool(PUNCT.match(s.strip()))


def problems(words, W, uses, snap):
    errors, warns = [], []
    for i, where in sorted(uses.items()):
        at = f'{where[0][0]}:{where[0][1]}' + (f' (+{len(where) - 1})' if len(where) > 1 else '')
        if i >= len(words):
            errors.append(f'W[{i}] kelime sayısını aşıyor ({len(words)} kelime, son numara {len(words) - 1}): {at}')
            continue
        if is_punct(words[i]):
            warns.append(f'W[{i}] yalnızca noktalama olan "{words[i]}" kelimesine denk geliyor: {at}')
        old = snap.get(str(i))
        if old is not None and old != words[i]:
            errors.append(f'W[{i}] kaydırdı: kayıtta "{old}", şimdi "{words[i]}" ({W[i]:.2f} sn): {at}')
    return errors, warns


def table(words, W, uses):
    print(f'{"no":>5}  {"sn":>6}  {"kelime":<18} kullanım')
    for i, where in sorted(uses.items()):
        w = words[i] if i < len(words) else '<YOK>'
        t = f'{W[i]:6.2f}' if i < len(W) else '     -'
        files = ', '.join(sorted({f'{f}:{ln}' for f, ln, _ in where})[:3]) + (' …' if len(where) > 3 else '')
        print(f'{i:>5}  {t}  {w:<18} {len(where)}× {files}')


def save(R, words, uses, old=None):
    """Kaydı şu an kullanılan numaralarla yazar (kullanılmayanlar düşer). İçerik aynıysa dosyaya dokunmaz."""
    new = {str(i): words[i] for i in sorted(uses) if i < len(words)}
    if old == new:
        return
    out = {'saved': date.today().isoformat(), 'note': 'words.py kaydı: src/ içindeki W[n] numaralarının o anki kelimesi. '
           'Kodu bilerek yeni numaralara çevirince `python shared/run.py <P> words save`.', 'words': new}
    (R / SNAP).parent.mkdir(parents=True, exist_ok=True)
    (R / SNAP).write_text(json.dumps(out, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    print(f'[words] kayıt yazıldı: {SNAP} ({len(out["words"])} numara)')


def main(argv):
    mode = argv[0] if argv and not argv[0].startswith('-') else 'show'
    init = '--init' in argv
    if mode not in ('show', 'save', 'check'):
        raise SystemExit(__doc__)
    R = require(production_dir())
    got = load_words(R)
    uses = scan(R)
    if got is None or not uses:
        print('[words] denetlenecek bir şey yok (plan yok ya da src/ içinde W[n] yok)')
        return 0
    words, W = got
    sp = R / SNAP
    had = sp.is_file()
    snap = json.loads(sp.read_text(encoding='utf-8')).get('words', {}) if had else {}
    if mode != 'check':
        table(words, W, uses)
    errors, warns = problems(words, W, uses, {} if mode == 'save' else snap)
    for m in warns:
        print('[words] UYARI:', m)
    for m in errors:
        print('[words] HATA:', m, file=sys.stderr)
    if errors:
        if any('kaydırdı' in e for e in errors):
            print('[words] Anlatım/ses değiştiyse koddaki W[n] numaralarını yeni kelimelere taşı. Bilerek değiştirdiysen tabloya bak '
                  '(`python shared/run.py <P> words`) ve `words save` ile kaydı güncelle.', file=sys.stderr)
        return 1
    if mode in ('save', 'show') or init:     # temizse kayıt şu anki numaralarla güncellenir (yeni numaralar eklenir)
        save(R, words, uses, None if mode == 'save' else (snap if had else None))
    print(f'[words] TAMAM: {len(uses)} numara, {sum(len(v) for v in uses.values())} kullanım'
          + (', kayıtla aynı' if had and mode != 'save' else ''))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
