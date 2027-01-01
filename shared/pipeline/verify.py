"""Quality gates for the exported MP4. The process exit code is NON-ZERO when any gate fails or cannot run.

Shared by every production; run it as: python shared/run.py Fen/<ad> verify [checks|asr]

  python verify.py checks            storyboard v4 lint, render, audio (silences + exported loudness), motion, scene sheets,
                                     consecutive-frame strips at every cut, editorial review
  python verify.py checks --skip-editorial   draft iterations only; the gate stays UNMET and is reported as such
  python verify.py asr               independent Whisper pass over the exported audio vs captions (offline model)

Gate (h) of the skill needs output/review/editorial.json written by a person who watched and listened;
this script never creates it."""
import json
import os
import re
import runpy
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from reelpath import MODELS, SCRIPTS, production_dir, require, tool_path  # noqa: E402

R = production_dir()   # the production folder (shared/run.py sets REEL_PRODUCTION)
os.environ['PATH'] = tool_path(os.environ['PATH'])
sys.path.insert(0, str(SCRIPTS))


def run_gate(name, args):
    print('\n##', name, flush=True)
    sys.argv = [name] + args
    try:
        runpy.run_module(name, run_name='__main__')
    except SystemExit as e:
        if e.code not in (None, 0):
            print('FAIL', name, 'exit', e.code)
            return False
    except Exception as e:  # a crashing gate is a failed gate
        print('FAIL', name, 'crashed:', repr(e))
        return False
    return True


def checks(skip_editorial):
    mp4 = R / 'output/reel.mp4'
    cfg = json.loads((R / 'production.json').read_text(encoding='utf-8'))
    dur = json.loads((R / cfg.get('data_path', 'src/data.json')).read_text(encoding='utf-8'))['duration_s']
    gates = [('validate_storyboard_v4', [str(R / 'work/storyboard.json')]),
             ('validate_render', [str(mp4), '--captions', str(R / 'work/captions.json'), '--duration', str(dur)]),
             ('audit_audio', [str(mp4)]), ('audit_motion', [str(mp4)]),
             ('make_scene_review', [str(mp4), '--storyboard', str(R / 'work/storyboard.json'), '--out-dir', str(R / 'output/review')]),
             ('make_strip', [str(mp4), '--storyboard', str(R / 'work/storyboard.json'), '--out-dir', str(R / 'output/review')])]
    failed = [n for n, a in gates if not run_gate(n, a)]
    editorial = R / 'output/review/editorial.json'
    if editorial.exists():
        if not run_gate('validate_editorial_review', [str(editorial), '--video', str(mp4)]):
            failed.append('validate_editorial_review')
    else:
        print('\n## editorial review: NOT RUN (no output/review/editorial.json) -> release gate (h) UNMET')
        if not skip_editorial:
            failed.append('editorial-review-missing')
    print('\nRESULT:', 'PASS' if not failed else 'FAIL ' + ', '.join(failed))
    return 1 if failed else 0


def asr():
    import numpy as np
    from faster_whisper import WhisperModel
    pcm = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(R / 'output/reel.mp4'), '-vn', '-ac', '1', '-ar', '16000', '-f', 's16le', '-'],
                         capture_output=True, check=True).stdout
    audio = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768
    model = WhisperModel('small', device='cpu', compute_type='int8', download_root=str(MODELS), local_files_only=True)
    segs, _ = model.transcribe(audio, language='tr', beam_size=5, word_timestamps=True)
    heard = [dict(text=w.word.strip(), start=w.start, end=w.end) for s in segs for w in s.words]
    caps = json.loads((R / 'work/captions.json').read_text(encoding='utf-8'))['words']
    norm = lambda s: re.sub(r'[^\w]', '', s.lower())
    j, diffs = 0, []
    for c in caps:
        for k in range(j, min(j + 6, len(heard))):
            if norm(heard[k]['text']) == norm(c['text']) and norm(c['text']):
                diffs.append(heard[k]['start'] - c['start_ms'] / 1000); j = k + 1; break
    if not diffs:
        print('FAIL: no caption word matched the ASR transcript'); return 1
    d = np.array(diffs)
    print(f'ASR words {len(heard)}; matched {len(d)}/{len(caps)}; median offset {np.median(d) * 1000:.0f} ms, '
          f'p90 |off| {np.percentile(abs(d), 90) * 1000:.0f} ms, max {abs(d).max() * 1000:.0f} ms')
    (R / 'work/qa').mkdir(parents=True, exist_ok=True)
    (R / 'work/qa/exported-asr.json').write_text(json.dumps(heard, ensure_ascii=False, indent=1), encoding='utf-8')
    print(' '.join(w['text'] for w in heard))
    return 0 if len(d) / len(caps) >= 0.8 else 1


if __name__ == '__main__':
    require(R)
    mode = next((a for a in sys.argv[1:] if not a.startswith('--')), 'checks')
    sys.exit(asr() if mode == 'asr' else checks('--skip-editorial' in sys.argv))
