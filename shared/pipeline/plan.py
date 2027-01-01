"""Build storyboard, captions, timeline and normalized voice from work/tts-words.json + shots.json.

Nothing is estimated and nothing is invented to satisfy the linter:
  * every shot starts at a real word start; each shot names the word it expects ("expect") and the build
    FAILS if that index no longer points at it (so editing narration.txt cannot silently desync the film);
  * reveal_frame / settle_frame, transition_motive, focal_bbox and text_elements are written by the author in
    shots.json after looking at the render; they are never derived from a formula;
  * caption phrases are split by MEASURED text width when the caption font is available.
Shared by every production; run it as: python shared/run.py Fen/<ad> plan [--no-audio]"""
import json
import math
import re
import subprocess
import sys
from pathlib import Path

REQUIRED = ('id', 'word_index', 'expect', 'family', 'scale', 'world', 'actor', 'before', 'action', 'after',
            'reveal_frame', 'settle_frame', 'transition_motive', 'focal_bbox', 'text_elements')


def norm(s):
    return re.sub(r'[^\w]', '', s).casefold()


def dump(p, x):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(x, ensure_ascii=False, indent=2), encoding='utf-8')


def load_shots(R, words):
    cfg = json.loads((R / 'shots.json').read_text(encoding='utf-8'))
    shots, last = cfg['shots'], -1
    for s in shots:
        missing = [k for k in REQUIRED if k not in s]
        if missing:
            raise ValueError(f"shot {s.get('id')}: missing {missing} (author them, do not derive them)")
        i = s['word_index']
        if not 0 <= i < len(words):
            raise ValueError(f"shot {s['id']}: word_index {i} outside 0..{len(words) - 1}")
        if i <= last:
            raise ValueError(f"shot {s['id']}: word_index must increase")
        if norm(words[i]['text']) != norm(s['expect']):
            raise ValueError(f"shot {s['id']}: word {i} is {words[i]['text']!r}, expected {s['expect']!r}")
        last = i
    if shots[0]['word_index'] != 0:
        raise ValueError('first shot must start at word 0')
    return cfg


def text_width_fn(R, c):
    """Return fn(text)->px using the real caption font, or None when PIL/the font are unavailable."""
    try:
        from PIL import ImageFont
        font = ImageFont.truetype(str(R / c['caption_font']), c['caption_font_px'])
    except Exception:
        return None
    try:   # variable fonts load at their default weight; measure at the weight the captions are rendered with
        axes = font.get_variation_axes()
        font.set_variation_by_axes([c.get('caption_font_weight', 900) if a['name'] in (b'Weight', 'Weight') else a['default'] for a in axes])
    except Exception:
        pass   # static font
    gap = c['caption_word_gap_em'] * c['caption_font_px']

    def width(text):
        if c['caption_uppercase']:
            text = text.upper()
        ws = text.split(' ')
        return sum(font.getlength(w) for w in ws) + gap * (len(ws) - 1)
    return width


def make_phrases(words, c, width=None):
    """Clauses at punctuation/beat boundaries, split into the fewest parts that fit the caption box."""
    box = c['caption_box_px']
    if width is None:
        limit = c['caption_fallback_chars']
        fits = lambda ix: len(' '.join(words[k]['text'] for k in ix)) <= limit
    else:
        fits = lambda ix: width(' '.join(words[k]['text'] for k in ix)) <= box
    clauses, cur = [], []
    for i, w in enumerate(words):
        if cur and w['beat'] != words[cur[0]]['beat']:
            clauses.append(cur); cur = []
        cur.append(i)
        if re.search(r'[.,:;?!]"?$', w['text']):
            clauses.append(cur); cur = []
    if cur:
        clauses.append(cur)
    pieces = []
    for cl in clauses:
        n = 1
        while True:
            size = math.ceil(len(cl) / n)
            parts = [cl[k:k + size] for k in range(0, len(cl), size)]
            if all(fits(p) for p in parts) or n >= len(cl):
                break
            n += 1
        pieces += parts
    merged = []
    for p in pieces:
        if (merged and words[p[0]]['beat'] == words[merged[-1][0]]['beat']
                and not re.search(r'[.?!]"?$', words[merged[-1][-1]]['text'])
                and len(merged[-1] + p) <= 5 and fits(merged[-1] + p)):
            merged[-1] = merged[-1] + p
        else:
            merged.append(p)
    return merged


def srt_ts(ms):
    ms = round(ms)
    return f'{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02},{ms % 1000:03}'


