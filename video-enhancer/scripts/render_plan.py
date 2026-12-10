import json
import math
import subprocess
import tempfile
from pathlib import Path

def probe(path):
    raw = subprocess.check_output(["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", str(path)])
    return json.loads(raw)

def seconds(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValueError("Edit times and levels must be finite numbers.")
    return float(value)

def render(source, plan, destination, verify_output=None):
    source, destination = Path(source), Path(destination)
    if destination.exists() or source.resolve() == destination.resolve():
        raise ValueError("Choose a fresh output filename.")
    info = probe(source)
    duration = float(info["format"]["duration"])
    edits = plan.get("edits")
    if plan.get("source") != source.name or not edits:
        raise ValueError("Use a plan for this exact filename with at least one confirmed repair.")
    streams = info["streams"]
    videos = [s for s in streams if s["codec_type"] == "video" and not s.get("disposition", {}).get("attached_pic")]
    audio = [s for s in streams if s["codec_type"] == "audio"]
    frame_only = all(edit.get("op") == "restore_frame" for edit in edits)
    if len(videos) != 1 or (not frame_only and abs(float(videos[0].get("start_time", 0))) > 0.001):
        raise ValueError("This renderer needs one picture track starting at zero.")
    video = videos[0]
    patches, gains, frame_numbers = [], [], []
    for edit in edits:
        start, end = seconds(edit["start"]), seconds(edit["end"])
        if not 0 <= start < end <= duration + 0.001:
            raise ValueError("An edit lies outside the video.")
        if edit["op"] == "restore_frame":
            frame = edit["frame"]
            if not frame_only or type(frame) is not int or frame < 1:
                raise ValueError("Automatic frame repair requires positive frame indices in a dedicated pass.")
            frame_numbers.append(frame)
        elif edit["op"] == "patch":
            ref = seconds(edit["from"])
            if ref < 0 or ref + end - start > float(video.get("duration", duration)) + 0.001 or end > float(video.get("duration", duration)) + 0.001:
                raise ValueError("Picture repair or reference exceeds the picture track.")
            if max(ref, start) < min(ref + end - start, end):
                raise ValueError("Use a clean reference outside the damaged interval.")
            if any(start < b and a < end for a,b,_ in patches):
                raise ValueError("Picture repairs overlap.")
            patches.append((start, end, ref))
        elif edit["op"] == "gain":
            gain = seconds(edit["db"])
            if not audio or not -30 <= gain <= 12 or gain == 0:
                raise ValueError("Audio gain needs an audio track and a nonzero level between -30 and +12 dB.")
            if abs(float(audio[0].get("start_time", 0))) > 0.001 or end > float(audio[0].get("duration", duration)) + 0.001:
                raise ValueError("Gain repair requires the interval to lie within a zero-based audio track.")
            if any(start < b and a < end for a,b,_ in gains):
                raise ValueError("Audio edits overlap.")
            gains.append((start, end, gain))
        else:
            raise ValueError("Supported edits are patch and gain.")
    args = ["ffmpeg", "-nostdin", "-v", "error", "-xerror", "-copyts"]
    if frame_only:
        args += ["-start_at_zero"]
    args += ["-i", str(source)]
    picture_edits = len(patches) + len(frame_numbers)
    if picture_edits:
        if video["pix_fmt"] != "yuv420p" or video.get("color_transfer") in ("smpte2084", "arib-std-b67") or any(s.get("rotation", 0) for s in video.get("side_data_list", [])):
            raise ValueError("Picture patching requires unrotated 8-bit SDR yuv420p video.")
        stream = video["index"]
        outputs = "".join(f"[ref{i}]" for i in range(picture_edits))
        graph = [f"[0:{stream}]split={picture_edits+1}[base0]{outputs}"]
        for i, (start, end, ref) in enumerate(patches):
            graph += [f"[ref{i}]trim=start={ref}:duration={end-start},setpts=PTS-STARTPTS+{start}/TB[p{i}]",
                      f"[base{i}][p{i}]overlay=enable='gte(t,{start})*lt(t,{end})':eof_action=pass:repeatlast=0[base{i+1}]"]
        for i, frame in enumerate(frame_numbers):
            graph.append(f"[base{i}][ref{i}]freezeframes=first={frame}:last={frame}:replace={frame-1}[base{i+1}]")
        args += ["-filter_complex", ";".join(graph)]
    for s in streams:
        args += ["-map", f"[base{picture_edits}]" if picture_edits and s["index"] == video["index"] else f"0:{s['index']}"]
    args += ["-map_metadata", "0", "-map_chapters", "0", "-c", "copy"]
    if picture_edits:
        v = video["index"]
        args += [f"-c:{v}", "libx264", f"-crf:{v}", "17", f"-fps_mode:{v}", "passthrough"]
    if gains:
        filters = ",".join(f"volume={gain}dB:enable='gte(t,{start})*lt(t,{end})'" for start,end,gain in gains)
        args += ["-filter:a:0", filters, "-c:a:0", "aac", "-b:a:0", "256k"]
    with tempfile.TemporaryDirectory(dir=destination.parent) as temp:
        candidate = Path(temp) / "candidate.mp4"
        subprocess.run(args + ["-movflags", "+faststart", str(candidate)], check=True)
        result = probe(candidate)
        if abs(float(result["format"]["duration"]) - duration) > 0.06 or len(streams) != len(result["streams"]):
            raise ValueError("Output runtime or track count changed.")
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-xerror", "-i", str(candidate), "-map", "0:v", "-map", "0:a?", "-f", "null", "-"], check=True)
        if verify_output:
            verify_output(candidate)
        destination.hardlink_to(candidate)
    return destination
