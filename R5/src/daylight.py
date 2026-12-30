"""Artist's colour keys for a bright afternoon. sRGB chips approximate the
reference lighting, never contain sampled images. The mesh PBR fallback is
also used for our offline viewer; fine grains use generated shader nodes.
"""
from math import radians
# label, sRGB, roughness, metal
SWATCH={
 'paper':('浅灰米 / Backdrop','D3D6D2',.89,0),
 'snow':('明白 / Caps','F3F4EF',.64,0),
 'chalk':('白灰粉刷 / Shell','E7EAE7',.79,0),
 'ash':('雾灰 / Reveals','C3C6C4',.693,0),
 'stone':('花岗石 / Granite','A29F97',.76,0),
 'dust':('背衬 / Contrast','787C7D',.71,0),
 'clay':('砖红 / Terracotta','A35343',.747,0),
 'shadow':('炭灰 / Recess','383F45',.58,.03),
 'ink':('墨色 / Graphite','243039',.476,.08),
 'black':('屏黑 / Deep','191F26',.47,.01),
 'glass':('镀膜玻璃 / Solar control','274356',.147,.496),
 'mist':('浅蓝玻璃 / Glazing','587783',.208,.369),
 'steel':('拉丝银 / Rail','BBC3C5',.348,.63),
 'frame':('深灰铝 / Frame','43505A',.371,.397),
 'bark':('深木 / Bark','664638',.92,0),
 'leaf':('叶绿 / Canopy','5B7F3C',.799,0),
 'leaf2':('新叶 / New','89A24B',.774,0),
 'moss':('荫绿 / Canopy shadow','396137',.876,0),
 'light':('灯白 / Diffuser','FFEDD0',.39,0),
 'sky':('窗外天光 / Light card','BCDFFF',.62,0),
 'trim':('木饰面 / Oak','C79464',.52,.012),
 'title':('拉丝金 / Brass letters','D39F40',.29,.66),
 'vermilion':('朱红 / Lettering','CB3B23',.39,.07),
 'roof':('灰瓦 / Roof','76777A',.754,0),
 'solar':('深色板 / Roof panels','252C39',.328,.27),
 'jade':('深青 / Dark canopy','24503A',.843,0),
 'tea':('黄绿 / Spring foliage','778B35',.86,0),
 'fig':('常绿 / Ficus','426935',.857,0),
 'grass':('草地 / Green','758F50',.905,0),
 'groundcover':('草坡 / Ground cover','64823F',.886,0),
 'mulch':('树池 / Soil','67563E',.898,0),
 'water':('湖青 / Water','417975',.167,.243),
 'crest':('涟漪 / Ripple','8DB6AA',.247,.095),
 'track':('塑胶跑道 / Rubber','BD513D',.814,0),
 'apron':('跑道缓冲 / Apron','AD483A',.803,0),
 'pitch':('深草带 / Turf A','397244',.874,0),
 'pitch2':('浅草带 / Turf B','4F894B',.882,0),
 'paint':('球场红 / Court','CC603F',.7,0),
 'acrylic':('蓝灰球场 / Acrylic','648191',.759,0),
 'keypaint':('篮下 / Key','DA703E',.727,0),
 'rim':('橘红 / Rim','E95524',.48,.133),
 'pool':('排球场 / Teal','368A82',.77,0),
 'pave':('浅灰砖 / Paving','B6B2A9',.82,0),
 'plaza':('切面石 / Plaza','96958E',.775,0),
 'grout':('压缝 / Grout','666863',.82,0),
 'kerb':('缘石 / Kerb','C7C6BC',.804,0),
 'road':('混凝土 / Broom finish','A4A49F',.793,0),
 'walk':('人行混凝土 / Walks','B9B7AD',.801,0),
 'joint':('伸缩缝 / Joint','5F625F',.867,0),
 'band':('压边 / Margins','8D8E8A',.778,0),
 'yellow':('赭黄 / Ochre','D2A249',.64,0),
 'bench':('庭院木 / Wood','925635',.653,0),
 'teal':('湖蓝 / Chairs','408688',.488,.031),
 'birch':('桦木 / Desks','D3AB73',.513,0),
 'board':('黑板 / Blackboard','183E3C',.78,0),
 'red':('胭脂 / Red','BE4A40',.572,0),
 'blue':('蓝靛 / Blue','375477',.579,0),
 'sand':('稻米 / Sand','E4C082',.705,0),
 'pink':('耳尖 / Rose','DF9489',.655,0),
 'coat':('湖蓝布 / Jacket','2C747D',.772,0),
 'cream':('软白 / Cream','FFF0D6',.788,0),
 'foundation':('台基 / Inlays','ABA99F',.853,0),
 'chalkpath':('廊间地坪 / Court paving','ABA99E',.813,0),
 'petal':('花瓣 / Blossom','E9ACBB',.735,0),
 'petal2':('花蕊 / Bud','CB6A87',.78,0),
 'copper':('古铜 / Pavilion','8E4832',.612,.13),
 'glaze':('青瓦 / Glazed ridge','285556',.299,.109)
}
def linear(chip):
    def cv(v):return v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4
    return tuple(cv(int(chip[i:i+2],16)/255) for i in (0,2,4))
