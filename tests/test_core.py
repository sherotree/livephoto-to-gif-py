"""Tests for the core conversion functionality."""

import shutil
import zipfile
from pathlib import Path

import pytest

from livephoto_to_gif import (
    ConversionError,
    FFmpegNotFoundError,
    LivePhotoToGifConverter,
    convert_to_gif,
    extract_video_from_livp,
    is_live_photo_video,
)
from livephoto_to_gif.cli import main as cli_main


class TestIsLivePhotoVideo:
    """Tests for the is_live_photo_video function."""

    def test_mov_extension(self):
        assert is_live_photo_video("video.mov") is True
        assert is_live_photo_video("VIDEO.MOV") is True
        assert is_live_photo_video(Path("path/to/video.mov")) is True

    def test_mp4_extension(self):
        assert is_live_photo_video("video.mp4") is True
        assert is_live_photo_video("VIDEO.MP4") is True
        assert is_live_photo_video(Path("path/to/video.mp4")) is True

    def test_m4v_extension(self):
        assert is_live_photo_video("video.m4v") is True
        assert is_live_photo_video("VIDEO.M4V") is True

    def test_livp_extension(self):
        assert is_live_photo_video("photo.livp") is True
        assert is_live_photo_video("PHOTO.LIVP") is True

    def test_unsupported_extensions(self):
        assert is_live_photo_video("image.jpg") is False
        assert is_live_photo_video("document.pdf") is False
        assert is_live_photo_video("archive.zip") is False
        assert is_live_photo_video("video.avi") is False


class TestExtractLivp:
    """Tests for .livp container extraction."""

    def test_extract_video_from_livp(self, sample_livp, tmp_path):
        video = extract_video_from_livp(sample_livp, tmp_path)
        assert video.exists()
        assert video.suffix.lower() == ".mov"
        assert video.stat().st_size > 0

    def test_extract_missing_file(self, tmp_path):
        with pytest.raises(FileNotFoundError):
            extract_video_from_livp(tmp_path / "missing.livp", tmp_path)

    def test_extract_invalid_archive(self, tmp_path):
        bad = tmp_path / "bad.livp"
        bad.write_bytes(b"not a zip")
        with pytest.raises(ValueError, match="Not a valid .livp"):
            extract_video_from_livp(bad, tmp_path)

    def test_extract_archive_without_video(self, tmp_path):
        livp = tmp_path / "empty.livp"
        with zipfile.ZipFile(livp, "w") as zf:
            zf.writestr("still.jpg", b"jpeg-bytes")
        with pytest.raises(ValueError, match="No video"):
            extract_video_from_livp(livp, tmp_path / "out")


