"""Pytest configuration and shared fixtures for livephoto-to-gif tests."""

import shutil
from pathlib import Path

import pytest


@pytest.fixture(scope="session")
def fixtures_dir() -> Path:
    """Return the path to the committed test fixtures directory."""
    return Path(__file__).parent / "fixtures"


@pytest.fixture(scope="session")
def sample_mov(fixtures_dir: Path) -> Path:
    """Path to the committed sample .mov fixture."""
    path = fixtures_dir / "sample.mov"
    if not path.exists():
        pytest.skip(f"Missing fixture: {path}")
    return path


@pytest.fixture(scope="session")
def sample_mp4(fixtures_dir: Path) -> Path:
    """Path to the committed sample .mp4 fixture."""
    path = fixtures_dir / "sample.mp4"
    if not path.exists():
        pytest.skip(f"Missing fixture: {path}")
    return path


@pytest.fixture(scope="session")
def sample_livp(fixtures_dir: Path) -> Path:
    """Path to the committed sample .livp fixture (ZIP with embedded MOV)."""
    path = fixtures_dir / "sample.livp"
    if not path.exists():
        pytest.skip(f"Missing fixture: {path}")
    return path


@pytest.fixture
def output_dir(tmp_path: Path) -> Path:
    """Create a temporary directory for test outputs."""
    output = tmp_path / "output"
    output.mkdir(exist_ok=True)
    return output


@pytest.fixture(scope="session")
def ffmpeg_available() -> bool:
    """Check if FFmpeg is available in the system PATH."""
    return shutil.which("ffmpeg") is not None
