"""Contact sheet of ten uncut campus render plates. Requires only Pillow."""
from pathlib import Path
import argparse,sys
sys.dont_write_bytecode=True
from PIL import Image,ImageDraw,ImageFont
from make_index import ROOT,PAPER,DARK,SOFT,RULE,RUST,typeface
from campus_book import CAMPUS

DIMENSIONS=(3072,4236)
TILES=[
    ('01','一职校园','CAMPUS STUDY'),
    ('08','行政楼','ADMINISTRATION'),
    ('03','教学楼','TEACHING COURTS'),
    ('05','体育场','TRACK AND FIELD'),
    ('04','生活楼','RESIDENCES'),
    ('11','乐膳坊','CRESCENT'),
    ('20','双院','PAIRED COURTS'),
    ('02','水岸','WATERSIDE'),
    ('06','图书楼','LIBRARY WING'),
    ('07','实训楼','WORKSHOPS')]
def compose(src,target):
    main=Image.new('RGB',DIMENSIONS,PAPER)
    d=ImageDraw.Draw(main)
    def text(x,y,content,size,ink=DARK,face='latin',a='lm'):
        font=(ImageFont.truetype(str(ROOT/'assets'/'type'/'YZPlateGothic.otf'),size)
              if face=='zh' else typeface(size,face=='serif'))
        d.text((x,y),content,anchor=a,font=font,fill=ink)
    def line(y):d.line((96,y,2976,y),RULE,width=2)
    d.rectangle((96,90,243,98),fill=DARK)
    for j in range(9):d.rectangle((96+17*j,102,105+17*j,144),fill=DARK)
    d.rectangle((96,149,243,155),fill=DARK)
    for a in (16,36,101,121):d.rectangle((96+a,160,105+a,196),fill=DARK)
    d.rectangle((157,169,181,196),fill=RUST)
    text(291,128,'白檐之间',107,DARK,'serif')
    text(296,215,'Y I Z H I    /    C A M P U S    S T U D Y',25,SOFT)
    text(2974,124,'一职校园   /   日光研究',48,DARK,'serif','rm')
    text(2974,210,'R5      /      10   VIEWS',26,RUST,a='rm')
    line(277)
    photos={k[1:3]:k for k,*_ in CAMPUS}
    def frame(i,x,y,w):
        key,cn,en=TILES[i]
        with Image.open(src/(photos[key]+'.png')) as pic:
            h=round(w*pic.height/pic.width)
            main.paste(pic.convert('RGB').resize((w,h),Image.Resampling.LANCZOS),(x,y))
        if i==0:
            text(x,y+h+60,'X'+key,43,RUST)
            text(x+138,y+h+52,cn,68,DARK,'serif')
            text(x+w-2,y+h+54,'CAMPUS    /    BLENDER    +    CYCLES',30,SOFT,a='rm')
        else:
            text(x,y+h+35,'X'+key,29,RUST)
            text(x+95,y+h+32,cn,38,DARK,'zh')
            text(x+w-2,y+h+36,en,23,SOFT,a='rm')
    frame(0,96,323,1658)
    for j in range(3):frame(1+j,1794,323+815*j,1182)
    for j in range(6):frame(4+j,96+(j%3)*972,2795+(j//3)*667,936)
    line(4124)
    text(98,4177,'校园外观研究     /     非测绘',29,SOFT,'zh')
    text(2974,4178,'X01   —   X36     /     SELECTED VIEWS',25,DARK,a='rm')
    target.parent.mkdir(exist_ok=True,parents=True)
    main.save(target,format='PNG',dpi=(300,300),compress_level=6)
    print('Campus index',target.name,main.size)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--renders',type=Path,default=ROOT/'campus'/'renders')
    p.add_argument('--output',type=Path,default=ROOT/'Yizhi-Daylight-Campus-Index.png')
    a=p.parse_args();compose(a.renders,a.output)
