"""New elevation families for the continuous artistic maquette.
Buildings are sealed shells. Bays and cornices are independently editable.
"""
from functools import lru_cache
from studio import *
from garden import pave,bench
import campus_layout as plan

@lru_cache(None)
def bay(kind,w,h,variant):
    b=Batch();z=h*.5
    narrow=kind in ('loggia','balcony')
    rail=kind in ('gallery','frame','loggia','balcony','studio','dining')
    if kind=='glass':
        window(b,0,.154,z,w-.057,h-.178,4,3,'glass' if variant!=2 else 'shadow','frame',.056,.75,.14,'steel',False)
        b.box(0,.084,h-.142,w-.024,.157,.226,'ink')
        b.box(0,-.044,h-.249,w-.016,.343,.047,'ash')
        b.box(-w*.5+.025,.034,z,.102,.298,h,'stone')
        return b.mesh('黑白窗墙 · 条带 '+str(variant))
    if kind=='dining':
        window(b,0,.074,z,w-.284,h-.487,4,3,'glass' if variant else 'mist','steel',.072,.6,.14,'chalk')
        b.box(0,.103,h-.126,w,.465,.265,'chalk')
        b.box(-w*.5+.056,.082,z,.271,.389,h,'ash')
    elif kind in ('work','shed'):
        window(b,0,.118,z+.328,w-.612,h-1.479,5,2,'glass' if variant else 'mist','steel',.073,.735,.18,'ash',True)
        b.box(-w*.5+.031,.058,z,.463,.513,h,'snow' if variant!=1 else 'clay')
        b.box(0,.136,.467,w-.123,.338,.92,'chalk')
        b.box(0,-.03,.985,w-.237,.423,.179,'snow')
        b.box(0,.092,h-.211,w-.152,.468,.422,'ash')
        for d in range(3):
            b.box(0,-.269-.127*d,h-.546+.09*d,w-.38,.173,.041,'steel')
        for s in (-1,1):b.member((s*(w/2-.45),-.09,h-.804),(s*(w/2-.45),-.637,h-.327),.061,.059,'frame')
    else:
        ww=w-.62;wh=h-1.29;sill=.893
        col='mist' if variant==2 else 'glass'
        if kind in ('loggia','gallery','studio','balcony','frame'):
            side=1 if variant==2 else -1
            door=.921 if narrow else 1.037
            x=side*(.5*ww-door*.5)
            window(b,x,.12,1.394,door,2.589,1,2,'glass','frame',.076,.805,.183,'ash',False)
            b.box(x,.027,.585,door-.167,.083,.895,'stone')
            b.box(x+side*.26,-.031,1.19,.049,.06,.298,'snow')
            window(b,-side*(door+.137)/2,.13,sill+wh/2,ww-door-.137,wh,3,2,col,'frame',.069,.677,.126)
            b.box(0,.184,h-.184,w,.412,.359,'ash')
            b.box(-w*.5+.057,.069,z,.328,.437,h,'clay' if variant==0 and not narrow else 'chalk')
            b.box(side*(.5*ww-door-.071),.188,z,.154,.306,h-.21,'chalk')
            b.box(-side*(door+.137)*.5,.16,.415,ww-door-.08,.28,.821,'chalk')
        else:
            # Recessed glazing and a deep rectangular frame on the outer wall.
            window(b,0,.13,sill+wh/2,ww,wh,4,2,col,'frame',.072,.705,.148,'chalk')
            b.box(0,.157,.416,w,.333,.834,'chalk')
            b.box(0,.162,h-.182,w,.394,.361,'snow')
            b.box(-w*.5+.038,.105,z,.623,.468,h,'clay' if variant==0 else 'chalk')
            if variant==1:
                for offset in (.0,.188):b.box(-w*.5-.057+offset,-.179,z,.089,.563,h,'snow')
            b.box(.074,-.091,h-.31,w-.285,.529,.091,'ash')
    if rail:
        depth=1.243 if narrow else 1.847
        b.box(0,-depth/2,.095,w+.003,depth+.12,.196,'chalk')
        b.box(0,-depth,.079,w+.002,.218,.294,'snow')
        b.box(0,-depth+.012,1.25,w+.002,.111,.093,'chalk')
        if narrow:
            if kind=='loggia':
                b.box(0,-depth+.061,.557,w-.1,.155,.657,'ash' if variant!=2 else 'stone')
                b.box(0,-depth+.029,.93,w-.096,.223,.103,'chalk')
            else:
                b.box(0,-depth+.079,.416,w-.101,.171,.421,'snow')
                b.box(0,-depth+.027,.663,w-.081,.243,.091,'ash')
            for k in range(1,12):
                b.box(-w*.5+k*w/12,-depth+.023,.923 if kind=='balcony' else 1.052,.038,.037,.575 if kind=='balcony' else .298,'frame')
            b.box(-w*.5,-depth*.47,z,.198,depth+.233,h,'chalk')
            b.box(-w*.5,-depth-.06,z,.249,.276,h,'clay' if kind=='loggia' else 'ash')
        else:
            b.box(-w*.5,-depth+.126,z,.316,.353,h,'chalk')
            b.box(0,-depth+.03,.362,w,.156,.347,'snow')
            if variant==0 and kind!='dining':
                b.box(0,-depth-.031,.749,w-.25,.133,.492,'chalk')
                b.box(0,-depth-.086,1.022,w-.176,.163,.081,'ash')
            else:
                for k in range(1,17):
                    b.box(-w/2+w*k/17,-depth+.04,.883,.041,.045,.729,'frame')
                b.box(0,-depth+.039,.589,w-.13,.098,.069,'steel')
            if kind=='studio':
                for offset in (-.183,.183):b.box(-w*.5+offset,-depth-.173,z,.134,.652,h,'ash')
    return b.mesh('标准节 · '+kind+' / '+str(variant)+' / '+str(round(w,2)))

