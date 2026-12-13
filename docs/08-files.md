# 08　下载、打开与检查文件

[上一课，安装 Skill](07-practice.md) · [下一课，参考与取舍](09-notes.md) · [回到首页](../README.md)

## 选择一种入口

| 想做什么 | 拿哪些文件 | 首先打开 |
|---|---|---|
| 看 10 秒成片 | [WaterSeven_Moments.mp4](../media/WaterSeven_Moments.mp4) | 系统播放器 |
| 看图文、拖动机位、试听三轨 | 仓库主页的 Code → Download ZIP，完整解压 | [index.html](../index.html)、[guide.html](../guide.html)、[listen.html](../listen.html) |
| 带走方法，换题拍 | `01-blender-one-take.zip`，也可直接复制[这个目录](../skills/blender-one-take/) | `blender-one-take/SKILL.md` |
| 改场景、摄影机和声轨 | `02-WaterSeven-Project.zip` | `WaterSeven-Project/WaterSeven_Film.blend` |
| 逐版学习搭建 | `03-WaterSeven-Stages.zip` | `WaterSeven-Stages/versions/01_layout.blend` |
| 收藏独立机位大图 | `04-WaterSeven-Stills.zip` | `WaterSeven-Stills/stills/` |
| 改配乐与声音 | `05-WaterSeven-Audio.zip` | `WaterSeven-Audio/README.md` |

编号压缩包在 GitHub 仓库的 **Releases → 对应版本 → Assets** 中查找。GitHub 自动生成的 Source code 压缩包只包含仓库目录，不含这些独立附件。仓库内的 HTML 是离线文件，在 GitHub 网页点开会看到源码。下载并完整解压后双击 `index.html` 即可。几个压缩包互相独立，按需下载，别把不同包的同名文件叠在一起。

## 校验下载

从同一版本取得 `SHA256SUMS.txt`。把下载文件的计算结果和对应行的 64 位摘要逐字比对。示例使用 02 包，其他包只要更换文件名。

```sh
# macOS
shasum -a 256 02-WaterSeven-Project.zip
# Linux
sha256sum 02-WaterSeven-Project.zip
```

```powershell
Get-FileHash -Algorithm SHA256 -LiteralPath .\02-WaterSeven-Project.zip
```

有差异时停止解压，检查版本并重新下载。来自同一来源的校验值帮助识别损坏，不能单独保证来源可信。

## 先打开哪个 Blender 文件

- **主工程**　`WaterSeven_Film.blend`。九台相机，F1–240，24 fps，五条打包声轨。开场请跳到 F1，完整全景跳到 F240。相机名以 00 开头的是连续主镜头。打开副本并关闭自动执行脚本，先用实体模式在各集合间切换。要改混音，见[声音课](06-sound.md)。
- **结构图**　`structure/WaterSeven_Survey.blend` 和 `structure/Districts_4K.png`。颜色编码和金色轨迹方便研究空间。最终光照看主工程。
- **阶段包**　`versions/01_layout.blend` 到 `versions/07_steady.blend` 分别是布局、主船、系泊、船厂、外港、晨光和平滑镜头。另有 `WaterSeven.blend` 保留正式渲染时的场景和早期环境声，便于和带终混版比较。旧工程按当时状态保留，早期未完工是复盘的一部分。包内的 studies.html 可以离线筛选 122 张试帧，并直接阅读九份制作记录。
- **静帧包**　八个独立相机，3840 × 2160、RGB 16 位 PNG。主镜头某个时刻的屏幕截图无法替代这些视角。
- **声音包**　完整母带、三条可相加的 WAV、八条工作分轨、环境初版、第一遍配乐合听、事件表、单音采样、源录音、程序、依赖和授权。重建时不需要其他包。

主工程与阶段文件以 Blender 5.2.1 LTS 打开核验。换机测试涉及 5.3.1。其他版本需自行检查节点、降噪、动画和序列编辑器行为。无须安装额外建模插件。不同版本和设备渲染出的噪点或色彩可能存在差异。

## 第一张图怎么试

1. 在新目录复制主工程，另存测试版本。确认所有图片及声音都已打包。检查渲染路径及合成器输出节点，禁用不需要的外部输出。
2. 选 F143，先在副本设为 25% 渲染尺寸（960 × 540），使用本机可用的 Cycles 设备。渲染一张，检查桌面、栏杆和船舷。算力不足时先在实体视图检查相机。
3. 查看 F1 与 F240，确认活动相机、运动模糊和色彩。若要继续正式出片，恢复尺寸 100%，核实设置并另存。始终使用新的输出目录。
4. 需要自己从头渲染时，在[续渲手册](../skills/blender-one-take/references/handoff.md)的建单命令中替换参数。本例原规格为 `--prefix W7_ --digits 4 --start 1 --end 240 --fps 24 --width 3840 --height 2160 --bits 16 --channels 3`。准备空的 `here`，先做一帧。新清单必须与本次实际工程对应。

## 能在仓库查到什么证据

| 文件 | 能回答的问题 |
|---|---|
| [scenes.json](../data/scenes.json) | 十个案例文件的摘要、物体数、打包情况和场景设置 |
| [camera.csv](../data/camera.csv) | 每一帧的相机位置、朝向、焦距、对焦、光圈和速度 |
| [render.csv](../data/render.csv) | 240 张动画帧与 8 张静帧的设备、采样上限和耗时 |
| [handoff-example.json](../data/handoff-example.json) | 两台机器各自负责哪些编号，以及独立静帧对应的相机 |
| [film.json](../data/film.json) | 唯一公开影片的字节数、媒体参数、解码、声音和本地播放结果 |

## 公开范围

公开视频仅有 1920 × 1080 的 `WaterSeven_Moments.mp4`。4K 成片、其他剪辑、完整动画序列、机器日志、安装环境、缓存和私有路径都不在分发包中。静态 4K 图片供构图学习。这里提供可编辑的 Blender 数据、独立 Skill、通用序列工具、声音代码和教学材料。**从零生成整座城市的 Blender API 脚本未随本版发布。** 使用现成工程可以修改场景、移动摄影机和重新渲染。

使用及再分享请先看[许可](../LICENSE)和[外部素材与权利边界](../THIRD_PARTY.md)。Star 完全自愿。
