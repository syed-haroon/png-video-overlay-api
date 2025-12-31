# png-video-overlay-api

A FastAPI service for merging PNG overlays onto videos using FFmpeg. Perfect for watermarking, branding, and batch video processing.

[![Python](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-green.svg)](https://fastapi.tiangolo.com/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

## Features

- 🎬 Merge PNG overlays onto videos
- 🎯 Multiple positioning options (center, corners)
- 🎨 Adjustable opacity and scaling
- 🔒 Optional API key authentication
- ⚡ Fast processing with FFmpeg
- 🚀 Railway-ready deployment

## Setup

### Local Development

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Create `.env` file (copy from `.env.example`):
```bash
cp .env.example .env
```

3. Set environment variables:
```bash
VIDEO_API_KEY=your-secret-api-key-here
PORT=8000
```

4. Run the service:
```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### Railway Deployment

1. Install Railway CLI:
```bash
npm i -g @railway/cli
```

2. Login to Railway:
```bash
railway login
```

3. Initialize project:
```bash
railway init
```

4. Set environment variables in Railway dashboard:
   - `VIDEO_API_KEY`: Your secret API key
   - `PORT`: Will be set automatically by Railway

5. Deploy:
```bash
railway up
```

Or use Railway dashboard to connect your GitHub repo.

## API Endpoints

### POST `/merge-overlay`
Merge PNG overlay onto video.

**Headers:**
- `X-App-Identifier: grow-daily-flutter` (required)
- `X-API-Key: <your-api-key>` (required if VIDEO_API_KEY is set)

**Form Data:**
- `video`: Video file (MP4, MOV, AVI)
- `overlay`: PNG overlay image
- `position`: Overlay position (center, top-left, top-right, bottom-left, bottom-right) - default: center
- `opacity`: Overlay opacity (0.0-1.0) - default: 1.0
- `scale`: Overlay scale (0.1-2.0) - default: 1.0

**Response:** Merged video file (MP4)

### GET `/health`
Health check endpoint.

**Headers:**
- `X-App-Identifier: grow-daily-flutter` (optional)

**Response:**
```json
{
  "status": "healthy",
  "ffmpeg": true
}
```

## Example Usage

### cURL

```bash
curl -X POST "http://localhost:8000/merge-overlay" \
  -H "X-App-Identifier: grow-daily-flutter" \
  -H "X-API-Key: your-api-key" \
  -F "video=@input.mp4" \
  -F "overlay=@logo.png" \
  -F "position=top-right" \
  -F "opacity=0.8" \
  -F "scale=0.5" \
  --output result.mp4
```

### Python

```python
import requests

files = {
    'video': open('input.mp4', 'rb'),
    'overlay': open('logo.png', 'rb')
}
data = {
    'position': 'top-right',
    'opacity': 0.8,
    'scale': 0.5
}
headers = {
    'X-App-Identifier': 'grow-daily-flutter',
    'X-API-Key': 'your-api-key'
}

response = requests.post(
    'http://localhost:8000/merge-overlay',
    files=files,
    data=data,
    headers=headers
)

with open('result.mp4', 'wb') as f:
    f.write(response.content)
```

### JavaScript/Node.js

```javascript
const FormData = require('form-data');
const fs = require('fs');
const axios = require('axios');

const form = new FormData();
form.append('video', fs.createReadStream('input.mp4'));
form.append('overlay', fs.createReadStream('logo.png'));
form.append('position', 'top-right');
form.append('opacity', '0.8');
form.append('scale', '0.5');

axios.post('http://localhost:8000/merge-overlay', form, {
  headers: {
    ...form.getHeaders(),
    'X-App-Identifier': 'grow-daily-flutter',
    'X-API-Key': 'your-api-key'
  },
  responseType: 'stream'
}).then(response => {
  response.data.pipe(fs.createWriteStream('result.mp4'));
});
```

## Use Cases

- Adding watermarks to videos
- Branding video content
- Overlay graphics on video streams
- Batch video processing
- Content creator tools

## Requirements

- Python 3.8+
- FFmpeg installed on system
- For Railway: FFmpeg is included in Nixpacks build

## Environment Variables

- `VIDEO_API_KEY`: API key for authentication (optional)
- `PORT`: Server port (default: 8000)

## Contributing

Contributions are welcome! This project is no longer actively developed, but PRs for bug fixes and improvements will be reviewed.

## License

MIT License - see LICENSE file for details

## Acknowledgments

Built with [FastAPI](https://fastapi.tiangolo.com/) and [FFmpeg](https://ffmpeg.org/)

---

⭐ If you find this useful, please consider giving it a star on GitHub!
