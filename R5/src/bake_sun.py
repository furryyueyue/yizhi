"""Rasterize a static, orthographic sun depth buffer for the outdoor game.
Pure Python, no NumPy. This replaces the first GPU shadow pass on supported
browsers. It never replaces the perspective scene, actor, or camera images.
The inputs are exclusively mesh buffers from the exported artistic model.
"""
from array import array
from math import sin,cos,ceil,floor,atan2,hypot
from pathlib import Path
import argparse,hashlib,json,struct,sys,zlib,time
sys.dont_write_bytecode=True
from pack_geometry import multiply
RES=2048
SCHEME='X-depth16-v1'
def sun_matrix(box):
    # Same view and direction as the live WebGL fallback.
    a,e=atan2(6.31,11.59),atan2(13.57,hypot(6.31,11.59))
    right=(cos(a),0.,-sin(a))
    up=(-sin(a)*sin(e),cos(e),-cos(a)*sin(e))
    front=(sin(a)*cos(e),sin(e),cos(a)*cos(e))
    centre=[(box[j]+box[j+3])*.5 for j in range(3)]
    v=[]
    for j in range(3):
        v.extend([right[j]/(382*1.08),up[j]/382,-front[j]/(382*1.8),0.])
    v.extend([-sum(v[a+4*j]*centre[j] for j in range(3)) for a in range(3)])
    return v+[1.]
def fingerprint(data):
    return hashlib.sha256(data).hexdigest()
def decode(raw):
    n=struct.unpack_from('<I',raw)[0]
    return json.loads(raw[4:4+n]),memoryview(raw)[4+n:]
def frame(meta,data):
    info=json.dumps(meta,separators=(',',':')).encode()
    info+=b' '*((-len(info))%4)
    return zlib.compress(struct.pack('<I',len(info))+info+data,8)
def make(raw,res=RES):
    assert sys.byteorder=='little'
    start=time.monotonic()
    info,body=decode(raw)
    assert list(info['instances'])==['X']
    sun=sun_matrix(info['box']['X'])
    # Map NDC coordinates to pixel centers and unsigned 16-bit depth.
    half=res/2
    screen=multiply([half,0,0,0,0,half,0,0,0,0,32767.5,0,half-.5,half-.5,32767.5,1],sun)
    total=info['vertexCount']
    coords=[body[k*total*4:(k+1)*total*4].cast('f') for k in range(3)]
    idx=body[total*24:total*24+2*info['indexCount']].cast('H')
    depth=array('H',[65535])*(res*res)
    vstart=istart=triangles=0
    for i,(nv,ni) in enumerate(info['meshes']):
        faces=[]
        prev=0
        for d in idx[istart:istart+ni]:
            prev=(prev+d)&65535
            faces.append(prev)
        points=list(zip(*(v[vstart:vstart+nv] for v in coords)))
        tris=list(zip(faces[::3],faces[1::3],faces[2::3]))
        for model in info['instances']['X'].get(str(i),[]):
            triangles+=len(tris)
            m=multiply(screen,model)
            X,Y,Z=m[::4],m[1::4],m[2::4]
            proj=[(X[0]*x+X[1]*y+X[2]*z+X[3],
                   Y[0]*x+Y[1]*y+Y[2]*z+Y[3],
                   Z[0]*x+Z[1]*y+Z[2]*z+Z[3]) for x,y,z in points]
            for ia,ib,ic in tris:
                ax,ay,az=proj[ia];bx,by,bz=proj[ib];cx,cy,cz=proj[ic]
                x0=ceil(min(ax,bx,cx));x1=floor(max(ax,bx,cx))
                if x0>x1:continue
                y0=ceil(min(ay,by,cy));y1=floor(max(ay,by,cy))
                if y0>y1:continue
                a=bx-ax;b=by-ay;c=cx-ax;d=cy-ay
                det=a*d-b*c
                if abs(det)<1e-12:continue
                dux,duy,dvx,dvy=d/det,-c/det,-b/det,a/det
                dz1,dz2=bz-az,cz-az
                sx=dz1*dux+dz2*dvx;sy=dz1*duy+dz2*dvy
                bias=1.05*max(abs(sx),abs(sy))+.5
                if x0<0:x0=0
                if x1>=res:x1=res-1
                if y0<0:y0=0
                if y1>=res:y1=res-1
                for py in range(y0,y1+1):
                    xx=x0-ax;yy=py-ay
                    u=xx*dux+yy*duy;v=xx*dvx+yy*dvy
                    z=az+xx*sx+yy*sy+bias
                    first=py*res+x0
                    for p in range(first,first+x1-x0+1):
                        if u>=-1e-9 and v>=-1e-9 and u+v<=1.000000001 and 0<=z<depth[p]:
                            depth[p]=int(z)
                        u+=dux;v+=dvx;z+=sx
        vstart+=nv;istart+=ni
    assert triangles==info['triangles']['X'] and vstart==total and istart==info['indexCount']
    painted=res*res-depth.count(65535)
    assert .075<painted/(res*res)<.95 and min(depth)>0
    meta=dict(scheme=SCHEME,width=res,height=res,matrix=sun,glbSHA256=info['hash'],
              depthSHA256=fingerprint(depth),triangles=triangles,coveredPixels=painted)
    # The slope of an orthographic projection is constant on planar surfaces.
    # A second difference gives short rows of repeated residuals.
    old=step=0;diff=array('H')
    for sample in depth:
        delta=sample-old
        diff.append((delta-step)&65535)
        old=sample;step=delta
    out=frame(meta,diff.tobytes())
    print('Sun depth',res,triangles,'triangles',painted,'samples',len(out),'bytes',round(time.monotonic()-start,1),'s',flush=True)
    return out
def verify(packed,info):
    assert sys.byteorder=='little'
    header,residuals=decode(zlib.decompress(packed))
    assert header['scheme']==SCHEME and header['glbSHA256']==info['hash']
    assert header['triangles']==info['triangles']['X']
    assert header['width']==header['height']==RES and len(residuals)==2*RES*RES
    assert len(header['matrix'])==16
    assert max(abs(a-b) for a,b in zip(header['matrix'],sun_matrix(info['box']['X'])))<1e-10
    texels=array('H');v=d=0
    for n in residuals.cast('H'):
        d=(d+n)&65535;v=(v+d)&65535;texels.append(v)
    assert fingerprint(texels)==header['depthSHA256']
    assert header['coveredPixels']==RES*RES-texels.count(65535)
    return header
def atlas(xdata,cache=None):
    raw=zlib.decompress(xdata)
    info=decode(raw)[0]
    target=cache/'sun-daylight-v1.z' if cache else None
    if target and target.exists():
        packed=target.read_bytes()
        try:
            verify(packed,info)
            return packed
        except (ValueError,AssertionError,KeyError,struct.error,zlib.error):pass
    packed=make(raw)
    verify(packed,info)
    if target:target.write_bytes(packed)
    return packed
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('cache',type=Path,help='Directory containing X.z from pack_geometry.py')
    a=p.parse_args()
    data=atlas((a.cache/'X.z').read_bytes(),a.cache)
    print('Verified sunlight',fingerprint(data))
