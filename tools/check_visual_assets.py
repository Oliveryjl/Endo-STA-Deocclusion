"""Validate archived image identities and controlled-occlusion pairing."""
from pathlib import Path
import hashlib
import json
import numpy as np
from PIL import Image

SITE = Path(__file__).resolve().parents[1]/'docs'
manifest = json.loads((SITE/'assets/results/manifest.json').read_text(encoding='utf-8'))
paths = set()
for entry in manifest['files']:
    path = (SITE/entry['asset']).resolve()
    if not path.is_relative_to(SITE.resolve()):
        raise ValueError('Asset path escapes the site')
    if entry['asset'] in paths:
        raise ValueError('Duplicate asset entry')
    paths.add(entry['asset'])
    if hashlib.sha256(path.read_bytes()).hexdigest() != entry['sha256']:
        raise ValueError('Archive bytes changed: '+entry['asset'])
    with Image.open(path) as image:
        if list(image.size) != entry['dimensions']:
            raise ValueError('Dimensions changed: '+entry['asset'])
        if any(key.lower() in ('exif','xml:com.adobe.xmp') for key in image.info):
            raise ValueError('Review embedded metadata: '+entry['asset'])

def rgb(asset):
    with Image.open(SITE/asset) as image:
        return np.asarray(image.convert('RGB')).copy()

for case in manifest['cases']:
    source, reference = rgb(case['input']), rgb(case['reference'])
    with Image.open(SITE/case['mask']) as image:
        mask = np.asarray(image.convert('L')) > 127
    if not mask.any() or mask.shape != source.shape[:2]:
        raise ValueError('Invalid controlled mask')
    if not np.array_equal(source[~mask],reference[~mask]) or not (source[mask] == 0).all():
        raise ValueError('Input does not match the reference and black occlusion')
    for asset in case['methods'].values():
        if rgb(asset).shape != source.shape:
            raise ValueError('Output dimensions differ')
native = manifest['native']
if rgb(native['input']).shape != rgb(native['output']).shape:
    raise ValueError('Native pair dimensions differ')
print(f'Visual archive: PASS ({len(paths)} exact file hashes; {len(manifest["cases"])} complete paired cases; native pair)')
