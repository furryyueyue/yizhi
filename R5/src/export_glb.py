"""Export evaluated neutral models using Blender's bundled glTF 2.0 exporter.

No input is saved. The active file is left untouched on disk. Export scenes live
only in this Blender process. Typography becomes mesh data for interchange.
"""
import sys, argparse, json, struct, hashlib, time
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from studio import ROOT,bpy,Matrix
from display import transform
from build import BEDS

FILES={'A':'A-Bridge','B':'B-Arcade','C':'C-Crescent','D':'D-Hall',
       'E':'E-Dining-fiction','F':'F-Classroom-fiction'}

def source_collection(scene):
    roots=[c for c in scene.collection.children if '摄影棚' not in c.name]
    assert len(roots)==1, (scene.name,roots)
    return roots[0]
def stage(code,sc):
    bpy.context.window.scene=sc
    bpy.context.view_layer.update()
    deps=bpy.context.evaluated_depsgraph_get()
    members=list(source_collection(sc).all_objects)
    cache={};objects={}
    reference={o:o.evaluated_get(deps).matrix_world.copy() for o in members}
    out=bpy.data.scenes.new('Study '+FILES[code])
    layer=bpy.data.collections.new(FILES[code]);out.collection.children.link(layer)
    for o in members:
        assert o.type in ('MESH','FONT','EMPTY'),o.name
        data=None
        if o.type!='EMPTY':
            assert all(m.type=='BEVEL' for m in o.modifiers)
            key=(o.data.as_pointer(),tuple((m.width,m.segments,m.angle_limit) for m in o.modifiers))
            if key not in cache:
                if o.type=='MESH' and not o.modifiers:
                    mesh=o.data
                else:
                    mesh=bpy.data.meshes.new_from_object(o.evaluated_get(deps),depsgraph=deps)
                assert len(mesh.polygons)>0 and len(mesh.materials)>0,o.name
                cache[key]=mesh
            data=cache[key]
        obj=bpy.data.objects.new('· '+o.name,data)
        layer.objects.link(obj)
        objects[o]=obj
    roots=[]
    for o,new in objects.items():
        if o.parent:
            new.parent=objects[o.parent]
        else:roots.append(new)
        new.matrix_parent_inverse=o.matrix_parent_inverse.copy()
        new.matrix_basis=o.matrix_basis.copy()
    assert len(roots)==1 and roots[0].type=='EMPTY'
    root=roots[0];root.name=FILES[code]+'  /  '+root.name.split(' · ',1)[-1]
    return out,layer,root,{obj.name:reference[orig] for orig,obj in objects.items()}

def sync_world(sc,expected):
    # Blender 4.3 background exports can see stale matrices on newly linked
    # original objects even though evaluated instances are correct.
    bpy.context.window.scene=sc
    bpy.context.view_layer.update()
    deps=bpy.context.evaluated_depsgraph_get()
    actual={obj.name:obj.evaluated_get(deps).matrix_world.copy() for obj in sc.objects}
    assert set(actual)==set(expected)
    def apply(obj):
        name=obj.name
        delta=max(abs(actual[name][i][j]-expected[name][i][j]) for i in range(4) for j in range(4))
        assert delta<.0002,(name,delta)
        obj.matrix_world=actual[name]
        for child in obj.children:apply(child)
    for obj in sc.objects:
        if obj.parent is None:apply(obj)
    bpy.context.view_layer.update()
    for obj in sc.objects:
        assert max(abs(obj.matrix_world[i][j]-expected[obj.name][i][j]) for i in range(4) for j in range(4))<.0002,obj.name


def describe(f):
    with f.open('rb') as stream:
        magic,ver,n,size,kind=struct.unpack('<4sIII4s',stream.read(20))
        assert (magic,ver,n,kind)==(b'glTF',2,f.stat().st_size,b'JSON')
        g=json.loads(stream.read(size))
    assert len(g['scenes'])==1 and len(g['buffers'])==1 and 'uri' not in g['buffers'][0]
    assert all(not g.get(k) for k in ('images','textures','cameras','animations'))
    ntri=[sum(g['accessors'][p['indices']]['count']//3 for p in m['primitives']) for m in g['meshes']]
    return dict(name=f.name,bytes=n,roots=len(g['scenes'][0]['nodes']),nodes=len(g['nodes']),
        uniqueMeshes=len(ntri),trianglesInMeshLibrary=sum(ntri),
        trianglesWithInstances=sum(ntri[o['mesh']] for o in g['nodes'] if 'mesh' in o),
        materials=len(g['materials']),sha256=hashlib.sha256(f.read_bytes()).hexdigest())

def export(sc,out):
    bpy.context.window.scene=sc;bpy.context.view_layer.update()
    out.parent.mkdir(parents=True,exist_ok=True)
    from daylight import neutralize_for_glb
    neutralize_for_glb()
    success=bpy.ops.export_scene.gltf(filepath=str(out.resolve()),check_existing=False,
        use_active_scene=True,export_format='GLB',export_apply=False,export_animations=False,
        export_cameras=False,export_lights=False,export_yup=True,export_texcoords=False,
        export_materials='EXPORT',export_image_format='NONE',export_skins=False,
        export_morph=False,export_vertex_color='NONE',export_extras=False)
    assert 'FINISHED' in success
    info=describe(out)
    print('RESULT',info,flush=True)
    return info

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--dest',type=Path,default=ROOT/'models')
    p.add_argument('--report',type=Path,default=ROOT/'checks'/'export.json')
    a=p.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
    scenes={s['study']:s for s in bpy.data.scenes if s.get('study') in FILES}
    assert set(scenes)==set(FILES)
    master=bpy.data.scenes.new('Yizhi / Exhibition')
    reports=[];refs={};book={}
    for code,title in FILES.items():
        sc,layer,root,reference=stage(code,scenes[code])
        sync_world(sc,reference)
        book[code]={n:[round(v,7) for row in m for v in row] for n,m in reference.items()}
        reports.append(export(sc,a.dest/'individual'/(title+'.glb')))
        master.collection.children.link(layer)
        pos,angle,scale=transform(code,BEDS[code])
        root.location=pos;root.rotation_euler[2]=angle;root.scale=(scale,)*3
        display_matrix=Matrix.Translation(pos) @ Matrix.Rotation(angle,4,'Z') @ Matrix.Scale(scale,4)
        refs.update({k:display_matrix@m for k,m in reference.items()})
    sync_world(master,refs)
    reports.append(export(master,a.dest/'Yizhi-Daylight.glb'))
    assert reports[-1]['roots']==6
    assert sum(it['trianglesWithInstances'] for it in reports[:-1])==reports[-1]['trianglesWithInstances']
    a.report.parent.mkdir(parents=True,exist_ok=True)
    (a.report.parent/'placements.json').write_text(json.dumps(book,ensure_ascii=False,separators=(',',':'))+'\n',encoding='utf8')
    a.report.write_text(json.dumps(dict(blender=bpy.app.version_string,files=reports),ensure_ascii=False,indent=2)+'\n',encoding='utf8')
if __name__=='__main__': main()