class TestLivePhotoToGifConverter:
    """Tests for the LivePhotoToGifConverter class."""

    def test_init_success(self, ffmpeg_available):
        if not ffmpeg_available:
            pytest.skip("FFmpeg not available")

        converter = LivePhotoToGifConverter()
        assert converter.fps == 15
        assert converter.width == 480
        assert converter.loop == 0

    def test_init_custom_parameters(self, ffmpeg_available):
        if not ffmpeg_available:
            pytest.skip("FFmpeg not available")

        converter = LivePhotoToGifConverter(fps=10, width=320, loop=5)
        assert converter.fps == 10
        assert converter.width == 320
        assert converter.loop == 5

    def test_init_invalid_parameters(self, ffmpeg_available):
        if not ffmpeg_available:
            pytest.skip("FFmpeg not available")

        with pytest.raises(ValueError, match="fps"):
            LivePhotoToGifConverter(fps=0)
        with pytest.raises(ValueError, match="width"):
            LivePhotoToGifConverter(width=-1)
        with pytest.raises(ValueError, match="loop"):
            LivePhotoToGifConverter(loop=-2)

    def test_init_without_ffmpeg(self, monkeypatch):
        monkeypatch.setattr(shutil, "which", lambda x: None)

        with pytest.raises(FFmpegNotFoundError) as exc_info:
            LivePhotoToGifConverter()

        assert "FFmpeg is not installed" in str(exc_info.value)

    def test_build_filter_complex(self, ffmpeg_available):
        if not ffmpeg_available:
            pytest.skip("FFmpeg not available")

        converter = LivePhotoToGifConverter(fps=20, width=640)
        filter_str = converter._build_filter_complex()

        assert "fps=20" in filter_str
        assert "scale=640:-1" in filter_str
        assert "palettegen" in filter_str
        assert "paletteuse" in filter_str

    def test_convert_mov_to_gif(self, ffmpeg_available, sample_mov, output_dir):
        if not ffmpeg_available:
            pytest.skip("FFmpeg not available")

        converter = LivePhotoToGifConverter()
        output_path = output_dir / "output.gif"

        result = converter.convert(sample_mov, output_path)

        assert result == output_path
        assert output_path.exists()
        assert output_path.stat().st_size > 0
        assert output_path.suffix == ".gif"
        assert output_path.read_bytes().startswith(b"GIF8")

    def test_convert_mp4_to_gif(self, ffmpeg_available, sample_mp4, output_dir):
        if not ffmpeg_available:
            pytest.skip("FFmpeg not available")

        converter = LivePhotoToGifConverter()
        output_path = output_dir / "output.gif"

        result = converter.convert(sample_mp4, output_path)

        assert result == output_path
        assert output_path.exists()
        assert output_path.stat().st_size > 0

    def test_convert_livp_to_gif(self, ffmpeg_available, sample_livp, output_dir):
        if not ffmpeg_available:
            pytest.skip("FFmpeg not available")

        converter = LivePhotoToGifConverter()
        output_path = output_dir / "from_livp.gif"

        result = converter.convert(sample_livp, output_path)

        assert result == output_path
        assert output_path.exists()
        assert output_path.read_bytes().startswith(b"GIF8")

    def test_convert_auto_output_path(self, ffmpeg_available, sample_mov, tmp_path):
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
        if not ffmpeg_available:
            pytest.skip("FFmpeg not available")

        converter = LivePhotoToGifConverter()

        with pytest.raises(FileNotFoundError):
            converter.convert("nonexistent.mov")

    def test_convert_invalid_format(self, ffmpeg_available, tmp_path):
        if not ffmpeg_available:
            pytest.skip("FFmpeg not available")

        invalid_file = tmp_path / "test.txt"
        invalid_file.write_text("not a video")

        converter = LivePhotoToGifConverter()

        with pytest.raises(ValueError) as exc_info:
            converter.convert(invalid_file)

        assert "must be a video" in str(exc_info.value)

    def test_convert_to_bytes(self, ffmpeg_available, sample_mov):
        if not ffmpeg_available:
            pytest.skip("FFmpeg not available")

        converter = LivePhotoToGifConverter()
        gif_bytes = converter.convert_to_bytes(sample_mov)

        assert isinstance(gif_bytes, bytes)
        assert len(gif_bytes) > 0
        assert gif_bytes.startswith(b"GIF89a") or gif_bytes.startswith(b"GIF87a")

    def test_convert_with_custom_fps(self, ffmpeg_available, sample_mov, output_dir):
        if not ffmpeg_available:
            pytest.skip("FFmpeg not available")

        converter = LivePhotoToGifConverter(fps=10)
        output_path = output_dir / "output_10fps.gif"

        result = converter.convert(sample_mov, output_path)
        assert result.exists()

    def test_convert_with_custom_width(self, ffmpeg_available, sample_mov, output_dir):
        if not ffmpeg_available:
            pytest.skip("FFmpeg not available")

        converter = LivePhotoToGifConverter(width=240)
        output_path = output_dir / "output_240w.gif"

        result = converter.convert(sample_mov, output_path)
        assert result.exists()

    def test_conversion_error_on_corrupt_video(self, ffmpeg_available, tmp_path, output_dir):
        if not ffmpeg_available:
            pytest.skip("FFmpeg not available")

        corrupt = tmp_path / "corrupt.mov"
        corrupt.write_bytes(b"not a real mov file")

        converter = LivePhotoToGifConverter()
        with pytest.raises(ConversionError, match="FFmpeg conversion failed"):
            converter.convert(corrupt, output_dir / "fail.gif")


