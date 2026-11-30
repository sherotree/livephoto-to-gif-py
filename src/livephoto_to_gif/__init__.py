"""
livephoto-to-gif: Python library to convert Live Photo videos into animated GIFs.

This library provides a simple API for converting Live Photo videos (MOV/MP4)
and .livp containers into optimized animated GIFs using FFmpeg.
"""

from livephoto_to_gif.core import (
    ConversionError,
    FFmpegNotFoundError,
    LivePhotoToGifConverter,
    convert_to_gif,
    extract_video_from_livp,
    is_live_photo_video,
)

__version__ = "0.1.0"
__all__ = [
    "LivePhotoToGifConverter",
    "convert_to_gif",
    "is_live_photo_video",
    "extract_video_from_livp",
    "ConversionError",
    "FFmpegNotFoundError",
]
