# 跨机续渲与回收

**已经收到 Return、原机帧和原始 jobs.json？** 直接从第 3 节开始。核验与合并无需 .blend，也无需重新生成任务清单。

以下命令从一个自选工作目录运行。将 Skill 中的 `scripts` 文件夹复制过来，保留两个脚本的相对位置。示例使用 Python 3.10 以上，Windows 可将 `python` 换成 `py -3`，macOS / Linux 也可用 `python3`。命令各自独占一行，无需改系统偏好。

## 1　冻结输入

原机只把已完整写完的帧放进 `here`，无旧帧时创建空目录。把打包好的工程另存为 `shot.blend`，确认开场帧、活动相机、焦距、色彩管理、采样、位深、运动模糊和渲染尺寸百分比。保存后再做清单。不要把不同镜头或工程版本混到同一批。

```sh
python scripts/framekit.py plan --blend shot.blend --frames here --prefix take_ --digits 4 --start 1 --end 192 --fps 24 --width 1920 --height 1080 --bits 16 --channels 3 --out jobs.json
```

文件名应为 `take_0001.png` 至 `take_0192.png`。按你的文件修改。支持连续正帧号、固定补零位数、8/16 位、无隔行 RGB 或 RGBA PNG，检查数据块 CRC、解压长度、逐行过滤器和可读的 tEXt 帧号。它不执行色彩评价、降噪评价或像素内容鉴定。同前缀的数字帧若超出清单范围、位数不对或与原机留存帧重叠，工具会停下并列出文件名。其他前缀的文件要单独清点。日志中“缺帧”是分配给第二台机器的待做项，计划阶段允许缺帧，验收阶段不允许。

把 `shot.blend`、`jobs.json`、`scripts/` 和已填写的[交接单](../assets/handoff.md)带到接手机器。不要拷走原机的唯一副本。另传清单摘要，不以文件夹名称或显卡型号选批次。

## 2　接手机器

先核对收到的文件、可信来源和清单指纹。外来工程可能包含文件输出节点、外部缓存或依赖驱动器，在副本中检查路径和资源。禁用自动执行不能隔离所有风险。工具使用已有 Blender 命令行，保留工程里的活动相机、帧率、采样和尺寸。指定 PNG 及输出路径。请先核对工程内设置，清单不会把错误设置自动改成正确设置。

```sh
python scripts/framekit.py render --job jobs.json --blend shot.blend --frames Return/frames
```

上一步不启动 Blender。已经获得续渲授权时，先试一个缺帧再继续。Blender 不在 PATH 时，在命令末尾加 `--blender "已安装程序的完整路径"`。Cycles 可用 `--device CPU` 或实测可用的设备，如 `OPTIX`。不要只凭 GPU 名称假设可用。

```sh
python scripts/framekit.py render --job jobs.json --blend shot.blend --frames Return/frames --limit 1 --execute
python scripts/framekit.py render --job jobs.json --blend shot.blend --frames Return/frames --batch 4 --execute
python scripts/framekit.py audit --job jobs.json --frames Return/frames --scope return --out Return/report.json
```

重复执行 render 会跳过目录里通过结构核验的任务帧。每份清单必须使用独立回传目录，避免旧版本合格图片混进来。断电前完成的帧照常复核，.batch- 开头的临时目录不供播放。异常文件先放进独立隔离目录，保留证据。报告使用新文件名，工具不覆盖旧报告。有额外机位静帧时单独用原工程切换摄影机，按交接单对应时间渲染，再核对 Return/stills。

## 3　原机归档

把 `Return` 整个带回来。对照清单摘要和接手机器发来的报告哈希，再用**原机的** jobs.json 进行核对。第一次合并只预检，第二次才新建目录。预留完整序列所需的额外空间。

```sh
python scripts/framekit.py audit --job jobs.json --frames here --scope kept
python scripts/framekit.py merge --job jobs.json --base here --returned Return/frames --report Return/report.json --dest assembled
python scripts/framekit.py merge --job jobs.json --base here --returned Return/frames --report Return/report.json --dest assembled --execute
python scripts/framekit.py audit --job jobs.json --frames assembled --out full-report.json
```

没有回传报告时，使用第 2 节的 `audit --scope return` 命令对现有文件做独立检查并补写一份**注明在本机生成**的报告。它只能证明当前文件状态，不能证明来自对端的原始哈希。重叠或冲突先分开，不用后写入的文件自动覆盖。任何失败均保留两边输入。目标目录部分写入时改用新的目录复核。

## 4　检查工具看不见的部分

- 翻看报告中的相机、场景与采样信息。有些输出没有这些字段。报告和哈希不能证明文件确由某台机器渲染。
- 逐一查看机器交接点前后三帧，再原速播放整段。检查天空、反射、肤色或墙面亮度、透明边缘、纹理跳动、相机漂移。存在 ICC 差异时先比较显示变换和实际画面。
- `byte_duplicates` 只提示文件字节完全相同。不同元数据可能包着相同像素，有意停格也可能合法。任何清理都要同时满足合并验证通过、范围明确和有删除授权。
