"""Build or verify a portable, self-contained release with an explicit allow-list.
Standard library only. The manifest omits itself, and covers every other entry.
"""
from pathlib import Path,PurePosixPath
import argparse,sys,hashlib,zipfile,os,json
ROOT=Path(__file__).resolve().parents[1]
PREFIX='Yizhi-Campus-R5/'
MANIFEST='checks/SHA256SUMS.txt'
TOP={'README.md','requirements.txt','Yizhi-Daylight-Offline.html','Yizhi-Daylight-Play.html','Yizhi-Daylight-Lookbook.html',
     'Yizhi-Daylight-Index.png','Yizhi-Daylight-Campus-Index.png'}
REQUIRED={'assets/design/pavement.json','campus/Yizhi-Campus-R5.blend','campus/Yizhi-Campus-R5.glb','campus/exhibit.json',
          'play/Postcard.png','play/Xiaoyan.blend','play/Xiaoyan.glb',
          'models/Yizhi-Daylight.blend','models/Yizhi-Daylight.glb',
          'docs/R5-Key.png','docs/R5-Review.png','docs/R5-Game.png','docs/R5-Album.png','docs/Materials.md','docs/Design.md','docs/Rebuild.md','docs/Play.md','docs/Verification.md','licenses/README.md',
          'checks/khronos.json','checks/khronos-extended.json','checks/game-browser.json',
          'checks/browser.json','checks/guide-browser.json','checks/assets.json','checks/controls.json',
          'checks/all-photos.json','checks/plant-browser.json','checks/daylight.json','checks/visibility.json','checks/composition.json','checks/campus-import.json','checks/exhibit-motion.json',
          'src/rebuild.py','src/collect_screens.py','src/check_portability.py','src/compare_frames.py','src/make_review.py','src/pack_game.py','src/play_logic.js','src/campus_layout.py','src/make_guide.py'}|TOP
ALLOWED={
  'src':{'.py','.cjs','.css','.js','.vert','.frag','.in'},
  'assets/type':{'.otf'},
  'assets/design':{'.json'},
  'checks':{'.json'},
  'models':{'.blend','.glb'},
  'models/individual':{'.glb'},
  'docs':{'.md','.png','.json'},
  'docs/screens':{'.png'},
  'docs/guide':{'.png'},
  'docs/photos':{'.png'},
  'campus':{'.blend','.glb','.json'},
  'campus/renders':{'.png'},
  'play':{'.blend','.glb','.png'},
  'licenses':{'.txt','.md'},
  'renders':{'.png'},
}
def digest(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda:f.read(1024**2),b''):h.update(chunk)
    return h.hexdigest()
def files(root):
    found=[]
    for p in root.rglob('*'):
        relative=p.relative_to(root);k=relative.as_posix()
        if p.is_symlink():raise ValueError('Unexpected link '+k)
        if p.is_dir() or k==MANIFEST or '__pycache__' in relative.parts or p.name.startswith('.'):continue
        if p.is_symlink() or not p.is_file():raise ValueError('Unsupported entry '+k)
        if k not in TOP and p.suffix not in ALLOWED.get(relative.parent.as_posix(),set()):
            raise ValueError('Unexpected file '+k)
        found.append(k)
    assert set(found).issuperset(REQUIRED),sorted(REQUIRED-set(found))
    for folder,extension,n in (('models/','.blend',1),('models/','.glb',7),('renders/','.png',24),('assets/type/','.otf',4),
                                ('campus/','.blend',1),('campus/','.glb',1),('campus/renders/','.png',36),
                                ('docs/screens/','.png',11),('docs/guide/','.png',7),('docs/photos/','.png',16),('play/','.blend',1),('play/','.glb',1),('play/','.png',1)):
        assert sum(k.startswith(folder) and k.endswith(extension) for k in found)==n
    return sorted(found)
