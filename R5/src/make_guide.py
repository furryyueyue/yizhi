"""Self-contained lightweight photo key. No model or coordinates are loaded.
Each pair below is a graphic point on the X01 print, at 762 x 1073 pixels.
They deliberately stay in the plane of the printed photograph.
"""
from pathlib import Path
import argparse,base64,html,io,json,sys
sys.dont_write_bytecode=True
from PIL import Image
from campus_book import CAMPUS
ROOT=Path(__file__).resolve().parents[1]
ENTRIES=[
 (380,100,'上排生活楼','善信楼、高职宿舍楼和善贤园并排收住生活区的上沿。沿窗洞和遮阳边框可区分三座楼。',[25]),
 (319,218,'两列生活楼','两列各四栋。左列从上到下为善静园、善巧园、善雅园、善洁园，右列为善悦园、善和园、善真园、善思园。',[4,13,34]),
 (188,248,'滋膳坊','左边的第三食堂纵向放置，和相邻的生活楼形成转角。',[26]),
 (508,154,'珍膳坊与配套楼','右边的第二食堂以宽挑板和开敞立面为主。与窄楼、弧楼一起形成生活配套组团。',[27,21]),
 (513,247,'乐膳坊','第一食堂保留向前鼓出的半圆轮廓，檐口和百叶沿着弧线转折。',[11]),
 (246,381,'3、4、5 号教学楼','左侧三排平行教学楼，端部外廊围合两个庭院。另一张取景能看到楼身的编号。',[3,24,33]),
 (365,370,'1、2 号教学楼','双翼的白廊楼放在右侧。通透栏杆、连廊和端塔是这组建筑的辨认线索。',[9,3,35]),
 (530,383,'篮球场与体育馆','两排篮球场在上，带深色屋盖的体育馆在下。篮圈、网绳、场地线都是模型里的几何体。',[10,18]),
 (229,478,'汽车练习场','5 号楼下方保留圆形场地。小车、锥桶和嵌线是为日光模型设计的静态陈列。',[28,29]),
 (325,475,'6、7 号教学楼','教学楼的朝向在这里转折。两栋斜置建筑隔着庭院向水岸展开。',[20,14]),
 (359,565,'商贸楼与经管楼','这对专业楼紧接上一组斜向教学楼，角度更平缓。',[14,20]),
 (215,561,'水岸与阶台','模型左侧用水湾、小洲和层叠的露天阶台表现水岸。水线、岛形都做了简化。',[2,12,36]),
 (367,649,'德修楼与机电楼二','一座弧窗图书楼翼和一座长条机电楼。注意屋顶圆鼓、水平深窗带和竖向百叶。',[6,30]),
 (224,709,'长岛与亭子','长岛从水湾下方向外伸展。看近景时可以看到六角柱网和上翘的檐角。',[17,12]),
 (527,644,'田径场与看台','体育馆下方是跑道、草坪和看台。比例、场地细节均为展览构图设定。',[5]),
 (376,786,'行政楼与前广场','横跨柱廊的楼体斜向放置，朝向展开的前广场。“市一职校”四个字立在檐上。',[8,16,23]),
 (547,801,'排球与小足球场','两排排球场和一片五人制球场并置，和上方的田径场形成不同尺度的组合。',[19]),
 (562,883,'信息楼','这栋独立的专业楼位于右下方，宽阔的深色窗带与两端白墙形成对比。',[31,23]),
 (278,916,'四栋实训楼','由上到下依次为烹饪楼、机电楼一、汽车楼和新能源汽车产教融合中心。后两张取景展示锯齿顶和高侧窗。',[32,7,22])
]
def picture(path,max_width):
    with Image.open(path)as pic:
        pic=pic.convert('RGB')
        w=min(pic.width,max_width)
        if w!=pic.width:pic=pic.resize((w,round(w*pic.height/pic.width)),Image.Resampling.LANCZOS)
        buf=io.BytesIO();pic.save(buf,format='WEBP',method=5,quality=84)
        return 'data:image/webp;base64,'+base64.b64encode(buf.getvalue()).decode('ascii')
def make(src,target):
    by={int(key[1:3]):(key,title) for key,group,title,_ in CAMPUS}
    assert set(by)==set(range(1,37))
    entries=[(381,538,'一职校园','点选图中的编号，就能对照楼群与近景。上半部是生活区与教学区，中部水岸和运动区分列两侧，下方是行政楼与实训楼群。',[15,23])]+ENTRIES
    assert {n for *_,images in entries for n in images}==set(by)-{1}
    pins=[];toc=[];figures=[]
    for i,(x,y,title,_,_)in enumerate(entries):
        num=f'{i:02}';t=html.escape(title,quote=True)
        if i:
            pins.append(f'<button type="button" class="pin" data-id="{i}" title="{t}" aria-label="{num} {t}" style="left:{x/7.62:.3f}%;top:{y/10.73:.3f}%">{num}</button>')
        toc.append(f'<button type="button" data-id="{i}"><span>{num}</span>{t}</button>')
    for k,(key,title) in by.items():
        path=src/(key+'.png')
        im=picture(path,1780 if k==1 else 1024)
        if k==1:hero=im;continue
        t=html.escape(title,quote=True)
        figures.append(f'<img class="detail" alt="{t}" data-print="{k}" src="{im}"'+('' if k==15 else ' hidden')+'>')
    content=(ROOT/'src'/'guide.html.in').read_text(encoding='utf8')
    options={str(k):v[1] for k,v in by.items()}
    for word,value in [('CSS',(ROOT/'src'/'guide.css').read_text(encoding='utf8')),
                       ('JS',(ROOT/'src'/'guide.js').read_text(encoding='utf8')),
                       ('DATA',json.dumps([[q[2:]for q in entries],options],ensure_ascii=False)),
                       ('HERO',hero),('PINS',''.join(pins)),('TOC',''.join(toc)),('FIGURES',''.join(figures))]:
        content=content.replace('@@'+word+'@@',value)
    assert '@@' not in content and 'src="http' not in content
    target.parent.mkdir(parents=True,exist_ok=True)
    target.write_text(content,encoding='utf8')
    print('Lookbook',target.name,target.stat().st_size,'bytes',len(pins),'groups',len(by),'prints')
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--renders',type=Path,default=ROOT/'campus'/'renders')
    p.add_argument('--output',type=Path,default=ROOT/'Yizhi-Daylight-Lookbook.html')
    a=p.parse_args();make(a.renders,a.output)
