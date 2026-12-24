# Roblox 风格方块人动画

[English](README.md) · [下载完整 ZIP](https://github.com/Clara-Vale-Studio/roblox-animation/archive/refs/heads/main.zip) · [分镜指南](references/director.md)

给 Codex 或 Claude Code 一句话，或者提供一份英文剧本，**blocky-3d-story-video** 会引导它完成编剧、分镜、人物动作、配音、字幕、配乐、渲染和检查。画面由 Three.js 和 Remotion 在本地生成。无需另装 Blender、Roblox Studio 或素材包。

<p align="center">
  <img src="docs/shot-2.jpg" width="23%" alt="禁止挥手的告示">
  <img src="docs/shot-14.jpg" width="23%" alt="末班车站">
  <img src="docs/shot-34.jpg" width="23%" alt="两位奶奶">
  <img src="docs/shot-90.jpg" width="23%" alt="末班车司机">
</p>

**《The Last Bus》** · 110.6 秒 · 85 个镜头 · 540 × 960 · 30 fps

> In this town, there's a strange rule. Never wave at the last bus.

[示例工程](template/projects/echo) 内含完整剧本、角色、分镜、英文旁白和逐词时间轴。工作室自带 18 个音效、钢琴配乐和字幕字体。渲染示例无需 AI 账号或 API Key，也不会重新请求在线配音。

## 让助手帮你安装

如果你的助手可以操作终端，直接把下面这句话发给它。想自己安装可跳到第一步。

> 请从 https://github.com/Clara-Vale-Studio/roblox-animation 安装这个 Skill。先阅读 README，检查环境，根据我当前使用的助手选择安装命令。保留已有项目，在新工作室中用 --reuse 渲染 echo 示例，完成后给我成片路径。

## 第一步，安装

推荐 macOS。Linux 也可以用 Bash 运行。请准备 Node.js 22 以上和 npm、Python 3.12 及 venv、FFmpeg 和 ffprobe，以及支持 WebGL 的 Chrome。首次安装需要联网下载依赖，首次渲染可能还会下载浏览器。已安装 Homebrew 的 Mac 用户可按需补齐工具。

```bash
brew install node python@3.12 ffmpeg
brew install --cask google-chrome
```

**下载 ZIP 的用户**解压后，在包含 `install.sh` 的目录打开终端，执行下面最后一行即可。使用 Git 的用户可复制整段。

```bash
git clone https://github.com/Clara-Vale-Studio/roblox-animation.git
cd roblox-animation
bash install.sh codex
```

按使用的软件选择一条安装命令，双端用户直接选 `both`。

| 安装命令 | 安装内容 |
| --- | --- |
| `bash install.sh codex` | 工作室和 Codex Skill，位置为 `~/.agents/skills/blocky-3d-story-video` |
| `bash install.sh claude` | 工作室和 Claude Code Skill，位置为 `~/.claude/skills/blocky-3d-story-video` |
| `bash install.sh both` | 同时安装两端的 Skill，共用一个工作室 |
| `bash install.sh studio` | 只安装工作室，可从命令行调用，也可以让其他助手读取 [SKILL.md](SKILL.md) |

安装器会创建 **~/blocky-studio**，安装 Python 和 Node 依赖并检查 TypeScript。已有工作室和 Skill 会保留。需要第二个工作室时可执行 `bash install.sh studio "$HOME/another-studio"`。请在工作室内制作视频，保留仓库中的模板。

## 第二步，生成第一条视频

```bash
cd ~/blocky-studio
.venv/bin/python scripts/produce.py echo --reuse
```

渲染结束后打开 **~/blocky-studio/out/echo.mp4**。文件名带 `-picture` 的是无声画面中间文件。只想快速检查安装时，在命令末尾加 `--prepare-only`，会生成分镜数据、字幕时间轴和旁白音效混音，跳过视频渲染。

## 第三步，用一句话做新故事

在工作室目录里新开一个 Codex 或 Claude Code 会话，粘贴这段提示词。

> 使用 blocky-3d-story-video，帮我做一条 45 秒的英文小镇怪谈。小镇的钟每晚都会跳过一分钟，今天女孩在消失的那一分钟里看到了失踪的哥哥。请写一个有反转的原创结尾，逐镜设计动作和运镜，保持人物外形一致。指定 Microsoft Edge TTS 英文旁白，配逐词字幕、音效和轻悬疑钢琴，直接渲染 MP4 并检查成片。

已有剧本时，附上文本并说明“保留原文，按段落设计分镜”。可以用中文给助手下指令。目前自动语音对齐和逐词字幕主要针对英文。新地点和动作可参考[场景扩展指南](references/extending.md)。

### 也可以从命令行导入剧本

把英文剧本保存为工作室内的 `story.txt`，每行一个叙事节拍。为每条新视频取一个独立的英文项目名。

```bash
cd ~/blocky-studio
.venv/bin/python scripts/produce.py town --script "$PWD/story.txt" --edge
```

成片在 `out/town.mp4`。命令行只提供关键词自动选镜。需要精细分镜时，让助手按[分镜指南](references/director.md)提前写好 `projects/town/` 下的 `plan.txt`、`cast.json` 和 `direction.json`。

- **在线配音**　`--edge` 会把剧本文字发送给微软，默认音色为 `en-US-ChristopherNeural`，语速为 `+20%`。可通过 `EDGE_VOICE` 和 `EDGE_RATE` 修改。
- **使用自己的录音**　把 `--edge` 换成 `--audio "$PWD/voice.wav"`。首次本地对齐可能需要下载 Whisper 模型。
- **背景音乐**　钢琴与旁白同时起止，无淡入淡出，整体平均电平比旁白和音效的合成轨低 8 dB。加 `--no-music` 可保留旁白和音效，关闭配乐。
- **只调混音**　剧本、时间轴和画面都没变时，可用 `--reuse --remix --overwrite` 重用画面并覆盖成片。修改剧本后需要重新配音。

## 遇到问题时

| 现象 | 处理方法 |
| --- | --- |
| 找不到 Python | 用实际路径替换示例路径，执行 `PYTHON=/path/to/python3.12 bash install.sh codex`。 |
| 下载依赖中断 | 网络恢复后重试安装命令。已有完整工作室可进入该目录执行 `bash scripts/setup.sh`。 |
| 助手找不到 Skill | 确认对应目录下有 `SKILL.md`，在工作室中新开会话。 |
| 渲染卡住或内存不足 | 确认能启动 Chrome、使用 WebGL 和访问本机端口。在 Python 命令前加 `RENDER_JOBS=1`。 |
| 提示成片已存在 | 换项目名，或确认旧文件可以替换后加 `--overwrite`。 |
| 怀疑画面闪烁 | 查看项目目录下的 `frames.jpg`、`audit.json` 和 `temporal.json`。嘴型、眨眼和移动道具也可能触发提示，需回看附近几帧。 |

[详细排错](references/troubleshooting.md) · [剧本数据格式](references/story-format.md) · [Skill 说明](SKILL.md)

## 署名与许可

Clara Vale Studio · [Apache 2.0](LICENSE)。Poppins 字体遵循 [SIL Open Font License](template/public/fonts/OFL-Poppins.txt)。示例使用 Edge TTS 旁白和 Sound 生成的钢琴录音。第三方依赖和服务适用各自的条款。本项目独立开发，与 Roblox Corporation 无隶属关系。
