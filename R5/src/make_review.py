"""Optional visual comparison. Only reads five matching R4 and R5 Cycles PNGs.
The reference white render set may live outside this project. It is never
a dependency for building the R5 geometry, rendering or packing the game.
"""
from pathlib import Path
import argparse,sys
from PIL import Image,ImageDraw
sys.dont_write_bytecode=True
from make_index import ROOT,PAPER,DARK,SOFT,RULE,RUST,typeface
PAIRS=[('X01_Campus','校园','CAMPUS'),('X16_Ground','门楼','GATE'),
       ('X09_Arcades','白廊','GALLERY'),('X05_Field','体育场','FIELD'),
       ('X11_Terrace','乐膳坊','CRESCENT')]
SIZE=(2160,4824)
def make(white,daylight,output,proof=False):
    board=Image.new("RGB",SIZE,PAPER)
    d=ImageDraw.Draw(board)
    def tag(x,y,content,sz,ink=DARK,align='lm',serif=False):
        font=typeface(sz,serif)
        rect=d.textbbox((x,y),content,font=font,anchor=align)
        assert min(rect)>=0 and rect[2]<SIZE[0] and rect[3]<SIZE[1],rect
        d.text((x,y),content,fill=ink,font=font,anchor=align)
    def rule(y):
        d.line((84,y,2076,y),RULE,width=2)
    def logo():
        x=84
        for j in range(9):d.rectangle((x+j*15,96,x+j*15+8,136),fill=DARK)
        for s in (15,32,91,108):d.rectangle((x+s,150,x+s+7,187),fill=DARK)
        d.rectangle((x,84,x+128,92),fill=DARK)
        d.rectangle((x,140,x+128,146),fill=DARK)
        d.rectangle((x+54,153,x+74,187),fill=RUST)
    logo()
    tag(262,129,'一职校园',91,serif=True)
    tag(2074,112,'白檐之间    /    日光研究',43,align='rm',serif=True)
    tag(2076,177,'Y I Z H I      /      0 5   P A I R S'+('     /     P R O O F' if proof else ''),24,SOFT,'rm')
    rule(242)
    y=368;w=980
    for x,title,caption,color in [(84,'白模','R4     /     WHITE',SOFT),(1096,'日光','R5     /     DAYLIGHT',RUST)]:
        tag(x,303,title,51,color,serif=True)
        tag(x+w,307,caption,32,color,'rm')
    for k,cn,en in PAIRS:
        heights=[]
        for x,base in [(84,white),(1096,daylight)]:
            with Image.open(base/(k+'.png')) as im:
                ratio=.71 if k.startswith('X01') else 1.6
                assert abs(im.width/im.height-ratio)<.002,k
                h=round(w/ratio);heights.append(h)
                small=im.convert("RGB").resize((w,h),Image.Resampling.LANCZOS)
                board.paste(small,(x,y))
        y+=heights[0]
        tag(84,y+45,k[:3],29,RUST)
        tag(182,y+42,cn,37)
        tag(2076,y+45,en,26,SOFT,'rm')
        assert heights[0]==heights[1]
        y+=107
    assert 4725<y<4745,y
    rule(y-17)
    tag(84,y+31,'校园外观研究    /    非测绘',24,SOFT)
    tag(2076,y+31,'BLENDER     /     CYCLES',24,DARK,'rm')
    output.parent.mkdir(parents=True,exist_ok=True)
    board.save(output,compress_level=6)
    print('Comparative plate',output.name,SIZE,'pairs',len(PAIRS))
if __name__=='__main__':
    cmd=argparse.ArgumentParser(description=__doc__)
    cmd.add_argument('--white',type=Path,required=True,help='R4 campus/renders directory')
    cmd.add_argument('--daylight',type=Path,default=ROOT/'campus'/'renders')
    cmd.add_argument('--output',type=Path,default=ROOT/'docs'/'R5-Review.png')
    cmd.add_argument('--proof',action='store_true')
    a=cmd.parse_args()
    make(a.white,a.daylight,a.output,a.proof)
