"""Roadside trees, blossom branches and double-petal lanterns.
The new elements are scene dressing made for this project."""
from functools import lru_cache
from studio import *
from campus_park import grove_crown,shrub_mesh
from garden import bench

@lru_cache(None)
def flowering_tree(seed):
    r=random.Random(9865+seed)
    b=Batch()
    trunk=[(.0,.0,.0),(.016,.053,1.23),(-.148,-.062,2.11),(.295,.079,3.28),(.023,.184,4.54),(.217,-.089,5.61)]
    for k,(p,q) in enumerate(zip(trunk,trunk[1:])):
        b.rod(p,q,.223-k*.037,'bark',9,.193-k*.037)
    for arm in range(14):
        a=arm*2.39996+.154*seed
        d=Vector((cos(a),sin(a),0))
        anchor=Vector(trunk[min(4,1+arm//4)])
        branch=anchor+d*(r.uniform(1.763,2.808)*(1-.037*arm))+Vector((0,0,1.361+r.random()*.73))
        elbow=branch.lerp(anchor,.47)+Vector((.127,.02,.287))
        b.rod(anchor,elbow,.097,'bark',7,.061);b.rod(elbow,branch,.061,'bark',6,.032)
        for k in range(7):
            t=k*2.4+a
            v=Vector((cos(t),sin(t),.31+.87*r.random()))
            point=branch+v*r.uniform(.397,1.051)
            p=r.choice(['petal','petal2','petal','petal','moss'])
            b.rod(branch,point,.024,'bark',5,.011)
            b.blob(point,(.566,.521,.449),p,7,5,r,.179)
            for j in range(15):
                a2=t+j*2.4
                v=Vector((cos(a2),sin(a2),r.uniform(-.76,1))).normalized()
                m=point+v*r.uniform(.472,.663)
                u=Vector((-v.y,v.x,v.z*.091)).normalized()*r.uniform(.096,.186)
                d2=Vector((0,0,.143))
                b.shell([m-u,m-d2,m+u,m+d2,m+.061*v],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],r.choice([p,p,'petal','petal2','cream']))
    return b.mesh('花季 · 洋紫荆树 '+str(seed))

def lamp():
    b=Batch()
    b.pole(0,0,.004,.084,.244,'ash',12)
    b.pole(0,0,.083,.433,.194,'frame',12,.152)
    b.pole(0,0,.403,5.433,.109,'chalk',12,.068)
    for z in (.541,3.421,5.39):
        b.pole(0,0,z-.043,z+.043,.119,'steel',12)
    for side in (-1,1):
        size=(1 if side==1 else .718)
        def position(t):return (side*size*(1.28-1.28*cos(t)),0,4.24+size*1.547*sin(t))
        for j in range(11):b.rod(position(j*pi/22),position((j+1)*pi/22),.049,'chalk',8)
        p=Vector(position(pi*.5));q=p+Vector((side*.48*size,0,.036))
        b.member(p,q,.095,.089,'chalk')
        b.blob(q,(.43*size,.163,.078),'chalk',11,4)
        b.blob(q-Vector((0,0,.043)),(.351*size,.136,.053),'cream',10,4)
    b.pole(0,0,5.37,5.72,.066,'chalk',10,.036)
    return b.mesh('花瓣路灯 · 成对弧杆')
def assemble(g,records):
    trees=g.group('绿化 · 成行树与花木',folder=True)
    fixtures=g.group('路边 · 长凳与花瓣灯',folder=True)
    luminaire=lamp()
    r=random.Random(865392)
    edges=Batch()
    for k,(x,y,h,key,a) in enumerate(records['trees']):
        blossom=key=='flower'
        mesh=flowering_tree(k%2) if blossom else grove_crown((k+5)%8)
        s=h/(6.97 if blossom else 7.616)
        o=trees.part(('洋紫荆 ' if blossom else '行道树 ')+str(k+1),mesh,pos=(x,y,.053),scale=s,a=a)
        o['trunk_radius']=round(.296*s,4)
        edges.pole(x,y,-.012,.054,.801,'groundcover',13)
        edges.pole(x,y,.051,.074,.552,'mulch',13)
        if k%5==3:trees.part('矮灌',shrub_mesh(k%3),pos=(x+.281,y-.15,.012),scale=.901+r.random()*.61,a=a+.77)
    trees.part('树池填土和草坪',edges)
    for k,(key,x,y,a) in enumerate(records['furniture']):
        if key=='light':fixtures.part('花瓣灯 '+str(k),luminaire,pos=(x,y,0),a=a)
        else:
            bench(fixtures,x,y,.021,a,2.912)
            q=Batch();q.rb(0,0,.021,3.334,1.004,.054,.101,'walk')
            for s in (-1,1):q.box(s*1.035,.219,.621,.079,.096,.663,'frame')
            for i in range(3):q.box(0,.239,.584+i*.153,2.881,.063,.131,'bench')
            fixtures.part('靠背与地坪',q,.012,(x,y,0),a)
