"""Render one or more named plates from an existing .blend."""
from pathlib import Path
import sys,os,argparse,time
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from studio import *
from plates import SHOTS,set_quality,samples_for
def render():
    parser=argparse.ArgumentParser()
    parser.add_argument('--shots',default='main',help='Comma-separated camera keys, or main')
    parser.add_argument('--dest',type=Path,default=ROOT/'renders')
    parser.add_argument('--width',type=int,default=0)
    parser.add_argument('--samples',type=int,default=0)
    parser.add_argument('--no-denoise',action='store_true')
    args=parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
    args.dest.mkdir(parents=True,exist_ok=True)
    scenes={sc['study']:sc for sc in bpy.data.scenes if 'study' in sc}
    names=[k for k,i in SHOTS.items() if i['main'] and i['code'] in scenes] if args.shots=='main' else args.shots.split(',')
    for key in names:
        t0=time.time()
        plate=SHOTS[key];sc=scenes[plate['code']];bpy.context.window.scene=sc
        cam=next(o for o in sc.objects if o.get('plate')==key)
        marker=next(m for m in sc.timeline_markers if m.camera==cam)
        sc.frame_set(marker.frame);sc.camera=cam
        width=args.width or (3200 if key.startswith('00_') else 2560)
        set_quality(sc,width,args.samples or samples_for(key),plate['ratio'],not args.no_denoise)
        sc.render.filepath=str((args.dest/(key+'.png')).resolve())
        print('RENDER',key,sc.render.filepath,flush=True)
        bpy.ops.render.render(write_still=True,scene=sc.name)
        print('COMPLETE',key,round(time.time()-t0,2),'s',flush=True)
if __name__=='__main__':render()
