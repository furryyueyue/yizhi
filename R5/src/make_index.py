"""Lay out six intact render plates on one contact sheet. Originals stay unchanged."""
from pathlib import Path
import argparse,sys
sys.dont_write_bytecode=True
from PIL import Image,ImageDraw,ImageFont
from catalog import PLATES,SECTIONS
ROOT=Path(__file__).resolve().parents[1]
PAPER='#F8F8F5';DARK='#20231F';SOFT='#5E615B';RULE='#C9CBC4';RUST='#96422F'
def typeface(n,serif=False):
    return ImageFont.truetype(str(ROOT/'assets'/'type'/('YZStudyMing.otf' if serif else 'YZStudyGothic.otf')),n)
def compose(src,target):
    sheet=Image.new('RGB',(3072,3424),PAPER)
    d=ImageDraw.Draw(sheet)
    def label(x,y,txt,n,ink=DARK,serif=False,anchor='lm'):
        d.text((x,y),txt,font=typeface(n,serif),fill=ink,anchor=anchor)
    def line(x,y,x2,color=RULE):
        d.line((x,y,x2,y),color,width=2)
    def mark(x,y):
        d.rectangle((x,y,x+147,y+8),fill=DARK)
        for j in range(9):d.rectangle((x+17*j,y+12,x+17*j+9,y+54),fill=DARK)
        d.rectangle((x,y+59,x+147,y+65),fill=DARK)
        for a in (16,36,101,121):d.rectangle((x+a,y+70,x+a+9,y+106),fill=DARK)
        d.rectangle((x+61,y+79,x+85,y+106),fill=RUST)
    mark(96,90)
    label(291,128,'白檐之间',107,DARK,True)
    label(296,215,'Y I Z H I    /    D A Y L I G H T',25,SOFT)
    label(2974,124,'一职校园   /   日光研究',48,DARK,True,'rm')
    label(2974,210,'STUDY   01     /     06   VIEWS',26,RUST,False,'rm')
    line(96,277,2976)
    en=['BRIDGE','OPEN COURT','CRESCENT','HALL','DINING','CLASSROOM']
    for i,c in enumerate('ABCDEF'):
        k=next(p[0] for p in PLATES if p[1]==c)
        x=96+(i%2)*1460;y=330+(i//2)*989
        with Image.open(src/(k+'.png')) as im:
            im=im.convert('RGB')
            im.thumbnail((1420,887),Image.Resampling.LANCZOS)
            if im.size[0]<1417:
                im=im.resize((1420,round(1420*im.height/im.width)),Image.Resampling.LANCZOS)
            sheet.paste(im,(x+(1420-im.width)//2,y+(887-im.height)//2))
        label(x+2,y+933,c+'   /   '+k[:2],33,RUST)
        label(x+155,y+930,SECTIONS[c][0],44,DARK,True)
        if c in ('E','F'):label(x+284,y+932,'虚构室内',26,SOFT)
        label(x+1418,y+934,en[i],26,SOFT,False,'rm')
    line(96,3304,2976)
    label(98,3361,'A — D    外观研究       /       E — F    独立虚构室内',27,SOFT)
    label(2974,3361,'BLENDER    /    CYCLES',25,DARK,False,'rm')
    target.parent.mkdir(exist_ok=True,parents=True)
    sheet.save(target,format='PNG',dpi=(300,300),compress_level=6)
    print('Index',target.name,sheet.size)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--renders',type=Path,default=ROOT/'renders')
    p.add_argument('--output',type=Path,default=ROOT/'Yizhi-Daylight-Index.png')
    a=p.parse_args();compose(a.renders,a.output)
