#!/usr/bin/env python3
"""Audit a local video or repair a confirmed audio offset and level."""

import argparse
import itertools
import json
import math
from pathlib import Path
import re
from statistics import median
import subprocess
import tempfile


def run(program, *args, check=True):
    try:
        result = subprocess.run(
            [program, "-hide_banner", *map(str, args)],
            capture_output=True, text=True, encoding="utf-8", errors="replace",
        )
    except FileNotFoundError as error:
        raise ValueError(f"{program} is required on PATH") from error
    if check and result.returncode:
        raise ValueError(result.stderr.strip()[-3000:] or f"{program} failed")
    return result


def probe(path, *args):
    result = run("ffprobe", "-v", "error", *args, "-of", "json", path)
    return json.loads(result.stdout)


def number(value):
    try:
        result = float(value)
    except (TypeError, ValueError):
        return None
    return result if math.isfinite(result) else None


def primary_tracks(info):
    streams = info.get("streams", [])
    video = next(
        (stream for stream in streams if stream["codec_type"] == "video"
         and not stream.get("disposition", {}).get("attached_pic")),
        None,
    )
    if video is None:
        raise ValueError("No playable video stream found")
    audio = next((stream for stream in streams if stream["codec_type"] == "audio"), None)
    return video, audio


def frame_checks(frames, video_start):
    times = []
    sizes = []
    last_size = None
    stamps_missing = 0
    for frame in frames:
        timestamp = number(frame.get("best_effort_timestamp_time"))
        size = (frame["width"], frame["height"])
        if size != last_size:
            sizes.append({"start_s": timestamp, "width": size[0], "height": size[1]})
            last_size = size
        if timestamp is None:
            stamps_missing += 1
        else:
            times.append(timestamp)

    steps = [right - left for left, right in itertools.pairwise(times)]
    positive_steps = [step for step in steps if step > 0]
    typical = median(positive_steps) if positive_steps else None
    gaps = []
    non_increasing = []
    for index, step in enumerate(steps):
        after = round(times[index], 6)
        if step <= 0:
            non_increasing.append(after)
        elif typical and step > max(1.75 * typical, typical + 0.012):
            gaps.append({"after_s": after, "gap_s": round(step, 6)})

    return {
        "decoded_frames": len(frames),
        "median_frame_interval_s": round(typical, 6) if typical else None,
        "gap_candidates": gaps,
        "non_increasing_timestamps_s": non_increasing,
        "frames_without_timestamps": stamps_missing,
        "encoded_dimension_segments": sizes,
        "first_video_frame_s": times[0] if times else video_start,
    }


def summarize_blur(samples):
    windows = []
    for second, group in itertools.groupby(samples, key=lambda item: math.floor(item[0])):
        scores = [score for _, score in group if score >= 0]
        if scores:
            windows.append({"start_s": second, "median_blur_score": round(median(scores), 3)})
    return windows


def filter_signals(log, origin):
    signals = {"freeze_candidates": [], "black_candidates": [], "silence_candidates": []}
    interval_starts = {}
    blur_time = None
    samples = []
    for line in log.splitlines():
        matches = dict(re.findall(r"(freeze_start|freeze_end|black_start|black_end|silence_start|silence_end)\s*:\s*([-\d.eE+]+)", line))
        for label, raw_value in matches.items():
            kind, event = label.split("_")
            value = float(raw_value) + origin
            if event == "start":
                interval_starts[kind] = value
            elif kind in interval_starts:
                signals[f"{kind}_candidates"].append({
                    "start_s": round(interval_starts.pop(kind), 6), "end_s": round(value, 6)
                })
        point = re.search(r"pts_time:([-\d.eE+]+)", line)
        if point and "Parsed_metadata" in line:
            blur_time = float(point[1])
        sample = re.search(r"lavfi\.blur=(\S+)", line)
        score = number(sample[1]) if sample else None
        if score is not None and blur_time is not None:
            samples.append((blur_time + origin, score))
    for kind, start in interval_starts.items():
        signals[f"{kind}_candidates"].append({"start_s": round(start, 6), "end_s": None})
    signals["blur_by_second"] = summarize_blur(samples)
    for label in ("mean_volume", "max_volume"):
        match = re.search(rf"\b{label}:\s*([-\d.]+) dB", log)
        signals[label + "_dbfs"] = float(match[1]) if match else None
    return signals


