"""Compare all the editable character pivots with an independent GLB import."""
import sys,hashlib,json,argparse
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from studio import *
def digest(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def main():
    p=argparse.ArgumentParser()
    p.add_argument('--output',type=Path,default=ROOT/'checks'/'actor.json')
    a=p.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
    source=Path(bpy.data.filepath)
    assert source.name=='Xiaoyan.blend' and len(bpy.data.scenes)==1
    assert not [o for o in bpy.data.objects if o.library]
    assert not [m for m in bpy.data.materials if m.node_tree and any(n.type=='TEX_IMAGE' for n in m.node_tree.nodes)]
    bpy.context.view_layer.update()
    obj=bpy.data.objects['Walker']
    members=[obj,*obj.children_recursive]
    assert len(members)==14
    hierarchy={o.name:o.parent.name if o.parent else '' for o in members}
    ref={o.name:o.matrix_world.copy() for o in members}
    poses=[o.name for o in bpy.data.objects if o.type=='CAMERA']
    assert set(poses)=={'Front','Reverse'}
    bpy.ops.wm.read_factory_settings(use_empty=True)
    glb=source.with_suffix('.glb')
    assert 'FINISHED' in bpy.ops.import_scene.gltf(filepath=str(glb),merge_vertices=False)
    bpy.context.view_layer.update()
    obs=list(bpy.context.scene.objects)
    assert hierarchy=={o.name:o.parent.name if o.parent else '' for o in obs}
    maximum=max(abs(ref[o.name][i][j]-o.matrix_world[i][j]) for i in range(4)for j in range(4)for o in obs)
    assert maximum<.00002
    data={'blender':bpy.app.version_string,'source':source.name,'sourceSHA256':digest(source),'artistCameras':poses,
          'standalone':True,'file':glb.name,'sha256':digest(glb),'nodes':len(obs),'hierarchyMatch':True,
          'maxWorldMatrixError':round(maximum,10),'triangles':sum(len(o.data.polygons)for o in obs if o.type=='MESH')}
    a.output.write_text(json.dumps(data,indent=2)+'\n',encoding='utf8')
    print('CHARACTER VERIFIED',data,flush=True)
if __name__=='__main__':main()
