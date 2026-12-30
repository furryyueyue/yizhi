"""Physical lane lines, bleacher steps, goals and court frames for the art set."""
from studio import *
from sport import goal
from campus_layout import ARENA,BALL,VOLLEY,FUTSAL

def oval(r,length):
    return [(r*sin(t),-length-r*cos(t)) for t in along(-pi*.5,pi*.5,96)]+[(r*sin(t),length-r*cos(t)) for t in along(pi*.5,pi*1.5,96)]

def pitch(g):
    g=g.group('田径与足球 · 构图比例',(*ARENA,0))
    b=Batch();lines=Batch();turf=Batch();r=32.38;L=32.8
    b.prism(oval(r+10.85,L),.001,.089,'ash')
    b.prism(oval(r+9.913,L),.089,.115,'track')
    b.prism(oval(r+.134,L),.115,.129,'apron')
    for i in range(9):
        v=r+1.174*i
        for s in (-1,1):lines.box(s*v,0,.124,.088,L*2+.012,.015,'snow')
        for k in range(2):lines.arc(0,(-1 if k==0 else 1)*L,v-.044,v+.044,pi*(k-.5),pi*(k+.5),.123,.14,'snow',84)
    # Broken stagger marks and a start stripe.
    for i in range(8):
        x=r+(i+.5)*1.174
        for s in (-1,1):
            lines.box(x*s,-26+i*2.18,.142,1.046,.13,.014,'chalk')
            lines.box(x*s,15.662-.71*i,.142,.514,.113,.015,'ash')
    lines.box(-r-4.69,29.771,.144,9.39,.164,.021,'snow')
    for s in (-1,1):
        b.box(0,s*54.2,.137,18.644,5.884,.017,'clay')
        b.box(0,s*54.23,.145,17.92,5.367,.019,'walk')
    # Separate slightly different values rather than an image of a field.
    b.rb(0,0,.142,57.383,95.392,.021,.25,'moss')
    for j in range(16):turf.box(0,-47.68+(j+.5)*5.96,.164,57.337,5.961,.027,'pitch' if j%2 else 'pitch2')
    y=44.527;x=26.59
    lines.box(0,0,.194,x*2,.119,.012,'chalk')
    lines.arc(0,0,8.29,8.424,0,tau,.185,.206,'chalk',92)
    lines.pole(0,0,.187,.211,.206,'snow',24)
    for s in (-1,1):
        lines.box(0,y*s,.202,2*x+.11,.119,.018,'snow')
        lines.box(x*s,0,.201,.119,2*y,.014,'snow')
        for d,w in ((14.28,35.91),(5,16.628)):
            for u in (-1,1):
                lines.box(u*w*.5,(y-d/2)*s,.198,.117,d,.016,'snow')
            lines.box(0,(y-d)*s,.199,w+.11,.118,.015,'snow')
        lines.pole(0,s*(y-10.42),.186,.204,.211,'snow',24)
        lines.arc(0,s*(y-10.42),7.682,7.788,(-1.044 if s>0 else pi-1.044),(1.044 if s>0 else pi+1.044),.19,.205,'snow',32)
        for u in (-1,1):
            start=atan2(-u,s)
            lines.arc(x*u,y*s,.883,1.002,start-pi/4,start+pi/4,.194,.21,'snow',14)
        net=Batch();yy=s*(y+.01);deep=s*(y+1.87)
        for u in (-1,1):
            a=u*3.363
            net.pole(a,yy,.186,2.65,.073,'chalk',12)
            net.pole(a,deep,.17,1.976,.041,'frame',10)
            net.rod((a,yy,2.595),(a,deep,1.967),.046,'chalk',10)
            net.rod((a,deep,.246),(a,yy,.246),.055,'chalk',10)
        for xx in along(-3.34,3.34,26):
            net.rod((xx,yy,2.573),(xx,deep,1.938),.012,'ash',5)
            net.rod((xx,deep,1.938),(xx,deep,.201),.011,'chalk',5)
        for h in along(.216,1.944,9):net.rod((-3.355,deep,h),(3.355,deep,h),.013,'chalk',5)
        for t in along(0,1,7):net.rod((-3.363,yy*(1-t)+deep*t,2.594-t*.63),(3.363,yy*(1-t)+deep*t,2.594-t*.63),.069 if t==0 else .014,'snow',9)
        g.part('球门与球网',net)
    g.part('跑道与缓冲带',b);g.part('草坪分带',turf);g.part('跑道和草坪标线',lines)
    # Stand, repeated seat shells and folded canopy.
    b=Batch();c=Batch();seat=Batch()
    seat.rb(0,0,.14,.566,.443,.138,.08,'pool',3)
    seat.box(0,0,.055,.37,.289,.109,'stone')
    seat.box(-.214,0,.283,.088,.431,.296,'teal',orient=Euler((0,-.167,0)).to_matrix())
    proto=seat.mesh('看台 · 单椅')
    # Each row shares a mesh that is still editable seat by seat.
    row=Batch()
    for j in range(20):row.add(seat,(0,(j-9.5)*.565,0))
    m=row.mesh('看台 · 座席二十连')
    for i in range(8):
        xx=-45.33-.917*i
        b.box(xx,0,.199*(1+i),.938,55.715,.398*(i+1),'ash' if i%2 else 'chalk')
        for j in range(4):
            g.part('观众席 · 排 '+str(i+1),m,pos=(xx,(j-1.5)*13.271,(i+1)*.398))
        b.box(xx+.412,0,.398*(i+1),.107,55.723,.039,'stone')
    for y in along(-27.8,27.8,6):
        c.member((-52.071,y,.172),(-52.984,y,8.09),.371,.382,'chalk')
        c.member((-52.894,y,7.697),(-43.413,y,8.93),.292,.387,'ash')
        c.member((-52.804,y,5.416),(-49.163,y,8.065),.139,.164,'steel')
    c.box(-48.2,0,8.527,10.251,56.333,.246,'snow',orient=Euler((0,-.128,0)).to_matrix())
    for x in along(-53.22,-43.29,14):c.box(x,0,8.688+(x+48.2)*.129,.07,56.33,.115,'stone')
    for k in (-1,1):
        c.box(-48.29,k*28.209,8.483,10.32,.269,.513,'snow',orient=Euler((0,-.128,0)).to_matrix())
        for i in range(8):
            h=(i+1)*.398
            c.box(-45.34-.917*i,27.76*k,h+.53,.057,.061,1.221,'frame')
        c.member((-45.31,27.76*k,1.511),(-51.78,27.76*k,4.274),.077,.092,'frame')
    g.part('八级看台',b,.018,seg=1);g.part('看台折檐',c,.027,seg=1)
    light=Batch()
    light.pole(0,0,.016,1.008,.392,'stone',12)
    light.pole(0,0,.99,19,.219,'steel',12,.122)
    for i in (-1,1):light.box(0,0,19.427+i*.349,3.797,.146,.121,'frame')
    for x in along(-1.74,1.74,5,True):
        for j in range(2):
            h=19.1+j*.669
            light.box(x,.12,h,.628,.326,.594,'frame',orient=Euler((-.34,0,0)).to_matrix())
            light.box(x,-.083,h+.052,.582,.077,.54,'chalk',orient=Euler((-.34,0,0)).to_matrix())
    mm=light.mesh('赛场 · 灯架')
    for x in (-39,39):
        for y in (-54,54):g.part('场地灯杆',mm,pos=(x,y,0),a=atan2(-x,y))
