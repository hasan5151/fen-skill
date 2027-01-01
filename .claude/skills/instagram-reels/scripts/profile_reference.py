#!/usr/bin/env python3
"""Measure a reference MP4 using simple sampled frame difference proxies + contact sheet.

Not OCR, optical flow, semantic motion, or a true scene-cut classifier.
"""
import argparse
import io
import json
import math
import shutil
import statistics
import subprocess
import sys
from pathlib import Path
from PIL import Image, ImageOps, ImageDraw, ImageChops, ImageStat

def run(*args):return subprocess.check_output(list(args),stderr=subprocess.STDOUT)
def probe(path):
 data=json.loads(run('ffprobe','-v','error','-show_entries','format=duration:stream=codec_name,codec_type,width,height,avg_frame_rate','-of','json',str(path)))
 return data

def frame_at(path,t):
 data=run('ffmpeg','-hide_banner','-loglevel','error','-ss',str(t),'-i',str(path),'-frames:v','1','-vf','scale=180:320:force_original_aspect_ratio=decrease','-f','image2pipe','-vcodec','mjpeg','pipe:1')
 return Image.open(io.BytesIO(data)).convert('RGB')

def calc_diff(a,b):
 diff=ImageChops.difference(a.resize((72,128)).convert('L'),b.resize((72,128)).convert('L'))
 return round(ImageStat.Stat(diff).mean[0]/255,4)

def generate(input_path,out_dir,step=1.0,max_frames=180):
 out_dir.mkdir(parents=True,exist_ok=True)
 data=probe(input_path);dur=float(data.get('format',{}).get('duration',0))
 if dur<0.2:raise ValueError('duration too short or missing')
 times=[round(i*step,3) for i in range(min(max_frames,max(2,math.ceil(dur/step)))) if i*step < dur-.06]
 images=[];times_ok=[]
 for t in times:
  try: images.append(frame_at(input_path,t));times_ok.append(t)
  except (subprocess.CalledProcessError,OSError):continue  # tail seeks past the video stream (audio longer than video) give an empty frame
 if len(images)<2:raise ValueError('Could not sample at least two frames')
 diffs=[calc_diff(a,b) for a,b in zip(images,images[1:])]
 thresh=sorted(diffs)[int(.9*(len(diffs)-1))] if diffs else 0
 candidates=[round(times_ok[i+1],2) for i,d in enumerate(diffs) if d >= max(.18,thresh) and d >0]
 idx=list(dict.fromkeys(round(i*(len(images)-1)/min(11,len(images)-1)) for i in range(min(12,len(images)))))
 thumb_w=180;thumb_h=320;label_h=32;cols=4;rows=math.ceil(len(idx)/cols)
 sheet=Image.new('RGB',(cols*thumb_w,rows*(thumb_h+label_h)),(24,25,29));draw=ImageDraw.Draw(sheet)
 for n,ix in enumerate(idx):
  x=(n%cols)*thumb_w;y=(n//cols)*(thumb_h+label_h)
  tile=ImageOps.pad(images[ix],(thumb_w,thumb_h),color=(18,18,18));sheet.paste(tile,(x,y))
  draw.text((x+9,y+thumb_h+8),f'{times_ok[ix]:.1f}s',fill=(240,240,240))
 sheet.save(out_dir/'contact.jpg',quality=88)
 result={'source_path':str(input_path.resolve()),'duration_s':dur,'streams':data['streams'],
         'sampling_interval_s':step,'sample_count':len(images),
         'mean_frame_delta':round(statistics.mean(diffs),4) if diffs else 0,
         'median_frame_delta':round(statistics.median(diffs),4) if diffs else 0,
         'possible_cut_times_s':candidates,'method':'Simple grayscale frame-difference proxies; camera movement and flashes can create false positives. Human review required.',
         'contact_sheet':'contact.jpg'}
 (out_dir/'profile.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
 return result

def main():
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument('video',type=Path);p.add_argument('--out-dir',type=Path,required=True)
 p.add_argument('--step',type=float,default=1.0);p.add_argument('--max-frames',type=int,default=180)
 a=p.parse_args()
 if not a.video.is_file():p.error('No such MP4 file')
 if a.step<=0 or a.max_frames<2:p.error('positive --step, --max-frames>=2 required')
 if not shutil.which('ffprobe') or not shutil.which('ffmpeg'):p.error('ffprobe and ffmpeg required')
 try:r=generate(a.video,a.out_dir,a.step,a.max_frames)
 except Exception as e:print('FAIL:',e);return 1
 print(f'PASS: {r["duration_s"]:.1f}s, {r["sample_count"]} samples, contact sheet and profile; proxy metrics only')
 return 0
if __name__=='__main__':sys.exit(main())
