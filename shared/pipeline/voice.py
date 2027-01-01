"""Narration -> ElevenLabs (Liam, eleven_v4) in ONE request -> engine-provided word timings.

Shared by every production; run it as: python shared/run.py Fen/<ad> voice [s22 | use:s22 | rebuild]

  python voice.py              first synthesis: writes work/raw-voice.{mp3,json} + work/tts-words.json
  python voice.py s22          extra seeded take -> work/takes/s22.{mp3,json} (the model is non-deterministic)
  python voice.py use:s22      promote a saved take (NO API call, needs no .env) and rebuild tts-words.json
  python voice.py rebuild      only rebuild tts-words.json from the current work/raw-voice.{mp3,json}

The API is refused when work/raw-voice.mp3 already exists, so credits are never spent by accident
(add --force to override). Narration syntax in work/narration.txt: blank line = new beat, '#' lines are
comments, '{spoken|display}' speaks one thing and shows another ({yüz yirmi|120})."""
import json
import re
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from reelpath import production_dir, require  # noqa: E402

R = production_dir()   # the production folder (shared/run.py sets REEL_PRODUCTION)
UNIT = re.compile(r'\{([^|}]+)\|([^}]+)\}|(\S+)')


def parse_narration(text):
    """Return (beats, units); every unit is one displayed caption word with its spoken words."""
    lines = [l for l in text.splitlines() if not l.startswith('#')]
    beats = [b for b in re.split(r'\n\s*\n', '\n'.join(lines).strip()) if b.strip()]
    units = []
    for bi, beat in enumerate(beats):
        for m in UNIT.finditer(beat.replace('\n', ' ')):
            if m.group(3):
                units.append(dict(beat=bi, spoken=[m.group(3)], display=m.group(3)))
            else:
                units.append(dict(beat=bi, spoken=m.group(1).split(), display=m.group(2)))
    return beats, units


BANNED_WORDS = {'her'}   # AGENTS.md -> "Ses": Liam bu sözcüğü Türkçe okuyamıyor, bu yüzden hiç kullanılmaz


def banned_words(units):
    """Banned words found in what is spoken OR shown ('{Heer|Her}' counts through its display). Checked BEFORE any ElevenLabs request."""
    hits = []   # one entry per offending unit (its displayed text)
    for u in units:
        toks = {t for w in list(u['spoken']) + [u['display']] for t in re.findall(r'\w+', w.casefold())}
        if toks & BANNED_WORDS:
            hits.append(u['display'])
    return hits


def spoken_text(units):
    """The exact string sent to TTS plus the character span of every spoken word."""
    text, spans = '', []
    for u in units:
        ws = []
        for w in u['spoken']:
            if text:
                text += ' '
            ws.append((len(text), len(text) + len(w)))
            text += w
        spans.append(ws)
    return text, spans


def words_from_alignment(units, text, spans, alignment):
    if ''.join(alignment['characters']) != text:
        raise ValueError('alignment text differs from the text that was sent; the take does not match narration.txt')
    st, en = alignment['character_start_times_seconds'], alignment['character_end_times_seconds']
    out = []
    for u, ws in zip(units, spans):
        a, b = ws[0][0], ws[-1][1] - 1
        while b > a and not text[b].isalnum():
            b -= 1
        out.append(dict(text=u['display'], spoken=' '.join(u['spoken']), beat=u['beat'],
                        start_ms=round(st[a] * 1000, 1), end_ms=round(en[b] * 1000, 1)))
    return out


def main(argv):
    from el import MODEL, VOICE_ID, VOICE_NAME, tts   # lazy: replaying a take needs no .env
    force = '--force' in argv
    args = [a for a in argv if not a.startswith('--')]
    mode = args[0] if args else None
    _, units = parse_narration((R / 'work/narration.txt').read_text(encoding='utf-8'))
    text, spans = spoken_text(units)
    (R / 'work/spoken.txt').write_text(text, encoding='utf-8')
    print(len(text), 'characters (ElevenLabs bills per character)')
    bad = banned_words(units) if (mode is None or (mode and not mode.startswith('use:') and mode != 'rebuild')) else []
    if bad:
        raise SystemExit('narration contains the banned word "her" (AGENTS.md -> Ses); rewrite it, no ElevenLabs request was made')
    raw_mp3, raw_json = R / 'work/raw-voice.mp3', R / 'work/raw-voice.json'
    if mode and mode.startswith('use:'):
        name = mode[4:]
        shutil.copy(R / f'work/takes/{name}.mp3', raw_mp3)
        shutil.copy(R / f'work/takes/{name}.json', raw_json)   # the alignment MUST travel with its audio
    elif mode and mode != 'rebuild':
        if not re.fullmatch(r's\d+', mode):
            raise SystemExit('take names look like s22 (seed 22)')
        (R / 'work/takes').mkdir(parents=True, exist_ok=True)
        tts(text, R / f'work/takes/{mode}.mp3', seed=int(mode[1:]))
        print('saved take', mode, '-> promote it with: voice.py use:' + mode)
        return
    elif mode is None:
        if raw_mp3.exists() and not force:
            raise SystemExit(f'{raw_mp3} exists: refusing to spend credits. Use "use:<take>", "rebuild" or --force.')
        tts(text, raw_mp3)
    alignment = json.loads(raw_json.read_text(encoding='utf-8'))
    words = words_from_alignment(units, text, spans, alignment)
    (R / 'work/tts-words.json').write_text(json.dumps(
        dict(voice=f'ElevenLabs {VOICE_NAME} {VOICE_ID}', model=MODEL, words=words), ensure_ascii=False, indent=1), encoding='utf-8')
    print('words', len(words), 'last end', words[-1]['end_ms'], 'ms')


if __name__ == '__main__':
    require(R)
    sys.path.insert(0, str(R))   # a production's own el.py (if it keeps one) wins over the shared one
    main(sys.argv[1:])
