"""B. Model-maker's open court. No connected rooms or survey coordinates."""
from studio import *
from garden import tree,tree_bed,bush,yucca,pave,bench
H=3.67; B=8.68; LENGTH=B*3; HALF=LENGTH*.5; WIDTH=9.56; DEEP=7.44; GAL=2.44
FLOORS=5
TOP=H*FLOORS

def classroom_bay():
    # One facade sample, with recessed doors flush against a solid backing mass.
    b=Batch();fr=Batch();door=Batch();trim=Batch()
    b.box(B*.5,.675,H/2,B,.58,H-.018,'chalk')
    # Wall returns between a paired set of windows and two doors.
    breaks=[(.423,1.492,0,2.925),(1.926,4.145,.933,2.885),(4.519,6.742,.933,2.885),(7.183,8.257,0,2.925)]
    x=0
    for j,(l,r,lo,hi) in enumerate(breaks):
        mid=(l+r)/2;span=r-l
        b.span(x,l,0,.40,0,H,'chalk')
        if lo>0:b.span(l,r,0,.40,.002,lo,'chalk')
        b.span(l,r,0,.40,hi,H,'chalk')
        x=r
        if j in (1,2):
            window(fr,mid,.186,(hi+lo)*.5,span+.008,hi-lo+.004,3,2,'glass','ink',.063,.752,.115,'ash')
            # Individual horizontal ventilator blades and low vertical pickets.
            for t in along(l+.108,r-.108,10):
                trim.box(t,.081,lo+.25,.021,.037,.497,'frame')
            trim.box(mid,.078,lo+.502,span,.053,.045,'frame')
            trim.box(mid,.078,lo+.055,span,.053,.045,'frame')
            for dz in (2.556,2.688):trim.box(mid,.108,dz,span-.13,.029,.016,'frame')
        else:
            door.box(mid,.187,1.21,span,.129,2.42,'stone')
            door.box(mid,.107,1.194,span-.161,.052,2.209,'ash')
            for edge in (l+.035,r-.035):door.box(edge,.093,1.48,.069,.171,2.926,'frame')
            for z in (.063,2.408,2.891):door.box(mid,.086,z,span-.055,.117,.069,'frame')
            window(fr,mid,.125,2.661,span-.113,.447,5,2,'mist','frame',.038,.5,.055,'ash',False)
            dx=.35 if j==0 else -.35
            door.box(mid+dx,.047,1.067,.057,.046,.192,'steel')
            door.box(mid+dx-(.052 if j==0 else -.052),-.008,1.107,.135,.074,.031,'ink')
            door.box(mid,.07,1.738,.344,.023,.126,'chalk')
            side=r+.159 if j==0 else l-.153
            trim.box(side,-.025,1.483,.203,.055,.103,'shadow')
            trim.box(side,-.056,1.483,.143,.012,.026,'stone')
    b.span(x,B,0,.40,0,H,'chalk')
    trim.box(B/2,-.033,3.004,B-.022,.076,.054,'ash')
    for l,r in ((0,.421),(1.494,7.18),(8.26,B)):trim.box((l+r)/2,-.021,.094,r-l,.05,.187,'stone')
    # Exterior edge beam, deck and indoor-facing soffit bands.
    b.span(0,B,-GAL,.52,-.259,.001,'chalk')
    b.box(B/2,-GAL+.067,-.282,B-.008,.195,.468,'snow')
    trim.box(B/2,-GAL+.132,.031,B-.017,.295,.082,'ash')
    b.box(B/2,-1.119,-.012,B-.03,2.225,.075,'ash')
    for q in (1.7,6.32):
        trim.box(q,-1.139,H-.316,1.18,.169,.096,'stone')
        trim.box(q,-1.139,H-.372,1.072,.126,.032,'chalk')
    out=[]
    for i,(name,batch,width) in enumerate((('开口墙与悬挑板',b,.011),('窗框和气窗',fr,.005),('门扇样板',door,.004),('勒脚与细格',trim,0))):
        out.append((name,batch.mesh('廊楼 · '+name),width))
    return out