def install(mats):
    import bpy
    for i,(key,(title,color,rough,metal)) in enumerate(SWATCH.items(),1):
        mat=bpy.data.materials.new('%02d · '%i+title)
        mat.use_nodes=True
        mat.diffuse_color=(*linear(color),1)
        mat.roughness=rough;mat.metallic=metal
        mat['swatch']=key;mat['sRGB']=color
        mats[key]=mat
        decorate(mat,key)

def decorate(mat,k):
    nodes=mat.node_tree.nodes;link=mat.node_tree.links.new
    bs=nodes.get('Principled BSDF')
    def setp(key,value):bs.inputs[key].default_value=value
    rgb=tuple(mat.diffuse_color)[:3]
    setp('Base Color',(*rgb,1));setp('Roughness',mat.roughness)
    setp('Metallic',mat.metallic);setp('Specular IOR Level',.341)
    if k in ('light','sky'):
        setp('Emission Color',(*rgb,1))
        setp('Emission Strength',2.05 if k=='light' else 1.27)
    if k in ('glass','mist','water','solar'):
        setp('Coat Weight',.38 if k!='water' else .25)
        setp('Coat Roughness',.092 if k!='water' else .129)
        setp('Specular IOR Level',.489)
    # Surface modulation on actual world positions keeps the grain continuous.
    cfg=None
    if k in ('snow','chalk','ash'):cfg=(2.8,.067,0,0)
    if k in ('clay','dust','stone','roof','foundation'):cfg=(1.66,.156,0,0)
    if k in ('bark','bench','trim','birch'):cfg=(3.4,.412,11,.011)
    if k in ('road','walk','pave','kerb','band','plaza','chalkpath'):
        cfg=(1.59,.211,64,.011)
    if k in ('water',):cfg=(.41,.382,2.97,.052)
    if k in ('grass','groundcover','mulch','pitch','pitch2'):
        cfg=(.403,.446,17,.036)
    if k in ('track','apron','paint','pool','acrylic','keypaint'):
        cfg=(.539,.231,44,.012)
    if k in ('moss','leaf','leaf2','tea','fig','jade','petal','petal2'):
        cfg=(6.86,.696,12,.081)
        setp('Specular IOR Level',.251)
        setp('Emission Color',(*rgb,1));setp('Emission Strength', .071)
    if cfg is None:return
    scale,amount,grain,relief=cfg
    def new(t,pos,label):
        n=nodes.new('ShaderNode'+t);n.location=pos;n.label=label;return n
    pos=new('NewGeometry',(-1120,280),'空间坐标').outputs['Position']
    if k in ('bark','bench','birch','trim','water'):
        stretch=new('VectorMath',(-906,301),'纹方向');stretch.operation='MULTIPLY'
        stretch.inputs[1].default_value=((2.89,2.97,.348) if k=='bark' else (.469,2.109,1.9))
        link(pos,stretch.inputs[0]);pos=stretch.outputs[0]
    def noise(freq,y,title,detail):
        n=new('TexNoise',(-664,y),title);n.noise_dimensions='3D'
        link(pos,n.inputs['Vector']);n.inputs['Scale'].default_value=freq
        n.inputs['Detail'].default_value=detail;n.inputs['Roughness'].default_value=.641
        return n.outputs['Fac']
    base=noise(scale,367,'色差',3.2)
    ramp=new('ValToRGB',(-421,409),'日光色阶')
    for e,v,m in zip(ramp.color_ramp.elements,(.209,.791),(1-amount,1+amount)):
        e.position=v;e.color=(*(min(1,c*m) for c in rgb),1)
    link(base,ramp.inputs[0]);link(ramp.outputs[0],bs.inputs['Base Color'])
    if grain:
        fine=noise(grain,-21,'面层颗粒',2.34)
        bump=new('Bump',(-361,-55),'细微凹凸')
        bump.inputs['Distance'].default_value=relief
        bump.inputs['Strength'].default_value=.211 if k!='water' else .269
        link(fine,bump.inputs['Height']);link(bump.outputs[0],bs.inputs['Normal'])

