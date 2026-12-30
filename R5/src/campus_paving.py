"""Joined concrete roads and walks for the fictional daylight stage.
One mesh for each finish. The paving kit is already included. Its source
recipe runs in regular Python, never installs add-ons into Blender.
"""
from studio import *
import json,os
def prepare(root,output):
    bpy.context.view_layer.update()
    regions={k:[] for k in ('beds','plaza','trunks')}
    for ob in root.c.all_objects:
        T=ob.matrix_world
        if ob.get('trunk_radius'):
            regions['trunks'].append([round(z,4) for z in T.translation[:2]]+[ob['trunk_radius']])
        if ob.type!='MESH':continue
        if any(w in ob.name for w in ('浅植池与草岛','层叠花池基座')):k='beds'
        elif '广场 · 模数分区' in ob.name:k='plaza'
        else:continue
        m=ob.data
        for p in m.polygons:
            if p.normal.z<.99:continue
            regions[k].append([[round(v,4) for v in (T@m.vertices[j].co)[:2]] for j in p.vertices])
    Path(output).write_text(json.dumps(regions,ensure_ascii=False),encoding='utf8')
    print('Paving input', {k:len(v) for k,v in regions.items()})
def assemble(root):
    if os.getenv('PAVING_STYLE_INPUT'):
        prepare(root,os.environ['PAVING_STYLE_INPUT'])
        return
    records=json.loads((ROOT/'assets'/'design'/'pavement.json').read_text(encoding='utf8'))
    g=root.group('11 / 水泥路 · 混凝土步道',folder=True)
    for layer in records['surfaces']:
        z=layer['z'];key=layer['material']
        b=Batch()
        b.v=[(x/10000,y/10000,z) for x,y in layer['xy']]
        for a,d,c in layer['triangles']:b.face((a,d,c),key)
        if layer.get('edges'):
            base={}
            for a,d in layer['edges']:
                for i in (a,d):
                    if i not in base:
                        base[i]=len(b.v)
                        b.v.append((*b.v[i][:2],-.0028))
                b.face((d,a,base[a],base[d]),key)
        o=g.part(layer['title'],b)
        o['finish']=key
        o['visual_area']=layer['area']
    import campus_boulevard
    campus_boulevard.assemble(g,records['landscape'])
    print('PAVING',records['summary'],flush=True)
