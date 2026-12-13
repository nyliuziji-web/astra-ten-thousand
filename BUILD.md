# 从源码重建《我，及我的一万种可能》

[返回影片首页](README.md)

本片由代码生成。每一镜的场景按需在空的 Blender 进程内搭建。无需查找一份总的 .blend 文件。修改先在源目录的副本里进行，另指定一个空目录出片。已有成片与旧作都可以独立留存。

- [cut.py](src/cut.py) 是全片唯一剪辑表。34 个编号对应 5,232 格。A 是第一声回答，B 是分裂，R 是雨，C 是重逢，D 是返回。
- [shoot.py](src/shoot.py) 连接 [摄影与几何工具](src/stage.py) 及 [各镜造型和运动](src/worlds/)。[reel.py](src/reel.py) 记录每镜的采样数与反弹次数。拍摄过程按镜头和帧号保存半精度线性 EXR。
- [rain_clock.py](src/rain_clock.py) 管每一次预期。[choir_score.py](src/choir_score.py) 管四只钟和合奏时八次入点。[basin.py](src/basin.py) 和 [murmuration.py](src/murmuration.py) 生成液体与群落的状态。[lanes.py](src/lanes.py) 计算近处的飞蛾怎样给独飞者和红珠让路。[compress.py](src/worlds/compress.py) 让五股回流留在后翅之后。
- [planetary.py](src/worlds/planetary.py) 搭建内齿圈和行星轮。笔臂末端的红珠带动一道光，在齿轮下方的盘面上写出花瓣。
- [passage.py](src/worlds/passage.py) 让前排铜片沿各自的杆向后滑。红珠越过导线，支杆伸出，铜片接回笔锋。片尾的字架在离座位更远的地方，围绕原来的视点放大到原来的 4/3。[airgap.py](qa/airgap.py) 核对红珠和铜片、支杆、引线与管风琴的间隙，另测字架移远以后笔画在原来座位上的投影变化。
- [throat.py](src/worlds/throat.py) 编出第一根弦。一次脉冲经过四种细丝，发光的次序、长度和颜色各不相同。[toggle.py](qa/toggle.py) 检查这根弦和两端套筒的间隙，测红珠有没有从弦心脱落。
- [rain.py](src/worlds/rain.py) 把雨分成送达每朵花的水滴与远处的逆光雨丝。[spray.py](src/worlds/spray.py) 让落在花心上的水变扁、铺展，分成水冠与飞沫。这里用了几何模型和抛物运动。
- [meridian.py](qa/meridian.py) 检查回程的透镜能否在花瓣与两道大环之间转动，飞蛾落下时尾丝能否与环分开，以及落在瓣上的水滴会不会在花合拢时悬空。
- [relic.py](src/worlds/relic.py) 让花中的红珠落到弦上。弦在两个套筒里收紧，在红珠下面弯下去。[resonance.py](qa/resonance.py) 测两层花瓣、红珠、弦与套筒的交叠，另测最后一句话和红珠在画面中相离多远。
- [inscription.py](src/inscription.py) 给出字的七条笔路。[signature.py](src/signature.py) 写片名。[lines.py](src/lines.py) 管诗句与双语字幕。[glass.py](src/glass.py)、[libretto.py](src/libretto.py) 和 [finish.py](src/finish.py) 管冲印。
- [sound.py](src/sound.py) 调用 [五幕的配器与声场](src/score/)，[mixdown.py](src/mixdown.py) 写出立体声与分轨。[master.py](src/master.py) 总装、转码、解码并检查时间戳。[projector.py](src/projector.py) 按播放顺序比对两版的压缩画面、三版音频与印字。
- [atelier](atelier/) 是《地雨与合奏》的全部源码。[seat](seat/) 从第一幕取出三维笔迹，在《离席》中重新布光。[hearing](hearing/) 从成片选出 34 个镜头，在听片室里把声音拆开。

## 环境

本机采用 Windows、Python 3.13.14、Blender 4.5.9 LTS、OptiX、FFmpeg 与 FFprobe N-127043-g5a54fcf75e-20260930。正式冲印使用 hevc_nvenc。Python 依赖版本见 [requirements.txt](requirements.txt)。OpenColorIO 读取 Blender 4.5 随附的 AgX 配置。

仓库不包含库二进制、字体、模拟文件或素材包。六个天幕、翻转镜头的高精度天光和两组题字都会重新生成。在新机器上建议用独立 Python 环境安装依赖，将 ffmpeg、ffprobe 加入该终端的 PATH。给 BLENDER 指定 4.5 系列可执行文件的完整路径。若两种字体没有安装在 Windows Fonts，给 ASTRA_CJK 和 ASTRA_ROMAN 指定本机可用字体文件。前者需要带字重轴的 Noto Serif SC 可变字体，后者采用 Baskerville Old Face。更换字体会改变排印。

