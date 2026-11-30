"""
Basic usage examples for the livephoto-to-gif library.

This script demonstrates common use cases for converting Live Photo videos to GIFs.
"""

from pathlib import Path
from livephoto_to_gif import (
    ConversionError,
    FFmpegNotFoundError,
    LivePhotoToGifConverter,
    convert_to_gif,
    is_live_photo_video,
)


def example_basic_conversion():
    """Basic one-line conversion."""
    print("Example 1: Basic conversion")
    print("-" * 50)

    input_file = "live_photo.mov"
    output_file = "output.gif"

    try:
        result = convert_to_gif(input_file, output_file)
        print(f"✓ Converted {input_file} → {result}")
    except FileNotFoundError:
        print(f"✗ File not found: {input_file}")
    except FFmpegNotFoundError:
        print("✗ FFmpeg not installed. Install it first.")

    print()


def example_auto_output_path():
    """Convert with automatic output path generation."""
    print("Example 2: Auto-generated output filename")
    print("-" * 50)

    input_file = "video.mp4"

    try:
        result = convert_to_gif(input_file)
        print(f"✓ Created: {result}")
    except FileNotFoundError:
        print(f"✗ File not found: {input_file}")

    print()


def example_custom_settings():
    """Use custom conversion settings."""
    print("Example 3: Custom settings")
    print("-" * 50)

    converter = LivePhotoToGifConverter(
        fps=20,
        width=640,
        loop=5,
    )

    try:
        result = converter.convert("input.mov", "output_hq.gif")
        print(f"✓ High-quality conversion: {result}")
        print(f"  Settings: 20 fps, 640px width, 5 loops")
    except FileNotFoundError:
        print("✗ Input file not found")

    print()


def example_batch_conversion():
    """Convert multiple files with the same settings."""
    print("Example 4: Batch conversion")
    print("-" * 50)

    converter = LivePhotoToGifConverter(fps=15, width=480)
    video_files = ["video1.mov", "video2.mp4", "video3.mov"]

    for video_file in video_files:
        try:
            output = Path(video_file).with_suffix(".gif")
            converter.convert(video_file, output)
            print(f"✓ Converted: {video_file} → {output}")
        except FileNotFoundError:
            print(f"✗ Not found: {video_file}")

    print()


def example_bytes_output():
    """Convert to bytes for in-memory processing."""
    print("Example 5: Get GIF as bytes")
    print("-" * 50)

    converter = LivePhotoToGifConverter()

    try:
        gif_bytes = converter.convert_to_bytes("live_photo.mov")
        print(f"✓ Conversion successful: {len(gif_bytes):,} bytes")
        print(f"  Can now upload to cloud, send over network, etc.")

        with open("output_from_bytes.gif", "wb") as f:
            f.write(gif_bytes)
        print(f"✓ Saved to: output_from_bytes.gif")

    except FileNotFoundError:
        print("✗ Input file not found")

    print()


def example_format_validation():
    """Check if a file is a valid video format before conversion."""
    print("Example 6: Format validation")
    print("-" * 50)

    test_files = [
        "video.mov",
        "video.mp4",
        "image.jpg",
        "document.pdf",
    ]

    for file_path in test_files:
        is_valid = is_live_photo_video(file_path)
        status = "✓ Valid" if is_valid else "✗ Invalid"
        print(f"{status}: {file_path}")

    print()


def example_error_handling():
    """Comprehensive error handling."""
    print("Example 7: Error handling")
    print("-" * 50)

    input_file = "some_video.mov"

    try:
        result = convert_to_gif(input_file, "output.gif")
        print(f"✓ Success: {result}")

    except FFmpegNotFoundError:
        print("✗ FFmpeg is not installed")
        print("  Install FFmpeg:")
        print("    macOS:   brew install ffmpeg")
        print("    Ubuntu:  apt install ffmpeg")
        print("    Windows: https://ffmpeg.org/download.html")

    except FileNotFoundError:
        print(f"✗ Input file not found: {input_file}")

    except ValueError as e:
        print(f"✗ Invalid input: {e}")

    except Exception as e:
        print(f"✗ Unexpected error: {e}")

    print()


def main():
    """Run all examples."""
    print("\n" + "=" * 70)
    print("LIVEPHOTO-TO-GIF LIBRARY EXAMPLES")
    print("=" * 70 + "\n")

    example_basic_conversion()
    example_auto_output_path()
    example_custom_settings()
    example_batch_conversion()
    example_bytes_output()
    example_format_validation()
    example_error_handling()

    print("=" * 70)
    print("Note: Most examples will show 'File not found' errors")
    print("unless you have actual video files in the current directory.")
    print("=" * 70 + "\n")


if __name__ == "__main__":
    main()
