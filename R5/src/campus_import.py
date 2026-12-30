"""Check the continuous GLB by actually importing it with Blender."""
import sys,hashlib,json,argparse
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from studio import *
def main():
    p=argparse.ArgumentParser()
    p.add_argument('--base',type=Path,default=ROOT/'campus')
    p.add_argument('--checks',type=Path,default=ROOT/'checks')
    p.add_argument('--output',type=Path)
    a=p.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
    report=json.loads((a.checks/'campus.json').read_text(encoding='utf8'))
    refs=json.loads((a.checks/'campus-placements.json').read_text(encoding='utf8'))
    f=a.base/report['glb']['name']
    assert hashlib.sha256(f.read_bytes()).hexdigest()==report['glb']['sha256']
    bpy.ops.wm.read_factory_settings(use_empty=True)
    assert 'FINISHED' in bpy.ops.import_scene.gltf(filepath=str(f.resolve()),merge_vertices=False)
    sc=bpy.context.scene
    by_name={o.name:o for o in sc.objects}
    assert len(by_name)==len(refs)==report['nodes']
    assert set(by_name)==set(refs),(list(set(refs)-set(by_name))[:10])
    roots=[o for o in sc.objects if o.parent is None]
    assert len(roots)==1 and roots[0].name.startswith('X-Daylight-Campus')
    bpy.context.view_layer.update()
    deps=bpy.context.evaluated_depsgraph_get()
    peak=0;tri=0
    for name,o in by_name.items():
        actual=o.evaluated_get(deps).matrix_world.copy()
        delta=max(abs(actual[i][j]-refs[name][i*4+j])for i in range(4)for j in range(4))
        assert delta<.0005,(name,delta)
        peak=max(peak,delta)
        if o.type=='MESH':
            assert o.data.polygons and o.data.materials
            tri+=len(o.data.polygons)
        else:assert o.type=='EMPTY'
    assert tri==report['glb']['trianglesWithInstances']
    data=dict(blender=bpy.app.version_string,file=f.name,sha256=report['glb']['sha256'],standalone=True,
              comparedWorldMatrices=len(refs),maxAbsoluteError=round(peak,8),triangles=tri,roots=1)
    (a.output or a.checks/'campus-import.json').write_text(json.dumps(data,indent=2)+'\n',encoding='utf8')
    print('CAMPUS IMPORT OK',data)
if __name__=='__main__':main()