def check_ready(root):
    """Don't archive test reports for older renders/pages."""
    def read(name):
        return json.loads((root/'checks'/(name+'.json')).read_text(encoding='utf8'))
    assets=read('assets')
    assert not assets['draft'] and len(assets['renders'])==60
    if (root/'checks'/'portability.json').is_file():
        media=read('portability')
        assert media['matchingStamps']==60 and not media['modelMediaReferences']
        assert media['embeddedFontsChecked'] and not media['renderExifGpsEntries']
        assert {r['key']:r['sha256'] for r in media['images']}=={r['key']:r['sha256'] for r in assets['renders']}
        paths={p.name:p for folder in ('campus','models','play') for p in (root/folder).rglob('*') if p.suffix in ('.glb','.blend')}
        assert len(paths)==12 and len(media['projects'])==3 and len(media['exports'])==9
        assert {r['file']:r['sha256'] for r in media['projects']+media['exports']}=={k:digest(p) for k,p in paths.items()}
    if (root/'checks'/'frame-comparison.json').is_file():
        matches=read('frame-comparison')
        keys={row['key']:row['sha256'] for row in assets['renders']}
        assert matches['correct']==60 and matches['pairs']==3600
        assert {r['key']:r['sha256'] for r in matches['frames']}==keys
        for r in matches['frames']:
            assert r['nearest']==r['key'] and r['uniqueMatch'] and r['referenceSize'][0]==820
            assert r['nextDifference']>r['meanAbsoluteDifference']
    assert assets['photoKeySha256']==digest(root/'docs'/'R5-Key.png')
    assert assets['exactPlayCards'] and assets['sharedCampusGeometry']
    for link in [assets['geometry'],assets['campus'],*assets['playRooms'].values()]:
        tests=link['displayAndMaterials']
        assert tests['allLinearColoursMatch'] and tests['maxAbsoluteError']<1e-7
        assert tests['affineProbes']>=4*link['meshInstances']
    assert assets['guideSections']==19 and assets['guidePrints']==36
    for key,name,check in (('viewer','Yizhi-Daylight-Offline.html','browser'),
                           ('guide','Yizhi-Daylight-Lookbook.html','guide-browser'),('play','Yizhi-Daylight-Play.html','game-browser')):
        result=read(check)
        assert result['file']==name and result['sha256']==assets[key+'Sha256']==digest(root/name),name
        assert result['offline'] and not result['externalRequests'] and not result['errors']
    assert len(read('browser')['gallery'])==60 and read('guide-browser')['zones']==19
    assert assets['sunlight']['glbSHA256']==digest(root/'campus'/'Yizhi-Campus-R5.glb')
    assert assets['sunlight']['triangles']==read('campus-import')['triangles']
    if (root/'checks'/'all-photos.json').is_file():
        photos=read('all-photos')
        assert photos['sha256']==assets['playSha256'] and photos['offline'] and photos['exportMatches']
        assert not photos['errors'] and not photos['externalRequests']
        assert photos['fullDetailPhotos']
        for j,row in enumerate(photos['photos']):
            assert row['sha256']==digest(root/'docs'/'photos'/(str(j+1).zfill(2)+'-'+row['card']+'.png'))
        assert photos['albumSize']==12 and len(set(row['sha256'] for row in photos['photos']))==16
    from collect_screens import verify as verify_screens
    assert len(verify_screens(root))==36
    game=read('game-browser')
    assert game['scope']=='all' and game['desktop']['albumMatchedDownload']
    for name,key in [('cover','cover'),('phone','phone'),('third','start'),('camera','cleanPhoto')]:
        assert game[key]['sha256']==digest(root/'docs'/'screens'/(name+'.png'))
    assert game['touch']['simultaneousSticks'] and game['touch']['progressCrossContext']
    assert game['touch']['helpReset'] and game['touch']['unobstructedOverview'] and game['noWebGLPreviews']
    assert not read('controls')['overlapFailures']
    assert game['treeSetting']['switchVerified'] and game['treeSetting']['photoUsesFullGeometry']
    plants=assets['plantLevels']
    assert plants['glbSHA256']==assets['sunlight']['glbSHA256']
    assert plants['onlyGardenMeshes'] and plants['indicesMatchSourceRanges']
    if (root/'checks'/'plant-browser.json').is_file():
        foliage=read('plant-browser')
        assert foliage['sha256']==assets['playSha256'] and foliage['offline']
        assert not foliage['externalRequests'] and not foliage['errors']
        assert all(row['sameCamera'] and row['automatic']<row['original'] for row in foliage['views'])
    views=read('visibility')
    assert views['sha256']==assets['playSha256'] and views['disagreements']==0
    assert views['testedViews']==144 and views['instancesTested']>0
    assert views['plantMeshes']==plants['meshes']
    assert views['firstPlaneChecks']==168 and views['thirdPersonFits']==42
    assert all(0<view['withDistantPlants']<view['withBoxes'] for view in views['aspectChecks'])
    for m in ('khronos','khronos-extended'):
        for r in read(m)['files']:
            assert not r['truncated'] and not (r['numErrors'] or r['numWarnings']),r
    assert read('exhibit-motion')['uniquePaperPlanes']==48
    day=read('daylight')
    assert len(day['glb'])==9 and all(x['maxColorError']<.00005 for x in day['glb'])
    assert day['ground']['sha256']==digest(root/'assets/design/pavement.json')
    assert not any(x['trunkClips'] for x in day['ground']['surfaces'])
    assert day['ground']['treeBases']['raisedRootsClearSurfaces']
    assert read('campus')['sha256']==digest(root/'campus'/'Yizhi-Campus-R5.blend')
    assert read('campus-import')['sha256']==digest(root/'campus'/'Yizhi-Campus-R5.glb')
    print('Reports correspond to all three shipped HTML files and the R5 models')