```powershell
# 在仓库根目录执行
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -B build.py check
```

下面的 python 指同一个已备好依赖的解释器。选项 --blender 也可以传可执行文件路径。驱动、浮点运算、字体、渲染器和编码器的差异都可能影响最后一张图的像素值。

本片正式输出用 NVIDIA 显卡编码。如果本机不支持 NVENC，且 FFmpeg 提供 libx265，可以给 `build.py` 同一批命令都加上 `--encoder x265`，交给 CPU 编码。请另用空目录。两种编码的独立镜头不能混接。三维渲染由 Blender 的 Cycles 负责，能使用 OptiX 时优先选用。

## 先重拍一张

```powershell
python -B build.py check
python -B build.py proof E:/Astra-proof
```

check 检查环境并跑行为实验。proof 从零生成环境与笔迹，搭建 R04，拍摄第 43 格，冲印到目标目录下的 proof.jpg。随后拍摄 B07 的第 84 格，检查甲壳解体时的快门采样，输出 shutter.jpg。仅复测行为可运行 `python -B src/checks.py`，不需要 Blender。

## 按听片室的时码重拍

听片室里点时码，或按 G。从左到右是分、秒和格。每秒从 00 数到 23，也可以连续输入六位数字。转到这一格时会暂停。展开「用源码重拍一张 4K 剧照」，可以选取当前这格的命令。在准备好依赖的源码目录运行。

```powershell
python -B build.py frame Astra-frames --at 02:28.14
python -B build.py frame Astra-frames --at 00:27.03 01:34.00 02:28.14 --captions
```

第一行从第 2 分 28 秒第 14 格重新拍一张《潮汐》。第二行会再选两处，并保留银幕上的短诗。允许的时码是 00:00.00 到 03:37.23。重拍会自动采用电影的采样数、光照与快门，必要时补拍相邻格。无需成片或预先保存的底片。碰到涡流或群飞会先计算运动，第一次要等几分钟。画面生成在 `Astra-frames/film/frames`，格式是 3840×1600 的 16 位 sRGB PNG，旁边有一份 JSON 记录对应镜头和原始帧号。在同一版源码下可以沿用这个目录，程序会复用已有的底片。换源码后请换空目录。

## 整片

```powershell
python -B build.py all E:/Astra-take02 --vault D:/Astra-sim02
```

这是一次长渲染。以上路径是供下一次使用的示例，两个目录第一次使用要为空。目标目录放源码快照、天幕、A/B/R 幕底片、冲印、视听成品和检测记录。--vault 放模拟、声音工作文件和 C/D 幕底片。两个目录可在不同盘，并可省略 --vault 合并到同一处。建议分别有 120 GiB 和 70 GiB 空间，或单盘约 180 GiB。启动时会按缺少的格数估算空间。脚本不会自动清空工作文件。

源码、目标路径和编码选项一致时，可重复相同命令接续已有底片。新改源码用新的目标。也可分步运行，保持同一组目录和选项。先做 assets、bake、sound，再做 expose 和 print，最后是 poster、stills、release、interactive、listening、review。expose 与 print 可传 `--shots A02 R04` 指定镜头。单次试印不能直接装成整片。设想只改一个镜头，可以先在一份副本里试 `python -B build.py expose E:/Astra-look --shots A04`，再用 `python -B build.py print E:/Astra-look --shots A04` 出一段无声的 4K 视频。片段在 `E:/Astra-look/cache/rush`。review 会解码三版，再以原速读取主版并输出逐帧亮度和运动记录，艺术判断仍要回到电影本身。

### 剧照与冲印

[portfolio.py](src/portfolio.py) 的 sequence 是 15 张定格的选片表。每格从线性底片还原画面，采用与电影相同的曝光、光色和颗粒。A01、A02、A04、A05，B05 到 B07，R05 到 R07，第四幕全段以及 D01 到 D03，共 20 个镜头用 [exposure.py](src/exposure.py) 在三维场景中开合快门。快门开合时刻以 1/24 秒为单位，相机、关节、软组织、多层玻璃、液膜与飞蛾群在同一时钟上采样。拍摄时，一部分移动复杂的近景用 OpenImageDenoise 处理反光和散焦处的噪点，具体镜头见 [shoot.py](src/shoot.py)。请保留这些底片目录里的 exposure.json，冲印程序靠它识别已曝光的底片。其余 14 个镜头用 [finish.py](src/finish.py) 按相邻格的运动估算曝光。

