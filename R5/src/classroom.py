"""F. An invented model classroom, built as a standalone open-front vignette."""
from studio import *
from rooms import *
W=10.69;D=9.135;H=3.874;F=.095

def furniture():
    desk=Batch();bar=Batch();chair=Batch();shell=Batch()
    desk.rb(0,0,.746,.746,.501,.044,.048,'ash',6)
    desk.rb(0,0,.723,.732,.484,.024,.042,'birch',6)
    # Inset pencil tray at the front edge and under-desk shelf.
    desk.rb(.016,.179,.769,.424,.031,.004,.013,'dust',4)
    desk.rb(.016,.177,.772,.406,.019,.005,.009,'chalk',4)
    desk.rb(0,-.004,.563,.624,.436,.029,.024,'ash')
    desk.box(0,.189,.635,.614,.028,.132,'trim')
    desk.box(0,.189,.501,.601,.033,.162,'ash')
    for side in (-1,1):
        x=side*.296
        desk.box(x,.002,.635,.029,.433,.141,'ash')
        bar.rb(x,0,.035,.062,.465,.05,.029,'frame')
        bar.box(x,.021,.303,.046,.077,.51,'steel')
        bar.box(x,.021,.504,.036,.062,.321,'frame')
        bar.box(x,.021,.349,.056,.087,.049,'stone')
        bar.box(x,0,.701,.065,.401,.028,'steel')
        for y in (-.204,.204):
            bar.rb(x,y,.016,.066,.085,.031,.022,'shadow',4)
        # Outside bag hook, stopped before the neighbouring desk.
        bar.rod((x,.051,.572),(x+side*.063,.051,.572),.008,'frame',8)
        bar.pole(x+side*.063,.051,.571,.623,.009,'steel',8)
    bar.box(0,.148,.404,.569,.026,.044,'frame')
    # A shaped chair. The opening below the hand rail is a through slot.
    shell.rb(0,0,.447,.421,.417,.046,.056,'ash',6)
    shell.rb(0,.013,.424,.401,.377,.029,.064,'teal')
    for sign in (-1,1):
        x=sign*.165
        chair.rod((x,-.172,.426),(x*1.101,-.223,.013),.014,'frame',10)
        chair.rod((x,.139,.421),(x*1.101,.174,.017),.014,'frame',10)
        chair.rod((x,-.187,.396),(x,.151,.396),.015,'steel',10)
        chair.rod((x,-.157,.423),(x,-.233,.818),.013,'frame',10)
        chair.rod((x*1.07,-.201,.227),(x*1.07,.158,.227),.012,'steel',9)
        for y in (-.223,.174):chair.pole(x*1.101,y,.001,.032,.019,'shadow',10)
        shell.box(sign*.181,-.237,.771,.064,.036,.137,'birch',orient=Euler((.135,0,0)).to_matrix())
        chair.rod((sign*.159,-.262,.702),(sign*.159,-.219,.702),.012,'steel',10)
    chair.rod((-.174,-.192,.239),(.174,-.192,.239),.012,'steel',10)
    shell.box(0,-.218,.679,.436,.041,.133,'birch',orient=Euler((.141,0,0)).to_matrix())
    shell.rb(0,-.246,.827,.437,.043,.061,.021,'birch',4)
    return [(x.mesh('课桌椅 · '+label),label,bvl) for x,label,bvl in ((desk,'课桌台面与收纳层',.006),(bar,'桌腿与挂钩',.003),(chair,'椅子管架',0),(shell,'椅面与镂空背',.006))]

