# Roblox Animation Skill

[Download the ZIP at Clara Vale Studio](https://claravale.studio/skills/roblox-animation#get-top) · [Install from GitHub](#1-install-once) · [Directing guide](references/director.md)

Turn a story idea or a script into a vertical, narrated 3D short. The **Roblox Animation Skill** guides Codex, Claude Code or Google Antigravity through writing, staging, rendering and reviewing the film. Three.js builds the scenes and Remotion renders them locally. No Blender, Roblox Studio or external asset pack is required.

<p align="center">
  <img src="docs/shot-2.jpg" width="23%" alt="The no-waving rule">
  <img src="docs/shot-14.jpg" width="23%" alt="The bus stop">
  <img src="docs/shot-34.jpg" width="23%" alt="Two grandmothers">
  <img src="docs/shot-90.jpg" width="23%" alt="The driver">
</p>

**The Last Bus** · 110.6 seconds · 85 shots · 540 × 960 · 30 fps
“In this town, there's a strange rule. Never wave at the last bus.”

The [sample project](template/projects/echo) includes the script, cast, camera plan, narration and word timing. The studio includes 18 sound effects, a piano track and a caption font. You can render the sample without an AI account, a TTS request or an API key.

## Install with a prompt

If your agent has terminal access, give it this prompt. For a manual install, skip to step 1.

> Install https://github.com/Clara-Vale-Studio/roblox-animation for the agent I am using. Read the README, check the prerequisites, run the matching installer, then render echo with --reuse in the new studio. Preserve existing projects and show me the finished MP4.

## 1. Install once

Use macOS or Linux with Bash, Node.js 22+ and npm, Python 3.12 with venv, FFmpeg including ffprobe, and a WebGL-capable Chrome. The first install downloads dependencies. Remotion may download a browser on the first render. On macOS with Homebrew, install any missing tools with the relevant commands below.

```bash
brew install node python@3.12 ffmpeg
brew install --cask google-chrome
```

Choose one path.

- **ZIP** · [Get Roblox Animation from Clara Vale Studio](https://claravale.studio/skills/roblox-animation#get-top). Enter your email, unzip the download and open a terminal in the folder containing `install.sh`. Pick one command from the table below.
- **GitHub** · Clone this repository. The example installs for Codex. Replace the final command with your agent’s command from the table.

```bash
git clone https://github.com/Clara-Vale-Studio/roblox-animation.git
cd roblox-animation
bash install.sh codex
```

Choose **one** installation target.

| Command | What gets installed |
| --- | --- |
| `bash install.sh codex` | Studio and skill in `~/.agents/skills/roblox-animation` |
| `bash install.sh claude` | Studio and skill in `~/.claude/skills/roblox-animation` |
| `bash install.sh both` | Studio with Codex and Claude Code |
| `bash install.sh antigravity` | Open the studio folder in Google Antigravity. Its workspace skill lives in `.agents/skills/roblox-animation`. |
| `bash install.sh studio` | Studio alone for the CLI or another agent that can read [SKILL.md](SKILL.md) |

The installer creates **~/roblox-animation-studio**, installs local Python and Node dependencies and checks TypeScript. Existing installations are protected. To choose a new workspace, pass its path as a second argument, for example `bash install.sh studio "$HOME/another-studio"`. Keep your work in the studio so it stays separate from the template.

## 2. Render the included film

```bash
cd ~/roblox-animation-studio
.venv/bin/python scripts/produce.py echo --reuse
```

Open **out/echo.mp4**. The intermediate `echo-picture.mp4` is silent. For a quick check before rendering, append `--prepare-only`. This builds the shot plan, captions and audio mix without rendering video.

## 3. Make your own film

Start a new Codex, Claude Code or Google Antigravity session in the studio. Paste this prompt.

> Use roblox-animation to create a 45-second mystery. Every night the town clock skips one minute. Tonight a girl sees her missing brother in that minute. Write an original ending, direct each shot, keep the cast consistent, use Microsoft Edge TTS, add word captions and quiet piano, render the MP4, and check the finished video.

The agent writes the story and shot plan. For an existing script, attach the text and ask the agent to preserve it. The agent can extend the [scene library](references/extending.md) for a new setting.

### Command line

Save a script as `story.txt` in the studio, one story beat per line. Pick a new project name for each run.

```bash
cd ~/roblox-animation-studio
.venv/bin/python scripts/produce.py town --script "$PWD/story.txt" --edge
```

Open `out/town.mp4`. Without a plan, the CLI uses a limited keyword-based shot picker. For precise staging, create `projects/town/plan.txt`, `cast.json` and `direction.json` before rendering. See the [shot syntax and presets](references/director.md).

- **Edge TTS** sends script text to Microsoft. Defaults are `en-US-ChristopherNeural` and `+20%`.
- **Your own recording** works with `--audio "$PWD/voice.wav"` in place of `--edge`. Local alignment may download a Whisper model on first use.
- **Music** starts and stops with speech without fades. The piano averages 8 dB below the combined narration and effects. Use `--no-music` for voice and effects only.
- **Audio edits** can reuse the existing picture with `--reuse --remix --overwrite` when script and timing are unchanged. This replaces the final MP4. Generate a new voice track when the script changes.

## Troubleshooting

| Symptom | Action |
| --- | --- |
| Missing Python | Run `PYTHON=/path/to/python3.12 bash install.sh codex` with the actual executable path. |
| Download interrupted | Restore connectivity and repeat the install command. In an existing studio run `bash scripts/setup.sh`. |
| Skill missing | Restart the agent in the studio and check its skill folder for `SKILL.md`. |
| Render fails or runs out of memory | Allow local Chrome, WebGL and localhost access. Retry with `RENDER_JOBS=1` before the Python command. |
| Existing output | Use a new project name or add `--overwrite` only if the previous MP4 is disposable. |
| Possible flicker | Inspect `projects/echo/frames.jpg`, `audit.json` and `temporal.json` for the demo. Moving faces can trigger a flag. Review nearby frames. |

[More troubleshooting](references/troubleshooting.md) · [Story format](references/story-format.md) · [Skill instructions](SKILL.md)

## Credits

Clara Vale Studio · [Apache 2.0](LICENSE). Poppins is distributed under the [SIL Open Font License](template/public/fonts/OFL-Poppins.txt). The sample uses Edge TTS narration and a piano recording generated with Sound. External libraries and services have their own terms. This is an independent project unaffiliated with Roblox Corporation.
