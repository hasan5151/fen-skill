"""Re-time work/tts-words.json from the AUDIO itself. No API call, no credits.

Why this exists: the eleven_v4 "with-timestamps" character alignment can run 0.2-1.0 s EARLY against the audio it
came with. Two independent measurements agree on that: the RMS pauses of
work/raw-voice.mp3 and offline Whisper word timestamps. Captions built from the engine alignment would run ahead of
the voice, so the word times are rebuilt here from the sound:

  1. offline faster-whisper (small) transcribes work/raw-voice.mp3 freely; every narration word must be found in
     that transcript (this also proves the words were really spoken);
  2. the exact narration text is FORCE-ALIGNED to the audio with the same model's cross-attention DTW
     (two chunks under 30 s, cut inside a measured pause);
  3. word edges next to a measured pause (RMS envelope, 10 ms hops) are snapped to the pause edges.

Precision: pause-adjacent edges are measured (about +-20 ms); the other word starts carry DTW precision. The printed
"forced vs free transcript" figures show how far the two passes disagree.

Shared by every production; run it as: python shared/run.py Fen/<ad> align
  python align.py     rewrites work/tts-words.json; the engine version is kept as work/tts-words.elevenlabs.json"""
import json
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from reelpath import FFMPEG, MODELS, production_dir, require  # noqa: E402

R = production_dir()   # the production folder (shared/run.py sets REEL_PRODUCTION)
sys.path.insert(0, str(R))   # a production's own voice.py (if it keeps one) wins over the shared one
from voice import parse_narration  # noqa: E402

SIL_DB_BELOW_PEAK = 38     # a 10 ms hop is "silent" when this far under the loudest hop
SIL_MIN_S = 0.15
SNAP_MAX_S = 0.9           # a pause is only used when a word boundary lies this close to it
CHUNK_MAX_S = 29.0         # Whisper sees 30 s at a time


def norm(s):
    return re.sub(r'[^\w]', '', s).casefold()


def lev(a, b):
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


def cost(us, ts):
    a, b = norm(''.join(us)), norm(''.join(ts))
    if len(us) == len(ts) == 1 and re.search(r'\d', a + b):   # "altı" heard as "6": spelling cannot be compared
        return 0.5
    return lev(a, b) / max(len(a), len(b), 1)


def match(units, toks):
    """Monotonic alignment of narration units to free-transcript words. Returns [(unit indices, token indices)]."""
    n, m, INF = len(units), len(toks), 1e9
    best = [[INF] * (m + 1) for _ in range(n + 1)]
    back = [[None] * (m + 1) for _ in range(n + 1)]
    best[0][0] = 0
    for i in range(n + 1):
        for j in range(m + 1):
            if best[i][j] >= INF:
                continue
            for du, dt, extra in ((1, 1, 0), (2, 1, 0.6), (1, 2, 0.6)):
                if i + du <= n and j + dt <= m:
                    c = best[i][j] + extra + cost([' '.join(u['spoken']) for u in units[i:i + du]], [t['text'] for t in toks[j:j + dt]])
                    if c < best[i + du][j + dt]:
                        best[i + du][j + dt] = c
                        back[i + du][j + dt] = (du, dt)
    if best[n][m] >= INF:
        raise SystemExit(f'cannot match {n} narration units to {m} transcript words; listen to the take')
    out, i, j = [], n, m
    while i or j:
        du, dt = back[i][j]
        out.append((list(range(i - du, i)), list(range(j - dt, j))))
        i, j = i - du, j - dt
    return out[::-1]


def pauses(audio, sr=16000):
    import numpy as np
    hop = sr // 100
    n = len(audio) // hop
    rms = np.sqrt((audio[:n * hop].reshape(n, hop) ** 2).mean(1))
    db = 20 * np.log10(rms + 1e-6)
    quiet = db < db.max() - SIL_DB_BELOW_PEAK
    runs, i = [], 0
    while i < n:
        if quiet[i]:
            j = i
            while j < n and quiet[j]:
                j += 1
            if (j - i) / 100 >= SIL_MIN_S and i > 0 and j < n:
                runs.append((i / 100, j / 100))
            i = j
        else:
            i += 1
    return runs, n / 100


