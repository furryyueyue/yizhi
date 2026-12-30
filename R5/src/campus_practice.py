"""An imaginary circular practice pad and original vehicle miniatures.
No actual driving course, plates, traffic pattern or access points.
"""
from studio import *
from campus_layout import DRIVING,CARS
def sculpt_car():
    """Build a pocket hatchback with intersecting solid body shells. Nose towards +X."""
    skin=Batch();glass=Batch();trim=Batch();wheel=Batch()
    # Rings run counterclockwise when seen in plan, from lower belt towards the roof.
    def shell(batch,rows,mat):
        rings=[]
        for z,l,r,w,d in rows:
            rings.append([(x,y,z)for x,y in roundrect(.5*(l+r),0,r-l,2*w,d,5)])
        n=len(rings[0]);v=sum(rings,[]);k=len(v)-n
        faces=[list(reversed(range(n))),list(range(k,k+n))]
        for i in range(len(rings)-1):
            for j in range(n):
                a=i*n+j;b=i*n+(j+1)%n
                faces.append((a,b,b+n,a+n))
        batch.shell(v,faces,mat)
    shell(skin,[(.178,-2.005,2.083,.795,.246),(.275,-2.134,2.163,.847,.227),
                (.662,-2.143,2.176,.879,.279),(.822,-2.111,2.023,.869,.281),
                (.909,-2.031,1.187,.839,.287)],'chalk')
    shell(glass,[(.828,-2.015,1.32,.854,.324),(.943,-1.962,1.209,.853,.266),
                 (1.407,-1.607,.473,.704,.219),(1.471,-1.461,.338,.67,.231)],'glass')
    shell(skin,[(1.429,-1.79,.435,.723,.242),(1.494,-1.718,.365,.707,.254),
                (1.532,-1.436,.271,.608,.236)],'snow')
    skin.rb(-1.819,0,1.43,.245,1.253,.062,.102,'chalk')
    trim.rb(.008,0,.188,4.244,1.702,.121,.226,'ink')
    for sign in [-1,1]:
        y=sign*.863
        for u,v,m,d in ((1.022,.289,'snow',.074),(-1.756,-1.504,'snow',.132),(-.541,-.541,'black',.094)):
            trim.member((u,y,.909),(v,sign*.715,1.453),d,.061,m)
        trim.member((-1.766,y,.886),(1.05,y,.886),.042,.056,'snow')
        trim.member((-.538,y,.9),(-.538,sign*.888,.277),.018,.012,'frame')
        for x in (-1.407,-.307):trim.rb(x,y*1.028,.791,.243,.036,.044,.013,'steel')
        trim.rod((.863,sign*.808,1.009),(.787,sign*.995,1.052),.034,'ink',8)
        trim.rb(.731,sign*1.016,1.073,.134,.214,.112,.048,'snow')
        trim.rb(.652,sign*1.02,1.078,.022,.176,.084,.01,'mist')
        for x in (-1.32,1.362):
            # Dark wheel lining, tyre, shoulder, ring, brake and five spokes.
            def tube(y0,y1,r,mat,n=28):
                wheel.rod((x,sign*y0,.342),(x,sign*y1,.342),r,mat,n)
            tube(.824,.892,.386,'black')
            tube(.861,.942,.321,'ink')
            wheel.hoop((x,sign*.923,.342),.277,.067,'black',32,8,'XZ')
            tube(.942,.952,.223,'frame')
            tube(.951,.961,.154,'mist')
            wheel.hoop((x,sign*.962,.342),.204,.016,'snow',28,6,'XZ')
            for j in range(5):
                a=j*tau/5+.31
                wheel.member((x,sign*.964,.342),(x+.205*cos(a),sign*.968,.342+.205*sin(a)),.032,.038,'ash')
            tube(.961,.983,.063,'steel',14)
        trim.rb(2.091,sign*.571,.64,.173,.437,.122,.066,'frame')
        trim.rb(2.136,sign*.578,.659,.122,.354,.067,.052,'light')
        trim.rb(-2.097,sign*.605,.705,.122,.402,.124,.055,'ink')
        trim.box(-2.159,sign*.591,.717,.023,.331,.037,'steel')
    trim.rb(2.159,0,.409,.1,.974,.208,.049,'ink')
    for z in (.34,.406,.471):trim.box(2.211,0,z,.014,.879,.017,'frame')
    trim.box(2.227,0,.486,.038,.364,.122,'stone')
    trim.box(-2.153,0,.475,.038,.454,.141,'stone')
    return [(label,b.mesh(label)) for label,b in [('覆面与车顶',skin),('一体窗带',glass),('灯组与门边',trim),('轮圈与胎壁',wheel)]]

def assemble(root):
    group=root.group('10 / 汽车练习场与实训展车',folder=True)
    x,y,r=DRIVING
    court=group.group('练习场 · 圆形展台',(x,y,0))
    disc=Batch();lines=Batch()
    disc.pole(0,0,.012,.075,r+.414,'stone',112)
    disc.pole(0,0,.074,.094,r,'band',112)
    lines.arc(0,0,r-.28,r-.156,0,tau,.094,.103,'snow',114)
    lines.arc(0,0,r-2.131,r-2.064,0,tau,.094,.102,'ash',108)
    for j in range(24):
        a=j*tau/24
        lines.arc(0,0,r-1.246,r-1.151,a,a+.112,.096,.102,'chalk',4)
    for s in [-1,1]:
        lines.box(-2,3.921*s,.098,7.6,.093,.009,'snow')
        lines.box(4.772*s,0,.097,.083,6.363,.006,'snow')
        for j in range(3):
            for i in range(2):
                lines.box(j*1.21-4.96,s*(5.37+i*.564),.101,.476,.389,.011,'stone' if (j+i)%2 else 'snow')
    court.part('圆形训练台',disc)
    court.part('嵌线和方格',lines)
    cone=Batch()
    cone.rb(0,0,.026,.43,.43,.052,.047,'ink',3)
    for h0,h1,m in [(0,.156,'frame'),(.156,.227,'snow'),(.227,.374,'frame'),(.374,.446,'snow'),(.446,.614,'frame')]:
        cone.pole(0,0,.052+h0,.052+h1,.15-.191*h0,m,14,.15-.191*h1)
    m=cone.mesh('练习用锥桶')
    for j in range(10):
        t=j*tau/10+.143
        court.part('分组锥桶',m,pos=(8.456*cos(t),8.456*sin(t),.098),a=t)
    for i in (-1,0,1):court.part('边线锥桶',m,pos=(2.95,i*3.64,.098))
    parts=sculpt_car()
    for j,(x,y,a)in enumerate(CARS):
        car=group.group('练习车' if j==0 else '实训展车',(x,y,.095 if j==0 else 0),radians(a))
        for name,mesh in parts:car.part(name,mesh)
