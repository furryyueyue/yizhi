"""Low-cost framing audit. Samples forward camera rays in the loaded art scene.
Reports occlusion hints only, actual render frames receive a separate review.
No third-party source imagery required. Use in Blender background mode.
"""
from pathlib import Path
import argparse,collections,json,sys
import bpy
from mathutils import Vector
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from campus_plates import XSHOTS
from plates import SHOTS
def measure(sc,key,view,graph):
    eye,tgt=Vector(view['eye']),Vector(view['target'])
    direction=tgt-eye
    q=direction.to_track_quat('-Z','Y');right=q@Vector((1,0,0));up=q@Vector((0,1,0));normal=direction.normalized()
    span=18/view['lens']
    reached=[];names=[];sky=0;foliage=0;short=0
    for row in range(-4,5):
        for col in range(-7,8):
            u=col/7.48;v=row/4.48
            offset=span*(u*right+(v/view['ratio']+2*view['shift'])*up)
            start=eye
            ray=(normal+offset).normalized()
            if view['ortho']:
                start=eye+.5*view['ortho']*(u*right+v*up/view['ratio'])
                ray=normal
            ok,where,n,index,obj,matrix=sc.ray_cast(graph,start,ray,distance=2199)
            if not ok or '底纸 · 不导出' in obj.name:sky+=1;continue
            hit=(where-start).length
            reached.append(hit)
            if hit<1.61:short+=1
            if any(k in obj.name for k in ('冠群','乔木','绿化','球灌','洋紫荆','行道树')):foliage+=1
            if abs(col)<=3 and abs(row)<=2:names.append(obj.name)
    reached.sort();total=135
    center=collections.Counter(names).most_common(3)
    result=dict(key=key,sky=sky,foliage=foliage,hits=len(reached),near=short,
         nearest=round(min(reached),3) if reached else None,median=round(reached[len(reached)//2],3) if reached else None,
         centreObjects=center)
    print('FRAME',key,sky,foliage,short,result['median'],center[:2],flush=True)
    return result
def main():
    opts=argparse.ArgumentParser()
    opts.add_argument('--report',type=Path,required=True)
    opts.add_argument('--studies',default='X')
    args=opts.parse_args(sys.argv[sys.argv.index('--')+1:])
    results=[]
    for sc in bpy.data.scenes:
        if sc.get('study') not in args.studies:continue
        bpy.context.window.scene=sc
        graph=bpy.context.evaluated_depsgraph_get()
        for key,view in SHOTS.items():
            if view['code']==sc['study'] and view['main']:results.append(measure(sc,key,view,graph))
    args.report.write_text(json.dumps(dict(raysPerFrame=135,frames=results),ensure_ascii=False,indent=2)+'\n',encoding='utf8')
if __name__=='__main__':main()
