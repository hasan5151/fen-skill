"""Skill'lerin kurulumu. Depo klasöründe çalıştır; yeniden çalıştırmak zararsızdır, yalnızca eksikleri tamamlar.

  python kur.py                hepsi: Python paketleri, Node paketleri, Whisper modeli, .env taslağı
  python kur.py --stiller      ek: animation-styles skill'inin kendi paketleri (39 hazır stili render etmek için)
  python kur.py --fasikul      ek: muhammed-hoca-fen motoru ve LGS kitapçık arşivi (ev klasörüne kurulur)
  python kur.py --kontrol      hiçbir şey kurmaz, neyin hazır olduğunu yazar

Mac ve Linux'ta komut python3'tür: python3 kur.py

Gerekenler: Python 3.10+, Node.js 22.12+."""
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SKILLS = ROOT / '.claude/skills'
VENV_PY = ROOT / ('.venv/Scripts/python.exe' if os.name == 'nt' else '.venv/bin/python')
MODELS = ROOT / 'tools/models'
STILLER = SKILLS / 'animation-styles'
MOTOR = Path(os.environ.get('MUHAMMED_HOCA_MOTOR', '~/muhammed-hoca-motor')).expanduser()
PAKETLER = 'import faster_whisper, numpy, PIL, sympy, fontTools, pypdf, pypdfium2'


def calistir(cmd, cwd=ROOT):
    print('  $', ' '.join(str(c) for c in cmd), flush=True)
    if subprocess.run([str(c) for c in cmd], cwd=cwd).returncode:
        raise SystemExit('Kurulum bu adımda durdu. Yukarıdaki hatayı düzeltip yeniden çalıştır; tamamlanan adımlar tekrarlanmaz.')


def node_surumu():
    node = shutil.which('node')
    if not node:
        return None
    m = re.match(r'v(\d+)\.(\d+)', subprocess.run([node, '-v'], capture_output=True, text=True).stdout)
    return (int(m[1]), int(m[2])) if m else None


def python_hazir():
    return VENV_PY.is_file() and subprocess.run([str(VENV_PY), '-c', PAKETLER], capture_output=True).returncode == 0


def node_hazir():
    n = ROOT / 'node_modules'
    return (n / 'remotion').is_dir() and any((n / 'ffmpeg-static' / f).is_file() for f in ('ffmpeg.exe', 'ffmpeg'))


def model_hazir():
    return any(MODELS.glob('models--Systran--faster-whisper-small/snapshots/*/model.bin'))


def anahtar_var():
    env = ROOT / '.env'
    return bool(os.environ.get('ELEVENLABS_KEY')) or (env.is_file() and bool(re.search(r'(?m)^\s*ELEVENLABS_KEY\s*=\s*\S', env.read_text(encoding='utf-8-sig'))))


def durum():
    v = node_surumu()
    return [
        ('Node.js 22.12+', v is not None and v >= (22, 12), 'https://nodejs.org (LTS)'),
        ('Python paketleri (.venv)', python_hazir(), 'python kur.py'),
        ('Node paketleri (Remotion, ffmpeg)', node_hazir(), 'python kur.py'),
        ('Whisper modeli (altyazı hizalama)', model_hazir(), 'python kur.py'),
        ('ElevenLabs anahtarı (.env)', anahtar_var(), 'yalnızca seslendirme için: .env dosyasına ELEVENLABS_KEY yaz'),
        ('animation-styles paketleri (isteğe bağlı)', (STILLER / 'node_modules/remotion').is_dir(), 'python kur.py --stiller'),
        ('Fasikül motoru (isteğe bağlı)', (MOTOR / 'node_modules/remotion').is_dir(), 'python kur.py --fasikul'),
    ]


def yaz_durum(komut):
    print('\nDurum')
    for ad, ok, nasil in durum():
        print(f"  {'✓' if ok else '–'} {ad}" + ('' if ok else '   → ' + nasil.replace('python ', komut + ' ')))


def main(argv):
    sys.stdout.reconfigure(encoding='utf-8')
    komut = 'python' if os.name == 'nt' else 'python3'
    bilinmeyen = set(argv) - {'--stiller', '--fasikul', '--kontrol'}
    if bilinmeyen:
        print(__doc__)
        return 2
    if '--kontrol' in argv:
        yaz_durum(komut)
        return 0
    if sys.version_info < (3, 10):
        raise SystemExit(f'Python 3.10+ gerekir (bu: {sys.version.split()[0]})')
    v = node_surumu()
    if v is None or v < (22, 12):
        raise SystemExit('Node.js 22.12+ gerekir: https://nodejs.org (LTS). Kurduktan sonra yeni bir terminal aç.')
    npm = shutil.which('npm')

    print('1. Python paketleri', flush=True)
    if not python_hazir():
        if not VENV_PY.is_file():
            calistir([sys.executable, '-m', 'venv', ROOT / '.venv'])
        calistir([VENV_PY, '-m', 'pip', 'install', '--disable-pip-version-check', '-q', '-r', ROOT / 'requirements.txt'])

    print('2. Node paketleri', flush=True)
    if not node_hazir():
        calistir([npm, 'ci', '--no-audit', '--no-fund'])
    if not node_hazir():   # yeni npm sürümleri paket kurulum betiklerini engelleyebilir; ffmpeg'i indiren betik budur
        calistir([shutil.which('node'), ROOT / 'node_modules/ffmpeg-static/install.js'])

    if os.name != 'nt':   # Mac/Linux: ikililer çalıştırılabilir olmalı
        for f in [ROOT / 'node_modules/ffmpeg-static/ffmpeg', *(ROOT / 'node_modules/ffprobe-static/bin').rglob('ffprobe')]:
            if f.is_file():
                f.chmod(f.stat().st_mode | 0o755)

    print('3. Whisper modeli (yaklaşık 480 MB, bir kez iner)', flush=True)
    if not model_hazir():
        MODELS.mkdir(parents=True, exist_ok=True)
        os.environ['HF_HUB_DISABLE_SYMLINKS_WARNING'] = '1'
        calistir([VENV_PY, '-c', "import sys; from faster_whisper import download_model; download_model('small', cache_dir=sys.argv[1])", MODELS])

    if not (ROOT / '.env').exists():
        shutil.copy(ROOT / '.env.ornek', ROOT / '.env')
        print('4. .env açıldı: seslendirme için ELEVENLABS_KEY satırına anahtarını yaz')

    if '--stiller' in argv:
        print('Ek: animation-styles paketleri', flush=True)
        calistir([npm, 'ci', '--no-audit', '--no-fund'], cwd=STILLER)
    if '--fasikul' in argv:
        print('Ek: fasikül motoru', flush=True)
        calistir([VENV_PY, SKILLS / 'muhammed-hoca-fen/scripts/sh.py', 'kur'])
    yaz_durum(komut)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
