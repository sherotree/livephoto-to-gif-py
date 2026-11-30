"""
Core conversion logic for Live Photo to GIF conversion using FFmpeg.
"""

from __future__ import annotations

import shutil
import subprocess
import tempfile
import zipfile
from pathlib import Path
from typing import Optional, Union


class FFmpegNotFoundError(RuntimeError):
    """Raised when FFmpeg is not found in the system PATH."""

    def __init__(self) -> None:
        super().__init__(
            "FFmpeg is not installed or not found in PATH. "
            "Install FFmpeg: https://ffmpeg.org/download.html"
        )


class ConversionError(RuntimeError):
    """Raised when FFmpeg fails to convert a video to GIF."""

    def __init__(self, message: str, stderr: str = "") -> None:
        self.stderr = stderr
        detail = message
        if stderr:
            detail = f"{message}\n{stderr.strip()}"
        super().__init__(detail)


VIDEO_EXTENSIONS = {".mov", ".mp4", ".m4v"}
LIVP_EXTENSIONS = {".livp"}
SUPPORTED_EXTENSIONS = VIDEO_EXTENSIONS | LIVP_EXTENSIONS


def ensure_ffmpeg() -> None:
    """Raise FFmpegNotFoundError when ffmpeg is missing from PATH."""
    if shutil.which("ffmpeg") is None:
        raise FFmpegNotFoundError()


def is_live_photo_video(file_path: Union[str, Path]) -> bool:
    """
    Check if a file is a supported Live Photo video or .livp container.

    Args:
        file_path: Path to the file to check.

    Returns:
        True if the file has a supported extension (.mov, .mp4, .m4v, .livp).
    """
    return Path(file_path).suffix.lower() in SUPPORTED_EXTENSIONS


def extract_video_from_livp(livp_path: Union[str, Path], dest_dir: Union[str, Path]) -> Path:
    """
    Extract the embedded video from a .livp ZIP-style Live Photo container.

    .livp files (common on some Android Live Photo exports) are ZIP archives
    that typically contain a still image plus a short .mov/.mp4/.m4v clip.

    Args:
        livp_path: Path to the .livp file.
        dest_dir: Directory where extracted files should be written.

    Returns:
        Path to the extracted video file.

    Raises:
        FileNotFoundError: If the .livp file does not exist.
        ValueError: If the archive is invalid or contains no video.
    """
    livp_path = Path(livp_path)
    dest_dir = Path(dest_dir)

    if not livp_path.exists():
        raise FileNotFoundError(f"Input file not found: {livp_path}")

    if not zipfile.is_zipfile(livp_path):
        raise ValueError(f"Not a valid .livp (ZIP) archive: {livp_path.name}")

    dest_dir.mkdir(parents=True, exist_ok=True)

    with zipfile.ZipFile(livp_path, "r") as zf:
        video_members = [
            name
            for name in zf.namelist()
            if Path(name).suffix.lower() in VIDEO_EXTENSIONS and not name.endswith("/")
        ]
        if not video_members:
            raise ValueError(
                f"No video (.mov/.mp4/.m4v) found inside .livp archive: {livp_path.name}"
            )

        # Prefer the first video member; Live Photo containers usually have one clip.
        member = video_members[0]
        extracted = zf.extract(member, path=dest_dir)
        return Path(extracted)


