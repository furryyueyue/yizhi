# 编辑和重建

## 我想改一处模型

先解压，再将整个文件夹复制到另一处。在 Blender 4.3.2 里打开 `campus/Yizhi-Campus-R5.blend`。模型和题字随工程保存，无需联网、安装插件或启用自动运行脚本。为保留原件，修改时使用「另存为」。

- 整校为 X 场景。用小键盘 0 离开相机，选中构件后按小键盘小数点聚焦。大纲中 A 至 D 为重点外观，05 至 07 为教学、实训和生活楼群，08、09 为水岸和体育区，10 为汽车练习场，11 为水泥路、路灯和新增植栽。选中组的父级空物体可整体移动。
- 多处重复的部件共享网格。只改其中一件时，先点对象数据名称旁的用户数量创建独立副本。若同一网格含多排窗，在编辑模式悬停目标后按 L 可选连通部分。部分构件带可调倒角。
- 实体文字使用内嵌字体子集。要写入原来没有的汉字，先载入允许嵌入并含有这些字的字体，或扩展 `src/make_type.py` 的字符集。导出时文字和倒角被求值为网格。保留原始 BLEND，便于以后改字。
- E 与 F 为独立的食堂与教室样板，在顶栏场景菜单中切换。单体工程 `models/Yizhi-Daylight.blend` 还有 A 至 F 各自的展台和编号 0 的合影。角色见 `play/Xiaoyan.blend`，动作由网页端驱动各关节。
- 时间线中相邻相机标记相隔 18 帧。点标记所在帧后用 F12 试渲。切换纵横比时还需改渲染尺寸，整校 X01 为 3040 × 4282，X15 为 3240 × 1862，其他 X 镜头为 2560 × 1600。下方脚本可自动设置。

直接修改 BLEND 只影响这份文件。源码重建会按照脚本重新生成模型。若要同步调整取景册和碰撞范围，请保留随附的组名、父子关系与自定义属性，并同步修改布局脚本。游戏中的 E、F 来自单体工程的两份独立 GLB。

## 从空目录重建

以下命令在含 `src` 的项目根目录执行，以 Linux 的 Bash 为例。建议把输出放在项目旁一个尚未创建的目录。构建脚本会拒绝已有路径与项目子目录。正常重建只读 `src`、`assets`、`licenses` 和依赖清单，完全不依赖参考照片、现成三维成品或网络接口。

验证环境使用官方 Blender 4.3.2、CPython 3.12、Node.js 24、Pillow 13.0.0、fontTools 4.61.1、Playwright 1.62.0 与 Chromium 156。Blender 自带 Python 和 glTF 插件。普通重建网页和图集需要外部 Python 的 Pillow 支持 WebP。只做模型不需要 Pillow。随附字体已做子集，无需自行下载字体。浏览器检查和 Khronos 检查可独立运行。版本和许可见[依赖说明](../licenses/README.md)。

```bash
B="$(command -v blender)"
"$B" --version
python3 -m venv ../yizhi-env
source ../yizhi-env/bin/activate
python -m pip install -r requirements.txt
python -c "from PIL import features; assert features.check('webp')"
```

如果 Blender 不在 PATH，改用 `B="/安装位置/blender"`。只需安装核心依赖时，把安装命令改为 `python -m pip install Pillow==13.0.0`。使用 64 位小端环境。请按需要选择下列任意一种构建。命令会占用 CPU，建议先用试渲核对构图。

```bash
python src/rebuild.py --blender "$B" --out "../R5 模型" --models-only --threads 4
python src/rebuild.py --blender "$B" --out "../R5 试渲" --draft --threads 4
python src/rebuild.py --blender "$B" --out "../R5 新作" --threads 4
```

| 模式 | 产物 |
| --- | --- |
| `--models-only` | 3 个 BLEND、9 个 GLB、展场配置与模型检查报告 |
| `--draft` | 上述内容及 60 个 820 像素宽、4 采样的机位试片，角色封面，两张选图，楼群对照长图和 3 个网页 |
| 默认 | 按各机位的正式尺寸、采样上限完成整套构建 |

若系统不支持 OpenImageDenoise，加 `--no-denoise`。图像会保留更多噪点。默认线程数 0 表示自动选择。采样、降噪与浮点舍入会受硬件和版本影响。结构复核优先比较图组、对象变换、三角面数和相机，不要求不同机器生成逐字节相同的结果。

### 可选验证工具

使用本机现有 Chromium。把 `--browser-test` 和 `--chromium "/实际位置/chromium"` 附加到完整或试渲命令即可执行控件排版检查及三个页面的离线测试。系统安装可执行文件名为 `chromium` 且可在 PATH 找到时可以省略后一个参数。软件图形环境耗时会显著增加。