def balustrade(solid):
    bar=Batch();panel=Batch()
    if solid:
        x1,x2=B*.5-1.742,B*.5+1.742
        rails(bar,(0,-GAL+.073),(x1,-GAL+.073),.076,1.061,.143,'steel')
        rails(bar,(x2,-GAL+.073),(B,-GAL+.073),.076,1.061,.143,'steel')
        panel.box(B/2,-GAL-.187,.248,x2-x1,.151,1.58,'chalk')
        panel.box(B/2,-GAL-.267,.272,x2-x1-.093,.033,1.486,'ash')
        panel.box(B/2,-GAL-.314,.231,x2-x1-.212,.044,1.343,'chalk')
        panel.box(B/2,-GAL-.221,1.116,x2-x1+.05,.251,.137,'steel')
        panel.box(B/2,-GAL-.207,-.508,x2-x1+.049,.297,.098,'snow')
        for x in (x1,x2):panel.box(x,-GAL+.019,.269,.127,.512,1.666,'snow')
    else:
        rails(bar,(0,-GAL+.073),(B,-GAL+.073),.076,1.061,.145,'steel')
    return bar.mesh('白廊 · 栏杆 '+str(solid)),panel.mesh('白廊 · 凸出栏板') if solid else None

def outward(g):
    ex=g.group('外墙 · 横带与端部竖肋',(LENGTH,DEEP,0),pi)
    wall=Batch();fr=Batch();strips=Batch()
    wall.span(0,LENGTH,.28,.663,0,TOP,'ash')
    for i in range(FLOORS):
        z=i*H
        wall.box(LENGTH/2,.141,z+.486,LENGTH,.382,.972,'chalk')
        wall.box(LENGTH/2,.144,z+H-.263,LENGTH,.381,.52,'chalk')
        for j in range(3):
            x=j*B
            for k in range(2):
                mid=x+(k+.5)*B*.5
                window(fr,mid,.136,z+2.055,B*.5-.546,2.189,4,2,'glass','frame',.065,.73,.101,'ash',False)
                wall.box(x+k*B*.5+.088,.058,z+2.1,.739,.38,2.362,'chalk' if k%2==0 else 'clay')
                strips.box(mid,-.058,z+.943,B*.5-.26,.394,.114,'snow')
        wall.box(LENGTH-.146,.077,z+2.087,.287,.431,2.295,'chalk')
    for j in range(4):strips.box(.165+.23*j,-.163,TOP*.5,.107,.58,TOP,'snow')
    for x in (.113,LENGTH-.11):strips.box(x,-.121,TOP*.5,.339,.459,TOP,'snow')
    ex.part('外壁横带',wall,.015);ex.part('分格外窗',fr,.005,seg=1);ex.part('外墙线脚',strips,.009)

def corridor(parent,right,proto,railA,railB):
    label='右' if right else '左'
    p=(WIDTH,HALF,0) if right else (-WIDTH,-HALF,0)
    g=parent.group(label+'翼 · 三开间样板',p,-pi/2 if right else pi/2,folder=True)
    mass=Batch()
    mass.span(.143,LENGTH-.143,.94,DEEP-.605,.02,TOP-.142,'ash')
    mass.box(LENGTH*.5,DEEP*.5,TOP-.08,LENGTH+.193,DEEP+.143,.272,'chalk')
    mass.span(-.152,LENGTH+.152,-GAL-.075,DEEP+.154,TOP,TOP+.204,'snow')
    mass.box(LENGTH*.5,-GAL+.028,TOP-.133,LENGTH+.21,.246,.61,'snow')
    mass.box(LENGTH*.5,DEEP*.5-GAL*.5,TOP+.22,LENGTH-.282,DEEP+GAL-.429,.063,'stone')
    for y in (-GAL+.058,DEEP+.046):
        mass.box(LENGTH*.5,y,TOP+.478,LENGTH+.182,.194,.545,'chalk')
        mass.box(LENGTH*.5,y,TOP+.799,LENGTH+.251,.252,.116,'ash')
    for x in (.014,LENGTH-.014):
        mass.box(x,DEEP*.5-GAL*.5,TOP+.478,.223,DEEP+GAL,.56,'chalk')
        mass.box(x,DEEP*.5-GAL*.5,TOP+.797,.265,DEEP+GAL+.046,.122,'ash')
    for x in along(.10,LENGTH-.10,5)[1:-1]:mass.box(x,DEEP*.5-GAL*.5,TOP+.257,.045,DEEP+GAL-.33,.06,'ash')
    g.part('楼芯 · 檐线与封闭屋面',mass,.016)
    outward(g)
    for i in range(FLOORS):
        row=g.group(f'{label}翼 / L{i+1:02d}',(0,0,H*i))
        for j in range(3):
            bay=row.group('开间 '+str(j+1),(B*j,0,0))
            for name,m,bvl in proto:bay.part(name,m,bvl,seg=1)
            if i:
                rail,solid=railB if (j+i+int(right))%2==0 else railA
                bay.part('细栏',rail)
                if solid:bay.part('挑出栏板',solid,.013)
        fr=Batch()
        for j in range(4):
            x=B*j
            fr.box(x,-.054,H*.5,.281,.411,H,'snow')
            fr.box(x,-GAL*.5,H-.43,.236,GAL,.343,'chalk')
        row.part('檐下梁与柱垛',fr,.014)
    for is_far in (False,True):
        off=(LENGTH,0,0) if is_far else (0,DEEP,0)
        caps=g.group('端墙',off,pi*.5 if is_far else -pi*.5)
        wall=Batch();frames=Batch()
        wall.box(DEEP*.5,.04,TOP*.5,DEEP,.312,TOP,'chalk')
        for i in range(FLOORS):
            window(frames,DEEP/2,-.138,H*i+1.93,1.836,2.05,2,2,'mist','frame',.066)
        caps.part('外墙封端',wall,.019);caps.part('端窗',frames,.008)
    return g

