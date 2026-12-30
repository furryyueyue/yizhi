"""D. Gym envelope and a separate cropped half-court on the same exhibit board."""
from studio import *
from garden import tree,tree_bed,bush,yucca,pave,bench
W=29.64;D=32.72;H=14.67;E=12.87

def curtain(parent,name,pt,ang,bounds,front=False):
    g=parent.group(name,pt,ang,folder=True)
    wall=Batch();gr=Batch();panes=Batch();seal=Batch();join=Batch()
    for i,(l,r) in enumerate(zip(bounds,bounds[1:])):
        w=r-l;x=(l+r)/2
        # Each glazing bay returns behind a square piers-and-lintel screen.
        for j,(lo,hi) in enumerate(((.245,4.413),(4.944,8.643),(9.864,E+.092))):
            cols=4 if w>5.5 else 2 if w<4.1 else 3
            window(panes,x,.753,(lo+hi)/2,w-.12,hi-lo,cols,3,'glass' if (i+j)%3 else 'mist','frame',.078,.56,.147,'ash',False)
            join.box(x,.762,hi,w-.09,.191,.101,'steel')
        for h,t in ((4.671,.601),(9.25,1.261)):
            gr.box(x,.718,h,w,.226,t,'stone')
            for k in along(l,r,4 if w>5.5 else 2)[1:-1]:seal.box(k,.595,h,.036,.041,t,'frame')
        if front and i in (1,2,3):
            for n,xc in enumerate(along(l+.45,r-.45,6,True)):
                width=(w-.9)/6
                window(gr,xc,.539,1.363,width-.015,2.606,1,1,'mist' if n%2 else 'glass','steel',.061,.63,.113,'ash',False)
                join.box(xc+(.29 if n%2==0 else -.29),.444,1.117,.036,.071,.425,'snow')
            gr.box(x,.531,2.722,w-.84,.15,.178,'ash')
            wall.box(x,.299,.09,w-.73,1.071,.18,'ash')
        else:wall.box(x,.663,.243,w-.11,.282,.423,'ash')
    for i,x in enumerate(bounds):
        ww=.789 if i not in (0,len(bounds)-1) else .738
        wall.box(x,.415,E/2,ww,1.768,E,'snow')
        join.box(x,-.466,.228,ww+.026,.099,.447,'ash')
        for k in (4.637,9.869):
            seal.box(x,-.48,k,ww,.032,.041,'ash')
    length=bounds[-1]-bounds[0];cx=(bounds[-1]+bounds[0])/2
    wall.box(cx,.279,E+(H-E)/2,length+.868,1.52,H-E,'snow')
    gr.box(cx,.287,H+(.047 if length<=30 else .069),length+.944,1.559,.117,'ash')
    seal.box(cx,-.48,E-.044,length+.821,.113,.065,'ash')
    g.part('连续挑檐与厚柱',wall,.019);g.part('分片幕墙',panes,.008,seg=1)
    g.part('水平灰带与窄扇',gr,.012,seg=1);g.part('窗边横梃和金属片',join,.004,seg=1)
    g.part('嵌入浅线',seal)
    if front:g.label('风雨操场',(0,-.558,13.884),1.629,.132,'vermilion',font='ming',tracking=1.198)
    return g

def hall(root):
    g=root.group('01 方厅体量',(3.58,-12.65,.341))
    body=Batch();roof=Batch();frame=Batch();link=Batch()
    body.box(0,D/2,6.847,W-2.69,D-2.797,13.67,'dust')
    body.box(0,D/2,13.962,W-.713,D-.641,.899,'chalk')
    body.box(0,D/2,14.406,W-.806,D-.978,.201,'stone')
    g.part('封闭厅体',body,.029)
    bounds=[-W/2,-11.152,-3.73,3.73,11.152,W/2]
    curtain(g,'正立面 · 风雨操场',(0,0,0),0,bounds,True)
    curtain(g,'后立面 · 概括外壳',(0,D,0),pi,bounds)
    curtain(g,'东侧厚框',(W/2,0,0),pi/2,along(.508,D-.501,6))
    curtain(g,'另一侧厚框',(-W/2,D,0),-pi/2,along(.492,D-.51,6))
    # Roof: broad, dark, shallow sheets and transverse light ribs only.
    for i,y in enumerate(along(1.127,D-1.155,6,True)):
        d=(D-2.282)/6
        roof.box(0,y,14.542,W-2.111,d-.179,.113,'solar')
        for x in along(-W*.5+1.2,W*.5-1.2,9)[1:-1]:
            roof.box(x,y,14.608,.029,d-.257,.022,'ink')
    for y in along(1.127,D-1.155,6):
        roof.box(0,y,14.613,W-2.042,.132,.125,'ash')
    for x in (-W/2+.995,W/2-.995):
        roof.box(x,D/2,14.628,.31,D-2.066,.067,'ash')
    g.part('深灰屋盖与浅色分带',roof,.009,seg=1)
    for xx in along(-14.945,14.945,4):
        frame.box(xx,D+.754,8.621,.713,.881,17.25,'clay')
        link.box(xx,D+1.197,9.896,.068,.081,12.844,'ash')
    frame.box(0,D+.737,17.227,W+1.099,.957,.646,'clay')
    for sign in (-1,1):
        x=sign*(W/2+.119)
        frame.box(x,D-.895,17.247,.737,3.43,.638,'clay')
        frame.box(x,D-2.191,15.964,.697,.583,2.836,'clay')
    g.part('后缘四跨冂架',frame,.026)
    g.part('后缘嵌条',link,.008)

