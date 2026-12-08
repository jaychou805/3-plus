"""Read-only SKU asset discovery on the user's design share."""
import argparse
import json
import os
import re
import time
from collections import deque
from pathlib import Path

def discover(root, sku, seconds):
    pattern = re.compile(r"(?<!\d)" + re.escape(sku) + r"(?!\d)", re.I)
    queue = deque([(root, False)])
    folders, images, errors = [], [], []
    started = time.monotonic()
    visited = 0
    while queue and time.monotonic() - started < seconds:
        current, inherited = queue.popleft()
        try:
            with os.scandir(current) as entries:
                for entry in entries:
                    matched = inherited or bool(pattern.search(entry.name))
                    if entry.is_dir(follow_symlinks=False):
                        if not inherited and matched:
                            folders.append(entry.path)
                        queue.append((entry.path, matched))
                    elif matched and Path(entry.name).suffix.lower() in {'.jpg', '.jpeg', '.png', '.webp'}:
                        images.append({'path': entry.path, 'bytes': entry.stat().st_size})
            visited += 1
        except OSError as exc:
            errors.append({'path': current, 'error': str(exc)})
    return {'sku': sku, 'root': root, 'complete': not queue and not errors,
            'remaining_directories': len(queue), 'visited_directories': visited,
            'folders': folders, 'images': images, 'errors': errors}

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('sku')
    parser.add_argument('--root', required=True, help='Authorized local or network image directory')
    parser.add_argument('--seconds', type=float, default=90)
    parser.add_argument('--output', required=True)
    args = parser.parse_args()
    if not args.sku.strip() or args.seconds <= 0:
        parser.error('SKU must be nonempty and seconds positive')
    result = discover(args.root, args.sku.strip(), args.seconds)
    destination = Path(args.output)
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps({'complete': result['complete'], 'folders': result['folders'],
                      'image_count': len(result['images']), 'errors': result['errors'],
                      'manifest': str(destination)}, ensure_ascii=False))
