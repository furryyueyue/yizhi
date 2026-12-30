"""Designed ground plane, trees, planted borders and forecourt. All shapes solid."""
from functools import lru_cache
from studio import *
from garden import bench,tree_mesh
import campus_layout as art
import campus_water

@lru_cache(None)
def grove_crown(choice):
    r=random.Random(808+choice)
    b=Batch();p=(.0,.0,.0);k=choice%4
    leaf_rng=random.Random(6500+choice)
    for x,y,z,ra,rb in [(0,.03,.678,.221,.161),(-.105,-.043,2.12,.177,.134),(.084,.042,3.871,.138,.102),(-.044,.028,5.175,.116,.057)]:
        q=(x,y,z);b.rod(p,q,ra,'bark',8,rb);p=q
    for i in range(13):
        phi=i*2.399963+choice
        row=i//4
        v=Vector((cos(phi),sin(phi),0));d=r.uniform(1.33,2.22)*(1-.215*row)
        center=Vector((0,0,3.836+row*.87+r.uniform(-.46,.43)))+v*d
        branch=Vector((0,0,r.uniform(1.8,2.44))) if row==0 else Vector((0,0,3.71))
        fork=(center+branch)*.5-Vector((0,0,.291))
        b.rod(branch,fork,.104,'bark',6,.071)
        b.rod(fork,center,.072,'bark',6,.041)
        rad=r.uniform(.963,1.414)
        col=r.choice(['fig','moss','tea','jade'] if k in (0,2) else ['leaf','tea','moss','leaf2'])
        b.blob(center,(rad,rad*.903,rad*.939),col,9,6,r,.139)
        for j in range(6):
            phi2=2.4*j+i
            v=Vector((cos(phi2),sin(phi2),r.uniform(-.86,1.14))).normalized()
            cp=center+v*rad*.864
            c2=r.choice([col,'moss','leaf',col,'leaf2'])
            fr=rad*r.uniform(.29,.613)
            b.blob(cp,(fr,fr*.902,fr*.926),c2,6,4,r,.172)
            # Standout twigs at the silhouette break the outline of each cloud.
            for twig in range(6):
                direction=Vector((sin(phi2+twig*2.4),cos(phi2+twig*2.4),leaf_rng.uniform(-.94,1.28)))
                tip=(.67*v+direction).normalized()
                root=cp+tip*fr*.861
                h=leaf_rng.uniform(.099,.223)
                side=Vector((-tip.y,tip.x,.172)).normalized()*h*.49
                base=root-tip*h*.34
                edge=root+tip*h*1.18
                middle=root+tip*h*.259
                b.shell([base,middle+side,edge,middle-side],[(0,1,2),(0,2,3)],leaf_rng.choice([col,c2,'leaf','tea','leaf2']))
            w=Vector((-.173*sin(phi2),.173*cos(phi2),.013))
            for side in (-1,1):
                c=cp+v*fr*.949+w*.78*side
                a=r.uniform(.15,.337)
                b.shell([c-v*a,c-w,c+Vector((.0,.0,.122)),c+v*a,c+w],[(0,1,2),(0,2,4),(2,1,3),(2,3,4)],'leaf' if j%2 else c2)
    return b.mesh('园林 · 云片冠 '+str(choice))

@lru_cache(None)
def shrub_mesh(i):
    rng=random.Random(i+233)
    b=Batch()
    for k in range(8):
        t=2.399*k
        b.blob((cos(t)*.467,sin(t)*.467,.464+rng.uniform(-.153,.099)),(.485,.417,.405),rng.choice(['fig','leaf','moss']),7,4,rng,.098)
    b.blob((0,0,.537),(.693,.638,.522),'moss',8,5,rng,.084)
    return b.mesh('园林 · 地被 '+str(i))

