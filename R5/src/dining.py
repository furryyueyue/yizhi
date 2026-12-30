"""E. An invented student dining-room vignette, with open-front sectional cuts."""
from studio import *
from rooms import *
W=13.56;D=9.403;H=4.216;F=.095

def table():
    tabletop=Batch();base=Batch();seats=Batch()
    tabletop.rb(0,0,.739,1.677,.816,.066,.079,'chalk',7)
    tabletop.rb(0,0,.702,1.655,.798,.036,.069,'birch',6)
    tabletop.rb(0,0,.677,1.557,.741,.028,.061,'ash',5)
    for xx in (-.477,.477):
        base.box(xx,0,.368,.084,.138,.64,'frame')
        base.rb(xx,0,.105,.169,1.452,.097,.052,'steel')
        base.rb(xx,0,.648,.161,.696,.062,.033,'steel')
        for side in (-1,1):
            yy=.663*side
            base.rb(xx,yy,.047,.193,.25,.086,.052,'frame',4)
            base.pole(xx,yy,.111,.404,.041,'steel',12)
            base.pole(xx,yy,.361,.411,.098,'frame',16)
            base.member((xx,.092*side,.336),(xx,.303*side,.111),.052,.043,'steel')
            seats.rb(xx,yy,.44,.412,.389,.059,.075,'ash',6)
            seats.rb(xx,yy,.412,.382,.362,.048,.071,'teal',6)
            # Two support tubes with a slot between the back pads.
            for sign in (-1,1):
                sx=xx+sign*.145
                base.rod((sx,yy+.057*side,.385),(sx,yy+.206*side,.406),.014,'steel')
                base.rod((sx,yy+.206*side,.406),(sx,yy+.24*side,.801),.014,'steel')
            seats.box(xx,yy+.226*side,.684,.404,.044,.126,'ash',orient=Euler((-side*.087,0,0)).to_matrix())
            seats.rb(xx,yy+.235*side,.79,.417,.06,.058,.027,'ash')
            for dx in (-.18,.18):seats.box(xx+dx,yy+.232*side,.755,.051,.045,.055,'ash')
    base.box(0,0,.546,1.009,.067,.094,'steel')
    return [(b.mesh('餐桌 · '+title),title,v) for b,title,v in [(tabletop,'桌面',.011),(base,'连体钢架',.006),(seats,'四人椅座',.008)]]

def bowl(b,x,y,z,s=1,mat='snow'):
    profile=[(.044,.001),(.048,.013),(.068,.023),(.091,.054),(.103,.089),(.107,.097),(.105,.104),(.096,.103),(.092,.084),(.077,.052),(.054,.032),(.028,.023),(.009,.022),(.009,.006)]
    b.lathe(x,y,z,[(r*s,h*s) for r,h in profile],mat,30)
    b.pole(x,y,z+.013*s,z+.023*s,.027*s,mat,18)
def cup(b,x,y,z):
    b.lathe(x,y,z,[(.029,.001),(.042,.121),(.044,.125),(.038,.127),(.025,.016),(.005,.014),(.005,.001)],'stone',22)
    b.pole(x,y,z+.012,z+.018,.017,'dust',14)
def tray():
    b=Batch()
    b.rb(0,0,.009,.387,.284,.018,.025,'teal')
    for dx,dy,w,d in [(-.084,0,.194,.242),(.102,.064,.139,.106),(.102,-.061,.139,.116)]:
        b.rb(dx,dy,.018,w,d,.008,.023,'ash',6)
        b.rb(dx,dy,.022,w-.017,d-.017,.008,.018,'steel',6)
    for dy in (-.018,.016):
        b.rod((-.175,-.145+dy,.033),(.051,-.139+dy,.038),.0045,'frame',8)
    bowl(b,-.093,.007,.028,.828)
    b.rod((.23,-.122,.008),(.23,.021,.012),.007,'steel')
    b.blob((.23,.051,.012),(.02,.036,.007),'steel',12,5)
    cup(b,.192,.205,.0002)
    return b.mesh('餐盘 · 分格碗筷')
