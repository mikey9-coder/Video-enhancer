# Video Enhancer

Video Enhancer reviews videos for glitches, continuity errors, repeated movement or words, image quality, and dialogue or subtitle sync. It can return a finished video when the AI tool can access the original media, edit it, and export the full timeline.

**Install and use:** Download the [rendering skill](https://github.com/mikey9-coder/Video-enhancer/raw/refs/heads/main/video-enhancer.zip) in a terminal-enabled AI agent, attach your video (or select a generated clip the agent can access), and say **“Find and fix errors in this video and return the edited file.”** Each person supplies their own video. The automatic pass replaces isolated single-frame black flashes between closely matching frames. The agent continues reviewing other defects using its available tools.

**[One-upload repair in Colab](https://colab.research.google.com/github/mikey9-coder/Video-enhancer/blob/main/render-video.ipynb)** is available for chats without an editor. Run all cells, upload the source, and press Enter at the optional plan prompt. Compatible inputs include MOV and MP4. When a flash qualifies, the notebook returns a repaired MP4. When none qualify, it returns the original.

**[Open the copy-and-paste prompt](VIDEO-ENHANCER-PROMPT.md)** for any AI chat that accepts instructions. Paste it into the chat, then attach the video or provide the media the chat supports. This path needs no skill installer.

| Where you work | Start here | What to expect |
| --- | --- | --- |
| AI chat without skill imports | [Copy-and-paste prompt](VIDEO-ENHANCER-PROMPT.md) | Reviews accessible media, edits when tools permit, or gives a repair brief |
| Claude or another Agent Skills importer that expects a skill folder | [Portable skill ZIP](https://github.com/mikey9-coder/Video-enhancer/raw/refs/heads/main/video-enhancer-portable.zip) | The same workflow as a script-free skill |
| Gemini Chat | [Gemini Chat ZIP](https://github.com/mikey9-coder/Video-enhancer/raw/refs/heads/main/video-enhancer-gemini.zip) | A JSON repair plan for supported edits and a full-length MP4 via the linked Colab renderer |
| Codex, Gemini CLI, or another terminal-enabled agent with Python and FFmpeg | [Rendering skill ZIP](https://github.com/mikey9-coder/Video-enhancer/raw/refs/heads/main/video-enhancer.zip) | Technical checks, supported repairs, and a full export when tools and source material permit |

A skill supplies instructions. Each AI tool determines which files it can read, which tools it can run, and which outputs it can return. With stills or a transcript, the review covers the available material. A full-length export needs media editing and file output. The archives and FFmpeg tools were checked locally. Native import and end-to-end rendering vary by platform and have not been tested across all listed products.

## Claude and other Agent Skills importers

In Claude, [enable file creation and upload a custom skill](https://support.claude.com/en/articles/12512180-use-skills-in-claude) under **Customize → Skills**. Upload the portable ZIP as-is. In other Agent Skills hosts, extract it and add the `video-enhancer-portable` folder according to that host's instructions. If a chat cannot open the original MP4, supply timestamped frames and a transcript for a partial review or use the terminal-enabled edition.

## Gemini Chat

Open **Skills**, choose **Create → Upload**, and select `video-enhancer-gemini.zip`. It contains `SKILL.md` at the root and requires no bundled executables. Attach the original video in chat and invoke **Video Enhancer for Gemini Chat**.

> Review this video now. If this chat can't export the full cut, give me the timestamped repairs and a brief I can hand to a rendering agent.

**[Render Gemini’s repairs in Google Colab](https://colab.research.google.com/github/mikey9-coder/Video-enhancer/blob/main/render-video.ipynb)**. Select **Runtime → Run all**, upload the original video, and paste the JSON plan. The notebook uses FFmpeg to apply confirmed picture replacements from clean footage in the same clip and audio gain adjustments. It checks decoding, runtime, and track count before downloading the MP4. Other repairs require a capable editor or source assets.

## Rendering with Codex or a terminal-enabled agent

Extract the rendering ZIP and install the entire `video-enhancer` directory as an agent skill. The agent needs access to the uploaded video, Python, FFmpeg, and FFprobe.

> Use $video-enhancer to check this video, fix confirmed glitches and dialogue issues, and return the finished cut. Keep the original runtime and framing.

A project file, clean reference shots, a script, a subtitle file, or separate audio stems can improve the repair when they're available.

## What it checks

| Check | What the skill examines |
| --- | --- |
| Playback | Decode errors, timestamp gaps, freezes, black frames, and changes in frame cadence |
| Image quality | Encoded resolution changes and local drops in sharpness |
| Continuity | Changes to buildings, clothes, props, characters, and on-screen words |
| Repetition | Accidental visual loops, duplicated movements, and repeated dialogue |
| Dialogue and sync | Audio latency, drift, caption timing, clipped syllables, level, pacing, and delivery |

The agent inspects the footage and applies the smallest verified fix. Examples include trimming a confirmed repetition, repairing a caption cue, adjusting audio timing, or rebuilding a damaged section from clean frames. When the available media can't support a reliable repair, the agent returns the best verified export and names the remaining issue with its playback timestamp.

## Run the local tools

Requirements are Python 3.10 or newer and FFmpeg with FFprobe on your PATH. The audit uses the FFmpeg freeze, black, blur, silence, and volume filters. The audio command requires an AAC encoder. The bundled tools run locally.

```bash
python3 video-enhancer/scripts/video_qc.py audit input.mp4 > audit.json
python3 video-enhancer/scripts/video_qc.py audio input.mp4 finished.mp4 --shift-ms -120 --gain-db -2
```

The first command writes a JSON audit. The second example advances the first audio track by 120 ms and reduces its level by 2 dB while copying the picture stream. Use measured values from your own clip. The audio command writes to a new file.

Continuity, wording, delivery, and perceived sync require visual or audio evidence. The local script provides technical measurements. The agent uses its media and editing tools for judgment and repairs. Natural-sounding dialogue replacement requires a suitable alternate take or an approved voice. Rebuilding missing visual detail requires useful source material.

## Repository layout

```text
video-enhancer/
├── SKILL.md
├── agents/openai.yaml
├── references/repair-guide.md
└── scripts/video_qc.py
```
