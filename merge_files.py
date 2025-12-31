#!/usr/bin/env python3
"""
Standalone script to merge PNG overlay with video
"""
import subprocess
import sys
from pathlib import Path

# Configuration
UPLOAD_DIR = Path("uploads")
OUTPUT_DIR = Path("outputs")
OUTPUT_DIR.mkdir(exist_ok=True)

def build_overlay_filter(position: str, opacity: float, scale: float) -> str:
    """Build FFmpeg overlay filter"""
    
    # Scale overlay to fit within video dimensions while maintaining aspect ratio
    # Use scale=rw:rh (new syntax) to scale overlay relative to video dimensions
    # rw/rh refer to reference (video) width/height
    # force_original_aspect_ratio=decrease ensures it fits within bounds
    if scale != 1.0:
        # Apply custom scale multiplier
        scale_filter = f"[1:v][0:v]scale=rw*{scale}:rh*{scale}:force_original_aspect_ratio=decrease[ovr];"
    else:
        # Auto-scale to fit within video dimensions while maintaining aspect ratio
        scale_filter = f"[1:v][0:v]scale=rw:rh:force_original_aspect_ratio=decrease[ovr];"
    
    overlay_input = "[ovr]"
    
    # Position mapping
    position_map = {
        "center": "(main_w-overlay_w)/2:(main_h-overlay_h)/2",
        "top-left": "10:10",
        "top-right": "main_w-overlay_w-10:10",
        "bottom-left": "10:main_h-overlay_h-10",
        "bottom-right": "main_w-overlay_w-10:main_h-overlay_h-10"
    }
    
    overlay_position = position_map.get(position, position_map["center"])
    
    # Apply opacity if needed
    if opacity < 1.0:
        opacity_filter = f"{overlay_input}format=rgba,colorchannelmixer=aa={opacity}[ovr2];"
        final_input = "[ovr2]"
    else:
        opacity_filter = ""
        final_input = overlay_input
    
    # Combine filters
    return f"{scale_filter}{opacity_filter}[0:v]{final_input}overlay={overlay_position}"


def merge_video_overlay(video_path: Path, overlay_path: Path, output_path: Path, 
                        position: str = "center", opacity: float = 1.0, scale: float = 1.0):
    """Merge PNG overlay onto video using FFmpeg"""
    
    # Build FFmpeg overlay filter
    overlay_filter = build_overlay_filter(position, opacity, scale)
    
    ffmpeg_cmd = [
        "ffmpeg",
        "-i", str(video_path),
        "-i", str(overlay_path),
        "-filter_complex", overlay_filter,
        "-c:v", "libx264",
        "-preset", "medium",
        "-crf", "23",
        "-c:a", "copy",
        "-y",
        str(output_path)
    ]
    
    print(f"Executing: {' '.join(ffmpeg_cmd)}")
    print()
    
    # Execute FFmpeg
    result = subprocess.run(
        ffmpeg_cmd,
        capture_output=True,
        text=True,
        timeout=300
    )
    
    if result.returncode != 0:
        print(f"FFmpeg error: {result.stderr}")
        return False
    
    print(f"Success! Output saved to: {output_path}")
    return True


if __name__ == "__main__":
    # Find video and PNG files in uploads directory
    video_file = None
    overlay_file = None
    
    for file in UPLOAD_DIR.iterdir():
        if file.is_file():
            if file.suffix.lower() in ['.mp4', '.mov', '.avi']:
                video_file = file
            elif file.suffix.lower() == '.png':
                overlay_file = file
    
    if not video_file:
        print("Error: No video file found in uploads directory")
        sys.exit(1)
    
    if not overlay_file:
        print("Error: No PNG overlay file found in uploads directory")
        sys.exit(1)
    
    print(f"Video file: {video_file}")
    print(f"Overlay file: {overlay_file}")
    print()
    
    # Output path
    output_path = OUTPUT_DIR / f"merged_{video_file.stem}.mp4"
    
    # Merge with default settings (center position, full opacity, no scaling)
    success = merge_video_overlay(
        video_path=video_file,
        overlay_path=overlay_file,
        output_path=output_path,
        position="center",
        opacity=1.0,
        scale=1.0
    )
    
    if success:
        print(f"\n✅ Merge completed successfully!")
        print(f"📁 Output file: {output_path}")
        print(f"📊 File size: {output_path.stat().st_size / (1024*1024):.2f} MB")
    else:
        print("\n❌ Merge failed!")
        sys.exit(1)