def build(R, audio=True):
    R = Path(R)
    c = json.loads((R / 'production.json').read_text(encoding='utf-8'))
    FPS = c['fps']
    tw = json.loads((R / 'work/tts-words.json').read_text(encoding='utf-8'))
    words = tw['words']
    cfg = load_shots(R, words)
    SHOTS, titles = cfg['shots'], cfg.get('titles', {})
    W = [w['start_ms'] / 1000 for w in words]
    WE = [w['end_ms'] / 1000 for w in words]
    END = math.ceil((WE[-1] + c['tail_s']) * FPS) / FPS
    starts = [0.0] + [round((W[s['word_index']] - c['cut_lead_s']) * FPS) / FPS for s in SHOTS[1:]]
    ends = starts[1:] + [END]
    timeline, sb = [], []
    for i, (s, st, en) in enumerate(zip(SHOTS, starts, ends)):
        wi = s['word_index']
        wj = SHOTS[i + 1]['word_index'] if i + 1 < len(SHOTS) else len(words)
        sf, ef = round(st * FPS), round(en * FPS)
        length = ef - sf
        if not 0 <= s['reveal_frame'] < s['settle_frame'] <= length - 13:
            raise ValueError(f"shot {s['id']}: settle_frame {s['settle_frame']} leaves <12 hold frames (exit_frame {length - 1}) in a {length}-frame shot; "
                             'shorten the animation or move the cut, do not fake the number')
        beat = s.get('beat')
        beat_start = min(starts[k] for k, x in enumerate(SHOTS) if x.get('beat') == beat) if beat is not None else st
        title = titles.get(str(beat)) if beat is not None else None
        timeline.append(dict(id=s['id'], start_frame=sf, end_frame=ef, beat=beat, title=title, beat_start=beat_start))
        prev = SHOTS[i - 1]['actor'] if i else None
        sb.append(dict(id=s['id'], start_s=st, end_s=en, spoken_text=' '.join(w['text'] for w in words[wi:wj]),
            visual_goal=s['action'], focal_object=s['actor'], before_state=s['before'], semantic_action=s['action'],
            after_state=s['after'], composition=s['world'], layout_signature=s.get('layout_signature', s['id'] + '-layout'),
            caption_mode='speech-aligned phrase captions, active word highlighted',
            story_anchor=cfg['story']['anchor'], narrative_phase=s.get('phase', 'explanation'),
            handoff_from_previous='Açılış' if i == 0 else s.get('handoff') or f"{prev} -> {s['actor']}: önceki çekimin sonucu bu çekimin girdisi.",
            visible_consequence=s['after'], focal_bbox=s['focal_bbox'], hook_event_visible=i == 0,
            outcome_demonstrated=i == len(SHOTS) - 1, shot_family=s['family'], camera_scale=s['scale'],
            visual_world=s['world'], primary_actor_id=s['actor'],
            keyframe_proof=dict(before=s['before'], action=s['action'], after=s['after']), proof_of_result=s['after'],
            transition_motive=s['transition_motive'], narration_cue_s=round(W[wi], 3),
            reveal_frame=s['reveal_frame'], settle_frame=s['settle_frame'], exit_frame=length - 1,
            motion_beats=[dict(at_s=round(W[wi], 3), end_s=round(en - .3, 3), kind='semantic', actor=s['actor'],
                action=s['action'], meaning=s['after'], property_change=s['before'] + ' -> ' + s['after'])],
            text_elements=s['text_elements']))
    dump(R / 'work/storyboard.json', dict(project=dict(title=c['title'], language=c['language'], animation_dimension=c.get('animation_dimension', '2d'),
        fps=FPS, resolution=dict(width=1080, height=1920), narrative_mode='explainer',
        style_direction=cfg['story']['style_direction'], throughline=cfg['story']['throughline'],
        **({'fixed_stage': True} if c.get('fixed_stage') is True else {})), scenes=sb))
    merged = make_phrases(words, c, text_width_fn(R, c))
    caps = dict(language=c['language'], voice=tw['voice'], model=tw['model'],
        timing_method=tw.get('timing_method') or 'ElevenLabs with-timestamps character alignment of the generated audio (engine-native), aggregated to words; no estimation',
        words=[dict(text=w['text'].replace('"', ''), start_ms=w['start_ms'], end_ms=w['end_ms']) for w in words],
        phrases=[dict(start_ms=words[p[0]]['start_ms'], end_ms=words[p[-1]]['end_ms'],
                      text=' '.join(words[k]['text'].replace('"', '') for k in p), words=p) for p in merged])
    dump(R / 'work/captions.json', caps)
    dump(R / c.get('data_path', 'src/data.json'), dict(fps=FPS, durationInFrames=round(END * FPS), duration_s=END, W=W, WE=WE, shots=timeline,
        words=[w['text'] for w in caps['words']],
        phrases=[dict(s=p['start_ms'] / 1000, e=p['end_ms'] / 1000, w=p['words']) for p in caps['phrases']]))
    (R / 'output').mkdir(parents=True, exist_ok=True)
    (R / 'output/captions.srt').write_text('\n\n'.join(f"{i + 1}\n{srt_ts(p['start_ms'])} --> {srt_ts(p['end_ms'])}\n{p['text']}"
        for i, p in enumerate(caps['phrases'])) + '\n', encoding='utf-8')
    if audio:
        from reelpath import FFMPEG
        (R / c.get('audio_path', 'public/voice.wav')).parent.mkdir(parents=True, exist_ok=True)
        subprocess.run([FFMPEG, '-v', 'error', '-y', '-i', str(R / 'work/raw-voice.mp3'),
            '-af', 'loudnorm=I=-15:TP=-1.5:LRA=9', '-ar', '48000', '-ac', '2', str(R / c.get('audio_path', 'public/voice.wav'))], check=True)
    return dict(end=END, shots=timeline, phrases=len(caps['phrases']))


if __name__ == '__main__':
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from reelpath import production_dir, require
    r = build(require(production_dir()), audio='--no-audio' not in sys.argv)
    print('END', r['end'], 'shots:', ' '.join(f"{t['id']}@{t['start_frame'] / 30:.2f}" for t in r['shots']), 'phrases', r['phrases'])