def courts(g):
    g=g.group('并列篮球场 · 两组',folder=True)
    x0,y0=BALL[0]
    mat=Batch()
    for y0 in sorted(set(y for x,y in BALL)):
        mat.rb(x0+50.35,y0,.04,120.856,37.258,.08,.583,'paint')
    g.part('场间分带',mat)
    b=Batch();r=Batch()
    b.rb(0,0,.02,17.998,33.561,.059,.196,'acrylic',3)
    b.pole(0,0,.04,.077,1.902,'paint',44)
    r.box(0,0,.09,15.06,.085,.013,'snow')
    r.arc(0,0,1.872,1.951,0,tau,.082,.102,'snow',48)
    for s in (-1,1):
        r.box(s*7.524,0,.084,.097,28.741,.009,'snow');r.box(0,14.37*s,.082,15.138,.098,.009,'snow')
        b.box(0,11.476*s,.058,4.913,5.689,.025,'keypaint')
        b.pole(0,8.62*s,.066,.073,1.857,'keypaint',48)
        for u in (-1,1):
            r.box(2.431*u,11.461*s,.089,.085,5.767,.014,'snow')
            r.box(6.679*u,13.466*s,.087,.083,1.751,.013,'chalk')
        r.box(0,8.62*s,.089,4.939,.079,.011,'snow')
        r.arc(0,8.62*s,1.79,1.878,0,tau,.081,.095,'snow',48)
        for rad in (6.637,1.23):r.arc(0,12.628*s,rad,rad+.097,0 if s==1 else pi,pi if s==1 else tau,.082,.102,'snow',52)
    m=b.mesh('耐磨灰蓝丙烯酸');lines=r.mesh('篮球分区线');hoop=goal().mesh('全场篮筐 · 细网')
    for i,(x,y) in enumerate(BALL):
        q=g.group('球场 '+str(i+1),(x,y,.081))
        q.part('场面',m);q.part('分区',lines)
        for s in (-1,1):q.part('篮架',hoop,pos=(0,14.441*s,.066),a=0 if s>0 else pi)

