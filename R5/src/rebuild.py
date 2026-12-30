"""Rebuild the campus, game and six studies using src, licenses and the supplied design and type assets.
Create a new output directory. No older models, PNGs or media are read as inputs.
"""
from pathlib import Path
import argparse,sys,subprocess,shutil,os
sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parents[1]
def main():
    ps=argparse.ArgumentParser(description=__doc__)
    ps.add_argument('--blender',default='blender',help='Path to the official Blender 4.3.2 binary')
    ps.add_argument('--out',type=Path,required=True,help='New directory, outside this project')
    ps.add_argument('--draft',action='store_true',help='Produce all 60 plates at 820 px with four samples')
    ps.add_argument('--models-only',action='store_true',help='Build three Blender files and nine GLBs with model checks')
    ps.add_argument('--threads',type=int,default=0)
    ps.add_argument('--no-denoise',action='store_true',help='For Blender builds without OpenImageDenoise')
    ps.add_argument('--browser-test',action='store_true',help='Requires Playwright and Chromium')
    ps.add_argument('--chromium',help='Location of Chromium if absent from PATH')
    ps.add_argument('--khronos',action='store_true',help='Requires Node and the gltf-validator npm module')
    a=ps.parse_args()
    b=shutil.which(a.blender)
    if not b or not Path(b).is_file():ps.error('Cannot find the --blender executable.')
    if a.threads<0:ps.error('Use zero for automatic thread selection.')
    dest=a.out.expanduser().resolve()
    if dest.exists() or dest==ROOT or ROOT in dest.parents:ps.error('Use a new output directory outside the current project.')
    if not a.models_only:
        try:
            from PIL import features
            if not features.check('webp'):ps.error('Install Pillow with WebP support.')
        except ImportError:ps.error('Install Pillow first, or use --models-only.')
    dest.mkdir(parents=True)
    for name in ('src','licenses','assets'):
        shutil.copytree(ROOT/name,dest/name,ignore=shutil.ignore_patterns('__pycache__','.DS_Store','*.pyc','node_modules'))
    for name in ('models','renders','checks','campus','play'):(dest/name).mkdir()
    if (ROOT/'requirements.txt').is_file():shutil.copy2(ROOT/'requirements.txt',dest/'requirements.txt')
    src=dest/'src';blend=dest/'models'/'Yizhi-Daylight.blend'
    def run(cmd):
        print('RUN',subprocess.list2cmdline([str(x) for x in cmd]),flush=True)
        subprocess.run([str(x) for x in cmd],cwd=dest,check=True)
    def blender(script,loaded=False,arguments=()):
        command=[b,'-b','-noaudio','--factory-startup','--disable-autoexec']
        if a.threads:command+=['-t',a.threads]
        if loaded:command.append(blend if loaded is True else loaded)
        command+=['--python-exit-code','1','--python',src/script]
        if arguments:command+=['--',*arguments]
        run(command)
    blender('build.py')
    blender('check_blend.py',True)
    blender('export_glb.py',True)
    blender('check_import.py')
    campus=dest/'campus'/'Yizhi-Campus-R5.blend'
    blender('campus.py')
    blender('campus_export.py',campus)
    blender('campus_import.py')
    blender('companion.py')
    blender('check_companion.py',dest/'play'/'Xiaoyan.blend')
    run([sys.executable,src/'check_daylight.py'])
    run([sys.executable,src/'check_groups.py','--output',dest/'checks'/'composition.json'])
    if a.khronos:
        run(['node',src/'validate.cjs'])
        run(['node',src/'validate.cjs',dest/'models',dest/'checks'/'khronos-extended.json','--campus'])
    if shutil.which('node'):
        run(['node',src/'test_walk.cjs',dest/'checks'/'motion.json'])
        run(['node',src/'test_exhibit.cjs',dest/'campus'/'exhibit.json',dest/'checks'/'exhibit-motion.json'])
    if a.models_only:
        print('Models and checks written to',dest);return
    opts=[]
    if a.draft:opts+=['--width','820','--samples','4']
    if a.no_denoise:opts.append('--no-denoise')
    blender('render.py',True,['--shots','main',*opts])
    if a.draft:blender('campus_render.py',campus,opts)
    else:
        run([sys.executable,src/'print_campus.py','--blender',b,'--threads',a.threads,*opts])
    blender('postcard.py',False,opts)
    run([sys.executable,src/'make_index.py'])
    run([sys.executable,src/'make_campus_index.py'])
    run([sys.executable,src/'make_key.py'])
    run([sys.executable,src/'make_guide.py'])
    run([sys.executable,src/'pack_viewer.py'])
    run([sys.executable,src/'pack_game.py'])
    if shutil.which('node'):run(['node',src/'test_visibility.cjs'])
    run([sys.executable,src/'check_assets.py']+(['--draft'] if a.draft else []))
    if a.browser_test:
        for tool in ('check_hud.py','check_guide.py','check_viewer.py','check_game.py'):
            run([sys.executable,src/tool]+(['--chromium',a.chromium] if a.chromium else []))
    print('REBUILD OK',dest)
if __name__=='__main__':main()