def goal():
    b=Batch()
    b.rb(0,.845,.251,1.159,2.331,.502,.107,'dust')
    b.rb(0,.862,.521,1.137,2.242,.073,.097,'ash')
    for sign in (-1,1):
        x=sign*.295
        b.member((x,1.642,.532),(x,.328,2.886),.124,.152,'frame')
        b.member((x,1.218,.526),(x,1.608,2.327),.103,.104,'steel')
        b.member((x,1.608,2.327),(x,-.998,3.286),.133,.155,'frame')
        b.member((x,.357,2.694),(x,-.918,3.722),.079,.088,'steel')
    b.box(0,-1.05,3.499,1.837,.104,1.067,'ash')
    for x in (-.866,.866):b.box(x,-1.107,3.499,.043,.053,1.068,'frame')
    for z in (2.991,4.004):b.box(0,-1.107,z,1.756,.053,.044,'frame')
    for x in (-.304,.304):b.box(x,-1.115,3.392,.043,.029,.462,'snow')
    for z in (3.153,3.613):b.box(0,-1.115,z,.646,.029,.043,'snow')
    b.box(0,-1.194,3.098,.237,.199,.055,'shadow')
    b.hoop((0,-1.533,3.125),.231,.024,'rim',36,7)
    for v in (-1,1):
        for i in range(12):
            a=tau*i/12;p=(.222*cos(a),-1.533+.222*sin(a),3.118)
            for j in range(4):
                t=(j+1)/4;rr=.22-.098*t
                q=(rr*cos(a+v*t*.957),-1.533+rr*sin(a+v*t*.957),3.118-t*.413)
                b.rod(p,q,.006,'frame',5);p=q
    for z,r in ((2.71,.12),(2.826,.159),(2.96,.183)):
        b.hoop((0,-1.533,z),r,.006,'chalk',24,4)
    return b

def halfcourt(root):
    g=root.group('运动意象 · 切片半场',(-18.67,-6.213,.041),folder=True)
    slab=Batch();draw=Batch()
    slab.rb(0,0,0,14.842,15.596,.082,.21,'acrylic')
    slab.box(0,4.193,.052,4.413,5.5,.025,'keypaint')
    slab.pole(0,1.445,.051,.071,1.816,'keypaint',56)
    slab.arc(0,-7.018,.003,1.79,pi*.5,pi*1.5,.043,.071,'keypaint',40)
    for x in (-6.972,6.972):draw.box(x,0,.08,.073,14.118,.015,'snow')
    for y in (-7.017,7.017):draw.box(0,y,.08,14.024,.077,.015,'snow')
    for x in (-2.243,2.243):draw.box(x,4.239,.08,.071,5.557,.014,'snow')
    draw.box(0,1.461,.077,4.513,.076,.015,'snow')
    draw.arc(0,1.452,1.806,1.878,0,tau,.077,.095,'snow',64)
    draw.arc(0,-7.017,1.777,1.852,pi*.5,pi*1.5,.077,.095,'snow',40)
    draw.arc(0,5.282,6.416,6.49,-pi*.5,pi*.5,.076,.093,'snow',72)
    draw.arc(0,5.282,1.221,1.297,-pi*.5,pi*.5,.077,.091,'snow',36)
    for x in (-6.448,6.448):draw.box(x,6.162,.08,.076,1.786,.016,'snow')
    draw.v=[(x,y,.043+(z-.071)*.351) for x,y,z in draw.v]
    slab.v=[(x,y, .041+(z-.041)*.125 if z>.041 else z) for x,y,z in slab.v]
    g.part('场地色块',slab,.002,seg=1)
    g.part('几何刻线',draw)
    g.part('篮架与编绳网',goal(),.006,(0,6.814,.048),seg=1)
def make():
    root=Group('D','风雨操场 / The hall')
    plinth(root,54.81,49.6,.88,0,-.68,'D   /   风雨操场      THE HALL')
    hall(root);halfcourt(root)
    g=root.group('04 树与挑台',folder=True)
    b=Batch();p=Batch()
    b.rb(3.58,3.642,.159,31.276,34.935,.331,.117,'stone')
    b.rb(3.58,3.642,.316,31.34,34.98,.06,.089,'ash')
    for i in range(3):
        top=(i+1)*.341/3
        b.box(3.58,-17.9+.417*i,top/2,20.22,.426,top,'chalk')
        b.box(3.58,-18.092+.417*i,top-.027,20.253,.051,.042,'stone')
    pave(p,-6.545,13.707,-16.86,-13.022,.352,1.236,.966,'ash',.015,.072)
    b.box(3.58,-15.027,.116,20.211,3.83,.241,'ash')
    g.part('转角矮基与浅阶',b,.009)
    g.part('铺地分板',p)
    for i,(x,y,h,r) in enumerate([(-18.409,7.116,7.334,2.806),(-19.638,14.936,8.515,2.82),
        (-11.58,-17.378,7.16,2.741),(-5.964,-20.402,6.116,1.991),(12.86,-20.762,5.47,1.968),
        (18.792,-16.29,8.19,2.542),(22.032,-8.855,6.599,2.531),(22.124,1.975,8.76,2.632),(22.032,13.623,9.272,2.86)]):
        z=tree_bed(g,x,y,r,r-.176,.032,.214,6,i+313)
        tree(g,(x,y,z),h,i%3+1,i*1.12)
    for k in (-1,1):
        bench(g,3.58+k*5.615,-20.094,.04,.082*k,2.74)
    return root
