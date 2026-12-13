# 做一秒真正的试片

这是独立的本地练习，无须外部项目文件。用 Python 3.10 或更新版本，Windows 可以把 python 换成 py -3，macOS 和 Linux 可以用 python3。

1. 使用 Skill 内的 [shot.blend](../assets/shot.blend) 练习。它是 5.2.1 LTS 保存的旋转立方体，Cycles CPU、2 次采样、F1–24、24 fps、320 × 180、100%、RGB 8 位 PNG。若使用较旧版本，自己用默认立方体另建同规格的 shot.blend，给它添加旋转动画。
2. 新建干净工作目录，放入工程、空的 `here` 以及复制来的 `scripts` 文件夹。下列练习在这一个目录执行。已安装的 Blender 需能从命令行调用，否则给每条 render 命令追加 `--blender "本机 Blender 可执行文件的完整路径"`。
3. 先做清单和预检。预期工作量是 24 帧，这时还没有执行渲染。

```sh
python scripts/framekit.py plan --blend shot.blend --frames here --prefix take_ --digits 4 --start 1 --end 24 --fps 24 --width 320 --height 180 --bits 8 --channels 3 --out jobs.json
python scripts/framekit.py render --job jobs.json --blend shot.blend --frames Return/frames
```

确认设置、来源和资源预算后运行第一行。查看 `take_0001.png`，再跑其余几行。第二次 render 应只补 23 帧。示例把两台电脑模拟在同一台机器，用的是两个独立目录。

```sh
python scripts/framekit.py render --job jobs.json --blend shot.blend --frames Return/frames --limit 1 --execute
python scripts/framekit.py render --job jobs.json --blend shot.blend --frames Return/frames --batch 4 --execute
python scripts/framekit.py audit --job jobs.json --frames Return/frames --scope return --out Return/report.json
python scripts/framekit.py merge --job jobs.json --base here --returned Return/frames --report Return/report.json --dest assembled
python scripts/framekit.py merge --job jobs.json --base here --returned Return/frames --report Return/report.json --dest assembled --execute
python scripts/framekit.py audit --job jobs.json --frames assembled --out full-report.json
```

最后一步需要已安装且支持 libx264 的 FFmpeg，或能提供相应 FFmpeg 的 imageio-ffmpeg。此处选择无声，方便单独检查画面。

```sh
python scripts/export.py --job jobs.json --frames assembled --silent --width 256 --budget-mb 0.30 --out practice.mp4
```

检查 `practice.qa.json`，预期 24 帧、1 秒、256 × 144、文件不超过 300,000 字节。想加声音，准备恰好一秒的自有 WAV，把 `--silent` 换成 `--audio mix.wav`，换一个新输出名。正式项目继续看[续渲指南](../references/handoff.md)和[出片指南](../references/finish.md)。

