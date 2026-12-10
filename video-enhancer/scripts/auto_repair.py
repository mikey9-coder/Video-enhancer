"""Locate isolated dark flashes between matching frames and repair the full timeline."""
import argparse
import json
from pathlib import Path
import subprocess

from render_plan import probe, render


def scan_flashes(source):
    metadata = probe(source)
    pictures = [track for track in metadata["streams"] if track["codec_type"] == "video"
                and not track.get("disposition", {}).get("attached_pic")]
    if len(pictures) != 1:
        raise ValueError("Automatic flash repair needs one picture track.")
    stream = pictures[0]["index"]
    timeline = subprocess.check_output([
        "ffprobe", "-v", "error", "-select_streams", str(stream), "-show_frames",
        "-show_entries", "frame=best_effort_timestamp_time", "-of", "json", str(source),
    ])
    times = [float(frame["best_effort_timestamp_time"]) for frame in json.loads(timeline)["frames"]]
    origin = times[0] if times else 0.0
    command = ["ffmpeg", "-v", "error", "-xerror", "-nostdin", "-i", str(source),
               "-map", f"0:{stream}", "-vf", "scale=32:18:flags=area,format=gray",
               "-fps_mode", "passthrough", "-f", "rawvideo", "-"]
    samples = 32 * 18
    found = []
    older = previous = None
    with subprocess.Popen(command, stdout=subprocess.PIPE) as process:
        for index, stamp in enumerate(times):
            current = process.stdout.read(samples)
            if len(current) != samples:
                raise ValueError("Frame and timestamp counts differ.")
            if older is not None and max(previous) <= 12:
                left, start = times[index - 2:index]
                length = stamp - start
                if (0.008 <= length <= 0.085 and abs(length - (start - left)) <= 0.0001
                        and sum(older) >= samples * 48 and sum(current) >= samples * 48
                        and sum(abs(a-b) for a,b in zip(older,current)) <= samples * 2):
                    found.append({"op": "restore_frame", "frame": index - 1,
                                  "start": round(start - origin, 6), "end": round(stamp - origin, 6)})
            older, previous = previous, current
        extra = process.stdout.read()
        if process.wait() or extra:
            raise ValueError("Video scan did not complete consistently.")
    # Repeated flashes can be an intentional transition.
    candidates = [edit for i,edit in enumerate(found)
            if (i == 0 or edit["start"] - found[i-1]["start"] > 0.5)
            and (i+1 == len(found) or found[i+1]["start"] - edit["start"] > 0.5)]
    return candidates, len(times)


def flash_candidates(source):
    return scan_flashes(source)[0]


def auto_repair(source, destination):
    source = Path(source)
    edits, frames = scan_flashes(source)
    if edits:
        targets = {edit["frame"] for edit in edits}

        def verify(candidate):
            command = ["ffmpeg", "-v", "error", "-xerror", "-nostdin", "-i", str(candidate),
                       "-map", "0:V:0", "-vf", "scale=1:1:flags=area,format=gray",
                       "-fps_mode", "passthrough", "-f", "rawvideo", "-"]
            means = subprocess.check_output(command)
            if len(means) != frames or any(means[index] < 36 for index in targets):
                raise ValueError("Export verification failed at the repaired frames.")

        render(source, {"source": source.name, "edits": edits}, destination, verify_output=verify)
    return {"output": str(destination if edits else source), "repaired": edits}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    print(json.dumps(auto_repair(args.source, args.output), indent=2))
