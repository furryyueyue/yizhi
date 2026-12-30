# 白檐之间 · 一职校园 R5 自然日光版

R5 沿用按示意图校正的整校构图，加入水泥路、路缘、切缝、树荫与路灯。门楼金字、教学楼砖红端墙、球场和玻璃的颜色参照白天实拍。先用分区看图核对相对位置，再用游戏或三维图集看立面。所有网页都可单独带走，图片、模型和脚本已内嵌。

## 怎么打开

| 要做的事 | 打开这个文件 | 第一步 |
| --- | --- | --- |
| 对照整校分区 | [Yizhi-Daylight-Lookbook.html](Yizhi-Daylight-Lookbook.html) | 点画面上的 01 至 19，近景旁的数字可换角度。右上角可隐藏编号。 |
| 在校园场景里玩 | [Yizhi-Daylight-Play.html](Yizhi-Daylight-Play.html) | 选「开始漫游」。按 V 换人称，按 F 从上方看全校，按 M 换取景点。 |
| 看实渲图和旋转模型 | [Yizhi-Daylight-Offline.html](Yizhi-Daylight-Offline.html) | 「校园整体」为整校。点「三维模型」后拖动旋转，滚轮或双指缩放。 |
| 修改整校和两间样板 | [Yizhi-Campus-R5.blend](campus/Yizhi-Campus-R5.blend) | 用 Blender 打开。场景 X 是整校，E 和 F 各自独立。 |
| 在其他三维软件中导入 | [Yizhi-Campus-R5.glb](campus/Yizhi-Campus-R5.glb) | 导入后选中整校根对象，使用“聚焦所选”查看。 |
| 查看单体和文字 | [Yizhi-Daylight.blend](models/Yizhi-Daylight.blend) | 用场景菜单选择 A 至 F。场景 0 是六件作品的同台陈列。 |

先解压 ZIP。若系统预览只显示源代码或空白页，把 HTML 保存到本机，用支持 JavaScript 的新版浏览器打开。三维部分还需要 WebGL 2 和 DecompressionStream。分区看图不依赖 WebGL。手机的系统文件预览器可能限制本地脚本、下载或全屏。

在离线图集里找 X35 可以近看路面。GLB 保留主要 PBR 色值，程序材质和光照以 Blender 工程及 Cycles 实渲为准。具体设置见 [材质和铺面](docs/Materials.md)。

## 先核对这几组

- 上半部为三座横排生活楼、两列四排宿舍及三座食堂。第三食堂位于图左，第一和第二食堂位于图右。
- 中段左三排与右双翼构成教学楼群。汽车练习场在 5 号楼下方，6、7 号楼转为斜向，再接商贸、经管和图书楼翼。
- 水岸和长岛位于图左。图右自上而下依次为篮球场、体育馆、田径场、排球和小足球场。
- 下方行政楼斜置。四座连排实训楼接近行政楼左下端，信息楼在广场另一侧。

这是按视觉关系创作的建筑外观模型。楼栋间距、底板、水岸、空地、运动场和游戏中的活动范围均采用美术比例。无现实导航、内部连通图、私人房间标注或安保资料。食堂与教室是通用虚构场景。建筑和铺面采用程序材质。项目不含参考原片、旧版校园模型、外部纹理图片或音乐。

## 图集和编辑指南

- [游戏操作图](docs/R5-Game.png) 并排展示电脑和触屏操作。[第一人称取景册](docs/R5-Album.png) 包含 [16 张网页相机原图](docs/photos/)，可以和 Blender 实渲对照。
- [游戏截图](docs/screens/) 里可以直接看 [电脑第三人称](docs/screens/third.png)、[触屏模拟横屏](docs/screens/phone-horizontal.png) 和 [竖屏](docs/screens/phone.png)。[分区网页截图](docs/guide/) 保留了电脑与模拟触屏的分区选择画面。
- [楼群对照长图](docs/R5-Key.png) 中的 01 至 19 和分区看图对应。图下方的 X 编号就是 PNG 文件名前缀。[白模与日光对照](docs/R5-Review.png) 用同一个相机显示 R4 与 R5。
- [整校选图](Yizhi-Daylight-Campus-Index.png) 对应 [36 张校园实渲图](campus/renders/)。[单体选图](Yizhi-Daylight-Index.png) 对应 [24 张建筑与室内实渲图](renders/)。
- [分区与取景](docs/Design.md) 记录建筑识别依据与调整。[操作说明](docs/Play.md) 包含触控、拍照和进度保存。
- [重建说明](docs/Rebuild.md) 包含依赖、从源码重建、修改后重导出与打包。[验证记录](docs/Verification.md) 说明已测范围与限制。
- [许可与来源](licenses/README.md) 列出第三方工具和字体。文件清单见 [SHA256SUMS.txt](checks/SHA256SUMS.txt)。

## 校验

在解压后的项目目录运行 `python src/release.py`。校验覆盖清单本身以外的全部随包文件。编辑前建议另存副本。
