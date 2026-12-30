"""Geometric vocabulary for the Yizhi architectural studies.
Blender 4.3+. Local facade coordinates are right (+X), inward (+Y), up (+Z).
All sizes are compositional units. They have no survey interpretation.
"""
from pathlib import Path
import math, random, bpy
from math import sin, cos, pi, radians, degrees, atan2, sqrt, hypot, tau
from mathutils import Vector, Matrix, Euler
ROOT=Path(__file__).resolve().parents[1]
MATS={}
FONTS={}
from daylight import SWATCH,install

def init_assets():
    install(MATS)
    for name,f in [('sans','YZStudyGothic'),('ming','YZStudyMing')]:
        font=bpy.data.fonts.load(str(ROOT/'assets'/'type'/(f+'.otf')))
        font.name=f
        font.pack()
        FONTS[name]=font

def along(start,end,n,mid=False):
    """Equally spaced boundaries or bay centres."""
    return [start+(end-start)*(i+.5)/n for i in range(n)] if mid else [start+(end-start)*i/n for i in range(n+1)]
def xy(pt,angle):
    x,y=pt;return x*cos(angle)-y*sin(angle),x*sin(angle)+y*cos(angle)
def rot(pt,angle,offset=(0,0,0)):
    x,y=xy(pt[:2],angle)
    return (x+offset[0],y+offset[1],pt[2]+offset[2])
def ring_profile(center,radii,n=32):
    return [(center[0]+radii[0]*cos(i*tau/n),center[1]+radii[1]*sin(i*tau/n)) for i in range(n)]
def roundrect(x,y,w,d,r,n=6):
    pts=[]
    r=min(w*.499,d*.499,r)
    for i,(a,b) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
        for k in range(n+1):
            ang=pi*.5*(i+k/n)
            pts.append((x+a*(w/2-r)+r*cos(ang),y+b*(d/2-r)+r*sin(ang)))
    return pts

