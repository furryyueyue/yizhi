# 文件来源与依赖

## 随项目提供

建筑、角色、道具、相机、脚本和网页为本项目创作。校名和可辨认的外墙题字用于表现原场景。本文未对学校名称、标识、参考照片或其他第三方内容授予额外权利。下列软件与字体各自适用上游许可。需要再分发字体时请同时保留版权声明和 OFL 文本。

| 文件 | 原字体 | 用途 |
| --- | --- | --- |
| `YZStudyGothic.otf` | Noto Sans CJK SC Bold 2.004 | 建筑字与选图 |
| `YZStudyMing.otf` | Noto Serif CJK SC Bold 2.003 | 题字与标题 |
| `YZCampusGothic.otf` | Noto Sans CJK SC Bold 2.004 | 整校新增楼名 |
| `YZPlateGothic.otf` | Noto Sans CJK SC Bold 2.004 | 整校选图栏目及楼群对照长图 |

上述四份子集均从 [Noto CJK](https://github.com/notofonts/noto-cjk) 的简体中文面截取字形、去除部分排版特性并改名，由 [SIL Open Font License 1.1](OFL-1.1.txt) 许可。三个 Sans 子集的版权为 © 2014–2021 Adobe，Serif 子集为 © 2017–2024 Adobe，原项目还包括 Google 等贡献者。文件在 `assets/type`，三维标字所用字体另嵌入相应的 BLEND。网页正文使用系统字体。可查看 `src/make_type.py` 了解修改方式。

## 独立安装的工具

工程不分发 Blender、Python、Node.js、Chromium 或它们的安装包。用于构建和测试的工具如下。打开已有网页无需安装下表的软件包，三维部分需要支持 WebGL 2 和 DecompressionStream 的现代浏览器。

| 工具 | 版本和来源 | 相关许可 |
| --- | --- | --- |
| Blender，含 Cycles 与自带 glTF 插件 | [4.3.2](https://download.blender.org/release/Blender4.3/)，Linux x64，构建号 32f5fdce0a0a | [许可说明](https://www.blender.org/about/license/)，[GPL v3](GPL-3.0-or-later.txt) |
| CPython | [3.12.14](https://www.python.org/downloads/) | [PSF](https://docs.python.org/3/license.html) |
| Pillow | [13.0.0](https://pypi.org/project/pillow/13.0.0/) | [MIT-CMU](Pillow-LICENSE.txt) |
| fontTools | [4.61.1](https://pypi.org/project/fonttools/4.61.1/) | [MIT](fonttools-LICENSE.txt) 和[外部组件](fonttools-LICENSE.external.txt) |
| Node.js | [24.22.3](https://nodejs.org/) | [Node.js LICENSE](https://github.com/nodejs/node/blob/v24.22.3/LICENSE) |
| Khronos glTF Validator | [2.0.0-dev.3.10](https://github.com/KhronosGroup/glTF-Validator) | [Apache 2.0](Apache-2.0.txt) 和[依赖说明](gltf-validator-NOTICES.txt) |
| Playwright Python | [1.62.0](https://pypi.org/project/playwright/1.62.0/) | [Apache 2.0](playwright-LICENSE.txt) |
| Chromium | [156.0.8078.79](https://www.chromium.org/) | [Chromium LICENSE](https://chromium.googlesource.com/chromium/src/+/main/LICENSE) 及浏览器随附的组件许可 |

本次 Blender 安装包为 `blender-4.3.2-linux-x64.tar.xz`。来自 [Clarkson 开源镜像](https://mirror.clarkson.edu/blender/release/Blender4.3/)，SHA-256 为 `4da1c956673c0485e63054e563ee69198cc8f80d8157dd7592dffc8a6a5592e6`。使用其他平台请查询对应安装包的校验值。

## 仅重新切分艺术铺面时使用

- [Shapely 2.1.2](https://pypi.org/project/shapely/2.1.2/) 及其所用的 [GEOS 3.13.1](https://libgeos.org/) 分别见 [Shapely 许可](Shapely-LICENSE.txt) 和 [GEOS 许可](GEOS-LICENSE.txt)。
- [NumPy 2.3.5](https://pypi.org/project/numpy/2.3.5/) 的许可与组件说明见 [NumPy 许可](NumPy-LICENSE.txt)。
- 工程提供作者设计的铺面数据和生成程序，不随包分发上述软件的可执行文件。浏览器不动态加载这些库。

## 创作依据

- 经授权查看的项目实拍与短片用于提取立面轮廓、挑檐、柱窗比例和可辨认的文字。用户提供的示意图用于比对组团和大致朝向。素材原件、截帧、地图图像与私人标记均未打入工程。
- 参考[分阶段构形方法](https://github.com/Newzil-git/3DWorldBuilding.skill/tree/240120d55bd13ca9ff3fbf4131267024ace1b3d8)和[多角度核对方法](https://github.com/laowang-wy/adai-sketchup-skill-mcp/tree/15ddf80806d7cbc293500894d4e6f527aacf5347)，借鉴王温特教程中先低成本出图、逐级复核的做法。没有安装 SketchUp 插件或把这些仓库的脚本打入项目。
- [用户举例的校园漫游项目](https://github.com/Tiontec/ErZhongModeling)用于理解交互需求。网页的 WebGL 绘制、移动、收集、触屏、拍照和角色均独立实现。未使用参考游戏的代码、音乐或美术资产。
- 室内样板参考[通用教学家具资料](https://www.hngm.edu.cn/__local/F/41/59/EDDE82240430E331F9CDE3B63AE_601081D9_5D661A.pdf#page=21)与[餐桌类产品示例](https://www.shideco.com/h-por-38.html?_jcp=5_38&groupId=38)。两间室内的布置为独立创作。
