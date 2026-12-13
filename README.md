# 七水之都 · 06:41

**一条十秒的 Blender 长镜头，和一套你可以带走的制作方法。**　[English](README.en.md)

[![七水之都清晨，万里阳光号停泊在阶梯水城前。点击打开十秒小版成片](gallery/poster.jpg)](media/WaterSeven_Moments.mp4)

[看 10 秒成片 · 7.55 MB](media/WaterSeven_Moments.mp4)　·　[拿走 Skill](skills/blender-one-take/SKILL.md)　·　[读最初的任务书](docs/00-original.md)　·　[下载 Blender 工程](docs/08-files.md)

清晨六点四十一分，码头上没有人。镜头贴着水面靠近一艘船，绕过索具，在甲板上看见一桌没收拾完的早餐。等船帆移开，整座水城才出现。

这里把当时写给 Codex 的九节任务书、七轮 Blender 工程、跨机补渲记录和配乐分轨整理成一堂可以自己动手的课。你可以照着搭一段原创镜头，也可以只学怎么把一批中断的序列帧救回来。

**免费学习，允许署名免费转载与非商业改编，禁止售卖和商用。** 如果它帮你少返工了一次，欢迎在 GitHub 右上角点一颗 **⭐ Star**。下载不设门槛。适用范围见[许可](LICENSE)与[第三方权利说明](THIRD_PARTY.md)。

## 从最合适的一步开始

| 你手上有什么 | 先打开 | 你会得到什么 |
|---|---|---|
| 一个镜头想法 | [原文拆解](docs/01-reading.md) → [九段提示词](docs/02-prompts.md) | 一份能换题材的拍摄任务书 |
| 一台装好 Blender 的电脑 | [一秒练习](skills/blender-one-take/references/first-second.md) | 用随附立方体跑通 24 帧、续渲和导出 |
| 一批不完整的帧 | [跨机接力](docs/05-handoff.md) | 按实际帧号补渲，避免漏帧与覆盖 |
| 一条已经锁画的短片 | [配乐与拟音](docs/06-sound.md) | 三条能独立听、能重新合起来的声音 |
| 想直接拆模型 | [文件地图](docs/08-files.md) | 在 Releases 单独下载主工程或阶段工程 |

### 先看一个真实的修改

| 早期末帧 | 第七轮末帧 |
|---|---|
| ![早期从艉侧拍，主帆只剩薄边](gallery/stages/hull_0240.png) | ![改从艏侧后撤，主帆与喷泉同时出现](gallery/stages/steady_0240.png) |

两张都在第 240 帧。最影响观感的一次修改，是把镜头撤出的方向移到船艏这一侧。主帆终于能和喷泉一起被认出来。后来才有船队、商街和雾层的补充。[看完整的七轮修改 →](docs/03-making-of.md)

### 试着换一个完全不同的题材

拿走 `skills/blender-one-take` 整个文件夹，按[安装与实操](docs/07-practice.md)放进自己的项目，或从 Releases 只下载 `01-blender-one-take.zip`。然后交给支持本地技能的助手。

```text
用 $blender-one-take 设计一条 8 秒的原创山谷气象站镜头。
雨停了，从一只刚被擦过的雨量杯靠近风速计。镜头越过廊桥，第一次看见整条山脊。
先给我 5 张验证帧的拍摄计划，写明每一帧要排除的错误。暂不正式渲染。
```

没有安装助手也可以使用[空白任务书](skills/blender-one-take/assets/brief.md)、[跨机交接单](skills/blender-one-take/assets/handoff.md)和[交付验收表](skills/blender-one-take/assets/acceptance.md)。

## 三个离线页面

在仓库主页选择 **Code → Download ZIP**，完整解压，双击 `index.html`。不需要启动服务器。GitHub 上直接点击 HTML 文件会显示源代码。

- **[放映室](index.html)**　按四个时间点看成片，拖动 240 个机位点，切换六组修改前后图。
- **[图文读本](guide.html)**　原始任务书与九篇教学文本分开阅读。示例指令可直接复制。
- **[分轨试听台](listen.html)**　音乐、环境、拟音可以独听。跳到 5.34 秒，听那张餐桌如何进入画面。

![米制城市场景的轴测图，浅蓝色标示水道，橙色标示主船，细金线代表连续机位](gallery/districts.jpg)

## 读完整套教程

| 写需求 | 搭世界 | 收尾与复用 |
|---|---|---|
| [00　九节原始任务书](docs/00-original.md) | [03　七轮实帧复盘](docs/03-making-of.md) | [06　配乐与拟音](docs/06-sound.md) |
| [01　哪些写法值得借鉴](docs/01-reading.md) | [04　航线和八个机位](docs/04-camera.md) | [07　安装与动手练习](docs/07-practice.md) |
| [02　分步提示词与换题示例](docs/02-prompts.md) | [05　停机、交接与回收](docs/05-handoff.md) | [08　文件地图与复现](docs/08-files.md) |

延伸阅读　[09　参考资料、创作取舍和实际边界](docs/09-notes.md)　·　[源码测试](tests/test_framekit.py)　·　[成片核对](data/film.json)

## 工程和下载

| Releases 附件 | 内容 |
|---|---|
| `01-blender-one-take.zip` | 可复用 Skill、模板、脚本、独立练习工程 |
| `02-WaterSeven-Project.zip` | 带五条内嵌声轨的主工程、轴测工程和结构图 |
| `03-WaterSeven-Stages.zip` | 七个阶段、原始渲染工程、122 张试帧、九份制作记录与离线图册 |
| `04-WaterSeven-Stills.zip` | 八个独立相机的 4K PNG 静帧 |
| `05-WaterSeven-Audio.zip` | 母带、分轨、首版对照、录音、音源、乐谱事件与重建程序 |
| `SHA256SUMS.txt` | 上述五个文件的完整性校验值 |

项目使用 Blender 5.2.1 LTS 和 5.3.1、Cycles、AgX。主镜头 240 帧、24 fps，原生渲染尺寸为 3840 × 2160。此处只分发一条 **1920 × 1080、H.264 + AAC** 的小版影片。4K 影片和完整逐帧序列保留在制作端。场景基于可编辑三维几何，主要为外景创作，水面、帆布和绳索采用程序动画。主工程可以直接修改和重新拍摄。调用 Blender Python API 的场景生成脚本未随本版分发。

## 免费分享与署名

转载时请写明 **《七水之都 · 06:41》项目贡献者**、原仓库完整链接、版本和修改说明，保留相应许可与第三方署名。不得转售、加入付费资源包、收费课程、会员下载、商业广告或客户委托。只学习通用方法后独立创作的作品归创作者自行决定。

这是《ONE PIECE》的非官方同人研究。原作名称、世界观、船型和标识等权利属于相应权利人。项目许可只覆盖贡献者有权许可的部分。外部素材继续遵循各自条款。这里采用**非商业源码公开**方式，具体请读 [LICENSE](LICENSE)。

欢迎通过 [贡献指南](CONTRIBUTING.md) 分享你自己的修改前后图。我们最想看到的是，哪一句要求让你的镜头发生了变化。