剧照在画面写入影片编码器之前取样，以 16 位 sRGB PNG 保存。使用 `python -B build.py stills E:/Astra-take02 --vault D:/Astra-sim02` 可在底片齐全后单独印制。在已设置好 ASTRA_CACHE 和 ASTRA_VAULT 的制作目录中运行 `python -B src/portfolio.py --select 3 7` 能单独冲印第 3 与第 7 张。用 --index 仅重排合页。

[emulsion.py](qa/emulsion.py) 可从同一批原始底片检查影片编码前后的像素值。它需要所有镜头已冲印。按镜头抽取画面，分别比较明度和两路色度。输出保存在 qa/negative.json。

### 复测水滴、翼、齿轮与摄影机

要检查运动模型，可另装一次 `python -m pip install shapely==2.1.2`，再运行 `python -B build.py geometry E:/Astra-measure`。这一步独立于整片重建。选项与源码相同时也可沿用已烘焙的工作目录。程序从实际 Blender 模型读取飞蛾的关节和翅膜、六足与水面的接触、拍过镜头的单滴轨迹、九个剪口的笔尖位置、内齿圈与行星轮的齿廓。它还会测量两次分裂时红珠在银幕上的位置，追踪从螺壳移到眼睛的十二道刻线，对齐同一只飞蛾经过的两个剪口，检查齿轮变小落在飞蛾背上时和身体、翅膜、六足及轴承之间是否相交，逐格检查快门开合之间的水中和空中浮尘、色素移动与液面是否折叠，并记录 33 个运动镜头中相邻两格间的相机角度和焦距变化。[scribe.py](qa/scribe.py) 对机轮里的红珠、笔臂、卡爪等十二个运动部件逐对做三角面相交测试。按真实快门读出三个时刻。钟盘上的装饰与光迹不计入测试。[traffic.py](qa/traffic.py) 沿轨迹测独飞者、红珠和周围飞蛾的间隔。[descent.py](qa/descent.py) 核对回廊里五股回流、光丝与微尘到翅膀和身体的距离。[carriage.py](qa/carriage.py) 检查笔尖、笔下的光和落笔处在整镜里是否留在画内，以及飞蛾在剪口接过红珠的位置。[glide.py](qa/glide.py) 把九个测量点放在焦平面上，跟踪它们在一次曝光的开始、正中和结束时的投影。它能发现相机在一格之内发生的跳变。遮挡、景深和物体本身的运动仍需看画面。结果在新工作目录的 qa 文件夹里。

[monsoon.py](qa/monsoon.py) 单独追踪第三幕的降雨。它按原始落点表更改未来，检验更改前发出的预测是否仍相同。随后逐帧读出活塞与外瓣的角度，核对开度，并抽样测量落下的水滴在接触前十微秒与花心的距离。普通检查在 `geometry` 中一并执行。若想实测四个镜头里每一次有时钟记录的落点，在这一步生成的目录里运行 `blender -b --factory-startup --python-exit-code 1 -P qa/monsoon.py -- --every`，另存为 `qa/monsoon_every.json`。统计包括画幅外的同一片花田。衬景的雨丝不向花传递信号，也不算作落点。

### 单独重建互动作品

`python -B build.py interactive E:/Astra-exhibits` 将两件作品放进独立工作目录的 `film`。只需其中一件时也可按下方单独制作。

#### 地雨与合奏

在仓库根目录中运行下列命令。没有已有的题字时，程序会重新计算。选项 --photograph 用 Blender CPU 另拍表壳、漆珠与花瓣。--publish 写入源码旁的 film 目录。Node.js 仅用于数值比对，浏览和使用均不需要。

```powershell
python -B atelier/test.py
python -B atelier/press.py --photograph --publish
```

#### 离席

`python -B seat/bind.py --refresh --publish` 在 Blender 中读出我字的 8,310 片金属、433 根回杆和 190 根线，单独拍摄大厅。WebGL 2 实时转动、投影和着色，浏览器没有 WebGL 2 时使用 Canvas 2D 投影同一组数据。此命令生成的 `film/离席.html` 与乐器一样，拷走一个文件即可。

#### 听片室

`python -B build.py listening E:/Astra-take02 --vault D:/Astra-sim02` 在同一次制作的海报与影片输出以后运行。使用剪辑表选帧，每格采集两声道的峰值。用 FFmpeg 的 libopus 将四条分轨各做一份 48 kHz 试听拷贝，连同海报与镜头缩图一并装进本地网页。导出检测在新目录的 `qa/hearing.json`。已有 WAV、海报和 HD 成片时，可在对应的制作目录里直接运行 `python -B hearing/bind.py --publish`。网页播放不需要 Python。