def nets(g):
    g=g.group('排球与小球场',folder=True)
    b=Batch();r=Batch();net=Batch()
    b.rb(0,0,.044,12.903,24.008,.085,.588,'paint')
    b.rb(0,0,.091,11.99,23.516,.027,.384,'pool')
    b.box(0,0,.109,9.01,18.05,.014,'keypaint')
    for edge in [-9,-3,0,3,9]:r.box(0,edge,.129,9.057,.077,.014,'chalk')
    for side in (-1,1):
        r.box(4.5*side,0,.129,.077,18.08,.014,'chalk')
        net.pole(5.12*side,0,.112,2.656,.086,'chalk',10)
        net.pole(5.12*side,0,.118,1.167,.135,'stone',10)
    for i in range(10):
        net.box(0,0,1.482+i*.104,10.137,.017,.061 if i in (0,9) else .012,'snow' if i in (0,9) else 'frame')
    for x in along(-5.,5.,78):
        net.box(x,0,1.952,.011,.014,.912,'frame')
    mats=[z.mesh(name)for z,name in [(b,'排球场地'),(r,'排球边线'),(net,'排球立柱与网')]]
    for i,(x,y)in enumerate(VOLLEY):
        q=g.group('排球 '+str(i+1),(x,y,0),scale=(.924,1,1))
        for m in mats:q.part(m.name,m)
    q=g.group('五人制球场',(*FUTSAL,0))
    b=Batch();r=Batch()
    b.rb(0,0,.051,23.68,46.66,.101,.688,'clay')
    b.rb(0,0,.109,22.91,45.69,.032,.391,'moss')
    for i in range(10):b.box(0,(i-4.5)*4,.129,19.96,3.996,.01,'pitch2' if i%2 else 'pitch')
    r.box(0,0,.144,20,.111,.012,'snow')
    r.arc(0,0,2.93,3.04,0,tau,.14,.158,'chalk',42)
    for s in (-1,1):
        r.box(s*10,0,.144,.105,40,.012,'snow');r.box(0,s*20,.144,20,.091,.012,'snow')
        r.arc(0,s*20,5.39,5.5,0 if s==1 else pi,pi if s==1 else tau,.14,.158,'chalk',42)
        for d in (-1,1):
            r.box(d*1.758,s*20,1.123,.102,.103,2.04,'chalk')
            r.member((d*1.758,s*20,2.141),(d*1.758,s*21.179,.121),.067,.073,'ash')
        r.box(0,s*20,2.141,3.59,.11,.12,'chalk')
        for xx in along(-1.75,1.75,23):
            r.rod((xx,s*20,2.117),(xx,s*21.181,.124),.012,'chalk',6)
        for f in along(0,1,13):r.box(0,s*(20+f*1.179),2.113-1.974*f,3.5,.019,.02,'ash')
    q.part('小场地',b);q.part('白线与球门',r)
def assemble(root):
    g=root.group('09 / 体育 · 多组球场及看台',folder=True)
    pitch(g);courts(g);nets(g)