def edge_tower(g,sign,w,d,n,h,mode):
    high=n*h
    outer=mode not in ('glass','plain','dining','work','shed')
    g=g.group(('左' if sign<0 else '右')+'端部及转角')
    b=Batch();f=Batch()
    x=sign*(w/2+.406)
    # Side-wall vertical return with small, offset horizontal window reveals.
    b.box(x,0,high*.5,.94,d+.39,high+.052,'chalk')
    for j in range(n):
        s=Batch()
        window(s,0,0,h*j+h*.577,1.293,1.814,2,2,'glass','frame',.071)
        s.box(2.553,-.052,h*(j+.64),1.946,.229,.147,'stone')
        s.box(2.553,-.047,h*(j+.5),1.946,.215,.075,'stone')
        f.add(s,(sign*(w/2+.984),.714,.0),sign*pi/2)
    if not outer:
        for u in (-1,1):
            b.box(x,u*(d*.5+.117),high*.5,.979,.46,high+.459,'snow')
        for yy in along(-d*.44,-d*.178,4):
            b.box(sign*(w*.5+1.054),yy,high*.5,.575,.154,high+.236,'snow')
    else:
        large=(mode in ('frame','gallery','studio'))
        tx=sign*(w/2+2.082);ty=-d*.375
        tw=3.687 if large else 3.019
        th=high+(2.626 if large else 1.209)
        b.box(tx,ty,th/2-.663,tw,d*.599,th-1.326,'clay')
        b.box(tx,ty,th-.061,tw+.123,d*.613,.242,'chalk')
        for dy in (-1,1):
            for dx in (-1,1):
                b.box(tx+dx*(tw*.5-.145),ty+dy*(d*.299-.175),th-.792,.343,.379,1.427,'clay')
            b.box(tx,ty+dy*d*.298,th-.274,tw,.316,.294,'clay')
        front=ty-d*.3
        if large:
            b.box(tx+.652*sign,front-.176,high*.48,1.846,.55,high*.944,'shadow')
            for j in range(n):window(f,tx+sign*.62,front-.596,h*(j+.5),1.806,h-.079,3,2,'glass','frame',.056,.53,.1,'stone',False)
            for dx in (-.994,.29):
                b.box(tx+sign*dx,front-.182,high*.5,.166,.591,high+.044,'ash')
            for j in range(n):
                for k in range(3):
                    b.box(tx-sign*(.599+.386*k),front-.033,h*(j+.51),.127,.071,h*.51,'shadow')
        else:
            for j in range(n):
                window(f,tx,front-.159,h*(j+.549),1.549,1.484,2,2,'glass','frame',.078,.66,.16,'stone')
            for xx in (-.931,.931):b.box(tx+xx,front-.107,high*.5,.077,.256,high,'ash')
        # Fold a second set of vertically stacked slots around the return.
        for j in range(n):
            b.box(tx+sign*(tw*.5+.07),ty+.564,h*(j+.62),.15,1.749,.223,'stone')
            pane=Batch()
            for r in range(3 if large else 2):
                pane.box(-1.071+.491*r,-.019,h*(j+.481),.249,.104,h*.594,'shadow')
                pane.box(-1.071+.491*r,-.093,h*(j+.377),.268,.061,.065,'ash')
            f.add(pane,(tx+sign*(tw*.5+.013),ty-.714,0),sign*pi/2)
        for dy in (-d*.276,d*.273):
            b.box(tx+sign*(tw*.5+.015),ty+dy,(th-1.326)*.5,.128,.214,th-1.328,'dust')
    g.part('厚端墙与开框',b,.014,seg=1);g.part('端窗与压边',f)

