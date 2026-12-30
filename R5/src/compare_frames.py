"""Compare a full set of Cycles plates to a separate low-sample rebuild.

The test ignores the ordering of the second set, ranks all reference images
for each delivered PNG and only then checks the selected name. It catches a
swapped camera, a stale render or a duplicated plate. The small RGB samples
show broad composition, not pixel-level identity, geometry or colour calibration.
"""
import argparse
import hashlib
import json
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageStat

sys.dont_write_bytecode = True
from campus_book import BOOK

ROOT = Path(__file__).resolve().parent.parent
SAMPLE = (80, 50)


def load(folder, key):
    base = 'campus/renders' if key.startswith('X') else 'renders'
    path = folder / base / (key + '.png')
    with Image.open(path) as image:
        if image.mode != 'RGB' or image.format != 'PNG':
            raise ValueError('Expected an RGB PNG for ' + key)
        sample = image.resize(SAMPLE, Image.Resampling.BOX)
        size = image.size
    with path.open('rb') as source:
        sha = hashlib.file_digest(source, 'sha256').hexdigest()
    return sample, size, sha


def delta(a, b):
    return sum(ImageStat.Stat(ImageChops.difference(a, b)).mean) / 3


def compare(source, reference):
    if source.resolve() == reference.resolve():
        raise ValueError('Use a separate --draft build as the reference.')
    labels = [row[0] for row in BOOK]
    refs = {key: load(reference, key) for key in labels}
    if len(refs) != 60 or len({v[2] for v in refs.values()}) != len(labels):
        raise ValueError('Expected sixty different reference PNG files.')
    checked = []
    for key in labels:
        sample, size, sha = load(source, key)
        _, other, other_sha = refs[key]
        if not size[0] > other[0] or sha == other_sha:
            raise ValueError('Rebuild a smaller draft for ' + key)
        # Compare all pairs without a name, index or aspect-ratio preference.
        scores = sorted((delta(sample, frame[0]), candidate)
                        for candidate, frame in refs.items())
        best, name = scores[0]
        runner_up, next_name = scores[1]
        checked.append({
            'key': key, 'size': size, 'sha256': sha, 'referenceSize': other,
            'referenceSha256': other_sha, 'nearest': name, 'next': next_name,
            'meanAbsoluteDifference': round(best, 4),
            'nextDifference': round(runner_up, 4),
            'uniqueMatch': name == key and runner_up > best + 1e-6,
        })
    matches = sum(row['uniqueMatch'] for row in checked)
    return {
        'method': 'Mean absolute difference on 80 by 50 box-filtered RGB samples, 0 to 255, all camera pairs',
        'pairs': len(labels) ** 2, 'correct': matches,
        'maxDifference': max(r['meanAbsoluteDifference'] for r in checked),
        'minMargin': round(min(r['nextDifference']-r['meanAbsoluteDifference'] for r in checked), 4),
        'frames': checked
    }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('reference', type=Path, help='Path to the independent draft project')
    p.add_argument('--source', type=Path, default=ROOT)
    p.add_argument('--output', type=Path, default=ROOT/'checks'/'frame-comparison.json')
    a = p.parse_args()
    result = compare(a.source, a.reference)
    a.output.parent.mkdir(parents=True, exist_ok=True)
    a.output.write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print('Matching views', result['correct'], 'of 60. Maximum channel difference',
          result['maxDifference'], 'smallest gap to another camera', result['minMargin'])
    issues = [r['key'] for r in result['frames'] if not r['uniqueMatch']]
    if issues:
        raise SystemExit('Inspect the following camera names: ' + ', '.join(issues))


if __name__ == '__main__':
    main()
