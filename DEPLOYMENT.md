# Deployment Guide

## Local Development Setup

### Prerequisites
- Python 3.8+
- FFmpeg installed (`brew install ffmpeg` on macOS, `apt-get install ffmpeg` on Linux)

### Steps

1. **Install dependencies:**
```bash
cd grow_daily_py
pip install -r requirements.txt
```

2. **Create `.env` file:**
```bash
cp .env.example .env
```

3. **Edit `.env` and set:**
```bash
VIDEO_API_KEY=your-local-dev-key  # Optional for local dev
PORT=8000
```

4. **Run the server:**
```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

5. **Test the endpoint:**
```bash
curl http://localhost:8000/health \
  -H "X-App-Identifier: grow-daily-flutter"
```

### Testing with iOS Simulator

The iOS Simulator can access `localhost` via:
- `http://127.0.0.1:8000` (recommended)
- `http://localhost:8000`

Update Flutter app's `VideoConfig.baseUrl` to use `http://127.0.0.1:8000` for local development.

---

## Railway Deployment

### Prerequisites
- Railway account (https://railway.app)
- Railway CLI installed: `npm i -g @railway/cli`

### Steps

1. **Login to Railway:**
```bash
railway login
```

2. **Initialize project:**
```bash
cd grow_daily_py
railway init
```

3. **Set environment variables in Railway dashboard:**
   - Go to your project → Variables
   - Add:
     - `VIDEO_API_KEY`: Generate a secure key:
       ```bash
       python -c "import secrets; print(secrets.token_urlsafe(32))"
       ```
     - `PORT`: Railway sets this automatically, but you can verify it's set

4. **Deploy:**
```bash
railway up
```

Or connect your GitHub repo in Railway dashboard for automatic deployments.

### Railway Configuration

Railway will automatically:
- Detect Python project
- Install dependencies from `requirements.txt`
- Use `Procfile` or `nixpacks.toml` for build configuration
- Include FFmpeg via Nixpacks

### Getting Production URL

After deployment:
1. Go to Railway dashboard → Your service → Settings
2. Copy the generated domain (e.g., `https://your-app.up.railway.app`)
3. Update Flutter app's `VideoConfig.baseUrl` for production builds

### Environment Variables in Railway

Set these in Railway dashboard:
- `VIDEO_API_KEY`: Your secret API key (required for production)
- `PORT`: Automatically set by Railway (usually 8000)

---

## Testing Production Endpoint

```bash
# Health check
curl https://your-app.up.railway.app/health \
  -H "X-App-Identifier: grow-daily-flutter" \
  -H "X-API-Key: your-api-key"

# Should return:
# {"status":"healthy","ffmpeg":true}
```

---

## Troubleshooting

### FFmpeg not found
- Railway: FFmpeg is included via Nixpacks automatically
- Local: Install FFmpeg: `brew install ffmpeg` (macOS) or `apt-get install ffmpeg` (Linux)

### Port already in use
- Change `PORT` in `.env` or use `--port` flag: `uvicorn main:app --port 8001`

### API key authentication failing
- Check that `VIDEO_API_KEY` is set correctly
- Verify Flutter app is sending `X-API-Key` header
- For local dev, you can leave `VIDEO_API_KEY` unset (optional)

### CORS issues
- FastAPI doesn't have CORS middleware by default
- If needed, add to `main.py`:
```python
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