def flat_roof(root,w,d,depth,high,kind):
    b=Batch();r=Batch()
    w+=1.956;d+=.636
    b.box(0,-depth*.5,high+.089,w,d+depth,.234,'snow')
    b.box(0,-depth*.5,high+.201,w-.163,d+depth-.168,.074,'stone')
    for sign in (-1,1):
        y=sign*(d+depth)*.5-depth*.5
        b.box(0,y,high+.364,w+.006,.182,.608,'chalk')
        b.box(0,y,high+.697,w+.15,.291,.083,'snow')
        b.box(sign*(w*.5-.061),-depth*.5,high+.379,.186,d+depth,.609,'chalk')
        b.box(sign*(w*.5-.053),-depth*.5,high+.701,.261,d+depth+.083,.075,'ash')
    if kind=='shed':
        # North-light profile as a sculptural roof motif, sealed on all sides.
        dx=(w-4)/7
        for i in range(7):
            x=-w/2+2+dx*i
            p=[(x,.238+high),(x+dx-.29,high+.238),(x+dx-.29,high+2.466)]
            r.prism(p,-d/2+.787,d/2-.787,'ash','XZ')
            r.box(x+dx-.244,0,high+1.611,.112,d-1.811,1.398,'glass')
            for y in along(-d/2+.964,d/2-.964,5):
                r.box(x+dx-.195,y,high+1.472,.132,.094,1.994,'frame')
                r.member((x,y,high+.32),(x+dx-.294,y,high+2.556),.113,.139,'snow')
            r.box(x+dx-.256,0,high+2.531,.393,d-1.328,.101,'chalk')
    else:
        for x in along(-w*.46,w*.46,max(4,round(w/4))):
            r.box(x,.174,high+.251,.032,d-1.36,.035,'dust')
        for y in (-d*.282,d*.218):r.box(0,y,high+.257,w-1.043,.051,.034,'ash')
        for i in range(1 if w<36 else 2):
            x=(-.317 if i==0 else .31)*w
            r.box(x,.83,high+.731,4.26,2.34,.974,'ash')
            r.box(x,.83,high+1.236,4.43,2.563,.132,'snow')
            for k in range(5):
                r.box(x,-.349,high+.556+.122*k,3.55,.055,.041,'frame')
        if kind in ('loggia','balcony'):
            for x in along(-w*.22,w*.22,4,True):
                r.box(x,.48,high+.62,w*.094,3.41,.17,'frame',orient=Euler((.166,0,0)).to_matrix())
                for y in (-.459,.459):r.box(x+y*w*.092,.45,high+.46,.12,2.31,.457,'ash')
    root.part('双道女儿墙',b,.018,seg=1);root.part('屋面分缝与凸起',r,.012,seg=1)

