# 三体舰队 · 启航

**简体中文** · [English](README.en.md)　｜　[打开 27 艘舰艇演进图鉴 ↗](https://freefoxcm.github.io/trisolaris-departure/?lang=zh)

![00:27 · 三颗恒星、母星和归队中的舰艇](docs/cover.png)

> 三颗太阳。两百余轮文明。在我们的世界，没有人敢向孩子许诺，明天，太阳还会不会升起。

镜头从母舰的一盏舷灯出发，掠过归队的舰艇，退到能看清整支舰队的位置。第 120.24 秒，旁白说完「此去，再无归途」，第一批发动机点火。最后，镜头冲过舰阵，回头看一眼故乡。

这部非官方同人短片由 Mr.Lu 导演、制片。这里整理了 **B52 舰队工程、B55 连续运镜与 Rocket B 混音脚本、第三版片尾**。完整版长 200 秒，画幅 2580 × 1080，60 fps，共 12,000 帧。前 180 秒是正片，后 20 秒为十艘代表舰和制作名单。

**[下载 Blender 舰队工程](https://github.com/freefoxcm/trisolaris-departure/releases/download/v1.0.0/Keel-R11-B52.blend)** · [渲染用代理网格](https://github.com/freefoxcm/trisolaris-departure/releases/download/v1.0.0/proxies.zip) · [从零建模](modeling/INDEX.md) · [配音台本](voice/README.md) · [复现步骤](docs/build.md) · [素材授权](ASSETS.md)

用 Blender 5.2.3 打开 `Keel-R11-B52.blend` 就能看模型和 43 秒机械演示。想看舱门如何锁紧，可跳到第 2496 帧。三分钟正片的相机和舰群由 Python 驱动。仓库不分发带第三方音轨的成片。

## 舰艇演进图鉴

[在线浏览全部 27 艘舰艇](https://freefoxcm.github.io/trisolaris-departure/?lang=zh) · [旋转查看天权号 3D 模型](https://freefoxcm.github.io/trisolaris-departure/?lang=zh&ship=01&view=3d) · [HTML 源文件](docs/index.html)

按舰号或舰种选舰，在 R8、B48 和 B52 之间切换，也可以并排查看三版，或拖动分界线检查局部结构。下载仓库后，直接打开 `docs/index.html` 即可离线浏览。键盘左右键切舰，数字键 1、2、3 切换版本。

图鉴的 81 张全舰图用[渲染脚本](credits/portraits.py)的 `archive` 模式从三版 Blender 工程生成。27 组特写中，25 组对照 B48 至 B52 期间的改动，另两组对照 B52 同型舰不同的作业状态。可以从 [24 与 26 号的三号闸](https://freefoxcm.github.io/trisolaris-departure/?lang=zh&ship=24&view=detail)或 [25 与 27 号的 C08 舱门](https://freefoxcm.github.io/trisolaris-departure/?lang=zh&ship=25&view=detail)看起。

### 旋转查看 3D 舰体

选舰后点击 **3D**，网页会按需载入当前舰体。左键拖动旋转，滚轮以鼠标位置为中心缩放，右键拖动平移。点击「复位」回到初始视角。手机上单指旋转，双指缩放或平移。点击画布后也可以用方向键旋转，+ 和 − 缩放，0 复位。

27 艘舰艇各有独立的[网页模型](credits/web_models.py)，均取自 B52 工程第 2110 帧。使用支持 WebGL 2 和 gzip 解压的新版浏览器即可在线或离线查看。网页版简化了微小结构、材质和灯光，机械动画及完整着色请在 Blender 工程里查看。R8、B48 保留为渲染图。

### 十舰演进图

按 200 秒完整版的片尾顺序排列。**从左到右读同一舰号**。R8 和 B48 取自保留的历史 Blender 工程，按片尾视角重新渲染。B52 使用最终片尾的无字原图。每张图可点开看细节。各舰单独构图，不能据此比较舰长，光照、采样和材料也会影响观感。

| 舰号与片尾入点 | R8 · 联合编队 | B48 · 甲板与灯光 | B52 · 片尾定稿 |
|:--|:--:|:--:|:--:|
| [**20 行星轨道炮 · 天枢**](https://freefoxcm.github.io/trisolaris-departure/?lang=zh&ship=20) · [3D](https://freefoxcm.github.io/trisolaris-departure/?lang=zh&ship=20&view=3d)<br>03:00.000 | [![20 行星轨道炮 · 天枢 R8](docs/R8/20.png)](docs/R8/20.png) | [![20 行星轨道炮 · 天枢 B48](docs/B48/20.png)](docs/B48/20.png) | [![20 行星轨道炮 · 天枢 B52](credits/plates/20.png)](credits/plates/20.png) |
| [**06 侦察舰 · 影楔**](https://freefoxcm.github.io/trisolaris-departure/?lang=zh&ship=06) · [3D](https://freefoxcm.github.io/trisolaris-departure/?lang=zh&ship=06&view=3d)<br>03:02.150 | [![06 侦察舰 · 影楔 R8](docs/R8/06.png)](docs/R8/06.png) | [![06 侦察舰 · 影楔 B48](docs/B48/06.png)](docs/B48/06.png) | [![06 侦察舰 · 影楔 B52](credits/plates/06.png)](credits/plates/06.png) |
| [**14 护卫舰 · 赤鳐**](https://freefoxcm.github.io/trisolaris-departure/?lang=zh&ship=14) · [3D](https://freefoxcm.github.io/trisolaris-departure/?lang=zh&ship=14&view=3d)<br>03:04.283 | [![14 护卫舰 · 赤鳐 R8](docs/R8/14.png)](docs/R8/14.png) | [![14 护卫舰 · 赤鳐 B48](docs/B48/14.png)](docs/B48/14.png) | [![14 护卫舰 · 赤鳐 B52](credits/plates/14.png)](credits/plates/14.png) |
| [**10 补给舰 · 息壤**](https://freefoxcm.github.io/trisolaris-departure/?lang=zh&ship=10) · [3D](https://freefoxcm.github.io/trisolaris-departure/?lang=zh&ship=10&view=3d)<br>03:05.717 | [![10 补给舰 · 息壤 R8](docs/R8/10.png)](docs/R8/10.png) | [![10 补给舰 · 息壤 B48](docs/B48/10.png)](docs/B48/10.png) | [![10 补给舰 · 息壤 B52](credits/plates/10.png)](credits/plates/10.png) |
| [**27 通讯舰 · 白鹭**](https://freefoxcm.github.io/trisolaris-departure/?lang=zh&ship=27) · [3D](https://freefoxcm.github.io/trisolaris-departure/?lang=zh&ship=27&view=3d)<br>03:07.867 | [![27 通讯舰 · 白鹭 R8](docs/R8/27.png)](docs/R8/27.png) | [![27 通讯舰 · 白鹭 B48](docs/B48/27.png)](docs/B48/27.png) | [![27 通讯舰 · 白鹭 B52](credits/plates/27.png)](credits/plates/27.png) |
| [**22 攻击舰 · 星戟**](https://freefoxcm.github.io/trisolaris-departure/?lang=zh&ship=22) · [3D](https://freefoxcm.github.io/trisolaris-departure/?lang=zh&ship=22&view=3d)<br>03:09.300 | [![22 攻击舰 · 星戟 R8](docs/R8/22.png)](docs/R8/22.png) | [![22 攻击舰 · 星戟 B48](docs/B48/22.png)](docs/B48/22.png) | [![22 攻击舰 · 星戟 B52](credits/plates/22.png)](credits/plates/22.png) |
| [**15 攻击舰 · 开阳**](https://freefoxcm.github.io/trisolaris-departure/?lang=zh&ship=15) · [3D](https://freefoxcm.github.io/trisolaris-departure/?lang=zh&ship=15&view=3d)<br>03:11.433 | [![15 攻击舰 · 开阳 R8](docs/R8/15.png)](docs/R8/15.png) | [![15 攻击舰 · 开阳 B48](docs/B48/15.png)](docs/B48/15.png) | [![15 攻击舰 · 开阳 B52](credits/plates/15.png)](credits/plates/15.png) |
| [**08 攻击舰 · 烬脊**](https://freefoxcm.github.io/trisolaris-departure/?lang=zh&ship=08) · [3D](https://freefoxcm.github.io/trisolaris-departure/?lang=zh&ship=08&view=3d)<br>03:13.583 | [![08 攻击舰 · 烬脊 R8](docs/R8/08.png)](docs/R8/08.png) | [![08 攻击舰 · 烬脊 B48](docs/B48/08.png)](docs/B48/08.png) | [![08 攻击舰 · 烬脊 B52](credits/plates/08.png)](credits/plates/08.png) |
| [**24 战列舰 · 天璇**](https://freefoxcm.github.io/trisolaris-departure/?lang=zh&ship=24) · [3D](https://freefoxcm.github.io/trisolaris-departure/?lang=zh&ship=24&view=3d)<br>03:15.017 | [![24 战列舰 · 天璇 R8](docs/R8/24.png)](docs/R8/24.png) | [![24 战列舰 · 天璇 B48](docs/B48/24.png)](docs/B48/24.png) | [![24 战列舰 · 天璇 B52](credits/plates/24.png)](credits/plates/24.png) |
| [**01 母舰 · 天权**](https://freefoxcm.github.io/trisolaris-departure/?lang=zh&ship=01) · [3D](https://freefoxcm.github.io/trisolaris-departure/?lang=zh&ship=01&view=3d)<br>03:17.167 | [![01 母舰 · 天权 R8](docs/R8/01.png)](docs/R8/01.png) | [![01 母舰 · 天权 B48](docs/B48/01.png)](docs/B48/01.png) | [![01 母舰 · 天权 B52](credits/plates/01.png)](credits/plates/01.png) |

[舰名表](fleet.json)是片尾标签的数据源。每条记录包含舰号、舰种、定稿舰名、英文舰种、Blender 对象和相对片尾的起始帧。保留英文对象 ID，方便脚本定位。**补给舰选用的是 10 号双储罐舰体**。舰名以 20 秒片尾定稿为准。其余 17 艘按同型代表舰和舰号索引。例如「02 赤鳐型」表示它与 14 号同型，片尾署名「护卫舰 · 赤鳐」的是 14 号。

### 看图时可以留意什么

| 舰体 | 从早期轮廓到定稿的变化 |
|---|---|
| 20 天枢 | 以双叉长梁和大环阵识别。B49 把灯具接回双梁支座，降低环形光带亮度，让分段结构露出来。 |
| 06 影楔 | 保留短楔形舰身和红色弧带。B50 把双喷口拆出法兰、内衬和隔梁，留下传感器检修口。B51 增加了掠过机位。 |
| 14 赤鳐 | 宽翼前缘保留红白带，逐步减淡斑点，加入可动百叶。B52 第 2161–2340 帧可见两列共 18 片百叶错开开启。 |
| 10 息壤 | B46 突出成对储罐、罐端法兰和裸露管路。B50 把磨损集中在罐箍接触带、锁杆和挂点。 |
| 27 白鹭 | 双桅和开口环阵形成竖向剪影。B49 收回脐带缆并增加主桅散热翼。B52 给 C08 舱门安排合拢、六只压爪闭锁、警示灯熄灭的顺序。 |
| 22 星戟 | 观察三叉之间的负空间。后期调整翼根与中腹的背光反射，拉开三支结构的明暗层次。 |
| 15 开阳 | 两侧宽舱由横梁相连。后期重点在横梁、接线井以及不同区域的翻修痕迹。 |
| 08 烬脊 | 长楔艏和橙色肩甲保留到片尾。肩部增加热变色，B52 第 2041–2160 帧可看四束喷流依次升功率。 |
| 24 天璇 | 低舰桥和金色纵线突出修长比例。R9 先等比缩小 30%，R10 随母舰改艏再等比缩小约 6.8%，保留了作业中的舱区。 |
| 01 天权 | R8 的尖艏在 R10 改成平头双叉甲板。B47–48 增加尾部双层弧形甲板和错相导光。B52 检修探头能绕过撑杆折回原位。 |

## 从空场景重建舰队

[逐步依赖表与源码](modeling/INDEX.md) · [构建器](modeling/build.py) · [版本定义](modeling/plan.py) · [逐舰校验](modeling/source/check_final.py)

从空场景开始，只需要本仓库的源码、参数表和舰名表。**无需先下载 Release、代理网格或历史 `.blend`。** 想先改一艘舰的轮廓，可以跑到 `attack5` 就停。想得到片尾定稿的 27 艘舰，运行到 `verify`。B52 是模型定稿，B55 负责正片渲染。

### 第一次运行

以下命令在仓库根目录的 Windows PowerShell 中执行。实测使用 Python 3.12 和 Blender 5.2.3 LTS，请按本机安装位置修改 `BLENDER`。Blender 自带 `bpy`、`bmesh` 和 NumPy。外部 Python 用[这些依赖](requirements.txt)处理网格、纹理和截面数据。B39 烘焙需要能创建 OpenGL 3.3 上下文的图形驱动。历史脚本保留 CUDA / OptiX 设置，测试机使用 NVIDIA 显卡。完整构建建议预留 15 GB 空间。

```powershell
python -m venv .venv
$py = ".\.venv\Scripts\python.exe"
& $py -m pip install -r requirements.txt
$env:BLENDER = "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"
& $py -X utf8 modeling/build.py --plan verify
& $py -X utf8 modeling/build.py attack5
& $py -X utf8 modeling/build.py --resume verify
```

1. `--plan verify` 只打印顺序。`attack5` 从空场景生成三型六艘攻击舰，打开 `work/modeling/Triad-R5/Triad-R5.blend` 即可检查。若跳过试建，最后一行去掉 `--resume`。
2. `--resume verify` 在同一工作目录补齐前置步骤，生成 `work/modeling/Keel-R11-B52.blend` 和 `rebuild-report.json`。若只想看某一版，把 `verify` 换成 `R3`、`R8`、`R11` 或 `B48`。每步的相对输出路径见依赖表。
3. 失败时查看 `work/modeling/.built/步骤名.log`，解决环境问题后用 `--resume` 继续。构建器把源码复制到工作区，每个 Blender 步骤用独立进程执行。续跑只检查完成标记和输出，不跟踪源码变化。修改参数或脚本后，用 `--out work/test-02` 指向新目录重新构建。

### 版本为何分叉，又在哪里合并

| 目标 | 输入与执行顺序 | 这一版做了什么 |
|---|---|---|
| R1 → R2 → R3 | 空场景分别生成 `KE`、`JL`、`LF` → 合并并本地化 → 读取 `positions-HM.json` 排阵 → 更新侦察舰 | KE 提供基础舰队，JL 提供护卫舰，LF 按装配脚本的旧名 LH 接入。R3 更新 06、07，给攻击舰腾出位置，保留 17 艘。 |
| R4 / R5 → R6 | R3 + `attack4` → R4。**R3 + `attack5` → R5** → R6 | 两版各自装入六艘攻击舰。R4 供历史对照，R5 直接接 R3。R6 把推进效果装进 23 艘舰的场景。 |
| 01 天权 | R3 → `mother` → `aft` → `open` → `cut` → `hangar` → `deck` → `wells` → `triple` → `keel` → `arc` | 上层建筑后移，腾出前甲板，切出机库、三座升降井，再放样舰艏。R7 用弧艏。`keel` 与 `arc` 一起生成 `flat`，供 R10 换艏，再由 `dawn` 重建 R11 母舰。 |
| 24 天璇 / 27 白鹭 | `mother` → `vigil` → `pass11` → `pass18`。R3 → `relay` → 本地化 → `relay4` → 本地化 → `pulse` | 战列舰的 Pass12–17 是从 Pass11 分出的试验。通讯舰原用 08 号，合编改为 25，R8 再配对出 27。Relay08 目录中的 R4 与攻击舰 R4 各自独立。 |
| R7 → R8 → R9 → R10 | 分别扫描 `R6`、`arc`、`pass18`、`pulse` → `stage7` → R7 → 测量 → R8 → 校验 → R9 → 校验并接入 `flat` | R7 合成 25 艘。R8 将 24、25 配对为 26、27。R9 校验运镜并将战列舰缩小 30%。R10 换平头双叉母舰，战列舰再缩小约 6.8%。 |
| R11 | R10 + `dawn` → `metric` → 采样安装面和喷口 → `polish1` 至 `polish5` 逐级叠加 → 交付 | 统一米制坐标与运动参考系，逐步加入甲板设备、灯光、喷流、磨损和相机。此处的 R01–R05 文件是 R11 的内部步骤。 |
| B36–B39 → B46 | R11 → 提取舷灯网格 → B36 几何 → B37 法线。结合表面颗粒、B38 着色器和图集烘焙 → 合并并精修 B39 → `probe` → B46 | 打包六张贴图，同时保留 B39 母舰单舰分支。B46 给 09、10、18、19 分配不同货载，10 号息壤使用双储罐。独立展示场景使用纯色背景，省去原星空图。 |
| B47 → B48 → B49 → B50 | 扫描 B46 全舰队和 `solo39` 单舰 → `ribs` → `solo47` → 装回 B46 → 依次升级 | 根据截面构造尾部双层弧形甲板，嵌入导光件，修正灯座、环阵和舱门，再按舰体分别处理喷口、接缝与磨损。 |
| B51 → B52 → `final` → `verify` | B50 → 推进与镜头 → 机械动作 → [片尾命名](modeling/source/credit_names.py) → 重新打开工程校验 | 检修臂收回、气闸闭锁、百叶错相开启。最后按 [fleet.json](fleet.json) 写入十艘代表舰的定稿名，其他舰保留舰号。早期代码仍用当时的检索名。 |

### 动手改一个截面

以 [攻击舰放样表](modeling/source/Triad-R5/layout.py) 为例，`hulls` 把主船体、肩甲、舰桥拆成沿纵轴排列的截面。每行依次给出纵向位置、半宽、顶部高度、底部高度和可选横向偏移，单位为米。试着把第一组 `Core` 的 `(-41,29,15,-17)` 改成 `(-41,31,15,-17)`，这一截面总宽会增加 4 米。用 `& $py -X utf8 modeling/build.py --out work/wider attack5` 单独生成新版。

[几何工具](modeling/source/Triad-R5/forge.py)连接截面、封端并倒角，[装甲](modeling/source/Triad-R5/plates.py)和[装配脚本](modeling/source/Triad-R5/yard.py)加上分块、梁和设备，[表面](modeling/source/Triad-R5/surface.py)负责材质，[接触检查](modeling/source/Triad-R5/contact.py)用于排查悬空与穿插。改宽后先查看肩甲和梁的交界，再决定是否合入 R5。08/17、15/16、22/23 分别对应烬脊、开阳、星戟三型。

**如何判断复现成功**　`verify` 会重新打开模型，检查外链、六张内嵌贴图、2,580 帧时间线及抽样帧的相机，并逐舰比对 [v1.0.0 基准](modeling/expected.json)。本次重建的 27 艘舰艇在对象名、舰种、舰名、网格数、顶点数和面数上全部吻合，共 7,646,311 个多边形。校验不比较每个顶点的坐标、渲染像素或文件哈希。改版时可停在 `final`，保留自己的设计差异。

## 从一艘舰到一支舰队

### 1　先确定轮廓，再检查尺度

R7 汇入三种攻击舰、战列舰、通讯舰和母舰。R8 让 01 号居中，另外 26 艘组成 13 对。单舰图适合判断轮廓，编队视角才看得出谁挡住了谁。R10 的平头双叉甲板缩短了母舰，因此两艘战列舰也同步缩短。R11 将场景转成米制，并让镜头和舰队共用运动参考系。

**工程有 27 艘，正片的一组编队有 25 个位置。** [编队表](Voyage180/tier25/flight.py)会复用部分舰体，再由运动脚本计算 256 组位置，最多得到 6,400 个候选实例。渲染器按相机视野取舍。片尾展示的 27 号白鹭与正片编队中调用的同型 25 号是两个对象。

### 2　让细节经得起近看

B39 把材质和舷灯装回母舰。B46 分开四艘补给舰的货运任务。B47–48 沿甲板外弧铺设导光件。B49–50 逐处排查悬空灯座、管线相交和重复磨损。B51 加入推进功率控制。到 B52，舱门、检修臂和散热百叶有了自己的动作时序。

[机械臂](Mother01/B52/arm.py) · [气闸](Mother01/B52/airlock.py) · [散热机构](Mother01/B52/thermal.py) · [灯光与推进](Mother01/B52/systems.py)

### 3　把运镜接到台词上

[时间映射](Voyage180/B41-voice/home-light/cueclock.py)把影片秒数换算为场景时间。[B42–44 的运镜](Voyage180/voyage44/rail.py)在前段安排各舰沿不同航道减速入列。第 46 秒到第 63 秒，三颗恒星逐渐落到行星背后，「最后的故乡」留在画面中。点火后，镜头加速追赶，穿越补给舰，掠过行星轨道炮，最后超越母舰。

![02:13 · 各编队按次序点火，喷流勾勒出舰阵纵深](docs/departure.png)

### 4　把连续运动拆成可续渲的任务

[图层生成器](Voyage180/voyage55/layers.py)用 ModernGL 计算星空、行星遮挡与喷流，保存相机、姿态和舰位。[分档脚本](Voyage180/voyage55/planner.py)按每秒内最大的投影尺寸选择五档精度。[Cycles 渲染器](Voyage180/voyage55/render.py)使用近景原模型、远景代理和 AgX，最后合成背景与喷流。B55 每三秒共用一个 Blender 进程，连续秒之间保留可复用的实例。

[360 帧对照记录](Voyage180/voyage55/B55-runs.csv)里，六个一秒样本由 B54 的 520.07 秒降至 B55 的 478.81 秒，节省约 7.93%。这组样本只测了一轮，不能直接推算整片耗时。B56 是后续环阵实验，200 秒定稿采用 B55。

### 5　先听停顿，再锁定点火

[六段录音台本](voice/README.md)保留表演提示。[39 句时间表](voice/cues.csv)把字幕显示和配音窗口分列。首轮逐字对齐，第二轮补录「只愿这只舰队」，第三轮重剪誓词和句内停顿。第 39 句字幕结束于 02:00.240。Rocket B 在这一刻接入点火声，到 136 秒前交回连续推进声。

[录音适配](voice/record.py) · [补录剪辑](voice/pickups.py) · [引擎与混音](voice/soundtrack.py) · [Rocket B](voice/rocket.py) · [中文字幕](Voyage180/voyage55/B55.zh.srt) · [ASS 样式](Voyage180/voyage55/B55.ass) · [正片章节](Voyage180/voyage55/chapters.txt)

![02:50 · 镜头在舰队前方回望母星](docs/return.png)

### 6　片尾按音乐切舰

正片在 178.25 秒开始淡出，179.5 秒到 180 秒留黑。片尾最初只有 15 秒，最终改为 20 秒。十张舰图按 24 拍安排切换，最后一个长音留给天权和特别鸣谢。[片尾脚本](credits/finish.py)沿用正片前 10,679 帧，重编包含过渡的 1,321 帧，合成 22 个章节。

## 制作名单与未随仓库发布的资源

> 外部资源和参考均通过 AI 自行搜索获得。如有侵权，请告知，我会立即删除。

导演、制片为 Mr.Lu。片尾署名中，Astra 6.3 参与策划、建模、渲染、剪辑、声音、台词和原画，DeepSeek v4.1-Flash 参与台词。建模与渲染使用 Blender 5.2.3。特别鸣谢 [**@阿刁不会飞**](https://github.com/Mr-Diaolvyu)。

| 用途 | 原版使用的资源 |
|---|---|
| 配乐 | @万伟康music 的一人乐队摇滚版《太空电梯》《开启新征程》 |
| 旁白与音效 | ElevenLabs，旁白音色 **Sage Soothing & Gentle**，另有火箭点火音效 |
| 片名 | 思源黑体 Source Han Sans SC（SourceHanSansSC-VF.ttf）、yuweij（yuweij.ttf）、Bebas Neue（BebasNeue-Regular.ttf） |
| 正片字幕 | 微软雅黑 Microsoft YaHei |
| 片尾 | 思源黑体、Segoe UI、Bebas Neue。公开脚本缺少原字体时会尝试本机微软雅黑和 Arial。 |

**上表只列出处。** 仓库与 Release 均不含音乐、字体文件、音色包、合成录音、第三方音效、原混音或成片。脚本可读取你有权使用的本地替代素材，详见[复现步骤](docs/build.md)。重新配音或换曲后，请同步更新片尾署名。

## 许可

代码与着色器采用 [MIT](LICENSE)。作者拥有权利的原创模型、贴图、渲染图和文案采用 [CC BY 4.0](ASSETS.md)，请署名 **Mr.Lu（freefoxcm）** 并注明修改。原作、引用和第三方资源不在上述授权范围内。
