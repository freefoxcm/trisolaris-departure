# 从源文件到画面

以下命令在仓库根目录的 Windows PowerShell 中执行。只读 [台本](../voice/README.md)、改字幕或看舰体演进图，无需下载渲染资源。

## 只看模型

从 [v1.0.0](https://github.com/freefoxcm/trisolaris-departure/releases/tag/v1.0.0) 下载 `Keel-R11-B52.blend`，用 Blender 5.2.3 LTS 打开。此文件内有 27 个舰体根对象、6 张内嵌贴图、相机、驱动和 2,580 帧的演示时间线。按小键盘 0 进入相机视图。用 [舰名表](../fleet.json) 的 `object` 在大纲视图定位，选中后查看自定义属性中的「舰号」「舰种」「舰名」。

| 要看什么 | 帧号或入口 |
|---|---|
| 母舰甲板与编队 | 1–1800 帧，切换到渲染视图可看导光件 |
| 护卫舰和侦察舰掠过 | 1801–2040 帧 |
| 烬脊的喷流、赤鳐的散热片、白鹭的舱门 | 2041–2580 帧 |
| 机械结构如何生成 | [B52 建模代码](../Mother01/B52)中的 build.py 记录从 B51 到 B52 的增量操作。可用[构建器](../modeling/build.py)从空场景生成 B51，再运行 B52。勿在成品上重复执行。 |

## 从空场景生成历史版本

见[中文建模教程](../README.md#从空场景重建舰队)和[逐步依赖表](../modeling/INDEX.md)。安装下文的 Python 依赖并设置 `BLENDER` 后，在新工作区运行 `python -X utf8 modeling/build.py verify`。可以跳过 Release 下载、FFmpeg 和配音步骤。产物在 `work/modeling/`。指定 `B51` 可停在机械动画之前，随后运行 `python -X utf8 modeling/build.py --resume verify` 继续到片尾命名和校验。

这里的 `check.py --models` 按发布文件的哈希核对下载。自行重建的工程请用 `verify` 比对逐舰统计，保留在独立工作区。下文正片渲染示例使用 Release 附件。

## 验证下载和环境

Git 保存代码、图像、网页模型、文字、机位和校验清单。要渲染正片，把两个 Release 附件放在 `models/` 下。可以手动下载，也可以用 GitHub CLI。代理包含 130 份深度网格和 104 份远景网格。

```powershell
gh release download v1.0.0 --dir models --skip-existing -p "Keel-R11-B52.blend" -p "proxies.zip"
Expand-Archive -LiteralPath models/proxies.zip -DestinationPath models -Force
python -X utf8 check.py --models
```

校验脚本使用 Python 3.11 以上标准库。只检查源码、十舰图、时间码及 39 句字幕可运行 `python -X utf8 check.py`。校验值见 [SHA256SUMS](../models/SHA256SUMS)。

制作环境为 Windows、Python 3.12、Blender 5.2.3 LTS、NVIDIA OptiX 和 FFmpeg。正片需要能创建 OpenGL 3.3 上下文的图形环境、支持 OptiX 的 NVIDIA 显卡和 `nvidia-smi`。FFmpeg 需包含 ffprobe、libx264、AAC 编码器和 libass 字幕滤镜。Blender 的内置 Python 负责执行 bpy 脚本。

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
$env:BLENDER = "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"
& $env:BLENDER --version
ffmpeg -version
ffprobe -version
nvidia-smi
```

若 Blender 已在 PATH 中可略过路径设置。安装位置不同时按实际路径修改。为避免把本地素材带入 Git，请放在 `local/` 目录。默认输出均放在 `work/`。

## 重新导出图鉴中的 3D 模型

查看网页模型无需安装 Blender。直接打开 [index.html](index.html)，选择任一舰号后点击「3D」。为便于离线使用，每个文件都以脚本形式封装了压缩网格，放在 `docs/models/`。编号与 `positions-R10.json` 的顺序一致。

以下命令在仓库根目录执行，使用前文的 Blender 路径和下载的 B52 工程。按需指定两位数舰号，去掉末尾的 `01 14` 可重建全部 27 艘。命令会覆盖对应的网页模型。

```powershell
& $env:BLENDER -b --factory-startup --disable-autoexec models/Keel-R11-B52.blend --python-exit-code 1 -P credits/web_models.py -- 01 14
python -X utf8 check.py
```

[导出脚本](../credits/web_models.py)读取 B52 第 2110 帧的几何体，合并网格内距离很近的顶点，将三角形的颜色和发光标记一起压缩。[浏览器查看器](orbit.js)按舰号加载模型，用 WebGL 2 绘制光照和阴影。网页版不含音轨、字体文件、机械动画和完整的程序化着色节点。

## 先试一帧

```powershell
python -X utf8 -B Voyage180/voyage55/run.py --series demo --no-warm --frames 1 153
```

打开 `work/B55/demo/f09180.png`。输入为影片的第 153 秒，文件编号从 0 开始。即使只出一帧，仍会计算整秒 60 组相机和舰位，用于细节分档和运动模糊。每秒临时背景和尾焰约占 2 GB，分组结束后自动释放。首次运行会编译着色器。

只重渲某艘舰的片尾图可以执行下行。无需代理包。草稿保存在 `work/portraits-draft/`，将 draft 换成 final 可在 `work/portraits/` 输出正式图。省略末尾的 10 可渲染全部十艘。

```powershell
& $env:BLENDER -b models/Keel-R11-B52.blend --python-exit-code 1 -P credits/portraits.py -- draft 10
```

## 台词、配音和音效

编辑 [cues.csv](../voice/cues.csv) 后运行以下命令同步 SRT 和 ASS。保留 39 个字幕槽位，时间以秒计。字幕用百分之一秒精度，配音剪辑窗口用毫秒精度。配音起止点必须落在本句字幕内。台本文档保留了制作时的分段和表演提示，改词时请一并更新。

```powershell
python -X utf8 Voyage180/voyage55/finish.py --captions
python -X utf8 check.py
```

可用自己的旁白替代原配音。将 39 条单句录音按 `01.wav` 至 `39.wav` 放入 `local/lines/`，运行 `python -X utf8 voice/record.py`。脚本用 FFmpeg 转为 48 kHz 单声道，适配语速、响度和句尾淡出，生成 180 秒的 `work/audio/voice.wav`。另一个入口 [pickups.py](../voice/pickups.py) 记录原版整段录音的切分和补录方式，依赖未发布的原始录音与特定停顿，普通重录不需要运行它。[逐字时间](../voice/alignment.json)只保留文本和时序等剪辑数据。

| 可选本地输入 | 约定 |
|---|---|
| `local/music.wav` | 180 秒配乐，已按镜头对齐。适合在 120.24 秒安排重拍 |
| `local/ambience.wav`、`local/chase.wav` | 各 180 秒的环境声和追赶段引擎声，后者从 136 秒开始混入 |
| `local/rocket.mp3` | Rocket B 可选。使用带起音和连续推力的短音效，建议 2–4 秒，前 1.1 秒须有持续声音 |
| `local/outro.wav` | 20 秒片尾，已剪好速度和起点。原曲按 86 BPM、约 0.976 倍速设计，第 24 拍切到天权。缺省时片尾静音 |
| `local/fonts/` | 可自行提供 SourceHanSansSC-VF.ttf、BebasNeue-Regular.ttf 和 yuweij.ttf。正片字幕使用系统微软雅黑，片尾英文使用 Segoe UI。替代字体会改变字宽和布局 |

```powershell
python -X utf8 voice/soundtrack.py
# 仅在有自己的点火音效时运行下一行
python -X utf8 voice/rocket.py
```

第一条命令会计算舰艇掠过的距离、左右声像和点火包络。没有旁白或音乐时仍能生成程序引擎声。第二条命令把短音效延长到 120.24–136 秒，最后 0.4 秒交叉淡化。编码器优先使用 `B55-Rocket-B-Mix`，若切回普通版，请先将它的 WAV、M4A 两个输出移出 `work/audio/`。更换配乐、配音或参与者后，请相应修改 [credits.py](../credits/credits.py) 中的原版署名。

## 渲染与合成

原制作的 10,800 张正片 PNG 合计约 33.85 GB，另有临时图层、缓存和编码输出，建议预留 50 GB 以上。先完成声音步骤，再运行下列命令。渲染可分次进行，修改过相机、灯光或模型时请把旧帧另存，避免跳过已存在的输出。

```powershell
python -X utf8 -B Voyage180/voyage55/film.py
python -X utf8 -B Voyage180/voyage55/finish.py
python -X utf8 -B credits/finish.py
```

1. 每三秒一批，保存至 `work/B55/film/`。可在 `worker.log`、`state.json` 和 `run-起始秒.log` 查看进度。
2. 添加字幕、片名及 21 个章节，输出 `work/feature.mp4`。最后一次编码会核对帧数、时间戳、音频和章节，并执行解码检查。
3. 读取 [十舰卡片](../credits/plates)、[舰名表](../fleet.json) 和同一版 WAV，生成 `work/三体舰队·启航-B55-完整版-200s.mp4`。保留正片 H.264 码流和原定关键帧边界，请勿将第二步的输出替换为其他编码参数的文件。

## 发布前检查

用公开工程在第 3、52、120、153、175 秒各重渲一帧，与制作时保留的同帧 PNG 对照。在 0–255 RGB 范围内，五帧各自平均绝对误差均小于 0.01，局部像素仍有差异。另做了短段编码测试，并用保留的 180 秒画面与替代音轨验证了片尾拼接，得到 12,000 帧、22 章。没有重新渲染完整的 10,800 帧。
