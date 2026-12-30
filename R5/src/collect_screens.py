"""Gather original PNGs from the offline browser checks and verify the hashes.
Can also make a small, separate ZIP of all screenshots and in-game photographs.
"""
import argparse
import hashlib
import json
from pathlib import Path
import zipfile

ROOT = Path(__file__).resolve().parent.parent
GAME = dict([
    ('cover', 'cover'), ('third', 'start'), ('overlook', 'overview'),
    ('spots', 'book'), ('room-E', 'roomE'), ('room-F', 'roomF'),
    ('phone-cover', 'phoneCover'), ('phone', 'phone'),
    ('phone-horizontal', 'landscape'), ('phone-overview', 'phoneOverview'),
    ('camera', 'cleanPhoto')])
GUIDE = {'front.png', 'group-8.png', 'group-9.png', 'group-16.png',
         'group-19.png', 'portrait.png', 'touch-south.png'}


def check(ok, hint):
    if not ok:
        raise ValueError(str(hint))


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def inventory(root):
    def report(stem):
        path = root/'checks'/(stem+'.json')
        return json.loads(path.read_text(encoding='utf-8'))
    game = report('game-browser')
    book = report('guide-browser')
    photos = report('all-photos')
    for data in (game, book, photos):
        check(data['offline'] and not data['errors'] and not data['externalRequests'], data['file'])
        check(sha(root/data['file']) == data['sha256'], data['file'])
    check(game['scope'] == 'all' and game['touch']['simultaneousSticks'], 'full browser checks')
    check(set(book['screenHashes']) == GUIDE, 'seven lookbook captures')
    check(len(photos['photos']) == 16 and photos['firstPerson'], 'each of the sixteen views')
    keys = {}
    for filename, ident in GAME.items():
        keys['screens/'+filename+'.png'] = game[ident]['sha256']
    for filename in sorted(GUIDE):
        keys['guide/'+filename] = book['screenHashes'][filename]
    for i, row in enumerate(photos['photos'], start=1):
        keys['photos/%02d-%s.png' % (i, row['card'])] = row['sha256']
    check(len(keys) == len(set(keys.values())) == 34, 'duplicate or missing original')
    return keys


def verify(root):
    entries = inventory(root)
    for name, digest in entries.items():
        path = root/'docs'/name
        check(sha(path) == digest, name)
    for name in ['R5-Game.png', 'R5-Album.png']:
        entries[name] = sha(root/'docs'/name)
    return entries


def gather(root, game_path, guide_path):
    pairs = {'screens': game_path, 'guide': guide_path}
    data = inventory(root)
    tasks = []
    for key, digest in data.items():
        folder, name = key.split('/')
        if folder not in pairs:
            continue
        source = pairs[folder]/name
        target = root/'docs'/key
        check(sha(source) == digest, source)
        if target.exists():
            check(sha(target) == digest, 'Preserve the old capture before replacing '+str(target))
        else:
            tasks.append((source, target))
    for source, target in tasks:
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open('xb') as stream:
            stream.write(source.read_bytes())


README = """白檐拾光 · 一职校园 R5 日光版
先看 R5-Game.png 学操作，再看 R5-Album.png 选取景点。

screens 文件夹
  third 是第三人称，camera 是游戏相机导出的干净照片。
  overlook 是全景，spots 是取景册，cover 是封面。
  phone 系列是模拟触屏的封面、横竖屏和全景。没有做手机真机测试。
  room-E 和 room-F 分别为独立虚构的食堂与教室。

guide 文件夹
  front 是整校分区首页，group 系列是编号分区。
  portrait 和 touch-south 展示模拟竖屏和点选后的界面。

photos 文件夹
  16 次第一人称拍照导出的原始 PNG，顺序与游戏取景册一致。
  这套场景采用美术比例，不能用于真实校园导航。

原始 PNG 已与断网浏览器的测试记录逐一比对。根目录两张长图是排版后的选图。
SHA256SUMS.txt 列出压缩包内其余文件的 SHA-256。
"""


def archive(root, target):
    items = verify(root)
    check(not target.exists() and root.resolve() not in target.resolve().parents,
          'Create a new ZIP outside the project directory.')
    prefix = 'Yizhi-R5-Screens/'
    files = {name: (root/'docs'/name).read_bytes() for name in items}
    files['README.txt'] = README.encode('utf-8')
    files['SHA256SUMS.txt'] = ''.join(
        hashlib.sha256(content).hexdigest()+'  '+name+'\n'
        for name, content in files.items()).encode('ascii')
    with zipfile.ZipFile(target, 'x', compression=zipfile.ZIP_STORED) as z:
        for name, content in files.items():
            z.writestr(prefix+name, content)
    with zipfile.ZipFile(target) as z:
        check(z.testzip() is None, 'CRC')
        check(len(z.namelist()) == len(files), 'ZIP inventory')
        for name, content in files.items():
            check(z.read(prefix+name) == content, name)
    print('Verified 36 PNGs, notes and checksums', target.name, target.stat().st_size, sha(target))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root', type=Path, default=ROOT)
    p.add_argument('--game', type=Path, help='Directory from check_game.py --shots')
    p.add_argument('--guide', type=Path, help='Directory from check_guide.py --shots')
    p.add_argument('--build', type=Path, help='New picture ZIP outside the project')
    a = p.parse_args()
    if bool(a.game) != bool(a.guide):
        p.error('Use both --game and --guide to gather shots.')
    if a.game:
        gather(a.root, a.game, a.guide)
    if a.build:
        archive(a.root, a.build)
    else:
        print('Verified PNGs', len(verify(a.root)))


if __name__ == '__main__':
    main()
