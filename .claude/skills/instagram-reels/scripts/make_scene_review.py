#!/usr/bin/env python3
"""Create BEFORE / ACTION / AFTER contact sheets from real rendered MP4 frames.

Usage:
  python make_scene_review.py output/reel.mp4 --storyboard work/storyboard.json --out-dir output/review
  python make_scene_review.py input.mp4 --interval 7 --out-dir /tmp/review

Requires ffmpeg/ffprobe and Pillow. Screenshots & mean pixel changes are *review aids*, not proof of visual storytelling.
"""
from __future__ import annotations
import argparse
import io
import json
import math
import shutil
import subprocess
import sys
from pathlib import Path
try:
    from PIL import Image, ImageDraw, ImageFont, ImageChops, ImageStat
except ImportError:
    print('FAIL: Pillow missing: python -m pip install Pillow')
    raise SystemExit(1)

PERCENTAGES=(.12, .51, .86)
LABELS=('BEFORE', 'ACTION', 'RESULT')

def duration(video):
    args=['ffprobe','-v','error','-show_entries','format=duration','-of','default=noprint_wrappers=1:nokey=1',str(video)]
    proc=subprocess.run(args, capture_output=True, text=True, timeout=30)
    if proc.returncode: raise RuntimeError(proc.stderr.strip())
    return float(proc.stdout.strip())

def one_frame(path, at, w=260):
    args=['ffmpeg','-v','error','-ss',str(max(0,at)),'-i',str(path),'-frames:v','1',
          '-vf',f'scale={w}:-2','-f','image2pipe','-vcodec','mjpeg','-q:v','3','-']
    res=subprocess.run(args,capture_output=True,timeout=35)
    if res.returncode or not res.stdout: raise RuntimeError(f'Frame failed at {at:.2f}s '+res.stderr.decode(errors='ignore')[-150:])
    return Image.open(io.BytesIO(res.stdout)).convert('RGB')

def cuts_from_storyboard(path):
    data=json.loads(path.read_text(encoding='utf-8'))
    cuts=[]
    for scene in data['scenes']:
        cuts.append((str(scene['id']),float(scene['start_s']),float(scene['end_s'])))
    return cuts

def main():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('video',type=Path)
    group=a.add_mutually_exclusive_group(required=True)
    group.add_argument('--storyboard',type=Path)
    group.add_argument('--interval',type=float,help='Generate windows of N seconds if no matching storyboard exists')
    a.add_argument('--out-dir',type=Path,default=Path('output/review'))
    a.add_argument('--scenes-per-page',type=int,default=4)
    opts=a.parse_args()
    if not opts.video.is_file(): print('FAIL: video not found'); return 1
    if not all(shutil.which(x) for x in ('ffmpeg','ffprobe')):
        print('FAIL: ffmpeg/ffprobe missing'); return 1
    try:
        total=duration(opts.video)
        if opts.storyboard:
            cuts=cuts_from_storyboard(opts.storyboard)
        elif opts.interval and opts.interval>0:
            cuts=[(f'Window-{i+1:02}',i*opts.interval,min(total,(i+1)*opts.interval)) for i in range(math.ceil(total/opts.interval))]
        else: raise ValueError('Interval must be positive')
        if not cuts: raise ValueError('No scenes')
        for name,st,en in cuts:
            if st<0 or st>=en or en>total+.2: raise ValueError(f'Invalid scene {name}: {st}-{en} outside video {total:.2f}s')
        opts.out_dir.mkdir(parents=True,exist_ok=True)
        pages=[]
        summary=[]
        for start_idx in range(0,len(cuts),opts.scenes_per_page):
            segment=cuts[start_idx:start_idx+opts.scenes_per_page]
            w,h=260,462; gap=15; header=39
            sheet=Image.new('RGB',(3*w+4*gap,len(segment)*(h+header+gap)+gap),(22,31,38))
            draw=ImageDraw.Draw(sheet)
            for row,(name,st,en) in enumerate(segment):
                ims=[]
                for j,p in enumerate(PERCENTAGES):
                    t=st+(en-st)*p
                    pic=one_frame(opts.video,min(t,total-.04),w)
                    pic=pic.resize((w,h),Image.Resampling.LANCZOS)
                    x=gap+j*(w+gap)
                    y=gap+row*(h+header+gap)
                    sheet.paste(pic,(x,y+header))
                    draw.text((x+4,y+8),f'{name} {LABELS[j]}  {t:.1f}s',fill='#edf4f5')
                    ims.append(pic)
                metrics=[]
                for j in (0,1):
                    difference=ImageChops.difference(ims[j].convert('L').resize((45,80)),ims[j+1].convert('L').resize((45,80)))
                    metrics.append(ImageStat.Stat(difference).mean[0])
                summary.append({'scene':name,'start':st,'end':en,'mean_gray_change_before_to_action':round(metrics[0],2),
                                'mean_gray_change_action_to_result':round(metrics[1],2),
                                'note':'Pixel differences do not verify narrative movement'})
                if min(metrics)<1.7:
                    print(f'REVIEW: {name}: near-static stage; compare visible state change carefully ({metrics[0]:.2f},{metrics[1]:.2f}).')
            out=opts.out_dir/f'contact_{start_idx//opts.scenes_per_page+1:02}.jpg'
            sheet.save(out,quality=88)
            pages.append(str(out))
        report=opts.out_dir/'scene_review_metrics.json'
        report.write_text(json.dumps({'video':str(opts.video),'duration_s':total,'scenes':summary,
            'disclaimer':'Automated pixel differences cannot establish semantic storytelling or caption readability; visually inspect all sheets and watch the MP4.'},indent=2)+'\n')
        for page in pages: print('CONTACT:',page)
        print('METRICS:',report)
        print('NEXT: compare scene BEFORE/ACTION/RESULT, check visible cause/effect, object scale, typography, continuity and subtitle sync.')
        return 0
    except (ValueError,OSError,RuntimeError,KeyError,TypeError,subprocess.TimeoutExpired) as e:
        print('FAIL:',e);return 1

if __name__=='__main__':sys.exit(main())
