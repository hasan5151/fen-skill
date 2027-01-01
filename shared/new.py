"""Yeni video klasörü açar.

  python shared/new.py Fen/<ad>       ortaokul Fen Bilimleri
  python shared/new.py Fizik/<ad>     lise Fizik

shared/sablon/ (production.json, src/) ve shared/seed/ taslakları (post.md, shots.json, work/narration.txt) kopyalanır. Boru hattı,
fontlar, açılış ve çizim kitleri KOPYALANMAZ; shared/ içinden okunur (adımlar: shared/run.py). Fen/ ve Fizik/ git'e girmez."""
import json
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DERSLER = ('Fen', 'Fizik')
SEEDS = {'post.md': 'post.md', 'shots.json': 'shots.json', 'narration.txt': 'work/narration.txt'}


def create(ders, ad):
    dest = ROOT / ders / ad
    if dest.exists():
        raise SystemExit(f'{dest} zaten var')
    shutil.copytree(ROOT / 'shared/sablon', dest)
    for src, rel in SEEDS.items():
        (dest / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / 'shared/seed' / src, dest / rel)
    for d in ('output', 'public'):
        (dest / d).mkdir(exist_ok=True)
    cfg = dest / 'production.json'   # yalnızca id yazılır; şablonun elle biçimi korunur
    cfg.write_text(re.sub(r'"id":\s*"[^"]*"', lambda _: '"id": ' + json.dumps(ad), cfg.read_text(encoding='utf-8'), count=1), encoding='utf-8')
    return dest


def main(argv):
    sys.stdout.reconfigure(encoding='utf-8')
    m = re.fullmatch(r'(\w+)[/\\]([a-z0-9_-]+)[/\\]?', argv[0]) if len(argv) == 1 else None
    if not m or m[1] not in DERSLER:
        print(__doc__)
        return 2
    create(m[1], m[2])
    P = f'{m[1]}/{m[2]}'
    print(f'{P} açıldı. Sırada: production.json (title, opener.lines), work/narration.txt, shots.json; '
          f'sonra python shared/run.py {P} voice | align | plan | render | verify')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
