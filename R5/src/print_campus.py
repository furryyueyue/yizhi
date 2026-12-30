"""Render all thirty-six plates from Yizhi-Campus-R5.blend, one at a time.
Use --resume only if the source model, camera poses and quality are unchanged.
"""
from pathlib import Path
import argparse,subprocess,sys
sys.dont_write_bytecode=True
from campus_book import CAMPUS
from PIL import Image
SRC=Path(__file__).resolve().parent
ROOT=SRC.parent
def specification(key):
    if key=='X01_Campus':return 3040,44,.71
    if key=='X15_Sweep':return 3240,42,1.74
    return 2560,40,1.6

def intact(path,w,ratio):
    try:
        with Image.open(path) as im:
            if im.size!=(w,round(w/ratio)) or im.mode!='RGB':return False
            im.verify()
        return True
    except Exception:return False

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--blender',default='blender')
    p.add_argument('--threads',type=int,default=0)
    p.add_argument('--no-denoise',action='store_true')
    p.add_argument('--resume',action='store_true')
    p.add_argument('--logs',type=Path)
    p.add_argument('--shots',help='Comma-separated plate keys. Defaults to all.')
    a=p.parse_args()
    if a.logs:a.logs.mkdir(parents=True,exist_ok=True)
    keys=[row[0]for row in CAMPUS]
    selected=a.shots.split(',') if a.shots else keys
    for key in selected:
        assert key in keys
        w,s,ratio=specification(key)
        png=ROOT/'campus'/'renders'/(key+'.png')
        if a.resume and intact(png,w,ratio):
            print('RETAINED',key,flush=True)
            continue
        args=[a.blender,'-b','--factory-startup','--disable-autoexec','-noaudio','-t',str(a.threads),
              str(ROOT/'campus'/'Yizhi-Campus-R5.blend'),'--python-exit-code','1','-P',str(SRC/'campus_render.py'),
              '--','--shots',key,'--width',str(w),'--samples',str(s)]
        if a.no_denoise:args.append('--no-denoise')
        print('RENDER',key,w,s,flush=True)
        file=(a.logs/(key+'.log')).open('w',encoding='utf8')if a.logs else None
        try:subprocess.run(args,check=True,stdout=file,stderr=subprocess.STDOUT)
        finally:
            if file:file.close()
        assert intact(png,w,ratio),png
        print('SAVED',png.name,png.stat().st_size,flush=True)
if __name__=='__main__':main()
