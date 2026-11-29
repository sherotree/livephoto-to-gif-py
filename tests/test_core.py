"""
Tests for the core conversion functionality.
"""

import shutil
import subprocess
from pathlib import Path

import pytest

from livephoto_to_gif import (
    LivePhotoToGifConverter,
    convert_to_gif,
    is_live_photo_video,
    FFmpegNotFoundError,
)


class TestIsLivePhotoVideo:
    """Tests for the is_live_photo_video function."""

    def test_mov_extension(self):
        """Test that .mov files are recognized."""
        assert is_live_photo_video("video.mov") is True
        assert is_live_photo_video("VIDEO.MOV") is True
        assert is_live_photo_video(Path("path/to/video.mov")) is True

    def test_mp4_extension(self):
        """Test that .mp4 files are recognized."""
        assert is_live_photo_video("video.mp4") is True
        assert is_live_photo_video("VIDEO.MP4") is True
        assert is_live_photo_video(Path("path/to/video.mp4")) is True

    def test_m4v_extension(self):
        """Test that .m4v files are recognized."""
        assert is_live_photo_video("video.m4v") is True
        assert is_live_photo_video("VIDEO.M4V") is True

    def test_unsupported_extensions(self):
        """Test that non-video files are not recognized."""
        assert is_live_photo_video("image.jpg") is False
        assert is_live_photo_video("document.pdf") is False
        assert is_live_photo_video("archive.zip") is False
        assert is_live_photo_video("video.avi") is False


class TestLivePhotoToGifConverter:
    """Tests for the LivePhotoToGifConverter class."""

    def test_init_success(self, ffmpeg_available):
        """Test that the converter initializes successfully when FFmpeg is available."""
        if not ffmpeg_available:
            pytest.skip("FFmpeg not available")

        converter = LivePhotoToGifConverter()
        assert converter.fps == 15
        assert converter.width == 480
        assert converter.loop == 0

    def test_init_custom_parameters(self, ffmpeg_available):
        """Test initialization with custom parameters."""
        if not ffmpeg_available:
            pytest.skip("FFmpeg not available")

        converter = LivePhotoToGifConverter(fps=10, width=320, loop=5)
        assert converter.fps == 10
        assert converter.width == 320
        assert converter.loop == 5

    def test_init_without_ffmpeg(self, monkeypatch):
        """Test that initialization fails gracefully when FFmpeg is not available."""
        monkeypatch.setattr(shutil, "which", lambda x: None)

        with pytest.raises(FFmpegNotFoundError) as exc_info:
            LivePhotoToGifConverter()

        assert "FFmpeg is not installed" in str(exc_info.value)

    def test_build_filter_complex(self, ffmpeg_available):
        """Test the FFmpeg filter complex string generation."""
        if not ffmpeg_available:
            pytest.skip("FFmpeg not available")

        converter = LivePhotoToGifConverter(fps=20, width=640)
        filter_str = converter._build_filter_complex()

        assert "fps=20" in filter_str
        assert "scale=640:-1" in filter_str
        assert "palettegen" in filter_str
        assert "paletteuse" in filter_str

    def test_convert_mov_to_gif(self, ffmpeg_available, sample_mov, output_dir):
        """Test converting a MOV file to GIF."""
        if not ffmpeg_available:
            pytest.skip("FFmpeg not available")

        converter = LivePhotoToGifConverter()
        output_path = output_dir / "output.gif"

        result = converter.convert(sample_mov, output_path)

        assert result == output_path
        assert output_path.exists()
        assert output_path.stat().st_size > 0
        assert output_path.suffix == ".gif"

    def test_convert_mp4_to_gif(self, ffmpeg_available, sample_mp4, output_dir):
        """Test converting an MP4 file to GIF."""
        if not ffmpeg_available:
            pytest.skip("FFmpeg not available")

        converter = LivePhotoToGifConverter()
        output_path = output_dir / "output.gif"

        result = converter.convert(sample_mp4, output_path)

        assert result == output_path
        assert output_path.exists()
        assert output_path.stat().st_size > 0

    def test_convert_auto_output_path(self, ffmpeg_available, sample_mov, tmp_path):
        """Test that output path is generated automatically if not provided."""
        if not ffmpeg_available:
            pytest.skip("FFmpeg not available")

        input_path = tmp_path / "test.mov"
        shutil.copy(sample_mov, input_path)

        converter = LivePhotoToGifConverter()
        result = converter.convert(input_path)

        expected_path = tmp_path / "test.gif"
        assert result == expected_path
        assert expected_path.exists()

    def test_convert_nonexistent_file(self, ffmpeg_available):
        """Test that converting a nonexistent file raises FileNotFoundError."""
        if not ffmpeg_available:
            pytest.skip("FFmpeg not available")

        converter = LivePhotoToGifConverter()

        with pytest.raises(FileNotFoundError):
            converter.convert("nonexistent.mov")

    def test_convert_invalid_format(self, ffmpeg_available, tmp_path):
        """Test that converting a non-video file raises ValueError."""
        if not ffmpeg_available:
            pytest.skip("FFmpeg not available")

        invalid_file = tmp_path / "test.txt"
        invalid_file.write_text("not a video")

        converter = LivePhotoToGifConverter()

        with pytest.raises(ValueError) as exc_info:
            converter.convert(invalid_file)

        assert "must be a video file" in str(exc_info.value)

    def test_convert_to_bytes(self, ffmpeg_available, sample_mov):
        """Test converting a video to GIF bytes."""
        if not ffmpeg_available:
            pytest.skip("FFmpeg not available")

        converter = LivePhotoToGifConverter()
        gif_bytes = converter.convert_to_bytes(sample_mov)

        assert isinstance(gif_bytes, bytes)
        assert len(gif_bytes) > 0
        assert gif_bytes.startswith(b"GIF89a") or gif_bytes.startswith(b"GIF87a")

    def test_convert_with_custom_fps(self, ffmpeg_available, sample_mov, output_dir):
        """Test conversion with custom frame rate."""
        if not ffmpeg_available:
            pytest.skip("FFmpeg not available")

        converter = LivePhotoToGifConverter(fps=10)
        output_path = output_dir / "output_10fps.gif"

        result = converter.convert(sample_mov, output_path)
        assert result.exists()

    def test_convert_with_custom_width(self, ffmpeg_available, sample_mov, output_dir):
        """Test conversion with custom width."""
        if not ffmpeg_available:
            pytest.skip("FFmpeg not available")

        converter = LivePhotoToGifConverter(width=240)
        output_path = output_dir / "output_240w.gif"

        result = converter.convert(sample_mov, output_path)
        assert result.exists()