def manifest(root):
    return ''.join(digest(root/key)+'  '+key+'\n' for key in files(root))
def verify_folder(root):
    # Compare only shipped entries so a user may keep their own extra files.
    lines=(root/MANIFEST).read_text(encoding='utf8').splitlines()
    seen=set()
    for line in lines:
        checksum,k=line.split('  ',1)
        p=PurePosixPath(k)
        if p.is_absolute() or '..' in p.parts or k in seen:raise ValueError(k)
        seen.add(k)
        if digest(root/k)!=checksum:raise ValueError('Checksum mismatch: '+k)
    if len(seen)<145 or not seen.issuperset(REQUIRED):raise ValueError('Incomplete manifest')
    print('Folder SHA-256 OK',len(seen),'files plus the manifest')
def verify_zip(path):
    with zipfile.ZipFile(path) as z:
        names=z.namelist();assert len(names)==len(set(names))
        assert z.testzip() is None
        content=z.read(PREFIX+MANIFEST).decode('utf8')
        rows={k:h for h,k in (l.split('  ',1) for l in content.splitlines())}
        assert all(not PurePosixPath(k).is_absolute() and '..' not in PurePosixPath(k).parts for k in rows)
        assert set(names)=={PREFIX+k for k in [*rows,MANIFEST]}
        assert set(rows).issuperset(REQUIRED) and len(rows)>145
        for k,h in rows.items():
            if hashlib.sha256(z.read(PREFIX+k)).hexdigest()!=h:raise ValueError(k)
    print('ZIP CRC and SHA-256 OK',len(names),'entries,',path.stat().st_size,'bytes,',digest(path))
def main():
    p=argparse.ArgumentParser()
    p.add_argument('--root',type=Path,default=ROOT)
    g=p.add_mutually_exclusive_group()
    g.add_argument('--build',type=Path,help='Write a NEW zip outside the project directory.')
    g.add_argument('--check-zip',type=Path)
    a=p.parse_args()
    if not sys.flags.optimize==0:p.error('Run without the Python -O switch.')
    if a.check_zip:verify_zip(a.check_zip);return
    root=a.root.resolve()
    if not a.build:verify_folder(root);return
    target=a.build.resolve()
    if root in target.parents or target.exists():p.error('Choose an unused archive name outside the project.')
    check_ready(root)
    text=manifest(root)
    (root/MANIFEST).write_text(text,encoding='utf8',newline='\n')
    verify_folder(root)
    with zipfile.ZipFile(target,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for key in [*files(root),MANIFEST]:
            kind=zipfile.ZIP_STORED if Path(key).suffix in ('.png','.blend','.otf') else zipfile.ZIP_DEFLATED
            z.write(root/key,PREFIX+key,compress_type=kind,compresslevel=6)
    verify_zip(target)
if __name__=='__main__':main()