class Batch:
    """Batches of disconnected editable solids. One part per architectural trade."""
    def __init__(self):
        self.v=[]; self.f=[];self.m=[];self.s=[]
    def __bool__(self):return bool(self.v)
    def face(self,verts,mat,smooth=False):
        self.f.append(tuple(verts));self.m.append(mat);self.s.append(smooth)
    def shell(self,vertices,faces,mat='chalk',smooth=False):
        start=len(self.v);self.v.extend(vertices)
        for f in faces:self.face([i+start for i in f],mat,smooth)
    def box(self,x,y,z,w,d,h,mat='chalk',a=0,orient=None):
        assert min(w,d,h)>0,(w,d,h)
        w*=.5;d*=.5;h*=.5
        pt=[(-w,-d,-h),(w,-d,-h),(w,d,-h),(-w,d,-h),
            (-w,-d,h),(w,-d,h),(w,d,h),(-w,d,h)]
        if orient is not None:
            vs=[tuple(orient@Vector(p)+Vector((x,y,z))) for p in pt]
        elif a:
            vs=[rot(p,a,(x,y,z)) for p in pt]
        else:vs=[(x+u,y+v,z+t) for u,v,t in pt]
        self.shell(vs,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],mat)
    def span(self,x1,x2,y1,y2,z1,z2,mat='chalk'):
        self.box((x1+x2)*.5,(y1+y2)*.5,(z1+z2)*.5,abs(x2-x1),abs(y2-y1),abs(z2-z1),mat)
    def prism(self,path,lo,hi,mat='chalk',plane='XY'):
        p=list(path)
        if p[0]==p[-1]:p=p[:-1]
        n=len(p)
        if sum(p[i][0]*p[(i+1)%n][1]-p[(i+1)%n][0]*p[i][1] for i in range(n))<0:p.reverse()
        if plane=='XZ':p.reverse()
        def vec(q,t):
            return (q[0],q[1],t) if plane=='XY' else ((q[0],t,q[1]) if plane=='XZ' else (t,q[0],q[1]))
        vs=[vec(q,t) for t in (min(lo,hi),max(lo,hi)) for q in p]
        self.shell(vs,[tuple(reversed(range(n))),tuple(range(n,n*2))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],mat)
    def rb(self,x,y,z,w,d,h,r,mat='chalk',n=5):
        self.prism(roundrect(x,y,w,d,r,n),z-h/2,z+h/2,mat)
    def rod(self,p,q,r,mat='steel',n=10,r2=None,smooth=True):
        p,q=Vector(p),Vector(q);axis=(q-p).normalized()
        if (q-p).length<1e-6:raise ValueError((tuple(p),tuple(q)))
        u=axis.cross(Vector((0,0,1)) if abs(axis.z)<.9 else Vector((0,1,0))).normalized();v=axis.cross(u)
        if r2 is None:r2=r
        b=len(self.v)
        for base,radius in ((p,r),(q,r2)):
            self.v.extend(tuple(base+radius*(u*cos(tau*i/n)+v*sin(tau*i/n))) for i in range(n))
        self.face([b+i for i in reversed(range(n))],mat)
        self.face([b+n+i for i in range(n)],mat)
        for i in range(n):self.face([b+i,b+(i+1)%n,b+n+(i+1)%n,b+n+i],mat,smooth)
    def pole(self,x,y,z1,z2,r,mat='chalk',n=16,r2=None):
        self.rod((x,y,z1),(x,y,z2),r,mat,n,r2)
    def member(self,p,q,width,height=None,mat='steel'):
        p,q=Vector(p),Vector(q);axis=q-p
        if height is None:height=width
        u=axis.normalized()
        v=(Vector((0,0,1)) if abs(u.z)<.999 else Vector((0,1,0))).cross(u).normalized()
        w=u.cross(v)
        self.box(*((p+q)*.5),axis.length,width,height,mat,orient=Matrix((u,v,w)).transposed())
    def hoop(self,c,r,t,mat='steel',n=32,m=6,plane='XY',sweep=tau,begin=0):
        x,y,z=c
        k=len(self.v)
        closed=abs(sweep-tau)<.0001
        for i in range(n if closed else n+1):
            a=begin+sweep*i/n
            for j in range(m):
                b=tau*j/m;u=(r+t*cos(b))*cos(a);v=(r+t*cos(b))*sin(a);w=t*sin(b)
                self.v.append((x+u,y+v,z+w) if plane=='XY' else ((x+u,y-w,z+v) if plane=='XZ' else (x+w,y+u,z+v)))
        for i in range(n):
            for j in range(m):
                k2=(i+1)%n if closed else i+1
                self.face([k+i*m+j,k+k2*m+j,k+k2*m+(j+1)%m,k+i*m+(j+1)%m],mat,True)
    def blob(self,c,rr,mat='leaf',n=10,m=6,rng=None,rough=0,smooth=True):
        x,y,z=c;rx,ry,rz=rr;k=len(self.v)
        self.v.append((x,y,z-rz))
        for j in range(1,m):
            phi=(j/m-.5)*pi
            for i in range(n):
                a=tau*(i+(j%2)*.43)/n
                f=(1+rng.uniform(-rough,rough)) if rng else 1
                self.v.append((x+rx*f*cos(phi)*cos(a),y+ry*f*cos(phi)*sin(a),z+rz*f*sin(phi)))
        end=len(self.v);self.v.append((x,y,z+rz))
        for i in range(n):
            self.face([k,k+1+(i+1)%n,k+1+i],mat,smooth)
            self.face([end,end-n+i,end-n+(i+1)%n],mat,smooth)
            for j in range(m-2):
                a=k+1+j*n+i;b=k+1+j*n+(i+1)%n
                if rough:
                    self.face([a,b,a+n] if j%2==0 else [a,b,b+n],mat,smooth)
                    self.face([b,b+n,a+n] if j%2==0 else [a,b+n,a+n],mat,smooth)
                else:self.face([a,b,b+n,a+n],mat,smooth)
    def lathe(self,x,y,z,profile,mat='chalk',n=32):
        """Turn a closed section, from outside bottom moving upwards, around vertical Z."""
        b=len(self.v);m=len(profile)
        for r,h in profile:
            self.v.extend((x+r*cos(tau*i/n),y+r*sin(tau*i/n),z+h) for i in range(n))
        for j in range(m):
            for i in range(n):
                ip=(i+1)%n;jp=(j+1)%m
                self.face([b+j*n+i,b+j*n+ip,b+jp*n+ip,b+jp*n+i],mat,True)
    def arc(self,x,y,r1,r2,a1,a2,lo,hi,mat='chalk',n=48):
        """Annular band, a=0 faces local -Y, positive angles turn toward +X."""
        a1,a2=sorted((a1,a2));r1,r2=sorted((r1,r2));b=len(self.v)
        for a in along(a1,a2,n):
            self.v.extend([(x+r*sin(a),y-r*cos(a),z) for r,z in ((r1,lo),(r2,lo),(r2,hi),(r1,hi))])
        self.face((b,b+1,b+2,b+3),mat)
        for i in range(n):
            for j in range(4):
                s=b+4*i+j;e=b+4*i+(j+1)%4
                self.face((s,s+4,e+4,e),mat,j in (1,3))
        c=b+4*n;self.face((c+3,c+2,c+1,c),mat)
    def add(self,other,offset=(0,0,0),a=0,scale=1):
        k=len(self.v)
        if isinstance(scale,(tuple,list)):sx,sy,sz=scale
        else:sx=sy=sz=scale
        self.v.extend(rot((x*sx,y*sy,z*sz),a,offset) for x,y,z in other.v)
        self.f.extend(tuple(k+i for i in f) for f in other.f)
        self.m.extend(other.m);self.s.extend(other.s)
    def mesh(self,name):
        mesh=bpy.data.meshes.new(name)
        mesh.from_pydata(self.v,[],self.f)
        if mesh.validate(verbose=False):raise ValueError('Invalid faces: '+name)
        order={m:i for i,m in enumerate(dict.fromkeys(self.m))}
        for m in order:mesh.materials.append(MATS[m])
        if len(order)>1:mesh.polygons.foreach_set('material_index',[order[m] for m in self.m])
        if any(self.s):mesh.polygons.foreach_set('use_smooth',self.s)
        mesh.update()
        return mesh

