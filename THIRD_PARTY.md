# 素材来源与权利边界

本项目是以《ONE PIECE》为背景的非官方学习与技术研究。与原作作者、出版社、动画制作方及有关权利人没有隶属、合作或背书关系。项目贡献者只能就自己有权许可的部分作出授权。

## 题材与参考

《ONE PIECE》原作归尾田荣一郎及相应权利人所有。七水之都、万里阳光号、帆旗图形、名称、造型等原作相关元素的权利仍归相应权利人。这里的建筑布局、镜头、材质和声音是为这次练习制作的。自行建模、免费分享、注明出处和教学用途都不自动产生原作授权。

原作及现实港口资料仅作研究对照。详见仓库的「09　参考与取舍」。没有随包分发漫画扫描件、动画片段、第三方船模说明书、原作配乐或电影画面。原作资料可查 [ONE PIECE 官方站](https://one-piece.com/)。对案例整体的再发布、改编或其他使用，请先自行确认所需的所有权利。参见[《中华人民共和国著作权法》关于改编和信息网络传播的规定](https://www.ncac.gov.cn/xxfb/flfg/flfg_532/202103/t20210309_50530.html)。

## 实际入片素材

| 素材 | 作者及原始声明 | 在项目中如何使用 |
|---|---|---|
| [Rocky Ridge (Pure Sky)](https://polyhaven.com/a/rocky_ridge_puresky) | Greg Zaal，天空处理 Jarod Guest。[Poly Haven CC0](https://polyhaven.com/license) | 4096 × 2048 HDRI，嵌入 Blender 工程，用于天空、照明和反射 |
| [Gull 1](https://commons.wikimedia.org/wiki/File:Gull_1.ogg) | avphillips / PDSounds，来源页标为公有领域 | 取样海鸥鸣叫，改变声像、距离和反射 |
| [Waves](https://commons.wikimedia.org/wiki/File:Waves.ogg) | Dsw4，来源页标为公有领域 | 安大略湖岸水浪录音，选段、叠加和滤波 |
| [VSCO 2 Community Edition](https://versilian-studios.com/vsco-community/) | Versilian Studios 与社区演奏者，CC0 1.0。[固定版本](https://github.com/sgossner/VSCO-2-CE/tree/440300901dfe9275fd84e0b7763af1f8443ae62e) | 49 个准备采样，38 个进入配乐。音频包的 `assets/score/LICENSE` 与 `samples.json` 保留原许可、源路径和校验值 |

单独取得上述材料时，以各自源站的权利声明为准。本项目没有为这些原材料增加非商业限制。曲目《清晨的泊位》为本片编写，海风、木构件、索具、帆布、瓷器和远处落水含程序合成的声音。

## 软件和实现

- 制作使用 [Blender](https://www.blender.org/) 5.2.1 LTS 和 5.3.1，Cycles、AgX 及内置降噪。场景以可编辑的 .blend 数据分发，没有嵌入需要读者运行的 Python 脚本。此版不附调用 Blender Python API 的场景生成代码。可参见 [Blender 授权常见问题](https://www.blender.org/support/faq/)。
- 独立 Skill 的脚本为普通 Python 程序，按参数启动用户已有的 Blender 或 FFmpeg 进程。声音重建使用 Python、NumPy、SciPy、imageio-ffmpeg。其余制作和复核还用到了 Pillow、PyAV、FFmpeg、libx264 和 AAC。未附赠软件二进制文件、解释器、虚拟环境或个人配置。
- 任务分解、程序生成、技术审查和文档整理使用了 AI 辅助。场景画面来自 Blender 工程的真实三维渲染。没有用图像变形补成动画。
- 读者独立制作自己的练习时，可只带走通用 Skill、原创的立方体测试工程和空白模板，不需要复制任何同人素材。

若发现署名错误或存在权利问题，请向仓库维护者提供涉及的相对路径、来源和简要说明。公开 Issue 请勿附个人证件、私人地址或未经许可的文件。