def boundary(st, en, s, e):
    """Index k of the word that starts after the pause (s, e), or None when no word boundary is near it."""
    k = min(range(1, len(st)), key=lambda k: abs(st[k] - e) + abs(en[k - 1] - s))
    return k if abs(st[k] - e) + abs(en[k - 1] - s) <= SNAP_MAX_S else None


def forced(model, audio, a, b, words):
    """Force-align the given spoken words to audio[a:b]. Returns [(start, end)] per word, in seconds of the whole file."""
    from faster_whisper.audio import pad_or_trim
    from faster_whisper.tokenizer import Tokenizer
    tok = Tokenizer(model.hf_tokenizer, model.model.is_multilingual, task='transcribe', language='tr')
    feats = model.feature_extractor(audio[int(a * 16000):int(b * 16000)])
    res = model.find_alignment(tok, [tok.encode(' ' + ' '.join(words))], model.encode(pad_or_trim(feats)), feats.shape[-1])[0]
    pieces = [(norm(r['word']), r['start'] + a, r['end'] + a) for r in res if norm(r['word'])]
    out, pi = [], 0
    for w in words:                # glue the tokenizer's pieces back onto the narration words
        need, got, s, e = norm(w), '', None, None
        while got != need:
            if pi >= len(pieces) or not need.startswith(got + pieces[pi][0]):
                raise SystemExit(f'forced alignment does not spell {w!r} (have {got!r})')
            got += pieces[pi][0]
            s = pieces[pi][1] if s is None else s
            e = pieces[pi][2]
            pi += 1
        out.append((s, e))
    for i, (s, e) in enumerate(out):     # a punctuation-only unit (",") has no sound: park it on its neighbour's edge
        if s is None:
            prev_end = next((out[j][1] for j in range(i - 1, -1, -1) if out[j][1] is not None), None)
            nxt_start = next((out[j][0] for j in range(i + 1, len(out)) if out[j][0] is not None), None)
            t = prev_end if prev_end is not None else nxt_start
            out[i] = (t, t)
    return out


