"""C. Continuous bowed facade, tangent louvres, and a freestanding stair study."""
from studio import *
from garden import tree,tree_bed,bush,yucca,pave,bench

R=20.92;CY=8.65
ANGLE=-.373;EDGE=.266
DECK=4.542;TOP=11.64;BROW=12.778
def pt(a,r,z=0):
    return (r*sin(a),CY-r*cos(a),z)
def Bbox(b,a,r,z,w,d,h,m):
    b.box(*pt(a,r,z),w,d,h,m,a)
def D_plan(radius,back=15.27,n=108,recess=False):
    def inner(a):
        if not recess or cos(a-ANGLE)<.01:return radius
        return min(radius,(R-2.162)/cos(a-ANGLE))
    return [pt(a,inner(a))[:2] for a in along(-pi/2,pi/2,n)]+[(radius,back),(-radius,back)]
def body(root):
    g=root.group('01 弧面幕墙与双层檐口',folder=True)
    main=Batch();cap=Batch();rel=Batch()
    # An opaque core closes every bay. No inside or implied building circulation.
    main.prism(D_plan(R-2.20,14.73),.0,TOP,'dust')
    main.prism(D_plan(R-.995,14.998,recess=True),DECK-.10,TOP,'shadow')
    main.prism(D_plan(R-.061,15.10),TOP-.297,TOP+.121,'chalk')
    main.prism(D_plan(R-.386,14.947),TOP+.104,TOP+.208,'stone')
    main.prism(D_plan(R+.068,15.13),DECK-.398,DECK,'snow')
    cap.arc(0,CY,R-.255,R+.086,-pi/2,pi/2,TOP-.543,BROW,'chalk',156)
    cap.arc(0,CY,R-.293,R+.121,-pi/2,pi/2,BROW,BROW+.077,'snow',156)
    cap.arc(0,CY,R-.199,R+.152,-pi/2,pi/2,DECK-.28,DECK+.064,'snow',156)
    cap.arc(0,CY,R-.242,R+.054,-pi/2,pi/2,DECK-.457,DECK-.279,'ash',156)
    rel.arc(0,CY,R-.334,R-.24,-pi/2,pi/2,TOP+.315,TOP+.485,'stone',128)
    main.prism(D_plan(R-1.34,15.014),.114,.313,'ash')
    for sign in (-1,1):
        x=sign*(R-.04)
        cap.box(x,11.868,6.486,.213,6.512,12.749,'chalk')
        cap.box(x,11.868,BROW+.005,.301,6.597,.123,'snow')
        cap.box(x,10.197,DECK-.289,.301,3.092,.207,'ash')
        # Narrow slots in the curved end walls are real gaps.
        a1=1.297;a2=1.399;a3=1.454
        for l,r,z1,z2 in [(a1,a2,.035,BROW-.004),(a3,pi/2,.032,BROW-.004),(a2,a3,.034,.325),
                            (a2,a3,3.875,5.04),(a2,a3,8.882,BROW-.005)]:
            cap.arc(0,CY,R-.438,R+.0876,sign*l,sign*r,z1,z2,'chalk',14)
        for z in (2.099,6.953):
            Bbox(rel,sign*1.427,R-.477,z,1.246,.094,3.965,'ink')
        a=sign*1.354
        Bbox(rel,a,R+.185,10.535,1.034,.105,1.873,'stone')
        for i,w in enumerate((.592,.401,.605,.47)):Bbox(rel,a,R+.247,11.026-i*.322,w,.051,.074,'shadow')
    # Abstract squared building back with strip windows.
    back=g.group('概括的后向窗带',(0,15.232,0),pi)
    w=Batch()
    w.box(0,.041,6.391,2*R,.344,12.769,'chalk')
    for k in range(3):
        for x in along(-R+1.32,R-1.32,8,True):
            window(w,x,-.178,1.962+k*3.70,4.257,2.242,4,2,'mist','frame',.081)
    w.box(0,-.106,BROW+.014,R*2+.156,.421,.182,'ash')
    back.part('连续窗组',w,.009,seg=1)
    # The lower arc is set in from the louvred storey.
    for j,(left,right,n) in enumerate(((-1.305,ANGLE-EDGE,5),(ANGLE+EDGE,1.304,10))):
        row=Batch();ribs=Batch()
        width=(right-left)/n
        for i,a in enumerate(along(left,right,n,True)):
            radius=R-1.432
            w=2*radius*math.tan(width/2)+.056
            pane=Batch()
            window(pane,0,0,2.179,w,3.803,3,2,'mist' if i%3 else 'glass','frame',.073,.685,.154,'ash',False)
            pane.box(0,.088,2.186,w,.067,3.802,'glass')
            row.add(pane,pt(a,radius),a)
            if i%2==0:Bbox(ribs,a-width*.5,radius+.073,2.161,.359,.674,4.123,'chalk')
        g.part('退进底窗 '+str(j+1),row,.005,seg=1)
        g.part('首层分柱 '+str(j+1),ribs,.013)
    g.part('封闭体与挑台',main,.013,seg=1)
    g.part('弧梁与压顶',cap,.015,seg=2)
    g.part('端窗窄槽和抽象小牌',rel,.013,seg=1)
    roof=Batch()
    # Curving top surface and a lightly subdivided rectangular raised sheet.
    roof.box(.84,1.802,TOP+.239,14.61,9.289,.058,'roof')
    for xx in along(-6.473,8.149,17):
        roof.box(xx,1.802,TOP+.291,.057,9.28,.06,'ash')
    for y in (-2.853,6.444):roof.box(.837,y,TOP+.303,14.87,.186,.152,'ash')
    for xx in (-14.66,13.173):
        roof.box(xx,8.89,TOP+.594,4.65,2.46,.725,'ash')
        roof.box(xx,8.89,TOP+.992,4.817,2.593,.114,'chalk')
    for x in (-8.09,.814,9.613):roof.box(x,11.106,TOP+.25,.061,7.029,.057,'ash')
    g.part('屋顶轮廓摘录',roof,.024)
    return g

