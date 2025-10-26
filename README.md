# 🎬 Runway AI Video Generator

A production-ready FastAPI backend that integrates with Runway ML API to generate videos from images and text prompts.

## Features

- ✅ Generate videos from images using Runway ML Gen-4 Turbo
- ✅ HTTPS image URL support (Google Drive, Imgur, etc.)
- ✅ Video status polling
- ✅ Full Swagger UI documentation
- ✅ Production-ready async architecture
- ✅ Comprehensive error handling

## Quick Start

### 1. Install Dependencies

```bash
pip3 install -r requirements.txt
```

### 2. Configure API Key

Create a `.env` file:

```env
RUNWAY_API_KEY=your_runway_ml_api_key_here
```

### 3. Run the Server

```bash
python3 -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 4. Open Swagger UI

Visit: **http://localhost:8000/docs**

## Usage

### Generate a Video

1. **Upload your image to Google Drive or Imgur**
   - For Google Drive: Share publicly and convert URL:
     ```
     From: https://drive.google.com/file/d/FILE_ID/view?usp=sharing
     To:   https://drive.google.com/uc?export=view&id=FILE_ID
     ```
   - For Imgur: Right-click image → Copy image address

2. **Use the API**:
   - **Endpoint**: `POST /api/v1/videos/generate`
   - **image_url**: Your HTTPS image URL
   - **prompt**: "A beautiful sunset with clouds moving"
   - **duration**: 4-10 seconds
   - **resolution**: 720p or 1080p
   - **motion**: slow, normal, or dynamic

3. **Get your video**:
   - Response includes `video_id` and `download_url`
   - Or check status: `GET /api/v1/videos/{video_id}/status`

### Example with curl

```bash
curl -X POST "http://localhost:8000/api/v1/videos/generate" \
  -F "prompt=Timelapse on a sunny day with clouds flying by" \
  -F "image_url=https://drive.google.com/uc?export=view&id=YOUR_FILE_ID" \
  -F "duration=5" \
  -F "resolution=720p"
```

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/v1/videos/generate` | POST | Generate a video from image + prompt |
| `/api/v1/videos/{id}/status` | GET | Check video generation status |
| `/api/v1/videos/{id}` | DELETE | Cancel video generation |
| `/health` | GET | Health check |
| `/docs` | GET | Swagger UI documentation |

## Configuration

Edit `.env` file:

```env
# Required
RUNWAY_API_KEY=your_api_key_here

# Optional
APP_NAME=Runway AI Video Generator
APP_VERSION=1.0.0
DEBUG=false
MAX_FILE_SIZE=10485760
UPLOAD_DIR=./uploads
```

## Project Structure

```
runway_ai_video_gen/
├── app/
│   ├── main.py              # FastAPI app
│   ├── config.py            # Settings
│   ├── routers/
│   │   └── videos.py        # Video endpoints
│   ├── services/
│   │   └── runway_client.py # Runway ML API client
│   └── schemas/
│       └── video.py         # Pydantic models
├── requirements.txt
├── .env
└── README.md
```

## Response Example

```json
{
  "video_id": "93206e08-3067-443d-969e-cbaa88cc4688",
  "status": "SUCCEEDED",
  "message": "Video generation completed successfully",
  "download_url": "https://storage.runwayml.com/videos/your-video.mp4",
  "created_at": "2025-10-26T14:50:17.580000+00:00",
  "duration": 5.0,
  "resolution": "720p"
}
```

## Requirements

- Python 3.9+
- Runway ML API key
- HTTPS image URLs (Google Drive, Imgur, etc.)

## Notes

- Images must be hosted on HTTPS URLs
- Video generation takes 20-30 seconds
- Maximum video duration: 10 seconds
- Supported resolutions: 480p, 720p, 1080p

## License

MIT License
