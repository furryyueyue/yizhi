"""Assemble the NEW continuous campus from source, without loading other files.
The two invented room studies are separate Blender scenes.
"""
import sys,argparse,importlib,json
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from studio import *
from build import MODULES,BEDS,view_file
from plates import setup
from campus_plates import XSHOTS
import campus_layout as plan
import campus_blocks

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--save',type=Path,default=ROOT/'campus'/'Yizhi-Campus-R5.blend')
    p.add_argument('--draft',action='store_true',help='Build a proof of the continuous scene without separate room scenes.')
    p.add_argument('--layers',default='ABCDKPSQ',help='Layer subset for spot checking only')
    a=p.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version=0
    sc=bpy.context.scene;sc['single_art_table']=True
    sc['scope_note']='Art-directed silhouette and fictional arrangement. Independent generic rooms. Not geographic.'
    init_assets()
    f=bpy.data.fonts.load(str(ROOT/'assets'/'type'/'YZCampusGothic.otf'))
    f.name='YZCampusGothic';f.pack();FONTS['campus']=f
    root=Group('X','一职 · 校园整体 R5 / Campus')
    sc.collection.children.link(root.c)
    board=root.group('00 / 连续底板',folder=True)
    b=Batch();W,D=plan.BASE
    b.prism(plan.silhouette(.951),-2.3805,-1.0215,'shadow')
    b.prism(plan.silhouette(.28),-1.175,-.655,'stone')
    b.prism(plan.silhouette(),-.712,0,'grass')
    board.part('模型层板',b,.092)
    for i,(key,(x,y,theta)) in enumerate(plan.HEROES.items()):
        if key not in a.layers:continue
        g=importlib.import_module(MODULES[key]).make()
        root.c.children.link(g.c)
        g.o['exhibit_title']=plan.HERO_NAMES[key];g.o.parent=root.o;g.o.location=(x,y,0);g.o.rotation_euler.z=radians(theta)
        print('HERO',key,flush=True)
    if 'K' in a.layers:campus_blocks.assemble(root)
    if 'P' in a.layers:import campus_park;campus_park.assemble(root)
    if 'S' in a.layers:import campus_sports;campus_sports.assemble(root)
    if 'Q' in a.layers:import campus_practice;campus_practice.assemble(root)
    if 'P' in a.layers:
        import campus_paving
        campus_paving.assemble(root)
    print('SET',len(sc.objects),'objects',len(bpy.data.meshes),'meshes',flush=True)
    setup(sc,'X','白檐之间 · 校园整体 / Art campus',2.383)
    sc.render.resolution_x=3040;sc.render.resolution_y=round(3040/.71)
    sc.render.filepath='//renders/X01_Campus.png'
    sc.view_settings.exposure=-.056
    paper=next(o for o in sc.objects if '底纸 · 不导出' in o.name)
    mat=paper.data.materials[0].copy();mat.name='套景 · 浅雾青'
    mat.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(.31,.394,.395,1)
    paper.data.materials[0]=mat;paper.scale=(12,12,1)
    w=bpy.context.window
    if not a.draft:
        for key in ('E','F'):
            room=bpy.data.scenes.new(key);w.scene=room
            g=importlib.import_module(MODULES[key]).make()
            room.collection.children.link(g.c)
            setup(room,key,g.o.name.split(' · ',1)[-1],BEDS[key])
    w.scene=sc
    for f in FONTS.values():f.filepath='//../assets/type/'+f.name+'.otf'
    text=bpy.data.texts.new('00 · 使用说明')
    text.write('一职  /  白檐之间   ·   校园整体\n\n'
        'X 为自然光彩色整校模型。楼群以湖景为构图中心，按示意图重组大区，间距与比例为美术设定。\\n'
        'A–D 为四个重点外观。05–07 为教学、实训和生活组团。08–09 为湖畔景观与运动区。10 为圆形练习场及车辆。11 为原创混凝土铺装。\\n'
        'E 食堂和 F 教室是完全独立的虚构空间，请从顶部场景菜单切换。\\n'
        '时间轴相机标记可切换取景。F12 可渲染当前视角。按小键盘 0 退出相机视图。\\n'
        '本工程没有真实校区平面、导航资料、安保信息或真实室内布局。\\n'
        'Three renamed, embedded CJK subsets, see OFL-1.1.txt. All meshes made from source.\\n'.replace('\\n','\n'))
    for f in (ROOT/'licenses').glob('OFL-1.1.txt'):bpy.data.texts.new(f.name).write(f.read_text(encoding='utf8'))
    view_file();sc.frame_set(1);w.scene=sc;bpy.context.view_layer.update()
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                space=area.spaces.active
                space.region_3d.view_distance=420
                space.region_3d.view_camera_zoom=-10
    a.save.parent.mkdir(parents=True,exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(a.save.resolve()),compress=True,relative_remap=False)
    if a.draft and 'P' in a.layers:
        ctx=plan.context_rows()
        ctx['trunks']=[]
        for o in sc.objects:
            if o.get('trunk_radius'):
                x,y,z=o.matrix_world.translation
                ctx['trunks'].append([round(x,3),round(y,3),round(o['trunk_radius'],3)])
        a.save.with_name('exhibit.json').write_text(json.dumps(ctx,ensure_ascii=False),encoding='utf8')
    print('CAMPUS SAVED',a.save,flush=True)
if __name__=='__main__':main()
