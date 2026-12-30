"""Verify the file, not the build process, by opening it in a new Blender instance."""
from pathlib import Path
import json,sys,argparse,hashlib
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from studio import ROOT, bpy, Vector
from plates import SHOTS
from export_glb import source_collection, FILES
from build import BEDS
from display import transform

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--report',type=Path,default=ROOT/'checks'/'blend.json')
    a=p.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
    scenes={sc['study']:sc for sc in bpy.data.scenes}
    assert set(scenes)==set('0ABCDEF')
    master=scenes['0']
    assert bpy.context.scene==master and master.camera.get('plate')=='00_Collection'
    assert master.frame_current==1
    assert not bpy.data.libraries and not bpy.data.images and not bpy.data.movieclips
    assert all(not t.use_module for t in bpy.data.texts)
    assert all(not o.animation_data for o in bpy.data.objects)
    fonts={o.name:o for o in bpy.data.fonts if o.filepath!='<builtin>'}
    assert set(fonts)=={'YZStudyGothic','YZStudyMing'}
    packed={}
    for key,font in fonts.items():
        assert font.packed_file and font.packed_file.size>25000
        packed[key]={'bytes':font.packed_file.size,
                     'sha256':hashlib.sha256(bytes(font.packed_file.data)).hexdigest(),
                     'characters':''}
    mats=[m for m in bpy.data.materials if m.users]
    for m in mats:
        assert m.get('swatch') and m.use_nodes
        assert all(n.type!='TEX_IMAGE' for n in m.node_tree.nodes)
        for c in (m.diffuse_color,m.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value):
            assert all(0<=v<=1 for v in c)
    assert sum(max(m.diffuse_color[:3])-min(m.diffuse_color[:3])>.04 for m in mats)>9
    assert sum(any(n.type=='TEX_NOISE' for n in m.node_tree.nodes) for m in mats)>5
    displayed={o['edit_in_scene']:o for o in master.objects if 'edit_in_scene' in o}
    assert sorted(displayed)==list('ABCDEF')
    out=[];visible_keys=set()
    for code in '0ABCDEF':
        sc=scenes[code];bpy.context.window.scene=sc
        assert sc.camera and sc.render.engine=='CYCLES'
        assert sc.frame_current==1
        keys={m.camera.get('plate'):m.frame for m in sc.timeline_markers if m.camera}
        assert len(keys)==len(sc.timeline_markers)
        assert set(keys)=={k for k,meta in SHOTS.items() if meta['code']==code and k!='Exteriors'}
        visible_keys.update(keys)
        for k,f in keys.items():
            sc.frame_set(f)
            assert sc.camera.get('plate')==k and sc.camera.type=='CAMERA'
        sc.frame_set(1)
        coll=source_collection(sc)
        objects=list(coll.all_objects)
        if code!='0':
            copy=displayed[code]
            assert copy.instance_type=='COLLECTION' and copy.instance_collection==coll
            loc,angle,scale=transform(code,BEDS[code])
            assert (copy.location-Vector(loc)).length<.0001 and abs(copy.scale[0]-scale)<.0001
            assert all(o.type in ('MESH','EMPTY','FONT') for o in objects)
        text_objs=[o for o in objects if o.type=='FONT']
        for o in text_objs:
            key=o.data.font.name
            body=o.data.body.replace('\n','')
            packed[key]['characters']=''.join(sorted(set(packed[key]['characters']+body)))
        out.append(dict(code=code,scene=sc.name,modelObjects=len(objects),meshObjects=sum(o.type=='MESH' for o in objects),
                 editableText=len(text_objs),cameraFrames=keys))
    keys=[k for k in sorted(visible_keys) if SHOTS[k]['main']]
    assert len(keys)==24 and len({k[:2] for k in keys})==24
    result=dict(file=Path(bpy.data.filepath).name,sha256=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),
        blender=bpy.app.version_string,initialScene=master.name,initialCamera='00_Collection',scenes=out,
        mainPlates=keys,packedFonts=packed,materials=len(mats),achromatic=False,externalLibraries=0,
        images=0,cameraMarkersTested=len(visible_keys))
    a.report.parent.mkdir(exist_ok=True,parents=True)
    a.report.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print('REOPEN OK',result['file'],len(out),'scenes',len(visible_keys),'markers',len(keys),'main plates')
if __name__=='__main__':main()
