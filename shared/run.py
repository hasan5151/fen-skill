"""Bir videonun tek bir üretim adımını çalıştırır.

  python shared/run.py Fen/<ad> <adım> [argümanlar]        (lise fiziği: Fizik/<ad>)

  adımlar: voice | diyalog | align | plan | words | mouth | efekt | render | render_kagit | verify | strip
  örnek:   python shared/run.py Fen/kati-basinci render stills
           python shared/run.py Fizik/cembersel-hareket verify checks

Hangi dosya çalışır: videonun KENDİ klasöründe <adım>.py ya da .mjs varsa o; yoksa ortak olan (shared/pipeline, shared/remotion,
shared/html). Ortak dosya tek bir video için değiştirilmez.

Adım video klasöründe çalışır; REEL_PRODUCTION o klasördür, depodaki ffmpeg/ffprobe PATH'in başındadır. kur.py'nin kurduğu .venv
varsa Python adımları onunla çalışır; bu betiği hangi Python ile çağırdığın fark etmez.

Render öncesi kapı: video yazan adımlardan (render / render_kagit final ya da preview) önce storyboard denetimi
(validate_storyboard_v4: başlık >= 64 px, destek yazısı >= 42 px, odak kutusu, çekim çeşitliliği) ve `words check --init`
(src/ içindeki W[n] numaraları doğru kelimede mi) çalışır; biri kalırsa render başlamaz. Tek kare önizlemeler (stills, frame) ve
work/storyboard.json'u olmayan klasörler kapı dışındadır. Denetim plan'ın yazdığını okur: shots.json değişince önce `plan`.
Yalnızca bilerek atlamak için --skip-gate."""
import os
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / 'pipeline'))
from reelpath import ROOT, SCRIPTS, tool_path  # noqa: E402

SHARED = ROOT / 'shared'
VENV = ROOT / ('.venv/Scripts/python.exe' if os.name == 'nt' else '.venv/bin/python')
PY = str(VENV) if VENV.is_file() else sys.executable
SEARCH = [('{R}', '.py'), ('{R}', '.mjs'), (SHARED / 'pipeline', '.py'), (SHARED / 'remotion', '.mjs'), (SHARED / 'html', '.mjs')]
SKIP_FLAG = '--skip-gate'
LINT = ("import sys,runpy; sys.path.insert(0, sys.argv[1]); sys.argv = ['validate_storyboard_v4', sys.argv[2]]; "
        "runpy.run_module('validate_storyboard_v4', run_name='__main__')")


def render_mode(step, args):
    """'final' or 'preview' when this invocation writes a video (the gate applies), else None (stills, frame, other steps)."""
    if step in ('render', 'render_kagit'):
        mode = args[0] if args else 'final'
        return mode if mode in ('final', 'preview') else None
    return None


def gate(R, env=None):
    """Storyboard lint on work/storyboard.json before a render. 0 = go ahead (or nothing to check), non-zero = do NOT render."""
    sb = R / 'work/storyboard.json'
    if not sb.is_file():
        return 0
    print(f'[gate] storyboard lint ({sb.relative_to(R).as_posix()}) before render', flush=True)
    rc = subprocess.run([PY, '-c', LINT, str(SCRIPTS), str(sb)], cwd=R, env=env or env_for(R)).returncode
    if rc:
        print('[gate] FAIL: the render did not start. Fix the errors above (real text sizes, focal box, shot variety), run `plan` again, '
              f'then render. Skip only on purpose with {SKIP_FLAG}.', file=sys.stderr, flush=True)
        return rc
    words = resolve(R, 'words')
    if words is not None and words.suffix == '.py':
        print('[gate] word numbers (W[n] in src/ -> words of src/data.json)', flush=True)
        rc = subprocess.run([PY, str(words), 'check', '--init'], cwd=R, env=env or env_for(R)).returncode
        if rc:
            print('[gate] FAIL: the render did not start. A W[n] in src/ points past the last word or to a different word than '
                  f'work/wordmap.json recorded. See `python shared/run.py {R.name} words`. Skip only on purpose with {SKIP_FLAG}.',
                  file=sys.stderr, flush=True)
    return rc


def resolve(R, step):
    """The script that runs for <step> in production R (production's own file first, then shared)."""
    for base, ext in SEARCH:
        p = (R if base == '{R}' else base) / f'{step}{ext}'
        if p.is_file():
            return p
    return None


def env_for(R):
    env = dict(os.environ)
    env['REEL_PRODUCTION'] = str(R)
    env['PATH'] = tool_path(env.get('PATH', ''))
    env['PYTHONPATH'] = os.pathsep.join(x for x in [str(R), str(SHARED / 'pipeline'), env.get('PYTHONPATH', '')] if x)
    env.setdefault('PYTHONUTF8', '1')
    return env


def main(argv):
    for s in (sys.stdout, sys.stderr):
        s.reconfigure(encoding='utf-8')
    if len(argv) < 2 or argv[0] in ('-h', '--help'):
        print(__doc__)
        return 0 if argv[:1] in (['-h'], ['--help']) else 2
    R = Path(argv[0]).resolve()
    step = argv[1].removesuffix('.py').removesuffix('.mjs')
    if not R.is_dir():
        raise SystemExit(f'no such production folder: {R}')
    script = resolve(R, step)
    if script is None:
        raise SystemExit(f'no step "{step}": neither {R.name}/{step}.py|.mjs nor shared/pipeline/{step}.py nor shared/remotion|html/{step}.mjs')
    owner = 'own' if script.parent == R else 'shared'
    skip = SKIP_FLAG in argv[2:]
    args = [a for a in argv[2:] if a != SKIP_FLAG]
    print(f'[run] {R.name}: {step} -> {script.relative_to(ROOT).as_posix()} ({owner})', flush=True)
    if render_mode(step, args):
        if skip:
            print(f'[gate] storyboard lint SKIPPED ({SKIP_FLAG})', flush=True)
        elif gate(R):
            return 1
    cmd = ([PY, str(script)] if script.suffix == '.py' else ['node', str(script)]) + args
    return subprocess.run(cmd, cwd=R, env=env_for(R)).returncode


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