def shades(root):
    g=root.group('02 竖框内水平百叶与玻璃',folder=True)
    unit=condenser().mesh('弧楼 · 风箱样件')
    for j,(l,r,count) in enumerate([(-1.305,ANGLE-EDGE,4),(ANGLE+EDGE,1.304,8)]):
        light=Batch();mullions=Batch()
        width=(r-l)/count
        for i,a in enumerate(along(l,r,count,True)):
            module=g.group('曲面开间 %02d'%(j*4+i+1),pt(a,R),a)
            pane=Batch();shade=Batch();frame=Batch()
            cell=2*(R-.616)*math.tan(width*.5)
            window(pane,0,.626,(DECK+TOP-.416)*.5,cell+.037,TOP-DECK-.423,3,5,'glass' if i%3==1 else 'mist','frame',.092,.65,.134,'ash',False)
            for z in (6.683,8.786):
                pane.box(0,.582,z,cell,.165,.133,'ash')
            module.part('弧面分窗',pane,.006,seg=1)
            # Regular ladder-like sun shades with side plates and a reveal to the glass.
            centre=-.508 if j==0 else .415
            for side in (-1,1):
                frame.box(centre+side*.746,-.004,7.815,.116,1.07,6.61,'snow')
                for z in (4.703,10.983):
                    frame.box(centre+side*.752,.195,z,.203,1.101,.145,'ash')
            for k,z in enumerate(along(DECK+.304,TOP-.767,16)):
                shade.box(centre,-.204,z,1.421,.583,.072,'snow',orient=Euler((radians(15),0,0)).to_matrix())
            frame.box(centre,.36,7.843,1.545,.113,6.489,'dust')
            module.part('两侧白翼板',frame,.012);module.part('水平叶片',shade,.008,seg=1)
            if (i+j)%4 in (1,2):
                module.part('窗前风箱',unit,pos=(1.142 if j==0 else -.98,-.187,4.644),scale=1.022)
        for a in along(l,r,count):
            Bbox(mullions,a,R-.293,(DECK+TOP-.43)*.5,.138,.984,TOP-DECK-.42,'chalk')
            Bbox(light,a,R+.168,DECK+.139,.197,.215,.214,'ash')
        g.part('放射白肋',mullions,.013)
        g.part('肋脚',light,.012)
    return g