def student_sets(root):
    g=root.group('02 学生席 · 共享桌椅',folder=True)
    proto=furniture();rng=random.Random(526);pens=[]
    book_mats=['sand','red','teal','blue']
    for row,y in enumerate((-3.107,-1.693,-.273,1.134)):
        q=g.group('样板排 %d'%(row+1),(0,y,F))
        for i,xx in enumerate((-3.571,-2.757,-.408,.408,2.757,3.571)):
            x=xx+rng.uniform(-.02,.02)
            d=q.group('习作席 %02d'%(row*6+i+1),(x,0,0))
            seat_y=-.449-rng.uniform(0,.142)
            seat_a=rng.uniform(-.106,.106)
            if row==0 and i==3:seat_a=.281;seat_y-=.074
            for k,(mesh,name,v) in enumerate(proto):
                d.part(name,mesh,v,(0,seat_y if k>1 else 0,0),seat_a if k>1 else 0,seg=1)
            b=Batch();idn=row*6+i
            if idn%4 in (0,3):
                open_book(b,-.051,-.029,.772,.126,.198,a=rng.uniform(-.198,.143))
                b.rod((.117,-.132,.778),(.193,.052,.778),.006,'frame',8)
                b.rod((.193,.052,.778),(.201,.072,.778),.006,'stone',8,.001)
            elif idn%4==1:
                for k in range(2+(idn%3==0)):
                    book(b,-.132+.006*k,.038-.009*k,.771+k*.024,.163,.201,.024,.087+.033*k,book_mats[(i+k)%4])
                b.rb(.157,-.081,.791,.208,.068,.044,.031,'dust',4)
                b.box(.157,-.081,.816,.168,.003,.006,'ash')
            if idn%3==1:
                book(b,-.111,-.021,.58,.149,.212,.027,-.205,'dust')
            if idn%5==1:
                b.pole(.243,.121,.772,.952,.031,'mist',18)
                b.pole(.243,.121,.952,.987,.026,'frame',16)
            if b:d.part('练习册与文具',b)

