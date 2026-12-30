"""A. The bridge building. Repeated fins, recessed horizontal strip and folded end."""
from studio import *
from garden import tree,tree_bed,bush,yucca,pave,bench

LEVEL=3.82
SILL=4*LEVEL
BRIDGE=18.42
ROOF=29.38
W=31.32
D=10.15

def side_return(g,name,x,y,width,angle,top,levels=4,slots=2):
    ret=g.group(name,(x,y,0),angle)
    b=Batch();s=Batch();wins=[]
    for i in range(levels):
        for k in range(slots):
            cx=width*(k+1)/(slots+1);z=i*LEVEL+1.91
            wins.append((cx,z,1.48,2.32))
            window(b,cx,.192,z,1.505,2.35,2,2,'glass','frame',.062)
    wall_with_windows(ret,'侧壁开口',wins,(0,width),top,0,0,.33,'chalk',.014)
    for i in range(1,levels):s.box(width/2,-.007,i*LEVEL,width,.022,.039,'stone')
    ret.part('侧窗',b,.006,seg=1);ret.part('侧层缝',s)
    return ret

def wing(g,label,span,pattern,position=(0,0,0),angle=0,turn=False,exterior=True):
    l,r=span;wid=r-l;cx=(l+r)*.5
    q=g.group(label,position,angle,folder=True)
    core=Batch();b=Batch();frames=Batch();facing=Batch();joints=Batch()
    # Offset the back of each main block from the bridge, so its shadow line reads.
    core.span(l+.375,r-.375,.626,D-.053,.08,SILL-.03,'ash')
    # Lower three storeys have full-height, deep-set ribs with inset apron panels.
    rects=[]
    for index,(x,w) in enumerate(pattern):
        wide=w>2
        rects.append((x,LEVEL*1.5+.09,w,3*LEVEL-.64))
        rects.append((x,3*LEVEL+1.856,w,2.35))
        for i in range(4):
            z=LEVEL*i
            if i==3:
                window(frames,x,.27,z+1.856,w+.01,2.36,3 if wide else 2,2,'glass','frame',.064,.7,.112,'ash')
                continue
            if wide and i==1:
                b.box(x,.37,z+.03,w+.05,.36,.19,'frame')
            shade='glass' if (i+index)%4 else 'mist'
            z1=z+.43 if i==0 else z+.50
            z2=z+LEVEL-.36 if i<2 else z+LEVEL-.207
            window(frames,x,.48,(z1+z2)*.5,w+.01,z2-z1,3 if wide else 2,3 if wide else 2,shade,'frame',.063,.70,.115,'stone',False)
            if i:
                b.box(x,.507,z+.068,w+.032,.29,.874,'ash' if not wide else 'frame')
                facing.box(x,.317,z+.5,w+.005,.39,.075,'stone')
        b.box(x,.535,SILL*.5,w+.081,.035,SILL-.05,'shadow')
    wall_with_windows(q,'立面 · 连通三层深窗槽',rects,(l,r),SILL,0,0,.56,'chalk',.016)
    for i in range(1,5):
        z=i*LEVEL
        edges=[l]+[e for x,w in pattern for e in (x-w*.5,x+w*.5)]+[r] if i<3 else [l,r]
        for left,right in zip(edges[::2],edges[1::2]):
            joints.box((left+right)/2,-.010,z-.064,right-left,.025,.031,'stone')
    b.box(cx,-.01,.15,wid,.1,.30,'ash')
    for edge in [l+.09,r-.09]:
        b.box(edge,.485,SILL/2,.173,.837,SILL-.056,'chalk')
    # The rear surface is an invented closed shell with external fenestration.
    back=q.group('概括背立面',(r,D,0),pi)
    rear=Batch()
    for i in range(4):
        for x,w in pattern:
            window(rear,r-x,-.032,i*LEVEL+1.98,w,2.13,2,2,'mist','frame',.058)
    back.part('背面窗组',rear)
    # Continuous recessed ribbon under the bridge, punctuated by smaller supports.
    n=3 if wid>18 else 2
    b.box(cx,D*.5,SILL+.081,wid,D,.162,'snow')
    b.box(cx,D*.5,BRIDGE-.17,wid,D,.34,'ash')
    b.span(l+.10,r-.10,1.02,D-.54,SILL,BRIDGE-.07,'shadow')
    for k,x in enumerate(along(l+.20,r-.20,n)):
        b.box(x,.72,(SILL+BRIDGE)*.5,.39,1.06,BRIDGE-SILL,'chalk')
        if k<n:
            width=(wid-.40)/n
            window(frames,x+width*.5,.761,(SILL+BRIDGE)*.5-.083,width-.333,BRIDGE-SILL-.39,5,2,'ink','frame',.07,.45,.12,'ash',False)
    facing.box(cx,.168,SILL+.117,wid,.45,.128,'snow')
    for end in ([l,r] if not turn else [r]):
        angle2=pi/2 if end==r else -pi/2
        off=.552 if end==r else D
        # +X rotated -90 points backwards in local Y, with its normal facing -X.
        side_return(q,'柱间侧窗',end,off,D-.551,angle2,SILL,4,3)
        strip=q.group('转角横窗',(end,0 if end==r else D,SILL),angle2)
        p=Batch();window(p,D*.5,.201,1.48,D-.34,2.77,6,2,'ink','frame',.071,sill=False)
        strip.part('退进横窗',p)
    q.part('翼楼 · 封闭体与带窗立柱',core,.026)
    q.part('窗间墙与楼肩',b,.015)
    q.part('立梃 · 框 · 深窗',frames,.006,seg=1)
    q.part('窗槛线脚',facing,.009)
    q.part('层间刻缝',joints)
    # Condensers are simplified generic facade accents, not a service drawing.
    unit=condenser().mesh(label+' / 白色风箱')
    for j,(x,w) in enumerate(pattern):
        for i in range(1,4):
            if ((j*7+i*5+(1 if l<0 else 0))%9) in (0,1):
                q.part('窗下风箱',unit,pos=(x,-.38,i*LEVEL-.31))
    return q

