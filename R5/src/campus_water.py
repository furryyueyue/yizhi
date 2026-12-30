"""A new oval elevation, a stylised pond and ribbed timber pavilion.
Based on visible architectural motifs only, without reproducing a site's geography.
"""
from studio import *
from garden import bench
import campus_layout as design

def oval(root):
    x,y,angle=design.OVAL
    g=root.group('8 号德修楼 · 弧面图书楼',(x,y,0),radians(angle),folder=True)
    b=Batch();glass=Batch();trim=Batch();fins=Batch()
    rx=19.942;ry=11.416
    def pt(t,offset=0,z=0):
        n=Vector((ry*sin(t),-rx*cos(t),0)).normalized()
        v=Vector((rx*sin(t),-ry*cos(t),z))+n*offset
        return tuple(v)
    def skin(batch,r,z1,z2,mat='chalk'):
        batch.prism([pt(tau*i/132,r)[:2] for i in range(132)],z1,z2,mat)
    def band(batch,r,w,lo,hi,mat='ash',start=0,stop=tau,n=144):
        k=len(batch.v)
        for t in along(start,stop,n):
            batch.v.extend([pt(t,r-w,lo),pt(t,r,lo),pt(t,r,hi),pt(t,r-w,hi)])
        for i in range(n):
            for j in range(4):
                a=k+i*4+j;c=k+i*4+(j+1)%4
                batch.face((a,a+4,c+4,c),mat,j%2==1)
        batch.face((k,k+1,k+2,k+3),mat)
        k+=4*n;batch.face((k+3,k+2,k+1,k),mat)
    skin(b,2.26,.039,.432,'dust');skin(b,2.061,.43,.528,'ash')
    skin(b,1.182,.505,.648,'chalk')
    skin(b,-1.283,.624,11.683,'shadow')
    skin(b,-.97,.65,11.657,'glass')
    for lo,hi,r in [(.61,1.109,-.087),(4.014,4.443,.003),(7.562,7.934,.146),(11.273,11.678,.22)]:
        skin(b,r,lo,hi,'chalk')
        band(b,r+.065,.097,hi-.072,hi+.014,'snow')
        band(b,r-.059,.14,lo-.083,lo+.043,'ash')
    for lo,hi in [(1.092,4.013),(4.446,7.564),(7.929,11.283)]:
        for i in range(68):
            t=i*tau/68
            p,q=pt(t,-.917,lo),pt(t,-.917,hi)
            glass.member(p,q,.081,.109,'frame')
        for j in (1,2):band(glass,-.839,.133,lo+(hi-lo)*j/3-.024,lo+(hi-lo)*j/3+.051,'frame')
    # Offset banks of blades leave a long glazed slit, like a folded ribbon.
    for i in range(152):
        t=i*tau/152
        angle=atan2(ry*sin(t),rx*cos(t))
        def fin(z1,z2,w=.146,d=1.06):
            fins.box(*pt(t,-.206,(z1+z2)*.5),w,d,z2-z1,'snow' if i%4 else 'chalk',angle+.149)
            fins.box(*pt(t,.294,(z1+z2)*.5),w+.031,.095,z2-z1,'ash',angle+.149)
        if not 11<=i<24:fin(.89,4.027,.151,.777)
        if 15<=i<=70 or 94<=i<=123:fin(4.351,7.922,.131,.794)
        if 41<i<60:fin(7.942,10.39)
        else:fin(7.864,12.21)
    band(trim,.319,.348,12.151,12.316,'chalk',tau*60/152,tau*(1+41/152),129)
    skin(trim,-.158,11.661,11.794,'stone')
    for r in (1.09,1.318):band(trim,-r,.104,11.798,11.857,'dust')
    band(trim,-.451,.216,11.774,12.219,'ash')
    band(trim,-.407,.389,12.21,12.289,'snow')
    # Shallow oculus drums and a light rooftop frame.
    for x,y,r in [(-6.1,3.48,3.595),(5.114,2.796,3.006)]:
        trim.pole(x,y,11.79,13.152,r,'ash',58)
        trim.pole(x,y,12.951,13.226,r+.152,'snow',58)
        trim.pole(x,y,13.224,13.276,r-.182,'stone',58)
        for t in along(0,tau,25,True):
            trim.box(x+r*sin(t),y-r*cos(t),12.392,.359,.084,.898,'frame',t)
        trim.hoop((x,y,13.247),r-.082,.065,'chalk',54,7)
    for dx in along(-9.843,9.843,17):
        trim.box(dx,-4.114,12.281,.133,3.678,.133,'ash')
        if abs(dx)>8:
            for dy in (-5.67,-2.62):trim.pole(dx,dy,11.811,12.32,.06,'frame',8)
    for dy in (-5.67,-2.62):trim.box(0,dy,12.186,19.953,.124,.133,'frame')
    g.part('椭圆楼板与封闭内核',b)
    g.part('水平窗墙与竖框',glass)
    g.part('错层竖向遮阳板',fins,.012,seg=1)
    g.part('屋面圆鼓与檐口',trim)
    # A short viewing platform is purely compositional.
    t=Batch()
    for i in range(4):t.box(0,ry+4.392-i*.807,(i+1)*.078,8.956+i*.413,1.177,(i+1)*.156,'chalk')
    for j in range(9):t.box(0,ry+.274*j,.617,10.313,.263,.112,'ash')
    g.part('阶形观景台',t,.016)
