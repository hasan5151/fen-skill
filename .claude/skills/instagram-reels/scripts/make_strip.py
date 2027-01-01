#!/usr/bin/env python3
"""Consecutive-frame strips from a rendered MP4: what happens BETWEEN the contact-sheet frames.

Usage:
  python make_strip.py output/reel.mp4 --at 12.3 [--dur 2] [--fps 15] --out output/review/strip_12.30s.jpg
  python make_strip.py output/reel.mp4 --storyboard work/storyboard.json --out-dir output/review

With --storyboard it writes one strip for the opening (from 0 s) and one around every cut (from 0.4 s before the shot starts),
named strip_<nn>_<shot-id>.jpg; the first tile of the new shot gets a coloured edge. Every tile is labelled with its time and
frame number, so a pop, a jump, a half-drawn state or a late cut can be pointed at exactly.

A review aid an agent can read as an image, not a motion grade and not a replacement for watching the video at full speed
(release gate (h) still needs a person who watched and listened). Needs ffmpeg/ffprobe and Pillow."""
from __future__ import annotations
import argparse
import json
import math
import shutil
import subprocess
import sys
from pathlib import Path
try:
    from PIL import Image, ImageDraw, ImageFont
except ImportError:
    print('FAIL: Pillow missing: python -m pip install Pillow')
    raise SystemExit(1)

LEAD_S = 0.4          # strip starts this long before a cut
LABEL_H = 22
CUT = (255, 70, 90)


def probe(video):
    args = ['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height,r_frame_rate:format=duration',
            '-of', 'json', str(video)]
    data = json.loads(subprocess.run(args, capture_output=True, text=True, timeout=30, check=True).stdout)
    st = data['streams'][0]
    num, den = (int(x) for x in st['r_frame_rate'].split('/'))
    return int(st['width']), int(st['height']), float(data['format']['duration']), num / den


def grab(video, at, dur, fps, w, h):
    """Decoded RGB frames at `fps` from `at` for `dur` seconds (input seek before -i is frame accurate when decoding)."""
    args = ['ffmpeg', '-v', 'error', '-ss', f'{at:.3f}', '-i', str(video), '-t', f'{dur:.3f}', '-an',
            '-vf', f'fps={fps},scale={w}:{h}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-']
    res = subprocess.run(args, capture_output=True, timeout=120)
    if res.returncode:
        raise RuntimeError(res.stderr.decode(errors='ignore')[-300:])
    size = w * h * 3
    return [Image.frombytes('RGB', (w, h), res.stdout[i:i + size]) for i in range(0, len(res.stdout) - size + 1, size)]


def font(px):
    try:
        return ImageFont.load_default(size=px)
    except TypeError:          # Pillow < 10.1
        return ImageFont.load_default()


def strip(video, at, dur, fps, out, width=180, cols=10, cut=None, title=''):
    W, H, total, vfps = probe(video)
    at = max(0.0, min(at, total))
    dur = max(1 / fps, min(dur, total - at))
    w = width
    h = int(round(w * H / W / 2) * 2)
    frames = grab(video, at, dur, fps, w, h)
    if not frames:
        raise RuntimeError(f'no frames decoded at {at:.2f}s')
    cols = min(cols, len(frames))
    rows = math.ceil(len(frames) / cols)
    head = 30
    sheet = Image.new('RGB', (cols * w, head + rows * (h + LABEL_H)), (16, 18, 24))
    d = ImageDraw.Draw(sheet)
    d.text((8, 7), f'{Path(video).name}  {at:.2f}-{at + dur:.2f}s @{fps:g} fps  {title}'.rstrip(), fill=(235, 235, 235), font=font(15))
    marked = False
    for k, im in enumerate(frames):
        t = at + k / fps
        x, y = (k % cols) * w, head + (k // cols) * (h + LABEL_H)
        sheet.paste(im, (x, y + LABEL_H))
        d.text((x + 4, y + 4), f'{t:.2f}s f{round(t * vfps)}', fill=(210, 210, 210), font=font(12))
        if cut is not None and not marked and t >= cut - 1e-6:
            d.rectangle([x, y + LABEL_H, x + w - 1, y + LABEL_H + h - 1], outline=CUT, width=4)
            marked = True
    out.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out, quality=88)
    print(f'STRIP: {out} ({len(frames)} frames, {at:.2f}-{at + dur:.2f}s){" " + title if title else ""}')
    return out


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('video', type=Path)
    mode = a.add_mutually_exclusive_group(required=True)
    mode.add_argument('--at', type=float, help='start second of a single strip')
    mode.add_argument('--storyboard', type=Path, help='opening + one strip around every cut')
    a.add_argument('--dur', type=float, default=2.0)
    a.add_argument('--fps', type=float, default=15.0)
    a.add_argument('--width', type=int, default=180, help='tile width in px')
    a.add_argument('--cols', type=int, default=10)
    a.add_argument('--out', type=Path, help='single strip output (default: <video dir>/review/strip_<at>s.jpg)')
    a.add_argument('--out-dir', type=Path, default=Path('output/review'))
    o = a.parse_args()
    if not o.video.is_file():
        print('FAIL: video not found'); return 1
    if not all(shutil.which(x) for x in ('ffmpeg', 'ffprobe')):
        print('FAIL: ffmpeg/ffprobe missing'); return 1
    try:
        if o.at is not None:
            strip(o.video, o.at, o.dur, o.fps, o.out or o.out_dir / f'strip_{o.at:.2f}s.jpg', o.width, o.cols)
        else:
            scenes = json.loads(o.storyboard.read_text(encoding='utf-8'))['scenes']
            for i, s in enumerate(scenes):
                start = float(s['start_s'])
                at = 0.0 if i == 0 else max(0.0, start - LEAD_S)
                strip(o.video, at, o.dur, o.fps, o.out_dir / f'strip_{i:02d}_{s["id"]}.jpg', o.width, o.cols,
                      cut=None if i == 0 else start, title=f'cut -> {s["id"]} at {start:.2f}s' if i else f'opening: {s["id"]}')
    except Exception as e:
        print('FAIL: strip:', e); return 1
    print('NOTE: Strips are review aids from the real MP4; they do not prove the motion reads well at full speed.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