class LivePhotoToGifConverter:
    """
    Converter for transforming Live Photo videos into animated GIFs.

    Uses FFmpeg with palettegen for high-quality, optimized GIF output.
    """

    def __init__(
        self,
        fps: int = 15,
        width: int = 480,
        loop: int = 0,
        dither: str = "bayer",
        scale_filter: str = "lanczos",
    ) -> None:
        """
        Initialize the converter with output parameters.

        Args:
            fps: Output frame rate (default: 15).
            width: Max output width in pixels; height scales proportionally (default: 480).
            loop: Number of times to loop (0 = infinite, default: 0).
            dither: FFmpeg dithering algorithm (default: "bayer").
            scale_filter: FFmpeg scaling filter (default: "lanczos").

        Raises:
            FFmpegNotFoundError: If FFmpeg is not found in the system PATH.
        """
        ensure_ffmpeg()

        if fps <= 0:
            raise ValueError("fps must be a positive integer")
        if width <= 0:
            raise ValueError("width must be a positive integer")
        if loop < 0:
            raise ValueError("loop must be >= 0")

        self.fps = fps
        self.width = width
        self.loop = loop
        self.dither = dither
        self.scale_filter = scale_filter

    def _build_filter_complex(self) -> str:
        """
        Build the FFmpeg filter_complex string for optimized GIF conversion.

        Returns a two-pass filter: palettegen followed by paletteuse.
        """
        return (
            f"fps={self.fps},"
            f"scale={self.width}:-1:flags={self.scale_filter},"
            f"split[s0][s1];"
            f"[s0]palettegen=stats_mode=diff[p];"
            f"[s1][p]paletteuse=dither={self.dither}"
        )

    def _resolve_video_input(self, input_path: Path, work_dir: Path) -> Path:
        """Return a path to a video file, extracting from .livp when needed."""
        suffix = input_path.suffix.lower()
        if suffix in VIDEO_EXTENSIONS:
            return input_path
        if suffix in LIVP_EXTENSIONS:
            return extract_video_from_livp(input_path, work_dir)
        raise ValueError(
            f"Input file must be a video (.mov, .mp4, .m4v) or .livp: {input_path.name}"
        )

    def convert(
        self,
        input_path: Union[str, Path],
        output_path: Optional[Union[str, Path]] = None,
    ) -> Path:
        """
        Convert a Live Photo video (or .livp container) to an animated GIF.

        Args:
            input_path: Path to the input video file (.mov/.mp4/.m4v) or .livp.
            output_path: Path for the output GIF. If None, generates a name based on input.

        Returns:
            Path to the created GIF file.

        Raises:
            FileNotFoundError: If the input file does not exist.
            ValueError: If the input file is not a supported format.
            ConversionError: If FFmpeg conversion fails.
            FFmpegNotFoundError: If FFmpeg becomes unavailable.
        """
        ensure_ffmpeg()
        input_path = Path(input_path)

        if not input_path.exists():
            raise FileNotFoundError(f"Input file not found: {input_path}")

        if not is_live_photo_video(input_path):
            raise ValueError(
                f"Input file must be a video (.mov, .mp4, .m4v) or .livp: {input_path.name}"
            )

        if output_path is None:
            output_path = input_path.with_suffix(".gif")
        else:
            output_path = Path(output_path)

        output_path.parent.mkdir(parents=True, exist_ok=True)

        with tempfile.TemporaryDirectory(prefix="livephoto_to_gif_") as tmp:
            video_path = self._resolve_video_input(input_path, Path(tmp))
            self._run_ffmpeg(video_path, output_path)

        return output_path

    def _run_ffmpeg(self, video_path: Path, output_path: Path) -> None:
        """Invoke FFmpeg to encode an animated GIF."""
        filter_complex = self._build_filter_complex()
        cmd = [
            "ffmpeg",
            "-hide_banner",
            "-loglevel",
            "error",
            "-i",
            str(video_path),
            "-vf",
            filter_complex,
            "-loop",
            str(self.loop),
            "-y",
            str(output_path),
        ]

        try:
            subprocess.run(
                cmd,
                check=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
            )
        except subprocess.CalledProcessError as e:
            raise ConversionError(
                f"FFmpeg conversion failed for {video_path.name}",
                stderr=e.stderr or "",
            ) from e

        if not output_path.exists() or output_path.stat().st_size == 0:
            raise ConversionError(f"FFmpeg produced no output GIF: {output_path}")

    def convert_to_bytes(self, input_path: Union[str, Path]) -> bytes:
        """
        Convert a Live Photo video to GIF and return the raw bytes.

        Args:
            input_path: Path to the input video file or .livp container.

        Returns:
            GIF file contents as bytes.
        """
        with tempfile.TemporaryDirectory(prefix="livephoto_to_gif_bytes_") as tmp:
            tmp_path = Path(tmp) / "output.gif"
            self.convert(input_path, tmp_path)
            return tmp_path.read_bytes()


def convert_to_gif(
    input_path: Union[str, Path],
    output_path: Optional[Union[str, Path]] = None,
    fps: int = 15,
    width: int = 480,
    loop: int = 0,
) -> Path:
    """
    Convenience function to convert a Live Photo video to GIF.

    Args:
        input_path: Path to the input video file (.mov/.mp4/.m4v) or .livp.
        output_path: Path for the output GIF. If None, generates a name based on input.
        fps: Output frame rate (default: 15).
        width: Max output width in pixels (default: 480).
        loop: Number of times to loop (0 = infinite, default: 0).

    Returns:
        Path to the created GIF file.

    Raises:
        FFmpegNotFoundError: If FFmpeg is not installed.
        FileNotFoundError: If the input file does not exist.
        ValueError: If the input file is not a supported format.
        ConversionError: If FFmpeg conversion fails.

    Example:
        >>> from livephoto_to_gif import convert_to_gif
        >>> output = convert_to_gif("live_photo.mov", "output.gif")
        >>> print(f"GIF created: {output}")
    """
    converter = LivePhotoToGifConverter(fps=fps, width=width, loop=loop)
    return converter.convert(input_path, output_path)
