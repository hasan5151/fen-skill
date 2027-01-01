#!/usr/bin/env python3
"""Editorial plan linter: shot-world diversity + verifiable action proof (NOT visual certification)."""
import argparse
import json
import math
import sys
from collections import Counter
from pathlib import Path
from validate_storyboard_v3 import check as check_v3, finite

FAMILIES={'environment','macro','character_action','technical_mechanism','metaphor','comparison','payoff','transition_bridge'}
SCALES={'wide','medium','close','extreme_close','top_down'}

def filled(s, length=8):return isinstance(s,str) and len(s.strip())>=length

def check(doc):
 errors,warnings=check_v3(doc)
 if not isinstance(doc,dict) or not isinstance(doc.get('scenes'),list):return errors,warnings
 scenes=doc['scenes'];families=[];worlds=[];scales=[]
 fps=doc.get('project',{}).get('fps',30) if isinstance(doc.get('project'),dict) else 30
 if not finite(fps) or fps<=0:return errors+['project.fps must be positive'],warnings
 for i,s in enumerate(scenes):
  if not isinstance(s,dict):continue
  tag=f'scenes[{i}]'
  fam=s.get('shot_family');scale=s.get('camera_scale');world=s.get('visual_world')
  if fam not in FAMILIES:errors.append(f'{tag}.shot_family invalid');
  else:families.append(fam)
  if scale not in SCALES:errors.append(f'{tag}.camera_scale invalid')
  else:scales.append(scale)
  if not filled(world,12):errors.append(f'{tag}.visual_world must describe real scene geography, not just background color')
  else:worlds.append(world.strip().lower())
  for field in ('primary_actor_id','proof_of_result','transition_motive'):
   minimum=3 if field=='primary_actor_id' else 16
   if not filled(s.get(field),minimum):errors.append(f'{tag}.{field} missing/too vague')
  proof=s.get('keyframe_proof')
  if not isinstance(proof,dict) or any(not filled(proof.get(k),16) for k in ('before','action','after')):
   errors.append(f'{tag}.keyframe_proof needs concrete before/action/after drawings')
  cue=s.get('narration_cue_s')
  st=s.get('start_s');en=s.get('end_s')
  if not finite(cue) or not finite(st) or not finite(en) or not(st<=cue<=en):
   errors.append(f'{tag}.narration_cue_s must be within shot interval')
  reveal=s.get('reveal_frame');settle=s.get('settle_frame');exitf=s.get('exit_frame')
  duration=(en-st)*fps if finite(st) and finite(en) else 0
  if not all(finite(x) for x in (reveal,settle,exitf)) or not(0<=reveal<settle<exitf<=duration+1):
   errors.append(f'{tag}: reveal_frame < settle_frame < exit_frame <= scene duration required')
  else:
   if exitf-settle<12:
    errors.append(f'{tag}: result is cut before 12-frame legible settling hold')
   if settle-reveal<10:warnings.append(f'{tag}: main event unfolds in <10 frames; inspect whether meaning is legible')
  motion=s.get('motion_beats')
  semantic=[b for b in motion if isinstance(b,dict) and b.get('kind')=='semantic'] if isinstance(motion,list) else []
  if not semantic:errors.append(f'{tag}: no semantic motion beat')
  if any(b.get('kind')=='semantic' and not filled(b.get('property_change'),12) for b in semantic):
   errors.append(f'{tag}: motion property_change must explain actual state changes')
  if isinstance(s.get('text_elements'),list):
   giant=sum(1 for x in s['text_elements'] if isinstance(x,dict) and x.get('role')=='headline')
   if giant>2:warnings.append(f'{tag}: multiple headlines can crowd animation')
 # A format with one room and a locked camera (skill hoca-selin) sets project.fixed_stage.
 # Only the variety quotas below are skipped; sizes, timing, action proof and settling holds above still apply.
 if isinstance(doc.get('project'),dict) and doc['project'].get('fixed_stage') is True:return errors,warnings
 # Do not enforce shot quotas on micro videos; compare only long-enough films
 if len(scenes)>=4:
  if len(set(families))<3:errors.append('shot variety: at least 3 meaningful shot_family types required for 4+ scenes')
  if len(set(scales))<3:errors.append('camera variety: at least 3 camera scales required for 4+ scenes')
 if len(scenes)>=5:
  for f,c in Counter(families).items():
   if c > len(scenes)/2:errors.append(f'shot variety: {f} dominates {c}/{len(scenes)} shots; redesign, do not add filler cuts')
 for i in range(2,len(scenes)):
  if i<len(families) and families[i]==families[i-1]==families[i-2]:
   errors.append(f'shot variety: three consecutive {families[i]} shots ({i-1}-{i+1})')
  if i<len(worlds) and worlds[i]==worlds[i-1]==worlds[i-2]:
   errors.append('visual world repeats across three successive shots; change viewpoint or environment purpose')
 return errors,warnings

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('storyboard',type=Path);args=p.parse_args()
 try: doc=json.loads(args.storyboard.read_text(encoding='utf-8'))
 except (OSError,ValueError) as exc:print('FAIL:',exc);return 1
 errors,warnings=check(doc)
 for m in warnings:print('WARN:',m)
 for m in errors:print('FAIL:',m)
 print(f'{"PASS" if not errors else "FAIL"}: v4 storyboard, {len(errors)} errors, {len(warnings)} warnings. This checks planned claims only.')
 return 1 if errors else 0
if __name__=='__main__':sys.exit(main())
