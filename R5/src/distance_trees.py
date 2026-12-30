"""Produce two optional sets of element indices for distant outdoor greenery.
All three displays share the same complete vertex, normal, material and matrix
buffers. The full mesh is always used for photographs and the separate viewer.
Pure standard library. Only explicitly named plant objects can participate.
"""
from collections import defaultdict
from itertools import product
import struct,json,hashlib,zlib,math
from array import array
from pathlib import Path

FAMILIES=('园林 · 云片冠 ','园林 · 地被 ','灌木 / clipping ','花季 · 洋紫荆树 ','树冠 · folded foliage / ')
def family(name):return next((f for f in FAMILIES if name.startswith(f)),None)

def components(gl,blob,mesh):
    def read(n):
        acc=gl['accessors'][n];view=gl['bufferViews'][acc['bufferView']]
        where=view.get('byteOffset',0)+acc.get('byteOffset',0)
        i=acc['componentType']==5123
        width=2 if i else 12
        assert view.get('byteStride',width)==width
        v=blob[where:where+acc['count']*width]
        return list(v.cast('H')) if i else list(struct.iter_unpack('<fff',v))
    offset=0
    for prim in mesh['primitives']:
        mat=prim['material']
        pts=read(prim['attributes']['POSITION']); norm=read(prim['attributes']['NORMAL'])
        idx=read(prim['indices'])
        vertices=defaultdict(list)
        for i,p in enumerate(pts):vertices[p].append(i)
        parent={p:p for p in vertices}
        def root(p):
            while parent[p]!=p: 
                parent[p]=parent[parent[p]]
                p=parent[p]
            return p
        for k in range(0,len(idx),3):
            x,y,z=idx[k:k+3]
            a=root(pts[x])
            parent[root(pts[y])]=a
            parent[root(pts[z])]=a
        islands=defaultdict(dict)
        for p,ids in vertices.items():islands[root(p)][p]=[(i+offset,norm[i])for i in ids]
        for cluster in islands.values():
            yield mat,cluster
        offset+=len(pts)
def readfile(path):
    b=path.read_bytes()
    n=int.from_bytes(b[12:16],'little')
    return json.loads(b[20:20+n]),memoryview(b)[28+n:]

def sub(p,q):return p[0]-q[0],p[1]-q[1],p[2]-q[2]
def dot(p,q):return p[0]*q[0]+p[1]*q[1]+p[2]*q[2]
def norm2(p):return dot(p,p)
def cross(p,q):return (p[1]*q[2]-p[2]*q[1],p[2]*q[0]-p[0]*q[2],p[0]*q[1]-p[1]*q[0])
def centre(points):return tuple(sum(c)/len(c) for c in zip(*points))
def d2(p,q):return norm2(sub(p,q))

# Six axis directions preserve the widest extent of each clump. Additional
# support points are used for the more prominent silhouettes. Direction sets
# are deterministic and balanced, including upper and lower branch tips.
DIRS=sorted([v for v in product((-1,0,1),repeat=3) if any(v)],
            key=lambda p:{1:0,3:1,2:2}[norm2(p)])

def shell(group,n):
    """Return outward-facing triangles on a small set of original vertices."""
    verts=list(group)
    chosen=verts if len(verts)<=n else list(dict.fromkeys(
           max(verts,key=lambda p:dot(v,p)) for v in DIRS[:n]))
    a=chosen[0];b=max(chosen,key=lambda p:d2(p,a))
    c=max(chosen,key=lambda p:norm2(cross(sub(p,a),sub(b,a))))
    u=cross(sub(b,a),sub(c,a))
    d=max(chosen,key=lambda p:abs(dot(u,sub(p,a))))
    if abs(dot(u,sub(d,a)))<1e-12:return []
    middle=centre([a,b,c,d])
    def face(x,y,z):
        v=cross(sub(y,x),sub(z,x))
        if dot(v,sub(middle,x))>0:
            return (x,z,y,cross(sub(z,x),sub(y,x)))
        return (x,y,z,v)
    hull=[face(a,b,c),face(a,c,d),face(b,a,d),face(c,b,d)]
    for point in chosen:
        if point in (a,b,c,d):continue
        retained=[];boundary={}
        for row in hull:
            x,y,z,normal=row
            if dot(normal,sub(point,x))<=1e-11:
                retained.append(row);continue
            for i,j in ((x,y),(y,z),(z,x)):
                if (j,i) in boundary:del boundary[j,i]
                else:boundary[i,j]=1
        for i,j in boundary:retained.append(face(i,j,point))
        hull=retained
    idx=[]
    for x,y,z,normal in hull:
        if norm2(normal)<1e-20:continue
        # Sharp vertices may occur repeatedly with individual face normals.
        # Choose the variant most closely facing the replacement triangle.
        for p in (x,y,z):
            idx.append(max(group[p],key=lambda v:dot(v[1],normal))[0])
    return idx