def attach(c,o,parent=None,pos=(0,0,0),a=0,scale=1):
    c.objects.link(o);o.parent=parent;o.location=pos;o.rotation_euler[2]=a
    o.scale=scale if isinstance(scale,(list,tuple)) else (scale,)*3
    return o
def soften(o,width,segments=2):
    if width<=0:return
    mod=o.modifiers.new('微倒角 / Arris','BEVEL')
    mod.width=width;mod.segments=segments;mod.limit_method='ANGLE';mod.angle_limit=radians(37)
    mod.harden_normals=True;mod.use_clamp_overlap=True
    mod.miter_outer='MITER_SHARP'
class Group:
    def __init__(self,code,title,coll=None,parent=None,pos=(0,0,0),a=0,scale=1):
        self.code=code
        self.c=coll or bpy.data.collections.new(code+' / '+title)
        self.o=attach(self.c,bpy.data.objects.new(code+' · '+title,None),parent,pos,a,scale)
        self.o.empty_display_type='PLAIN_AXES';self.o.empty_display_size=.12
    def group(self,title,pos=(0,0,0),a=0,scale=1,folder=False):
        c=self.c
        if folder:
            c=bpy.data.collections.new(self.code+' / '+title);self.c.children.link(c)
        return Group(self.code,title,c,self.o,pos,a,scale)
    def part(self,name,batch,bevel=0,pos=(0,0,0),a=0,scale=1,seg=2):
        if not batch:return None
        name=self.code+' · '+name
        mesh=batch.mesh(name) if isinstance(batch,Batch) else batch
        o=attach(self.c,bpy.data.objects.new(name,mesh),self.o,pos,a,scale)
        soften(o,bevel,seg);return o
    def copy(self,name,prototype,pos=(0,0,0),a=0,scale=1):
        o=prototype.copy();o.name=self.code+' · '+name
        return attach(self.c,o,self.o,pos,a,scale)
    def label(self,body,pos,size,depth=.035,mat='ink',a=0,font='sans',tracking=1,vertical=False,up=False,name=None):
        name=self.code+' · '+(name or '立体字 '+body.replace('\n',''))
        cu=bpy.data.curves.new(name,'FONT')
        cu.font=FONTS[font];cu.body='\n'.join(body) if vertical else body
        cu.align_x='CENTER';cu.align_y='CENTER';cu.size=size
        cu.space_character=tracking;cu.space_line=1.12*tracking if vertical else 1.16
        cu.extrude=depth*.5;cu.resolution_u=5;cu.fill_mode='BOTH'
        cu.materials.append(MATS[mat])
        obj=attach(self.c,bpy.data.objects.new(name,cu),self.o,pos,a)
        obj.rotation_euler[0]=0 if up else pi/2
        return obj

