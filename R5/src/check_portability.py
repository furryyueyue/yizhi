"""Read the three saved Blender projects with automatic execution disabled.
Check models for external media dependencies and pair Blender's PNG stamps
with the cameras and markers in the actual files. Does not save any scene.
Requires Python 3.11+, Pillow and Blender 4.3.2 for the same PNG metadata.
"""
import argparse
import hashlib
import json
from pathlib import Path
import struct
import subprocess
import sys

HERE = Path(__file__).resolve()
ROOT = HERE.parents[1]
PREFIX = 'YIZHI_STRUCTURE='


def require(ok, message):
    if not ok:
        raise ValueError(message)


def in_blender():
    import bpy
    data = bpy.data
    media = {group: len(getattr(data, group)) for group in
             ('images', 'libraries', 'movieclips', 'sounds', 'volumes', 'cache_files')}
    fonts = {}
    for font in data.fonts:
        if font.filepath == '<builtin>':
            continue
        require(font.packed_file and font.packed_file.size, 'Font must be packed: '+font.name)
        fonts[font.name] = hashlib.sha256(bytes(font.packed_file.data)).hexdigest()
    cameras = {}
    for scene in data.scenes:
        for marker in scene.timeline_markers:
            if marker.camera and marker.camera.get('plate'):
                key = marker.camera['plate']
                require(key not in cameras, 'Duplicate camera '+key)
                cameras[key] = dict(scene=scene.name, camera=marker.camera.name, frame=marker.frame)
    report = dict(file=Path(data.filepath).name, blender=bpy.app.version_string,
                  externalMedia=media, packedFonts=fonts, cameras=cameras,
                  autoScripts=sum(bool(t.use_module) for t in data.texts))
    print(PREFIX + json.dumps(report, separators=(',', ':')), flush=True)


def digest(path):
    with path.open('rb') as source:
        return hashlib.file_digest(source, 'sha256').hexdigest()


def read_blend(path, program):
    args = [str(program), '-b', '--factory-startup', '--disable-autoexec', '-noaudio',
            '-t', '2', str(path), '--python-exit-code', '1', '-P', str(HERE), '--', '--blend-audit']
    result = subprocess.run(args, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    data = result.stdout.decode('utf8', errors='replace')
    require(result.returncode == 0, data[-1200:])
    lines = [v for v in data.splitlines() if v.startswith(PREFIX)]
    require(len(lines) == 1, 'No inspection results: '+path.name)
    report = json.loads(lines[0][len(PREFIX):])
    require(report['file'] == path.name and not report['autoScripts'], path.name)
    require(not any(report['externalMedia'].values()), str(report['externalMedia']))
    report['sha256'] = digest(path)
    return report


def read_glb(path):
    with path.open('rb') as source:
        magic, version, total, size, kind = struct.unpack('<4sIII4s', source.read(20))
        require((magic, version, total, kind) == (b'glTF', 2, path.stat().st_size, b'JSON'), path.name)
        doc = json.loads(source.read(size))
        length, tag = struct.unpack('<I4s', source.read(8))
        require(tag == b'BIN\0' and source.tell()+length == total, path.name)
        buffers = doc.get('buffers', [])
        require(len(buffers) == 1 and 'uri' not in buffers[0], path.name)
        require(0 <= length-buffers[0]['byteLength'] <= 3, 'Inconsistent buffer: '+path.name)
        require(not doc.get('images') and not doc.get('textures'), path.name)
    return dict(file=path.name, sha256=digest(path), embeddedBufferBytes=length, externalBuffers=0, images=0)


def unpack_stamp(s):
    # Blender writes some UTF-8 labels in PNG tEXt chunks read as Latin-1.
    try:
        return s.encode('latin1').decode('utf8')
    except UnicodeError:
        return s


def main():
    from PIL import Image
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--blender', default='blender')
    p.add_argument('--root', type=Path, default=ROOT)
    p.add_argument('--output', type=Path)
    a = p.parse_args()
    root = a.root.resolve()
    models = [root/'campus/Yizhi-Campus-R5.blend', root/'models/Yizhi-Daylight.blend',
              root/'play/Xiaoyan.blend']
    allowed = {digest(path) for path in (root/'assets/type').glob('*.otf')}
    reports = []
    for model in models:
        report = read_blend(model, a.blender)
        require(set(report['packedFonts'].values()) <= allowed, 'Unknown typeface: '+model.name)
        reports.append(report)
        print('Packed resources checked:', model.name, flush=True)
    exports = [read_glb(path) for folder in ('campus', 'models', 'play')
               for path in sorted((root/folder).rglob('*.glb'))]
    require(len(exports) == 9, 'Expected nine GLB files')
    views = []
    for directory, project, count in zip(('campus/renders', 'renders'), reports, (36, 24)):
        files = sorted((root/directory).glob('*.png'))
        require(len(files) == count, 'Incomplete renders in '+directory)
        for path in files:
            key = path.stem
            expected = project['cameras'][key]
            with Image.open(path) as image:
                stamp = image.info
                require(34853 not in image.getexif(), 'GPS EXIF tag: '+key)
                require(Path(stamp['File'].replace('\\', '/')).name == project['file'], 'File: '+key)
                require(unpack_stamp(stamp['Camera']) == expected['camera'], 'Camera: '+key)
                require(unpack_stamp(stamp['Scene']) == expected['scene'], 'Scene: '+key)
                require(int(stamp['Frame']) == expected['frame'], 'Frame: '+key)
            views.append(dict(key=key, frame=expected['frame'], sha256=digest(path)))
    require(len({r['key'] for r in views}) == 60, 'Non-unique images')
    out = a.output or root/'checks/portability.json'
    out.parent.mkdir(parents=True, exist_ok=True)
    report = dict(projects=reports, exports=exports, images=views, matchingStamps=len(views),
                  modelMediaReferences=0, embeddedFontsChecked=True, renderExifGpsEntries=0)
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2)+'\n', encoding='utf8')
    print('PASS three projects, nine GLBs, sixty camera, scene, project and frame stamps')


if __name__ == '__main__':
    if '--blend-audit' in sys.argv and 'bpy' in sys.modules:
        in_blender()
    else:
        main()
