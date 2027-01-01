#!/usr/bin/env python3
"""Objectively check a rendered MP4 and optional word captions with ffprobe.

Usage:
  python validate_render.py output/reel.mp4 --captions work/captions.json
  python validate_render.py sample.mp4 --width 720 --height 1280 --fps 30

Semantic visual quality, pronunciation, audible voice and caption synchronization
must be reviewed by humans or a capable media inspector separately.
"""
from __future__ import annotations
import argparse
import json
import math
import shutil
import subprocess
import sys
from fractions import Fraction
from pathlib import Path


def valid_number(value):
    return isinstance(value, (float, int)) and not isinstance(value, bool) and math.isfinite(value)


def probe(path):
    cp = subprocess.run(
        ['ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', str(path)],
        capture_output=True, text=True, check=False)
    if cp.returncode:
        raise RuntimeError(cp.stderr.strip() or f'ffprobe exited {cp.returncode}')
    return json.loads(cp.stdout)


def check_captions(path, duration):
    errors = []
    try:
        data = json.loads(path.read_text(encoding='utf-8'))
    except (OSError, UnicodeError, json.JSONDecodeError) as e:
        return [f'Cannot load captions JSON: {e}'], 0
    if not isinstance(data, dict) or not isinstance(data.get('words'), list):
        return ['Captions JSON needs a words array'], 0
    words = data['words']
    if not words:
        return ['Caption words array is empty'], 0
    prev_start = -1
    for i, word in enumerate(words):
        if not isinstance(word, dict):
            errors.append(f'words[{i}] must be an object')
            continue
        start, end = word.get('start_ms'), word.get('end_ms')
        if not (valid_number(start) and valid_number(end) and 0 <= start < end):
            errors.append(f'words[{i}] invalid time range')
            continue
        if start < prev_start:
            errors.append(f'words[{i}] timestamps out of order')
        if end > duration * 1000 + 100:
            errors.append(f'words[{i}] extends beyond video duration')
        if not isinstance(word.get('text'), str) or not word['text'].strip():
            errors.append(f'words[{i}] missing text')
        prev_start = start
    return errors, len(words)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('video', type=Path)
    ap.add_argument('--captions', type=Path)
    ap.add_argument('--width', type=int, default=1080)
    ap.add_argument('--height', type=int, default=1920)
    ap.add_argument('--fps', type=float, default=30)
    ap.add_argument('--allow-silent', action='store_true', help='Only if narration was not requested')
    ap.add_argument('--duration', type=float, help='Expected duration in seconds')
    ap.add_argument('--duration-tolerance', type=float, default=0.35)
    args = ap.parse_args()
    errors, warnings = [], []
    path = args.video
    if not path.is_file():
        print(f'FAIL: Not found: {path}')
        return 1
    if path.stat().st_size < 32768:
        errors.append('Output file is unexpectedly small (<32 KiB)')
    if not shutil.which('ffprobe'):
        print('FAIL: ffprobe not found; install FFmpeg and retry')
        return 1
    try:
        data = probe(path)
    except (ValueError, OSError, RuntimeError) as e:
        print(f'FAIL: ffprobe: {e}')
        return 1
    streams = data.get('streams', [])
    vids = [s for s in streams if s.get('codec_type') == 'video']
    auds = [s for s in streams if s.get('codec_type') == 'audio']
    if not vids:
        errors.append('No video stream')
    if not auds and not args.allow_silent:
        errors.append('No audio stream; narrated reels require audio')
    if vids:
        video = vids[0]
        w, h = video.get('width'), video.get('height')
        if (w, h) != (args.width, args.height):
            errors.append(f'Unexpected dimensions {w}x{h} (expected {args.width}x{args.height})')
        if video.get('codec_name') != 'h264':
            errors.append(f'Unexpected codec {video.get("codec_name")} (expected H.264)')
        rate = video.get('avg_frame_rate') or video.get('r_frame_rate') or '0/1'
        try:
            fps = float(Fraction(rate))
        except (ValueError, ZeroDivisionError):
            fps = 0
        if abs(fps - args.fps) > 0.05:
            errors.append(f'Unexpected FPS {fps:.3f} (expected {args.fps})')
    else:
        fps = 0
        w = h = None
    for a in auds:
        if a.get('codec_name') != 'aac':
            warnings.append(f'Audio codec {a.get("codec_name")} (AAC recommended)')
    try:
        duration = float(data.get('format', {}).get('duration') or 'nan')
    except ValueError:
        duration = float('nan')
    if not math.isfinite(duration) or duration <= 0:
        errors.append('Invalid or missing video duration')
        duration = 0
    if args.duration is not None and abs(duration - args.duration) > args.duration_tolerance:
        errors.append(f'Duration mismatch: rendered {duration:.3f}s vs expected {args.duration:.3f}s')
    if args.captions:
        caption_errs, word_count = check_captions(args.captions, duration)
        errors.extend(caption_errs)
        if word_count == 0:
            warnings.append('No caption words to inspect')
        else:
            print(f'INFO: caption words={word_count}')
    if path.suffix.lower() != '.mp4':
        warnings.append('File extension is not .mp4')
    print(f'INFO: video={path} size={path.stat().st_size:,} B duration={duration:.3f}s dimensions={w}x{h} fps={fps:.3f} audio_streams={len(auds)}')
    for warning in warnings:
        print(f'WARN: {warning}')
    for error in errors:
        print(f'FAIL: {error}')
    if errors:
        print(f'FAIL: {len(errors)} technical check(s) failed')
        return 1
    print(f'PASS: media container/streams/timeline metadata; {len(warnings)} warning(s)')
    print('NOTE: This does NOT certify spoken narration, meaningful animation, visual quality or word-level sync.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