class TestConvenienceFunctions:
    """Tests for the convenience functions."""

    def test_convert_to_gif_basic(self, ffmpeg_available, sample_mov, output_dir):
        """Test the convert_to_gif convenience function."""
        if not ffmpeg_available:
            pytest.skip("FFmpeg not available")

        output_path = output_dir / "convenience.gif"
        result = convert_to_gif(sample_mov, output_path)

        assert result == output_path
        assert output_path.exists()
        assert output_path.stat().st_size > 0

    def test_convert_to_gif_with_options(self, ffmpeg_available, sample_mov, output_dir):
        """Test the convert_to_gif function with custom options."""
        if not ffmpeg_available:
            pytest.skip("FFmpeg not available")

        output_path = output_dir / "custom.gif"
        result = convert_to_gif(sample_mov, output_path, fps=20, width=320)

        assert result == output_path
        assert output_path.exists()

    def test_convert_to_gif_auto_output(self, ffmpeg_available, sample_mov, tmp_path):
        """Test convert_to_gif with automatic output path generation."""
        if not ffmpeg_available:
            pytest.skip("FFmpeg not available")

        input_path = tmp_path / "auto.mov"
        shutil.copy(sample_mov, input_path)

        result = convert_to_gif(input_path)

        expected_path = tmp_path / "auto.gif"
        assert result == expected_path
        assert expected_path.exists()

    def test_convert_to_gif_without_ffmpeg(self, monkeypatch, sample_mov, output_dir):
        """Test that convert_to_gif fails gracefully without FFmpeg."""
        monkeypatch.setattr(shutil, "which", lambda x: None)

        output_path = output_dir / "fail.gif"

        with pytest.raises(FFmpegNotFoundError):
            convert_to_gif(sample_mov, output_path)


class TestEdgeCases:
    """Tests for edge cases and error handling."""

    def test_pathlib_path_input(self, ffmpeg_available, sample_mov, output_dir):
        """Test that Path objects work as input."""
        if not ffmpeg_available:
            pytest.skip("FFmpeg not available")

        output_path = Path(output_dir) / "pathlib.gif"
        result = convert_to_gif(Path(sample_mov), output_path)

        assert result.exists()

    def test_string_path_input(self, ffmpeg_available, sample_mov, output_dir):
        """Test that string paths work as input."""
        if not ffmpeg_available:
            pytest.skip("FFmpeg not available")

        output_path = str(output_dir / "string.gif")
        result = convert_to_gif(str(sample_mov), output_path)

        assert Path(result).exists()

    def test_overwrite_existing_gif(self, ffmpeg_available, sample_mov, output_dir):
        """Test that existing GIF files are overwritten."""
        if not ffmpeg_available:
            pytest.skip("FFmpeg not available")

        output_path = output_dir / "overwrite.gif"

        output_path.write_bytes(b"old data")
        original_size = output_path.stat().st_size

        convert_to_gif(sample_mov, output_path)

        assert output_path.exists()
        assert output_path.stat().st_size != original_size
