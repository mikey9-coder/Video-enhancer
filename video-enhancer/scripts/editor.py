"""Local Video Enhancer editor and agent-facing commands."""
import argparse
import json
import math
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from auto_repair import auto_repair
from render_plan import probe
from video_qc import primary_tracks, repair_audio


def identify(path):
    data = probe(path)
    video, audio = primary_tracks(data)
    brand = data["format"].get("tags", {}).get("major_brand", "").strip()
    container = data["format"]["format_long_name"]
    if "mp4" in data["format"]["format_name"].split(","):
        if brand in {"isom", "mp41", "mp42", "avc1", "M4V"} or brand.startswith("iso"):
            container = "MP4"
        elif brand == "qt":
            container = "QuickTime MOV"
    return {"container": container, "major_brand": brand, "formats": data["format"]["format_name"],
            "duration_s": float(data["format"]["duration"]), "video_codec": video["codec_name"],
            "size": [video["width"], video["height"]], "audio_codec": audio["codec_name"] if audio else None}


def align(source, output, visible, audible):
    duration = identify(source)["duration_s"]
    if not all(math.isfinite(t) and 0 <= t < duration for t in (visible, audible)):
        raise ValueError("Choose matching events within the source timeline.")
    shift = round((visible - audible) * 1000)
    if not shift:
        raise ValueError("These landmarks already coincide.")
    repair_audio(source, output, shift, 0)
    return {"output": str(output), "shift_ms": shift}


def animate(source, speech, output, engine, checkpoint, python):
    # Stage fixed media names for the upstream inference program.
    source_info = identify(source)
    sound = probe(speech)
    if not any(s["codec_type"] == "audio" for s in sound["streams"]):
        raise ValueError("Supply a speech recording.")
    duration = float(sound["format"]["duration"])
    if abs(duration - source_info["duration_s"]) > 0.08:
        raise ValueError("Provide a single face shot and dialogue with matching durations.")
    if output.exists() or output.suffix.lower() != ".mp4":
        raise ValueError("Choose a new .mp4 destination.")
    script = (engine / "inference.py").resolve(strict=True)
    weights = checkpoint.resolve(strict=True)
    with tempfile.TemporaryDirectory(dir=output.parent) as tmp:
        work = Path(tmp).resolve()
        (work / "temp").mkdir()
        shutil.copyfile(source, work / "face.mp4")
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", str(speech), "-map", "0:a:0",
                        "-ac", "1", "-ar", "16000", str(work / "speech.wav")], check=True)
        subprocess.run([python, str(script), "--checkpoint_path", str(weights), "--face", "face.mp4",
                        "--audio", "speech.wav", "--outfile", "result.mp4"], cwd=work, check=True)
        result = work / "result.mp4"
        info = identify(result)
        if not info["audio_codec"] or abs(info["duration_s"] - duration) > 0.15 or info["size"] != source_info["size"]:
            raise ValueError("Generated shot failed the audio, duration, or frame-size check.")
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-xerror", "-i", str(result),
                        "-map", "0:v:0", "-map", "0:a:0", "-f", "null", "-"], check=True)
        output.hardlink_to(result)
    return {"output": str(output), "review": "Inspect mouth motion against the supplied speech."}


def desktop():
    import tkinter as tk
    from tkinter import filedialog, messagebox, ttk
    root = tk.Tk()
    root.title("Video Enhancer")
    path = tk.StringVar()
    visible, audible = tk.StringVar(value="0"), tk.StringVar(value="0")
    status = tk.StringVar(value="Open a video to inspect its tracks.")
    pane = ttk.Frame(root, padding=18)
    pane.grid()
    def perform(action):
        try:
            source = Path(path.get())
            if action == "open":
                selected = filedialog.askopenfilename(title="Choose a video")
                if selected:
                    details = identify(Path(selected))
                    path.set(selected)
                    status.set(f"{details['container']} | {details['size']} | {details['duration_s']:.2f}s | audio: {details['audio_codec']}")
                return
            if not source.is_file():
                raise ValueError("Open a video first.")
            if action == "preview":
                subprocess.Popen(["ffplay", "-autoexit", "-loglevel", "error", str(source.resolve())])
                return
            name = filedialog.asksaveasfilename(initialfile=source.stem+"-edited.mp4", defaultextension=".mp4")
            if name:
                result = (align(source, Path(name), float(visible.get()), float(audible.get()))
                          if action == "sync" else auto_repair(source, Path(name)))
                path.set(result["output"])
                status.set("Selected for preview: " + result["output"])
        except Exception as error:
            messagebox.showerror("Video Enhancer", str(error))
    for i,(label,action) in enumerate([("Open video","open"),("Preview selected video","preview"),("Repair flashes","repair")]):
        ttk.Button(pane,text=label,command=lambda a=action:perform(a)).grid(row=0,column=i)
    for i,(label,var) in enumerate([("Visible mouth cue (seconds)",visible),("Matching sound (seconds)",audible)]):
        ttk.Label(pane,text=label).grid(row=i+1,column=0,sticky="w")
        ttk.Entry(pane,textvariable=var).grid(row=i+1,column=1)
    ttk.Button(pane,text="Export timing correction",command=lambda:perform("sync")).grid(row=3,column=0,columnspan=2)
    ttk.Label(pane,textvariable=status,wraplength=520).grid(row=4,column=0,columnspan=3)
    root.mainloop()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command")
    for name in ["inspect", "align", "animate"]:
        cmd = commands.add_parser(name)
        cmd.add_argument("source", type=Path)
        if name != "inspect":
            cmd.add_argument("output", type=Path)
        if name == "align":
            cmd.add_argument("--visible", type=float, required=True)
            cmd.add_argument("--audible", type=float, required=True)
        if name == "animate":
            cmd.add_argument("--speech", type=Path, required=True)
            cmd.add_argument("--engine", type=Path, required=True)
            cmd.add_argument("--checkpoint", type=Path, required=True)
            cmd.add_argument("--python", default=sys.executable)
    args = parser.parse_args()
    if args.command is None:
        return desktop()
    if args.command == "inspect":
        result = identify(args.source)
    elif args.command == "align":
        result = align(args.source, args.output, args.visible, args.audible)
    else:
        result = animate(args.source, args.speech, args.output, args.engine, args.checkpoint, args.python)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
