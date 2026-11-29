"""
Core conversion logic for Live Photo to GIF conversion using FFmpeg.
"""

import os
import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import Union, Optional


class FFmpegNotFoundError(RuntimeError):
    """Raised when FFmpeg is not found in the system PATH."""

    def __init__(self):
        super().__init__(
            "FFmpeg is not installed or not found in PATH. "
            "Install FFmpeg: https://ffmpeg.org/download.html"
        )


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
    ):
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
        if not self._check_ffmpeg():
            raise FFmpegNotFoundError()

        self.fps = fps
        self.width = width
        self.loop = loop
        self.dither = dither
        self.scale_filter = scale_filter

    @staticmethod
    def _check_ffmpeg() -> bool:
        """Check if FFmpeg is available in the system PATH."""
        return shutil.which("ffmpeg") is not None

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

    def convert(
        self,
        input_path: Union[str, Path],
        output_path: Optional[Union[str, Path]] = None,
    ) -> Path:
        """
        Convert a Live Photo video to an animated GIF.

        Args:
            input_path: Path to the input video file (MOV or MP4).
            output_path: Path for the output GIF. If None, generates a name based on input.

        Returns:
            Path to the created GIF file.

        Raises:
            FileNotFoundError: If the input file does not exist.
            ValueError: If the input file is not a supported video format.
            subprocess.CalledProcessError: If FFmpeg conversion fails.
        """
        input_path = Path(input_path)

        if not input_path.exists():
            raise FileNotFoundError(f"Input file not found: {input_path}")

        if not is_live_photo_video(input_path):
            raise ValueError(
                f"Input file must be a video file (.mov, .mp4, .m4v): {input_path.name}"
            )

        if output_path is None:
            output_path = input_path.with_suffix(".gif")
        else:
            output_path = Path(output_path)

        filter_complex = self._build_filter_complex()

        cmd = [
            "ffmpeg",
            "-i",
            str(input_path),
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
            error_msg = f"FFmpeg conversion failed: {e.stderr}"
            raise subprocess.CalledProcessError(e.returncode, e.cmd, e.output, e.stderr) from e

        return output_path

    def convert_to_bytes(self, input_path: Union[str, Path]) -> bytes:
        """
        Convert a Live Photo video to GIF and return the raw bytes.

        Args:
            input_path: Path to the input video file.

        Returns:
            GIF file contents as bytes.
        """
        with tempfile.NamedTemporaryFile(suffix=".gif", delete=False) as tmp:
            tmp_path = Path(tmp.name)

        try:
            self.convert(input_path, tmp_path)
            return tmp_path.read_bytes()
        finally:
            if tmp_path.exists():
                tmp_path.unlink()


def is_live_photo_video(file_path: Union[str, Path]) -> bool:
    """
    Check if a file is a supported Live Photo video format.

    Args:
        file_path: Path to the file to check.

    Returns:
        True if the file has a supported video extension (.mov, .mp4, .m4v).
    """
    path = Path(file_path)
    lower_suffix = path.suffix.lower()
    return lower_suffix in {".mov", ".mp4", ".m4v"}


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
        input_path: Path to the input video file (MOV or MP4).
        output_path: Path for the output GIF. If None, generates a name based on input.
        fps: Output frame rate (default: 15).
        width: Max output width in pixels (default: 480).
        loop: Number of times to loop (0 = infinite, default: 0).

    Returns:
        Path to the created GIF file.

    Raises:
        FFmpegNotFoundError: If FFmpeg is not installed.
        FileNotFoundError: If the input file does not exist.
        ValueError: If the input file is not a supported video format.
        subprocess.CalledProcessError: If FFmpeg conversion fails.

    Example:
        >>> from livephoto_to_gif import convert_to_gif
        >>> output = convert_to_gif("live_photo.mov", "output.gif")
        >>> print(f"GIF created: {output}")
    """
    converter = LivePhotoToGifConverter(fps=fps, width=width, loop=loop)
    return converter.convert(input_path, output_path)