def neutralize_for_glb():
    """Collapse generated textures on the export process only. Never save over a blend."""
    import bpy
    for mat in bpy.data.materials:
        if not mat.use_nodes or not mat.get('swatch'):continue
        tree=mat.node_tree
        bs=tree.nodes.get('Principled BSDF')
        for link in list(tree.links):
            if link.to_node==bs:tree.links.remove(link)
        for n in list(tree.nodes):
            if n.type not in ('BSDF_PRINCIPLED','OUTPUT_MATERIAL'):tree.nodes.remove(n)
        for key,value in [('Base Color',mat.diffuse_color),('Metallic',mat.metallic),('Roughness',mat.roughness),('Specular IOR Level',.5),('Coat Weight',0),('Emission Strength',0)]:
            bs.inputs[key].default_value=value

def sky_world(sc,code):
    """A procedural day sky, separate from the key sun to keep shadows controllable."""
    import bpy
    sky=bpy.data.worlds.new(code+' · 晴日 / Cotton sky')
    sky.use_nodes=True;sc.world=sky
    ns=sky.node_tree.nodes;link=sky.node_tree.links.new
    bg=ns.get('Background');bg.location=(605,30)
    ns.get('World Output').location=(804,32)
    def new(t,p):
        n=ns.new('ShaderNode'+t);n.location=p;return n
    ray=new('TexCoord',(-1120,121)).outputs['Generated']
    z=new('SeparateXYZ',(-883,188));link(ray,z.inputs[0])
    kt=new('Math',(-698,204));kt.operation='ABSOLUTE';link(z.outputs['Z'],kt.inputs[0])
    gradient=new('ValToRGB',(-461,210));link(kt.outputs[0],gradient.inputs[0])
    rr=gradient.color_ramp;rr.elements[0].color=(1.439,1.752,1.938,1)
    rr.elements[1].color=(.127,.416,.964,1)
    rr.elements.new(.253).color=(.451,.906,1.436,1)
    cloud=new('TexNoise',(-873,-211));link(ray,cloud.inputs['Vector'])
    cloud.inputs['Scale'].default_value=5.428;cloud.inputs['Detail'].default_value=5
    cloud.inputs['Roughness'].default_value=.623
    w=new('ValToRGB',(-598,-184));link(cloud.outputs['Fac'],w.inputs[0])
    for step,f,level in zip(w.color_ramp.elements,(.546,.713),(0,.857)):
        step.position=f;step.color=(level,level,level,1)
    mx=new('MixRGB',(-151,112));link(w.outputs[0],mx.inputs[0]);link(gradient.outputs[0],mx.inputs[1])
    mx.inputs[2].default_value=(2.062,2.118,2.262,1)
    path=new('LightPath',(-183,-191))
    balance=new('Math',(27,-115));balance.operation='MULTIPLY_ADD'
    link(path.outputs['Is Camera Ray'],balance.inputs[0])
    balance.inputs[1].default_value=1.048
    balance.inputs[2].default_value=.437 if code in ('E','F') else .373
    link(mx.outputs[0],bg.inputs['Color']);link(balance.outputs[0],bg.inputs['Strength'])
    return sky