Khronos 检查需要先安装验证器并设置模块路径，再把 `--khronos` 加到构建命令中。只要系统能运行 Node.js，普通构建也会自动执行两次移动与收集测试。

```bash
npm install --prefix "../yizhi-validator" --no-audit --ignore-scripts --no-fund gltf-validator@2.0.0-dev.3.10
export NODE_PATH="$(cd ../yizhi-validator/node_modules && pwd)"
```

若要复核重建结果，可在交付版根目录执行 `python src/compare_rebuild.py "../R5 试渲" --output ../R5-compare.json`。两个目录均需有 Node.js 生成的移动测试结果。脚本逐份比对 9 个 GLB 的对象、材质和三角形位置，允许等价的面排列与 0.0001 个模型单位以内的浮点差异。重建若改过构图、取景、轮廓或标字，这项同版比较会失败。

还可以在含全部正式渲染的交付目录运行 `python src/compare_frames.py "../R5 试渲" --output ../R5-frame-matches.json`。脚本将 60 张正式图各自与另一个目录中 60 张低采样试渲按画面找最近匹配，再检查名称，便于找出镜头换位、漏更新或重图。比较用 80 × 50 色块，细部仍需放大查看。该工具使用 Python 3.11 以上版本和 Pillow。

要核对工程、字体与出图的对应关系，可在项目根目录运行 `python src/check_portability.py --blender "$B" --output ../R5-portability.json`。它会关闭脚本自动执行并逐一打开 3 份工程，核对内嵌字体与随附字体的哈希，检查 9 份 GLB 是否引用外部图像或缓冲文件，并把 PNG 元数据中的工程名、场景名、相机名和帧号逐项与 Blender 时间线比对。此项需要原始出图，重新压缩或去除元数据后的图片没有这些标记。它只检查已有文件，不保存模型。

## 修改后的局部更新

只在工作副本中执行。以下命令会更新副本中同名导出、渲染或网页。整校导出时会将渲染灯光、相机和摄影棚背景排除。E、F 不会合并进 X。

```bash
"$B" -b --factory-startup --disable-autoexec campus/Yizhi-Campus-R5.blend --python-exit-code 1 -P src/campus_export.py -- --check-only
"$B" -b --factory-startup --disable-autoexec campus/Yizhi-Campus-R5.blend --python-exit-code 1 -P src/campus_export.py
"$B" -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/campus_import.py
python src/check_groups.py --output checks/composition.json
python src/print_campus.py --blender "$B" --threads 4 --shots X01_Campus,X08_Gates,X23_South
```

选片脚本以逗号分隔机位名。省略 `--shots` 可重渲 36 张。只在模型、相机和质量设置均未改变且上次纯粹中断时使用 `--resume`，它只检查尺寸与 PNG 完整性。

```bash
"$B" -b --factory-startup --disable-autoexec models/Yizhi-Daylight.blend --python-exit-code 1 -P src/check_blend.py
"$B" -b --factory-startup --disable-autoexec models/Yizhi-Daylight.blend --python-exit-code 1 -P src/export_glb.py
"$B" -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/check_import.py
"$B" -b --factory-startup --disable-autoexec models/Yizhi-Daylight.blend --python-exit-code 1 -P src/render.py -- --shots 11_Dining,13_Classroom
```

更换单体后需单独更新整校源码中相同楼体。游戏封面如需重制，用 `"$B" -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/postcard.py`。完成所有受影响的画面后重新打包网页。没有旧压缩缓存也可以运行。

```bash
python src/make_index.py
python src/make_campus_index.py
python src/make_key.py
python src/make_guide.py
python src/pack_viewer.py
python src/pack_game.py
python src/check_daylight.py
python src/check_assets.py --require-font-tools
python src/check_portability.py --blender "$B"
node src/test_walk.cjs checks/motion.json
node src/test_visibility.cjs
node src/test_exhibit.cjs campus/exhibit.json checks/exhibit-motion.json
node src/validate.cjs
node src/validate.cjs models checks/khronos-extended.json --campus
python src/check_hud.py
python src/check_guide.py
python src/check_viewer.py
python src/check_game.py
```

如需对照远树级别，在项目根目录运行 `python src/check_trees.py --shots "../R5 树冠"`。它用同一台相机切换两种设置，对比湖边和生活区的浏览器截图。独立视野测试 `node src/test_visibility.cjs` 统计三种屏幕比例下的绘制量。它不测帧率。