def chalkboard(root):
    g=root.group('03 讲台 · 几何课',(0,D/2,F),folder=True)
    frame=Batch();surface=Batch();chalk=Batch();tray=Batch()
    frame.rb(0,-1.11,.089,7.613,2.013,.178,.143,'ash',6)
    frame.rb(0,-1.128,.172,7.704,2.114,.062,.144,'chalk',6)
    frame.box(0,-2.173,.134,7.26,.032,.035,'dust')
    frame.box(0,-.112,1.821,6.266,.197,1.643,'frame')
    for z in (1.015,2.615):frame.box(0,-.235,z,6.308,.132,.066,'steel')
    for x in (-3.105,0,3.105):frame.box(x,-.231,1.826,.066,.13,1.624,'steel')
    for x in (-1.55,1.55):
        surface.box(x,-.218,1.813,3.016,.085,1.512,'board')
        surface.box(x,-.271,2.544,2.955,.022,.011,'frame')
    frame.box(0,-.321,.975,6.375,.308,.049,'ash')
    tray.box(0,-.449,1.013,6.319,.037,.054,'steel')
    for i in range(5):
        tray.rod((-1.988+i*.116,-.386,1.013),(-1.908+i*.116,-.386,1.013),.008,'snow',8)
    tray.rb(.842,-.368,1.042,.162,.108,.076,.016,'stone')
    tray.rb(.842,-.368,1.085,.166,.11,.029,.014,'ash')
    g.label('几何   /   透视',(-2.04,-.277,2.322),.165,.012,'chalk',font='ming',tracking=1.123)
    g.label('01',(-.366,-.277,2.323),.159,.012,'ash')
    g.label('A',(.688,-.277,1.203),.089,.011,'ash')
    g.label('B',(1.506,-.277,1.203),.089,.011,'ash')
    g.label('C',(2.496,-.277,1.203),.089,.011,'ash')
    def line(pa,pb,r=.006,m='chalk'):
        chalk.rod((pa[0],-.274,pa[1]),(pb[0],-.274,pb[1]),r,m,7)
    line((-2.842,2.166),(-.296,2.166),.005,'ash')
    # Drawing exercises are geometry on the board face, not image decals.
    line((-2.637,1.285),(-1.934,1.965));line((-1.934,1.965),(-1.224,1.285));line((-2.637,1.285),(-1.224,1.285))
    for i in range(6):line((-1.934,1.301+i*.11),(-1.934,1.361+i*.11),.004,'stone')
    chalk.hoop((-1.934,-.274,1.564),.282,.005,'chalk',40,6,'XZ')
    line((-.959,1.426),(-.311,1.426),.0049,'ash')
    line((-.939,1.695),(-.442,1.695),.0049,'ash')
    line((-.959,1.556),(-.519,1.556),.0049,'ash')
    p=[(.305,1.506),(.842,1.344),(1.132,1.57),(.601,1.711)]
    q=[(x,z+.552) for x,z in p]
    for i in range(4):
        line(p[i],p[(i+1)%4],.006,'ash' if i>1 else 'snow')
        line(q[i],q[(i+1)%4]);line(p[i],q[i])
    for x in (1.515,2.456):
        chalk.hoop((x,-.274,1.466),.214,.005,'chalk',40,5,'XZ')
    line((1.303,1.45),(1.519,2.228));line((1.726,1.45),(1.519,2.228))
    for i in range(11):line((2.07+.046*i,1.626+i*.015),(2.233+i*.048,1.994+i*.024),.0043,'stone')
    chalk.hoop((2.455,-.274,1.874),.368,.006,'chalk',48,5,'XZ')
    g.part('讲台踏板与边框',frame,.008)
    g.part('双联黑板',surface,.004);g.part('粉笔练习 · 线条',chalk);g.part('粉笔槽与板擦',tray,.003)
    clock(g,0,-.118,3.196,.293)
    for x in (-1.716,1.716):
        b=Batch()
        for ax in (-.913,.913):
            b.rod((x+ax,-.078,2.934),(x+ax,-.604,2.813),.017,'steel',9)
        b.rb(x,-.602,2.849,2.343,.181,.082,.051,'ash')
        b.rb(x,-.602,2.803,2.267,.143,.022,.043,'light')
        g.part('板前长灯',b,.004,seg=1)
    podium=g.group('讲桌',(-.612,-1.509,.204))
    d=Batch();m=Batch()
    d.rb(0,0,.071,1.657,.734,.126,.054,'dust')
    d.rb(0,0,.51,1.524,.648,.883,.028,'chalk')
    d.rb(0,0,.986,1.758,.862,.079,.069,'stone')
    d.rb(0,0,1.023,1.782,.88,.041,.068,'ash')
    for x in along(-.665,.665,18):
        m.box(x,-.341,.517,.037,.044,.699,'ash')
    for dx in (.24,-.24):
        m.box(dx,.341,.776,.432,.033,.126,'ash')
        m.box(dx,.365,.788,.135,.035,.024,'frame')
    m.rb(.309,.025,1.065,.451,.288,.026,.016,'frame')
    m.box(.309,-.151,1.218,.452,.022,.295,'dust',orient=Euler((.292,0,0)).to_matrix())
    m.box(.309,-.167,1.215,.054,.014,.047,'stone',orient=Euler((.292,0,0)).to_matrix())
    open_book(m,-.338,.012,1.049,.157,.257,.093)
    m.pole(-.708,-.231,1.046,1.176,.049,'mist',18)
    for i in range(5):
        a=i*tau/5
        m.rod((-.708,-.23,1.094),(-.71+.061*cos(a),-.231+.061*sin(a),1.28+.023*cos(a)),.006,'frame',7)
    podium.part('讲桌圆角台面',d,.009);podium.part('书本与电脑',m,.002,seg=1)

