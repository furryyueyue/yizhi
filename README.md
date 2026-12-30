# 一职校园 · 白檐拾光

**R5 · 第五版 · 自然日光**　[下载漫游游戏](https://github.com/furryyueyue/yizhi/raw/refs/heads/main/downloads/Yizhi-R5-Play.zip) · [完整工程 ZIP](https://github.com/furryyueyue/yizhi/archive/refs/heads/main.zip) · [看整校选图](R5/Yizhi-Daylight-Campus-Index.png) · [工程目录](R5/)

![行政楼前的第三人称漫游画面](R5/docs/screens/third.png)

在日光下逛校园，沿树荫和水泥路穿过楼群，找到 48 架纸飞机。可以带着小檐合影，或切到第一人称单拍建筑。

## 离线体验

选一个 ZIP 下载，解压后用新版浏览器打开里面的 HTML。想直接玩，下载第一项就够了。三个网页都能离线运行。

| 下载 | 适合做什么 | 用法 |
| --- | --- | --- |
| [校园漫游 · 11.4 MB](https://github.com/furryyueyue/yizhi/raw/refs/heads/main/downloads/Yizhi-R5-Play.zip) | 跑跳、拍照、收集纸飞机 | 选「开始漫游」，用 V 换人称、M 选取景点、P 拍照 |
| [分区看图 · 4.2 MB](https://github.com/furryyueyue/yizhi/raw/refs/heads/main/downloads/Yizhi-R5-Lookbook.zip) | 核对 19 组建筑和场景 | 点选编号切换 36 张外景，不需要 WebGL |
| [三维图集 · 23.4 MB](https://github.com/furryyueyue/yizhi/raw/refs/heads/main/downloads/Yizhi-R5-Viewer.zip) | 查看 60 张图片和 8 个三维展示选项 | 切到「三维模型」，拖动旋转，用滚轮或双指缩放 |

电脑用 WASD 移动，按住 Shift 跑步，空格跳跃。触屏用左摇杆移动、右摇杆转动视角。三维画面需要 WebGL 2 和 DecompressionStream。触屏仅做过浏览器模拟测试。

[操作图](R5/docs/R5-Game.png) · [手机横屏画面](R5/docs/screens/phone-horizontal.png) · [第一人称取景册](R5/docs/R5-Album.png) · [存档和相册说明](R5/docs/Play.md)

## 编辑与重建

解压完整工程后，进入 `R5` 文件夹即可找到以下内容。也可单独下载[源码与依赖说明](https://github.com/furryyueyue/yizhi/raw/refs/heads/main/downloads/Yizhi-R5-Sources.zip)或[36 张截图与照片](https://github.com/furryyueyue/yizhi/raw/refs/heads/main/downloads/Yizhi-R5-Screens.zip)。[分包校验清单](https://github.com/furryyueyue/yizhi/blob/main/downloads/SHA256SUMS.txt)适用于以上五个小包。

| 分类 | 文件和目录 |
| --- | --- |
| 整校 | [可编辑 Blender 工程](R5/campus/Yizhi-Campus-R5.blend) · [整校 GLB](R5/campus/Yizhi-Campus-R5.glb) |
| 建筑和独立室内 | [单体 Blender 工程](R5/models/Yizhi-Daylight.blend) · [6 份分件 GLB](R5/models/individual/) · [单体合辑 GLB](R5/models/Yizhi-Daylight.glb) |
| 原创角色 | [小檐的模型与封面](R5/play/) |
| 实渲原图 | [36 张校园外景](R5/campus/renders/) · [24 张建筑与室内图](R5/renders/) · [楼群对照图](R5/docs/R5-Key.png) |
| 浏览器截图 | [游戏画面](R5/docs/screens/) · [分区网页](R5/docs/guide/) · [16 张游戏内照片](R5/docs/photos/) |
| 源码与依赖 | [构建脚本和网页源码](R5/src/) · [字体和铺面数据](R5/assets/) · [依赖清单](R5/requirements.txt) · [许可证](R5/licenses/) |
| 技术说明 | [设计依据](R5/docs/Design.md) · [材质与路面](R5/docs/Materials.md) · [重建步骤](R5/docs/Rebuild.md) · [验收记录](R5/docs/Verification.md) |

在 Blender 4.3.2 中打开整校工程，选择 X 看校园，E 和 F 是独立的食堂和教室样板。在 `R5` 目录运行 `python src/release.py` 可按[工程清单](R5/checks/SHA256SUMS.txt)校验文件。

场景按示意图和实拍观感创作，建筑间距、道路和游戏内的活动范围采用美术比例，不能用于现实定位或导航。室内样板为虚构设计。运行和重建 R5 都不依赖原始实拍素材。