def plant(g):
    rnd=random.Random(769)
    beds=Batch();kerbs=Batch()
    n=0
    def tree(x,y,h,base=.116,detail=False):
        nonlocal n
        n+=1
        choice=rnd.randrange(8)
        mesh=tree_mesh(1+choice%3) if detail else grove_crown(choice)
        m=g.part('冠群 %03d'%n,mesh,pos=(x,y,base),scale=h/7.616,a=rnd.uniform(0,tau))
        m['trunk_radius']=round(.296*h/7.616,4)
    def shrub(x,y,d):
        g.part('球灌',shrub_mesh(rnd.randrange(3)),pos=(x,y,.196),scale=d,a=rnd.uniform(0,tau))
    def strip(x,y,w,d,num,h=7.5,angle=0,hedge=True,spread=1.0,detail=False):
        local=Batch();e=Batch()
        rr=min(w,d)*.313
        local.rb(0,0,.089,w,d,.143,rr,'moss',4)
        local.rb(0,0,.167,w-.526,d-.523,.048,max(.042,rr-.231),'groundcover',4)
        e.rb(0,0,.079,w+.445,d+.445,.109,rr+.219,'chalk',4)
        e.rb(0,0,.059,w+.822,d+.822,.087,rr+.436,'stone',4)
        beds.add(local,(x,y,0),angle);kerbs.add(e,(x,y,0),angle)
        def pt(u,v):
            a,b=xy((u,v),angle);return x+a,y+b
        for j in range(num):
            t=(j+.5)/num-.5;dw=rnd.uniform(-.27,.27)*spread
            u,v=(t*w,dw*d) if w>=d else (dw*w,t*d)
            if (j+num)%4 and num>2:u+=rnd.uniform(-.771,.771);v+=rnd.uniform(-.58,.58)
            tree(*pt(u,v),h*rnd.uniform(.766,1.267),.164,detail)
            if hedge:
                shrub(*pt(u+rnd.uniform(-1,1),v+rnd.uniform(-1,1)),rnd.uniform(.873,1.725))
        if hedge:
            for j in range(round(max(w,d)/4)):
                shrub(*pt(rnd.uniform(-.437,.437)*w,rnd.uniform(-.426,.426)*d),rnd.uniform(.736,1.462))
    # Low triangular lawns are an abstract counterpart of the splayed forecourt.
    def triangle(points):
        cx=sum(x for x,y in points)/3;cy=sum(y for x,y in points)/3
        def resize(s):return [(cx+(x-cx)*s,cy+(y-cy)*s)for x,y in points]
        kerbs.prism(points,.009,.097,'stone')
        kerbs.prism(resize(.973),.088,.138,'snow')
        beds.prism(resize(.918),.132,.218,'moss')
        beds.prism(resize(.79),.208,.243,'groundcover')
        for i,point in enumerate(resize(.58)):
            tree(*point,7.04 if i else 6.01,.232)
        a,b,c=resize(.836)
        for u,v in ((a,b),(b,c),(c,a)):
            for t in along(0,1,11,True):
                shrub(u[0]+t*(v[0]-u[0]),u[1]+t*(v[1]-u[1]),.792+rnd.random()*.617)
    triangle([(-22,-241),(8,-260),(-23,-269)])
    triangle([(47,-227),(64,-250),(70,-224)])
    # A loose frame, with breaks between bays rather than a copied road system.
    for spec in [
        (-82,308,92,7,12,7.8),(34,309,115,7,15,8.2),(127,305,55,8,8,8.46),
        (159,253,8,97,12,8.1),(159,119,8.8,142,18,8.91),(159,-71,7,199,24,9.12),
        (-63,-311,68.21,4.91,14,6.62),(13,-297,82,6.3,11,7.924,radians(14.9)),(92,-267,70,5.87,8,8.514,radians(25.41)),
        (-131,274,7,45,7,7.94),(-128,224,10,34,5,8.23),(-130,106,6.21,65,9,8.18),
        (-127,38,6.427,38.418,5,8.366),(-97.7,-210,5.41,43.21,10,8.37),
        (-92,-258,4.75,44.96,5,8.41),(-29.7,-271,3.12,48.13,8,8.21),
        (-49,91,4.4,55,8,7.58),(25.93,97,4.617,61.213,8,7.854),
        (29.7,204,5.14,48.3,6,7.521),(32,269,4.93,40.25,6,7.783),
        (34,163,5.13,32,5,7.129),(115,203,4.957,45,6,7.991),
        (118,253,6.376,36.67,5,8.446),
        (31,-81,4,81,10,8.452),(148,-92,7,118,15,8.622),
        (50,-3,6,40,5,7.93),(130,15,6.892,43.926,6,7.917),
        (108,-223,36,2.011,5,4.866),(-114,231,4.372,31.771,4,7.162),
        (-19,135,41.43,4.42,6,7.233),(-89,136,45.4,5.4,7,7.19),
        (-75,-217,26.72,3.82,6,7.22),(107,-257,34.17,7.341,6,7.923),
        (142,-236,6.431,19.921,3,7.592),
        (-61,-241,38,2.07,6,5.971),(-61,-263.22,38,2.26,7,6.122),(-61,-285.53,37.8,2.062,6,6.48),
        (-38,-147,23,3.866,3,7.388),(26,-104,3.639,35.3,6,6.836),
        (31,-20,4.3,34.55,5,8.37),(-45,-91,3.671,24.161,4,7.28),
        (21.52,-52,3.7,39.916,6,7.95),(-103,34.01,14.615,3.15,3,7.2)
    ]:strip(*spec)
    for cx,cy,a,kind,w,pitch,titles in art.COURTS:
        angle=radians(a)
        for j in range(len(titles)-1):
            dx,dy=xy((0,((len(titles)-2)*.5-j)*pitch),angle)
            strip(cx+dx,cy+dy,w*.481,4.651,5,6.74,angle,True,.62,False)
    for x in (-74,-4):
        for y in (169.5,201.5,233.5,265.5):
            strip(x,y,37.81,4.061,6,7.153,0,True,.65)
    # The angled forecourt uses its own reference frame.
    x0,y0,a=art.HEROES['A'];ang=radians(a)
    for side in [-1,1]:
        for u,v,w,d,count in ([(29.1,-20.5,12.96,6.47,3),(17.91,-43,8.61,6.24,4),(21.94,-30.5,3.83,15.731,3)] if side>0 else [(33.71,-25.1,14.62,7.13,3),(29.14,-43,10.114,6.674,4),(21.447,-32,3.94,19.145,3)]):
            dx,dy=xy((u*side,v),ang)
            strip(x0+dx,y0+dy,w,d,count,7.14,ang,True,.61)
    # Groves are scattered islands with irregular edges and low stone stage rims.
    def island(x,y,w,d,nt,ht):
        pts=[]
        v=rnd.random()*pi
        for k in range(46):
            t=tau*k/46;rad=1+.122*sin(3*t+v)+.072*cos(5*t+v*.74)
            pts.append((x+w*cos(t)*rad,y+d*sin(t)*rad))
        beds.prism(pts,.011,.156,'moss')
        beds.prism([(x+(u-x)*.94,y+(v0-y)*.94)for u,v0 in pts],.155,.20,'groundcover')
        for i in range(nt):
            a=tau*i/nt+v;rr=rnd.uniform(.298,.749)
            tree(x+rr*w*cos(a),y+rr*d*sin(a),ht*rnd.uniform(.723,1.227),.175)
        for i in range(nt*3+2):
            a=tau*i/(nt*3+2)+v;rr=rnd.uniform(.38,.94)
            shrub(x+rr*w*cos(a),y+rr*d*sin(a),rnd.uniform(.901,1.917))
    for spec in [
       (-131,8,6.16,8.67,4,8.77),(-116.7,14,5.37,7.27,6,8.87),(-98,1.3,11.71,2.96,5,7.976),
       (-75,-4,8.25,6.16,5,8.927),(-61,-48,4.407,9.14,4,8.13),(-54,-116,6,8,4,8.92),
       (-127,-179,8.14,7.09,5,9.323),(-64,-157,6.2,6.91,4,8.32),
       (-42,-173,6.633,8.31,4,8.311),(-11,-155,7.74,7.19,4,7.62),
       (20,-276,8.87,8.61,8,8.1),(51,-268,10.49,6.11,10,8.95),
       (134,143,11.27,11.13,15,7.99),(151,-232,5.762,8.75,6,8.397),
       (-1,-282,8.41,6.26,5,8.612),(140,275,9.733,10.46,5,8.18),
       (140,222,10.07,17.33,7,8.499),(138,170,8.632,17.881,8,7.962),(132,46,9.61,6.68,4,8.21),
       (29,38,10.12,12.017,5,7.371),(-13,57,12.561,5.217,5,8.129),
       (134.4,-24,7.93,4.11,4,7.5),(-117,284,8.3,12,6,8.826),
       (34,291,7.14,10.43,5,7.227),(41,248,8.131,11.761,6,7.876),
       (-30,47,7.41,5,4,7.38),(68,-263,6.851,5.407,4,6.167)
    ]:island(*spec)
    # Large and small planted islets with ground cover, away from the pavilion.
    for j in range(43):
        t=tau*j/43
        m=rnd.uniform(.544,.915)
        x,y=art.island(t,m)
        if hypot(x+88.3,y+107.1)<11.5:continue
        tree(x,y,rnd.uniform(5.32,9.894),.362)
        for k in range(3):
            x,y=art.island(t+.11*k,rnd.uniform(.691,.987))
            shrub(x,y,rnd.uniform(1.03,2.09))
    for i in range(5):
        tree(-107+1.43*sin(i*2.119),-47.1+4.322*i,6.401+2.019*rnd.random(),.485)
    # Glades around the separate teaching terraces.
    for j in range(40):
        t=.037+j*.0221;x,y,r=art.river(t)
        x+=r+3.311
        if 143<y<207 or y< -180 and x> -126 or abs(y+34)<11.21 or abs(y+7)<5.31:continue
        tree(x,y,6.912+rnd.random()*2.16,.032)
        shrub(x,y,1.32)
    g.part('浅植池与草岛',beds);g.part('层叠花池基座',kerbs)
    print('GROVE',n,'canopies',flush=True)

