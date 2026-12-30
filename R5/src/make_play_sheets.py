"""Optional print layouts made from the actual offline game's test captures.
No graphics are drawn over, cropped out of, or retouched in the game photos.
Use the two Noto CJK TTC families or pass installed SC fonts on the command line.
"""
from pathlib import Path
from functools import lru_cache
import argparse,hashlib,json
from PIL import Image,ImageDraw,ImageFont

ROOT=Path(__file__).resolve().parent.parent
PAPER='#F8F8F5';DARK='#172421';SUB='#5C6965';RULE='#C7CDC7';ACCENT='#AA3E20'
def digest(file):return hashlib.sha256(file.read_bytes()).hexdigest()
class Page:
    def __init__(self,width,height,fonts,index):
        self.paper=Image.new('RGB',(width,height),PAPER)
        self.pen=ImageDraw.Draw(self.paper);self.fonts=fonts;self.index=index
    @lru_cache(None)
    def font(self,size,serif=False):
        name=self.fonts[1 if serif else 0]
        return ImageFont.truetype(str(name),size,index=self.index if name.suffix.lower() in ('.ttc','.otc')else 0)
    def t(self,x,y,text,size,col=DARK,serif=False,align='lm',limit=None):
        font=self.font(size,serif)
        box=self.pen.textbbox((x,y),text,font=font,anchor=align)
        assert min(box)>0 and box[2]<=self.paper.width and box[3]<=self.paper.height,(text,box)
        if limit is not None:assert box[2]<=limit,(text,box,limit)
        self.pen.text((x,y),text,fill=col,font=font,anchor=align)
    def rule(self,x,y,end,color=RULE):
        self.pen.line((x,y,end,y),color,width=2)
    def top(self,margin,heading,caption,eng):
        right=self.paper.width-margin
        x=margin;y=100
        self.pen.polygon([(x,y+28),(x+121,y-23),(x+83,y+74),(x+54,y+32),(x+34,y+61),(x+32,y+33)],fill=ACCENT)
        self.pen.polygon([(x+32,y+33),(x+111,y-16),(x+54,y+32),(x+35,y+54)],fill=PAPER)
        self.t(x+166,121,heading,91,serif=True,limit=margin+740)
        self.t(x+788,137,caption,39,SUB,limit=right-455)
        self.t(right,115,'R5     /     '+eng,38,ACCENT,align='rm')
        self.t(right,171,'一职校园    ·    自然日光版',29,SUB,align='rm')
        self.rule(margin,227,right,DARK)
    def place(self,path,x,y,size,reduce_to=None):
        with Image.open(path)as src:
            assert src.size==size and src.format=='PNG',(path,src.size,size)
            im=src.convert('RGB')
            if reduce_to is not None:
                im=im.resize((reduce_to,round(reduce_to*size[1]/size[0])),Image.Resampling.LANCZOS)
            assert im.width+x<=self.paper.width and im.height+y<=self.paper.height
            self.paper.paste(im,(x,y))
    def save(self,name):
        name.parent.mkdir(parents=True,exist_ok=True)
        self.paper.save(name,'PNG',dpi=(230,230),compress_level=6)
        with Image.open(name)as im:im.verify()
        print(name.name,self.paper.size,digest(name),flush=True)