def tower(parent,side):
    g=parent.group(('左' if side<0 else '右')+'端 · 镂空顶框与玻璃塔',(side*WIDTH,-HALF-.251,0),folder=True)
    b=Batch();s=Batch();grid=Batch();transoms=Batch()
    # Opaque back and deep glazing spandrels give the tower a narrow dark centre.
    x=-.725*side;w=3.344
    b.box(x,.332,9.533,w,.292,19.066,'clay')
    for sign in (-1,1):
        b.box(x+sign*(w/2-.126),.732,9.616,.257,3.916,19.23,'clay')
    b.box(x,.735,19.013,w+.13,3.982,.472,'clay')
    b.box(x,.737,21.988,w+.189,4.062,.312,'clay')
    for i in (-1,1):
        for j in (-1,1):
            b.box(x+i*(w/2-.155),.73+j*1.781,20.60,.32,.416,2.769,'clay')
    # One side and the top frame are open, as in the visual reference.
    b.box(x+side*(w/2-.111),.719,20.613,.216,3.73,2.56,'clay')
    b.box(x,-1.125,19.425,w,.225,.421,'clay')
    s.box(x,.74,22.163,w-.183,3.635,.077,'stone')
    for i in range(5):
        z=i*H
        window(grid,x,-1.087,z+H*.5,w-.469,H+.017,4,3,'glass','frame',.059,.64,.123,'ash',False)
        transoms.box(x,-1.156,z+.142,w-.378,.079,.284,'dust')
        # Awnings set at alternating angles, a recognizable part of the glazed tower.
        if i:
            y=-1.405;panel=Batch()
            panel.box(0,0,0,1.364,.054,.735,'mist')
            for dx in (-.666,.666):panel.box(dx,-.035,0,.055,.071,.766,'frame')
            for dz in (-.36,.36):panel.box(0,-.039,dz,1.388,.072,.062,'frame')
            ob=g.part('小挑窗',panel,.005,(x,y,z+1.964),seg=1);ob.rotation_euler.x=radians(-26.5)
    g.part('塔体与中空天框',b,.026);g.part('玻璃塔压顶',s,.009)
    g.part('竖向幕墙与窗格',grid,.005,seg=1);g.part('窗间带',transoms,.008)
    # Broad end-cheek with a narrow inset, a high slot and a sample plaque.
    cheek=g.group('端立面 · 侧框')
    x2=4.823*side
    c=Batch();r=Batch()
    c.box(x2,-.055,TOP*.5,4.398,.444,TOP,'clay')
    c.box(x2+side*2.356,-.186,TOP*.5,.395,.721,TOP+.112,'chalk')
    c.box(x2-side*3.136,.007,TOP*.5,1.819,.17,TOP-.13,'shadow')
    c.box(x2-.667*side,-.15,TOP-.054,6.407,.61,.352,'snow')
    for i in range(FLOORS):
        z=i*H
        window(r,x2-side*3.126,-.16,z+1.901,1.845,H-.063,3,3,'mist','frame',.059,.66,.09,'ash',False)
        c.box(x2,-.287,z+H-.112,4.38,.04,.037,'dust')
    c.box(x2,-.291,TOP-1.286,2.257,.068,.263,'ink')
    c.box(x2,-.311,TOP-3.054,1.20,.113,1.864,'shadow')
    cheek.label('白廊',(x2,-.397,TOP-3.032),.535,.075,'snow',font='ming',vertical=True)
    cheek.part('宽端墙与横槽',c,.013);cheek.part('窄玻璃带',r,.005,seg=1)

