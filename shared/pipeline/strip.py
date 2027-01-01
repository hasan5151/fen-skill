"""Consecutive-frame strips of the exported MP4 (a review aid, not a gate). Run it as:

  python shared/run.py Fen/<ad> strip                  opening + every cut of work/storyboard.json
                                                              -> output/review/strip_<nn>_<shot-id>.jpg
  python shared/run.py Fen/<ad> strip 12.3             2 s from 12.3 s at 15 fps -> output/review/strip_12.30s.jpg
  python shared/run.py Fen/<ad> strip 12.3 1 30        1 s from 12.3 s at 30 fps

`verify checks` writes the storyboard strips too. The work is done by the skill script make_strip.py (one copy for the
pipeline and for standalone use); this step only fills in the production's paths."""
import runpy
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from reelpath import SCRIPTS, production_dir, require  # noqa: E402

R = require(production_dir())
SCRIPT = SCRIPTS / 'make_strip.py'


def argv_for(args):
    mp4, review = str(R / 'output/reel.mp4'), str(R / 'output/review')
    if not args:
        return [mp4, '--storyboard', str(R / 'work/storyboard.json'), '--out-dir', review]
    at = float(args[0])
    extra = ['--dur', args[1]] if len(args) > 1 else []
    extra += ['--fps', args[2]] if len(args) > 2 else []
    return [mp4, '--at', f'{at}', '--out', str(R / f'output/review/strip_{at:.2f}s.jpg')] + extra


if __name__ == '__main__':
    sys.argv = ['make_strip'] + argv_for(sys.argv[1:])
    runpy.run_path(str(SCRIPT), run_name='__main__')
