"""Independent colour/ground regression checks. Requires only Python 3.10+.

Compares every glTF material's baseColorFactor to the authored linear swatch;
also checks the handedness, covered area and tree clearances of road surfaces.
"""
from pathlib import Path
import math,json,sys,struct,argparse,hashlib
sys.dont_write_bytecode=True
from daylight import SWATCH,linear
ROOT=Path(__file__).resolve().parents[1]
def read_glb(p):
    with p.open('rb')as f:
        magic,version,total,size,tag=struct.unpack('<4sIII4s',f.read(20))
        assert magic==b'glTF' and version==2 and total==p.stat().st_size and tag==b'JSON'
        return json.loads(f.read(size))
def verify_palette(p):
    obj=read_glb(p)
    assert not obj.get('images') and not obj.get('textures')
    labels=list(SWATCH);keys=[]
    err=0.;colored=0
    for entry in obj['materials']:
        index=int(entry['name'].split(' · ',1)[0])-1
        assert 0<=index<len(labels)
        label=labels[index];keys.append(label)
        tag,chip,r,m=SWATCH[label]
        props=entry['pbrMetallicRoughness']
        color=props.get('baseColorFactor',[1,1,1,1])
        assert color[3]==1 and entry.get('alphaMode','OPAQUE')=='OPAQUE'
        expected=linear(chip)
        err=max(err,max(abs(x-y)for x,y in zip(color,expected)))
        assert err<.00005,(p,entry['name'],label,color,expected)
        assert abs(props.get('roughnessFactor',1)-r)<.00005 and abs(props.get('metallicFactor',1)-m)<.00005,(p,label)
        if max(color[:3])-min(color[:3])>.05:colored+=1
    assert colored>1,(p,keys)
    if p.name=='Yizhi-Campus-R5.glb':
        required='chalk snow glass mist clay title road joint kerb walk band track paint acrylic water pitch pitch2 bark leaf petal'.split()
        assert set(required)<=set(keys),set(required)-set(keys)
    return dict(file=p.name,materials=len(keys),strongChroma=colored,maxColorError=err,keys=keys)
def segment_d2(x,y,a,b):
    vx,vy=b[0]-a[0],b[1]-a[1]
    dx=x-a[0];dy=y-a[1]
    s=min(1.,max(.0,(dx*vx+dy*vy)/(vx*vx+vy*vy)))
    return (dx-s*vx)**2+(dy-s*vy)**2
def side(a,b,x,y):
    return (b[0]-a[0])*(y-a[1])-(b[1]-a[1])*(x-a[0])
def verify_surface(surface,trunks):
    mat=surface['material']
    pts=[(x*.0001,y*.0001) for x,y in surface['xy']]
    tally=0;overlaps=set();worst=1e8
    for i,j,k in surface['triangles']:
        a,b,c=pts[i],pts[j],pts[k]
        ds=side(a,b,*c)
        assert ds>0,(mat,a,b,c,ds)
        tally+=ds/2
        if mat not in ('road','walk','kerb'):continue
        lowX,highX=min(a[0],b[0],c[0])-1,max(a[0],b[0],c[0])+1
        lowY,highY=min(a[1],b[1],c[1])-1,max(a[1],b[1],c[1])+1
        for t,(x,y,r) in enumerate(trunks):
            if not(lowX<x<highX and lowY<y<highY):continue
            inside=side(a,b,x,y)>=0 and side(b,c,x,y)>=0 and side(c,a,x,y)>=0
            dist=0 if inside else math.sqrt(min(segment_d2(x,y,a,b),segment_d2(x,y,b,c),segment_d2(x,y,c,a)))
            if dist<r:overlaps.add(t)
            worst=min(worst,dist-r)
    assert not overlaps,(mat,overlaps)
    assert abs(tally-surface['area'])<max(.002,.00001*tally),(mat,tally,surface['area'])
    return dict(material=mat,faces=len(surface['triangles']),inModelUnits=round(tally,3),trunkClips=len(overlaps),
                lowerBoundTrunkMargin=round(min(.5,worst),4) if mat in ('road','walk','kerb') else None)
