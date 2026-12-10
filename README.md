# Video Enhancer

Choose your AI below, install its ZIP once, then attach your video. In a terminal or IDE, put the video in the workspace and select it or include its path in the same prompt. An accessible AI-generated clip works too. You can use the original video format your host accepts.

> Find and fix errors in this video. Keep the original runtime, framing, and voice, and return the repaired video.

## Download for your AI

| AI | Download | Install once |
| --- | --- | --- |
| ChatGPT | [Download ChatGPT ZIP](https://github.com/mikey9-coder/Video-enhancer/raw/refs/heads/main/downloads/Video-Enhancer-ChatGPT.zip) | In a workspace with Skills enabled, open **Plugins → Skills → Add → Upload from your computer**. |
| Claude | [Download Claude ZIP](https://github.com/mikey9-coder/Video-enhancer/raw/refs/heads/main/downloads/Video-Enhancer-Claude.zip) | Open **Customize → Skills** and upload the ZIP. Enable file creation and code execution where available. |
| Gemini Chat | [Download Gemini Chat ZIP](https://github.com/mikey9-coder/Video-enhancer/raw/refs/heads/main/downloads/Video-Enhancer-Gemini-Chat.zip) | Open **Skills → Create → Upload**. Upload this ZIP as downloaded. |
| Codex | [Download Codex ZIP](https://github.com/mikey9-coder/Video-enhancer/raw/refs/heads/main/downloads/Video-Enhancer-Codex.zip) | Extract the inner `video-enhancer` folder into your project’s `.agents/skills/` directory. |
| Claude Code | [Download Claude Code ZIP](https://github.com/mikey9-coder/Video-enhancer/raw/refs/heads/main/downloads/Video-Enhancer-Claude-Code.zip) | Extract the inner folder into `.claude/skills/` in your project. |
| Gemini CLI | [Download Gemini CLI ZIP](https://github.com/mikey9-coder/Video-enhancer/raw/refs/heads/main/downloads/Video-Enhancer-Gemini-CLI.zip) | Extract the inner folder into `.gemini/skills/` in your project. |
| Cursor Agent | [Download Cursor Agent ZIP](https://github.com/mikey9-coder/Video-enhancer/raw/refs/heads/main/downloads/Video-Enhancer-Cursor.zip) | Extract the inner folder into `.cursor/skills/` in your project. |
| GitHub Copilot CLI | [Download GitHub Copilot CLI ZIP](https://github.com/mikey9-coder/Video-enhancer/raw/refs/heads/main/downloads/Video-Enhancer-GitHub-Copilot-CLI.zip) | Extract the inner folder into `.github/skills/` in your project. |

**Which editions can return an edited file?** The seven execution-enabled packages include the repair scripts. A one-prompt export requires the host to expose the actual video file and provide a working editor. The bundled renderer needs Python 3.10+, FFmpeg, and FFprobe. Workspace settings may also require tool approval. The Gemini Chat ZIP uses instructions only. If that session provides playback but no full-timeline editor, it can review the clip and offer the external renderer.

**What gets repaired?** The automatic pass detects isolated single-frame black flashes between matching clean frames. It replaces the bad frame, checks the result, and preserves the original. The agent can apply other supported edits with available tools, including confirmed audio offset or level corrections. A suspected wardrobe change or unclear line of dialogue needs enough source evidence for a reliable correction. The agent reports unresolved issues with timestamps.

The repair path has been exercised with MOV, WebM, and MKV input. The output for a successful bundled repair is MP4. Actual upload formats, tool access, and native installation vary by host. The ZIP layouts and bundled renderer can be tested independently of live account access.

For a chat without skill imports, use the [copy-and-paste prompt](VIDEO-ENHANCER-PROMPT.md). For a session without a full-video editor, the [Colab renderer](https://colab.research.google.com/github/mikey9-coder/Video-enhancer/blob/main/render-video.ipynb) accepts a video upload. Run all cells and press Enter at the plan prompt for automatic flash repair.

## Local editor and dialogue sync

The execution-enabled ZIPs include a desktop editor and a command-line interface for agents. From the extracted skill folder, run `python scripts/editor.py` for the desktop window. It needs Python with Tk, FFmpeg, FFprobe, and FFplay for preview. Open a video to inspect its detected container, codecs, dimensions, and runtime. Preview the selected source, repair isolated flashes, or export a dialogue timing correction and preview the result.

Agents can perform the same work headlessly. The following example advances the first audio track by 150 ms. Substitute matching visible and audible cue times from the actual video.

```bash
python scripts/editor.py inspect input.mov
python scripts/editor.py align input.mov aligned.mp4 --visible 1.20 --audible 1.35
```

For a chat without execution, the linked Colab notebook can perform the timing correction using a cue pair. If the original mouth makes different sounds, changing timing alone cannot recreate the lip movements. For a short single-face shot, the optional command below runs a separately installed [Wav2Lip](https://github.com/Rudrabha/Wav2Lip) inference environment. Supply its Python executable, checkpoint and aligned speech of the same duration. Its open-source release is for noncommercial use. The ZIP includes the adapter; the engine, dependencies and weights require separate installation. Review the output before compositing it back into a full cut.

```bash
python scripts/editor.py animate face.mp4 animated.mp4 --speech dialogue.wav --engine /path/to/Wav2Lip --checkpoint /path/to/wav2lip.pth --python /path/to/model-environment/python
```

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
└── scripts/
    ├── auto_repair.py
    ├── render_plan.py
    └── video_qc.py
```

Rebuild the platform downloads from the skill sources with `python3 scripts/build_downloads.py`.