def bridge(root):
    g=root.group('03 跨桥 · 白色深竖格',folder=True)
    left=-W;right=W
    b=Batch();frame=Batch();trim=Batch();shadow=Batch()
    # Three strips are recessed by over a fin depth. The open strip at the top
    # has clear sky behind it when seen at eye level.
    b.box(0,4.84,BRIDGE,W*2+.36,11.80,.50,'snow')
    b.box(0,4.83,BRIDGE-.282,W*2+.13,11.60,.096,'ash')
    b.box(0,5.11,ROOF-.12,W*2+.35,11.36,.32,'chalk')
    b.box(0,-.765,ROOF+.221,W*2+.38,.72,1.125,'snow')
    b.box(0,10.693,ROOF+.228,W*2+.38,.284,1.127,'clay')
    trim.box(0,-.76,ROOF+.818,W*2+.55,.858,.126,'ash')
    trim.box(0,10.7,ROOF+.844,W*2+.52,.438,.118,'ash')
    b.span(left+.03,right-.03,.984,D-.295,BRIDGE+.17,ROOF-.15,'ash')
    for side in (-1,1):
        x=side*(W-.033)
        b.box(x,5.14,(BRIDGE+ROOF+.70)*.5,.336,11.36,ROOF+.70-BRIDGE,'chalk')
        trim.box(x,5.14,ROOF+.811,.469,11.54,.16,'ash')
        for y in along(.25,10.1,7):b.box(x+side*.155,y,(BRIDGE+ROOF)*.5,.33,.32,ROOF-BRIDGE-.20,'snow')
    for i in range(3):
        zz=BRIDGE+.265+3.52*i
        b.box(0,.653,zz+.513,2*W-.11,.77,1.03,'chalk')
        b.box(0,9.935,zz+.506,2*W-.11,.638,1.012,'ash')
        trim.box(0,.296,zz+1.01,W*2-.135,.262,.111,'ash')
        for k,x in enumerate(along(-W+.13,W-.13,14,True)):
            pane=(W*2-.26)/14; shade='glass' if i!=2 else 'mist'
            window(frame,x,.561,zz+2.23,pane-.038,2.36,3,2,shade,'frame',.064,.715,.125,'ash',False)
            window(shadow,x,-10.29,zz+2.23,pane-.039,2.36,3,2,'mist','frame',.060,.715,.122,'ash',False)
    # Fine roof reveal line and occasional open support bars.
    b.box(0,-.975,BRIDGE+.187,W*2+.38,.205,.205,'snow')
    for x in along(-W+.11,W-.11,14):
        b.box(x,.671,(BRIDGE+ROOF)/2,.144,.83,ROOF-BRIDGE-.46,'ash')
    g.part('檐带与跨桥实体',b,.018)
    g.part('屋顶收边 · 水平压顶',trim,.012)
    g.part('连续水平窗带',frame,.006,seg=1)
    back=g.group('后向窗组',(0,0,0),pi);back.part('背窗',shadow)
    # Fins are linked Blender meshes, so editing one edits the entire rhythm.
    fin=Batch()
    fin.box(0,-.314,(BRIDGE+ROOF)*.5+.004,.328,1.285,ROOF-BRIDGE-.47,'snow')
    fin.box(0,-.307,BRIDGE+.34,.36,1.318,.19,'ash')
    for j in (1,2):fin.box(0,-.318,BRIDGE+.266+j*3.52,.338,1.296,.048,'ash')
    finmesh=fin.mesh('竖格 · 共享母件')
    gf=g.group('竖格序列 · 43')
    for i,x in enumerate(along(left+.108,right-.108,42)):
        gf.part('竖格 %02d'%(i+1),finmesh,.016,(x,0,0),seg=2)
    vent=condenser().mesh('跨桥 · 风箱样件')
    for i in (2,5,6,10,11,15,17,20,21,26,27,29,31,35,36,38,40):
        x=left+.108+(i+.5)*(W*2-.216)/42
        g.part('桥体窗下风箱',vent,pos=(x,-.767,BRIDGE+.27),scale=1.02)
    # Roof surface is a simple closed cap, without inferred service layouts.
    roof=Batch()
    roof.box(0,5.12,ROOF+.038,2*W-.353,10.702,.067,'stone')
    for x in along(-W+.6,W-.6,8)[1:-1]:roof.box(x,5.016,ROOF+.082,.066,10.697,.038,'ash')
    for edge in (-1,1):roof.box(0,5.12+edge*4.97,ROOF+.12,2*W-.642,.19,.15,'ash')
    g.part('内收屋面',roof,.009)
    signs=g.group('市一职校 · 屋顶独立字架',folder=True)
    for cx,char in zip((-14.61,-4.87,4.87,14.61),'市一职校'):
        tower=Batch()
        for dx in (-1.085,1.085):
            tower.box(cx+dx,-.107,ROOF+2.48,.062,.113,4.33,'frame')
            tower.box(cx+dx,.854,ROOF+.197,.283,2.45,.191,'ash')
            tower.member((cx+dx,1.795,ROOF+.22),(cx+dx,-.085,ROOF+3.76),.062,.073,'frame')
        for dz in (1.238,2.75,4.06):
            tower.box(cx,-.182,ROOF+dz,2.77,.071,.065,'frame')
        signs.part('斜撑 / '+char,tower,.006,seg=1)
        signs.label(char,(cx,-.358,ROOF+2.904),3.41,.29,'title')
    return g