def piazzas(g):
    b=Batch();seams=Batch();r=Batch()
    def slab(x,y,w,d,a=0,m='pave',step=3.34):
        q=Batch();t=Batch();q.rb(0,0,.015,w,d,.026,.638,m,4)
        for u in along(-w*.5+.254,w*.5-.254,max(1,int(w/step))):t.box(u,0,.031,.031,d-.604,.009,'grout')
        for v in along(-d*.5+.254,d*.5-.254,max(1,int(d/step))):t.box(0,v,.031,w-.589,.027,.009,'grout')
        b.add(q,(x,y,0),a);seams.add(t,(x,y,0),a)
    gx,gy,ga=art.HEROES['A'];ga=radians(ga)
    def front(x,y,w,d):
        dx,dy=xy((x,y),ga)
        slab(gx+dx,gy+dy,w,d,ga,'plaza',3.265)
    front(-12,-34.861,66,43.883);front(-7,22.466,45.3,9.641)
    for code,w,d,dx,dy in [('B',31,11,0,-24),('C',42,15,0,-30.4),('D',42,11,0,-29.38)]:
        x,y,ang=art.HEROES[code];ux,uy=xy((dx,dy),radians(ang))
        slab(x+ux,y+uy,w,d,radians(ang))
    for x,y,w,d,a in [(-87,39,64,8,0),(-89,68,34,11,0),(-87,98,34,11,0),
          (83,228,52,11,0),(-6.4,-113,41.62,8.471,.014),(102,-252,56.28,7,0),
          (-61,-239.46,46.72,6.3,0),(-61,-261.45,45.13,6.3,0),(-33,-75,28,6,.18),(-10.8,-141,18.8,5.2,-.12)]:
        slab(x,y,w,d,a)
    q=g.group('行政楼前院 · 造型',(gx,gy,0),ga)
    for i in range(4):
        rr=6.95+i*.291
        r.arc(0,-30.1,rr,rr+.114,0,2*pi,.041,.051,'kerb',84)
    for i in range(24):
        a=tau*i/24
        r.box(8.704*sin(a),-30.1-8.704*cos(a),.049,.12,.561 if i%3 else 1.19,.015,'kerb',a)
    for sign in (-1,1):
        for i in (-1,1):
            r.box(sign*17.643+i*.244,-31.346,.049,.129,35.484,.014,'kerb')
        for y in (-24.35,-31.89,-38.48):
            bench(q,sign*19.6,y,.034,pi*.5,3.52)
    g.part('广场 · 模数分区',b);g.part('细铺装缝',seams);q.part('圆心与嵌条',r)
    t=Batch()
    for i in range(8):
        high=(8-i)*1.265/8
        t.box(0,13.939+.47*i,high*.5,7.002+i*.183,.496,high,'ash')
        t.box(0,14.138+.47*i,high-.034,7.05+i*.183,.12,.068,'snow')
    q.part('展台背阶 · 虚构',t,.011)
    # Small sculpture of a book releasing folded planes, designed for this edition.
    group=q.group('广场小品 · 翻开的书',(0,-63.71,0))
    book=Batch();pages=Batch()
    for i in range(4):
        book.rb(0,0,.079+i*.14,12.14-1.09*i,6.27-.69*i,.155,.624,'chalk' if i%2 else 'stone')
    for s in (-1,1):
        for j in range(6):
            tilt=.29+.075*j
            pages.box(1.885*s*cos(tilt),0,.74+1.885*sin(tilt)+j*.035,3.839,3.975,.149 if j==0 else .069,'frame' if j==0 else 'chalk',orient=Euler((0,-s*tilt,0)).to_matrix())
    for j in range(3):
        x,y,h=[(-2.78,-.73,3.381),(-.334,.694,4.886),(2.76,-.38,6.58)][j]
        pier=(x*.44,y*.25,1.113)
        mid=(x-.766,y,h-1.273)
        pages.rod(pier,mid,.063,'frame',10)
        pages.rod(mid,(x,y,h),.064,'frame',10)
        t=Batch()
        for s in (-1,1):
            nose=(1.312,0,.443);tail=(-.926,.179*s,.17)
            t.shell([nose,tail,(-1.038,1.217*s,.504),(-1.006,0,-.174)],[(0,1,2),(0,3,1)],'chalk'if s==1 else 'steel')
        pages.add(t,(x,y,h),-.69+j*.27)
    group.part('浅基座',book,.026)
    group.part('翻页与三架纸飞机',pages,.009,seg=1)
