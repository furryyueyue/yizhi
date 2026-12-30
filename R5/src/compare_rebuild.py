"""Compare a second build with the original, allowing minor Blender rounding.
Standard library only. Applicable to the .glb files created by this project.
We compare the same transforms and positions, not tessellation normals or screenshots.
"""
import argparse,collections,hashlib,itertools,json,math,struct,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
LIMIT=.0001

def check(flag,text):
    if not flag:raise ValueError(text)
def load(path):
    data=path.read_bytes()
    magic,ver,total,n,tag=struct.unpack_from('<4sIII4s',data)
    check((magic,ver,total,tag)==(b'glTF',2,len(data),b'JSON'),path.name)
    return json.loads(data[20:20+n]),memoryview(data)[28+n:],hashlib.sha256(data).hexdigest()

def streams(obj,prim):
    meta,blob,_=obj
    def attr(j,code,t,n):
        a=meta['accessors'][j]
        v=meta['bufferViews'][a['bufferView']]
        check((a['componentType'],a['type'],v.get('byteStride',n))==(code,t,n),'unexpected stream')
        start=a.get('byteOffset',0)+v.get('byteOffset',0)
        b=blob[start:start+a['count']*n]
        check(len(b)==a['count']*n,'truncated stream')
        return b
    return attr(prim['attributes']['POSITION'],5126,'VEC3',12),attr(prim['indices'],5123,'SCALAR',2)

def faces(pts,ids):
    # Preserve winding. Cyclic permutation and face order are immaterial.
    uv=[bytes(pts[i:i+12]) for i in range(0,len(pts),12)]
    counts=collections.Counter()
    for i,j,k in struct.iter_unpack('<HHH',ids):
        a,b,c=uv[i],uv[j],uv[k]
        counts[min(a+b+c,b+c+a,c+a+b)]+=1
    return counts

def match(a,b):
    # Only unmatched faces remain. Identify corresponding faces by the centroid,
    # then compare all three corners with cyclic rotation. No unit conversion.
    def coordinates(raw):
        return list(struct.iter_unpack('<fff',raw))
    def cell(points):
        return tuple(math.floor(sum(nums)/(3*LIMIT)) for nums in zip(*points))
    buckets=collections.defaultdict(list)
    for k in b.elements():
        t=coordinates(k);buckets[cell(t)].append(t)
    hi=0.
    for k in a.elements():
        tri=coordinates(k)
        here=cell(tri)
        best=(float('inf'),None,None)
        for add in itertools.product((-1,0,1),repeat=3):
            key=tuple(i+j for i,j in zip(here,add))
            for i,t in enumerate(buckets.get(key,())):
                e=min(max(math.dist(x,y) for x,y in zip(tri,t[j:]+t[:j])) for j in range(3))
                if e<best[0]:best=(e,key,i)
        e,key,index=best
        check(e<=LIMIT,'triangle corner mismatch: '+str(e))
        buckets[key].pop(index)
        hi=max(hi,e)
    check(not any(buckets.values()),'unmatched triangle')
    return hi

def compare(path,other):
    ref=load(path);rep=load(other)
    a,b=ref[0],rep[0]
    for k in ('scenes','nodes','meshes','materials'):
        check(a.get(k)==b.get(k),path.name+' differs in '+k)
    n=fuzz=0;err=0.
    for item in a['meshes']:
        for p in item['primitives']:
            xp,xi=streams(ref,p);yp,yi=streams(rep,p)
            check(len(xi)==len(yi) and len(xi)%6==0,'index count')
            n+=len(xi)//6
            if xp==yp and xi==yi:continue
            x=faces(xp,xi);y=faces(yp,yi)
            if x==y:continue
            fuzz+=sum((x-y).values())
            err=max(err,match(x-y,y-x))
    return {'file':path.name,'structureMatches':True,'uniqueMeshTriangles':n,'comparedWithinTolerance':fuzz,
            'maxLocalCornerDistance':err,'sourceSHA256':ref[2],'rebuildSHA256':rep[2]}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('rebuilt',type=Path)
    p.add_argument('--reference',type=Path,default=ROOT)
    p.add_argument('--output',type=Path)
    args=p.parse_args()
    first,other=args.reference.resolve(),args.rebuilt.resolve()
    check(first!=other,'choose a separate rebuild')
    def read(root,file):
        return json.loads((root/'checks'/file).read_text(encoding='utf8'))
    for key in ('campus-placements.json','placements.json','composition.json','motion.json','exhibit-motion.json'):
        check(read(first,key)==read(other,key),key)
    c1,c2=[read(out,'campus.json') for out in (first,other)]
    for key in ('cameras','scenes','nodes','meshObjects','trees','lettering','packedFonts','textures'):
        check(c1[key]==c2[key],key)
    check(c1['glb']['trianglesWithInstances']==c2['glb']['trianglesWithInstances'],'instances')
    for key in ('campus/exhibit.json',):
        check(json.loads((first/key).read_text(encoding='utf8'))==json.loads((other/key).read_text(encoding='utf8')),key)
    cases=['campus/Yizhi-Campus-R5.glb','models/Yizhi-Daylight.glb','play/Xiaoyan.glb']
    cases+=sorted(x.relative_to(first).as_posix() for x in (first/'models'/'individual').glob('*.glb'))
    check(len(cases)==9,'expected nine models')
    report=dict(scope='scene, instance, material and triangle positions with winding. Does not test normals or pixels.',
                localPositionTolerance=LIMIT,matchedCampusMatrices=c1['nodes'],matchedCameras=len(c1['cameras']),
                groupMetrics=True,controllerTestResultsEqual=True,sceneConfigMatches=True,files=[])
    for f in cases:
        row=compare(first/f,other/f)
        report['files'].append(row)
        print(row['file'],row['uniqueMeshTriangles'],row['maxLocalCornerDistance'],flush=True)
    if args.output:
        args.output.parent.mkdir(exist_ok=True,parents=True)
        args.output.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    print('PASS separate build',len(cases),'models')
if __name__=='__main__':main()