def main():
    import numpy as np
    from faster_whisper import WhisperModel
    _, units = parse_narration((R / 'work/narration.txt').read_text(encoding='utf-8'))
    keep = R / 'work/tts-words.elevenlabs.json'
    if not keep.exists():
        cur = json.loads((R / 'work/tts-words.json').read_text(encoding='utf-8'))
        if cur.get('timing_method'):
            raise SystemExit('work/tts-words.json is already re-timed and the engine version is missing; run voice.py rebuild first')
        keep.write_text(json.dumps(cur, ensure_ascii=False, indent=1), encoding='utf-8')
    engine = json.loads(keep.read_text(encoding='utf-8'))
    pcm = subprocess.run([FFMPEG, '-v', 'error', '-i', str(R / 'work/raw-voice.mp3'),
                          '-vn', '-ac', '1', '-ar', '16000', '-f', 's16le', '-'], capture_output=True, check=True).stdout
    audio = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768
    runs, total = pauses(audio)
    model = WhisperModel('small', device='cpu', compute_type='int8', download_root=str(MODELS), local_files_only=True)

    # pass 1: free transcript (independent of the narration text)
    segs, _ = model.transcribe(audio, language='tr', beam_size=5, word_timestamps=True)
    toks = [dict(text=w.word.strip(), start=float(w.start), end=float(w.end)) for s in segs for w in s.words]
    n = len(units)
    st1, en1, heard = [0.0] * n, [0.0] * n, [''] * n
    for us, ts in match(units, toks):
        a, b = toks[ts[0]]['start'], toks[ts[-1]]['end']
        said = ' '.join(toks[t]['text'] for t in ts)
        for q, u in enumerate(us):       # a joined word is split evenly; pass 1 is only a cross-check
            st1[u], en1[u] = a + (b - a) * q / len(us), a + (b - a) * (q + 1) / len(us)
            if norm(' '.join(' '.join(units[x]['spoken']) for x in us)) != norm(said):
                heard[u] = 'transcript: ' + said

    # pass 2: forced alignment of the exact text, in chunks cut inside a measured pause
    cuts = [0]                           # unit index where each chunk starts
    edges = [0.0]
    while total - edges[-1] > CHUNK_MAX_S:
        cands = [(s, e, boundary(st1, en1, s, e)) for s, e in runs if edges[-1] + 5 < s and e - edges[-1] <= CHUNK_MAX_S]
        cands = [c for c in cands if c[2] is not None and c[2] > cuts[-1]]
        if not cands:
            raise SystemExit('no measured pause to cut the audio into <30 s chunks')
        s, e, k = cands[-1]              # the last usable pause: fewest chunks
        cuts.append(k)
        edges.append((s + e) / 2)
    edges.append(total)
    st, en = [0.0] * n, [0.0] * n
    for c, k0 in enumerate(cuts):
        k1 = cuts[c + 1] if c + 1 < len(cuts) else n
        spoken = [w for u in units[k0:k1] for w in u['spoken']]
        times = forced(model, audio, edges[c], edges[c + 1], spoken)
        p = 0
        for k in range(k0, k1):
            m = len(units[k]['spoken'])
            st[k], en[k] = times[p][0], times[p + m - 1][1]
            p += m
    raw = np.array(st)
    snapped = 0
    for s, e in runs:
        k = boundary(st, en, s, e)
        if k is not None:
            en[k - 1], st[k] = s, e
            snapped += 1
    for k in range(n):                   # monotonic timeline, no empty word
        if k and st[k] < en[k - 1]:
            en[k - 1] = st[k]
        en[k] = max(en[k], st[k] + 0.05)
    words = [dict(text=u['display'], spoken=' '.join(u['spoken']), beat=u['beat'], start_ms=round(st[k] * 1000, 1), end_ms=round(en[k] * 1000, 1))
             for k, u in enumerate(units)]
    eng = np.array([w['start_ms'] for w in engine['words']]) / 1000 - np.array(st)
    two = np.abs(raw - np.array(st1))
    out = dict(voice=engine['voice'], model=engine['model'],
               timing_method='Forced alignment of the narration text to the generated audio (offline faster-whisper small, cross-attention DTW), '
                             'word edges next to measured RMS pauses snapped to the pause; cross-checked against a free Whisper transcript '
                             f'(word starts differ by median {np.median(two) * 1000:.0f} ms, p90 {np.percentile(two, 90) * 1000:.0f} ms). '
                             f'The ElevenLabs with-timestamps alignment of this take was rejected: it runs {-np.median(eng):.2f} s early (median) against the audio.',
               words=words)
    (R / 'work/tts-words.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
    print(f'audio {total:.2f} s; narration units {n}; transcript words {len(toks)}; pauses {len(runs)} (snapped {snapped}); chunks {len(cuts)} cut at {[round(x, 2) for x in edges[1:-1]]}')
    print(f'forced vs free transcript (word starts): median {np.median(two) * 1000:.0f} ms, p90 {np.percentile(two, 90) * 1000:.0f} ms, max {two.max() * 1000:.0f} ms')
    print(f'engine alignment minus audio alignment: median {np.median(eng) * 1000:.0f} ms, min {eng.min() * 1000:.0f} ms, max {eng.max() * 1000:.0f} ms')
    for k, w in enumerate(words):
        print(f"{k:3} {w['start_ms'] / 1000:6.2f} {w['end_ms'] / 1000:6.2f}  {w['text']:<16} {heard[k]}")


if __name__ == '__main__':
    require(R)
    main()