def station(g,index):
    signs=['热菜','面点','汤品','果蔬']
    bay=g.group('取餐窗 '+str(index+1),(2.772*(index-1.5),3.005,F))
    b=Batch();c=Batch();contents=Batch();pans=Batch()
    # Vertical frame surrounds a shallow recess; nothing behind this backdrop.
    b.box(0,1.287,1.797,2.779,.345,3.55,'ash')
    b.box(0,1.095,1.651,2.558,.109,1.565,'stone')
    for i in range(3):
        for x in along(-1.255,1.255,5,True):
            b.box(x,1.029,1.116+.393*i,.497,.038,.381,'ash')
    for sign in (-1,1):
        b.box(sign*1.301,.519,1.655,.158,1.142,3.166,'chalk')
        b.box(sign*1.3,-.064,1.565,.114,.051,3.102,'snow')
    # Dark grey sign strip with an individually editable numeral and a name.
    c.box(0,.423,2.62,2.737,1.013,.572,'teal')
    c.box(0,-.103,2.605,2.609,.096,.478,'shadow')
    c.box(0,-.033,2.948,2.776,.202,.118,'snow')
    c.box(0,.18,2.331,2.412,.174,.036,'light')
    c.box(-.358,-.186,2.613,.018,.028,.241,'ash')
    bay.label(f'0{index+1}',(-.74,-.186,2.621),.298,.052,'snow')
    bay.label(signs[index],(.307,-.181,2.624),.299,.049,'snow',tracking=1.188)
    b.box(0,.469,.442,2.63,1.061,.845,'chalk')
    b.box(0,-.034,.123,2.571,.14,.197,'frame')
    for j in range(7):
        b.box((j-3)*.369,-.089,.486,.349,.079,.51,'ash')
    c.rb(0,.177,.876,2.738,1.137,.088,.058,'snow',4)
    c.rb(0,-.276,.838,2.705,.244,.053,.053,'frame',4)
    c.box(0,-.325,.941,2.714,.106,.047,'steel')
    for t in (-1.089,1.089):
        c.pole(t,.411,.926,2.311,.025,'steel',10)
        c.box(t,.404,1.681,.074,.103,.094,'stone')
    c.box(0,.43,1.597,2.288,.529,.059,'steel')
    c.box(0,.092,1.641,2.35,.14,.099,'ash')
    c.box(0,.014,1.642,2.199,.023,.033,'frame')
    for i in range(4):
        x=(i-1.5)*.521
        if index==2:
            contents.pole(x,.182,.929,1.126,.189,'steel',24)
            contents.pole(x,.182,1.126,1.162,.204,'ash',24)
            contents.pole(x,.182,1.16,1.203,.044,'frame',14)
        else:
            pans.rb(x,.204,.967,.456,.393,.108,.037,'steel')
            pans.rb(x,.204,1.02,.473,.404,.035,.042,'chalk')
            pans.rb(x,.204,1.038,.421,.345,.016,.038,'steel')
            if index in (1,3):
                for k in range(6):
                    px=x+(k%3-1)*.116;py=.204+(k//3-.5)*.145
                    contents.blob((px,py,1.068),(.056,.06,.051),'chalk' if index==1 else 'stone',12,6)
        for k in range(4-(i%2)):
            bowl(contents,x,.489,1.625+k*.028,.93)
    bay.part('台身与分块',b,.008);bay.part('字楣与层搁板',c,.006)
    bay.part('嵌入式餐盆',pans,.007);bay.part('叠碗和容器',contents)
def trolley(parent):
    g=parent.group('餐盘收纳台',(6.243,-.378,F),-pi/2)
    b=Batch();p=Batch()
    b.rb(0,0,.478,2.33,.682,.836,.074,'stone')
    b.rb(0,0,.888,2.38,.711,.075,.062,'chalk')
    for x in (-.529,.529):
        b.rb(x,-.405,.481,.962,.142,.687,.034,'ash')
        b.box(x,-.49,.708,.328,.043,.039,'frame')
        for i in range(7):
            p.rb(x,0,.948+i*.021,.517,.335,.026,.04,'steel' if i%2 else 'ash',4)
    for x in (-1.018,1.018):
        for y in (-.262,.262):p.rod((x-.03,y,.085),(x+.03,y,.085),.079,'frame',12)
    b.box(0,.303,1.175,2.351,.096,.523,'ash')
    g.label('餐具回收',(0,.226,1.223),.178,.038,'shadow',tracking=1.197)
    g.part('收纳柜',b,.008);g.part('叠盘与脚轮',p,.004,seg=1)
def make():
    root=Group('E','食堂 · 虚构 / Dining study')
    root.o['scope']='Fictional, independent dining-room sample. No exterior connection.'
    plinth(root,W+1.21,D+1.21,.32,caption='E   /   食堂     FICTIONAL DINING')
    room_shell(root,W,D,H,4,'E')
    counter=root.group('02 通用取餐台 · 四窗',folder=True)
    for i in range(4):station(counter,i)
    back=Batch()
    back.box(0,3.815,3.426,11.879,1.561,.586,'chalk')
    back.box(0,3.013,3.677,11.994,.336,.106,'ash')
    back.box(0,3.82,3.834,11.212,1.27,.38,'stone')
    for x in along(-5.571,5.571,57):
        back.box(x,3.167,3.87,.077,.15,.422,'snow')
    for sign in (-1,1):
        back.box(sign*5.76,3.826,1.92,.414,1.721,3.751,'chalk')
        back.box(sign*5.76,2.934,.641,.466,.142,1.066,'stone')
    counter.part('条屏与柱框',back,.009)
    clock(counter,0,2.753,3.456,.284)
    g=root.group('03 连体桌凳和餐具',folder=True)
    proto=table();serving=tray()
    for j,yy in enumerate((-3.051,-.153)):
        for i,xx in enumerate((-4.557,-1.682,1.682,4.557)):
            group=g.group('四人桌 %02d'%(4*j+i+1),(xx,yy,F))
            for mesh,name,w in proto:group.part(name,mesh,w)
            if (i+j)%2==0:
                group.part('餐盘与叠碗',serving,pos=(-.33,-.157,.7725),a=.094)
                group.part('餐盘与叠碗',serving,pos=(.394,.16,.7725),a=pi-.058)
            if (i+j)%3!=1:
                b=Batch();b.rb(.02,.064,.834,.166,.115,.117,.012,'stone')
                b.box(.02,.064,.897,.119,.041,.014,'snow')
                b.box(.02,.064,.925,.085,.006,.044,'snow')
                group.part('纸巾座',b,.004)
    trolley(g)
    window_table(g,-3.734,3.08,-6.367)
    plant(g,6.20,2.428,F,.253,1.25,165);plant(g,6.203,-3.278,F,.239,1.031,172)
    light=root.group('04 悬吊灯具和顶梁',folder=True)
    b=Batch();lum=Batch()
    for y in (-3.051,-.153,1.872):
        b.box(0,y,H-.114,W+.314,.193,.326,'chalk')
        b.box(0,y,H-.288,W+.026,.137,.045,'stone')
        if y<1:
            for i,x in enumerate((-4.557,-1.682,1.682,4.557)):
                shades(lum,x,y,3.045,i%2)
                lum.pole(x,y,3.309,H-.274,.012,'frame',8)
                lum.pole(x,y,H-.353,H-.291,.094,'steel',14)
        else:
            for x in (-3.71,0,3.71):
                lum.rb(x,y,H-.342,2.97,.165,.055,.032,'light',3)
    b.box(W*.5,-.433,H-.11,.251,D-.782,.33,'chalk')
    for x in (-W*.5,W*.5):b.box(x,-4.324,H*.5,.242,.226,H-.086,'chalk')
    light.part('薄梁与轨道',b,.008);light.part('吊灯与漫射罩',lum)
    return root