def slab(parent,title,pos,ang,width,d,n,kind):
    root=parent.group(title,pos,ang,folder=True)
    root.o['study_type']='fictional exterior / '+kind
    h=3.462 if kind in ('loggia','balcony') else 4.20 if kind in ('shed','dining') else 3.728
    high=n*h
    num=round(width/(3.965 if kind in ('loggia','balcony') else 4.774))
    w=round(width/num,6)
    b=Batch();t=Batch()
    b.box(0,0,high/2,width-.19,d-.665,high,'dust' if kind!='glass' else 'shadow')
    b.box(0,0,.163,width+2.39,d+.964,.326,'stone')
    depth=1.36 if kind in ('loggia','balcony') else 2.031 if kind in ('frame','studio','gallery','dining') else 0
    for side in [1,-1]:
        facing=kind if side==1 else ('glass' if kind=='glass' else 'plain')
        g=root.group('外露立面' if side==1 else '背面概括',(0,-side*d/2,0),0 if side==1 else pi)
        for i in range(n):
            for j,x in enumerate(along(-width*.5,width*.5,num,True)):
                variant=(j//2+i//4)%3 if facing in ('work','studio') else j%3
                m=bay(facing,w,h,variant)
                g.part('板窗 %02d-%02d'%(i+1,j+1),m,pos=(x,0,i*h))
        if facing=='glass':
            for x in [-width*.5,width*.5]:
                t.box(x,-side*(d*.5+.349),high*.5,1.216,1.031,high+.76,'chalk')
            t.box(0,-side*(d*.5+.532),high+.231,width+1.817,1.393,1.18,'chalk')
            for j in range(-1,2):t.box(j*.456,-side*(d*.5+.334),high*.699,.189,.869,high*.577,'ash')
    for s in (-1,1):edge_tower(root,s,width,d,n,h,kind)
    if kind in ('frame','studio'):
        length=width*.716
        for x in (-length*.5,length*.5):t.box(x,-d*.5-depth-.214,high*.5,.753,.714,high+.763,'clay')
        t.box(0,-d*.5-depth-.203,high-.153,length+.752,.842,1.073,'clay')
        for x in along(-length*.5,length*.5,5)[1:-1]:t.box(x,-d*.5-depth-.131,high*.5,.275,.429,high,'snow')
    if kind in ('work','dining','glass'):
        cy=-d*.5-depth-.383
        for i in range(3):
            t.box(0,cy-1.941+i*.41,(i+1)*.069,13.28-i*.7,3.25-i*.071,(i+1)*.136,'chalk')
        t.box(0,cy-1.567,3.827,12.686,4.244,.285,'snow')
        for x in (-5.574,5.574):
            t.pole(x,cy-2.681,.239,3.785,.237,'chalk',18)
            t.pole(x,cy-2.681,.212,.653,.28,'stone',18)
        for x in along(-5.75,5.75,8,True):
            window(t,x,cy-.144,1.861,1.414,2.971,1,2,'mist','frame',.069,.761,.12,'ash',False)
    if kind=='dining':
        for yy in (-d*.5-depth-.138,d*.5+.257):
            for j in range(1,4):
                t.box(0,yy,j*h-.233,width+1.711,2.37,.263,'snow')
            for x in along(-width*.5,width*.5,12):
                t.box(x,yy-.784,high*.5,.464,.599,high,'clay')
    root.part('实心外壳及基脚',b,.016,seg=1);root.part('立面大框与挑檐',t,.014,seg=1)
    flat_roof(root,width,d,depth,high,kind)
    return root

def gallery_link(g,x,y,w,n,angle=0):
    q=g.group('空中横廊 · 造型',(x,y,0),angle)
    t=Batch();r=Batch()
    for j in range(1,n+1):
        z=3.728*j
        t.box(0,0,z+.025,w,2.975,.368,'ash')
        t.box(0,-1.45,z+.054,w,.317,.459,'snow')
        for sign in (-1,1):
            r.box(0,sign*1.373,z+1.197,w,.102,.117,'steel')
            if j%2==0:t.box(0,sign*1.392,z+.639,w,.186,.827,'chalk')
            else:
                for xx in along(-w*.494,w*.494,round(w/.284)):
                    r.box(xx,sign*1.371,z+.697,.041,.057,.98,'frame')
    for xx in along(-w*.498,w*.498,4):
        for sign in (-1,1):t.box(xx,sign*1.179,n*1.864,.432,.428,n*3.728+.753,'chalk')
    q.part('连廊梁与板',t,.024);q.part('栏板和细杆',r)

def badge(parent,legend,where,width=1.,reach=.27):
    # Physical title blocks are model-maker labels, not claims about actual signs.
    g=parent.group('陈列铭牌 · '+legend,where)
    n=max(3,len(legend));w=n*.849*width+.811
    b=Batch()
    for x in (-.308*w,.308*w):
        b.box(x,reach*.45,.034,.104,reach+.18,.642,'steel')
    b.box(0,0,0,w,.174,1.54*width,'clay')
    b.box(0,-.099,0,w-.18,.053,1.41*width,'shadow')
    b.box(0,-.153,-.577*width,w-.47,.055,.034,'stone')
    g.part('嵌板与背座',b,.018)
    g.label(legend,(0,-.166,.04),width,.051,'snow',font='campus',tracking=1.058)
def assemble(root):
    k=root.group('05 / 教学院落与商贸经管',folder=True)
    for i,(x,y,deg,kind,w,pitch,titles) in enumerate(plan.COURTS):
        g=k.group('三翼庭院' if i==0 else '斜向双翼' if i==1 else '商贸经管',(x,y,0),radians(deg),folder=True)
        n=len(titles)
        for j,title in enumerate(titles):
            levels=5 if i!=2 or j==0 else 4
            typ=('gallery','studio','frame')[(i+j)%3]
            obj=slab(g,title,(0,((n-1)*.5-j)*pitch,0),0,w,11.2,levels,typ)
            badge(obj,title,(0,-8.48,levels*3.728-.53),1.051,1.18)
        for j in range(n-1):
            for s in [-1,1]:
                gallery_link(g,s*w*.35,((n-2)*.5-j)*pitch,pitch-10.7,3 if i!=1 else 4,pi/2)
    for j in (0,1):
        wing='1 号教学楼' if j==0 else '2 号教学楼'
        y=91+(1 if j==0 else -1)*13.042
        slab(k,wing+' · 西端折翼',(-35.371,y,0),0,11.51,9.621,5,'frame')
        piece=slab(k,wing+' · 东端延长',(12.12,y,0),0,15.61,9.621,5,'studio')
        badge(piece,str(j+1)+' 号教学楼',(0,-7.824,17.78),.976,1.4)
    south=root.group('06 / 专业与实训楼',folder=True)
    life=root.group('07 / 生活建筑与餐厅',folder=True)
    for code,title,x,y,ang,w,d,n,kind in plan.SLABS:
        obj=slab(life if code[0] in 'RLN' else south,code+' · '+title,(x,y,0),radians(ang),w,d,n,kind)
        height=n*(3.462 if kind in ('loggia','balcony') else 4.20 if kind in ('shed','dining') else 3.728)
        off=2.17 if kind in ('balcony','loggia') else 3.61 if kind=='dining' else 2.89 if kind=='frame' else .97
        badge(obj,title,(0,-d*.5-off,height-.611),.983 if code.startswith('R')else 1.083,off-.03)
    # A small service canopy on the south workshop row and an open display rack.
    for code,title,x,y,ang,w,d,n,kind in plan.SLABS:
        if not code.startswith('W'):continue
        g=south.group(title+' · 侧挑棚',(x,y,0))
        b=Batch()
        for s in [-1,1]:
            xx=s*w*.326
            b.box(xx,-d/2-1.284,3.664,8.94,2.981,.258,'chalk')
            for t in [-1,1]:
                b.box(xx+3.848*t,-d/2-2.612,1.812,.177,.233,3.625,'frame')
            for i in range(11):
                b.box(xx,-d/2-.404,1.718+.141*i,7.544,.269,.076,'steel')
        g.part('工具间挑棚',b,.018)
    # The library receives a short rectangular return behind the curved screen.
    slab(south,'德修楼 · 图书楼翼',(plan.OVAL[0]+1,-81.1,0),radians(1),50,9.4,4,'glass')
