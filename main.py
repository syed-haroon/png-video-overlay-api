from fastapi import FastAPI, UploadFile, File, Form, HTTPException, Header, Depends
from fastapi.responses import FileResponse
import subprocess
import os
import uuid
import shutil
from pathlib import Path
from typing import Optional
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

app = FastAPI(title="Video Overlay Service")

# Configuration
UPLOAD_DIR = Path("uploads")
OUTPUT_DIR = Path("outputs")
UPLOAD_DIR.mkdir(exist_ok=True)
OUTPUT_DIR.mkdir(exist_ok=True)

# Max file sizes
MAX_VIDEO_SIZE = 100 * 1024 * 1024  # 100MB
MAX_IMAGE_SIZE = 10 * 1024 * 1024   # 10MB

# Authentication
API_KEY = os.getenv("VIDEO_API_KEY", None)
APP_IDENTIFIER = "grow-daily-flutter"

def verify_request(
    x_api_key: Optional[str] = Header(None, alias="X-API-Key"),
    x_app_identifier: Optional[str] = Header(None, alias="X-App-Identifier"),
):
    """Verify that request comes from our app"""
    # Check app identifier (required)
    if x_app_identifier != APP_IDENTIFIER:
        raise HTTPException(
            status_code=403,
            detail="Invalid app identifier. Request must come from Grow Daily app."
        )
    
    # Check API key if configured (optional for development)
    if API_KEY:
        if not x_api_key or x_api_key != API_KEY:
            raise HTTPException(
                status_code=401,
                detail="Invalid or missing API key"
            )
    
    return True


@app.post("/merge-overlay")
async def merge_overlay(
    video: UploadFile = File(..., description="Video file (MP4)"),
    overlay: UploadFile = File(..., description="PNG overlay image"),
    position: str = Form("center"),
    opacity: float = Form(1.0),
    scale: float = Form(1.0),
    _verified: bool = Depends(verify_request),
):
    """Merge PNG overlay on top of video"""
    
    # Validate inputs
    if not video.filename or not video.filename.lower().endswith(('.mp4', '.mov', '.avi')):
        raise HTTPException(400, "Video must be MP4, MOV, or AVI")
    
    if not overlay.filename or not overlay.filename.lower().endswith('.png'):
        raise HTTPException(400, "Overlay must be PNG")
    
    if not 0.0 <= opacity <= 1.0:
        raise HTTPException(400, "Opacity must be between 0.0 and 1.0")
    
    if not 0.1 <= scale <= 2.0:
        raise HTTPException(400, "Scale must be between 0.1 and 2.0")
    
    # Validate file sizes
    video_content = await video.read()
    await video.seek(0)  # Reset file pointer
    
    if len(video_content) > MAX_VIDEO_SIZE:
        raise HTTPException(400, f"Video file too large. Max size: {MAX_VIDEO_SIZE / (1024*1024):.0f}MB")
    
    overlay_content = await overlay.read()
    await overlay.seek(0)  # Reset file pointer
    
    if len(overlay_content) > MAX_IMAGE_SIZE:
        raise HTTPException(400, f"Overlay image too large. Max size: {MAX_IMAGE_SIZE / (1024*1024):.0f}MB")
    
    # Generate unique IDs
    job_id = str(uuid.uuid4())
    video_path = UPLOAD_DIR / f"{job_id}_video{Path(video.filename).suffix}"
    overlay_path = UPLOAD_DIR / f"{job_id}_overlay.png"
    output_path = OUTPUT_DIR / f"{job_id}_merged.mp4"
    
    try:
        # Save uploaded files
        with open(video_path, "wb") as f:
            shutil.copyfileobj(video.file, f)
        
        with open(overlay_path, "wb") as f:
            shutil.copyfileobj(overlay.file, f)
        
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
        
        # Execute FFmpeg
        result = subprocess.run(
            ffmpeg_cmd,
            capture_output=True,
            text=True,
            timeout=300
        )
        
        if result.returncode != 0:
            print(f"FFmpeg error: {result.stderr}")
            raise HTTPException(500, f"FFmpeg failed: {result.stderr}")
        
        # Clean up input files
        video_path.unlink()
        overlay_path.unlink()
        
        # Return merged video
        return FileResponse(
            path=output_path,
            media_type="video/mp4",
            filename=f"merged_{video.filename}"
        )
    
    except Exception as e:
        # Cleanup on error
        for path in [video_path, overlay_path, output_path]:
            if path.exists():
                path.unlink()
        raise HTTPException(500, f"Error: {str(e)}")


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


@app.get("/health")
async def health_check(
    x_app_identifier: Optional[str] = Header(None, alias="X-App-Identifier"),
):
    """Check if FFmpeg is available"""
    # Optional: verify app identifier for health check too
    if x_app_identifier and x_app_identifier != APP_IDENTIFIER:
        raise HTTPException(
            status_code=403,
            detail="Invalid app identifier"
        )
    
    try:
        result = subprocess.run(
            ["ffmpeg", "-version"],
            capture_output=True,
            timeout=5
        )
        ffmpeg_available = result.returncode == 0
    except:
        ffmpeg_available = False
    
    return {
        "status": "healthy" if ffmpeg_available else "unhealthy",
        "ffmpeg": ffmpeg_available
    }


@app.get("/")
async def root():
    return {
        "service": "Video Overlay API",
        "version": "1.0.0",
        "endpoints": {
            "POST /merge-overlay": "Merge PNG overlay onto video",
            "GET /health": "Health check"
        }
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