def screen(root):
    g=root.group('03 横屏和屋顶字架',pt(ANGLE,R),ANGLE,folder=True)
    b=Batch();frame=Batch()
    w=10.98
    b.box(0,-.10,10.461,w+.31,.782,4.758,'chalk')
    b.box(0,-.528,10.475,w,.163,4.466,'black')
    for x in (-w/2,w/2):frame.box(x,-.572,10.475,.103,.18,4.598,'frame')
    for z in (8.228,12.726):frame.box(0,-.576,z,w+.11,.188,.095,'frame')
    # Unlit fascia remains blank. The recess behind the landing is a facade only.
    for side in (-1,1):
        b.box(side*5.382,1.063,6.193,.472,2.315,3.793,'chalk')
        b.box(side*5.44,1.694,2.165,.773,1.515,4.33,'clay')
    for k,z in enumerate((2.26,6.333)):
        p=Batch()
        window(p,0,1.925,z,10.631,3.725 if not k else 3.407,10,2,'glass','frame',.098,.753,.17,'ash',False)
        for x in (-3.132,-1.048,1.048,3.132):
            p.box(x,1.776,z-.382,.055,.126,.729,'steel')
        g.part('凹入玻璃面 '+str(k+1),p,.009,seg=1)
    b.box(0,1.143,8.14,10.789,2.33,.381,'ash')
    b.box(0,1.61,4.737,10.643,.872,.348,'stone')
    g.part('横屏和侧框',b,.022)
    g.part('细收边',frame,.009)
    signs=Batch()
    for i,ch in enumerate('心存高远'):
        xx=-3.928+i*2.617
        for dx in (-.648,.648):
            signs.box(xx+dx,.32,13.59,.047,.085,1.917,'frame')
            signs.member((xx+dx,1.531,12.158),(xx+dx,.326,14.289),.055,.048,'frame')
            signs.box(xx+dx,1.479,11.926,.185,.426,.42,'stone')
        for dz in (12.978,14.336):signs.box(xx,.248,dz,1.744,.068,.053,'frame')
        g.label(ch,(xx,.153,13.806),1.748,.157,'title',font='ming')
    g.part('屋面字架',signs,.004,seg=1)
    return g