def turn_cap(parent):
    g=parent.group('折翼上部 · 玻璃转角')
    b=Batch();w=Batch()
    b.box(7.2,5.11,ROOF-.114,14.595,11.25,.302,'chalk')
    b.box(7.2,4.859,BRIDGE,14.602,11.736,.49,'snow')
    b.box(7.25,4.89,ROOF+.076,14.03,10.68,.106,'stone')
    b.box(7.21,-.355,ROOF+.225,14.535,.31,1.12,'snow')
    b.box(7.21,10.39,ROOF+.22,14.551,.31,1.10,'clay')
    b.box(14.28,5.05,ROOF+.21,.297,10.57,1.13,'clay')
    b.box(7.22,5.09,(BRIDGE+ROOF)/2,14.166,8.86,ROOF-BRIDGE-.26,'shadow')
    window(w,2.041,-.077,(BRIDGE+ROOF)/2,4.13,ROOF-BRIDGE-.377,5,8,'glass','frame',.092,.6,.152,'ash',False)
    wins=[]
    for i in range(3):
        for j in range(4):
            x=5.293+j*2.033;z=BRIDGE+2.04+i*3.38
            wins.append((x,z,.945,2.11))
            window(w,x,-.155,z,.95,2.132,1,2,'glass','frame',.066,.72,.098,'ash',False)
    wall_with_windows(g,'四列窄窗墙',wins,(4.035,14.4),ROOF-BRIDGE-.071,-.404,BRIDGE+.072,.625,'chalk',.012)
    for z in (BRIDGE+3.7,BRIDGE+7.11):b.box(9.242,-.412,z,10.308,.021,.035,'ash')
    g.part('折翼外壳与压顶',b,.013)
    g.part('窄窗与转角幕墙',w,.005,seg=1)
    side=g.group('端面横带',(14.4,0,0),pi/2)
    u=Batch()
    u.box(5,.089,(ROOF+BRIDGE)/2,10.51,.385,ROOF-BRIDGE,'ash')
    for i in range(3):
        window(u,4.993,-.14,BRIDGE+2.178+3.33*i,8.38,2.232,7,2,'glass','frame',.083)
    for p in (.105,9.923):u.box(p,-.311,(BRIDGE+ROOF)/2,.644,.755,ROOF-BRIDGE,'snow')
    side.part('翼端厚框',u,.015)

