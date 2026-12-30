"""Tree and garden studies with hand-built branches and foliage."""
from studio import *
from functools import lru_cache

@lru_cache(None)
def tree_mesh(seed):
    r=random.Random(seed+2391);b=Batch()
    # Trees are made as model-makers' foliage clusters, on individually tapered limbs.
    def foliage(p,radius,col):
        # Thin paper leaves over smaller softly indented clumps. Trees can be
        # inspected at eye level without large, faceted proxy spheres.
        c=Vector(p)
        b.blob(c,(radius*.704,radius*.635,radius*.661),col,12,8,r,.086,True)
        for i in range(16):
            a=i*2.39996+seed;z=-.846+1.797*(i+.35)/16
            rr=sqrt(1-z*z);q=Vector((rr*cos(a),rr*sin(a),z))
            cc=c+q*radius*r.uniform(.64,.84)
            f=r.uniform(.275,.461)*radius
            c2=r.choice([col,'leaf','leaf','leaf2'])
            b.rod(c,cc,max(.014,.041*radius),'bark',6,.016)
            b.blob(cc,(f*1.12,f*.99,f*.805),c2,8,5,r,.126,True)
            for j in range(13):
                an=a+j*2.4;rising=r.uniform(-.55,.87)
                v=Vector((cos(an),sin(an),rising)).normalized()
                direction=(q*.756+v*.83).normalized()
                center=cc+direction*r.uniform(.84,1.187)*f
                pl=Vector((-sin(an),cos(an),r.uniform(-.28,.28))).normalized()
                col2=r.choice([col,c2,'leaf2','leaf','moss'])
                for a2 in (-1,1):
                    length=f*r.uniform(.3,.64)
                    u=(direction*.725+pl*a2*.682+Vector((0,0,r.uniform(-.25,.41)))).normalized()*length
                    v=Vector((-u.y,u.x,u.z*.28))*.46
                    # Folded diamond leaves, with both upper and lower silhouettes.
                    ridge=Vector((0,0,length*.193))
                    b.shell([tuple(center+t) for t in (-u*.71,-v,ridge,u,v)],[(0,1,2),(0,2,4),(2,1,3),(2,3,4)],col2)
    stem=[Vector((0,0,0)),Vector((.06,-.02,.55)),Vector((-.083,.05,1.68)),Vector((.05,.035,2.90)),Vector((0,-.06,4.16)),Vector((.13,.06,5.15))]
    for i,(p,q) in enumerate(zip(stem,stem[1:])):
        b.rod(p,q+Vector((0,0,.05)),[.215,.166,.145,.105,.073][i],'bark',9,[.168,.146,.112,.078,.037][i])
    for i in range(5):
        a=tau*i/5
        b.rod((.025,0,.34),(.43*cos(a),.43*sin(a),.032),.11,'bark',7,.03)
    for j in range(9):
        a=j*2.4+r.random()*.25+seed
        v=Vector((cos(a),sin(a),0))
        origin=stem[2+j//4]
        d=r.uniform(1.28,2.02)*(1-.043*j)
        target=v*d+Vector((0,0,3.5+.28*j+r.uniform(-.31,.34)))
        knuckle=origin.lerp(target,.48)+Vector((0,0,-.12))
        b.rod(origin,knuckle,.087,'bark',8,.055)
        b.rod(knuckle,target,.057,'bark',8,.021)
        q=knuckle.lerp(target,.73)+Vector((-.49*sin(a),.49*cos(a),.37))
        b.rod(knuckle,q,.042,'bark',7,.013)
        color=r.choice(['leaf','moss','leaf2','leaf'])
        foliage(target,r.uniform(.87,1.35),color)
    foliage((0,0,5.82),1.4,'leaf2')
    return b.mesh('树冠 · folded foliage / '+str(seed))

def tree(g,pt,h,seed=1,turn=0):
    ob=g.part('乔木 / tree '+str(seed),tree_mesh(seed),pos=pt,a=turn,scale=h/7.18)
    ob['design']='Model tree. Height is a compositional choice.'
    return ob
@lru_cache(None)
def bush_mesh(seed):
    r=random.Random(254+seed);b=Batch()
    for k in range(9):
        a=2.4*k;p=r.uniform(.29,.62);s=r.uniform(.33,.61)
        b.blob((p*cos(a),p*sin(a),.28+s*.18),(s,s*.95,s*.82),r.choice(['leaf','moss','leaf2']),10,6,r,.102,True)
    b.blob((0,0,.49),(.62,.62,.56),'leaf',10,6,r,.089,True)
    return b.mesh('灌木 / clipping '+str(seed))

def bush(g,p,r,seed=0,turn=0):
    return g.part('灌木 / clipping',bush_mesh(seed),pos=p,scale=r,a=turn)
def yucca(b,x,y,z,r=1,seed=0):
    rng=random.Random(291+seed)
    for i in range(21):
        a=i*2.4; u=Vector((cos(a),sin(a),0)); v=Vector((-sin(a),cos(a),0))
        l=r*rng.uniform(.76,1.23); w=r*.125
        base=Vector((x,y,z))+u*r*.067
        reach=l*(.21+i/29)
        q=base+u*reach+Vector((0,0,l*(1.09-i/23)))
        mid=base.lerp(q,.54)+Vector((0,0,reach*.3))
        ridge=mid+Vector((0,0,w*.32))
        b.shell([tuple(p) for p in [base,mid-v*w,ridge,mid+v*w,q]],[(0,1,2),(0,2,3),(2,1,4),(2,4,3)],rng.choice(['leaf','moss','leaf2']))
def tree_bed(g,x,y,rx,ry,z=.025,h=.235,count=5,seed=0):
    b=Batch();r=random.Random(8310+seed)
    b.prism(ring_profile((x,y),(rx,ry),56),z-.075,z+h,'ash')
    b.prism(ring_profile((x,y),(rx-.115,ry-.115),56),z+h,z+h+.023,'mulch')
    for i in range(count):
        a=2.4*i+.47
        rad=r.uniform(.48,.76);s=min(rx,ry)*r.uniform(.19,.38)
        p=(x+(rx-.38)*rad*cos(a),y+(ry-.38)*rad*sin(a),z+h)
        if i%3: bush(g,p,s,seed=i%3,turn=a)
        else:yucca(b,*p,r=s,seed=i)
    g.part('椭圆植槽 / planter',b,.012,seg=1)
    return z+h+.012
def pave(b,x1,x2,y1,y2,z,dx=1.6,dy=1.0,mat='ash',j=.017,h=.06):
    """Actual joints in a level tray. Underlay catches the shadow lines."""
    nx=round((x2-x1)/dx);ny=round((y2-y1)/dy)
    b.span(x1,x2,y1,y2,z-h-.025,z-.025,'mulch')
    for x in along(x1,x2,nx,True):
        for y in along(y1,y2,ny,True):
            b.box(x,y,z-h*.5,(x2-x1)/nx-j,(y2-y1)/ny-j,h,mat)
def bench(g,x,y,z,angle=0,length=2.8):
    b=Batch()
    for dx in (-length*.34,length*.34):
        b.box(dx,0,.185,.23,.49,.37,'stone')
        b.box(dx,0,.362,.30,.51,.056,'shadow')
    for j in range(5):b.rb(0,(j-2)*.114,.425,length,.105,.08,.018,'bench',2)
    g.part('长凳 / park bench',b,.008,(x,y,z),angle)
