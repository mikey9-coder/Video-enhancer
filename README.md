# Video Enhancer

Video Enhancer reviews uploaded videos for glitches, continuity, repeated movement or words, image quality, and dialogue or subtitle sync. Choose a download based on where you want to use it.

| Where you work | Download | Output |
| --- | --- | --- |
| Gemini Chat | [Video Enhancer for Gemini Chat (ZIP)](https://github.com/mikey9-coder/Video-enhancer/raw/refs/heads/main/video-enhancer-gemini.zip) | A timestamped review and a repair brief ready for a rendering agent |
| Codex or another agent with a terminal and FFmpeg | [Video Enhancer with FFmpeg tools (ZIP)](https://github.com/mikey9-coder/Video-enhancer/raw/refs/heads/main/video-enhancer.zip) | Technical checks, supported repairs, and a verified full-length export when the source and tools allow it |

## Gemini Chat

Open **Skills**, choose **Create → Upload**, and select `video-enhancer-gemini.zip`. It contains `SKILL.md` at the root and requires no bundled executables. Attach the original video in chat and invoke **Video Enhancer for Gemini Chat**.

> Review this video now. If this chat can't export the full cut, give me the timestamped repairs and a brief I can hand to a rendering agent.

A Gemini Chat skill can guide the review. A full-length render requires an environment that can edit and export the complete timeline. To get a finished MP4, give the original video and the brief to a rendering agent with FFmpeg. You can also start directly with the rendering edition.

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