def staircase(root):
    g=root.group('04 大台阶 · 三股扶手',pt(ANGLE,R),ANGLE,folder=True)
    steps=Batch();bal=Batch();slab=Batch();edge=Batch()
    width=5.725
    y0=-12.29;step=.324;count=26;landing=1.237
    rise=DECK/count;mid=count//2
    y1=y0+step*mid;y2=y1+landing;y3=y2+step*mid
    # Solid side cheeks, explicit nosings and a level intermediate landing.
    for i in range(count):
        yi=y0+i*step+(landing if i>=mid else 0)
        z=rise*(i+1)
        steps.box(0,yi+step/2,z-.098,width+.057,step+.006,.183,'chalk')
        edge.box(0,yi+step/2-.019,z-.019,width+.117,step+.047,.049,'snow')
        edge.box(0,yi+.03,z+.007,width+.075,.034,.012,'stone')
        for sign in (-1,1):steps.box(sign*width*.5,yi+step/2,z-.103,.096,step+.033,.175,'ash')
    slab.box(0,(y1+y2)*.5,DECK/2-.139,width+.069,landing+.019,.28,'ash')
    for x in (-2.60,2.60):slab.box(x,(y1+y2)*.5,DECK/4-.10,.29,landing+.16,DECK/2-.2,'chalk')
    for yy,yt,zz,zt in ((y0,y1,0,DECK*.5),(y2,y3,DECK*.5,DECK)):
        slab.prism([(yy,.02 if zz==0 else zz-.459),(yt-.07,zt-.51),(yt,zt-.039),(yy,zz+.02)],-width/2+.052,width/2-.052,'ash','YZ')
    # Short return along the curved facade, inspired by the reference silhouette.
    floor=[(-2.927,y3-.074),(2.927,y3-.074),(6.259,-2.604),(6.259,1.969),(-3.10,1.969)]
    slab.prism(floor,DECK-.378,DECK+.031,'chalk')
    for x in (-2.431,2.427,5.712):
        slab.pole(x,-1.223,0,DECK-.311,.186,'chalk',22)
        slab.pole(x,-1.223,.0,.228,.236,'ash',22)
    for x in (-width*.5,-width/6,width/6,width*.5):
        paths=[(x,y0-.04,rise),(x,y1-.014,DECK/2),(x,y2+.027,DECK/2),(x,y3,DECK)]
        for j,(p,q) in enumerate(zip(paths,paths[1:])):
            for dh,r in ((.298,.019),(.647,.019),(.996,.033)):
                bal.rod((x,p[1],p[2]+dh),(x,q[1],q[2]+dh),r,'frame',10)
            for k in range(4 if j!=1 else 1):
                t=k/4
                yy=p[1]*(1-t)+q[1]*t
                zz=p[2]*(1-t)+q[2]*t
                bal.pole(x,yy,zz-.115,zz+1.0,.028,'frame',10)
                bal.pole(x,yy,zz-.051,zz+.047,.056,'steel',10)
        bal.pole(x,y3,DECK-.046,DECK+1,.029,'frame',10)
    for start,stop in [((width/2,y3),(6.24,-2.609)),((6.24,-2.609),(6.24,1.354)),((-width/2,y3),(-3.06,.815))]:
        for dz in (.297,.647,.996):
            bal.rod((*start,DECK+dz),(*stop,DECK+dz),.032 if dz>.95 else .021,'frame')
        for k in range(5):
            t=k/4;xx=start[0]*(1-t)+stop[0]*t;yy=start[1]*(1-t)+stop[1]*t
            bal.pole(xx,yy,DECK-.051,DECK+1.0,.03,'frame',10)
    g.part('踏步',steps,.011);g.part('鼻口压条',edge,.005,seg=1)
    g.part('折板与平台',slab,.018);g.part('四道管状扶手',bal)
    return g

def make():
    root=Group('C','弧楼 / The crescent')
    plinth(root,55.7,45.75,.88,0,-4.17,'C   /   弧楼      THE CRESCENT')
    body(root);shades(root);screen(root);staircase(root)
    garden=root.group('05 纸树和分带铺地',folder=True)
    b=Batch()
    for k in range(7):
        x=3.26*k-20.2
        b.box(x,-19.947,.015,.116,11.396,.028,'ash',-.053)
    for j in (0,1):
        b.arc(0,CY,R+2.296+j*.268,R+2.393+j*.268,-.129,1.523,.008,.032,'ash',100)
    garden.part('浅色带状石板',b)
    for i,(x,y,h,r) in enumerate([(-23.651,-3.34,8.56,2.12),(-21.981,-14.52,6.13,1.958),(6.413,-17.123,6.421,2.281),(14.276,-13.446,8.821,2.892),(21.91,-6.55,10.447,2.896),(24.101,6.761,7.679,2.124)]):
        z=tree_bed(garden,x,y,r*1.061,r*.852,.018,.26,7,i+24)
        tree(garden,(x,y,z),h,i%3+1,i*.883)
    for i,(x,y) in enumerate([(9.284,-14.731),(18.643,-9.787),(-21.077,-9.21)]):
        bench(garden,x,y,.006,.61 if i<2 else -1.141,3.215)
    return root
