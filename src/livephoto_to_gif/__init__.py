"""
livephoto-to-gif: Python library to convert Live Photo videos into animated GIFs.

This library provides a simple API for converting Live Photo videos (MOV/MP4)
into optimized animated GIFs using FFmpeg.
"""

from livephoto_to_gif.core import (
    LivePhotoToGifConverter,
    convert_to_gif,
    is_live_photo_video,
    FFmpegNotFoundError,
)

__version__ = "0.1.0"
__all__ = [
    "LivePhotoToGifConverter",
    "convert_to_gif",
    "is_live_photo_video",
    "FFmpegNotFoundError",
]
