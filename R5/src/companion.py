"""Original rigid-joint cat photographer. All solids are generated here.
Blender coordinates +Z up, face -Y. Object origins are the animation pivots.
"""
from pathlib import Path
import sys,math
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from studio import *
from plates import set_quality,softbox,sun

def make_actor(sc):
    c=bpy.data.collections.new('小檐 · Xiaoyan')
    sc.collection.children.link(c)
    root=attach(c,bpy.data.objects.new('Walker',None))
    root.empty_display_size=.1
    parts={root.name:root}
    origins={'Walker':(0,0,0)}
    def link(name,parent,pivot,b,bevel=0):
        x,y,z=pivot
        b.v=[(u-x,v-y,w-z) for u,v,w in b.v]
        obj=attach(c,bpy.data.objects.new(name,b.mesh(name+' · solid')),parts[parent],Vector(pivot)-Vector(origins[parent]))
        origins[name]=pivot;parts[name]=obj
        if bevel:soften(obj,bevel,2)
        return obj
    # A curved jacket over two independent legs. Small enamel pin and zipper.
    b=Batch()
    b.blob((0,0,.547),(.213,.176,.125),'ink',24,10)
    b.lathe(0,0,0,[(.169,.52),(.21,.522),(.228,.551),(.226,.645),(.21,.771),(.193,.802),(.122,.849),(.046,.862),(.024,.735),(.075,.558)],'coat',32)
    b.hoop((0,0,.546),.219,.014,'frame',32)
    b.hoop((0,0,.569),.225,.008,'steel',32)
    b.pole(0,0,.767,.971,.143,'snow',22)
    b.box(0,-.222,.671,.016,.015,.15,'ink')
    b.hoop((0,-.233,.722),.019,.005,'stone',16,6,'XZ')
    for side in (-1,1):
        b.rod((side*.064,-.215,.568),(side*.141,-.183,.626),.009,'frame',8)
        # Shoulder straps and the tiny camera sling.
        for p,q in [((.148,.231,.655),(.161,.096,.829)),((.161,.096,.829),(.174,-.085,.824)),((.174,-.085,.824),(.142,-.173,.652))]:
            b.rod((side*p[0],*p[1:]),(side*q[0],*q[1:]),.023,'ink',10)
        b.rod((side*.111,-.146,.812),(side*.12,-.253,.673),.011,'shadow',10)
    # Scarf, triangular drape and back knot.
    b.blob((0,-.007,.849),(.251,.239,.082),'red',26,12)
    b.hoop((0,0,.84),.224,.009,'ash',32)
    b.prism([(-.138,.831),(.108,.83),(.019,.715)],-.241,-.208,'red','XZ')
    b.prism([(-.070,.802),(.057,.803),(.013,.746)],-.243,-.239,'snow','XZ')
    b.blob((-.177,.18,.841),(.071,.082,.061),'red',12,8)
    b.prism([(-.16,.849),(-.34,.773),(-.296,.756),(-.312,.726),(-.154,.812)],.151,.174,'red','XZ')
    link('Torso','Walker',(0,0,.543),b)
    # Rangefinder with hot shoe, shutter, lens barrel, lens reflection.
    b=Batch()
    b.rb(.015,-.257,.657,.265,.093,.153,.021,'ink')
    b.rb(.015,-.259,.713,.27,.098,.042,.025,'steel')
    b.rb(.015,-.256,.589,.265,.094,.027,.021,'frame')
    b.rb(-.071,-.31,.644,.046,.032,.095,.012,'frame')
    b.pole(-.077,-.269,.731,.747,.023,'shadow')
    b.box(.093,-.311,.709,.047,.008,.023,'black')
    for r,t,h,m in [(.067,.300,.316,'stone'),(.061,.314,.34,'black'),(.06,.339,.355,'steel'),(.053,.353,.36,'black'),(.038,.36,.365,'glass')]:
        b.rod((.023,-t,.651),(.023,-h,.651),r,m,32)
    b.blob((.035,-.365,.669),(.012,.004,.011),'snow',10,6)
    link('Camera','Torso',(.015,-.237,.716),b,.003)
    # Book bag with side pocket, sheet roll, paired toggles and a plane motif.
    b=Batch()
    b.rb(0,.251,.665,.38,.193,.319,.069,'bench',7)
    b.rb(0,.316,.644,.307,.115,.184,.036,'trim')
    b.rb(0,.301,.765,.396,.143,.127,.053,'yellow',7)
    b.rb(0,.303,.709,.398,.151,.018,.053,'snow')
    b.hoop((0,.22,.808),.059,.012,'ink',20,7,'XZ')
    for s in (-1,1):
        b.rb(s*.117,.378,.653,.041,.019,.122,.009,'ink')
        b.box(s*.117,.39,.661,.045,.012,.041,'steel')
        b.box(s*.117,.397,.669,.024,.003,.018,'shadow')
        b.rod((s*.225,.222,.826),(s*.25,.222,.826),.05,'ash',18)
    b.rod((-.242,.216,.823),(.242,.216,.823),.055,'snow',24)
    for s in (-1,1):
        b.rod((s*.116,.216,.823),(s*.153,.216,.823),.059,'ink',22)
    b.prism([(-.074,.788),(.068,.749),(.018,.746),(-.008,.721)],.373,.387,'snow','XZ')
    b.prism([(-.074,.788),(-.019,.760),(.022,.748)],.387,.388,'stone','XZ')
    link('Pack','Torso',(0,.153,.76),b,.004)
    # Oversized, soft angular ears with contrasting inner folds.
    b=Batch()
    b.blob((0,-.012,1.145),(.39,.318,.318),'snow',40,22)
    b.blob((0,-.035,1.074),(.394,.306,.211),'snow',34,18)
    for s in (-1,1):
        ear=[(s*.127,1.37),(s*.286,1.596),(s*.306,1.614),(s*.325,1.602),(s*.374,1.414),(s*.364,1.249)]
        b.prism(ear,-.125,.087,'shadow' if s==1 else 'chalk','XZ')
        b.prism([(s*.196,1.389),(s*.302,1.548),(s*.333,1.342),(s*.309,1.313)],-.133,-.119,'pink','XZ')
        b.prism([(s*.271,1.349),(s*.321,1.415),(s*.317,1.378),(s*.35,1.388),(s*.323,1.328)],-.14,-.13,'ash','XZ')
        b.blob((s*.148,-.319,1.142),(.041,.024,.061),'black',22,13)
        b.blob((s*.148-.01,-.341,1.167),(.012,.007,.015),'snow',14,7)
        b.blob((s*.148+.01,-.341,1.127),(.006,.004,.007),'ash',10,6)
        b.blob((s*.212,-.289,1.049),(.052,.014,.022),'pink',16,7)
        brow=[(s*.118,-.29,1.258),(s*.145,-.282,1.269),(s*.176,-.263,1.259)]
        for p,q in zip(brow,brow[1:]):b.rod(p,q,.009,'dust',9)
        for p in brow:b.blob(p,(.009,.009,.009),'dust',9,5)
        for j in range(2):
            u=(s*.253,-.266,1.084-.042*j);v=(s*(.442-.013*j),-.23,1.065+.032-.105*j)
            b.rod(u,v,.008,'ink',8,.004)
        b.hoop((s*.022,-.35,1.073),.023,.006,'ink',10,6,'XZ',pi,pi)
        b.blob((s*.044,-.332,1.059),(.067,.019,.041),'snow',18,9)
    b.blob((0,-.359,1.09),(.028,.014,.018),'ink',16,8)
    # A dark cap patch is formed by a curved mesh on the head, with a white blaze.
    for s in (-1,1):
        b.blob((s*.18,.080,1.333),(.144,.168,.113),'trim' if s<0 else 'shadow',20,10)
    for j in (-1,0,1):
        b.blob((.082*j,.254,1.216+abs(j)*.015),(.024,.054,.079-.019*abs(j)),'stone',16,9)
    link('Head','Torso',(0,0,.909),b,.0035)
    # Limbs. Hands are softly closed, with one small projecting thumb per paw.
    for s,suffix in ((-1,'L'),(1,'R')):
        b=Batch()
        b.blob((s*.209,0,.777),(.077,.083,.079),'chalk',16,9)
        b.rod((s*.209,0,.772),(s*.282,-.004,.625),.078,'coat',18,.072)
        b.rod((s*.27,-.003,.653),(s*.282,-.004,.626),.075,'frame',18,.077)
        b.blob((s*.281,-.004,.619),(.069,.069,.066),'coat',16,8)
        link('Arm'+suffix,'Torso',(s*.21,0,.777),b)
        b=Batch()
        b.rod((s*.279,0,.62),(s*.292,-.04,.515),.062,'ash',16,.054)
        b.rod((s*.29,-.031,.543),(s*.292,-.039,.509),.065,'shadow',16,.061)
        b.blob((s*.294,-.048,.469),(.067,.071,.078),'snow',16,10)
        b.blob((s*.253,-.079,.489),(.033,.046,.044),'snow',12,7)
        link('Paw'+suffix,'Arm'+suffix,(s*.28,-.004,.619),b)
        b=Batch()
        b.rod((s*.103,0,.515),(s*.108,0,.313),.1,'shadow',20,.089)
        b.rod((s*.108,0,.368),(s*.108,0,.332),.095,'frame',20,.094)
        b.blob((s*.108,0,.312),(.089,.086,.069),'shadow',16,8)
        link('Thigh'+suffix,'Walker',(s*.103,0,.51),b)
        b=Batch()
        b.rod((s*.108,0,.313),(s*.11,0,.13),.081,'chalk',18,.068)
        for z in (.262,.287):b.pole(s*.108,0,z,z+.012,.08,'ink')
        b.pole(s*.109,0,.113,.181,.082,'frame',20)
        b.rb(s*.11,-.034,.042,.199,.304,.059,.081,'ink')
        b.rb(s*.11,-.035,.068,.201,.306,.039,.083,'ash')
        b.blob((s*.11,-.035,.105),(.097,.148,.07),'snow',20,10)
        b.rb(s*.11,.091,.113,.134,.023,.054,.01,'stone')
        for i in range(3):b.box(s*.11,-.057-i*.028,.177-i*.009,.097,.013,.012,'frame')
        link('Foot'+suffix,'Thigh'+suffix,(s*.108,0,.313),b,.003)
    b=Batch()
    spine=[(0,.122,.496),(.088,.225,.412),(.168,.304,.356),(.243,.374,.35),(.304,.417,.374),(.344,.443,.441),(.346,.454,.521),(.332,.46,.571)]
    for i,(p,q) in enumerate(zip(spine,spine[1:])):
        m=['shadow','frame','frame','chalk','frame','ash','snow'][i]
        b.rod(p,q,.047,m,14)
        b.blob(q,(.047,.047,.047),m,14,8)
    link('Tail','Walker',(0,.122,.496),b)
    return c,parts

