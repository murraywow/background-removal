"""Remove backgrounds from supported files under the repository's input folder."""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parent.parent
INPUT_DIR = REPO_ROOT / "input"
OUTPUT_DIR = REPO_ROOT / "output"
IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".heic", ".heif"}
VIDEO_EXTENSIONS = {".mp4", ".mov", ".webm", ".ogg", ".gif"}


def make_ffmpeg_available() -> dict[str, str]:
    """Expose system or project FFmpeg/ffprobe binaries to subprocesses."""
    env = os.environ.copy()
    if shutil.which("ffmpeg", path=env.get("PATH")) and shutil.which(
        "ffprobe", path=env.get("PATH")
    ):
        return env

    try:
        import ffmpeg_downloader
    except ImportError as exc:
        raise RuntimeError(
            "FFmpeg/ffprobe were not found. Run scripts\\setup.ps1 to install them."
        ) from exc

    ffmpeg_dir = Path(ffmpeg_downloader.ffmpeg_dir)
    scripts_dir = Path(sys.executable).resolve().parent
    env["PATH"] = os.pathsep.join(
        (str(ffmpeg_dir), str(scripts_dir), env.get("PATH", ""))
    )
    return env


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Remove backgrounds from every supported file in input/ (recursively)."
    )
    parser.add_argument(
        "--model",
        choices=("u2net", "u2net_human_seg", "u2netp"),
        default=None,
        help="Model to use; defaults to BackgroundRemover's general-purpose u2net model.",
    )
    parser.add_argument(
        "--alpha-matting",
        action="store_true",
        help="Enable alpha matting for finer edges (slower).",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    if not INPUT_DIR.is_dir():
        print(f"Input folder not found: {INPUT_DIR}", file=sys.stderr)
        return 1

    files = sorted(
        path
        for path in INPUT_DIR.rglob("*")
        if path.is_file() and path.suffix.lower() in IMAGE_EXTENSIONS | VIDEO_EXTENSIONS
    )
    if not files:
        print("No supported images or videos found in input/.")
        return 0

    try:
        process_env = make_ffmpeg_available()
    except RuntimeError as exc:
        print(str(exc), file=sys.stderr)
        return 1

    succeeded = 0
    skipped = 0
    failed = 0
    for source in files:
        relative = source.relative_to(INPUT_DIR)
        is_video = source.suffix.lower() in VIDEO_EXTENSIONS
        output_suffix = ".mov" if is_video else ".png"
        destination = OUTPUT_DIR / relative.parent / f"{source.name}.no-background{output_suffix}"
        destination.parent.mkdir(parents=True, exist_ok=True)

        if destination.exists():
            print(f"Skipping existing output: {destination.relative_to(REPO_ROOT)}")
            skipped += 1
            continue

        command = [
            sys.executable,
            "-m",
            "backgroundremover.cmd.cli",
            "-i",
            str(source),
        ]
        if args.model:
            command.extend(("-m", args.model))
        if args.alpha_matting:
            command.append("-a")
        if is_video:
            command.append("-tv")
        command.extend(("-o", str(destination)))

        print(f"Processing: {relative}")
        try:
            result = subprocess.run(command, cwd=REPO_ROOT, env=process_env, check=False)
        except OSError as exc:
            print(f"Could not start processor for {relative}: {exc}", file=sys.stderr)
            failed += 1
            continue

        if result.returncode == 0 and destination.is_file():
            print(f"Saved: {destination.relative_to(REPO_ROOT)}")
            succeeded += 1
        else:
            print(f"Processing failed: {relative}", file=sys.stderr)
            failed += 1

    print(f"Finished: {succeeded} succeeded, {skipped} skipped, {failed} failed.")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())