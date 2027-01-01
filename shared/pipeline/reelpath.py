"""Ortak yollar: depo kökü, üretim klasörü, ffmpeg/ffprobe.

shared/pipeline/ betikleri bütün videolar için TEK kopyadır. Hangi video üzerinde çalıştıklarını $REEL_PRODUCTION'dan
(`python shared/run.py Fen/<ad> <adım>` ayarlar) ya da bulunulan klasörden öğrenirler."""
import os
import platform
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]          # depo kökü
SCRIPTS = ROOT / '.claude/skills/instagram-reels/scripts'
MODELS = ROOT / 'tools/models'                      # çevrimdışı Whisper modeli (kur.py indirir)

# npm paketleri ffmpeg-static ve ffprobe-static; ikisi de kur.py ile gelir
_EXE = '.exe' if os.name == 'nt' else ''
_OS = {'win32': 'win32', 'darwin': 'darwin'}.get(sys.platform, 'linux')
_CPU = 'arm64' if _OS == 'darwin' and platform.machine() == 'arm64' else 'x64'
FFMPEG_DIR = ROOT / 'node_modules/ffmpeg-static'
FFPROBE_DIR = ROOT / 'node_modules/ffprobe-static/bin' / _OS / _CPU
FFMPEG = str(FFMPEG_DIR / f'ffmpeg{_EXE}')


def tool_path(path):
    """PATH'in başına depodaki ffmpeg ve ffprobe'u ekler."""
    return os.pathsep.join([str(FFMPEG_DIR), str(FFPROBE_DIR), path])


def production_dir():
    return Path(os.environ.get('REEL_PRODUCTION') or os.getcwd()).resolve()


def require(R):
    """Yanlış klasöre work/ ya da output/ yazmak yerine yüksek sesle durur."""
    R = Path(R)
    if not (R / 'production.json').is_file():
        raise SystemExit(f'{R} bir video klasörü değil (production.json yok). '
                         'Ortak betikleri şöyle çalıştır: python shared/run.py Fen/<ad> <adım> [argümanlar]')
    return R
