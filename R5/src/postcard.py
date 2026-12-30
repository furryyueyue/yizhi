"""A playable-edition cover made with a real Cycles camera and the two new files."""
from pathlib import Path
import sys,argparse
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from studio import *
from plates import sun,softbox,set_quality

def append(sc,path,prefix):
    with bpy.data.libraries.load(str(path),link=False) as (source,dest):
        dest.collections=[n for n in source.collections if n.startswith(prefix)]
    assert len(dest.collections)==1,(prefix,[c.name for c in dest.collections])
    sc.collection.children.link(dest.collections[0])
    return {o.name:o for o in dest.collections[0].all_objects}

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--width',type=int,default=2048)
    p.add_argument('--samples',type=int,default=48)
    p.add_argument('--no-denoise',action='store_true')
    p.add_argument('--output',type=Path,default=ROOT/'play'/'Postcard.png')
    a=p.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene
    sc.name='白檐拾光 · 片头'
    append(sc,ROOT/'models'/'Yizhi-Daylight.blend','A / 门楼')
    objs=append(sc,ROOT/'play'/'Xiaoyan.blend','小檐 ·')
    c=sc.collection
    cam=attach(c,bpy.data.objects.new('封面',bpy.data.cameras.new('封面')),pos=(-18.2,-60.5,.508))
    yaw=.184;pitch=.181
    f=Vector((sin(yaw),cos(yaw),0));r=Vector((cos(yaw),-sin(yaw),0))
    cam.rotation_euler=Vector((*f.xy,math.tan(pitch))).to_track_quat('-Z','Y').to_euler()
    cam.data.lens=24.9;cam.data.sensor_width=36;cam.data.sensor_fit='HORIZONTAL'
    cam.data.clip_start=.038;cam.data.clip_end=920
    sc.camera=cam
    place=cam.location+f*3.16+r*1.035
    place.z=-.011
    root=objs['Walker'];root.location=place;root.rotation_euler[2]=-.389
    objs['Head'].rotation_euler=(.073,.082,-.149)
    objs['Torso'].rotation_euler=(-.049,-.034,.05)
    objs['ArmL'].rotation_euler=(-.56,1.216,.04)
    objs['PawL'].rotation_euler=(-1.391,1.156,0)
    objs['ArmR'].rotation_euler=(.562,-.302,.0)
    objs['PawR'].rotation_euler=(-.22,0,.0)
    objs['ThighR'].rotation_euler=(-.437,0,0)
    objs['FootR'].rotation_euler=(.31,0,0)
    objs['ThighL'].rotation_euler=(.28,.079,0)
    objs['FootL'].rotation_euler=(.4,0,0)
    objs['Tail'].rotation_euler=(.328,-.337,-.1)
    init_assets()
    b=Batch();b.box(0,-18,-.082,900,680,.16,'pave')
    for i in range(-24,25):
        b.box(i*2.56,-18,-.002,.009,130,.005,'stone')
        b.box(0,i*2.56,-.002,130,.009,.005,'stone')
    attach(c,bpy.data.objects.new('摄影棚 · 连续地面',b.mesh('Set')))
    import daylight
    daylight.sky_world(sc,'A')
    sun(sc,c,(-7.5,-5.27,10),3.94,5)
    softbox(sc,c,'近景轮廓',place+Vector((1.9,1.44,2.6)),place+Vector((0,0,1)),97,2.25)
    softbox(sc,c,'正面补光',place+Vector((-.94,-2.4,2.5)),place+Vector((0,0,.94)),43,2.6)
    set_quality(sc,a.width,a.samples,1.6,not a.no_denoise)
    sc.view_settings.exposure=.038
    sc.render.filepath=str(a.output.resolve())
    bpy.ops.render.render(write_still=True)
    print('POSTCARD',sc.render.filepath)
if __name__=='__main__':main()
