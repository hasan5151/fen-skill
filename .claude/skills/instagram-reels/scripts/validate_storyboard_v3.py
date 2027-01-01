#!/usr/bin/env python3
"""V3 storyboard gate: inherited semantic lint + story continuity, hook, result and text layout.

This validates *declared plans*. It cannot prove the corresponding video shows the action.
"""
from __future__ import annotations
import argparse
import json
import math
import sys
from pathlib import Path
from validate_storyboard_v2 import check as check_v2

PHASES = {'setup', 'obstacle', 'intervention', 'payoff', 'explanation'}
ROLES = {'headline', 'support', 'caption', 'nonessential'}
MIN_PX = {'headline': 64, 'support': 42, 'caption': 50}

def is_text(value, minimum=12):
    return isinstance(value, str) and len(value.strip()) >= minimum

def finite(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)

def bbox_ok(b):
    return isinstance(b, list) and len(b)==4 and all(finite(x) for x in b) and \
        0 <= b[0] < 1 and 0 <= b[1] < 1 and 0 < b[2] <= 1-b[0] and 0 < b[3] <= 1-b[1]

def check(doc):
    errors, warnings = check_v2(doc)
    if not isinstance(doc, dict):
        return errors, warnings
    project = doc.get('project', {})
    if not isinstance(project, dict):
        return errors, warnings
    mode = project.get('narrative_mode')
    if mode not in ('story', 'explainer'):
        errors.append('project.narrative_mode must be story or explainer')
    if not is_text(project.get('throughline'), 12):
        errors.append('project.throughline must identify a concrete idea/object carried to the end')
    scenes = doc.get('scenes', [])
    if not isinstance(scenes, list):
        return errors, warnings
    anchors = []
    phases = []
    for i, s in enumerate(scenes):
        if not isinstance(s, dict):
            continue
        prefix = f'scenes[{i}]'
        if not is_text(s.get('story_anchor'), 3):
            errors.append(f'{prefix}.story_anchor: persistent person/object/concept ID required')
        else:
            anchors.append(s['story_anchor'].strip().lower())
        phase = s.get('narrative_phase')
        if phase not in PHASES:
            errors.append(f'{prefix}.narrative_phase must be one of {sorted(PHASES)}')
        else:
            phases.append(phase)
        if i and not is_text(s.get('handoff_from_previous'), 16):
            errors.append(f'{prefix}.handoff_from_previous: say exactly what is carried from previous scene')
        if not is_text(s.get('visible_consequence'), 16):
            errors.append(f'{prefix}.visible_consequence: describe the visually verifiable result')
        focal = s.get('focal_bbox')
        if not bbox_ok(focal):
            errors.append(f'{prefix}.focal_bbox: normalized [x,y,w,h] within screen required')
        else:
            area = focal[2]*focal[3]
            if area < 0.12:
                errors.append(f'{prefix}.focal_bbox: focal action too small ({area:.1%} of frame); enlarge/reshape scene')
            if focal[2] < .34 and focal[3] < .34:
                errors.append(f'{prefix}.focal_bbox: tiny focal object; neither width nor height reaches 34%')
        text_items = s.get('text_elements')
        if not isinstance(text_items, list):
            errors.append(f'{prefix}.text_elements must be a list (can be empty)')
            continue
        active_words = 0
        for j, item in enumerate(text_items):
            tag = f'{prefix}.text_elements[{j}]'
            if not isinstance(item, dict):
                errors.append(f'{tag}: text element must be object'); continue
            role = item.get('role')
            if role not in ROLES:
                errors.append(f'{tag}.role must be one of {sorted(ROLES)}'); continue
            txt = item.get('text')
            if not isinstance(txt, str) or not txt.strip():
                errors.append(f'{tag}.text must be populated'); continue
            size = item.get('font_px')
            if not finite(size) or size < 12:
                errors.append(f'{tag}.font_px must be a numeric pixel size >=12'); continue
            if role in MIN_PX and size < MIN_PX[role]:
                errors.append(f'{tag}: {role} font {size}px < {MIN_PX[role]}px mobile default')
            if role == 'nonessential':
                if item.get('critical', True):
                    errors.append(f'{tag}: nonessential tiny text cannot carry essential meaning')
                if size < 34:
                    warnings.append(f'{tag}: {size}px nonessential label may not be readable on a phone')
            b = item.get('bbox')
            if not bbox_ok(b):
                errors.append(f'{tag}.bbox: normalized [x,y,w,h] required')
            elif item.get('critical', role != 'nonessential'):
                if b[0] < .055 or b[0]+b[2] > .94:
                    errors.append(f'{tag}: critical text in side overlay/safe margin')
                if b[1] < .095 or b[1]+b[3] > .87:
                    errors.append(f'{tag}: critical text in top/bottom platform UI region')
            if role != 'caption':
                active_words += len(txt.split())
        if active_words > 19:
            warnings.append(f'{prefix}: {active_words} non-caption words; visual may become text slide')
        if i == 0:
            if s.get('hook_event_visible') is not True:
                errors.append(f'{prefix}.hook_event_visible must be true; hook cannot be only a question/title')
            beats = s.get('motion_beats')
            start = s.get('start_s')
            if isinstance(beats, list) and finite(start):
                times = [b.get('at_s') for b in beats if isinstance(b,dict) and b.get('kind')=='semantic' and finite(b.get('at_s'))]
                if not times or min(times)-start > 1.5:
                    errors.append(f'{prefix}: first semantic action must start by 1.5s, preferably immediately')
    if mode == 'story' and len(scenes) >= 3:
        if not phases or phases[0] != 'setup':
            errors.append('story must begin with a setup event, not a series of slogans')
        if phases and phases[-1] != 'payoff':
            errors.append('story must finish with visible payoff/resolution')
        if 'intervention' not in phases:
            errors.append('story requires a visible intervention/action showing what changes')
        if len(scenes) >= 4 and 'obstacle' not in phases:
            errors.append('story requires a visibly consequential obstacle before intervention')
    if scenes and isinstance(scenes[-1], dict):
        if scenes[-1].get('outcome_demonstrated') is not True:
            errors.append('last scene must demonstrate the result on screen, not just say a moral/CTA')
    if len(anchors) > 1:
        from collections import Counter
        _, count = Counter(anchors).most_common(1)[0]
        if count < math.ceil(len(anchors)*.5):
            errors.append('Story anchor changes too often; keep a persistent object/subject across at least half the scenes')
    return errors, warnings

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('storyboard', type=Path)
    args = p.parse_args()
    try:
        data = json.loads(args.storyboard.read_text(encoding='utf-8'))
    except (ValueError, OSError) as e:
        print('FAIL:',e); return 1
    errors, warnings = check(data)
    for w in warnings: print('WARN:',w)
    for e in errors: print('FAIL:',e)
    if errors:
        print(f'FAIL: {len(errors)} problems, {len(warnings)} warnings; this inspects a plan only')
        return 1
    print(f'PASS: v3 storyboard plan: {len(data["scenes"])} scenes, {len(warnings)} warning(s)')
    print('IMPORTANT: actual rendered action and text sizes must be verified in frames.')
    return 0

if __name__=='__main__': sys.exit(main())