def all_tree_bases(gl,trunks,max_paving):
    """Check the GLB independently of the staged ground and planters.
    Ground-level trunks have a marked footprint. Separate building studies
    contribute planter trees whose lowest roots must clear all paving layers.
    """
    from pack_geometry import matrix,multiply,I
    seen=set();minimum=[]
    def walk(index,outer):
        obj=gl['nodes'][index]
        m=multiply(outer,matrix(obj))
        if 'mesh'in obj:
            mesh=gl['meshes'][obj['mesh']]
            raised='folded foliage' in mesh['name']
            upright=mesh['name'].startswith(('园林 · 云片冠 ','花季 · 洋紫荆树 '))
            if raised or upright:
                assert max(abs(m[1]),abs(m[9]))<.00001 and m[5]>0
                if raised:
                    bottom=min(gl['accessors'][p['attributes']['POSITION']]['min'][1]for p in mesh['primitives'])
                    minimum.append(m[13]+m[5]*bottom)
                else:
                    point=(m[12],-m[14])
                    match=[i for i,(x,y,r) in enumerate(trunks) if abs(x-point[0])<.001 and abs(y-point[1])<.001]
                    assert len(match)==1 and match[0]not in seen
                    seen.add(match[0])
        for j in obj.get('children',[]):walk(j,m)
    for i in gl['scenes'][gl.get('scene',0)]['nodes']:walk(i,I)
    assert len(seen)==len(trunks)
    assert minimum and min(minimum)>max_paving
    return dict(groundTrunksMatched=len(seen),raisedPlanterTrees=len(minimum),
        highestPaving=round(max_paving,5),lowestPlanterRoot=round(min(minimum),5),
        totalTrees=len(seen)+len(minimum),raisedRootsClearSurfaces=True)
def check(base,scene):
    src=base/'assets/design/pavement.json'
    record=json.loads(src.read_text(encoding='utf8'))
    conf=json.loads(scene.read_text(encoding='utf8'))
    assert record['landscape']['furniture']==conf['furniture']
    trunks=conf['trunks']
    assert len(trunks)==record['summary']['checkedTrunks']+record['summary']['newTrees']
    canopy=all_tree_bases(read_glb(base/'campus/Yizhi-Campus-R5.glb'),trunks,max(s['z']for s in record['surfaces']))
    surface=[verify_surface(s,trunks)for s in record['surfaces']]
    assert {s['material']for s in surface}==set(('road','walk','kerb','joint','band'))
    print('Paving accepted',len(trunks),'marked trunks',sum(r['faces'] for r in surface),'top triangles',flush=True)
    return dict(proceduralSource='src/compose_ground.py',sha256=hashlib.sha256(src.read_bytes()).hexdigest(),
       artworkOnly=True,trunks=len(trunks),treeBases=canopy,surfaces=surface,summary=record['summary'])
if __name__=='__main__':
    ps=argparse.ArgumentParser()
    ps.add_argument('--root',type=Path,default=ROOT)
    ps.add_argument('--scene',type=Path)
    ps.add_argument('--models',action='store_true',help='Material checks only')
    ps.add_argument('--ground',action='store_true',help='Paving checks only')
    ps.add_argument('--output',type=Path)
    opt=ps.parse_args()
    base=opt.root
    result={}
    if not opt.models:result['ground']=check(base,opt.scene or base/'campus/exhibit.json')
    if not opt.ground:
        files=sorted((base/'models').rglob('*.glb'))+sorted((base/'play').glob('*.glb'))
        if not opt.models:files+=sorted((base/'campus').glob('*.glb'))
        assert len(files)==(8 if opt.models else 9)
        result['glb']=[verify_palette(f)for f in files]
        print('Colour keys and linear PBR accepted',len(files),'files',flush=True)
    dest=opt.output or base/'checks/daylight.json'
    dest.parent.mkdir(parents=True,exist_ok=True)
    dest.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