def shelves(root):
    r=random.Random(413)
    for side in (-1,1):
        g=root.group('04 资料格 '+str(side),(4.119*side,D/2-.103,F),folder=True)
        c=Batch();book=Batch();trim=Batch()
        height=1.831 if side<0 else 1.133
        n=4 if side<0 else 3
        c.box(0,-.084,height/2,1.694,.154,height,'stone')
        for x in along(-.815,.815,3):c.box(x,-.304,height*.5,.05,.533,height,'ash')
        for z in along(.111,height,n):
            c.box(0,-.316,z,1.686,.558,.043,'chalk')
        for x in along(-.815,.815,3,True):
            for j in range(n):
                zz=.134+(height-.111)/n*j
                if r.random()<.72:
                    for k in range(r.randint(4,8)):
                        h=r.uniform(.159,.266);dx=x-.182+.049*k
                        col=r.choice(['clay','mist','stone','dust','ash'])
                        book.box(dx,-.365,zz+h/2,.043,.245,h,col)
                        book.box(dx,-.491,zz+h*.761,.036,.01,.024,'chalk')
                else:
                    book.rb(x,-.34,zz+.103,.407,.392,.211,.029,'ash',3)
                    book.box(x,-.549,zz+.121,.16,.027,.054,'dust')
                    book.box(x,-.564,zz+.121,.125,.009,.034,'snow')
        g.part('分格资料柜',c,.006)
        g.part('书脊与档案盒',book,.002,seg=1)
        plant(g,side*.358,-.341,height+.029,.167,.624,side+1)
        if side==1:
            trim.box(0,-.101,2.137,1.645,.082,1.361,'stone')
            for z in (1.49,2.783):trim.box(0,-.156,z,1.672,.053,.067,'ash')
            for x in (-.79,.79):trim.box(x,-.162,2.136,.06,.044,1.254,'ash')
            for i in range(6):
                x=(i%3-1)*.425;z=1.888+i//3*.494
                trim.box(x,-.154,z,.325,.013,.384,'snow' if i%2 else 'chalk')
                trim.rod((x,-.171,z+.166),(x,-.152,z+.166),.016,'frame',8)
                for j in range(4):
                    trim.box(x-.014,-.168,z+.078-j*.044,.241-j*.029,.007,.008,'stone')
            g.part('习作卡 · 虚构信息栏',trim,.003)
    g=root.group('05 窗边',folder=True)
    window_table(g,-3.656,3.486,-4.964,'F')
    plant(g,4.652,2.727,.098,.29,1.209,76)
    # Short open storage under the cut wall.
    box=Batch()
    for i in range(4):
        yc=-3.338+i*1.511
        box.rb(4.992,yc,.503,.452,1.456,.811,.043,'ash')
        box.rb(4.963,yc,.902,.515,1.503,.059,.051,'chalk')
        for j in range(3):
            y=yc+(j-1)*.443
            box.box(4.754,y,.512,.037,.417,.646,'stone')
            box.box(4.721,y,.707,.042,.119,.039,'frame')
            box.box(4.721,y,.611,.039,.138,.067,'chalk')
    g.part('侧柜和拉手',box,.005)

def overhead(root):
    g=root.group('06 悬挂灯带与吊扇',folder=True)
    beam=Batch();lamps=Batch()
    for y in (-3.43,-1.162,1.147,3.453):
        beam.box(0,y,H-.036,W+.213,.127,.176,'chalk')
        for x in ((-3.884,-1.788,1.788,3.884) if y>3 else (-3.317,0,3.317)):
            for dx in (-.612,.612):lamps.pole(x+dx,y,3.536,H-.112,.009,'frame',8)
            lamps.rb(x,y,3.528,1.756,.214,.075,.041,'ash',4)
            lamps.rb(x,y,3.483,1.69,.176,.018,.034,'light',4)
    beam.box(W/2,-.581,H-.03,.222,D-1.16,.271,'snow')
    for x in (-W/2,W/2):beam.box(x,-D/2+.226,H*.5,.211,.204,H-.026,'chalk')
    beam.box(0,0,H-.067,.133,D-.179,.156,'chalk')
    for y in (-2.294,.013,2.296):
        lamps.pole(0,y,3.065,H-.14,.023,'frame',12)
        lamps.pole(0,y,3.028,3.136,.137,'dust',30)
        lamps.pole(0,y,2.983,3.051,.113,'stone',28)
        for i in range(3):
            a=i*tau/3+y
            blade=Batch()
            blade.prism([(.077,-.026),(.229,-.058),(.669,-.124),(.713,-.094),(.721,.017),(.669,.046),(.226,.039),(.077,.025)],3.04,3.056,'ash')
            lamps.add(blade,(0,y,0),a)
    g.part('灯架',beam,.008);g.part('下悬灯与扇叶',lamps,.003,seg=1)
def make():
    root=Group('F','教室 · 虚构 / Classroom study')
    root.o['scope']='A generic classroom. Invented and separate from all other models.'
    plinth(root,W+1.20,D+1.20,.32,caption='F   /   教室     FICTIONAL CLASSROOM')
    room_shell(root,W,D,H,4,'F')
    student_sets(root);chalkboard(root);shelves(root);overhead(root)
    return root