def wall_annex(parent):
    g=parent.group('05 题字侧翼 · 外观摘录',(-55.24,2.72,0),folder=True)
    b=Batch();fr=Batch();lines=Batch();rail=Batch()
    b.span(0,16.365,.59,9.457,0,19.12,'ash')
    b.span(0,1.073,0,.62,0,19.235,'chalk')
    b.span(9.25,16.4,0,.635,0,19.23,'chalk')
    b.box(8.18,.14,18.684,16.416,.648,1.117,'chalk')
    b.box(8.18,4.83,19.212,16.50,9.672,.32,'snow')
    b.box(8.18,4.85,19.406,16.15,9.12,.081,'stone')
    b.box(8.18,4.83,19.704,16.571,.242,.328,'clay')
    for z in (3.82,7.64,11.46,15.28):
        lines.box(12.823,-.016,z,7.136,.029,.044,'stone')
    window(fr,5.173,.191,9.18,8.285,17.93,6,10,'glass','frame',.105,.5,.145,'ash',False)
    for j in range(1,5):b.box(5.14,.141,j*3.66,8.20,.21,.531,'dust')
    b.box(12.556,-.019,17.842,3.194,.096,.39,'ink')
    b.box(12.556,-.052,16.124,1.422,.15,2.219,'shadow')
    for dx in (-.572,.572):lines.box(12.556+dx,-.145,16.124,.031,.06,1.937,'steel')
    for h in (-.96,.96):lines.box(12.556,-.145,16.124,1.144,.06,.03,'steel')
    for zz in (15.84,16.12,16.4):lines.box(12.556,-.152,zz,.464,.072,.046,'ash')
    for i,t in enumerate(['社会主义核心价值观','富强民主文明和谐','自由平等公正法治','爱国敬业诚信友善']):
        g.label(t,(15.066-i*1.424,-.046,10.632 if i==0 else 9.839),.645 if i==0 else .531,.083,'title',font='ming',tracking=1.25 if i==0 else 1.43,vertical=True)
    p=Batch()
    for i in range(5):
        z=i*LEVEL
        p.box(20.18,5.84,z+.075,7.71,3.03,.34,'chalk')
        p.box(20.18,4.342,z-.116,7.71,.211,.266,'snow')
        if i:rails(rail,(16.393,4.374),(23.931,4.374),z+.244,1.06,.165)
    for x in (16.557,20.637,23.684):p.pole(x,4.731,0,SILL+.075,.157,'chalk',16)
    g.part('题字外墙',b,.018);g.part('幕墙玻璃与分格',fr,.008,seg=1)
    g.part('分缝',lines);g.part('廊段轮廓',p,.021);g.part('栏杆',rail)
    return g