def gallery(parent):
    g=parent.group('尽端 · 三跨圆柱廊',(0,HALF,0),folder=True)
    b=Batch();a=Batch();rail=Batch()
    for x in along(-WIDTH+.247,WIDTH-.247,3):
        b.pole(x,.193,0,TOP+.072,.244,'chalk',28)
        b.pole(x,2.353,0,TOP+.072,.209,'chalk',24)
        for i in range(FLOORS):
            a.pole(x,.193,H*i+.01,H*i+.19,.269,'ash',24)
            a.pole(x,.193,H*(i+1)-.549,H*(i+1)-.298,.279,'ash',24)
    for i in range(FLOORS+1):
        z=i*H
        b.box(0,1.264,z-.146,2*WIDTH+.191,2.815,.332,'chalk')
        for y in (-.12,2.645):
            b.box(0,y,z-.223,WIDTH*2+.251,.288,.586,'snow')
            a.box(0,y-.092,z+.066,WIDTH*2+.355,.158,.086,'ash')
        a.box(0,1.264,z+.041,WIDTH*2-.155,2.548,.065,'ash')
        if i>0:
            for y in (-.094,2.516):
                rails(rail,(-WIDTH,y),(WIDTH,y),z+.077,.995 if i<FLOORS else .79,.145,'frame' if i<FLOORS else 'steel')
    g.part('梁板与圆柱',b,.015);g.part('压线与套脚',a,.009)
    g.part('透空栏杆',rail)
    # White end screens are abstracted, with no circulation or internal stairs.
    for side in (-1,1):
        tower=Batch();x=side*(WIDTH+1.5)
        tower.box(x,1.675,TOP*.5,3.07,3.14,TOP,'clay')
        tower.box(x,1.69,TOP+.817,3.07,3.10,1.636,'clay')
        for dx in (-1.376,1.376):tower.box(x+dx,1.696,TOP+2.591,.318,3.114,2.137,'clay')
        tower.box(x,1.721,TOP+3.699,3.168,3.233,.347,'clay')
        g.part('远端镂空顶框',tower,.023)
    return g

def make():
    root=Group('B','白廊 / The open court')
    plinth(root,43.5,41.3,.88,0,1.1,'B   /   白廊      THE OPEN COURT')
    b=Batch();pad=Batch()
    b.rb(0,1.66,.12,35.05,31.42,.24,.285,'ash')
    b.rb(0,1.66,.243,34.968,31.337,.049,.285,'chalk')
    g=root.group('B1 五层白廊与庭院',(0,0,.286))
    proto=classroom_bay();railA=balustrade(False);railB=balustrade(True)
    for right in (False,True):
        corridor(g,right,proto,railA,railB)
        tower(g,1 if right else -1)
    gallery(g)
    # Model landscape is purposely disconnected from any other exterior.
    garden=root.group('05 纸树与浅基座',folder=True)
    pave(pad,-6.79,6.79,-13.951,13.37,.305,1.441,1.29,'ash',.019,.04)
    garden.part('叠台',b,.021);garden.part('分板地面',pad)
    p=Batch();a=Batch()
    for side in (-1,1):
        x=3.98*side
        p.rb(x,.133,.401,4.491,23.34,.21,.81,'chalk')
        p.rb(x,.133,.492,4.182,23.018,.158,.704,'groundcover')
        for i,y in enumerate((-8.092,-1.743,5.221,9.226)):
            xt=x+side*(.469 if i%2==0 else -.235)
            tree(garden,(xt,y,.54),[5.42,8.291,6.65,4.47][i]*(1+.071*side),1+(i+side)%3,side*1.71+i)
        for i in range(20):
            xx=x+side*(.85*cos(i*.92))
            if i%3:
                bush(garden,(xx,-10.23+i*1.049,.572),.794+.264*sin(i),i%3,i*.753)
            else:yucca(a,xx,-10.184+i, .576,.603+.092*cos(i),i)
        for y in (-5.383,3.217):
            bench(garden,1.66*side,y,.311,pi*.5,2.26)
        for j,y in enumerate((-11.384,.931,12.061)):
            x2=side*19.252
            z=tree_bed(garden,x2,y,1.795,2.408,.027,.262,4,7+j)
            tree(garden,(x2,y,z),6.911+j*.422,(j+1)%3+1,side*1.83)
    garden.part('浅植池',p,.018);garden.part('庭中树影',a)
    return root
