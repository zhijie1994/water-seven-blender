# Blender One Take

一套把短片构思、摄影、试拍、跨机续渲和成片验收串起来的通用 Skill。用于你自己的原创或已获授权的项目。可独立使用，不需要下载任何案例工程。

## 第一次用

- **只用文字**　打开[任务书](assets/brief.md)，替换方括号。希望换机就填写[交接单](assets/handoff.md)，成片交接时用[验收表](assets/acceptance.md)。
- **Codex**　把 `blender-one-take` 整个目录复制到你的项目的 `.agents/skills/` 下，确认直接包含 `SKILL.md`。若希望多个项目共用，可以选用用户主目录下的 `.agents/skills/`。避免重复嵌套和覆盖同名技能。新开会话试用。参考 [Codex 技能文档](https://developers.openai.com/codex/skills/)。
- **其他助手**　先读 [SKILL.md](SKILL.md)，再按当前进度选用文档。能否执行取决于本机能力。普通聊天助手仍可用于拆解需求。
- **直接动手**　用[自带的一秒练习](references/first-second.md)验证你的电脑。需 Python 3.10+，计算机上已有可用的 Blender 和 FFmpeg。仅检查 PNG 文件不需要 Blender。

```text
用 $blender-one-take 给一座原创山谷气象站设计 8 秒一镜到底。
镜头从量杯旁穿过廊桥，最后才看到山脊。先给关键帧规划和可能的遮挡风险。
这一步不启动正式渲染，输出请写成中文。
```

## 根据进度选手册

1. [空间和镜头规划](references/shots.md)
2. [首个一秒练习](references/first-second.md)
3. [从现有工程续渲和合并](references/handoff.md)
4. [配乐、音效与视频导出](references/finish.md)

输出总是另存。运行脚本前先确认工程和工具来源。不要提交私人路径、输入素材或工作站配置。含交互的工具需自行确认执行范围。示例 .blend 是在 Blender 5.2.1 LTS 制作的 24 帧练习，内含一个带旋转关键帧的立方体，不含嵌入式脚本。实际使用旧版 Blender 时，可以重新做一份等价的测试场景。

免费供非商业学习和署名分享。禁止售卖和商用。详见 [LICENSE](LICENSE)。如果这个流程帮到了你，欢迎给来源仓库一颗 Star。

## English quick start

Read [SKILL.md](SKILL.md) directly or copy the whole folder under the target project's `.agents/skills/`. Ask the assistant to respond in English. Use [the one-second exercise](references/first-second.md) with the included rotating cube before trying an expensive shot. Use fresh output paths and inspect source files before rendering. Python 3.10+, local Blender and FFmpeg are needed for the full exercise. Noncommercial use only. Keep credit, source link and license notices.
