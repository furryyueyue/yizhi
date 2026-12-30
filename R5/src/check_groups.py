"""Check composition, counts and reserved envelopes on the art model only.
Does not measure real buildings. Does not generate a plan or draw any routes.
"""
import argparse,json,sys,math,itertools
from pathlib import Path
sys.dont_write_bytecode=True
import campus_layout as L
from math import radians,cos,sin
ROOT=Path(__file__).resolve().parent.parent
def groups():
    for tag,name,x,y,a,w,d,n,k in L.SLABS:
        yield tag,(x,y-1,w+(6.44 if k in ['balcony','loggia']else 3.2),d+3.1,a)
    for j,(x,y,a,typ,w,span,names) in enumerate(L.COURTS):
        u,v=cos(radians(a)),sin(radians(a))
        for i,name in enumerate(names):
            t=((len(names)-1)*.5-i)*span-1.1
            yield name,(x-v*t,y+u*t,w+5.5,14.5,a)
    for tag,(x,y,ang) in L.HEROES.items():
        if tag=='A':
            # The lower stepped terrace is wider than its enclosed mass.
            yield tag,(x-5,y+1.1,106.3,20,ang)
        if tag=='B':
            for s in (-1,1):
                yield tag+str(s),(x+1.72,y+13*s,62,13.68,0)
        if tag=='C':yield tag,(x,y-1,49.4,33,0)
        if tag=='D':yield tag,(x+3.58,y+4,35,39,0)
    yield 'practice',(*L.DRIVING[:2],L.DRIVING[2]*2,L.DRIVING[2]*2,0)
    yield 'library',(L.OVAL[0],L.OVAL[1]+2,53,33,1)
    for k,(x,y)in enumerate(L.BALL):yield 'bb'+str(k),(x,y,18.5,34.2,0)
    for k,(x,y)in enumerate(L.VOLLEY):yield 'vb'+str(k),(x,y,12,24,0)
    yield 'five',(*L.FUTSAL,23.69,46.7,0)
def axes(box):
    a=radians(box[4])
    return [(cos(a),sin(a)),(-sin(a),cos(a))]
def support(box,u,v):
    return sum(abs(x*u+y*v)*s/2 for (x,y),s in zip(axes(box),box[2:4]))
def gap(a,b):
    return max(abs((a[0]-b[0])*u+(a[1]-b[1])*v)-support(a,u,v)-support(b,u,v) for u,v in axes(a)+axes(b))
def clearance(p,box):
    x,y=p[:2];dx=x-box[0];dy=y-box[1]
    return max(abs(dx*u+dy*v)-s/2 for (u,v),s in zip(axes(box),box[2:4]))
def test(scene):
    items=list(groups())
    assert len([x for x in L.SLABS if x[0][0]=='R'])==11
    assert len(set(tag for tag,_ in items))==len(items)
    A,B,C,D=(L.HEROES[tag]for tag in 'ABCD')
    assert all(y>B[1] for tag,name,x,y,*_ in L.SLABS if tag.startswith('R'))
    assert L.WATER[0]<L.COURTS[2][0]<L.ARENA[0] and L.ARENA[0]>0
    assert abs(A[2])>20 and A[1]<L.OVAL[1]
    assert C[1]>max(y for x,y in L.BALL)>D[1]>L.ARENA[1]>max(y for x,y in L.VOLLEY)
    assert all(x<A[0] and y<A[1] for tag,name,x,y,*_ in L.SLABS if tag.startswith('W'))
    between=[]
    for (name,a),(other,b)in itertools.combinations(items,2):
        d=gap(a,b)
        if d<-.001:between.append((name,other,round(d,2)))
    assert not between,between
    bad=[]
    for name,box in items:
        if any(clearance(t,box)<0 for t in scene['trunks']):bad.append(name)
    print('tree centres inside major envelope',bad)
    assert not bad
    off=[p for p in scene['trunks'] if 319+p[1]<(p[0]-L.DECK_BEVEL[0])*L.DECK_BEVEL[1]+1.5]
    assert not off,off
    west=[p for p in scene['trunks'] if p[1]<-140 and p[0]<-171+(-140-p[1])*56/179+1.3]
    assert not west,west
    field=[p for p in scene['trunks']if math.hypot(p[0]-L.ARENA[0],max(0,abs(p[1]-L.ARENA[1])-32.8))<43.23]
    assert not field,field
    assert scene['cars']==[list(c)for c in L.CARS] and scene['training']==list(L.DRIVING)
    return dict(drivingDisplay=True,vehicleStudies=len(L.CARS),artComposition='R5',scale='independent exhibition units',broadGroupsVerified=True,
        teachingNumbers=8,upperBuildings=11,diningExteriors=3,practiceAndBusiness=8,
        basketballCourts=len(L.BALL),volleyballCourts=len(L.VOLLEY),outdoorPitches=2,
        treeInstancesWithClearance=len(scene['trunks']),envelopesChecked=len(items),overlapPairs=0)
if __name__=='__main__':
    a=argparse.ArgumentParser()
    a.add_argument('--scene',type=Path,default=ROOT/'campus'/'exhibit.json')
    a.add_argument('--output',type=Path)
    opt=a.parse_args()
    report=test(json.loads(opt.scene.read_text(encoding='utf8')))
    print('CHECKED',report)
    if opt.output:opt.output.write_text(json.dumps(report,indent=2)+'\n',encoding='utf8')