def add_preview(sc):
    c=bpy.data.collections.new('摄影棚 · Preview')
    sc.collection.children.link(c)
    sc.world=bpy.data.worlds.new('Neutral');sc.world.use_nodes=True
    sc.world.node_tree.nodes.get('Background').inputs[1].default_value=.48
    floor=Batch();floor.box(0,0,-.045,100,100,.11,'paper')
    floorob=attach(c,bpy.data.objects.new('Set floor',floor.mesh('Set floor')))
    floorob.hide_select=True
    sun(sc,c,(-3.5,-3.9,6),2.61,13)
    softbox(sc,c,'Rim',(2.82,2.716,2.8),(0,0,.83),102,2.2)
    softbox(sc,c,'Key',(-1.44,-2.33,2.79),(0,0,.82),79,3.14)
    for name,pos in [('Front',(2.2,-5.33,2.05)),('Reverse',(2.87,5.046,2.32))]:
        camera=attach(c,bpy.data.objects.new(name,bpy.data.cameras.new(name)),pos=pos)
        camera.rotation_euler=(Vector((0,0,.844))-camera.location).to_track_quat('-Z','Y').to_euler()
        camera.data.type='ORTHO';camera.data.ortho_scale=1.987
        if name=='Front':sc.camera=camera
    set_quality(sc,1024,40,1)
    sc.view_settings.exposure=.28
    for screen in bpy.data.screens:
        for ar in screen.areas:
            if ar.type=='VIEW_3D':
                s=ar.spaces.active
                s.overlay.show_overlays=False;s.shading.type='SOLID';s.shading.color_type='MATERIAL'
                s.shading.show_cavity=True;s.shading.show_object_outline=False
                s.region_3d.view_perspective='CAMERA';s.region_3d.view_camera_zoom=8
                s.region_3d.view_distance=3

