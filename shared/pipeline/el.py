"""ElevenLabs seslendirme yardımcısı (bütün videolar).

Sabit kararlar (AGENTS.md -> "Ses"): ses = Liam, model = eleven_v4. Ses parametresi bilerek YOKTUR; tek istisna Hoca + Selin
konuşmalarıdır (diyalog.py kimliği istek süresince değiştirir). Kayıtlı bir çekimi yeniden kullanmak (voice.py use:<çekim>) anahtar istemez.
İstek kredi harcar; bu yüzden voice.py, work/raw-voice.mp3 varken API'ye gitmez."""
import base64
import json
import os
import ssl
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
VOICE_ID = 'TX3LPaxmHKxFdv7VOQHJ'   # ElevenLabs hazır sesi "Liam"
VOICE_NAME = 'Liam'
MODEL = 'eleven_v4'
SETTINGS = {'stability': 0.5, 'similarity_boost': 0.8, 'style': 0.0, 'use_speaker_boost': True}


def _ssl():
    """certifi sertifikaları: python.org'un Mac Python'u sistem sertifikalarını kendiliğinden bulamaz."""
    try:
        import certifi
        return ssl.create_default_context(cafile=certifi.where())
    except ImportError:
        return ssl.create_default_context()


def api_key():
    """ELEVENLABS_KEY: önce ortam değişkeni, sonra depo kökündeki .env. Anahtar hiçbir yere yazdırılmaz."""
    key = os.environ.get('ELEVENLABS_KEY', '')
    env = ROOT / '.env'
    if not key and env.is_file():
        for line in env.read_text(encoding='utf-8-sig').splitlines():
            name, sep, value = line.partition('=')
            if sep and name.strip() == 'ELEVENLABS_KEY':
                key = value
    key = key.strip().strip('"\'')
    if not key:
        raise SystemExit('ELEVENLABS_KEY yok: .env.ornek dosyasını .env adıyla kopyalayıp anahtarını yaz (istek atılmadı)')
    return key


def tts(text, out, seed=None, previous_text=None, next_text=None):
    """Harf zamanlı tek istek. <out>.mp3 ve <out>.json (hizalama) yazar."""
    body = {'text': text, 'model_id': MODEL, 'voice_settings': SETTINGS, 'language_code': 'tr'}
    if seed is not None:
        body['seed'] = seed
    if previous_text:
        body['previous_text'] = previous_text
    if next_text:
        body['next_text'] = next_text
    req = urllib.request.Request(
        f'https://api.elevenlabs.io/v1/text-to-speech/{VOICE_ID}/with-timestamps?output_format=mp3_44100_128',
        data=json.dumps(body).encode(), headers={'xi-api-key': api_key(), 'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(req, timeout=180, context=_ssl()) as resp:
            r = json.load(resp)
    except urllib.error.HTTPError as e:
        detail = e.read()[:400].decode('utf-8', 'replace')
        if 'quota_exceeded' in detail:
            raise SystemExit(f'ElevenLabs kredisi bu metne ({len(text)} karakter) yetmiyor; ses üretilmedi. Başka sese ya da modele geçme, kullanıcıya söyle.')
        raise SystemExit(f'ElevenLabs {e.code}: {detail}')
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(base64.b64decode(r['audio_base64']))
    out.with_suffix('.json').write_text(json.dumps(r['alignment'], ensure_ascii=False), encoding='utf-8')
    return r['alignment']
