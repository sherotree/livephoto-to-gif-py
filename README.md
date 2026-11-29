# livephoto-to-gif

[**Live Photo to GIF**](https://www.uwarp.design/livephoto-to-gif) — free browser tool for converting Live Photo videos into animated GIFs (the reference UI for this library).

Offline Python library for converting Live Photo videos (MOV/MP4) into optimized animated GIFs using FFmpeg.

Package: **`livephoto-to-gif`** on PyPI (`0.1.0`).

## System Requirements

**FFmpeg must be installed** on your system and available in your PATH.

- **macOS**: `brew install ffmpeg`
- **Ubuntu/Debian**: `apt install ffmpeg`
- **Windows**: Download from [ffmpeg.org](https://ffmpeg.org/download.html)

The library will raise `FFmpegNotFoundError` if FFmpeg is not found.

## Install

```bash
pip install livephoto-to-gif
```

## Quick start

```python
from livephoto_to_gif import convert_to_gif

# Convert a Live Photo video to GIF
convert_to_gif("live_photo.mov", "output.gif")

# Or let it auto-generate the output filename
convert_to_gif("live_photo.mov")  # creates live_photo.gif
```

## API

### Class API

| Method | Description |
| --- | --- |
| `LivePhotoToGifConverter(fps=15, width=480, loop=0)` | Initialize converter with output settings |
| `.convert(input_path, output_path=None)` | Convert video to GIF file (returns Path) |
| `.convert_to_bytes(input_path)` | Convert video to GIF and return bytes |

**Parameters:**
- `fps`: Output frame rate (default: 15)
- `width`: Max output width in pixels; height scales proportionally (default: 480)
- `loop`: Number of times to loop (0 = infinite, default: 0)
- `dither`: FFmpeg dithering algorithm (default: "bayer")
- `scale_filter`: FFmpeg scaling filter (default: "lanczos")

### Convenience function

| Function | Role |
| --- | --- |
| `convert_to_gif(input_path, output_path=None, fps=15, width=480, loop=0)` | One-shot conversion with optional parameters |
| `is_live_photo_video(file_path)` | Check if file has supported video extension (.mov, .mp4, .m4v) |

## Examples

### Basic conversion

```python
from livephoto_to_gif import convert_to_gif

# Convert MOV to GIF
convert_to_gif("live_photo.mov", "animation.gif")

# Convert MP4 to GIF with auto-generated output filename
output = convert_to_gif("video.mp4")
print(f"Created: {output}")  # Created: video.gif
```

### Custom output settings

```python
from livephoto_to_gif import LivePhotoToGifConverter

# Create converter with custom settings
converter = LivePhotoToGifConverter(
    fps=20,        # 20 frames per second
    width=640,     # 640px wide
    loop=5         # loop 5 times
)

# Convert multiple files with the same settings
converter.convert("video1.mov", "output1.gif")
converter.convert("video2.mp4", "output2.gif")
```

### Work with bytes in memory

```python
from livephoto_to_gif import LivePhotoToGifConverter

converter = LivePhotoToGifConverter()

# Get GIF as bytes without writing to disk
gif_bytes = converter.convert_to_bytes("live_photo.mov")

# Upload to cloud, send over network, etc.
with open("output.gif", "wb") as f:
    f.write(gif_bytes)
```

### Check file format before conversion

```python
from livephoto_to_gif import is_live_photo_video, convert_to_gif

file_path = "some_video.mov"

if is_live_photo_video(file_path):
    print(f"{file_path} is a supported video format")
    convert_to_gif(file_path)
else:
    print(f"{file_path} is not a supported format")
```

### Error handling

```python
from livephoto_to_gif import convert_to_gif, FFmpegNotFoundError

try:
    convert_to_gif("live_photo.mov", "output.gif")
except FFmpegNotFoundError:
    print("Please install FFmpeg: https://ffmpeg.org/download.html")
except FileNotFoundError:
    print("Input file not found")
except ValueError as e:
    print(f"Invalid input: {e}")
```

## How it works

This library uses FFmpeg with a two-pass palette optimization:

1. **Palette generation**: FFmpeg analyzes the video and generates an optimized 256-color palette using `palettegen` with diff stats mode
2. **GIF encoding**: The video is re-encoded using `paletteuse` with the generated palette and Bayer dithering

This produces high-quality, efficiently compressed GIFs suitable for sharing on social media, messaging apps, and websites.

**FFmpeg command equivalent:**
```bash
ffmpeg -i input.mov \
  -vf "fps=15,scale=480:-1:flags=lanczos,split[s0][s1];[s0]palettegen=stats_mode=diff[p];[s1][p]paletteuse=dither=bayer" \
  -loop 0 \
  output.gif
```

## Tests

```bash
# Install test dependencies
pip install -e ".[test]"

# Run tests
pytest

# Run with coverage
pytest --cov=livephoto_to_gif
```

**Note:** Tests require FFmpeg to be installed. If FFmpeg is not available, video generation tests will be skipped.

## Development

```bash
# Install dev dependencies
pip install -e ".[dev]"

# Run tests
pytest

# Format code
black src/ tests/

# Lint
ruff check src/ tests/
```

## Supported formats

| Format | Extension | Notes |
| --- | --- | --- |
| QuickTime | `.mov` | Standard Live Photo video export from iPhone |
| MP4 | `.mp4`, `.m4v` | Alternative video container format |

Live Photos exported from iPhone Photos typically use the `.mov` format. This library accepts any video format that FFmpeg can decode.

## Technical details

- **Input**: MOV, MP4, or M4V video files (any codec FFmpeg supports)
- **Output**: Animated GIF (GIF89a) with optimized 256-color palette
- **Default settings**: 15 fps, 480px max width, infinite loop
- **Scaling**: Lanczos3 algorithm for high-quality downscaling
- **Dithering**: Bayer algorithm for smooth color transitions
- **Optimization**: Two-pass palette generation for minimal file size

## License

MIT. See [LICENSE](./LICENSE).
