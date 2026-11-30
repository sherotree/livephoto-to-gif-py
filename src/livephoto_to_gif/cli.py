"""Command-line interface for livephoto-to-gif."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from livephoto_to_gif import __version__
from livephoto_to_gif.core import (
    ConversionError,
    FFmpegNotFoundError,
    convert_to_gif,
)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="livephoto-to-gif",
        description="Convert a Live Photo video (.mov/.mp4/.m4v/.livp) into an animated GIF.",
    )
    parser.add_argument("input", help="Input video or .livp path")
    parser.add_argument(
        "-o",
        "--output",
        help="Output GIF path (default: same name as input with .gif)",
    )
    parser.add_argument("--fps", type=int, default=15, help="Output frame rate (default: 15)")
    parser.add_argument(
        "--width",
        type=int,
        default=480,
        help="Max output width in pixels; height scales (default: 480)",
    )
    parser.add_argument(
        "--loop",
        type=int,
        default=0,
        help="GIF loop count (0 = infinite, default: 0)",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        output = convert_to_gif(
            args.input,
            output_path=args.output,
            fps=args.fps,
            width=args.width,
            loop=args.loop,
        )
    except FFmpegNotFoundError as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    except (FileNotFoundError, ValueError, ConversionError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 1

    print(Path(output))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