def game(path,out,fonts,index):
    b=Page(2064,2348,fonts,index)
    b.top(108,'白檐拾光','漫游操作','PLAY')
    b.place(path/'cover.png',108,274,(1140,729))
    b.place(path/'phone.png',1286,274,(390,844),337)
    b.t(1662,321,'触屏操作',50,serif=True)
    b.t(1662,392,'竖屏模拟画面',31,SUB)
    for j,(a,c)in enumerate([('左摇杆','移动'),('右摇杆','转动视角'),('眼睛图标','切换人称'),('相机图标','拍下照片')]):
        y=478+137*j
        b.rule(1662,y-36,1956)
        b.t(1662,y+5,a,30,ACCENT)
        b.t(1662,y+60,c,40)
    b.t(108,1095,'01',39,ACCENT)
    b.t(189,1094,'第三人称   /   跟着小檐跑跳，收集纸飞机',37,limit=1008)
    b.t(1056,1095,'02',39,ACCENT)
    b.t(1137,1094,'第一人称   /   拍照时自动隐藏按钮和纸飞机',37,limit=1956)
    b.place(path/'third.png',108,1153,(900,580))
    b.place(path/'camera.png',1056,1153,(900,580))
    b.rule(108,1794,1956,DARK)
    b.t(108,1861,'键盘和鼠标',54,serif=True)
    b.t(1956,1868,'拖动画面转动视角，滚轮控制远近。',35,SUB,align='rm')
    keys=[('W A S D','移动'),('Shift','按住跑步'),('空格','跳跃'),('V','切换人称'),('M','取景册'),
          ('P','拍照'),('F','校园全景'),('R','回到起点'),('H','玩法与设置'),('Esc','退出菜单')]
    for i,(key,action) in enumerate(keys):
        x=108+(i%5)*379;y=1961+(i//5)*119
        b.rule(x,y-36,x+330)
        b.t(x,y,key,32,ACCENT)
        b.t(x,y+53,action,43)
    b.rule(108,2213,1956)
    b.t(108,2270,'点纸飞机计数可导出收藏进度。本次相册保留最近 12 张，关闭页面前请下载照片。',34,SUB,limit=1868)
    b.t(1956,2270,'01',36,ACCENT,align='rm')
    b.save(out/'R5-Game.png')
def album(path,report,out,fonts,index):
    assert len(report['photos'])==16 and report['firstPerson']and report['exportMatches']
    b=Page(2088,6020,fonts,index)
    b.top(64,'校园取景册','第一人称游戏直出','ALBUM')
    for i,r in enumerate(report['photos']):
        x=64+(i%2)*1000;y=275+(i//2)*704
        name=path/(str(i+1).zfill(2)+'-'+r['card']+'.png')
        assert digest(name)==r['sha256']
        b.place(name,x,y,(960,600))
        b.t(x,y+640,str(i+1).zfill(2),37,ACCENT)
        b.t(x+83,y+640,r['title'],41,limit=x+825)
        b.t(x+960,y+642,'虚构室内'if r['card'] in 'EF'else'校园外景',27,SUB,align='rm')
    b.rule(64,5915,2024,DARK)
    b.t(64,5959,'照片取自游戏内相机。按 M 选择场景，按 V 切换第一人称，按 P 拍照。',35,SUB,limit=1770)
    b.t(2024,5959,'16    /    16',31,ACCENT,align='rm')
    b.save(out/'R5-Album.png')
def collect(screens,photos,check,album_report,out):
    # Include raw game photographs and the four screenshots in the manual.
    # A file with mismatched contents cannot enter the release directory.
    assert check['sha256']==album_report['sha256']==digest(ROOT/'Yizhi-Daylight-Play.html')
    originals=[]
    for j,row in enumerate(album_report['photos']):
        filename=str(j+1).zfill(2)+'-'+row['card']+'.png'
        originals.append((photos/filename,out/'photos'/filename,row['sha256']))
    for name,key in [('cover','cover'),('phone','phone'),('third','start'),('camera','cleanPhoto')]:
        filename=name+'.png'
        originals.append((screens/filename,out/'screens'/filename,check[key]['sha256']))
    assert len(originals)==20
    for src,dst,sha in originals:assert digest(src)==sha,src
    for src,dst,sha in originals:
        dst.parent.mkdir(parents=True,exist_ok=True)
        if src.resolve()!=dst.resolve():dst.write_bytes(src.read_bytes())
        assert digest(dst)==sha,dst
    print('Verified and collected',len(originals),'original captures')
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--screens',type=Path)
    p.add_argument('--photos',type=Path)
    p.add_argument('--report',type=Path,default=ROOT/'checks/all-photos.json')
    p.add_argument('--collect',action='store_true',help='Copy verified captures beside the sheets')
    p.add_argument('--game-report',type=Path,default=ROOT/'checks/game-browser.json')
    p.add_argument('--out',type=Path,default=ROOT/'docs')
    p.add_argument('--sans',type=Path,default=Path('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'))
    p.add_argument('--serif',type=Path,default=Path('/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc'))
    p.add_argument('--index',type=int,default=2)
    a=p.parse_args()
    if not(a.screens or a.photos):p.error('Pass --screens, --photos or both')
    if a.collect:
        if not(a.screens and a.photos):p.error('--collect requires both sets')
        collect(a.screens,a.photos,json.loads(a.game_report.read_text(encoding='utf8')),
             json.loads(a.report.read_text(encoding='utf8')),a.out)
    if a.screens:game(a.screens,a.out,(a.sans,a.serif),a.index)
    if a.photos:
        report=json.loads(a.report.read_text(encoding='utf8'))
        album(a.photos,report,a.out,(a.sans,a.serif),a.index)
if __name__=='__main__':main()
