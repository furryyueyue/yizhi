"""Build the editable studio from an empty file. Run via Blender in background."""
from pathlib import Path
import os,sys,importlib,json,argparse
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from studio import *
from plates import SHOTS,setup
MODULES={'A':'gate','B':'arcade','C':'crescent','D':'sport','E':'dining','F':'classroom'}
BEDS={'A':1.04,'B':.88,'C':.88,'D':.88,'E':.32,'F':.32}
def view_file():
    for screen in bpy.data.screens:
        for ar in screen.areas:
            if ar.type=='VIEW_3D':
                s=ar.spaces.active
                s.overlay.show_overlays=False
                s.shading.type='SOLID';s.shading.color_type='MATERIAL'
                s.shading.show_cavity=True;s.shading.cavity_type='WORLD';s.shading.show_specular_highlight=True
                s.shading.show_object_outline=False;s.clip_start=.025;s.clip_end=3000
                s.region_3d.view_perspective='CAMERA';s.region_3d.view_camera_zoom=8
                s.region_3d.view_distance=52
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--parts',default='ABCDEF')
    parser.add_argument('--save',type=Path,default=ROOT/'models'/'Yizhi-Daylight.blend')
    opt=parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version=0
    init_assets();win=bpy.context.window
    main_scene=bpy.context.scene;pieces={};scenes={}
    for letter in opt.parts:
        print('BUILDING',letter,flush=True)
        sc=bpy.data.scenes.new(letter)
        win.scene=sc
        group=importlib.import_module(MODULES[letter]).make()
        sc.collection.children.link(group.c)
        scenes[letter]=setup(sc,letter,group.o.name.split(' · ',1)[-1],BEDS[letter])
        pieces[letter]=group
        bpy.context.view_layer.update()
        print('PART',letter,'objects',len(sc.objects),'meshes',len(bpy.data.meshes),flush=True)
    if len(pieces)>1:
        win.scene=main_scene
        import display
        display.assemble(main_scene,pieces,BEDS)
        setup(main_scene,'0','白檐之间 / Exhibition',1.2)
    else:
        win.scene=next(iter(scenes.values()));bpy.data.scenes.remove(main_scene)
    info=bpy.data.texts.new('00 · 使用说明 / Start here')
    info.write('一职  ／  白檐之间     YIZHI  ·  DAYLIGHT STUDIES\n\n')
    info.write('用顶部场景选择器在总展和 A–F 独立展台之间切换。总展引用各分场景的模型集合，请在单项场景内编辑原件。\n')
    info.write('小键盘 0 切换拍摄视角。时间轴标记已绑定不同相机。选择该场景后再切换标记，F12 渲染。\n')
    info.write('视口默认隐藏辅助线。可用右上角叠加层图标切换。\n')
    info.write('非测绘建筑外观研究，建筑间排布仅为展览。E、F 为独立虚构室内。没有真实平面、室内外连接或导航。\n')
    info.write('Colour and daylight study. Each building is a study, not a site plan. E & F are invented interiors.\n')
    info.write('Packed lettering subsets under SIL OFL 1.1. See accompanying licenses.\n')
    info.write('场景 0 为总展。片号 02 和 19 为宽幅构图。如需完全复现导出画幅，请用工程包内的 render.py。\n')
    info.write('两种中文字库均为内嵌子集。替换为其他文字时可选用本机完整中文字体。\n')
    for f in (ROOT/'licenses').glob('OFL-1.1.txt'):
        doc=bpy.data.texts.new(f.name);doc.write(f.read_text(encoding='utf-8'))
    for f in FONTS.values():
        f.filepath='//../assets/type/'+f.name+'.otf'
    view_file()
    win.scene.frame_set(1);bpy.context.view_layer.update()
    opt.save.parent.mkdir(exist_ok=True,parents=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(opt.save.resolve()),compress=True,relative_remap=False)
    print('SAVED',str(opt.save),flush=True)
if __name__=='__main__':main()
