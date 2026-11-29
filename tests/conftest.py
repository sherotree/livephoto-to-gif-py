"""
Pytest configuration and shared fixtures for livephoto-to-gif tests.
"""

import shutil
import subprocess
from pathlib import Path

import pytest


@pytest.fixture(scope="session")
def fixtures_dir() -> Path:
    """Return the path to the test fixtures directory."""
    return Path(__file__).parent / "fixtures"


@pytest.fixture(scope="session")
def sample_mov(fixtures_dir: Path, tmp_path_factory) -> Path:
    """
    Create a sample MOV video file for testing.

    Generates a 1-second test video using FFmpeg if available.
    """
    output_path = tmp_path_factory.mktemp("fixtures") / "test_video.mov"

    if not shutil.which("ffmpeg"):
        pytest.skip("FFmpeg not available; skipping video generation")

    cmd = [
        "ffmpeg",
        "-f",
        "lavfi",
        "-i",
        "color=c=blue:s=320x240:d=1",
        "-f",
        "lavfi",
        "-i",
        "sine=frequency=1000:duration=1",
        "-pix_fmt",
        "yuv420p",
        "-y",
        str(output_path),
    ]

    try:
        subprocess.run(cmd, check=True, capture_output=True)
    except subprocess.CalledProcessError as e:
        pytest.skip(f"Could not generate test video: {e.stderr.decode()}")

    return output_path


@pytest.fixture(scope="session")
def sample_mp4(fixtures_dir: Path, tmp_path_factory) -> Path:
    """
    Create a sample MP4 video file for testing.

    Generates a 1-second test video using FFmpeg if available.
    """
    output_path = tmp_path_factory.mktemp("fixtures") / "test_video.mp4"

    if not shutil.which("ffmpeg"):
        pytest.skip("FFmpeg not available; skipping video generation")

    cmd = [
        "ffmpeg",
        "-f",
        "lavfi",
        "-i",
        "color=c=red:s=320x240:d=1",
        "-f",
        "lavfi",
        "-i",
        "sine=frequency=800:duration=1",
        "-pix_fmt",
        "yuv420p",
        "-y",
        str(output_path),
    ]

    try:
        subprocess.run(cmd, check=True, capture_output=True)
    except subprocess.CalledProcessError as e:
        pytest.skip(f"Could not generate test video: {e.stderr.decode()}")

    return output_path


@pytest.fixture
def output_dir(tmp_path: Path) -> Path:
    """Create a temporary directory for test outputs."""
    output = tmp_path / "output"
    output.mkdir(exist_ok=True)
    return output


@pytest.fixture(scope="session")
def ffmpeg_available() -> bool:
    """Check if FFmpeg is available in the system."""
    return shutil.which("ffmpeg") is not None