def plinths(g):
    """Shallow separate inlays under groups, below the independent concrete walks."""
    bases=Batch();outlines=Batch()
    def mat(x,y,w,d,a=0,tone='stone',rad=3.06):
        p=Batch();q=Batch()
        p.rb(0,0,.0025,w,d,.007,rad,'foundation',6)
        p.rb(0,0,.0062,w-.446,d-.446,.0046,rad-.223,tone,6)
        q.rb(0,0,.0087,w-1.07,d-1.07,.003,rad-.535,'chalk',6)
        q.rb(0,0,.0107,w-1.327,d-1.327,.0032,rad-.6635,tone,6)
        bases.add(p,(x,y,0),radians(a));outlines.add(q,(x,y,0),radians(a))
    for x in (-74,-4):
        for y in (169,233):mat(x,y,58.2,55.41,0,'foundation')
    for code,_,x,y,a,w,d,n,kind in art.SLABS:
        if code in ('R09','R10','R11'):mat(x,y,w+7.6,d+9,0,'foundation')
        if code=='L3':mat(x,y,w+11,d+9,a,'stone')
        if code=='U4':mat(x,y-1,w+9.45,d+11,a,'foundation')
        if code=='U2':mat(x,y-1,w+7.7,d+9.67,a,'foundation')
    mat(83,204.7,65.2,111.71,0,'stone',7.7)
    mat(-10.7,90,69.2,52.6,0,'foundation')
    for x,y,a,kind,w,step,titles in art.COURTS:
        mat(x,y,w+12.5,step*(len(titles)-1)+22.1,a,'foundation')
    mat(-61,-263.3,57.8,85.86,0,'foundation')
    mat(93.5,27.8,42.47,44.8,0,'foundation')
    g.part('组团衬板',bases)
    g.part('留白嵌线',outlines)

def assemble(root):
    g=root.group('08 / 湖畔景观 · 庭院与植栽',folder=True)
    plinths(g.group('展台 · 分组衬板',folder=True))
    piazzas(g.group('门前广场与散置庭院',folder=True))
    campus_water.assemble(g)
    plant(g.group('园林 · 模型树群',folder=True))
