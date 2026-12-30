"""Lossless delivery encoding for the one-file viewer. No mesh simplification.

Only handles the local Blender GLB emitted by this project. All vertex positions
and normals are copied as their exact float32 bits. Indices are re-based within
each mesh then differenced modulo 65536 for transport. The original GLB is
authoritative, and the browser draws every triangle, including evaluated bevels.
"""
from array import array
from pathlib import Path
from math import pi
from itertools import product
import argparse,sys,json,hashlib,struct,zlib

ROOT=Path(__file__).resolve().parents[1]
I=[1.,0.,0.,0.,0.,1.,0.,0.,0.,0.,1.,0.,0.,0.,0.,1.]

def multiply(a,b):
    return [sum(a[r+4*k]*b[k+4*c] for k in range(4)) for c in range(4) for r in range(4)]
def point(m,v):
    return [m[i+12]+sum(m[i+4*k]*v[k] for k in range(3)) for i in range(3)]
def matrix(node):
    if 'matrix' in node:return node['matrix']
    x,y,z,w=node.get('rotation',[0,0,0,1])
    a,b,c=node.get('scale',[1,1,1]);tx,ty,tz=node.get('translation',[0,0,0])
    return [a*(1-2*y*y-2*z*z),a*2*(x*y+w*z),a*2*(x*z-w*y),0,
            b*2*(x*y-w*z),b*(1-2*x*x-2*z*z),b*2*(y*z+w*x),0,
            c*2*(x*z+w*y),c*2*(y*z-w*x),c*(1-2*x*x-2*y*y),0,
            tx,ty,tz,1]
def extent(points):
    xyz=list(zip(*points))
    return [min(v) for v in xyz]+[max(v) for v in xyz]
def corners(lohi):
    return product(*zip(lohi[:3],lohi[3:]))
def read_drawing(path):
    if sys.byteorder!='little':raise RuntimeError('A little-endian host is required for this packer.')
    raw=path.read_bytes()
    magic,ver,n,size,kind=struct.unpack_from('<4sIII4s',raw)
    assert (magic,ver,n,kind)==(b'glTF',2,len(raw),b'JSON')
    gl=json.loads(raw[20:20+size]);buffer=memoryview(raw)[28+size:]
    assert not any(gl.get(k) for k in ('images','textures','animations','skins'))
    def accessor(idx,typ):
        a=gl['accessors'][idx];bv=gl['bufferViews'][a['bufferView']]
        c,n,t={'vec':(5126,12,'VEC3'),'idx':(5123,2,'SCALAR')}[typ]
        assert (a['componentType'],a['type'],bv.get('byteStride',n))==(c,t,n)
        i=a.get('byteOffset',0)+bv.get('byteOffset',0)
        return buffer[i:i+n*a['count']]
    # Keep the vertex order and all material boundaries.
    pos=[bytearray() for _ in range(3)];norm=bytearray();col=bytearray();idx=array('H')
    meshes=[];boxes=[]
    for m in gl['meshes']:
        nv=nt=0;lohi=[];previous=0
        for p in m['primitives']:
            assert p.get('mode',4)==4
            u=p['attributes']['POSITION'];v=p['attributes']['NORMAL']
            pts=accessor(u,'vec');nor=accessor(v,'vec');ind=accessor(p['indices'],'idx').cast('H')
            assert len(pts)==len(nor) and len(ind)%3==0
            count=len(pts)//12;assert nv+count<=65536
            ref=gl['accessors'][u];lohi.extend((ref['min'],ref['max']))
            for k in range(3):pos[k].extend(pts.cast('I')[k::3].tobytes())
            norm.extend(nor);col.extend(bytes([p['material']])*count)
            for n in ind:
                val=n+nv
                idx.append((val-previous)&65535)
                previous=val
            nt+=len(ind);nv+=count
        meshes.append([nv,nt])
        boxes.append(extent(lohi))
    instances={};display={};local_boxes={};all_pts=[]
    nodes=gl['nodes']
    for root_index in gl['scenes'][gl.get('scene',0)]['nodes']:
        root=nodes[root_index];code=root['name'][0]
        assert code in 'ABCDEFX' and code not in display
        display[code]=matrix(root);inst={};pts=[]
        def walk(i,mat):
            node=nodes[i];cur=multiply(mat,matrix(node))
            if 'mesh' in node:
                key=node['mesh']
                inst.setdefault(key,[]).append(cur)
                for x in corners(boxes[key]):pts.append(point(cur,x))
            for c in node.get('children',[]):walk(c,cur)
        assert 'mesh' not in root
        for i in root['children']:walk(i,I)
        instances[code]=inst
        local_boxes[code]=extent(pts)
        all_pts.extend(point(display[code],x) for x in pts)
    local_boxes['0']=extent(all_pts)
    assert set(instances)==set('ABCDEF') or len(instances)==1
    # Preserve the complete per-object world transforms and shared mesh instances.
    triangle_counts={c:sum(meshes[k][1]//3*len(v) for k,v in group.items()) for c,group in instances.items()}
    triangle_counts['0']=sum(triangle_counts.values())
    mat=[]
    for m in gl['materials']:
        color=m['pbrMetallicRoughness']['baseColorFactor']
        from daylight import SWATCH
        number=int(m['name'].split(' · ',1)[0])
        material=list(SWATCH)[number-1]
        # The 4th channel selects a finish, all colour channels are linear RGB.
        finish=0
        if material in ('sky','light'):finish=1
        if material in ('glass','mist','solar'):finish=2
        if material in ('water','crest'):finish=3
        if material in ('road','walk','plaza','pave','chalkpath','foundation'):finish=4
        if material in ('steel','frame','title','rim','vermilion'):finish=5
        if material in ('grass','groundcover','pitch','pitch2'):finish=6
        if material in ('leaf','leaf2','moss','fig','jade','tea','petal','petal2'):finish=7
        mat.append([*color[:3],finish])
    assert len(mat)<=96 and any(max(x[:3])-min(x[:3])>.05 for x in mat)
    head=dict(meshes=meshes,objectBounds=boxes,materials=mat,display=display,instances=instances,box=local_boxes,
              triangles=triangle_counts,vertexCount=len(col),indexCount=len(idx),hash=hashlib.sha256(raw).hexdigest())
    h=json.dumps(head,separators=(',',':')).encode('utf-8')
    h+=b' '*((-len(h))%4)
    payload=b''.join([struct.pack('<I',len(h)),h,*pos,norm,idx.tobytes(),col])
    return head,payload
def pack(model,target):
    head,raw=read_drawing(model)
    payload=zlib.compress(raw,8)
    assert zlib.decompress(payload)==raw
    target.parent.mkdir(exist_ok=True,parents=True)
    target.write_bytes(payload)
    print('Viewer geometry',len(payload),'bytes, vertices',head['vertexCount'],'instances',sum(len(v) for g in head['instances'].values() for v in g.values()),'triangles',head['triangles'])
    return head
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--model',type=Path,default=ROOT/'models'/'Yizhi-Daylight.glb')
    p.add_argument('--output',type=Path,required=True)
    a=p.parse_args();pack(a.model,a.output)
