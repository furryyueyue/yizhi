"""Reopen, audit and export only the continuous exhibition X.
The two room scenes stay separate. Use the GLBs in models/individual for them.
"""
from pathlib import Path
import sys,hashlib,json,argparse
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from studio import *
import export_glb as ex
from campus_plates import XSHOTS
from campus_layout import context_rows

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--dest',type=Path,default=ROOT/'campus')
    p.add_argument('--checks',type=Path,default=ROOT/'checks')
    p.add_argument('--proof',action='store_true')
    p.add_argument('--check-only',action='store_true')
    a=p.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
    scenes={sc.get('study'):sc for sc in bpy.data.scenes}
    assert set(scenes)==({'X'} if a.proof else {'E','F','X'})
    sc=scenes['X'];bpy.context.window.scene=sc
    f=Path(bpy.data.filepath)
    report=dict(blender=bpy.app.version_string,file=f.name,sha256=hashlib.sha256(f.read_bytes()).hexdigest(),
        scenes=sorted(scenes),study='fictional campus art model',separateRooms=not a.proof,
        cameras=[t.camera['plate'] for t in sc.timeline_markers],textures=[],trees=0)
    assert set(report['cameras'])==set(XSHOTS)
    assert all(not c.library for c in bpy.data.collections)
    assert not [m for m in bpy.data.materials if m.node_tree and any(n.type=='TEX_IMAGE' for n in m.node_tree.nodes)]
    assert not [o for o in sc.objects if o.type=='FONT' and not o.data.font.packed_file]
    assert all(set(sc.objects).isdisjoint(s.objects) for s in scenes.values() if s is not sc)
    models=ex.source_collection(sc).all_objects
    report['nodes']=len(models)
    report['meshObjects']=len([o for o in models if o.type=='MESH'])
    report['lettering']=[o.data.body.replace('\n','') for o in models if o.type=='FONT']
    assert len(models)>6500 and len(report['lettering'])>=40
    packed={}
    for ob in bpy.data.objects:
        if ob.type!='FONT':continue
        font=ob.data.font
        assert font.packed_file and font.packed_file.size>25000
        if font.name not in packed:
            packed[font.name]={'bytes':font.packed_file.size,
                'sha256':hashlib.sha256(bytes(font.packed_file.data)).hexdigest(),'characters':''}
        row=packed[font.name]
        row['characters']=''.join(sorted(set(row['characters']+ob.data.body.replace('\n',''))))
    report['packedFonts']=packed
    assert len(packed)==3 and all(not t.use_module for t in bpy.data.texts)
    for t in sc.timeline_markers:
        sc.frame_set(t.frame)
        assert sc.camera==t.camera
    sc.frame_set(1)
    assert sc.camera.get('plate')=='X01_Campus'
    assert not [o for o in models if 'laminated board' in o.name]
    for tag in ('A','B','C','D'):
        assert sum(o.name.startswith(tag+' · ')for o in models)>28
    deps=bpy.context.evaluated_depsgraph_get()
    context=context_rows()
    context['trunks']=[]
    for o in models:
        if o.get('trunk_radius'):
            x,y,z=o.evaluated_get(deps).matrix_world.translation
            context['trunks'].append([round(x,3),round(y,3),round(o['trunk_radius'],3)])
    report['trees']=len(context['trunks'])
    print('CAMPUS REOPENED',f.name,report['meshObjects'],'mesh objects',report['trees'],'grove trees',flush=True)
    if a.check_only:return
    a.dest.mkdir(exist_ok=True,parents=True)
    a.checks.mkdir(exist_ok=True,parents=True)
    ex.FILES['X']='X-Daylight-Campus'
    temp,layer,node,reference=ex.stage('X',sc)
    ex.sync_world(temp,reference)
    table={n:[round(v,7) for row in m for v in row]for n,m in reference.items()}
    report['glb']=ex.export(temp,a.dest/'Yizhi-Campus-R5.glb')
    assert report['glb']['roots']==1 and report['glb']['nodes']==len(table)==len(models)
    (a.checks/'campus.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    (a.checks/'campus-placements.json').write_text(json.dumps(table,ensure_ascii=False,separators=(',',':'))+'\n',encoding='utf8')
    (a.dest/'exhibit.json').write_text(json.dumps(context,ensure_ascii=False,separators=(',',':'))+'\n',encoding='utf8')
if __name__=='__main__':main()
