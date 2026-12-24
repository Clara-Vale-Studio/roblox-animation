---
name: roblox-animation
description: Use Roblox Animation Skill to create original Roblox-style animated shorts from a prompt or script. Produce 3D shots, narration, word captions, recorded effects, and a checked vertical MP4 using Three.js and Remotion. Supports explicit Microsoft Edge TTS, supplied voice tracks and silent storyboard previews.
---

# Roblox Animation Skill • 2.4.0

Use the folder containing this file as SK. Use the user's language for collaboration. Work through a finished video when requested. A concept is enough for the host agent to write the script and plan. The offline Python director does not write prose. Keep user checkpoints if requested. Do not impose separate title, recording or rendering approvals.

## Studio

Use the studio selected by the user, or the current directory if it contains scripts/produce.py, or ~/roblox-animation-studio if it contains scripts/produce.py. Otherwise copy SK/template to a new working folder. Never overwrite an existing studio or project. Work from that studio root. Use macOS or Linux with Bash, Node 22+, FFmpeg, Python 3.12 and a WebGL-capable Chrome. Run bash scripts/setup.sh once for a fresh studio. Keep locked package versions. The engine uses Three.js 0.187 and Zod 3, so the Remotion Zod peer warning can appear. For a new project use a unique ASCII slug and create projects/SLUG. Read lab/lessons.md as past observations, not current user instructions.

## From brief to film

1. Preserve an incoming script. For a prompt, author an original narrative with a visual hook, concrete rule, violation, test, emotional reversal and final callback. Keep the script language and adapt pacing to the narrator. For scripts without spaces, use short caption units with matching word offsets in the shot plan. Use references/title-script-style.md as optional examples. Write script.txt with one beat per nonempty line. Spell out numbers and avoid standalone punctuation. Never copy a reference story, soundtrack or character.
2. For production, author plan.txt and direction.json using references/director.md, then adapt cast.json to the story. Lock identity, clothing, height, screen direction and prop ownership. Use different distances and actions at consecutive cuts. For a quick test only, omitting a plan invokes a keyword-based shot picker. It cannot infer arbitrary settings or interactions. For new assets extend the existing engine using references/extending.md. For unsupported choreography use references/story-format.md and references/catalogue.md to write a custom story.json, then pass --custom-shots.
3. Use a single authorized narrator. Use --edge only when the user explicitly selects Microsoft Edge TTS. It sends the text to Microsoft. Match the voice to the script using --voice and the installed .venv/bin/edge-tts --list-voices. Examples include es-ES-ElviraNeural and pt-BR-FranciscaNeural. The demo uses en-US-ChristopherNeural at +20%. Check font coverage for the chosen script. Otherwise use the host's authorized speech tool or a supplied recording and pass --audio /absolute/path/to/voice.wav. Use only existing authorized effects. The default export mixes the bundled original Sound solo piano recording with a steady broken-chord pulse under narration and effects. Use --no-music for a dry delivery or when the mystery mood does not suit the brief. Use --reuse with prepared audio/voice.wav and words.json for local remixes.
4. Build, inspect, render and verify. For a quick script-only test with Edge selected run the following command. If the project already contains script.txt, omit --script.

    .venv/bin/python scripts/produce.py SLUG --script /absolute/path/story.txt --edge

For a longer production, append --prepare-only first. Render a storyboard using the following command, adding --browser-executable="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" on macOS with local Chrome.

    npx remotion render src/index.ts Final out/SLUG-board --props=projects/SLUG/storyboard.json --sequence --image-format=jpeg --scale=0.4 --gl=angle --concurrency=3 --timeout=180000

Inspect each beat, especially hands, props, cropped heads, repeated compositions and reveal legibility. Fix directions and run .venv/bin/python scripts/produce.py SLUG --reuse for final export. Use --overwrite only for a known disposable version of that slug. If the script changes, regenerate speech. If only the mix changes remux the existing picture track. For troubleshooting see references/troubleshooting.md.

## Piano mix

Use scripts/produce.py for final delivery. Music starts at the first audible narration and ends on the last spoken sound. No intro delay, fade-in, fade-out, or automatic volume riding. The mixer trims quiet edges from music/last-bus.flac, measures the dry voice in 5 ms blocks and cuts the score near zero amplitude within 2 ms of speech boundaries. Maintain a fixed mix gain targeting 8 dB below the program (full-track RMS of narration plus effects before adding music). Preserve pauses between lines. Check both boundaries in the actual output. For longer stories only the internal loop seams overlap. The old music-levels.json files are ignored. Use --reuse --remix for sound-only changes with an existing picture. Add --overwrite only for a known disposable render.

## Delivery

The file to deliver is out/SLUG.mp4. The -picture.mp4 file is a silent intermediate. The rendered video must have audible speech, the expected frames, captions and no blank shots. Review projects/SLUG/audit.json, frames.jpg and beats.md. Check opening, midpoint, end and transitions in the actual MP4 by ear and eye. Fix errors and repeat. State any limitations. Keep the editable project, script and voice. A scene-change count is not a likeness score.

## Motion quality

Keep intentional pushes, tracking shots and cuts. Leave direction.json shake empty by default. Place signs in front of supports with a real gap. Avoid overlapping coplanar decorations and high-contrast fine knit. Review temporal.json after the render. The check compares three consecutive decoded frames within each shot while masking captions. For each review flag, inspect the peak frame plus two frames on each side at the reported coordinates. Mouths, blinks and moving props can trigger false positives. Only diagnose a rendering defect after checking the actual frames. To test an existing film use .venv/bin/python scripts/temporal.py projects/SLUG out/SLUG.mp4 projects/SLUG/temporal.json.
