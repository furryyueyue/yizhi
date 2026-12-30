"""Camera book. Each named plate is a separate true camera render."""
from studio import *
SHOTS={}
def add(key,code,title,eye,target,lens=50,shift=0,ortho=0,ratio=1.6,main=True):
    SHOTS[key]=dict(code=code,title=title,eye=eye,target=target,lens=lens,shift=shift,ortho=ortho,ratio=ratio,main=main)
add('00_Collection','0','展台全景',(36,-200,176),(-.7,.15,5.62),54,ortho=193,ratio=1.6)
add('01_Bridge','A','门楼 · 迎光',(-35,-93,36),(-2.02,1.3,15.25),34.6)
add('02_Fins','A','门楼 · 四字与竖格',(27,-46,30.7),(-1,0,26.5),42,ratio=1.82)
add('03_Wall','A','侧墙 · 题字与层廊',(-24,-34,16.3),(-39.5,3.4,11.15),48)
add('19_Elevation','A','门楼 · 正立面',(-3.5,-108,15.582),(-3.5,0,15.582),31.15,ratio=2.18)
add('A_reverse','A','檐口右视',(56,-73,21.5),(-2,0,16),35,main=False)
add('15_Piers','A','门楼 · 仰望柱廊',(-10,-23,3.15),(0,1.4,13.4),28)

def sun(sc,c,direction,energy,angle,scale=1):
    data=bpy.data.lights.new(sc.name[:2]+' · 日光','SUN')
    data.energy=energy;data.angle=radians(angle);data.color=(1,.901,.759)
    ob=attach(c,bpy.data.objects.new(data.name,data),pos=Vector(direction)*scale)
    ob.rotation_euler=(-Vector(direction)).to_track_quat('-Z','Y').to_euler()
    return ob
def softbox(sc,c,title,p,target,energy,size,ysize=None):
    data=bpy.data.lights.new(sc.name[:2]+' · '+title,'AREA')
    data.energy=energy;data.shape='RECTANGLE';data.size=size;data.size_y=ysize or size
    ob=attach(c,bpy.data.objects.new(data.name,data),pos=p)
    ob.rotation_euler=(Vector(target)-Vector(p)).to_track_quat('-Z','Y').to_euler()
    return ob
def samples_for(key):
    if key in ('22_Tray','23_Notebook'):return 96
    if key=='00_Collection':return 80
    return 72 if SHOTS[key]['code'] in ('E','F') else 64

def set_quality(sc,width=2400,samples=64,ratio=1.6,denoise=True):
    sc.render.engine='CYCLES'
    sc.cycles.device='CPU';sc.cycles.samples=samples
    sc.cycles.use_adaptive_sampling=True
    sc.cycles.adaptive_threshold=.029 if samples>=24 else .064
    sc.cycles.adaptive_min_samples=6 if samples>=24 else 2
    sc.cycles.use_denoising=denoise;sc.cycles.denoiser='OPENIMAGEDENOISE'
    sc.cycles.denoising_input_passes='RGB_ALBEDO_NORMAL'
    sc.cycles.max_bounces=4;sc.cycles.diffuse_bounces=3;sc.cycles.glossy_bounces=2
    sc.cycles.transmission_bounces=0;sc.cycles.transparent_max_bounces=4
    sc.cycles.sample_clamp_indirect=3.0;sc.cycles.seed=1512
    sc.render.resolution_x=width;sc.render.resolution_y=round(width/ratio);sc.render.resolution_percentage=100
    sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB'
    sc.render.image_settings.color_depth='8';sc.render.image_settings.compression=25
    sc.render.film_transparent=False;sc.render.use_file_extension=True
    sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
    sc.render.use_stamp=False
    sc.render.pixel_aspect_x=1;sc.render.pixel_aspect_y=1
