#!/usr/bin/env python3
"""Check explicit shot-level post-render editorial signoff. Does NOT assess visual truth."""
import argparse
import json
import math
import os
import subprocess
import sys
from pathlib import Path
RUBRIC=('semantic_action','variety','continuity','legibility','audio_sync','art_direction')
ESSENTIAL=('semantic_action','legibility','audio_sync')
def check(doc,video_exists=True):
 errors=[]
 if not isinstance(doc,dict):return ['Review must be JSON object']
 if doc.get('review_status')!='watched_and_listened':errors.append('review_status must be watched_and_listened after actual video inspection')
 if not isinstance(doc.get('video_duration_s'),(int,float)) or not (0<doc['video_duration_s']<36000):errors.append('video_duration_s invalid')
 if not isinstance(doc.get('scenes'),list) or not doc['scenes']:return errors+['scenes must contain per-scene reviews']
 ids=set()
 for i,s in enumerate(doc['scenes']):
  t=f'scenes[{i}]'
  if not isinstance(s,dict):errors.append(f'{t} must be object');continue
  sid=s.get('id')
  if not isinstance(sid,str) or not sid.strip() or sid in ids:errors.append(f'{t}: id absent or duplicate')
  ids.add(sid)
  st=s.get('start_s');en=s.get('end_s')
  if not all(isinstance(v,(int,float)) and math.isfinite(v) for v in (st,en)) or not (0<=st<en<=doc.get('video_duration_s',0)+.5):errors.append(f'{t}: invalid timestamps')
  scores=s.get('scores',{})
  for key in RUBRIC:
   if scores.get(key) not in (0,1,2) or type(scores.get(key)) is bool:errors.append(f'{t}: missing/invalid {key} score 0..2')
  if any(scores.get(key) !=2 for key in ESSENTIAL):errors.append(f'{t}: semantic_action, legibility, audio_sync each require score 2')
  if any(scores.get(key)==0 for key in RUBRIC):errors.append(f'{t}: zero rubric score requires rework')
  for field in ('observed_motion','result_on_screen','caption_audio_evidence','improvement_note'):
   if not isinstance(s.get(field),str) or len(s.get(field,'').strip())<12:errors.append(f'{t}: missing {field} evidence')
  if s.get('unresolved_severe_defect'):errors.append(f'{t}: unresolved severe defect')
 if doc.get('unresolved_defects'):errors.append('Film has unresolved defects')
 if not doc.get('watched_full_audio'):errors.append('Must listen to full audio')
 if not doc.get('viewed_rendered_frames'):errors.append('Must inspect actual rendered frames')
 if not doc.get('watched_motion_between_frames'):errors.append('Must watch action beyond contact-sheet stills')
 return errors

def main():
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument('review',type=Path);p.add_argument('--video',type=Path,required=True)
 a=p.parse_args();errors=[]
 if not a.video.is_file():errors.append('MP4 does not exist')
 else:
  try:
   out=subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=codec_name','-of','default=noprint_wrappers=1:nokey=1',str(a.video)],stderr=subprocess.STDOUT,text=True).strip()
   if not out:errors.append('MP4 missing video stream')
  except Exception as e:errors.append(f'Could not verify video with ffprobe: {e}')
 try:doc=json.loads(a.review.read_text(encoding='utf-8'));errors.extend(check(doc))
 except Exception as e:errors.append(f'Review invalid: {e}')
 for e in errors:print('FAIL:',e)
 if errors:return 1
 print('PASS: editorial report completeness and scores checked against existing media. This is NOT automated visual certification.');return 0
if __name__=='__main__':sys.exit(main())