def make():
    base=Group('A','门楼 / The bridge')
    plinth(base,109.2,37.8,1.04,-3.5,-.97,'A   /   门楼      THE BRIDGE')
    root=base.group('A1 立面整体',(0,0,1.265))
    left=[(-27.346,1.365),(-24.55,1.365),(-21.754,1.365),(-18.958,1.365),(-16.162,1.365),(-12.583,2.593)]
    right=[(12.29,2.634)]+[(16.052+i*2.63,1.406) for i in range(6)]
    wing(root,'01 左翼 · 五窄一宽',(-W,-7.825),left)
    wing(root,'02 右翼 · 一宽六窄',(7.825,W),right)
    bridge(root)
    t=wing(root,'04 斜折翼',(0,14.4),[(1.38+2.439*i,1.34) for i in range(4)],(W,0,0),radians(-29.8),True)
    turn_cap(t)
    wall_annex(root)
    core=root.group('06 双排贯通柱廊',folder=True)
    b=Batch();details=Batch();hand=Batch()
    for side in (-1,1):
        for j,y in enumerate((.76,5.012,9.341)):
            for i,x in enumerate((4.13,5.72)):
                xx=x*side
                b.box(xx,y,BRIDGE*.5,.84 if i==0 else .706,1.705,BRIDGE,'snow' if j==0 else 'chalk')
                details.box(xx,y,.141,.866 if i==0 else .736,1.737,.282,'ash')
                details.box(xx,y,BRIDGE-.43,.917 if i==0 else .806,1.817,.394,'ash')
            if j>0:b.box(4.953*side,y,BRIDGE-.776,2.38,1.624,.858,'ash')
        b.box(7.469*side,5.044,BRIDGE-.56,.61,D,1.071,'chalk')
    for z in (11.25,14.93):
        b.box(0,6.39,z,15.683,2.444,.67,'chalk')
        rails(hand,(-7.8,5.191),(7.8,5.191),z+.335,.995,.164,'steel')
    for y in (1.16,5.05,9.06):b.box(0,y,BRIDGE-.369,15.671,.618,.46,'ash')
    core.part('通高梁柱',b,.029);core.part('柱头和柱脚',details,.012);core.part('高处细栏',hand)
    landscape=base.group('07 台阶与剪影树',folder=True)
    platform=Batch();steps=Batch();paving=Batch()
    platform.prism([(-56.64,-3.227),(-35.51,-4.98),(-11.47,-6.316),(11.47,-6.316),(28.8,-4.018),(44.21,-10.71),(49.321,-2.44),(48.623,13.779),(-56.64,13.779)],0,1.225,'stone')
    platform.prism([(-56.67,-3.235),(-35.51,-5.008),(-11.49,-6.337),(11.49,-6.337),(28.82,-4.05),(44.226,-10.768),(49.368,-2.444),(48.661,13.822),(-56.67,13.822)],1.21,1.265,'ash')
    for i in range(8):
        top=(i+1)*1.265/8
        steps.box(0,-9.537+.43*(i+.5),top/2,22.89,.444,top,'ash')
        steps.box(0,-9.55+.43*(i+.5),top-.032,22.94,.45,.058,'chalk')
        steps.box(0,-9.55+.43*i,top-.08,22.82,.019,.051,'dust')
        steps.box(0,-9.48+.43*i,top+.002,22.82,.029,.011,'stone')
    pave(paving,-11.435,11.435,-6.302,-.38,1.278,1.44,1.14,'ash',.016,.046)
    landscape.part('石基',platform,.018);landscape.part('宽阶踏面',steps,.011)
    landscape.part('前庭细缝铺板',paving)
    rng=random.Random(741)
    for side in (-1,1):
        p=Batch()
        path=[(side*x,y) for x,y in ((11.49,-9.767),(11.49,-6.32),(16.1,-5.82),(24.63,-4.66),(27.73,-4.25),(28.9,-4.31),(27.09,-7.32),(24.88,-9.42),(22.3,-10.30),(17.52,-10.67),(12.39,-10.25))]
        p.prism(path,.02,1.095,'ash')
        path2=[(x*.973+side*.46,y*.907-.714) for x,y in path]
        p.prism(path2,1.07,1.173,'groundcover')
        for k in range(16):
            a=k/15;xx=side*(12.46+12.52*a);yy=-8.412+.932*a+1.631*sin(a*4.18)
            r=rng.uniform(.524,.901)
            bush(landscape,(xx,yy,1.15),r,k%3,k*1.4)
        for k in range(7):yucca(p,side*(13.62+k*1.49),-9.15+.298*sin(k),1.14,rng.uniform(.38,.74),k)
        landscape.part('弯瓣花池',p,.014)
        tree(landscape,(side*19.52,-7.92,1.163),4.83 if side<0 else 4.52,2,side*.44)
    for i,(x,y,h,r) in enumerate([(-51.75,-7.37,10.45,3.45),(-44.92,-9.73,7.8,2.57),(-32.4,-9.92,8.93,2.73),(35.88,-13.75,7.32,2.52),(45.51,-13.15,10.6,2.915)]):
        z=tree_bed(landscape,x,y,r,r*.832,.016,.188,5,i)
        tree(landscape,(x,y,z),h,i%3+1,i*1.437)
    return base