def setup(sc,code,title,bed=1):
    sc.name=code+' · '+title
    sc.unit_settings.system='NONE'
    sc['study']=code
    sc['scope']='Non-survey exhibition. Fictional interiors are separate objects.'
    import daylight
    sky=daylight.sky_world(sc,code)
    set_quality(sc,3200 if code=='0' else 2560,80 if code=='0' else (72 if code in 'EF' else 64))
    c=bpy.data.collections.new(code+' / 摄影棚 · cameras & light')
    sc.collection.children.link(c)
    group=Group(code,'摄影棚',c)
    b=Batch();b.box(0,0,-bed-.103,3000,3000,.2,'paper')
    floor=group.part('底纸 · 不导出',b);floor.hide_select=True
    floor.display_type='WIRE'
    if code in ('X','A','B','C','D'):
        from backdrop import horizon
        horizon(sc,group)
    sc.view_settings.exposure=-.07
    if code in ['E','F']:
        sc.view_settings.exposure=.081
        sun(sc,c,(-6,-3,6.55),2.36,7.5)
        softbox(sc,c,'天窗柔光',(-8,-.68,3.24),(-1.5,.5,1),325,7,3.18)
        softbox(sc,c,'前向补光',(2,-7,4.05),(1,2,1.63),171,7,3.8)
    elif code=='0':
        sun(sc,c,(-7,-7.4,11.5),3.01,9.1,10)
        softbox(sc,c,'侧后柔光',(29,30,79),(0,0,0),10500,70,68)
    else:
        d=(6.31,-11.59,13.57) if code=='X' else ((-8.55,-5.46,12.61) if code=='B' else (-9.221,-10.46,12.811))
        sun(sc,c,d,4.544,2.69,4)
        softbox(sc,c,'侧后柔光',(31,22,46),(0,0,9),2820,34,42)
    for idx,(k,info) in enumerate((p for p in SHOTS.items() if p[1]['code']==code)):
        if k=='Exteriors' and any(o.get('edit_in_scene')=='E' for o in sc.objects):continue
        data=bpy.data.cameras.new(k+' · '+info['title'])
        ob=attach(c,bpy.data.objects.new(data.name,data),pos=info['eye'])
        ob.rotation_euler=(Vector(info['target'])-Vector(info['eye'])).to_track_quat('-Z','Y').to_euler()
        data.lens=info['lens'];data.sensor_width=36;data.sensor_fit='HORIZONTAL';data.shift_y=info['shift']
        data.clip_start=.025;data.clip_end=2200;data.passepartout_alpha=1;data.display_size=.65
        if info['ortho']:
            data.type='ORTHO';data.ortho_scale=info['ortho']
        if k in ('22_Tray','23_Notebook'):
            data.dof.use_dof=True
            data.dof.focus_distance=(Vector(info['target'])-Vector(info['eye'])).length
            data.dof.aperture_fstop=7.1
            data.dof.aperture_blades=8
        ob['plate']=k;ob['ratio']=info['ratio'];ob['target']=info['target']
        marker=sc.timeline_markers.new(info['title'],frame=1+idx*18);marker.camera=ob
        if idx==0:
            sc.camera=ob;sc.render.resolution_y=round(sc.render.resolution_x/info['ratio'])
            sc.render.filepath='//../renders/'+k+'.png'
        sc.frame_end=idx*18+1
    sc.frame_set(1)
    return sc

add('04_Court','B','白廊 · 中庭',(0,-17.58,17.23),(0,4.04,10.121),18.4)
add('05_Arcade','B','白廊 · 栏板与门窗',(-3.41,-11.71,12.42),(8.68,-.47,11.38),35.8)
add('06_Towers','B','白廊 · 镂空端塔',(28,-60.5,28.9),(-.28,-2.1,8.94),39.73)
add('20_Columns','B','白廊 · 连柱与檐口',(-2.295,2.57,7.821),(3.011,12.516,13.726),21.823)
add('B_axis','B','外墙与廊端',(-33,-42,27.1),(0,0,9.16),36.1,main=False)

add('07_Crescent','C','弧楼 · 弧檐与宽阶',(-1.6,-63.303,20.26),(-1.79,-4.64,5.493),39.2)
add('08_Louvres','C','弧楼 · 白色百叶',(-31.07,-18.68,9.16),(-16.43,-4.125,7.385),55.4)
add('21_Curve','C','弧楼 · 屋面与曲线',(22,-44.09,34.35),(-1,-3.85,4.343),29.63)
add('16_Stair','C','弧楼 · 踏步与扶手',(-2.05,-28.33,3.427),(-10.51,-12.24,5.018),31.24)

add('C_corner','C','左斜视',(-37.2,-52.5,16.66),(-4.05,-4.861,5.737),39.7,main=False)

add('09_Hall','D','风雨操场 · 厚框与屋盖',(26.621,-59.712,26.479),(1.617,.65,5.624),39.82)
add('10_Courtline','D','半场 · 篮架与深窗',(-25.01,-16.903,4.115),(-16.982,1.362,3.366),46.25)
add('D_west','D','场馆侧视',(-41.53,-56.541,33.9),(-.23,-1.147,6.17),38.011,main=False)

add('Exteriors','0','四景陈列',(-46,-176,172),(-21.372,.76,5.4),47,ortho=155,main=False)

add('11_Dining','E','虚构食堂 · 午间',(3.735,-8.18,2.017),(-.416,1.21,1.661),25.15)
add('12_DiningCut','E','虚构食堂 · 展开视角',(9.721,-15.332,11.061),(-.096,-.217,1.01),31.31,shift=-.043)
add('17_Service','E','虚构取餐台',(-2.721,-3.027,1.51),(.696,2.801,1.626),31.036)
add('E_table','E','虚构食堂 · 桌边',(-.122,-5.713,1.611),(-2.685,-1.799,.97),34.5,main=False)

add('13_Classroom','F','虚构教室 · 几何课',(2.625,-6.02,1.927),(-.262,2.073,1.376),24.33)
add('14_ClassCut','F','虚构教室 · 展开视角',(9.647,-14.804,11.367),(-.047,-.166,.953),32.417,shift=-.032)
add('18_Lesson','F','讲桌与黑板',(-2.346,-.75,1.496),(-.227,3.651,1.655),27.55)
add('F_notebook','F','桌上的习作',(-1.518,-4.134,1.497),(-.022,-2.917,.927),37.2,main=False)

add('22_Tray','E','虚构食堂 · 两套餐具',(.447,-4.934,1.773),(1.594,-3.071,.943),43.65)
add('23_Notebook','F','虚构教室 · 翻开的练习册',(1.351,-4.219,1.458),(.28,-3.079,.891),52.168)

add('B_sky','B','檐口仰拍',(-.031,2.773,6.74),(-.03,12.541,13.087),16.768,main=False)
add('B_light','B','圆柱连廊',(1.344,10.164,9.481),(-3.511,13.218,10.143),27.475,main=False)
