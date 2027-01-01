#!/usr/bin/env python3
"""Report potential unexpected silences and the loudness of the EXPORTED audio in voice-led reels using ffmpeg.

Loudness is measured on the delivered MP4 (after AAC encoding, which can raise peaks above the source WAV) with EBU R128
(ffmpeg ebur128, true peak): integrated LUFS, loudness range and true peak. Values outside the window are WARN, not FAIL.

Not a speech recognition or subjective audio-quality test. Scene pauses can be intentional.
"""
from __future__ import annotations
import argparse
import math
import re
import shutil
import subprocess
import sys
from pathlib import Path


def parse_ebur128(text):
    """Integrated loudness (LUFS), loudness range (LU) and true peak (dBFS) from ffmpeg's ebur128 summary; None if missing."""
    tail = text[text.rfind('Summary:'):] if 'Summary:' in text else ''

    def num(pattern):
        m = re.search(pattern, tail)
        return None if not m else (-math.inf if m.group(1) == '-inf' else float(m.group(1)))
    i = num(r'\bI:\s*(-inf|-?[\d.]+)\s*LUFS')
    lra = num(r'\bLRA:\s*(-?[\d.]+)\s*LU')
    peak = num(r'\bPeak:\s*(-inf|-?[\d.]+)\s*dBFS')
    return None if i is None else {'lufs': i, 'lra': lra, 'true_peak': peak}


def loudness(video):
    cp = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', str(video), '-vn', '-af', 'ebur128=peak=true', '-f', 'null', '-'],
                        capture_output=True, text=True)
    return parse_ebur128(cp.stderr) if cp.returncode == 0 else None


def report_loudness(m, lufs_min, lufs_max, peak_max):
    if m is None:
        print('WARN: loudness not measured (ffmpeg ebur128 failed or no audio stream)'); return
    fmt = lambda v: '-inf' if v == -math.inf else f'{v:.1f}'
    print(f'INFO: exported audio loudness I={fmt(m["lufs"])} LUFS, LRA={fmt(m["lra"] or 0)} LU, '
          f'true peak={fmt(m["true_peak"]) if m["true_peak"] is not None else "?"} dBFS (EBU R128)')
    if not lufs_min <= m['lufs'] <= lufs_max:
        print(f'WARN: integrated loudness {fmt(m["lufs"])} LUFS is outside {lufs_min:g}..{lufs_max:g} LUFS')
    if m['true_peak'] is not None and m['true_peak'] > peak_max:
        print(f'WARN: true peak {fmt(m["true_peak"])} dBFS is above {peak_max:g} dBFS (risk of clipping after re-encoding)')


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('video', type=Path)
    ap.add_argument('--noise-db', type=int, default=-36)
    ap.add_argument('--min-silence', type=float, default=0.65)
    ap.add_argument('--warn-longer-than', type=float, default=0.9)
    ap.add_argument('--lufs-min', type=float, default=-20.0)
    ap.add_argument('--lufs-max', type=float, default=-13.0)
    ap.add_argument('--true-peak-max', type=float, default=-1.0)
    args = ap.parse_args()
    if not args.video.is_file() or not shutil.which('ffmpeg'):
        print('FAIL: Missing video or FFmpeg'); return 1
    cp = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', str(args.video),
        '-af', f'silencedetect=noise={args.noise_db}dB:d={args.min_silence}',
        '-f', 'null', '-'], capture_output=True, text=True)
    if cp.returncode:
        print('FAIL: ffmpeg: ' + cp.stderr[-800:]); return 1
    detected = []
    start = None
    for line in cp.stderr.splitlines():
        s = re.search(r'silence_start:\s*([\d.]+)', line)
        if s: start = float(s.group(1))
        e = re.search(r'silence_end:\s*([\d.]+)\s*\|\s*silence_duration:\s*([\d.]+)', line)
        if e:
            end = float(e.group(1)); dur = float(e.group(2))
            detected.append((end - dur if start is None else start, end, dur))
            start = None
    if start is not None:
        detected.append((start, None, None))
    print(f'INFO: detected {len(detected)} silence interval(s) above {args.min_silence:.2f}s at {args.noise_db} dB')
    for start, end, dur in detected:
        if end is None:
            print(f'WARN: silence begins {start:.2f}s and may extend to end')
        else:
            prefix = 'WARN' if dur >= args.warn_longer_than else 'INFO'
            print(f'{prefix}: {start:.2f}s to {end:.2f}s = {dur:.2f}s silence')
    report_loudness(loudness(args.video), args.lufs_min, args.lufs_max, args.true_peak_max)
    print('NOTE: Silence is not proof of missing narration; loudness numbers are not a mix review; check voice and music by listening.')
    return 0

if __name__ == '__main__':
    sys.exit(main())