def merged(clouds,kind):
    if '云片冠' in kind or 'folded' in kind:
        big=[g for g in clouds if len(g)>=47]
        small=[g for g in clouds if len(g)<47]
        if big:
            centres=list(map(centre,big));groups=[dict(g) for g in big]
            for g in small:
                c=centre(g)
                i=min(range(len(groups)),key=lambda j:d2(centres[j],c))
                groups[i].update(g)
            return groups
    if '洋紫荆' in kind:
        # Group neighbouring flower heads only, never span the entire crown.
        middle=list(map(centre,clouds))
        seeds=[middle[0]]
        for _ in range(min(16,len(clouds))-1):
            seeds.append(max(middle,key=lambda p:min(d2(p,k) for k in seeds)))
        groups=[{} for _ in seeds]
        for c,g in zip(middle,clouds):
            i=min(range(len(groups)),key=lambda j:d2(seeds[j],c))
            groups[i].update(g)
        return [g for g in groups if g]
    out={}
    for g in clouds:out.update(g)
    return [out] if out else []

def levels(gl,blob,mesh,kind):
    mid=[];far=[];clouds=[]
    for mat,group in components(gl,blob,mesh):
        if len(group)<=5:continue
        if 'Bark' in gl['materials'][mat]['name']:
            # Keep a coherent trunk. Narrow twig fans hidden inside leaf
            # clusters do not affect their outer shape at this distance.
            if len(group)>=12:
                mid.extend(shell(group,14 if len(group)>=16 else 8))
            if len(group)>=(12 if '云片冠' in kind else 14):
                far.extend(shell(group,10 if len(group)>=16 else 7))
        else:
            clouds.append(group)
            mid.extend(shell(group,26 if len(group)>=47 else 10))
    for group in merged(clouds,kind):far.extend(shell(group,26))
    return mid,far

def verify(payload,path,gl=None):
    if gl is None:gl=readfile(path)[0]
    binary=zlib.decompress(payload)
    size=struct.unpack_from('<I',binary)[0]
    info=json.loads(binary[4:4+size])
    assert info['source']==hashlib.sha256(path.read_bytes()).hexdigest()
    assert 0<size<=len(binary)-4 and size%2==0
    values=memoryview(binary)[4+size:].cast('H')
    counts=[0,0,0];offset=0
    used={k:0 for k in range(len(gl['meshes']))}
    for node in gl['nodes']:
        if 'mesh'in node:used[node['mesh']]+=1
    shapes={str(k):m for k,m in enumerate(gl['meshes']) if family(m.get('name',''))}
    assert set(shapes)==set(info['meshes'])
    for k,mesh in shapes.items():
        points=sum(gl['accessors'][p['attributes']['POSITION']]['count'] for p in mesh['primitives'])
        full=sum(gl['accessors'][p['indices']]['count'] for p in mesh['primitives'])
        counts[0]+=used[int(k)]*(full//3)
        for level,(start,n) in enumerate(info['meshes'][k],1):
            assert offset==start and 0<n<full and n%3==0
            sel=values[start:start+n]
            assert len(sel)==n and 0<=min(sel) and max(sel)<points
            assert all(len(set(sel[j:j+3]))==3 for j in range(0,n,3))
            counts[level]+=used[int(k)]*(n//3);offset+=n
    assert offset==len(values) and counts[0]>counts[1]>counts[2]>0
    return {'glbSHA256':info['source'],'meshes':len(shapes),'plants':sum(used[int(k)]for k in shapes),
        'full':counts[0],'middle':counts[1],'distant':counts[2],'bytes':len(payload),
        'indicesMatchSourceRanges':True,'onlyGardenMeshes':True}

def create(path,cache=None):
    saved=cache/'plant-indices-v1.z' if cache else None
    if saved and saved.is_file():
        content=saved.read_bytes()
        raw=zlib.decompress(content)
        header=json.loads(raw[4:4+struct.unpack_from('<I',raw)[0]])
        if header['source']==hashlib.sha256(path.read_bytes()).hexdigest():
            verify(content,path)
            return content
    gl,blob=readfile(path)
    meta={'source':hashlib.sha256(path.read_bytes()).hexdigest(),'meshes':{}}
    indices=array('H')
    for k,mesh in enumerate(gl['meshes']):
        kind=family(mesh.get('name',''))
        if not kind:continue
        records=[]
        for layer in levels(gl,blob,mesh,kind):
            records.append([len(indices),len(layer)])
            indices.extend(layer)
        meta['meshes'][str(k)]=records
    header=json.dumps(meta,separators=(',',':')).encode()
    header+=b' '*(len(header)%2)
    raw=struct.pack('<I',len(header))+header+indices.tobytes()
    payload=zlib.compress(raw,9)
    print('Garden detail',verify(payload,path,gl))
    if saved:saved.write_bytes(payload)
    return payload

if __name__=='__main__':
    create(Path(__file__).resolve().parents[1]/'campus'/'Yizhi-Campus-R5.glb')
