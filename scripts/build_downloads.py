"""Rebuild the per-host ZIP downloads and the original distribution archives."""
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
HOSTS = {
    "ChatGPT": "Use the attached video or an accessible generated clip in this chat. Resolve the actual attachment using the workspace file tools. Run the bundled scripts in the execution environment when available, then attach the verified output file to your reply.",
    "Claude": "Use the attached video or a video available in the current file workspace. Use available code execution and file creation tools to run the bundled scripts and return the verified video as an output file.",
    "Codex": "Resolve the user's attachment or workspace video. Run the bundled scripts from the installed skill directory using the terminal and link the verified output file.",
    "Claude-Code": "Resolve the supplied video path in the workspace. Use the terminal to run the bundled scripts from the installed skill directory and return the verified output path.",
    "Gemini-CLI": "Use the supplied workspace video. Resolve script paths from the activated skill directory, run the local repair tools with the shell tool, and return the verified output path.",
    "Cursor": "Use the video referenced in the workspace. Run the bundled scripts in the agent terminal and return a link to the verified output in the workspace.",
    "GitHub-Copilot-CLI": "Use the video supplied in the local workspace. Run the bundled scripts with the CLI's shell tools and return the verified output path.",
}


def source_files(folder):
    return {path.relative_to(folder).as_posix(): path.read_bytes()
            for path in sorted(folder.rglob("*"))
            if path.is_file() and "__pycache__" not in path.parts and path.suffix != ".pyc"}


def archive(path, files, folder=""):
    path.parent.mkdir(parents=True, exist_ok=True)
    with ZipFile(path, "w") as out:
        for name, data in sorted(files.items()):
            member = ZipInfo(folder + name)
            member.compress_type = ZIP_DEFLATED
            member.external_attr = 0o100644 << 16
            out.writestr(member, data)


def main():
    core = source_files(ROOT / "video-enhancer")
    gemini = source_files(ROOT / "video-enhancer-gemini")
    downloads = ROOT / "downloads"
    archive(ROOT / "video-enhancer.zip", core, "video-enhancer/")
    archive(ROOT / "video-enhancer-gemini.zip", gemini)
    archive(downloads / "Video-Enhancer-Gemini-Chat.zip", gemini)
    for host, instructions in HOSTS.items():
        files = core.copy()
        body = files["SKILL.md"].decode().replace("# Video Enhancer\n", "# Video Enhancer\n\n" + instructions + "\n", 1)
        files["SKILL.md"] = body.encode()
        if host not in {"ChatGPT", "Codex"}:
            del files["agents/openai.yaml"]
        archive(downloads / f"Video-Enhancer-{host}.zip", files, "video-enhancer/")


if __name__ == "__main__":
    main()