class TestConvenienceFunctions:
    """Tests for the convenience functions."""

    def test_convert_to_gif_basic(self, ffmpeg_available, sample_mov, output_dir):
        if not ffmpeg_available:
            pytest.skip("FFmpeg not available")

        output_path = output_dir / "convenience.gif"
        result = convert_to_gif(sample_mov, output_path)

        assert result == output_path
        assert output_path.exists()
        assert output_path.stat().st_size > 0

    def test_convert_to_gif_with_options(self, ffmpeg_available, sample_mov, output_dir):
        if not ffmpeg_available:
            pytest.skip("FFmpeg not available")

        output_path = output_dir / "custom.gif"
        result = convert_to_gif(sample_mov, output_path, fps=20, width=320)

        assert result == output_path
        assert output_path.exists()

    def test_convert_to_gif_auto_output(self, ffmpeg_available, sample_mov, tmp_path):
        if not ffmpeg_available:
            pytest.skip("FFmpeg not available")

        input_path = tmp_path / "auto.mov"
        shutil.copy(sample_mov, input_path)

        result = convert_to_gif(input_path)

        expected_path = tmp_path / "auto.gif"
        assert result == expected_path
        assert expected_path.exists()

    def test_convert_to_gif_livp(self, ffmpeg_available, sample_livp, output_dir):
        if not ffmpeg_available:
            pytest.skip("FFmpeg not available")

        result = convert_to_gif(sample_livp, output_dir / "livp.gif")
        assert result.exists()

    def test_convert_to_gif_without_ffmpeg(self, monkeypatch, sample_mov, output_dir):
        monkeypatch.setattr(shutil, "which", lambda x: None)

        with pytest.raises(FFmpegNotFoundError):
            convert_to_gif(sample_mov, output_dir / "fail.gif")


class TestEdgeCases:
    """Tests for edge cases and error handling."""

    def test_pathlib_path_input(self, ffmpeg_available, sample_mov, output_dir):
        if not ffmpeg_available:
            pytest.skip("FFmpeg not available")

        output_path = Path(output_dir) / "pathlib.gif"
        result = convert_to_gif(Path(sample_mov), output_path)

        assert result.exists()

    def test_string_path_input(self, ffmpeg_available, sample_mov, output_dir):
        if not ffmpeg_available:
            pytest.skip("FFmpeg not available")

        output_path = str(output_dir / "string.gif")
        result = convert_to_gif(str(sample_mov), output_path)

        assert Path(result).exists()

    def test_overwrite_existing_gif(self, ffmpeg_available, sample_mov, output_dir):
        if not ffmpeg_available:
            pytest.skip("FFmpeg not available")

        output_path = output_dir / "overwrite.gif"
        output_path.write_bytes(b"old data")
        original_size = output_path.stat().st_size

        convert_to_gif(sample_mov, output_path)

        assert output_path.exists()
        assert output_path.stat().st_size != original_size


class TestCLI:
    """Tests for the command-line interface."""

    def test_cli_success(self, ffmpeg_available, sample_mov, output_dir, capsys):
        if not ffmpeg_available:
            pytest.skip("FFmpeg not available")

        out = output_dir / "cli.gif"
        code = cli_main([str(sample_mov), "-o", str(out)])
        captured = capsys.readouterr()

        assert code == 0
        assert out.exists()
        assert str(out) in captured.out

    def test_cli_missing_input(self, ffmpeg_available, output_dir, capsys):
        if not ffmpeg_available:
            pytest.skip("FFmpeg not available")

        code = cli_main([str(output_dir / "missing.mov"), "-o", str(output_dir / "x.gif")])
        captured = capsys.readouterr()

        assert code == 1
        assert "error:" in captured.err

    def test_cli_without_ffmpeg(self, monkeypatch, sample_mov, output_dir, capsys):
        monkeypatch.setattr(shutil, "which", lambda x: None)

        code = cli_main([str(sample_mov), "-o", str(output_dir / "x.gif")])
        captured = capsys.readouterr()

        assert code == 2
        assert "FFmpeg" in captured.err
