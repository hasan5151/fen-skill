"""Hoca + Selin konuşması -> iki ses, tek anlatım (skill: .claude/skills/hoca-selin). `voice` adımının yerine geçer.

  python shared/run.py <üretim> diyalog              eksik kayıtları ister (KREDİ!), sonra birleştirir
  python shared/run.py <üretim> diyalog say          yalnızca karakter sayısı ve satırlar; API'ye gitmez
  python shared/run.py <üretim> diyalog hoca:s22     o kişi için ek tohumlu çekim -> work/ses/hoca-s22.{mp3,json}
  python shared/run.py <üretim> diyalog use:hoca-s22 kayıtlı çekimi seçer (API yok) ve yeniden birleştirir

Ses kararı: Hoca = Liam, Selin = Jessica; YALNIZCA Hoca + Selin videolarında. Diğer bütün videolar `voice` ile
yalnızca Liam'dır ve el.py bu yüzden ses parametresi almaz; burada kimlik istek süresince ayarlanıp geri alınır.

work/narration.txt: bir replik = bir blok (boş satırla ayrılır), ilk satırı konuşanı söyler:
  #hoca                 ya da  #selin bosluk=1.2     (bosluk = replikten önceki sessizlik, saniye)
  {On newton|10 N} kuvvet, {iki kilogramlık|2 kg'lık} cismi nasıl hızlandırır?
`# ` (diyez + boşluk) ile başlayan satırlar serbest yorumdur. Kalan sözdizimi voice.py ile aynıdır.

Kişi başına TEK istek atılır (work/ses/hoca.mp3, selin.mp3; dosya varsa istek atılmaz). Kayıt, replikler arasındaki gerçek sessizlikten
kesilir: çevrimdışı Whisper dökümü metinle harf harf hizalanır, sınır oradaki en uzun duraktır. Çıktı voice.py'nin çıktısıyla aynıdır
(work/raw-voice.mp3 + work/tts-words.json), ek olarak src/diyalog.json (konuşan + kelime aralığı). `align` da burada çalışır ve kelime
zamanları repliğin gerçek sınırları içinde tutulur; ayrıca `align` çalıştırma. Sonra: plan, mouth."""
import json
import re
import shutil
import subprocess
import sys
import wave
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from reelpath import FFMPEG, MODELS, production_dir, require  # noqa: E402
from voice import banned_words, parse_narration, spoken_text, words_from_alignment  # noqa: E402

KISI = {'hoca': ('Liam', 'TX3LPaxmHKxFdv7VOQHJ'), 'selin': ('Jessica', 'cgSgspJ2msm6clMCkdW9')}
BAS, KISI_DEGISIR, AYNI_KISI, SON = 0.12, 0.24, 0.30, 0.25     # varsayılan sessizlikler (sn)
SR = 44100


# ---------- metin ----------
def replikler(text):
    """[(kim, bosluk ya da None)] — parse_narration'ın beat sırasıyla aynı sırada."""
    out = []
    for blok in re.split(r'\n\s*\n', text):
        ls = blok.splitlines()
        if not any(l.strip() and not l.startswith('#') for l in ls):
            continue
        isaret = [m for m in (re.match(r'#(\w+)(?:\s+bosluk=([\d.]+))?\s*$', l) for l in ls) if m]
        if len(isaret) != 1 or isaret[0].group(1) not in KISI:
            raise SystemExit(f'replikte tek bir konuşan satırı olmalı (#hoca ya da #selin): {blok.strip()[:70]!r}')
        out.append((isaret[0].group(1), float(isaret[0].group(2)) if isaret[0].group(2) else None))
    return out


BIR = ['', 'bir', 'iki', 'üç', 'dört', 'beş', 'altı', 'yedi', 'sekiz', 'dokuz']
ON = ['', 'on', 'yirmi', 'otuz', 'kırk', 'elli', 'altmış', 'yetmiş', 'seksen', 'doksan']