如需逐个验证取景点的快门和相册顺序，可单独运行 `python src/check_spots.py --shots "../R5 快门"`。它按取景册顺序切换 16 幅场景，分别在第一人称拍摄 PNG，最后比较网页相册保留的 12 张。检查期间使用离线的 Chromium，纯软件绘制整校可能需要较长时间。

`test_visibility.cjs` 对游戏网页实际内嵌的外景和两个独立室内逐个测试。它对照包围盒的八个角点核对视野剔除，结果写入 `checks/visibility.json`。报告中的面数是提交给绘制接口的几何量，不能换算成真机帧率。

试渲目录检查资产时加 `--draft`。新版若改变了楼数、题字、网格结构、镜头或交互，需同步更新相应的验证规则。浏览器用的模型封装保留原始浮点坐标、法向和三角形索引。该封装针对此工程的静态 GLB，单个网格最多 65,536 个顶点，超出时拆分相应网格。

要制作 R4 与 R5 的对照页，可单独解压 R4 白模工程，以 `python src/make_review.py --white "../Yizhi-Campus-R4/campus/renders"` 读取五幅对应的白模 PNG。此步骤只用于排版对照页，重建 R5 的三维模型、日光实渲和网页都不需要 R4。

如需重新调整水泥路，先看 [材质和铺面](Materials.md)。普通重建含现成铺面数据，无需安装额外几何库。

## 代码索引

| 内容 | 入口 |
| --- | --- |
| 基本构件、分组、倒角和材质 | `studio.py`、`build.py`、`daylight.py`、`backdrop.py` |
| 水泥路、路灯、行道树 | `compose_ground.py`、`landscape_design.py`、`campus_paving.py`、`campus_boulevard.py` |
| 四个主外观与两个样板 | `gate.py`、`arcade.py`、`crescent.py`、`sport.py`、`dining.py`、`classroom.py` |
| 整校、楼群与公共空间 | `campus.py`、`campus_layout.py`、`campus_blocks.py`、`campus_park.py`、`campus_water.py`、`campus_sports.py`、`campus_practice.py` |
| 相机、图注、编号 | `plates.py`、`campus_plates.py`、`catalog.py`、`campus_book.py`、`make_guide.py`、`make_key.py`、`make_review.py` |
| 网页、角色与可玩逻辑 | `guide.*`、`viewer.*`、`orbit.*`、`play*`、`studio_gl.js`、`bake_sun.py`、`distance_trees.py`、`companion.py`、`campus_walk.js` |
| 字体子集 | `make_type.py`。输入两个 Noto CJK Bold TTC 所在目录，分别执行默认、`--campus` 和 `--captions` 三种调用。 |

## 游戏操作图和取景册

两幅附加长图使用游戏实际保存的 PNG。完整包内有原始截图，可以在副本中运行 `python src/make_play_sheets.py --screens docs/screens --photos docs/photos` 重新排版。制图使用完整的 Noto Sans CJK SC Bold 和 Noto Serif CJK SC Bold。默认在 Linux 系统字体目录读取，两份 TTC 的 SC 字面索引是 2。也可以用 `--sans` 和 `--serif` 指向本机相应的 SC 字体文件。日常打开与重建三维场景都不需要这些系统字体。

若网页有改动，建议在副本里重新生成浏览器测试记录及抓图。以下命令依次运行，完整测试在软件渲染环境中需要较长时间。

```bash
python src/check_game.py --shots ../game-screens
python src/check_guide.py --shots ../guide-screens
python src/check_spots.py --shots ../game-photos
python src/check_trees.py --shots ../game-trees
python src/make_play_sheets.py --screens ../game-screens --photos ../game-photos --collect
python src/collect_screens.py --game ../game-screens --guide ../guide-screens
```

请先在工作副本里保留旧的截图目录，移到副本之外后再收集。脚本会拒绝写入与当前测试记录不一致的同名截图。可以在完整项目根目录运行 `python src/collect_screens.py --build ../R5-shots.zip` 单独打包 11 张游戏画面、7 张分区截图、16 张相机原图和 2 张长图。它会检查两份网页及每张原始捕获的 SHA-256，再核对压缩包的 CRC 与文件内容。

## 归档和校验

发布脚本以项目内白名单收件，只用于含正式图、说明、许可证和全套验证报告的完整文件夹。源码重建目录只生成资产和代码，说明与审稿图需从交付版复制并按实际改动更新。首次打包时在副本根目录执行下列命令。目标 ZIP 必须尚不存在且在副本之外。校验请使用未加 `-O` 的 Python。

```bash
python src/release.py --build ../R5-new.zip
python src/release.py --check-zip ../R5-new.zip
python src/release.py
```

最后一条命令核对当前文件夹和 `checks/SHA256SUMS.txt`。原交付件未经修改时可直接运行。
