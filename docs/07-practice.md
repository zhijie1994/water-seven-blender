# 07　把 Skill 带去做你自己的镜头

[上一课，声音](06-sound.md) · [Skill 全文](../skills/blender-one-take/SKILL.md) · [下一课，文件地图](08-files.md)

只想练习写需求时，阅读[原文拆解](01-reading.md)，另存[空白任务书](../skills/blender-one-take/assets/brief.md)就够了。做一次完整的跨机练习才需要 Blender 和视频编码器。

## 带走哪一个文件夹

下载 `01-blender-one-take.zip` 并解压，或从仓库复制 `skills/blender-one-take`。它完全独立，包含使用说明、四份参考指南、三份模板、一个小型练习工程、两个脚本、界面信息和许可。它不需要这里的城市、模型、录音或影片。

```text
blender-one-take/
├── SKILL.md
├── LICENSE
├── agents/openai.yaml
├── assets/       brief.md · handoff.md · acceptance.md · shot.blend
├── references/   first-second.md · shots.md · handoff.md · finish.md
└── scripts/      framekit.py · export.py
```

### 在 Codex 使用

1. 先读 `SKILL.md` 和脚本。选择下列一个范围，把整个 `blender-one-take` 文件夹复制进去。同名目录存在时，先比较内容，避免覆盖。
2. 项目专用可以放到 `项目根目录/.agents/skills/blender-one-take/SKILL.md`。希望其他项目也能用时，macOS 和 Linux 的目录为 `~/.agents/skills/`，Windows 可从文件资源管理器进入 `%USERPROFILE%\.agents\skills\`。
3. 在目标项目新开会话，检查技能列表或输入下方示例。若未识别，先排查重复嵌套、错把 `SKILL.md` 存成 `SKILL.md.txt` 或打开了其他工作目录。重新启动客户端再试。以 [Codex 当前技能说明](https://developers.openai.com/codex/skills/)为准。

```text
用 $blender-one-take 为山谷气象站写一条 8 秒一镜到底的镜头表。
从雨量杯出发，越过廊桥后才出现山脊。先给 5 个验证帧，不启动渲染。
```

请确认助手能给出 F1、F37、F85、F145 和 F192 一类具体检查点，也能遵守只做方案的要求。目录里的 `agents/openai.yaml` 是界面提示。安装完成不代表客户端一定会显示特定按钮。

### 用其他助手或人工协作

把整份目录交给可读本地文件的助手，让它先读 `SKILL.md`，再按当前阶段读相应参考文件。普通聊天工具可以直接粘贴[分段提示词](02-prompts.md)。这份 Skill 不要求给任何人账号、密钥或远程访问权。能读文字与能在本地运行 Blender 是两项独立能力。

## 练习一　不打开 Blender，复现一次交接事故

在下载并解压的**仓库根目录**运行。需要 Python 3.10 或以上版本。Windows 可用 `py -3`，macOS 和 Linux 可用 `python3`。这一步只用标准库。

```sh
python -m unittest discover -s tests -v
```

测试在系统临时目录用六张极小 PNG 模拟原机持有 1、3、5，远端补 2、4、6。还会故意截断文件、弄坏 CRC、改动帧号、混入别批报告以及重复使用目标目录。预期全部用例通过。测试中的工程占位内容只供验证指纹，从不交给 Blender。单独下载 Skill 时没有仓库测试，可直接进入练习二。

## 练习二　做一秒真正的试片

1. 使用 Skill 内的 [shot.blend](../skills/blender-one-take/assets/shot.blend) 练习。它是 5.2.1 LTS 保存的旋转立方体，Cycles CPU、2 次采样、F1–24、24 fps、320 × 180、100%、RGB 8 位 PNG。若使用较旧版本，自己用默认立方体另建同规格的 shot.blend，给它添加旋转动画。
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

检查 `practice.qa.json`，预期 24 帧、1 秒、256 × 144、文件不超过 300,000 字节。想加声音，准备恰好一秒的自有 WAV，把 `--silent` 换成 `--audio mix.wav`，换一个新输出名。正式项目继续看[续渲指南](../skills/blender-one-take/references/handoff.md)和[出片指南](../skills/blender-one-take/references/finish.md)。

## 练习三　验收别人交来的成果

用[这张表](../skills/blender-one-take/assets/acceptance.md)给同伴的短片做六项检查。每项能拿出证据得 1 分，只有口头说明先记为待验证。

| 看什么 | 得分依据 |
|---|---|
| 讲清镜头 | 静音看完能按顺序说出三个视觉事件 |
| 空间成立 | 相反角度的第二张图仍然能辨认相同的空间关系 |
| 运动连续 | 原速看过危险帧前后，固定端和对焦没有跳变 |
| 过程可追 | 同机位修改前后都有文件，残留问题写得明白 |
| 交接可恢复 | 故意遗漏一帧能被拦截，源文件仍然存在 |
| 交付可用 | 重新打开工程，成片播到结尾，获准分享的素材均能追溯来源 |

若你愿意展示练习，挑两张有权分享的对比图，写清“哪一句要求改变了画面”。这比单独贴一张漂亮的结尾更方便别人继续学习。
