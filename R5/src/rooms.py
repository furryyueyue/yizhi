"""Shared details for two FICTIONAL open-front room models.
These pieces are never connected to, or dimensioned from, the exterior studies.
"""
from studio import *
from garden import pave

def room_shell(root,w,d,h,n,style):
    """A cutaway shell, one translucent-looking light wall and open top beams."""
    g=root.group('01 独立舞台 · 开放剖面',folder=True)
    rear=d/2; left=-w/2; right=w/2
    base=Batch();b=Batch();p=Batch();panes=Batch();reveal=Batch();rails=Batch()
    base.rb(0,0,.017,w+.64,d+.64,.093,.112,'ash')
    pave(p,left,right,-rear,rear,.095,.724,.724,'chalk' if style=='F' else 'ash',.009,.041)
    for dx in (-1,1):
        b.box((w/2+.106)*dx,0,.239,.218,d+.22,.377,'chalk')
        rails.box((w/2+.106)*dx,0,.452,.245,d+.273,.051,'snow')
    b.box(0,rear+.085,h/2+.057,w+.43,.238,h+.112,'chalk')
    b.box(0,rear-.093,.158,w,.124,.136,'stone')
    if style=='E':
        b.box(right+.082,rear-1.55,h*.5+.07,.257,3.375,h+.093,'chalk')
        b.box(right+.064,-1.398,.644,.205,d-3.185,1.091,'chalk')
        rails.box(right+.058,-1.398,1.21,.268,d-3.185,.061,'stone')
    else:
        b.box(right+.08,rear-1.15,h*.5+.076,.254,2.542,h+.11,'chalk')
        b.box(right+.072,-1.223,.633,.218,d-2.384,1.116,'chalk')
        rails.box(right+.071,-1.223,1.21,.266,d-2.365,.065,'ash')
    sill=.708;hi=h-.517
    b.box(left-.084,0,sill/2,.255,d+.138,sill,'chalk')
    b.box(left-.084,0,h-.171,.291,d+.151,.694,'chalk')
    rails.box(left+.017,0,sill+.018,.395,d+.096,.075,'snow')
    for y in along(-rear+.038,rear-.038,n):
        b.box(left-.088,y,(hi+sill)/2,.31,.246,hi-sill,'snow')
    span=(d-.076)/n
    for j,y in enumerate(along(-rear+.038,rear-.038,n,True)):
        panes.box(left-.128,y,(hi+sill)/2,.033,span-.087,hi-sill,'sky')
        for yy in (y-span/2+.153,y,y+span/2-.153):
            reveal.box(left-.003,yy,(hi+sill)/2,.102,.055,hi-sill,'frame')
        for zz in (sill+.081,hi-.757,hi-.048):
            reveal.box(left-.008,y,zz,.112,span-.232,.062,'frame')
        # Deep louvre box and pull, lit by real shadows.
        reveal.box(left+.086,y,hi-.102,.194,span-.198,.184,'ash')
        for k in range(3+(j%3)*2):
            reveal.box(left+.072,y,hi-.212-k*.061,.092,span-.316,.029,'chalk',orient=Euler((0,radians(-14),0)).to_matrix())
        reveal.pole(left+.136,y+span*.5-.231,hi-.967,hi-.175,.009,'steel',6)
    # Front and top are intentionally cut away. Structural strips carry the light fittings.
    for y in (rear-.25,):
        b.box(0,y,h+.044,w+.37,.572,.294,'snow')
    rails.box(left-.083,0,h+.153,.322,d+.194,.102,'ash')
    rails.box(0,rear,h+.182,w+.546,.641,.092,'ash')
    for x in (left+.171,right-.171):
        b.box(x,rear-.077,h*.5,.411,.249,h,'chalk')
    g.part('展底',base,.008)
    g.part('地板 · 真实分缝',p,.002,seg=1)
    g.part('切面墙与侧窗洞',b,.011)
    g.part('窗框和上悬遮片',reveal,.004,seg=1)
    g.part('压顶与腰线',rails,.006)
    glass=g.part('柔光窗片',panes);glass.visible_shadow=False
    return g