def shoreline(g):
    q=g.group('曲岸水景与漫阶',folder=True)
    b=Batch()
    for s,low,high,m in [(1.094,.006,.054,'moss'),(1.063,.05,.151,'stone'),(1.04,.142,.222,'chalk'),(1.018,.217,.228,'dust'),(1.,.218,.231,'water')]:
        b.prism(design.banks(s),low,high,m)
    # Hairline cresting and tiny ring ripples, all on the surface as solids.
    waves=Batch();rnd=random.Random(492)
    for i in range(108):
        x,y=design.pool(rnd.random()*tau,rnd.uniform(.24,.975))
        length=rnd.uniform(.3,2.9)
        waves.box(x,y,.238,length,.024,.008,'crest' if i%3 else 'water',rnd.uniform(-.15,.098))
    for x,y in [(-110,-48),(-97,-19),(-82,-37),(-112,-52),(-117,-32)]:
        for k in range(3):
            edge=Batch();r=.42+k*.41
            edge.arc(0,0,r,r+.044,0,tau-.231,.236,.24,'crest',32)
            waves.add(edge,(x,y,0),rnd.uniform(0,.43),(1.39,.8,1))
    q.part('水面与叠石边',b);q.part('细波',waves)
    a=Batch();t=Batch()
    x0,y0=design.FAN
    for j in range(7):
        rr=5.262+j*1.113;h=.247+.289*j
        a.arc(x0,y0,rr,rr+1.159,-1.301,1.018,.031,h,'chalk' if j%2 else 'ash',46)
        t.arc(x0,y0,rr-.035,rr+.163,-1.3,1.018,h-.083,h+.007,'snow',44)
    for k in range(21):
        a0=-1.295+2.305*k/20
        for i in range(6):
            r=5.47+i*1.107
            t.box(x0+(r+.444)*sin(a0),y0-(r+.444)*cos(a0),.258+i*.289,.025,.887,.011,'stone',a0)
    a.arc(x0,y0,.034,5.378,-1.377,1.217,.032,.241,'ash',42)
    a.arc(x0,y0,5.183,5.286,-1.389,1.26,.218,.29,'snow',54)
    q.part('临水露天阶台',a);q.part('圆弧坐席缘',t)
    steps=Batch();slats=Batch()
    # Landward retaining curves, periodic riser cuts and the ends of the fan.
    for j in range(4):
        radius=12.907+j*.955;top=1.965-j*.453
        steps.arc(x0,y0,radius,radius+.966,-1.299,1.019,.039,top,'stone' if j%2==0 else 'ash',51)
        slats.arc(x0,y0,radius+.824,radius+.974,-1.297,1.017,top-.043,top+.026,'chalk',55)
    for k in range(18):
        a0=-1.266+2.187*k/17;rr=13.175
        slats.pole(x0+rr*sin(a0),y0-rr*cos(a0),1.928,2.833,.043,'frame',8)
    for z in (2.247,2.815):
        slats.arc(x0,y0,13.123,13.226,-1.266,.921,z,z+.05,'frame',74)
    q.part('层层收回的外缘',steps);q.part('外缘压石',slats)
    # Two different levels keep the downstream spillway legible.
    lake=Batch()
    for s,low,high,m in [(1.045,.005,.052,'moss'),(1.031,.048,.108,'stone'),(1.012,.102,.133,'snow'),(1.,.131,.143,'water')]:
        lake.prism(design.outer(s),low,high,m)
    for s,low,high,m in [(1.086,.121,.257,'stone'),(1.04,.249,.327,'ash'),(1.018,.322,.353,'dust'),(1.,.347,.376,'groundcover')]:
        lake.prism(design.islet(s),low,high,m)
    channel=Batch()
    for s,high,m in [(1.144,.056,'stone'),(1.097,.096,'chalk'),(1,.113,'water')]:
        channel.prism(design.ribbon(s),.01,high,m)
    for i in range(178):
        x,y,w=design.river(rnd.random())
        channel.box(x+w*rnd.uniform(-.73,.73),y,.12,.029,rnd.uniform(.55,2.89),.009,'crest',rnd.uniform(-.051,.109))
    for i in range(155):
        t=rnd.random()*tau
        x,y=design.lower(t,rnd.uniform(.86,.949))
        lake.box(x,y,.149,rnd.uniform(.43,1.671),.034,.01,'crest',rnd.uniform(-.051,.131))
    # Rock garden in the small upper lake with two low terraces.
    for j in range(3):
        lake.prism([(-107+(6.1-j*.37)*cos(t)+2*sin(t*2),-38+(12.8-.7*j)*sin(t))
                     for t in along(0,tau,66)[:-1]],.207,.275+.123*j,['stone','chalk','moss'][j])
    q.part('带状水面和双重岛岸',lake)
    q.part('西侧水色与浅波',channel)
    # A simple island step with long stone bands.
    terrace=Batch()
    for j in range(3):
        terrace.rb(-89.5,-110.74,.392+.13*j,14.67-j*1.1,22.611-j*1.11,.173,3.62,'ash' if j==0 else 'stone')
    q.part('凉亭下的岛台',terrace)
    # A shallow elliptical forecourt and a library name plaque.
    lib=g.group('图书楼前台',(*design.OVAL[:2],0),radians(design.OVAL[2]))
    front=Batch()
    for j in range(4):
        front.rb(0,-13.7-.319*j,.248-.061*j,10.126+.58*j,1.421+.197*j,.495-.122*j,.201,'snow' if j%2 else 'ash')
    for x in (-4.,4.):front.box(x,-11.133,7.928,.256,2.313,1.124,'steel')
    front.box(0,-12.287,8.029,10.312,.203,1.708,'shadow')
    lib.part('图书楼前阶与牌座',front,.021)
    lib.label('德修楼   图书楼',(0,-12.419,8.11),1.104,.062,'snow',font='campus',tracking=1.227)
