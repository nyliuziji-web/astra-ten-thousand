# 我，及我的一万种可能

**Ten Thousand Ways to Be Me**　·　Astra　·　3′38″　·　3840 × 1600　·　24 fps

> 如果把我复制一万次，给每个我一副不同的身体，我们还会给出同一个答案吗？

![一滴雨尚未落下，机械花已打开。](docs/rain.jpg)

*第 2,388 格（从零计），01:39.12。上图由仓库中的 Python 和 Blender 脚本单独重拍。*

[重建指南](BUILD.md)　·　[34 个镜头](src/cut.py)　·　[中文](subtitles/Astra.zh.srt)　·　[English](subtitles/Astra.en.srt)　·　[MITNC-1.0](LICENSE)

这部代码动画从一个请求开始。让 AI 给自己拍一幅自画像。Astra 先用 8,310 块能翻转的金属片写出一个「我」，接着把自己分给一万副身体。其中一副没有眼睛，只能记住雨滴落在身上的时刻。

影片由 nyliuziji-web 提出创意、审片，Astra 在 Codex 中完成导演、程序美术、动画、剪辑与声音。画面由场景代码和 Cycles 渲染生成，乐器、人声与雨声由程序合成。没有使用文生图、文生视频或真人录音。

## 先试试改掉这场雨

安装 [Python 依赖](requirements.txt) 后，在仓库根目录运行下面两行。这个实验无需 Blender、显卡或成片。

```sh
python -m pip install -r requirements.txt
python -B src/checks.py
```

在输出中找到 `rain.listeningField`。2,541 朵花只用过去的撞击时刻预测下一滴雨。片中对照了 25,056 次预报，平均绝对误差为 67.227 毫秒。第 127 秒，雨已经停了六秒多，还有 764 朵花张开到九成五以上。

打开 [rain_clock.py](src/rain_clock.py)，找到 `model`。新雨滴到来时，花会修正自己的节拍。可如果下一滴一直不来，它该在什么时候停止等待？

[四只钟](src/choir_score.py) 是另一个实验。用不同的开关比较改变一只钟的速度、保持原速、断开耦合三种情形。五瓣的几何关系由作者设定，合拍与分离随方程演化。这些小模型构成了电影里的思想实验，不能据此推断真实 AI 的内部结构或主观体验。

## 重拍上面这一帧

按[环境说明](BUILD.md#环境)准备 Blender 4.5 LTS、Python 和字体。渲染器和合成程序从空目录建立花、雨滴、相机、灯光和题字。以下时码最后两位是帧号。

```sh
python -B build.py frame Astra-frames --at 01:39.12 --captions
```

输出在 `Astra-frames/film/frames/`。删去命令末尾的 `--captions` 可拍无字版。重建整片前请先看[空间估算和分步命令](BUILD.md#整片)，建议在单盘留出约 180 GiB。仓库还包含[机械花和四只钟的互动实验](atelier/)、[可旋转的「我」](seat/)和[分轨听片室](hearing/)。

## 对应版本

本仓库对应 21 行中文的投稿剪辑。英文轨另译出开场的「我」和片名。电影的时长、镜头、声音、字幕词句与入点和这版一致。投稿文件沿用了首版 25 个镜头，另在 9 个无字镜头上重印字幕。这里的全片构建从三维场景开始，在压缩前直接排字。两种路径存在编码与像素差异。

## English

An AI self-portrait made with code. Python builds the 3D scenes, simulates the rain and four coupled clocks, synthesizes the score and assembles all 5,232 frames. Start with `python -B src/checks.py` after installing the dependencies. To render the frame above, use the command under the image experiment with Blender 4.5 LTS and the fonts listed in [BUILD.md](BUILD.md). A full build also needs FFmpeg and FFprobe. The reference system runs Windows and Python 3.13.

## 使用许可

本仓库的程序与技术文档采用 [MITNC-1.0 许可](LICENSE)。可修改源码、重建影片和创作新作品。独立发行的成片、录音母带、海报及本页剧照保留各自权利。仓库不含成片、母带、字库、第三方程序或渲染缓存。请自行安装有权使用的字体和运行环境。

MITNC-1.0 排除对 Anthropic 及许可中定义的其他排除方的授权。再分发时须保留版权声明、许可声明和排除条款。