def clock(g,x,y,z,r=.282):
    c=Batch()
    c.rod((x,y-.061,z),(x,y+.012,z),r,'frame',56)
    c.rod((x,y-.073,z),(x,y-.06,z),r*.928,'snow',56)
    c.hoop((x,y-.072,z),r*.94,.027*r,'steel',56,6,'XZ')
    for i in range(60):
        a=i*tau/60;th=.729 if i%5==0 else .802
        c.member((x+r*th*sin(a),y-.082,z+r*th*cos(a)),(x+r*.88*sin(a),y-.082,z+r*.88*cos(a)),.006,.013 if i%5==0 else .005,'ink')
    for a,l,t,dy in ((-1.031,.474,.024,.092),(1.057,.693,.015,.101),(3.368,.766,.006,.11)):
        c.member((x-r*.094*sin(a),y-dy,z-r*.094*cos(a)),(x+r*l*sin(a),y-dy,z+r*l*cos(a)),.01,t,'ink')
    c.rod((x,y-.129,z),(x,y-.105,z),r*.054,'shadow',14)
    return g.part('时钟 · 实体刻度',c)
def plant(g,x,y,z,r=.18,height=.7,seed=1):
    rng=random.Random(600+seed);b=Batch()
    h=r*1.29
    b.lathe(x,y,z,[(r*.72,0),(r*.98,h*.84),(r*1.011,h*.92),(r*1.013,h),(r*.90,h),(r*.84,h*.88),(r*.68,h*.103),(r*.38,h*.08),(r*.38,.0)],'chalk',24)
    b.pole(x,y,z+h*.745,z+h*.917,r*.878,'dust',20)
    for i in range(16):
        a=i*2.39996;plan=Vector((cos(a),sin(a),0));side=Vector((-sin(a),cos(a),0))
        root=Vector((x,y,z+h*.86))+plan*rng.uniform(.08,.41)*r
        tip=root+Vector((0,0,(height-h)*rng.uniform(.41,1.144)))+plan*(r*rng.uniform(.54,1.8))
        mid=root.lerp(tip,.451);b.rod(root,mid,.022*r,'bark',6)
        c=mid.lerp(tip,.48)+Vector((0,0,r*.362))
        wing=side*r*rng.uniform(.172,.479);crease=Vector((0,0,r*.111))
        b.shell([tuple(v) for v in [mid,c-wing,c+crease,c+wing,tip]],[(0,1,2),(0,2,3),(2,1,4),(2,4,3)],rng.choice(['leaf','bark','moss','leaf2']))
    return g.part('盆栽 · 折叶',b)
def book(b,x,y,z,w=.159,d=.216,h=.024,a=0,col='dust'):
    page=Batch()
    page.rb(0,0,h/2,w-.009,d-.006,h-.006,.004,'snow',2)
    for dz in (.002,h-.002):page.rb(0,0,dz,w,d,.004,.005,col,3)
    page.box(-w*.5+.003,0,h*.5,.006,d-.006,h,col)
    page.box(0,d*.08,h+.0006,w*.512,d*.066,.0014,'ash')
    page.box(.032*w,d*.5+.011,h*.55,w*.11,.046,.003,'stone')
    b.add(page,(x,y,z),a)
def open_book(b,x,y,z,w=.152,d=.226,a=0):
    q=Batch()
    q.rb(0,0,.006,w*2.044,d*1.043,.012,.008,'dust',3)
    for sign in (-1,1):
        q.prism([(0,.011),(sign*w,.011),(sign*w,.021),(sign*w*.36,.038),(0,.027)],-d*.5,d*.5,'snow','XZ')
        for i in range(8):
            yy=d*.311-i*d*.072
            q.member((sign*w*.18,yy,.0338),(sign*w*.36,yy,.0386),.0022,.0013,'stone')
            q.member((sign*w*.36,yy,.0386),(sign*w*.837,yy,.0261),.0022,.0013,'stone')
    b.add(q,(x,y,z),a)

def window_table(g,y0,y1,x,style='E'):
    b=Batch()
    L=y1-y0;yc=(y1+y0)/2
    b.rb(x,yc,.835,.457,L,.062,.058,'ash',4)
    for i,y in enumerate(along(y0+.196,y1-.196,4)):
        b.box(x,y,.457,.345,.069,.712,'stone')
        b.box(x,y,.125,.381,.135,.059,'dust')
    g.part('窗边长台',b,.007)
    for j,y in enumerate(along(y0+.44,y1-.44,4,True)):
        if j%2 or style=='E':plant(g,x,y,.87,.13,.539,j)
    return g
def shades(b,x,y,z,kind=0):
    # Shade mouth opens downward. A separate white diffuser closes the luminaire.
    profile=[(.252,.004),(.247,.061),(.207,.124),(.108,.207),(.072,.238),(.054,.236),(.064,.204),(.145,.155),(.223,.052),(.233,.0)]
    b.lathe(x,y,z,profile,'chalk' if kind==0 else 'stone',28)
    b.pole(x,y,z+.015,z+.025,.228,'light',28)
    b.pole(x,y,z+.219,z+.314,.051,'frame',16)
