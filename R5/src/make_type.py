"""Optional. Recreate the small type subsets used on signs and index captions.
Requires fontTools, plus Debian Noto CJK collections. Built subsets ship with the project.
"""
from pathlib import Path
import sys
from fontTools.ttLib import TTFont
from fontTools import subset

ROOT=Path(__file__).resolve().parents[1]
CJK=Path(sys.argv[1]) if len(sys.argv)>1 else Path('/usr/share/fonts/opentype/noto')
chars="""
ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789
· ，。／—-/+() [] : . &
一职白檐之间市职校门楼跨桥建筑外观研究雕塑展台
富强民主文明和谐自由平等公正法治爱国敬业诚信友善社会主义核心价值观
白廊教学庭院弧形楼百叶风雨操场心存高远乐膳坊
独立虚构示例室内食堂教室用餐窗口示意取餐回收餐具热菜面点米饭汤品果蔬茶水
黑板值日生今日习题几何练线描设计速写视图模型透平行
光影日常时间月年星期节课午后下早晚晨午一二三四五六七八九十
室体验展示系列样本冠层初夏南方校园走廊连廊中庭外墙侧字柱窗细部
非测绘通用体育馆综合图书廊柱弧楼教学楼跨楼外廊
"""
extra='志善信楼宿舍高职贤园洁思雅真巧和静悦珍膳坊滋生活配套机电二一信息烹饪汽车新能源产教融合中心号学商贸经管图书德修综合'
if '--captions' in sys.argv:
    CJK=Path('/usr/share/fonts/opentype/noto') if sys.argv[1]=='--captions' else CJK
    chars='行政楼教学体育场生活乐膳坊双院水岸图书实训校园外观研究 / 非测绘'
    from make_key import ZH
    chars+='0123456789  — /'+''.join(ZH)
    fontset=[('Sans','YZPlateGothic')]
elif '--campus' in sys.argv:
    CJK=Path('/usr/share/fonts/opentype/noto') if sys.argv[1]=='--campus' else CJK
    chars+=extra
    fontset=[('Sans','YZCampusGothic')]
else:fontset=[('Sans','YZStudyGothic'),('Serif','YZStudyMing')]
for fam,alias in fontset:
    font=TTFont(CJK/f'Noto{fam}CJK-Bold.ttc',fontNumber=2,recalcTimestamp=False)
    opts=subset.Options()
    opts.layout_features=[];opts.name_IDs=[0,1,2,3,4,5,6,13,14];opts.name_languages=[0x409]
    sub=subset.Subsetter(options=opts);sub.populate(text=chars); sub.subset(font)
    for rec in font['name'].names:
        if rec.nameID in (1,3,4,6): rec.string=alias.encode(rec.getEncoding())
    font['name'].setName(alias,1,3,1,0x409)
    font['name'].setName('Bold',2,3,1,0x409)
    cff=font['CFF '].cff
    cff.fontNames[0]=alias
    top=cff.topDictIndex[0]
    top.FullName=top.FamilyName=alias
    for i,fd in enumerate(top.FDArray):fd.FontName=alias+'-'+str(i)
    path=ROOT/'assets'/'type'/(alias+'.otf')
    font.save(path)
    print(path.name, len(TTFont(path).getBestCmap()))