def audit(path):
    info = probe(path, "-show_format", "-show_streams", "-show_chapters")
    video, audio = primary_tracks(info)
    frames = probe(
        path, "-select_streams", str(video["index"]), "-show_frames",
        "-show_entries", "frame=best_effort_timestamp_time,width,height",
    ).get("frames", [])
    checks = frame_checks(frames, number(video.get("start_time")))
    video_start = checks["first_video_frame_s"]
    audio_start = number(audio.get("start_time")) if audio else None
    origin = number(info["format"].get("start_time")) or 0.0
    arguments = [
        "-nostdin", "-nostats", "-i", path, "-map", f"0:{video['index']}",
        "-vf", "freezedetect=n=-50dB:d=0.35,blackdetect=d=0.12,blurdetect,metadata=mode=print:key=lavfi.blur",
    ]
    if audio:
        arguments += [
            "-map", f"0:{audio['index']}",
            "-af", "silencedetect=n=-45dB:d=0.35,volumedetect",
        ]
    analysis = run("ffmpeg", *arguments, "-f", "null", "-", check=False)
    # FFmpeg's default input timestamp normalization subtracts the container start.
    signals = filter_signals(analysis.stderr, origin)
    strict = run(
        "ffmpeg", "-v", "error", "-xerror", "-nostdin", "-i", path,
        "-map", f"0:{video['index']}", "-map", "0:a:0?", "-f", "null", "-", check=False,
    )
    return {
        "input": str(path),
        "timestamp_origin_s": origin,
        "duration_s": number(info["format"].get("duration")),
        "streams": info["streams"],
        "chapters": info.get("chapters", []),
        "frame_checks": checks,
        "signals": signals,
        "stream_start_difference_s": (
            round(audio_start - video_start, 6)
            if video_start is not None and audio_start is not None else None
        ),
        "analysis_completed": analysis.returncode == 0,
        "analysis_error": analysis.stderr[-2500:] if analysis.returncode else None,
        "strict_decode_ok": strict.returncode == 0,
        "decode_messages": strict.stderr.strip()[-4000:],
    }


def repair_audio(source, output, shift_ms, gain_db):
    if output.suffix.lower() not in {".mp4", ".mov", ".mkv"}:
        raise ValueError("Choose an MP4, MOV, or MKV destination")
    if output.exists() or output == source:
        raise ValueError("Choose a new destination")
    info = probe(source, "-show_streams", "-show_format")
    video, audio = primary_tracks(info)
    if not audio:
        raise ValueError("No audio stream to repair")
    if not shift_ms and not gain_db:
        raise ValueError("Specify a measured shift or gain adjustment")

    duration = number(audio.get("duration"))
    if shift_ms and (duration is None or duration <= abs(shift_ms) / 1000):
        raise ValueError("A known audio duration longer than the shift is required")

    filters = []
    if shift_ms > 0:
        filters.append(f"adelay={shift_ms}:all=1")
    elif shift_ms < 0:
        offset = -shift_ms / 1000
        filters += [f"atrim=start={offset}", f"asetpts=PTS-{offset}/TB"]
    if shift_ms:
        filters += ["apad", f"atrim=duration={duration:.9f}"]
    if gain_db:
        filters.append(f"volume={gain_db}dB")

    with tempfile.TemporaryDirectory(dir=output.parent) as directory:
        temporary = Path(directory) / output.name
        run(
            "ffmpeg", "-nostdin", "-v", "error", "-xerror", "-i", source, "-map", "0",
            "-map_metadata", "0", "-map_chapters", "0", "-c", "copy", "-c:a:0", "aac",
            "-b:a:0", "256k", "-filter:a:0", ",".join(filters), temporary,
        )
        output_info = probe(temporary, "-show_format", "-show_streams")
        output_video, output_audio = primary_tracks(output_info)
        original_length = number(info["format"].get("duration"))
        new_length = number(output_info["format"].get("duration"))
        if (not output_audio or len(info["streams"]) != len(output_info["streams"])
                or (video["width"], video["height"]) != (output_video["width"], output_video["height"])
                or (original_length and (new_length is None or abs(original_length - new_length) > 0.06))):
            raise ValueError("Repair changed stream count, picture size, or runtime")
        run(
            "ffmpeg", "-v", "error", "-xerror", "-nostdin", "-i", temporary,
            "-map", f"0:{output_video['index']}", "-map", f"0:{output_audio['index']}",
            "-f", "null", "-",
        )
        output.hardlink_to(temporary)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    audit_parser = commands.add_parser("audit", help="Emit an evidence-only JSON audit")
    audit_parser.add_argument("input", type=Path)
    audio_parser = commands.add_parser("audio", help="Apply a reviewed constant offset or gain")
    audio_parser.add_argument("input", type=Path)
    audio_parser.add_argument("output", type=Path)
    audio_parser.add_argument("--shift-ms", type=int, default=0, help="Positive delays the audio")
    audio_parser.add_argument("--gain-db", type=float, default=0)
    args = parser.parse_args()
    try:
        source = args.input.resolve(strict=True)
        if not source.is_file():
            raise ValueError("Input must be a local video file")
        if args.command == "audit":
            print(json.dumps(audit(source), indent=2, allow_nan=False))
        else:
            if not math.isfinite(args.gain_db) or abs(args.gain_db) > 30:
                raise ValueError("Gain must be finite and between -30 and +30 dB")
            repair_audio(source, args.output.resolve(), args.shift_ms, args.gain_db)
    except (OSError, ValueError) as error:
        parser.exit(1, f"video_qc: {error}\n")


if __name__ == "__main__":
    main()