def pavilion(root,where,scale=1,title='折檐亭'):
    g=root.group(title,where,radians(18),scale)
    b=Batch();t=Batch();r=Batch()
    def poly(radius):return [(radius*cos(t),radius*sin(t))for t in along(0,tau,6)[:-1]]
    for j in range(3):
        b.prism(poly(6.23-.43*j),.01,.191*(j+1),'ash' if j!=1 else 'chalk')
    for i,(x,y) in enumerate(poly(4.738)):
        u,v=poly(4.738)[(i+1)%6]
        b.pole(x,y,.536,.957,.391,'stone',14)
        b.pole(x,y,.941,4.768,.223,'copper',16)
        for z in (.951,4.233,4.511):b.pole(x,y,z-.086,z+.102,.299,'chalk',12)
        b.member((x,y,4.338),(u,v,4.338),.267,.391,'copper')
        if i%3:
            r.member((x,y,.975),(u,v,.975),.441,.174,'stone')
            r.member((x,y,1.434),(u,v,1.434),.149,.116,'copper')
            for j in range(1,8):
                f=j/8;r.pole(x+(u-x)*f,y+(v-y)*f,1,1.442,.053,'ash',7)
    for j,(start,end,z0,z1) in enumerate([(6.94,2.18,4.586,6.49),(3.873,.136,6.381,8.867)]):
        for k in range(6):
            p=Vector(poly(start)[k]);q=Vector(poly(start)[(k+1)%6])
            def point(h,d):
                v=(p*(1-d)+q*d)*(1-(1-end/start)*h)
                return (*v,z0+(z1-z0)*h**1.61+.516*abs(2*d-1)**3*(1-h)**2)
            for m in range(12):
                for i in range(6):
                    x0=m/12;x1=x0+1/12;h0=i/6;h1=h0+1/6
                    vs=[point(h0,x0),point(h0,x1),point(h1,x1),point(h1,x0)]
                    t.shell(vs,[(0,1,2),(0,2,3)],'glaze')
                    r.member(vs[0],vs[3],.057,.068,'glaze')
                    if i==0:r.member(vs[0],vs[1],.121,.214,'copper')
        if j==0:b.pole(0,0,5.76,6.918,2.3,'stone',6)
    b.pole(0,0,8.784,9.521,.14,'frame',12,.055);b.blob((0,0,9.52),(.17,.17,.213),'ash',14,8)
    g.part('柱枋与石基',b,.014,seg=1);g.part('双层弯折屋面',t);g.part('瓦楞和围坐',r)
def assemble(g):
    shoreline(g);oval(g)
    for j,(x,y,s) in enumerate(design.PAVILIONS):
        pavilion(g,(x,y,.74 if j==0 else .04),s,'园亭 · 双层飞檐'if j==0 else'小亭与水面')
