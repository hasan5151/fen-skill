#!/usr/bin/env python3
"""2D Reels semantic storyboard linter. This validates a PLAN, not rendered motion.

python validate_storyboard_v2.py work/storyboard.json
"""
from __future__ import annotations
import argparse
import json
import math
import sys
from collections import Counter
from pathlib import Path

DECORATIVE = {'fade', 'opacity', 'slide', 'zoom', 'scale', 'rotate',
              'bounce', 'shake', 'spin', 'parallax', 'title', 'transition',
              'fade-in', 'slide-in', 'typewriter'}

def filled(obj, key):
    return isinstance(obj, dict) and isinstance(obj.get(key), str) and len(obj[key].strip()) >= 7

def finite(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)

def check(doc):
    errors, warnings = [], []
    if not isinstance(doc, dict):
        return ['Document must be a JSON object'], warnings
    p = doc.get('project')
    if not isinstance(p, dict):
        return ['project must be an object'], warnings
    for key in ('title', 'style_direction'):
        if not filled(p, key):
            errors.append(f'project.{key}: descriptive nonempty text required')
    if not isinstance(p.get('language'), str) or not p['language'].strip():
        errors.append('project.language: language tag required')
    if p.get('animation_dimension') not in ('2d', '3d'):
        errors.append("project.animation_dimension must be '2d' or '3d'")
    fps = p.get('fps')
    if not finite(fps) or fps <= 0:
        errors.append('project.fps must be positive')
    resolution = p.get('resolution')
    if not isinstance(resolution, dict) or not finite(resolution.get('width')) or not finite(resolution.get('height')):
        errors.append('project.resolution must contain numeric width/height')
    elif resolution['height'] <= resolution['width']:
        errors.append('project.resolution is not portrait')
    scenes = doc.get('scenes')
    if not isinstance(scenes, list) or not scenes:
        return errors + ['scenes must be a nonempty list'], warnings
    previous_end = 0
    ids, signatures = set(), []
    for i, scene in enumerate(scenes):
        name = f'scenes[{i}]'
        if not isinstance(scene, dict):
            errors.append(f'{name} must be an object')
            continue
        sid = scene.get('id')
        if not isinstance(sid, str) or not sid.strip():
            errors.append(f'{name}.id missing')
        elif sid in ids:
            errors.append(f'{name}.id duplicate: {sid}')
        ids.add(sid)
        for key in ('spoken_text', 'visual_goal', 'focal_object', 'before_state',
                    'semantic_action', 'after_state', 'composition', 'layout_signature', 'caption_mode'):
            if not filled(scene, key):
                errors.append(f'{name}.{key} must describe concrete content (>=7 chars)')
        sig = scene.get('layout_signature')
        if isinstance(sig, str) and sig.strip():
            signatures.append(sig.lower().strip())
        start, end = scene.get('start_s'), scene.get('end_s')
        if not (finite(start) and finite(end) and 0 <= start < end):
            errors.append(f'{name}: invalid start_s/end_s')
            start, end = 0, 0
        else:
            if start - previous_end > 0.15:
                errors.append(f'{name}: unexplained timing gap {start-previous_end:.2f}s')
            if previous_end - start > 0.30:
                warnings.append(f'{name}: overlap {previous_end-start:.2f}s; make transition deliberate')
            previous_end = end
        beats = scene.get('motion_beats')
        if not isinstance(beats, list) or not beats:
            errors.append(f'{name}.motion_beats: at least one semantic action required')
            continue
        semantic = []
        for j, beat in enumerate(beats):
            label = f'{name}.motion_beats[{j}]'
            if not isinstance(beat, dict):
                errors.append(f'{label}: object required'); continue
            for key in ('actor', 'action', 'meaning', 'property_change'):
                if not filled(beat, key):
                    errors.append(f'{label}.{key} must describe specific visual motion')
            kind = beat.get('kind')
            if kind not in ('semantic', 'supporting'):
                errors.append(f'{label}.kind must be semantic or supporting')
            at, until = beat.get('at_s'), beat.get('end_s')
            if not (finite(at) and finite(until) and start <= at < until <= end):
                errors.append(f'{label} timing must be inside scene and end after start')
            if kind == 'semantic':
                action = str(beat.get('action', '')).lower().strip()
                # Only catch obvious placeholder motion. Semantic quality still needs watching.
                if action in DECORATIVE:
                    errors.append(f'{label}: decorative action labeled semantic ({action})')
                else:
                    semantic.append(beat)
        if not semantic:
            errors.append(f'{name}: no actual semantic motion beat')
        if scene.get('before_state', '').strip().lower() == scene.get('after_state', '').strip().lower():
            errors.append(f'{name}: before_state and after_state identical')
    for sig, count in Counter(signatures).items():
        if count >= 3:
            errors.append(f'layout_signature {sig!r} repeated {count}x; redesign unless documented multi-stage continuous mechanism')
    if len(scenes) >= 4 and len(set(signatures)) / len(scenes) < 0.6:
        warnings.append('Very little layout variety (<60% distinct). Check that continuing scenes are genuinely advancing one mechanism.')
    return errors, warnings

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('storyboard', type=Path)
    args = parser.parse_args()
    try:
        doc = json.loads(args.storyboard.read_text(encoding='utf-8'))
    except (OSError, ValueError) as exc:
        print(f'FAIL: {exc}'); return 1
    errors, warnings = check(doc)
    for w in warnings: print(f'WARN: {w}')
    for e in errors: print(f'FAIL: {e}')
    if errors:
        print(f'FAIL: {len(errors)} scene-planning error(s); this does not inspect final video')
        return 1
    print(f'PASS: {len(doc["scenes"])} scenes pass semantic plan lint ({len(warnings)} warnings)')
    print('NOTE: Rendered audiovisual quality MUST be inspected separately.')
    return 0

if __name__ == '__main__':
    sys.exit(main())