def sayi(n):
    if n == 0:
        return 'sıfır'
    s = ''
    if n >= 1000:
        s, n = (sayi(n // 1000) if n >= 2000 else '') + 'bin', n % 1000
    if n >= 100:
        s, n = s + (BIR[n // 100] if n >= 200 else '') + 'yüz', n % 100
    return s + ON[n // 10] + BIR[n % 10]


def harfler(s):
    """Karşılaştırma biçimi: küçük harf, yalnızca harfler, sayılar yazıyla (Whisper 'kök 12' yazar, metin 'kök on iki')."""
    s = s.replace('İ', 'i').replace('I', 'ı').lower().replace('√', ' kök ')
    s = re.sub(r'(\d+)[.,](\d+)', lambda m: f'{sayi(int(m[1]))}virgül{sayi(int(m[2]))}', s)
    s = re.sub(r'^\s*[.,](?=\d)', 'virgül', s)                      # Whisper '0' + ',9' diye bölebilir
    s = re.sub(r'\d+', lambda m: sayi(int(m[0])), s)
    return re.sub(r'[\W_]', '', s)


# ---------- ses ----------
def coz(path, sr):
    import numpy as np
    pcm = subprocess.run([FFMPEG, '-v', 'error', '-i', str(path), '-vn', '-ac', '1', '-ar', str(sr), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(pcm, np.float32).copy()


def sessizler(a, sr=16000, alt=38, en_az=0.10):
    """[(başlangıç, bitiş)] sessiz bölümler, baştaki ve sondaki dahil; 10 ms adım, en yüksek adımın `alt` dB altı."""
    import numpy as np
    h = sr // 100
    n = len(a) // h
    db = 20 * np.log10(np.sqrt((a[:n * h].reshape(n, h) ** 2).mean(1)) + 1e-6)
    q = np.concatenate([[False], db < db.max() - alt, [False]])
    d = np.flatnonzero(q[1:] != q[:-1])
    return [(s / 100, e / 100) for s, e in zip(d[::2], d[1::2]) if (e - s) / 100 >= en_az], n / 100


def hizala(metin, duyulan):
    """Levenshtein geri izi: metnin harf indeksi -> duyulanın harf indeksi (eşleşmeyen: None)."""
    n, m = len(metin), len(duyulan)
    D = [list(range(m + 1))]
    for i in range(1, n + 1):
        on, c, row = D[-1], metin[i - 1], [i]
        for j in range(1, m + 1):
            row.append(min(on[j] + 1, row[-1] + 1, on[j - 1] + (c != duyulan[j - 1])))
        D.append(row)
    out, i, j = [None] * n, n, m
    while i and j:
        if D[i][j] == D[i - 1][j - 1] + (metin[i - 1] != duyulan[j - 1]):
            if metin[i - 1] == duyulan[j - 1]:
                out[i - 1] = j - 1
            i, j = i - 1, j - 1
        elif D[i][j] == D[i - 1][j] + 1:
            i -= 1
        else:
            j -= 1
    return out


def sinirlar(satirlar, toks, sus, toplam):
    """Bir kişinin kaydındaki repliklerin [başlangıç, bitiş] saniyeleri + duyulma oranı. satirlar: söylenen metinler;
    toks: [(metin, başlangıç, bitiş)] serbest döküm; sus: sessizler()."""
    duy, zaman = '', []
    for t, s, e in toks:
        h = harfler(t)
        zaman += [s + (e - s) * (k + .5) / len(h) for k in range(len(h))]
        duy += h
    dilim = [harfler(s) for s in satirlar]
    esl = hizala(''.join(dilim), duy)
    p, yer, oran = 0, [], []
    for d in dilim:
        ix = [x for x in esl[p:p + len(d)] if x is not None]
        p += len(d)
        if len(ix) < max(1, .4 * len(d)):
            raise SystemExit(f'kayıtta bu replik bulunamadı (duyulan: {duy[:120]}…): {d!r}')
        yer.append((zaman[ix[0]], zaman[ix[-1]]))
        oran.append(len(ix) / len(d))
    kes = []
    for k in range(len(dilim) - 1):
        a, b = yer[k][1], yer[k + 1][0]
        ad = [(e - s - .5 * max(0, a - e, s - b), s, e) for s, e in sus if e > a - .5 and s < b + .5 and s > 0 and e < toplam]
        if not ad:
            raise SystemExit(f'{k + 1}. ve {k + 2}. replik arasında ({a:.2f}-{b:.2f} sn) kesilecek sessizlik yok; başka çekim gerekebilir')
        kes.append(max(ad)[1:])
    bas = next((e for s, e in sus if s == 0), 0.0)
    son = next((s for s, e in sus if e >= toplam - .011), toplam)
    ic = [(bas, bas)] + kes + [(son, son)]
    # kesim: konuşmanın 50 ms öncesi, 100 ms sonrası; durağın ortasını aşmaz
    return [(max(ic[k][1] - .05, (ic[k][0] + ic[k][1]) / 2 if k else 0.0), min(ic[k + 1][0] + .10, (ic[k + 1][0] + ic[k + 1][1]) / 2 if k + 1 < len(ic) - 1 else toplam), oran[k])
            for k in range(len(dilim))]


def sikistir(words, dizi):
    """Kelime zamanlarını repliğin gerçek sınırlarına çeker (align baştaki ve sondaki sessizliği durak saymaz)."""
    for r in dizi:
        a, b = r['a'] * 1000 + 40, r['b'] * 1000 - 60
        for w in words[r['ilk']:r['son'] + 1]:
            w['start_ms'] = round(min(max(w['start_ms'], a), b - 50), 1)
            w['end_ms'] = round(min(max(w['end_ms'], w['start_ms'] + 50), b), 1)


def kayit(kim, metin, out, seed=None):
    import el
    eski = el.VOICE_ID, el.VOICE_NAME
    el.VOICE_NAME, el.VOICE_ID = KISI[kim]
    try:
        el.tts(metin, out, seed=seed)
    finally:
        el.VOICE_ID, el.VOICE_NAME = eski


def main(argv):
    import numpy as np
    R = require(production_dir())
    metin = (R / 'work/narration.txt').read_text(encoding='utf-8')
    beats, units = parse_narration(metin)
    rep = replikler(metin)
    if len(rep) != len(beats):
        raise SystemExit(f'{len(beats)} replik var ama {len(rep)} konuşan satırı bulundu')
    if re.search(r'\}[,.:;?!]', re.sub(r'(?m)^#.*$', '', metin)):
        raise SystemExit('süslü parantezden hemen sonra noktalama var; noktalamayı parantezin içine al (istek atılmadı)')
    if banned_words(units):
        raise SystemExit('anlatımda yasak "her" sözcüğü var (AGENTS.md); istek atılmadı')
    kisiler = [k for k in KISI if any(r[0] == k for r in rep)]
    satir = {k: [i for i, r in enumerate(rep) if r[0] == k] for k in kisiler}
    soz = [' '.join(w for u in units if u['beat'] == i for w in u['spoken']) for i in range(len(beats))]
    tam = {k: '\n\n'.join(soz[i] for i in satir[k]) for k in kisiler}
    for k in kisiler:
        print(f'{k} ({KISI[k][0]}): {len(satir[k])} replik, {len(tam[k])} karakter')
    ses = R / 'work/ses'
    ses.mkdir(parents=True, exist_ok=True)
    mod = argv[0] if argv else ''
    if mod == 'say':
        return
    if m := re.fullmatch(r'(\w+):s(\d+)', mod):
        kayit(m[1], tam[m[1]], ses / f'{m[1]}-s{m[2]}.mp3', seed=int(m[2]))
        print(f'çekim kaydedildi; seçmek için: diyalog use:{m[1]}-s{m[2]}')
        return
    if m := re.fullmatch(r'use:(\w+)-(s\d+)', mod):
        for x in ('mp3', 'json'):
            shutil.copy(ses / f'{m[1]}-{m[2]}.{x}', ses / f'{m[1]}.{x}')
    elif mod:
        raise SystemExit(__doc__)
    for k in kisiler:
        if not (ses / f'{k}.mp3').exists():
            kayit(k, tam[k], ses / f'{k}.mp3')

    from faster_whisper import WhisperModel
    model = WhisperModel('small', device='cpu', compute_type='int8', download_root=str(MODELS), local_files_only=True)
    parca, motor = [None] * len(beats), [None] * len(beats)
    for k in kisiler:
        al = json.loads((ses / f'{k}.json').read_text(encoding='utf-8'))
        if ''.join(al['characters']).split() != tam[k].split():
            raise SystemExit(f'work/ses/{k}.mp3 başka bir metnin kaydı (anlatım değişmiş). Eski kaydı kendin kaldır ya da metni geri al; istek atılmadı.')
        # motorun kendi harf zamanları (align bunu sesle karşılaştırır); boşluk karakterleri farklı olabilir, harf sırası aynıdır
        dolu = [(c, s, e) for c, s, e in zip(al['characters'], al['character_start_times_seconds'], al['character_end_times_seconds']) if not c.isspace()]
        a16 = coz(ses / f'{k}.mp3', 16000)
        sus, toplam = sessizler(a16)
        segs, _ = model.transcribe(a16, language='tr', beam_size=5, word_timestamps=True)
        toks = [(w.word, float(w.start), float(w.end)) for s in segs for w in s.words]
        a = coz(ses / f'{k}.mp3', SR)
        h = SR // 100
        cer = np.sqrt((a[:len(a) // h * h].reshape(-1, h) ** 2).mean(1))
        a *= 10 ** (-20 / 20) / np.sqrt((cer[cer > cer.max() * 10 ** (-25 / 20)] ** 2).mean())     # iki kişi eşit seviyede (konuşma RMS -20 dBFS)
        p = 0
        for i, (s, e, oran) in zip(satir[k], sinirlar([soz[i] for i in satir[k]], toks, sus, toplam)):
            x = a[int(s * SR):int(e * SR)].copy()
            f = np.linspace(0, 1, int(.012 * SR), dtype=np.float32)
            x[:len(f)] *= f
            x[-len(f):] *= f[::-1]
            parca[i] = (x, s, oran)
            n = len(soz[i].replace(' ', ''))
            motor[i] = dolu[p:p + n]
            p += n
    cikti, t, words, dizi, wi = [], 0.0, [], [], 0
    for i, (kim, bosluk) in enumerate(rep):
        x, s0, oran = parca[i]
        b = bosluk if bosluk is not None else BAS if i == 0 else KISI_DEGISIR if rep[i - 1][0] != kim else AYNI_KISI
        cikti.append(np.zeros(int(b * SR), np.float32))
        t += int(b * SR) / SR
        us = [dict(u, beat=i) for u in units if u['beat'] == i]
        text, spans = spoken_text(us)
        it = iter(motor[i])
        kr = [(c, None, None) if c == ' ' else next(it) for c in text]
        son = 0.0
        al = dict(characters=[c for c, *_ in kr], character_start_times_seconds=[], character_end_times_seconds=[])
        for c, s, e in kr:
            s, son = (son, son) if s is None else (max(0.0, s - s0 + t), max(0.0, e - s0 + t))
            al['character_start_times_seconds'].append(s)
            al['character_end_times_seconds'].append(son)
        words += words_from_alignment(us, text, spans, al)
        dizi.append(dict(kim=kim, ilk=wi, son=wi + len(us) - 1, a=round(t, 3), b=round(t + len(x) / SR, 3)))
        wi += len(us)
        cikti.append(x)
        t += len(x) / SR
        print(f'{dizi[-1]["a"]:6.2f}-{dizi[-1]["b"]:6.2f}  {kim:5}  duyulan %{oran * 100:3.0f}  {soz[i]}' + ('   <- DİNLE: metinden farklı okunmuş olabilir' if oran < .8 else ''))
    a = np.concatenate(cikti + [np.zeros(int(SON * SR), np.float32)])
    a *= min(1.0, .97 / np.abs(a).max())
    w = R / 'work/raw-voice.wav'
    with wave.open(str(w), 'wb') as f:
        f.setnchannels(1), f.setsampwidth(2), f.setframerate(SR)
        f.writeframes((a * 32767).astype(np.int16).tobytes())
    subprocess.run([FFMPEG, '-v', 'error', '-y', '-i', str(w), '-b:a', '192k', str(R / 'work/raw-voice.mp3')], check=True)
    w.unlink()
    from el import MODEL
    (R / 'work/tts-words.json').write_text(json.dumps(dict(voice='ElevenLabs ' + ' + '.join(f'{KISI[k][0]} {KISI[k][1]} ({k})' for k in kisiler),
                                                           model=MODEL, words=words), ensure_ascii=False, indent=1), encoding='utf-8')
    (R / 'work/tts-words.elevenlabs.json').unlink(missing_ok=True)      # önceki birleştirmenin hizası; align yenisini yazar
    (R / 'src').mkdir(exist_ok=True)
    (R / 'src/diyalog.json').write_text(json.dumps(dizi, ensure_ascii=False, indent=1), encoding='utf-8')
    print(f'work/raw-voice.mp3 {len(a) / SR:.2f} sn, {len(words)} kelime', flush=True)
    subprocess.run([sys.executable, str(Path(__file__).resolve().parent / 'align.py')], cwd=R, check=True)
    tw = json.loads((R / 'work/tts-words.json').read_text(encoding='utf-8'))
    sikistir(tw['words'], dizi)
    (R / 'work/tts-words.json').write_text(json.dumps(tw, ensure_ascii=False, indent=1), encoding='utf-8')
    print('Sırada: plan, mouth')


if __name__ == '__main__':
    main(sys.argv[1:])
