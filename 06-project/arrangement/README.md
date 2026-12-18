# 从三条分离轨重建配乐

从仓库根目录运行下面的命令。输入文件放在 [input](input/) 中，已包含当时分离出的鼓、低音和其他乐器。脚本不需要访问原电脑。人声分离轨没有参与编曲，想对照原音可打开[拆听室](../../02-study/We-Rock.html)。

## 音乐和数据

本次复现使用 Python 3.12、NumPy 2.4.4、SciPy 1.17.1 和 SoundFile 0.14.0。建议在独立的 Python 环境中运行。

```sh
python -m pip install numpy==2.4.4 scipy==1.17.1 soundfile==0.14.0
python 06-project/arrangement/01_arrange.py
python 06-project/arrangement/02_louder.py
python 06-project/arrangement/03_signals.py
```

结果写入本目录的 `generated/`，再次运行时会更新生成的文件。

| 目录 | 内容 |
| --- | --- |
| `standard/` | 60 秒初版总混音和五条 WAV 分轨 |
| `louder/` | 60 秒开头加强版总混音和五条 WAV 分轨 |
| `film/` | 30 秒配乐 `audio.wav` 和动效数据 `signals.js` |

各目录里的 `layer0.wav` 至 `layer4.wav` 依次为底鼓、军鼓与拍手、高频打击、低音、和弦与亮音。合成的亮音由固定的音符序列控制。脚本还固定了噪声的随机种子。

在上述环境重新运行时，两份 60 秒 WAV、30 秒配乐和 `signals.js` 与仓库中的成品逐字节一致。可直接比较 [60 秒初版](../../03-music/standard/We-Rock-60s.wav)、[60 秒加强版](../../03-music/louder/We-Rock-60s.wav)、[成片音轨](../b2w/src/audio.wav)和[动效数据](../b2w/src/signals.js)。

## 彩色五轨动画

[04_visual.py](04_visual.py) 读取 `generated/louder/`。绘制部分使用 Windows 字体目录中的微软雅黑粗体与细体、Arial Bold 和 Impact。其他系统需要在 `font` 函数里替换本地字体路径。导出 MP4 需要在命令行能调用 FFmpeg。

```sh
python -m pip install pillow opencv-python
python 06-project/arrangement/04_visual.py run
```

省略 `run` 时只生成预览图、图形素材和强度数据。完整视频文件名为 `generated/louder/We-Rock-Visual.mp4`。

## B2W 金属字标

直接使用[现成的 B2W 工程](../b2w/)即可导出最终版本。如果改了音乐，把生成的 `film/audio.wav` 和 `film/signals.js` 一起复制到 `../b2w/src/` 后再渲染。变更速度、音符或时长时，需要同步调整 [scene.js](../b2w/src/scene.js) 中的拍速、音符表和时间轴，以及网页和渲染脚本中的时长。

[返回创作过程](../../PROCESS.md)
