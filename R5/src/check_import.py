"""Open each GLB in a clean Blender scene. Compare every exported object and triangle."""
import sys, json, argparse, hashlib
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from studio import ROOT,bpy,Vector,Matrix
from display import transform
from build import BEDS
from export_glb import FILES

def bounds(root,snapshots):
    children=[o for o in root.children_recursive if o.type=='MESH']
    assert children
    # AABB corner check per component. The exhibition uses translation & uniform scaling.
    corners=[snapshots[o]@Vector(c) for o in children for c in o.bound_box]
    return [min(c[i] for c in corners) for i in range(3)]+[max(c[i] for c in corners) for i in range(3)]

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--models',type=Path,default=ROOT/'models')
    p.add_argument('--checks',type=Path,default=ROOT/'checks')
    a=p.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
    export=json.loads((a.checks/'export.json').read_text(encoding='utf8'))
    results=[];individual={}
    refs=json.loads((a.checks/'placements.json').read_text(encoding='utf8'))
    for row in export['files']:
        name=row['name'];is_whole=name=='Yizhi-Daylight.glb'
        f=(a.models if is_whole else a.models/'individual')/name
        assert hashlib.sha256(f.read_bytes()).hexdigest()==row['sha256'],name
        bpy.ops.wm.read_factory_settings(use_empty=True)
        assert not bpy.context.scene.objects
        ret=bpy.ops.import_scene.gltf(filepath=str(f.resolve()),merge_vertices=False)
        assert 'FINISHED' in ret,name
        bpy.context.view_layer.update()
        sc=bpy.context.scene
        roots=[o for o in sc.objects if not o.parent]
        models=[o for o in sc.objects if o.type=='MESH']
        assert all(o.type in ('EMPTY','MESH') for o in sc.objects)
        tris=sum(len(o.data.polygons) for o in models)
        assert len(sc.objects)==row['nodes'],(name,len(sc.objects),row['nodes'])
        assert len(roots)==row['roots'],(name,len(roots))
        assert tris==row['trianglesWithInstances'],(name,tris,row['trianglesWithInstances'])
        assert all(o.data.materials and o.data.polygons for o in models)
        code_set=set();diffs=[]
        deps=bpy.context.evaluated_depsgraph_get()
        snapshots={o:o.evaluated_get(deps).matrix_world.copy() for o in sc.objects}
        for root in roots:
            code=root.name[0];code_set.add(code)
            assert code in FILES and root.name.startswith(FILES[code])
            b=bounds(root,snapshots)
            pos,angle,scale=transform(code,BEDS[code])
            world=Matrix.Translation(pos) @ Matrix.Rotation(angle,4,'Z') @ Matrix.Scale(scale,4) if is_whole else Matrix.Identity(4)
            branch=[root]+list(root.children_recursive)
            by_name={o.name:o for o in branch}
            missing=set(refs[code])-set(by_name)
            assert not missing and len(branch)==len(refs[code]), (code,list(missing)[:5])
            for node_name,m in refs[code].items():
                goal=world@Matrix([m[i:i+4] for i in range(0,16,4)])
                actual=snapshots[by_name[node_name]]
                diff=max(abs(actual[i][j]-goal[i][j]) for i in range(4) for j in range(4))
                assert diff<.0005,(node_name,diff)
                diffs.append(diff)
            if is_whole:
                pos,angle,scale=transform(code,BEDS[code])
                expected=[v*scale+pos[i%3] for i,v in enumerate(individual[code])]
                assert angle==0 and max(abs(x-y) for x,y in zip(b,expected))<.001,(code,b,expected)
            else:individual[code]=b
        assert code_set==(set(FILES) if is_whole else {name[0]})
        results.append(dict(file=name,roots=sorted(code_set),nodes=len(sc.objects),meshNodes=len(models),triangles=tris,
                            standalone=True,sizeAndPositionMatched=True,comparedWorldMatrices=len(diffs),maxAbsoluteError=round(max(diffs),8)))
        print('IMPORT CHECK',results[-1],flush=True)
    assert len(results)==7
    (a.checks/'import.json').write_text(json.dumps(dict(blender=bpy.app.version_string,files=results),ensure_ascii=False,indent=2)+'\n',encoding='utf8')
if __name__=='__main__':main()
