"""Make an annotated photo key for phones from the whole X01 print.
Numerals are 2D points on the render shared with the lookbook. No map is read.
"""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import sys,argparse
sys.dont_write_bytecode=True
from make_index import PAPER,DARK,SOFT,RULE,RUST,ROOT,typeface
from make_guide import ENTRIES
DIMENSIONS=(2160,4260)
CUES=['校园整体与侧景','上排生活楼','两列生活楼','滋膳坊','珍膳坊与志德楼','乐膳坊',
      '3、4、5 号教学楼','1、2 号教学楼','篮球场与体育馆','汽车练习场','6、7 号教学楼',
      '商贸楼与经管楼','水岸与阶台','德修楼与机电楼二','长岛与亭子','田径场与看台','行政楼与前广场',
      '排球与小足球场','信息楼','四栋实训楼']
ZH=['楼群对照','白檐之间','一职校园','展览编号与分区看图一致','校园外观研究    /    非测绘','实渲照片编号','取景']+CUES
def make(source,target):
    assert len(CUES)==1+len(ENTRIES)==20
    pic=Image.new('RGB',DIMENSIONS,PAPER)
    draw=ImageDraw.Draw(pic)
    def put(x,y,text,n,ink=DARK,a='lm',face='zh'):
        f=(ImageFont.truetype(str(ROOT/'assets/type/YZPlateGothic.otf'),n) if face=='zh' else typeface(n,face=='serif'))
        b=draw.textbbox((x,y),text,font=f,anchor=a)
        assert min(b)>=0 and b[2]<=DIMENSIONS[0] and b[3]<=DIMENSIONS[1],text
        draw.text((x,y),text,font=f,anchor=a,fill=ink)
        return b
    # The colonnade on the masthead is an abstract of the bridge facade.
    for i in range(9):draw.rectangle((86+15*i,103,94+15*i,149),fill=DARK)
    for i in (14,31,90,107):draw.rectangle((86+i,162,93+i,197),fill=DARK)
    draw.rectangle((86,90,214,97),fill=DARK)
    draw.rectangle((86,154,214,160),fill=DARK)
    draw.rectangle((140,177,160,197),fill=RUST)
    put(265,134,'一职校园',103,face='serif')
    put(748,148,'楼群对照',61)
    put(2072,111,'R5      /      Y I Z H I',39,RUST,'rm','latin')
    put(2072,176,'白檐之间',36,SOFT,'rm')
    x0,y0,w=86,263,1988
    h=round(w/.71)
    with Image.open(source) as im:
        assert abs(im.width/im.height-.71)<.001
        pic.paste(im.convert('RGB').resize((w,h),Image.Resampling.LANCZOS),(x0,y0))
    seen=[]
    for i,(x,y,*_) in enumerate(ENTRIES,1):
        cx=x0+round(w*x/762);cy=y0+round(h*y/1073)
        assert all((cx-u)**2+(cy-v)**2>96**2 for u,v in seen)
        seen.append((cx,cy))
        draw.ellipse((cx-43,cy-43,cx+43,cy+43),fill='#B53D20',outline=PAPER,width=5)
        put(cx,cy-2,f'{i:02}',40,'#ffffff','mm','latin')
    for i,title in enumerate(CUES):
        j=i//10;base=86+1030*j;y=3134+(i%10)*96
        shots=[1,15] if i==0 else ENTRIES[i-1][-1]
        code='  '.join(f'X{k:02}'for k in shots)
        if i%10:draw.line((base,y-47,base+953,y-47),fill=RULE,width=2)
        put(base,y,f'{i:02}',44,RUST,face='latin')
        b=put(base+92,y,title,51)
        c=put(base+948,y+1,code,32,SOFT,'rm','latin')
        assert b[2]+30<c[0],title
    draw.line((86,4100,2074,4100),fill=DARK,width=3)
    put(86,4176,ZH[4],35,SOFT)
    put(2074,4176,'01 — 19    /    '+ZH[3],35,DARK,'rm')
    target.parent.mkdir(exist_ok=True,parents=True)
    pic.save(target,'PNG',dpi=(300,300),compress_level=6)
    print('Annotated X01, 19 lookbook points',target.name,pic.size)
if __name__=='__main__':
    a=argparse.ArgumentParser()
    a.add_argument('--source',type=Path,default=ROOT/'campus/renders/X01_Campus.png')
    a.add_argument('--output',type=Path,default=ROOT/'docs/R5-Key.png')
    p=a.parse_args();make(p.source,p.output)