def export_rig(dest,group):
    bpy.ops.object.select_all(action='DESELECT')
    for obj in group.objects:obj.select_set(True)
    bpy.context.view_layer.update()
    from daylight import neutralize_for_glb
    neutralize_for_glb()
    result=bpy.ops.export_scene.gltf(filepath=str(dest),use_selection=True,check_existing=False,export_format='GLB',
            export_apply=True,export_animations=False,export_cameras=False,export_lights=False,export_yup=True,
            export_texcoords=False,export_materials='EXPORT',export_image_format='NONE',export_skins=False,
            export_morph=False,export_vertex_color='NONE',export_extras=False)
    assert 'FINISHED' in result
    bpy.ops.object.select_all(action='DESELECT')

def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version=0
    init_assets()
    sc=bpy.context.scene;sc.name='小檐 · Xiaoyan'
    c,parts=make_actor(sc)
    for k,v in FONTS.items():bpy.data.fonts.remove(v)
    dest=ROOT/'play';dest.mkdir(exist_ok=True)
    export_rig(dest/'Xiaoyan.glb',c)
    add_preview(sc)
    txt=bpy.data.texts.new('Readme');txt.write('小檐 | Xiaoyan\n独立原创摄影猫。身体各组以关节为原点。角色静态模型在此修改，步态由游戏代码驱动。\nRigid pivot hierarchy. See src/play_render.js for procedural poses. No textures.\n')
    bpy.ops.wm.save_as_mainfile(filepath=str(dest/'Xiaoyan.blend'),compress=True)
    print('CHARACTER',len(parts),'pivots')
if __name__=='__main__':main()
