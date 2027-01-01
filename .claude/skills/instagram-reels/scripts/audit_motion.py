#!/usr/bin/env python3
"""Report low pixel-motion regions of video using raw downscaled ffmpeg frames.

Tracks appearance change, NOT semantic animation or artistic merit. Static holds can be intentional.
Requires Python standard library + FFmpeg only.
"""
from __future__ import annotations
import argparse
import math
import shutil
import subprocess
import sys
from pathlib import Path

def mean_difference(a: bytes, b: bytes) -> float:
    return sum(abs(x-y) for x,y in zip(a,b)) / len(a)

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('video', type=Path)
    ap.add_argument('--samples-per-second', type=float, default=2)
    ap.add_argument('--threshold', type=float, default=1.2, help='Minimum mean 8-bit pixel diff to count as change')
    ap.add_argument('--warn-seconds', type=float, default=3.0)
    args=ap.parse_args()
    if not args.video.is_file() or not shutil.which('ffmpeg'):
        print('FAIL: Missing video or FFmpeg'); return 1
    if not (0.1 <= args.samples_per_second <= 10):
        print('FAIL: samples-per-second out of range'); return 1
    width,height=90,160
    cmd=['ffmpeg','-v','error','-i',str(args.video),'-vf',f'fps={args.samples_per_second},scale={width}:{height},format=gray',
         '-f','rawvideo','-pix_fmt','gray','-']
    try:
        cp=subprocess.run(cmd,capture_output=True,timeout=180)
    except subprocess.TimeoutExpired:
        print('FAIL: ffmpeg motion sampling timeout'); return 1
    if cp.returncode:
        print('FAIL: ffmpeg: '+cp.stderr.decode(errors='replace')[-500:]); return 1
    size=width*height
    data=cp.stdout
    n=len(data)//size
    if n<2:
        print('FAIL: not enough frames sampled'); return 1
    low_spans=[]; run_start=None; prev=data[:size]
    diffs=[]
    for i in range(1,n):
        frame=data[i*size:(i+1)*size]
        difference=mean_difference(prev,frame)
        diffs.append(difference)
        if difference < args.threshold:
            if run_start is None: run_start=i-1
        else:
            if run_start is not None:
                low_spans.append((run_start, i-1)); run_start=None
        prev=frame
    if run_start is not None: low_spans.append((run_start,n-1))
    print(f'INFO: {n} grayscale frames sampled at {args.samples_per_second}/s; mean pixel difference={sum(diffs)/len(diffs):.2f}/255')
    flagged=0
    for a,b in low_spans:
        seconds=(b-a)/args.samples_per_second
        if seconds >= args.warn_seconds:
            flagged+=1
            print(f'WARN: visual hold or low-motion region {a/args.samples_per_second:.1f}–{b/args.samples_per_second:.1f}s ({seconds:.1f}s)')
    print(f'INFO: {flagged} region(s) flagged; subtle motion, masked motion and static holds need visual review')
    print('NOTE: Fast/frequent movement can still be meaningless; this is not an animation quality grade.')
    return 0

if __name__=='__main__':
    sys.exit(main())