def plinth(g,w,d,h=.88,x=0,y=0,caption=None):
    if bpy.context.scene.get('single_art_table'):return
    g=g.group('00 展台 · study base',folder=True)
    base=Batch()
    base.rb(x,y,-h*.77,w-.48,d-.48,h*.46,.30,'shadow')
    base.rb(x,y,-h*.43,w-.16,d-.16,h*.27,.25,'dust')
    base.rb(x,y,-h*.182,w,d,h*.364,.24,'snow')
    g.part('层叠底座 / laminated board',base,.024)
    if caption:
        g.label(caption,(x-w*.31,y-d/2-.009,-h*.179),min(.216*h,w/125),.018,'shadow',tracking=1.04)
    return g

def window(b,x,y,z,w,h,nx=3,nz=2,mat='glass',edge='frame',t=.065,transom=.69,depth=.105,outer='ash',sill=True):
    """Closed neutral pane with a projecting surround and independent mullions."""
    b.box(x,y+.045,z,w,.078,h,mat)
    for xx in [x-w*.5+t/2,x+w*.5-t/2]:b.box(xx,y-.015,z,t,depth,h,edge)
    for zz in [z-h*.5+t/2,z+h*.5-t/2]:b.box(x,y-.016,zz,w-2*t,depth,t,edge)
    for xx in along(x-w/2,x+w/2,nx)[1:-1]:b.box(xx,y-.018,z,t*.7,depth*.89,h-2*t,edge)
    for zz in ([z-h/2+h*transom] if nz==2 else along(z-h/2,z+h/2,nz)[1:-1]):
        b.box(x,y-.011,zz,w-2*t,depth*.92,t*.66,edge)
    if sill:b.box(x,y-.01,z-h*.5-.043,w+.12,.31,.086,outer)

def wall_with_windows(g,name,wins,span,h,y=0,z=0,depth=.4,mat='chalk',bvl=.024):
    """Build a strip wall around negative openings. wins are x,z,w,h."""
    l,r=span;xs=sorted(set([l,r]+[round(x+side*w*.5,6) for x,zc,w,ht in wins for side in (-1,1)]))
    assert xs[0]>=l-1e-4 and xs[-1]<=r+1e-4
    b=Batch()
    for x1,x2 in zip(xs,xs[1:]):
        if x2-x1<.0001:continue
        holes=sorted((cz-ht/2,cz+ht/2) for cx,cz,w,ht in wins if abs(cx-(x1+x2)/2)<w/2)
        low=z
        for p,q in holes+[(z+h,z+h)]:
            if p-low>.0001:b.span(x1,x2,y,y+depth,low,p,mat)
            low=q
    return g.part(name,b,bvl,seg=1)
def rails(b,p,q,z,height=1.04,step=.151,mat='steel',bar=.029,posts=True):
    """One horizontal railing, between two XY coordinates."""
    x,y=p;u,v=q;L=hypot(u-x,v-y);a=atan2(v-y,u-x)
    for h,w,t in ((.088,.049,.05),(height,.08,.065)):
        b.box((x+u)/2,(y+v)/2,z+h,L,w,t,mat,a)
    n=max(2,round(L/step))
    for k in range(n+1):
        w=.052 if posts and k%8==0 else bar
        b.box(x+(u-x)*k/n,y+(v-y)*k/n,z+(height+.08)*.5,w,w,height-.08,mat,a)
def condenser():
    b=Batch()
    b.box(0,.215,.316,.85,.43,.60,'ash')
    b.box(0,-.01,.316,.802,.034,.56,'snow')
    b.rod((-.103,-.034,.316),(-.103,-.025,.316),.236,'frame',24)
    b.hoop((-.103,-.040,.316),.224,.012,'chalk',24,5,'XZ')
    for k in range(-5,6):
        r=sqrt(.218**2-(k*.038)**2)
        b.box(-.103,-.042,.316+k*.038,r*2,.012,.012,'steel')
    for i in range(4):b.box(.184+i*.042,-.032,.316,.019,.012,.29,'stone')
    for xx in (-.306,.302):b.box(xx,.18,.018,.08,.36,.036,'dust')
    return b
